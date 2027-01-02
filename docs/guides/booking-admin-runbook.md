---
id: GUIDE-12-booking
title: Booking admin runbook
description: How Adventure Asia staff get into the Booking admin, what each Booking role can do, the daily B2B flows from an agency request to supplier requests, the confirm, supplier bookings, changes after the sale and agency billing, and where to look when something is wrong.
type: how-to
status: draft
owner: nghiep
audience: [owner, staff, engineer]
applies_to: [aa-booking-admin, aa-booking-api]
last_reviewed: 2026-12-08
review_every_days: 90
related: [GUIDE-12, GUIDE-12-cis-admin, GUIDE-12-tripplanner, GUIDE-12-booking-pricing, GUIDE-04, OPS-04, AA-1020]
---

# Booking admin runbook

Part of [app access and operations](app-access-and-operations.md). A Vietnamese version of this page is
[booking-admin-runbook.vi.md](booking-admin-runbook.vi.md).

## What changed (03/12/2026)

- **Supplier requests before the agency quotes.** When an agency asks for a line that needs the supplier's yes, Booking
  e-mails the supplier at once and the request shows on **B2B desk › Supplier requests**. Staff record the answer
  (confirmed, confirmed at a new net, declined), remind the supplier or withdraw the request. The supplier has 24 hours
  by default; the timings are on **Pricing policy**.
- **AA confirms only when every supplier confirmed.** An agency's confirm is refused while a supplier line still waits.
  **B2B desk › Waiting for suppliers** lists those bookings, line by line, with **Ask suppliers** for a booking whose
  suppliers were never asked. Only a Booking admin can go ahead without the supplier's yes, and must write a reason.
- **DMC package rate per tour.** A DMC can price a whole tour per person on the new **Package** sheet of its rate sheet.
  It prices the tour only after a second person publishes the contract and the package is active.
- **What an AA tour price includes.** The agency tariff now lists the hotel nights, boards and meals the price covers,
  next to the CIS inclusions. **Price setup** has a new check, **Inclusions priced**, that flags tours where CIS lists
  something no price covers (filter **Missing › Inclusions priced**).
- **Launch-free software fee.** While the CIS plan fees are in launch mode, each agency's monthly software fee draft
  is 0.00 and its line reads "launch, free" with the list price beside it.
- **Agency not found.** **Agency tiers › Commercial** opened with a wrong agency link now shows "Agency not found"
  instead of an empty panel.
- **Private tours only.** AA tours are sold as private tours for one agency's own party: there is no group price and
  no rule on the number of travellers, and agencies are not offered fixed departures (a **Pricing policy** switch,
  off by default).
- **The traveller (B2C) half is gone.** Booking serves partner agencies only: no customers, customer invoices,
  TripPlanner inquiries or **Send to customer** any more. Old traveller cases stay as read-only history.

## 1. Who uses it

The Booking admin is where Adventure Asia staff handle what partner agencies book: the trip case, the supplier
requests and supplier bookings, changes after the sale, the checks before departure, the supply and prices, and the
invoices to agencies. Sales, product and operations, and finance staff use it; the business owner can open it with a
Booking role. Agencies never sign in here: they work in their own CRM, which talks to Booking.

## 2. Address

| What | Dev address |
|---|---|
| Booking admin | `https://booking.lumiguides.it.com` (opens the sign-in page) |
| API health, for engineers | `https://api-booking.lumiguides.it.com/booking/health` |

## 3. Get an account

The Booking admin uses the **same staff account as the CIS admin**.

1. Ask a platform owner (today the tech lead).
2. The owner opens CIS admin › **Platform › Staff & access**, adds you or opens your row (**Manage access**), and
   sets a **Booking role**: Booking admin, Sales, Product & operations, Finance, or a custom role.
3. You receive the invitation e-mail if you are new. Your Booking role is read again at every sign-in, so a change
   applies at your next request.

The Booking **Staff** page shows the same people. Roles are changed only in CIS; a Booking admin can **Deactivate** or
**Activate** someone in Booking.

## 4. Sign in and out

1. Open `https://booking.lumiguides.it.com`.
2. Choose **Sign in with company email**, type your work e-mail, then the code you are asked for.
3. Sign out from the account menu.

An account without a Booking role is refused with a message; ask the owner for a role. When the administrator sign-in
rule is switched on (**Pricing policy**, section "Staff sign-in"), a Booking admin must also enter the code from an
authenticator app.

## 5. Roles

| Role | Can do |
|---|---|
| **Booking admin** | Everything, including **Staff**, **Roles**, **Audit Log**, payouts to suppliers, and going ahead before a supplier confirmed (with a reason) |
| **Sales** | Trip cases and the B2B desk, bookings entered for an agency, cancellations and fewer travellers, supplier bookings and trip checks; reads prices, supply and supplier bills |
| **Product & operations** | Suppliers, hotels, services, rates and contracts, pricing rules and FX, price versions, seasons, stop-sales, add-ons, supplier bills; the B2B desk, supplier bookings and trip checks; approves prices, contracts and lower fees made by someone else |
| **Finance** | Agency billing (drafts, issuing, payments and their approval, billing settings), costs and profit; reads trip cases, prices, supply and supplier bills |
| **Custom role** | Starts as a copy of a built-in role; an owner ticks its rights on **Admin › Roles**. A custom role never approves anything |

The old **Content creator** role is retired. Hotel and service descriptions are content and are edited in CIS.

Two-person rules (maker-checker): a supplier, a contract, a pricing rule, an FX rate, a price version or a pricing
policy change is approved by someone other than the person who made it; an agency payment is approved by someone other
than the person who recorded it; a supplier bill is approved by someone other than the person who entered it, and the
payout is recorded by a Booking admin. A small team may let the business owner approve some of their own work; each
such approval is flagged in the **Audit Log**. A supplier's bank account is approved only by the business owner (the
tech lead as fallback) after a call-back.

## 6. The menu

- **Overview**: **Today** (the landing page; the old Dashboard address opens it): **Needs you now** lists what waits
  for you by urgency (Late, Due today, Waiting, Keep an eye on), with a few items by name and each larger queue as one
  row that opens its filtered list; then at most four number tiles (profit says when cases have no cost yet), the price
  setup progress and the sales block.
- **B2B**: **Partners**, **Settlement**, **B2B desk**, **Agency bookings**.
- **Sales**: **Trip Cases**, **Proposals**, **Pricing calculator**.
- **Operations**: **Supplier bills**, **Costs & profit**, **Departures**, **Trip Checks**.
- **Supply**: **Suppliers**, **Hotels**, **Services**, **Pricing rules & FX**, **Agency tiers**, **Price setup**,
  **Pricing policy**, **Seasons**, **Holiday events**, **Stop-sales**, **Add-ons**.
- **Catalog (from CIS)**: **Trip Plans**, **Destinations**, **Countries**.
- **Admin**: **Staff**, **Roles**, **Audit Log**.

**Settings** is the last item of the menu and is also in the account menu. **Notifications** is the bell in the top bar
and, on a phone, **Alerts** in the bottom bar. You see only the pages your role opens.

**The business owner's Today.** When the business owner signs in, Today opens with **Only you decide**: supplier
payouts to make, supplier bills to approve, supplier bank-detail changes, agency terms, agency prices and billing-detail
changes. Each row shows who it is for, the amount (in USD, from the bill's own exchange rate), how long it has waited
and the change (a bank account by bank name and last 4 digits only). A row opens a drawer, and the decision is made
there, never on the row; the drawer runs the same checks as the page the item belongs to. Under the band, a row
**Tour content to approve (CIS)** opens the CIS review queue (no number yet). Then: her other queues, **Money this
month** (profit with "N with no cost yet", revenue, cost, overdue agency invoices), the **B2B funnel** of the month,
**Sellable tours by country** and the **Pilot agencies** (holds, bookings, invoices, a link to CIS Tenant 360). Every
number opens the list it counts. Her menu leaves out **Staff** and **Roles** (she can still open them by address or
Ctrl-K). The tech lead checks her page with **/today?view=owner** (a "Preview" note shows at the top).

## 7. Day-to-day tasks

### An agency booking arrives

1. Agencies quote, hold and confirm AA tours from their CRM. A confirmed booking becomes a trip case by itself.
2. Open **Trip Cases** (tabs **All**, **Mine**, **Unassigned**, **Pre-sale**, **Closed**). Open the case.
3. Set the **Sales rep** with **Assign** and check the trip details. The case tabs are **Overview**, **Proposals**,
   **Suppliers**, **Checks** and **Activity**; the **Proposals** tab shows the version the agency bought, and a sent
   version is locked.

Staff cannot create a trip case by hand any more. A booking that an agency sends by e-mail or chat is entered on the
**Agency bookings** page (below). A case marked **Traveller (B2C history)** is an old traveller trip: it is read-only.

### Start from the B2B desk Inbox

**B2B desk** opens on its **Inbox**: one list of everything an agency is waiting on from AA, the longest wait first.
Each row shows how long the agency has waited, the agency and case code (or the agency's reference before AA
confirmed), what it is about, the next move with its deadline, and **Open …**, the tab or page where you make that
move. Click a row for its details.

- The chips filter by kind, with counts: **Quote requested** (a supplier request to chase, a booking whose suppliers
  were never asked, a price below the floor to approve), **Supplier answered** (a declined line or a lapsed supplier
  price to act on), **Price changed** (the final price rose: follow up with the agency), **Agency confirmed** (an
  on-request line to answer, a supplier booking to send, a draft invoice to issue), **Payment received** (a payment to
  approve) and **Hold ends soon**.
- **Waited longest** is the default order; **Due first** orders by deadline.
- A hold counts as ending soon within **Desk inbox: hold ends soon (hours)** on **Pricing policy** (24 hours unless
  changed). A booking that ends soon and already has a row shows a second **Hold ends soon** label instead of a new
  row. The counts are items, not cases: one booking can need more than one move.
- Invoices and payments show only for staff who can read agency billing, and only those of one booking's settlement
  invoice; every payment to approve stays on **Settlement** (**Payments to approve**) and **My work**.
- Turn on **Show test data** to include test agencies; the **Open …** link keeps it on.
- A row with no **Open …** link is a booking no desk tab lists: contact the agency directly.

### Answer supplier requests (before the agency quotes)

When an agency asks AA for a line that needs the supplier's yes (an on-request hotel, service or tour part, not covered
by an allotment or free sale), Booking sends one request per supplier by e-mail and lists it on **B2B desk › Supplier
requests**.

1. Filter by **Waiting for supplier**, **Overdue**, **Answered** or **All**. The **Due** column shows the answer
   deadline in Vietnam time.
2. When the supplier answers, choose **Record answer** and pick:
   - **Confirmed**, with the supplier's reference;
   - **Confirmed at a new net**, with the reference, the new net amount and its currency;
   - **Declined**, with a reason (**Sold out**, **Supplier unavailable** or **Other**).
   Then **Save answer**. The agency sees the answer in its CRM at once.
3. **Remind now** sends the supplier another reminder. **Withdraw** tells the supplier the request is no longer needed;
   the agency's line stops waiting for it.

A new net is not used by the price by itself: publish the supplier's new rate in a new contract, and the next quote
uses it. Reminders and the overdue notice also come to the bell. The timings are on **Pricing policy**, section
"Operations reminders": hours to answer (24), first reminder after (12 hours), remind again every (8 hours) and most
reminders (6). A change to the hours to answer applies to new requests only.

### The agency confirms: waiting for suppliers

AA confirms an agency booking only when every line that needs a supplier is confirmed by that supplier (a confirmation
at a new net counts). Until then the agency's confirm is refused and its CRM shows which lines still wait.

1. Open **B2B desk › Waiting for suppliers**. Each booking shows its tour, dates, hold end and lines, and each line
   its state: **Supplier confirmed**, **Waiting for supplier**, **Supplier declined**, **Supplier not asked**, or a line
   that needs no supplier (**AA's contracted space**, **AA departure (on-request desk)**, **Nothing to ask
   (on-request desk)**).
2. For a booking whose suppliers were never asked, choose **Ask suppliers**, then record their answers on the
   **Supplier requests** tab.
3. When every supplier line is confirmed the booking reads **Ready for AA to confirm**, and the agency's confirm goes
   through.

### On-request lines

After the confirm, lines that AA still has to accept show on **B2B desk › On request**, with a deadline of one business
day (Monday to Friday, Vietnam time).

1. A line with a supplier booking is answered on the case's **Suppliers** tab: confirm or decline the supplier booking,
   and the agency's line follows.
2. Otherwise choose **Accept** or **Decline** (a decline needs a reason and releases the seats). **Accept** works only
   after the supplier said yes, or for a line on an AA departure. **Accept** asks you to confirm first and warns when
   the line's service date has passed; there is no undo, because the agency is told at once.
3. Only a Booking admin can accept before the supplier confirmed: fill **Accept without the supplier's confirmation**
   with a reason of at least 20 characters. The reason is kept in the **Audit Log**, and the supplier requests carry
   on.

A line marked **Possible double dinner** has a hotel night with dinner and a dinner or meal service on the same day:
check with the supplier which dinner the travellers get. The price stays as quoted.

### Enter a booking for an agency (e-mail or chat)

1. **Agency bookings** › **New agency booking**. Choose the agency, type its reference and the tour,
   dates and traveller counts (never names).
2. If a line needs a supplier, choose **Ask suppliers first**, record the answers on **Supplier requests**, then book
   with the same agency reference. Only a Booking admin can book before every supplier confirmed (**Book before every
   supplier confirmed**, with a reason).
3. A price below the floor waits for a second person to **Approve** or **Reject** (it shows on the desk **Inbox**);
   the seats are held meanwhile. A
   tour outside the agency's assortment can still be booked; the booking is flagged in the **Audit Log**.

### Book the suppliers

1. In the case, tab **Suppliers**, choose **Generate from approved version** (one booking per room, service or tour
   part), or **Add booking**.
2. **Mark as requested**, then **Confirm…** with the supplier's reference when it confirms, or **Declined by
   supplier…**. Fill **Voucher details…** (time, pick-up): the agency's vouchers print them.
3. When every booking is confirmed the case shows **Confirmed & Booked**.

### Changes after the sale

In the case, section **Agency booking**:

- **Vouchers** opens one voucher per confirmed supplier booking. It names the place of service (the hotel and its
  address) and the venue's confirmation number, never the DMC. The agency can download the vouchers only once the
  booking is paid in full, every supplier has confirmed and the first service is close enough (Pricing > Policy,
  **Traveller vouchers issued**, 7 days by default). Before that the page reads "Preview: not yet issued to the
  agency" and says what it waits for.
- **Fewer travellers** removes travellers from one line; the fee follows the cancellation policy locked on the booking.
- **Cancel for the agency** cancels the whole booking; **Preview the fee** first. To charge less, use **Ask for a lower
  fee or a waiver**: a second person approves it. After a cancel, tell the suppliers of confirmed bookings, and record
  any supplier fee with **Supplier's cancellation fee…** on the **Suppliers** tab.

### Before departure

1. Open **Trip Checks** (or the case tab **Checks**). Each confirmed trip has the standard checks plus any you add with
   **Add check**. On an agency trip the emergency contact check stays not applicable: AA keeps no traveller contact.
2. Mark each check done or not applicable. The case moves to pre-departure, on trip and completed by itself once the
   suppliers are booked; a blocked move raises a notification.

### Agency billing (finance)

1. **Settlement** lists every invoice from AA to an agency: the **Software fee** and the **Tour settlement**. Drafts
   come from the monthly jobs, or from **Run drafts**.
2. Finance issues the drafts and records payments; another finance user or a Booking admin approves each payment
   (**Payments to approve**). **Export for accountant** gives the accountant's file.
3. **Partners** shows each agency's billing status.

While the CIS plan fees are in launch mode, every agency's software fee line is 0.00 and reads "<plan>: launch, free
(list <price>)". A 0.00 invoice is never overdue, so no agency is suspended for it. When the plan fees switch back to
charging in CIS, the next run replaces those lines with list-price lines.

### Supply and prices (product & operations)

1. **Suppliers** › **Add supplier** (a second person activates it), then contracts and rates; **Hotels** (room types)
   and **Services**. A rate sheet is loaded with **Import rate sheet** on the supplier: the import makes a draft
   contract and a second person publishes it.
2. **DMC package rate**: the rate sheet's optional **Package** sheet gives a DMC's net price for a whole tour, by tour
   key: the adult rate per person sharing a twin room, a **single supplement** per traveller in a single room, and
   child and infant rates if any. **Check the sheet** shows each package (**New package**, **New rates for the existing
   package**, **Replaces another DMC's package once published**, **Inactive until approved**). The package prices the
   tour only after the contract is published and the package service is active; until then the tour keeps its old
   price. A tour priced by a package is not priced by its hotels and services as well.
3. Hotel and service descriptions are content: **Edit in CIS** opens them in the CIS admin (**Supply copy**).
4. **Pricing rules & FX**: **New rule**, **New FX rate**. Another person approves the row.
5. **Agency tiers**: each agency's tier, rate cards and assortment (which AA tours it sees). **Assortment** on an agency
   opens its **Commercial** panel. A link to an agency that does not exist shows **Agency not found** with **Back to
   agencies**.
6. **Pricing policy**: the business rules prices and quotes follow, such as the quote validity, the surcharge rules
   after confirmation, the deposits, the supplier request timings and whether fixed departures are offered to agencies
   (off by default). None of them is fixed in code. To change one: **Change** on its row, type the new value, the day it
   takes effect (today or later) and the reason, then **Save** (ticked = sent for approval, else a draft you submit
   later). Nothing changes until a second person approves it: the pricing lead approves the price parameters, finance
   approves the FX, tax, surcharge and payment ones. The approver sees **Approve** and **Reject** (a reject needs a
   reason); the maker can **Withdraw** a draft or a pending change. **History** shows every value with who proposed
   and who approved it. A change applies to new quotes, versions and tariffs only, never to a booking already
   confirmed. Margins, exchange rates, cancellation fees, agency tiers and deposit terms keep their own pages, linked
   at the bottom of the policy page ("Other policy data").
7. Supplier bills: **Supplier bills** › **Enter bill**; another person approves; a Booking admin records the payout.
8. Tour prices (**Price setup**, the price workbook, price versions, seasons) and the **Inclusions priced** check:
   step by step in the [Booking price setup guide](booking-price-setup.md). A tour price is per person for a private
   tour; the bands by number of travellers are only price steps, never a group rule.

## 8. When something looks wrong

| You see | Then |
|---|---|
| The bell shows a notification such as a blocked trip move or an overdue supplier request | Open it; it names the case or request and the reason |
| **No supplier e-mail: phone the supplier** or **Not sent: phone the supplier** on a supplier request | Phone the supplier, then **Record answer**. Ask product & operations to add the supplier's reservations e-mail |
| **Remind now** is refused | The request already had the most reminders the policy allows: phone the supplier |
| An agency says its confirm was refused | Open **B2B desk › Waiting for suppliers**: a supplier line still waits. Chase the supplier or **Ask suppliers** |
| **Accept** on an on-request line is refused | The supplier has not said yes yet. Wait, or ask a Booking admin to accept with a reason |
| **Possible double dinner** on a line | Check with the supplier which dinner the travellers get |
| A DMC package does not price the tour | Check that the contract is published and the package service is active |
| **Agency not found** on the Commercial panel | The link names no agency; go **Back to agencies** and open the agency from the list |
| A page cannot load data | Check `https://api-booking.lumiguides.it.com/booking/health`, or CIS admin › **Overview**, row **Booking** of **Apps**; send a screenshot with the time |
| A permission message | Your role does not include it; ask the owner |

During the dev phase the tech lead is the engineer on duty: Jira for normal issues, a direct message when urgent.
Rollback for engineers: [Booking rollback](../ops/runbooks/rollback-booking.md).

## 9. Dev-phase caveats

- Test data only: agencies and cases on Dev are invented. Outside production, supplier request e-mails go to the staff
  inbox with a test note, not to the real supplier.
- There is no card payment: agency payments are recorded and approved by hand. Invoices are payment requests; the
  legal VAT invoice stays outside Booking.
- A supplier's new net is not used by the price by itself yet: publish the new rate.
- The **Staff** page only mirrors CIS; change roles in CIS.

## Sources (for maintainers)

Read from AA-Booking `main` on 2026-12-03: `frontend/ui/local/nav.tsx` (menu), `frontend/lib/rbac.ts` and
`backend/app/auth/staff.py` (roles and rights), the `(staff)` route folders and their message files (`b2b-desk`,
`cases`, `agency-billing`, `pricing/workbench`, `pricing/policy`, `pricing/agency-tiers`, `suppliers`), `CONTEXT.md`
("The B2C part is retired", "Staff authentication and permissions", "Approval rules for a three-person team",
"Supplier requests before the agency quotes", "AA confirms only once the suppliers confirmed", "Agency booking
operations", "Agency assortment", "Trip checks and the case lifecycle", "Supplier bookings"),
`backend/app/pricing/policy_params_supplier_requests.py` and `docs/implementation-notes/` (the supplier request,
confirm gate, DMC package, inclusions, launch pricing and private-tour notes); AA-CIS-App
`frontend/app/admin/platform/staff/messages.ts` (Booking roles) and `frontend/lib/adminIa.ts` (CIS menu names).
Decisions: root ADR 0004, 0005, 0006, 0006a and 0019. Keep [booking-admin-runbook.vi.md](booking-admin-runbook.vi.md)
in step with this page.
