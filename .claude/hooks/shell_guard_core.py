#!/usr/bin/env python3
"""Shell guard core: generic shell-mistake refusals for an agent's Bash tool (PreToolUse hook).

Part of the new-project kit. A project runs it as is (`python3 .claude/hooks/shell_guard_core.py`, reading the hook
JSON on stdin) or imports it and adds its own rules on top (an overlay). Keep this file free of project names: the
kit's template repo copies it byte for byte.

Rules (main session and subagents alike; exit 2 refuses, the message goes to stderr):

  PKILL-1  `pkill -f <pattern>`, and `pgrep -f` that feeds kill/xargs or drives an until/while wait loop. The pattern
           also matches the shell that runs the command (its own command line holds the pattern), so the command kills
           itself or the loop never ends. Also inside `bash -c` and bash heredocs. Use a saved PID, `wait <pid>`.
  ZSH-1    In a zsh top-level shell, `for x in $VAR` and `set -- $VAR` do not split $VAR into words: the loop runs once
           with the whole string. Only at the zsh level: the same text inside `bash -c '...'`, a bash heredoc or a
           script run by bash is fine. A zsh array (`VAR=(a b)` in the same command) is fine. Use `for x in ${=VAR}`.
           Also a bare `$VAR` argument of a file writer (sed -i, perl -i, rm, git add/rm/checkout/restore) when VAR was
           set in the same command from a search (`L=$(git grep -l x); sed -i s/a/b/ $L`: sed gets one file name
           holding every path, so nothing is edited). `${=VAR}`, an array and `xargs -0` pass; a reader (`sed -n`,
           `cat`, pytest) and `ls` of one name pass, since a one-file result works (a replay of past commands: 4 of 5
           such reads worked).
  ENV-1    `export $(...)`: when the inner command fails or prints nothing, `export` prints the whole environment,
           tokens included. Pass the variables to one command with `env $(...) <command>` after checking the output.
  ENV-3    A command that prints the whole environment, values included: `env` / `printenv` with no command or name,
           bare `export` / `export -p` / `declare -x|-p` / `typeset -x|-p` / `set`, a read of /proc/<pid>/environ,
           `docker|podman|kubectl ... env`. The output (tokens included) stays in the transcript and in logs. Passes
           when a later stage of the same pipeline keeps the names only (`| cut -d= -f1`, `| sed 's/=.*//'`,
           `| awk -F= '{print $1}'`) or counts (`| wc`, `| grep -c|-q`). `| grep <pattern>` does not: it prints the
           values it matches, also of variables nobody meant. Nor does a stage that copies the output
           first (`| tee f |`) or a file. A variable of the same command that holds `env ...` counts as its value:
           `E="env -u X"; ${=E}` is refused, `${=E} pytest ...` passes.
           Not seen: `echo "$(env)"` (quoted text is blanked), a script file, a program that prints its own
           environment (python os.environ).
  BG-1     A background job whose stdout goes to /dev/null (`cmd >/dev/null 2>&1 &`, `nohup ... >/dev/null`): when it
           fails nobody can tell why. Write a log file or use the tool's own background mode.
  WT-1     `git worktree add` with a path outside <project>/.tmp-session/wt/ (resolved from -C <repo> and `cd`; a
           quoted one-word path and `~/` are read too): lane worktrees live in one ignored folder, never inside another
           checkout.
  TF-1     `terraform|tofu apply|destroy` from a lane worktree (.tmp-session/wt/**), a checkout that is not on
           main/master, or a place this guard cannot read (a variable or quoted directory, `-chdir=$X`, a detached HEAD,
           not a git checkout), or of a plan file in a lane worktree: the state then holds code that is not on main,
           and the next apply from main reverts it. `cd`, `env -C` and `-chdir` are followed.
  GITVAR-1 `git rebase` / `git reset` with an argument that is only an unquoted variable (`$BASE`, `${SHA}`): when
           it is empty the word vanishes and git runs on its default target (`git rebase --onto main $P1` replayed onto
           main and dropped the branch's own commits; a hard reset to an empty `$SHA` throws the working tree away).
           `${VAR:?}` stops the shell instead, and a quoted "$VAR" makes git refuse the empty argument; both pass.
  RAM-1    A heavy command (next build, npm ci, playwright, vitest/jest, tsc, docker build, make test, tox, npm test, a
           pytest run of a whole directory or with -n, a push that runs a pre-push hook) while MemAvailable is below
           MEM_FLOOR_MIB, or below MEM_BUSY_MIB with MAX_HEAVY_PROCS heavy processes already running. In a lane
           worktree a pytest run is refused whatever the free memory when it asks for more than LANE_MAX_WORKERS xdist
           workers (PYTEST_ADDOPTS included) or collects a whole test directory (even next to a test file), and so
           are `make test` and `tox`; `pytest --version` / `--collect-only` run nothing. Override (logged): prefix
           `GUARD_RAM_OVERRIDE=1` (an overlay may name its own variable).

How it reads a command: a small shell lexer blanks quoted text and drops comments and heredoc bodies, so a rule never
fires on text that is only an argument (`grep 'pkill -f' x`); a quoted literal that is one plain word keeps its text
(`"gh" pr merge`, `cd "apps/x"`), and a leading backslash on the program name is ignored (`\\gh`); the bodies of
`bash -c '...'` / `sh -c` and of `bash <<EOF` heredocs are read again as bash. Static reading, so a heuristic: a
command built at run time (eval, a variable holding the program name) is not seen.

Every refusal message ends with NOTHING_RAN: a refused command runs nothing at all, the file writes of its heredocs
included, so an agent must not assume a `cat > f <<EOF` part of it happened.

Failure: unreadable input passes (exit 0); an error inside the hook passes with a warning on stderr (the hook saves an
agent from a mistake; CI runs its tests). Refusals are appended to .tmp-session/guard-hits.log.

The numbers (memory floors, worker cap) are guard settings of the developer machine, not product thresholds.

Test: python3 .claude/hooks/test_shell_guard_core.py
"""

from __future__ import annotations

import json
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parents[2])
HITS_LOG = ROOT / ".tmp-session" / "guard-hits.log"

MEM_FLOOR_MIB = 2048  # refuse a heavy command below this MemAvailable
MEM_BUSY_MIB = 4096  # ... or below this when MAX_HEAVY_PROCS heavy processes already run
MAX_HEAVY_PROCS = 3
MAX_SCRIPT_BYTES = 1_000_000
# The last line of every refusal: a refused Bash command runs nothing, its heredoc file writes included (an agent once
# went on as if the `cat > x <<EOF` half of a refused command had written its file).
NOTHING_RAN = "Nothing in this command ran (heredoc file writes included): rerun the writes separately."

SHELLS = frozenset({"bash", "sh", "zsh", "dash"})
WRAPPERS = frozenset({"sudo", "nohup", "setsid", "command", "time", "exec", "nice", "env", "stdbuf", "builtin"})
WRAPPER_VALUE_OPTS = {"env": ("-u", "--unset", "-C", "--chdir", "-S", "--split-string"), "nice": ("-n", "--adjustment"),
                      "sudo": ("-u", "-g", "-U", "-C", "-D", "-h", "-p", "-r", "-t")}
SEPARATORS = re.compile(r"\|\||&&|[;&|\n]|\$\(|<\(|>\(|`|\(|\)|\{|\}")
KEYWORDS = frozenset({"do", "then", "else", "elif", "!", "if", "while", "until", "fi", "done", "esac"})


@dataclass
class Text:
    """One piece of shell code to check: the skeleton (quotes blanked, heredoc bodies and comments dropped)."""

    skeleton: str
    level: str  # "zsh" (the Bash tool's top-level shell) or "bash" (bash -c, bash heredoc, a script run by bash)
    origin: str = "command"
    raw: str = ""  # the code as written (quotes kept): scan() blanks a quoted API path or GraphQL query
    pipefail: bool = False  # the shell running this text was started with `-o pipefail` (bash -o pipefail -c '...')


@dataclass
class Scan:
    skeleton: str
    shell_bodies: list = field(default_factory=list)  # (body, level, started with -o pipefail)


# Overlay hooks: a project adds its own wrappers and push tools here (it imports this module, then extends them).
# DASHDASH_WRAPPERS: a program that runs the command after `--` -> the options before `--` that take a value.
DASHDASH_WRAPPERS: dict[str, tuple[str, ...]] = {}
# PUSHERS: scripts that push (each push runs the repo's pre-push hook), so RAM-1 treats them as heavy.
PUSHERS: set[str] = set()


def wt_bases() -> tuple[str, ...]:
    """Where lane worktrees may live: <ROOT>/.tmp-session/wt/."""
    return (f"{ROOT}/.tmp-session/wt/",)


# --- lexer -------------------------------------------------------------------------------------------------------

_SHELL_C = re.compile(r"(?:^|[\s;&|(`])(bash|sh|zsh|dash)(?:\s+-[A-Za-z]+(?:\s+[a-z]+)?)*?\s+-[A-Za-z]*c[A-Za-z]*\s*$")
_HEREDOC = re.compile(r"<<(-?)\s*(?:'([^']*)'|\"([^\"]*)\"|\\?([A-Za-z_][A-Za-z0-9_]*))")
_HEREDOC_SHELL = re.compile(
    r"^\s*(?:[A-Za-z_]\w*=\S*\s+)*(?:(?:timeout\s+\S+|nohup|env|time|exec)\s+)*(?:/\S*/)?(bash|sh|zsh|dash)"
    r"(?:\s+-[A-Za-z]+)*\s*(?:-s\b[^<]*)?$")


# A quoted literal that is one plain word keeps its text (S310 hook test M4: `"gh" pr merge` and `'aws' ecs ...` were
# blanked to `""` and no rule saw the program); a literal with a space or a shell character is still blanked.
_PLAIN_WORD = re.compile(r"[\w./@%+=:,-]+")


def scan(cmd: str) -> Scan:
    """Blank quoted text (a one-word literal keeps its text), drop comments and heredoc bodies; collect bash -c / bash
    heredoc bodies."""
    out: list[str] = []
    bodies: list[tuple[str, str]] = []
    pending: list[tuple[str, bool, str | None]] = []  # heredocs opened on this line: (delim, strip_tabs, level)
    i, n = 0, len(cmd)
    while i < n:
        c = cmd[i]
        if c == "\\" and i + 1 < n:
            out.append(cmd[i:i + 2])
            i += 2
            continue
        if c in "'\"" or (c == "$" and i + 1 < n and cmd[i + 1] == "'"):
            start = i + 2 if c == "$" else i + 1
            q = "'" if c == "$" else c
            j = start
            while j < n and cmd[j] != q:
                if cmd[j] == "\\" and (q == '"' or c == "$") and j + 1 < n:
                    j += 1
                j += 1
            lit = cmd[start:j]
            m = _SHELL_C.search("".join(out[-40:]) if out else "")
            if m:
                bodies.append((lit, "zsh" if m.group(1) == "zsh" else "bash", "pipefail" in m.group(0)))
                out.append(q + q)
            elif _PLAIN_WORD.fullmatch(lit):
                out.append(lit)  # `"gh" pr merge`, `git pu''sh`, `cd "apps/x"`: a one-word literal reads as its text
            elif not lit and ((out and out[-1][-1:] not in ("", " ", "\t", "\n", ";", "&", "|", "("))
                              or (j + 1 < n and cmd[j + 1] not in " \t\n;&|)")):
                pass  # an empty literal inside a word (`pkill -f"" x`, `pu''sh`) adds nothing to it
            else:
                out.append(q + q)
            i = j + 1
            continue
        if c == "#" and (i == 0 or cmd[i - 1] in " \t\n;&|("):
            j = cmd.find("\n", i)
            i = n if j < 0 else j
            continue
        if c == "<" and cmd.startswith("<<", i) and not cmd.startswith("<<<", i):
            m = _HEREDOC.match(cmd, i)
            if m:
                delim = m.group(2) if m.group(2) is not None else (m.group(3) if m.group(3) is not None
                                                                   else m.group(4))
                line_start = "".join(out).rfind("\n") + 1
                seg = re.split(r"\|\||&&|[;&|]", "".join(out)[line_start:])[-1]
                level = None
                sm = _HEREDOC_SHELL.match(seg)
                if sm:
                    level = "zsh" if sm.group(1) == "zsh" else "bash"
                pending.append((delim, m.group(1) == "-", level))
                out.append("<<" + delim)
                i = m.end()
                continue
        if c == "\n" and pending:
            out.append("\n")
            i += 1
            for delim, strip_tabs, level in pending:
                body: list[str] = []
                while i < n:
                    j = cmd.find("\n", i)
                    line = cmd[i:] if j < 0 else cmd[i:j]
                    i = n if j < 0 else j + 1
                    if (line.lstrip("\t") if strip_tabs else line) == delim:
                        break
                    body.append(line)
                if level:
                    bodies.append(("\n".join(body), level, False))
            pending = []
            continue
        out.append(c)
        i += 1
    return Scan("".join(out), bodies)


def texts_of(cmd: str, level: str = "zsh", origin: str = "command", depth: int = 0,
             pipefail: bool = False) -> list[Text]:
    s = scan(cmd)
    found = [Text(s.skeleton, level, origin, cmd, pipefail)]
    if depth < 4:
        for body, lvl, pf in s.shell_bodies:
            found.extend(texts_of(body, lvl, origin, depth + 1, pf))
    return found


def simple_commands(skeleton: str) -> list[list[str]]:
    """Split a skeleton into simple commands (word lists), keywords dropped."""
    cmds = []
    for part in SEPARATORS.split(skeleton):
        words = part.split()
        while words and words[0] in KEYWORDS:
            words = words[1:]
        if words:
            cmds.append(words)
    return cmds


LOOP_HEADS = frozenset({"for", "while", "until", "select"})


def commands_with_loop_depth(skeleton: str) -> list[tuple[list[str], int]]:
    """Simple commands (keywords dropped) with the number of shell loops whose body (or while/until condition) holds
    them. A command after a loop's `done` is back at depth 0 (`<step>; for s in a b; do
    <check>; done` is a step, then a check loop, not a step inside a loop)."""
    found: list[tuple[list[str], int]] = []
    depth = 0
    headers = 0  # loops whose `do` has not been read yet
    for part in SEPARATORS.split(skeleton):
        words = part.split()
        while words:
            head = words[0]
            if head in LOOP_HEADS:
                headers += 1
                if head in ("for", "select"):
                    words = []  # `for x in a b`: the word list is not a command
                    break
                words = words[1:]  # while / until: the condition runs on every turn
                continue
            if head == "do":
                if headers:
                    headers -= 1
                    depth += 1
                words = words[1:]
                continue
            if head == "done":
                depth = max(0, depth - 1)
                words = words[1:]
                continue
            if head in KEYWORDS:
                words = words[1:]
                continue
            break
        if words:
            found.append((words, depth + headers))
    return found


def program(words: list[str]) -> tuple[str, list[str]]:
    """The program a simple command runs (basename) and its arguments, past env assignments and wrappers."""
    w = list(words)
    while w:
        if w[0].startswith("\\"):
            w[0] = w[0].lstrip("\\")  # `\gh`, `\pkill`: the backslash only skips an alias (S310 M4)
        head = w[0]
        if re.fullmatch(r"[A-Za-z_]\w*=\S*", head):
            w = w[1:]
        elif head in WRAPPERS:
            w = w[1:]
            while w and w[0].startswith("-"):
                # options that take the next word as their value (`env -u NAME terraform ...` must not read NAME
                # as the program)
                w = w[2:] if w[0] in WRAPPER_VALUE_OPTS.get(head, ()) else w[1:]
        elif head == "timeout":
            w = w[1:]
            while w and (w[0].startswith("-") or re.fullmatch(r"\d+[smhd]?", w[0])):
                w = w[1:]
        elif head == "xargs":
            w = w[1:]
            while w and w[0].startswith("-"):
                flag = w[0]
                w = w[1:]
                if flag in ("-n", "-I", "-P", "-L", "-d", "-s", "-E") and w:
                    w = w[1:]
        elif os.path.basename(head) in DASHDASH_WRAPPERS:
            # a wrapper that runs the command after `--` (an overlay registers its own, with the options that take a
            # value); without `--`, the words after those options
            rest = w[1:]
            if "--" in rest:
                w = rest[rest.index("--") + 1:]
            else:
                while rest[:1] and rest[0] in DASHDASH_WRAPPERS[os.path.basename(head)]:
                    rest = rest[2:]
                w = rest
        elif os.path.basename(head) in SHELLS and len(w) > 1:
            # `bash script.sh args`: the script is the program. `bash -c '...'` bodies are read by texts_of().
            rest = w[1:]
            while rest and rest[0].startswith("-") and not re.fullmatch(r"-[A-Za-z]*c[A-Za-z]*", rest[0]):
                rest = rest[2:] if rest[0] in ("-o", "+o") else rest[1:]
            if not rest or rest[0].startswith("-"):
                break
            w = rest
        else:
            break
    if not w:
        return "", []
    return os.path.basename(w[0]), w[1:]



# --- rules -------------------------------------------------------------------------------------------------------


def _rule_pkill(t: Text) -> str | None:
    sk = t.skeleton
    for words in simple_commands(sk):
        prog, args = program(words)
        if prog == "pkill" and any(re.fullmatch(r"-[A-Za-z]*f[A-Za-z]*", a) for a in args):
            return "`pkill -f <pattern>`"
    if re.search(r"\b(?:until|while)\s+(?:!\s*)?pgrep\b[^\n;&|]*\s-[A-Za-z]*f", sk):
        return "an until/while loop on `pgrep -f`"
    if re.search(r"\bpgrep\b[^\n;&|]*\s-[A-Za-z]*f[^\n;&]*\|\s*(?:xargs\b|[^\n;&|]*\bkill\b)", sk):
        return "`pgrep -f` piped into kill/xargs"
    if re.search(r"\bpgrep\b[^\n;&|]*\s-[A-Za-z]*f[^\n;&]*\|\s*while\b[^\n]*\bkill\b", sk):
        return "`pgrep -f` piped into a kill loop"
    if re.search(r"\bkill\b[^\n;&|]*\$\(\s*pgrep\b[^)\n]*\s-[A-Za-z]*f", sk):
        return "`kill $(pgrep -f ...)`"
    if re.search(r"\bps\b[^\n;&]*\|\s*grep\b[^\n;&]*\|\s*(?:xargs\s+)?(?:-\S+\s+)*kill\b", sk):
        return "`ps | grep | kill`"
    return None


# zsh's own arrays: `for x in $argv` iterates them element by element.
ZSH_SPECIAL_ARRAYS = frozenset({"argv", "path", "fpath", "cdpath", "manpath", "pipestatus", "match", "mbegin", "mend",
                                "reply", "funcstack", "historywords", "signals", "commands"})


def _zsh_safe_vars(sk: str) -> set[str]:
    """Variables whose unquoted expansion is fine in zsh: arrays, and scalars only ever set to one bare word."""
    arrays = set(re.findall(r"(?:^|[\s;&|(])([A-Za-z_]\w*)=\(", sk)) | set(
        re.findall(r"\b(?:typeset|declare|local)\s+-a\s+([A-Za-z_]\w*)", sk)) | set(
        re.findall(r"\bread\s+(?:-\w+\s+)*-A\s+([A-Za-z_]\w*)", sk))
    values: dict[str, list[str]] = {}
    for m in re.finditer(r"(?:^|[\s;&|(])([A-Za-z_]\w*)=(\S*)", sk):
        values.setdefault(m.group(1), []).append(m.group(2))
    one_word = {v for v, vals in values.items()
                if vals and all(x and x[0] not in "$\"'`(" and "$" not in x for x in vals)}
    return arrays | one_word | ZSH_SPECIAL_ARRAYS


def _rule_zsh(t: Text) -> str | None:
    if t.level != "zsh":
        return None
    sk = t.skeleton
    safe = _zsh_safe_vars(sk)
    for m in re.finditer(r"(?:^|[\s;&|(])for\s+\w+\s+in\s+\$\{?([A-Za-z_]\w*)\}?(?=[\s;)]|$)", sk):
        if m.group(1) not in safe:
            return f"`for x in ${m.group(1)}` (zsh does not split ${m.group(1)}: the loop runs once)"
    for m in re.finditer(r"(?:^|[\s;&|(])set\s+--\s+\$\{?([A-Za-z_]\w*)\}?(?=[\s;)]|$)", sk):
        if m.group(1) not in safe:
            return f"`set -- ${m.group(1)}` (zsh does not split ${m.group(1)}: $1 gets the whole string)"
    lists = _listing_vars(t.raw or sk) - safe
    if lists:
        # `${L}` reads as `$L` (simple_commands splits at braces)
        for words in simple_commands(re.sub(r"\$\{([A-Za-z_]\w*)\}", r"$\1", sk)):
            prog, args = program(words)
            if not _writes_file_args(prog, args):
                continue
            for w in args:
                m = re.fullmatch(r"\$([A-Za-z_]\w*)", w)
                if m and m.group(1) in lists:
                    return (f"`{prog} ... ${m.group(1)}` with {m.group(1)} set from a file search (zsh does not split "
                            f"${m.group(1)}: {prog} gets one name holding every path)")
    return None


_IN_PLACE_FLAG = re.compile(r"-[A-Za-z]*i\S*|--in-place\S*")


def _writes_file_args(prog: str, args: list[str]) -> bool:
    """An in-place editor, rm, or a git command that changes the files it names."""
    if prog in ("sed", "gsed", "perl"):
        return any(_IN_PLACE_FLAG.fullmatch(a) for a in args)
    if prog == "git":
        a = list(args)
        while a and a[0].startswith("-"):
            a = a[2:] if a[0] in ("-C", "-c") else a[1:]
        return a[:1] in (["add"], ["rm"], ["checkout"], ["restore"])
    return prog == "rm"


# `V=$(<search> [| filter ...])` (or V="$(...)"): the value is a list of paths, one per line.
_LIST_ASSIGN = re.compile(r"(?:^|[\s;&|(])([A-Za-z_]\w*)=[\"]?\$\(([^()]*)\)")
_LISTERS = re.compile(
    r"^\s*(?:(?:find|fd|fdfind)\b|(?:e?grep|rg)\b[^|]*\s-[A-Za-z]*[lL]\b|rg\b[^|]*\s--files\b"
    r"|git(?:\s+-C\s+\S+)?\s+(?:ls-files\b|grep\b[^|]*\s-[A-Za-z]*[lL]\b|diff\b[^|]*\s--name-only\b))")
_LIST_FILTERS = re.compile(r"^\s*(?:sort|uniq|e?grep|sed|awk|cut|tr|rg)\b|^\s*(?:head|tail)\b(?![^|]*\s-n?\s*1\b)")


def _listing_vars(text: str) -> set[str]:
    """Variables a command substitution of a file listing sets (the last stage still a list: no `| head -1`, `| wc`)."""
    out = set()
    for m in _LIST_ASSIGN.finditer(text):
        stages = m.group(2).split("|")
        one = re.search(r"\s-quit\b", stages[0])  # find ... -quit: at most one path
        if not one and _LISTERS.match(stages[0]) and all(_LIST_FILTERS.match(x) for x in stages[1:]):
            out.add(m.group(1))
    return out


def _rule_env(t: Text) -> str | None:
    if re.search(r"(?:^|[\s;&|(])export\s+(?:\$\(|`)", t.skeleton):
        return "`export $(...)`"
    return None


# ENV-3: what prints every variable with its value, and the later pipeline stages that drop the values.
_FD_DUP = re.compile(r"(?<!\d)\d{0,2}>&(?:\d{1,2}|-)")
_OTHER_FD = re.compile(r"(?<!\S)[2-9]>>?[|&]?\s*[^\s;&|()]+")  # stderr and up: the values go to stdout all the same
_REDIRECT = re.compile(r"(?:(?<!\d)\d{1,2}|&)?>>?\|?\s*(\S+)")
_PROC_ENVIRON = re.compile(r"/proc/[^\s/]+/(?:task/[^\s/]+/)?environ\b")
_CONTAINER_RUNNERS = frozenset({"docker", "podman", "kubectl", "docker-compose"})
_SED_MASK = re.compile(r"""\|\s*sed\s+(?:-[Ere]+\s+)*(['"])s([/|,])=\.\*\$?\2[^/|,]*\2g?\1"""
                       r"""|\|\s*awk\s+-F\s?['"]?=['"]?\s+'\{\s*print \$1;?\s*\}'""")
_LINE_SELECTORS = frozenset({"grep", "egrep", "fgrep", "rg"})


def _env_alone(args: list[str]) -> bool:
    """`env` with options and assignments only prints the environment (`env -i` starts from an empty one)."""
    a = list(args)
    while a:
        if a[0] in ("-i", "-", "--ignore-environment", "--help", "--version") or a[0].startswith(("-S", "--split-string")):
            return False
        if a[0] in WRAPPER_VALUE_OPTS["env"]:
            a = a[2:]
        elif a[0].startswith("-") or re.fullmatch(r"[A-Za-z_]\w*=\S*", a[0]):
            a = a[1:]
        else:
            return False
    return True


def _prints_environment(words: list[str]) -> str | None:
    w = list(words)
    while w:
        head = os.path.basename(w[0].lstrip("\\"))
        if re.fullmatch(r"[A-Za-z_]\w*=\S*", w[0]):
            w = w[1:]
        elif head == "command" and len(w) > 1 and w[1] in ("-v", "-V"):
            return None
        elif head == "env":
            if _env_alone(w[1:]):
                return "env"
            break
        elif head in WRAPPERS or head == "timeout":
            w = w[1:]
            while w and (w[0].startswith("-") or (head == "timeout" and re.fullmatch(r"[\d.]+[smhd]?", w[0]))):
                w = w[2:] if w[0] in WRAPPER_VALUE_OPTS.get(head, ()) else w[1:]
        else:
            break
    prog, args = program(w)
    options_only = all(a.startswith("-") for a in args)
    if prog == "printenv" and options_only and not {"--help", "--version"} & set(args):
        return "printenv"
    if prog == "export" and options_only and not any("f" in a for a in args):
        return "export"
    if prog in ("declare", "typeset") and options_only and not any(re.search(r"[fF]", a) for a in args):
        return prog
    if prog == "set" and not args:
        return "set"
    if prog in _CONTAINER_RUNNERS and {"exec", "run"} & set(args[:-1]) and args[-1] in ("env", "printenv") \
            and args[-2] not in ("which", "-n", "--name", "-c", "--container"):
        return f"{prog} ... {args[-1]}"
    if prog not in {"ls", "stat", "test", "[", "echo", "git"} and not _drops_values(words) \
            and any(_PROC_ENVIRON.search(a) for a in w):
        return "a read of /proc/<pid>/environ"
    return None


def _drops_values(words: list[str]) -> bool:
    prog, args = program(words)
    if prog == "wc":
        return True
    if prog == "cut":
        return bool(re.search(r"(?:^|\s)-d\s?(?:=|\"=\"|'=')(?:\s|$)", " ".join(args))
                    and re.search(r"(?:^|\s)(?:-f\s?|--fields=)1(?:\s|$)", " ".join(args)))
    if prog in _LINE_SELECTORS:  # a pattern does not help: the S323 token came out of `env | grep <pattern>`
        return any(re.fullmatch(r"-[A-Za-z]*[cq][A-Za-z]*|--count|--quiet|--silent", a) for a in args)
    return False


# A command prefix kept in a variable (`E="env -u X A=1"`), then used with no command after it (`${=E}`, `$=E 2>/dev/null`):
# the incident of S326. The value is read from the raw text, because the skeleton blanks a quoted value.
_ASSIGNED = re.compile(r"""(?:^|[\s;&|({])([A-Za-z_]\w*)=(?:"([^"]*)"|'([^']*)'|([^\s;&|()"']+))""")
_EXPANDED = re.compile(r"\$(?:[=~^]*([A-Za-z_]\w*)|\{[=~^]*([A-Za-z_]\w*)\})")


def _env_prefixes(raw: str) -> dict[str, list[str]]:
    """The variables of this text whose value alone would print the environment, with the value's words."""
    held = ((m[1], (m[2] or m[3] or m[4] or "").split()) for m in _ASSIGNED.finditer(raw))
    return {name: words for name, words in held if words and _prints_environment(words)}  # a later value does not clear it


def _expand_prefix(words: list[str], held: dict[str, list[str]]) -> list[str]:
    """`$E args` with E in ``held``: the words the shell runs. Any other command is returned as it is."""
    before = r"[A-Za-z_]\w*=\S*|eval|command|exec|time"
    k = next((i for i, w in enumerate(words) if not re.fullmatch(before, w)), None)
    m = _EXPANDED.fullmatch(words[k]) if held and k is not None else None
    value = held.get(m[1] or m[2]) if m else None
    return words if value is None else value + words[k + 1:]


def _rule_env_dump(t: Text) -> str | None:
    held = _env_prefixes(t.raw)
    sk = _OTHER_FD.sub(" ", _FD_DUP.sub(" ", t.skeleton).replace("|&", "|"))
    parts = _CMD_SPLIT.split(re.sub(r"&(>>?)", r"\1", sk))
    for i in range(0, len(parts), 2):
        if i and "(" in parts[i - 1] and re.search(r"(?:^|\s)[A-Za-z_]\w*\+?=$", parts[i - 2]):
            continue  # `E=(env -u X A=1)`: an array that holds a command prefix, nothing runs
        words = parts[i].split()
        while words and (words[0] in KEYWORDS or words[0] in ("{", "}")):
            words = words[1:]
        targets = _REDIRECT.findall(" ".join(words))
        bare = _expand_prefix(_REDIRECT.sub(" ", " ".join(words)).split(), held)
        hit = _prints_environment(bare)
        if not hit or (parts[i + 1:i + 2] == ["("] and words[-1].endswith("$")):
            continue  # the second: `env A=$(x) make b`, the command comes after the substitution
        if targets and targets[-1] == "/dev/null":
            continue
        safe = False
        j = i
        while not targets and j + 2 < len(parts) and parts[j + 1] == "|":
            j += 2
            stage = parts[j].split()
            if _drops_values(stage) or (program(stage)[0] in ("sed", "awk") and _SED_MASK.search(t.raw)):
                safe = True
                break
            if program(stage)[0] == "tee" or _REDIRECT.search(parts[j]):
                break
        if not safe:
            return f"`{hit}` prints every environment variable with its value" if hit[0] != "a" else hit
    return None


# GITVAR-1: a word that is nothing but unquoted parameter expansions vanishes when they are empty, so `git rebase
# --onto main $BASE` becomes `git rebase --onto main` (it replays onto main from the upstream and the branch's own
# commits can drop) and `git reset --hard $SHA` becomes `git reset --hard` (the working tree is thrown away).
# `${VAR:?}` (or `${VAR?msg}`) stops the shell instead; a quoted "$VAR" stays an (empty) argument git refuses.
_BARE_EXPANSION = re.compile(r"(?:\$(?:[A-Za-z_]\w*|\{[^{}]*\}|[0-9@*]))+")
_STOPS_WHEN_EMPTY = re.compile(r"\$\{#?[A-Za-z_]\w*:?\?[^{}]*\}")
# Operators, plus subshells and groups (`(cd x && git rebase ... $P1)`, `{ git reset --soft $B; }`): once the command
# substitutions are replaced, a `(` / `)` left opens or closes a subshell, and a `{` / `}` word is a group (review
# S311: splitting on the operators only left `(git` / `{` as the program and the rule never fired).
_CMD_SPLIT = re.compile(r"(\|\||&&|[;&|\n()]|(?<!\S)[{}](?=\s|$|;))")
GITVAR_SUBCOMMANDS = frozenset({"rebase", "reset"})
# A substitution that exits non-zero whenever it would print nothing: `git merge-base A B` with no option
# (--is-ancestor and --fork-point print nothing on success) and `git rev-parse --verify <ref>` without -q. Any other
# substitution can exit 0 and print nothing (the S310 incident: `$(git log --format=%H -1 --grep=x)`), so
# `V=$(<that>) && git reset --soft $V` is refused (review S311: trusting every exit code was fail-open).
_NONEMPTY_SUBST = re.compile(r"\$\(\s*git(?:\s+-C\s+[^\s()$`;&|]+)?\s+(?:merge-base(?:\s+[^\s()$`;&|-][^\s()$`;&|]*){2}"
                             r"|rev-parse\s+--verify\s+[^\s()$`;&|-][^\s()$`;&|]*)\s*\)")


def _guarded_by_and(cmds: list[tuple[list[str], str]], k: int, word: str) -> bool:
    """`V=$(git merge-base A B) && ... && git reset --soft $V`: the substitution fails whenever it would be empty, and
    only `&&` (or a subshell opened after one) joins it to git, so an empty V never reaches git."""
    names = re.findall(r"\$\{?([A-Za-z_]\w*)", word)
    if len(names) != 1:
        return False
    for j in range(k - 1, -1, -1):
        words, _ = cmds[j]
        if words and words[0].startswith(f"{names[0]}="):  # the nearest assignment of that name decides
            safe = words[0] == f"{names[0]}=NONEMPTY" or words[:2] == [f"{names[0]}=", "NONEMPTY"]
            return safe and all(op in ("&&", "(") for _, op in cmds[j + 1:k + 1])
    return False


def _rule_git_empty_var(t: Text) -> str | None:
    sk = _NONEMPTY_SUBST.sub("NONEMPTY", t.skeleton)
    sk = _SUBST.sub(" SUBST ", sk)  # `$(git merge-base HEAD $B)` is one value, not a bare variable
    parts = _CMD_SPLIT.split(sk)
    cmds: list[tuple[list[str], str]] = []  # (words, the operator before them)
    for i in range(0, len(parts), 2):
        words = parts[i].split()
        while words and (words[0] in KEYWORDS or words[0] in ("{", "}")):
            words = words[1:]
        cmds.append((words, parts[i - 1] if i else ""))
    for k, (words, _) in enumerate(cmds):
        prog, args = program(words)
        if prog != "git":
            continue
        a = list(args)
        while a and a[0].startswith("-"):  # git -C <dir> / -c k=v / --git-dir=... before the subcommand
            a = a[2:] if a[0] in ("-C", "-c") else a[1:]
        if not a or a[0] not in GITVAR_SUBCOMMANDS:
            continue
        for w in a[1:]:
            if _BARE_EXPANSION.fullmatch(w) and _STOPS_WHEN_EMPTY.sub("", w) and not _guarded_by_and(cmds, k, w):
                return (f"`git {a[0]} ... {w}`: the unquoted {w} vanishes when it is empty and git {a[0]} then "
                        f"runs on a default target")
    return None


UNKNOWN_DIR = Path("/unknown-dir")


def _unknown(p: Path) -> bool:
    return p == UNKNOWN_DIR or UNKNOWN_DIR in p.parents


def _cd(here: Path, args: list[str]) -> Path:
    """The directory after `cd` / `pushd <args>`. `~` is expanded; a variable, a quoted target (blanked by scan()),
    `-` or `+N` is UNKNOWN_DIR (`cd "$REPO" && git worktree add .tmp-session/wt/x` must not keep
    the old directory). `cd` alone is the home directory."""
    args = [a for a in args if a not in ("-L", "-P", "-e", "-q")]
    if not args:
        return Path.home()
    target = args[0]
    if target.startswith("~"):
        if target != "~" and not target.startswith("~/"):
            return UNKNOWN_DIR  # ~user
        target = os.path.expanduser(target)
    if target.startswith(("$", "-", '"', "'", "`", "+")) or "$" in target:
        return UNKNOWN_DIR
    if not target.startswith("/") and _unknown(here):
        return UNKNOWN_DIR
    return Path(os.path.normpath(target if target.startswith("/") else str(here / target)))


DIR_CHANGERS = frozenset({"cd", "pushd", "popd"})


def _move(here: Path, prog: str, args: list[str]) -> Path:
    """cd and pushd move like cd; popd goes back to a directory this reader does not keep: unknown."""
    return UNKNOWN_DIR if prog == "popd" else _cd(here, args)


WT_VALUE_OPTS = frozenset({"-b", "-B", "--orphan", "--reason"})


def worktree_check(t: Text, here: Path, bases: tuple[str, ...] | None = None) -> str | None:
    """WT-1: a `git worktree add` whose path, resolved from -C <repo> or the current directory (cd tracked), is not
    under one of `bases` (default: <ROOT>/.tmp-session/wt/)."""
    bases = bases or wt_bases()
    for words in simple_commands(t.skeleton):
        prog, args = program(words)
        if prog in DIR_CHANGERS:
            here = _move(here, prog, args)
            continue
        if prog != "git":
            continue
        a, base = list(args), here
        while a and a[0].startswith("-"):  # git -C <dir> / -c k=v before the subcommand
            if a[0] == "-C" and len(a) > 1:
                base = _cd(base, a[1:2])
            a = a[2:] if a[0] in ("-C", "-c") else a[1:]
        if a[:2] != ["worktree", "add"]:
            continue
        rest = a[2:]
        path = None
        while rest:
            if rest[0] in WT_VALUE_OPTS:
                rest = rest[2:]
            elif rest[0].startswith("-"):
                rest = rest[1:]
            else:
                path = rest[0]
                break
        if path and (path == "~" or path.startswith("~/")):
            path = os.path.expanduser(path)  # S310 M10: `git worktree add ~/wt-x` landed outside .tmp-session/wt/
        if not path or path.startswith(("$", "~", '"', "'", "`")) or "$" in path:
            continue  # a variable, ~user or a quoted path with spaces is not readable here
        if not path.startswith("/") and _unknown(base):
            return (f"`git worktree add {path}` (a relative path from a directory this guard cannot read: a variable, "
                    f"a quoted path or popd)")
        full = os.path.normpath(path if path.startswith("/") else str(base / path)) + "/"
        if not any(full.startswith(b) and "/" not in full[len(b):].rstrip("/") for b in bases):
            return f"`git worktree add {path}` (resolves to {full.rstrip('/')}, outside {bases[-1]})"
    return None



_BG_NULL = re.compile(
    r"(?:(?<![0-9&])1?>\s*/dev/null\s*2>\s*(?:&1|/dev/null)|&>\s*/dev/null|>&\s*/dev/null)\s*&(?![&>])")
_SEGMENT = re.compile(r"&&|\|\||;|\n|(?<![>&])&(?![>&])")


_BARE_WAIT_END = re.compile(r"(?:^|[;&|\n]|\bdone|\bthen|\bdo)\s*wait\s*;?\s*$")


def _rule_background(t: Text) -> str | None:
    sk = t.skeleton
    # fire-and-wait (`for u in a b; do curl -s $u >/dev/null 2>&1 & done; wait`): the same command collects every job
    # before it returns, so nothing runs on unseen
    if _BARE_WAIT_END.search(sk.rstrip()):
        return None
    for m in _BG_NULL.finditer(sk):
        start = max((x.end() for x in _SEGMENT.finditer(sk, 0, m.start())), default=0)
        if ")" in sk[start:m.start()] or "}" in sk[start:m.start()]:
            continue  # a subshell / group `( ... > log 2>&1 ) >/dev/null &` keeps its output inside
        return "a background job with its output sent to /dev/null"
    for seg in _SEGMENT.split(sk):
        words = seg.split()
        while words and (words[0] in KEYWORDS or re.fullmatch(r"[A-Za-z_]\w*=\S*", words[0])):
            words = words[1:]
        if words and words[0] in ("nohup", "setsid") and re.search(r"(?<![0-9&])1?>\s*/dev/null", seg):
            return f"`{words[0]} ... >/dev/null` (a detached job whose output is thrown away)"
    return None


def _branch(path: Path) -> str | None:
    import subprocess
    try:
        r = subprocess.run(["git", "-C", str(path), "symbolic-ref", "--short", "-q", "HEAD"], capture_output=True,
                           text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout.strip() if r.returncode == 0 else None


# terraform options whose value may be the next word (`-var image_tag=$TAG`): it is neither the subcommand nor a plan
# file (S310 review C5: an apply with `-var image_tag=$TAG` from the main Infra checkout was refused as an unreadable
# plan file). Boolean options (-auto-approve, -lock=false) never take the next word.
TF_VALUE_OPTS = frozenset({"var", "var-file", "target", "replace", "state", "state-out", "backup", "lock-timeout",
                           "parallelism"})


def _tf_positionals(args: list[str]) -> list[str]:
    """The subcommand and the positional words after it (the last one, if any, is a plan file)."""
    out: list[str] = []
    skip = False
    for a in args:
        if skip:
            skip = False
        elif a.startswith("-"):
            skip = "=" not in a and a.lstrip("-") in TF_VALUE_OPTS
        else:
            out.append(a)
    return out


def tf_check(t: Text, here: Path) -> tuple[str | None, Path]:
    """TF-1: terraform (or OpenTofu) apply/destroy from a lane worktree or a checkout off main (cd, `env -C` and
    `-chdir` tracked). When the directory or its branch cannot be read (a variable, a quoted path with spaces, popd,
    a detached HEAD, not a git checkout) the apply is refused too: S310 M8, every unreadable form passed. A plan file
    under a lane worktree is refused as well. Returns (hit, the directory after this text)."""
    for words in simple_commands(t.skeleton):
        prog, args = program(words)
        if prog in DIR_CHANGERS:
            here = _move(here, prog, args)
            continue
        if prog not in ("terraform", "tofu"):
            continue
        chdir = next((a.split("=", 1)[1] for a in args if a.startswith("-chdir=")), None)
        rest = _tf_positionals(args)
        sub = rest[0] if rest else ""
        if sub not in ("apply", "destroy"):
            continue
        what = f"`{prog} {sub}`"
        d = _env_chdir(words, here)
        if chdir is not None:
            d = _cd(d, [chdir]) if chdir else UNKNOWN_DIR
        if _unknown(d):
            return f"{what} from a directory this guard cannot read (a variable, a quoted path or popd)", here
        where = os.path.normpath(str(d))
        if _in_lane(where):
            return f"{what} from a lane worktree ({where})", here
        for plan in rest[-1:] if len(rest) > 1 else []:
            if _unreadable(plan) or _in_lane(plan if plan.startswith("/") else os.path.join(where, plan)):
                return f"{what} of a plan file this guard cannot place in a main checkout ({plan})", here
        if not Path(where).is_dir():
            return f"{what} from {where}, which is not a directory this guard can read", here
        br = _branch(Path(where))
        if not br:
            return f"{what} from {where}: its branch cannot be read (detached HEAD or not a git checkout)", here
        if br not in ("main", "master"):
            return f"{what} from a checkout on branch {br}, not main", here
    return None, here


# --- RAM ---------------------------------------------------------------------------------------------------------


# --- pytest in a lane worktree (RAM-1, deterministic) ------------------------------------------------------------

LANE_MAX_WORKERS = 2  # the lane brief: `-n` 2 at most
# pytest / xdist / common plugin options that take the next word as their value (so `-k name` is not a test path)
PYTEST_VALUE_OPTS = frozenset({
    "-k", "-m", "-p", "-c", "-o", "-W", "-r", "-n", "--numprocesses", "--maxprocesses", "--dist", "--rootdir",
    "--confcutdir", "--basetemp", "--deselect", "--ignore", "--ignore-glob", "--junitxml", "--junit-xml",
    "--maxfail", "--durations", "--durations-min", "--tb", "--log-level", "--log-file", "--log-cli-level",
    "--log-format", "--cov", "--cov-report", "--cov-config", "--cov-fail-under", "--import-mode", "--override-ini",
    "--capture", "--color", "--code-highlight", "--pythonwarnings", "--cache-dir", "--timeout", "--reruns", "--seed",
    "--randomly-seed", "--count", "--tx", "--rsyncdir", "--inifile", "--config-file", "--deselect-file",
})
WHOLE_TEST_DIR = re.compile(r"(?:\./)?(?:(?:backend|src|app|api|web|portal)/)?tests?(?:/(?:unit|integration|e2e))?/?|\.?/?")
RUNNERS = frozenset({"uv", "poetry", "pipenv", "pdm", "hatch", "rye"})


def _pytest_args(words: list[str]) -> list[str] | None:
    """The arguments of a pytest run (`pytest`, `py.test`, `python -m pytest`, `.venv/bin/pytest`, `uv run pytest`,
    `coverage run -m pytest`), or None when the command is not one."""
    prog, a = program(words)
    while prog in RUNNERS and a[:1] == ["run"]:
        rest = a[1:]
        while rest and rest[0].startswith("-"):
            rest = rest[2:] if rest[0] in ("--directory", "--project", "--with", "--python", "-p", "--env-file",
                                             "--group", "--extra") else rest[1:]
        if not rest:
            return None
        prog, a = os.path.basename(rest[0]), rest[1:]
    if prog == "coverage" and a[:1] == ["run"]:
        rest = a[1:]
        while rest and rest[0].startswith("-") and rest[0] != "-m":
            rest = rest[1:]
        return rest[2:] if rest[:2] == ["-m", "pytest"] else None
    if prog == "pytest" or prog.startswith("py.test"):
        return a
    if re.fullmatch(r"python[0-9.]*", prog):
        rest = list(a)
        while rest and rest[0].startswith("-") and rest[0] != "-m":
            rest = rest[2:] if rest[0] in ("-X", "-W") else rest[1:]
        if rest[:2] == ["-m", "pytest"]:
            return rest[2:]
    return None


def _pytest_targets(args: list[str]) -> list[str]:
    """Test paths given to pytest: words that are not an option or an option's value. A quoted word (blanked by
    scan() to '' / \"\"), a variable or a command substitution stays in the list as written: it is unreadable here."""
    out, skip = [], False
    for x in args:
        if skip:
            skip = False
            continue
        if x.startswith("-"):
            skip = x in PYTEST_VALUE_OPTS
            continue
        out.append(x)
    return out


def _unreadable(word: str) -> bool:
    """A word whose value is only known at run time: a blanked quote, a variable, a command substitution."""
    return word in ("''", '""') or "$" in word or "`" in word


def _is_test_file(target: str) -> bool:
    return target.endswith(".py") or "::" in target


def _xdist_workers(args: list[str]) -> str | None:
    """The xdist worker count asked for (`-n 4`, `-n4`, `-n=4`, `--numprocesses 4`, `--numprocesses=auto`), or None."""
    for i, x in enumerate(args):
        if x in ("-n", "--numprocesses"):
            return args[i + 1] if i + 1 < len(args) else ""
        if x.startswith("--numprocesses="):
            return x.split("=", 1)[1]
        if re.fullmatch(r"-n=?\w+", x):
            return x[2:].lstrip("=")
    return None


def _in_lane(path: str) -> bool:
    return "/.tmp-session/wt/" in os.path.normpath(path) + "/"


_SUBST = re.compile(r"\$\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)|`[^`]*`")
_WT_ROOT = re.compile(r"^.*?/\.tmp-session/wt/[^/]+/?")


def _in_worktree(target: str) -> str:
    """A test path relative to its worktree root: an absolute path under .tmp-session/wt/<lane>/ loses that prefix
    (the worktree root itself is ''), a relative one stays as given."""
    if target.startswith("/"):
        norm = os.path.normpath(target)
        m = _WT_ROOT.match(norm + "/")
        return (norm + "/")[m.end():].rstrip("/") if m else norm
    return target


def _env_chdir(words: list[str], here: Path) -> Path:
    """The directory an `env -C <dir>` / `env --chdir=<dir>` in front of the command moves to."""
    for i, w in enumerate(words):
        if os.path.basename(w) != "env":
            continue
        j = i + 1
        while j < len(words) and (words[j].startswith("-") or re.fullmatch(r"[A-Za-z_]\w*=\S*", words[j])):
            if words[j] in ("-C", "--chdir") and j + 1 < len(words):
                here = _cd(here, [words[j + 1]])
                j += 2
                continue
            if words[j].startswith("--chdir="):
                here = _cd(here, [words[j].split("=", 1)[1]])
            j += 2 if words[j] in ("-u", "--unset", "-S", "--split-string") else 1
        break
    return here


# Whole-suite runners refused in a lane whatever the memory (a Python suite, like `pytest tests/unit`); `npm test`
# (often a light node runner in a frontend lane) is only a heavy command, refused while memory is low.
LANE_SUITES = frozenset({"make test", "tox"})
INFO_ONLY = frozenset({"--version", "-V", "-h", "--help", "--fixtures", "--markers"})
_ADDOPTS = re.compile(r"(?:^|[\s;&|(])(?:export\s+)?PYTEST_ADDOPTS=(?:'([^']*)'|\"([^\"]*)\"|(\S*))")


def _pytest_addopts(raw: str) -> list[str]:
    """The options a PYTEST_ADDOPTS assignment in the command adds to every pytest run (its quoted value is blanked in
    the skeleton, so it is read from the raw text)."""
    out: list[str] = []
    for m in _ADDOPTS.finditer(raw):
        out += next(g for g in m.groups() if g is not None).split()
    return out


def _suite_runner(words: list[str]) -> str | None:
    """A command that runs a project's whole test suite: `make test`, `tox`, `npm test` / `npm run test` (and pnpm,
    yarn) without a test path after `--`."""
    prog, a = program(words)
    if prog == "make" and "test" in [x for x in a if not x.startswith("-")][:1]:
        return "make test"
    if prog == "tox" and not {"--version", "-h", "--help", "-l", "--listenvs", "list", "-a"} & set(a):
        return "tox"
    if prog in ("npm", "pnpm", "yarn"):
        rest = a[1:] if a[:1] == ["run"] else a
        if rest[:1] == ["test"] and "--" not in rest:
            return f"{prog} test"
    return None


def _collect_only(opt: str) -> bool:
    """`--co` or an unambiguous prefix of --collect-only (5+ characters). S310 review C2: a bare `--co` prefix test let
    `--color=yes`, `--cov=app` and `--continue-on-collection-errors` through as if nothing ran."""
    return opt == "--co" or (len(opt) >= 5 and "--collect-only".startswith(opt))


def lane_pytest_check(t: Text, here: Path) -> str | None:
    """RAM-1 (deterministic): a pytest run in a lane worktree with more than LANE_MAX_WORKERS xdist workers, or
    over a whole test directory, whatever the free memory. The directory is tracked through cd / pushd / env -C."""
    # a command substitution becomes one unreadable word, so `pytest -q $(git diff --name-only ...)` keeps its paths
    sk = _SUBST.sub(" $SUBST ", t.skeleton)
    addopts = _pytest_addopts(t.raw)
    for words in simple_commands(sk):
        prog, args = program(words)
        if prog in DIR_CHANGERS:
            here = _move(here, prog, args)
            continue
        suite = _suite_runner(words)
        if suite in LANE_SUITES and _in_lane(str(_env_chdir(words, here))):
            return (f"`{suite}` in a lane worktree ({_env_chdir(words, here)}) runs the whole test suite: a lane runs "
                    f"the touched test files only")
        pa = _pytest_args(words)
        if pa is None:
            continue
        if INFO_ONLY & set(pa) or any(_collect_only(x) for x in pa):
            continue  # `pytest --version`, `--help`, `--collect-only`: nothing runs
        pa = pa + addopts  # PYTEST_ADDOPTS='-n 8' (S310 M9) counts like options on the command line
        d = _env_chdir(words, here)
        targets = _pytest_targets(pa)
        rootdir = next((pa[i + 1] for i, x in enumerate(pa[:-1]) if x == "--rootdir"), None) or next(
            (x.split("=", 1)[1] for x in pa if x.startswith("--rootdir=")), None)
        places = [str(d)] + [x for x in targets + [rootdir or ""] if x.startswith("/")]
        if not any(_in_lane(p) for p in places):
            continue
        where = next(p for p in places if _in_lane(p))
        workers = _xdist_workers(pa)
        if workers is not None and not _unreadable(workers) and not (
                workers.isdigit() and int(workers) <= LANE_MAX_WORKERS):
            return (f"`pytest -n {workers or '?'}` in a lane worktree ({where}): a lane runs at most "
                    f"{LANE_MAX_WORKERS} xdist workers, whatever the free memory")
        files = [x for x in targets if _is_test_file(x)]
        whole = [x for x in targets if not _is_test_file(x) and WHOLE_TEST_DIR.fullmatch(_in_worktree(x))]
        # a whole directory stays refused next to a test file (S310 M9: `pytest tests/unit/test_a.py tests/unit`)
        if whole or (not files and not any(_unreadable(x) for x in targets) and not targets):
            what = f"`pytest {whole[0]}`" if whole else "`pytest` without a test path"
            return (f"{what} in a lane worktree ({where}) collects a whole test directory: a lane runs the touched "
                    f"test files only (a whole suite can need several GB)")
    return None


def heavy_command(words: list[str]) -> str | None:
    """Name of the heavy work a simple command starts, or None."""
    prog, args = program(words)
    a = args
    if prog in ("npx", "pnpm", "yarn", "bunx") and a:
        if a[0] in ("dlx", "exec") and len(a) > 1:
            a = a[1:]
        prog, a = os.path.basename(a[0]), a[1:]
    if prog == "next" and a[:1] == ["build"]:
        return "next build"
    if prog in ("npm", "pnpm", "yarn") and (a[:1] == ["ci"] or a[:2] == ["run", "build"] or a[:1] == ["build"]):
        return f"{prog} {' '.join(a[:2] if a[:1] == ['run'] else a[:1])}"
    if prog == "playwright" and a[:1] == ["test"]:
        return "playwright test"
    if prog in ("vitest", "jest"):
        return prog
    if prog == "tsc":
        return "tsc"
    if prog == "docker" and ("build" in a[:2] or a[:2] == ["compose", "build"]):
        return "docker build"
    suite = _suite_runner(words)
    if suite:
        return suite
    pytest_args = _pytest_args(words)
    if pytest_args is not None:
        if _xdist_workers(pytest_args) is not None:
            return "pytest -n (xdist)"
        if not any(_is_test_file(x) for x in _pytest_targets(pytest_args)):
            return "pytest over a whole directory"
        return None
    if prog == "node" and any(re.search(r"(?:^|/)uat/\S*\.cjs$", x) for x in a):
        return "UAT node scenario (Chromium)"
    # A push runs the repo's pre-push hook (often the whole fast test suite in one process). --no-verify, --dry-run and
    # a pure delete skip the hook.
    if prog == "git":
        while a and a[0] in ("-C", "-c") and len(a) > 1:
            a = a[2:]
        if a[:1] == ["push"] and not {"--no-verify", "-n", "--dry-run", "--delete", "-d"} & set(a[1:]) \
                and not any(x.startswith(":") for x in a[1:]):
            return "git push (runs the repo's pre-push hook)"
    if prog == "pre-push.sh" and not {"--self-test", "--plan", "-h", "--help"} & set(a):
        return "scripts/pre-push.sh (the repo's CI-equivalent checks)"
    name = prog if prog in PUSHERS else (os.path.basename(a[0]) if re.fullmatch(r"python[0-9.]*", prog) and a else "")
    if name in PUSHERS and not {"--dry-run", "--check-only", "-h", "--help"} & set(a):
        return f"{name} (each push runs that repo's pre-push hook)"
    return None


HEAVY_PROC = (
    ("next build", re.compile(r"(?:^|[/\x00])next(?:\.js)?\x00build(?:\x00|$)")),
    ("playwright", re.compile(r"playwright(?:/cli\.js)?\x00test")),
    ("pytest", re.compile(r"(?:^|\x00|/)(?:-m\x00)?pytest(?:\x00|$)")),
    ("vitest", re.compile(r"(?:^|[/\x00])vitest")),
    ("jest", re.compile(r"(?:^|[/\x00])jest(?:\.js)?(?:\x00|$)")),
    ("tsc", re.compile(r"(?:^|[/\x00])tsc(?:\x00|$)")),
    ("docker build", re.compile(r"(?:^|[/\x00])docker\x00(?:buildx\x00)?build")),
    ("pre-push hook", re.compile(r"(?:^|[/\x00])pre-push(?:\.sh)?(?:\x00|$)")),
)


def mem_available_mib(proc: Path = Path("/proc")) -> int | None:
    try:
        for line in (proc / "meminfo").read_text().splitlines():
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) // 1024
    except (OSError, ValueError, IndexError):
        return None
    return None


def processes(proc: Path = Path("/proc")) -> list[tuple[int, int, str, str]]:
    """(pid, rss MiB, heavy label or '', short command line) per process; reads /proc directly (never pgrep -f)."""
    out = []
    try:
        entries = [e for e in os.listdir(proc) if e.isdigit()]
    except OSError:
        return out
    me = os.getpid()
    for e in entries:
        pid = int(e)
        if pid == me:
            continue
        try:
            raw = (proc / e / "cmdline").read_bytes().rstrip(b"\x00").decode("utf-8", "replace")
            rss = 0
            for line in (proc / e / "status").read_text().splitlines():
                if line.startswith("VmRSS:"):
                    rss = int(line.split()[1]) // 1024
                    break
        except (OSError, ValueError, IndexError):
            continue
        if not raw:
            continue
        label = next((name for name, rx in HEAVY_PROC if rx.search(raw)), "")
        out.append((pid, rss, label, raw.replace("\x00", " ")[:90]))
    return out


def ram_check(texts: list[Text], override: bool, proc: Path = Path("/proc"), fix: str | None = None,
              log=None) -> tuple[str, str] | None:
    """(detail, fix) when a heavy command meets low memory, else None. An override is logged through `log`."""
    heavy = None
    for t in texts:
        for words in simple_commands(t.skeleton):
            heavy = heavy or heavy_command(words)
    if not heavy:
        return None
    avail = mem_available_mib(proc)
    if avail is None:
        return None
    procs = processes(proc)
    running = [p for p in procs if p[2]]
    if avail >= MEM_FLOOR_MIB and not (avail < MEM_BUSY_MIB and len(running) >= MAX_HEAVY_PROCS):
        return None
    top = sorted(procs, key=lambda p: -p[1])[:5]
    lines = [f"MemAvailable {avail} MiB (floor {MEM_FLOOR_MIB}; {MEM_BUSY_MIB} with {MAX_HEAVY_PROCS}+ heavy running). "
             f"Heavy processes running: {len(running)}."]
    lines += [f"  heavy pid {p[0]} {p[1]} MiB {p[2]}: {p[3]}" for p in running[:6]]
    lines += [f"  top pid {p[0]} {p[1]} MiB: {p[3]}" for p in top]
    detail = f"{heavy} with low memory. " + "\n".join(lines)
    if override:
        (log or _log)("RAM-1 override", lines[0])
        return None
    return detail, fix or FIX["RAM-1"]


# --- driver ------------------------------------------------------------------------------------------------------


def _log(rule: str, what: str) -> None:
    try:
        HITS_LOG.parent.mkdir(parents=True, exist_ok=True)
        with open(HITS_LOG, "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"rule": rule, "what": what[:300]}, ensure_ascii=False) + "\n")
    except OSError:
        pass


@dataclass
class Refusal:
    rule: str
    detail: str
    fix: str
    guard: str = "shell_guard_core"
    footer: str = ""

    def message(self) -> str:
        return f"BLOCKED by {self.guard} {self.rule}: {self.detail}.\n{self.fix}{self.footer}\n{NOTHING_RAN}"


FIX = {
    "PKILL-1": "The pattern also matches the shell running this command (its command line holds the pattern). Stop a "
               "background task with the tool's own stop action, kill a PID you saved (`echo $! > pidfile`; "
               "`kill $(cat pidfile)`), wait with `wait <pid>` or a loop on `kill -0 <pid>`, or match the exact "
               "name with `pkill -x <name>`.",
    "ZSH-1": "zsh does not split an unquoted $VAR. Use `for x in ${=VAR}`, a real array (`A=(a b)`), or wrap the loop "
             "in `bash -c '...'` / a bash script. A file list: `sed -i ... ${=L}`, or `git grep -l -z x | xargs -0 -r "
             "sed -i ...`.",
    "ENV-1": "When the inner command fails or prints nothing, `export` prints the whole environment (tokens "
             "included). Capture the output first, check it is not empty, then pass it to one command: "
             "C=$(<command>); [ -n \"$C\" ] || exit 1; env $(tr '\\n' ' ' <<<\"$C\") <command>  (inside bash -c).",
    "ENV-3": "The output holds tokens and stays in the transcript and the logs. Names only: `env | cut -s -d= -f1`. "
             "Is one variable set: `[ -n \"${NAME:-}\" ] && echo set`. One variable that is not a secret: `printenv NAME`.",
    "RAM-1": "Wait for the heavy step that is running to finish (or stop a stale one) and run it then; a lane runs "
             "targeted tests, not a whole suite. Override, logged: prefix the command with GUARD_RAM_OVERRIDE=1.",
    "WT-1": "Give an absolute lane path: git -C <repo> worktree add <project>/.tmp-session/wt/<session>-<lane> "
            "-b <branch> origin/main.",
    "BG-1": "Keep the output: `cmd > .tmp-session/<name>.log 2>&1 &` (or the tool's own background mode), then read "
            "the log when it ends. Jobs the same command collects with a final bare `wait` pass.",
    "TF-1": "Apply from the main checkout on main, after the PR merged (or from CI).",
    "GITVAR-1": "Make an empty value stop the command: `git rebase --onto main ${BASE:?}` / `git reset --soft "
                "${SHA:?}` (or quote it, \"$SHA\", so git refuses the empty argument), and check `git log "
                "main..HEAD` before you push.",
}

RULES = (("PKILL-1", _rule_pkill), ("ZSH-1", _rule_zsh), ("ENV-1", _rule_env), ("ENV-3", _rule_env_dump), ("BG-1", _rule_background),
         ("GITVAR-1", _rule_git_empty_var))
RULE_IDS = tuple(r for r, _ in RULES) + ("RAM-1", "WT-1", "TF-1")


def prefixed(cmd: str, var: str) -> bool:
    """The command starts with `<var>=1` (after other assignments): an override switch."""
    return bool(re.match(rf"\s*(?:\w+=\S*\s+)*{var}=1\b", cmd))


def check(cmd: str, cwd: Path | None = None, proc: Path = Path("/proc")) -> Refusal | None:
    """The generic rules only. An overlay calls the pieces itself to add its rules in its own order."""
    cwd = cwd or ROOT
    texts = texts_of(cmd)
    override = prefixed(cmd, "GUARD_RAM_OVERRIDE")
    for t in texts:
        where = "" if t.origin == "command" else f" (in {Path(t.origin).name})"
        for rule, fn in RULES:
            hit = fn(t)
            if hit:
                return Refusal(rule, hit + where, FIX[rule])
    here = cwd
    lane_pytest = None
    for t in texts:
        where = "" if t.origin == "command" else f" (in {Path(t.origin).name})"
        hit = worktree_check(t, here)
        if hit:
            return Refusal("WT-1", hit + where, FIX["WT-1"])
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
    ram = ram_check(texts, override, proc)
    if ram:
        return Refusal("RAM-1", ram[0], ram[1])
    return None


# --- word splitter for a pattern guard: the arguments of a read-only reader are text, not commands --------------
#
# A pattern guard (one regex per blocked command, matched against the whole command text) also refuses a command that
# only READS a text naming a blocked tool: `sed -n 1,40p tools/deploy.sh`, `grep -n "git push" notes.md`, a heredoc
# written to a file. pattern_texts() gives such a guard the text to match instead: the command as written, minus the
# arguments and heredoc bodies of read-only readers (READERS below, each with the options that would make it run or
# write something refused), plus "probe" lines for a command whose program word is only known at run time
# (`$(echo git) push` is also matched as `git push`, `gh push`, ...). Everything else stays as written, so every
# pattern sees the same text as before, quotes included. A reader is NOT relieved when its output can run: a later
# stage of its pipeline is not itself a reader (`cat <<EOF | bash`, `grep x | xargs ...`), it sits inside a command
# or process substitution (`$(cat x)`, `<(cat x)`), it holds a substitution or a $-expansion, it has a prefix
# (`VAR=1 grep`, `sudo grep`, `./grep`), or the line writes a file anywhere while another command of the line could
# run it (`cat > x.sh <<EOF ...; bash x.sh`, `{ cat <<EOF; } > x.sh; bash x.sh`; only git add/commit, mkdir, ls, echo
# and the like may follow): then nothing in the line is relieved. Anything the splitter
# cannot read (unbalanced quotes or parentheses, `case`, a function definition, extended globs, an unterminated
# heredoc) raises ShellParseError and the guard matches the whole text.


class ShellParseError(ValueError):
    """The splitter cannot read the command; the caller falls back to the whole text (fail closed)."""


@dataclass
class Word:
    value: str  # quotes and backslashes removed; $-expansions kept as written
    start: int
    end: int
    dynamic: bool = False  # holds a $-expansion or a substitution: the value is only known at run time
    subst: bool = False  # holds a command or process substitution (runs a command)
    nested: list = field(default_factory=list)  # the parsed substitutions (each a list of pipelines)


@dataclass
class Heredoc:
    quoted: bool  # <<'EOF': the body is literal text
    start: int  # the body, through the delimiter line
    end: int
    body: str


@dataclass
class Redir:
    op: str
    start: int
    end: int
    target: Word | None
    heredoc: Heredoc | None = None


@dataclass
class Simple:
    words: list
    redirs: list
    start: int
    end: int


@dataclass
class Group:
    seq: list  # list of pipelines; a pipeline is a list of stages (Simple or Group)
    start: int
    end: int
    redirs: list


_REDIR_OP = re.compile(r"&>>|&>|\d*(?:>>|>\||>&|>|<<<|<<-|<<|<>|<&|<)")
_WORD_END = " \t\n;&|()<>"
_MAX_DEPTH = 30
# Bounds of the split: a longer command, or one with more simple commands, is matched whole (fail closed), so the
# hook's time stays bounded whatever the input. Hook constants, like _MAX_DEPTH: the hooks have no settings store.
_MAX_SPLIT_CHARS = 32 * 1024
_MAX_SPLIT_COMMANDS = 500


class _Splitter:
    def __init__(self, s: str):
        self.s, self.i, self.n = s, 0, len(s)
        self.pending: list[tuple[Redir, str, bool]] = []  # heredocs waiting for their body: (redir, delim, strip)

    def fail(self, why: str):
        raise ShellParseError(f"{why} at {self.i}")

    def blank(self) -> None:
        s = self.s
        while self.i < self.n:
            c = s[self.i]
            if c in " \t":
                self.i += 1
            elif c == "\\" and s.startswith("\\\n", self.i):
                self.i += 2
            elif c == "#":
                j = s.find("\n", self.i)
                self.i = self.n if j < 0 or j > self.n else j
            else:
                return

    def newline(self) -> None:
        self.i += 1
        for redir, delim, strip in self.pending:
            start = self.i
            while True:
                if self.i >= self.n:
                    self.fail("unterminated heredoc")
                j = self.s.find("\n", self.i, self.n)
                line = self.s[self.i:self.n if j < 0 else j]
                self.i = self.n if j < 0 else j + 1
                if (line.lstrip("\t") if strip else line) == delim:
                    break
            redir.heredoc = Heredoc(redir.heredoc.quoted, start, self.i, self.s[start:self.i])
        self.pending = []

    def seq(self, close: str | None, depth: int) -> list:
        if depth > _MAX_DEPTH:
            self.fail("too deep")
        s = self.s
        pipelines: list = []
        cur: list = []
        need_stage = False  # after `|`: a stage must follow
        while True:
            self.blank()
            if self.i >= self.n:
                if close or need_stage:
                    self.fail("unclosed")
                break
            c = s[self.i]
            if close == ")" and c == ")":
                if need_stage:
                    self.fail("pipe into nothing")
                self.i += 1
                break
            if close == "}" and not cur and c == "}" and (self.i + 1 >= self.n or s[self.i + 1] in " \t\n;&|)"):
                if need_stage:
                    self.fail("pipe into nothing")
                self.i += 1
                break
            if c == "\n":
                if need_stage:  # `a |<newline> b` continues the pipeline
                    self.newline()
                    continue
                self.newline()
                if cur:
                    pipelines.append(cur)
                cur = []
                continue
            if c in ";&|":
                op = next(o for o in ("||", "&&", ";;", "|&", "|", ";", "&") if s.startswith(o, self.i))
                if op == ";;":
                    self.fail("case clause")
                if not cur or need_stage:
                    self.fail("operator without a command")
                self.i += len(op)
                if op in ("|", "|&"):
                    need_stage = True
                    continue
                pipelines.append(cur)
                cur = []
                continue
            if c == ")":
                self.fail("unexpected )")
            if need_stage is False and cur:
                self.fail("two commands without an operator")
            start = self.i
            if s.startswith("((", self.i):
                # `(( a << b ))` is an arithmetic command, not two subshells: `<<` there is a shift, and the lines
                # after it run as commands instead of a heredoc body (`( (` with a space is a real nested subshell)
                self.fail("arithmetic command")
            if c == "(":
                self.i += 1
                inner = self.seq(")", depth + 1)
                cur.append(Group(inner, start, self.i, self.group_redirs(depth)))
            elif c == "{" and self.i + 1 < self.n and s[self.i + 1] in " \t\n":
                self.i += 1
                inner = self.seq("}", depth + 1)
                cur.append(Group(inner, start, self.i, self.group_redirs(depth)))
            else:
                cur.append(self.simple(depth))
            need_stage = False
        if cur:
            pipelines.append(cur)
        return pipelines

    def group_redirs(self, depth: int) -> list:
        redirs = []
        while True:
            self.blank()
            m = _REDIR_OP.match(self.s, self.i) if self.i < self.n else None
            if not m or self.s.startswith(("<(", ">("), self.i):
                return redirs
            redirs.append(self.redir(m, depth))

    def redir(self, m, depth: int) -> Redir:
        start = self.i
        op = m.group(0)
        self.i = m.end()
        self.blank()
        if self.i >= self.n or self.s[self.i] in _WORD_END:
            self.fail("redirection without a target")
        target = self.word(depth)
        r = Redir(op, start, self.i, target)
        if op.endswith(("<<", "<<-")):
            raw = self.s[target.start:target.end]
            if target.dynamic and not any(q in raw for q in "'\"\\"):
                self.fail("heredoc delimiter with an expansion")
            r.heredoc = Heredoc(any(q in raw for q in "'\"\\"), -1, -1, "")
            self.pending.append((r, target.value, op.endswith("-")))
        return r

    def simple(self, depth: int) -> Simple:
        s = self.s
        words: list = []
        redirs: list = []
        start = self.i
        while True:
            self.blank()
            if self.i >= self.n:
                break
            c = s[self.i]
            if c in "\n;|)" or (c == "&" and not s.startswith("&>", self.i)):
                break
            if c == "(":
                self.fail("( inside a command")  # f() {...}, zsh glob qualifiers, extended globs
            m = _REDIR_OP.match(s, self.i)
            if m and not s.startswith(("<(", ">("), self.i):
                redirs.append(self.redir(m, depth))
                continue
            words.append(self.word(depth))
        if not words and not redirs:
            self.fail("empty command")
        end = max([w.end for w in words] + [r.end for r in redirs])
        return Simple(words, redirs, start, end)

    def word(self, depth: int) -> Word:
        s = self.s
        w = Word("", self.i, self.i)
        out: list[str] = []
        while self.i < self.n:
            c = s[self.i]
            if c in "<>" and s.startswith(("<(", ">("), self.i):
                self.i += 2
                w.nested.append(self.seq(")", depth + 1))
                w.dynamic = w.subst = True
                out.append("<(...)")
                continue
            if c in _WORD_END:
                if c == "(":
                    self.fail("( inside a word")
                break
            if c == "\\":
                if s.startswith("\\\n", self.i):
                    self.i += 2
                    continue
                out.append(s[self.i + 1:self.i + 2])
                self.i += 2
                continue
            if c == "'":
                j = s.find("'", self.i + 1, self.n)
                if j < 0:
                    self.fail("unclosed '")
                self.quoted_text(s[self.i + 1:j])
                out.append(s[self.i + 1:j])
                self.i = j + 1
                continue
            if c == "$" and s.startswith("$'", self.i):
                j = self.i + 2
                while j < self.n and s[j] != "'":
                    j += 2 if s[j] == "\\" else 1
                if j >= self.n:
                    self.fail("unclosed $'")
                self.quoted_text(s[self.i + 2:j])
                if "\\" in s[self.i + 2:j]:
                    w.dynamic = True  # $'\x67it': the value is only known once the escapes are read
                out.append(s[self.i + 2:j])
                self.i = j + 1
                continue
            if c == '"':
                self.i += 1
                while True:
                    if self.i >= self.n:
                        self.fail('unclosed "')
                    d = s[self.i]
                    if d == '"':
                        self.i += 1
                        break
                    if d == "\\":
                        nxt = s[self.i + 1:self.i + 2]
                        out.append(nxt if nxt in '$`"\\\n' else "\\" + nxt)  # other escapes stay as written
                        self.i += 2
                    elif d == "$":
                        out.append(self.dollar(w, depth))
                    elif d == "`":
                        out.append(self.backtick(w, depth))
                    else:
                        if d == "\n" and self.pending:
                            self.fail("quoted newline while a heredoc waits")
                        out.append(d)
                        self.i += 1
                continue
            if c == "$":
                out.append(self.dollar(w, depth))
                continue
            if c == "`":
                out.append(self.backtick(w, depth))
                continue
            out.append(c)
            self.i += 1
        if self.i == w.start:
            self.fail("empty word")
        w.value, w.end = "".join(out), self.i
        return w

    def quoted_text(self, text: str) -> None:
        if "\n" in text and self.pending:
            self.fail("quoted newline while a heredoc waits")

    def _matching(self, opener: str, closer: str, start: int) -> int:
        """Index just past the closer that balances the opener at `start` (quotes skipped)."""
        s, depth, j = self.s, 0, start
        while j < self.n:
            ch = s[j]
            if ch == "\\":
                j += 2
                continue
            if ch in "'\"":
                k = s.find(ch, j + 1, self.n)
                if k < 0:
                    self.fail("unclosed quote")
                j = k + 1
                continue
            if s.startswith(opener, j):
                depth += 1
                j += len(opener)
                continue
            if s.startswith(closer, j):
                depth -= 1
                j += len(closer)
                if depth == 0:
                    return j
                continue
            j += 1
        self.fail(f"unclosed {opener}")

    def dollar(self, w: Word, depth: int) -> str:
        s, i = self.s, self.i
        if s.startswith("$((", i):
            j = self._matching("(", ")", i + 1)
            text = s[i:j]
            if "$(" in text[3:] or "`" in text:
                self.fail("substitution inside arithmetic")
            w.dynamic = True
            self.i = j
            return text
        if s.startswith("$[", i):
            self.fail("legacy arithmetic $[...]")  # `$[1<<2]` shifts: no heredoc may be read inside it
        if s.startswith("$(", i):
            self.i = i + 2
            w.nested.append(self.seq(")", depth + 1))
            w.dynamic = w.subst = True
            return s[i:self.i]
        if s.startswith("${", i):
            j = self._matching("{", "}", i + 1)
            text = s[i:j]
            if "$(" in text or "`" in text or "<(" in text or ">(" in text:
                self.fail("substitution inside ${...}")
            w.dynamic = True
            self.i = j
            return text
        m = re.compile(r"\$(?:[A-Za-z_]\w*|[0-9@*#?$!-])").match(s, i)
        if m:
            w.dynamic = True
            self.i = m.end()
            return m.group(0)
        self.i = i + 1
        return "$"

    def backtick(self, w: Word, depth: int) -> str:
        s, i = self.s, self.i
        j = i + 1
        while j < self.n and s[j] != "`":
            if s[j] == "\\":
                if s.startswith("\\`", j):
                    self.fail("nested backticks")
                j += 1
            j += 1
        if j >= self.n:
            self.fail("unclosed `")
        saved_n = self.n
        self.n, self.i = j, i + 1
        try:
            w.nested.append(self.seq(None, depth + 1))
            if self.pending:
                self.fail("heredoc inside backticks")
        finally:
            self.n = saved_n
        self.i = j + 1
        w.dynamic = w.subst = True
        return s[i:j + 1]


def split_commands(cmd: str) -> list:
    """Parse a command into pipelines of stages (Simple or Group). Raises ShellParseError when it cannot."""
    sp = _Splitter(cmd)
    try:
        tree = sp.seq(None, 0)
    except RecursionError as e:
        raise ShellParseError("too deep") from e
    if sp.pending:
        raise ShellParseError("unterminated heredoc")
    return tree


READERS = frozenset({"grep", "egrep", "fgrep", "rg", "cat", "head", "tail", "wc", "sed", "awk", "gawk", "ls",
                     "stat", "file", "jq",
                     # stdin-to-stdout filters that end a reader's pipeline (`git grep x | cut -c1-80 | sort -u`)
                     "cut", "tr", "nl", "tac", "column", "sort", "uniq"})
GIT_READERS = frozenset({"grep", "diff", "log", "show"})
# options that make a reader run a program or write a file: such a call is checked as written (rg takes no
# abbreviated long options; less is not a reader at all: too many ways to run a command or write a log)
_READER_RISKY = {
    "rg": ("--pre",),  # --pre <command> runs a preprocessor on every file
}
# GNU getopt readers take clustered short options (`-uo f`) and any unique prefix of a long option (`--out=f`), so a
# deny list misses forms; these readers are relieved only when every option is on an allow list, spelled in full:
# (short flags, short options taking a value, long flags, long options taking a value)
_READER_ALLOWED = {
    # sort: -o/--output writes a file, --compress-program runs a program; neither is listed
    "sort": ("bcCdfghiMmnRrsuVz", "ktST",
             {"ignore-leading-blanks", "check", "dictionary-order", "ignore-case", "general-numeric-sort",
              "human-numeric-sort", "ignore-nonprinting", "month-sort", "merge", "numeric-sort", "random-sort",
              "reverse", "stable", "unique", "version-sort", "zero-terminated", "debug", "help", "version"},
             {"key", "field-separator", "buffer-size", "temporary-directory", "random-source", "files0-from",
              "parallel", "batch-size", "sort"}),
    # file: -C/--compile writes a compiled magic file; not listed
    "file": ("bcdhiklLnNprsvzZ0", "eFfmP",
             {"brief", "checking-printout", "debug", "extension", "mime", "mime-type", "mime-encoding", "keep-going",
              "list", "dereference", "no-dereference", "no-buffer", "no-pad", "print0", "preserve-date", "raw",
              "special-files", "uncompress", "uncompress-noreport", "apple", "help", "version"},
             {"separator", "exclude", "exclude-quiet", "files-from", "magic-file", "parameter"}),
}
# git: a pager command (-O<cmd>, --open-files-in-pager), an external diff or textconv driver, an output file. git takes
# clustered short options (`-nO<cmd>`) and unique prefixes of long ones (`--open=<cmd>`): any short cluster holding O
# and any long option that is a prefix of one of these (or extends one) is checked as written
_GIT_RISKY_LONG = ("open-files-in-pager", "ext-diff", "output", "textconv")
_GIT_EXACT_SAFE = frozenset({"text"})  # an exact long option wins over an abbreviation
_SED_ADDR = r"(?:\d+(?:~\d+)?|\$|/(?:[^/\\\n]|\\.)*/[IM]*)"
_SED_S = r"s(?P<d>[/|#,:@%])(?:(?!(?P=d))[^\\\n]|\\.)*(?P=d)(?:(?!(?P=d))[^\\\n]|\\.)*(?P=d)[gpiImM0-9]*"
_SED_Y = r"y(?P<e>[/|#,:@%])(?:(?!(?P=e))[^\\\n]|\\.)*(?P=e)(?:(?!(?P=e))[^\\\n]|\\.)*(?P=e)"
# one sed command with no way to run or write anything: print, delete, quit, hold space moves, s///
# (no e or w flag), y///, a group; a, i, c, r, w, e, b, t and labels are left out (checked as written)
_SED_ONE = re.compile(rf"\s*(?:{_SED_ADDR}(?:\s*,\s*(?:{_SED_ADDR}|[+~]\d+))?)?\s*!?\s*"
                      rf"(?:[qQ]\d*|[pdlnNPDgGhHxz=]|{_SED_S}|{_SED_Y}|\{{)?\s*")
_SED_FLAGS = re.compile(r"-[nErsuz]+|--(?:quiet|silent|regexp-extended|separate|unbuffered|null-data|posix|debug)")
_AWK_RISKY = re.compile(r"system|[|>@]|getline")


def _sed_script_safe(script: str) -> bool:
    pos, n = 0, len(script)
    while pos < n:
        m = _SED_ONE.match(script, pos)
        end = m.end()
        if end >= n:
            return True
        if script[end] in ";\n}":
            pos = end + 1
        elif m.group(0).rstrip().endswith("{") and end > pos:
            pos = end
        else:
            return False
    return True


def _sed_reads(args: list[str]) -> bool:
    scripts, positional, k = [], [], 0
    while k < len(args):
        a = args[k]
        if a == "--":
            positional.extend(args[k + 1:])
            break
        if a in ("-e", "--expression"):
            if k + 1 >= len(args):
                return False
            scripts.append(args[k + 1])
            k += 2
            continue
        if a.startswith("--expression="):
            scripts.append(a.split("=", 1)[1])
        elif a.startswith("-e") and len(a) > 2:
            scripts.append(a[2:])
        elif a.startswith("-") and a != "-":
            if not _SED_FLAGS.fullmatch(a):
                return False  # -i / --in-place, -f, -l, an unknown option: checked as written
        else:
            positional.append(a)
        k += 1
    if not scripts:
        if not positional:
            return False
        scripts = positional[:1]
    return all(_sed_script_safe(x) for x in scripts)


def _awk_reads(args: list[str]) -> bool:
    k = 0
    while k < len(args):
        a = args[k]
        if a == "--":
            k += 1
            break
        if a in ("-F", "-v"):
            k += 2
            continue
        if a.startswith(("-F", "-v")):
            k += 1
            continue
        if a.startswith("-") and a != "-":
            return False  # -f progfile, -e/--source, -i/-l (gawk extensions): checked as written
        break
    return k < len(args) and not _AWK_RISKY.search(args[k])


def _options_allowed(args: list[str], allowed: tuple) -> bool:
    """Every option in args is on the allow list (short, short with value, long, long with value), spelled in full."""
    short, short_val, long_, long_val = allowed
    k = 0
    while k < len(args):
        a = args[k]
        if a == "--":
            return True
        if a.startswith("--"):
            name, eq, _ = a[2:].partition("=")
            if name in long_val and not eq:
                k += 1  # the value is the next word
            elif name not in long_ and name not in long_val:
                return False
        elif a.startswith("-") and a != "-":
            for j in range(1, len(a)):
                if a[j] in short_val:
                    if j + 1 == len(a):
                        k += 1  # the value is the next word
                    break
                if a[j] not in short:
                    return False
        k += 1
    return True


def _git_option_risky(a: str) -> bool:
    if a.startswith("--"):
        name = a[2:].split("=", 1)[0]
        if not name or name in _GIT_EXACT_SAFE:
            return False
        return any(r.startswith(name) or name.startswith(r) for r in _GIT_RISKY_LONG)
    return re.match(r"-[^-]*O", a) is not None


def reader_words(values: list[str]) -> int | None:
    """When a simple command (its word values, keywords already skipped) only reads, the number of leading words that
    name the program (`grep` 1, `git -C x log` 4); None when it may run or write something."""
    if not values or "/" in values[0]:
        return None  # `./grep`, `/tmp/x/cat`: a path may be any program
    prog = values[0]
    if prog == "git":
        k = 1
        while k < len(values):
            if values[k] in ("--no-pager", "-P"):
                k += 1
            elif values[k] == "-C" and k + 1 < len(values):
                k += 2
            elif values[k].startswith("-C") and len(values[k]) > 2:
                k += 1
            else:
                break
        if k >= len(values) or values[k] not in GIT_READERS:
            return None
        if any(_git_option_risky(a) for a in values[k + 1:]):
            return None
        return k + 1
    if prog not in READERS:
        return None
    args = values[1:]
    risky = _READER_RISKY.get(prog)
    if risky and any(a.startswith(risky) for a in args):
        return None
    if prog in _READER_ALLOWED and not _options_allowed(args, _READER_ALLOWED[prog]):
        return None
    if prog == "sed" and not _sed_reads(args):
        return None
    if prog in ("awk", "gawk") and not _awk_reads(args):
        return None
    if prog == "uniq" and len([a for a in args if not a.startswith("-") or a == "-"]) > 1:
        return None  # `uniq in out` writes out
    return 1


_ASSIGN = re.compile(r"[A-Za-z_]\w*\+?=")


def _skip_keywords(words: list) -> int:
    k = 0
    while k < len(words) and words[k].value in KEYWORDS and not words[k].dynamic:
        k += 1
    return k


def _reader_cut(st: Simple) -> int | None:
    """The index of the first word a pattern guard may skip, when this simple command only reads; else None."""
    ws = st.words
    if any(w.dynamic for w in ws) or any(r.target and r.target.dynamic for r in st.redirs):
        return None
    for r in st.redirs:
        h = r.heredoc
        if h and not h.quoted and ("$(" in h.body or "`" in h.body or "${" in h.body):
            return None
    k = _skip_keywords(ws)
    if k >= len(ws) or _ASSIGN.match(ws[k].value):
        return None
    n = reader_words([w.value for w in ws[k:]])
    return None if n is None else k + n


def _stage_reads(stage) -> bool:
    if isinstance(stage, Simple):
        return _reader_cut(stage) is not None
    return all(_stage_reads(x) for p in stage.seq for x in p) and not any(
        r.target and r.target.subst for r in stage.redirs)


def _simples(tree: list):
    for pipeline in tree:
        for stage in pipeline:
            if isinstance(stage, Simple):
                yield stage
                for w in stage.words + [r.target for r in stage.redirs if r.target]:
                    for sub in w.nested:
                        yield from _simples(sub)
            else:
                yield from _simples(stage.seq)
                for r in stage.redirs:
                    if r.target:
                        for sub in r.target.nested:
                            yield from _simples(sub)


def _relieved(tree: list, to_runner: bool, found: dict) -> None:
    for pipeline in tree:
        # reads_after[idx]: every stage after idx only reads; one walk from the right keeps this linear
        reads_after = [True] * len(pipeline)
        for idx in range(len(pipeline) - 2, -1, -1):
            reads_after[idx] = reads_after[idx + 1] and _stage_reads(pipeline[idx + 1])
        for idx, stage in enumerate(pipeline):
            runner = to_runner or not reads_after[idx]
            words = stage.words if isinstance(stage, Simple) else []
            for w in words + [r.target for r in stage.redirs if r.target]:
                for sub in w.nested:
                    _relieved(sub, True, found)  # a substitution's output becomes words of a command
            if isinstance(stage, Group):
                _relieved(stage.seq, runner, found)
            elif not runner:
                cut = _reader_cut(stage)
                if cut is not None:
                    found[id(stage)] = (stage, cut)


def _program_index(words: list) -> int:
    """The index of the program word, past keywords, assignments, wrappers and their options."""
    k = _skip_keywords(words)
    while k < len(words):
        v = words[k].value
        if words[k].dynamic:
            return k
        if _ASSIGN.match(v):
            k += 1
        elif v in WRAPPERS or v in ("xargs", "timeout"):
            k += 1
            while k < len(words) and (words[k].value.startswith("-")
                                      or (v == "timeout" and re.fullmatch(r"\d+[smhd]?", words[k].value))):
                k += 1
        else:
            return k
    return k


# Commands that cannot run a file another command of the same line wrote. When the line writes a file anywhere (an
# output redirection on any command or group, `exec > f`, `>&3`), readers keep their relief only when every command
# of the line that is not relieved is one of these: `cat > x.sh <<EOF ... EOF; bash x.sh`, `{ cat <<EOF; } > x.sh;
# bash x.sh`, `cat <<EOF | sort > x.sh; bash x.sh`, `make` after a Makefile, pytest after a conftest.py all run the
# body. A reader among them (ls, wc, cat, head, tail, grep, sort) counts only with reader options
# (`sort --compress-program=sh f` runs sh).
_SAFE_FOLLOWERS = frozenset({"echo", "printf", "mkdir", "cd", "pwd", "true", "false", ":", "test", "[", "touch", "ls",
                             "wc", "cat", "head", "tail", "grep", "diff", "sort"})
_SAFE_GIT_FOLLOWERS = frozenset({"add", "status", "diff", "log", "show", "rev-parse", "ls-files", "commit"})
_NOT_A_FILE = re.compile(r"/dev/(?:null|stdout|stderr)|[012]|-")  # `>&3` writes to whatever fd 3 holds: a file


def _cannot_run_files(st: Simple) -> bool:
    k = _skip_keywords(st.words)
    values = [w.value for w in st.words[k:]]
    if not values:
        return True  # a bare redirection (`> f`)
    if any(w.dynamic for w in st.words[k:]):
        return False
    if values[0] in _SAFE_FOLLOWERS:
        return values[0] not in READERS or reader_words(values) is not None
    if values[0] != "git":
        return False
    j = 1
    while j < len(values) and values[j] in ("-C", "--no-pager", "-P"):
        j += 2 if values[j] == "-C" else 1
    return j < len(values) and values[j] in _SAFE_GIT_FOLLOWERS


def _writes_a_file(tree: list) -> bool:
    """Any output redirection of the line (on a simple command or a group, inside substitutions too) to a file."""
    def node_writes(redirs: list) -> bool:
        return any(">" in r.op and r.target and not _NOT_A_FILE.fullmatch(r.target.value) for r in redirs)

    for pipeline in tree:
        for stage in pipeline:
            if node_writes(stage.redirs):
                return True
            words = stage.words if isinstance(stage, Simple) else []
            for w in words + [r.target for r in stage.redirs if r.target]:
                if any(_writes_a_file(sub) for sub in w.nested):
                    return True
            if isinstance(stage, Group) and _writes_a_file(stage.seq):
                return True
    return False


PROBE_PROGRAMS = ("git", "gh", "aws", "terraform", "tofu", "vercel", "curl", "npm", "make")


def pattern_texts(cmd: str) -> tuple[list[str], bool]:
    """The texts a pattern guard matches for a command, each on one line (newlines read as spaces, as the guard did
    before): the command minus the arguments and heredoc bodies of read-only readers, then one probe line per
    PROBE_PROGRAMS for each command whose program word is built at run time. The flag is False when the command could
    not be split: the only text is then the whole command (fail closed)."""
    flat = cmd.replace("\r", " ")
    if len(flat) > _MAX_SPLIT_CHARS:
        return [flat.replace("\n", " ")], False
    try:
        tree = split_commands(flat)
    except ShellParseError:
        return [flat.replace("\n", " ")], False
    simples = list(_simples(tree))
    if len(simples) > _MAX_SPLIT_COMMANDS:
        return [flat.replace("\n", " ")], False
    found: dict = {}
    _relieved(tree, False, found)
    kept = [st for st in simples if id(st) not in found]
    runner_kept = not all(_cannot_run_files(st) for st in kept)
    if runner_kept and _writes_a_file(tree):
        # a file written anywhere in the line may hold what a reader read or a heredoc said, and a later command may
        # run it (`cat > x.sh <<EOF ... EOF; bash x.sh`, `{ cat <<EOF; } > x.sh; ...`, `exec > x.sh; cat <<EOF ...`):
        # nothing is relieved
        found.clear()
    spans: list[tuple[int, int]] = []
    for st, cut in found.values():
        spans.extend((w.start, w.end) for w in st.words[cut:])
        for r in st.redirs:
            if ">" not in r.op:  # input: <, <<<, <<, <&; output redirections stay (a write to a start-up file)
                spans.append((r.start, r.end))
            if r.heredoc and r.heredoc.start >= 0:
                spans.append((r.heredoc.start, r.heredoc.end))
    out, pos = [], 0
    for a, b in sorted(spans):
        if a >= pos:
            out.append(flat[pos:a])
            out.append(" ")
        pos = max(pos, b)
    out.append(flat[pos:])
    texts = ["".join(out)]
    # literal values of the variables the command sets (`PY=/x/bin/python; $PY t.py` runs python, not a probe program);
    # a variable set twice to different values, or to a value built at run time, stays unknown
    known: dict[str, str | None] = {}
    for st in simples:
        declares = st.words and st.words[0].value in ("export", "local", "declare", "typeset")
        words = st.words[1:] if declares else st.words
        if words and all(_ASSIGN.match(w.value) for w in words):
            for w in words:
                name, val = w.value.split("=", 1)
                name = name.rstrip("+")
                lit = None if w.dynamic or w.value[len(name)] == "+" else val
                known[name] = lit if known.get(name, lit) == lit else None
    for st in simples:
        k = _program_index(st.words)
        if k < len(st.words) and st.words[k].dynamic:
            var = re.fullmatch(r"\$\{?([A-Za-z_]\w*)\}?", st.words[k].value)
            names = [known[var.group(1)]] if var and known.get(var.group(1)) else list(PROBE_PROGRAMS)
            # the words after it as written, but a quoted text with spaces reads as one placeholder word: `$PY -c
            # "import x"` is not `terraform -c import`
            parts = [(w.start, "Q" if re.search(r"\s", w.value) else flat[w.start:w.end]) for w in st.words[k + 1:]]
            parts += [(r.start, flat[r.start:r.end]) for r in st.redirs]
            rest = "".join(" " + t for _, t in sorted(parts))
            texts.extend(p + rest for p in names)
    return [t.replace("\n", " ") for t in texts], True


def pattern_forms(text: str) -> list[str]:
    """The three forms a pattern guard matches: as written; whitespace folded (tabs, `\\ `, runs of spaces); and that
    form without quotes and backslashes (git "push", git pu''sh). Each stripped of outer whitespace."""
    norm = re.sub(r" +", " ", re.sub(r"\\ ", " ", text.translate(str.maketrans("\t\v\f", "   "))))
    bare = re.sub(r" +", " ", re.sub(r"[\"'\\]", "", norm))
    return [f.strip(" \t\n") for f in (text, norm, bare)]


def run_hook(checker, log=None) -> int:
    """Read the PreToolUse JSON on stdin and run `checker(cmd, cwd)`; exit code 2 refuses."""
    raw = sys.stdin.read()
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return 0
    cmd = ((data.get("tool_input") or {}).get("command")) or ""
    if not cmd.strip():
        return 0
    try:
        refusal = checker(cmd, Path(data.get("cwd") or ROOT))
    except Exception as e:  # noqa: BLE001 - never block on a hook bug; CI runs the tests
        print(f"shell guard: internal error {type(e).__name__}: {e} (command allowed)", file=sys.stderr)
        return 0
    if refusal:
        (log or _log)(refusal.rule, cmd)
        print(refusal.message(), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(run_hook(check))
