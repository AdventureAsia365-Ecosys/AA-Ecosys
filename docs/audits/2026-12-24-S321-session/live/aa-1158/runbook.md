# AA-1158: the last two agent-side Dev proofs (runbook, S321)

Prepared 24/12/2026 by lane l10 of S321 (Claude Code); **not run yet**. Two proofs are still open on this In Review
issue:

- **(a) Payout lock.** A payout to a SYNTHETIC supplier is refused while its bank account change is pending (409
  `bank_account_pending`, already shown on 24/11 in S290 and run again here), and is refused again for a while after
  the approval (409 `bank_payout_locked`).
- **(b) Ciphertext at rest.** The stored bank number is ciphertext in the database. S290 showed this once
  (`ciphertext_at_rest=true`, 2 rows). This run checks it again over every row, the newer test account included.

Every command fits on one line (WSL rule). Nothing here holds a secret, a token, an account id, an account number or a
person's e-mail. The orchestrator runs the commands. A subagent never runs them: they sign in E2E identities and write
to Dev.

## What the code does (AA-Booking main, read 24/12)

- Recording a payout (`POST /booking/supplier-bills/{bill}/payouts`, `app/ops/supplier_bills.record_payout`) runs its
  checks in this order:
  1. the bill must be approved (409 `bill_not_payable`);
  2. `bill_approvals.payer_checks`: the payer is not the person who entered the bill or last changed its amounts, and
     not its approver (403 `maker_checker`; the business owner is the exception, and her payout is flagged);
  3. **`bank_accounts.check_payout`**: 409 `bank_account_pending` while an account of the supplier waits for a
     decision, and 409 `bank_payout_locked` (with `until`) for **`supplier_bank_payout_lock_hours`** after the newest
     approval. That is the Booking setting under Pricing > Policy, 24 by default. The database refuses the same
     payout (`booking.supplier_payouts_bank_lock`);
  4. the agency payment gate (AA-1362);
  5. finally, a paid-on day in the future gets 422 `invalid_paid_on`.
- So the probe sends a paid-on day **30 days ahead**. Even if the bank lock wrongly let the attempt through, step 4 or
  step 5 would refuse it, and **no payout is ever recorded**.
- Who may approve a bank account (`bank_accounts.approver_kind`, DB trigger bk-071): the **business owner** (CIS marker
  `is_business_owner`), or the **tech lead** as the fallback (marker `is_owner`). `self_approval.eligible_session`
  refuses every Dev-only E2E identity, the E2E owner included, so the agent **cannot** approve (403
  `bank_approver_not_allowed`, by design). On Dev the code does allow the tech lead's own admin session. Approval is
  therefore a human step: the tech lead (fallback) or the business owner.
- Approval also needs a call-back note of at least 10 characters. It is refused with 409 `contacts_recently_changed`
  when the approver, or the person who entered the account, changed the supplier's contacts within
  `supplier_bank_contact_change_days` (Pricing > Policy, 30 by default).
- The bill detail (`GET /booking/supplier-bills/{bill}`) shows `payout_lock {state, until, hours}`. While the supplier
  is pending or locked, Pay is off with `actions.pay_blocker` = `bank_pending` / `bank_locked`.

## Records and identities

- **Suppliers**: the SYNTHETIC DMCs of S290, `SUP-000018` (hotel) and `SUP-000019` (ground). Both were made by the E2E
  pricing maker on the synthetic case `TC-000040`. The planning notes since S314 name the pending test account
  `•••• 9792` on SUP-000018. S290 entered `•••• 4920` on SUP-000019. Step 2 below reads which supplier really has the
  pending account.
- **Why not the simulated DMCs of S317–S320**: they have no bank account, so their payout lock is `none` and is never
  locked. Adding an account to one of them would put a bank row on a record that the real DMC list replaces later. Use
  the SYNTHETIC DMCs only.
- **Bill**: an approved bill of the target supplier that the E2E owner may pay: entered by the pricing maker, approved
  by the pricing checker (A10e-6), with a balance above 0. S290's `BIL-000002` (SUP-000019) was one. When step 2 finds
  none, step 4 makes one.
- **Identities** (root ADR 0006a, `tools/uat/lib/signin.cjs`):
  - `booking-owner`: the E2E owner (A10h), a plain administrator. It records the payout attempts and never approves a
    bank account.
  - `booking-pricing-maker`: enters the SYNTHETIC bill.
  - `booking-pricing-checker`: approves that bill.
- **Scripts** (local, `.tmp-session/S321/aa1158/`):
  - `payout_lock_probe.cjs`: steps `state`, `enter-account`, `make-bill`, `pending`, `wait-approved`, `locked`,
    `open-check`. Every write needs `--confirm`. Evidence JSON goes to `out/`.
  - `aa1158_bank_ciphertext_check.py`: a copy of AA-CIS-Infra main `db/scripts/aa1158_bank_ciphertext_check.py`.
  - `readonly_counts.sql`: reference counts.
  - All three pass `python3 .claude/hooks/pilot_pii_guard.py --check`.

## Commands for the orchestrator (in order)

| # | Command (one line, from the workspace root) | Expected |
|---|---|---|
| 1 | `aws sts get-caller-identity --profile aa365-sso --region us-west-1` | acc2 (the sign-in reads e-mail codes under `inbound-admin/`) |
| 2 | `node tools/uat/lib/signin.cjs booking-owner booking-pricing-maker booking-pricing-checker` | `signin: <who> signed in` or `saved session still valid` for each |
| 3 | `node .tmp-session/S321/aa1158/payout_lock_probe.cjs state` | One line per supplier, then `TARGET supplier SUP-0000xx; bill BIL-…` (or `bill none: run make-bill`). Writes `out/00-state.json` |
| 3a | only if step 3 says `TARGET none`: `node .tmp-session/S321/aa1158/payout_lock_probe.cjs enter-account --supplier SUP-000019 --confirm` | 201 pending, last 4 only, no full number in any response; the E2E owner's own approve gets 403 `bank_approver_not_allowed` |
| 4 | only if step 3 says `bill none`: `node .tmp-session/S321/aa1158/payout_lock_probe.cjs make-bill --supplier <TARGET> --case TC-000040 --confirm` | The maker enters `SYNTHETIC-S321-AA1158-<date>` (201) and the checker approves it (200). Prints the `BIL-` code. Run step 3 again to confirm it is listed as payable |
| 5 | `node .tmp-session/S321/aa1158/payout_lock_probe.cjs pending --bill <BIL> --confirm` | The bill detail shows `payout_lock.state=pending`, Pay off (`bank_pending`); the payout gets **409 `bank_account_pending`**; the bill has no new payout. `RESULT PASS` |
| 6 | **Human step** (see the next section): the tech lead or the business owner approves the pending account | The account is `approved`; the lock starts |
| 7 | `node .tmp-session/S321/aa1158/payout_lock_probe.cjs wait-approved --supplier <TARGET>` | Approved, none pending, `payout_lock.state=locked until <approved_at + setting hours>` |
| 8 | Within the window: `node .tmp-session/S321/aa1158/payout_lock_probe.cjs locked --bill <BIL> --confirm` | Detail `payout_lock.state=locked`, Pay off (`bank_locked`); the payout gets **409 `bank_payout_locked`** with `until`; no new payout. `RESULT PASS` |
| 9 | `tools/github/as-app.sh -- gh workflow run db-migrate.yml --repo AdventureAsia365-Ecosys/AA-CIS-Infra --ref main -f environment=dev -f mode=run-script -f script=db/scripts/aa1158_bank_ciphertext_check.py` | A run titled `run-script:db/scripts/aa1158_bank_ciphertext_check.py` starts. The script is `READ_ONLY = True`, so it does not wait for idle job tables |
| 10 | `gh run list --repo AdventureAsia365-Ecosys/AA-CIS-Infra --workflow db-migrate.yml --limit 3 --json databaseId,displayTitle,status,conclusion` then `gh run view <id> --repo AdventureAsia365-Ecosys/AA-CIS-Infra --log \| grep 'SCRIPT '` | Green run. `SCRIPT shape envelope_columns_ok=true plaintext_like_columns=0`; `SCRIPT envelope total_rows=<n ≥ 2> bad_alg=0 bad_key_id=0 short_wrapped_key=0 short_ciphertext=0 digit_runs=0 json_after_nonce=0 last4_visible=0`; **`SCRIPT verdict ciphertext_at_rest=true failed=none`** |
| 11 | Optional, after `until`: `node .tmp-session/S321/aa1158/payout_lock_probe.cjs open-check --bill <BIL>` | `payout_lock.state=open` (the lock ends by itself; no payout is recorded) |

Evidence: copy `.tmp-session/S321/aa1158/out/*.json` and the step 10 `SCRIPT` lines into this folder in the session
PR. The JSON holds only codes, statuses, the masked last 4 and times.

### If a step does not go as expected

- **Step 2 fails to sign in**: the WORKFORCE trigger or the E2E mailbox is off. Stop and report it; do not try another
  identity.
- **Step 3 prints `403` for a supplier**: the E2E owner lost a capability (`bill.read`). Read `staff/me` and stop.
- **Step 4 fails with `no live booking of … on TC-000040`**: the case was cleaned up. Make one SYNTHETIC agency case
  with `tools/uat/b2b-e2e.cjs --keep-case`, or take the bill of a `b2b-e2e` run on the target supplier (only a
  SYNTHETIC supplier with the pending account counts).
- **Step 5 answers 403 `maker_checker`**: the bill was entered or approved by the E2E owner. Pick another bill from
  step 3, or run step 4.
- **Step 8 answers 2xx**: a refusal failed. The far paid-on day still blocks the recording (422). If the script prints
  `ALERT: a payout was RECORDED`, void it at once: `POST /booking/supplier-payouts/{payout}/void` (Booking UI: the
  bill, Payouts, Void). Then report a security finding.
- **Step 8 runs after `until`**: the lock is over and the proof is lost for this approval. The next proof needs a new
  approved change (a new SYNTHETIC account entered with step 3a on the same supplier, then approved again).
- **Step 10 says `failed=…`**: stop, keep the run id and report. Do not re-run with a changed script.

## Steps only a person can do

1. **Approve the pending SYNTHETIC bank account** (step 6). The tech lead does it as the fallback approver (the code
   allows his admin session on Dev), or the business owner does it.
   - Where: Booking admin, Suppliers › `<TARGET>` › Bank account › Approve.
   - The note is a call-back line of at least 10 characters, for example "SYNTHETIC test account, no call-back needed
     (not a real supplier)".
   - Who: not the person who entered it, and not someone who edited the supplier's contacts in the last
     `supplier_bank_contact_change_days`.
   - Tell the orchestrator the approval time: step 8 must run within `supplier_bank_payout_lock_hours` of it.
2. **Business-owner self-approval, flagged** (Done-when "The business owner creates and activates a supplier: the row
   has `owner_self_approved = true`"). Only the business owner can do this: the E2E owner never self-approves, and the
   tech lead never self-approves.
   - Prerequisites: her first sign-in, the business-owner marker (set by the tech lead), and her TOTP.
   - What: she creates a SYNTHETIC supplier and activates it herself.
   - Check: `readonly_counts.sql` query 3 becomes ≥ 1. On 17/12 it was 0 rows.
3. If the business owner, not the tech lead, approves in step 1 an account she entered herself, the approval is also
   flagged `owner_self_approved`. That covers the bank-account part of item 2.

## After the proofs

- Comment on the issue with the run id of step 10, the codes and times from steps 5 and 8, and the state of item 2.
- The issue stays In Review until item 2 is done (skill `aa-ship`: an issue moves to Done only with live evidence).
- Cleanup is optional. The S321 bill is SYNTHETIC and can stay approved and unpaid. To clear it, the E2E owner
  cancels it: `POST /booking/supplier-bills/{bill}/cancel` with a reason. The approved SYNTHETIC account stays. It is
  the supplier's only approved account and holds no real money path.
