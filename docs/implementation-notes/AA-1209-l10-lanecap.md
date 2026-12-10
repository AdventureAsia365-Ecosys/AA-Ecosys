# AA-1209 lane l10 PR 4 — lane start guard: plan skip, lane cap, lane copies, kit words (S310 H5, H6, M14, C13)

Session S310 (10/12/2026), lane l10-guard-fixes, Claude Code. Report: `docs/audits/2026-12-10-S310-hooks-test/README.md`
sections 3 (H5, H6, M14) and 4 (C13), section 6 (PR 5 of the report). Stacked on PR 1 of this lane (same file:
`main` fail-closed and the plan shape check).

## Decisions

- **H5: `plan_gate: "skip: <reason>"` passes gates 2 and 3 only** (plan session and issue slot). The args gate, the
  worktree / resume gate (5), the RAM gate (4), the spec and kit gates (6, 7) and the new lane cap (8) still run. The
  skip is logged with the gates it skipped and ran. Before, the skip returned early and passed every gate, including
  "worktree exists without resume" (repro) and the 4 GiB RAM floor.
- **H6: at most 2 heavy lanes at once** (`LANE_MAX_HEAVY = 2`, tech lead decision 10/12/2026). Counted machine wide (a
  lane of the previous session uses the same RAM). A lane that passes every gate is registered in
  `.tmp-session/lanes.json`; counting and registering happen under one `fcntl.flock` on `.tmp-session/lanes.lock`, so
  two launches at the same moment cannot both take the last slot (tested with threads).
- **When a lane stops counting**: when its workflow run ended, or `LANE_TTL_HOURS` (4) after its start. The end is read
  from the harness: on completion (also failed / killed) Claude Code writes `<transcript>/workflows/wf_<id>.json` with
  the run's `args`, `status` and `startTime` (checked on 726 local run files: completed 707, killed 11, failed 1; none
  while running). The hook input's `transcript_path` gives that folder; a run file of the same session + key that
  started after the registration ends the entry. No run file (a crashed session) falls back to the TTL; the longest
  lane of 449 local runs took 2.6 h.
- **Overrides, both logged with a reason**: `heavy: "no: <reason>"` for a lane that runs no build or test
  (registered, not counted), and `lane_cap: "skip: <reason>"` (an empty reason is refused, like the other skips).
  Review fix (S310): the first version took a bare `heavy: false`, a second override with no reason; a bare false
  now counts as heavy and the refusal names the `"no: <reason>"` form. The same key relaunching is not counted
  against itself.
- **M14**: a lane is any scriptPath whose file name is `lane*.js` after `strip()` (a copy under `.tmp-session/` or a
  trailing space went ungated), or the name `aa-lane`. Gate 3 checks the lane's issues: the first `AA-<n>` of the
  goal plus an optional `args.issues` list (a lane on two issues names the second there). Review fix (S310): the
  first version refused for every id in the goal; a replay of 230 real lane launches against plan.json refused 22
  goals that cite other issues for context (parked, last session's follow-up, "at go-live"), two of them S310 lanes.
  Other ids are now logged as rule `LANE-WARN` when their slot is wrong, never refused.
- **C13**: a kit mention in a goal does not count when the word directly before it is no / not / without / never (one
  filler the / a / an / any / ui may sit between, no punctuation) or when the standalone word "frozen" directly
  follows it (optionally after is / stays / remains) ("Booking adoption, no kit core edit (kit core frozen)" was
  taken for a second kit lane); `ui/core` and "kit sync" now count; `kit: true|false` in args decides instead of the
  words. Review fix (S310): the first version looked at the last 3 words across punctuation, so "no new tokens, kit
  core Tabs", "fix without delay: kit core Tabs" and "kit core frozen-columns table" lost gate 7; they are tests that
  must stay kit work now. A lane not taken for a kit lane although its goal names the kit (`kit: false` or every
  mention negated) is logged as rule `LANE-WARN`.
- `shell_guard_core.MAX_HEAVY` renamed `MAX_HEAVY_PROCS` (it counts processes, not lanes); `lane.js` brief, skill
  aa-session (`SKILL.md`, `references/parallel-lanes.md`) say 2 heavy lanes; the lesson about the uncounted lanes now
  names this hook as its guard.

## Changed

- `.claude/hooks/lane_start_guard.py` (gate split, `_cap_gate`, `live_lanes`, `_run_ended`, `is_lane`, `touches_kit`,
  docstring gate 8), `.claude/hooks/test_lane_start_guard.py` (new `S310LaneGateTest`, 16 tests; the older tests run
  with the cap raised, since they launch many lanes in one temporary root).
- `.claude/hooks/shell_guard_core.py` + `test_shell_guard_core.py` (rename only), `tools/workflows/lane.js` (brief),
  `skill/aa-session/SKILL.md`, `skill/aa-session/references/parallel-lanes.md`, `skill/aa-lessons/lessons.md`.

## Tradeoffs

- The cap and TTL are hook constants, not admin settings: the root repo has no settings mechanism for agent hooks
  (same as `KIT_FRESH_HOURS`). Follow-up if the tech lead wants them editable.
- The run-file signal is a harness detail, not a documented API. If its shape changes the gate degrades to the TTL
  (a lane counts up to 4 h), never to "no cap".
- A lane killed by a usage limit and resumed later is registered again at its relaunch; a lane that died without a
  run file blocks one slot until the TTL ends: `lane_cap: "skip: <reason>"` covers that case.

## Should know

- See the live registry: `cat .tmp-session/lanes.json` (keys `<session>/<key>`, `at` epoch seconds, `heavy`).
- `heavy: "no: <reason>"` sits in the lane's `args` (the prepared lanes file keeps its own boolean `heavy` next to
  `args`; it is not read by the hook, write the reasoned form into `args`).
- Warnings (context ids with a wrong slot, kit words not taken for a kit lane) go to `.tmp-session/guard-hits.log`
  as rule `LANE-WARN`, separate from the `LANE-1` refusals the ways-of-working counts read.
