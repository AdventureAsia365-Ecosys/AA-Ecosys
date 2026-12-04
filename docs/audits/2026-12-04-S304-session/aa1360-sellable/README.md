# AA-1360 Done-when (package-only tour: sellable, quote 2 adults, one supplier request): S304

- When: 2026-12-04, 08:32–08:36 ICT (01:32–01:36 UTC). Agent: Claude Code. Headless Playwright against
  `https://booking.lumiguides.it.com` and the CRM `https://portal.lumiguides.it.com`.
- Identities: the CRM E2E agent of the synthetic agency pilot-rehearsal-01 ("E2E Pilot Rehearsal Travel"), and the
  Booking E2E owner (A10h) for the staff reads and the clean-up.
- Status: **PASS**. Net 1,800 USD for 2 adults; exactly one supplier request, to the tour's DMC; no hold.

## Tour

CIS key `0323168d-ad63-4003-aff7-57d7b9f7c70d`, "Southern Laos: Wat Phou, Bolaven Plateau and the 4000 Islands — 5
Days". Booking plan `tp:c81c8b08-efb2-4371-806c-0b920fe65c43`. It is priced only by the package SVC-000020 of the
SYNTHETIC DMC SUP-000019 ("SYNTHETIC S290 AA-1149 ground DMC"; contract "Test DMC package rates (live check)", published
S303: adult 900, single supplement 250, child 600).

**Sellable switch:** made by the orchestrator with the tech lead's approval (04/12), price workbench `make_sellable`
→ sellable true, next step `done` (`.tmp-session/S304/aa1369-dw4/work/aa1360-sellable-on.json`). It stays sellable as
a **standing fixture**. Revert if ever wanted: the workbench action "Make not sellable" (the pricing maker may do it).

A note: this is a real CIS catalogue tour priced by a synthetic DMC. It counts as synthetic under the tech lead's S290
rule D0 (a catalogue key no real agency has used, synthetic commercial rows). Being sellable, it shows in every agency
tariff on Dev at the invented package nets.

## Steps

| # | Identity | Step | Result | Evidence |
|---|---|---|---|---|
| 1 | CRM agent | `GET /bff/aa/products/0323168d-…` | 1 component `tp:c81c8b08-…` (trip_plan), from price 1,465 USD | — |
| 2 | CRM agent | `POST /bff/trips/f50aa41d-…/aa-lines` on the agency's rehearsal trip "Asia, 3 nights": the tour, 2027-02-15, 2 adults, USD | 201, line `15ef5741-…`, AA pending; the CRM sync quoted it with `request_suppliers` (contract 1.15) | `11-crm-aa-line.json` |
| 3 | CRM agent | line state | `quoted`, supplier `waiting` (due 2026-12-05 01:32 UTC), **no hold** (`hold_id` null), 15–19 Feb 2027 | `11-crm-aa-line.json`, `30-crm-trip-aa-line-waiting__1440__light.png` |
| 4 | E2E owner | B2B desk › Supplier requests (all, since 01:31 UTC) | **exactly one new request: SR-000015**, agency E2E Pilot Rehearsal Travel, proposal ref `crm-line:15ef5741-…`, supplier **SUP-000019** (the package DMC), mail `no_email` (synthetic supplier) | `20-…`, `21-…png` |
| 5 | E2E owner | `GET /b2b-desk/supplier-requests/SR-000015` | one item: "Package 0323168d-…: 15 Feb 2027, 2 pax, quantity 2", **net 1,800.00 USD** (2 × 900) | `10-supplier-request-SR-000015.json` |
| 6 | E2E owner | withdraw SR-000015 (clean-up: no reminders / overdue notices on a synthetic request) | 200 | — |

The Price setup "Ready" state was shown in S303 and again at the orchestrator's switch (can operate `ready`).

## Data changed on Dev

| What | Change | Revert |
|---|---|---|
| Plan `0323168d-…` | sellable (orchestrator, tech lead approval) | workbench "Make not sellable"; kept as a fixture |
| CRM line `15ef5741-…` on the pilot agency's trip "Asia, 3 nights" (`f50aa41d-…`) | new AA line, quoted, no hold; the trip header now shows the AA tour | delete or release the line in the CRM |
| Quote `8a42f0ee-…` | append-only quote row | none needed |
| SR-000015 | opened by the quote, then **withdrawn** | none needed |

No hold or booking was created.
