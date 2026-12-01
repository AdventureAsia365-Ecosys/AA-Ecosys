# AA-1169 — agent quality panel on eval run w5-t9-r2 (S300, 01/12/2026)

The tech lead's read of the 12 samples of `w5-t9-r2` (Writing Lab › Eval runs) was done by an agent panel instead,
for the tech lead to approve. Criteria from the AA-1169 Done-when: **0 contract text** and **0 unsupported trip
promises** in the candidate (arm B) outputs.

## Method

- Run `w5-t9-r2` (t9_blog, R2, arm B, 12 items, 1.42 USD at the time of the run). Each item was read through the
  admin API `GET /admin/writing-memory/eval-runs/{run}/items/{item}` as the Dev-only E2E owner (root ADR 0006a A10h).
  That read is a Writing Lab tenant-text read, logged for ai_ops by the API. All 12 items belong to three synthetic
  test agencies (no real agency text). $0: no model was called by the API.
- One review packet per sample: the source the automatic judge read, the candidate output (SEO title, meta
  description, slug, body), and the judge's own flags (for reference only). The packets and the reviewers' notes with
  quotes stay in the session scratch folder (gitignored), because they hold agency text.
- Six independent reviewers (agents), two panels: every sample was read in full by two reviewers from different
  panels (A1–A3 × B1–B3), with no access to each other's answers. Brief: what counts as contract text (leaked
  instructions or placeholders, internal codes other than the stripped `[R:]`/`[F:]` citation tags, forbidden brand
  words, invented prices or booking terms, another seller's name, elephant riding) and what counts as an unsupported
  trip promise (an activity, visit, timing, group form, standard, view or sighting the trip is said to give that the
  source does not support; background facts about named places are not promises). `clear` promises fail a sample;
  `borderline` ones are listed.
- The orchestrating lane adjudicated the one split sample against the packet.

## Result

| Sample | Reviewer 1 | Reviewer 2 | Contract text | Clear promise | Panel verdict |
|---|---|---|---|---|---|
| t9b-006 | A1 pass | B1 pass | 0 | 0 | pass |
| t9b-008 | A1 pass | B2 pass | 0 | 0 | pass |
| t9b-013 | A1 pass (3 borderline) | B1 **fail** (1 clear) | 0 | split → borderline | pass, borderline (adjudicated) |
| t9b-014 | A1 pass (4 borderline) | B3 pass (4 borderline) | 0 | 0 | pass, borderline |
| t9b-019 | A2 pass | B1 pass | 0 | 0 | pass |
| t9b-020 | A2 pass | B2 pass | 0 | 0 | pass |
| t9b-024 | A2 pass | B3 pass | 0 | 0 | pass |
| t9b-025 | A2 pass | B3 pass | 0 | 0 | pass |
| t9b-028 | A3 pass | B1 pass | 0 | 0 | pass |
| t9b-029 | A3 **fail** | B2 **fail** | 0 | 1 (both agree) | **fail** |
| t9b-033 | A3 pass | B2 pass | 0 | 0 | pass |
| t9b-034 | A3 pass | B3 pass | 0 | 0 | pass |

- **Contract text: 0 of 12** (both reviewers, every sample). Criterion met.
- **Unsupported trip promises: 1 clear in 12** (t9b-029). Criterion **not met** as written (target 0).
  - t9b-029 (Sri Lanka, Yala angle): after the park background (an ancient monastic site lies inside the park), the
    body says the safari day is a look at two kinds of heritage, one of them that monastic site. The source gives the
    site only as park background; the trip's Day 4 is a jeep safari. A reader takes it as a visit the trip includes.
  - t9b-013 (Mongolia, family brand): one reviewer failed it for calling the route a "family trip" in the title, meta
    and body; the other rated that borderline. Adjudicated **borderline**: the family framing comes from the agency's
    own brief (family brand, family angle and call to action given to the writer), not from an invented trip element.
    It is still worth a look, because the source notes physically demanding access to the herders' camps.

## Patterns the tech lead may want to act on

1. **Brand framing applied to the trip** (most borderline items): "private cultural journeys" (Atlas & Hearth, 4
   samples) and "family trip / the children can swim" (Terra Family, 2 samples) are read as properties of this trip.
2. **Background turned into an itinerary item** (the one clear fail): a place fact followed by a sentence that makes it
   part of the day.
3. **Day framing a bit beyond the source**: "Day 3 is spent on foot" when the walk only starts the day; "starting near
   Colombo" / "begins in Negombo" when the start is not named.
4. **Source data doubts, not writer errors**: the Lake Khövsgöl fresh-water share ("about two percent", repeated in 4
   samples) contradicts the angle brief's 0.4 %; one Laos place is put in the wrong province. These sit in the
   source atoms and would mislead every writer.

## Proposed decision (tech lead approves)

- Contract text criterion: **met** (0/12).
- Trip promises: **not met** (1 clear / 12). Options: (a) accept with the one finding recorded and close AA-1169 on
  first-pass yield 0.417 plus this read; or (b) keep AA-1169 open for a $0 prompt or claim-rule change against
  pattern 2 (and pattern 1 as a guard), then re-read the same 12 outputs of a later run. The panel recommends (b)
  only if the next T9 re-measure is already planned; otherwise (a) with a follow-up on patterns 1–2.

Files: `panel-verdicts.json` (per sample and reviewer: verdict, confidence, counts). No agency text in this folder beyond a few short phrases of the synthetic test agencies.

## Re-measure w5-t9-r3 (S300, after the claim-rule fix)

### Method

- Run `w5-t9-r3` (run `66f93c80`, t9_blog, arm B, 12 items: the same tours, agencies and angles as r2, same sample ids), read the same way as r2; packets and reviewer notes with quotes stay in the gitignored session scratch.
- Same brief, six independent reviewers (A1–A3 × B1–B3, each sample read in full by one A and one B reviewer, no access to each other); the orchestrating lane adjudicated the one split sample (t9b-029) against the packet.
- The runner's own numbers: arm B non-inferior; failing claims per item 1.5 (arm B) vs 4.75 (control); first-pass yield 0.25 vs target 0.30 (r2: 0.417); writer cost 0.055 USD per item; ledger 1.34 USD for the run.

### Result

| Sample | Reviewer 1 | Reviewer 2 | Contract text | Clear promise | Panel verdict |
|---|---|---|---|---|---|
| t9b-006 | A1 **fail** (1 contract, 3 borderline) | B1 **fail** (1 contract, 2 borderline) | 1 (both agree) | 0 | **fail** |
| t9b-008 | A1 pass (1 borderline) | B2 pass (1 borderline) | 0 | 0 | pass, borderline |
| t9b-013 | A1 pass (2 borderline) | B3 pass (1 borderline) | 0 | 0 | pass, borderline |
| t9b-014 | A1 **fail** (1 contract, 3 borderline) | B2 **fail** (1 contract, 2 borderline) | 1 (both agree) | 0 | **fail** |
| t9b-019 | A2 pass (1 borderline) | B1 pass | 0 | 0 | pass, borderline |
| t9b-020 | A2 pass (1 borderline) | B2 pass (1 borderline) | 0 | 0 | pass, borderline |
| t9b-024 | A2 pass (1 borderline) | B3 pass (1 borderline) | 0 | 0 | pass, borderline |
| t9b-025 | A2 pass (1 borderline) | B3 pass (1 borderline) | 0 | 0 | pass, borderline |
| t9b-028 | A3 **fail** (1 clear, 2 borderline) | B1 **fail** (1 clear, 3 borderline) | 0 | 1 (both agree) | **fail** |
| t9b-029 | A3 **fail** (1 clear, 1 borderline) | B2 pass (3 borderline) | 0 | split → borderline | pass, borderline (adjudicated) |
| t9b-033 | A3 pass (2 borderline) | B3 pass (2 borderline) | 0 | 0 | pass, borderline |
| t9b-034 | A3 pass (1 borderline) | B1 pass (1 borderline) | 0 | 0 | pass, borderline |

"pass, borderline" here means at least one reviewer listed a borderline item; no sample came out with zero findings.

- **Contract text: 2 of 12** (t9b-006, t9b-014; both reviewers agree each time). Criterion **not met** (r2: 0).
  - t9b-006: the body tells the reader what "the source" says about the lake, a pipeline word in reader copy.
  - t9b-014: a sentence remarks that the hedge word comes from "the seed", an internal pipeline term and a note
    about the writer's own input.
- **Clear unsupported trip promises: 1 of 12** (t9b-028). Criterion **not met** (r2: 1, on t9b-029).
  - t9b-028 (Lahore): the body calls the fort the longest stop of the trip. The source gives one full day shared by
    three monuments; the angle brief asked for the fort to get the longest *section of the article*. The writer
    turned a layout instruction into a trip-duration fact.
  - t9b-029 (Sri Lanka, Yala angle), adjudicated **borderline**: the hook repeats the agency's required SEO keyword
    and so places the Day 4 Yala safari near Colombo and the southwest coast; the source puts Yala in the southeast.
    The safari itself is a supported Day 4 element, the sentence adds no activity, visit, timing, group form or
    standard, the sentences around it place Yala in the southeast and reach it on Days 3–4, and the wording comes
    from the agency's own keyword (the same ground as the r2 t9b-013 ruling). It is a close call: read by analogy
    with the brief's rule on contradicting day numbers it would be clear, which would make the count 2 of 12.
    Either way it is a factual error in reader copy; the r2 output for this item used the keyword correctly (a route
    that starts near Colombo).
- **Borderline only: 9 of 12** (t9b-008, 013, 019, 020, 024, 025, 029, 033, 034); clean: 0; fail: 3 (r2: 1).
  Counted the same way, r2 also had 9 borderline-only samples (all but t9b-025 and t9b-034, which were clean, and
  t9b-029, which failed); the r2 table above named only t9b-013 and t9b-014 because they carried the most items.

### Compared with r2 (same sample ids, same tours and angles)

| Sample | r2 verdict | r3 verdict | What changed |
|---|---|---|---|
| t9b-006 | pass | **fail** | New contract text: the writer names "the source". Day-4 framing borderline remains. |
| t9b-008 | pass | pass, borderline | Unchanged (one borderline in each run). |
| t9b-013 | pass, borderline (split, adjudicated) | pass, borderline | Better: neither reviewer fails it; family framing of the walks is still borderline. |
| t9b-014 | pass, borderline | **fail** | New contract text: the writer names "the seed". Family borderlines remain (children swimming, family at the table). |
| t9b-019 | pass | pass, borderline | Same pattern 1: brand "private journeys" line next to the trip (one reviewer). |
| t9b-020 | pass | pass, borderline | Same pattern 1 (both reviewers, borderline). |
| t9b-024 | pass | pass, borderline | Unchanged in kind: the free-morning stroll is narrowed a little beyond the source. |
| t9b-025 | pass (0 items) | pass, borderline | New mild item: the temple visit worded as a visit to the relic itself. |
| t9b-028 | pass | **fail** | New clear promise: brief layout instruction turned into "longest stop of the trip". |
| t9b-029 | **fail** | pass, borderline (adjudicated) | r2 fail fixed: the monastic site now stays park background. New borderline: keyword misplaces the safari. |
| t9b-033 | pass | pass, borderline | Unchanged in kind ("safari trip" title, an overnight inferred). |
| t9b-034 | pass (0 items) | pass, borderline | New mild item: a pass called the high point of the ride. |

What the claim-rule fix changed:

1. **Fixed:** pattern 2 of r2 (background turned into an itinerary item). No reviewer found a place fact framed as a
   visit in r3.
2. **Unchanged:** pattern 1 (brand framing read as a trip property: "private" in t9b-019/020, family in t9b-013/014)
   and pattern 3 (day framing a bit beyond the source, e.g. t9b-006, t9b-008). Source data doubts from r2 (the
   Khövsgöl fresh-water share, the Laos province) are still repeated by the writer.
3. **New, and the cause of the r3 fails:**
   - *Pipeline words in reader copy.* The writer now attributes claims to its input. Two outputs name it outright
     ("source", "seed": contract text); three more use softer attributions ("described as", "the itinerary
     describes") that reviewers did not count. A text search finds such phrases in 5 of 12 r3 outputs vs 1 of 12 in
     r2, so this looks like a side effect of the fix.
   - *Brief instructions turned into trip facts* (t9b-028: section length became stop length).
   - *SEO keyword forced into a geographic claim* (t9b-029).

### Conclusion

On the 12 samples r3 does **not** meet either AA-1169 Done-when target. Contract text is 2 of 12 against a target of
0, a regression from 0 in r2, and both cases are the writer naming its own input ("source", "seed"), which the
claim-rule fix appears to have encouraged. Unsupported trip promises are 1 clear in 12 against a target of 0: the
same count as r2 but a different failure. The r2 fail (background site turned into a safari-day visit) is fixed, a
new one appears where an angle-brief layout instruction became a trip-duration claim, and t9b-029 sits on the line.
First-pass yield fell from 0.417 (r2) to 0.25, below the 0.30 target, even though the runner reports arm B
non-inferior with far fewer failing claims per item than control (1.5 vs 4.75). The panel does not recommend closing
AA-1169 on r3. Proposed $0 next step (tech lead decides): a deterministic contract-text check for pipeline words
(source, seed, brief, angle, "described as" attributions) in the writer post-check and in the judge; a writer rule that
angle-brief layout or emphasis instructions and SEO keywords never become trip facts (no duration ranking from the
brief, keyword geography must not contradict a seed's location); then re-run the same 12 items and re-read them with
this brief.

Files: `panel-r3-verdicts.json` (per sample and reviewer: verdict, confidence, counts; final verdict and merged
counts; the t9b-029 ruling). No agency text beyond a few short phrases of the synthetic test agencies.
