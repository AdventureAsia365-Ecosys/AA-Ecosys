---
id: OPS-08-s300-aa1189-live-proof
title: "S300 AA-1189 live proof: hand price quote, owner self-approval, assortment deny"
description: "Agent-run live checks on Dev, 01/12/2026, for the three AA-1189 items that had no live evidence: a quote that pins a hand price version, a business-owner self-approval, and one denied country for a test agency."
type: report
status: active
owner: nghiep
audience: [engineer, agent]
applies_to: [ecosystem]
last_reviewed: 2026-12-01
review_every_days: 30
related: [AA-1189]
---

# S300 AA-1189 live proof (01/12/2026, from about 06:40 +07)

Live on Dev: Booking API and staff admin of S299 (#357 on top), CRM web / API of S299 (Partner #424).

## Data used (all synthetic)

| What | Value |
|---|---|
| Test agency | "E2E Pilot Rehearsal Travel" (Booking partner `b47e17be…`), the synthetic pilot rehearsal agency |
| Hand-priced tour | "Luang Prabang Temples, Kuang Si and Pak Ou Caves — 4 Days" (Laos, tour key `f63c3ce9…`): no components, no version before |
| Hand price version | v1 "SYNTHETIC S300 AA-1189 hand price (live proof)", b2b USD, travel 1 Jan – 31 Mar 2027: 1 pax 610.00, 2–4 pax 480.00, 5–8 pax 420.00 per person, single supplement 150.00, child 360.00 / 315.00 |
| Assortment rule | country Thailand (TH) **deny** for the test agency, note "SYNTHETIC S300 AA-1189 D2 live proof …" |
| Maker of both | the Dev-only E2E owner (root ADR 0006a A10h: a plain Booking administrator, never the business owner) |

## Results so far

| # | Proof | Result | Evidence |
|---|---|---|---|
| 0 | Maker-checker on both rows | **PASS** | The maker approving its own rule: 403 `own_row`; its own version: 403 `maker_checker`. The Dev-only E2E pricing checker (holds `pricing.approve` and `price_version.approve`) is refused 403 `e2e_read_only` on the rule (assortment approval is not on its allow-list) and 403 `e2e_synthetic_only` on the version (it may decide only the E2E pricing maker's versions). The read-only E2E admin: 403 `e2e_read_only` on both. `api-1-pending.json` |
| 1 | Quote pins the hand price version | **WAITING** for one approval of v1 by a second person (no E2E identity may approve it by design, row 0) | `1-booking-hand-version-pending.png` (v1 waiting for approval, "This tour has no components: once approved, its agency (b2b) rows are the price agencies are quoted in their dates"); `1-crm-hand-tour-not-sold-yet.png` (the agency's look-up today: "AA does not sell this tour to agencies yet") |
| 2 | Business-owner self-approval of a hand price | **BLOCKED (by design)** | Only the business owner's own session can self-approve (`app.auth.self_approval.eligible_session` refuses Preview, every Dev-only E2E writer, the E2E test user and the E2E owner; `GET /staff/me/self-approval` answers `is_business_owner: false` for the E2E owner and the E2E admin). Both switches are in force (`owner_self_approval_allowed`, `owner_self_approval_partner_prices_allowed`, value true). Audit log › Business-owner self-approvals has 0 entries |
| 3 | D2: deny one country, the agency stops seeing it, restore | **WAITING** for one approval of the deny rule, and **found bug F1** | Baseline: preview "offered 844 of 844", CRM search Thailand 37 tours, "Bangkok" 8 tours (`1-crm-search-bangkok-before.png`), AA prices 14 rows: 7 Philippines + 7 Thailand (`1-crm-aa-tariff-before.png`) |

### F1: the Commercial panel opened for nobody

`/pricing/agency-tiers/commercial` answered "You do not have access to this page" to the E2E owner, an administrator
(`1-booking-commercial-no-access-bug.png`), while its API answered 200. Cause: the staff admin's page rules
(`frontend/lib/rbac.ts` `PAGE_RULES`) are an allow-list and #357 added the page without a rule, so every role was
denied. The Commercial panel is the only screen that approves an assortment rule, so D2 could not be operated from the
staff admin. Fix: AA-Booking branch `fix/aa1189-commercial-page-rule` (rule `pricing.read`, as the agency tariff; a new
guard test fails when any staff page has no rule).

## Second pass (01/12 about 12:15 +07, after the tech lead approved v1 and the deny rule)

| # | Check | Result | Evidence |
|---|---|---|---|
| 3 | Deny Thailand in force for the test agency | **PASS** | Booking preview: offered **807 of 844**, rule TH deny (`2-booking-commercial-deny-th-in-force.png`, the page opens since #359). Agency side (CRM, the agency owner): catalogue search Thailand **37 → 0**, "Bangkok" **8 → 0** (`2-crm-search-bangkok-after-deny.png`); (the product look-up of the Thailand tour "Bangkok, Phuket … 12 Days" answers 404 also after the restore: that tour is not sellable, so it proves nothing about D2 and is not counted); AA prices **14 → 10 rows**: the 7 Thailand rows are gone (`2-crm-aa-tariff-no-th-hand-rows.png`) |
| 1a | Hand price version is the agency price | **PASS** | v1 published; tour made sellable on its commercial form (the bulk "make sellable" skips a tour without components: `no_components`); the agency's AA prices list the Laos tour from v1: 610.00 (1 pax), 960.00 (2 pax), 2100.00 (5 pax) |
| 1b | Agency quote pins v1 | **Quote made after the F2 fix (Booking 0.19.0)**: CRM line on the rehearsal trip quoted 13:27 +07, 960.00 USD for 2 adults (2 × 480, the v1 2–4 pax row), valid to 15 Dec; the product look-up now offers `tp:<plan>`. **PASS**: DB Migrate run-script `aa1189_quote_pin_check.py` (run 46591121805, read only): quote `b9f19537…`, 1 line, service date 2027-02-10, availability on_request, b2b_price 960.00, `price_version_id` = v1 `7104eff6…`, provisional false, `verdict pinned=true` (`pin-check.txt`). Before the fix: blocked by bug F2 | The agency's product look-up answered the tour with **no component**, so no quote can be asked. F2: `GET /b2b/v1/products` built the whole-plan component (`tp:`) only for a plan with components. Fix: AA-Booking branch `fix/aa1189-hand-price-product-component` (red / green tests). After it is live: the quote, then `db/scripts/aa1189_quote_pin_check.py` |
| UI | Commercial "Tour left out" shows raw keys | **Fixed on a branch** | AA-Booking `fix/aa1189-commercial-hidden-tour-titles`: catalog title linked to the tour, key below, fallback text |

The restore rule "inherit Thailand" was made by the E2E owner and approved by the tech lead (~12:55 +07).

## Third pass: D2 restored (01/12 about 13:00 +07)

| Check | Result | Evidence |
|---|---|---|
| Restore in force | **PASS** | Rule "Country TH: rule removed" in force, the deny superseded; preview offered **844 of 844**, no country rule (`3-booking-commercial-restored.png`) |
| Agency sees Thailand again | **PASS** | CRM search Thailand **37**, "Bangkok" **8** (`3-crm-search-bangkok-restored.png`); AA prices **17 rows**: 7 Philippines, 7 Thailand, 3 Laos (`3-crm-aa-tariff-restored.png`) |
| "Tours in its tariff: 3 priced" (was 1) | **Explained** | The 3 are Tropical Jewels (Philippines, component prices), Chiang Mai to Chiang Rai (Thailand, back after the restore) and the SYNTHETIC hand-priced Laos tour (v1, sellable since ~12:15 for the quote proof). The "1" seen at approval was Tropical Jewels alone: Thailand denied and the Laos tour not yet sellable. It drops to 2 when the Laos tour goes off sale and v1 is withdrawn |

## Clean-up (01/12 about 13:35 +07)

- The Laos tour is off sale again (commercial form, `sellable=false`, by the E2E owner).
- The agency released its SYNTHETIC AA line (`POST lines/{id}/aa/release`, the agency's own action): line
  `cancelled`, AA status `released`.
- v1 withdrawn by a second person (the tech lead, ~13:40 +07; the maker cannot withdraw a published version):
  "Prices in force today: No published version" (`4-booking-v1-withdrawn.png`).
- Final check (~13:45 +07): preview 844 of 844, CRM search Thailand 37 / "Bangkok" 8, the Laos tour's product look-up
  404 again, AA prices back to **14 rows, 2 priced tours** (7 Philippines, 7 Thailand) (`4-crm-aa-tariff-final.png`).

## Verdict

| # | Proof | Verdict |
|---|---|---|
| 1 | A Booking quote for a hand-priced tour pins the price version | **PASS** (after bug F2 was fixed: Booking #363, 0.19.0) |
| 2 | One business-owner self-approval of a hand price, flagged in Audit log › Business-owner self-approvals | **BLOCKED by design**: only the business owner's own session qualifies |
| 3 | Deny one country for a test agency, the agency stops seeing and selling it, restore | **PASS** (after bug F1 was fixed: Booking #359) |

**Proof 2, what the business owner does** (switches `owner_self_approval_allowed` and
`owner_self_approval_partner_prices_allowed` are on): sign in to the Booking staff admin with her own company account →
Pricing › Price setup → a tour without components → Versions → New version (a SYNTHETIC label, one b2b row) → Submit →
**Approve (self)**. The version is published with `owner_self_approved` and the entry appears in Audit log ›
Business-owner self-approvals. A second person then withdraws it.

Fixes found by this proof: F1 Commercial page rule (#359), F2 hand-priced product component (#363), the Commercial
"Tour left out" table showing tour titles instead of keys (#364).

## Fourth pass: "Tour left out" shows titles (#364), 01/12 about 19:10 +07

Read only (page loads and GETs as the Booking E2E staff `e2e-booking`).

| Check | Result | Evidence |
|---|---|---|
| #364 merged | **PASS** | AA-Booking #364 merged 06:18 UTC, merge commit `0d0582b2` |
| Backend deployed | **PASS** | `aa-booking-dev-api` task def 191, image `0d0582b2`; `/booking/health` 200, version 0.19.0, `git_sha` `0d0582b2` |
| Staff admin deployed | **PASS** | `aa-booking-dev-admin` task def 92, image `fdf4fcdb` (#368), which contains `0d0582b2`; `GET /api/healthz` answers `sha` `fdf4fcdb`. The live JS chunks of the Commercial page hold the new cell (`hidden-tour-title`, "Title not in the catalog", the VI text) |
| Table shows tour titles live | **NOT-TESTABLE live** | The table renders only when the preview hides at least one tour (`CommercialView.tsx:197`). Since the restore, the preview for E2E Pilot Rehearsal Travel answers offered 844 of 844 with `hidden: []`, and the same is true for all 27 agencies, so no row exists to show (`5-booking-commercial-no-left-out-pr364.webp`) |
| Titles are rendered (code) | **PASS (code)** | `backend/app/b2b/assortment.py` `_titles()` adds `title` to each row shown (one catalog read; a catalog error leaves `title` null). `CommercialView.tsx:211-235` `HiddenTourCell`: title linked to `/catalog/trip-plans/<key>`, the key in small mono type below it, "Title not in the catalog" when null. Unit tests `test_aa1189_assortment.py:236-254` cover both cases |

Live proof needs a tour or country deny rule in force for a test agency, which takes a second person to approve. Not
done here because this pass was read only.

## Steps that were planned (done, see above)

1. Ship the F1 fix (staff admin only).
2. A second person (tech lead) approves, in Booking: v1 of the hand-priced tour (Price setup › the tour › Versions) and
   the Thailand deny rule (Agency tiers › E2E Pilot Rehearsal Travel › Commercial).
3. Agent: sellable on, one AA line from the agency's CRM trip (= a Booking quote through the agency channel), the D2
   checks from the agency side, then sellable off and the pending "inherit Thailand" rule (the restore).
4. DB check (read only): AA-CIS-Infra `db/scripts/aa1189_quote_pin_check.py` prints `price_version_id` of each quote line.
5. A second person approves the restore rule and withdraws v1; agent re-checks that Thailand is back (844 of 844, 37).
6. Proof 2 needs the business owner herself (see above).
