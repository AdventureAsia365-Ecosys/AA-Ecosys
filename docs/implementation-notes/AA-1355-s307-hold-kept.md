# AA-1355 — contract booking.b2b.v1 1.20: the hold kept after a price change and 409 final_quote_changed (S307)

Root half of the lane b2b stage 2 slice (root ADR 0024 decisions 7c, 7d and 12). Booking: migration bk-089 and the
code PR (`apps/AA-Booking/docs/implementation-notes/AA-1355-hold-kept-409.md`); AA-Partner: the CRM reads both
(`apps/AA-Partner/docs/implementation-notes/AA-1355-hold-kept-409.md`).

## Decisions

- **Minor 1.20, additive**: `FinalQuote.hold_kept_until` (optional, nullable date-time) and the Problem error
  `final_quote_changed` (409 on `POST /holds/{hold_id}/confirm`) with two Problem fields, `price_hash` (already there)
  and `final_quote` (new, the `FinalQuote` object). ADR 0024 decision 10 had planned these for 1.19; 1.19 shipped the
  free-cancel removal alone (S305), so they land in 1.20.
- **An expired hold keeps 410 `hold_expired`**: the brief asked for "409 when the hold expired"; the contract has
  answered 410 since 1.0 and the CRM maps it to "expired, re-quote". Changing the status of an existing code would break
  1.x readers for no gain.
- **Review round 1** (text only, no schema change): the kept time and the extension follow the earliest DMC price
  lapse counted from each DMC's answer; an extension never runs past it (existing 409 `extend_limit`); a DMC price
  hold that lapsed before the price was passed on makes the confirm `supplier_not_confirmed` with the line `waiting`
  and no `due_at` (no new `SupplierRequestState` value: the CRM's enum and its CHECK stay as they are);
  `final_quote_changed` applies to a live hold only and 410 `hold_expired` is checked first; totals are compared, not
  lines, so a line-level rise inside a lower total can be confirmed with the old hash (said in the contract so the CRM
  knows). The confirm text now reads "the final total is higher than the total that replaced hash names".
- **A 1.19 reader stays valid**: the new error reads as a refused confirm (nothing booked), the new field is optional.
  ADR 0024's consequence still holds: Booking and the CRM ship in one wave so the agency gets the clear message.

## Changed

- `docs/contracts/booking.b2b.v1.openapi.yaml` (version 1.20, description, confirm description, Problem enum and
  `final_quote`, `FinalQuote.hold_kept_until`), three samples (a kept hold, the 409 body, a 409 body carrying the
  staff-only DMC basis: rejected), `docs/contracts/README.md` (the 1.20 row text).

- Review round 2: the 1.20 extend text and the info paragraph say the supplier price hold caps an extension only
  once a final quote passed a new price on (the hold of a provisional quote, suppliers pending, is not capped); the
  confirm text gives the full order (unknown hash 409 `price_changed`, then 410, then `final_quote_changed`) instead
  of "whatever hash is presented"; ADR 0024 gains "Note S307" (decision 12 wins over 7c's "never shorter", the
  extension cap scope, the per-agency source, and the open "DMC states no hold" question with options).

## Tradeoffs

- One new code instead of reusing `price_changed`: `price_changed` sends the CRM to re-quote (which asks the suppliers
  again); after a rise it must only re-read the hold.

## Should know

- `python3 tools/contracts/check_contracts.py` and its unit tests pass locally (0 errors).
- For the tech lead: the brief's "409 when the hold expired" is kept as the existing 410 `hold_expired` (deviation to
  acknowledge).
- Review round 3: the `/extend` description says a capped extension still uses up the hold's one extension, however
  little time the ceiling leaves (no minimum gain; a threshold would be a new policy value). Two items wait for the
  tech lead before the wave ships: Note S307 lets decision 12 shorten an expiry the hold already had (ahead of 7c's
  "never shorter"), and the open "DMC stated no price hold" question (option a, b or c).
