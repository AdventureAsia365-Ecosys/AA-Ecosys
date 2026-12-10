# DRL-01 Roll back an ECS service (S310, 10/12/2026) — AA-1272

Drill steps: [core runbook drills, DRL-01](../../ops/drills/core-runbook-drills.md#drl-01-roll-back-an-ecs-service).
Runbook under test: [rollback-ecs](../../ops/runbooks/rollback-ecs.md). Target: `aa-booking-dev-admin` (Booking staff
admin frontend, no job table). Run by the orchestrating agent (Claude Code); no deploy or Migration Apply was running.

| Step | Time (UTC) | Command as run | Output in short | Result |
|---|---|---|---|---|
| 1 Account and running build | 03:33:18 | `aws sts get-caller-identity --profile aa365-sso`; `bash tools/ops/ecs_rollback.sh aa-booking-dev-admin --list`; `curl -s https://booking.lumiguides.it.com/api/healthz` | acc2; running `:155`, health `sha` `bfe1c83f` (one deployment, COMPLETED) | pass |
| 2 Dry run to the previous build | 03:33 | `bash tools/ops/ecs_rollback.sh aa-booking-dev-admin --previous` | target `:154` image `af068d13`, image in ECR, way back `:155`, `DRY RUN: nothing changed` | pass |
| 3 Roll back | 03:35:00 → 03:38:18 | `bash tools/ops/ecs_rollback.sh aa-booking-dev-admin --previous --apply` | `stable: :154 COMPLETED after 174 s`; health `sha` `af068d13`; `DONE ... in 174 s` | pass (174 s, target 600 s) |
| 4 Forward again | 03:38:18 → 03:41:20 | `bash tools/ops/ecs_rollback.sh aa-booking-dev-admin --to 155 --apply`; `aws ecs describe-services ... --query "services[0].[taskDefinition,deployments[0].rolloutState,length(deployments)]"` | `stable: :155 COMPLETED after 156 s`; describe `:155 COMPLETED 1`; health `sha` `bfe1c83f` | pass (156 s) |

Result: **pass**. Back in 174 s, forward in 156 s (target 10 minutes each). The service ended on the revision and SHA of
step 1. Finding: none; the `--list` output shows the newest revisions it keeps in ECR (the running one is read from
the service, as the runbook says).
