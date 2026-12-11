#!/usr/bin/env python3
"""PreToolUse guard for Bash (AA-1024, S271): the shell and ship mistakes that kept repeating become refusals.

The tech lead (S271): writing a lesson line does not stop the mistake; a machine check does. Each rule below cites the
lesson family it replaces (skill/aa-lessons/guards.md) and its message gives the correct form. A lesson line names its
guard as `Guard: hook aa_shell_guard:<RULE-ID>` (skill/aa-lessons/SKILL.md).

Rules (main session and subagents alike; exit 2 refuses, the message goes to stderr):

  PKILL-1  `pkill -f <pattern>`, and `pgrep -f` that feeds kill/xargs or drives an until/while wait loop. The pattern
           also matches the shell that runs the command (its own command line holds the pattern), so the command kills
           itself or the loop never ends (S262 hang, 13 repeats). Also inside `bash -c` and bash heredocs (both are on
           the calling shell's command line; a script file run by path is not). Use TaskStop, `kill <pid>` from a
           PID file, `wait <pid>`.
  ZSH-1    In the Bash tool's top-level shell (zsh here), `for x in $VAR` and `set -- $VAR` do not split $VAR into
           words: the loop runs once with the whole string (S261 silent non-run APPLY loop, S269 wait loop that never
           waited; 14 repeats). Only at the zsh level: the same text inside `bash -c '...'`, a bash heredoc or a script
           run by bash is fine. A zsh array (`VAR=(a b)` in the same command) is fine. Use `for x in ${=VAR}`, a
           `bash -c '...'` wrapper, or a real array.
  ENV-1    `export $(...)`: when the inner command fails or prints nothing, `export` prints the whole environment,
           tokens included (S244). Use the env-no-export pattern (`env -u AWS_PROFILE $(tr ...) <cmd>`, steering
           session-workflow.md).
  SHIP-1   Merges that skip the ship gate or run one PR after the other (S257, S263, S271: 48 hand-written ship
           scripts; a serial wave took ~4 h instead of ~1 h):
           (a) a raw `gh pr merge` (also through `as-app.sh -- gh pr merge`, xargs, bash -c), except `--disable-auto`,
               and the same merge through the API: `gh api` with a writing method on `pulls/<n>/merge`, or
               `gh api graphql` with a mergePullRequest / enqueuePullRequest mutation (dequeuePullRequest stays open);
           (b) the merge-queue wrapper run by hand without --dequeue (it waits for REQUIRED checks only: S263 #1225);
           (c) ship_merge.py inside a shell loop body (between `do` and its `done`) or more than once in one command
               (one call takes every target and runs the queue repos in parallel); a loop before or after the one
               merge call (a checks wait, a deploy check) passes;
           (d) running or sourcing a hand-written .tmp-session / scratchpad script that merges (mergeq / gh pr merge /
               ship_merge / ship_train inside), or a `python3 -c` body that does. The script path may be quoted,
               relative to a `cd`, fed on stdin (`python3 < x.py`, `cat x.sh | bash`), run by `uv run`, or have no
               extension; `bash -n` (syntax check) runs nothing. A Python script counts when it starts processes
               (subprocess, os.system, ...) and holds the merge text, or imports a ship tool, or calls the GraphQL /
               REST merge; a pure text editor that only mentions it passes (S310: a docs editor was refused). A
               Python program fed on a heredoc (`python3 - <<'EOF'`, `cat <<EOF | python3 -`) is read the same way
               (S311; a heredoc that is a script's data, `python3 x.py <<EOF`, is not a program).
           ship_wave.py (parallel by default, chains only for migration -> copy -> apply -> code) and ship_merge.py
           with all targets are the way; neither is refused.
  RAM-1    A heavy command (next build, npm ci, playwright, vitest/jest, tsc, docker build, a pytest run of a whole
           directory or with -n, a UAT node .cjs scenario; a push, the PR opener or ship_wave too, since a push runs
           the repo's pre-push hook: CIS fast mode is about 5,000 unit tests, the S272 crash) while MemAvailable
           < 2 GiB, or < 4 GiB with 3 or more heavy processes already running: the WSL VM ran out of memory and
           killed Claude Code and every lane (S237, S248, S251, S252, S261, S272). The message names what is running.
           In a lane worktree (.tmp-session/wt/**: the current directory after `cd`, `env -C`, `--rootdir` or a test
           path there) a pytest run is refused whatever the free memory when it asks for more than 2 xdist workers
           (`-n N` / `-nN` / `--numprocesses N` with N > 2, or `-n auto|logical`) or collects a whole test
           directory (no test path at all, or `.`, `tests`, `tests/unit`, `tests/integration`, `backend/tests`, ...):
           S276 a lane ran `pytest -n 8 tests/unit` while memory was still fine at the start and the VM swapped.
           A whole directory next to a test file, `-n` in PYTEST_ADDOPTS, `make test` and `tox` count too (S310 M9);
           `npm test` is a heavy command (memory part only); `pytest --version` / `--collect-only` run nothing.
           A lane runs the touched test files, `-n` 2 at most. Override (logged): prefix `AA_RAM_OVERRIDE=1`.
  ECS-1    A raw `aws ecs execute-command`, typed or inside a .tmp-session / scratchpad script the command runs (S237 ...
           S269, 10 repeats): the SSM terminal cuts long output silently and a dropped session can kill the script.
           tools/ecs/ecsx.sh runs the script detached and brings ALL its output back (and resumes a lost start).
           Read-only mentions (grep, cat) pass. Override (the tech lead only): prefix `AA_ECSX_BYPASS=1`; the hook
           then asks for a human confirmation (permissionDecision "ask") instead of refusing, and logs it.
  WT-1     `git worktree add` with a literal relative path, or an absolute one outside .tmp-session/wt/: the path is
           resolved from `-C <repo>` or the current directory, and worktrees landed inside child repos (S246, S247).
           A variable path ($W) passes (it cannot be read statically).
  UAT-1    `git worktree remove <path>` or `rm -r <path>` of a directory whose tools/uat/out/ still holds a PASS UAT take
           (out/<stem>.mp4 + result.json verdict PASS) with no zip in out/packages/ or no .uploaded marker of a clean
           `rclone check` (tools/uat/check_takes_uploaded.py): the take dies with the worktree (S280 REH-08a PASS lost,
           recorded again in S281). Override, logged: prefix `AA_UAT_DISCARD_TAKES=1`.
  KIT-1    A Bash write into a vendored UI kit core copy (`_kit/core/` or `ui/core/` outside the AA-CIS-App canonical
           `frontend/app/_kit/core/`; same path rule as kit-core-edit-guard.sh): a redirection, tee, cp/mv/install/ln/
           rsync target, sed -i / perl -i, dd of=, truncate, a `git apply` / `git am` / `patch` whose patch names such
           a file (or cannot be read, in a checkout that holds a copy), or `python3 -c` opening one for writing (S310
           M11: 28/28 forms passed; only CI caught them). S311 (the S310 review's open cases): a folder that is or
           holds a copy counts for `git checkout <ref> -- <path>` / `git restore --source <ref>` (another version over
           the copy; a restore from the index, `--ours` / `--theirs` and a branch switch pass), `find <dir> -exec
           sed -i|perl -i|cp|sh -c ...` and `<find|ls|git ls-files> | xargs <writer>` (`grep -l` only when its folder
           is inside a copy: it lists the files holding the pattern), and a Python heredoc whose write target (the
           receiver of write_text, open(..., 'w'), shutil.copy/move, os.replace) holds a core path, also through a
           name bound to one. tools/kit/kit-sync.sh is the way to change a copy.
  BG-1     A background job whose stdout goes to /dev/null (`cmd >/dev/null 2>&1 &`, `&>/dev/null &`, `nohup ...
           >/dev/null`): when it fails nobody can tell why (S236, S270). Write a log file under .tmp-session/ or use
           the Bash tool's run_in_background. `&&` after a redirect is not a background job.
  TF-1     `terraform apply|destroy` from a lane worktree (.tmp-session/wt/**) or a checkout that is not on
           main/master: the state then holds code that is not on main, and the next apply from main reverts it.
  PIPE-1   A ship step (ship_*.py, dbmig.sh, the merge-queue wrapper, as-app.sh around `gh pr merge|ready`, `gh workflow
           run`, `gh run rerun` or a writing `gh api`) piped through `| tail`, `| head` or `| tee` and chained on with
           `&&`, without pipefail: the pipeline's exit code is the tail's (0), so the next
           step runs after a failed one (S272 copy_apply after a red merge; S273 tp-027 applied before its registry
           PR merged). Pipefail counts when set earlier in the same shell text (`set -o pipefail`, `set -euo
           pipefail`, zsh `setopt pipefail`) or on the `bash -o pipefail -c` that runs it. Better: one ship_wave.py
           call with a chain (`'cis#N>apply:cis/NNN'`), which stops at the first red step itself.
  GITVAR-1 (core) `git rebase` / `git reset` with an argument that is only an unquoted variable: an empty value
           vanishes and git runs on its default target (S310 root #1232/#1233: `git rebase --onto origin/master $P1`
           with P1 empty dropped the branch's commits). `${P1:?}` or a quoted "$P1" passes. GRD-22.
  OVR-1    An override switch (AA_RAM_OVERRIDE, AA_ECSX_BYPASS, AA_UAT_DISCARD_TAKES, AA_SKIP_GITLEAKS) exported
           (`export`, `declare -x`, `typeset -x`) or written into a shell start-up file: it would then cover every
           later command, not the one it was meant for (S310 hook test M2). Also after `set -a` / `set -o allexport`
           / zsh `setopt allexport`, a plain switch assignment or a sourced file that sets one (S311: allexport turns
           the assignment into an export).

Override switches (AA-1209, S310 hook test M2): a switch counts only as the prefix of the ONE simple command it
covers (`AA_RAM_OVERRIDE=1 pytest ...`; a `cd <dir> &&` before it and `| tail` / `| grep` sinks after it are fine).
`AA_RAM_OVERRIDE=1 true; pytest -n 8 ...`, a bare `AA_RAM_OVERRIDE=1;` or any other command in the same line make it
not count. A subagent's switch never counts (subagent-guardrails.d/50-aa.txt refuses it outright). Every guard log
line carries the agent_id and session_id of the hook input (empty for the main session).

How it reads a command: a small shell lexer blanks quoted text and drops comments and heredoc bodies, so a rule never
fires on text that is only an argument (`grep 'pkill -f' x`); the bodies of `bash -c '...'` / `sh -c` and of
`bash <<EOF` heredocs are read again as bash. Static reading, so a heuristic: a command built at run time (eval, a
variable holding the program name) is not seen.

Split (AA-1103, new-project kit): the generic block (lexer, PKILL-1, ZSH-1, ENV-1, BG-1, WT-1's path check, TF-1,
RAM-1) lives in shell_guard_core.py, which the kit's template repo copies byte for byte and which must stay free of AA
names; this file is the AA block: SHIP-1, ECS-1, UAT-1, PIPE-1, the AA workspace path for WT-1, the AA fix texts and
the AA wrappers (as-app.sh) and push tools registered on the core. A generic rule change goes into the core (with a
test in test_shell_guard_core.py); an AA rule stays here.

Failure: unreadable input passes (exit 0); an error inside the hook passes with a warning on stderr (this hook saves an
agent from a mistake; root CI runs its tests, AA-1024 G5). Refusals are appended to .tmp-session/guard-hits.log.

Test: python3 .claude/hooks/test_aa_shell_guard.py. Replay over past transcripts (hit counts and false
positives): python3 .claude/hooks/replay_shell_guard.py.
"""

from __future__ import annotations

import json
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path

import shell_guard_core as core
from shell_guard_core import (  # noqa: F401  (re-exported: the tests, lane_start_guard and replay use them from here)
    DIR_CHANGERS, KEYWORDS, MAX_SCRIPT_BYTES, UNKNOWN_DIR, Scan, Text, _cd, _in_worktree, _move, _pytest_args,
    _pytest_targets, _rule_background, _rule_env, _rule_git_empty_var, _rule_pkill, _rule_zsh, _unknown,
    _xdist_workers,
    commands_with_loop_depth, heavy_command, lane_pytest_check, mem_available_mib, processes, program, scan,
    simple_commands, tf_check, texts_of, worktree_check,
)

ROOT = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parents[2])
HITS_LOG = ROOT / ".tmp-session" / "guard-hits.log"

# AA wrappers and push tools the generic rules must see through (RAM-1 heavy commands, program()).
core.DASHDASH_WRAPPERS["as-app.sh"] = ("--repos",)
core.PUSHERS.update({"ship_open_prs.py", "ship_wave.py"})


# --- AA rules ----------------------------------------------------------------------------------------------------

LESSONS = "skill/aa-lessons/guards.md"




MERGE_IN_SCRIPT = re.compile(
    r"mergeq\.sh|\bgh\s+pr\s+merge\b|[\"']gh[\"']\s*,\s*[\"']pr[\"']\s*,\s*[\"']merge[\"']|\bship_(?:merge|train)\b"
    r"|\b(?:merge|enqueue)PullRequest\b|\bpulls/[^\s/'\"]+/merge\b(?!/)")
# A merge through the API (S271 review: `as-app.sh -- gh api -X PUT repos/<org>/<repo>/pulls/<n>/merge`, 3 times in
# the transcripts). Read from the raw text: scan() blanks a quoted path or GraphQL query.
API_REST_MERGE = re.compile(r"\bpulls/[^\s/'\"]+/merge\b(?!/)")
API_GQL_MERGE = re.compile(r"\b(?:merge|enqueue)PullRequest\b")
API_FIELD_FLAGS = ("-f", "-F", "--field", "--raw-field", "--input")


def _api_method(args: list[str]) -> str:
    """The HTTP method of a `gh api` call: -X/--method, else POST when fields are given, else GET."""
    for i, a in enumerate(args):
        if a in ("-X", "--method") and i + 1 < len(args):
            return args[i + 1].upper()
        if a.startswith("--method="):
            return a.split("=", 1)[1].upper()
        if a.startswith("-X") and len(a) > 2:
            return a[2:].upper()
    if any(a in API_FIELD_FLAGS or a.startswith(("-f", "-F", "--field=", "--raw-field=", "--input=")) for a in args):
        return "POST"
    return "GET"


def _is_ship_merge(prog: str, args: list[str]) -> bool:
    if prog == "ship_merge.py":
        return True
    if re.fullmatch(r"python[0-9.]*", prog):
        return any(os.path.basename(a) == "ship_merge.py" for a in args[:3]) or (
            "-m" in args[:2] and any(a.rsplit(".", 1)[-1] == "ship_merge" for a in args[:3]))
    return False


def _aws_service_op(args: list[str]) -> tuple[str, str]:
    """(service, operation) of an aws CLI call, past its global options."""
    w = [a for a in args if a]
    i = 0
    while i < len(w) and w[i].startswith("-"):
        # --profile x / --region x take a value; --debug / --no-cli-pager do not (a value never starts with '-')
        i += 2 if "=" not in w[i] and i + 1 < len(w) and not w[i + 1].startswith("-") and w[i] not in (
            "--debug", "--no-cli-pager", "--no-paginate", "--no-verify-ssl", "--no-sign-request") else 1
    rest = w[i:]
    return (rest[0] if rest else "", rest[1] if len(rest) > 1 else "")


def _rule_ecs_exec(t: Text) -> str | None:
    for words in simple_commands(t.skeleton):
        prog, args = program(words)
        if prog == "aws" and _aws_service_op(args) == ("ecs", "execute-command"):
            return "a raw `aws ecs execute-command`"
    for where, body in _python_programs(t.raw):
        if script_runs_ecs_exec(Path("python-c.py"), body if where.endswith("-c`") else _strip_comments(body)):
            return f"a raw `aws ecs execute-command` inside {where}"
    return None


# A Python script runs ECS exec through an argv list (["aws", ..., "ecs", "execute-command", ...]) or a command string
# handed to subprocess / os.system on the same line. A string that only mentions the command (a print, a help text) is
# not a call (S272 review: print("If ecsx fails, the fallback is: aws ecs execute-command ...") was refused).
PY_ECS_ARGV = re.compile(r"[\"']ecs[\"']\s*,\s*[\"']execute-command[\"']")
PY_RUNNER = r"(?:\bsubprocess\.\w+|\bos\.(?:system|popen)|\bPopen|\bcheck_output|\bcheck_call|\brun)\s*\(\s*"
# The command string must START with aws (a `timeout N` in front allowed): `run("echo aws ecs execute-command")` and a
# message that only mentions the command are not calls (S272 review, the ECS-1 string-literal minor).
PY_ECS_CMD = r"[rfbuRFBU]*[\"']\s*(?:timeout\s+\S+\s+)?aws\b[^\n]*\becs\s+execute-command\b"
PY_ECS_SHELL = re.compile(PY_RUNNER + PY_ECS_CMD)
# A command string assigned to a variable counts only when that variable is then handed to a runner
# (`cmd = f"aws ecs execute-command ..."` + `subprocess.run(cmd, shell=True)`), never a HELP / log message.
PY_ECS_ASSIGN = re.compile(r"^\s*([A-Za-z_]\w*)\s*=\s*" + PY_ECS_CMD, re.MULTILINE)


def script_runs_ecs_exec(path: Path, code: str) -> bool:
    """ECS-1 inside a script: a shell script is read like a typed command (quoted text blanked, so an `echo "...aws ecs
    execute-command..."` is not a call); a Python script only through an argv list, a subprocess / os.system call on
    an aws command string, or such a string kept in a variable that a runner (or shlex.split) then gets."""
    if path.suffix == ".py":
        if PY_ECS_ARGV.search(code) or PY_ECS_SHELL.search(code):
            return True
        for m in PY_ECS_ASSIGN.finditer(code):
            name = re.escape(m.group(1))
            if re.search(PY_RUNNER + r"(?:shlex\.split\(\s*)?" + name + r"\b", code):
                return True
        return False
    return any(_rule_ecs_exec(t) for t in texts_of(code, "bash", str(path)))


WORKSPACE = "/home/nghiep/projects/AA-Ecosys"  # the canonical lane path the lane template prescribes


def _wt_bases() -> tuple[str, ...]:
    return tuple(dict.fromkeys(f"{r}/.tmp-session/wt/" for r in (str(ROOT), WORKSPACE)))



TAKES_TOOL = Path(__file__).resolve().parents[2] / "tools" / "uat" / "check_takes_uploaded.py"
RM_RECURSIVE = re.compile(r"^-(?:[a-zA-Z]*[rR][a-zA-Z]*)$|^--recursive$")


TAKES_MODULE = "_uat1_check_takes_uploaded"  # private name: never the module a test or tool imported itself


def _load_takes_tool():
    """tools/uat/check_takes_uploaded.py as a module. It must sit in sys.modules BEFORE exec_module: its dataclasses
    look their module up there while the class is built (S310 hook test H2: without it every load raised
    AttributeError on Python 3.12, the error was swallowed and UAT-1 never refused anything)."""
    import importlib.util
    mod = sys.modules.get(TAKES_MODULE)
    if mod is not None:
        return mod
    spec = importlib.util.spec_from_file_location(TAKES_MODULE, TAKES_TOOL)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load {TAKES_TOOL}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    try:
        spec.loader.exec_module(mod)
    except BaseException:
        sys.modules.pop(spec.name, None)
        raise
    return mod


def _pending_takes(path: Path) -> list[str]:
    """PASS UAT takes under <path>/tools/uat/out without a checked upload (tools/uat/check_takes_uploaded.py). When the
    tool cannot be loaded or fails, the removal still goes on (a broken tool must not block every worktree removal),
    but never silently: the error goes to stderr and to the guard log as rule "UAT-1 internal"."""
    try:
        mod = _load_takes_tool()
        return [t.stem for t in mod.pending_takes(mod.uat_dir(path))]
    except Exception as e:  # noqa: BLE001 - logged below, not swallowed
        what = f"{type(e).__name__}: {e} (checking {path}; removal not blocked)"
        print(f"aa_shell_guard: UAT-1 internal error {what}", file=sys.stderr)
        _log("UAT-1 internal", what)
        return []


def takes_check(t: Text, here: Path) -> str | None:
    """UAT-1: `git worktree remove <path>` or `rm -r <path>` of a directory whose tools/uat/out still holds a PASS take
    that was never packaged + rclone-checked (lesson S280/S281: REH-08a lost with its worktree). cd / -C tracked; a
    variable or quoted path is not readable here and passes."""
    for words in simple_commands(t.skeleton):
        prog, args = program(words)
        if prog in DIR_CHANGERS:
            here = _move(here, prog, args)
            continue
        targets: list[tuple[str, Path]] = []
        if prog == "git":
            a, base = list(args), here
            while a and a[0].startswith("-"):
                if a[0] == "-C" and len(a) > 1:
                    base = _cd(base, a[1:2])
                a = a[2:] if a[0] in ("-C", "-c") else a[1:]
            if a[:2] != ["worktree", "remove"]:
                continue
            paths = [x for x in a[2:] if not x.startswith("-")][:1]
            targets = [("git worktree remove", base) for _ in paths]
            what = paths
        elif prog == "rm" and any(RM_RECURSIVE.match(x) for x in args):
            what = [x for x in args if not x.startswith("-")]
            targets = [("rm -r", here) for _ in what]
        else:
            continue
        for path, (verb, base) in zip(what, targets):
            if path.startswith(("$", '"', "'", "`")) or "$" in path or "*" in path:
                continue
            if path.startswith("~"):
                path = os.path.expanduser(path)
            if not path.startswith("/") and _unknown(base):
                continue
            full = Path(os.path.normpath(path if path.startswith("/") else str(base / path)))
            if not (full / "tools" / "uat" / "out").is_dir():
                continue
            pending = _pending_takes(full)
            if pending:
                more = f" (+{len(pending) - 5} more)" if len(pending) > 5 else ""
                return (f"`{verb} {path}`: {len(pending)} PASS UAT take(s) in {full}/tools/uat/out not packaged + "
                        f"uploaded: {', '.join(pending[:5])}{more}")
    return None


# --- KIT-1: Bash writes into a vendored UI kit core copy (S310 hook test M11) ------------------------------------
# The kit guard (kit-core-edit-guard.sh) sees only the Edit/Write tools; `sed -i`, `cp`, `tee`, `cat > ... <<EOF`,
# `git apply` or `python3 -c "open(..., 'w')"` into apps/<app>/.../_kit/core/ went through (28/28 forms). Same path
# rule as the kit guard (kit_core_edit_guard.check): any `_kit/core/` or `ui/core/` folder outside the CIS canonical
# copy. tools/kit/kit-sync.sh is the way to change a copy (its own writes run inside the script, unseen here).
_KIT_CORE = re.compile(r"(?:^|/)(?:_kit|ui)/core(?:/|$)")
_REDIRECT_TARGET = re.compile(r"(?:^|[^<&\d])\d?(?:>>?|>\||&>>?)\s*([^\s;&|<>()]+)")
_COPIERS = frozenset({"cp", "mv", "install", "ln", "rsync"})
_IN_PLACE = frozenset({"sed", "gsed", "perl"})
_PATCHERS = ("apply", "am")
_PY_WRITE = re.compile(r"write_text|write_bytes|\bopen\s*\([^)]*,\s*[rbu]*[\"'][rbt]*[wax+]")
_PY_STR = re.compile(r"[\"']([^\"'\n]*(?:_kit|ui)/core/[^\"'\n]*)[\"']")


def _kit_core_refusal(path: str, here: Path) -> str | None:
    import kit_core_edit_guard as kit
    if path.startswith(("$", "`")) or "$" in path:
        return None
    if path == "~" or path.startswith("~/"):
        path = os.path.expanduser(path)
    if _unknown(here) and not path.startswith("/") and os.path.normpath(path).startswith(kit.CANON_REL):
        return None  # `cd $WT && sed -i ... frontend/app/_kit/core/x`: only the CIS checkout has that layout
    cwd = "/" if _unknown(here) else str(here)
    if path.endswith("/") or os.path.isdir(os.path.join(cwd, path)):
        path = path.rstrip("/") + "/new-file"  # `cp x <core dir>/`: a file lands inside the folder
    full = os.path.normpath(os.path.join(cwd, os.path.expanduser(path)))
    m = re.search(r"^(.*/\.tmp-session/wt/[^/]+)/" + re.escape(kit.CANON_REL), full)
    if m and not os.path.isdir(m.group(1)):
        return None  # a CIS worktree the same command creates (`git worktree add ... && cd <wt> && sed -i ...`)
    return kit.check({"tool_name": "Write", "tool_input": {"file_path": path}, "cwd": cwd})


def _patch_paths(text: str) -> list[str]:
    return re.findall(r"^(?:\+\+\+|---) [ab]/(\S+)", text, re.MULTILINE) + re.findall(
        r"^diff --git a/\S+ b/(\S+)", text, re.MULTILINE)


def _write_targets(words: list[str], seg: str, here: Path) -> list[tuple[str, Path]]:
    """(path, base directory) of the files one simple command writes: redirections, tee, cp/mv/install/ln/rsync
    targets, sed -i / perl -i files, dd of=, truncate, and the files a `git apply` / `patch` patch names."""
    prog, args = program(words)
    out = [(m.group(1), here) for m in _REDIRECT_TARGET.finditer(seg) if not m.group(1).startswith("&")]
    kept: list[str] = []  # the arguments without redirections (`cp a b 2> log`: the target is b)
    skip = False
    for a in args:
        if skip:
            skip = False
        elif re.fullmatch(r"\d?(?:>>?|>\||&>>?|<<?<?|>&|<&)", a):
            skip = True
        elif not re.match(r"\d?(?:[<>]|&>)", a):
            kept.append(a)
    args = kept
    plain = [a for a in args if not a.startswith("-")]
    if prog == "tee":
        out += [(a, here) for a in plain]
    elif prog in _COPIERS and plain:
        tdir = next((args[i + 1] for i, a in enumerate(args[:-1]) if a in ("-t", "--target-directory")), None)
        out.append((tdir or plain[-1], here))
    elif prog in _IN_PLACE and any(re.fullmatch(r"-[A-Za-z]*i\S*|--in-place\S*", a) for a in args):
        out += [(a, here) for a in plain]
    elif prog == "dd":
        out += [(a[3:], here) for a in args if a.startswith("of=")]
    elif prog == "truncate":
        out += [(a, here) for a in plain]
    elif prog in ("git", "patch"):
        a, base = list(args), here
        if prog == "git":
            while a and a[0].startswith("-"):
                if a[0] == "-C" and len(a) > 1:
                    base = _cd(base, a[1:2])
                a = a[2:] if a[0] in ("-C", "-c") else a[1:]
            if not a or a[0] not in _PATCHERS:
                return out
            a = a[1:]
        if {"--check", "--stat", "--numstat", "--summary", "--dry-run"} & set(a) and "--apply" not in a:
            return out  # reads the patch, writes nothing
        files = [x for x in a if not x.startswith("-")] + re.findall(r"<\s*([^\s;&|<>()]+)", seg)
        bodies = [_read(Path(f) if f.startswith("/") else (base / f)) if not _unknown(base) else None for f in files]
        if not files or None in bodies:
            out.append((UNREAD_PATCH, base))  # a patch from a pipe, a variable or a missing file
        for body in bodies:
            out += [(p, base) for p in _patch_paths(body or "")]
    return out


UNREAD_PATCH = "<patch this guard cannot read>"


def _holds_vendored_core(base: Path) -> bool:
    """The checkout at `base` holds a vendored kit core copy (any repo but AA-CIS-App with a _kit/core or ui/core)."""
    import kit_core_edit_guard as kit
    if _unknown(base):
        return False  # `cd $W && git apply -` (a session-close copy into a root worktree): the checkout is unknown
    top =kit._git(str(base), "rev-parse", "--show-toplevel") if base.is_dir() else ""
    if not top:
        return False
    if re.search(r"[/:]AA-CIS-App(\.git)?/?$", kit._git(top, "remote", "get-url", "origin")):
        return False
    try:
        subs = [""] + [d + "/" for d in os.listdir(top) if not d.startswith(".") and d != "node_modules"]
    except OSError:
        return True
    # copies live at <top>/<app dir>/app/_kit/core or <top>/<app dir>/ui/core (web/, frontend/, portal/)
    return any(os.path.isdir(os.path.join(top, s + mid + kind, "core"))
               for s in subs for mid in ("", "app/", "src/") for kind in ("_kit", "ui"))


# --- KIT-1, S311 (the S310 review's open cases): writes that name a folder or a source, not a core file ------------
# `git -C <copy> checkout <ref> -- .` / `git restore --source <ref> <path>` (another version over the copy),
# `find <copy> -exec sed -i ... {} +` and `find|grep -l ... | xargs sed -i` (every file under a folder), and a Python
# heredoc that writes a core file. A folder counts when it is, or holds, a vendored core copy (bounded walk).
_WALK_SKIP = frozenset({"node_modules", "__pycache__", "dist", "build", "out", "coverage", "venv", "target"})
_WALK_MAX_DIRS = 20000


def _vendored_cores_under(d: str, depth: int = 6) -> list[str]:
    """Every `_kit/core` / `ui/core` folder at most `depth` levels under d (hidden folders, node_modules and build
    output skipped; at most _WALK_MAX_DIRS folders read)."""
    found: list[str] = []
    stack = [(d, 0)]
    seen = 0
    while stack and seen < _WALK_MAX_DIRS:
        cur, k = stack.pop()
        seen += 1
        try:
            entries = list(os.scandir(cur))
        except OSError:
            continue
        for e in entries:
            try:
                if not e.is_dir(follow_symlinks=False) or e.name.startswith(".") or e.name in _WALK_SKIP:
                    continue
            except OSError:
                continue
            if e.name == "core" and os.path.basename(cur) in ("_kit", "ui"):
                found.append(e.path)
            elif k < depth:
                stack.append((e.path, k + 1))
    return found


def _covers_vendored_core(path: str, base: Path, holders: bool = True) -> bool:
    """The path (a file, a folder or a glob) is inside a vendored core copy, or (holders) is a folder that holds one."""
    if not path or path.startswith(("$", "`")) or "$" in path:
        return False
    p = os.path.expanduser(path)
    if not p.startswith("/"):
        if _unknown(base):
            return False
        p = os.path.join(str(base), p)
    full = os.path.normpath(p)
    m = re.search(r"^(.*?(?:^|/)(?:_kit|ui)/core)(?:/|$)", full)
    if m:
        return bool(_kit_core_refusal(m.group(1) + "/kit-file", Path("/")))
    if holders and os.path.isdir(full):
        return any(_kit_core_refusal(c + "/kit-file", Path("/")) for c in _vendored_cores_under(full))
    return False


def _unreadable_path(w: str) -> bool:
    return "$" in w or "`" in w or w in ('""', "''")


def _git_source_pathspecs(a: list[str]) -> tuple[str, list[str]] | None:
    """(source, pathspecs) of `git checkout <tree-ish> [--] <paths>` / `git restore --source <tree-ish> <paths>`
    (`a` starts at the subcommand). None: no other version is written (a branch switch, `checkout -- <path>` from the
    index, `--ours` / `--theirs` in a merge, `restore` without a source)."""
    sub, rest = a[0], a[1:]
    if sub == "restore":
        source, paths, i = None, [], 0
        while i < len(rest):
            w = rest[i]
            if w in ("-s", "--source") and i + 1 < len(rest):
                source, i = rest[i + 1], i + 2
                continue
            if w.startswith("--source="):
                source = w.split("=", 1)[1]
            elif re.fullmatch(r"-s\S+", w):
                source = w[2:]
            elif w == "--":
                paths += rest[i + 1:]
                break
            elif not w.startswith("-"):
                paths.append(w)
            i += 1
        return (source, paths) if source is not None else None
    if sub != "checkout":
        return None
    if any(w in ("-b", "-B", "--orphan", "--ours", "--theirs", "-m", "--merge", "--detach") for w in rest):
        return None
    if "--" in rest:
        k = rest.index("--")
        before = [w for w in rest[:k] if not w.startswith("-")]
        return (before[0], rest[k + 1:]) if before else None
    pos = [w for w in rest if not w.startswith("-")]
    return (pos[0], pos[1:]) if len(pos) >= 2 else None


_FIND_EXEC = ("-exec", "-execdir", "-ok", "-okdir")
_LISTERS_L = re.compile(r"-[A-Za-z]*[lL][A-Za-z]*|--files-with(?:out)?-match(?:es)?")


def _writes_files(words: list[str]) -> bool:
    """The command writes the file names it is given: sed -i / perl -i, a copier, tee, truncate, or a shell body
    (`sh -c '...'`, unreadable here)."""
    if not words:
        return False
    prog, args = program(words)
    if prog in _IN_PLACE:
        return any(re.fullmatch(r"-[A-Za-z]*i\S*|--in-place\S*", a) for a in args)
    if prog in _COPIERS or prog in ("tee", "truncate"):
        return True
    return os.path.basename(words[0]) in core.SHELLS and any(re.fullmatch(r"-[A-Za-z]*c[A-Za-z]*", a) for a in args)


# grep -l / rg -l list only the files that hold the pattern, so a folder above a copy counts only when the folder
# itself is in the copy (S311 replay: `grep -rl "<old text>" . | xargs sed -i ...` from an app checkout did not touch
# the kit); find, ls and git ls-files list every file, so a folder that holds a copy counts.
CONTENT_LISTERS = frozenset({"grep", "egrep", "rg"})


def _listed_roots(words: list[str]) -> list[str] | None:
    """The folders a file-listing command walks (find, grep -l / rg -l, ls, git ls-files), else None."""
    prog, args = program(words)
    if prog == "find":
        roots = []
        for w in args:
            if w.startswith("-") or w in ("(", "!", "\\(", "\\!"):
                break
            roots.append(w)
        return roots or ["."]
    if prog in ("grep", "egrep", "rg") and any(_LISTERS_L.fullmatch(a) for a in args):
        pos = [a for a in args if not a.startswith("-")]
        explicit = any(a in ("-e", "-f", "--regexp") or a.startswith(("--regexp=", "-e")) for a in args)
        paths = pos if explicit else pos[1:]
        return paths or ["."]
    if prog == "ls":
        return [a for a in args if not a.startswith("-")] or ["."]
    if prog == "git" and "ls-files" in args:
        return ["."]
    return None


def _tree_write(words: list[str], here: Path, listed: list[tuple[str, Path, bool]]) -> str | None:
    """KIT-1 for writes that name folders: a git checkout/restore from another version, find -exec <writer>, and
    xargs <writer> fed by a listing command earlier in the line. The detail, else None."""
    prog, args = program(words)
    if prog == "git":
        a, base = list(args), here
        while a and a[0].startswith("-"):
            if a[0] == "-C" and len(a) > 1:
                base = _cd(base, a[1:2])
            a = a[2:] if a[0] in ("-C", "-c") else a[1:]
        got = _git_source_pathspecs(a) if a else None
        if got is None:
            return None
        source, paths = got
        if any(_unreadable_path(p) for p in paths) and _holds_vendored_core(base):
            return f"`git {a[0]}` from {source} with a path this guard cannot read, in a checkout that holds a copy"
        hit = next((p for p in paths if _covers_vendored_core(p, base)), None)
        return f"`git {a[0]}` writes {source}'s version over {hit}" if hit else None
    if prog == "find":
        for i, w in enumerate(args):
            if w in _FIND_EXEC and _writes_files(args[i + 1:]):
                hit = next((r for r in _listed_roots(words) or [] if _covers_vendored_core(r, here)), None)
                if hit:
                    return f"`find {hit} {w} {' '.join(args[i + 1:i + 3])} ...` rewrites every file under it"
        return None
    xi = next((i for i, w in enumerate(words[:4]) if os.path.basename(w) == "xargs"), None)
    if xi is None or not listed:
        return None
    inner = words[xi + 1:]
    while inner and inner[0].startswith("-"):
        inner = inner[2:] if inner[0] in ("-n", "-I", "-P", "-L", "-d", "-s", "-E", "-a") else inner[1:]
    if _writes_files(inner):
        hit = next((r for r, b, holders in listed if _covers_vendored_core(r, b, holders)), None)
        if hit:
            return f"`xargs {' '.join(inner[:2])}` rewrites the files listed under {hit}"
    return None


_PY_WRITE_CALL = re.compile(r"\.\s*write_(?:text|bytes)\s*\(|\bopen\s*\(|\bshutil\s*\.\s*(?:copy\w*|move)\s*\("
                            r"|\bos\s*\.\s*(?:replace|rename)\s*\(|\.\s*rename\s*\(")
_PY_CORE_STR = re.compile(r"[rbfuRBFU]*[\"']([^\"'\n]*(?:_kit|ui)/core(?:/[^\"'\n]*)?)[\"']")
_PY_ASSIGN = re.compile(r"^\s*(?:for\s+([A-Za-z_]\w*)\s+in\s+|([A-Za-z_]\w*)\s*(?::[^=\n]*)?=(?!=)\s*)(.*)$")


def _py_targets(line: str) -> list[str]:
    """The parts of one Python line that name a file it writes: the receiver of .write_text/.write_bytes, the first
    argument of open(..., 'w'|'a'|'x'|'+'), the destination of shutil.copy*/move, os.replace/rename and .rename()."""
    out = []
    for m in re.finditer(r"\.\s*write_(?:text|bytes)\s*\(", line):
        out.append(line[:m.start()])
    for m in re.finditer(r"\bopen\s*\(([^,)]*),\s*(?:mode\s*=\s*)?[rbu]*[\"']([^\"']*)[\"']", line):
        if re.search(r"[wax+]", m.group(2)):
            out.append(m.group(1))
    for m in re.finditer(r"(?:\bshutil\s*\.\s*(?:copy\w*|move)|\bos\s*\.\s*(?:replace|rename))\s*\([^,]*,([^)]*)",
                         line):
        out.append(m.group(1))
    for m in re.finditer(r"\.\s*rename\s*\(([^)]*)", line):
        out.append(m.group(1))
    return out


_PY_PATH_USE = r"(?:{n}\s*/|/\s*{n}\b|Path\(\s*{n}\b|join\([^)\n]*\b{n}\b|\b{n}\s*\.\s*(?:glob|rglob|iterdir|joinpath|" \
               r"with_name|with_suffix|parent|resolve)\b|^\s*\(?\s*{n}\s*\)?\s*$)"


def _py_core_write(code: str, here: Path) -> str | None:
    """A Python program writes into a vendored core copy: a write target (see _py_targets) holds a core path literal,
    or a name bound to one (`core = Path('.../_kit/core')`, then `core / 'x'`, `for p in core.glob(...)`)."""
    lines = code.splitlines()
    bound: dict[str, str] = {}
    for _ in range(3):  # names bound through other names (`p = core / name`)
        for ln in lines:
            m = _PY_ASSIGN.match(ln)
            if not m:
                continue
            name, rhs = m.group(1) or m.group(2), m.group(3)
            if name in bound:
                continue
            lit = next(iter(_PY_CORE_STR.findall(rhs)), None) or next(
                (v for n, v in bound.items() if re.search(_PY_PATH_USE.format(n=re.escape(n)), rhs)), None)
            if lit:
                bound[name] = lit
    for ln in lines:
        if not _PY_WRITE_CALL.search(ln):
            continue
        for part in _py_targets(ln):
            cands = _PY_CORE_STR.findall(part) + [v for n, v in bound.items() if re.search(rf"\b{re.escape(n)}\b",
                                                                                            part)]
            for p in cands:
                if _covers_vendored_core(p, here):
                    return p
    return None


def kit_check(t: Text, here: Path) -> str | None:
    """KIT-1: a Bash write into a vendored kit core copy (cd / -C tracked)."""
    for body in python_c_bodies(t.raw):
        if _PY_WRITE.search(body):
            for p in _PY_STR.findall(body):
                if _kit_core_refusal(p, here):
                    return f"`python3 -c` writes {p}, a vendored copy of the UI kit core"
    dirs = _heredoc_dirs(t, here)
    for n, body in _python_heredocs(t.raw):
        p = _py_core_write(body, dirs[n] if n < len(dirs) else (dirs[-1] if dirs else here))
        if p:
            return f"a `python3 <<EOF` heredoc writes {p}, a vendored copy of the UI kit core"
    start = here
    listed: list[tuple[str, Path, bool]] = []  # (folder, base, a folder above a copy counts) of earlier listings
    for seg in core.SEPARATORS.split(t.skeleton):
        words = seg.split()
        while words and words[0] in KEYWORDS:
            words = words[1:]
        if not words:
            continue
        prog, args = program(words)
        if prog in DIR_CHANGERS:
            here = _move(here, prog, args)
            continue
        if prog == "kit-sync.sh":
            continue
        hit = _tree_write(words, here, listed)
        if hit:
            return f"{hit} (it is, or holds, a vendored copy of the UI kit core)"
        listed += [(r, here, program(words)[0] not in CONTENT_LISTERS) for r in _listed_roots(words) or []]
    return _kit_file_writes(t, start)


def _kit_file_writes(t: Text, here: Path) -> str | None:
    for seg in core.SEPARATORS.split(t.skeleton):
        words = seg.split()
        while words and words[0] in KEYWORDS:
            words = words[1:]
        if not words:
            continue
        prog, args = program(words)
        if prog in DIR_CHANGERS:
            here = _move(here, prog, args)
            continue
        if prog == "kit-sync.sh":
            continue  # the sanctioned way to update every copy
        for path, base in _write_targets(words, seg, here):
            if path == UNREAD_PATCH:
                if _holds_vendored_core(base):
                    return (f"`{prog} {' '.join(args[:2])}` with a patch this guard cannot read, in a checkout that "
                            f"holds a vendored copy of the UI kit core")
                continue
            # S310 review C3: resolve the target against the directory `cd` moved to before the folder test, so
            # `cd <copy>/_kit/core && sed -i ... Badge.tsx` and a `/./` segment count
            probe = path
            if not path.startswith(("$", "`")) and "$" not in path:
                probe = os.path.expanduser(path)
                if not probe.startswith("/") and not _unknown(base):
                    probe = os.path.join(str(base), probe)
                probe = os.path.normpath(probe)
            if _KIT_CORE.search(probe) and _kit_core_refusal(path, base):
                return f"a write into {path}, a vendored copy of the UI kit core"
    return None



def _rule_ship_command(t: Text) -> str | None:
    for where, body in _python_programs(t.raw):
        if script_merges(Path("python-c.py"), body if where.endswith("-c`") else _strip_comments(body)):
            return (f"a merge inside {where} (it skips the ship gate); use `python3 tools/github/ship_merge.py "
                    "<Repo>#<pr> ...` or `ship_wave.py`")
    merges = 0
    looped = 0
    for words, depth in commands_with_loop_depth(t.skeleton):
        prog, args = program(words)
        if prog == "gh" and args[:2] == ["pr", "merge"] and "--disable-auto" not in args:
            return ("a raw `gh pr merge` (it skips the ship gate: every check green, settle re-read, deletions, DIRTY); "
                    "use `python3 tools/github/ship_merge.py <Repo>#<pr> ...` or `ship_wave.py`")
        if prog == "gh" and args[:1] == ["api"]:
            if "graphql" in args and API_GQL_MERGE.search(t.raw):
                return ("a merge through `gh api graphql` (mergePullRequest / enqueuePullRequest skips the ship gate); "
                        "use `python3 tools/github/ship_merge.py <Repo>#<pr> ...` or `ship_wave.py`")
            if API_REST_MERGE.search(t.raw) and _api_method(args[1:]) != "GET":
                return ("a merge through `gh api ... pulls/<n>/merge` (the REST merge skips the ship gate); "
                        "use `python3 tools/github/ship_merge.py <Repo>#<pr> ...` or `ship_wave.py`")
        if prog == "mergeq.sh" and "--dequeue" not in args:
            return ("the merge-queue wrapper run by hand (it waits for required checks only); use "
                    "`python3 tools/github/ship_merge.py <Repo>#<pr> ...` or `ship_wave.py` (--dequeue stays open)")
        if _is_ship_merge(prog, args):
            merges += 1
            looped += depth > 0
    if merges >= 2:
        return ("ship_merge.py called more than once in one command (serial shipping); give ONE call every target "
                "(queue repos run in parallel), or `ship_wave.py` for migration chains")
    if looped:  # only a merge between a loop's `do` and its `done` (or in a while/until condition)
        return ("ship_merge.py inside a shell loop (one PR after the other); give ONE call every target, or "
                "`ship_wave.py` for migration chains")
    return None


SHIP_STEPS = frozenset({"ship_merge.py", "ship_wave.py", "ship_train.py", "ship_copy_apply.py", "ship_open_prs.py",
                        "dbmig.sh", "mergeq.sh", "as-app.sh"})
EXIT_SWALLOWERS = frozenset({"tail", "head", "tee"})
# `set -o pipefail`, `set -euo pipefail`, `set -e -o pipefail`, `set -o errexit -o pipefail`, zsh `setopt pipefail` /
# `setopt PIPE_FAIL`. Any option groups may come before `-o pipefail` (review S274); `+o pipefail` turns it off.
_PIPEFAIL_ON = re.compile(
    r"(?:^|[\s;&|(])(?:set(?:\s+[-+][A-Za-z]+(?:\s+(?!pipefail\b)[a-z]+)?)*\s+-[A-Za-z]*o\s+pipefail\b"
    r"|setopt\s+(?:pipefail|pipe_fail)\b)",
    re.IGNORECASE)
# What the App wrapper runs that a later step depends on (review S274): a merge, a ready flip, a dispatch, a rerun, a
# writing API call. A push, `gh pr create` and the read-only gh calls (view/checks/list/api GET) are not ship steps.
_APP_SHIP_GH = frozenset({("pr", "merge"), ("pr", "ready"), ("workflow", "run"), ("run", "rerun")})
# Redirections that hold '&' or '|' but are not operators: 2>&1, >&2, &>log, &>>log, <&3, >|file.
_REDIRECT_OPS = re.compile(r"\d*>&\d*-?|&>>?|<&\d*-?|>\|")
_CHAIN_OPS = re.compile(r"(\|\||&&|\|&|\||;|\n|&)")


def _ship_step(words: list[str]) -> str | None:
    """The ship tool a simple command runs (as itself, through python, bash or as-app.sh), else None."""
    if not words:
        return None
    prog, args = program(words)
    if prog in SHIP_STEPS:
        return prog
    if re.fullmatch(r"python[0-9.]*", prog) and args and os.path.basename(args[0]) in SHIP_STEPS:
        return os.path.basename(args[0])
    # program() looks past as-app.sh to the command after `--`: the wrapper counts only around a gh call that changes
    # state a later step builds on (merge / ready / workflow run / rerun / a writing `gh api`)
    if prog == "gh" and any(os.path.basename(w) == "as-app.sh" for w in words[:4]):
        if tuple(args[:2]) in _APP_SHIP_GH:
            return "as-app.sh"
        if args[:1] == ["api"]:
            method = next((args[i + 1] for i, a in enumerate(args[:-1]) if a in ("-X", "--method")), None)
            method = method or next((a.split("=", 1)[1] for a in args if a.startswith(("-X=", "--method="))), None)
            if method and method.upper() != "GET":
                return "as-app.sh"
    return None


def _rule_pipe_exit(t: Text) -> str | None:
    """PIPE-1: `<ship step> | tail ... && <next step>` without pipefail."""
    if t.pipefail:
        return None
    sk = _REDIRECT_OPS.sub(" ", t.skeleton)
    sk = re.sub(r"\$\(|[(){}`]", " ", sk)  # a subshell / group / substitution returns its pipeline's status
    parts = _CHAIN_OPS.split(sk)
    pipeline: list[list[str]] = []
    pos = 0  # offset of parts[i] in sk
    pipe_start = 0  # offset where the current pipeline began
    for i in range(0, len(parts), 2):
        words = parts[i].split()
        while words and words[0] in KEYWORDS:
            words = words[1:]
        pipeline.append(words)
        op = parts[i + 1] if i + 1 < len(parts) else ""
        pos += len(parts[i]) + len(op)
        if op in ("|", "|&"):
            continue
        stages, pipeline, begin, pipe_start = pipeline, [], pipe_start, pos
        if op != "&&" or len(stages) < 2:
            continue
        step = next((s for s in (_ship_step(w) for w in stages[:-1]) if s), None)
        sink = next((program(w)[0] for w in stages[1:] if w and program(w)[0] in EXIT_SWALLOWERS), None)
        if not step or not sink or _PIPEFAIL_ON.search(sk[:begin]):
            continue
        return (f"`{step} ... | {sink} ... && <next step>` without pipefail (the pipeline exits with {sink}'s code, so "
                f"the next step runs even when {step} failed)")
    return None


_SCRIPT_PATH = re.compile(
    r"(?<![\w.-])((?:/[^\s'\"<>|;&()]*)?\.tmp-session/[^\s'\"<>|;&()]+\.(?:sh|bash|py)"
    r"|/tmp/claude-[^\s'\"<>|;&()]+\.(?:sh|bash|py))")
EXECUTORS = frozenset({"bash", "sh", "zsh", "dash", "source", ".", "python", "python3"})


def _script_words(words: list[str]) -> list[str]:
    """The script file a simple command runs: `bash [opts] <file>`, `source <file>`, `python3 [opts] <file>` (any
    extension, S310 M7: `bash <dir>/ship_noext` passed), or a path run directly. `bash -n <file>` only checks the
    syntax (S310 SHIP1D false positive) and `python3 -m|-c` runs no file."""
    stdin = _stdin_script(words)
    if stdin is not None:
        return [stdin] if stdin else []
    prog, args = program(words)
    if prog == "uv" and args[:1] == ["run"]:
        a = args[1:]
        while a and a[0].startswith("-"):
            a = a[2:] if a[0] in UV_VALUE_OPTS else a[1:]
        if a and re.fullmatch(r"python[0-9.]*", os.path.basename(a[0])):
            return _script_words(a)
        return a[:1] if a and (a[0].endswith(".py") or "/" in a[0]) else []
    if re.fullmatch(r"python[0-9.]*", prog):
        a = list(args)
        while a and a[0].startswith("-") and a[0] not in ("-m", "-c", "-"):
            a = a[2:] if a[0] in ("-X", "-W") else a[1:]
        return a[:1] if a and not a[0].startswith("-") else []
    if prog in ("source", "."):
        return args[:1]
    if not prog or prog in core.SHELLS:
        return []
    idx = next((i for i, x in enumerate(words) if os.path.basename(x.lstrip("\\")) == prog), None)
    if idx is None:
        return []
    shell = next((i for i, x in enumerate(words[:idx]) if os.path.basename(x) in core.SHELLS), None)
    if shell is not None:
        if any(re.fullmatch(r"-[A-Za-z]*n[A-Za-z]*", o) for o in words[shell + 1:idx]):
            return []
        return [words[idx]]
    return [words[idx]] if "/" in words[idx] else []


UV_VALUE_OPTS = frozenset({"--with", "-w", "--python", "-p", "--project", "--directory", "--env-file", "--extra",
                           "--group", "--package", "--index", "--with-requirements"})
# `cat <script> | bash` / `| python3 -`: the script is fed on stdin (S310 review, next to C4)
_CAT_PIPE = re.compile(r"(?:^|[\s;&|(])cat\s+([^\s;&|<>()$`]+)\s*\|\s*(?:\S*/)?(bash|sh|zsh|dash|python[0-9.]*)"
                       r"((?:\s+-[A-Za-z]*)*)\s*(?=$|[;&|)\n])")


def _stdin_script(words: list[str]) -> str | None:
    """The script a shell or Python reads on stdin (`python3 < x.py`, `bash <x.sh`; S310 review C4: master refused
    it, the l12 rewrite let it through). None: no stdin redirect into a runner; "": a redirect that runs no script
    (`python3 -c ... < data.json`, `bash -n < x.sh`, `python3 -m json.tool < x`)."""
    for i, w in enumerate(words):
        if w == "<" and i + 1 < len(words):
            target = words[i + 1]
        elif w.startswith("<") and len(w) > 1 and not w.startswith(("<<", "<(", "<&", "<>")):
            target = w[1:]
        else:
            continue
        prog, args = program(words[:i])
        if not (prog in core.SHELLS or re.fullmatch(r"python[0-9.]*", prog)):
            return None
        if not all(a.startswith("-") for a in args):
            return ""  # `python3 -m json.tool < x`, `python3 x.py < data`: the file argument is the script
        if any(re.fullmatch(r"-[A-Za-z]*[cmn][A-Za-z]*", a) for a in args):
            return ""  # -c / -m run other code, -n only checks the syntax
        return target
    return None


def _hand_written(path: Path) -> bool:
    """A .tmp-session or scratchpad file, not a lane worktree file (the ship tools themselves live in worktrees)."""
    s = str(path)
    return ("/.tmp-session/" in s or s.startswith("/tmp/claude-")) and "/wt/" not in s


def _scripts_run(t: Text, cwd: Path) -> list[Path]:
    """.tmp-session / scratchpad scripts this text runs or sources (not those it only reads). The path may be quoted,
    relative to a directory `cd` moved to, or have no extension (S310 M7)."""
    sk = t.skeleton
    out: list[Path] = []
    here = cwd
    for words in simple_commands(sk):
        prog, args = program(words)
        if prog in DIR_CHANGERS:
            here = _move(here, prog, args)
            continue
        for p in _script_words(words):
            if "$" in p or "`" in p or p in ("''", '""'):
                continue
            if p == "~" or p.startswith("~/"):
                p = os.path.expanduser(p)
            if p.startswith("/"):
                path = Path(os.path.normpath(p))
            elif p.startswith(".tmp-session/"):
                path = ROOT / p
            elif _unknown(here):
                continue
            else:
                path = Path(os.path.normpath(str(here / p)))
            if _hand_written(path):
                out.append(path)
    for m in _CAT_PIPE.finditer(sk):
        p = m.group(1)
        if m.group(2) in core.SHELLS and re.search(r"-[A-Za-z]*n", m.group(3)):
            continue  # `cat x.sh | bash -n`: a syntax check
        if p == "~" or p.startswith("~/"):
            p = os.path.expanduser(p)
        path = (Path(os.path.normpath(p)) if p.startswith("/")
                else (ROOT / p if p.startswith(".tmp-session/") else cwd / p))
        if _hand_written(path):
            out.append(path)
    # `source <(cat <script>)` and other process substitutions that feed a named script to a shell
    if "<(" in sk and any(program(w)[0] in ("source", ".") for w in simple_commands(sk)):
        for m in _SCRIPT_PATH.finditer(sk):
            p = m.group(1)
            if "/wt/" not in p:
                out.append(Path(p) if p.startswith("/") else (ROOT / p if p.startswith(".tmp-session/") else cwd / p))
    return list(dict.fromkeys(out))


# A Python script merges when it runs the merge, not when it only mentions it (S310 SHIP1D false positive: a docs
# editor that rewrote the sentence "never run gh pr merge by hand" was refused as a hand-written ship script). It
# counts when the script starts processes (PY_SPAWN) and holds the merge text (MERGE_IN_SCRIPT, or the three argv
# words "gh" / "pr" / "merge" anywhere: `["/usr/bin/gh", "pr"] + ["merge"]`), or imports a ship tool, or calls the
# GraphQL / REST merge. S310 review C1: the earlier "command string starts with the merge" test missed
# `os.system("cd /x && gh pr merge 12")`, `GH_TOKEN=x gh ...` and `set -e; gh ...`, and was quadratic on a long
# literal (C6: 800 KB took 9.6 s and the hook fails open on its timeout); every pattern here is linear.
PY_SPAWN = re.compile(r"\bsubprocess\b|\bos\s*\.\s*(?:system|popen|exec\w*|spawn\w*|posix_spawn\w*)\b|\bpexpect\b"
                      r"|\bcreate_subprocess_(?:exec|shell)\b|\bpty\s*\.\s*spawn\b|(?<![\w.])sh\s*\.\s*[A-Za-z_]\w*\s*\("
                      r"|\bplumbum\b|\bcommands\s*\.\s*getoutput\b")
PY_GH_WORD = re.compile(r"[\"'](?:[^\"'\s]*/)?gh[\"']")  # the program as an argv word, any path
PY_PR_WORD = re.compile(r"[\"']pr[\"']")
PY_MERGE_WORD = re.compile(r"[\"']merge[\"']")
PY_MERGE_IMPORT = re.compile(r"^\s*(?:import\s+[\w.]*ship_(?:merge|train)\b|from\s+[\w.]+\s+import\s+[^\n]*\bship_"
                             r"(?:merge|train)\b|from\s+[\w.]*ship_(?:merge|train)\s+import\b)", re.MULTILINE)


def script_merges(path: Path, code: str) -> bool:
    """SHIP-1 (d): the script merges PRs itself."""
    if path.suffix == ".py":
        if PY_MERGE_IMPORT.search(code) or API_GQL_MERGE.search(code) or API_REST_MERGE.search(code):
            return True
        return bool(PY_SPAWN.search(code)) and bool(
            MERGE_IN_SCRIPT.search(code)
            or (PY_GH_WORD.search(code) and PY_PR_WORD.search(code) and PY_MERGE_WORD.search(code)))
    return bool(MERGE_IN_SCRIPT.search(code))


_PY_C = re.compile(r"(?:^|[\s;&|(])(?:\S*/)?python[0-9.]*((?:\s+-[A-Za-z]+)*)\s+-c\s*"
                   r"(\"(?:\\.|[^\"\\])*\"|'[^']*')")


def python_c_bodies(raw: str) -> list[str]:
    """The code of each `python3 -c '...'` in the command (S310 M7: a merge or an ECS exec inside one passed)."""
    out = []
    for m in _PY_C.finditer(raw):
        lit = m.group(2)
        body = lit[1:-1]
        if lit.startswith('"'):
            body = re.sub(r'\\([\\"$`])', r"\1", body)
        out.append(body)
    return out


# S311 (S310 hook test gap): a Python program fed on a heredoc (`python3 - <<'EOF'`, `python3 <<EOF`, `uv run python -
# <<EOF`, `cat <<'EOF' | python3 -`) was never read: scan() drops heredoc bodies and only bash ones are read again, so a
# merge, an ECS exec or a kit core write inside one passed.
_PY_WORD = re.compile(r"(?:\S*/)?python[0-9.]*")
_HEREDOC_SPLIT = re.compile(r"\|\||&&|[;&|]")
_PY_LEAD_OK = frozenset({"uv", "run", "poetry", "pipenv", "pdm", "hatch", "rye", "exec", "time", "nohup", "env",
                         "command", "nice", "timeout", "sudo", "stdbuf"})


def _python_reads_stdin_program(words: list[str]) -> bool:
    """The simple command runs a Python whose program comes from stdin: no script file, no -c / -m before a lone `-`
    (words after `-` are the program's own arguments)."""
    k = next((i for i, w in enumerate(words) if _PY_WORD.fullmatch(w)), None)
    if k is None:
        return False
    for w in words[:k]:
        if not (w in _PY_LEAD_OK or w.startswith("-") or re.fullmatch(r"[A-Za-z_]\w*=\S*|\d+[smhd]?", w)):
            return False
    rest = words[k + 1:]
    i = 0
    while i < len(rest):
        w = rest[i]
        if w == "-":
            return True
        if not w.startswith("-"):
            return False  # `python3 x.py <<EOF`: the heredoc is the script's data
        if re.fullmatch(r"-[A-Za-z]*[cm][A-Za-z]*", w):
            return False  # -c / -m run other code; the heredoc is data
        i += 2 if w in ("-X", "-W") else 1
    return True


def python_heredoc_bodies(raw: str) -> list[str]:
    """The program text of each heredoc a Python interpreter reads as its program (see above)."""
    return [body for _, body in _python_heredocs(raw)]


def _python_heredocs(raw: str) -> list[tuple[int, str]]:
    """(n, program) of each Python heredoc: n counts every heredoc of the command in order (for the directory `cd`
    moved to before it, see _heredoc_dirs)."""
    out: list[tuple[int, str]] = []
    n = -1
    lines = raw.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]
        i += 1
        opens = [m for m in core._HEREDOC.finditer(line) if not (m.start() and line[m.start() - 1] == "<")]
        for m in opens:
            n += 1
            delim = next(g for g in (m.group(2), m.group(3), m.group(4)) if g is not None)
            body: list[str] = []
            while i < len(lines):
                b = lines[i]
                i += 1
                if (b.lstrip("\t") if m.group(1) == "-" else b) == delim:
                    break
                body.append(b)
            segs = _HEREDOC_SPLIT.split(line[:m.start()])
            own = segs[-1].split()
            after = _HEREDOC_SPLIT.split(line[m.end():], maxsplit=1)
            tail = line[m.end():]
            piped = re.match(r"[^|;&]*\|(?!\|)([^|;&]*)", tail)
            if _python_reads_stdin_program(own + after[0].split()):
                out.append((n, "\n".join(body)))
            elif own and program(own)[0] == "cat" and piped and _python_reads_stdin_program(piped.group(1).split()):
                out.append((n, "\n".join(body)))  # `cat <<'EOF' | python3 -`
    return out


def _heredoc_dirs(t: Text, here: Path) -> list[Path]:
    """The directory in effect at each heredoc of the text, in order (`cd <wt> && python3 - <<EOF`)."""
    dirs: list[Path] = []
    for seg in core.SEPARATORS.split(t.skeleton):
        words = seg.split()
        while words and words[0] in KEYWORDS:
            words = words[1:]
        prog, args = program(words) if words else ("", [])
        if prog in DIR_CHANGERS:
            here = _move(here, prog, args)
        dirs += [here] * len(re.findall(r"(?<!<)<<(?!<)", seg))
    return dirs


def _python_programs(raw: str) -> list[tuple[str, str]]:
    """(where, code) of every inline Python program of the command: `python3 -c` bodies and heredoc programs."""
    return ([("`python3 -c`", b) for b in python_c_bodies(raw)]
            + [("a `python3 <<EOF` heredoc", b) for b in python_heredoc_bodies(raw)])


def _read(path: Path) -> str | None:
    try:
        if path.stat().st_size > MAX_SCRIPT_BYTES:
            return None
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def _strip_comments(text: str) -> str:
    return "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("#"))



# --- driver ------------------------------------------------------------------------------------------------------


# Who ran the command (main() sets it from the hook input): every log line names it, so an override or a refusal in
# guard-hits.log can be traced to its session and subagent (S310 hook test M2: "ECS-1 override" had no agent).
IDENTITY: dict[str, str] = {"agent_id": "", "session_id": ""}


def _log(rule: str, what: str) -> None:
    try:
        HITS_LOG.parent.mkdir(parents=True, exist_ok=True)
        entry = {"rule": rule, "what": what[:300], "agent_id": IDENTITY.get("agent_id", ""),
                 "session_id": IDENTITY.get("session_id", "")}
        with open(HITS_LOG, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except OSError:
        pass


def is_subagent(data: dict) -> bool:
    """A hook input from a subagent: it has an agent_id key. An empty or whitespace id still counts (S310 F05: an
    empty agent_id was read as the main session); only a missing key or null is the main session."""
    return "agent_id" in data and data["agent_id"] is not None


@dataclass
class Refusal:
    rule: str
    detail: str
    fix: str
    ask: bool = False  # not a refusal: the hook asks a human to confirm (AA_ECSX_BYPASS)

    def message(self) -> str:
        if self.ask:
            return (f"aa_shell_guard {self.rule} override: {self.detail}. AA_ECSX_BYPASS is the tech lead's switch; "
                    f"confirm only when the tech lead asked for this raw ECS exec.")
        return f"BLOCKED by aa_shell_guard {self.rule}: {self.detail}.\n{self.fix}\n(lessons: {LESSONS})"


FIX = {
    "PKILL-1": "The pattern also matches the shell running this command (its command line holds the pattern). Stop a "
               "background task with TaskStop, kill a PID you saved (`echo $! > pidfile`; `kill $(cat pidfile)`), "
               "wait with `wait <pid>` or a loop on `kill -0 <pid>`, or match the exact name with `pkill -x <name>`.",
    "ZSH-1": "The Bash tool runs zsh, which does not split an unquoted $VAR. Use `for x in ${=VAR}`, a real array "
             "(`A=(a b)`), or wrap the loop in `bash -c '...'` / a bash script.",
    "ENV-1": "When the inner command fails or prints nothing, `export` prints the whole environment (tokens "
             "included). Use: C=$(aws configure export-credentials --profile aa365-sso --format env-no-export "
             "</dev/null); grep -q '^AWS_ACCESS_KEY_ID=' <<<\"$C\" || exit 1; env -u AWS_PROFILE "
             "$(tr '\\n' ' ' <<<\"$C\") <command>  (inside bash -c).",
    "RAM-1": "Wait for a lane's heavy step to finish (or stop a stale one with TaskStop) and run it then; a lane runs "
             "targeted tests, not a whole suite. Override, logged: prefix the command with AA_RAM_OVERRIDE=1.",
    "SHIP-1": "Ship a wave with ONE call:python3 tools/github/ship_wave.py cis#1350 cis#1352 'cis#1349>apply:cis/383' "
              "'cis#1353@after=cis/383' --wait-deploy (independent PRs in parallel; only migration -> copy -> apply "
              "-> code is sequenced). One PR: python3 tools/github/ship_merge.py <Repo>#<pr>.",
    "ECS-1": "Run the script with tools/ecs/ecsx.sh <script.py> [VAR=value ...] (ECSX_SERVICE=<service> for "
             "Booking/CRM/worker): it runs detached, keeps ALL output (also in .tmp-session/ecsx/<run id>.out) and "
             "resumes a lost start. Override, logged, tech lead only: prefix AA_ECSX_BYPASS=1.",
    "WT-1": "Give the absolute lane path: git -C <repo> worktree add "
            "/home/nghiep/projects/AA-Ecosys/.tmp-session/wt/<session>-<lane>-<slug> -b <branch> origin/main.",
    "KIT-1": "Edit the CIS canonical copy (apps/AA-CIS-App/frontend/app/_kit/core), then sync every copy with "
             "tools/kit/kit-sync.sh <portal|crm-web|booking|tripplanner> (root ADR 0016). Never write a vendored copy.",
    "BG-1": "Keep the output: `cmd > .tmp-session/<S>/<name>.log 2>&1 &` (or the Bash tool's run_in_background), "
            "then read the log when it ends. Jobs the same command collects with a final bare `wait` pass.",
    "PIPE-1": "Set pipefail first (`set -o pipefail; <step> 2>&1 | tail -20 && <next>`, or `bash -o pipefail -c "
              "'...'`), drop the `| tail`, or better ship the chain as ONE ship_wave.py call "
              "(`'cis#N>apply:cis/NNN'`), which stops at the first red step itself.",
    "TF-1": "Apply from the main checkout on main (git switch main && git pull), after the PR merged; Infra applies "
            "normally run in CI (terraform-apply.yml).",
    "GITVAR-1": "Make an empty value stop the command: `git rebase --onto origin/master ${P1:?}` / `git reset --soft "
                "${BASE:?}` (or quote it, \"$BASE\", so git refuses the empty argument), then check `git log "
                "origin/master..HEAD` (child repos: origin/main) before the push (S310 root #1232/#1233).",
    "OVR-1": "Prefix the one command the switch is for (`AA_RAM_OVERRIDE=1 <command>`); never export it or write it "
             "into a shell start-up file. A subagent never sets a switch: report the need in its result.",
    "UAT-1": "Package each take (python3 -I tools/uat/package.py uat <stem> \"<title>\" in that worktree), then "
             "python3 tools/uat/check_takes_uploaded.py upload --remote \"<rclone dir>\" --uat <worktree>/tools/uat "
             "<stem> (or verify after a hand upload: it writes the .uploaded marker on 0 differences); copy the zips "
             "out of the worktree too. Discard on purpose, logged: prefix AA_UAT_DISCARD_TAKES=1.",
}


RULES = (("PKILL-1", _rule_pkill), ("ZSH-1", _rule_zsh), ("ENV-1", _rule_env), ("SHIP-1", _rule_ship_command),
         ("ECS-1", _rule_ecs_exec), ("BG-1", _rule_background), ("PIPE-1", _rule_pipe_exit),
         ("GITVAR-1", _rule_git_empty_var))
RULE_IDS = tuple(r for r, _ in RULES) + ("RAM-1", "WT-1", "TF-1", "UAT-1")


OVERRIDES = ("AA_RAM_OVERRIDE", "AA_ECSX_BYPASS", "AA_UAT_DISCARD_TAKES", "AA_SKIP_GITLEAKS")
_ASSIGN = re.compile(r"[A-Za-z_]\w*=\S*")
_SUBST_WORD = re.compile(r"\$\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)")
# Stages that may follow the overridden command in its pipeline: they only read its output.
_OVERRIDE_SINKS = frozenset({"tail", "head", "tee", "grep", "egrep", "wc", "sort", "uniq", "cut", "cat", "less"})


def _prefixed(cmd: str, var: str) -> bool:
    """`<var>=1` is the prefix of the ONE simple command it covers (S310 M2). Other words of the line may only be a
    `cd`/`pushd` before it (joined by && or ;) and read-only pipe sinks after it. `AA_X=1 true; <cmd>`, a bare
    `AA_X=1;`, an `export`, a second command, a subshell or a loop: the switch does not count."""
    sk = _SUBST_WORD.sub(" SUBST ", scan(cmd).skeleton)
    sk = _REDIRECT_OPS.sub(" ", sk)
    if len(re.findall(rf"(?<!\w){var}=", sk)) != 1 or re.search(r"[(){}`]", sk):
        return False
    parts = _CHAIN_OPS.split(sk)
    cmds: list[tuple[list[str], str]] = []  # (words, the operator before them)
    op = ""
    for i in range(0, len(parts), 2):
        words = parts[i].split()
        if words:
            cmds.append((words, op))
        elif op not in ("", "\n", ";"):
            return False  # `a && && b` or a leading operator: not a plain list
        op = parts[i + 1] if i + 1 < len(parts) else ""
    hit = None
    for k, (words, _) in enumerate(cmds):
        lead = []
        for w in words:
            if not _ASSIGN.fullmatch(w):
                break
            lead.append(w)
        if f"{var}=1" in lead and len(lead) < len(words) and words[len(lead)] not in KEYWORDS:
            hit = k
        elif any(w.startswith(f"{var}=") for w in words):
            return False  # a bare assignment, `env AA_X=1 ...`, `export AA_X=1`, an argument: not a prefix
    if hit is None:
        return False
    for k, (words, op) in enumerate(cmds):
        if k < hit and (program(words)[0] not in ("cd", "pushd") or cmds[k + 1][1] not in ("&&", ";", "\n")):
            return False
        if k > hit and (op not in ("|", "|&") or program(words)[0] not in _OVERRIDE_SINKS):
            return False
    return True


def _override(cmd: str, var: str, subagent: bool) -> bool:
    """The switch counts: the main session set it as the prefix of the one command it covers."""
    return not subagent and _prefixed(cmd, var)


_EXPORTERS = re.compile(r"(?:^|[\s;&|(])(export|declare|typeset|local|readonly)((?:\s+-[A-Za-z]+)*)\s+"
                        r"(?:[A-Za-z_]\w*(?:=\S*)?\s+)*[\"']?(?:" + "|".join(OVERRIDES) + r")\b")
_RC_FILE = re.compile(r"(?:>>?|\btee\b(?:\s+-\w+)*)\s*[\"']?(?:~|\$HOME|\$\{HOME\}|/home/[^/\s]+|/root)/"
                      r"\.(?:zshrc|zshenv|zprofile|zlogin|bashrc|bash_profile|bash_login|profile)\b")


# An exporting command (export / declare -x / typeset -x ...) with a quoted word among its arguments: the skeleton
# blanks the quoted switch name (`export "AA_SKIP_GITLEAKS=1"` reads `export ""`), so only then is the raw text read.
_EXPORTER_QUOTED = re.compile(r"(?:^|[\s;&|(])(export|declare|typeset|local|readonly)((?:\s+-[A-Za-z]+)*)\s+"
                              r"(?:[A-Za-z_]\w*(?:=\S*)?\s+)*(?:\"\"|'')")


def _exported(m: re.Match | None) -> bool:
    return bool(m) and (m.group(1) == "export" or "x" in m.group(2))


def _rule_override_scope(t: Text) -> str | None:
    """OVR-1: an override switch exported, or written into a shell start-up file (S310 M2, M12). The export check
    reads the skeleton (S310 review A1): quoted prose (`git commit -m "never export AA_RAM_OVERRIDE=1"`) and a heredoc
    doc body pass; the raw text counts only for an exporter whose own argument is quoted, and for start-up files."""
    m = _EXPORTERS.search(t.skeleton)
    if not _exported(m) and _exported(_EXPORTER_QUOTED.search(t.skeleton)):
        m = _EXPORTERS.search(t.raw)
    if _exported(m):
        return f"`{m.group(0).strip()}` (an exported override switch covers every later command)"
    if _RC_FILE.search(t.raw) and any(v in t.raw for v in OVERRIDES):
        return "an override switch written into a shell start-up file (it would cover every later command)"
    if _ALLEXPORT_ON.search(t.skeleton):
        m = _SWITCH_ASSIGN.search(t.skeleton)
        if m:
            return f"`set -a` then `{m.group(1)}=` (allexport exports a plain assignment to every later command)"
        for words in simple_commands(t.skeleton):
            prog, args = program(words)
            if prog in ("source", ".") and args and not _unreadable_path(args[0]):
                # a relative file is read from the workspace root (the hook does not pass the directory here)
                body = _read(Path(os.path.expanduser(args[0])) if args[0].startswith(("/", "~")) else ROOT / args[0])
                hit = _SWITCH_LINE.search(body or "")
                if hit:
                    return (f"`set -a` then `{prog} {args[0]}`, which sets {hit.group(1)} (allexport exports it to "
                            f"every later command)")
    return None


# S311 (S310 hook test gap): `set -a` (allexport) turns a plain `AA_SKIP_GITLEAKS=1` into an export, so the switch
# covered the later `git push` exactly like `export AA_SKIP_GITLEAKS=1`, which OVR-1 already refused.
_ALLEXPORT_ON = re.compile(r"(?:^|[\s;&|(])(?:set(?:\s+[-+][A-Za-z]+)*\s+(?:-[A-Za-z]*a[A-Za-z]*|-o\s+allexport)\b"
                           r"|setopt\s+(?:[A-Za-z_]+\s+)*(?i:all_?export)\b)")
_SWITCH_ASSIGN = re.compile(r"(?:^|[\s;&|(])(" + "|".join(OVERRIDES) + r")=")
_SWITCH_LINE = re.compile(r"^\s*(?:export\s+)?(" + "|".join(OVERRIDES) + r")=", re.MULTILINE)


RULE_IDS = RULE_IDS + ("OVR-1",)


def check(cmd: str, cwd: Path | None = None, proc: Path = Path("/proc"), subagent: bool = False) -> Refusal | None:
    """The first refusal, or an `ask` Refusal when only the tech lead's ECS-1 bypass let the command through."""
    cwd = cwd or ROOT
    texts = texts_of(cmd)
    override = _override(cmd, "AA_RAM_OVERRIDE", subagent)
    ecs_bypass = _override(cmd, "AA_ECSX_BYPASS", subagent)
    ask: list[str] = []  # ECS-1 hits the bypass let through: a human confirms them
    for t in texts:
        hit = _rule_override_scope(t)
        if hit:
            return Refusal("OVR-1", hit, FIX["OVR-1"])
    # Scripts the command runs are checked for merges (SHIP-1 d) and raw ECS exec (ECS-1). Not for PKILL-1: a
    # script's own command line is `bash <path>`, so a `pgrep -f <other script>` inside it does not match itself
    # (replay S271: 2 such waits).
    for t in list(texts):
        for path in _scripts_run(t, cwd):
            body = _read(path)
            if body is None:
                continue
            code = _strip_comments(body)
            if script_merges(path, code):
                return Refusal("SHIP-1", f"{path.name} is a hand-written ship script (it merges PRs itself: "
                               f"serial waits, gate skipped)", FIX["SHIP-1"])
            if script_runs_ecs_exec(path, code):
                if ecs_bypass:
                    _log("ECS-1 override", f"{path}: {cmd}")
                    ask.append(f"{path.name} runs a raw `aws ecs execute-command`")
                    continue
                return Refusal("ECS-1", f"{path.name} runs a raw `aws ecs execute-command`", FIX["ECS-1"])
    for t in texts:
        where = "" if t.origin == "command" else f" (in {Path(t.origin).name})"
        for rule, fn in RULES:
            hit = fn(t)
            if hit:
                if rule == "ECS-1" and ecs_bypass:
                    _log("ECS-1 override", cmd)
                    ask.append(hit + where)
                    continue
                return Refusal(rule, hit + where, FIX[rule])
    # WT-1 / TF-1 resolve paths: walk the texts in order, carrying the directory `cd` moved to (the outer text
    # first, then the bash -c / heredoc bodies it runs).
    here = cwd
    lane_pytest = None
    for t in texts:
        where = "" if t.origin == "command" else f" (in {Path(t.origin).name})"
        hit = worktree_check(t, here, _wt_bases())
        if hit:
            return Refusal("WT-1", hit + where, FIX["WT-1"])
        hit = kit_check(t, here)
        if hit:
            return Refusal("KIT-1", hit + where, FIX["KIT-1"])
        hit = takes_check(t, here)
        if hit:
            if not _override(cmd, "AA_UAT_DISCARD_TAKES", subagent):
                return Refusal("UAT-1", hit + where, FIX["UAT-1"])
            _log("UAT-1 override", hit)
        if not lane_pytest:
            hit = lane_pytest_check(t, here)
            lane_pytest = hit + where if hit else None
        hit, here = tf_check(t, here)
        if hit:
            return Refusal("TF-1", hit + where, FIX["TF-1"])
    if lane_pytest:
        if not override:
            return Refusal("RAM-1", lane_pytest, FIX["RAM-1"])
        _log("RAM-1 override", lane_pytest)
    ram = core.ram_check(texts, override, proc, FIX["RAM-1"], _log)
    if ram:
        return Refusal("RAM-1", ram[0], ram[1])
    if ask:
        return Refusal("ECS-1", "; ".join(dict.fromkeys(ask)), FIX["ECS-1"], ask=True)
    return None


RULE_IDS = RULE_IDS + ("KIT-1",)  # checked with the path walk in check(), next to WT-1


def main() -> int:
    raw = sys.stdin.read()
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return 0
    if not isinstance(data, dict) or not isinstance(data.get("tool_input") or {}, dict):
        return 0  # not a Bash hook input (S310 WF-7: a list or a string tool_input made a traceback)
    cmd = ((data.get("tool_input") or {}).get("command")) or ""
    if not isinstance(cmd, str) or not cmd.strip():
        return 0
    subagent = is_subagent(data)
    IDENTITY["agent_id"] = str(data.get("agent_id")) if subagent else ""
    IDENTITY["session_id"] = str(data.get("session_id") or "")
    try:
        refusal = check(cmd, Path(str(data.get("cwd") or ROOT)), subagent=subagent)
    except Exception as e:  # noqa: BLE001 - a hook bug: the orchestrator's command goes on, a subagent's does not
        if subagent:
            print(f"aa_shell_guard: internal error {type(e).__name__}: {e} (refused: a subagent command is not let "
                  f"through unchecked)", file=sys.stderr)
            _log("INTERNAL", f"agent {data.get('agent_id')}: {type(e).__name__}: {cmd}")
            return 2
        print(f"aa_shell_guard: internal error {type(e).__name__}: {e} (command allowed)", file=sys.stderr)
        _log("INTERNAL", f"{type(e).__name__}: {cmd}")
        return 0
    if refusal and refusal.ask:
        # the tech lead's ECS-1 bypass: Claude Code asks the human before the command runs (exit 0 + a JSON decision)
        _log("ECS-1 ask", cmd)
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "ask",
                                                 "permissionDecisionReason": refusal.message()}}))
        return 0
    if refusal:
        _log(refusal.rule, cmd)
        print(refusal.message(), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
