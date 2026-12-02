# Business owner input

Requirements, research and answers from the business owner, mirrored as text so they live in Git next to the code they
drive. The originals stay in the business owner's research folder on Google Drive ("AI-gent-for automation works").
The folder link is **not** written here: this repo is public and the folder is shared by link. The tech lead and the
orchestrating agent keep the link in their private notes.

## Index

| Date | Item | Original (Drive file) | Repo copy | Sync state |
|---|---|---|---|---|
| 2026-12-02 | Jira PR-33, B2B business pipeline: three rules + the pipeline sheet | `AA B2B Booking Pipeline.pdf` (01/12) | [pr33-b2b-pipeline.md](pr33-b2b-pipeline.md) | Text mirrored 02/12. Gap analysis: root `docs/audits/2026-12-02-S302-session/pr33-b2b-pipeline-gap/` (Vietnamese), Linear epic AA-1355 |
| 2026-12-02 | Answers to the 15-question decision page (S300) | Decision page database (`answers`) | [answers-2026-12-02.md](answers-2026-12-02.md) | 13 of 15 answered, read 02/12 18:00 ICT |
| 2026-10-18 | Partner CRM product spec | `partner-crm-spec.md` | [../partner-crm-spec.md](../partner-crm-spec.md) | Repo copy is newer: identical text plus §12 errata (S247, 22/10). Drive copy not edited (read-only to the agent) |
| 2026-09-23 | Adventure Asia PRD and Technical Spec [Final] | `Adventure Asia PRD and Technical Spec Doc [Final].pdf` | [`docs/AAA/`](../../AAA/) | Same PDF |
| 2026-08-17 | Channel output structures, writing formulas, TOFU/MOFU/BOFU, Itinerary F1, marketing pack v2 | Google Sheets / Docs / zip | Not mirrored | Early content-pipeline inputs (2026-08); superseded by the shipped CIS writers. Linked from the Linear export where used (AA-406, AA-407, AA-462, AA-469, AA-525) |
| 2026-05 | Stage folders (trip content edit, market preference, SEO strategies, media and social content, tenant brand identity tests) | Drive sub-folders | Not mirrored | Early research for the CIS stages |

## How to keep it in sync

1. When the business owner adds a file to the folder or a Jira item points to one, mirror its text here (remove
   personal data, bank details and anything that is not public-safe) and add a row to the index.
2. When the repo copy changes (errata, decisions), the repo copy wins; note it in the sync column.
3. Decisions taken from these inputs go to Linear (issue or comment) and, for architecture, to an ADR.
