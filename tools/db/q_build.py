#!/usr/bin/env python3
"""Local side of tools/db/q.sh (AA-1425 G, code-mode candidate 4): build one bounded, read-only DB query script for
tools/ecs/ecsx.sh, check it, and print the command that runs it. Orchestrator only.

    tools/db/q.sh <service> <sql-file>        [--max-rows N] [--max-cell N] [--count-only] [--timeout S]
    tools/db/q.sh <service> -c 'SELECT ...'   [...]

<service>: aa-cis-dev-api (cis, cis_app) | aa-booking-dev-api (booking) | aa-crm-dev-api (crm, crm_app). The query runs
with that container's own DATABASE_URL, so it sees what that app role may read (CIS: no booking.* / tripplanner.*).

Steps, in this one call:
  1. the SQL must be ONE SELECT / WITH / VALUES / TABLE statement: comments and string literals are blanked with the
     pilot PII hook's tokenizer, then q_runner.select_only_problem() refuses INSERT / UPDATE / DELETE / MERGE, DDL,
     SELECT INTO, row locks, side-effect functions (pg_terminate_backend, set_config, nextval, ...) and $n parameters;
  2. refused inside a subagent (AA_SUBAGENT set, or this file / the working directory in a lane worktree
     .tmp-session/wt/: tools/session/snapshot.subagent_reason); the subagent hook also refuses any mention of q.sh;
  3. writes tools/db/q_runner.py with the SQL embedded as a literal (never built at run time) and the caps to
     <workspace>/.tmp-session/q/<service>-<hash>.py;
  4. checks that file with `.claude/hooks/pilot_pii_guard.py --check` (a refused file is deleted);
  5. prints the ecsx.sh command for the NEXT Bash call.

Why two calls and not one: the pilot PII hook reads the SQL of an ECS exec script from the Bash command line
(`ecsx.sh <file>`). A run started inside this tool would never pass through the hook (the same hole AA-1418 closed for
the session snapshot), and the hook refuses a call that both writes a script and runs it ("write the script in one
Bash call, then upload or run it in the next"). So the tool writes and checks, and the run is the next call, where the
hook reads the same file again before ecsx.sh starts.

In the container (q_runner.py): a READ ONLY transaction, a statement timeout (--timeout, default 60 s), a server-side
cursor that fetches at most --max-rows + 1 rows (default 50), each cell cut at --max-cell characters (default 200),
--count-only prints one count instead of rows. Errors print the exception class and SQLSTATE only.

Exit: 0 script ready (command printed) | 2 refused (usage, not a read-only query, subagent, PII guard).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHECKOUT = HERE.parents[1]
sys.path.insert(0, str(CHECKOUT / "tools" / "github"))
sys.path.insert(0, str(CHECKOUT / "tools" / "session"))
sys.path.insert(0, str(CHECKOUT / ".claude" / "hooks"))
sys.path.insert(0, str(HERE))

import pilot_pii_guard  # noqa: E402
import q_runner  # noqa: E402
import ship_common  # noqa: E402
from snapshot import subagent_reason  # noqa: E402

SERVICES = {"aa-cis-dev-api": "cis", "aa-booking-dev-api": "booking", "aa-crm-dev-api": "crm"}
ALIASES = {"cis": "aa-cis-dev-api", "booking": "aa-booking-dev-api", "crm": "aa-crm-dev-api"}
ECSX = CHECKOUT / "tools" / "ecs" / "ecsx.sh"
PII_GUARD = CHECKOUT / ".claude" / "hooks" / "pilot_pii_guard.py"
TEMPLATE = HERE / "q_runner.py"
SETTINGS = ("SQL", "MAX_ROWS", "MAX_CELL", "COUNT_ONLY", "TIMEOUT_MS")
# Upper bounds of the CLI caps: the point of this tool is output small enough to read in one look.
ROWS_CEILING, CELL_CEILING, TIMEOUT_CEILING_S = 500, 2000, 300


class Refused(Exception):
    pass


def service_of(name: str) -> str:
    svc = ALIASES.get(name, name)
    if svc not in SERVICES:
        raise Refused(f"unknown service {name!r}: one of {', '.join(SERVICES)} (or {', '.join(ALIASES)})")
    return svc


def read_only_problem(sql: str) -> str | None:
    """Why ``sql`` is not one read-only query (None when it is), read with the PII hook's tokenizer."""
    code, _bodies, problems = pilot_pii_guard.tokenize(sql)
    if problems:
        return "; ".join(problems)
    # the tokenizer keeps "quoted" identifiers: blank them too, so a column named "comment" is not read as a keyword
    return q_runner.select_only_problem(re.sub(r'"(?:[^"]|"")*"', '"x"', code))


def query_text(sql: str, count_only: bool) -> str:
    body = sql.strip()
    while body.endswith(";"):
        body = body[:-1].rstrip()
    return f"SELECT count(*) AS n FROM (\n{body}\n) AS q" if count_only else body


def build_script(sql: str, max_rows: int, max_cell: int, count_only: bool, timeout_s: int,
                 template: str | None = None) -> str:
    """q_runner.py with its settings lines replaced by these literal values."""
    text = TEMPLATE.read_text(encoding="utf-8") if template is None else template
    values = {"SQL": repr(sql), "MAX_ROWS": str(int(max_rows)), "MAX_CELL": str(int(max_cell)),
              "COUNT_ONLY": str(bool(count_only)), "TIMEOUT_MS": str(int(timeout_s) * 1000)}
    for name in SETTINGS:
        text, n = re.subn(rf"^{name} = .*$", lambda _m, n=name: f"{n} = {values[n]}", text, count=1, flags=re.M)
        if n != 1:
            raise Refused(f"template {TEMPLATE.name} has no `{name} = ...` line")
    return text


def script_name(service: str, script: str) -> str:
    return f"{SERVICES[service]}-{hashlib.sha256(script.encode()).hexdigest()[:12]}.py"


def pii_check(path: Path) -> tuple[bool, str]:
    """(passes, the guard's output) of `pilot_pii_guard.py --check <path>`."""
    p = subprocess.run([sys.executable, str(PII_GUARD), "--check", str(path)], capture_output=True, text=True,
                       timeout=120, stdin=subprocess.DEVNULL)
    return p.returncode == 0, (p.stdout + p.stderr).strip()


def run_command(service: str, path: Path) -> str:
    return f"ECSX_SERVICE={service} {ECSX} {path}"


def build(service: str, sql: str, *, max_rows: int = 50, max_cell: int = 200, count_only: bool = False,
          timeout_s: int = 60, out_dir: Path | None = None, subagent: str | None = None) -> tuple[Path, str]:
    """Checks, writes and PII-checks the script; (its path, the ecsx.sh command). Raises Refused."""
    service = service_of(service)
    if not sql.strip():
        raise Refused("empty SQL")
    if not 1 <= max_rows <= ROWS_CEILING:
        raise Refused(f"--max-rows must be 1..{ROWS_CEILING} (use --count-only for a size)")
    if not 10 <= max_cell <= CELL_CEILING:
        raise Refused(f"--max-cell must be 10..{CELL_CEILING}")
    if not 1 <= timeout_s <= TIMEOUT_CEILING_S:
        raise Refused(f"--timeout must be 1..{TIMEOUT_CEILING_S} seconds")
    problem = read_only_problem(sql)
    if problem:
        raise Refused(f"not a read-only query: {problem}")
    if subagent:
        raise Refused(f"orchestrator only ({subagent}): report the query you need in your result instead")
    query = query_text(sql, count_only)
    problem = read_only_problem(query)
    if problem:  # the count wrapper must still be one read-only statement (a trailing comment, ...)
        raise Refused(f"not a read-only query once wrapped in a count: {problem}")
    script = build_script(query, max_rows, max_cell, count_only, timeout_s)
    out_dir = out_dir or ship_common.ROOT / ".tmp-session" / "q"
    out_dir.mkdir(parents=True, exist_ok=True)
    path = (out_dir / script_name(service, script)).resolve()
    path.write_text(script, encoding="utf-8")
    ok, said = pii_check(path)
    if not ok:
        path.unlink(missing_ok=True)
        raise Refused(f"pilot PII guard: {said}")
    return path, run_command(service, path)


def main(argv: list[str] | None = None, out_dir: Path | None = None, subagent: str | None = "") -> int:
    """CLI. ``out_dir`` and ``subagent`` are for the tests ("" = read the real process)."""
    ap = argparse.ArgumentParser(prog="tools/db/q.sh", description=__doc__.split("\n\n")[0], allow_abbrev=False)
    ap.add_argument("service", help=f"{' | '.join(SERVICES)} (or {' | '.join(ALIASES)})")
    ap.add_argument("sql_file", nargs="?", help="a file holding the one SELECT statement")
    ap.add_argument("-c", dest="sql", help="the SELECT statement as text")
    ap.add_argument("--max-rows", type=int, default=50, help="rows shown (default 50)")
    ap.add_argument("--max-cell", type=int, default=200, help="characters per cell (default 200)")
    ap.add_argument("--count-only", action="store_true", help="print the number of rows only")
    ap.add_argument("--timeout", type=int, default=60, help="statement timeout in seconds (default 60)")
    ap.add_argument("--json", action="store_true", help="print {path, command} as JSON")
    a = ap.parse_args(argv)
    try:
        if (a.sql is None) == (a.sql_file is None):
            raise Refused("give exactly one of <sql-file> or -c 'SQL'")
        sql = a.sql if a.sql is not None else Path(a.sql_file).read_text(encoding="utf-8")
        reason = subagent_reason() if subagent == "" else subagent
        path, command = build(a.service, sql, max_rows=a.max_rows, max_cell=a.max_cell, count_only=a.count_only,
                              timeout_s=a.timeout, out_dir=out_dir, subagent=reason)
    except (Refused, OSError, UnicodeDecodeError) as e:
        print(f"q: REFUSED: {e}", file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps({"path": str(path), "command": command}))
        return 0
    shown = "a count" if a.count_only else f"<= {a.max_rows} rows x {a.max_cell} chars"
    print(f"q: {path} ready (one SELECT, read-only transaction, {shown}, timeout {a.timeout} s; PII guard OK)")
    print("q: run it in the NEXT Bash call (the PII hook reads a script only in a call that does not also write it):")
    print(command)
    return 0


if __name__ == "__main__":
    sys.exit(main())
