# Linear export + archive

Linear stays on the Free plan (250 unarchived issues; archived ones do not count). The UI has no manual
archive and auto-archive waits at least a month, so closed issues are exported here and archived through
the API (S245, 20/10/2026). Never delete issues to free space: deleted issues and their evidence comments
are gone after 30 days.

**Read an issue in a few lines (S314):** `python3 tools/linear/issue_brief.py AA-1158 AA-1189` prints state, the
Done-when lines and the newest comment (`--comments N`, `--chars N`); `--save <dir>` also writes the whole issue as
`<dir>/AA-n.json` for `tools/workflows/context_pack.py`. Read-only. Use it instead of the connector's `get_issue` /
`list_comments`, whose answers are 5 to 30 thousand characters and stay in the session's context.

| Step | Command (from the AA-Ecosys root, acc2 session live: `aa365-sso` by default, `AA_AWS_PROFILE` or `AWS_PROFILE_LINEAR` override it) |
|---|---|
| Export every Done / Canceled issue with comments to `docs/linear-export/` | `python3 tools/linear/linear_export.py` |
| See what would be archived (dry run) | `python3 tools/linear/linear_export.py --archive` |
| Archive exported closed issues | `python3 tools/linear/linear_export.py --archive --apply` |
| Move deleted issues from the 30-day trash to the archive (dry run / apply) | `python3 tools/linear/linear_export.py --rescue-trash` / `--rescue-trash --apply` |
| One issue | add `--only AA-913` |

- Only issues in a completed or canceled state are exported or archived; open work is never touched.
- An issue is archived only when its export file matches the issue's current `updatedAt`, so commit the
  export (root PR) in the same session.
- Every archived or trashed issue is exported whatever its state. `--rescue-trash` restores an exported trashed issue and archives it (Linear may report the new state a few seconds late; re-run to confirm).
- The key is read from Secrets Manager `aa-ecosys/ops/linear-api-key` (acc2) into memory only.
  `LINEAR_API_KEY` in the environment overrides it.
- gitleaks gate (S276): the export file of every issue in the run (changed or not) and the index are scanned with
  gitleaks and the root `.gitleaks.toml` before it reports success or archives anything, so the session-close root
  PR does not go red on the secret scan. Unchanged files are scanned too: a re-run after a red or unscanned run
  must not pass on files it did not rewrite (the full export scans in a few seconds). The binary
  is `GITLEAKS_BIN=<path>` or `gitleaks` on PATH (CI pin v8.30.1). Missing binary: exit 2 (files written, not
  scanned, nothing archived); a finding: exit 3 with file, line and rule (values redacted). `--no-gitleaks` skips
  the scan on purpose (scan before committing then).
- One rewrite of Linear text: a secret label with a colon before a backticked secret NAME ("Secrets" +
  ": `<app>/<env>/<name>`", path-shaped and lower-case like every ecosystem secret name) is exported without the
  colon ("Secrets — `<app>/<env>/<name>`"); the colon is what the generic-api-key rule reads as an assignment.
  Stripping the backticks would not help (the rule still fires) and on a name list makes it worse. Any other
  backticked token after a secret label may be a pasted value and is left as written, so the gate still flags it.
- Masking (S288, AA-1185): a personal company address becomes `r***@adventure.asia`, and everything the root docs
  lint `resource-ids --mode error` fails on is masked in the issue files and the index: account IDs (`{acc2}` when
  `AWS_ACCOUNT_ALIASES="acc2=<id>,..."` is set, else `{aws-account}`), the account of an ARN, VPC / load balancer /
  user-pool ids, API Gateway hosts and addresses outside the company and test domains (`{outside-mailbox}`).

Issue size rule (S245): one Linear issue = one deliverable slice (about one PR or a small PR group); the
detailed task list lives in local plans (`docs/backlog/tracker/plan.json`, wave files).

## Tracker sync (`plan_sync.py`, S263)

`python3 tools/linear/plan_sync.py` pulls the Linear-owned fields (open issue set, title, status, priority,
project, due) into `docs/backlog/tracker/plan.json`, one way; dry run by default, `--write` to save, `--check`
exits 1 on drift, `--validate` is offline. Field ownership, conflict rules and when to run it:
`docs/backlog/tracker/README.md`. Tests: `python3 -m unittest discover -s tools/linear -p 'test_*.py'`.

`linear_api.py` holds the shared key lookup and GraphQL call used by both scripts.

`bot_pr_checks.py` is the merge gate of the optional Plan sync bot PR (`.github/workflows/plan-sync.yml`): it reads
the PR head's check runs and says whether the named root checks (Docs lint, gitleaks) passed.
