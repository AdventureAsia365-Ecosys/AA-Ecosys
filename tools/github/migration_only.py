"""Check a migration-only PR before ship_open_prs.py opens it (GRD-18; lesson S310, skill/aa-lessons "PR migration-only").

S310 (two lanes): a migration-only PR (MIG-4: the contract files alone, applied on Dev before the code PR) held an
expand file and a settings seed; its CI went red on five checks (Settings Lint, key constant, portability, PII tag,
the classify replay's exit 14) and cost a queue round. An expand file ships WITH the code that uses it (its readiness
raise), and a settings seed ships with the code that reads it (the Settings Lint reads a seeded key without a reader as
a dead setting). This module runs before any push:

1. Is the PR migration-only? The lane result says so (`"migration_only": true` in its prs[] entry, or a pr_body line
   `applies: <owner>/<NNN>` as the lane brief asks), or its diff (origin/<base>...<branch>) holds migration files and
   nothing else but Markdown (the implementation note rides along). Otherwise nothing is checked.
2. The repo's own CI "Migration preflight" (`.github/scripts/migration_preflight.py`, AA-CIS-App, AA-Booking, AA-Partner)
   runs in the lane worktree with the env of its ci.yml job (OWNER, MIG_DIR, READINESS_FILE) and the AA-CIS-Infra tools
   at the job's INFRA_TOOLS_SHA (`--infra-tools`, from the workspace Infra clone through `git archive`; the commit is
   fetched when missing) plus the Infra main copy list (`--infra-copies`). A refusal of the preflight is a refusal here.
3. The classify replay (Infra `db/expand_check.py --classify`, the evidence behind CI's exit 14) runs when a replay
   PostgreSQL 15 + pgvector superuser DSN is given (`--classify-dsn` / AA_CLASSIFY_DSN; the replay needs pgvector, which
   the local PostgreSQL lacks, and docker is not always up), with every owner's origin/main migrations and the Infra
   copies, in number order. Without a DSN it is a warning: the header and the Infra lint decide, CI stays the authority.
4. Verdict per added migration file, printed (also with --dry-run): an expand file (header `-- migrate: expand`) is
   refused, naming the file; a settings seed (INSERT into the setting definitions of CIS or CRM) is refused, naming the
   file; a contract or destructive file is fine.

A repo with no migration preflight script (AA-TripPlanner-Web) gets the header and seed checks only, with a warning.
Read-only: git reads and archives, one `git fetch` of the pinned Infra commit and of Infra main, the preflight and the
replay as subprocesses. Stdlib only; every command goes through the ship Runner (the tests script it). Never prints a
DSN.
"""

from __future__ import annotations

import os
import re
import sys
import tarfile
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from ship_common import ROOT, Runner, local_checkout

PREFLIGHT_SCRIPT = ".github/scripts/migration_preflight.py"
CI_WORKFLOW = ".github/workflows/ci.yml"
MIGRATION_RE = re.compile(r"(^|/)migrations/(\d{3})_[^/]*\.sql$")
APPLIES_RE = re.compile(r"^\s*applies:\s*\S", re.IGNORECASE | re.MULTILINE)
DIRECTIVE_RE = re.compile(r"^\s*--\s*migrate:\s*(.+?)\s*$", re.IGNORECASE)
ENV_KEYS = ("OWNER", "MIG_DIR", "READINESS_FILE", "INFRA_TOOLS_SHA")
# Setting definitions read by each app's Settings Lint (a seeded key needs its reader in the same PR).
SETTINGS_SEED_RE = {
    "cis": re.compile(r"\binsert\s+into\s+(?:\"?shared\"?\s*\.\s*)?\"?setting_(?:definition|value)\b", re.IGNORECASE),
    "crm": re.compile(r"\binsert\s+into\s+(?:\"?crm\"?\s*\.\s*)?\"?setting_(?:definition|value)\b", re.IGNORECASE),
}
# Repos without a preflight script: their owner key and migrations folder.
NO_PREFLIGHT_OWNER = {"AA-TripPlanner-Web": ("tripplanner", "migrations")}
# Where each owner's migrations live on its main (the classify replay lays the Infra copies over them, as CI does).
OWNER_SOURCES = {"cis": ("AA-CIS-App", "api/migrations"), "booking": ("AA-Booking", "migrations"),
                 "tripplanner": ("AA-TripPlanner-Web", "migrations"), "crm": ("AA-Partner", "api/migrations")}
REPLAY_OWNERS = ("cis", "booking", "tripplanner", "crm")
INFRA_REPO = "AA-CIS-Infra"
PREFLIGHT_TIMEOUT = 600
CLASSIFY_TIMEOUT = 1800
TABLE_ROW_RE = re.compile(r"^\|\s*`([^`]+)`\s*\|\s*([^|]*)\|\s*([^|]*)\|\s*([^|]*)\|\s*([^|]*)\|\s*\*\*(\w+)\*\*\s*\|")


@dataclass
class Outcome:
    migration_only: bool = False
    why: str = ""
    problems: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    lines: list[str] = field(default_factory=list)  # the verdict, printed by the caller (dry run included)


# --- pure parts --------------------------------------------------------------------------------------------------


def migration_only_reason(p: dict, files: list[str]) -> str:
    """Why this PR counts as migration-only ('' when it does not)."""
    if p.get("migration_only") is True:
        return "the lane result marks it migration_only"
    if APPLIES_RE.search(str(p.get("pr_body") or "")):
        return "its body has an 'applies: <owner>/<NNN>' line"
    migs = [f for f in files if MIGRATION_RE.search(f)]
    if migs and all(MIGRATION_RE.search(f) or f.endswith(".md") for f in files):
        return "its diff holds only migration files (and notes)"
    return ""


def preflight_env(ci_text: str) -> dict[str, str]:
    """OWNER, MIG_DIR, READINESS_FILE and INFRA_TOOLS_SHA of the ci.yml job `migration-preflight` (the job's env block
    is the only place these four names are set; the job ends at the next two-space job key)."""
    out: dict[str, str] = {}
    inside = False
    for line in ci_text.splitlines():
        if re.match(r"^  migration-preflight:\s*$", line):
            inside = True
            continue
        if inside and re.match(r"^  [A-Za-z0-9_-]+:\s*$", line):
            break
        if inside:
            m = re.match(r"^\s+(" + "|".join(ENV_KEYS) + r"):\s*['\"]?([^'\"#\s]+)", line)
            if m and m.group(1) not in out:
                out[m.group(1)] = m.group(2)
    return out


def header_of(sql: str) -> str:
    """The leading `-- migrate:` block: destructive, expand or none (same reading as the preflight's header_of)."""
    flags = set()
    for line in sql.splitlines():
        s = line.strip()
        if s and not s.startswith("--"):
            break
        m = DIRECTIVE_RE.match(line)
        if m:
            flags.add(re.split(r"\s+--", m.group(1), maxsplit=1)[0].strip().lower())
    if "destructive" in flags:
        return "destructive"
    return "expand" if "expand" in flags else "none"


def parse_table(text: str) -> dict[str, dict]:
    """Rows of the preflight summary table: {file name: {header, lint, classify, class}}."""
    out: dict[str, dict] = {}
    for line in text.splitlines():
        m = TABLE_ROW_RE.match(line.strip())
        if m:
            out[m.group(1)] = {"header": m.group(3).strip(), "lint": m.group(4).strip(),
                               "classify": m.group(5).strip(), "class": m.group(6).strip()}
    return out


def preflight_errors(text: str) -> list[str]:
    prefix = "::error::Migration preflight: "
    return [line.strip()[len(prefix):] for line in text.splitlines() if line.strip().startswith(prefix)]


def verdict(owner: str, added: dict[str, str], table: dict[str, dict]) -> tuple[list[str], list[str]]:
    """(problems, lines) for the added migration files {path: sql} of a migration-only PR."""
    problems: list[str] = []
    lines: list[str] = []
    seed = SETTINGS_SEED_RE.get(owner)
    for path in sorted(added):
        sql, name = added[path], Path(path).name
        row = table.get(name, {})
        header = row.get("header") or header_of(sql)
        klass = row.get("class") or ("destructive" if header == "destructive" else
                                     "expand" if header == "expand" else "contract")
        evidence = f"header {header}, lint {row.get('lint') or 'not run'}, classify {row.get('classify') or 'not run'}"
        bad = []
        if header == "expand" or klass == "expand":
            bad.append(f"{path}: an expand file ({evidence}) in a migration-only PR: an expand file ships with the code "
                       f"that uses it (its readiness raise); the migration-only PR holds contract files only (MIG-4)")
        m = seed.search(sql) if seed else None
        if m:
            bad.append(f"{path}: a settings seed ('{m.group(0)}') in a migration-only PR: the Settings Lint reads a "
                       f"seeded key without its reader as a dead setting; ship the seed with the code that reads it")
        problems += bad
        lines.append(f"{path}: class {klass} ({evidence}): "
                     f"{'REFUSED in a migration-only PR' if bad else 'fine in a migration-only PR'}")
    return problems, lines


# --- I/O ---------------------------------------------------------------------------------------------------------


def _git(runner: Runner, cwd, *args: str, timeout: float = 120):
    return runner.run(["git", "-C", str(cwd), *args], timeout=timeout)


def _archive(runner: Runner, clone, ref: str, paths: list[str], dest: Path) -> str:
    """Extract <paths> of <ref> of a clone under dest; '' on success, else the reason."""
    tar = dest.parent / f".{dest.name}.tar"
    dest.parent.mkdir(parents=True, exist_ok=True)
    r = _git(runner, clone, "archive", "--format=tar", "-o", str(tar), ref, *paths, timeout=300)
    if not r.ok:
        return r.last_line() or f"git archive exit {r.rc}"
    dest.mkdir(parents=True, exist_ok=True)
    try:
        with tarfile.open(tar) as tf:
            tf.extractall(dest, filter="data")
    except (OSError, tarfile.TarError) as e:
        return f"cannot extract {tar.name}: {e}"
    finally:
        tar.unlink(missing_ok=True)
    return ""


def _have_commit(runner: Runner, clone, sha: str) -> bool:
    if _git(runner, clone, "cat-file", "-e", f"{sha}^{{commit}}").ok:
        return True
    _git(runner, clone, "fetch", "-q", "origin", sha, timeout=300)
    return _git(runner, clone, "cat-file", "-e", f"{sha}^{{commit}}").ok


def infra_inputs(runner: Runner, infra, sha: str, tmp: Path) -> tuple[Path | None, Path | None, str]:
    """(tools dir at the pinned sha, Infra main db/migrations dir, problem)."""
    if not (Path(infra) / ".git").exists():
        return None, None, f"no AA-CIS-Infra clone at {infra} for the pinned tools"
    if not _have_commit(runner, infra, sha):
        return None, None, f"AA-CIS-Infra commit {sha[:12]} (INFRA_TOOLS_SHA of ci.yml) not found, even after a fetch"
    why = _archive(runner, infra, sha, ["db"], tmp / "infra-tools")
    if why:
        return None, None, f"cannot read the AA-CIS-Infra tools at {sha[:12]}: {why}"
    _git(runner, infra, "fetch", "-q", "origin", "+refs/heads/main:refs/remotes/origin/main", timeout=300)
    why = _archive(runner, infra, "origin/main", ["db/migrations"], tmp / "infra-main")
    if why:
        return None, None, f"cannot read the AA-CIS-Infra main copy list: {why}"
    return tmp / "infra-tools", tmp / "infra-main" / "db" / "migrations", ""


def classify_replay(runner: Runner, *, wt: str, br: str, owner: str, mig_dir: str, names: list[str], tools: Path,
                    copies_root: Path, dsn: str, tmp: Path, python: str, clone_of=local_checkout) -> tuple[str, int | None,
                                                                                                         str]:
    """Run Infra db/expand_check.py --classify on a throw-away replay database. (json path, exit status, problem)."""
    args = [python, str(tools / "db" / "expand_check.py"), "--classify", "--source", f"roles={copies_root / 'roles'}"]
    for o in REPLAY_OWNERS:
        dest = tmp / "replay" / o
        if o == owner:
            why = _archive(runner, wt, br, [mig_dir], dest)
            src = dest / mig_dir
        else:
            repo, folder = OWNER_SOURCES[o]
            co = clone_of(repo)
            why = _archive(runner, co, "origin/main", [folder], dest) if (Path(co) / ".git").exists() else \
                f"no local clone of {repo}"
            src = dest / folder
            if not why and (copies_root / o).is_dir():
                for f in (copies_root / o).glob("*.sql"):  # the Infra copies laid over the owner's main
                    (src / f.name).write_bytes(f.read_bytes())
        if why:
            return "", None, f"classify replay: cannot gather the {o} migrations ({why})"
        args += ["--source", f"{o}={src}"]
    out = tmp / "classify.json"
    args += ["--files", *[f"{owner}/{n}" for n in names], "--admin-dsn", dsn, "--out", str(out)]
    r = runner.run(args, timeout=CLASSIFY_TIMEOUT)
    if r.rc not in (0, 14) and not out.is_file():
        return "", r.rc, f"classify replay failed (exit {r.rc}): {r.last_line()}"
    return str(out), r.rc, ""


def check(runner: Runner, p: dict, wt: str, br: str, ref: str, *, repo: str, classify_dsn: str = "",
          infra=None, python: str | None = None, clone_of=local_checkout) -> Outcome:
    """The GRD-18 check of one prs[] entry (see the module docstring)."""
    out = Outcome()
    d = _git(runner, wt, "-c", "core.quotePath=false", "diff", "--name-only", "--no-renames", f"{ref}...{br}")
    files = [x.strip() for x in d.out.splitlines() if x.strip()] if d.ok else []
    out.why = migration_only_reason(p, files)
    if not out.why:
        return out
    out.migration_only = True
    a = _git(runner, wt, "-c", "core.quotePath=false", "diff", "--name-only", "--no-renames", "--diff-filter=A",
             f"{ref}...{br}")
    added_paths = [x.strip() for x in a.out.splitlines() if MIGRATION_RE.search(x.strip())]
    if not added_paths:
        out.problems.append(f"migration-only ({out.why}) but the branch adds no migration file")
        return out
    added = {path: _git(runner, wt, "show", f"{br}:{path}").out for path in added_paths}
    table: dict[str, dict] = {}
    has_script = _git(runner, wt, "cat-file", "-e", f"{br}:{PREFLIGHT_SCRIPT}").ok
    if repo in NO_PREFLIGHT_OWNER or not has_script:
        owner = NO_PREFLIGHT_OWNER.get(repo, ("", ""))[0]
        out.warnings.append(f"{repo} has no {PREFLIGHT_SCRIPT}: header and settings-seed checks only")
    else:
        env = preflight_env(_git(runner, wt, "show", f"{br}:{CI_WORKFLOW}").out)
        missing = [k for k in ENV_KEYS if k not in env]
        if missing:
            out.problems.append(f"cannot read {', '.join(missing)} of the migration-preflight job in {CI_WORKFLOW}")
            return out
        owner = env["OWNER"]
        table = _run_preflight(runner, out, wt=wt, br=br, ref=ref, env=env, names=[Path(x).name for x in added_paths],
                               classify_dsn=classify_dsn, infra=infra, python=python or sys.executable,
                               clone_of=clone_of)
    problems, lines = verdict(owner, added, table)
    out.problems += problems
    out.lines += lines
    return out


def _run_preflight(runner: Runner, out: Outcome, *, wt: str, br: str, ref: str, env: dict, names: list[str],
                   classify_dsn: str, infra, python: str, clone_of) -> dict[str, dict]:
    head = _git(runner, wt, "rev-parse", "HEAD").out.strip()
    if not head or head != _git(runner, wt, "rev-parse", f"refs/heads/{br}").out.strip():
        out.problems.append(f"{wt} is not at {br}: the migration preflight reads the working tree")
        return {}
    base = _git(runner, wt, "merge-base", ref, br).out.strip()
    if not base:
        out.problems.append(f"no merge base of {br} and {ref} for the migration preflight")
        return {}
    infra = infra if infra is not None else (ROOT / "infra" / INFRA_REPO)
    with tempfile.TemporaryDirectory(prefix="mig-only-") as name:
        tmp = Path(name)
        tools, copies_root, why = infra_inputs(runner, infra, env["INFRA_TOOLS_SHA"], tmp)
        if why:
            out.problems.append(f"migration preflight not run: {why}")
            return {}
        args = [python, PREFLIGHT_SCRIPT, "--app", env["OWNER"], "--migrations-dir", env["MIG_DIR"],
                "--readiness-file", env["READINESS_FILE"], "--base", base, "--infra-tools", str(tools),
                "--infra-copies", str(copies_root / env["OWNER"]), "--summary", os.devnull]
        dsn = classify_dsn or os.environ.get("AA_CLASSIFY_DSN", "")
        if dsn:
            cj, status, why = classify_replay(runner, wt=wt, br=br, owner=env["OWNER"], mig_dir=env["MIG_DIR"],
                                              names=names, tools=tools, copies_root=copies_root, dsn=dsn, tmp=tmp,
                                              python=os.environ.get("AA_CLASSIFY_PYTHON") or python,
                                              clone_of=clone_of)
            if why:
                out.problems.append(why)
                return {}
            args += ["--classify-json", cj, "--classify-status", str(status)]
            out.lines.append(f"classify replay: exit {status}")
        else:
            out.warnings.append("classify replay not run (no replay database: --classify-dsn or AA_CLASSIFY_DSN, a "
                                "PostgreSQL 15 + pgvector superuser DSN); the header and the Infra lint decide here, "
                                "CI's classify stays the authority")
        r = runner.run(["bash", "-c", 'cd -- "$1" && shift && exec "$@"', "migration-preflight", wt, *args],
                       timeout=PREFLIGHT_TIMEOUT)
    text = r.out + "\n" + r.err
    if r.rc == 1:
        errs = preflight_errors(text) or [r.last_line()]
        out.problems += [f"migration preflight: {e}" for e in errs]
    elif not r.ok:
        out.problems.append(f"migration preflight failed (exit {r.rc}): {r.last_line()}")
    else:
        out.lines.append(f"migration preflight ({env['OWNER']}, Infra tools {env['INFRA_TOOLS_SHA'][:12]}): passed")
    return parse_table(text)
