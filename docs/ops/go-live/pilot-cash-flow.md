---
id: PROD-01-pilot-cash-flow
title: Pilot cash flow and break-even
description: How money moves for one pilot booking (the agency pays AA, AA pays the DMC, AA never absorbs a supplier fee), when each payment falls due, what the month-end close and the accountant export are, and the inputs and formula of the break-even point, with placeholder numbers only.
type: explanation
status: active
owner: nghiep
audience: [owner, engineer, cto, cio, agent]
applies_to: [aa-booking-dev-api, aa-cis-api, ecosystem]
last_reviewed: 2026-12-24
review_every_days: 30
related: [PROD-01-go-live-gate, PROD-01-pilot-service, FIN-01, FIN-02-howto, GUIDE-12-booking, GUIDE-12-owner-pricing, GUIDE-15-stakeholders]
nav: operations
lang: en
---

# Pilot cash flow and break-even

This page explains the money of the pilot: who pays whom for one booking, when each payment falls due, how a month is
closed, and how many bookings a month AA needs to cover its costs. The service side is the
[pilot service model](pilot-service-model.md).

> [!WARNING]
> Every amount in the worked example is a **placeholder**, marked "placeholder". Data on Dev is simulated (rehearsal
> prices, synthetic agencies), so no Dev figure is a real price, margin or forecast. Replace each placeholder with the
> live value named in its row before the business owner uses the result.

Every term and deadline below is a **default** that a setting or a business-owner decision changes; the setting is
named in each row. Booking settings live in Booking › Supply › **Pricing policy** or in the agency's billing terms,
and a second person approves each change.

## The legal frame

- **Legal entity: being confirmed** (Australia or Dubai). The tax treatment, the keep period of accounting records
  and the invoice wording follow the law of the country where that entity is registered, confirmed by counsel or the
  accountant (go-live gate line GL-26). This page cites no country's law as AA's law.
- **Currency: USD.** Agencies are quoted, invoiced and pay in USD (CIS setting **Enabled currencies**). Supplier
  contracts keep their own currency; Booking converts them with the approved FX rate.
- **Tax: prices exclude tax.** Booking invoices carry the seeded tax rule "Prices exclude tax", and any tax due is
  accounted for by the recipient under the contract terms. The legal tax invoice stays outside Booking.
- **Bank details.** AA's receiving account is the billing entity's payment details on Booking › B2B › **Settlement**;
  a change applies only after a second person approves it.

## Money in and out for one booking

```mermaid
flowchart LR
  agency["Agency<br/>[pays AA]"]
  aa["Adventure Asia<br/>[sells, collects, pays]"]
  dmc["DMC<br/>[ground services]"]
  agency -->|"deposit, then balance (USD)"| aa
  aa -->|"supplier deposit, then balance or payout on credit"| dmc
  aa -->|"cancellation fee passed on, if the agency cancels"| agency
```

The agency pays AA the B2B price of the booking. AA pays each DMC its net price under the DMC contract. AA keeps the
difference, which the approved pricing rule sets: selling price = net ÷ (1 − margin − card fee).

| Step | Who acts | Where in Booking | Control |
|---|---|---|---|
| AA confirms the booking once every supplier line is confirmed | System | B2B desk | Auto-accept when every supplier confirmed |
| Deposit invoice issued to the agency | System, on confirmation | Settlement | One invoice per booking and role, never billed twice |
| Agency payment recorded | Finance | Settlement | A second person approves (**Payments to approve**) |
| Supplier bill entered | Staff | Supplier bills | A second person approves; never who entered it |
| Payout to the DMC recorded | Booking admin | Supplier bills | Only an admin records a payout |

There is no card payment: agency payments arrive by bank transfer and are recorded and approved by hand. From the first
paying agency every money step needs two people (go-live gate line GL-27).

## When each payment falls due

Business-owner decision D4c (04/12/2026): **the deposit deadline follows the DMC, and AA applies it again to the
agency.** Booking reads the payment terms of the DMC contracts that priced the booking and takes the strictest; a value
no contract sets falls back to the AA default.

| Payment | Rule | AA default (seeded) | Setting that changes it |
|---|---|---|---|
| Agency deposit % | The highest deposit % among the DMC contracts | 30 % | Agency billing terms (deposit %) |
| Agency deposit due | AA confirmation day + the fewest DMC deposit days | 3 business days after confirmation | `agency_deposit_due_business_days` |
| Agency balance date | Departure − the most DMC balance days | 30 days before departure | Agency billing terms (balance days) |
| Balance invoice issued | Before the balance date | 14 days before it | Agency billing terms (settlement due days) |
| Late booking | One full invoice when the balance invoice would already be due | — | — |
| Overdue reminders | E-mails at set steps after the due day | From the first overdue day | `agency_reminder_steps_days`, warn days in billing terms |
| Credit stop | New holds are paused, no booking is cancelled | After 30 overdue days | Agency billing terms (suspend after days) |
| DMC deposit and balance | Under each DMC contract: a deposit % some days after the DMC confirms, then the balance before the service, or the whole amount on credit after it | The contract | The DMC contract terms |

### The cash gap

The agency's deposit is due a few days after AA confirms, and AA confirms only after the last DMC confirmed. A DMC
deposit can therefore fall due before the agency's deposit arrives. AA bridges that gap from its own cash.

Cash to bridge ≈ the sum, over the bookings confirmed in a window, of the DMC deposits due before the matching agency
deposit is paid. Read it per booking from the invoice terms (**DMC terms: …** or **AA default** on the booking) and the
supplier bills. The size of the cash float AA keeps for it is an
[open question](../../guides/working-rules/stakeholder-communication.md#agenda-items-open-now) for the business owner.

## Cancellations

1. The agency's fee follows the cancellation policy locked on the booking when it was confirmed: the agency's own
   policy, else the tour's, else the B2B default. A later policy never changes it.
2. What each DMC charges for the cancel, under its contract tiers, is passed on to the agency (tech lead decision,
   S312). AA's net on a cancel is zero or more by design.
3. A DMC fee that could not be passed on is flagged as a contract mismatch: fix the contract terms. It is never an AA
   cost.
4. Unpaid per-booking invoices of a cancelled booking are voided; the fee goes on the monthly settlement draft.

A booking on a departure AA itself cancelled costs the agency no fee (proposed default, business-owner decision).

## Month-end close and the accountant export

1. In the first 5 business days of the month (default, business-owner decision), finance checks that every agency
   payment of the past month is approved and every payout is recorded.
2. Booking › Dashboard › **Profit this month** shows revenue, cost and profit; "N with no cost yet" lists bookings
   with no supplier cost: enter or approve their supplier bills first.
3. Settlement › **Export for accountant** gives the file the accountant books from.
4. The CIS plan fee (the software fee) is in launch mode: every agency's line is 0.00 and is never overdue. When plan
   fees start charging, the same monthly run bills them.

## Break-even

### Inputs

| Input | Meaning | Where the real value comes from |
|---|---|---|
| P | Average B2B price per booking (USD) | Booking profit view, confirmed bookings of the month |
| m | AA margin rate on the selling price | The approved agency pricing rule (target margin) |
| f | Card or bank fee rate kept in the price | The same pricing rule (card fee) |
| v | Variable cost per booking outside the price: transfer charges, LLM calls per booking | Bank statements; CIS **Cost per app** (`booking` app) and the LLM ledger (`shared.llm_call_log`) |
| C_aws | Monthly AWS infrastructure cost | CIS **Cost per app**, acc2 |
| C_llm | Monthly LLM and external API spend not tied to a booking | CIS **Cost Operations** |
| C_other | Other monthly fixed costs: people, tools, domains, accountant | Business owner |
| S | Monthly software fee revenue from agencies | Booking Settlement (0 while plan fees are in launch mode) |

### Formula

Contribution per booking:

```text
c = P x m - v
```

The card fee `f` is part of the price and is paid out to the card or bank, so it adds nothing to `c`.

Bookings a month to break even:

```text
N = (C_aws + C_llm + C_other - S) / c
```

Round `N` up. If `c` is zero or less, no number of bookings breaks even: the margin or the variable cost has to change.

### Worked example (placeholders only)

| Input | Value | Status |
|---|---|---|
| P | 3,000 USD | placeholder |
| m | 15 % | placeholder; the real value is the approved pricing rule |
| v | 20 USD | placeholder |
| C_aws | 400 USD a month | placeholder; read the real month on Cost per app |
| C_llm | 150 USD a month | placeholder; read the real month on Cost Operations |
| C_other | 6,000 USD a month | placeholder; the business owner gives the real figure |
| S | 0 USD | launch mode today |

```text
c = 3,000 x 0.15 - 20 = 430 USD
N = (400 + 150 + 6,000 - 0) / 430 = 15.2, rounded up to 16 bookings a month
```

The example shows how the formula works. It is not a forecast. The real `C_other` and target margin for the pilot are
on the [business-owner agenda](../../guides/working-rules/stakeholder-communication.md#agenda-items-open-now).

## Related

- [Go-live gate](README.md): lines GL-26 (accounting keep period) and GL-27 (two people on every money step) link this
  page.
- [Pilot service model](pilot-service-model.md)
- [FinOps process](../finops.md) and the [monthly cost report](../cost/README.md)
- [Booking admin runbook](../../guides/booking-admin-runbook.md#agency-billing-finance)
- [Business owner onboarding and pricing](../../guides/business-owner-onboarding-and-pricing.md)
