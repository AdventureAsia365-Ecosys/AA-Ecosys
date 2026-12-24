---
id: PROD-01-pilot-service
title: Pilot service model
description: How Adventure Asia serves a sold trip during the pilot with a team of three - the 24/7 escalation chain by role, complaints intake and answer times, post-trip feedback and the DMC score - each number a default with the setting or business-owner decision that changes it.
type: explanation
status: active
owner: nghiep
audience: [owner, staff, engineer, cto, agent]
applies_to: [aa-booking-dev-api, aa-crm-dev-api, ecosystem]
last_reviewed: 2026-12-24
review_every_days: 30
related: [PROD-01-go-live-gate, PROD-01-pilot-cash-flow, OPS-04, GUIDE-16, GUIDE-12-booking, GUIDE-15-stakeholders]
nav: operations
lang: en
---

# Pilot service model

This page says how Adventure Asia (AA) looks after a trip it has sold to a partner agency, from confirmation to the
feedback after the trip. It is sized for the team of three ([roles](../../guides/roles-who-does-what.md)). The
Vietnamese translation is [pilot-service-model.vi.md](pilot-service-model.vi.md). The money side is the
[pilot cash flow and break-even](pilot-cash-flow.md) page.

> [!NOTE]
> Every time limit and weight below is a **default**. Each one names the Booking pricing-policy setting that changes
> it (Booking › Supply › **Pricing policy**, a second person approves) or, when no setting exists yet, the
> business-owner decision that confirms or changes it. Open questions are on the
> [business-owner agenda](../../guides/working-rules/stakeholder-communication.md#agenda-items-open-now).

## Who is in the chain

AA sells only to agencies (B2B). The agency owns the traveller: AA keeps no traveller contact on an agency trip, so
AA hears about a problem from the agency or from the DMC (the local ground operator), never from the traveller.

| Party | Role in service | Reached by |
|---|---|---|
| DMC (ground operator) | First responder on the ground: guide, driver, hotel, a 24/7 local emergency line under its contract | The traveller and the agency, through the trip documents |
| Agency | Owns the traveller relation; reports a problem to AA; answers its own traveller | AA's B2B channel |
| Content + B2B staff member | First line at AA in working hours: B2B desk, supplier requests, trip checks, complaints intake | The B2B desk e-mail and chat |
| Business owner | Decides anything with money or a commercial promise: fee waivers, refunds, compensation, changing a DMC; second person on call | Phone, escalated by the staff member or the person on duty |
| Tech lead | Platform incidents (the [incident response](../incident-response.md) severities); engineer on duty | Alarms and a direct message |

## The 24/7 escalation chain

The chain has four levels. A level hands a case up when it cannot close it within the time in the table.

```mermaid
flowchart LR
  dmc["DMC 24/7 ground line<br/>[Level 0]"]
  duty["AA person on duty<br/>[Level 1]"]
  owner["Business owner<br/>[Level 2]"]
  tech["Tech lead<br/>[Level 3, system only]"]
  dmc -->|"cannot fix on the ground, or money is involved"| duty
  duty -->|"money or a promise, or not solved in time"| owner
  duty -->|"the platform is wrong"| tech
```

| Level | Who | When it acts | Time to answer (default) | What changes the default |
|---|---|---|---|---|
| 0 | The DMC's 24/7 line | Anything on the ground during the trip | Under the DMC contract | The DMC contract |
| 1 | The AA person on duty: in working hours the content + B2B staff member; outside them the person holding the duty phone this week | The agency or the DMC reports a problem the DMC cannot close | Acknowledge an on-trip problem within 30 minutes, any hour | Business-owner decision (no setting yet) |
| 2 | Business owner | A refund, a fee waiver, compensation, a DMC replacement, or a level 1 case still open after 2 hours | Decide within 4 hours during a trip, otherwise within 2 business days | Business-owner decision (no setting yet) |
| 3 | Tech lead | The platform blocks the work (a page fails, a booking cannot be saved) | SEV1 any hour; SEV2 the same working day ([incident response](../incident-response.md#severity)) | Incident response page |

Working hours are Monday to Friday in the Booking ops time zone (the settings row `b2b_ops_timezone`, today
Asia/Ho_Chi_Minh). Outside working hours, the duty phone rotates weekly between the content + B2B staff member and the
business owner by default; the tech lead holds it only for platform incidents. Who holds it is an
[open question](../../guides/working-rules/stakeholder-communication.md#agenda-items-open-now) for the business owner.

A platform SEV1 also reaches the business owner within 30 minutes, as the incident response page already requires.
The business owner becomes the second person on call for alarms with the alert drill of go-live gate line GL-05.

### Times the system already enforces

These are Booking pricing-policy settings, so they show on the B2B desk and in the reminders. The values are the
seeded defaults; the live value is on the **Pricing policy** page.

| What | Setting | Seeded default |
|---|---|---|
| AA accepts or declines an on-request line | `b2b_on_request_answer_business_days` | 1 business day |
| The desk marks an on-request line "due soon" | `b2b_on_request_due_soon_hours` | 4 hours before the deadline |
| A supplier answers a supplier request | `supplier_request_answer_hours` | 24 hours |
| First reminder to a silent supplier | `supplier_request_first_reminder_hours` | 12 hours |
| Most reminders before staff phone the supplier | `supplier_request_max_reminders` | 6 |

### Departure incidents

When an event touches a whole departure (weather, road, health, political, supplier, other), the staff member flags
it on the departure from the **B2B desk** and clears it when it is over. Agencies with travellers on that departure
see the flag through their feed. A flag is not a complaint: it records the event; a complaint records what an agency
asks AA to put right.

## Complaints

### Intake

1. The agency sends the complaint to AA's B2B channel (e-mail or chat). A complaint from the DMC about an agency
   follows the same steps.
2. The person on duty acknowledges it to the agency within the time of its class (next table).
3. Until Booking holds a complaint record, the staff member keeps one shared complaints log, one row per complaint:
   date and time received, agency, trip case reference, class, who owns it, answer date, outcome, and whether a DMC
   caused it. Moving this log into Booking is a follow-up.
4. The owner of the complaint asks the DMC for its account the same day when the DMC is involved.
5. The answer to the agency states what happened, what AA did and any money outcome the business owner approved.

### Classes and answer times

| Class | Example | Acknowledge (default) | Full answer (default) |
|---|---|---|---|
| Urgent, during the trip | No pick-up, hotel refuses the booking, a safety concern | 30 minutes, any hour | A working plan within 2 hours; the DMC acts on the ground |
| Standard | A service below the description, a late guide, a wrong room type | 1 business day | 5 business days |
| Money claim | A refund or compensation request | 1 business day | The business owner decides within 10 business days |

Every value in this table is a business-owner decision; none is a setting yet.

### Who pays

- **A DMC caused it.** AA claims the cost from the DMC under its contract. What the DMC refunds is passed on to the
  agency. AA never absorbs a supplier's fee or failure: the same rule the cancellation charge follows (see
  [cash flow](pilot-cash-flow.md#cancellations)).
- **AA caused it** (a wrong price, a missed supplier request). Only the business owner approves a goodwill payment;
  nothing is delegated by default.
- **The agency caused it** (wrong traveller details, a late change). No AA payment; the staff member helps re-book at
  the supplier's price.

## Post-trip feedback

The agency asks its traveller for a review: the CRM ships a workflow template, **Ask for a review after the trip**,
which creates a task for the agency 3 days after the trip is completed.
AA asks the agency, not the traveller, for its own feedback.

1. When a trip case reaches **completed**, the staff member asks the agency for feedback within 5 business days
   (default, business-owner decision).
2. The agency rates four points from 1 (poor) to 5 (excellent): the DMC on the ground (guide, driver, timing), the
   hotels against the description, how AA handled questions and problems, and the documents and information before
   departure.
3. The staff member enters the four ratings and any comment in the complaints log, on a feedback row for the trip
   case. A low rating (2 or less) opens a standard complaint by default.

## DMC score

The DMC score helps choose between DMCs for the same tour and starts a review of a DMC that serves agencies badly.
It is worked out once a quarter for every DMC with completed trips in the quarter.

| Part | How it is measured | Source | Weight (default) |
|---|---|---|---|
| Answers on time | Share of supplier requests answered within `supplier_request_answer_hours` | Booking supplier requests | 25 % |
| Confirmations | Share of requested lines the DMC confirmed rather than declined | Booking supplier bookings | 20 % |
| Incidents | Departures flagged with the code "supplier" per 10 completed trips, scored 5 for none down to 1 | Booking departure incidents | 15 % |
| Complaints | Complaints where the DMC was the cause per 10 completed trips, scored the same way | Complaints log | 15 % |
| Agency feedback | Average of the DMC rating on the feedback rows | Complaints log | 25 % |

Each part is scaled to 1 to 5, and the score is the weighted average. By default a DMC with at least 3 completed trips
in the quarter and a score under 3.0 gets a review with the business owner: talk to the DMC, change its contract terms,
or price the same tour with another DMC. The weights, the minimum number of trips and the review threshold are
business-owner decisions; none is a setting yet, and turning them into settings belongs with the follow-up that moves
the complaints log into Booking.

> [!WARNING]
> Dev data is simulated. A DMC score worked out on Dev says nothing about a real DMC; compute the first real score
> only from pilot trips.

## Related

- [Go-live gate](README.md): line GL-05 (on-call route) links this page.
- [Pilot cash flow and break-even](pilot-cash-flow.md)
- [Incident response](../incident-response.md)
- [Booking admin runbook](../../guides/booking-admin-runbook.md): the B2B desk, supplier requests and trip checks
- [Roles: who does what](../../guides/roles-who-does-what.md)
