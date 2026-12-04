# ADR 0023 — Provisional and final B2B quote: the final price follows the suppliers' confirmed nets

- **Status:** **Accepted.** The rule is the business owner's question 4 of the PR-33 pipeline gap analysis, default A
  (posted on Jira PR-33); the tech lead approved building it on 04/12/2026 (S304, AA-1359). The business owner may
  revise the rule later; its one threshold is a pricing policy value, so a change needs no code.
- **Amends:** [ADR 0005a](0005a-b2b-resale-warn-and-vnd.md) where it treats the quote as the binding price within its
  validity (the hold and the confirm present one `price_hash`): a hold may now hold a second quote, the final one.
- **Respects, unchanged:** [ADR 0005](0005-pricing-and-supplier-rates.md) (one pricing formula; the supplier net never
  leaves Booking), [ADR 0019](0019-b2b-only-ecosystem-model.md) (AA sells to agencies; the agency sets its own client
  price), data standards DM-6.8 (no agency or traveller name in supplier data) and DM-7.1 (retention row before the
  migration copy).
- **Sources:** gap analysis [PR-33 pipeline](../audits/2026-12-02-S302-session/pr33-b2b-pipeline-gap/README.md) §2.3
  and §4 question 4; contract [booking.b2b.v1](../contracts/booking.b2b.v1.openapi.yaml) minor 1.18; AA-Booking
  `docs/implementation-notes/AA-1359.md`, AA-Partner `docs/implementation-notes/AA-1359.md`.

## Context

PR-33 rule R3: AA's published price is a reference; the final price follows what the suppliers confirm for the
real request. Since AA-1357 AA asks its suppliers before the agency quotes its client, and since AA-1358 AA confirms
a booking only once every supplier said yes. A supplier may confirm **at a new net**. Until now Booking kept that net
on the supplier request and AA absorbed the difference: the quote stayed the binding price.

The change crosses two repos (Booking prices and holds, the CRM shows and decides) and the contract between them.

## Decision

1. **Every B2B quote is provisional until AA confirms.** The CRM never calls an AA quote "binding" or "final"; the
   price an agency books at is the one its hold holds when AA confirms.
2. **The final quote.** When every supplier line of a held quote has confirmed (the AA-1358 gate would pass) and at
   least one confirmed at a new net that changes a line price, Booking makes a new quote from the confirmed nets with
   **the same margin**: each line keeps its own price-to-net ratio (the rule's margin, the season uplift, the child
   share and the agency discount stay in it); the quote's FX lock stays. It has its own `price_hash`. The new net of a
   supplier request is the supplier's total for every item of the request; its change is shared over the request's
   lines by their priced net. Booking makes it after a supplier answer, when the agency places a hold on an answered
   quote, after staff withdraw a request, and in any case just before an agency confirm (in its own transaction): the
   suppliers can become "all confirmed" in more than one way, and a confirm never books at the provisional price then.
3. **Lower applies at once; higher needs the agency again.** A final total at or below the provisional one applies at
   once: the hold holds the final quote. A rise above the pricing policy value `final_quote_accept_increase_pct`
   (Pricing > Policy, seeded 0 = any rise) waits: AA does not confirm until the agency accepts the final price. An
   agency that declines lets the hold go; nothing was booked, so nothing is charged, and AA thanks the suppliers.
4. **One hold, one price at a time.** A hold holds one quote. When a final quote applies or is accepted, the hold is
   re-pointed to it, so every later step (the confirm hash, the trip case total and costs, the cancellation fee, the
   vouchers, the agency invoice) follows the final price without a second code path.
5. **The contract.** `booking.b2b.v1` 1.18: `Hold.final_quote`, `POST /holds/{hold_id}/final-quote/accept` (the final
   hash) and `/decline`, the Problem errors `final_quote_not_accepted` (on confirm) and `final_quote_not_pending`, and
   the event `hold.final_quote`. Prices and hashes only: never a net, a margin or a supplier.
6. **The CRM follows the hold.** The agency's AA lines take the final quote's hash and AA cost when it applies or is
   accepted, so the "Bookings with AA" price-mismatch flag compares AA's invoice with the final price. A higher price
   is decided by the owner or agent (the same permission as a confirm), on the AA line or, before the client accepts a
   proposal, on the proposal; meanwhile the client cannot accept the AA items.

## Consequences

- AA no longer absorbs a supplier's higher net silently; the agency sees and decides it before AA confirms.
- A lower net reaches the agency without a step.
- A staff desk booking (AA staff keying a booking for an agency, AA-1075) is not re-priced: staff set that price
  under their own override and approval rules.
- Booking keeps a record per hold (`booking.b2b_final_quotes`) of both totals, the policy value used and the
  agency's decision.
