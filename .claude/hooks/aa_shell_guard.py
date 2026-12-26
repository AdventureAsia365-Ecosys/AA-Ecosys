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
           then refused for Claude since S311 (auto mode approved the "ask" without a human, decision D7); logged.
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
           M11: 28/28 forms passed; only CI caught them). S311 (the S310 review's open cases, then the S311 review):
           a folder that is or holds a copy counts for `git checkout <ref> -- <path>` / `git restore --source <ref>`
           (another version over the copy; a restore from HEAD or the index, `--ours` / `--theirs` and a branch switch
           pass), `find|fd <dir> -exec|-x <writer>`, and a writer fed by a listing anywhere in the line (find, fd, ls,
           git ls-files, rg --files): `| xargs [-I{}] <writer>`, `<writer> $(find ...)`, a `for` / `while read` loop
           over one. grep -l / rg -l / git grep -l count when their folder is inside a copy, or holds one with a core
           file that holds the pattern (or the pattern cannot be read; `--exclude-dir=_kit|core` skips it). A Python
           heredoc or `python3 -c` whose write target (the receiver of write_text / .open(<mode>), open(.., <mode>)
           with a writing or unreadable mode, shutil.copy/move, os.replace, a subprocess / os.system argv running
           sed -i, cp, tee ...) holds a core path, also through a name bound to one. tools/kit/kit-sync.sh is the way to
           change a copy.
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
  PIPE-2   (AA-1425 slice I, S314) A command sent with the Bash tool's run_in_background whose exit code is not the
           ship step's: `<ship step> > log 2>&1; tail log`, `<ship step> | tail -40` (no pipefail), `<ship step> ||
           echo ...`. The background task then "completed" with the last command's code (0) while the wave failed,
           and the orchestrator read MERGED from the log. The ship step must decide the exit: run it alone with its
           output in a log, read the log in a separate call (tools/github/ship_status.py: MERGED only from the
           {"exit": N} line), or keep its status (`rc=$?; tail log; exit $rc`, or pipefail). Foreground commands
           show the tool's output and its exit line, so they are left to PIPE-1.
  GITVAR-1 (core) `git rebase` / `git reset` with an argument that is only an unquoted variable: an empty value
           vanishes and git runs on its default target (S310 root #1232/#1233: `git rebase --onto origin/master $P1`
           with P1 empty dropped the branch's commits). `${P1:?}` or a quoted "$P1" passes; subshells and `{ }`
           groups are read. GRD-22.
  PAID-1   `aws guardduty create-detector` / `update-detector --enable`, `aws securityhub enable-security-hub`,
           `aws configservice put-|start-configuration-recorder`, `aws inspector2 enable`, `aws macie2 enable-macie`,
           `aws detective create-graph`: a paid AWS service is turned on only on the tech lead's explicit yes with the
           monthly cost (he runs it). Reads (list-detectors, describe-*) pass.
  ORG-1    A new repository (`gh repo create|fork`), an org-wide secret or variable (`--org`), or a writing `gh api`
           on orgs/<o>/repos, orgs/<o>/rulesets, orgs/<o>/actions/permissions or App installation repositories: ask
           the tech lead first (he runs it). The GitHub MCP create/fork/delete repository tools are refused by
           subagent-mcp-guardrails.sh for every session.
  LABEL-1  A PR label set by the PR create / edit flags (also through as-app.sh): add it over REST,
           `gh api -X POST repos/<o>/<r>/issues/<n>/labels -f labels[]=<name>`, after the final push
           (secret-scan.yml drops its baseline label on a push).
  AWSCE-1  `aws ce ...` with more than one `--group-by` flag: the CLI keeps only the last; give both keys to one flag.
  ENV-2    `eval "$(aws configure export-credentials ... --format env-no-export)"`: the variables are set but not
           exported, so a child `aws` / terraform still runs on its default profile. Use `--format env` or
           `env $(... --format env-no-export | tr '\n' ' ') <command>`.
  ENV-3    (core) `env`, `printenv`, bare `export` / `declare -x` / `set`, `cat /proc/<pid>/environ` and
           `docker|podman|kubectl ... env`: the whole environment with its values lands in the transcript (S323: a lane
           printed a GitHub token with `env | grep <pattern>`; the tech lead approved the refusal on 26/12).
           `| cut -d= -f1`, `| wc`, `| grep -c|-q` pass. No override switch.
  PW-1     Running (node / python) a hand-written .tmp-session / scratchpad Playwright script that pins the browser
           binary (executablePath / executable_path to ms-playwright/chromium-NNNN): use the default launch.
  PG-1     Main session only: `pg_ctl` / `initdb` / `postgres -D` on a data dir under a lane's scratch folder
           (<scratchpad>/<lane key>-*); the orchestrator's own cluster is <scratchpad>/orch-pg*.
  RMIMPORT-1 `rm -r` / `git clean` of a .tmp-session/S<nnn>/ folder (or a folder under it) while a .py/.mjs/.cjs/.js
           script of another session folder imports or requires a file under it (GRD-13, S280).
  SHIP-1 (e) and ECS-1 (in a script) also refuse a ship step sent to the background with a bare `&` inside the command,
           alone or anywhere in the and-or list, group or `bash -c` the `&` ends (use run_in_background), and a
           hand-written .tmp-session / scratchpad script (.sh, .py, or a node .js/.cjs/.mjs) that gives
           tools/ecs/ecsx.sh or ecsx_local.py to a process call; printing the command passes, and so does a script
           with an `--inject` option left on wait. SHIP-1 (d) counts ship_wave like ship_merge.
  OVR-1    An override switch (AA_RAM_OVERRIDE, AA_ECSX_BYPASS, AA_UAT_DISCARD_TAKES, AA_SKIP_GITLEAKS) exported
           (`export`, `declare -x`, `typeset -x`) or written into a shell start-up file: it would then cover every
           later command, not the one it was meant for (S310 hook test M2). Also after `set -a` / `set -o allexport`
           / zsh `setopt allexport`, a plain switch assignment, a sourced file that sets one (read from the command's
           directory, `cd` followed) or cannot be read, or an `eval` of unreadable text (S311: allexport turns the
           assignment into an export).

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
from dataclasses import dataclass, field
from pathlib import Path

import shell_guard_core as core
from shell_guard_core import (  # noqa: F401  (re-exported: the tests, lane_start_guard and replay use them from here)
    DIR_CHANGERS, KEYWORDS, MAX_SCRIPT_BYTES, UNKNOWN_DIR, Scan, Text, _cd, _in_worktree, _move, _pytest_args,
    _pytest_targets, _rule_background, _rule_env, _rule_env_dump, _rule_git_empty_var, _rule_pkill, _rule_zsh, _unknown,
    NOTHING_RAN, _xdist_workers,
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
    r"mergeq\.sh|\bgh\s+pr\s+merge\b|[\"']gh[\"']\s*,\s*[\"']pr[\"']\s*,\s*[\"']merge[\"']|\bship_(?:merge|train|wave)\b"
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
    index, `--ours` / `--theirs` in a merge, `restore` without a source, a source of HEAD / `@`: the committed copy)."""
    got = _git_source_pathspecs_any(a)
    if got and got[0] in ("HEAD", "@"):
        return None  # review S311: `git checkout HEAD -- frontend/ui` undoes an accidental kit edit
    return got


def _git_source_pathspecs_any(a: list[str]) -> tuple[str, list[str]] | None:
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
_FD_EXEC = ("-x", "--exec", "-X", "--exec-batch")


def _writes_files(words: list[str], bodies_write: bool = True) -> bool:
    """The command writes the file names it is given: sed -i / perl -i, a copier, tee, truncate, or a `sh -c '...'`
    body when bodies_write (the shell bodies of the command line hold a writer; the skeleton blanks the body itself,
    and the S311 replay found `xargs -0 -I{} sh -c 'true'`)."""
    if not words:
        return False
    prog, args = program(words)
    if prog in _IN_PLACE:
        return any(re.fullmatch(r"-[A-Za-z]*i\S*|--in-place\S*", a) for a in args)
    if prog in _COPIERS or prog in ("tee", "truncate"):
        return True
    if os.path.basename(words[0]) not in core.SHELLS:
        return False
    return bodies_write and any(re.fullmatch(r"-[A-Za-z]*c[A-Za-z]*", a) for a in words[1:])


def _written_args(words: list[str]) -> list[str]:
    """The words a writer (see _writes_files) writes to: sed -i / perl -i files (the script word dropped), a copier's
    target, tee / truncate files, the arguments after a `sh -c` body."""
    prog, args = program(words)
    if prog in _IN_PLACE:
        vals = ("-e", "-f", "--expression", "--file") if prog != "perl" else ("-e", "-E", "-M", "-I")
        pos, scripted, skip = [], False, False
        for a in args:
            if skip:
                skip, scripted = False, True
            elif a in vals:
                skip = True
            elif a.startswith(("--expression=", "--file=")):
                scripted = True
            elif not a.startswith("-"):
                pos.append(a)
            elif prog == "perl" and re.fullmatch(r"-[A-Za-z]*e", a):
                skip = True  # `perl -pie 's/a/b/'`
        return pos if scripted else pos[1:]
    if prog in _COPIERS:
        tdir = next((args[i + 1] for i, a in enumerate(args[:-1]) if a in ("-t", "--target-directory")), None)
        plain = [a for a in args if not a.startswith("-")]
        return [tdir] if tdir else plain[-1:]
    if prog == "truncate":
        out, skip = [], False
        for a in args:
            if skip:
                skip = False
            elif a in ("-s", "-r", "--size", "--reference"):
                skip = True
            elif not a.startswith("-"):
                out.append(a)
        return out
    if prog == "tee":
        return [a for a in args if not a.startswith("-")]
    return [a for a in args if not a.startswith("-")][1:]  # sh -c '<body>' _ <files>: the body is read elsewhere


# --- the commands that list files (their output feeds xargs, a loop or a `$(...)` given to a writer) --------------
# find, fd, ls and git ls-files list every file under a folder, so a folder that holds a copy counts. grep -l / rg -l /
# git grep -l list only the files that hold the pattern: a folder above a copy counts when a core file under it holds
# the pattern, or when the pattern cannot be read (review S311: `grep -rl foo web | xargs sed -i` rewrites every core
# file holding foo; the S311 replay cleanups passed only because their text was not in the kit).
CONTENT_LISTERS = frozenset({"grep", "egrep", "fgrep", "rg"})
_GREP_VALUE_SHORT = {"grep": "efmABCdD", "rg": "efgtTmABCMjEdr", "git": "efmABC"}
_GREP_VALUE_LONG = ("--regexp", "--file", "--max-count", "--context", "--after-context", "--before-context",
                    "--include", "--exclude", "--exclude-dir", "--exclude-from", "--label", "--glob", "--iglob",
                    "--type", "--type-not", "--max-depth", "--encoding", "--devices", "--directories", "--binary-files",
                    "--threads", "--max-columns", "--color", "--colors")


@dataclass
class Listing:
    """One folder a listing command walks: everything under it (spec None) or the files a grep pattern matches."""

    root: str
    base: Path
    spec: "GrepSpec | None" = None
    origin: int | None = None  # the `$(...)` it runs in (index), None at the top level
    excludes: tuple[str, ...] = ()  # folder name globs it skips (grep --exclude-dir, fd -E)


@dataclass
class GrepSpec:
    patterns: list[str]
    regex: str  # "fixed", "bre" (grep, git grep default) or "ere" (grep -E / -P, rg)
    icase: bool = False
    unreadable: bool = False  # a variable, a pattern file, -v / -L (files without a match): any file may be listed
    includes: tuple[str, ...] = ()


def _grep_listing(tool: str, args: list[str], raw_patterns: list[str] | None) -> tuple[GrepSpec, list[str],
                                                                                     tuple[str, ...]] | None:
    """(spec, paths, excluded folder globs) of a grep / rg / git grep that lists file names, else None."""
    short_vals = _GREP_VALUE_SHORT["rg" if tool == "rg" else ("git" if tool == "git" else "grep")]
    pats: list[str] = []
    pos: list[str] = []
    includes: list[str] = []
    excludes: list[str] = []
    flags: set[str] = set()
    after_dd = False
    i = 0
    while i < len(args):
        a = args[i]
        i += 1
        if after_dd or a == "-" or not a.startswith("-"):
            if a == "--" and not after_dd:
                after_dd = True
                continue
            pos.append(a)
            continue
        if a == "--":
            after_dd = True
            continue
        if a.startswith("--"):
            name, eq, val = a.partition("=")
            if name in _GREP_VALUE_LONG and not eq:
                val, i = (args[i] if i < len(args) else ""), i + 1
            if name in ("--regexp",):
                pats.append(val)
            elif name in ("--file", "--exclude-from"):
                flags.add("unreadable")
            elif name == "--include":
                includes.append(val)
            elif name == "--exclude-dir":
                excludes.append(val)
            elif name in ("--files-with-matches", "--name-only"):
                flags.add("l")
            elif name == "--files-without-match":
                flags.update(("L", "unreadable"))
            elif name == "--invert-match":
                flags.add("unreadable")
            elif name == "--fixed-strings":
                flags.add("F")
            elif name in ("--extended-regexp", "--perl-regexp", "--pcre2"):
                flags.add("E")
            elif name in ("--ignore-case", "--smart-case"):
                flags.add("i")
            continue
        j = 1
        while j < len(a):  # a cluster of short flags (`-rlF`, `-rle foo`)
            ch = a[j]
            if ch in short_vals:
                val = a[j + 1:]
                if not val:
                    val, i = (args[i] if i < len(args) else ""), i + 1
                if ch == "e":
                    pats.append(val)
                elif ch == "f":
                    flags.add("unreadable")
                break
            if ch == "l":
                flags.add("l")
            elif ch == "L" and tool != "rg":  # rg -L follows links
                flags.update(("L", "unreadable"))
            elif ch == "v":
                flags.add("unreadable")
            elif ch == "F":
                flags.add("F")
            elif ch in "EP":
                flags.add("E")
            elif ch in "iyS":
                flags.add("i")
            elif ch in "rR":
                flags.add("r")
            j += 1
    if not {"l", "L"} & flags:
        return None  # prints lines, not file names
    if not pats:
        if not pos:
            return None
        pats, pos = [pos[0]], pos[1:]
    if not pos:
        if tool == "grep" and "r" not in flags:
            return None  # reads stdin
        pos = ["."]
    unreadable = "unreadable" in flags
    readable: list[str] = []
    for p in pats:
        if p in ('""', "''"):  # quoted with a space or a shell character: the skeleton blanked it
            if raw_patterns is None:
                unreadable = True
            else:
                readable += raw_patterns
        elif "$" in p or "`" in p or p.startswith("SUBST"):
            unreadable = True
        else:
            readable.append(p)
    regex = "fixed" if "F" in flags else ("ere" if "E" in flags or tool == "rg" else "bre")
    spec = GrepSpec(readable, regex, "i" in flags, unreadable, tuple(i for i in includes if i not in ('""', "''")))
    return spec, pos, tuple(excludes)


def _raw_grep_patterns(raw: str) -> list[str] | None:
    """Every pattern of every grep / rg / git grep in the raw command, quotes removed (a pattern the skeleton blanked
    is one of them). None when the command cannot be split or a pattern holds a variable."""
    import shlex
    try:
        lex = shlex.shlex(raw, posix=True, punctuation_chars=True)
        lex.whitespace_split = True
        tokens = list(lex)
    except ValueError:
        return None
    out: list[str] = []
    cmd: list[str] = []
    for tok in tokens + [";"]:
        if tok and set(tok) <= set("|&;()<>"):
            if cmd:
                prog, args = program(cmd)
                if prog == "git" and "grep" in args:
                    args = args[args.index("grep") + 1:]
                    prog = "git"
                elif prog not in CONTENT_LISTERS:
                    prog = ""
                if prog:
                    got = _grep_listing("rg" if prog == "rg" else ("git" if prog == "git" else "grep"), args, [])
                    if got:
                        if got[0].unreadable or any(re.search(r"\$[A-Za-z_{(]", p) for p in got[0].patterns):
                            return None
                        out += got[0].patterns
            cmd = []
        else:
            cmd.append(tok)
    return out


def _listings(words: list[str], here: Path, raw: str, origin: int | None) -> list[Listing]:
    """The folders a file-listing command walks: find, fd, ls and git ls-files (every file), grep -l / rg -l /
    git grep -l (the files holding the pattern)."""
    prog, args = program(words)
    if prog == "find":
        roots = []
        for w in args:
            if w.startswith("-") or w in ("(", "!", "\\(", "\\!"):
                break
            roots.append(w)
        return [Listing(r, here, None, origin) for r in roots or ["."]]
    if prog in ("fd", "fdfind"):
        pos, excl, skip = [], [], None
        for w in args:
            if skip:
                if skip in ("-E", "--exclude"):
                    excl.append(w)
                skip = None
            elif w in _FD_EXEC:
                break
            elif w in ("-e", "--extension", "-t", "--type", "-E", "--exclude", "-d", "--max-depth", "-j", "--threads",
                       "-S", "--size", "--changed-within", "--changed-before", "-o", "--owner", "--search-path",
                       "--base-directory", "--path-separator", "-c", "--color", "--max-results", "--min-depth",
                       "--exact-depth", "--ignore-file"):
                skip = w
            elif w.startswith("--exclude="):
                excl.append(w.split("=", 1)[1])
            elif not w.startswith("-"):
                pos.append(w)
        return [Listing(r, here, None, origin, tuple(excl)) for r in pos[1:] or ["."]]
    if prog == "rg" and "--files" in args:
        return [Listing(r, here, None, origin) for r in [a for a in args if not a.startswith("-")] or ["."]]
    if prog == "ls":
        return [Listing(a, here, None, origin) for a in [a for a in args if not a.startswith("-")] or ["."]]
    if prog == "git":
        a, base = list(args), here
        while a and a[0].startswith("-"):
            if a[0] == "-C" and len(a) > 1:
                base = _cd(base, a[1:2])
            a = a[2:] if a[0] in ("-C", "-c") else a[1:]
        if a[:1] == ["ls-files"]:
            paths = [w for w in a[1:] if not w.startswith("-")]
            return [Listing(r, base, None, origin) for r in paths or ["."]]
        if a[:1] == ["grep"]:
            got = _grep_listing("git", a[1:], _raw_grep_patterns(raw))
            return [Listing(r, base, got[0], origin, got[2]) for r in got[1]] if got else []
        return []
    if prog in CONTENT_LISTERS:
        got = _grep_listing("rg" if prog == "rg" else "grep", args, _raw_grep_patterns(raw))
        if prog == "fgrep" and got:
            got[0].regex = "fixed"
        return [Listing(r, here, got[0], origin, got[2]) for r in got[1]] if got else []
    return []


def _bre_to_python(p: str) -> str | None:
    """A POSIX basic regex (GNU flavour) as a Python regex, or None when it cannot be read."""
    out: list[str] = []
    i, in_br = 0, False
    while i < len(p):
        ch = p[i]
        if in_br:
            out.append(ch)
            in_br = ch != "]" or out[-2:-1] == ["["]
            i += 1
            continue
        if ch == "[":
            in_br = True
            out.append(ch)
        elif ch == "\\" and i + 1 < len(p):
            nx = p[i + 1]
            out.append(nx if nx in "+?|(){}" else ("\\b" if nx in "<>" else "\\" + nx))
            i += 1
        elif ch in "+?|(){}":
            out.append("\\" + ch)
        else:
            out.append(ch)
        i += 1
    return None if in_br else "".join(out)


_GREP_FILE_MAX = 1_000_000
_GREP_FILES_MAX = 5000


def _core_files_match(cores: list[str], spec: GrepSpec) -> bool:
    """A file under one of the core folders is listed by the grep: it holds one of the patterns (and passes
    --include). An unreadable pattern counts as a match."""
    import fnmatch
    if spec.unreadable or not spec.patterns:
        return True
    tests = []
    for p in spec.patterns:
        if spec.regex == "fixed":
            tests.append(re.compile(re.escape(p), re.M | (re.I if spec.icase else 0)))
            continue
        py = _bre_to_python(p) if spec.regex == "bre" else p
        try:
            tests.append(re.compile(py, re.M | (re.I if spec.icase else 0)))
        except (re.error, TypeError):
            return True
    seen = 0
    for c in cores:
        for dirpath, _dirs, files in os.walk(c):
            for f in files:
                seen += 1
                if seen > _GREP_FILES_MAX:
                    return True
                if spec.includes and not any(fnmatch.fnmatch(f, g) for g in spec.includes):
                    continue
                fp = os.path.join(dirpath, f)
                try:
                    if os.path.getsize(fp) > _GREP_FILE_MAX:
                        return True
                    with open(fp, encoding="utf-8", errors="replace") as fh:
                        text = fh.read()
                except OSError:
                    return True
                if any(t.search(text) for t in tests):
                    return True
    return False


def _listing_covers(lst: Listing) -> bool:
    """The listing can name a file of a vendored core copy."""
    import fnmatch
    if not lst.spec and not lst.excludes:
        return _covers_vendored_core(lst.root, lst.base)
    if _covers_vendored_core(lst.root, lst.base, holders=False):
        return True  # the folder is inside a copy
    if not lst.root or "$" in lst.root or lst.root.startswith(("`", "SUBST")) or _unknown(lst.base):
        return False
    full = os.path.normpath(os.path.join(str(lst.base), os.path.expanduser(lst.root)))
    if not os.path.isdir(full):
        return False
    cores = [c for c in _vendored_cores_under(full) if _kit_core_refusal(c + "/kit-file", Path("/"))]
    cores = [c for c in cores if not any(fnmatch.fnmatch(part, g) for g in lst.excludes
                                         for part in os.path.relpath(c, full).split(os.sep))]
    if not cores:
        return False
    return True if lst.spec is None else _core_files_match(cores, lst.spec)


def _tree_write(words: list[str], here: Path, listed: list[Listing], bodies_write: bool = True) -> str | None:
    """KIT-1 for writes that name folders: a git checkout/restore from another version, find / fd -exec <writer>,
    xargs <writer>, and a writer given a variable or a `$(...)` (a loop over a listing, `sed -i ... $(find ...)`),
    when a listing command of the same command line can name a core file. The detail, else None."""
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
    if prog in ("find", "fd", "fdfind"):
        execs = _FIND_EXEC if prog == "find" else _FD_EXEC
        for i, w in enumerate(args):
            if w in execs and _writes_files(args[i + 1:], bodies_write):
                hit = next((lst.root for lst in _listings(words, here, "", None) if _listing_covers(lst)), None)
                if hit:
                    return f"`{prog} {hit} {w} {' '.join(args[i + 1:i + 3])} ...` rewrites every file under it"
        return None
    xi = next((i for i, w in enumerate(words[:4]) if os.path.basename(w) == "xargs"), None)
    if xi is not None:
        inner = words[xi + 1:]
        replace = None  # xargs -I{} / -i: the names go where the replace string is, not at the end
        while inner and inner[0].startswith("-"):
            if inner[0] == "-I" and len(inner) > 1:
                replace = inner[1]
            elif re.fullmatch(r"-I\S+|-i\S*|--replace\S*", inner[0]):
                replace = inner[0][2:] if inner[0].startswith("-I") else "{}"
            inner = inner[2:] if inner[0] in ("-n", "-I", "-P", "-L", "-d", "-s", "-E", "-a") else inner[1:]
        if _writes_files(inner, bodies_write) and program(inner)[0] in _COPIERS:
            target = _written_args(inner)
            listed_target = not target or (replace and replace in target[0]) or _unreadable_path(target[0])
            if not listed_target and (replace or "-t" in inner or "--target-directory" in inner):
                return None  # `xargs -I{} cp {} /tmp/out/`: copies the listed files out (the target is read above)
        if _writes_files(inner, bodies_write):
            hit = next((lst.root for lst in listed if _listing_covers(lst)), None)
            if hit:
                return f"`xargs {' '.join(inner[:2])}` rewrites the files listed under {hit}"
        return None
    if _writes_files(words, bodies_write):
        for w in _written_args(words):
            m = re.fullmatch(r"SUBST(\d+)", w)
            if m:
                pool = [lst for lst in listed if lst.origin == int(m.group(1))]
            elif _unreadable_path(w) or w.startswith("SUBST"):
                pool = listed  # a loop variable (`for f in $(find web ...)`, `find ... | while read f`)
            else:
                continue
            hit = next((lst.root for lst in pool if _listing_covers(lst)), None)
            if hit:
                return (f"`{' '.join(words[:2])} ... {w}` writes files a listing of {hit} names (a loop or a "
                        f"`$(...)` over it)")
    return None


# Operators, subshells and process substitutions; `{` / `}` only as words (a group), so `-exec ... {} +` and
# `xargs -I{}` keep their `{}` (review S311: core.SEPARATORS split `{}` off and `xargs -I{} sed -i` read as two
# commands).
_KIT_SPLIT = re.compile(r"\|\||&&|[;&|\n]|<\(|>\(|\(|\)|(?<!\S)[{}](?=\s|$|;)")


def _kit_walk(skeleton: str, here: Path, origin: int | None = None,
              subs: list[str] | None = None) -> tuple[list[tuple[list[str], Path, int | None]], Path]:
    """Every simple command of the text with the directory it runs in (cd tracked) and the `$(...)` it runs in (its
    index in `subs`; None at the top level). A substitution is replaced by a `SUBST<n>` word in the command that uses
    it, and its own commands come first (they run first)."""
    subs = [] if subs is None else subs
    out: list[tuple[list[str], Path, int | None]] = []

    def tok(m: re.Match) -> str:
        subs.append(m.group(0))
        return f" SUBST{len(subs) - 1} "

    flat = core._SUBST.sub(tok, skeleton)
    for seg in _KIT_SPLIT.split(flat):
        words = seg.split()
        while words and (words[0] in KEYWORDS or words[0] in ("{", "}")):
            words = words[1:]
        if not words:
            continue
        for w in words:
            for n in re.findall(r"SUBST(\d+)", w):
                body = subs[int(n)]
                inner = body[2:-1] if body.startswith("$(") else body[1:-1]
                got, _ = _kit_walk(inner, here, int(n) if origin is None else origin, subs)
                out += got
        prog, args = program(words)
        if prog in DIR_CHANGERS:
            here = _move(here, prog, args)
        out.append((words, here, origin))
    return out, here


_PY_WRITE_CALL = re.compile(r"\.\s*write_(?:text|bytes)\s*\(|\bopen\s*\(|\bshutil\s*\.\s*(?:copy\w*|move)\s*\("
                            r"|\bos\s*\.\s*(?:replace|rename)\s*\(|\.\s*rename\s*\(")
_PY_CORE_STR = re.compile(r"[rbfuRBFU]*[\"']([^\"'\n]*(?:_kit|ui)/core(?:/[^\"'\n]*)?)[\"']")
_PY_ASSIGN = re.compile(r"^\s*(?:for\s+([A-Za-z_]\w*)\s+in\s+|([A-Za-z_]\w*)\s*(?::[^=\n]*)?=(?!=)\s*)(.*)$")


def _call_args(text: str, i: int) -> list[str]:
    """The top-level arguments of a call whose `(` ends just before index i (quotes and brackets skipped over)."""
    args: list[str] = []
    cur: list[str] = []
    depth, q = 0, None
    while i < len(text):
        ch = text[i]
        if q:
            cur.append(ch)
            if ch == "\\" and i + 1 < len(text):
                cur.append(text[i + 1])
                i += 2
                continue
            if ch == q:
                q = None
        elif ch in "\"'":
            q = ch
            cur.append(ch)
        elif ch in "([{":
            depth += 1
            cur.append(ch)
        elif ch in ")]}":
            if depth == 0:
                break
            depth -= 1
            cur.append(ch)
        elif ch == "," and depth == 0:
            args.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
        i += 1
    last = "".join(cur).strip()
    return args + [last] if last else args


_PY_KWARG = re.compile(r"([A-Za-z_]\w*)\s*=(?!=)\s*(.*)$", re.S)


def _split_call(args: list[str]) -> tuple[list[str], dict[str, str]]:
    pos, kw = [], {}
    for a in args:
        m = _PY_KWARG.match(a)
        if m:
            kw[m.group(1)] = m.group(2)
        else:
            pos.append(a)
    return pos, kw


def _mode_writes(mode: str | None) -> bool:
    """An open() mode writes: a literal with w / a / x / +, or any mode that is not a literal (fail closed)."""
    if mode is None:
        return False
    m = re.fullmatch(r"\s*[rbfuRBFU]*([\"'])([^\"']*)\1\s*", mode)
    return bool(re.search(r"[wax+]", m.group(2))) if m else True


def _py_targets(line: str) -> list[str]:
    """The parts of one Python line that name a file it writes: the receiver of .write_text/.write_bytes and of
    .open(<mode>), the first argument of open() / io.open() / codecs.open() / os.open() with a writing mode or flags
    (a mode that is not a literal counts: review S311), the destination of shutil.copy*/move, os.replace/rename and
    .rename()."""
    out = []
    for m in re.finditer(r"\.\s*write_(?:text|bytes)\s*\(", line):
        out.append(line[:m.start()])
    for m in re.finditer(r"(?:(?<![.\w])|\b(?:io|codecs|os)\s*\.\s*)open\s*\(", line):
        pos, kw = _split_call(_call_args(line, m.end()))
        target = pos[0] if pos else kw.get("file", kw.get("path", ""))
        if re.match(r"os\b", m.group(0)):
            flags = pos[1] if len(pos) > 1 else kw.get("flags", "")
            if re.search(r"O_(?:WRONLY|RDWR|CREAT|APPEND|TRUNC)", flags) or not re.search(r"O_RDONLY", flags):
                out.append(target)
        elif _mode_writes(pos[1] if len(pos) > 1 else kw.get("mode")):
            out.append(target)
    for m in re.finditer(r"\.\s*open\s*\(", line):
        if re.search(r"\b(?:io|codecs|os)\s*$", line[:m.start()]):
            continue
        pos, kw = _split_call(_call_args(line, m.end()))
        if _mode_writes(pos[0] if pos else kw.get("mode")):  # `Path(...).open("w")`
            out.append(line[:m.start()])
    for m in re.finditer(r"(?:\bshutil\s*\.\s*(?:copy\w*|move)|\bos\s*\.\s*(?:replace|rename))\s*\([^,]*,([^)]*)",
                         line):
        out.append(m.group(1))
    for m in re.finditer(r"\.\s*rename\s*\(([^)]*)", line):
        out.append(m.group(1))
    return out


# A process started from Python that writes files: subprocess.run(["sed", "-i", ..., "<core file>"]), os.system("cp
# ... <core dir>/") (review S311). The call is read whole (an argv list over several lines).
_PY_PROC_CALL = re.compile(r"(?:\b[A-Za-z_]\w*\s*\.\s*(?:run|call|check_call|check_output|Popen|system|popen|spawn\w*|"
                           r"exec\w*)|\bPopen|\bcheck_(?:call|output))\s*\(")
_PY_LITERAL = re.compile(r"[rbfuRBFU]*([\"'])((?:\\.|(?!\1)[^\\\n])*)\1")  # disjoint branches: no ReDoS (CodeQL)
_PROC_WRITERS = frozenset({"cp", "mv", "install", "ln", "rsync", "tee", "truncate", "dd"})


def _py_process_targets(code: str) -> list[str]:
    """The argument text of each process call whose argv runs a writer (sed -i / perl -i, a copier, tee, truncate,
    dd): its core path literals and bound names are then read as write targets."""
    out = []
    for m in _PY_PROC_CALL.finditer(code):
        args = _call_args(code, m.end())
        call = ", ".join(args)
        tokens = [t for lit in _PY_LITERAL.findall(call) for t in lit[1].split()]
        names = {os.path.basename(t) for t in tokens}
        in_place = names & {"sed", "gsed", "perl"} and any(re.fullmatch(r"-[A-Za-z]*i\S*|--in-place\S*", t)
                                                          for t in tokens)
        if in_place or names & (_PROC_WRITERS - _COPIERS):
            out.append(call)
        elif names & _COPIERS:
            # a copier writes only its target: the last argv element (or the one after -t); `cp <core file> /tmp/x`
            # reads the copy
            first = (args[0] if args else "").strip()
            if first and first[0] in "[(":
                elems = _call_args(first, 1)
            else:  # os.system("cp a b"): the words of the one string; an argv held in a name: the whole call
                lit = _PY_LITERAL.fullmatch(first)
                elems = [repr(w) for w in lit.group(2).split()] if lit else [call]
            k = next((i + 1 for i, e in enumerate(elems[:-1]) if e.strip("'\" ") in ("-t", "--target-directory")),
                     len(elems) - 1)
            if elems:
                out.append(elems[k])
    return out


_PY_PATH_USE = r"(?:{n}\s*/|/\s*{n}\b|Path\(\s*{n}\b|join\([^)\n]*\b{n}\b|\b{n}\s*\.\s*(?:glob|rglob|iterdir|" \
               r"joinpath|" \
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
    parts = [part for ln in lines if _PY_WRITE_CALL.search(ln) for part in _py_targets(ln)]
    for part in parts + _py_process_targets(code):
        if part:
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
        p = _py_core_write(body.replace(";", "\n"), here)  # `.open("w")`, a process argv (review S311)
        if p:
            return f"`python3 -c` writes {p}, a vendored copy of the UI kit core"
    dirs = _heredoc_dirs(t, here)
    for n, body in _python_heredocs(t.raw):
        p = _py_core_write(body, dirs[n] if n < len(dirs) else (dirs[-1] if dirs else here))
        if p:
            return f"a `python3 <<EOF` heredoc writes {p}, a vendored copy of the UI kit core"
    walk, _ = _kit_walk(t.skeleton, here)
    # every listing of the line counts, before or after the writer (`xargs sed -i < <(find web ...)`)
    listed = [lst for words, d, o in walk for lst in _listings(words, d, t.raw, o)]
    bodies = [b for b, _level, _pf in core.scan(t.raw).shell_bodies]
    bodies_write = any(_writes_files(w) for b in bodies for w in simple_commands(core.scan(b).skeleton))
    for words, d, _origin in walk:
        prog = program(words)[0]
        if prog in DIR_CHANGERS or prog == "kit-sync.sh":
            continue
        hit = _tree_write(words, d, listed, bodies_write)
        if hit:
            return f"{hit} (it is, or holds, a vendored copy of the UI kit core)"
    return _kit_file_writes(t, here)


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


# PIPE-2: `rc=$?` right after the step, and `exit $rc` later, keep the step's status.
_STATUS_KEPT = re.compile(r"(?:^|[\s;&|(])([A-Za-z_]\w*)=\$\?(?=[\s;&|)]|$)")


def _rule_background_exit(t: Text) -> str | None:
    """PIPE-2: in a background command, the ship step is not what decides the command's exit code."""
    sk = _REDIRECT_OPS.sub(" ", t.skeleton)
    sk = re.sub(r"\$\(|[(){}`]", " ", sk)
    parts = _CHAIN_OPS.split(sk)
    pipelines: list[tuple[list[list[str]], str, int]] = []  # (stages, operator after it, offset where it began)
    stages: list[list[str]] = []
    pos = begin = 0
    for i in range(0, len(parts), 2):
        words = parts[i].split()
        while words and words[0] in KEYWORDS:
            words = words[1:]
        stages.append(words)
        op = parts[i + 1] if i + 1 < len(parts) else ""
        pos += len(parts[i]) + len(op)
        if op in ("|", "|&"):
            continue
        pipelines.append(([w for w in stages if w], op.strip() or op, begin))
        stages, begin = [], pos
    last = None
    for idx, (st, _op, start) in enumerate(pipelines):
        for j, w in enumerate(st):
            step = _ship_step(w)
            if step:
                last = (idx, j, step, start)
    if last is None:
        return None
    idx, j, step, start = last
    st, op, _ = pipelines[idx]
    after = [p for p in pipelines[idx + 1:] if p[0]]
    if j < len(st) - 1 and not t.pipefail and not _PIPEFAIL_ON.search(sk[:start]):
        sink = program(st[-1])[0] or st[-1][0]
        return (f"run in the background, `{step} ... | {sink}` exits with {sink}'s code, not {step}'s (no pipefail): "
                f"the task reads as done while the ship step failed")
    if not after:
        return None
    ops = [op] + [p[1] for p in pipelines[idx + 1:-1]]
    if all(o == "&&" for o in ops if o):
        return None  # a failed step ends the command with its own code
    kept = _STATUS_KEPT.search(" ".join(" ".join(w) for w in after[0][0]))
    if kept and re.search(rf"\bexit\s+\$\{{?{kept.group(1)}\b", t.raw):
        return None
    nxt = program(after[0][0][0])[0] or after[0][0][0][0]
    return (f"run in the background, `{step} ...` is followed by `{op or ';'} {nxt} ...`, so the command exits with "
            f"the last command's code, not {step}'s: the task reads as done while the ship step failed")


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
PY_MERGE_IMPORT = re.compile(r"^\s*(?:import\s+[\w.]*ship_(?:merge|train|wave)\b|from\s+[\w.]+\s+import\s+[^\n]*"
                             r"\bship_(?:merge|train|wave)\b|from\s+[\w.]*ship_(?:merge|train|wave)\s+import\b)",
                             re.MULTILINE)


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



# --- S313 lessons that became guards (AA-1425 C follow-up, lane g1) ---------------------------------------------
# Each rule cites its lesson; every pattern was replayed over the past Bash commands of the session transcripts
# (python3 .claude/hooks/replay_shell_guard.py) and narrowed until no legitimate past command was refused.

# PAID-1: turning on a paid AWS security / audit service (GuardDuty, Security Hub, Config recorder, Inspector, Macie,
# Detective) bills every month from that moment; the tech lead says yes to that one item, with its monthly cost, first
# (S255: GuardDuty was turned on under a general approval and had to be turned off again).
PAID_OPS = {("guardduty", "create-detector"): None, ("guardduty", "update-detector"): "--enable",
            ("securityhub", "enable-security-hub"): None, ("configservice", "put-configuration-recorder"): None,
            ("configservice", "start-configuration-recorder"): None, ("inspector2", "enable"): None,
            ("macie2", "enable-macie"): None, ("detective", "create-graph"): None}


def _rule_paid_service(t: Text) -> str | None:
    for words in simple_commands(t.skeleton):
        prog, args = program(words)
        if prog != "aws":
            continue
        op = _aws_service_op(args)
        if op in PAID_OPS and "help" not in args and (PAID_OPS[op] is None or PAID_OPS[op] in args):
            return f"`aws {op[0]} {op[1]}` turns on a paid AWS service (billed every month from then on)"
    return None


# ORG-1: a new repository or an org-wide GitHub setting needs the tech lead first (a repo was once created without
# asking; org secrets, variables, rulesets, Actions permissions and App installations change every repo at once).
_ORG_API_PATH = re.compile(r"^/?(?:orgs/[^/\s]+/(?:repos|rulesets|actions/permissions|installations)(?:/|$)"
                           r"|(?:user/)?installations/[^/\s]+/repositories(?:/|$)|user/repos/?$)")


def _rule_org_resource(t: Text) -> str | None:
    for words in simple_commands(t.skeleton):
        prog, args = program(words)
        if prog != "gh":
            continue
        if args[:2] in (["repo", "create"], ["repo", "fork"]):
            return f"`gh repo {args[1]}` (a new repository)"
        if args[:1] in (["secret"], ["variable"]) and len(args) > 1 and args[1] in ("set", "delete", "remove") and any(
                a in ("--org", "-o") or a.startswith("--org=") for a in args[2:]):
            return f"`gh {args[0]} {args[1]} --org` (an organisation-wide {args[0]})"
        if args[:1] == ["api"] and _api_method(args[1:]) != "GET":
            path = next((a for a in args[1:] if _ORG_API_PATH.match(a)), None)
            if path:
                return f"a writing `gh api {path}` (an organisation-level GitHub resource)"
    return None


# LABEL-1: a label set with the PR create / edit flags can fail silently with the App token (S246, a GraphQL error), and
# secret-scan.yml drops its baseline label on every push (S252, S256): add it over REST, after the final push.
def _rule_pr_label(t: Text) -> str | None:
    for words in simple_commands(t.skeleton):
        prog, args = program(words)
        if prog != "gh" or args[:1] != ["pr"]:
            continue
        if args[1:2] == ["create"] and any(a in ("--label", "-l") or a.startswith("--label=") for a in args[2:]):
            return "a label on the PR create command"
        if args[1:2] == ["edit"] and any(a == "--add-label" or a.startswith("--add-label=") for a in args[2:]):
            return "`--add-label` on the PR edit command"
    return None


# AWSCE-1: the AWS CLI keeps only the LAST of repeated `--group-by` flags (a cost report came back grouped by one key).
def _rule_ce_group_by(t: Text) -> str | None:
    for words in simple_commands(t.skeleton):
        prog, args = program(words)
        if prog == "aws" and _aws_service_op(args)[0] == "ce":
            n = sum(1 for a in args if a == "--group-by" or a.startswith("--group-by="))
            if n > 1:
                return f"`aws ce ...` with {n} `--group-by` flags (the CLI keeps only the last one)"
    return None


# ENV-2: `eval "$(aws configure export-credentials ... --format env-no-export)"` sets shell variables that are NOT
# exported, so the next `aws` / terraform child process still uses its default profile (S279: a budgets call ran
# against the default account instead of the one meant).
_EVAL_ENV_NO_EXPORT = re.compile(r"\beval\s+[\"']?(?:\$\(|`)\s*(?:\S*/)?aws\b[^)`]*\bconfigure\s+export-credentials\b"
                                 r"[^)`]*\benv-no-export\b")


def _rule_env_eval(t: Text) -> str | None:
    if t.raw and any(program(w)[0] == "eval" for w in simple_commands(t.skeleton)) and \
            _EVAL_ENV_NO_EXPORT.search(t.raw):
        return "`eval \"$(aws configure export-credentials ... --format env-no-export)\"` (the variables are not exported)"
    return None


# SHIP-1 (e): a ship step sent to the background with `&` inside the command can be stopped when the command's shell
# exits (S286: empty log, the PR never merged), and nothing reads its exit. run_in_background keeps both.
_BG_TOKENS = re.compile(r"(\$\(|[<>]\(|\(|\)|`|\|\||&&|\|&|;;&|;;|;&|\||;|\n|&)")
_BG_HEADS = {"for": "loop", "select": "loop", "while": "loop", "until": "loop", "if": "loop", "case": "case"}


@dataclass
class _Group:
    """One nesting level of shell code: ( ), { }, $( ), a loop / if / case, or the top level."""

    kind: str
    pending: list = field(default_factory=list)  # commands of the and-or list being read
    seen: list = field(default_factory=list)  # every command of the group, nested groups included
    words: list = field(default_factory=list)  # the command being read
    joined: bool = False  # the last operator was && || or |, so a newline continues the list

    def end_command(self) -> None:
        if self.words:
            self.pending.append(self.words)
            self.seen.append(self.words)
            self.words = []
            self.joined = False


def background_commands(skeleton: str) -> list[list[str]]:
    """Every simple command that a bare `&` sends to the background. The shell backgrounds the whole and-or list
    before the `&` (`a && b | c &`), and a group in that list with everything in it (`(a; b) &`, `{ a; b; } &`,
    `for ...; done &`). `;`, a newline and `&` end the list at their own nesting level only."""
    sk = re.sub(r"\\\n", " ", skeleton)
    sk = _REDIRECT_OPS.sub(" ", re.sub(r"\\.", "_", sk))
    stack = [_Group("top")]
    found: list[list[str]] = []

    def close(kind: str) -> None:
        if not any(g.kind == kind for g in stack[1:]):
            return  # a stray closing word
        while True:
            g = stack.pop()
            g.end_command()
            stack[-1].pending += g.seen
            stack[-1].seen += g.seen
            stack[-1].joined = False
            if g.kind == kind:
                return

    for n, part in enumerate(_BG_TOKENS.split(sk)):
        top = stack[-1]
        if n % 2 == 0:
            for w in part.split():
                top = stack[-1]
                if top.words:
                    if w == "{" and top.words[0] == "function":
                        top.words = []
                        stack.append(_Group("{"))
                    else:
                        top.words.append(w)
                elif w == "{":
                    stack.append(_Group("{"))
                elif w == "}":
                    close("{")
                elif w in _BG_HEADS:
                    stack.append(_Group(_BG_HEADS[w]))
                    if w in ("for", "select", "case"):
                        stack[-1].words.append(w)  # the rest is a word list, not a command
                elif w in ("done", "fi"):
                    close("loop")
                elif w == "esac":
                    close("case")
                elif w not in KEYWORDS:
                    top.words.append(w)
        elif part in ("$(", "<(", ">(", "("):
            stack.append(_Group("("))
        elif part == "`":
            if any(g.kind == "`" for g in stack):
                close("`")
            else:
                stack.append(_Group("`"))
        elif part == ")":
            if top.kind == "case":
                top.words = []  # the pattern of a case branch
                continue
            empty = top.kind == "(" and not top.words and not top.seen
            close("(")
            if empty and len(stack[-1].words) == 1:
                stack[-1].words = []  # `name() { ...; }`: the body is read as a group
        elif part in ("&&", "||", "|", "|&"):
            top.end_command()
            top.joined = True
        elif part == "\n" and top.joined and not top.words:
            continue
        else:
            top.end_command()
            if part == "&":
                found += top.pending
            top.pending = []
    return found


def _runs_inline_shell(words: list[str]) -> bool:
    """`bash -c '...'` or `bash <<EOF` (the quoted text / heredoc is the program)."""
    i = next((i for i, w in enumerate(words) if os.path.basename(w) in core.SHELLS), None)
    return i is not None and any(re.fullmatch(r"-[A-Za-z]*c[A-Za-z]*|<<.*", w) for w in words[i + 1:])


def _rule_ship_background(t: Text) -> str | None:
    if "&" not in t.skeleton:
        return None
    behind = background_commands(t.skeleton)
    step = next((s for s in map(_ship_step, behind) if s), None)
    if not step and any(_runs_inline_shell(w) for w in behind):  # `bash -c '<ship step>; echo $? > rc' &`
        step = next((s for body in texts_of(t.raw)[1:] for s in map(_ship_step, simple_commands(body.skeleton)) if s),
                    None)
    if step:
        return (f"`{step} ... &` (a ship step sent to the background inside the command, so its exit is never "
                f"read); run it in the foreground, or with the Bash tool's run_in_background")
    return None


# ECS-1 (in-script exec wrapper, S313): a hand-written live script that spawns tools/ecs/ecsx.sh (or ecsx_local.py)
# itself hides the SQL it sends from the PII hook, which reads only the Bash command. The script writes its payload
# and waits; the orchestrator runs the exec wrapper as its own Bash command. Only a process call that gets the wrapper
# counts: a script that calls curl and prints the ecsx command for the orchestrator passes.
_ECSX = r"\becsx(?:\.sh|_local\.py)\b"
_ECSX_NAME = re.compile(_ECSX)
_JS_SPAWNERS = r"(?:spawnSync|spawn|execFileSync|execFile|execSync|exec|execaSync|execaCommand|execa|fork)"
_PY_SPAWNERS = (r"(?:subprocess\s*\.\s*\w+|os\s*\.\s*(?:system|popen|exec\w*|spawn\w*|posix_spawn\w*)"
                r"|pexpect\s*\.\s*\w+|(?:asyncio\s*\.\s*)?create_subprocess_(?:exec|shell)|pty\s*\.\s*spawn"
                r"|commands\s*\.\s*getoutput|Popen|check_output|check_call)")
_PY_FROM = re.compile(r"^\s*from\s+(?:subprocess|os|pexpect|asyncio)\s+import\s+([^\n]+)", re.MULTILINE)
_PY_FROM_NAME = re.compile(r"(run|call|Popen|check_\w+|get\w*output|system|popen|exec\w+|spawn\w*|posix_spawn\w*"
                           r"|create_subprocess_\w+)(?:\s+as\s+(\w+))?")
NODE_SCRIPT = re.compile(r".+\.[cm]?js")
MAX_CALL_CHARS = 4000  # how far the arguments of one call are read (a bound for code the reader gets wrong)
_CALLBACK = re.compile(r"=>|\bfunction\b")


def _started_args(code: str, start: int) -> str:
    """The arguments of a call whose `(` ends at start, up to its `)` or to an inline callback (`execFile('curl', [...],
    (e, out) => { ... })`: the callback runs later, it is not what the call starts)."""
    depth, i, end = 1, start, min(len(code), start + MAX_CALL_CHARS)
    while i < end:
        c = code[i]
        if c in "'\"`":
            q = c * 3 if c != "`" and code.startswith(c * 3, i) else c
            i += len(q)
            while i < end and not code.startswith(q, i):
                i += 2 if code[i] == "\\" else 1
            i += len(q)
            continue
        if c in "=f" and _CALLBACK.match(code, i):
            break
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
            if depth == 0:
                break
        i += 1
    return code[start:i]


def _spawner_names(code: str, python: bool) -> str:
    """A pattern of the names that start a process in this script: the library calls and their local names."""
    base = _PY_SPAWNERS if python else _JS_SPAWNERS
    names: set[str] = set()
    if python:
        for m in _PY_FROM.finditer(code):
            for item in m.group(1).strip("() \t\r").split(","):
                known = _PY_FROM_NAME.fullmatch(item.strip())
                if known:
                    names.add(known.group(2) or known.group(1))
        names |= {m.group(1) + r"\s*\.\s*\w+" for m in re.finditer(r"\bimport\s+(?:subprocess|pexpect)\s+as\s+(\w+)",
                                                                  code)}
    else:
        names |= {m.group(1) for m in re.finditer(rf"\b{_JS_SPAWNERS}(?:\s+as\s+|\s*:\s*)(\w+)", code)}
    # `const run = promisify(execFile)`, `run = subprocess.run`
    names |= {m.group(1) for m in re.finditer(rf"\b(\w+)\s*=\s*(?:[\w.]+\(\s*)?(?:\w+\.)?{base}\b(?!\s*[\w.(])", code)}
    return "(?:" + "|".join([base, *sorted(names)]) + ")"


_DEF = re.compile(r"\bfunction\s+(\w+)\s*\(([^()]*)\)|\b(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s*)?(?:function\s*)?"
                  r"\(([^()]*)\)|^[ \t]*(?:async[ \t]+)?def[ \t]+(\w+)[ \t]*\(([^()]*)\)", re.MULTILINE)


def _spawn_helpers(code: str, call: re.Pattern) -> set[str]:
    """Functions of the script that start a process with one of their parameters (`function sh(cmd, args) {
    spawnSync(cmd, args) }`): a call of one of them with the wrapper starts it."""
    out: set[str] = set()
    defs = list(_DEF.finditer(code))
    for i, d in enumerate(defs):
        name, params = next((d.group(g), d.group(g + 1)) for g in (1, 3, 5) if d.group(g))
        names = [m.group(1) for m in re.finditer(r"(?:^|,)\s*(?:\.\.\.|\*{1,2})?\s*(\w+)", params)]
        body_end = defs[i + 1].start() if i + 1 < len(defs) else len(code)
        if names and any(re.search(rf"\b(?:{'|'.join(names)})\b", _started_args(code, m.end()))
                         for m in call.finditer(code, d.end(), body_end)):
            out.add(name)
    return out


def _code_only(args: str) -> str:
    """Call arguments without the text of plain strings; a template literal or f-string keeps its {placeholders}."""
    args = re.sub(r"`([^`]*)`|\bf\"([^\"\n]*)\"|\bf'([^'\n]*)'",
                  lambda m: " ".join(re.findall(r"\{([^{}]*)\}", next((g for g in m.groups() if g), ""))), args)
    return re.sub(r"\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*'", " ", args)


_INJECT_OPT = re.compile(r"[\"']--inject[\"']")
_INJECT_AUTO_DEFAULT = re.compile(r"(?:(?<![=!<>])[=:]|\|\||\?\?|\bor\b)\s*[\"']auto[\"']")


def _waits_for_injection(code: str, cmd: str) -> bool:
    """The script has the `--inject wait|auto` option and this command leaves it on wait: every --inject of the
    command says wait, or there is none and the script does not default to auto."""
    if not _INJECT_OPT.search(code):
        return False
    modes = re.findall(r"--inject(?:\s+|=)[\"']?([^\s\"';&|)]*)", cmd)
    return all(m == "wait" for m in modes) if modes else not _INJECT_AUTO_DEFAULT.search(code)


def script_spawns_ecsx(path: Path, code: str, cmd: str = "") -> bool:
    """The script starts the ECS exec wrapper itself: Python / node through a process call that gets the wrapper (in
    the call, in a variable given to it, or through a helper function of the script), shell as a command. A script
    with an `--inject wait|auto` option passes while the command cmd leaves it on wait."""
    if not _ECSX_NAME.search(code):
        return False
    if path.suffix in (".py", ".js", ".cjs", ".mjs"):
        if _waits_for_injection(code, cmd):
            return False
        call = re.compile(r"(?<![\w$])" + _spawner_names(code, path.suffix == ".py") + r"\s*\(")
        calls = [call]
        helpers = _spawn_helpers(code, call)
        if helpers:
            calls.append(re.compile(rf"(?<![\w$])(?:{'|'.join(sorted(helpers))})\s*\("))
        held = {m.group(1) for m in re.finditer(rf"\b([A-Za-z_]\w*)\s*=(?![=>])[^\n;]*{_ECSX}", code)}
        held_re = re.compile(rf"(?<![\w$.])(?:{'|'.join(sorted(held))})\b") if held else None
        for c in calls:
            for m in c.finditer(code):
                args = _started_args(code, m.end())
                if _ECSX_NAME.search(args) or (held_re and held_re.search(_code_only(args))):
                    return True
        return False
    for t in texts_of(code, "bash", str(path)):
        for words in simple_commands(t.skeleton):
            prog, args = program(words)
            if prog in ("ecsx.sh", "ecsx_local.py") or (re.fullmatch(r"python[0-9.]*", prog) and args
                                                        and os.path.basename(args[0]) == "ecsx_local.py"):
                return True
    return False


# PW-1: a hand-written Playwright script that pins the browser binary (executablePath to ms-playwright/chromium-1217)
# breaks once that build is removed (S313: `npx playwright install` removed build 1217, then 1248, under two scripts).
_PW_PIN = re.compile(r"ms-playwright/chromium[\w-]*-\d+|chromium-\d{4}")
_PW_EXEC = re.compile(r"\bexecutable_?[Pp]ath\b")


def script_pins_chromium(code: str) -> bool:
    return bool(_PW_EXEC.search(code) and _PW_PIN.search(code))


NODE_VALUE_OPTS = frozenset({"-r", "--require", "--import", "--loader", "-e", "--eval", "-p", "--print"})


def _node_scripts_run(t: Text, cwd: Path) -> list[Path]:
    """.tmp-session / scratchpad node scripts this text runs (`node [opts] <file>.js|cjs|mjs`)."""
    out: list[Path] = []
    here = cwd
    for words in simple_commands(t.skeleton):
        prog, args = program(words)
        if prog in DIR_CHANGERS:
            here = _move(here, prog, args)
            continue
        if prog != "node":
            continue
        a = list(args)
        while a and a[0].startswith("-"):
            if a[0] in ("-e", "--eval", "-p", "--print"):
                a = []
                break
            a = a[2:] if a[0] in NODE_VALUE_OPTS else a[1:]
        if not a or not NODE_SCRIPT.fullmatch(a[0]) or "$" in a[0] or "`" in a[0]:
            continue
        p = os.path.expanduser(a[0])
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
    return out


# PG-1 (main session only): the orchestrator runs its scratch Postgres in its own cluster (<scratchpad>/orch-pg*),
# never in a lane's data dir (<scratchpad>/<lane key>-*, lane.js COMMON): the wrong database, and the running lane can
# break (S283).
_SCRATCH_DIR = re.compile(r"^/tmp/claude-[^/]+/(?:[^/]+/)*scratchpad/([^/]+)")
PG_PROGRAMS = frozenset({"pg_ctl", "initdb", "postgres", "pg_ctlcluster"})
PG_CLEANUP = frozenset({"stop", "status"})  # ending a finished lane's leftover cluster frees its memory


def _rule_pg_lane_dir(t: Text) -> str | None:
    for words in simple_commands(t.skeleton):
        prog, args = program(words)
        if prog not in PG_PROGRAMS or (prog in ("pg_ctl", "pg_ctlcluster") and PG_CLEANUP & set(args)):
            continue
        dirs = [w.split("=", 1)[1] for w in words if w.startswith("PGDATA=")]
        for i, a in enumerate(args):
            if a in ("-D", "--pgdata") and i + 1 < len(args):
                dirs.append(args[i + 1])
            elif a.startswith("-D") and len(a) > 2:
                dirs.append(a[2:])
            elif a.startswith("--pgdata="):
                dirs.append(a.split("=", 1)[1])
        if prog == "initdb":
            dirs += [a for a in args if not a.startswith("-") and "/" in a][:1]
        for d in dirs:
            m = _SCRATCH_DIR.match(os.path.expanduser(d))
            if m and not m.group(1).startswith("orch-pg"):
                return (f"`{prog}` on {d}: a lane's scratch Postgres folder (the orchestrator's own cluster is "
                        f"<scratchpad>/orch-pg)")
    return None


# RMIMPORT-1 (GRD-13): `rm -r` / `git clean` of a session folder .tmp-session/S<nnn>/ while a script of another
# session folder imports or requires a file under it (S280: a clean-up removed S270/live/aa741/aa741_lib.mjs, which a
# trial runner in S275 still imported, so the trial failed). Long-lived helpers belong in tools/.
_SESSION_DIR = re.compile(r"^(.*/\.tmp-session)/(S\d+)(?:/|$)")
_IMPORT_LINE = re.compile(r"\bimport\b|\brequire\s*\(|\bsys\.path\b|spec_from_file_location|\brunpy\b|\bimportlib\b")
_QUOTED = re.compile(r"[\"']([^\"'\n]+)[\"']")
IMPORT_SCAN_MAX_FILES = 20000
_SCAN_SUFFIXES = (".py", ".mjs", ".cjs", ".js")
_SCAN_SKIP = frozenset({"node_modules", ".git", "__pycache__", ".venv", "venv", "wt"})


def _importer_of(target: Path, sessions: Path, own: str) -> str | None:
    """'<file> imports <spec>' for the first script of another session folder that imports a file under target."""
    seen = 0
    try:
        tops = sorted(d for d in sessions.iterdir() if d.is_dir() and re.fullmatch(r"S\d+\S*", d.name)
                      and d.name != own and not d.name.startswith(own + "-"))
    except OSError:
        return None
    tgt = os.path.normpath(str(target))
    for top in tops:
        for dirpath, dirnames, filenames in os.walk(top):
            dirnames[:] = [d for d in dirnames if d not in _SCAN_SKIP]
            for fn in filenames:
                if not fn.endswith(_SCAN_SUFFIXES):
                    continue
                seen += 1
                if seen > IMPORT_SCAN_MAX_FILES:
                    return None
                f = Path(dirpath) / fn
                code = _read(f)
                if not code or own not in code:
                    continue
                for line in code.splitlines():
                    if own not in line or not _IMPORT_LINE.search(line):
                        continue
                    for spec in _QUOTED.findall(line):
                        if own not in spec:
                            continue
                        if spec.startswith("/"):
                            cand = spec
                        elif ".tmp-session/" in spec:
                            cand = str(sessions.parent / spec[spec.index(".tmp-session/"):])
                        else:
                            cand = str(f.parent / spec)
                        cand = os.path.normpath(cand)
                        if cand == tgt or cand.startswith(tgt + "/"):
                            return f"{f.relative_to(sessions.parent)} imports {spec}"
    return None


def session_dir_check(t: Text, here: Path) -> str | None:
    """RMIMPORT-1: the session folder a `rm -r` / `git clean` removes is still imported by another session's script."""
    for words in simple_commands(t.skeleton):
        prog, args = program(words)
        if prog in DIR_CHANGERS:
            here = _move(here, prog, args)
            continue
        if prog == "rm" and any(RM_RECURSIVE.match(x) for x in args):
            paths, base = [x for x in args if not x.startswith("-")], here
        elif prog == "git":
            a, base = list(args), here
            while a and a[0].startswith("-"):
                if a[0] == "-C" and len(a) > 1:
                    base = _cd(base, a[1:2])
                a = a[2:] if a[0] in ("-C", "-c") else a[1:]
            if a[:1] != ["clean"]:
                continue
            paths = [x for x in a[1:] if not x.startswith("-")]
        else:
            continue
        for p in paths:
            if any(c in p for c in "$`*?") or p.startswith(("'", '"')):
                continue
            p = os.path.expanduser(p)
            if p.startswith("/"):
                full = p
            elif p.startswith(".tmp-session/"):
                full = str(ROOT / p)
            elif _unknown(base):
                continue
            else:
                full = str(base / p)
            full = os.path.normpath(full)
            m = _SESSION_DIR.match(full + "/")
            if not m or not os.path.isdir(full):
                continue
            who = _importer_of(Path(full), Path(m.group(1)), m.group(2))
            if who:
                return f"`{prog} ... {p}`: {who} (a script of another session still loads a file under it)"
    return None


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
        return f"BLOCKED by aa_shell_guard {self.rule}: {self.detail}.\n{self.fix}\n(lessons: {LESSONS})\n{NOTHING_RAN}"


FIX = {
    "PKILL-1": "The pattern also matches the shell running this command (its command line holds the pattern). Stop a "
               "background task with TaskStop, kill a PID you saved (`echo $! > pidfile`; `kill $(cat pidfile)`), "
               "wait with `wait <pid>` or a loop on `kill -0 <pid>`, or match the exact name with `pkill -x <name>`.",
    "ZSH-1": "The Bash tool runs zsh, which does not split an unquoted $VAR. Use `for x in ${=VAR}`, a real array "
             "(`A=(a b)`), or wrap the loop in `bash -c '...'` / a bash script. A file list: `sed -i ... ${=L}`, or "
             "`git grep -l -z x | xargs -0 -r sed -i ...`.",
    "PAID-1": "A paid AWS service is turned on only after the tech lead's explicit yes with the monthly cost (skill "
              "ai-nghiep, decision page); he runs it, or it goes through Terraform with an approval ref. Reads "
              "(list-detectors, describe-*) are fine.",
    "ORG-1": "Ask the tech lead first (decision page): a new repository and org-wide GitHub settings change every "
             "repo; he creates it himself. Repo-level reads (gh repo view, gh api GET) are fine.",
    "LABEL-1": "Add the label over REST after the final push: tools/github/as-app.sh --repos <Repo> -- gh api -X POST "
               "repos/<org>/<repo>/issues/<n>/labels -f 'labels[]=<name>'.",
    "AWSCE-1": "Give every key to ONE flag: --group-by Type=DIMENSION,Key=SERVICE Type=DIMENSION,Key=USAGE_TYPE.",
    "ENV-2": "Use --format env (exported), or pass the values to one command: env $(aws configure export-credentials "
             "--profile <p> --format env-no-export | tr '\\n' ' ') aws ... (inside bash -c).",
    "PW-1": "Launch with the defaults (chromium.launch({ headless: true })): Playwright finds its own browser; never "
            "pin executablePath to an ms-playwright/chromium-NNNN build.",
    "PG-1": "Run the orchestrator's scratch Postgres in its own cluster: initdb / pg_ctl -D <scratchpad>/orch-pg "
            "-o '-p 55433'. A lane's cluster (<scratchpad>/<lane key>-*) belongs to that lane.",
    "RMIMPORT-1": "Move the shared helper into tools/ (or copy it into the importing session folder) first, then "
                  "remove the old session folder; or remove only the folders nothing imports.",
    "ENV-1": "When the inner command fails or prints nothing, `export` prints the whole environment (tokens "
             "included). Use: C=$(aws configure export-credentials --profile aa365-sso --format env-no-export "
             "</dev/null); grep -q '^AWS_ACCESS_KEY_ID=' <<<\"$C\" || exit 1; env -u AWS_PROFILE "
             "$(tr '\\n' ' ' <<<\"$C\") <command>  (inside bash -c).",
    "ENV-3": core.FIX["ENV-3"],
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
    "PIPE-2": "Make the ship step the whole background command and keep its output: `python3 tools/github/"
              "ship_wave.py <targets> > .tmp-session/S<nnn>/ship-<name>.log 2>&1` (run_in_background), then read it "
              "in a separate call with python3 tools/github/ship_status.py (MERGED only from the {\"exit\": N} "
              "line). If it must be one command, keep the status: `<step> > log 2>&1; rc=$?; tail -20 log; exit $rc`.",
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


RULES = (("PKILL-1", _rule_pkill), ("ZSH-1", _rule_zsh), ("ENV-1", _rule_env), ("ENV-2", _rule_env_eval),
         ("ENV-3", _rule_env_dump), ("SHIP-1", _rule_ship_command), ("SHIP-1", _rule_ship_background),
         ("ECS-1", _rule_ecs_exec), ("BG-1", _rule_background), ("PIPE-1", _rule_pipe_exit),
         ("GITVAR-1", _rule_git_empty_var), ("PAID-1", _rule_paid_service), ("ORG-1", _rule_org_resource),
         ("LABEL-1", _rule_pr_label), ("AWSCE-1", _rule_ce_group_by))
RULE_IDS = tuple(dict.fromkeys(r for r, _ in RULES)) + ("RAM-1", "WT-1", "TF-1", "UAT-1", "PW-1", "PG-1",
                                                       "RMIMPORT-1")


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


def _rule_override_scope(t: Text, here: Path | None = None) -> str | None:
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
        here = here or ROOT
        for words in simple_commands(t.skeleton):
            prog, args = program(words)
            if prog in DIR_CHANGERS:
                here = _move(here, prog, args)  # review S311: a relative file is read from the command's directory
            elif prog in ("source", ".") and args:
                path = os.path.expanduser(args[0])
                body = None
                if not _unreadable_path(args[0]) and (path.startswith("/") or not _unknown(here)):
                    body = _read(Path(path) if path.startswith("/") else here / path)
                if body is None:  # a variable, an unknown directory or a missing file: it may set a switch
                    return (f"`set -a` then `{prog} {args[0]}`, a file this guard cannot read (allexport would export "
                            f"any override switch it sets to every later command)")
                hit = _SWITCH_LINE.search(body)
                if hit:
                    return (f"`set -a` then `{prog} {args[0]}`, which sets {hit.group(1)} (allexport exports it to "
                            f"every later command)")
            elif prog == "eval" and (not args or any(_unreadable_path(a) or a.startswith("$") for a in args)):
                return ("`set -a` then `eval` of text this guard cannot read (allexport would export any override "
                        "switch it sets to every later command)")
    return None


# S311 (S310 hook test gap): `set -a` (allexport) turns a plain `AA_SKIP_GITLEAKS=1` into an export, so the switch
# covered the later `git push` exactly like `export AA_SKIP_GITLEAKS=1`, which OVR-1 already refused.
_ALLEXPORT_ON = re.compile(r"(?:^|[\s;&|(])(?:set(?:\s+[-+][A-Za-z]+)*\s+(?:-[A-Za-z]*a[A-Za-z]*|-o\s+allexport)\b"
                           r"|setopt\s+(?:[A-Za-z_]+\s+)*(?i:all_?export)\b)")
_SWITCH_ASSIGN = re.compile(r"(?:^|[\s;&|(])(" + "|".join(OVERRIDES) + r")=")
_SWITCH_LINE = re.compile(r"^\s*(?:export\s+)?(" + "|".join(OVERRIDES) + r")=", re.MULTILINE)


RULE_IDS = RULE_IDS + ("OVR-1",)


def _strip_js_comments(text: str) -> str:
    return "\n".join(line for line in text.splitlines() if not line.lstrip().startswith(("//", "*", "/*")))


def _script_checks(path: Path, code: str, cmd: str) -> Refusal | None:
    """The S313 checks of a hand-written script the command runs: it starts the ECS exec wrapper itself (ECS-1), or
    pins a Playwright browser build (PW-1)."""
    if script_spawns_ecsx(path, code, cmd):
        return Refusal("ECS-1", f"{path.name} starts the ECS exec wrapper (tools/ecs/ecsx.sh / ecsx_local.py) itself, "
                       f"out of the PII hook's sight", "A script with an `--inject` option: run it with `--inject wait`. "
                       "Any other: take the call that starts the wrapper out of the script; it writes its payload, "
                       "prints the ecsx command (printing is fine) and waits. Run tools/ecs/ecsx.sh <payload> as its "
                       "own Bash command (orchestrator only).")
    if script_pins_chromium(code):
        return Refusal("PW-1", f"{path.name} pins the Playwright browser build (executablePath to "
                       f"ms-playwright/chromium-NNNN)", FIX["PW-1"])
    return None


def check(cmd: str, cwd: Path | None = None, proc: Path = Path("/proc"), subagent: bool = False,
          background: bool = False) -> Refusal | None:
    """The first refusal, or an `ask` Refusal when only the tech lead's ECS-1 bypass let the command through.
    `background`: the Bash tool's run_in_background (PIPE-2 applies only then)."""
    cwd = cwd or ROOT
    texts = texts_of(cmd)
    if background:
        for t in texts:
            hit = _rule_background_exit(t)
            if hit:
                where = "" if t.origin == "command" else f" (in {Path(t.origin).name})"
                return Refusal("PIPE-2", hit + where, FIX["PIPE-2"])
    override = _override(cmd, "AA_RAM_OVERRIDE", subagent)
    ecs_bypass = _override(cmd, "AA_ECSX_BYPASS", subagent)
    ask: list[str] = []  # ECS-1 hits the bypass let through: a human confirms them
    for t in texts:
        hit = _rule_override_scope(t, cwd)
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
            hit = _script_checks(path, code, t.raw)
            if hit:
                return hit
        for path in _node_scripts_run(t, cwd):
            body = _read(path)
            hit = _script_checks(path, _strip_js_comments(body), t.raw) if body is not None else None
            if hit:
                return hit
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
    if not subagent:
        for t in texts:
            hit = _rule_pg_lane_dir(t)
            if hit:
                return Refusal("PG-1", hit, FIX["PG-1"])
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
        hit = session_dir_check(t, here)
        if hit:
            return Refusal("RMIMPORT-1", hit + where, FIX["RMIMPORT-1"])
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


RULE_IDS = RULE_IDS + ("KIT-1", "PIPE-2")  # KIT-1: the path walk in check(); PIPE-2: background commands only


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
        background = (data.get("tool_input") or {}).get("run_in_background") is True
        refusal = check(cmd, Path(str(data.get("cwd") or ROOT)), subagent=subagent, background=background)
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
        # S311 decision D7 (tech lead): auto mode approved the "ask" without a human (live test 11/12/2026, an echo
        # ran in the CIS api container), so the bypass is refused for Claude. The tech lead runs a raw ECS exec in
        # his own terminal, where this hook does not apply.
        _log("ECS-1 bypass refused", cmd)
        print(f"BLOCKED by aa_shell_guard ECS-1: the AA_ECSX_BYPASS override is refused for Claude since S311 (auto "
              f"mode approved its 'ask' without a human). Use tools/ecs/ecsx.sh; a raw ECS exec is the tech lead's, "
              f"run in his own terminal. ({refusal.detail})", file=sys.stderr)
        return 2
    if refusal:
        _log(refusal.rule, cmd)
        print(refusal.message(), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
