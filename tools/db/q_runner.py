"""Container side of tools/db/q.sh (AA-1425 G): one bounded, read-only query, run INSIDE an app container.

This file is a TEMPLATE. tools/db/q_build.py copies it to .tmp-session/q/<name>.py and replaces the settings lines
below (`SQL = ...` to `TIMEOUT_MS = ...`) with the literal values of one query, so the SQL is text in the file the
pilot PII hook reads before tools/ecs/ecsx.sh runs it (never built at run time). The orchestrator runs the copy with
ecsx.sh; it reads the container's own DATABASE_URL (CIS cis_app, Booking booking, CRM crm_app).

What it prints (short lines, so the SSM terminal keeps them; never a database error message, which can echo a value):

    Q_COLUMNS <name> | <name> ...
    <cell> | <cell> ...                          (at most MAX_ROWS rows, each cell cut at MAX_CELL characters)
    Q_ROWS shown=<n> more=<yes|no>
    Q_COUNT <n>                                  (COUNT_ONLY: the SQL is already wrapped in a count by q_build.py)
    Q_ERROR <exception class> sqlstate=<code>    (exit 3)

Safety, in the container: the statement runs in a READ ONLY transaction (a write fails with sqlstate 25006) with a
statement timeout, through a server-side cursor that fetches MAX_ROWS + 1 rows at most; `is_select_only()` is checked
again here (q_build.py checks it first). asyncpg is in every app image (tools/session/job_tables.py uses it too).
"""
from __future__ import annotations

import asyncio
import os
import re
import sys

# --- settings: q_build.py replaces these lines (keep each on one line) ---
SQL = "SELECT 1 AS ok"
MAX_ROWS = 50
MAX_CELL = 200
COUNT_ONLY = False
TIMEOUT_MS = 60000
# --- end of settings ---
CELL_SEP = " | "

# The first word of an allowed statement; DML anywhere (a data-modifying CTE), SELECT INTO, row locks and functions
# with side effects a read-only transaction does not stop are refused. Text inside quotes and comments is not read
# (q_build.py blanks it with the PII hook's tokenizer before this check; here the check is a second, coarser layer).
ALLOWED_FIRST = ("select", "with", "values", "table")
WRITE_WORDS = re.compile(r"\b(insert|update|delete|merge|truncate|into|copy|call|do|create|alter|drop|grant|revoke|"
                         r"comment|lock|vacuum|analyze|cluster|reindex|refresh|discard|reset|set|listen|notify|"
                         r"prepare|execute|deallocate|begin|commit|rollback|savepoint|release|import|load)\b", re.I)
LOCK_CLAUSE = re.compile(r"\bfor\s+(?:no\s+key\s+update|key\s+share|update|share)\b", re.I)
SIDE_EFFECT_FUNCS = re.compile(r"\b(pg_terminate_backend|pg_cancel_backend|pg_reload_conf|pg_rotate_logfile|"
                               r"pg_promote|pg_switch_wal|pg_create_\w+|pg_drop_\w+|pg_advisory\w*|pg_try_advisory\w*|"
                               r"pg_notify|pg_sleep\w*|set_config|nextval|setval|lo_\w+|pg_read_\w+|pg_ls_\w+|"
                               r"pg_stat_file|pg_file_\w+|dblink\w*|query_to_\w+|txid_\w+|pg_logical_\w+|"
                               r"pg_replication_\w+)\s*\(", re.I)


def select_only_problem(code: str) -> str | None:
    """Why ``code`` (SQL with comments and string literals already blanked) is not one read-only query; None if it is."""
    stmts = [s for s in code.split(";") if s.strip()]
    if not stmts:
        return "no statement"
    if len(stmts) > 1:
        return f"{len(stmts)} statements (one SELECT only)"
    words = stmts[0].strip().split(None, 1)
    first = words[0].lower().lstrip("(") if words else ""
    if first not in ALLOWED_FIRST:
        return f"starts with {first.upper() or '?'} (only SELECT / WITH / VALUES / TABLE)"
    m = LOCK_CLAUSE.search(stmts[0])
    if m:
        return f"a row lock ({' '.join(m.group(0).upper().split())}) is not allowed"
    m = WRITE_WORDS.search(stmts[0])
    if m:
        return f"{m.group(1).upper()} is not allowed in a read-only query (quote a column of that name)"
    m = SIDE_EFFECT_FUNCS.search(stmts[0])
    if m:
        return f"{m.group(1)}() has side effects"
    if re.search(r"\$\d", stmts[0]):
        return "a $n parameter (write the value into the SQL)"
    return None


_DOLLAR_TAG = re.compile(r"\$(?:[A-Za-z_][A-Za-z0-9_]*)?\$")


def blank_quotes(sql: str) -> str:
    """One left-to-right pass: comments (-- and /* */, nested) become a space, '...' / E'...' / $tag$...$tag$ literals
    become '', "..." identifiers become "x" (so a quoted column named "comment" is not read as a keyword)."""
    out, i, n = [], 0, len(sql)
    while i < n:
        if sql.startswith("--", i):
            j = sql.find("\n", i)
            i = n if j < 0 else j
            out.append(" ")
        elif sql.startswith("/*", i):
            depth, i = 1, i + 2
            while i < n and depth:
                if sql.startswith("/*", i):
                    depth, i = depth + 1, i + 2
                elif sql.startswith("*/", i):
                    depth, i = depth - 1, i + 2
                else:
                    i += 1
            out.append(" ")
        elif sql[i] in "'\"":
            q, esc, j = sql[i], sql[i] == "'" and i > 0 and sql[i - 1] in "eE", i + 1
            while j < n:
                if esc and sql[j] == "\\":
                    j += 2
                elif sql.startswith(q * 2, j):
                    j += 2
                elif sql[j] == q:
                    j += 1
                    break
                else:
                    j += 1
            out.append("''" if q == "'" else '"x"')
            i = j
        elif sql[i] == "$" and (m := _DOLLAR_TAG.match(sql, i)) and not (i > 0 and (sql[i - 1].isalnum()
                                                                                    or sql[i - 1] == "_")):
            end = sql.find(m.group(0), m.end())
            i = n if end < 0 else end + len(m.group(0))
            out.append("''")
        else:
            out.append(sql[i])
            i += 1
    return "".join(out)


def cell(value: object, limit: int = MAX_CELL) -> str:
    text = "NULL" if value is None else str(value)
    text = text.replace("\r", "\\r").replace("\n", "\\n").replace("\t", " ")
    return text if len(text) <= limit else text[: max(limit - 1, 0)] + "…"


def render(columns: list[str], rows: list, max_rows: int = MAX_ROWS, max_cell: int = MAX_CELL) -> list[str]:
    """The printed lines for ``rows`` (sequences in column order); at most ``max_rows`` rows are shown."""
    shown = rows[:max_rows]
    out = ["Q_COLUMNS " + CELL_SEP.join(columns)]
    out += [CELL_SEP.join(cell(v, max_cell) for v in row) for row in shown]
    out.append(f"Q_ROWS shown={len(shown)} more={'yes' if len(rows) > max_rows else 'no'}")
    return out


async def run() -> int:
    import asyncpg  # in the container only: the offline tests import this module without it

    problem = select_only_problem(blank_quotes(SQL))
    if problem:
        print(f"Q_REFUSED {problem}", flush=True)
        return 2
    conn = await asyncpg.connect(os.environ["DATABASE_URL"], ssl="require")
    try:
        async with conn.transaction(readonly=True):
            await conn.fetchval("SELECT set_config('statement_timeout', $1, true)", str(int(TIMEOUT_MS)))
            stmt = await conn.prepare(SQL)
            if COUNT_ONLY:
                print(f"Q_COUNT {await stmt.fetchval()}", flush=True)
                return 0
            columns = [a.name for a in stmt.get_attributes()]
            cursor = await stmt.cursor()
            rows = [tuple(r) for r in await cursor.fetch(int(MAX_ROWS) + 1)]
        for line in render(columns, rows):
            print(line, flush=True)
        return 0
    except Exception as e:  # noqa: BLE001 - class and sqlstate only: a database message can echo a value
        print(f"Q_ERROR {type(e).__name__} sqlstate={getattr(e, 'sqlstate', None) or '-'}", flush=True)
        return 3
    finally:
        await conn.close()


if __name__ == "__main__":
    sys.exit(asyncio.run(run()))
