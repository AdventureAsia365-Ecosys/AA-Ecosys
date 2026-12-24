# tools/db — bounded DB reads for the orchestrator

Root tools for reading the shared Dev database from the orchestrator session with small, predictable output
(AA-1425 G, code-mode candidate 4 of `docs/audits/2026-12-15-S313-code-mode/`). Stdlib only on this side; tests:
`python3 -m unittest discover -s tools/db -p 'test_*.py'` (offline, run by the Docs lint).

| Tool | What it does |
|---|---|
| `q.sh <service> <sql-file>` / `q.sh <service> -c 'SQL'` | Builds one read-only query script, checks it, prints the command that runs it (below). Orchestrator only. |
| `q_build.py` | The local side of `q.sh`: the SELECT-only check, the subagent refusal, the generated script, the PII guard run. |
| `q_runner.py` | The container side (a template): READ ONLY transaction, statement timeout, server-side cursor, row and cell caps. |
| `test_q.py` | Unit tests; `LocalPostgresTest` also runs the container side on a throwaway local Postgres when `asyncpg` and `initdb` are there (for example `apps/AA-CIS-App/.venv/bin/python -m unittest tools/db/test_q.py`). |

## q.sh

```
tools/db/q.sh cis -c "SELECT status, count(*) AS n FROM shared.job GROUP BY status"
tools/db/q.sh crm .tmp-session/my_query.sql --max-rows 20 --max-cell 80
tools/db/q.sh booking -c "SELECT id FROM booking.example" --count-only
```

`<service>` is `aa-cis-dev-api` (`cis`, role cis_app), `aa-booking-dev-api` (`booking`) or `aa-crm-dev-api` (`crm`,
crm_app): the query sees what that app's own `DATABASE_URL` may read. `crm` runs in the one-off read task (task mode
of the wrapper, AA-1440: ECS exec into the CRM is off; no AWS credentials, read-only sessions), the same command line
as before. Table and column names come from
`docs/architecture/db-schema-reference.md`, never from memory.

One call does:

1. **SELECT only.** Comments and string literals are blanked with the pilot PII hook's tokenizer; the statement must be
   one `SELECT` / `WITH` / `VALUES` / `TABLE`. Refused: INSERT, UPDATE, DELETE, MERGE, DDL, `SELECT INTO`, a
   data-modifying CTE, row locks (`FOR UPDATE` / `FOR SHARE`), side-effect functions (`pg_terminate_backend`,
   `set_config`, `nextval`, `pg_sleep`, `dblink`, large objects, file reads) and `$n` parameters. A column named like
   a keyword (`comment`) is written quoted (`"comment"`).
2. **Orchestrator only.** Refused when `AA_SUBAGENT` is set or the tool or the working directory is in a lane worktree
   (`.tmp-session/wt/`); `.claude/hooks/subagent-guardrails.d/50-aa.txt` refuses any subagent command naming `q.sh`.
3. **The script.** `q_runner.py` with the SQL embedded as a Python literal (never built at run time) and the caps, at
   `<workspace>/.tmp-session/q/<service>-<hash>.py` (same query, same file).
4. **PII check.** `.claude/hooks/pilot_pii_guard.py --check` on that file; a refused file is deleted. A personal-data
   column of a tenant table is refused in the select list even under `--count-only` (the wrapper keeps the inner
   query): count with `SELECT count(*) ...` or select ids instead.
5. **The next command.** `ECSX_SERVICE=<service> <checkout>/tools/ecs/ecsx.sh <workspace>/.tmp-session/q/<file>.py`,
   for the NEXT Bash call.

Why two calls, not one: the pilot PII hook is the only gate for an ECS exec script and reads its SQL from the Bash
command line (`ecsx.sh <file>`). A run started inside `q.sh` would never pass the hook (the hole AA-1418 closed for the
session snapshot), and the hook refuses a call that both writes a script and runs it. So `q.sh` writes and checks, and
the hook reads the same file again when the next call runs it.

Output in the container: `Q_COLUMNS a | b`, at most `--max-rows` rows (default 50) with each cell cut at `--max-cell`
characters (default 200), `Q_ROWS shown=<n> more=<yes|no>`; `--count-only` prints `Q_COUNT <n>`. The statement runs in
a READ ONLY transaction with a statement timeout (`--timeout`, default 60 s). An error prints `Q_ERROR <class>
sqlstate=<code>` only, never the database message (it can echo a value).

The caps are flags of this operator tool, not app thresholds: no app settings table governs a root tool. Upper bounds:
500 rows, 2000 characters, 300 s.
