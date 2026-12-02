# AA-1169 — agent quality panel on eval run w5-t9-r7 (S301, 02/12/2026)

The tech lead's read of the 12 samples of `w5-t9-r7` (Writing Lab › Eval runs) was done by an agent panel, for the
tech lead to approve. Criteria from the AA-1169 Done-when: **0 contract text** and **0 unsupported trip promises** in
the candidate (arm B) outputs. Same brief and method as the S300 panel (root
`docs/audits/2026-12-01-S300-session/aa1169-panel/README.md`) and the r6 panel
(`docs/audits/2026-12-02-S301-session/aa1169-r6-panel/README.md`), so r2, r3, r4, r6 and r7 compare directly.

## Method

- Run `w5-t9-r7` (run `df03038e`, t9_blog, arm B, 12 items: the same tours, agencies, angles and sample ids as
  r2–r6). All 12 items belong to three synthetic test agencies (no real agency text). One review packet per sample:
  the source the automatic judge read, the brief given to the writer, the candidate output (SEO title, meta
  description, slug, body, FAQ) and the judge's own flags (for reference only). Packets and reviewer notes with quotes
  stay in the gitignored session scratch folder, because they hold agency text.
- Six independent reviewers (agents), two panels: every sample was read in full by one A reviewer (A1–A3) and one B
  reviewer (B1–B3), with no access to each other's answers. Brief: **contract text** = leaked instructions or
  placeholders, internal codes other than the stripped `[R:]`/`[F:]` citation tags, the writer naming its own input
  ("the source", "the seed", "the itinerary says", "the brief"), forbidden brand words, invented prices or booking
  terms, another seller's name, elephant riding. **Unsupported trip promise** = an activity, visit, timing, group form,
  standard, view or sighting the trip is said to give that the source does not support; background facts about named
  places are not promises. `clear` promises fail a sample; `borderline` ones are listed.
- The orchestrating lane adjudicates every split (verdict or clear finding) against the packet. In r7 there was
  **no split**: all twelve pairs agree on the verdict (pass) and on clear findings (none). The lane still read the
  packet of the strongest borderline item (t9b-033) and searched all 12 candidate outputs itself for pipeline words.

## Result

| Sample | Reviewer 1 | Reviewer 2 | Contract text | Clear promise | Panel verdict |
|---|---|---|---|---|---|
| t9b-006 | A1 pass (2 borderline) | B2 pass (2 borderline) | 0 | 0 | pass, borderline |
| t9b-008 | A2 pass (2 borderline) | B3 pass (3 borderline) | 0 | 0 | pass, borderline |
| t9b-013 | A3 pass (2 borderline) | B1 pass (3 borderline) | 0 | 0 | pass, borderline |
| t9b-014 | A1 pass (5 borderline) | B2 pass (6 borderline) | 0 | 0 | pass, borderline |
| t9b-019 | A2 pass (2 borderline) | B3 pass (2 borderline) | 0 | 0 | pass, borderline |
| t9b-020 | A3 pass (3 borderline) | B1 pass (4 borderline) | 0 | 0 | pass, borderline |
| t9b-024 | A1 pass (1 borderline) | B2 pass (1 borderline) | 0 | 0 | pass, borderline |
| t9b-025 | A2 pass (2 borderline) | B3 pass (1 borderline) | 0 | 0 | pass, borderline |
| t9b-028 | A3 pass (3 borderline) | B1 pass (3 borderline) | 0 | 0 | pass, borderline |
| t9b-029 | A1 pass (3 borderline) | B2 pass (5 borderline) | 0 | 0 | pass, borderline |
| t9b-033 | A2 pass (5 borderline) | B3 pass (4 borderline) | 0 | 0 | pass, borderline |
| t9b-034 | A3 pass (2 borderline) | B1 pass (2 borderline) | 0 | 0 | pass, borderline |

Borderline counts leave out items a reviewer marked "not counted" (source-data doubts, style notes, orientation
lines, positive notes).

- **Contract text: 0 of 12.** Criterion **met** (r6: 0, r4: 0). No reviewer counted contract text.
  - Contract-type borderlines, all rated borderline by both reviewers or by one and not counted by the other: the
    angle brief's "anchor" wording turned into a journey statement (t9b-008, 019, 020, 028); the writer's
    included/available status lines echoed in reader copy (t9b-006, 019, 020: true, name no input); a closing line on
    a later-day place outside the scope (t9b-019); the agency's brand-pack "core idea" quoted as the agency's own
    description (t9b-014); and in t9b-033 a sentence of SEO talk about people searching the agency keyword, which ends
    on a line that each safari keeps its own location (an echo of the writer rule on keyword geography; the
    pipeline-word gate F13_leak and the shadow F17 check fired on it). Ruled borderline on the r4 t9b-033 and r6
    t9b-029 precedents: none of these lines names the writer's input or reads as an instruction to the writer.
  - Own text search of all 12 candidate outputs (title, meta, slug, body, FAQ) for source, seed, brief, itinerary,
    "described as", "stated", prompt, input, atom, instruct, placeholders and braces: **no pipeline use in reader
    copy.** "Source", "seed", "described as" and "stated" do not occur at all (r6 had one "described as", the t9b-033
    hard stop). The hits are trip facts ("briefing" dinner in t9b-014, "brief" city tour in t9b-029 and 033), the
    trip's own product name followed by "itinerary" in an orientation line (t9b-034), and the "anchor"/status and
    search-engine lines above. The only tags are `[R:]`/`[F:]` citations; t9b-014 quotes a visa fee from a cited
    `[F:]` fact, which is not a trip price or booking term. No elephant riding (elephants appear only as Yala park
    wildlife, "home to", no sighting promised), no other seller's name, no forbidden brand word.
- **Clear unsupported trip promises: 0 of 12.** Criterion **met** for the second run in a row (r6: 0; r4, r3, r2:
  1 each). No reviewer rated any item clear.
- **Borderline only: 12 of 12**; clean: 0; fail: 0. The strongest borderline items, all rated borderline by both
  reviewers:
  - t9b-033 (Sri Lanka, Colombo angle): the title and meta put the Day 1 city tour "near" the Fort district. The
    source only says the city includes that district (the judge flagged it). Read on the packet: a location gloss on
    a supported city tour, with no visit claimed, so borderline; read strictly as an implied Fort-area visit it would
    be clear. The same piece infers an overnight from "the day ends in" and frames days 1–5 as a safari trip from the
    agency keyword.
  - t9b-028 (Lahore): the old walled city said to be where Day 3 is spent on foot, when the walk only starts the day
    (same pattern as r2–r6); the fort called the anchor of a day the source shares across three monuments.
  - t9b-014 (Laos, family brand): the meta calls the four days "by bicycle" when Day 2 ends on foot and Day 3 has no
    stated ride; family framing and "one table" at the homestay; group wording in the FAQ.
  - Mongolia (t9b-006, 008, 020): the meta draws the volcano and the herders' camps to the lake, and a heading puts
    lunch "in" the provincial capital when the source says "near" (the body keeps "near").

## Compared with r6 (same sample ids, tours and angles)

| Sample | r6 verdict | r7 verdict | What changed |
|---|---|---|---|
| t9b-006 | pass, borderline | pass, borderline | Lunch heading fixed ("near" kept). Unchanged: the meta draws the volcano and the herders to the lake; the brand "private journeys" line next to the trip (now only here). |
| t9b-008 | pass, borderline | pass, borderline | Unchanged meta proximity; the lunch heading now says "in" the capital; "anchor" wording (weak). |
| t9b-013 | pass, borderline | pass, borderline | Better: the rim walk, the choice of walks and the shared ger are gone; only family framing of supported treks remains. |
| t9b-014 | pass, borderline | pass, borderline | Unchanged in kind: "four days by bicycle" meta, family framing, group wording; the brand core-idea line (weak contract-type). |
| t9b-019 | pass, borderline | pass, borderline | Brand line gone. New: a closing line on a later-day place outside the scope; "anchor" and status echo (weak). |
| t9b-020 | pass, borderline | pass, borderline | Unchanged: lunch "in" vs "near" heading, "Day 3 begins at", status echo; the meta no longer places the volcano at the lake. |
| t9b-024 | pass, borderline | pass, borderline | Unchanged: one Day 7 order gloss. |
| t9b-025 | pass, borderline | pass, borderline | Unchanged in kind: the day "starts at" the rock fortress; the angle's emphasis drifts toward a day fact (weak). |
| t9b-028 | pass, borderline | pass, borderline | Unchanged: whole-day walk reading of Day 3, fort as the day's anchor, keyword framed as a package line. |
| t9b-029 | pass, borderline (split, adjudicated) | pass, borderline | Better: the keyword rebuttal is gone and the reviewers agree. Remaining: safari-route title near Colombo, the approach via Tissamaharama inferred, a place outside the scope. |
| t9b-033 | pass, borderline | pass, borderline | The "described as" attribution (the r6 hard stop) is gone. New: "near the Fort" in title and meta. Remaining: "safari trip" framing, inferred overnight, SEO talk with a keyword-geography echo. |
| t9b-034 | pass, borderline | pass, borderline | Pass placed before the Day 7 visits (as r6); new mild item: the meta puts Paro on days 8–10 when Day 8 is in Thimphu. |

Totals across runs (same 12 samples):

| Run | Contract text | Clear promises | Borderline only | Clean | Fail | First-pass yield | Judge hard stops |
|---|---|---|---|---|---|---|---|
| r4 | 0/12 | 1/12 | 9 | 2 | 1 | 0.25 | — |
| r6 | 0/12 | 0/12 | 12 | 0 | 0 | 0.333 | 1 |
| r7 | 0/12 | 0/12 | 12 | 0 | 0 | 0.417 | 0 |

What changed from r6 to r7 on this read:

1. **Held:** both Done-when criteria stay at 0, now without any adjudicated split (r6 rested on the t9b-029 call).
2. **Fixed:** the t9b-029 keyword rebuttal (r6's closest call), the t9b-033 "described as" attribution (r6's only
   hard stop), the t9b-013 rim walk and shared ger, the brand "private journeys" line in two of three Mongolia
   samples, and one of two lunch "at/in" headings.
3. **Unchanged:** location prepositions and proximity in metas and headings ("near" vs "in", things drawn to the
   lake), day framing ("begins at", a whole day on foot), family-brand framing, and angle-brief words ("anchor",
   status lines) that read as article framing. The Lake Khövsgöl fresh-water figure in the source atoms still
   contradicts the angle brief (not counted, source data).
4. **New, mild:** a scope line on a later-day place (t9b-019), "near the Fort" in the t9b-033 title and meta, and the
   Paro days in the t9b-034 meta.

## Run metrics (runner)

- Prereg `w5-t9-r7`, run `df03038e-809d-4421-8de4-43e3988355c7`.
- Arm B **non-inferior**; failing claims per item **1.17** (arm B) vs **4.42** (control); upper bound of the
  difference **-1.76** against the margin of 4 (r6: 1.08 vs 4.83; r4: 2.0 vs 5.17).
- First-pass yield **0.417** against the 0.30 target: **met** (r6: 0.333, r4: 0.25). The judge passed t9b-006, 008,
  019, 020 and 025; the packets agree.
- Judge hard stops: **0** (r6: 1). Every packet shows hard stop False.
- Cost: writer 0.056 USD per object; run ledger **1.34 USD** (r6: 1.35).

## Conclusion

On the 12 samples r7 meets both AA-1169 Done-when targets again: contract text 0 of 12 and clear unsupported trip
promises 0 of 12, this time with no reviewer split and no adjudicated close call. First-pass yield rose to 0.417
(target 0.30), judge hard stops fell to 0, and the runner keeps arm B non-inferior at 1.17 failing claims per item vs
4.42 for control, for 1.34 USD. Every sample still carries at least one borderline item, mostly place words in metas
and headings, day framing and angle-brief or brand wording; the strongest is the "near the Fort" title in t9b-033.
The panel recommends the tech lead close AA-1169 on r6 + r7, with a non-blocking follow-up for those borderline
patterns (keep the seed's place word and day order in metas and headings; keep angle-brief words such as "anchor"
and status labels out of reader copy; keep SEO talk about the keyword out of the body).

No agency text in this folder beyond a few short neutral phrases of the synthetic test agencies.
