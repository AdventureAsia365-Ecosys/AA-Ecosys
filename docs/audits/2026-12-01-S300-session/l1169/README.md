# AA-1169 — option (b): claim rule fixed before the re-measure (S300, 01/12/2026)

The tech lead chose option (b) after the agent panel on `w5-t9-r2` (`../aa1169-panel/`): fix the claim rule against
the two patterns the panel found, then measure the same 12 samples again.

## What changed (AA-CIS-App, branch `fix/aa1169-t9-claim-rule-background`)

- **Writer prompt** (t9_write v11, still behind `cis.t9.blog_claim_rule`): two CLAIM CHECK lines. Place background
  is never part of the day (never visited, seen, explored or counted into a day); the brand describes the brand, not
  this trip (never private, small-group, exclusive, a family trip or suited to children unless the trip says so).
- **Gate, shadow first** (T10 F17 trip-fact check, new module `trip_claims.py`, blogs only): a background-only place
  written as part of the trip; brand framing written as a property of the trip. Seeded **shadow** (tech lead S300):
  the findings are recorded and shown in Writing Lab › Eval runs (gate replay), never blocking or repaired, until the
  re-measure shows their precision; `enforce` then makes them F17 findings.
- **Settings** (CIS 512, Platform › Settings, evidence-gated quality keys): `cis.t9.background_visit_mode` and
  `cis.t9.trip_framing_mode` (enforce / shadow / off, default shadow), `cis.t9.background_descriptor_min` (2, 1-5).
- **Re-measure registered**: `w5-t9-r3` (same sample, judge, instrument, metrics and decision as `w5-t9-r2`).

## $0 evidence: the new check (modes pinned to enforce) on the 12 stored `w5-t9-r2` blogs

| Sample | Panel verdict | New check |
|---|---|---|
| t9b-029 | fail, 1 clear promise | 1 background-visit finding, on the panel's sentence |
| t9b-013 | borderline (family framing) | 3 framing findings (body; title and meta as warnings) |
| t9b-008, t9b-020 | borderline ("private", tied to "this stretch") | 1 framing finding each |
| t9b-014 | borderline ("family cycling") | 1 framing finding (meta, warning) |
| t9b-006, t9b-019 | borderline (brand's own line, no tie) | 0 (allowed by design) |
| 5 others | pass | 0 |

Before the change the F17 check had 0 findings on t9b-029. After two reviews (false positives on the prompt's own
background wording, non-places, negation, host / owner senses of "family", the brand's "We" lines, each fixed with a
unit case) the same 7 findings remain and no new one appears. With the seeded shadow mode: 7 shadow findings in 5
drafts, F17 unchanged. Every new finding is one the panel listed; no finding on a
sentence the panel passed. Counts only here; the replay ran on the session's local copy of the items (synthetic test
agencies, scratch folder, not committed).

## Data issue (not fixed here)

One source fact is wrong in the place data the writer reads: the Lake Khövsgöl fresh-water share ("about two
percent", in 4 samples) against 0.4 % in the angle brief. One Laos place is in the wrong province. Proposed follow-up:
a correction of those place facts (to be filed after the tech lead agrees).

## After / before numbers

Filled in after the paid runs: the 3-item trial (R2 change eval, cap 1 USD) and `w5-t9-r3` (cap 4.8 USD), then the
$0 F17 replay and the panel read of the 12 new blogs.

| Measure | w5-t9-r2 (before) | w5-t9-r3 (after) |
|---|---|---|
| First-pass yield (target ≥ 0.30) | 0.417 | pending |
| Flagged claims per blog (B vs A) | 1.58 vs 5.0, non_inferior | pending |
| Contract text (panel) | 0 / 12 | pending |
| Clear unsupported trip promises (panel) | 1 / 12 | pending |
| New trip-fact findings, shadow (background / framing) | 1 in 1 sample / 6 in 4 samples | pending (and precision vs the panel read) |
| Cost (ledger) | 1.42 USD | pending |
