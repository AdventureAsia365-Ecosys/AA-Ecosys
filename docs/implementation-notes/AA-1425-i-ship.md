# AA-1425 slice I (S314) — safer ship: credential wait, MERGED from the exit line, PIPE-2, restack, deploy coverage

Lane l15-process-slice-i-root, PR 3 of 3 (metrics + memory cap; lane tiers; this one).

## Decisions

- **(a) Credential wait.** `ship_common.credential_failure` recognises the AWS CLI and `as-app.sh` texts of a failed
  sign-in (expired SSO token, refresh failed, expired security token, no credentials, "as-app: cannot read ... (session
  over?"). The wave catches such a ShipError around one PR attempt (`Wave._merge_once`) or an apply (the apply tool now
  puts its error text in `report["error"]`), waits with `ship_common.wait_for_credentials` (one waiter at a time,
  `sts_expiry` every `--cred-wait-interval` s, at most `--cred-wait` min, default 30, 0 = old behaviour) and retries
  once. Only a credential text triggers it: other failures never call AWS for a probe.
- **(b) MERGED only from the exit line.** `ship_status.py` marks a PR merged only when its log has the wave's final
  `{"exit": N}` line; otherwise `merged?`. A wave is clean only with `{"exit": 0}` (a SUMMARY without the exit line is
  no longer clean). Per-PR `ok` lines of a wave that exits non-zero stay `merged` (that exit is about another PR).
- **(b) PIPE-2.** `aa_shell_guard.check(..., background=True)` (main reads `tool_input.run_in_background`) refuses a
  background command whose exit code is not the ship step's: piped into tail / head / tee without pipefail, or followed
  by `;`, a newline or `||` (an `&&`-only chain keeps the step's failure). `rc=$?` after the step with a later
  `exit $rc` passes. Foreground commands are left to PIPE-1 (the output shows the exit line).
- **(c) Restack.** `update_stacked_branch(..., stacked_on=[...], stack_only=...)`: for each same-repo dependency PR
  that GitHub squash-merged (state MERGED, mergeCommit S) and whose last head is an ancestor of this branch, the merge
  becomes `merge S^`, `merge -s ours S`, `merge origin/<default>` (`restack_steps`). The ancestor check keeps `-s ours`
  from dropping commits of S the branch lacks; then the plain merge runs as before. `Wave.stack_deps` passes the
  same-repo `@after=` PRs and the PRs applying the migrations the item waits for; a PR held only by `@after=` PRs is
  touched only for a real restack (`stack_only`).
- **(d) Deploy coverage.** `ship_deploy.DEPLOY_REPOS` (CIS, Booking, Partner, TripPlanner, Website) and `NOT_SHIPPED`;
  `push_trigger` reads whether a workflow runs on a push to main and its paths. `test_ship_deploy.py` fails when a
  `deploy*.yml` on a push to main is not in SERVICES / NOT_SHIPPED, or a SERVICES workflow is gone. CI (Docs lint, "Ship
  tools tests") makes shallow sparse clones of the five repos (only `.github/workflows`, ~10 s, public) and passes
  `AA_DEPLOY_WORKFLOWS_CLONES`; a failed clone fails the step. The check found the Website deploy missing: added as
  Service `AA-Website/site` (no health commit, paths `**`), so a wave with a Website PR waits for its deploy run.

## Changed

- `tools/github/ship_common.py` (credential_failure, wait_for_credentials), the wave tool (cred wait, `--cred-wait`,
  restack, SUMMARY lines), the apply tool (`report["error"]`), `tools/github/ship_status.py`, `tools/github/ship_deploy.py`.
- `.claude/hooks/aa_shell_guard.py` PIPE-2 + `.claude/hooks/test_aa_shell_guard_s314.py`.
- Tests: `tools/github/test_ship_wave.py` (restack on a temp repo: plain merge conflicts, restack merges cleanly and
  pushes without force, no restack when the parent has commits the branch lacks; credential wait),
  `tools/github/test_ship_status.py`, `tools/github/test_ship_deploy.py`.
- `.github/workflows/docs-lint.yml` (clones for the deploy coverage test).
- Docs: `tools/github/README.md`, `skill/aa-ship/references/merge-trains.md`, `skill/aa-lessons/guards.md`.

## Tradeoffs

- `--cred-wait` / `--cred-wait-interval` are CLI flags with defaults, like `--wait-idle` and `--job-wait`: the root ship
  tools have no admin-editable settings store (follow-up if one is added).
- A retried PR after a credential failure in its restack push may leave the first temporary worktree behind (kept on
  purpose after a failed push); it is printed and `wt_clean.py` removes it.
- PIPE-2 replay on the transcripts: of 2,266 distinct background commands, 1,382 would now be refused, nearly all
  `ship_* ... 2>&1 | tail -N`. That is the pattern the issue names; the fix text gives the log-file form.

## Should know

- The orchestrator's background ship command becomes `python3 tools/github/ship_wave.py ... > .tmp-session/S<nnn>/ship-<name>.log 2>&1`
  (nothing after it), then `python3 tools/github/ship_status.py`.
- No test needed for the docs-only lines; the CI clone step is covered by the CI run of this PR itself.
