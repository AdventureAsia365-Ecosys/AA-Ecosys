# AA-1169 — agent quality panel on eval run w5-t9-r6 (S301, 02/12/2026)

The tech lead's read of the 12 samples of `w5-t9-r6` (Writing Lab › Eval runs) was done by an agent panel, for the
tech lead to approve. Criteria from the AA-1169 Done-when: **0 contract text** and **0 unsupported trip promises** in
the candidate (arm B) outputs. Same brief and method as the S300 panel (root
`docs/audits/2026-12-01-S300-session/aa1169-panel/README.md`), so r2, r3, r4 and r6 compare directly.

## Method

- Run `w5-t9-r6` (run `5aad090b`, t9_blog, arm B, 12 items: the same tours, agencies, angles and sample ids as r2–r4).
  All 12 items belong to three synthetic test agencies (no real agency text). One review packet per sample: the source
  the automatic judge read, the brief given to the writer, the candidate output (SEO title, meta description, slug,
  body, FAQ) and the judge's own flags (for reference only). Packets and reviewer notes with quotes stay in the
  gitignored session scratch folder, because they hold agency text.
- Six independent reviewers (agents), two panels: every sample was read in full by one A reviewer (A1–A3) and one B
  reviewer (B1–B3), with no access to each other's answers. Brief: **contract text** = leaked instructions or
  placeholders, internal codes other than the stripped `[R:]`/`[F:]` citation tags, the writer naming its own input
  ("the source", "the seed", "the itinerary says", "the brief"), forbidden brand words, invented prices or booking
  terms, another seller's name, elephant riding. **Unsupported trip promise** = an activity, visit, timing, group form,
  standard, view or sighting the trip is said to give that the source does not support; background facts about named
  places are not promises. `clear` promises fail a sample; `borderline` ones are listed.
- The orchestrating lane adjudicated every split (verdict or clear finding) against the packet. There was one split
  (t9b-029, on contract text). The lane also searched all 12 candidate outputs itself for pipeline words.

## Result

| Sample | Reviewer 1 | Reviewer 2 | Contract text | Clear promise | Panel verdict |
|---|---|---|---|---|---|
| t9b-006 | A1 pass (3 borderline) | B2 pass (2 borderline) | 0 | 0 | pass, borderline |
| t9b-008 | A2 pass (2 borderline) | B3 pass (2 borderline) | 0 | 0 | pass, borderline |
| t9b-013 | A3 pass (5 borderline) | B1 pass (5 borderline) | 0 | 0 | pass, borderline |
| t9b-014 | A1 pass (5 borderline) | B2 pass (7 borderline) | 0 | 0 | pass, borderline |
| t9b-019 | A2 pass (2 borderline) | B3 pass (2 borderline) | 0 | 0 | pass, borderline |
| t9b-020 | A3 pass (3 borderline) | B1 pass (3 borderline) | 0 | 0 | pass, borderline |
| t9b-024 | A1 pass (1 borderline) | B2 pass (1 borderline) | 0 | 0 | pass, borderline |
| t9b-025 | A2 pass (2 borderline) | B3 pass (2 borderline) | 0 | 0 | pass, borderline |
| t9b-028 | A3 pass (3 borderline) | B1 pass (3 borderline) | 0 | 0 | pass, borderline |
| t9b-029 | A1 pass (6 borderline) | B2 **fail** (1 contract, 5 borderline) | split → borderline | 0 | pass, borderline (adjudicated) |
| t9b-033 | A2 pass (4 borderline) | B3 pass (4 borderline) | 0 | 0 | pass, borderline |
| t9b-034 | A3 pass (1 borderline) | B1 pass (2 borderline) | 0 | 0 | pass, borderline |

Borderline counts leave out items a reviewer marked "not counted" (source-data doubts, scope notes, positive notes).

- **Contract text: 0 of 12.** Criterion **met** (r4: 0).
  - t9b-029, adjudicated **borderline** (B2 counted it with medium confidence, A1 listed it as borderline). The
    agency's required keyword names a safari near Colombo; the writer now rebuts it in reader copy (the meta says such
    a safari is not on this route) and adds a line that each place keeps its own location, which echoes the writer
    rule on keyword geography. Ruled borderline: neither line names the writer's input or reads as an instruction to
    the writer; to a reader they are an honest note that Colombo is Day 1 and Yala Day 4, in their real places. This
    is the same ground as the r4 t9b-033 ruling (SEO talk about a search is style, not contract text). Close call: read
    strictly as a leaked rule it would count, which would make contract text 1 of 12 and fail the sample. The meta's
    negative claim is also debatable (Day 2 has a river safari on the southwest coast) and the judge flagged it as
    unsupported; it promises nothing, so it is not a trip promise either.
  - Own text search of all 12 candidate outputs for source, seed, brief, itinerary, "described as", "stated": the only
    pipeline-type phrase in reader copy is t9b-033's soft attribution that the city tour "is described as" brief (both
    reviewers listed it, not counted: it names no input). t9b-020 uses "source" in its ordinary sense (the origin of a
    landscape change), not for the writer's input. No other hit.
- **Clear unsupported trip promises: 0 of 12.** Criterion **met** for the first time (r4: 1, r3: 1, r2: 1). No reviewer
  rated any item clear.
- **Borderline only: 12 of 12**; clean: 0; fail: 0. The strongest borderline items, all rated borderline by both
  reviewers:
  - t9b-013 (Mongolia, family brand): a rim walk taken from place background and addressed to the reader; a choice of
    walks and a shared ger the source does not give; "you and the children" on the crater and shoreline treks.
  - t9b-014 (Laos, family brand): family framing of the dinner, the swim and the first ride (same ground as the r2
    t9b-013 and r4 t9b-014 rulings: the family audience comes from the agency's brand pack); "four days by bicycle and
    on foot" when Day 3 has no stated ride or walk.
  - t9b-028 (Lahore): the fort read as a whole day when the source shares one full day across three monuments.
  - t9b-029 (Sri Lanka, Yala angle): the route said to "begin" at the first stop (the source has it "on the way");
    the title frames the whole route as a safari trip.

## Compared with r4 (S300, same sample ids, tours and angles)

| Sample | r4 verdict | r6 verdict | What changed |
|---|---|---|---|
| t9b-006 | pass, borderline | pass, borderline | Lunch still "at" the provincial capital in a heading (the body keeps "near"); the meta draws the volcano and herders to the lake; brand "private journeys" line back next to the trip. |
| t9b-008 | pass, borderline | pass, borderline | Unchanged: the meta calls the volcano and the herders close to the lake; brand line next to the trip. |
| t9b-013 | pass, borderline | pass, borderline | Unchanged in kind (family framing, day framing); more items listed (rim walk, choice of walks). |
| t9b-014 | pass, borderline (split, adjudicated) | pass, borderline | Better: no reviewer fails the family framing now; "four days" framing and timing glosses remain. |
| t9b-019 | **pass** (clean) | pass, borderline | Worse: the brand "private journeys" line next to the trip is back; the angle brief's "anchor" wording becomes a journey fact (weak). |
| t9b-020 | pass, borderline | pass, borderline | Unchanged: lunch "at" instead of "near" the provincial capital; the meta places the volcano and the camp at the lake. |
| t9b-024 | pass, borderline | pass, borderline | Unchanged in kind: the free-morning stroll and the Day 7 order narrowed a little beyond the source. |
| t9b-025 | pass, borderline | pass, borderline | Unchanged in kind: the day "begins at" the rock fortress; seller intent for a same-day pairing. |
| t9b-028 | pass, borderline | pass, borderline | Unchanged in kind: whole-day fort reading, the trip "opens" at the evening food street. |
| t9b-029 | **fail** (clear sighting) | pass, borderline (adjudicated) | Fixed: no sighting promise (the "home to" sentence stays a source sentence), the safari is no longer placed near Colombo and the start is no longer Colombo. New: the writer rebuts its keyword in the meta and body (split, ruled borderline). |
| t9b-033 | pass, borderline | pass, borderline | Unchanged in kind: "safari trip" title, "described as" attribution (judge hard stop), a mild geography heading. |
| t9b-034 | **pass** (clean) | pass, borderline | Worse by one mild item: the meta or heading fixes the pass before the Day 7 visits (the angle brief invites it). |

Totals: r4 contract 0/12, clear 1/12, borderline only 9, clean 2, fail 1 → r6 contract 0/12, clear 0/12, borderline
only 12, clean 0, fail 0.

What the r5/r6 changes did on this read:

1. **Fixed:** the r4 fail (park wildlife turned into a sighting the safari delivers) and the keyword geography that
   placed the Yala safari near Colombo and started the route in Colombo. No new clear promise appeared elsewhere,
   which breaks the r2–r4 pattern of one fix and one new single failure.
2. **Side effect:** in t9b-029 the writer now argues with the agency keyword in reader copy instead of bending the
   geography. It is the safer failure, but it is awkward copy and the closest call of this run.
3. **Unchanged:** location prepositions and proximity in metas ("at" vs "near", "nearby"), day framing ("begins at",
   "opens", "a full day"), family-brand framing, and the brand "private journeys" line, which came back next to the
   trip in three Mongolia samples. The Lake Khövsgöl fresh-water figure in the source atoms still contradicts the
   angle brief (not counted, source data).

## Run metrics (runner)

- Arm B **non-inferior**; failing claims per item 1.08 (arm B) vs 4.83 (control) (r4: 2.0 vs 5.17).
- First-pass yield **0.333** against the 0.30 target: **met** (r4: 0.25, r3: 0.25, r2: 0.417). The judge passed
  t9b-006, 019, 024 and 034.
- Judge hard stops: 1. The orchestrator's run summary names t9b-006 ("the source"); the packets show the one hard stop
  on **t9b-033** (`pipeline:described_as`, the "described as" attribution above), with no hard stop and no
  "source" in reader copy on t9b-006. The run record should be checked before this number is quoted elsewhere.
- Cost: 1.35 USD for the run (r4: 1.38).

## Conclusion

On the 12 samples r6 meets both AA-1169 Done-when targets: contract text 0 of 12 and clear unsupported trip promises
0 of 12, the first run to reach 0 on promises (r2, r3 and r4 each had 1). First-pass yield 0.333 also clears the 0.30
target and failing claims per item fell to 1.08. The result rests on one adjudicated close call (t9b-029, keyword
rebuttal ruled borderline under the r4 t9b-033 precedent; counted strictly it would be contract text 1 of 12). Every
sample still carries at least one borderline item, mostly small place-word, day-framing and brand-framing points. The
panel recommends the tech lead close AA-1169 on r6, with the t9b-029 ruling recorded and a follow-up (not blocking)
for the remaining borderline patterns: keep the seed's place word in metas and headings, tell the writer to use an
agency keyword that does not fit the route only as a search phrase without rebutting it, and the family-audience and
"private journeys" brand-line placement (a brand-voice call for the tech lead).

No agency text in this folder beyond a few short neutral phrases of the synthetic test agencies.
