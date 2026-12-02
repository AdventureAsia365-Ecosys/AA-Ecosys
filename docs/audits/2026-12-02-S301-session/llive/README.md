# S301 lane llive: live steps on Dev (02/12/2026, about 06:40–06:50 +07)

Agent-run, through the staff web UIs and their BFF APIs, signed in as the Dev-only E2E owner (root ADR 0006a A10h,
a plain administrator, never the business owner): Booking staff admin and CIS admin, managed login with an e-mail
code from the E2E mailbox. The tech lead approved all three steps today. No account number was read or shown
(masked last 4 only).

## 1. OC-073 clean-up: the two SYNTHETIC supplier bank accounts: DONE

| Supplier | Account (masked) | Before | Action | After |
|---|---|---|---|---|
| SUP-000017 "SYNTHETIC S289 AA-1153 Lantern DMC B" | SYNTHETIC S289 Test Bank, •••• 0875 | pending, payout lock `pending`, E2E owner actions `withdraw: true`, `approve: false` | Bank accounts tab › Withdraw › reason "SYNTHETIC S301 clean-up: test account no longer needed (OC-073)" | **withdrawn** 23:41:45 UTC, payout lock `none` |
| SUP-000019 "SYNTHETIC S290 AA-1149 ground DMC" | SYNTHETIC S290 Test Bank, •••• 4920 | same | same | **withdrawn** 23:41:54 UTC, payout lock `none` |

Read back through `GET /booking/suppliers/{code}/bank-accounts` after the UI action: `1-oc073-bank-accounts.json`.
Screens: `1-oc073-sup17-bank-before.png`, `1-oc073-sup17-withdraw-dialog.png`, `1-oc073-sup17-bank-withdrawn.png`,
`1-oc073-sup19-bank-before.png`, `1-oc073-sup19-bank-withdrawn.png`.

## 2. AA-1181: "Run checks" on a hand edit with the article "a": PASS (FORBIDDEN_WORD no longer fires)

- Made a SYNTHETIC hand-made tour in the Content workspace: "SYNTHETIC S301 AA-1181 Run checks article test (live
  check, not real)", Taiwan, 3 days, supplier "SYNTHETIC S248 Supplier", tour `736c9e88-…`. Never published.
- Customer wording v1 with the article "a" in every field (subtitle "A three-day trip …", summary "a two-hour walk …
  a night … a morning …", itinerary "A walk of about two hours …", SEO meta, card text), Save draft, then **Run
  checks once** (job `revalidate` `f7bb8cee-…`, succeeded).
- Result (`GET /admin/tours/{id}/versions/1`): `failure_codes` = `META_TOO_SHORT`, `ITINERARY_STILL_COMPRESSED`;
  **no `FORBIDDEN_WORD`**; brand audit `pass`, `brand_audit_codes` []. Before the fix (S300 F1) the same kind of copy
  failed on FORBIDDEN_WORD every time. The two remaining codes are content checks of this short test copy
  (SEO meta length, itinerary detail), not the article bug.
- The UI shows "Checks did not pass: fix the text and run them again" (it does not list the codes).
- Cost: 3 judge calls (`s1_judge`), **0.001886 USD**, logged in `shared.llm_call_log` (job llm-calls API).
- Clean-up: the tour was retired right after (`PATCH /admin/tours/{id}/trash` → 200, state `retired`,
  `published_at` null): it never reached TripPlanner.

Files: `2-aa1181-wording-with-article-a.png`, `2-aa1181-checks-result.png`, `2-aa1181-run-checks-result.json`.

## 3. AA-1189 prep: pending deny rule for Thailand: WAITING for the second person

- Booking › Agency tiers › "E2E Pilot Rehearsal Travel" › Commercial › New assortment rule: A country, `TH`, Deny,
  note "S301 live proof of the Tour left out table (temporary, restored right after)" › Save as pending.
- Rule `e3134419-7d92-4077-84c2-5c1f72d9c8f0`, status **pending** ("Needs a second person"). Before: preview offered
  844 of 844, rules = S300's restore (in force) and S300's deny (superseded).
- Not approved by the agent and not by any other E2E account (by design).

Approve here (tech lead, own session): `https://booking.lumiguides.it.com/pricing/agency-tiers/commercial?partner=b47e17be-6e4a-4258-99f8-456f9ece7428`
→ Assortment rules › row "Country TH: denied" (Pending) › Approve.

Files: `3-aa1189-commercial-before.png`, `3-aa1189-new-rule-drawer.png`, `3-aa1189-deny-th-pending.png`,
`3-aa1189-pending-rule.json`.

### After the approval (orchestrator)

1. Reload the Commercial page: "Catalog tours offered" should read 807 of 844 and the **Tour left out** table should
   list the hidden Thailand tours by **title** (linked to the catalog), key in small type below (#364). Screenshot the
   table (1440 light, plus 390) into this folder.
2. Enter the restore rule as the E2E owner: New assortment rule › A country › `TH` › Remove the rule, note
   "S301 restore after the Tour left out proof" (API: `POST /booking/pricing/partner-assortment`
   `{scope: country, effect: inherit, country_code: TH}`), and have the tech lead approve it on the same page.
3. Confirm 844 of 844 offered again and no hidden rows (preview `hidden: []`); screenshot.

## Dev data

Created: tour `736c9e88-…` (retired), its wording v1, one revalidate job; assortment rule `e3134419-…` (pending).
Changed: two SYNTHETIC bank accounts pending → withdrawn.
