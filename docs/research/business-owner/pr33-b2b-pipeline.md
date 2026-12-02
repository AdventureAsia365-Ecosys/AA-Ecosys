# PR-33: B2B business pipeline for AA (business owner, 02/12/2026)

Source: Jira PR-33 (created 02/12/2026 16:02 ICT) and its attachment "AA B2B Booking Pipeline" (01/12/2026). Text
mirrored as written; the Vietnamese rules are translated.

## Three business rules (Jira PR-33)

1. **FIT only.** AA sells FIT tours: no group price and no quantity (pax) conditions.
2. **Supplier confirms first.** Before the agency quotes its own customer, the supplier confirms the price and that the
   tour can be operated.
3. **Reference price.** The price AA publishes is a reference; the final price follows the customer's actual request.

Related answer on the decision page (02/12): each tour price already includes hotels and meals, and it is a reference
for the buyer, not the final price ([answers-2026-12-02.md](answers-2026-12-02.md), "Priority tours and prices").

## Pipeline sheet (01/12)

Hard rule: the system blocks the next step until its condition holds. Roles: agency, Adventure Asia, supplier.

| Step | What | Condition |
|---|---|---|
| 0 Onboard | Contract, net rates, payment terms; supplier → tour sellable | Booking supplier linked to the CIS tour provider; DMC package price |
| 1 Request | Dates, pax and tour, sent from the CRM | |
| 2 Request supplier | One request per supplier | 24 h deadline, reminders |
| 3 Confirm | Ref + document | Decline → alternatives |
| 4 Confirm to agency | Deposit invoice | Only when all lines are confirmed |
| 5 Pay deposit | Agency | By the due date |
| 6 Pay supplier deposit | AA | Only after the agency deposit |
| 7 Pay balance | Agency | About 30 days before travel |
| 8 Pay supplier, issue vouchers | AA | Only when all is paid |
| 9 Reconfirm T-7 | Names, pickups, contacts | Then the trip |
| 10 Close | Match bill, settle, margin | |

Gaps the sheet lists for AA Booking: the agency is confirmed before the supplier (move step 4 after step 3); trips
reach "On trip" with open supplier lines (hard rules at 4, 8 and 9); 890 of 893 tours wait for hotels and services
(DMC package price at step 0); lines split per night with no sent date, deadline or document (steps 2 and 3); no
supplier payment terms (contract, drives steps 6 and 8); Booking suppliers not linked to CIS tour providers (step 0).

Changes and cancellations: an agency cancel takes the agency fee from the agency terms and the supplier fee from the
supplier terms, and the difference is AA's gain or loss; fewer travellers or new dates go back through steps 2 to 4; a
supplier that declines or goes quiet gets alternatives, with an alert on any open line within 14 days of travel.

## Where it is handled

- Gap analysis against the code (S302): root `docs/audits/2026-12-02-S302-session/pr33-b2b-pipeline-gap/README.md`.
- Linear epic AA-1355 with slices AA-1356 to AA-1365 (slices 1–4 are the pilot condition).
