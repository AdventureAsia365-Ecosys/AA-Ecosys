# S313 CON-44 load: every existing sheet, SKU and photo source into CIS (15/12/2026, evening)

The tech lead's rule for CON-44 (S313): load all the data the content team already has (27 tour sheets, 618 tours,
the SKU sheet, 12 photo folders) into the system first, then send one Jira reply that lists only what the source
lacks. This page holds the counts of that load on Dev. It has no sheet or folder ids, no e-mails and no supplier
contacts. The per-tour lists stay in the session folder and go to the content team with the CON-44 reply.

## What shipped first

| Change | Result |
|---|---|
| AA-CIS-App #1903 (Upload reads every tab, lists dropped columns, keeps the source columns) | merged `f20ca3e6`, deployed to api + worker + admin, first-pass 2/2 |
| CIS migration 546 (Upload and sheet backfill settings) | applied; `/health/ready` reports schema 546 |
| Root #1303 (catalogue: Upload and sheet backfill settings and route) | merged `c258cfed` |

## Sheet backfill (empty fields only, never over existing text)

- 119 tours / 149 fields filled, in 8 countries. A second run writes 0 (idempotent).
- 11 low-confidence sheet-to-tour pairs were checked by two independent review passes:
  - 9 applied. LK-034 and LK-036 had been crossed by the matcher and were re-paired before the write.
  - 2 left out: LA-40 and LA-46 (the day count differs from the CIS tour).

## Tours missing from CIS

| Outcome | Count | Detail |
|---|---|---|
| New tours loaded | 97 | Sri Lanka 91 (43 of them without a price in the sheet), Laos 3, Taiwan 3 |
| Duplicates bypassed | 3 | Laos: the tour already exists in CIS |
| Refused for source gaps | 35 | Philippines 25, Pakistan 1, Sri Lanka 4, Taiwan 4 (no itinerary or a one-line itinerary); Taiwan 1 (no day count) |

## Removal list ("delete tours" tab)

- 13 CIS tours set inactive: the 11 China tours of the list plus 2 duplicate copies of them. Reversible
  (`/activate`).

## SKUs

- Tours with a SKU: 6 → 132 (backfill from the SKU sheet Match rows) → 162 (2 more exact matches once the new tours
  existed).
- Left for the content team: 46 SKU rows with no tour found, 7 SKU rows that match several tours with the same name.

## Reconcile (sheet tours ↔ CIS tours, 618 sheet tours)

| Measure | Before | After |
|---|---|---|
| Matched | 473 | 551 |
| Missing | 137 | 48 |
| Removal-list tours still active | 11 | 0 |

The 48 still missing: 35 real source gaps (the refused rows above); 9 loaded but not matched by the offline tool
(8 Maldives tours that sit in the Sri Lanka file, whose tab name gives a second country, plus 1 duplicate row); 3 Laos
duplicates.

## First write (S1) of the 97 new tours

- 97 / 97 succeeded, approved and published automatically.
- Cost 5.45 USD (writer 5.04 USD); 1 error call out of 4,940 calls.

## Independent fidelity audit of all 97 written tours

Four workflow runs, each an audit pass plus an adversarial verify pass against the full source text.

| Finding | Count |
|---|---|
| Invented price | 0 |
| Wrong duration | 0 |
| Medium | 1: Taiwan Wuling Sixiu loses day 3 (the source repeats the heading "Day 3 Itinerary"; the writer's day plan keeps the first, empty block). Follow-up in S314 |
| Low | 11 (for example 3 tours say "with lunch" where the source excludes meals) |
| Copy defects | 4 (customer copy says "described in the source" or similar) |

A first-pass finding ("15-minute boat" on a Maldives tour) was a false alarm: that pass cut the source text short,
and the full source has the sentence. Rewriting the Taiwan tour did not fix day 3, which led to the root cause above.

## Photos

- The photo sources were re-synced one at a time: 12 / 12 succeeded, 5,942 photos stored.
- Tours with photos: 206 → 208. Sri Lanka photos attached to a tour: 29 → 46.

## Tour data completeness (CIS, 1,014 active tours, after the load)

| Measure | Value |
|---|---|
| Live | 837 → 929 |
| Never published | 119 → 25 |
| Overview | 72 % |
| Highlights | 62 % |
| Inclusions | 83 % |
| Exclusions | 51 % |
| Price text | 67 % |
| Group size | 19 % |
| Best time to go | 11 % |
| Activities | 23 % |
| SKU | 16 % |
| Photos | 21 % |
