#!/usr/bin/env python3
"""Tour change guard (AA-1428): after tour data changed, the data derived from tours is checked before work is closed.

A tour feeds atoms, segments, scores, routes, places, photos, the catalogue, TripPlanner, Booking, the CRM and the
agencies' own copies. "Published" is not the end of a rewrite, a repair or an import: this hook keeps the check owed.

PostToolUse / PostToolUseFailure, Bash   A command that changed tour data (tour_change_patterns.py: the ECS exec
    wrapper or a DB Migrate run-script with a write switch, a staff route called by curl, node or python) is recorded
    in <main checkout>/.tmp-session/tour-sync/pending.json and one line names the data to check. A failed or cut
    command counts too: it may have written half of its tours. Dry runs and reads record nothing.
PreToolUse   While a recorded change has no passing check newer than it (tools/tour-sync/check.py), refused:
    - Bash that closes a rerun wave (`/waves/<id>/close`: curl, a helper run with `close`, a script around them);
    - Linear save_issue that sets an issue the change names to Done. Another issue passes.
    Always refused: writing the state files by hand (Edit, Write, a redirect, cp, a script).
Stop   stop_dispatch.py calls stop_text(): one reminder per change and session; none while the change waits for running
    jobs until a date (`check.py wait`), and never when `stop_hook_active` is set.
A waiver the tech lead made in their own terminal (waiver.json) lets a step through and its reason is printed.

How it reads a command: the shell lexer of shell_guard_core.py; a script is read from disk (a file this same command
writes is read from the command), through shell wrappers and scripts that start other scripts, 3 levels deep.
Static reading, so a heuristic. Not seen: a click in a browser, a route that only an imported module names, a command
built at run time. It is for the agent that forgets; a gate in the CIS wave close route would be the exact one.

Failure: any error lets the call through with a line on stderr. Test: python3 .claude/hooks/test_tour_change_guard.py
"""

from __future__ import annotations

import json
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "tools" / "tour-sync"))
import tour_change_patterns as pat  # noqa: E402
import tour_state  # noqa: E402

CHECK = "python3 tools/tour-sync/check.py"
MAX_DEPTH = 3
MAX_SCRIPT_BYTES = 1_000_000
# Cheap first look: only these can run a script or a request, so most commands never load the lexer.
RUNNER = re.compile(r"\b(?:node|tsx|bun|deno|python[\d.]*|bash|sh|zsh|source|curl|wget|gh)\b|"
                    r"\.(?:sh|bash|py|[cm]?js)\b")
NODE = frozenset({"node", "tsx", "bun", "deno"})
VALUE_OPTS = frozenset({"-r", "--require", "--import", "--loader", "-X", "-W"})
INLINE_OPTS = frozenset({"-e", "--eval", "-p", "--print", "-c", "-"})
SCRIPT_PATH = re.compile(r"[\w.~/-]+\.(?:[cm]?js|py|sh|bash)\b")
SPAWNS = re.compile(r"\b(?:subprocess|child_process|execFile\w*|execSync|spawn\w*|os\.system|Popen)\b")
# What code typed in a command needs to reach a route. Per language: a python program that writes a .cjs helper holds
# the helper's `fetch` and `require` as text and calls nothing.
PY_NETWORK = re.compile(r"\b(?:import|from)\s+(?:requests|httpx|urllib|http\.client|aiohttp|playwright)\b")
JS_NETWORK = re.compile(r"\b(?:fetch|axios|require|import)\b")
LOCAL_HOST = re.compile(r"\b(?:localhost|127\.0\.0\.1)\b")
DEV_HOST = re.compile(r"lumiguides|/api/admin")


@dataclass
class Run:
    """One program a command runs, with the text that says what it does."""

    via: str  # ecsx | db-migrate | curl | script (a node or python file) | inline (code typed in the command)
    prog: str
    name: str = ""  # the script's file name
    args: list[str] = field(default_factory=list)
    code: str = ""
    service: str = ""

    def flag(self) -> str:
        return next((a for a in self.args if pat.WRITE_ARG.fullmatch(a)), "")

    def live(self) -> bool:
        """The run writes: it has a write switch, or its script knows no such switch and is not asked only to look."""
        if self.via in ("curl", "inline") or self.flag():
            return True
        own_switch = pat.READS_INPUT.search(self.code) and pat.HAS_SWITCH.search(self.code)
        return bool(self.code) and not own_switch and not any(pat.READ_ARG.fullmatch(a) for a in self.args)

    def label(self) -> str:
        """Names only: never a tour id, a URL or a value from the command."""
        return " ".join(x for x in (self.prog, self.name, self.flag()) if x)


# --- reading a command --------------------------------------------------------------------------------------------


def _main_root() -> Path:
    return tour_state.state_dir().parents[1]


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace") if path.stat().st_size <= MAX_SCRIPT_BYTES else ""
    except OSError:
        return ""


def _strip_comments(text: str) -> str:
    return "\n".join(x for x in text.splitlines() if not x.lstrip().startswith(("#", "//", "*", "/*")))


def _find(p: str, here: Path) -> Path | None:
    """The file a script word names: from the directory `cd` moved to, else from the main checkout."""
    p = os.path.expanduser(p)
    bases = [Path("/")] if p.startswith("/") else [here, _main_root()]
    return next((b / p for b in bases if (b / p).is_file()), None)


def _expand(word: str, env: dict[str, str], params: list[str]) -> list[str]:
    """The words a shell word stands for, with the variables this text sets and the wrapper's own parameters."""
    if word in ("$@", "$*"):
        return params

    def value(m: re.Match) -> str:
        n = m.group(1)
        if n.isdigit():
            return params[int(n) - 1] if 0 < int(n) <= len(params) else m.group(0)
        return env.get(n, m.group(0))

    return re.sub(r"\$\{?(\w+)\}?", value, word).split() or [word]


def _script_arg(args: list[str]) -> tuple[str, list[str]]:
    """(the script file of a node / python call, the arguments after it); ("-", ...) for code typed in the command and
    ("", []) when no file runs (`python3 -m pytest`, `node --test`)."""
    a = list(args)
    while a and a[0].startswith("-"):
        if a[0] in INLINE_OPTS:
            return "-", a[1:]
        if a[0] in ("-m", "--test", "--check", "--version"):
            return "", []
        a = a[2:] if a[0] in VALUE_OPTS else a[1:]
    if not a or a[0].startswith("<<"):
        return "-", []
    return a[0], a[1:]


def runs(cmd: str, cwd: Path, params: list[str] | None = None, depth: int = 0) -> list[Run]:
    """Every program run the command (and the shell scripts it runs) starts that can change a tour."""
    import aa_shell_guard as guard  # the lexer plus this workspace's `wrapper -- command` tools

    core, out = guard.core, []
    for t in guard.texts_of(cmd):
        here, env = cwd, {}
        for words in core.simple_commands(t.skeleton):
            words = [x for w in words for x in _expand(w, env, params or [])]
            lead = []
            for w in words:
                if not re.fullmatch(r"[A-Za-z_]\w*=\S*", w):
                    break
                lead.append(w)
            env.update(w.split("=", 1) for w in lead)
            if len(lead) == len(words):
                continue
            prog, args = core.program(words)
            if prog in core.DIR_CHANGERS:
                moved = core._move(here, prog, args)
                # unknown (`cd "$X"`), or a relative `cd` the shell has already done when PostToolUse runs
                here = moved if moved.is_dir() else cwd
                continue
            if params and '""' in args:  # "$@" in a wrapper script: the lexer blanks quoted text
                args = args + params
            found = _run_of(prog, args, lead, t.raw, here, words, guard)
            if isinstance(found, Path):
                if depth < MAX_DEPTH:
                    out += runs(_read(found), here, args, depth + 1)
            elif found:
                out.append(found)
                if depth < MAX_DEPTH and found.via == "script" and found.live() and SPAWNS.search(found.code):
                    out += _started(found, here, depth + 1)
    return out


def _run_of(prog: str, args: list[str], lead: list[str], raw: str, here: Path, words: list[str], guard):
    """A Run, or the path of a shell script whose text is read next, or None."""
    if prog == "ecsx.sh":
        if not args or args[0] == "--resume":
            return None
        service = next((w.split("=", 1)[1] for w in lead if w.startswith("ECSX_SERVICE=")), "")
        return _file_run("ecsx", "ecsx", args[0], args[1:], raw, here, service)
    if prog == "gh" and args[:2] == ["workflow", "run"] and "db-migrate" in raw and "run-script" in raw:
        m = re.search(r"script=['\"]?([\w./-]+\.py)", raw)
        flags = [x for x in re.split(r"[\s'\"=]+", raw) if x.startswith("--")] + re.findall(r"\b\w+=\w+", raw)
        infra = _main_root() / "infra" / "AA-CIS-Infra"
        return _file_run("db-migrate", "db-migrate run-script", m.group(1), flags, raw, infra) if m else None
    if prog in ("curl", "wget"):
        return Run("curl", "curl", code=raw)
    if prog in NODE or re.fullmatch(r"python[\d.]*", prog):
        script, rest = _script_arg(args)
        if script == "-":
            return Run("inline", prog, code=raw, args=rest)
        kind = "node" if prog in NODE else "python"
        return _file_run("script", kind, script, rest + lead, raw, here) if script else None
    for p in guard._script_words(words):  # bash x.sh, source x.sh, ./x.sh, ./x.py
        path = _find(p, here)
        if path and path.suffix == ".py":
            return _file_run("script", "python", p, args + lead, raw, here)
        if path:
            return path
    return None


def _file_run(via: str, prog: str, script: str, args: list[str], raw: str, here: Path, service: str = "") -> Run:
    """The run of one script file. A path held in a quoted or unreadable variable: the first script path the command
    names; a file that is not there (this command writes it, or it is gone): the command's own text."""
    if not SCRIPT_PATH.fullmatch(script):
        script = next((p for p in SCRIPT_PATH.findall(raw) if not p.endswith("ecsx.sh")), "")
    path = _find(script, here) if script else None
    return Run(via, prog, os.path.basename(script), args, _read(path) if path else raw, service)


def _started(parent: Run, here: Path, depth: int) -> list[Run]:
    """The scripts a node / python script starts itself; every switch its text names may reach them."""
    flags = re.findall(r"(?<=['\"\s\[])(?:--[a-z][\w-]*|\w+=\w+|close)(?=['\"\s\],])", parent.code)
    out = []
    for p in dict.fromkeys(SCRIPT_PATH.findall(parent.code)):
        path = _find(p, here)
        if not path or path.name in (parent.name, "ecsx.sh"):
            continue
        if path.suffix in (".sh", ".bash"):
            out += runs(_read(path), here, flags, depth)
        else:
            out.append(Run("script", "node" if "js" in path.suffix else "python", path.name, flags, _read(path)))
    return out


# --- what a run does ----------------------------------------------------------------------------------------------


def _called(code: str, methods: str, path: str) -> bool:
    """`code` calls the route `path` with one of `methods` (it does not only name it): 'POST', '/x' | .post(url/x) |
    fetch('/x', {method: 'POST'}) | curl -X POST .../x | curl -d ... /x."""
    if not re.search(path, code):  # most texts name no tour route: stop before the slower search
        return False
    option = rf"(?:-X|--request)[\s=]*['\"]?(?:{methods})\b"
    if "POST" in methods:
        option += r"|(?<!\S)(?:-d|--data[\w-]*|--json)\b"
    verb = rf"(?:['\"`](?:{methods})['\"`]|\.(?:{methods.lower()})\s*\(|{option})"
    after = rf"(?:method['\"]?\s*[:=]\s*['\"](?:{methods})|{option})"
    near = r"(?:[^\n;]|\\\n){0,240}?"
    return bool(re.search(verb + near + path, code) or re.search(path + near + after, code))


def _request_code(run: Run) -> str:
    """The text in which a run may call a Dev staff route; "" for one that only reaches this machine or is a test."""
    code = _strip_comments(run.code)
    if run.via == "curl":
        code = "\n".join(re.findall(r"\b(?:curl|wget)\b(?:[^\n|\\]|\\\n|\\.)*", code))
    if run.name.startswith("test_") or ".test." in run.name or ".spec." in run.name:
        return ""
    if run.via == "inline" and not (JS_NETWORK if run.prog in NODE else PY_NETWORK).search(code):
        return ""
    return "" if LOCAL_HOST.search(code) and not DEV_HOST.search(code) else code


def change_of(run: Run) -> tuple[str, tuple[str, ...], str] | None:
    """(kind, data to check, label) when the run changes tour data."""
    if not run.live():
        return None
    if run.via in ("ecsx", "db-migrate"):
        code = _strip_comments(run.code)
        row = next((r for r in pat.CODE if re.search(r.pattern, code)), None)
        if row:
            return row.kind, row.datasets, run.label()
        words = re.split(r"[^a-z]+", run.name.lower())
        kind = next((pat.NAME_WORDS[w] for w in words if w in pat.NAME_WORDS), None)
        if kind and run.flag() and not run.service.startswith(("aa-booking", "aa-crm")):
            return kind, pat.KIND_DATASETS[kind], run.label()
        return None
    code = _request_code(run)
    for r in pat.ROUTES:
        if code and _called(code, r.methods, r.path):
            if r.dry_default and not run.flag() and not re.search(r"dry_?run['\"]?\s*[:=]\s*[Ff]alse", code):
                continue
            return r.kind, r.datasets, run.label() if run.name else f"{run.prog} {r.example.replace('$', '')}"
    return None


def closes_wave(run: Run) -> bool:
    code = _request_code(run)
    if not _called(code, "POST", pat.WAVE_CLOSE):
        return False
    if run.via == "script" and re.search(r"['\"]close['\"]", code):  # a helper with a close mode: only that mode closes
        return "close" in run.args or any("$" in a or a == '""' for a in run.args)
    return run.live()


def issues_of(cmd: str, found: list[Run]) -> list[str]:
    """Issue numbers of a change: the command's own paths (`aa1428/`), then the head of each script (`AA-1428`)."""
    nums = re.findall(r"(?i)(?<![a-z0-9])aa-?(\d{3,4})(?!\d)", cmd)
    for r in found:
        nums += re.findall(r"\bAA-(\d{3,4})\b", r.code[:1500])
    return [f"AA-{n}" for n in dict.fromkeys(nums)]


# --- the state files ----------------------------------------------------------------------------------------------

STATE_FILE = re.compile(r"tour-sync/(?:pending|last-check|plan|waiver)\.json|\.tmp-session/tour-sync(?![\w-])")
READERS = frozenset({"cat", "head", "tail", "less", "more", "jq", "ls", "stat", "wc", "grep", "egrep", "rg", "diff",
                     "cmp", "file", "test", "[", "[[", "echo", "printf", "git", "du", "awk", "sed", "find", "sha256sum",
                     "mkdir", "for", "date", "cut", "sort", "column"})
IN_PLACE = re.compile(r"-i\S*|--in-place\S*|-delete|-exec\w*")
CODE_WRITES = re.compile(r"open\([^)\n]*['\"][wax]\+?b?['\"]|\.write_(?:text|bytes)\(|json\.dump\(|\bunlink|"
                         r"os\.(?:remove|replace|rename)|\bshutil\.|writeFile|appendFile|rmSync|renameSync|copyFile")
STATE_REFUSED = (f"BLOCKED by tour_change_guard: the files of .tmp-session/tour-sync/ are written only by the hook and "
                 f"by `{CHECK}` (plan, record, wait, issue). Run the check instead of editing its result; reading with "
                 "cat or jq is fine. A waiver is the tech lead's, made in their own terminal. Nothing in this call "
                 "ran.")


def _is_state(word: str, here: Path) -> bool:
    if STATE_FILE.search(word):
        return True
    folder = str(tour_state.state_dir())
    path = os.path.normpath(os.path.join(here, os.path.expanduser(word)))
    return path == folder or path.startswith(folder + os.sep)


def _redirect_target(words: list[str], i: int) -> str | None:
    """The file word `i` redirects to (`>x`, `> x`, `2>>x`, `>|x`), or None."""
    m = re.match(r"(?:\d|&)?>{1,2}\|?(.*)", words[i])
    return (m.group(1) or "".join(words[i + 1:i + 2])) if m else None


def writes_state(cmd: str, cwd: Path, depth: int = 0) -> bool:
    """The command writes a state file by hand. Only session scripts are read, not the tools and tests of a repo."""
    if "tour-sync" not in cmd and "tour-sync" not in str(cwd) and not RUNNER.search(cmd):
        return False
    import aa_shell_guard as guard

    core = guard.core
    for t in guard.texts_of(cmd):
        here = cwd
        for words in core.simple_commands(t.skeleton):
            prog, args = core.program(words)
            if prog in core.DIR_CHANGERS:
                here = core._move(here, prog, args)
                continue
            targets = [_redirect_target(words, i) for i in range(len(words))]
            if any(x and _is_state(x, here) for x in targets):
                return True
            if prog in NODE or re.fullmatch(r"python[\d.]*", prog):
                if _script_arg(args)[0] == "-" and STATE_FILE.search(t.raw) and CODE_WRITES.search(t.raw):
                    return True
            elif not guard._script_words(words) and any(_is_state(a, here) for a in args if not a.startswith("-")):
                if prog not in READERS or any(IN_PLACE.fullmatch(a) for a in args):
                    return True
        if depth >= MAX_DEPTH:
            continue
        for path in [*guard._scripts_run(t, cwd), *guard._node_scripts_run(t, cwd)]:
            text = _read(path)
            if "tour-sync" not in text:
                continue
            if path.suffix in (".py", ".js", ".cjs", ".mjs"):
                if STATE_FILE.search(text) and CODE_WRITES.search(text):
                    return True
            elif writes_state(text, cwd, depth + 1):
                return True
    return False


# --- the three parts ----------------------------------------------------------------------------------------------


def _names(rows: list[dict]) -> str:
    shown = [f"{c['kind']}: {c.get('command') or '?'} (x{c.get('count', 1)}, {c['changed_at']})" for c in rows[-3:]]
    return "; ".join(shown) + (f"; +{len(rows) - 3} more" if len(rows) > 3 else "")


def record(cmd: str, cwd: Path) -> str | None:
    """After a command: record its tour changes; the one line for the agent, or None."""
    if not RUNNER.search(cmd):
        return None
    found = [(r, c) for r in runs(cmd, cwd) if (c := change_of(r))]
    if not found:
        return None
    issues = issues_of(cmd, [r for r, _ in found])
    kinds: list[str] = []
    data: list[str] = []
    held: set[str] = set()
    for label, (kind, datasets) in {c[2]: c[:2] for _, c in found}.items():
        held.update(tour_state.add_change(tour_state.state_dir(), kind, label, issues)["issues"])
        kinds += [kind] if kind not in kinds else []
        data += [d for d in datasets if d not in data]
    names = ", ".join(sorted(held)) or f"none named (add yours: {CHECK} issue AA-<n>)"
    return (f"Tour data changed ({', '.join(kinds)}). Still to check once its jobs have ended: {', '.join(data)}. "
            f"Run `{CHECK} plan`. Held from Done until it passes: {names}.")


def _held(step: str, rows: list[dict]) -> tuple[str | None, str | None]:
    """(refusal, note) for a step that needs a passing check."""
    reason = tour_state.waiver(tour_state.state_dir(), rows)
    if reason:
        return None, f"Tour sync check waived by the tech lead for this step: {reason}"
    return (f"BLOCKED by tour_change_guard: {step} while tour data changed and no passing sync check is newer "
            f"[{_names(rows)}]. Run `{CHECK} plan`, run the commands it prints one by one, then `{CHECK} record`; "
            "repair what fails. Jobs still running: wait for them first. Nothing in this call ran."), None


def before(data: dict) -> tuple[str | None, str | None]:
    """PreToolUse: (refusal, note)."""
    tool, ti = str(data.get("tool_name") or ""), data.get("tool_input") or {}
    if not isinstance(ti, dict):
        return None, None
    cwd = Path(str(data.get("cwd") or tour_state.CHECKOUT))
    if tool in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
        path = str(ti.get("file_path") or ti.get("notebook_path") or "")
        real = os.path.realpath(os.path.join(cwd, os.path.expanduser(path)))
        folder = os.path.realpath(tour_state.state_dir())
        return (STATE_REFUSED if path and real.startswith(folder + os.sep) else None), None
    if tool.endswith("__save_issue"):
        return _before_done(ti)
    cmd = ti.get("command")
    if tool != "Bash" or not isinstance(cmd, str):
        return None, None
    if writes_state(cmd, cwd):
        return STATE_REFUSED, None
    found = runs(cmd, cwd) if RUNNER.search(cmd) else []
    closers = [r for r in found if closes_wave(r)]
    if not closers:
        return None, None
    rows = tour_state.owed(tour_state.state_dir())
    if rows:
        return _held("closing a rerun wave", rows)
    if any(change_of(r) for r in found if r not in closers):
        return ("BLOCKED by tour_change_guard: this command changes tours and closes the wave in one call, so no sync "
                f"check can run in between. Run the change alone, then `{CHECK} plan` and `{CHECK} record`, then "
                "close. Nothing in this call ran."), None
    return None, None


def _before_done(ti: dict) -> tuple[str | None, str | None]:
    state, raw = str(ti.get("state") or "").strip(), str(ti.get("id") or "")
    state_id = bool(re.fullmatch(r"[0-9a-fA-F-]{32,36}", state))  # an internal id does not say which state it is
    if not raw or (state.lower() not in ("done", "completed") and not state_id):
        return None, None
    rows = [c for c in tour_state.owed(tour_state.state_dir()) if c.get("issues")]
    m = re.search(r"(?i)\bAA-\d+\b", raw)
    issue = m.group(0).upper() if m else ""
    rows = [c for c in rows if not issue or issue in c["issues"]]
    if not rows:
        return None, None
    if state_id or not issue:
        waiting = ", ".join(sorted({i for c in rows for i in c["issues"]}))
        return (f"BLOCKED by tour_change_guard: tour changes of {waiting} wait for a sync check, and this call names "
                "the issue or the state by an internal id. Send the issue as AA-<n> and the state by its name."), None
    return _held(f"setting {issue} to Done", rows)


def stop_text(data: dict) -> tuple[str | None, str | None]:
    """For stop_dispatch.py: (the two-line reminder that refuses this stop once, or None; a note when waived)."""
    if data.get("hook_event_name", "Stop") != "Stop" or data.get("stop_hook_active"):
        return None, None
    rows = [c for c in tour_state.owed(tour_state.state_dir()) if not tour_state.waiting(c)]
    if not rows:
        return None, None
    import hookio  # tools/sync, put on the path by stop_dispatch.py

    state = hookio.load_state(data)
    keys = {c["id"]: f"tour-sync:{c['id']}:{c['changed_at']}:{(c.get('waiting') or {}).get('until', '')}" for c in rows}
    new = [c for c in rows if hookio.first_time(state, keys[c["id"]])]
    if not new:
        return None, None
    hookio.save_state(data, state)
    reason = tour_state.waiver(tour_state.state_dir(), new)
    if reason:
        return None, f"Tour sync check waived by the tech lead: {reason}"
    return (f"The tour sync check is still owed [{_names(new)}]: run `{CHECK} plan`, then its commands, then "
            f"`{CHECK} record`.\nJobs still running? `{CHECK} wait --until <date or time> --why \"<which jobs>\"`, "
            "then end the turn."), None


def main() -> int:
    try:
        data = json.loads(sys.stdin.read())
        if not isinstance(data, dict):
            return 0
        event = str(data.get("hook_event_name") or "PreToolUse")
        if event == "PreToolUse":
            refusal, note = before(data)
            if refusal:
                print(refusal, file=sys.stderr)
                return 2
            if note:
                print(json.dumps({"systemMessage": note}))
        elif data.get("tool_name") == "Bash":
            cmd = (data.get("tool_input") or {}).get("command")
            line = record(cmd, Path(str(data.get("cwd") or tour_state.CHECKOUT))) if isinstance(cmd, str) else None
            if line:
                print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": line}}))
    except Exception as e:  # noqa: BLE001 - a hook bug never blocks work; CI runs the tests
        print(f"tour_change_guard: {type(e).__name__}: {e} (call allowed)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
