# AA-1425 slice I (S314) — automatic per-session metrics

Lane l15-process-slice-i-root, PR 1 of 3 (metrics; then lane tiers; then ship + guard + memory cap).

## Decisions

- **Measuring code in `tools/session/measure.py`** (stdlib, read only, counts only, never message text). It replaces
  the scratch script of the S313 process review with the same formula:
  W = input + 2 × cache write + 0.1 × cache read + 5 × output, usage counted once per API message id.
- **Which transcripts are a session:** every orchestrator transcript whose host title
  (`<id>/custom-title.json`, e.g. `2026-12-16-S314-...`) names the session number as a whole word (S314 does not match
  S3140); `--session-id` overrides. Subagents are every `<id>/subagents/**/*.jsonl`; lanes are the workflow runs in
  `<id>/workflows/*.json` named `aa-lane` (or run from `lane.js`), their W is the sum of
  `subagents/workflows/<run>/*.jsonl`, their time the run's `durationMs`.
- **Interventions stay judged by hand.** The tool counts `tech_lead_messages` (typed messages, no hook, notification,
  command or system text); whether a message was a correction or an approval asked for by design is a judgement, so
  `interventions` stays `record.py metric --interventions N`, shown next to the raw count.
- **W per PR** uses `pr_counts.merged` of the record (filled at the close) or `--prs N`; the log computes it at render
  time when the measure ran before the count was filled.
- **Start snapshot:** `snapshot.py --measure S<nnn>` adds an informational `process` section (OK, or WARN when no
  transcript is found; never DRIFT). `/aa-start` passes the previous session, so the status block shows its full
  numbers including its close, which `/aa-end` could not measure yet.

## Changed

- `tools/session/measure.py` (new) + `tools/session/test_measure.py` (synthetic transcript tree: dedupe per message
  id, tool calls, snapshot step, first PR without `--help`, typed messages, lane median, CLI).
- `tools/session/record.py`: `measure` subcommand, `todo` names an unmeasured session.
- `tools/session/session.schema.json`: `metrics` gains `measured_at`, `w_total`, `w_orchestrator`, `w_subagents`, `lanes_budgeted`, `lanes_over_budget`,
  `w_per_pr`, `tech_lead_messages`, `lanes`, `lane_median_minutes`, `lane_median_w`.
- `tools/session/close_outputs.py`: the "Số đo phiên" block renders the measured lines (W in M with a decimal comma).
- `tools/session/snapshot.py`: section `process`, flag `--measure`.
- Docs: `tools/session/README.md`, `.claude/commands/aa-start.md`, `.claude/commands/aa-end.md`,
  `skill/aa-session/SKILL.md`.

## Tradeoffs

- The transcript layout is Claude Code's, not a public contract: if it changes, `measure` fails loudly ("no
  transcript") or counts less; the snapshot shows WARN, never a silent zero for the whole session.
- Lane minutes come from the workflow run duration (wall clock, includes review and fix phases); the S313 review used
  agent transcript spans, so S313's median reads 31 min here instead of 35.

## Should know

- Checked on the real transcripts (counts only): S313 reads W 325.6M (orchestrator 76.1M, subagents 249.4M) and lane
  median 6.5M W, the same as the hand-made S313 review.
- No threshold was added (the tool reports numbers, it does not gate).
- Lanes launched with `args.budget` (PR 2, millions of W) are compared with their measured W: `lanes_budgeted` and
  `lanes_over_budget`. Lanes launched before PR 2 carry no budget and are left out of that count.
- Memory cap (moved here from the ship PR, it is session hygiene): `tools/docs/check_memory_cap.py` counts the
  top-level entries of the agent memory index and fails over 60 (`--max`, a lint argument: the root tools have no
  admin settings store). `snapshot.py` section `host` runs it: DRIFT over the cap (the summary line names how many to
  merge), evidence only within it. It never edits the memory files. On 17/12 the index has 70 entries, so the next
  snapshot shows DRIFT until the orchestrator merges 10.
