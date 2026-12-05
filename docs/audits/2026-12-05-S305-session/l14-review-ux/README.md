# S305 — Review Queue review workspace: before / after screenshots

Lane `l14-review-ux` (Claude Code, 05/12/2026). The CIS PR moves one review of the Review Queue from a 760 px drawer
to its own full-width page, `/admin/review/[id]` (implementation note in AA-CIS-App:
`docs/implementation-notes/AA-1376-review-ux.md`).

How these were taken: a local `next dev` of the lane branch, a throwaway page (not committed) that renders the real
components inside a stand-in for the admin shell (the dark 240 px rail and the empty 56 px top bar on the left and top
are that stand-in, not the real sidebar), Playwright with every `/api/admin/**` call answered from an invented
fixture: tour "Lakes and Copper Lanes of Quillmoor", five days, three findings that need a confirmation, two to check
against the source, one in the SEO meta, a saved draft v5 whose Day 4 and summary carry a stray word "gentle" (the
case the confirm step must catch). No Dev data, no backend. Widths 1440 / 1280 / 390, light and dark; the page itself
never scrolls sideways (overflow 0 at every width) and the console stays clean.

| File | What it shows |
|---|---|
| `before-drawer-1440-light.webp`, `before-drawer-1440-dark.webp`, `before-drawer-390-light.webp` | the drawer of today on the same fixture: ~45 % wide, the day text twice (highlighted preview, then a narrow textarea), the source day folded into an empty right half, "Save edits" at the top right |
| `after-1440-light.webp`, `after-1440-dark.webp`, `after-1280-light.webp` | the page: sticky header (tour, country, version, draft, "2 days to fix · 5 findings" with the count per severity, previous / next finding, tabs Days / Other fields / Source check), then each flagged day with the source day on the left and ONE editor on the right with the spans highlighted inside it, the findings in full words under it, and the sticky step bar at the bottom |
| `after-390-light.webp`, `after-390-dark.webp` | phone: the panes stack, the source day folds under the editor, the header scrolls away and the step bar keeps to three rows |
| `after-next-finding-1440.webp` | after J four times: "Finding 4 of 5", the page scrolled to Day 4, the meal line ringed in the editor and its row selected in the list |
| `after-editing-1440.webp` | while editing: "stunning" rewritten (its finding struck through, "Changed: save the draft to check it again"), the other highlight still on its words, the step bar on "Save draft" with "2 unsaved changes" and "Review and publish" disabled with "Save your draft first." |
| `after-confirm-1440-light.webp`, `after-confirm-1440-dark.webp`, `after-confirm-390-light.webp` | the confirm step: before / after of every changed day and field (the stray "gentle" in Day 4 and in the summary marked as added), the three confirmations with where each sits ("In Day 4"), Publish to Master disabled with "Tick the 3 confirmations above." |
| `after-other-fields-1440.webp` | the Other fields tab (name, summary, SEO text), out of the way of the days |

Live screenshots on Dev (a real held tour, signed in) are a step after the deploy: staff pages of CIS have no capture
before merge (AA-911).
