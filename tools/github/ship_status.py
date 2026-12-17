#!/usr/bin/env python3
"""Ship status in one call (AA-1425 G, code-mode candidate 6): the ship wave logs, the running wave processes, the
open PRs of every repo with their CI state, the 8 ECS services and the health git_sha per app, in at most ~40 lines.

    python3 tools/github/ship_status.py                          # newest .tmp-session/S<nnn>/ship-*.log, everything
    python3 tools/github/ship_status.py --since 2026-12-15T08:00 # only logs written since then (local time)
    python3 tools/github/ship_status.py --logs .tmp-session/S313/ship-*.log --section waves,procs
    python3 tools/github/ship_status.py --json

Before S313 the orchestrator read this state with 10-20 separate calls per wave: `tail` of each ship log, `ps` for the
wave processes, `gh pr list` / `gh pr checks` per repo, `aws ecs describe-services`, a curl of each health endpoint.
Each one loaded raw output into the model's context; this tool reads them and prints a compact table.

Sections (--section, comma-separated; default all):
  waves   every ship wave log (`ship-*.log` of the newest .tmp-session/S<nnn>/, or --logs): its SUMMARY (merged /
          refused / skipped / held + reason, migration applies, first-pass rate, exit), or, for a log with no SUMMARY
          yet, the newest line of each PR it ships (RUNNING when a wave process writes that log, else ENDED?).
          AA-1425 slice I (S314): a PR counts as merged only in a log that ends with the wave's {"exit": N} line, and a
          wave is clean only with {"exit": 0}; a MERGED line in a log without it (still running, killed, or a
          background command whose exit code was another command's) is shown as "merged?" (unconfirmed).
  procs   running ship wave processes (ps): pid, age, targets, the log their stdout goes to
  prs     open PRs per repo, human vs bot, CI state of each (red / pending / green from the PR's check rollup), and
          the last completed CI run on the default branch
  ecs     the 8 services: rollout state, running / desired, task definition revision, image tag
  health  git_sha of each health endpoint, compared with the image tag of its service

Read-only: local files, `ps` and /proc, `gh` reads, `aws ecs describe-*` (profile AA_AWS_PROFILE, default aa365-sso),
public health GETs. The ECS, health and PR reads reuse tools/session/snapshot.py (ecs_state, health_state, gh, is_bot,
the service and endpoint lists); this tool only lays them out differently. Account IDs and ARNs are masked.
A subagent may run it (nothing here writes); the wave tool itself stays orchestrator only.

Exit: 0 printed | 2 usage.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHECKOUT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(CHECKOUT / "tools" / "session"))

import snapshot as sn  # noqa: E402
from guard_runs import ORG, default_branch  # noqa: E402

SECTIONS = ("waves", "procs", "prs", "ecs", "health")
MAX_LINES = 40
KEEP_NEWEST = 3  # the newest waves always get their own line, even when clean
LINE_WIDTH = 160
WAVE_PROC = re.compile(r"(?:^|[\s/])ship_wave(?:\.py)?(?:\s|$)")
TARGET_LINE = re.compile(r"^(?P<target>[A-Za-z][\w-]*#\d+): (?P<text>.*)$")
APPLY_LINE = re.compile(r"^apply (?P<mig>[a-z]+/\d+): (?P<text>.*)$")
SUMMARY_TARGET = re.compile(r"^\s{2}(?P<target>[A-Za-z][\w-]*#\d+): (?:ok - (?P<ok>.*)|exit (?P<exit>\d+) - (?P<why>.*))$")
SUMMARY_APPLY = re.compile(r"^\s{2}apply (?P<mig>[a-z]+/\d+): (?P<text>.*)$")
FIRST_PASS = re.compile(r"^\s{2}first-pass ship rate: (?P<rate>\S+)")
EXIT_LINE = re.compile(r'^\{"exit": (?P<rc>\d+)\}\s*$')
UNCONFIRMED = "merged?"
RED_CONCLUSIONS = {"FAILURE", "TIMED_OUT", "CANCELLED", "ACTION_REQUIRED", "STARTUP_FAILURE", "ERROR"}


def clip(text: str, width: int = LINE_WIDTH) -> str:
    """One line of at most ``width`` characters (tabs and line ends become spaces)."""
    text = re.sub(r"[\t\r\n]+", " ", str(text)).rstrip()
    return text if len(text) <= width else text[: width - 1] + "…"


# ------------------------------------------------------------------------------------------------- waves (log files)

@dataclass
class Entry:
    target: str
    state: str          # merged | merged? (no exit line yet) | refused | skipped | held | applied | not-applied | waiting
    text: str = ""


@dataclass
class Wave:
    name: str
    mtime: float
    finished: bool
    exit: int | None = None
    entries: list[Entry] = field(default_factory=list)
    first_pass: str = ""
    error: str = ""
    resume: str = ""
    pid: int | None = None


def entry_state(exit_code: int, why: str) -> str:
    if why.startswith("skipped"):
        return "skipped"
    if exit_code == 7 or "held" in why.split(":")[0]:
        return "held"
    return "refused"


def parse_log(name: str, text: str, mtime: float = 0.0) -> Wave:
    """One ship wave log: its SUMMARY when there is one, else the newest line of each target (still running)."""
    lines = text.splitlines()
    wave = Wave(name=name, mtime=mtime, finished="SUMMARY" in (x.strip() for x in lines))
    for ln in lines:
        if ln.startswith("ERROR ") and not wave.error:
            wave.error = ln[6:]
        elif ln.startswith("RESUME"):
            wave.resume = ln
        elif (m := EXIT_LINE.match(ln)):
            wave.exit = int(m.group("rc"))
    if wave.finished:
        start = next(i for i, x in enumerate(lines) if x.strip() == "SUMMARY")
        for ln in lines[start + 1:]:
            if (m := SUMMARY_TARGET.match(ln)):
                if m.group("ok") is not None:
                    state = "merged" if wave.exit is not None else UNCONFIRMED
                    wave.entries.append(Entry(m.group("target"), state, m.group("ok")))
                else:
                    why = m.group("why")
                    wave.entries.append(Entry(m.group("target"), entry_state(int(m.group("exit")), why), why))
            elif (m := SUMMARY_APPLY.match(ln)):
                t = m.group("text")
                state = "applied" if t.startswith("applied") else ("held" if "held" in t else "not-applied")
                wave.entries.append(Entry(f"apply {m.group('mig')}", state, t))
            elif (m := FIRST_PASS.match(ln)):
                wave.first_pass = m.group("rate")
        return wave
    last: dict[str, str] = {}
    for ln in lines:
        if (m := TARGET_LINE.match(ln)):
            last[m.group("target")] = m.group("text")
        elif (m := APPLY_LINE.match(ln)):
            last[f"apply {m.group('mig')}"] = m.group("text")
    for target, t in last.items():
        # no SUMMARY: a MERGED line is not the wave's verdict (AA-1425 I: only the exit line is)
        merged = re.match(r"(?:already )?MERGED\b|.*\bMERGED [0-9a-f]{7}", t)
        state = ("merged" if wave.exit is not None else UNCONFIRMED) if merged else "waiting"
        wave.entries.append(Entry(target, state, t))
    return wave


def find_logs(workspace: Path, given: list[str] | None, since: float | None) -> list[Path]:
    """The logs to read: the given files / folders, else ship-*.log of the newest .tmp-session/S<nnn>/ folder."""
    paths: list[Path] = []
    if given:
        for g in given:
            p = Path(g)
            paths += sorted(p.glob("ship-*.log")) if p.is_dir() else [p]
    else:
        sessions = [d for d in (workspace / ".tmp-session").glob("S[0-9]*") if d.is_dir() and d.name[1:].isdigit()]
        if sessions:
            newest = max(sessions, key=lambda d: int(d.name[1:]))
            paths = sorted(newest.glob("ship-*.log"))
    paths = [p for p in paths if p.is_file()]
    if since is not None:
        paths = [p for p in paths if p.stat().st_mtime >= since]
    return sorted(paths, key=lambda p: p.stat().st_mtime)


def entry_text(e: Entry) -> str:
    """The reason without what the line already says (the target, the state word)."""
    text = e.text
    for prefix in (e.target.replace("#", " #"), e.target, e.state, e.state.replace("-", " ")):
        if text.lower().startswith(prefix.lower()):
            text = text[len(prefix):].lstrip(" :-")
    return text or "-"


def is_clean(w: Wave) -> bool:
    """Finished with the exit line {"exit": 0}, no error, and every entry merged or applied (AA-1425 I: a log
    without the exit line is never clean)."""
    return (w.finished and not w.error and w.exit == 0 and bool(w.entries)
            and all(e.state in ("merged", "applied") for e in w.entries))


def wave_lines(waves: list[Wave], budget: int) -> list[str]:
    """One head line per wave (newest last), then its non-merged entries while the budget lasts."""
    if not waves:
        return ["WAVES  no ship log found"]
    clean = [w for w in waves[:-KEEP_NEWEST] if is_clean(w)]
    shown = [w for w in waves if w not in clean]
    heads, details = [], []
    for w in shown:
        when = datetime.fromtimestamp(w.mtime).strftime("%d/%m %H:%M") if w.mtime else "--"
        counts: dict[str, int] = {}
        for e in w.entries:
            counts[e.state] = counts.get(e.state, 0) + 1
        tally = ", ".join(f"{n} {s}" for s, n in sorted(counts.items(), key=lambda kv: kv[0])) or "no PR line"
        if w.error and not w.finished:
            status = "ERROR"
            tally = w.error
        elif w.finished:
            status = f"exit {w.exit}" if w.exit is not None else "done"
        elif w.pid:
            status = f"RUNNING pid {w.pid}"
        else:
            status = "ENDED? (no SUMMARY, no process)"
        extra = (f"; first pass {w.first_pass}" if w.first_pass else "") + ("; RESUME line" if w.resume else "")
        heads.append(clip(f"  {w.name:<20} {when} {status}: {tally}{extra}"))
        details.append([clip(f"      {e.target} {e.state}: {entry_text(e)}") for e in w.entries
                        if e.state not in ("merged", "applied")])
    out = [f"WAVES  {len(waves)} log(s)"]
    if clean:
        out.append(clip(f"  {len(clean)} earlier wave(s) all merged / applied: "
                        + ", ".join(w.name.removeprefix("ship-").removesuffix(".log") for w in clean)))
    if len(out) + len(heads) > budget:  # the oldest heads go first; the newest wave always shows
        cut = min(len(out) + len(heads) - budget + 1, len(heads) - 1)
        out.append(f"  ... {cut} older wave(s) not shown (--since or --logs to narrow)")
        heads, details = heads[cut:], details[cut:]
    room = max(budget - len(out) - len(heads), 0)
    for head, det in zip(heads, details):
        out.append(head)
        take = det[:room]
        room -= len(take)
        out += take
        if len(det) > len(take):
            out.append(f"      ... {len(det) - len(take)} more (see the log)")
    return out


# ------------------------------------------------------------------------------------------------- procs

def wave_processes(runner: sn.Runner, proc: Path = Path("/proc")) -> list[dict]:
    """Running ship wave processes: pid, elapsed seconds, command, and the file their stdout goes to (if any)."""
    r = runner.run(["ps", "-eo", "pid=,etimes=,args="], timeout=20)
    out = []
    for ln in r.out.splitlines():
        parts = ln.strip().split(None, 2)
        if len(parts) < 3 or not parts[0].isdigit() or not WAVE_PROC.search(parts[2]):
            continue
        first = os.path.basename(parts[2].split()[0])
        if not (first.startswith("python") or first.endswith(".py")):
            continue  # a shell wrapper, grep or editor naming the tool, not the tool itself
        try:
            stdout = os.readlink(proc / parts[0] / "fd" / "1")
        except OSError:
            stdout = None
        out.append({"pid": int(parts[0]), "seconds": int(parts[1]) if parts[1].isdigit() else None,
                    "args": parts[2], "stdout": stdout})
    return out


def proc_lines(procs: list[dict]) -> list[str]:
    if not procs:
        return ["PROCS  no ship wave process running"]
    out = [f"PROCS  {len(procs)} ship wave process(es)"]
    for p in procs:
        mins = f"{(p['seconds'] or 0) // 60} min"
        targets = " ".join(w for w in p["args"].split() if "#" in w)
        log = Path(p["stdout"]).name if p.get("stdout") and p["stdout"].startswith("/") else "-"
        out.append(clip(f"  pid {p['pid']} {mins} -> {log}: {targets or p['args']}"))
    return out


# ------------------------------------------------------------------------------------------------- prs

def ci_state(rollup: list | None) -> str:
    """red / pending / green / none from a PR's statusCheckRollup (CheckRun status + conclusion, StatusContext state)."""
    if not rollup:
        return "none"
    states = set()
    for c in rollup:
        conclusion = str(c.get("conclusion") or "").upper()
        status = str(c.get("status") or "").upper()
        state = str(c.get("state") or "").upper()
        if conclusion in RED_CONCLUSIONS or state in ("FAILURE", "ERROR"):
            states.add("red")
        elif (status and status != "COMPLETED") or state in ("PENDING", "EXPECTED"):
            states.add("pending")
    return "red" if "red" in states else ("pending" if "pending" in states else "green")


def repo_line(ctx: sn.Context, repo: str) -> str:
    slug, branch = f"{ORG}/{repo}", default_branch(repo)
    prs = sn.gh(ctx, "pr", "list", "-R", slug, "--state", "open", "--limit", "30", "--json",
                "number,author,isDraft,statusCheckRollup")
    runs = sn.gh(ctx, "run", "list", "-R", slug, "--branch", branch, "--limit", "10", "--json",
                 "workflowName,conclusion,status")
    if prs is None or runs is None:
        return f"  {repo:<19} gh read failed (login, rate limit)"
    done = [x for x in runs if x.get("status") == "completed"]
    last = done[0] if done else {}
    main = f"{branch} {last.get('conclusion') or '-'}"
    if last.get("conclusion") not in (None, "success", "skipped", "neutral"):
        main += f" ({last.get('workflowName')})"

    def one(p: dict) -> str:
        return f"#{p['number']} {ci_state(p.get('statusCheckRollup'))}" + (" draft" if p.get("isDraft") else "")

    human = [one(p) for p in prs if not sn.is_bot(p)]
    bots = [one(p) for p in prs if sn.is_bot(p)]
    tail = ("PRs " + ", ".join(human) if human else "no human PR") + (f" | bot {', '.join(bots)}" if bots else "")
    return clip(f"  {repo:<19} {main:<16} {tail}")


def pr_lines(ctx: sn.Context) -> list[str]:
    return ["PRS (CI per PR: red / pending / green)"] + sn.pmap(lambda r: repo_line(ctx, r), list(sn.REPOS), workers=7)


# ------------------------------------------------------------------------------------------------- ecs + health

def short_tag(tag: str | None) -> str:
    sha = sn.tag_sha(tag)
    return (("dev-" if str(tag or "").startswith("dev-") else "") + sha[:8]) if sha else str(tag)


def ecs_lines(ctx: sn.Context) -> list[str]:
    st = sn.ecs_state(ctx)
    if "_error" in st:
        return [clip(f"ECS    not read ({st['_error']})")]
    cells = []
    for name in sn.SERVICES:
        i = st[name]
        if i.get("missing"):
            cells.append(f"{name.removeprefix('aa-')} MISSING")
            continue
        flag = "" if i["rollout"] == "COMPLETED" and i["deployments"] == 1 else f" {i['rollout']}x{i['deployments']}"
        count = "" if i["running"] == i["desired"] else f" {i['running']}/{i['desired']}"
        cells.append(f"{name.removeprefix('aa-')} r{i['revision']} {short_tag(i['image'])}{flag}{count}")
    done = sum(1 for n in sn.SERVICES if not st[n].get("missing") and st[n]["rollout"] == "COMPLETED"
               and st[n]["deployments"] == 1 and st[n]["running"] == st[n]["desired"])
    out = [f"ECS    {done}/{len(sn.SERVICES)} rollout COMPLETED, running = desired"]
    for k in range(0, len(cells), 2):
        out.append(clip("  " + "  |  ".join(cells[k:k + 2])))
    return out


def health_lines(ctx: sn.Context) -> list[str]:
    hs = sn.health_state(ctx)
    st = sn.ecs_state(ctx)
    cells = []
    for name, _url, svc, _owner in sn.HEALTH:
        h = hs[name]
        doc = h["doc"] or {}
        if h["code"] != 200 or doc.get("status") != "ok":
            cells.append(f"{name} HTTP {h['code']}")
            continue
        sha = str(doc.get("git_sha") or "")[:8]
        if not svc:
            continue  # a readiness endpoint: its status is enough
        image = (st.get(svc) or {}).get("image") if "_error" not in st else None
        mark = "" if image is None else ("=img" if sn.same_sha(doc.get("git_sha"), sn.tag_sha(image)) else
                                         f"!= img {short_tag(image)}")
        cells.append(f"{name} {sha or '?'} {mark}".rstrip())
    out = ["HEALTH git_sha (=img: same as the running image tag)"]
    for k in range(0, len(cells), 4):
        out.append(clip("  " + ", ".join(cells[k:k + 4])))
    return out


# ------------------------------------------------------------------------------------------------- driver

def parse_since(text: str | None) -> float | None:
    if not text:
        return None
    try:
        dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError as e:
        raise SystemExit(f"--since: not an ISO time ({text!r}): {e}") from e
    return (dt if dt.tzinfo else dt.astimezone()).timestamp()


def parse_sections(text: str | None) -> tuple[str, ...]:
    if not text:
        return SECTIONS
    names = tuple(x.strip() for x in text.split(",") if x.strip())
    unknown = sorted(set(names) - set(SECTIONS))
    if unknown:
        raise SystemExit(f"unknown section(s): {', '.join(unknown)} (one of {', '.join(SECTIONS)})")
    return names


def collect_waves(ctx: sn.Context, logs: list[str] | None, since: float | None, procs: list[dict]) -> list[Wave]:
    waves = []
    for p in find_logs(ctx.workspace, logs, since):
        wave = parse_log(p.name, p.read_text(encoding="utf-8", errors="replace"), p.stat().st_mtime)
        if not wave.finished:
            wave.pid = next((x["pid"] for x in procs if x.get("stdout") and Path(x["stdout"]) == p.resolve()), None)
            if wave.pid is None and len(procs) == 1 and not procs[0].get("stdout"):
                wave.pid = procs[0]["pid"]
        waves.append(wave)
    return waves


def render(sections: tuple[str, ...], ctx: sn.Context, logs: list[str] | None, since: float | None,
           proc: Path = Path("/proc")) -> tuple[list[str], dict]:
    """(the printed lines, {"waves": parsed logs, "procs": processes, "lines": {section: its printed lines}})."""
    procs = wave_processes(ctx.runner, proc) if {"procs", "waves"} & set(sections) else []
    parts: dict[str, list[str]] = {}
    data: dict = {}

    def run(name: str) -> list[str]:
        try:
            if name == "procs":
                data["procs"] = procs
                return proc_lines(procs)
            if name == "prs":
                return pr_lines(ctx)
            if name == "ecs":
                return ecs_lines(ctx)
            if name == "health":
                return health_lines(ctx)
        except Exception as exc:  # noqa: BLE001 - one broken section never hides the others
            return [clip(f"{name.upper()} not read: {type(exc).__name__}: {exc}")]
        return []

    others = [s for s in sections if s != "waves"]
    for name, lines in zip(others, sn.pmap(run, others, workers=4)):
        parts[name] = [sn.scrub(x) for x in lines]
    head = f"Ship status {ctx.now.astimezone().strftime('%d/%m %H:%M')} ({ctx.profile})"
    if "waves" in sections:
        waves = collect_waves(ctx, logs, since, procs)
        data["waves"] = [asdict(w) for w in waves]
        budget = MAX_LINES - 1 - sum(len(v) for v in parts.values())
        parts["waves"] = [sn.scrub(x) for x in wave_lines(waves, max(budget, 3))]
    lines = [head] + [x for s in sections for x in parts.get(s, [])]
    data["lines"] = {k: parts[k] for k in sections if k in parts}
    return lines, data


def main(argv: list[str] | None = None, runner: sn.Runner | None = None, fetch: sn.Fetch = sn.http_get,
         workspace: Path | None = None, proc: Path = Path("/proc")) -> int:
    """CLI. ``runner`` / ``fetch`` / ``workspace`` / ``proc`` are for the tests."""
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], allow_abbrev=False)
    ap.add_argument("--since", help="only logs written since this ISO time (local time when no zone)")
    ap.add_argument("--logs", nargs="+", help="ship log files or folders (default: ship-*.log of the newest "
                                              ".tmp-session/S<nnn>/)")
    ap.add_argument("--section", help=f"comma-separated subset of {','.join(SECTIONS)} (default all)")
    ap.add_argument("--json", action="store_true", help="print the data as JSON instead of the table")
    a = ap.parse_args(argv)
    sections = parse_sections(a.section)
    ctx = sn.Context(runner=runner, fetch=fetch, workspace=workspace, fetch_git=False)
    lines, data = render(sections, ctx, a.logs, parse_since(a.since), proc)
    if a.json:
        print(sn.scrub(json.dumps(data, indent=1, ensure_ascii=False, default=str)))
    else:
        print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
