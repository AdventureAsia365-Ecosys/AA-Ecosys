# DRL-03 Run DB Migrate (S310, 10/12/2026) — AA-1272

Drill steps: [core runbook drills, DRL-03](../../ops/drills/core-runbook-drills.md#drl-03-run-db-migrate). Runbook
under test: [DB Migrate](../../ops/runbooks/db-migrate.md). Run by the orchestrating agent (Claude Code); every
dispatch went through the GitHub App `aa-agent` (`tools/github/as-app.sh`), as the agent's own GitHub token is
read-only since S310.

| Step | Time (UTC) | Command as run | Output in short | Result |
|---|---|---|---|---|
| 1 No run in progress, newest Booking file | 06:03:37 | `gh auth status`; `gh run list ... --workflow db-migrate.yml -L 3`; `gh api ".../contents/db/migrations/booking?ref=main" ...` | logged in; the 3 newest runs `completed success`; newest file `093_workqueue_settings.sql` | pass |
| 2 Check that file | 06:03:50 → 06:05:52 | DB Migrate `mode=check migration=booking/093_workqueue_settings.sql` (run 48484336578) | green; `ran as: bk_owner`, `latest_registered_same_owner=bk-093`, applied 2026-12-08; idle lines for `booking.job`, `crm.job`, `shared.job`, `tripplanner.job` (running 0, queued 0) and `shared.rerun_wave open=0` | pass |
| 3 Read-only smoke script as the master | 06:06 → 06:08:28 | DB Migrate `mode=run-script script=db/scripts/session_info.py` (run 48484660223) | green; `MIGRATE master login: aa_cis_admin (in-task RDS-managed secret of aa-cis-dev-db)`; `session_user=aa_cis_admin`, `application_name=db-migrate`, `lock_timeout=5s`, `statement_timeout=15min` | pass |
| 4 The write step (DRL-05 steps 3 and 4) | 06:08:55 → 06:13:33 | set-password run 48485040282, then `check` run 48485355545 | both green; see [DRL-05](drl-05-secret-rotation.md) | pass |

Result: **pass**. The `check`, the master path of `run-script` and the `set-password` write all work after the
AA-1182 change to the RDS-managed master secret.
