# AA-1425 slice I (S314) — lane tiers with the reviewer model per tier

Lane l15-process-slice-i-root, PR 2 of 3 (metrics; lane tiers; ship + guard + memory cap).

## Decisions

- **`args.tier` (XS / S / M / L) and `args.budget` are required** in `tools/workflows/lane.js` (`laneTier`, throws
  before any agent runs) and in `.claude/hooks/lane_start_guard.py` (new gate 11, refuses the launch). The tiers follow
  the tech lead's S313 sizing: XS at most 2 files and low risk (usually done inline), S one agent, M / L the full lane.
- **Budget unit = millions of W**, the unit of `tools/session/measure.py` (PR 1), so the close can compare the
  measured lane W with what the launch planned. A number above 0 and at most 200: the bound only catches a raw token
  count passed by mistake (8000000 instead of 8); it is a check of the launch argument, not a spend gate, so it is a
  constant in the script and the hook (no admin settings exist for agent hooks, as for the other hook constants).
- **Reviewer model by tier** (`reviewModelFor`): opus when `riskOf` is not low (any risky path pattern, a PR marked
  risky, migrations, no changed_files) or the tier is L; sonnet for XS, S and a low-risk M. The risky patterns stay the
  one list of `riskOf`; no second list.
- **`args.models.review` within the rule:** a stronger model than the rule is kept; a weaker one is raised at review
  time and logged (the risk class is known only after Implement, so a launch cannot be refused for it). Refused at
  launch (script and hook): haiku for any lane, anything but opus for an L lane.
- **Re-review stays opus** (`args.models.rereview` still refused): it runs only when a fix touched a migration or an
  auth path, which is the risky case by definition.
- **A replay (`resumeFromRunId`) passes gate 11:** it runs with the args of the original launch, which may predate the
  gate.
- `review_plan` (in the short result) carries `tier`, `budget` and the review model actually used.

## Changed

- `tools/workflows/lane.js`: `TIERS`, `BUDGET_MAX_MW`, `laneTier`, `reviewModelFor`, `REVIEW_MODELS` in the models
  block; the brief line "TIER …, BUDGET about …M W"; Review agents get the tier model.
- `tools/workflows/test_lane.cjs`: tier / budget refusals, the model per tier and risk, the brief line, the raise log.
- `.claude/hooks/lane_start_guard.py` gate 11 + `.claude/hooks/test_lane_start_guard.py`.
- Docs: `tools/workflows/README.md`, `skill/aa-session/references/parallel-lanes.md`, `skill/aa-session/SKILL.md`
  (prepared lane args), `skill/ai-nghiep/SKILL.md` ("Model theo lane").

## Tradeoffs

- A low-risk M lane is now reviewed on sonnet. The safety net stays: the one-reviewer prompt still asks the reviewer to
  report "risk class understated", and a fix pass that makes the diff risky still escalates (`review_plan.escalate`).
- The `aa-reviewer` agent type keeps `model: opus` (the risky default); lane.js passes the model explicitly.

## Should know

- After merge, the main checkout's hook refuses every lane launch without `tier` and `budget`: the prepared
  `.tmp-session/S<nnn>-lanes.json` args need both before the next launch.
