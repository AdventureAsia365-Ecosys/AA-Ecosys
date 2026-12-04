# ADR 0023 — Provisional and final B2B quote: the final price follows the suppliers' confirmed nets

- **Status:** **Accepted.** The rule is the business owner's decision D4b at the meeting of 04/12/2026: option C,
  "when the DMC changes its price, apply it at once and report it to the agency, both when it rises and when it
  falls". It replaces the default A posted earlier on Jira PR-33 (question 4 of the PR-33 pipeline gap analysis: a
  lower price applies, a higher one waits for the agency's acceptance), which was never shipped. The tech lead
  approved building it on 04/12/2026 (S304, AA-1359).
- **Amends:** [ADR 0005a](0005a-b2b-resale-warn-and-vnd.md) where it treats the quote as the binding price within its
  validity (the hold and the confirm present one `price_hash`): a hold may now hold a second quote, the final one.
- **Respects, unchanged:** [ADR 0005](0005-pricing-and-supplier-rates.md) (one pricing formula; the supplier net never
  leaves Booking), [ADR 0019](0019-b2b-only-ecosystem-model.md) (AA sells to agencies; the agency sets its own client
  price), data standards DM-6.8 (no agency or traveller name in supplier data) and DM-7.1 (retention row before the
  migration copy).
- **Sources:** gap analysis [PR-33 pipeline](../audits/2026-12-02-S302-session/pr33-b2b-pipeline-gap/README.md) §2.3
  and §4 question 4; the business owner meeting of 04/12/2026 (decision D4b); contract
  [booking.b2b.v1](../contracts/booking.b2b.v1.openapi.yaml) minor 1.18; AA-Booking
  `docs/implementation-notes/AA-1359.md`, AA-Partner `docs/implementation-notes/AA-1359.md`.

## Context

PR-33 rule R3: AA's published price is a reference; the final price follows what the suppliers confirm for the
real request. Since AA-1357 AA asks its suppliers before the agency quotes its client, and since AA-1358 AA confirms
a booking only once every supplier said yes. A supplier may confirm **at a new net**. Until now Booking kept that net
on the supplier request and AA absorbed the difference: the quote stayed the binding price.

The change crosses two repos (Booking prices and holds, the CRM shows it to the agency) and the contract between
them.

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
   Each supplier answer is priced in once: a hold that already holds a final quote is priced again only from an answer
   given after that final quote was made, so the backstop, a retried confirm or a later withdraw never move a price
   AA already reported.
3. **It applies at once, lower or higher (D4b = C).** There is no agency acceptance step and no threshold: a rise
   applies exactly like a fall. AA reports every change to the agency: the hold answer carries the final quote (both
   totals, each line's final and provisional price, the direction) and the agency feed gets `hold.final_quote`. A
   confirm presenting the provisional hash books at the final quote, so the agency is never sent back for a price it
   does not decide.
4. **One hold, one price at a time.** A hold holds one quote. When a final quote is made, the hold is re-pointed to it,
   so every later step (the confirm hash, the trip case total and costs, the cancellation fee, the vouchers, the
   agency invoice) follows the final price without a second code path.
5. **The contract.** `booking.b2b.v1` 1.18: `Hold.final_quote` (status `applied`, direction `lower` / `higher` /
   `unchanged`) and the event `hold.final_quote`. Prices and hashes only: never a net, a margin or a supplier.
6. **The CRM tells the agency.** The agency's AA lines take the final quote's hash and AA cost when it applies, so
   the "Bookings with AA" price-mismatch flag compares AA's invoice with the final price. The AA line shows the final
   price next to the provisional one with the change ("AA updated the price after the supplier confirmed: +/- X"),
   and the trip owner's bell rings; a builder version whose client choice AA holds shows the same notice.

## Package travel note (EU / UK)

Under the EU Package Travel Directive and the UK Package Travel Regulations, the organiser of a package is the party
that sells it to the traveller. In AA's B2B model that is the agency (ADR 0019: AA sells to agencies, the agency sets
its client price and contracts with the traveller). The rules on price changes after the contract (the right to
revise only as the contract allows, the traveller's right to withdraw above a set rise) therefore bind the agency
towards its traveller, not AA towards the agency. AA's duty here is to report every change to the agency at once and
clearly, which decision 3 and 6 do; the agency informs its traveller under its own terms. This is a design note, not
legal advice: the business owner takes the legal question to counsel.

## Consequences

- AA no longer absorbs a supplier's changed net silently; the agency sees every change, up or down, as soon as AA
  knows it.
- The agency carries the price risk between the provisional quote and AA's confirm; it can quote its client a margin
  that absorbs small changes or pass changes on under its own terms.
- A staff desk booking (AA staff keying a booking for an agency, AA-1075) is not re-priced: staff set that price
  under their own override and approval rules.
- Booking keeps a record per hold (`booking.b2b_final_quotes`, append-only) of both totals and the direction.
- If the business owner later wants an acceptance step back, it is a new status and route in a later minor of the
  contract, and a setting for the threshold.
