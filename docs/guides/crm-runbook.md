---
id: GUIDE-12-crm
title: CRM runbook
description: How partner agencies and Adventure Asia staff get into the CRM for agencies (AA Partner), what the owner, agent and assistant roles can do, the daily flows from inquiry to payment, the AA staff console and the Agencies (CRM) admin page, and what to do when something is wrong.
type: how-to
status: draft
owner: nghiep
audience: [owner, staff, engineer]
applies_to: [aa-crm-web, aa-crm-api, aa-cis-frontend]
last_reviewed: 2026-12-10
review_every_days: 90
related: [GUIDE-12, GUIDE-12-content-studio, GUIDE-12-cis-admin, GUIDE-04, OPS-04, AA-1020]
---

# CRM runbook

Part of [app access and operations](app-access-and-operations.md). A Vietnamese version of this page is
[crm-runbook.vi.md](crm-runbook.vi.md).

## What changed (03/12/2026)

New between 30/11 and 03/12/2026:

- **AA lines wait for AA's suppliers.** On a trip's **Bookings** panel, an AA line that AA is checking with its own
  suppliers shows "Waiting for supplier · due <time>", then "Supplier confirmed". **Confirm with AA** goes through only
  after the suppliers have confirmed. See [AA items and AA's suppliers](#aa-items-and-aas-suppliers).
- **The client page shows nothing as bookable before AA confirms.** An AA item AA has not confirmed yet reads "AA is
  confirming availability (not bookable yet)". The client can still hold their places, but can accept only once AA has
  confirmed.
- **AA prices say what each price includes.** Each tour on **AA prices** shows "Includes: ..." (hotel nights and meals)
  and a **What's included** panel; the CSV file has matching columns. The proposal builder warns about a possible
  double dinner. See [AA prices](#aa-prices-owner-and-agent).
- **AA tours are private tours.** The AA price per person depends on how many travellers book together; there is no
  group-size rule any more.
- **When the CRM plan ends.** A banner shows the last open day; after it most CRM pages close with a renewal message.
  Taking your data out, leaving AA Partner and asking to renew stay open. See
  [When the CRM plan ends](#when-the-crm-plan-ends).

Also changed since the last review of this page (01/11/2026): new menu entries (**Departures**, **My account with AA**,
**AA prices**, **Partners**, **Services**), your own items on a trip are limited to flights, visas, travel insurance
and your service fee, a search across the agency, a confirm step or **Undo** on money, legal, publish and delete
actions, USD as the default currency, and AI reply drafts from a real AI model.

## 1. Who uses it

The CRM for agencies (shown to users as **AA Partner**) is the app Adventure Asia gives to partner travel agencies to
run their own clients, with Adventure Asia tours inside it. Four groups use it:

| Group | Where | What for |
|---|---|---|
| **Agency team**: owner, agent, assistant | The agency app | Inquiries, clients, proposals, payments, bookings, team and settings |
| **The agency's travellers** | Pages opened from links the agency sends | Inquiry forms, proposals, the traveller portal. They never get an account |
| **Adventure Asia support and ground operations** | The AA staff console (`/staff`) | Read an agency's data with the owner's permission; see what travellers share for confirmed Adventure Asia tours |
| **Adventure Asia admins** | CIS admin › **Agencies (CRM)** | Create agencies, invite the first owner, lock and unlock, usage |

The agency owns its clients' data; Adventure Asia only processes it. Adventure Asia staff therefore see usage
numbers, never trips or revenue, unless the owner allows support access.

## 2. Addresses

<!-- learn-tier: staff -->

| What | Dev address |
|---|---|
| Agency app (the CRM, and the Content studio on the same host) | `https://portal.lumiguides.it.com` |
| Traveller pages (forms, proposals, traveller portal) | `https://go-dev.lumiguides.it.com/c/...` (only through the links the agency sends; the bare host shows nothing) |
| AA staff console | `https://portal.lumiguides.it.com/staff` |
| CRM health page | `https://portal.lumiguides.it.com/health` |
| CRM agencies admin page (Tenants › CRM agencies) | `https://aa-cis.lumiguides.it.com/admin/tenants/agencies` |

The old host `partner-dev.lumiguides.it.com` forwards to `portal.lumiguides.it.com`.

## 3. Get an account

### A new agency (Adventure Asia)

<!-- learn-tier: staff -->

1. An Adventure Asia admin with the CRM platform-admin staff group opens CIS admin › **Agencies (CRM)**.
2. **Create agency**: choose the agency source (**For a CIS tenant**, or **New synthetic agency (test)**), then the
   **Agency name**, the **Default language and region** and the support or Jira ticket it belongs to (for example
   `SUP-1024`; the ticket is written in the agency's access log). No member is created yet.
3. Open the agency's panel and choose **Invite first owner** with the owner's e-mail address. The address is never
   stored in clear or shown again.

A new agency gets the seats of its CRM subscription in CIS. The CRM is billed per user from one user (the plan's
minimum, edited on CIS Tenants › Plans & add-ons); active members and open invitations each hold a seat.

### Joining an agency (every member)

1. Open the e-mail "Your invitation to AA Partner" and choose **Open invitation**.
2. The page shows the address to sign in with and a **one-time password**, shown only once. Keep the page open and
   choose **Continue to sign in**.
3. Sign in with the one-time password, then choose your own password.
4. Set up an **authenticator app** on your phone and type its code. Two-step sign-in is always required.
5. Choose **Accept invitation**, then **Go to AA Partner**.

If you lose the one-time password before the first sign-in, ask the owner for a new invitation.

### The owner invites the team

1. **Settings › Team & roles › Team, roles and plan**.
2. **Invite someone**: the e-mail address and the role (owner, agent or assistant), then **Send invitation**.
3. The invitation shows as **Invited** until the person accepts. The owner can change a role or remove a member here;
   open trips and clients of a removed member move to the reassign queue on the same page.

### Adventure Asia staff console

<!-- learn-tier: staff -->

The console uses the staff sign-in (company e-mail and a one-time code). The tech lead adds your staff account to the
**ground operations** group, the **agency support** group, or both. Without a group the console signs you out with a
message.

## 4. Sign in and out

### Agency team

1. Open `https://portal.lumiguides.it.com` and choose **Sign in**.
2. Type your e-mail, your password and the code from your authenticator app.
3. If you belong to several agencies, choose one. A locked agency shows "This agency is locked by AA".
4. To sign out, choose **Sign out** in the menu. This also signs you out of the Content studio.

### Adventure Asia staff

<!-- learn-tier: staff -->

Open `https://portal.lumiguides.it.com/staff` and choose **Sign in with your AA staff
account**. Signing out of the console (**Sign out of the staff console**) leaves any agency session alone.

### Travellers

Travellers open the links the agency sends. The traveller portal asks for a code sent to their e-mail.

## 5. Roles

<!-- learn-tier: staff -->

| Role | What it can do |
|---|---|
| **Owner** | Everything: team and plan, payments settings, import, data and privacy, the access log, allowing AA support, the getting-started checklist |
| **Agent** | Sales work on trips and clients, proposals, payments and bookings; sees margins and **Commissions**; no team or owner settings |
| **Assistant** | The daily work of the team, without **Commissions**, **Marketing** or any margin, net cost or commission figure |

Hiding a menu entry is only a convenience: the server checks the role on every action.

AA staff groups: **agency support** may read an agency only while its owner allows support; **ground operations**
reads ops releases and may open emergency access; the **CRM platform-admin** group makes changes on **Agencies
(CRM)**. Every staff page view is written to the agency's access log, which the owner can read.

## 6. The menu (agency app)

- **Home**: what needs you, the getting-started checklist, the last 12 months.
- **CRM**: **Pipeline**, **Clients**, **Inbox**, **Tasks**, **Travelling now**, **Calendar**, **Departures**.
- **Money**: **Payments**, **Bookings**, **My account with AA** (owner and agent: your AA bookings, AA's invoices to you
  and your billing status with AA), **AA prices** (owner and agent), **Commissions** (owner and agent), **Partners**
  (sub-agents, referrers and online agencies who bring you clients, and the commission you pay them).
- **Grow**: **Reports**, **Marketing**, **Suppliers**, **Services** (your own extras with their prices, ready to add to
  a trip), **Library**, **Automations**.
- **Apps**: **Open Content studio** (when the agency is also a tenant) and, for the owner, **Trip planner: request
  add-on**.
- **Settings** and **Help & what's new**.

The app opens in English. Change the language and date format in **Settings › Language and dates**.

**Search** finds clients by a whole e-mail address, a whole phone number with + and the country code, or whole name
words, and also trips, bookings, suppliers and services (once search is switched on for your agency). Amounts use the
currencies Adventure Asia has switched on, USD by default. Actions that move money, publish a legal text or delete
something ask you to confirm first; some show **Undo** for a few seconds afterwards.

## 7. Day-to-day tasks

### First day (owner)

1. Open **Home** and the **Get started** checklist. Three steps are required; the others can wait (**Later**).
2. Read and accept **Shared responsibility** (once, owner only).
3. **Settings › Getting started › Connections and privacy**: connect your own mailbox, card payments or bank transfer,
   SMS and WhatsApp. These are your agency's own accounts; Adventure Asia does not provide them.
4. **Settings › Getting started › Import clients** (owner): upload a CSV or Excel file. A dry run shows the result
   before anything is stored.

### Receive inquiries

1. **Settings › Inquiry forms › Inquiry forms and embed code**, then **New form**.
2. **Copy** the embed code onto your website, or share the form link.
3. Each inquiry appears on **Pipeline** in the **Inquiry** column. A repeat inquiry from the same person joins the open
   trip.
4. For an inquiry by phone, in person or by message, choose **New trip** at the top of **Home** or **Pipeline**, pick
   **New client** or **Existing client**, then **Create trip**. For a message under **Not matched** in the **Inbox**,
   choose **New client and trip**.

### Work a trip from inquiry to booking

1. On **Pipeline**, open the trip card. Move it through **Qualifying**, **Proposal**, **Booked**, **Pre-departure**,
   **Travelling**, **Completed** (or **Lost** / **Cancelled**).
2. Build the proposal in the trip: days and Adventure Asia items (tours, hotels and extra nights, transfers, guides,
   tickets, meals and activities, with live prices and holds). Your own items are flights, visas, travel insurance and
   your service fee, on an **Other** block; you book them yourself and they are never sent to Adventure Asia. For hotel
   nights before or after a tour, use **Ask AA for extra nights**.
3. **Send to the client**. The client opens the proposal link, picks options and accepts. A change after sending
   needs a **New version**. The client cannot accept an AA item that AA has not confirmed yet (see
   [AA items and AA's suppliers](#aa-items-and-aas-suppliers)).
4. When the client pays: **Record payment**. Adventure Asia lines are confirmed after the deposit.
5. **Send portal link** gives the traveller their portal: documents, flights, the agreement to sign, and the trip
   itinerary, also offline on a phone.

### AA items and AA's suppliers

When you quote an AA item, and again when the client holds their places, Adventure Asia asks its own suppliers (hotels,
transport, guides) to confirm. On the trip's **Bookings** panel the AA line shows the answer under its status:

| The line says | What it means |
|---|---|
| "Waiting for supplier · due <time>" | AA has asked its supplier; the time (in your agency's time zone) is when the supplier should answer |
| "Supplier confirmed" | The supplier has confirmed; AA can confirm the line |
| "Supplier confirmed at a new price: AA will update the quote" | Wait for AA's new quote; nothing to do yet |
| "Supplier declined: ask AA for another option" | Ask your Adventure Asia contact for another option, then quote it |

- **Confirm with AA** is offered only once the suppliers have confirmed (also at a new price). If AA still refuses,
  the panel says "AA confirms once its suppliers have confirmed this line."
- On the client's proposal page, an AA item AA has not confirmed yet reads "AA is confirming availability (not
  bookable yet)". The client can still choose **Check availability and continue** to hold their places; the hold box
  then says AA is confirming availability with its suppliers and that they can accept once it has. If they try to
  accept earlier, the page tells them AA is still confirming. The page tells the client "Your agent will let you know",
  so tell them when AA has confirmed: the item then reads "Confirmed when you pay".
- An AA item AA cannot check with a supplier (for example a tour AA priced by hand) stays not bookable on the client
  page. Book it for the client from the trip's **Bookings** panel.

### AA prices (owner and agent)

1. **Money › AA prices** lists Adventure Asia's price for your agency per tour, season and number of travellers
   (private tour), with your agency's discount and the suggested retail price. The price per person is for a twin
   room, with the single supplement, child and infant prices beside it. The prices are indicative: a quote is the
   binding price. AA's booking conditions (deposit, balance, cancellation fees) are under the table.
2. AA tours are private tours: the price per person depends on how many travellers book together. There is no group
   price and no group-size rule.
3. Under each tour, "Includes: 4 nights BB, 2 dinners" (for example) says which hotel nights, with their board, and
   which meals the price covers. **What's included** opens the detail: each board spelled out (BB = bed and breakfast,
   HB = half board, and so on), the meals, and AA's "Included" and "Not included" lists. A tour without this line shows
   its price as before; ask Adventure Asia what it covers.
4. **Download CSV** saves the same list as a file. Its columns `includes`, `cis_inclusions` and `cis_exclusions` hold
   what each price includes and AA's included and not-included lines (several lines joined with " | "). **Print**
   prints the table.
5. In the proposal builder, when you add an AA item or choose **Refresh AA prices**, the status line may say "Possible
   double dinner (...)": the hotel night already includes dinner and AA also prices a dinner that day. The price stays
   as quoted and AA checks it with its supplier. The warning is not kept: it does not show again after a reload.

### Clients

1. **Clients** lists names only. **New client** adds one by hand.
2. Contact details, identity documents and health information open only on **Reveal**, with a reason. Every reveal is
   written to the access log.

### Money and follow-up

- **Payments** and **Bookings**: what is paid, owed and booked. **Commissions** (owner and agent).
- **My account with AA**: your AA bookings, AA's invoices to you and your billing status with AA (owner and agent).
- **Travelling now**, **Departures** and **Calendar**: who is away today, the departures your trips travel on, and what
  is coming; the calendar can feed Google, Outlook or Apple Calendar through a private link. Each member can also have
  the CRM add their departures and tasks to their own Google or Microsoft 365 calendar: connect it in
  **Settings › Your calendar** (every role; the **Calendar** page links to it), or in the Content studio,
  **Account › Integrations**. On Google's consent page, tick the permission to see and edit events in your calendars:
  without it nothing is connected and the page asks you to connect again. The status reads **Up to date**, **Needs a
  reconnect** (sign in again with **Reconnect**) or **Adventure Asia is finishing the setup** (nothing to do on your
  side). **Disconnect** asks first, then removes the events the CRM added.
- **Reports**: the agency's own numbers.

### Allow Adventure Asia support (owner)

1. **Settings › Data and privacy › AA support access**.
2. **Allow AA support** for 1 to 7 days, read only. Showing names stays off unless you turn it on.
3. An amber banner shows on every page while support is allowed. **End now** stops it at once.

A red banner means **emergency access**: Adventure Asia opened it without your permission for a security, data or
legal reason, for at most 60 minutes. The owner gets an e-mail and the banner closes by itself.

### When the CRM plan ends

If the agency's CRM plan ends (cancelled or not renewed), the CRM stays open for a few grace days:

1. Every page shows a banner: "Your agency's CRM plan has ended. The CRM stays open until <date>.", with how to renew.
2. After that date the CRM pages close and show "Your CRM plan has ended". Closing the CRM deletes nothing: the
   agency's data stays as it was. Scheduled sends and calendar updates stop.
3. On that page the owner finds **Renew the CRM** (request the CRM again; the request goes to Adventure Asia), **Take
   your data out** (the agency export), and the steps to leave AA Partner. Each member can disconnect their own Google or Microsoft 365 calendar there. Other
   members read "Ask your agency owner". **Open Content studio** and **Switch agency** stay available.
4. Your clients' proposal links and inquiry forms keep working. A client's request to erase their data can still be
   answered.

When the plan is live again, the CRM opens again as before.

### Leave or delete data (owner)

**Accounting records stay.** A trip, booking line or supplier with an issued invoice (any invoice that has a number), a
recorded payment, a commission or a supplier bill cannot be deleted: these are accounting records your agency must keep
(for the period your country's accounting law sets, often 5 to 7 years from the end of the fiscal year; the CRM keeps
them 10 years and names the period AA sets, never shorter). The trip page
says so instead of offering **Delete**; cancel the trip (or the line) instead. A client of a finished, lost or cancelled
trip that keeps such a record (or a signed agreement, or an Adventure Asia booking) can still be erased: the trip stays
without them, with its accounting records (and the name each invoice was issued to). The client's own records go. If
they travelled alone, everything else written on the trip goes too. If other travellers remain, only the proposal,
confirmation and voucher PDFs, the supplier manifest, AI drafts and voucher details go; the trip title, notes, tasks,
messages, other trip documents (such as tickets, visa letters or waivers), proposal text and day notes, and the
trip's forms, call slots, scheduled sends and workflows stay for them, and the erasure receipt lists them for you to
review. A finished, lost or cancelled trip with nothing to keep must be deleted first, and an
open trip finished or cancelled first. Invoice PDFs and supplier confirmations behind a supplier bill cannot be
deleted either. When you leave AA Partner, download the agency export first (a
new one if you issued an invoice or recorded a payment after it was prepared): it holds these records and you keep it
for that period. If you do not leave yourself, AA erases the agency after the exit window shown on the plan-ended page,
whether or not you took the export.

**Settings › Data and privacy** opens with four cards, each the way to its page: **Open data requests** (the log of what
clients asked, with client erasure), **Items in the trash** (and the clients archived after inactivity), **Last export**
and **Retention rules** (with the legal holds and the last clean-up runs). Requests and exports are for the owner only.
Below the cards are the two time limits the owner sets, AA support access and leaving AA Partner. A request raised by
Adventure Asia shows there with **Confirm** or **Decline**.

A deleted item stays in the trash for **30 days** by default; the owner can choose from 7 to 30 days on Data and privacy.
Until then the owner, or the member who deleted it, can restore it; after that it is deleted for good. A new number
applies to items deleted after the change. A client erasure and leaving AA Partner do not go through the trash: they
delete at once.

### Adventure Asia staff

<!-- learn-tier: staff -->

- **Agencies (CRM)** in the CIS admin: the list with usage (seats, active members, storage, AI spend, failed jobs);
  **Lock** / **Unlock**; retry a failed job; open an owner recovery when an agency lost its only owner (it completes
  after 14 days, and every member can see and cancel it).
- **Staff console › Ops releases**: traveller details agencies share for confirmed Adventure Asia tours, the minimum the
  ground team needs, deleted 90 days after the return date.
- **Staff console › Support access**: the agencies that allow support now; start a session with a ticket (one staff
  member at a time; it ends with the owner's permission or after 8 hours). Ground operations staff can open emergency
  access with a reason, a ticket and 15 to 60 minutes; names are never shown there.
- **CRM plan end** (CIS admin › **Platform › Settings**): `crm.plan.lapse_grace_days` is how many days an agency keeps
  the CRM after its CRM plan ended (default 7, from 0 to 90; 0 closes the CRM at once). It is a high-impact setting,
  so a change needs a second administrator's approval; it can also be set for one agency, for example while a renewal
  is agreed. `crm.plan.renew_message` is the renewal sentence on the banner and the closed page, in English and
  Vietnamese. The pilot agency, and an agency that never had a live CRM plan, never lose the CRM.
- **CRM trash window** (CIS admin › **Platform › Settings**): `crm.agency_defaults.trash_days` is the trash window a
  new agency starts with (default 30 days); `crm.agency_defaults.trash_days_min` and `crm.agency_defaults.trash_days_max`
  (7 and 30) bound what an owner may choose. A change needs a second administrator's approval.
- **CRM thresholds and targets** (CIS admin › **Platform › Settings**, CRM tab; each key has its guide there). Most can
  also be set for one agency; the pages show the number in force, so no page needs a release when one changes.
  - **Pipeline**: `crm.pipeline.quiet_days` (default 3: an open trip with no activity for longer is "quiet"),
    `crm.pipeline.stalled_days` (14: Reports counts a trip in one stage for longer as stalled),
    `crm.pipeline.first_reply_hours` (2: the due time of the "Reply to the new inquiry" task),
    `crm.pipeline.digest_hour` (7: the agency hour of the morning task e-mail).
  - **Reports**: `crm.reports.success_targets` (the targets of "How the CRM is working for you"),
    `crm.reports.ready_again_months` (9: when a client becomes "Ready to travel again").
  - **Duty of care**: `crm.duty.reveal_reason_threshold` (5: opening more travellers at once needs a reason) and
    `crm.duty.reveal_hourly_limit` (60 per member and hour, every agency; both need a second administrator's approval
    once two-person approval is on), `crm.duty.window_choices_days` / `crm.duty.window_default_days` (Travelling now:
    1, 7 and 14 days, opens on 7). The window choices are the page's chips; a link with another window inside 1 to 31
    days still opens. The "opens left this hour" count is kept by each API task, so it is exact only while one task
    runs.
  - **Limits**: `crm.limits.price_rules_max` (50), `crm.limits.inclusion_lines_max` (60 per proposal version),
    `crm.limits.inclusion_library_max` (200), `crm.limits.visa_documents_max` (40). Lowering a limit never deletes
    anything; it only stops new entries.
  - **Staff console** (every agency): the ops board's window choices (14, 30, 60, 120 days, opens on 60), how many days
    back it keeps started trips and withdrawals (14), when the "Deleted in" countdown turns amber (7 days), and the
    break-glass minutes the form fills in (60, within the fixed 15 to 60).
  - Fixed by design, not settings: the Stage 2 gate to Proposal (80 %), the AI budget alerts (75, 90, 100 %), the
    deletion of shared traveller details 90 days after the return date, the 21-day check before departure and the
    15 to 60 minute break-glass range.

## 8. When something looks wrong

<!-- learn-tier: staff -->

| You see | Then |
|---|---|
| A page says the CRM service did not answer | Open the CRM health page; try again in a minute |
| "This agency is locked by AA" | The owner contacts Adventure Asia; an admin unlocks it on **Agencies (CRM)** |
| Lost phone or authenticator app | The agency owner resets it: **Settings › Team & roles** › the member › **Reset authenticator** (every session of the member ends; they sign in with their password and set up a new app). The only owner, or a member the agency removed, asks Adventure Asia support (member recovery runbook in AA-Partner) |
| An invitation does not arrive | Check spam; the owner sends a new invitation |
| Staff console says your account has no access | Ask the tech lead to add you to the support or ground operations group |
| Failed jobs on **Agencies (CRM)** or on CIS admin › **Apps** (CRM jobs) | Retry from the agency drawer; if it fails again, tell the engineer on duty |
| An AA line still says "Waiting for supplier" after its due time | Adventure Asia's booking team follows up with the supplier; the agency asks its Adventure Asia contact |
| "Supplier declined: ask AA for another option" | The agency asks Adventure Asia for another option and quotes it |
| A client cannot accept: "AA is still confirming availability" | Expected until AA's suppliers confirm; the agency tells the client once the item reads "Confirmed when you pay" |
| "Possible double dinner" in the builder | Nothing to change: the price stands as quoted and AA checks it with its supplier |
| AA prices: "AA cannot be reached right now" | Try again in a minute; if it stays, tell the engineer on duty |
| The grace banner, or "Your CRM plan has ended" | The owner requests the CRM again under **Renew the CRM**, or contacts Adventure Asia; an admin can give that agency more grace days on **Platform › Settings** |

Agencies contact their Adventure Asia contact. Inside Adventure Asia, the engineer on duty (during the dev phase, the
tech lead) follows [incident response](../ops/incident-response.md); the CRM encryption keys runbook is
[CRM keys](../ops/runbooks/crm-keys.md).

## 9. Dev-phase caveats

<!-- learn-tier: staff -->

- You can create as many agencies as you need on Dev (for a demo, for training): **Create agency** marks every agency created on Dev as **synthetic** (test data) by itself, and the agency then has every CRM feature. The label keeps test data apart from real data: production will refuse synthetic agencies, and Dev must never hold real customer data (real names, phone numbers, passports). For a demo, invite your own e-mail as the owner, or use the ready test agency that already has sample trips, proposals, invoices and WhatsApp messages.
- AI reply drafts come from a real AI model, within the agency's monthly AI budget (capped by its plan).
- SMS and WhatsApp use a sandbox provider that sends nothing. Online payment runs on the agency's own VNPay account
  (**Settings › How clients pay › Online payment (VNPay)**); on Dev it can run in a test mode that moves no money. Card
  payments by Stripe are paused. Other payments are recorded by hand.
- `portal.lumiguides.it.com` and the traveller host `go-dev.lumiguides.it.com` are Dev addresses; the production host
  names come with go-live.

## Sources (for maintainers)

<!-- learn-tier: staff -->

Read from AA-Partner `main` on 2026-11-01, and again on 2026-12-03 (release 0.18.0): `web/lib/nav.ts` (menu and role
visibility), `web/app/_kit/local/CrmShell.tsx` (the Apps group), `web/lib/i18n.ts`, `web/lib/i18nStaff.ts`,
`web/lib/i18nAgencyItems.ts`, `web/lib/i18nSearch.ts` and `web/lib/i18nConfirm.ts` (labels),
`web/app/(crm)/settings/page.tsx`, `web/components/ledger/LinesPanel.tsx` (the trip's Bookings panel),
`web/lib/aaTariff.ts`, `web/lib/calendarSync.ts`, `api/app/plan_lapse.py`,
`api/app/platform_settings/compiled_defaults.json` (the plan-end settings), `CONTEXT.md` (sections "Web", "Tenant
portal", "F4 roles and team", "L1 console", "AA support access L2 + break-glass L3", "AA staff console", "Domain
terms", "AA prices", "Booking conditions with AA") and the implementation notes of the 30/11 to 03/12 changes;
AA-Booking `backend/app/b2b/tariff.py` (the AA prices CSV columns); AA-CIS-App
`frontend/app/admin/tenants/agencies/messages.ts`.
Since AA-1353 (S313) those sections, except "Domain terms", are on AA-Partner `docs/context/` pages: `web.md` ("Web"),
`tenant-portal-history.md` ("Tenant portal"), `foundations-roles-audit.md` ("F4 roles and team", "L1 console"),
`support-access-and-hosts.md` ("AA support access L2 + break-glass L3", "AA staff console") and `b2b-client-aa-lines.md`
("AA prices", "Booking conditions with AA").
Decisions: root ADR 0010, 0006b, 0008a. Keep
[crm-runbook.vi.md](crm-runbook.vi.md) in step with this page.
