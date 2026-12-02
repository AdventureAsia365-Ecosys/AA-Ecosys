# AA-1169 r5 — lane l1169 (S301, 02/12/2026)

The three $0 changes the S300 agent panel proposed after the `w5-t9-r4` read (root
`docs/audits/2026-12-01-S300-session/aa1169-panel/README.md`, r4 section), and the pre-registration of the next
re-measure `w5-t9-r5`. No model was called; no paid job ran.

## What changed (AA-CIS-App, branch `fix/aa-1169-r5-sighting-geography`)

1. **Wildlife sightings.** Writer prompt `t9_write` v13 (only with `cis.t9.blog_claim_rule` on): wildlife a place "is
   home to" is never a sighting the trip delivers. Gate: F17 kind `wildlife_sighting` (setting
   `cis.t9.wildlife_sighting_mode`, CIS 515, seed shadow).
2. **Keyword geography and place words.** Prompt: each moment keeps its seed place word ("near", "on the way") and adds
   no closeness between places; the route starts at the first moment. A per-piece KEYWORD PLACE line when the agency
   keyword puts the search near / from / around a place (keyword words and a day number only). Gate: F17 kind
   `place_geography` (keyword geography, a start the seed does not give, a seed "near X" written as "at X"; setting
   `cis.t9.place_geography_mode`, CIS 515, seed shadow).
3. **Day-orientation lines.** The older F13_leak writer-instruction rule lets a line through that orients by the trip's
   own days and ties them to the trip ("This guide follows days 3 to 5 of the … journey"). The S234 case without that
   tie ("The pacing across days three to fourteen is designed well") still fires. No setting (a narrowing).

Not changed: "family audience only in the CTA and brand lines" (the other half of the panel's item 3) conflicts with the
AA-790 family-brand rule; that is the tech lead's brand-voice call.

## $0 replay on the stored arm-B drafts (counts only; the drafts stay in the gitignored session scratch)

| Run | New F17 findings (modes pinned to enforce) | Panel |
|---|---|---|
| r4 | t9b-029: 1 wildlife sighting + 4 keyword geography (2 body, title and meta warnings); t9b-020: 1 "at" for the seed's "near" | clear sighting; keyword geography and "at" vs "near" borderline |
| r3 | t9b-029: 1 keyword geography | borderline |
| r2 | none | — |

No finding outside the panel's own items on 36 drafts. With the seed defaults (shadow) the blocking F17 result is
unchanged on all three runs.

F13_leak blocking drafts, `origin/main` → this branch: r4 6 → 0, r3 8 → 6 (r3's real pipeline words and two
orientation lines without days stay), r2 6 → 1. Drafts passing the whole deterministic stack are unchanged (r4 1 of 12);
the next blockers are F4_seo_surface (8 of 12 on r4) and F13_repeat (7 of 12).

## Re-measure

`services/writer_proof/prereg/w5-t9-r5.json`, registered (lock entry): r4 copied except id, date and note; same 12
items, judge, instrument, metrics, decision and power; cap 5 USD, the run command uses 4.8 (r4 cost 1.38 USD). The W5
verdict reads the first draft only, so of the three changes only the prompt lines move r5's numbers; the gate replay
reports the new shadow kinds per draft.
