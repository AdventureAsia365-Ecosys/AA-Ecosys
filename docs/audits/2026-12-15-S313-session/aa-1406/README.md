# S313 live check: AA-1406 and AA-1407 PR 2 (15/12/2026, 06:54–07:03 +07)

Read-only check of the CIS admin on Dev, `https://aa-cis.lumiguides.it.com`. Admin and API both ran
`dev-1a4b53747` (ECS rollout COMPLETED). That build includes AA-CIS-App #1885 (Send for approval, Today
"Sent for your approval", `/admin/today/to-publish`) and #1886 (the Review Queue would-publish filter). #1885 CI:
32 checks passed, 6 skipped.

The check used one headless Chromium with `--disable-gpu`, in three passes (`raw-run.json`, `raw-run-pass2.json`,
`raw-run-pass3.json`). Two roles were used:

- **Owner:** the Dev-only E2E owner (role `admin`, may write, publishes).
- **Writer:** the same session with View-as `custom_content_writer` (read only, `approval_required`).

A network guard let through only GET/HEAD/OPTIONS and POST/DELETE `/api/view-as/roles`. Results:

- The guard blocked 0 writes.
- There were 0 console errors and 0 responses with status ≥ 400 on the app.
- View-as was ended after every pass (`finalViewAsActive: false`).

Staff ids and e-mails in the JSON are redacted. No sign-in code or token was written anywhere.

## Results

| Item | Result | Evidence |
|---|---|---|
| AA-1406: the owner's Today has the content-to-publish tile in the approve band with a count | **PASS**. Tile `content_to_publish` "Sent for your approval" (VI "Chờ bạn duyệt"): approve band, counted, wait time 48 h, count 0. A count of 0 folds into "Nothing waiting in 7 queues". Its link opens `/admin/today/to-publish` with "0 waiting". The tile count equals `GET /api/admin/my-work/content-to-publish` (0). | `owner-today-empty-fold-en-desktop.png`, `owner-to-publish-{en,vi}-{desktop,mobile}.png`, `raw-run.json` |
| AA-1406: up to 5 named items that open the draft | **Not proven live (needs a write)**. Dev has no sent wording draft and no open fact draft. | — |
| AA-1406: the writer sends, an audit row is written, the owner's count goes +1 | **Not proven live (needs a write)**. Tests: `test_send_writes_one_mark_and_one_audit_row`, `test_only_a_current_mark_counts` | — |
| AA-1406: a save clears the mark | **Not proven live (needs a write)**. Tests: `test_send_again_after_a_save_writes_a_new_mark`, `test_the_save_flags_the_mark_and_a_new_draft_never_inherits_it` | — |
| AA-1406 safety: the writer's Today has no approve tile | **PASS**. Writer bands: approve none; work `review_assigned_to_me`, `supply_no_description`; the rest in watch. Total: "Nothing counted is waiting on you". | `writer-today-{en,vi}-{desktop,mobile}.png` |
| AA-1406 safety: a direct publish by the writer gets 403 | **Not proven live (needs a write)**. The draft API returns `publish_refusal: approval_required` to the writer. Tests: `test_aa1393_*` | `raw-run.json` writer.draftApi |
| AA-1406 safety: elephant-riding holds | **PASS on live counts**. There are 45 pending holds and 0 of those tours are in the to-publish list. `review_held_by_policy` is in watch, not counted, with no due time. The exclusion itself was not exercised (empty list) and the notification table was not read. See F1. | `raw-run.json` owner.elephant |
| AA-1406 safety: own drafts are excluded with two-person on | **Test only** (as the item asks): `test_the_viewers_own_drafts_are_excluded` | — |
| AA-1406: supply/AA content drafts are in watch for the writer and in approve for the owner | **PASS**. Owner: approve, 19 + 1, LATE. Writer: watch, not counted, no due, not late. | `owner-today-en-desktop.png`, `writer-today-en-desktop.png` |
| AA-1406: FE/BE key parity and new tests in CI | **PASS** (CI) | PR #1885 checks |
| AA-1406: role guide hand-off rows | **PASS**. `trang-role-guide.md` lines 71, 168 and 210 | — |
| Writer sees Send for approval instead of Publish | **Partial**. No Publish button, and the note says "…also press Send for approval…". The Send button is hidden in a read-only session (View-as), so it was not seen live. The owner sees Save, Run checks, Publish (disabled: checks failed) and Discard, and no Send. | `writer-draft-actions-en-{desktop,mobile}.png`, `writer-draft-{en,vi}-desktop.png`, `owner-draft-actions-en-desktop.png` |
| Would-publish filter (#1886) | **PASS, empty case only**. Facet 0, filtered total 0, the select shows "Would have published (0)", the Today watch tile `s1_decided_for_you` shows 0. | `owner-review-would-publish-en-desktop.png` |
| AA-1407 PR 2: the writer sees who approves and no refused publish button on a draft | **PASS**. The Send button was not proven (read-only View-as). | as above |
| AA-1407 PR 2: send a checked draft → owner count 1 → an edit withdraws it → 0 | **Not proven live (needs a write)** | — |
| AA-1407 PR 2: published text_sha equals the pinned sha | **Not proven** (needs a write; no such test or warning in #1885, F2) | — |
| AA-1407 PR 2: the writer's Today shows "waiting for approver", not LATE | **Partial**. No LATE: the tiles moved to watch. The labels are unchanged, and the Review Queue watch row still shows a due chip (F3). | `writer-today-en-desktop.png` |
| Mobile 390: no horizontal overflow (document and `main`) | **PASS** on every 390 capture | `raw-run*.json` |

## Findings (not fixed in this lane)

- **F1. Elephant rule is narrower than the Done-when.** #1885 excludes only a wording draft whose base version has
  the pending Review Queue row. An open fact draft on a held tour still counts
  (`test_a_fact_draft_counts_on_a_tour_with_a_pending_review`). Dev has 0 fact drafts, so this cannot be seen today.
  The tech lead should accept the rule or open a follow-up.
- **F2. AA-1407 PR 2 scope not shipped in #1885.** Send exists for tour wording only. Still missing:
  - Send on fact drafts, supply copy and AA content.
  - Send enabled only after checks pass. `SendButton` in `DraftSendControl.tsx` is disabled only when the draft is
    dirty, busy or already sent, and `send_tour_draft` does not check `checks_passed`.
  - An explicit Withdraw.
  - A warning or diff when the owner publishes a text whose sha differs from the sent one.
- **F3. Due chip on a writer's watch row (minor).** Repro: View-as Content writer, open `/admin/today`, Keep an eye
  on band. The row "Review Queue: ready to review" shows "due 31 Dec 2026". It is not counted and not late, but it
  reads as a deadline she cannot act on.
- **F4. Misleading empty state under a filter (minor UX).** Repro: owner, open `/admin/review?would_publish=1`. With
  0 matches the page says "Review queue is empty / Every tour has been reviewed" and "0 Pending", while 69 rows are
  pending.

## Not covered

Every write path: Send, save after send, publish, and the 403 curl. The lane is read-only, and View-as hides the
Send button by design. A writable custom-role session (or the tech lead by hand) is needed for the Send → count 1 →
save → 0 → publish sha chain.

Light theme only (no dark captures). Today desktop captures show the viewport, not the full page: the shell scrolls
inside `main`.

## Test data written

None.

Scripts: `.tmp-session/S313/aa1406/verify.cjs`, `verify_pass2.cjs`, `verify_pass3.cjs` (gitignored).
