# ADR 0023 — Provisional and final B2B quote: the final price follows the suppliers' confirmed nets

- **Status:** **Accepted.** The rule is the business owner's decision D4b at the meeting of 04/12/2026: option C,
  "when the DMC changes its price, apply it at once and report it to the agency, both when it rises and when it
  falls". It replaces the default A posted earlier on Jira PR-33 (question 4 of the PR-33 pipeline gap analysis: a
  lower price applies, a higher one waits for the agency's acceptance), which was never shipped. The tech lead
  approved building it on 04/12/2026 (S304, AA-1359) **with a legal guard** (decision 7: free cancel above an editable
  rise after the hold, seeded 8 %), from the meeting plan of the same day (S304 advisory, item "meeting-plan").
  **Decision 7 is superseded by the Note S305 at the end (05/12/2026, tech lead): no free-cancel right; the agency is
  told and decides.**
- **Amends:** [ADR 0005a](0005a-b2b-resale-warn-and-vnd.md) where it treats the quote as the binding price within its
  validity (the hold and the confirm present one `price_hash`): a hold may now hold a second quote, the final one.
- **Respects, unchanged:** [ADR 0005](0005-pricing-and-supplier-rates.md) (one pricing formula; the supplier net never
  leaves Booking), [ADR 0019](0019-b2b-only-ecosystem-model.md) (AA sells to agencies; the agency sets its own client
  price), data standards DM-6.8 (no agency or traveller name in supplier data) and DM-7.1 (retention row before the
  migration copy).
- **Sources:** gap analysis [PR-33 pipeline](../audits/2026-12-02-S302-session/pr33-b2b-pipeline-gap/README.md) §2.3
  and §4 question 4; the business owner meeting of 04/12/2026 (decision D4b,
  [meeting record](../audits/2026-12-04-S304-session/meeting-decisions.md)); the legal register
  ([register](../legal/register.md) section (c), row of 2026-12-04); contract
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
3. **It applies at once, lower or higher (D4b = C).** There is no agency acceptance step: a rise applies exactly like
   a fall (the legal guard of decision 7 adds a right to cancel, never a step before the price applies). AA reports every change to the agency: the hold answer carries the final quote (both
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

7. **Legal guard: free cancel above an editable rise after the hold.** *(Superseded by the Note S305 below: kept for the
   record.)* The new price applies with no further right
   only while the agency has not held it yet: a final quote made as the agency places its hold (`stage` at_hold) is
   simply the price it holds at. Once the hold is placed (`stage` after_hold), a rise of more than Booking's policy
   value `final_quote_free_cancel_increase_pct` (Pricing > Policy, approved by the administrator, maker-checked and
   audited like every policy value, seeded 8 %, at most 8 %: the legal maximum, which counsel may lower per market but
   never raise) over the total the agency held at (`held_total`; rises add up across
   final quotes of one hold) still applies at once, and gives the agency a **right to cancel the booking at no
   charge**. Booking keeps the right on the final quote row with the rise and the value it was judged with, writes an
   audit row, and reports it in `Hold.final_quote.free_cancel`; once given it stays for the hold, and the cancel of the
   booking then charges no fee (`fee_basis.free_cancel`). The CRM shows the right on the AA line and the builder row
   and rings the trip owner's bell once. The agency is told of every change, up or down, as before. The right has no
   response window and does not cover a partial cancellation: both are open points for counsel (legal register).

## Package travel note (EU / UK)

Under the EU Package Travel Directive and the UK Package Travel Regulations, the organiser of a package is the party
that sells it to the traveller. In AA's B2B model that is the agency (ADR 0019: AA sells to agencies, the agency sets
its client price and contracts with the traveller). The rules on price changes after the contract (the right to
revise only as the contract allows, the traveller's right to withdraw above a set rise) therefore bind the agency
towards its traveller, not AA towards the agency. AA's duty here is to report every change to the agency at once and
clearly, which decision 3 and 6 do; the agency informs its traveller under its own terms. Because the agency faces
its traveller's right to withdraw when a package price rises by more than 8 % (the figure of the EU directive and
the UK regulations), decision 7 mirrors it towards the agency: AA does not leave the agency carrying a cancellation
fee for a booking its traveller may leave free of charge. The 8 % is a policy value, not code, so it follows counsel's
advice per market. This is a design note, not legal advice: the business owner takes the legal question to counsel
(legal register, row of 2026-12-04).

## Consequences

- AA no longer absorbs a supplier's changed net silently; the agency sees every change, up or down, as soon as AA
  knows it.
- The agency carries the price risk between the provisional quote and AA's confirm; it can quote its client a margin
  that absorbs small changes or pass changes on under its own terms.
- A staff desk booking (AA staff keying a booking for an agency, AA-1075) is not re-priced: staff set that price
  under their own override and approval rules.
- Booking keeps a record per hold (`booking.b2b_final_quotes`, append-only) of both totals and the direction.
- AA carries the cancellation-fee risk of a booking whose price rose above the policy value after the hold (the
  supplier's own cancellation terms still apply to AA); the value is editable and audited.
- If the business owner later wants an acceptance step back, it is a new status and route in a later minor of the
  contract, and a setting for the threshold.

## Note — 05/12/2026 (S305): no free-cancel right; the agency is told and decides (supersedes decision 7)

- **Rule (tech lead, 05/12/2026):** when a DMC confirms at a new net, Booking still updates the agency price at once
  with the same AA margin (decisions 1 to 6 unchanged) and the CRM tells the agency, up or down, with the first quote
  and the new price ("AA updated the price after the supplier confirmed: +X (first quote A, now B). Review your client
  price."). The agency then decides what to do. There is **no free-cancel right and no percentage rule**: no "8 %"
  wording, no threshold, no zero-fee cancel path. A cancellation after a change follows the booking's normal
  cancellation policy and fees.
- **Why:** the tech lead prefers the agency to decide on clear, immediate information over a percentage rule AA
  applies for it. The package travel duty sits with the agency as organiser towards its traveller (section "Package
  travel note"); AA's duty is to report every change at once and clearly, which decisions 3 and 6 already do. Whether
  AA offers an agency anything beyond its normal cancellation terms is a commercial choice the business owner can make
  later; it is not built in.
- **What changes:** Booking stops computing and recording the right (the bk-083 columns `free_cancel` and
  `free_cancel_above_pct` stay, unused, false / NULL; no migration) and retires the Pricing > Policy value
  `final_quote_free_cancel_increase_pct` (its rows stay as history; the page no longer lists it). Contract
  [booking.b2b.v1](../contracts/booking.b2b.v1.openapi.yaml) minor 1.19 deprecates `FinalQuote.free_cancel`,
  `FinalQuote.free_cancel_above_pct` and `fee_basis.free_cancel` (still optional, never sent); `stage`, `held_total`
  and `increase_pct` stay as information. The CRM drops the "cancel at no charge" sentence, the free-cancel bell and
  its audit reason. The consequence "AA carries the cancellation-fee risk of a booking whose price rose above the
  policy value" no longer holds: AA's normal cancellation terms apply. The legal register row of 2026-12-04 is
  updated (removed, history kept).
- **Data filter, both ways, written down** with this note: data standards
  [02-data-management.md](../architecture/data-standards/02-data-management.md) section "B2B data filter policy"
  (agency to DMC: no traveller identity; DMC to agency: no supplier identity, contact, notes, answer reference, net or
  margin; the one exception is the service document after AA confirms), guarded by the contract field policy
  (`tools/contracts/check_contracts.py`) and by tests in AA-Booking and AA-Partner.
- **Sources:** AA-Booking and AA-Partner `docs/implementation-notes/AA-1355-no-free-cancel.md`.
