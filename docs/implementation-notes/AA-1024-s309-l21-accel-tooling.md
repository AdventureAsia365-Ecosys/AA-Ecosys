# AA-1024, lane l21: acceleration tooling from the S309 decision page (T2, T5, T6, T7, T9)

The tech lead approved the speed cards of the S309 decision page (09/12/2026) as "agent does it, no approval needed":
T2 (clean merged lane worktrees), T5 (prepare the next session's lanes at session close), T6 (review count by risk),
T7 (one UI kit lane per wave) and T9 (deletions allowed per PR). This lane builds the root-repo part of each. The
VS Code exclusion half of T2 (stop watching `.tmp-session/wt/`) is a user setting of the tech lead's editor, not a
repo file, and is not in this PR.

## Decisions

- **T9, per-PR deletion allowance.** `'<Repo>#<pr>@allow-deletes'` accepts any deletion of that PR;
  `'<Repo>#<pr>@allow-deletes=<path>[,<glob>]'` accepts exactly the listed files (the card: "the list must match each
  file"). A deleted file no entry matches still refuses the PR and the refusal names it. Globs: `*` / `?` stay in one
  folder, `**` crosses folders, anything else is literal (dots are not wildcards). The run-wide `--allow-deletes`
  stays and wins over a per-PR list (compatibility). One parser (`ship_merge.split_allow_deletes`) serves both the
  merge tool and the wave tool; in the wave it mixes with `>apply:` and `@after=`, and the plan prints it. A suffix on
  the number of a loose `<Repo> <pr>` argv pair is a usage error rather than a silent no-op.
- **T2, worktree cleanup rules in one module.** `tools/github/lane_worktrees.py` decides; the wave tool calls it after
  the merges and the deploy wait (so a failed deploy still has its worktree for inspection until the end), and
  `tools/github/wt_clean.py` sweeps older waves. A worktree goes only when: under `.tmp-session/wt/`, on a branch, a PR
  of that branch MERGED and none OPEN, HEAD equal to (or an ancestor of) the merged head, `git status --porcelain`
  empty (untracked files count), no merge / rebase in progress, and no PASS UAT take waiting for its upload (the same
  check as hook rule UAT-1, which a subprocess `git worktree remove` would otherwise bypass). Removal is
  `git worktree remove` without `--force`, so git refuses a tree that turned dirty after the check. The wave hook only
  touches worktrees named like a lane (`s<nnn>-...`); `wt_clean.py` lists every worktree under `.tmp-session/wt/`.
  Branches are kept (a squash-merged branch is not "merged" for `git branch -d`; `-D` is the tech lead's call).
- **T6, review count by risk.** The lane returns `changed_files` per PR; `riskOf` in `lane.js` (one list of risky
  path patterns, between `risk:begin` / `risk:end` markers so the test evaluates it alone) classes the lane. Low =
  every path is docs (markdown anywhere; under `docs/` only text, data and image files), a test, a UI copy text/data
  file (`.json`, `.yaml`, `.po`, ... in a `messages/`, `locales/`, `i18n/` or `copy/` folder; code in those folders is
  code), or a root `tools/` file in the allowlist of read / lint / docs tools (`docs`, `catalogue`, `adr`, `spec`,
  `contracts`, `project-kit`, `delivery`, `finops`, `uat`; a new tools folder is high until it is added); then ONE
  reviewer holds every lens (correctness, security, settings, spec when given) plus a "risk class understated" check
  against the file list. Anything else keeps today's full lens set ("two reviewers" on the card = the two default
  lenses; the always-on settings and spec lenses stay). Fail safe: a PR marked `risky`, a PR with migrations, or a missing / empty
  `changed_files` is high. Keyword patterns (auth, money, deletion, secret, schema, IAM/policy) skip `.md` pages, so a
  page that only describes auth is still docs; structural patterns (`.github/`, `.claude/`, ship and guard tools,
  migrations, Terraform, dependency manifests, change control, secret files) apply to every file. `args.reviewers`
  (1 or 2) forces the count; the result carries `review_plan`.
- **T6 review fix (S309).** Independent review found the first cut too generous: code inside `messages/`, `i18n/`,
  `copy/` or `docs/` folders came back low, and every root tool outside five folders did too (secret rotation, ECS
  rollback, kit / llm-core sync, PII inventory, and `lane.js` itself). Now: UI copy and `docs/` accept text and data
  extensions only; root tools are an allowlist;
  `tools/(ops|security|compliance|data|llm|llm-core|kit|skills|jira|workflows)/` join the always-high tool pattern
  (so a lane that edits this classifier gets the full review); `_kit/core/` and `ui/core/` are always high; code and
  test names with `password`, `key(s)`, `aws`, `ecs`, `bedrock`, `rollback` or `deploy` are high.
- **T7, one kit lane per wave.** Gate 7 of `lane_start_guard.py`: a goal that names `_kit/core`, "UI kit" or "kit
  core" is refused while another kit lane of the same session runs. A kit lane that passes is recorded in
  `.tmp-session/kit-lanes.json`; another counts as running while one of its worktrees exists (T2 removes them once its
  PR merged), or for two hours after its start while it has none yet, and any worktree of the session with a `kit`
  word in its name counts too (lanes launched before this gate, such as the S309 kit lanes). Same key, replays and
  `kit_parallel: "skip: <reason>"` (logged) pass.
- **T5, next-session lanes.** A new closing step 6 in `skill/aa-session/SKILL.md`: next-session slots in `plan.json`
  plus `.tmp-session/S<nnn+1>-lanes.json` with a ready-to-paste `args` block per proposed lane; start step 7 launches
  from it after a quick overnight check. Closing steps 6 to 9 became 7 to 10 (the one cross-reference, in
  `aa-wave-rerun`, follows); the always-loaded steering summary names the step.

## Changed

- `tools/github/ship_merge.py`: `split_allow_deletes`, `unlisted_deletes`, `combine_allow`,
  `parse_targets_with_flags`; `gate` / `merge_one` take a tuple allowance; `run_targets(per_pr=...)`.
- `tools/github/ship_wave.py`: `Item.allow_deletes`, the `@allow-deletes` token, plan line, per-PR merge keyword;
  `clean_lane_worktrees` after the run, `--keep-worktrees`, `cleanup` test seam in `main`.
- `tools/github/lane_worktrees.py` (new) and `tools/github/wt_clean.py` (new), with `test_lane_worktrees.py`,
  `test_allow_deletes_per_pr.py` and `tools/repo/test_wt_clean.py` (temporary git repos, gh scripted).
- `tools/workflows/lane.js` + `test_lane.cjs`: `changed_files` in the PR schema and brief, `riskOf`, the one-reviewer
  path, `args.reviewers`, `review_plan`.
- `.claude/hooks/lane_start_guard.py` + test: gate 7.
- `skill/aa-session/SKILL.md`, `references/parallel-lanes.md`, `skill/aa-wave-rerun/SKILL.md`,
  `.kiro/steering/session-workflow.md`, `tools/github/README.md`, `tools/repo/README.md`.

## Tradeoffs

- Path classes are a heuristic. Keyword patterns are broad on purpose (`token` also matches UI design tokens, `guard`
  matches any guard), so a few harmless lanes still get the full review; the reverse (a risky change in a file with an
  innocent name, e.g. a component that changes a permission check) is caught by the single reviewer's
  "risk class understated" duty, CI and live checks, not by the classifier.
- The kit gate reads the goal text, so a lane that only talks about the kit (like this one) can be refused while kit
  lanes run; `kit_parallel: "skip: ..."` covers that. The two-hour start window and the gate are hook constants: the
  agent hooks have no admin settings page (the "thresholds are settings" rule applies to app settings).
- Cleanup runs once per wave at the end, not right after each merge, so a long `--wait-deploy` keeps the worktrees a
  little longer; in exchange a failed deploy still has them.

## Should know

- Orchestrator: `ship_wave.py` now prints `removed lane worktree ...` / `lane worktree ... kept: <reason>` lines; a
  lane worktree still needed after its merge (follow-up commits on the same branch) needs `--keep-worktrees`.
- First run after merge: `python3 tools/github/wt_clean.py` (dry run) shows today's backlog of merged worktrees; review
  the list, then `--apply`.
- Lanes started before this change return no `changed_files`; they are classed high (full review), as before.
- No test needed for the skill and steering text (prose); the tools each have tests.
