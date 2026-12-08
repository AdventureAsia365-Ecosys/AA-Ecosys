# AA-1355 — Any party size, one traveller included: root docs (S308, Jira PR-35 item 1)

Inventory and code decisions: AA-Booking `docs/implementation-notes/AA-1355-fit-any-party.md`.

## Decisions

- Contract `booking.b2b.v1` **1.21 is behaviour only** (no schema change): a party below every supplier pax band or
  hand price row is quoted from the smallest one; an add-on below `min_pax` is quoted; `minimum_not_met` is not used
  for a new decline. The supplier's minimum is an AA staff note, never a field or a line warning: the new invalid
  sample `quote-warning-supplier-minimum-invalid.json` keeps it out of `LineWarning`.
- ADR 0024 gets **Note S308** (no decision changed; the party size joins the DMC-side terms). Open question for the
  tech lead recorded there: whether a solo traveller should be priced from a DMC-filled "1 traveller" band rather than
  the smallest band, and the single supplement for a traveller alone.
- Legal register row 2026-12-08 records the business owner's rule; the 2026-12-02 "group size on request" no longer
  applies (stated in the new row, the old row kept as history).

## Changed

- `docs/contracts/booking.b2b.v1.openapi.yaml` (1.21 note, `/add-ons` text, `AddonItem.min_pax`, `decline_code`),
  three samples, `docs/contracts/supply.place_addons.v1.md` (`min_pax` meaning).
- `docs/adr/0024-contract-driven-b2b-policies.md` (Note S308).
- `docs/guides/business-owner-onboarding-and-pricing.md` + `.vi.md` (any-party paragraph; "On request for the group
  bands" removed), `docs/guides/booking-price-setup.md` + `.vi.md` (hand version below its smallest row).
- `docs/legal/register.md` (decision row).

## Tradeoffs

- CIS tour content (`group_size`, for example "Min 2") and the TripPlanner tour page / day add-on cards still show a
  minimum; they are reported for follow-up (CIS content decision; TripPlanner display), not changed in this slice.

## Should know

- Verified: `tools/contracts/check_contracts.py` (0 errors), `tools/docs/check_frontmatter.py`, `check_adr_index.py`,
  `check_docs_text.py` on the changed pages.
