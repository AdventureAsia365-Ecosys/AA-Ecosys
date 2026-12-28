"""CI suites a lane otherwise misses (lane_checks.py check `ci-parity`; AA-1425, S315 lessons).

The repo's fast pre-push picks tests by the changed files' names, so four kinds of CI failure got past lanes in S315:
a frontend change that a `node --test` line of the CI workflow catches, a unit test that reads frontend files, a
repo-wide scanner test (Booking `test_no_issue_ids`), an integration test that names a changed route without importing
the changed file (CIS `/admin/session`), and a new page API path without a layout-mock fixture (Booking Visual job).
S316 l3 (AA-1451, GRD-24): a lane that moved approval capabilities between roles ran its own tests green, and CI
Integration went red on 10 tests in files it did not touch; a change to the auth package or a role / capability file now
runs the repo's FULL integration suite (kind full-integration), and without --integration that is a FAIL, not a WARN.
S317 (GRD-30): a lane removed a test helper another integration file still used, and a signature change hid behind a
mock (S229); kind importers runs every test file importing a changed module. GRD-31: kind clock-lint fails a changed
frontend test that reads the real clock next to fixed-date fixtures (a time bomb on main).

What runs per repo is data, in lane_parity.json next to this file (see its `_doc`); a suite runs only when the diff
touches its inputs. `run()` returns one (status, reason) for the check line and writes every command's output to the
check's log. Python stdlib only.
"""

from __future__ import annotations

import glob as globmod
import json
import os
import re
import shutil
import socket
import subprocess
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

CONFIG = Path(__file__).resolve().with_name("lane_parity.json")
AA_ROOT = Path(__file__).resolve().parents[2]  # the root checkout this tool runs from ({aa_root} in the config)
SUITE_TIMEOUT_S = 1200
REASON_MAX = 70


@dataclass
class Sub:
    id: str
    status: str  # PASS | FAIL | WARN | SKIP
    reason: str


class Run:
    """One worktree's parity run: the diff, the environment and the log that every suite appends to."""

    def __init__(self, top: Path, base: str, env: dict, integration: bool, log: Path, cfg: dict):
        self.top, self.base, self.env, self.integration, self.cfg = top, base, env, integration, cfg
        self.log_path = log
        self.chunks: list[str] = []
        self.changed = self._git("diff", "--name-only", "--no-renames", f"{base}...HEAD").splitlines()
        self._python: str | None = None

    # --- plumbing -----------------------------------------------------------------------------------------------

    def _git(self, *args: str) -> str:
        res = subprocess.run(["git", "-C", str(self.top), *args], capture_output=True, text=True, timeout=60,
                             check=False, env=self.env)
        return res.stdout if res.returncode == 0 else ""

    def note(self, text: str) -> None:
        self.chunks.append(text.rstrip() + "\n")

    def sh(self, argv: list[str], cwd: Path, extra_env: dict | None = None, timeout: float = SUITE_TIMEOUT_S) -> int:
        self.note(f"$ {' '.join(argv)}\n# cwd: {cwd}")
        try:
            res = subprocess.run(argv, cwd=str(cwd), capture_output=True, text=True, timeout=timeout, check=False,
                                 env={**self.env, **(extra_env or {})}, stdin=subprocess.DEVNULL)
            rc, out = res.returncode, (res.stdout or "") + (res.stderr or "")
        except subprocess.TimeoutExpired:
            rc, out = 124, f"# timeout after {timeout:.0f} s"
        except OSError as e:
            rc, out = 127, f"# could not start: {e}"
        self.note(f"{out}\n# exit {rc}")
        return rc

    def touched(self, prefixes: list[str]) -> list[str]:
        return [f for f in self.changed if any(f.startswith(p) for p in prefixes)]

    def python(self) -> str:
        """The repo's test Python: VIRTUAL_ENV, then each configured venv in the worktree and in its main checkout."""
        if self._python is None:
            common = self._git("rev-parse", "--path-format=absolute", "--git-common-dir").strip()
            roots = [self.top] + ([Path(common).parent] if common else [])
            cands = [os.path.join(os.environ["VIRTUAL_ENV"], "bin", "python")] if os.environ.get("VIRTUAL_ENV") else []
            cands += [str(r / rel) for rel in self.cfg.get("python", []) for r in roots]
            self._python = next((c for c in cands if os.access(c, os.X_OK)), shutil.which("python3") or "python3")
        return self._python

    def test_env(self) -> dict:
        """The repo's unit-test variables: a bash array of its pre-push (read at run time) plus the config's `env`."""
        env = dict(self.cfg.get("env", {}))
        name = self.cfg.get("env_from_prepush")
        script = self.top / "scripts" / "pre-push.sh"
        if name and script.is_file():
            text = script.read_text(encoding="utf-8")
            m = re.search(rf"^{re.escape(name)}=\((.*?)\)", text, re.M | re.S)
            if m:
                for word in m.group(1).split():
                    key, sep, value = word.partition("=")
                    if sep and re.fullmatch(r"[A-Z_][A-Z0-9_]*", key):
                        env[key] = value
        return env

    def files(self, cwd: Path, pattern: str) -> list[str]:
        return sorted(os.path.relpath(p, cwd) for p in globmod.glob(str(cwd / pattern)))


# --- suites -------------------------------------------------------------------------------------------------------


def node_commands(top: Path, suite: dict) -> list[tuple[str, str]]:
    """(cwd, command) of every `node --test` line of the suite's workflows, in file order, without duplicates.

    The cwd is the step's `working-directory`, else the job's `defaults.run.working-directory`, else `default_cwd`."""
    out: list[tuple[str, str]] = []
    for rel in suite.get("workflows", []):
        path = top / rel
        if not path.is_file():
            continue
        lines = path.read_text(encoding="utf-8").splitlines()
        job_start, step_start = 0, 0
        for i, line in enumerate(lines):
            if re.match(r"^  [A-Za-z0-9_-]+:\s*$", line):
                job_start = step_start = i
            elif re.match(r"^\s+- (name|uses|run):", line):
                step_start = i
            m = re.search(r"(?:run:\s*)?(node --test\b.*)$", line)
            if not m or line.lstrip().startswith("#"):
                continue
            cwd = _working_dir(lines[step_start:i]) or _working_dir(_defaults(lines[job_start:step_start]))
            item = (cwd or suite.get("default_cwd", "."), m.group(1).strip())
            if item not in out:
                out.append(item)
    return out


def _defaults(job_lines: list[str]) -> list[str]:
    for i, line in enumerate(job_lines):
        if re.match(r"^    defaults:\s*$", line):
            return [ln for ln in job_lines[i + 1:i + 4] if ln.startswith("      ")]
    return []


def _working_dir(lines: list[str]) -> str:
    for line in lines:
        m = re.match(r"^\s+working-directory:\s*['\"]?([^'\"#\s]+)", line)
        if m:
            return m.group(1)
    return ""


def suite_node(run: Run, suite: dict) -> Sub:
    sid = suite["id"]
    if not run.touched(suite["when_changed"]):
        return Sub(sid, "SKIP", "")
    cmds = node_commands(run.top, suite)
    if not cmds:
        return Sub(sid, "FAIL", f"no `node --test` line in {', '.join(suite.get('workflows', []))}")
    need = suite.get("needs")
    if need and not (run.top / need).is_dir():
        return Sub(sid, "FAIL", f"no {need}: run npm ci there (CI runs {len(cmds)} node test command(s))")
    failed = [c for cwd, c in cmds if run.sh(["bash", "-c", c], run.top / cwd) != 0]
    if failed:
        names = sorted({w for c in failed for w in c.split() if w.endswith((".mjs", ".ts", ".js"))})
        return Sub(sid, "FAIL", f"{len(failed)}/{len(cmds)} command(s) red: {' '.join(names) or failed[0]}")
    return Sub(sid, "PASS", f"{len(cmds)} command(s)")


def suite_pytest(run: Run, suite: dict) -> Sub:
    sid = suite["id"]
    if not run.touched(suite["when_changed"]):
        return Sub(sid, "SKIP", "")
    cwd = run.top / suite.get("cwd", ".")
    rx = re.compile(suite["match"])
    narrow = re.compile(suite["narrow"]) if suite.get("narrow") else None
    touched = run.touched(suite["when_changed"])
    picked = []
    for f in run.files(cwd, suite["glob"]):
        # a path joined part by part (REPO / "frontend" / "app") counts as frontend/app (S326, CIS #2022)
        text = JOINED.sub("/", (cwd / f).read_text(encoding="utf-8", errors="replace"))
        if rx.search(text) and (narrow is None or covers(narrow.findall(text), touched)):
            picked.append(f)
    picked = sorted({*picked, *(a for a in suite.get("always", []) if (cwd / a).is_file())})
    if not picked:
        return Sub(sid, "SKIP", "no test file matches")
    rc = run.sh([run.python(), "-m", "pytest", "-q", "--tb=short", "-p", "no:cacheprovider", *picked], cwd,
                {"PYTHONDONTWRITEBYTECODE": "1", **run.test_env()})
    if rc != 0:
        return Sub(sid, "FAIL", f"pytest exit {rc} on {len(picked)} file(s)")
    return Sub(sid, "PASS", f"{len(picked)} file(s)")


JOINED = re.compile(r"""["']\s*/\s*["']""")


def covers(refs: list[str], changed: list[str]) -> bool:
    """True when a path a test names is a changed file or a folder holding one (`frontend/`, `frontend/**/*.tsx` and
    `frontend/lib` cover every change below them; `frontend/lib/rbac.ts` covers only that file)."""
    for ref in refs:
        ref = ref.rstrip("./")
        if any(c == ref or c.startswith(ref + "/") for c in changed):
            return True
    return False


ROUTER = re.compile(r"(\w+)\s*=\s*APIRouter\((.*?)\)", re.S)
PREFIX = re.compile(r"prefix\s*=\s*[\"']([^\"']*)[\"']")
DECORATOR = re.compile(r"@(\w+)\.(?:get|post|put|patch|delete|api_route)\(\s*[\"']([^\"']*)[\"']")


def routes_of(source: str, min_segments: int) -> set[str]:
    """Each route of a FastAPI router file as `prefix + path`, cut before the first path parameter."""
    prefixes = {}
    for m in ROUTER.finditer(source):
        p = PREFIX.search(m.group(2))
        prefixes[m.group(1)] = p.group(1) if p else ""
    routes = set()
    for var, path in DECORATOR.findall(source):
        full = (prefixes.get(var, "") + path).split("{", 1)[0].rstrip("/")
        if len([s for s in full.split("/") if s]) >= min_segments:
            routes.add(full)
    return routes


def suite_routes(run: Run, suite: dict) -> Sub:
    sid = suite["id"]
    rx = re.compile(suite["route_files"])
    routers = [f for f in run.changed if rx.search(f) and (run.top / f).is_file()]
    if not routers:
        return Sub(sid, "SKIP", "")
    routes = set()
    for f in routers:
        routes |= routes_of((run.top / f).read_text(encoding="utf-8", errors="replace"), suite.get("min_segments", 2))
    if not routes:
        return Sub(sid, "SKIP", "no route path in the changed router file(s)")
    cwd = run.top / suite.get("cwd", ".")
    pats = {r: re.compile(re.escape(r) + r"(?![\w-])") for r in routes}
    hits = []
    for f in run.files(cwd, suite["glob"]):
        text = (cwd / f).read_text(encoding="utf-8", errors="replace")
        named = [r for r, p in pats.items() if p.search(text)]
        if named:
            hits.append((f, named))
    if not hits:
        return Sub(sid, "SKIP", f"no integration file names {len(routes)} changed route(s)")
    cap = suite.get("max_files", 12)
    hits.sort(key=lambda h: (-max(len(r) for r in h[1]), h[0]))  # the most specific route first
    picked, rest = [h[0] for h in hits[:cap]], len(hits) - cap
    named = sorted({r for _, rs in hits[:cap] for r in rs})
    run.note(f"# routes: {' '.join(sorted(routes))}\n# integration files naming one: {' '.join(h[0] for h in hits)}")
    if not run.integration:
        return Sub(sid, "WARN", f"{len(hits)} file(s) name {', '.join(named[:2])}: re-run with --integration")
    rc, why = run_on_postgres(run, suite, cwd, picked)
    over = f"; {rest} more over the cap of {cap} not run" if rest > 0 else ""
    if rc != 0:
        return Sub(sid, "FAIL", why or f"pytest exit {rc} on {len(picked)} file(s) naming {', '.join(named[:2])}")
    return Sub(sid, "WARN" if over else "PASS", f"{len(picked)} file(s) naming {', '.join(named[:2])}{over}")


def find_initdb() -> str:
    if os.environ.get("AA_PREPUSH_INITDB"):
        return os.environ["AA_PREPUSH_INITDB"]
    found = sorted(globmod.glob("/usr/lib/postgresql/*/bin/initdb"), key=lambda p: int(re.sub(r"\D", "", p) or 0))
    return found[-1] if found else (shutil.which("initdb") or "")


def run_on_postgres(run: Run, suite: dict, cwd: Path, files: list[str], extra: list[str] | None = None) -> tuple[int, str]:
    """pytest on `files` against the port in the suite's `port_env` (never 5432) or a throwaway UTC cluster. The
    suite's `setup` commands (argv lists; {python}, {port}, {user}, {database}, {aa_root} filled in) run first."""
    pg = suite["postgres"]
    port = os.environ.get(pg.get("port_env", ""), "")
    if port == "5432":
        return 1, f"{pg['port_env']}=5432: the integration conftest drops schemas; use a throwaway cluster"
    tmp = None
    try:
        if not port:
            tmp, port, why = start_postgres(run, pg)
            if why:
                return 1, why
        fill = {"port": port, "user": pg["user"], "database": pg["database"], "python": run.python(),
                "aa_root": str(AA_ROOT)}
        env = {"PYTHONDONTWRITEBYTECODE": "1", **run.test_env(),
               **{k: v.format(**fill) for k, v in pg.get("env", {}).items()}}
        for argv in suite.get("setup", []):
            if run.sh([a.format(**fill) for a in argv], cwd, env, timeout=300) != 0:
                return 1, f"setup failed: {' '.join(argv[:3])}"
        rc = run.sh([run.python(), "-m", "pytest", "-q", "--tb=short", "-p", "no:cacheprovider", *(extra or []), *files],
                    cwd, env, timeout=float(suite.get("timeout_s", SUITE_TIMEOUT_S)))
        return rc, ""
    finally:
        if tmp:
            bin_dir = Path(find_initdb()).parent
            subprocess.run([str(bin_dir / "pg_ctl"), "-D", f"{tmp}/data", "-m", "immediate", "stop"],
                           capture_output=True, timeout=60, check=False)
            shutil.rmtree(tmp, ignore_errors=True)


def start_postgres(run: Run, pg: dict) -> tuple[str | None, str, str]:
    initdb = find_initdb()
    if not initdb:
        return None, "", f"no Postgres: install PostgreSQL (initdb) or set {pg.get('port_env')} to a throwaway cluster"
    bin_dir = Path(initdb).parent
    tmp = tempfile.mkdtemp(prefix="lane-parity-pg.")
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = str(s.getsockname()[1])
    steps = [
        [initdb, "-D", f"{tmp}/data", "-U", "postgres", "-A", "trust"],
        [str(bin_dir / "pg_ctl"), "-D", f"{tmp}/data", "-l", f"{tmp}/pg.log", "-w", "-o",
         f"-p {port} -c listen_addresses=127.0.0.1 -c unix_socket_directories='' -c fsync=off -c timezone=UTC",
         "start"],
        [str(bin_dir / "psql"), "-q", "-h", "127.0.0.1", "-p", port, "-U", "postgres", "-d", "postgres", "-v",
         "ON_ERROR_STOP=1", *[a for sql in pg.get("setup_sql", []) for a in ("-c", sql)]],
    ]
    for argv in steps:
        if run.sh(argv, Path(tmp), timeout=120) != 0:
            return tmp, port, f"throwaway Postgres did not start ({Path(argv[0]).name}); see the log"
    time.sleep(0.1)
    return tmp, port, ""


SKIPPED = re.compile(r"\b(\d+) skipped\b")


def suite_full(run: Run, suite: dict) -> Sub:
    """GRD-24 (S316 l3, AA-1451): the repo's whole integration suite, as its CI job runs it, when the diff touches a
    `when_changed_re` path (the auth package, a role / capability file). Without --integration: FAIL (the lane must
    run it). With `no_skips`, a skipped test fails the suite (the CI job refuses skips)."""
    sid = suite["id"]
    pats = [re.compile(p) for p in suite["when_changed_re"]]
    hits = [f for f in run.changed if any(p.search(f) for p in pats)]
    if not hits:
        return Sub(sid, "SKIP", "")
    shown = ", ".join(hits[:2]) + (f" (+{len(hits) - 2})" if len(hits) > 2 else "")
    run.note(f"# auth / role files changed: {' '.join(hits)}")
    if not run.integration:
        return Sub(sid, "FAIL", f"{shown} changed: re-run lane_checks with --integration (full integration suite, GRD-24)")
    cwd = run.top / suite.get("cwd", ".")
    paths = [p for p in suite["paths"] if (cwd / p).exists()]
    if not paths:
        return Sub(sid, "FAIL", f"no {', '.join(suite['paths'])} under {suite.get('cwd', '.')}")
    rc, why = run_on_postgres(run, suite, cwd, paths, ["-rs"] if suite.get("no_skips") else None)
    if rc != 0:
        return Sub(sid, "FAIL", why or f"pytest exit {rc} on the full integration suite ({shown} changed)")
    tail = run.chunks[-1] if run.chunks else ""
    m = SKIPPED.search(tail)
    if suite.get("no_skips") and m:
        return Sub(sid, "FAIL", f"{m.group(1)} integration test(s) skipped (the CI job refuses skips)")
    return Sub(sid, "PASS", f"full integration suite ({shown} changed)")


GET_PATH_STRIP = re.compile(r"[?#].*$")


def suite_fixtures(run: Run, suite: dict) -> Sub:
    sid = suite["id"]
    scope = suite["when_changed"]
    if not run.touched(scope):
        return Sub(sid, "SKIP", "")
    fixtures = run.top / suite["fixtures"]
    if not fixtures.is_file():
        return Sub(sid, "SKIP", f"no {suite['fixtures']}")
    call = re.compile(suite["call"])
    added = [ln[1:] for ln in run._git("diff", "-U0", "--no-renames", f"{run.base}...HEAD", "--", *scope).splitlines()
             if ln.startswith("+") and not ln.startswith("+++")]
    paths = sorted({p for ln in added for p in call.findall(ln)})
    if not paths:
        return Sub(sid, "SKIP", "no new GET path in the diff")
    text = fixtures.read_text(encoding="utf-8", errors="replace")
    missing = []
    for p in paths:
        stem = GET_PATH_STRIP.sub("", p.split("${", 1)[0]).strip("/")
        if stem and not re.search(r"[\"'`]/?" + re.escape(stem), text):
            missing.append(stem)
    run.note(f"# GET paths added: {' '.join(paths)}\n# without an answer in {suite['fixtures']}: {' '.join(missing)}")
    if missing:
        return Sub(sid, "FAIL", f"no answer in {suite['fixtures']} for: {', '.join(missing)}")
    return Sub(sid, "PASS", f"{len(paths)} new GET path(s) answered")


# --- GRD-30: test files importing a changed module -----------------------------------------------------------------

REMOVED_DEF = re.compile(r"^-\s*(?:async\s+)?def\s+(\w+)\s*\(", re.M)


def module_of(rel: str) -> str:
    """'tests/unit/helpers.py' -> 'tests.unit.helpers'; a package's __init__.py is the package."""
    mod = rel[:-3].replace("/", ".")
    return mod[: -len(".__init__")] if mod.endswith(".__init__") else mod


def import_patterns(mod: str, bare: bool) -> list[re.Pattern]:
    """Import statements of `mod`: `import mod`, `from mod import`, `from parent import (..., leaf, ...)` and, for a
    test module imported through sys.path (`bare`), `import leaf` / `from leaf import`."""
    parent, _, leaf = mod.rpartition(".")
    pats = [rf"^\s*import\s+{re.escape(mod)}\b", rf"^\s*from\s+{re.escape(mod)}\s+import\b"]
    if parent:
        pats.append(rf"^\s*from\s+{re.escape(parent)}\s+import\s+(?:\([^)]*|[^\n]*)\b{re.escape(leaf)}\b")
        if bare:
            pats += [rf"^\s*import\s+{re.escape(leaf)}\b", rf"^\s*from\s+{re.escape(leaf)}\s+import\b"]
    return [re.compile(p, re.M) for p in pats]


def suite_importers(run: Run, suite: dict) -> Sub:
    """GRD-30 (S229 #655, S317 l11 AA-1434): a changed or removed test module / helper, or an app module whose diff
    removes or changes a `def` line, runs every unit and integration test file that imports it (for an app module:
    that also names the changed function), so a caller left behind fails in the lane, not in a CI shard. Integration
    files run on a throwaway Postgres with --integration; without it they FAIL naming the flag."""
    sid = suite["id"]
    rel_cwd = suite.get("cwd", ".").strip("/")
    prefix = "" if rel_cwd in ("", ".") else rel_cwd + "/"
    cwd = run.top / (rel_cwd or ".")
    roots = tuple(suite["test_roots"])
    targets: dict[str, tuple[list[re.Pattern], list[str] | None]] = {}
    for f in run.changed:
        if not f.startswith(prefix) or not f.endswith(".py"):
            continue
        rel = f[len(prefix):]
        mod = module_of(rel)
        is_test = rel.startswith(roots)
        names = None
        if not is_test and (cwd / rel).is_file():
            diff = run._git("diff", "-U0", "--no-renames", f"{run.base}...HEAD", "--", f)
            names = sorted(set(REMOVED_DEF.findall(diff)))
            if not names:
                continue
        targets[rel] = (import_patterns(mod, bare=is_test), names)
    if not targets:
        return Sub(sid, "SKIP", "")
    changed_rel = {f[len(prefix):] for f in run.changed if f.startswith(prefix)}
    picked: dict[str, list[str]] = {"unit": [], "integration": []}
    why: dict[str, set[str]] = {}
    for kind in ("unit", "integration"):
        for path in sorted(cwd.glob(suite[f"{kind}_glob"])):
            rel = path.relative_to(cwd).as_posix()
            if rel in changed_rel:
                continue  # the lane's own test files: its pre-push runs them
            text = path.read_text(encoding="utf-8", errors="replace")
            for target, (pats, names) in targets.items():
                if any(p.search(text) for p in pats) and (
                        names is None or any(re.search(rf"\b{re.escape(n)}\b", text) for n in names)):
                    picked[kind].append(rel)
                    why.setdefault(rel, set()).add(target)
                    break
    shown = ", ".join(sorted(targets)[:2]) + (f" (+{len(targets) - 2})" if len(targets) > 2 else "")
    if not picked["unit"] and not picked["integration"]:
        return Sub(sid, "SKIP", f"no other test file imports {shown}")
    cap = int(suite.get("max_files", 40))
    over = {k: max(0, len(v) - cap) for k, v in picked.items()}
    run.note("# GRD-30 importers of " + " ".join(sorted(targets)) + "\n" +
             "".join(f"# {k}: {' '.join(v)}\n" for k, v in picked.items() if v))
    done = []
    unit = picked["unit"][:cap]
    if unit:
        rc = run.sh([run.python(), "-m", "pytest", "-q", "--tb=short", "-p", "no:cacheprovider", *unit], cwd,
                    {"PYTHONDONTWRITEBYTECODE": "1", **run.test_env()})
        if rc not in (0, 5):
            return Sub(sid, "FAIL", f"pytest exit {rc} on {len(unit)} unit file(s) importing {shown}")
        done.append(f"{len(unit)} unit")
    integ = picked["integration"][:cap]
    if integ:
        if not run.integration:
            return Sub(sid, "FAIL", f"re-run lane_checks with --integration (GRD-30): {len(integ)} integration "
                                    f"file(s) import {shown}, e.g. {integ[0]}")
        if "postgres" not in suite:
            return Sub(sid, "WARN", f"{len(integ)} integration file(s) import {shown}: no Postgres config to run them")
        rc, err = run_on_postgres(run, suite, cwd, integ)
        if rc not in (0, 5):
            return Sub(sid, "FAIL", err or f"pytest exit {rc} on {len(integ)} integration file(s) importing {shown}")
        done.append(f"{len(integ)} integration")
    more = sum(over.values())
    tail = f"; {more} more over the cap of {cap} not run" if more else ""
    return Sub(sid, "WARN" if more else "PASS", f"{' + '.join(done)} file(s) importing {shown}{tail}")


# --- GRD-31: frontend tests that read the real clock next to fixed dates --------------------------------------------

FIXED_DATE = re.compile(r"[\"'`]\d{4}-\d{2}-\d{2}(?:[T ][\d:.]+(?:Z|[+-]\d{2}:?\d{2})?)?[\"'`]|\bDate\.UTC\(|"
                        r"\bnew Date\(\s*\d{4}\s*,")
CLOCK_READ = re.compile(r"\bnew Date\(\s*\)|\bDate\.now\(\s*\)")
CLOCK_PIN = re.compile(r"\b(?:vi|jest)\.(?:setSystemTime|useFakeTimers)\b|\bmockdate\b|spyOn\(\s*Date\b")
CLOCK_OK = "real-clock-ok"  # a comment with this marker and a reason opts one file out


def clock_findings(text: str) -> int:
    """The 1-based line of the first real clock read in a test text with fixed-date fixtures and no pinned clock;
    0 when the text is fine."""
    if CLOCK_OK in text or CLOCK_PIN.search(text) or not FIXED_DATE.search(text):
        return 0
    m = CLOCK_READ.search(text)
    return text.count("\n", 0, m.start()) + 1 if m else 0


def suite_clock(run: Run, suite: dict) -> Sub:
    """GRD-31 (S288 JWT NOW, S317 Partner offlinePwa card E): a changed frontend test file with absolute-date fixtures
    that reads the real clock (`new Date()`, `Date.now()`) without pinning it (`vi.setSystemTime`, fake timers) is a
    time bomb: it goes red on main the day its dates pass. FAIL naming the file and line."""
    sid = suite["id"]
    rx = re.compile(suite["test_re"])
    files = [f for f in run.touched(suite["when_changed"]) if rx.search(f) and (run.top / f).is_file()]
    if not files:
        return Sub(sid, "SKIP", "")
    bad = []
    for f in files:
        line = clock_findings((run.top / f).read_text(encoding="utf-8", errors="replace"))
        if line:
            bad.append(f"{f}:{line}")
    run.note(f"# GRD-31 clock lint on {' '.join(files)}\n# reads the real clock next to fixed dates: {' '.join(bad)}")
    if bad:
        return Sub(sid, "FAIL", f"real clock next to fixed dates, pin it (vi.setSystemTime) or derive the dates from "
                                f"now: {', '.join(bad[:3])}")
    return Sub(sid, "PASS", f"{len(files)} test file(s)")


KINDS = {"node-workflow-tests": suite_node, "pytest-files": suite_pytest, "route-integration": suite_routes,
         "layout-fixtures": suite_fixtures, "full-integration": suite_full, "importers": suite_importers,
         "clock-lint": suite_clock}


def load_config(path: Path | None = None) -> dict:
    cfg = json.loads((path or CONFIG).read_text(encoding="utf-8"))
    for repo, entry in cfg.get("repos", {}).items():
        for s in entry.get("suites", []):
            if s.get("kind") not in KINDS:
                raise ValueError(f"lane_parity.json {repo}/{s.get('id')}: unknown kind {s.get('kind')!r}")
    return cfg


def run(top: Path, repo: str, base: str, env: dict, integration: bool, log: Path,
        config: Path | None = None) -> tuple[str, str]:
    """(status, reason) of the `ci-parity` check for one worktree; every command's output goes to `log`."""
    cfg = load_config(config).get("repos", {}).get(repo)
    if not cfg:
        return "SKIP", "no CI parity suite for this repo (lane_parity.json)"
    r = Run(top, base, env, integration, log, cfg)
    subs = []
    for suite in cfg.get("suites", []):
        try:
            subs.append(KINDS[suite["kind"]](r, suite))
        except (OSError, re.error, KeyError, ValueError) as e:
            subs.append(Sub(suite.get("id", "?"), "FAIL", f"{type(e).__name__}: {e}"))
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text("".join(r.chunks) or "# no suite ran\n", encoding="utf-8")
    ran = [s for s in subs if s.status != "SKIP" or s.reason]
    if not any(s.status != "SKIP" for s in subs):
        return "SKIP", "the diff touches no CI parity suite input"
    status = next(st for st in ("FAIL", "WARN", "PASS") if any(s.status == st for s in subs))
    return status, "; ".join(f"{s.id} {s.status}" + (f" ({_clip(s.reason, s.status)})" if s.reason else "")
                             for s in ran)


def _clip(text: str, status: str) -> str:
    limit = REASON_MAX * 2 if status == "FAIL" else REASON_MAX  # a failure names what to fix
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 1] + "…"
