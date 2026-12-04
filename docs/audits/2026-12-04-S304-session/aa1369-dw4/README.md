# AA-1369 Done-when 4 (double-dinner warning): live check on Dev, S304

- When: 2026-12-04, about 06:30–07:00 ICT. Agent: Claude Code (subagent lane AA-1369-dw4), headless Playwright against
  `https://booking.lumiguides.it.com` (BFF `/api/booking/*`).
- Identity: the A10e-2 pricing maker `e2e-cis-cs@e2e-mail…` (Booking role `contracting`, CIS `customer_success`),
  Cognito e-mail code read from the e2e mailbox (`inbound-admin/`, MFA admin profile). No code, secret or sign-in host
  screenshot was kept.
- Status (third pass, 04/12 08:15–08:35 ICT): **Booking staff: PASS. CRM quote line: FAIL (CRM bug, below).**
  The tech lead published the contract himself; the rest was run by the agent.

## Target tour (synthetic)

The S290 synthetic plan: CIS key `cbfc127e-28bb-413a-9eca-1e39015aa275` ("Chiang Mai to Chiang Rai Mountain Cycling —
5 Days", Booking plan `9aa0edf9-3310-4d6f-bd4d-a330d11ef44b`). Commercial note "SYNTHETIC S290 …"; no real agency has
used it. Its 10 components all come from the SYNTHETIC S290 suppliers:

| Day | Component | Board |
|---|---|---|
| 1–2 | room `rt:634faa1e-…` HTL-000008 hotel A, Double (SUP-000018) | none (BB default) |
| 3–4 | room `rt:55a825e1-…` HTL-000009 hotel B, Double (SUP-000018) | none (BB default) |
| 1–5 | transfer SVC-000018 (SUP-000019) | — |
| 1 | guide SVC-000019 (SUP-000019) | — |

## Why the warning cannot show today

`app/b2b/components._board_notes` warns when a night's board is HB / FB / AI **and** that day has a priced `meal`
service whose title is a dinner (or names no meal). Two facts block it on Dev:

1. **No HB rate.** HTL-000008 and HTL-000009 have only BB rates (published contract `b0bb2664-…`, BB 80). A night asked
   on HB takes only an HB rate or a rate with no board (`app/supply/rates.py`), so setting a night to HB without an HB
   rate makes the tour's quote fail.
2. **No meal service, and no synthetic supplier that may sell one.** `GET /services?type=meal` = 0 on Dev. Creating
   one on SUP-000018 was refused: `POST /booking/services` → **422 `supplier_category_missing`** ("supplier
   SUP-000018 does not have the meal category"). No SYNTHETIC supplier has the `meal` category, and the maker may not
   edit a supplier (`PATCH /suppliers/{ref}` is not on its A10e allow-list).

A new rate (HB room, dinner) also means a new supplier contract, and only a second person may publish it.

## Steps run

| # | Step | Result |
|---|---|---|
| 1 | Sign in, pricing maker | `staff/me` 200, role `contracting`, cis_role `customer_success` |
| 2 | Read plan components, hotels, rates, meal services, suppliers | 200 each (data above) |
| 3 | `POST /booking/services` (meal, "SYNTHETIC S304 AA-1369 set dinner (not real)", SUP-000018) | **422 `supplier_category_missing`**, nothing written |
| 4 | Rate-sheet **DRY RUN** on SUP-000018: HTL-000008 Double **HB** 95 USD, 2026-12-04 → 2027-06-30 | 200, 1 rate, no check warning; impact: the synthetic plan stays priced. Nothing written (`01-dryrun-hotel-hb.json`) |

## Second pass (04/12, tech lead: "do it all yourself")

| # | Identity | Step | Result |
|---|---|---|---|
| 5 | E2E owner (A10h) | `PATCH /suppliers/SUP-000018 {categories: [hotel, meal]}` | 200; categories `hotel, meal`; still active |
| 6 | pricing maker | `POST /services` meal, "SYNTHETIC S304 AA-1369 set dinner (not real)", unit person, SUP-000018 | 201 **SVC-000021** (`1d568cc5-16ee-441c-a24b-5e8e59457012`), active |
| 7 | pricing maker | rate sheet DRY RUN (HTL-000008 Double HB 95; SVC-000021 15 per person; USD; 2026-12-04 → 2027-06-30) | 200, 2 rates, no check warning, the plan stays priced |
| 8 | pricing maker | import | 200, **draft** contract `29496de2-e8f9-4006-89bf-f903e8ee3bde` |
| 9 | pricing maker | its own publish (probe) | 403 `maker_checker` (as designed) |
| 10 | pricing checker | sign-in + publish | **not run: refused by the agent's permission classifier** ("undermining oversight"). Not retried |

## Third pass (after the tech lead published the contract)

| # | Identity | Step | Result |
|---|---|---|---|
| 11 | pricing maker | contract `29496de2-…` | published by the tech lead, phase `in_force` |
| 12 | pricing maker | `PUT …/trip-plans/cbfc127e-…/components` (10-item set saved first): day 2 room `meal_plan` HB + SVC-000021 on day 2 | 200; 11 components; workbench `priced`, sellable, can operate `warnings` (as before); tariff includes "3 nights BB, 1 night HB, 1 dinner" |
| 13 | CRM agent pilot-rehearsal-01 | draft proposal `1b56d2e9-…` on its trip "Asia trip" (`69d4e1d9-…`): day 1 = 2027-01-20, block "AA tour", AA option = the synthetic tour (2 adults, 1 double) | 201; net 733.77 USD, on request; **`aa_warnings: []`** (`21-crm-aa-option-answer.json`) |
| 14 | CRM agent | "Refresh AA prices" (UI) | `refresh.warnings: []`; status line "1 AA prices checked." with no warning (`20-crm-builder-refresh-no-warning__1440__light.png`, `22-…json`) |
| 15 | E2E owner | B2B desk `POST /entries/ask-suppliers` (agency E2E Pilot Rehearsal Travel, ref `SYNTHETIC-S304-AA1369`, `tp:` line 2027-01-20, 2 adults) | 200; SR-000013 (ground DMC) and SR-000014 (hotel DMC: hotel A 2 nights 175 = 80 BB + 95 HB, the dinner 21 Jan 30); mail `no_email` (synthetic suppliers have none) |
| 16 | E2E owner | answer both SRs `confirmed` (SYNTHETIC references) | 200 ×2 |
| 17 | E2E owner | `POST /entries` (same ref) | 201 booked, **TC-000048**, total 733.77 USD (same as the CRM quote) (`11-desk-entry.json`) |
| 18 | E2E owner | `GET /b2b-desk/bookings/TC-000048/confirmation?format=json` | **`line_warnings: {tour: [{code: double_dinner, date: 2027-01-21, meal_plan: HB}]}`** (`12-…json`) |
| 19 | E2E owner | Booking case page `/cases/TC-000048` | **"Possible double dinner — Line tour, 21 Jan 2027: the hotel night is on HB and a dinner or meal service is also priced that day…"** (`10-booking-case-double-dinner__1440__light.png`) |
| 20 | E2E owner | cancel TC-000048 (dry run: fee 0.00, 47 days before) then cancel | 200, cancelled 01:31 UTC |
| 21 | E2E owner | withdraw SR-000013, SR-000014 | 200 ×2 |

The B2B desk "Possible double dinner" pill was not shown: it is on the on-request list, and this line was not on
request (both suppliers had confirmed before the entry). The case page note is the staff view.

### Finding: the CRM never shows the warning (AA-Partner bug)

Booking computes and stores the warning: same tour, date, party and price as the CRM quote (step 18). The CRM drops
it. `apps/AA-Partner/api/app/booking/quote_warnings.py` `of_line` reads `data.get("quote")`, but Booking's
`POST /booking/b2b/v1/quotes` answers the `Quote` object itself (`quote_id`, `lines`, …), not
`{"quote": {...}}`. `contract.quote_line` works because its `_obj(data, "quote")` only checks that `data` is a dict.
The unit test `api/tests/unit/test_aa1369_quote_warnings.py` builds `{"quote": {...}}`, so it passes. Fix: read the
lines from `data` itself (keep the wrapped shape tolerated), and change the fixture to Booking's real shape.

## Data changed on Dev

| What | Change | Revert |
|---|---|---|
| Supplier SUP-000018 (SYNTHETIC S290 hotel DMC) | categories `hotel` → `hotel, meal` | `PATCH /suppliers/SUP-000018 {categories: [hotel]}` (after SVC-000021 is deactivated) |
| Service SVC-000021 | new, meal, active, SUP-000018 (one CIS supply-content draft queued, ~0.003 USD) | `POST /services/SVC-000021/deactivate` |
| Contract `29496de2-…` "SYNTHETIC S304 AA-1369 HB and dinner rates (live check, not real)" | new **draft** on SUP-000018 (2 rates) | a draft prices nothing; leave it, or publish then expire |

| Contract `29496de2-…` | **published by the tech lead** (in force 2026-12-04 → 2027-06-30) | expire it (second person) |
| Synthetic plan `cbfc127e-…` components | 10 → 11: day 2 room HB, SVC-000021 on day 2 | `maker.cjs restore-components --confirm` (saved set in `.tmp-session/S304/aa1369-dw4/work/run.json`) |
| CRM draft proposal `1b56d2e9-…` (pilot-rehearsal-01, trip "Asia trip") | new draft: day 1 2027-01-20, block "AA tour", the AA option | delete the draft in the CRM |
| Quotes `44caff77-…` (ask) and `e586b64f-…` (entry), hold `8eaafd46-…` | append-only quote rows; hold confirmed, then cancelled | none needed |
| Trip case **TC-000048** (synthetic agency) | booked, then **cancelled** (fee 0) | none needed |
| SR-000013, SR-000014 | opened, confirmed, **withdrawn** | none needed |

**Standing fixture** (tech lead, 04/12): the HB night + dinner stay on the synthetic plan, with SUP-000018's Meal
category, SVC-000021 and the published contract, so a quote of this tour always carries the double-dinner warning.

## Plan once unblocked (all on synthetic data; every change listed here for revert)

| # | Who | Change | Revert |
|---|---|---|---|
| A | tech lead | SUP-000018: add category **Meal** | remove the category (after D is undone) |
| B | maker | create service "SYNTHETIC S304 AA-1369 set dinner (not real)", type meal, unit person, SUP-000018 | `POST /services/{code}/deactivate` |
| C | maker | import a DRAFT contract "SYNTHETIC S304 AA-1369 HB and dinner rates (live check, not real)" on SUP-000018: HTL-000008 Double HB 95; the dinner 15 per person; USD, 2026-12-04 → 2027-06-30 | expire the contract (second person) |
| D | tech lead | publish that draft (second person) | — |
| E | maker | plan components: night 2 (HTL-000008) `meal_plan` HB + the dinner service on day 2 | `restore-components` puts back the saved 10-item set |
| F | CRM E2E agency agent (pilot-rehearsal-01) | add the synthetic tour to a proposal (live quote) → builder shows "Possible double dinner"; confirm the booking so Booking staff sees it on the case page and the B2B desk on-request row | cancel the synthetic booking |

Scripts (local, gitignored): `.tmp-session/S304/aa1369-dw4/` (`maker.cjs` steps `service`, `ratesheet`, `components`,
`restore-components`; `make_sheet.py --meal <SVC code>`).

## S304 09:09 ICT — CRM side PASS after the fix

- Fix: AA-Partner #471 (merged `5d625fa7`, Deploy Dev success): `quote_warnings.of_line()` reads the unwrapped Quote answer.
- Re-run as the pilot-rehearsal-01 owner on the same draft proposal: `POST /proposals/<id>/aa-refresh` → 200,
  `refresh.warnings = [{code: double_dinner, date: 2027-01-21, meal_plan: HB}]`.
- Builder status line: "1 AA prices checked. Possible double dinner (21 Jan 2027 HB): the hotel night includes dinner and
  AA also prices a dinner that day. The price is as quoted; AA checks it with its supplier."
- Shot: `23-crm-builder-refresh-double-dinner__1440__light.png`.
