#!/usr/bin/env python3
"""PostToolUse hook (AA-1420, S313): after an agent edits a file, run the repo's own formatter on that one file.

Registered for Edit|Write|MultiEdit in .claude/settings.json (through post-edit-format.sh). Goal: a lane does not spend
a CI round on a format-only failure. Rules, all of which must hold before the file is touched:

  0. The checkout is an AA one: its main checkout is the workspace root (the AA-Ecosys checkout that holds this hook)
     or a direct AA-* child of its apps/ or infra/, and the edited tree is that main checkout or a lane worktree directly
     under <root>/.tmp-session/wt/ (after realpath). Any other git checkout (a third-party clone in a scratchpad or
     /tmp, an unpacked archive) gets nothing run: a repo-local formatter or a prettier config there is code nobody
     reviewed, and this hook runs outside the permission check (S313 review).
  1. The file is inside a git checkout, exists, and is not vendored or generated output (node_modules, .venv, build
     folders, a UI kit core copy: those are synced byte for byte from the CIS canonical copy).
  2. A formatter fits the file AND the repo configures it:
       - .py: `ruff format` when a ruff config sits between the file and the checkout top; `black` instead when only
         a [tool.black] section does. The ruff / black of the repo's venv first (only when its realpath stays inside
         that checkout), then PATH.
       - .tf / .tfvars: `terraform fmt -` (terraform on PATH).
       - .js .jsx .ts .tsx .mjs .cjs .css .scss .json: `prettier` only when a prettier config sits between the file
         and the top AND a local node_modules/.bin/prettier exists whose realpath stays inside the checkout (never
         npx, never a download). No AA repo has one
         today, so this path is idle; eslint --fix is never run (its fixes can delete code another edit still needs).
  3. The repo keeps such files formatted: the committed version (HEAD) of this file is already formatted by the same
     tool, or, for a file new to HEAD, the repo's CI / pre-push text runs that formatter (`ruff format`, `black`,
     `terraform fmt`, `prettier`). So a repo that never formatted a file (AA-CIS-App Python) is never reformatted.

The formatter reads the file on stdin and writes the result to stdout; this hook writes it back only to the edited
path, atomically (temp file + os.replace, mode kept), and only if the file did not change meanwhile. It never touches
any other file and never runs a linter's fixes. When it rewrote the file it says so to the agent (re-read before the
next Edit). It never blocks: the wrapper exits 0 whatever happens. Switch: AA_FORMAT_HOOK=off.

Lint in report mode (AA-1425 slice E). After the format step, the same edited file (same rules 0 and 1) is checked by
the repo's own linter, only when the repo's CI / pre-push text runs that linter:
  - .py: `ruff check --no-fix` when CI runs `ruff check` and a ruff config governs the file; else `flake8` when CI runs
    flake8 (its config: the nearest .flake8 / setup.cfg / tox.ini up to the checkout top). The file text goes in on
    stdin, so neither tool reads or writes anything but its config (`--no-cache` for ruff).
  - .js .jsx .ts .tsx .mjs .cjs: `eslint --format json` (never --fix) when CI runs eslint, an eslint config sits
    between the file and the top AND a local node_modules/.bin/eslint whose realpath stays inside the checkout exists.
A tool is tried venv first, then PATH; a candidate that cannot start (a venv moved since it was made) is passed over.
At most LINT_MAX_FINDINGS findings go into the note; a clean file says nothing. The lint record is logged as hook
`post_edit_lint` with outcome lint-clean / lint-findings / no-linter (or lint-failed, lint-no-time, a skip reason).
The lint never blocks, never edits, and runs only in the time left of the hook's 10 s budget. Switch: AA_LINT_HOOK=off.

Test: python3 .claude/hooks/test_post_edit_format.py
"""

from __future__ import annotations

import time

_T0 = time.perf_counter()

import os  # noqa: E402
import re  # noqa: E402
import shutil  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import json  # noqa: E402
import tempfile  # noqa: E402
from dataclasses import dataclass  # noqa: E402
from pathlib import Path  # noqa: E402

CODE_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CODE_ROOT / "tools" / "sync"))
import hookio  # noqa: E402


def _workspace_root() -> Path:
    """The AA-Ecosys main checkout: CODE_ROOT itself, or its main checkout when this hook runs from a lane worktree."""
    repo = hookio.find_repo(CODE_ROOT / ".claude")
    return Path(os.path.realpath(repo.main if repo and repo.main else CODE_ROOT))


WORKSPACE_ROOT = _workspace_root()

EVENT = "PostToolUse"
FORMAT_TIMEOUT_S = 4
MAX_BYTES = 1_000_000
SKIP_PARTS = {"node_modules", ".venv", "venv", ".next", "dist", "build", "out", "__pycache__", ".terraform", "coverage",
              ".git"}
KIT_CORE = re.compile(r"(^|/)(_kit|ui)/core/")
PRETTIER_EXT = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".css", ".scss", ".json"}
PRETTIER_CONFIGS = (".prettierrc", ".prettierrc.json", ".prettierrc.yaml", ".prettierrc.yml", ".prettierrc.js",
                    ".prettierrc.cjs", ".prettierrc.mjs", ".prettierrc.toml", "prettier.config.js",
                    "prettier.config.cjs", "prettier.config.mjs")
VENV_BIN = (".venv/bin", "api/.venv/bin", "backend/.venv/bin")
LINT_TIMEOUT_S = 6  # one linter run; eslint on a CIS page takes ~2 s (S313 measure)
LINT_MAX_FINDINGS = 5
HOOK_BUDGET_S = 9.0  # .claude/settings.json gives this hook 10 s; the lint uses what the format step left
LINT_MIN_S = 1.0  # less time than this left: no lint (lint-no-time)
ESLINT_EXT = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs"}
ESLINT_CONFIGS = ("eslint.config.js", "eslint.config.mjs", "eslint.config.cjs", "eslint.config.ts", "eslint.config.mts",
                  "eslint.config.cts", ".eslintrc", ".eslintrc.js", ".eslintrc.cjs", ".eslintrc.json", ".eslintrc.yml",
                  ".eslintrc.yaml")
FLAKE8_CONFIGS = ((".flake8", ""), ("setup.cfg", "[flake8]"), ("tox.ini", "[flake8]"))
FINDING_LINE = re.compile(r"^(?P<file>.+?):(?P<line>\d+):(?P<col>\d+): (?P<msg>.+)$")
CI_TEXT_GLOBS = (".github/workflows/*.yml", ".github/workflows/*.yaml", "scripts/pre-push.sh", ".githooks/*",
                 ".pre-commit-config.yaml")


@dataclass
class Formatter:
    name: str  # ruff format | black | terraform fmt | prettier
    argv: list[str]  # reads the file on stdin, writes the formatted text to stdout
    cwd: Path
    ci_word: str  # the text the repo's CI / pre-push uses to run it


def _clean_path() -> str:
    """PATH without the Windows folders (/mnt/*: one stat there costs ~4 ms on WSL)."""
    return os.pathsep.join(d for d in os.environ.get("PATH", "").split(os.pathsep) if d and not d.startswith("/mnt/"))


def _real(p: Path | str) -> Path:
    return Path(os.path.realpath(p))


def _within(p: Path, root: Path) -> bool:
    return p == root or root in p.parents


def trusted_checkout(repo: hookio.Repo) -> bool:
    """True for an AA checkout (module docstring, rule 0): main = the workspace root or <root>/apps|infra/AA-<name>, and
    the edited tree = that main checkout or <root>/.tmp-session/wt/<name>. Realpaths, so a symlink cannot sneak in."""
    if repo.main is None:
        return False
    root = WORKSPACE_ROOT
    main, top = _real(repo.main), _real(repo.top)
    if not (main == root or (main.parent in (root / "apps", root / "infra") and main.name.startswith("AA-"))):
        return False
    return top == main or top.parent == root / ".tmp-session" / "wt"


def _repo_local(repo: hookio.Repo, binary: Path) -> bool:
    """A repo-local binary runs only when its realpath stays inside the edited tree or its main checkout."""
    real = _real(binary)
    return any(_within(real, _real(t)) for t in (repo.top, repo.main) if t)


def _tool(repo: hookio.Repo, name: str) -> str | None:
    for top in (repo.top, repo.main):
        for rel in VENV_BIN:
            cand = Path(top) / rel / name if top else None
            if cand and cand.is_file() and _repo_local(repo, cand):
                return str(cand)
    return shutil.which(name, path=_clean_path())


def _dirs_up(path: Path, top: Path):
    for d in (path.parent, *path.parent.parents):
        yield d
        if d == top:
            return


def _read(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def python_formatter(repo: hookio.Repo, path: Path) -> Formatter | None:
    """ruff format when a ruff config governs the file, else black when [tool.black] does; None otherwise."""
    for d in _dirs_up(path, repo.top):
        pyproject = _read(d / "pyproject.toml")
        ruff_cfg = (d / "ruff.toml").is_file() or (d / ".ruff.toml").is_file() or "[tool.ruff" in pyproject
        if ruff_cfg:
            ruff = _tool(repo, "ruff")
            return Formatter("ruff format", [ruff, "format", "--quiet", "--stdin-filename", str(path), "-"], d,
                             "ruff format") if ruff else None
        if "[tool.black]" in pyproject:
            black = _tool(repo, "black")
            return Formatter("black", [black, "--quiet", "--stdin-filename", str(path), "-"], d,
                             "black") if black else None
    return None


def terraform_formatter(repo: hookio.Repo, path: Path) -> Formatter | None:
    tf = shutil.which("terraform", path=_clean_path())
    return Formatter("terraform fmt", [tf, "fmt", "-no-color", "-"], path.parent, "terraform fmt") if tf else None


def _has_prettier_config(d: Path) -> bool:
    if any((d / name).is_file() for name in PRETTIER_CONFIGS):
        return True
    return '"prettier"' in _read(d / "package.json")


def prettier_formatter(repo: hookio.Repo, path: Path) -> Formatter | None:
    """prettier only with a config AND a local install between the file and the checkout top."""
    config_dir = next((d for d in _dirs_up(path, repo.top) if _has_prettier_config(d)), None)
    if config_dir is None:
        return None
    for d in _dirs_up(path, repo.top):
        binary = d / "node_modules" / ".bin" / "prettier"
        if binary.is_file() and _repo_local(repo, binary):
            return Formatter("prettier", [str(binary), "--stdin-filepath", str(path)], config_dir, "prettier")
    return None


def pick_formatter(repo: hookio.Repo, path: Path) -> Formatter | None:
    suffix = path.suffix.lower()
    if suffix == ".py":
        return python_formatter(repo, path)
    if suffix in (".tf", ".tfvars"):
        return terraform_formatter(repo, path)
    if suffix in PRETTIER_EXT:
        return prettier_formatter(repo, path)
    return None


def skipped(rel: str) -> str | None:
    parts = rel.split("/")
    if any(p in SKIP_PARTS for p in parts[:-1]):
        return "vendored-or-build"
    if KIT_CORE.search(rel):
        return "kit-core"
    return None


def run_formatter(fmt: Formatter, text: bytes) -> bytes | None:
    """The formatted bytes, or None when the formatter fails (a syntax error, a timeout, a missing binary)."""
    try:
        res = subprocess.run(fmt.argv, input=text, capture_output=True, timeout=FORMAT_TIMEOUT_S, check=False,
                             cwd=str(fmt.cwd))
    except (OSError, subprocess.TimeoutExpired):
        return None
    if res.returncode != 0 or (not res.stdout and text.strip()):
        return None
    return res.stdout


def committed(repo: hookio.Repo, rel: str) -> bytes | None:
    """The file as committed at HEAD, or None when it is new (or git cannot say)."""
    try:
        res = subprocess.run(["git", "-C", str(repo.top), "show", f"HEAD:{rel}"], capture_output=True,
                             timeout=FORMAT_TIMEOUT_S, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return res.stdout if res.returncode == 0 else None


def ci_runs(repo: hookio.Repo, word: str) -> bool:
    """True when the repo's CI or pre-push text runs the formatter (`ruff format`, `terraform fmt`, ...)."""
    for pattern in CI_TEXT_GLOBS:
        for f in Path(repo.top).glob(pattern):
            if f.is_file() and word in _read(f):
                return True
    return False


def repo_keeps_formatted(repo: hookio.Repo, rel: str, fmt: Formatter) -> tuple[bool, str]:
    """(True, why) when the repo keeps this file formatted by `fmt` (see the module docstring, rule 3)."""
    head = committed(repo, rel)
    if head is not None:
        out = run_formatter(fmt, head)
        if out is None:
            return False, "head-unreadable"
        return (out == head, "head-formatted" if out == head else "head-not-formatted")
    return (True, "ci-runs-it") if ci_runs(repo, fmt.ci_word) else (False, "ci-does-not-run-it")


def write_back(path: Path, before: bytes, after: bytes) -> bool:
    """Replace the file with `after` atomically, only if it still holds `before`. Only this path is written."""
    try:
        if path.read_bytes() != before:
            return False
        fd, tmp = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".fmt", dir=str(path.parent))
        try:
            with os.fdopen(fd, "wb") as fh:
                fh.write(after)
            shutil.copymode(path, tmp)
            if path.read_bytes() != before:
                os.unlink(tmp)
                return False
            os.replace(tmp, path)
        except BaseException:
            if os.path.exists(tmp):
                os.unlink(tmp)
            raise
    except OSError:
        return False
    return True


def run(data: dict) -> tuple[dict, str]:
    """(log record, text for the agent or '')."""
    rec: dict = {"event": EVENT, "hook": "post_edit_format", "session": hookio.session_key(data),
                 "agent": hookio.agent_key(data), "tool": str(data.get("tool_name") or "")}
    path = hookio.edited_path(data)
    repo = hookio.find_repo(path)
    if not repo or not repo.rel:
        rec["outcome"] = "outside-repo"
        return rec, ""
    rec.update({"repo": repo.name, "rel": repo.rel})
    if not trusted_checkout(repo):
        rec["outcome"] = "outside-workspace"
        return rec, ""
    p = Path(path)
    why = skipped(repo.rel)
    if why:
        rec["outcome"] = why
        return rec, ""
    try:
        if not p.is_file() or p.is_symlink() or p.stat().st_size > MAX_BYTES:
            rec["outcome"] = "not-a-plain-file"
            return rec, ""
        before = p.read_bytes()
    except OSError:
        rec["outcome"] = "unreadable"
        return rec, ""
    fmt = pick_formatter(repo, p)
    if fmt is None:
        rec["outcome"] = "no-formatter"
        return rec, ""
    rec["formatter"] = fmt.name
    keeps, reason = repo_keeps_formatted(repo, repo.rel, fmt)
    rec["reason"] = reason
    if not keeps:
        rec["outcome"] = "repo-does-not-format"
        return rec, ""
    after = run_formatter(fmt, before)
    if after is None:
        rec["outcome"] = "formatter-failed"
        return rec, ""
    if after == before:
        rec["outcome"] = "already-formatted"
        return rec, ""
    if not write_back(p, before, after):
        rec["outcome"] = "changed-meanwhile"
        return rec, ""
    rec["outcome"] = "formatted"
    changed = sum(1 for a, b in zip(before.splitlines(), after.splitlines()) if a != b)
    changed += abs(len(before.splitlines()) - len(after.splitlines()))
    rec["lines_changed"] = changed
    return rec, (f"post-edit format: {repo.rel} reformatted with {fmt.name} (about {changed} line(s); the repo's CI "
                 f"checks it). Re-read the file before the next Edit of it.")


# --- lint in report mode (AA-1425 slice E) --------------------------------------------------------------------------


@dataclass
class Linter:
    name: str  # ruff check | flake8 | eslint
    candidates: list[list[str]]  # argv per binary candidate, tried in order until one starts
    cwd: Path
    stdin: bool  # True: the file text goes in on stdin; False: the tool reads the path (eslint, read-only)
    kind: str  # "lines" (path:line:col: message) or "eslint-json"


def _tool_candidates(repo: hookio.Repo, name: str) -> list[str]:
    """Repo venv binaries (realpath inside the checkout) first, then PATH; duplicates dropped."""
    out: list[str] = []
    for top in (repo.top, repo.main):
        for rel in VENV_BIN:
            cand = Path(top) / rel / name if top else None
            if cand and cand.is_file() and _repo_local(repo, cand) and str(cand) not in out:
                out.append(str(cand))
    on_path = shutil.which(name, path=_clean_path())
    if on_path and on_path not in out:
        out.append(on_path)
    return out


def _ruff_config_dir(repo: hookio.Repo, path: Path) -> Path | None:
    for d in _dirs_up(path, repo.top):
        if (d / "ruff.toml").is_file() or (d / ".ruff.toml").is_file() or "[tool.ruff" in _read(d / "pyproject.toml"):
            return d
    return None


def _flake8_config_dir(repo: hookio.Repo, path: Path) -> Path:
    for d in _dirs_up(path, repo.top):
        for name, section in FLAKE8_CONFIGS:
            if (d / name).is_file() and (not section or section in _read(d / name)):
                return d
    return Path(repo.top)


def python_linter(repo: hookio.Repo, path: Path) -> Linter | None:
    """ruff check when CI runs it and a ruff config governs the file; else flake8 when CI runs flake8."""
    ruff_dir = _ruff_config_dir(repo, path)
    if ruff_dir is not None and ci_runs(repo, "ruff check"):
        argv = ["check", "--no-fix", "--no-cache", "--output-format", "concise", "--force-exclude",
                "--stdin-filename", str(path), "-"]
        cands = [[b, *argv] for b in _tool_candidates(repo, "ruff")]
        return Linter("ruff check", cands, ruff_dir, True, "lines") if cands else None
    if ci_runs(repo, "flake8"):
        cwd = _flake8_config_dir(repo, path)
        display = os.path.relpath(path, cwd)
        cands = [[b, "--stdin-display-name", display, "-"] for b in _tool_candidates(repo, "flake8")]
        return Linter("flake8", cands, cwd, True, "lines") if cands else None
    return None


def _eslint_major(binary: Path) -> int:
    """The eslint major version from its package.json (bin -> ../eslint/bin/eslint.js); 0 when unknown."""
    pkg = _real(binary).parent.parent / "package.json"
    try:
        return int(str(json.loads(_read(pkg)).get("version", "0")).split(".")[0])
    except (ValueError, AttributeError):
        return 0


def eslint_linter(repo: hookio.Repo, path: Path) -> Linter | None:
    """eslint (report only) with a config AND a local install between the file and the top, when CI runs eslint."""
    if not ci_runs(repo, "eslint"):
        return None
    config_dir = next((d for d in _dirs_up(path, repo.top) if any((d / n).is_file() for n in ESLINT_CONFIGS)), None)
    if config_dir is None:
        return None
    for d in _dirs_up(path, repo.top):
        binary = d / "node_modules" / ".bin" / "eslint"
        if binary.is_file() and _repo_local(repo, binary):
            argv = [str(binary), "--format", "json"]
            if _eslint_major(binary) >= 9:
                argv.append("--no-warn-ignored")
            return Linter("eslint", [[*argv, str(path)]], config_dir, False, "eslint-json")
    return None


def pick_linter(repo: hookio.Repo, path: Path) -> Linter | None:
    suffix = path.suffix.lower()
    if suffix == ".py":
        return python_linter(repo, path)
    if suffix in ESLINT_EXT:
        return eslint_linter(repo, path)
    return None


def parse_findings(linter: Linter, out: str, rel: str) -> list[str]:
    """The findings as `rel:line:col: message` lines (the tool's own path replaced by the repo-relative one)."""
    found: list[str] = []
    if linter.kind == "eslint-json":
        try:
            results = json.loads(out or "[]")
        except ValueError:
            return []
        for res in results if isinstance(results, list) else []:
            for m in res.get("messages") or []:
                level = "error" if m.get("severity") == 2 else "warning"
                rule = m.get("ruleId") or "parse"
                msg = " ".join(str(m.get("message") or "").split())
                found.append(f"{rel}:{m.get('line', 0)}:{m.get('column', 0)}: {rule} ({level}) {msg}")
        return found
    for line in out.splitlines():
        m = FINDING_LINE.match(line.strip())
        if m:
            found.append(f"{rel}:{m['line']}:{m['col']}: {m['msg'].strip()}")
    return found


def run_linter(linter: Linter, text: bytes, timeout: float) -> tuple[str, str | None]:
    """(outcome, stdout): outcome "ran" with the tool's stdout, or "lint-failed" with None (no candidate started,
    a timeout, or the tool's own error exit: ruff / eslint 2+, flake8 > 1)."""
    for argv in linter.candidates:
        try:
            res = subprocess.run(argv, input=text if linter.stdin else None, capture_output=True, timeout=timeout,
                                 check=False, cwd=str(linter.cwd),
                                 stdin=None if linter.stdin else subprocess.DEVNULL)
        except OSError:
            continue  # a venv binary whose interpreter moved: try the next candidate
        except subprocess.TimeoutExpired:
            return "lint-failed", None
        if res.returncode not in (0, 1):
            return "lint-failed", None
        return "ran", res.stdout.decode("utf-8", errors="replace")
    return "lint-failed", None


def run_lint(data: dict, budget_s: float | None = None) -> tuple[dict, str]:
    """(log record, text for the agent or ''). Same file rules as `run` (0 and 1); never writes anything."""
    rec: dict = {"event": EVENT, "hook": "post_edit_lint", "session": hookio.session_key(data),
                 "agent": hookio.agent_key(data), "tool": str(data.get("tool_name") or "")}
    path = hookio.edited_path(data)
    repo = hookio.find_repo(path)
    if not repo or not repo.rel:
        rec["outcome"] = "outside-repo"
        return rec, ""
    rec.update({"repo": repo.name, "rel": repo.rel})
    if not trusted_checkout(repo):
        rec["outcome"] = "outside-workspace"
        return rec, ""
    why = skipped(repo.rel)
    if why:
        rec["outcome"] = why
        return rec, ""
    p = Path(path)
    try:
        if not p.is_file() or p.is_symlink() or p.stat().st_size > MAX_BYTES:
            rec["outcome"] = "not-a-plain-file"
            return rec, ""
        text = p.read_bytes()
    except OSError:
        rec["outcome"] = "unreadable"
        return rec, ""
    linter = pick_linter(repo, p)
    if linter is None:
        rec["outcome"] = "no-linter"
        return rec, ""
    rec["linter"] = linter.name
    left = (HOOK_BUDGET_S - (time.perf_counter() - _T0)) if budget_s is None else budget_s
    if left < LINT_MIN_S:
        rec["outcome"] = "lint-no-time"
        return rec, ""
    status, out = run_linter(linter, text, min(LINT_TIMEOUT_S, left))
    if out is None:
        rec["outcome"] = status
        return rec, ""
    findings = parse_findings(linter, out, repo.rel)
    rec["findings"] = len(findings)
    if not findings:
        rec["outcome"] = "lint-clean"
        return rec, ""
    rec["outcome"] = "lint-findings"
    rec["codes"] = sorted({f.split(": ", 1)[1].split(" ", 1)[0] for f in findings})[:LINT_MAX_FINDINGS]
    shown = findings[:LINT_MAX_FINDINGS]
    more = len(findings) - len(shown)
    lines = "\n".join(f"  {f}" for f in shown) + (f"\n  ... and {more} more" if more else "")
    return rec, (f"post-edit lint ({linter.name}, report only; the repo's CI runs it): {len(findings)} finding(s) in "
                 f"{repo.rel}:\n{lines}")


def _off(name: str) -> bool:
    return (os.environ.get(name) or "").strip().lower() == "off"


def main() -> int:
    # The 10 s budget counts from this hook call, not from the module import (a test process imports it once and
    # calls main many times: S313, CI ran 374 tests in 16 s and the late lint tests found no time left).
    global _T0
    _T0 = time.perf_counter()
    do_format, do_lint = not _off("AA_FORMAT_HOOK"), not _off("AA_LINT_HOOK")
    if not (do_format or do_lint):
        return 0
    data = hookio.read_event()
    notes: list[str] = []
    for enabled, hook, step in ((do_format, "post_edit_format", run), (do_lint, "post_edit_lint", run_lint)):
        if not enabled:
            continue
        text = ""
        try:
            rec, text = step(data)
        except Exception as e:  # noqa: BLE001 - a hook bug must never trap the agent
            rec = {"event": EVENT, "hook": hook, "agent": hookio.agent_key(data),
                   "error": f"{type(e).__name__}: {e}"[:300]}
        rec["latency_ms"] = round((time.perf_counter() - _T0) * 1000, 1)
        rec["wall_ms"] = hookio.wall_ms()
        hookio.log_event(rec)
        if text:
            notes.append(text)
    if notes:
        print(hookio.context_output(EVENT, "\n".join(notes)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
