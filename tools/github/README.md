# GitHub ship tools

Orchestrator helpers for pushing, merging and migrating across the AA_Ecosys repos. Every write to GitHub goes
through the org App `aa-agent` (`as-app.sh`, ADR 0011), which reads its key from Secrets Manager: a live session for
the acc2 profile is needed. That profile is `aa365-sso` (Identity Center, permission set AA-Admin, AA-1004 S305; renew
with `aws sso login --sso-session aa-mgmt-sso --no-browser`, about 8 h, no MFA prompt). `AA_AWS_PROFILE` switches every
root tool at once (for example `AA_AWS_PROFILE=aa365-admin`, the MFA IAM-user profile, renewed with
`aws sts get-caller-identity --profile aa365-admin`); `ECSX_PROFILE` and `AWS_PROFILE_LINEAR` still win for their
tools. Orchestrator
only: these tools push, merge and dispatch inside their own subprocesses, where the subagent guardrail hook cannot see
the command, so `.claude/hooks/subagent-guardrails.sh` refuses any subagent Bash command that names one of them
(`ship_merge/train/copy_apply/open_prs/wave.py`, `mergeq.sh`, `dbmig.sh`, `train-lib.sh`, `as-app.sh`; the `test_ship_*.py`
tests stay open; red-team cases in `.claude/hooks/test_subagent_guardrails.sh`). The process these
tools serve, and when to use each: skill `aa-ship` (§1 "Cách merge", `references/merge-trains.md`).

| Tool | What it does |
|---|---|
| `as-app.sh [--repos a,b] -- <cmd>` | runs one command with an `aa-agent` installation token; git inside it ignores every configured credential helper and uses that token (AA-1425) |
| `mergeq.sh <Repo> <pr> [--dequeue]` | merge-queue enqueue and wait (CIS, Booking, Partner); used by `ship_merge.py` |
| `ship_merge.py <targets>` | gate + merge one or more PRs (below) |
| `ship_wave.py <targets>` | a whole wave: independent PRs in parallel, migration chains in order, one deploy wait per app (below) |
| `ship_train.py <Repo> <worktree> <branch>:<pr>[:<own>] ...` | stacked branches, bottom first (below) |
| `ship_copy_apply.py <owner> <NNN>` | Infra copy PR + DB Migrate on that file + readiness (below) |
| `dbmig.sh <owner>/<file or NNN> <check or apply>` | DB Migrate on a file already on Infra main (`ship_copy_apply.py --no-copy`) |
| `ship_open_prs.py <journal or wf_ id>` | push lane branches and open their PRs from a workflow journal (below) |
| `migration_only.py` | library (GRD-18): the migration-only PR check `ship_open_prs.py` runs before any push (repo migration preflight with the pinned Infra tools, optional classify replay, refusal of an expand file or a settings seed); tests `test_migration_only.py` |
| `post_agent_review.py <Repo>#<pr> --review <wf_ id, journal or JSON>` | run under `as-app.sh`: posts the lane's independent agent review onto the PR as a comment review (below) |
| `change_control.py` + `change_control.json` | library: the human-approval rule for risky PRs in the merge gate, OFF today (below) |
| `lane_worktrees.py` | library (S309 T2): finds the lane worktree of a merged PR and removes it when it is clean, its HEAD is the merged head and no UAT take waits; used by the wave tool after each merge and by `tools/github/wt_clean.py` |
| `wt_clean.py` | root only (S309 T2): lists every worktree under `.tmp-session/wt/` of the root and child clones with its PR state (read-only `gh pr list --head <branch> --state all`) and removes, with `--apply`, the ones whose PR is MERGED (none open), whose HEAD is the merged head, with an empty `git status` and no UAT take waiting (`git worktree remove`, no `--force`, then `git worktree prune`; branches kept). Dry run by default; `--repo <alias>`, `--json`. Rules: `tools/github/lane_worktrees.py` (the wave tool runs the same check after each merge). Exit 0 done, 1 a removal failed, 2 usage / unreadable clone. |
| `test_wt_clean.py` | Its unit tests (temporary git repo: dry run lists, `--apply` removes only the merged clean worktree). |
| `ship_deploy.py` | library, read-only: deployed services per repo (deploy workflow push paths + health URL) and the ECS exec guard used by `ship_merge.py` / `ship_wave.py` (below) |
| `ship_fresh.py` | library (GRD-25, S316): the gate of `ship_merge.py` (and so every PR of `ship_wave.py`) asks it first whether a migration file, the schema reference or the ERD pages merged on the default branch after the PR's last CI (oldest latest pull_request run on its head, GitHub compare API); when one did, the default branch is merged into the branch (no rebase, no force, pre-push hook) and the new head is gated. Test: `test_ship_fresh.py`. GRD-28 (S317 Booking #510): `stale_since_ci` also lets the wave preflight pass a PR whose only red checks are migration preflight / integration ones when a dependency merged after its last CI (its gate merges the base in). |
| `train-lib.sh` | shell functions for a background train; `waitdeploy` waits for a `git_sha` on a health endpoint |
| `guard_runs.py [--json] [--no-red-lines]` | session start, read-only: the latest scheduled run of every workflow in the 6 repos, red first; a red one that a later green dispatch / push run on the default branch fixed reads "superseded" and is not red; then the `start_red.py` lines |
| `ship_status.py [--since <iso>] [--logs <files or dir>] [--section ...] [--json]` | AA-1425 G, read-only: one call for the ship state, at most ~40 lines: every wave log (SUMMARY: merged / refused / skipped / held + reason, applies, first-pass rate; a log with no SUMMARY yet: the newest line per PR, RUNNING when a wave process writes it), running wave processes, open PRs per repo (human / bot, CI red / pending / green) and the default-branch CI, the 8 ECS services (rollout, revision, image tag) and the health git_sha per app vs the image (below) |
| `ci_watch.py <target>... [--max-minutes N] [--settle S]` | AA-1420, read-only: watches CI and deploy runs so the orchestrator can start it with Bash `run_in_background` and work on something else. Targets: `cis#12` (every check of a PR), `run:cis:<id>` (`gh run watch`), `commit:cis:<sha>` (every run on a commit, then a settle wait for runs started by `workflow_run`, such as Deploy Dev), `main:cis` (the newest default-branch commit). Prints one GREEN / RED / WAIT / SUPERSEDED line per target (SUPERSEDED: a newer run replaced a `run:` target, no verdict); under a red run target also the tail of each failed job's log (job-log API), "runner lost, no test failed: requeue" for a pytest log cut off mid-run (never for a gate that failed after pytest passed, an F or E in the progress dots, or a job or step time limit, which is read from the annotations and named as a real red), and the org Actions policy hint for a `startup_failure` on `pull_request_target` (AA-1425); exit 0 green, 1 red, 3 still pending at the limit or superseded, 2 read error |
| `start_red.py [--json] [--only <checks>]` | session start, read-only (AA-1270): RED lines for measured-but-unhandled signals: CloudWatch alarm in ALARM > 24 h (aws, profile `AA_AWS_PROFILE` / `aa365-sso`), a workflow red on a default branch > 12 h, a cron whose last scheduled run is older than its period + 24 h or that never fired, a new workflow with no run of any event 3 days after it was added (AA-1425), a migration merged on its owner's main > 12 h ago and not applied (information only while the `bot/db-schema-reference` PR is open), Infra Terraform Drift not empty or growing, schema drift open findings growing over 7 days, RLS catalogue violations, dirty / off-branch / ahead main checkouts, Delivery metrics data age (> 12 h). Each threshold is a flag; an unreadable source prints `???` |
| `ci_hygiene.py [--json] [--clean]` | session start: Actions cache usage vs the 10 GB cap per repo, stale pull request / merge-queue caches (`--clean` deletes only those), uncached external downloads in workflows (WL5), artifact retention (WL7, warn), repo-level Actions secrets no workflow references and deploy secrets outside an environment (warn, AA-1425; needs a login that may list secrets), public org repositories not in the known list; read-only without `--clean`. `--retention-scan <checkout>` prints WL7 warnings for one checkout (root Workflow Lint) |
| `pin_freshness.py [--json]` | read-only: self-managed pins (release-bin and lychee `pins.txt`, spaCy wheel URL, ghcr image tags) of the six repos vs the newest GitHub release |
| `hygiene_issues.py sync --kind hygiene\|pins --report <json> [--apply]` | turns a `ci_hygiene.py` / `pin_freshness.py` report into one root issue per finding type (open, update, close); plan only without `--apply`. `read-failures --kind ... --report <json>` lists the failed reads (exit 3 when there is one). Run by the CI hygiene workflow |
| `root_pin.py set <sha> --repo-dir <child> ... [--commit --refs AA-n]` / `check --repo-dir <child> ...` | the AA-Ecosys pin of the app repos' `change-guard.yml` + `spec-trace.yml` (three references, moved together): `set` rewrites them to one root commit and refuses one that is not on `origin/master` (a root PR head never reaches master: squash merge); `check` refuses differing or off-master pins. Run after the root PR merged, before the child PRs are pushed |

All Python tools are stdlib only, print no token, key or credential, and warn when the acc2 session is over; only
the `Expiration` field of `aws configure export-credentials` is read. For the MFA profile (`aa365-admin`) that is the
session end, so the tools also warn when it ends within 30 minutes (train: 60). For an SSO profile it is only the end
of the current 1 h role credentials, which the CLI renews from the sign-in, so there is no minutes warning (AA-1420,
S313: it fired every hour; the CLI's sign-in cache holds only the 1 h access-token end too and is not read). The
warning names the renew command for the profile kind (`aws sso login ...` or `aws sts get-caller-identity ...`).
`python3 tools/github/ship_common.py mfa [profile]` prints the session line (SSO: live or not; MFA: end and minutes
left). Run them from the main checkout: `python3 tools/github/<tool>.py --help`.

## ship_merge.py

`python3 tools/github/ship_merge.py 'AA-CIS-App 1230' AA-CIS-Infra#585 root#438 tp#208`

- Waits for the PR's checks and merges only when **every** check is green (success, neutral or skipped), required or
  not. S263: CIS #1225 went through the merge queue with a red non-required "Migration preflight".
- A green read is confirmed: checks of `needs:` jobs and `workflow_run` workflows are created late, so the gate reads
  again 25 s later, needs the same set of checks still green, and needs every workflow run on the head commit
  (`gh run list --commit <head>`, latest run per workflow and event) finished and green.
- Refuses a draft PR, a PR whose base is not the default branch, a DIRTY PR, and a PR that deletes files (a squash
  from a stale base shows up as deletions) unless that PR allows it. Per PR (S309 T9):
  `'root#1206@allow-deletes=skill/kiro-delegate/**,.kiro/agents/kiro-reviewer.json'` accepts exactly the listed files
  (an exact path, or a glob: `*` inside one folder, `**` across folders; a deleted file no entry matches still refuses
  the PR and is named); bare `'cis#1867@allow-deletes'` accepts any deletion of that PR only. The run-wide
  `--allow-deletes` (every PR) stays for compatibility; the suffix goes on a `<Repo>#<pr>` target, not on the number
  of a loose pair.
- CIS, Booking and Partner merge through the queue (`mergeq.sh`, one worker per PR in parallel); TripPlanner, Infra
  and the root repo squash with `--match-head-commit` (the head that was gated), one PR per repo at a time.
- `--check-only` gates and reports; `--serial` keeps the given order and stops at the first failure.
- Exit 0 merged, 3 a red check (or none reported), 4 refused or merge failed, 5 still pending at `--timeout`.
- The gate does not read job tables or waves: `aa-ship` §2 still comes first for backend merges.
- ECS exec guard (AA-1048): after the gate and before the merge call, an AA-CIS-App PR whose diff touches the
  api/worker deploy paths (`api/**`, `shared/**`, `services/**`, `worker/**`, `Dockerfile`, `requirements.txt`, minus
  `api/version.py` and `api/migrations/**`) is refused (exit 4) while a `tools/ecs/ecsx.sh` S3-mode script runs in
  `aa-cis-dev-api` / `-worker`: a heartbeat `scripts/out/<run id>.txt.running` on the scripts bucket younger than 120 s
  with no `.done` (the same rule as the CIS deploy gate, `shared/jobs/exec_heartbeat.py`). The refusal names the run id.
  The read is one `aws s3api list-objects-v2` (profile `ECSX_PROFILE`, else `AA_AWS_PROFILE`, else `aa365-sso`; bucket
  `ECSX_BUCKET`, else the default in `tools/ecs/ecsx.sh`); an unreadable listing (session over) refuses too. `--allow-running-exec` merges
  anyway: the tech lead's call, printed as a WARN line and appended to `.tmp-session/ship-overrides.jsonl`; the CIS
  deploy guard still blocks the roll until the script ends or is overridden in Deploy Dev. Gap: Booking and CRM runs use
  the ecsx local mode (output in the container's `/tmp`, nothing outside), so no tool can see them and they are not
  guarded; finish such a run before shipping that repo's backend.
- AA-1024: `as-app.sh` refuses `gh pr merge` unless this gate passed (it sets `AA_SHIP_GATED`; `--disable-auto` stays
  open), and the same merge through the API: `gh api` with a writing method on `pulls/<n>/merge`, or `gh api graphql`
  with `mergePullRequest` / `enqueuePullRequest` (also from a `-F query=@file` / `--input` body; a GET of the merge
  endpoint and `dequeuePullRequest` stay open). The Claude hook `.claude/hooks/aa_shell_guard.py` (SHIP-1) refuses the
  same API forms, a raw `gh pr merge`, `mergeq.sh` run by
  hand, `ship_merge.py` in a shell loop or twice in one command, and running a hand-written `.tmp-session` script that
  merges. `mergeq.sh` exits 4 at once when the PR turns DIRTY while it waits.

## Change control and agent reviews (AA-1162)

Tech lead decision D4 (S286): risky PRs need the tech lead's approval from the first pilot with real data; until then
the independent agent review of a risky PR is recorded on the PR itself. Trigger and process: skill `aa-ship` §1.

- `post_agent_review.py`: `tools/github/as-app.sh --repos AA-Booking -- python3 tools/github/post_agent_review.py
  booking#240 --review wf_324cb059-50b --lenses "correctness + spec fit,security + data safety,settings"`. Input: a
  lane workflow run id or its `journal.jsonl` (the results of the `review:<lane>:<i>` agents in lens order, and whether a
  fix pass ran), or a JSON file with the lane result, its `reviews[]` or one review. Posts a review with event
  `COMMENT` on the PR head (the App authored the PR, so GitHub refuses `APPROVE` / `REQUEST_CHANGES` from it); the
  first line is `Agent review: approve | request changes | blocking` (blocking = a blocking finding; request changes =
  a major finding or a reviewer verdict `changes`; `fixed, re-review pending` when a fix pass ran after a non-approve
  review, with the pre-fix verdict on the next line), then lenses, finding counts and table, reviewer run id and the
  reviewed head. A hidden marker `<!-- aa-agent-review head=<sha> -->` makes it idempotent: the same head updates
  the review (`PUT .../reviews/<id>`), a new head adds one. Refuses without `GH_TOKEN` (a run outside `as-app.sh` would
  post as the logged-in person), on a PR that is not open, and when `--head` differs from the PR head. `--dry-run`
  prints the body. Every reviewer-written cell is redacted first (account IDs, ARNs, network IDs, e-mails, access
  keys and tokens), since the PRs are public. Exit 0 posted / updated, 2 input or gh error, 4 refused.
- `change_control.json` (switch `require_human_approval_for_risky`, **false today**) is read by
  `ship_merge.merge_one`, so by `ship_merge.py`, `ship_wave.py`, `ship_train.py` and `ship_copy_apply.py`. OFF: no
  extra read, no refusal. ON: after the check gate and before the merge call, a risky PR (label in `risky_labels`, or
  a changed file outside `ignore_paths` matching `risky_paths`, a renamed file counted by its old path too; the merge
  tools in `tools/github` and `tools/workflows` are risky paths; authors in `exempt_authors` are never risky) is
  refused (exit 4, `--check-only` included) unless a human reviewer (GitHub user type `User`, not the PR author, in
  `approvers`, with repo access: `author_association` OWNER, MEMBER or COLLABORATOR) has `APPROVED` the gated head as
  their latest decisive review, and no such reviewer's latest decisive review is `CHANGES_REQUESTED` (a stranger's
  review on the public repo neither approves nor blocks). ON with an empty `approvers` list refuses (exit 2). The agent's comment review never counts. No command-line override:
  the switch changes only through a root PR, and while ON that PR is itself risky. An unreadable config refuses.

## ship_wave.py

`python3 tools/github/ship_wave.py cis#1350 'cis#1349>apply:cis/383,cis/384' 'cis#1351@after=cis/384' root#601 --wait-deploy`

- One call per wave (lessons S257, S271: a hand-written script that waited for each PR and its deploy before the next
  took ~4 h for 7 PRs instead of ~1 h). Every PR without `@after=` is gated and merged at once by `ship_merge.merge_one`,
  one worker per PR (non-queue repos: one squash at a time per repo).
- Preflight (AA-1287; S310 first-pass ship 4/9): before any gate, a `PREFLIGHT` block reads the acc2 session end (as
  `ship_common.sts_expiry`: expiry fields only), `MemAvailable` of `/proc/meminfo` and the checks of every PR the wave
  gates at once. It refuses the wave (exit 4, nothing merged, locks released) when the session ends within
  `--min-session-minutes` (60), when free memory is under `--min-mem-gib` (4), or when such a PR already has a red
  check (pending checks are fine: the gate waits). A held `@after=` PR is not read (its checks run again after its
  dependency). `--override-preflight '<reason>'` starts the wave anyway: each problem is printed with the reason, the
  SUMMARY says `preflight OVERRIDDEN (<reason>)`, and a JSON line goes to `.tmp-session/ship-overrides.jsonl`. The
  limits are flags (orchestrator tooling has no admin settings store). `--check-only` and `--dry-run` skip it.
- First-pass ship rate (AA-1287): the SUMMARY ends with `first-pass ship rate: <n>/<m> (<p>%)`: the PRs this run
  merged on their first queue attempt, with no merge-main push and no re-run of red checks, over the PRs it had to
  ship; each other PR is listed with why (not merged and its exit, merge of main pushed, red checks re-run). PRs merged
  before the run (a resumed wave) are listed as not counted.
- `>apply:<owner>/<NNN>[,...]` marks a migration-only PR: after it merges, its migrations go onto Dev through
  `ship_copy_apply.py`, one owner's numbers in order as one batch. `@after=<owner>/<NNN>` holds a code PR until those
  are registered; a hold on a migration nothing in the wave applies must already be registered on Dev (else exit 2).
- Stacked code branch (AA-1084): once its migrations are applied and before its gate, a held `@after=` PR whose head
  still changes a `migrations/*.sql` the default branch already has gets `git merge --no-edit origin/<default>` (no
  rebase, no force) in its clean lane worktree or a temporary one under `.tmp-session/wt/`, the CIS
  `scripts/pre-push.sh --integration` run when the repo has it, and a push through `as-app.sh` with the repo's pre-push
  hook (as `ship_open_prs.py`; GRD-19: the hook runs in its fast mode, an inherited `AA_PREPUSH=full` dropped, and the
  push waits the repo's `PUSH_CEILING`); the new head is gated. A conflict, a migration still differing from main, a failed
  integration run or a refused push stops that PR (exit 4) and keeps the merge for a hand fix. `--check-only` never
  touches a branch.
- Restack (AA-1425 slice I, S314): a held PR whose branch is stacked on a PR of the same repo it waits for (a
  `>apply:` PR or `@after=<Repo>#<pr>`) that GitHub squash-merged as S gets `git merge S^`, `git merge -s ours S`, then
  `git merge origin/<default>` instead of the plain merge (which replays S's change against the branch's own copy and
  conflicts where a later commit touched the same lines). Only when S's last head is in the branch (else `-s ours`
  would drop S's later commits: the plain merge runs and a conflict stops the PR). A PR held only by `@after=` PRs of
  the same repo that is not stacked on a squashed one is gated as is.
- AWS credentials (AA-1425 slice I): a PR or apply that failed because the AWS credentials failed
  (`ship_common.credential_failure`: the acc2 sign-in ended, `as-app.sh` could not read the App key) prints a `WAIT`
  line with the tech lead's renew command, checks the CLI credentials every minute for up to `--cred-wait` minutes
  (default 30; 0 = fail at once) and retries that PR or apply once when they work again. The SUMMARY lists each wait.
- Background runs (PIPE-2, `.claude/hooks/aa_shell_guard.py`): run the wave as the whole background command with its
  output in `.tmp-session/S<nnn>/ship-<name>.log`; a `| tail`, `; tail` or `|| ...` after it makes the task's exit
  code another command's and is refused. Read the log with `ship_status.py`.
- `@after=<Repo>#<pr>[,...]` (S282: Partner #325 / root #832) holds a PR until that PR has merged, for an app PR whose
  "Vendored CIS copies" check reads root master: `ship_wave.py root#832 'crm#325@after=root#832'`. Once the root PR
  merged, the latest red run per workflow on the app PR head is re-run once (`gh run rerun <id> --failed` through
  `as-app.sh`; a refused re-run is a warning naming the hand command) and the PR is gated. A PR named there but not in
  the wave must already be merged (else exit 2); migrations and PRs mix (`@after=cis/384,root#832`); a PR waiting for
  itself or a circle (also through a migration a PR applies) is refused at parse time. `--help` lists every form.
- One run per PR at a time (S285: two runs on Partner #357 broke its merge push): each run takes an `flock` per PR
  under `.tmp-session/ship-locks/<Repo>-<n>.lock` and refuses the whole wave (exit 4) while another run holds one,
  naming its pid, start time and command. The lock dies with the process (even killed), so no stale lock is left.
  `--dry-run` and `--check-only` take none.
- A failure stops only what depends on it (a red migration PR skips its held PRs; independent PRs go on).
- `<Repo>#<pr>@allow-deletes[=<path>,...]` (S309 T9): the deletion allowance of the merge gate above, for that PR
  only; mixes with `>apply:` / `@after=` (`'cis#1351@after=cis/384@allow-deletes=api/old.py'`). The plan prints it.
- Lane worktree cleanup (S309 T2): after the merges (and the deploy wait), the lane worktree of each merged PR
  (`.tmp-session/wt/<session>-<key>-*` with the PR's head branch checked out) is removed with `git worktree remove`
  (no `--force`) when `git status` is empty (untracked files count), no merge / rebase is in progress, its HEAD is the
  merged head (or an ancestor) and no PASS UAT take waits for its upload (`tools/uat/check_takes_uploaded.py`). Each
  removal or kept worktree is printed with the reason; the branch is kept. `--keep-worktrees` skips it, `--check-only`
  never removes. Earlier waves: `python3 tools/github/wt_clean.py` (dry run) / `--apply`.
- `--wait-deploy` waits once per deployed service at the end, until its health commit contains every merge of the wave
  that touched it (GitHub compare). Which services a merge deploys comes from the PR's files and the deploy workflows'
  `on.push.paths`, mirrored in `ship_deploy.SERVICES` (AA-1048; S281 Partner #323, web only, timed out on the CRM API
  health while the web already served the merge):

  | Repo | Service | Deploy workflow | Health read |
  |---|---|---|---|
  | AA-CIS-App | api + worker | `deploy-dev.yml` | `https://api-cis.lumiguides.it.com/health/ready` `git_sha` |
  | AA-CIS-App | admin | `deploy-admin-dev.yml` | `https://aa-cis.lumiguides.it.com/api/healthz` `sha` |
  | AA-Booking | api | `deploy-dev.yml` | `https://api-booking.lumiguides.it.com/booking/health` `git_sha` |
  | AA-Booking | admin | `deploy-admin-dev.yml` | `https://booking.lumiguides.it.com/api/healthz` `sha` |
  | AA-Partner | api | `deploy-dev.yml` | `https://partner-dev.lumiguides.it.com/crm/health` `git_sha` |
  | AA-Partner | web | `deploy-web-dev.yml` | `https://portal.lumiguides.it.com/healthz` `git_sha` |
  | AA-TripPlanner-Web | web | `deploy-web-dev.yml` | `https://tripplanner.lumiguides.it.com/api/health` |
  | AA-TripPlanner-Web | lambdas | `deploy-lambdas.yml` | none: the deploy run of the merge must conclude success |
  | AA-Website | site | `deploy.yml` (every push, no paths filter) | none: the deploy run of the merge must conclude success |

  A PR that touches no deploy path (docs, tests, a migration file alone) prints "no deploy expected"; an unreadable
  file list waits on every service of its repo. `test_ship_deploy.py` compares the paths with `origin/main` of the
  local app clones, so a changed workflow filter turns that test red; in CI (AA-1425 slice I) it reads shallow sparse
  clones of each repo's main and also fails when a deploy workflow (`deploy*.yml` on a push to main) of
  `ship_deploy.DEPLOY_REPOS` is not a `SERVICES` entry (or a `NOT_SHIPPED` reason). A timeout names the service, its URL and its
  workflow. A new health commit is not yet a good deploy (S300: Partner `deploy-web-dev.yml` put the merge on ECS,
  then its Studio UI smoke failed and the run rolled the web back after the wave had printed "live"): once the health
  serves the merges, the tool waits (same `--deploy-timeout`) for that workflow's run on the default branch for the
  served commit (or the newest wave merge) to finish, then reads the health again. A failed or cancelled run, or a
  health gone back to an older commit, is exit 6 naming the run URL; a run still going at the timeout is exit 5; no
  such run (a deploy that is not a GitHub workflow) keeps the health-only check with a WARN.
  `--dry-run` prints the plan; `--check-only` gates and merges nothing.
- `--allow-running-exec`: the ECS exec guard of `ship_merge.py` (above) runs for every CIS api/worker PR of the wave;
  a refused PR stops alone (exit 4), the rest of the wave goes on.
- Busy job tables (S281): a contract apply refused because a job table is busy or a rerun wave is open (DM-11.4; a tour
  trash / restore / Master activation queues a platform `recompute` of 16-52 min) is a hold, not a failure. The tool
  cannot read the job tables (no AWS), so it reads the refusal: `<owner>/<NNN>: apply held: job tables busy (<table:
  kinds>)`; that migration, the owner's higher ones and the `@after=` PRs on them are held, the rest of the wave goes
  on, and the run ends with exit 7 and a `RESUME` line (run the same command again once idle: merged PRs and
  registered migrations are skipped). `--wait-idle N` re-dispatches a held apply up to N times, 5 minutes apart. The
  plan prints the rule when the wave applies migrations. Run migration waves before a tour lifecycle drill.
- Exit 0 all merged/applied/deployed, 2 usage or unapplied hold, 3 red check, 4 refused / merge or apply failed /
  skipped, 5 timeout, 7 held only (busy job tables; any real failure 1-5 wins over 7).

## ship_status.py

`python3 tools/github/ship_status.py` (AA-1425 G, code-mode candidate 6 of `docs/audits/2026-12-15-S313-code-mode/`)
replaces the 10-20 calls the orchestrator made to follow a wave (`tail` of each log, `ps`, `gh pr list` / `gh pr checks`
per repo, `aws ecs describe-services`, a curl per health endpoint) with one read-only call.

- Logs: `ship-*.log` of the newest `.tmp-session/S<nnn>/` folder, or `--logs <files or folders>`; `--since <iso>` keeps
  the ones written since then. Clean waves older than the newest three fold into one line; a refused, skipped or held
  PR, an apply not applied and a usage `ERROR` get their own line with the reason.
- A log with no SUMMARY is RUNNING when a wave process's stdout is that file (`/proc/<pid>/fd/1`), else `ENDED?`.
- MERGED only from the exit line (AA-1425 slice I): a PR counts as merged only in a log that ends with the wave's
  `{"exit": N}` line, and a wave is clean only with `{"exit": 0}`; a MERGED line in a log without it (still running,
  killed, or read from a background command whose exit code was another command's) shows as `merged?`.
- The PR, ECS and health reads reuse `tools/session/snapshot.py` (`ecs_state`, `health_state`, `gh`, `is_bot`, the
  service and endpoint lists); account IDs and ARNs are masked. `--section waves,procs,prs,ecs,health` picks a subset
  (waves + procs read no network), `--json` prints the parsed data.
- Not a gate: exit 0 whenever it printed. A subagent may run it (nothing in it writes); the wave tool stays
  orchestrator only.

## ship_train.py

`python3 tools/github/ship_train.py AA-Partner <worktree> feat/aa-958-migration:175 feat/aa-958-code:176`

- Counts each branch's own commits once, before anything moves (`<branch below>..<branch>`; give `:<own>` to
  override), then per branch: fetch, refuse a rebase in progress, modified tracked files, or remote commits the local
  branch lacks; `git rebase --onto origin/<default> <branch>~<own> <branch>`; retarget the PR to the default branch
  and mark it ready; push with `--force-with-lease=<branch>:<remote SHA>`; gate and merge as `ship_merge.py`.
- Stops at the first conflict, red check or refusal. `--dry-run` prints the rebase plan.

## ship_copy_apply.py

`python3 tools/github/ship_copy_apply.py cis 330` (owners `cis`, `booking`/`bk`, `crm`, `tripplanner`/`tp`;
`roles` with `--no-copy`)

- Finds `bot/migration-copy/<owner>-<NNN>` in any state: an open PR is gated and merged, a merged one is fine,
  closed ones are ignored; waits up to `--copy-timeout` for the bot.
- Reads the file header on Infra main: expand files are left to Migration Apply (no dispatch, readiness is
  checked). Pending lower files that Migration Apply takes first are waited for; behind one it never applies
  (destructive, a contract file with a DELETE, or a number below the owner's newest registered key) the tool exits 4 at
  once and says to land that file first. It also exits 4 at once when the file's own number is below the owner's newest
  registered key, and during the wait when the newest Migration Apply run refused the file or a lower one (lint, bytes,
  classify, gap). Still waiting behind lower files at `--run-timeout` is exit 7: run it again later. Destructive files are refused without `--allow-destructive`; contract files are
  dispatched.
- Follows **its own** DB Migrate run: under a local lock it notes the existing runs, dispatches, and takes the new run
  titled `DB Migrate <mode> <owner>/<file>` (Infra `run-name`); before that title exists it takes the one new run
  and refuses to guess between two. Then it polls that run, prints its conclusion and key log lines, and reads the
  owner app's `/health/ready` (`schema_version`, key in `registered_keys`).
- Owner order: before it merges a copy PR, and before an apply dispatch, it refuses (exit 4) while an open
  `bot/migration-copy/<owner>-<lower NNN>` PR exists, or while the owner's `/health/ready` lacks the key of a lower
  file on Infra main (above `keys_baseline`; CIS 263) or cannot be read. Applying 331 while 330 waits leaves 330
  out-of-order for auto-apply (AA-920). `--allow-out-of-order` bypasses this, and with it the ordering that Migration
  Sync and Migration Apply keep: use it only for a file you know is independent. `dbmig.sh` passes the flag through.
- Dev Migration Apply may apply the file itself (expand; contract when idle once AA-1032 part 1 lands): a key already
  in `registered_keys` is not dispatched. A red run passes (with a warning) only when its own log shows the apply
  lock was held (`exit code: 17`, nothing ran) and the key shows up within 5 minutes; any other red run is exit 1
  even when the key is registered (exit 9 commits and registers the file but needs hand cleanup), and the run's
  `exit code:` line is printed.
- A run whose own log says the apply was refused for busy job tables (`exit code: 7`, "apply refused: a job table is
  busy", `MIGRATE ERROR: refusing apply — busy`) prints `apply held: job tables busy (<table: kinds>)` from the
  `MIGRATE busy:` lines and exits 7 (nothing ran; re-dispatch once idle).
- Exit 0 applied and registered, 1 run red or key missing, 2 dispatch/run not found, 3 copy PR red, 4 refused
  (destructive, closed, out of order, refused by Migration Apply), 5 timeout, 7 apply held by busy job tables or still
  waiting behind lower files.

## ship_open_prs.py

`python3 tools/github/ship_open_prs.py wf_85982363-f71 [--only Infra] [--extra-refs AA-1032] [--dry-run]`

- Reads the lane journal (`tools/workflows/lane.js`): the `prs[]` of the last result that has them, in merge order;
  a result with `ready=false` is refused unless `--allow-not-ready`.
- A branch that already has a MERGED PR is skipped (`SKIP ... already MERGED as <url>`), before validation and push
  (S292: a second run after part of a lane merged opened root #1000 and CIS #1683, duplicates of merged PRs); a failed
  merged-PR lookup refuses that PR.
- Checks all PRs before pushing any: worktree and branch exist, branch ahead of `origin/<base>`, no rebase in
  progress, no modified tracked file, conventional title without an issue id, `Refs AA-<n>` in the body, no
  Fixes/Closes phrase and no issue id outside the Refs line (file paths aside; same rule as `pr-title.yml`). The body
  checked is the body as opened: after `--refs` and `--extra-refs`. A body with no Refs line is refused with the fix:
  `--refs AA-<n>[,AA-<m>]` inserts `Refs AA-<n>, AA-<m>` as its first line (on a body that has a Refs line the ids
  join its list, as `--extra-refs`). `project-template` (public, its denylist forbids issue ids) needs no Refs line
  and refuses any `AA-<n>` in the title or body; `--refs` / `--extra-refs` are not applied there. Deleted files are
  listed as a warning.
- gitleaks v8.30.1 scans `origin/<base>..<branch>` with the base's rules before any push. The binary comes from
  `gitleaks_resolve.py`, shared with the root `scripts/pre-push.sh` (S281): `AA_GITLEAKS`, then
  `.tmp-session/gitleaks-8301/gitleaks` (only at the CI pin), then the mise install of the pin
  (`~/.local/share/mise/installs/gitleaks/8.30.1/gitleaks`, S282), then every `gitleaks` on PATH; a candidate whose
  `gitleaks version` fails is passed over and named (a mise shim with no version set answers "No version is set for
  shim: gitleaks"). No working gitleaks is still a refusal, in the PR opener and in the root pre-push alike; only
  `AA_SKIP_GITLEAKS=1` skips the scan, with an explicit warning, and a resolver that crashes is a refusal too.
  `python3 tools/github/gitleaks_resolve.py` prints the one it would use. The AA-CIS-App pre-push has a bash port of
  the same order (S294). Tests of the resolver set HOME, `MISE_DATA_DIR` and `XDG_DATA_HOME` to their own temp dirs, so
  a machine with gitleaks installed through mise cannot change their result.
- Pushes (never forced), opens the PR with the lane's title and body (or reuses the branch's open PR), appends the
  Claude Code attribution line when missing, checks the author is the App, and prints each PR's `live_steps`.

Pushes (S272): every push runs the repo's pre-push through `safe-hooks/pre-push`
(`git -c core.hooksPath=tools/github/safe-hooks push`), which drops `GIT_DIR` / `GIT_WORK_TREE` / `GIT_INDEX_FILE`
before running the repo's own `.githooks/pre-push`. Git exports them to a hook, and unit tests that run git in a temp
dir with them wrote into the real clone (core.bare, a fake user, fake commits, rewritten refs) in AA-CIS-App and the
root repo. The push limit is per repo (GRD-19, `ship_open_prs.PUSH_CEILING`): as long as that repo's full pre-push may
take, plus a margin (CIS 30 min, Booking 30 min (its full hook ran ~25 min, S310 #467), Partner 25 min, TripPlanner
20 min, the other repos 15 min); `AA_PUSH_TIMEOUT` (seconds, 60..3600) overrides it for every push.

Migration-only PRs (GRD-18, S310: a migration-only PR with an expand file and a settings seed went red on five CI
checks). A prs[] entry is migration-only when the lane marks it (`"migration_only": true`), its body has an
`applies: <owner>/<NNN>` line, or its diff holds migration files and Markdown only. Before any push,
`migration_only.py` then:

- runs the repo's own `.github/scripts/migration_preflight.py` (AA-CIS-App, AA-Booking, AA-Partner) in the lane
  worktree, with the `OWNER` / `MIG_DIR` / `READINESS_FILE` of its ci.yml `migration-preflight` job, `--infra-tools`
  = the workspace AA-CIS-Infra clone at that job's `INFRA_TOOLS_SHA` (`git archive`; the commit is fetched when missing)
  and `--infra-copies` = Infra main's `db/migrations/<owner>/`; a refusal of the preflight refuses the PR;
- runs the classify replay (Infra `db/expand_check.py --classify`, every owner's origin/main migrations with the Infra
  copies laid over them, number order) when `--classify-dsn` / `AA_CLASSIFY_DSN` names a throw-away PostgreSQL 15 +
  pgvector superuser DSN, and passes its result to the preflight; without one it warns (the local PostgreSQL has no
  pgvector) and CI's classify stays the authority;
- prints a verdict per added migration file and refuses, naming the file, an expand file (header `-- migrate:
  expand`: it ships with the code that raises readiness to it) and a settings seed (an INSERT into
  `shared.setting_definition` / `crm.setting_definition`: the Settings Lint reads a seeded key without its reader as a
  dead setting). A contract or destructive file passes. AA-TripPlanner-Web has no preflight script: header and seed
  checks only, with a warning.

## CI hygiene workflow (root ADR 0021 decision 5, layers 3 and 4)

`.github/workflows/ci-hygiene.yml`: daily 04:17 UTC `ci_hygiene.py --json` → `hygiene_issues.py sync --kind hygiene`;
weekly (Monday 04:47 UTC) `pin_freshness.py --json` → `hygiene_issues.py sync --kind pins`; `workflow_dispatch` with
`check` (caches / pins / both) and `apply` (off = plan in the run summary only).

- One open issue per finding type, found by label (`ci-hygiene`, `ci-pin-update`) and title marker
  (`[ci-hygiene:<type>]`, `[ci-pin:<key>]`). Types: `cache-over-threshold` (8 GB), `stale-caches` (1 GB or more in a
  repo), `external-downloads` (WL5), `unknown-public-repo`, `needs-permission`; pins: one per outdated pin key.
- Present → open, or edit when the finding changed; absent → close with a comment; unknown (a read failed) → leave.
  A run whose read failed ends red after the sync (`guard_runs.py` shows it at session start). Red is decided from
  the report (`hygiene_issues.py read-failures`), not from the check's exit code, which is 1 for any finding even when
  a read failed too.
- Reads: `aa-ecosys-ci-bot` token minted with Actions + Contents + Pull requests read, else the App without Actions,
  else `GITHUB_TOKEN` (root caches only); the `needs-permission` issue names what to grant. The App key sits only in
  the root environment `ci-bot` (deployment branches: master; `ci-hygiene` before AA-1183), never at repo level.
  Writes: `GITHUB_TOKEN`,
  `issues: write`, root repo only.
- By hand (read-only): `python3 tools/github/ci_hygiene.py --json > .tmp-session/r.json && python3
  tools/github/hygiene_issues.py sync --kind hygiene --report .tmp-session/r.json` prints the plan the workflow would apply.

## Tests

`python -m unittest discover -s tools/github -p 'test_*.py'` (offline: scripted `gh`/`aws`, real `git` in temporary
repositories). CI runs them in the root Docs lint workflow. `test_ship_status.py` parses invented wave logs (finished,
refused, held, running, usage error) and renders the whole table on scripted `ps` / `gh` / `aws` output.

The bounded DB query helper for the orchestrator (`tools/db/q.sh`, AA-1425 G) lives in `tools/db/` (its README).
