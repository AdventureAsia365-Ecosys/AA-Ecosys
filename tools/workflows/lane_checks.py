#!/usr/bin/env python3
"""One call for the end-of-lane checks of one or more worktrees (AA-1425 slice D, S313).

    python3 tools/workflows/lane_checks.py <worktree> [<worktree> ...] [--json] [--integration] [--only a,b]

A lane used to end with 6-10 separate commands (pre-push, gitleaks, change guard, doc impact, catalogue surface,
migration preflight) whose whole output went into its context. This runs them all and prints ONE line per check:

    s313-l15-x-root  AA-Ecosys  gitleaks        PASS  no leak in 2 commit(s) (gitleaks 8.30.1)  [0.4 s]

The raw output of each check goes to <workspace>/.tmp-session/lane-checks/<worktree name>/<check>.log (the line
names it on a FAIL / WARN). Exit 1 when any check FAILs, else 0. --json prints the same results as one JSON object.

Repo detection: the worktree's origin URL (…/<Repo>.git), else the name of its main checkout. Known repos: AA-Ecosys
(root, base origin/master), AA-CIS-App, AA-Booking, AA-Partner, AA-TripPlanner-Web, AA-CIS-Infra, AA-Website (base
origin/main). The script never fetches: run `git fetch` first when the base may be stale (the `base` check WARNs).

Checks (status PASS / FAIL / SKIP; WARN = a warn-only check that found something, never a failure):

  prepush     scripts/pre-push.sh in its default fast mode (what the git hook runs at push; --integration adds
              a first run with `--integration` for AA-CIS-App, which runs only the integration files and writes the
              stamp its push hook requires). HEAVY: the pre-push runs
              of all worktrees go one at a time (RAM-1, S309: the ~10 GB machine ran out of memory with parallel
              suites), across processes too: a heavy check holds <out-dir>/.heavy.lock (fcntl), so two lanes that
              call lane_checks at once queue (the wait shows in the reason). With the lock held it applies the shell
              guard's RAM-1 rule (.claude/hooks/shell_guard_core.py: MemAvailable floor, busy floor with
              MAX_HEAVY_PROCS heavy processes running) and FAILs with the heavy pids instead of starting when memory
              is short (GUARD_RAM_OVERRIDE=1 overrides, logged like the hook).
              A FAIL whose log ends in an install step (pip / npm / pip-audit) is run once more (lesson S296).
              AA-CIS-App also runs `.github/scripts/code_health.py check --kind <kinds> --base origin/main` with the
              CIS venv's bin first on PATH and no --allow-missing-tools (GRD-29, S317 l11 / l12: the fast pre-push
              skips a missing ruff, so lane_checks passed and the push hook blocked); its output goes to
              code-health.log. The kinds follow the CIS pre-push (do_code_health): python,files always, typescript
              only when the diff touches frontend/ or the code-health files (.github/code-health*,
              .github/scripts/code_health*). Then a missing frontend/node_modules FAILs with the install hint (CI
              lints it); a backend-only lane needs no node_modules.
  gitleaks    gitleaks git --log-opts=origin/<default>..HEAD [--config .gitleaks.toml] --redact, the binary picked by
              tools/github/gitleaks_resolve.py (the CI pin 8.30.1 first). No working binary = FAIL (CI runs it).
  change-guard  tools/sync/change_guard.py check --json. Findings FAIL in AA-CIS-App, AA-Booking, AA-Partner and
              AA-TripPlanner-Web (CI blocks there, AA-1136) and WARN elsewhere.
  doc-impact  tools/docs/doc_impact.py check --base origin/<default> --required: OPEN pages = WARN (warn only,
              AA-1132), except an open entry marked `required` (AA-1282, route control): FAIL in the root (its docs
              lint blocks) and WARN in an app (its Docs impact job fails unless the PR body carries a
              `Docs-impact: <root PR link>` line, which this run cannot see).
  catalogue   tools/catalogue/surface.py check, only for the root and the four app repos with a catalogue surface.
              Runs once per call over an apps root (under the log folder) holding each app worktree of this call
              (a symlink) and, for the other apps, what the tool reads of their origin/main (git archive; a main
              checkout's working tree is often behind). A stale snapshot = FAIL (the scheduled Catalogue run goes red,
              S291). On the root worktree it also runs what the Catalogue workflow runs on a root PR: the tools/catalogue
              unittests (test_committed_catalogue_passes included) and `catalogue.py check` (GRD-27, S317 root #1375: a
              new docs/contracts/ page without its integrations.yaml entry passed the surface check).
  ci-parity   the CI suites the fast pre-push misses (lane_parity.py + lane_parity.json, S315 lessons): for AA-CIS-App
              every `node --test` line of its workflows and the unit tests that read frontend/ when frontend/ changed,
              and the integration files naming a route of a changed router file (run on a throwaway Postgres with
              --integration, else WARN); for AA-Booking the repo-wide scanner tests when backend/ changed and a
              layout-mock fixture for each new page GET path; for AA-Booking and AA-Partner the WHOLE integration
              suite when the diff touches the auth package or a role / capability file (GRD-24, S316 l3: CI went red
              on 10 integration tests the lane never touched): without --integration that suite is a FAIL naming the
              flag. GRD-30 (S317 l11, S229): every unit / integration test file importing a changed test module or
              helper, or an app module whose diff changes a `def` line (and naming that function), for AA-CIS-App,
              AA-Booking and AA-Partner; integration files FAIL without --integration. GRD-31: a changed frontend test
              (all four app repos) with fixed-date fixtures that reads the real clock without pinning it FAILs.
              HEAVY like prepush. SKIP when the diff touches none.
  base        warn only (GRD-32, S317 l8 / l12): WARN when origin/<default> is behind the remote (git ls-remote
              origin) or the branch's merge-base is behind origin/<default> (a review on an old base lists other PRs'
              files as changes; a branch cut from an old main looks like it deletes them). Remote unreadable = SKIP.
  migration-preflight  .github/scripts/migration_preflight.py with --infra-tools (the workspace's AA-CIS-Infra
              checkout), only when the branch changes the migrations folder or the readiness file named in the repo's
              ci.yml migration-preflight job; SKIP otherwise.

Every child runs with the AWS config hidden (no profile, no credentials file, no instance metadata) and without git's
repo-local variables, so a check never reaches AWS and never writes into another checkout. Python stdlib only.
Test: python3 tools/workflows/test_lane_checks.py
"""

from __future__ import annotations

import argparse
import contextlib
import fcntl
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lane_parity  # noqa: E402

CODE_ROOT = Path(__file__).resolve().parents[2]

CHECKS = ("prepush", "ci-parity", "gitleaks", "change-guard", "doc-impact", "catalogue", "migration-preflight",
          "base")
HEAVY = {"prepush", "ci-parity"}
ROOT_REPO = "AA-Ecosys"
DEFAULT_BRANCH = {ROOT_REPO: "master"}  # every other repo: main
KNOWN_REPOS = (ROOT_REPO, "AA-CIS-App", "AA-Booking", "AA-Partner", "AA-TripPlanner-Web", "AA-CIS-Infra", "AA-Website")
APP_FOLDER = {"AA-CIS-App": "apps", "AA-Booking": "apps", "AA-Partner": "apps", "AA-TripPlanner-Web": "apps",
              "AA-Website": "apps", "AA-CIS-Infra": "infra"}
CHANGE_GUARD_BLOCKS = {"AA-CIS-App", "AA-Booking", "AA-Partner", "AA-TripPlanner-Web"}  # AA-1136, S302
CATALOGUE_APPS = ("AA-CIS-App", "AA-Booking", "AA-Partner", "AA-TripPlanner-Web")  # tools/catalogue/surface.py APPS
CATALOGUE_REPOS = {ROOT_REPO, *CATALOGUE_APPS}
# What tools/catalogue/surface.py reads of each app; an app not in this call is read from its origin/main (git archive),
# not from its main checkout's working tree, which is often behind (S313: a stale checkout showed false drift).
CATALOGUE_PATHS = {"AA-CIS-App": ("frontend/app", "api/routers", "shared/settings/compiled_defaults.json",
                                  "api/migrations"),
                   "AA-Booking": ("frontend/app", "backend/app/routers", "backend/app/pricing/policy_params.py"),
                   "AA-Partner": ("web/app", "api/app/routers", "api/app/platform_settings/compiled_defaults.json"),
                   "AA-TripPlanner-Web": ("frontend/app", "backend")}
INFRA = "AA-CIS-Infra"
# Fallback when a repo's ci.yml cannot be read: owner, migrations folder, readiness file (the migration-preflight env).
PREFLIGHT_FALLBACK = {"AA-CIS-App": ("cis", "api/migrations", "api/core/readiness.py"),
                      "AA-Booking": ("booking", "migrations", "backend/app/db.py"),
                      "AA-Partner": ("crm", "api/migrations", "api/app/db.py")}
INSTALL_STEP = re.compile(r"pip install|pip-audit|npm ci|npm ERR|ECONNRESET|ETIMEDOUT|Could not install", re.I)
GIT_LOCAL_VARS = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY", "GIT_COMMON_DIR",
                  "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_PREFIX", "GIT_NAMESPACE", "GIT_CEILING_DIRECTORIES")
MISE_PINS = {"MISE_SHELLCHECK_VERSION": "0.10.0"}  # the CI pin; the mise shim has no global version (lesson S296)
PREPUSH_TIMEOUT_S = 1800
HEAVY_LOCK = ".heavy.lock"  # in the log folder: one heavy check at a time across lane_checks processes (RAM-1)
HEAVY_LOCK_POLL_S = 5.0
# The RAM-1 numbers live in the shell guard (guard settings of the developer machine); read them from there.
GUARD_CORE = Path(__file__).resolve().parents[2] / ".claude" / "hooks" / "shell_guard_core.py"
PROC = Path("/proc")
LIGHT_TIMEOUT_S = 300
CODE_HEALTH_REPOS = {"AA-CIS-App": ".venv"}  # repo -> its venv folder (worktree first, then the main checkout)
CODE_HEALTH_KINDS = "python,files"  # always; typescript joins when the diff touches CODE_HEALTH_TS_PATHS
CODE_HEALTH_TS_PATHS = ("frontend/", ".github/code-health", ".github/scripts/code_health")  # = CIS pre-push
LS_REMOTE_TIMEOUT_S = 30
REASON_MAX = 160


@dataclass
class Result:
    worktree: str
    repo: str
    check: str
    status: str  # PASS | FAIL | WARN | SKIP
    reason: str
    log: str = ""
    seconds: float = 0.0


@dataclass
class Target:
    path: Path
    name: str  # the worktree folder name (log folder)
    repo: str
    base: str  # origin/<default>
    error: str = ""


@dataclass
class Ctx:
    workspace: Path  # the AA-Ecosys main checkout
    tools_root: Path  # the root checkout whose tools/ run (this script's own)
    out_dir: Path  # <workspace>/.tmp-session/lane-checks
    integration: bool = False
    targets: list[Target] = field(default_factory=list)
    _catalogue: dict = field(default_factory=dict)
    _lock: threading.Lock = field(default_factory=threading.Lock)


# --- helpers ------------------------------------------------------------------------------------------------------


def child_env(extra: dict | None = None) -> dict:
    """The environment of every check: no AWS profile / credentials / metadata, no git repo-local variables."""
    env = {k: v for k, v in os.environ.items() if k not in GIT_LOCAL_VARS and k != "AWS_PROFILE"}
    env.update({"AWS_CONFIG_FILE": "/dev/null", "AWS_SHARED_CREDENTIALS_FILE": "/dev/null",
                "AWS_EC2_METADATA_DISABLED": "true"})
    for k, v in MISE_PINS.items():
        env.setdefault(k, v)
    env.update(extra or {})
    return env


def git(cwd: Path, *args: str) -> tuple[int, str]:
    try:
        res = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, timeout=60, check=False,
                             env=child_env())
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, str(e)
    return res.returncode, (res.stdout if res.returncode == 0 else res.stderr).strip()


def run_cmd(argv: list[str], cwd: Path, log: Path, timeout: float, extra_env: dict | None = None) -> tuple[int, str]:
    """Run one check command; its stdout + stderr go to `log` (and are returned). rc 124 = timeout, 127 = no binary."""
    log.parent.mkdir(parents=True, exist_ok=True)
    head = f"$ {' '.join(argv)}\n# cwd: {cwd}\n"
    try:
        res = subprocess.run(argv, cwd=str(cwd), capture_output=True, text=True, timeout=timeout, check=False,
                             env=child_env(extra_env), stdin=subprocess.DEVNULL)
        rc, out = res.returncode, (res.stdout or "") + (res.stderr or "")
    except subprocess.TimeoutExpired as e:
        rc, out = 124, f"{_text(e.stdout)}{_text(e.stderr)}\n# timeout after {timeout:.0f} s"
    except OSError as e:
        rc, out = 127, f"# could not start: {e}"
    log.write_text(f"{head}{out}\n# exit {rc}\n", encoding="utf-8")
    return rc, out


def _text(b) -> str:
    if b is None:
        return ""
    return b.decode("utf-8", errors="replace") if isinstance(b, bytes) else str(b)


def clip(text: str, limit: int = REASON_MAX) -> str:
    text = " ".join(str(text).split())
    return text if len(text) <= limit else text[: limit - 1] + "…"


ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
PREPUSH_SUMMARY = r"^pre-push: |pre-push summary|^All checks passed"


def last_line(out: str, pattern: str | None = None) -> str:
    lines = [ln.strip() for ln in ANSI.sub("", out).splitlines() if ln.strip() and not ln.startswith("# ")]
    if pattern:
        hits = [ln for ln in lines if re.search(pattern, ln)]
        if hits:
            return hits[-1]
    return lines[-1] if lines else ""


def workspace_root(tools_root: Path) -> Path:
    """The AA-Ecosys main checkout (the tools may run from a lane worktree of the root repo)."""
    rc, common = git(tools_root, "rev-parse", "--path-format=absolute", "--git-common-dir")
    if rc == 0 and common:
        return Path(common).resolve().parent
    return tools_root


def detect(path: Path) -> Target:
    path = path.resolve()
    name = path.name
    rc, top = git(path, "rev-parse", "--show-toplevel")
    if rc != 0:
        return Target(path, name, "?", "", error=f"not a git checkout: {clip(top, 80)}")
    path = Path(top)
    name = path.name
    repo = ""
    rc, url = git(path, "remote", "get-url", "origin")
    if rc == 0 and url:
        repo = re.sub(r"\.git$", "", url.rstrip("/").rsplit("/", 1)[-1].rsplit(":", 1)[-1])
    if repo not in KNOWN_REPOS:
        rc, common = git(path, "rev-parse", "--path-format=absolute", "--git-common-dir")
        main_name = Path(common).resolve().parent.name if rc == 0 else ""
        repo = main_name if main_name in KNOWN_REPOS else repo
    if repo not in KNOWN_REPOS:
        return Target(path, name, repo or "?", "", error=f"unknown repo {repo or '(no origin)'}")
    base = f"origin/{DEFAULT_BRANCH.get(repo, 'main')}"
    if git(path, "rev-parse", "--verify", "-q", f"{base}^{{commit}}")[0] != 0:
        return Target(path, name, repo, base, error=f"{base} not found (git fetch first)")
    return Target(path, name, repo, base)


def log_file(ctx: Ctx, t: Target, check: str) -> Path:
    return ctx.out_dir / t.name / f"{check}.log"


def changed(t: Target, *paths: str) -> list[str]:
    rc, out = git(t.path, "diff", "--name-only", "--no-renames", f"{t.base}...HEAD", "--", *paths)
    return [ln for ln in out.splitlines() if ln.strip()] if rc == 0 else []


def _guard_core():
    """The shell guard's core module (RAM-1 thresholds and /proc readers), or None when it is not there."""
    name = "aa_shell_guard_core"
    if name in sys.modules:
        return sys.modules[name]
    try:
        spec = importlib.util.spec_from_file_location(name, GUARD_CORE)
        if spec is None or spec.loader is None:
            return None
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod  # its dataclasses look their module up while the file runs
        spec.loader.exec_module(mod)
        return mod
    except (OSError, ImportError, SyntaxError):
        sys.modules.pop(name, None)
        return None


def ram_refusal() -> str:
    """'' when a heavy check may start now, else why not (the shell guard's RAM-1 rule, read from /proc)."""
    core = _guard_core()
    if core is None:
        return ""
    avail = core.mem_available_mib(PROC)
    if avail is None:
        return ""
    running = [p for p in core.processes(PROC) if p[2]]
    if avail >= core.MEM_FLOOR_MIB and not (avail < core.MEM_BUSY_MIB and len(running) >= core.MAX_HEAVY_PROCS):
        return ""
    pids = ", ".join(f"pid {p[0]} {p[2]} {p[1]} MiB" for p in running[:3]) or "none"
    why = (f"RAM-1: MemAvailable {avail} MiB (floor {core.MEM_FLOOR_MIB}; {core.MEM_BUSY_MIB} with "
           f"{core.MAX_HEAVY_PROCS}+ heavy running); heavy running: {pids}")
    if os.environ.get("GUARD_RAM_OVERRIDE") == "1":
        with contextlib.suppress(Exception):
            core._log("RAM-1 override", f"lane_checks: {why}")
        return ""
    return f"{why}; wait for it to end, then re-run"


@contextlib.contextmanager
def heavy_slot(ctx: Ctx):
    """Hold the cross-process heavy lock, then apply RAM-1. Yields (refusal or '', seconds waited for the lock)."""
    ctx.out_dir.mkdir(parents=True, exist_ok=True)
    path = ctx.out_dir / HEAVY_LOCK
    t0 = time.monotonic()
    with open(path, "a+", encoding="utf-8") as fh:
        while True:
            try:
                fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() - t0 >= PREPUSH_TIMEOUT_S:
                    fh.seek(0)
                    holder = clip(fh.read(), 60) or "?"
                    yield (f"RAM-1: another lane_checks heavy check held {path.name} for {PREPUSH_TIMEOUT_S} s "
                           f"({holder})"), time.monotonic() - t0
                    return
                time.sleep(HEAVY_LOCK_POLL_S)
        try:
            fh.seek(0)
            fh.truncate()
            fh.write(f"pid {os.getpid()} since {time.strftime('%H:%M:%S')}")
            fh.flush()
            yield ram_refusal(), time.monotonic() - t0
        finally:
            fh.seek(0)
            fh.truncate()
            fcntl.flock(fh, fcntl.LOCK_UN)


# --- checks -------------------------------------------------------------------------------------------------------


def _integration_stamp(ctx: Ctx, t: Target, argv: list[str]) -> tuple[bool, str]:
    """The CIS `pre-push.sh --integration` run: (passed, what to report)."""
    rc, out = run_cmd(argv, t.path, log_file(ctx, t, "prepush-integration"), PREPUSH_TIMEOUT_S, _gitleaks_env(ctx))
    if rc == 0:
        return True, f"--integration: {clip(last_line(out, PREPUSH_SUMMARY), 60)}"
    why = f"timeout after {PREPUSH_TIMEOUT_S} s" if rc == 124 else f"exit {rc}: {clip(last_line(ANSI.sub('', out)), 120)}"
    return False, f"--integration {why}"


def check_prepush(ctx: Ctx, t: Target) -> tuple[str, str]:
    script = t.path / "scripts" / "pre-push.sh"
    if not script.is_file():
        return "SKIP", "no scripts/pre-push.sh"
    argv = ["bash", str(script)]
    stamp = ""
    if ctx.integration and t.repo == "AA-CIS-App":
        # CIS `--integration` runs ONLY the integration files and writes the stamp (S323: flake8 was red at the push
        # after a PASS here). The fast mode of the hook therefore always runs as well, after it.
        ok, stamp = _integration_stamp(ctx, t, argv + ["--integration"])
        if not ok:
            return "FAIL", stamp
        stamp = f"; {stamp}"
    log = log_file(ctx, t, "prepush")
    rc, out = run_cmd(argv, t.path, log, PREPUSH_TIMEOUT_S, _gitleaks_env(ctx))
    retried = ""
    if rc not in (0, 124) and INSTALL_STEP.search("\n".join(out.splitlines()[-40:])):
        first = log.read_text(encoding="utf-8")
        rc, out = run_cmd(argv, t.path, log, PREPUSH_TIMEOUT_S, _gitleaks_env(ctx))
        log.write_text(f"{first}\n# --- run 2 (the first failed at an install step) ---\n"
                       f"{log.read_text(encoding='utf-8')}", encoding="utf-8")
        retried = " (run twice: install step)"
    health = code_health(ctx, t)
    if rc == 0:
        if health:
            return "FAIL", f"fast passed but {health}{stamp}"
        return "PASS", f"fast: {clip(last_line(out, PREPUSH_SUMMARY), 90)}{retried}{stamp}" + (
            "; code_health PASS" if t.repo in CODE_HEALTH_REPOS else "")
    if rc == 124:
        return "FAIL", f"timeout after {PREPUSH_TIMEOUT_S} s" + (f"; {health}" if health else "")
    plain = ANSI.sub("", out)
    summary = last_line(plain, r"(?i)^pre-push:.*(fail|block)")
    first = next((ln.strip() for ln in plain.splitlines() if re.match(r"\s*(FAIL|FAILED|fail|ERROR)\b", ln)), "")
    why = "; ".join(dict.fromkeys(x for x in (first, summary if re.search(r"(?i)fail|block", summary) else "") if x))
    return "FAIL", f"exit {rc}{retried}: {clip(why or last_line(plain), 120)}" + (f"; {health}" if health else "")


def repo_venv_bin(t: Target, folder: str) -> Path | None:
    """The bin folder of the repo's venv: in the worktree, else in its main checkout (worktrees rarely hold one)."""
    roots = [t.path]
    rc, common = git(t.path, "rev-parse", "--path-format=absolute", "--git-common-dir")
    if rc == 0 and common:
        roots.append(Path(common).resolve().parent)
    for root in roots:
        b = root / folder / "bin"
        if (b / "python").exists():
            return b
    return None


def code_health(ctx: Ctx, t: Target) -> str:
    """GRD-29: '' when the repo has no code-health ratchet here or it passes, else why it fails. Runs as the CIS push
    hook would with the venv active (ruff from the venv) and a missing tool fails (CI has it). TypeScript is measured
    only when the diff touches frontend/ or the code-health files, as the CIS pre-push decides (a fresh worktree for a
    backend change has no frontend/node_modules, and code_health.py exits 2 without it)."""
    folder = CODE_HEALTH_REPOS.get(t.repo)
    script = t.path / ".github" / "scripts" / "code_health.py"
    if folder is None or not script.is_file():
        return ""
    vbin = repo_venv_bin(t, folder)
    py = str(vbin / "python") if vbin else sys.executable
    extra = {"PATH": f"{vbin}{os.pathsep}{os.environ.get('PATH', '')}", "VIRTUAL_ENV": str(vbin.parent)} if vbin else {}
    log = log_file(ctx, t, "code-health")
    ts = any(f.startswith(CODE_HEALTH_TS_PATHS) for f in changed(t))
    kinds = f"{CODE_HEALTH_KINDS},typescript" if ts else CODE_HEALTH_KINDS
    if ts and not (t.path / "frontend" / "node_modules").is_dir():
        log.parent.mkdir(parents=True, exist_ok=True)
        log.write_text(f"# not run: the diff touches frontend/ or the code-health files, so --kind {kinds} needs\n"
                       f"# frontend/node_modules (CI installs it); run `npm ci` in {t.path / 'frontend'}\n",
                       encoding="utf-8")
        return ("code_health typescript needs frontend/node_modules (the diff touches frontend/ or the code-health "
                f"files): npm ci in frontend/ -> {log}")
    rc, out = run_cmd([py, "-B", str(script), "check", "--kind", kinds, "--base", t.base], t.path, log,
                      LIGHT_TIMEOUT_S, extra)
    if rc == 0:
        return ""
    plain = ANSI.sub("", out)
    first = next((ln.strip() for ln in plain.splitlines() if re.match(r"\s*\[(python|files|typescript)\]", ln)), "")
    venv = "" if vbin else f" (no {folder}/ venv found: ran with {Path(sys.executable).name})"
    return f"code_health exit {rc}{venv}: {clip(first or last_line(plain), 90)} -> {log}"


_GITLEAKS: dict = {}


def resolve_gitleaks(ctx: Ctx) -> tuple[str, str]:
    """(path, version) of the gitleaks the scans use, ('', why) when none works. Resolved once per call."""
    with ctx._lock:
        if "exe" not in _GITLEAKS:
            resolver = ctx.tools_root / "tools" / "github" / "gitleaks_resolve.py"
            try:
                res = subprocess.run([sys.executable, "-B", str(resolver), "--root", str(ctx.workspace)],
                                     capture_output=True, text=True, timeout=120, check=False, env=child_env())
                exe = res.stdout.strip() if res.returncode == 0 else ""
                why = "" if exe else clip(last_line(res.stderr) or "no working gitleaks", 100)
            except (OSError, subprocess.TimeoutExpired) as e:
                exe, why = "", f"resolver failed: {e}"
            version = ""
            if exe:
                try:
                    v = subprocess.run([exe, "version"], capture_output=True, text=True, timeout=30, check=False)
                    m = re.search(r"\d+\.\d+\.\d+", v.stdout + v.stderr)
                    version = m.group(0) if m else "?"
                except (OSError, subprocess.TimeoutExpired):
                    exe, why = "", "gitleaks version failed"
            _GITLEAKS.update(exe=exe, version=version or why)
        return _GITLEAKS["exe"], _GITLEAKS["version"]


def _gitleaks_env(ctx: Ctx) -> dict:
    """AA_GITLEAKS for the pre-push scripts that scan too, so they use the same binary (unless already set)."""
    if os.environ.get("AA_GITLEAKS"):
        return {}
    exe, _ = resolve_gitleaks(ctx)
    return {"AA_GITLEAKS": exe} if exe else {}


def check_gitleaks(ctx: Ctx, t: Target) -> tuple[str, str]:
    rc, count = git(t.path, "rev-list", "--count", f"{t.base}..HEAD")
    if rc == 0 and count.strip() == "0":
        return "SKIP", f"no commit ahead of {t.base}"
    exe, version = resolve_gitleaks(ctx)
    if not exe:
        return "FAIL", (f"no working gitleaks ({version}); put the checked 8.30.1 binary at "
                        f".tmp-session/gitleaks-8301/gitleaks or set AA_GITLEAKS")
    argv = [exe, "git", f"--log-opts={t.base}..HEAD", "--redact", "--no-banner", "--exit-code", "1"]
    if (t.path / ".gitleaks.toml").is_file():
        argv += ["--config", ".gitleaks.toml"]
    argv.append(".")
    rc, out = run_cmd(argv, t.path, log_file(ctx, t, "gitleaks"), LIGHT_TIMEOUT_S)
    if rc == 0:
        return "PASS", f"no leak in {count.strip() or '?'} commit(s) (gitleaks {version})"
    m = re.search(r"leaks found:\s*(\d+)", out)
    if rc == 1 and m:
        return "FAIL", (f"{m.group(1)} finding(s): rewrite the branch (git reset --soft $(git merge-base HEAD "
                        f"{t.base}) and recommit), never an allow comment")
    return "FAIL", f"exit {rc}: {clip(last_line(out), 110)}"


def check_change_guard(ctx: Ctx, t: Target) -> tuple[str, str]:
    tool = ctx.tools_root / "tools" / "sync" / "change_guard.py"
    rc, out = run_cmd([sys.executable, "-B", str(tool), "check", "--repo-dir", str(t.path), "--json"], t.path,
                      log_file(ctx, t, "change-guard"), LIGHT_TIMEOUT_S, {"AA_SYNC_HOOKS": "log"})
    try:
        rep = json.loads(out[out.index("{"): out.rindex("}") + 1])
    except ValueError:
        return "FAIL", f"exit {rc}, no JSON report: {clip(last_line(out), 100)}"
    if rep.get("error"):
        return "WARN", f"could not check: {clip(rep['error'], 120)}"
    findings = rep.get("findings") or []
    if not findings:
        return "PASS", f"issues {','.join(rep.get('issues') or []) or '-'}; note + test present or not needed"
    status = "FAIL" if t.repo in CHANGE_GUARD_BLOCKS else "WARN"
    issues = ",".join(rep.get("issues") or []) or "no issue id"
    return status, (f"{', '.join(findings)} ({issues}): update docs/implementation-notes/<ISSUE>.md or write "
                    f"'No note needed: …' / 'No test needed: …' there")


def check_doc_impact(ctx: Ctx, t: Target) -> tuple[str, str]:
    tool = ctx.tools_root / "tools" / "docs" / "doc_impact.py"
    rc, out = run_cmd([sys.executable, "-B", str(tool), "check", "--repo", t.repo, "--base", t.base,
                       "--repo-dir", str(t.path), "--json", "--required"], t.path, log_file(ctx, t, "doc-impact"),
                      LIGHT_TIMEOUT_S)
    # --json prints the JSON list first; --required may add `::error title=Docs impact (<id>)::...` lines after it.
    required = re.findall(r"^::error title=Docs impact \(([^)]+)\)::", out, re.M)
    start = re.search(r"^\[", out, re.M)
    try:
        hits, _ = json.JSONDecoder().raw_decode(out, start.start()) if start else (None, 0)
        if not isinstance(hits, list):
            raise ValueError
    except ValueError:
        if rc == 1 and required:
            hits = []
        else:
            return "WARN", f"exit {rc}, no JSON: {clip(last_line(out), 100)}"
    # doc_impact.py --json: "open" is true when no page of the entry was touched (a list of pages never was its shape)
    open_pages = sorted({p for h in hits if h.get("open") for p in (h.get("pages") or [])})
    if rc == 1 and required:
        req = {h.get("id"): h for h in hits if h.get("id") in required}
        pages = sorted({p for h in req.values() for p in (h.get("pages") or [])}) or ["the mapped page"]
        if t.repo == ROOT_REPO:
            return "FAIL", (f"required doc entr{'y' if len(required) == 1 else 'ies'} {', '.join(required)} open: "
                            f"update {clip(', '.join(pages), 80)} in this PR (the root docs lint blocks, AA-1282)")
        return "WARN", (f"required doc entr{'y' if len(required) == 1 else 'ies'} {', '.join(required)} open: a root "
                        f"PR updating {clip(', '.join(pages), 60)} and a `Docs-impact: <root PR link>` line in "
                        f"pr_body, or the Docs impact job fails")
    if not open_pages:
        return "PASS", f"{len(hits)} doc-map entr{'y' if len(hits) == 1 else 'ies'} hit, no open page"
    return "WARN", (f"{len(open_pages)} open page(s) to update or list as 'docs:' follow-up: "
                    f"{clip(', '.join(open_pages), 110)}")


def _catalogue_run(ctx: Ctx) -> tuple[str, str, str]:
    """Run the surface check once per call (status, reason, log path)."""
    with ctx._lock:
        if ctx._catalogue:
            return ctx._catalogue["status"], ctx._catalogue["reason"], ctx._catalogue["log"]
        by_repo = {t.repo: t for t in ctx.targets if not t.error}
        root_t = by_repo.get(ROOT_REPO)
        tools = root_t.path if root_t else ctx.tools_root
        overlay = ctx.out_dir / "_catalogue-apps-root" / "apps"
        if overlay.exists():
            shutil.rmtree(overlay)
        overlay.mkdir(parents=True)
        missing = []
        for app in CATALOGUE_APPS:
            if app in by_repo:
                (overlay / app).symlink_to(by_repo[app].path, target_is_directory=True)
            elif not export_main(ctx.workspace / "apps" / app, CATALOGUE_PATHS[app], overlay / app):
                missing.append(app)
        log = ctx.out_dir / "_catalogue.log"
        rc, out = run_cmd([sys.executable, "-B", str(tools / "tools" / "catalogue" / "surface.py"), "check",
                           "--apps-root", str(overlay.parent)], tools, log, LIGHT_TIMEOUT_S)
        note = f" (origin/main not readable, read as absent: {', '.join(missing)})" if missing else ""
        if rc == 0:
            status, reason = "PASS", f"surface snapshot current{note}"
        else:
            status, reason = "FAIL", (f"surface drift: surface.py refresh + map each new entry in "
                                      f"docs/catalogue/features.yaml (root PR){note}: {clip(last_line(out), 70)}")
        ctx._catalogue.update(status=status, reason=reason, log=str(log))
        return status, reason, str(log)


def export_main(src: Path, paths: tuple[str, ...], dest: Path) -> bool:
    """Extract `paths` of `src`'s origin/main into `dest` (git archive; nothing of src's working tree is read)."""
    dest.mkdir(parents=True, exist_ok=True)
    if git(src, "rev-parse", "--verify", "-q", "origin/main^{commit}")[0] != 0:
        return False
    present = [p for p in paths if git(src, "cat-file", "-e", f"origin/main:{p}")[0] == 0]
    if not present:
        return True
    try:
        res = subprocess.run(["git", "-C", str(src), "archive", "--format=tar", "origin/main", "--", *present],
                             capture_output=True, timeout=LIGHT_TIMEOUT_S, check=False, env=child_env())
        if res.returncode != 0:
            return False
        with tarfile.open(fileobj=io.BytesIO(res.stdout)) as tar:
            tar.extractall(dest, filter="data")
    except (OSError, subprocess.TimeoutExpired, tarfile.TarError):
        return False
    return True


def check_catalogue(ctx: Ctx, t: Target) -> tuple[str, str]:
    if t.repo not in CATALOGUE_REPOS:
        return "SKIP", "repo has no catalogue surface"
    status, reason, log = _catalogue_run(ctx)
    target_log = log_file(ctx, t, "catalogue")
    target_log.parent.mkdir(parents=True, exist_ok=True)
    text = Path(log).read_text(encoding="utf-8") if Path(log).is_file() else ""
    if t.repo == ROOT_REPO:
        why, more = catalogue_root_tests(ctx, t)
        text += more
        if why:
            status, reason = "FAIL", (f"{why}; {reason}" if status == "FAIL" else why)
        elif more and status != "FAIL":
            reason += "; tools/catalogue unittests + catalogue.py check PASS"
    target_log.write_text(text, encoding="utf-8")
    return status, reason


def catalogue_root_tests(ctx: Ctx, t: Target) -> tuple[str, str]:
    """GRD-27: the steps of the Catalogue workflow a root PR runs besides the surface check, on the root worktree.
    Returns (why they fail or '', their output for the target's catalogue log)."""
    if not any((t.path / "tools" / "catalogue").glob("test_*.py")):
        return "", ""
    steps = [("tools/catalogue unittests", [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tools/catalogue",
                                            "-p", "test_*.py"])]
    if (t.path / "tools" / "catalogue" / "catalogue.py").is_file():
        steps.append(("catalogue.py check", [sys.executable, "-B", "tools/catalogue/catalogue.py", "check"]))
    text, failed = "", []
    for i, (name, argv) in enumerate(steps):
        log = log_file(ctx, t, f"catalogue-step{i}")
        rc, out = run_cmd(argv, t.path, log, LIGHT_TIMEOUT_S)
        text += f"\n# --- {name} (GRD-27) ---\n{log.read_text(encoding='utf-8')}"
        log.unlink(missing_ok=True)
        if rc != 0:
            failed.append(f"{name} red: {clip(last_line(out, r'FAILED|Error|error|missing'), 60)}")
    if failed:
        return "; ".join(failed) + " (the Catalogue workflow runs them on a root PR)", text
    return "", text


def preflight_env(t: Target) -> tuple[str, str, str] | None:
    """(owner, migrations dir, readiness file) from the repo's ci.yml migration-preflight job, else the fallback."""
    ci = t.path / ".github" / "workflows" / "ci.yml"
    try:
        text = ci.read_text(encoding="utf-8")
    except OSError:
        return PREFLIGHT_FALLBACK.get(t.repo)
    m = re.search(r"^  migration-preflight:\n(.*?)(?=^  [A-Za-z0-9_-]+:\n|\Z)", text, re.M | re.S)
    if not m:
        return PREFLIGHT_FALLBACK.get(t.repo)
    job = m.group(1)

    def env(key: str) -> str:
        found = re.search(rf"^\s+{key}:\s*([^\s#]+)", job, re.M)
        return found.group(1).strip("'\"") if found else ""

    owner, mig, ready = env("OWNER"), env("MIG_DIR"), env("READINESS_FILE")
    return (owner, mig, ready) if owner and mig and ready else PREFLIGHT_FALLBACK.get(t.repo)


def check_migration_preflight(ctx: Ctx, t: Target) -> tuple[str, str]:
    script = t.path / ".github" / "scripts" / "migration_preflight.py"
    if not script.is_file():
        return "SKIP", "repo has no migration preflight"
    cfg = preflight_env(t)
    if not cfg:
        return "FAIL", "cannot read OWNER / MIG_DIR / READINESS_FILE of the migration-preflight job"
    owner, mig, ready = cfg
    touched = changed(t, mig, ready)
    if not touched:
        return "SKIP", f"no change under {mig}/ or {ready}"
    rc, base = git(t.path, "merge-base", t.base, "HEAD")
    if rc != 0:
        return "FAIL", f"no merge base with {t.base}"
    argv = [sys.executable, "-B", str(script), "--app", owner, "--migrations-dir", mig, "--readiness-file", ready,
            "--base", base]
    infra = ctx.workspace / "infra" / INFRA
    note = ""
    if (infra / "db").is_dir():
        argv += ["--infra-tools", str(infra)]
        if (infra / "db" / "migrations" / owner).is_dir():
            argv += ["--infra-copies", str(infra / "db" / "migrations" / owner)]
    else:
        note = " (no local AA-CIS-Infra checkout: header checks only)"
    rc, out = run_cmd(argv, t.path, log_file(ctx, t, "migration-preflight"), LIGHT_TIMEOUT_S)
    files = ", ".join(Path(f).name for f in touched)
    if rc == 0:
        return "PASS", clip(f"{files}{note}", 140)
    return "FAIL", f"exit {rc} ({clip(files, 50)}){note}: {clip(last_line(out, r'(?i)error|fail|refus'), 90)}"


def remote_head(t: Target, branch: str) -> tuple[str | None, str]:
    """(sha of origin's <branch> by git ls-remote, '') or (None, why it could not be read). Never prompts."""
    try:
        res = subprocess.run(["git", "-C", str(t.path), "ls-remote", "origin", f"refs/heads/{branch}"],
                             capture_output=True, text=True, timeout=LS_REMOTE_TIMEOUT_S, check=False,
                             env=child_env({"GIT_TERMINAL_PROMPT": "0"}), stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired) as e:
        return None, clip(str(e), 60)
    if res.returncode != 0:
        return None, clip(last_line(res.stderr) or f"exit {res.returncode}", 60)
    first = (res.stdout.split() or [""])[0]
    return (first, "") if re.fullmatch(r"[0-9a-f]{40,64}", first) else (None, "no such branch on origin")


def check_base(ctx: Ctx, t: Target) -> tuple[str, str]:
    """GRD-32 (warn only): the local base is the remote's, and the branch contains it."""
    branch = t.base.split("/", 1)[1]
    _, local = git(t.path, "rev-parse", t.base)
    notes = []
    remote, why = remote_head(t, branch)
    if remote and remote != local:
        known = git(t.path, "cat-file", "-e", f"{remote}^{{commit}}")[0] == 0
        n = git(t.path, "rev-list", "--count", f"{local}..{remote}")[1] if known else "?"
        notes.append(f"{t.base} is {n} commit(s) behind the remote: git fetch origin, then merge it in")
    rc, mb = git(t.path, "merge-base", "HEAD", t.base)
    if rc == 0 and mb != local:
        n = git(t.path, "rev-list", "--count", f"HEAD..{t.base}")[1]
        notes.append(f"the branch is {n} commit(s) behind {t.base}: git merge {t.base} (never rebase a pushed "
                     f"branch), re-run the pre-push, then diff {t.base}...HEAD")
    if notes:
        return "WARN", "; ".join(notes)
    if remote is None:
        return "SKIP", f"origin not readable ({why}); the branch contains the local {t.base}"
    return "PASS", f"{t.base} = remote {local[:8]}; the branch contains it"


def check_ci_parity(ctx: Ctx, t: Target) -> tuple[str, str]:
    return lane_parity.run(t.path, t.repo, t.base, child_env(), ctx.integration, log_file(ctx, t, "ci-parity"))


RUNNERS = {"prepush": check_prepush, "ci-parity": check_ci_parity, "gitleaks": check_gitleaks,
           "change-guard": check_change_guard,
           "doc-impact": check_doc_impact, "catalogue": check_catalogue,
           "migration-preflight": check_migration_preflight, "base": check_base}


# --- orchestration --------------------------------------------------------------------------------------------------


def run_one(ctx: Ctx, t: Target, check: str) -> Result:
    t0 = time.monotonic()
    try:
        if check in HEAVY:
            with heavy_slot(ctx) as (refusal, waited):
                if refusal:
                    status, reason = "FAIL", clip(refusal, REASON_MAX)
                else:
                    status, reason = RUNNERS[check](ctx, t)
                    if waited >= 1:
                        reason += f" (waited {waited:.0f} s for another heavy check)"
        else:
            status, reason = RUNNERS[check](ctx, t)
    except Exception as e:  # noqa: BLE001 - one broken check must not hide the others
        status, reason = "FAIL", f"lane_checks error: {type(e).__name__}: {clip(e, 100)}"
    log = log_file(ctx, t, check)
    return Result(t.name, t.repo, check, status, reason, str(log) if log.is_file() else "",
                  round(time.monotonic() - t0, 1))


def run_all(ctx: Ctx, checks: tuple[str, ...], workers: int = 4) -> list[Result]:
    """Light checks in a small pool; the heavy ones (pre-push) one at a time, in a lane of their own, and each under
    the cross-process heavy lock + RAM-1 memory gate (heavy_slot), so two lane_checks calls never overlap them."""
    results: list[Result] = []
    jobs = []
    for t in ctx.targets:
        if t.error:
            results.append(Result(t.name, t.repo, "detect", "FAIL", t.error))
            continue
        jobs.extend((t, c) for c in checks)
    heavy = [(t, c) for t, c in jobs if c in HEAVY]
    light = [(t, c) for t, c in jobs if c not in HEAVY]
    with ThreadPoolExecutor(max_workers=1) as heavy_pool, ThreadPoolExecutor(max_workers=workers) as light_pool:
        futures = [heavy_pool.submit(run_one, ctx, t, c) for t, c in heavy]
        futures += [light_pool.submit(run_one, ctx, t, c) for t, c in light]
        results.extend(f.result() for f in futures)
    order = {c: i for i, c in enumerate(("detect", *CHECKS))}
    names = [t.name for t in ctx.targets]
    results.sort(key=lambda r: (names.index(r.worktree) if r.worktree in names else 0, order.get(r.check, 99)))
    return results


def render(results: list[Result], out_dir: Path) -> str:
    wn = max([len(r.worktree) for r in results] + [8])
    rn = max([len(r.repo) for r in results] + [4])
    lines = []
    for r in results:
        where = f"  -> {r.log}" if r.status in ("FAIL", "WARN") and r.log else ""
        lines.append(f"{r.worktree:<{wn}}  {r.repo:<{rn}}  {r.check:<19} {r.status:<4}  {r.reason}  "
                     f"[{r.seconds:.1f} s]{where}")
    counts = {s: sum(1 for r in results if r.status == s) for s in ("PASS", "FAIL", "WARN", "SKIP")}
    lines.append(f"lane_checks: {counts['PASS']} PASS, {counts['FAIL']} FAIL, {counts['WARN']} WARN, "
                 f"{counts['SKIP']} SKIP; raw output: {out_dir}/<worktree>/<check>.log")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("worktrees", nargs="+", type=Path)
    ap.add_argument("--json", action="store_true", help="print the results as one JSON object")
    ap.add_argument("--integration", action="store_true",
                    help="AA-CIS-App: pre-push --integration (the stamp); ci-parity runs route integration tests "
                         "and, after an auth / role change, the full integration suite (Booking, Partner)")
    ap.add_argument("--only", default="", help=f"comma list of checks to run (default all: {','.join(CHECKS)})")
    ap.add_argument("--skip", default="", help="comma list of checks to leave out")
    ap.add_argument("--out-dir", type=Path, default=None,
                    help="log folder (default <workspace>/.tmp-session/lane-checks)")
    ap.add_argument("--workspace", type=Path, default=None, help=argparse.SUPPRESS)
    args = ap.parse_args(argv)

    only = [c for c in args.only.split(",") if c]
    skip = {c for c in args.skip.split(",") if c}
    unknown = [c for c in [*only, *skip] if c not in CHECKS]
    if unknown:
        ap.error(f"unknown check(s): {', '.join(unknown)} (known: {', '.join(CHECKS)})")
    checks = tuple(c for c in (only or CHECKS) if c not in skip)

    workspace = (args.workspace or workspace_root(CODE_ROOT)).resolve()
    out_dir = (args.out_dir or workspace / ".tmp-session" / "lane-checks").resolve()
    ctx = Ctx(workspace=workspace, tools_root=CODE_ROOT, out_dir=out_dir, integration=args.integration)
    ctx.targets = [detect(p) for p in args.worktrees]
    names = [t.name for t in ctx.targets]
    for t in ctx.targets:  # two worktrees with one folder name would share a log folder
        if names.count(t.name) > 1:
            t.name = f"{t.path.parent.name}-{t.name}"
    _GITLEAKS.clear()
    results = run_all(ctx, checks)
    failed = any(r.status == "FAIL" for r in results)
    if args.json:
        print(json.dumps({"ok": not failed, "out_dir": str(out_dir), "results": [asdict(r) for r in results]},
                         indent=1))
    else:
        print(render(results, out_dir))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
