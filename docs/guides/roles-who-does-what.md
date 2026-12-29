---
id: GUIDE-16
title: "Roles: who does what, in which app"
description: For each role in the AA team and at a partner agency - where you land after sign-in, what you see first, your daily and weekly work, which app does each job and what only you approve - plus the maker-checker rule for prices and tour content.
type: reference
status: draft
owner: nghiep
audience: [owner, staff, engineer]
applies_to: [ecosystem]
last_reviewed: 2026-12-12
review_every_days: 30
related: [GUIDE-12, GUIDE-12-owner-pricing, GUIDE-12-cis-admin, GUIDE-12-booking, GUIDE-12-booking-pricing, GUIDE-12-crm, GUIDE-12-content-studio, GUIDE-12-tripplanner, GUIDE-04]
nav: guides
nav_order: 1
lang: en
---

# Roles: who does what, in which app

This page tells each person what their role does and where to start. It names roles, not people. The Vietnamese
translation is [roles-who-does-what.vi.md](roles-who-does-what.vi.md).

The Adventure Asia team is three people today:

- **The tech lead** runs the platform and is the administrator of every staff app.
- **The business owner** approves prices and tour content, and decides payments, supplier bank changes and terms.
- **The content + B2B staff member** writes tours and content, and looks after B2B bookings from agencies.

Partner agencies have three roles of their own (owner, consultant, studio viewer). Travellers use TripPlanner without
an account.

> [!NOTE]
> "(coming with Today)" marks a page, band or rule that arrives with the new Today pages and the role changes
> approved on 2026-12-08. Until then, use the page this guide names as "today". Everything else is true on Dev now.

## The apps

| App | What it is for | Dev address | Who signs in |
|---|---|---|---|
| CIS admin | AA tour content, catalogue, AI, platform, agencies | <https://aa-cis.lumiguides.it.com> | AA staff (company e-mail) |
| Booking admin | Suppliers, prices, B2B bookings from agencies, payments | <https://booking.lumiguides.it.com> | AA staff (same staff account as CIS) |
| Agency app (Content studio and CRM) | AA tours and prices for agencies, rewriting, articles, selling | <https://portal.lumiguides.it.com> | Agency members |
| TripPlanner | The agency's channel to travellers | <https://tripplanner.lumiguides.it.com> | Nobody: travellers are guests |

Staff sign in at <https://staff-auth.lumiguides.it.com> with a company e-mail. How to get each account is in
[App access and operations](app-access-and-operations.md).

## The roles at a glance

| Role | App you live in | Where you start the day | What only you approve |
|---|---|---|---|
| [Tech lead (admin)](#tech-lead-admin) | CIS admin | CIS **Home › My work**; CIS **Today** (coming with Today) | Staff accounts and roles, platform-level agency actions |
| [Business owner](#business-owner) | Booking admin | Booking **Dashboard**; Booking **Today** (coming with Today) | Prices and tour content, supplier payments, supplier bank changes, terms |
| [Content + B2B staff member](#content--b2b-staff-member) | Booking admin and CIS admin | Booking **Dashboard**; Booking **Today** (coming with Today) | Nothing alone: your prices and tour content go to the business owner |
| [Agency owner](#agency-owner) | Agency app | Content studio dashboard; Agency **Today** (coming with Today) | Refunds, discounts, commissions, team, payment settings, terms |
| [Agency consultant](#agency-consultant) | Agency app (CRM first) | Content studio dashboard; Agency **Today** (coming with Today) | Confirming AA lines, refunds under the owner's threshold |
| [Studio viewer](#studio-viewer) | Agency app (Content studio) | Content studio dashboard; Agency **Today** (coming with Today) | Nothing |
| [Traveller](#traveller) | TripPlanner | The agency's TripPlanner page | Nothing |

## Tech lead (admin)

Your roles: CIS Administrator with the platform-owner marker, Booking Admin, and CRM platform administrator.

### Where you land and what you see first

- Today: CIS opens on **Home › My work**. **Needs your approval** lists settings changes, compliance exceptions
  and data erasure that another person prepared.
- Coming with Today: CIS **Today** (`/admin/today`) replaces My work; the old address redirects. It has the bands
  Late, Due today, Decide, Do and Watch, and filter chips All, Approvals, Platform, Content and AI.
  - One "needs me" count: open problems, firing alerts, failed or held jobs and notifications.
  - A **Deploys: hold** chip while a job table still has jobs or a wave runs.
  - A count chip for each other app, for example "Booking · 3 · checked 08:12 ICT". It shows counts only.
  - An AI band: spend against the daily cap and the monthly budget, and the model route in plain words.
  - Rows that only the business owner decides sit in your Watch band and do not add to your count.
- You see every CIS menu group. Pages you rarely open fold into **More**; the Engineering group holds Infra limits,
  API Docs, Data model, UI kit, Delivery and Web Vitals.

### Daily and weekly work

| When | Work |
|---|---|
| Daily | Clear Late and Due today: alerts, failed jobs, open problems. Check the deploy hold before a backend merge or deploy. |
| Daily | Act as the second person: approve CIS settings, compliance exceptions and erasure; approve in Booking the prices the business owner prepared. |
| Daily | Glance at the AI band and the notification bell. Unblock the content pipeline (waves, rewrites, an old Review Queue) when Today shows it. |
| Weekly | Database query review, release PRs and the CI budget. AI and AWS cost (CIS Spend and the Usage explorer). |
| Weekly | **Staff & access**: check who signed in and lock accounts nobody uses. Check your work that waits on the business owner: Booking **My submissions waiting** (coming with Today); today, the Booking Dashboard **To approve or pay** band and the pricing, seasons and stop-sales pages. |

### Which app for each job

| Job | App and page |
|---|---|
| Something broken or waiting, AI, platform cost | CIS |
| Staff accounts, presets, CIS custom roles | CIS **Platform › Staff & access** |
| Booking custom roles | Booking **Roles** |
| Agencies: invite the first owner, lock or unlock, owner recovery, failed CRM jobs | CIS **Tenants › Agencies (CRM)** |
| Approve prices, seasons, stop-sales, allotments | Booking **Approvals** (coming with Today); today, the Booking Dashboard **To approve or pay** band and the pricing, seasons and stop-sales pages |
| Release board and break-glass for the CRM | Partner `/staff`, only if you add yourself to its operations group. `/staff` is the staff Today page (coming with Today): it counts what waits over all agencies and links to the page for each item |
| TripPlanner health | The TripPlanner card on CIS Overview and Web Vitals |

### What only you approve

- Grant or remove staff roles, edit presets and create CIS custom roles. Only the platform owner may do this.
- **View as role** in CIS and Booking, to see another person's screens.
- The Booking **Roles** editor.
- Platform-level agency actions in CIS **Tenants › Agencies (CRM)**. The business owner reads this page only.
- Owner-only pages of the docs reader.

## Business owner

Your roles: CIS Administrator and Booking Admin, both with the business-owner marker.

### Where you land and what you see first

- Today: Booking opens on the **Dashboard** with its My work band; **To approve or pay** lists supplier bills,
  agency payments, stop-sales, suppliers, billing and bank changes, price versions, add-ons, season changes and
  holiday events. CIS opens on **Home › My work**.
- Coming with Today: Booking **Today** (`/today`) is your home. The first line reads like "4 decisions only you can
  make - 5,050 USD to pay this week". Then:
  1. The **Only you decide** band: supplier bills to pay, supplier bank changes, terms clauses and agency prices.
     Each row shows the amount, its age and what changed. You approve in the drawer; the row has no Approve button.
  2. Risks: on-request bookings near their deadline, overdue agency invoices.
  3. Money this month, with a profit figure flagged until costs are recorded.
  4. The B2B funnel, sellable tours by country, and the pilot agencies (counts).
  5. CIS rows labelled "CIS" with a link: tour content to approve, settings to approve, AWS bills to approve,
     erasure to approve.
- If you open CIS (coming with Today), you land on CIS **Today** with the Engineering group hidden. This is a display
  filter, not a permission change.

### Daily and weekly work

| When | Work |
|---|---|
| Daily | Work the decide band: supplier payments, supplier bank changes, terms, agency prices. |
| Daily | Approve the prices and the tour content the staff member prepared (see [Maker-checker](#maker-checker)). |
| Daily | Watch the risks: on-request bookings near their deadline, overdue agency invoices. |
| Weekly | Profit by departure, trip and agency in Booking **Costs & profit › Profit**. Trust a figure only when its "costs recorded" flag is on. |
| Weekly | Pilot agency progress and sellable tours by country. Review the price changes the tech lead prepared. |

### Which app for each job

| Job | App and page |
|---|---|
| Money in and out, prices, suppliers, agency invoices | Booking |
| Approve tour content | CIS (Review Queue and Content workspace); a "CIS" row on Booking Today (coming with Today) |
| Approve settings, tenant data erasure, AWS bills and the month's cost | CIS (Spend › Monthly bills, Needs your approval) |
| Look at agencies | CIS **Tenants › Agencies (CRM)**, read only |
| Every step of the price system | [Business owner onboarding and pricing](business-owner-onboarding-and-pricing.md), Part C |

### What only you approve

- Prices and tour content prepared by the staff member.
- Supplier payments, supplier bank account changes and terms clauses. This is a team rule: the code lets every
  Booking admin act, so Today puts these rows in your Decide band and in the tech lead's Watch band.
- Your own work, while the business-owner self-approval switch is on. It never covers a stop-sale or a removal.
  Booking lists every self-approval for a later check.
- Paying a supplier bill you approved yourself, and agency tier discounts or rate cards you prepared, while their
  switches are on. The rate-card switch goes off before the first production system or the first paying agency.

## Content + B2B staff member

Your roles: the preset **Content + B2B desk** (coming with Today). It gives the CIS custom role "Content writer" and
the Booking role Sales. You never record payouts (only an admin does), never approve supplier bills and never read
full bank details (admin and finance only). Sales can read supplier bills and the payout schedule, and sees a
supplier's bank name and the last 4 digits of the account.

> [!IMPORTANT]
> The tech lead applies the preset before your first sign-in. Until then, Booking refuses the account with "no
> Booking role".

### Where you land and what you see first

- Today: Booking opens on the **Dashboard**; CIS opens on **Home › My work** with tours without a cover photo, place
  cards to review, tours waiting in the Review Queue and supply drafts.
- Coming with Today: start the morning on Booking **Today**, B2B work with deadlines first:
  1. On-request bookings, by deadline.
  2. Supplier requests with no reply yet.
  3. Trips that leave within 21 days and still miss traveller details.
  4. A chip like "CIS · Review Queue 25" that opens CIS **Today** for your content work.
  5. Filter chips All, B2B desk and Content.

What you see:

- Booking: **B2B desk** (on-request, supplier requests, agency bookings, departures), Trip cases, Proposals,
  Pricing calculator, Departures, Trip checks. Supply is read only.
- CIS **AA Catalogue**: Upload, Content workspace, Rewrite, Review Queue, Master Content, Atoms & routes, Photos,
  Place cards, Facts, Reference prices (read only), Supply copy, AA content. Places opens read only (coming with
  Today).

What stays hidden: Booking Admin (Staff, Roles, Audit), agency billing and settlement, the Profit tab and every
Approve button; CIS Tenants, AI & spend and most of Platform.

### Daily and weekly work

| When | Work |
|---|---|
| Daily | Booking **B2B desk › On-request**: answer before the deadline. |
| Daily | Send and chase supplier requests. Enter the bookings agencies send by e-mail or chat. Run Trip checks for trips that leave soon. |
| Daily | CIS **Review Queue**: read rewritten tours and recommend accept or reject. The business owner accepts: an accept publishes the tour. |
| Daily | CIS **Content workspace**: build or fix a tour, open the TripPlanner preview, then send it to the business owner for approval. |
| Daily | CIS **Photos**: pick a cover photo for tours without one. |
| Weekly | Supply copy for Booking hotels and services. AA content: prep packs and message templates for the CRM. |
| Weekly | CIS **Place cards**: mark place cards verified or rejected (the status only). The cards to check now come as a small weekly sample; until the Place cards page shows that sample, the tech lead labels the sampled cards (a reject says whether the place itself or a fact is wrong). No rebuild: a group with too many wrong cards goes to the tech lead as one exception. |
| Weekly | Run a rewrite of tours by country when the tech lead asks for one. |

### Which app for each job

| Job | App |
|---|---|
| Answer agencies, trip cases, suppliers, trips leaving soon | Booking |
| Write, review and prepare tours, photos, place cards | CIS |
| See how a tour looks to a traveller | The TripPlanner preview link in the CIS Content workspace |

### What only you approve

Nothing on your own. Your prices and your tour content wait for the business owner. See the next section.

## Maker-checker

One person makes, another approves. Booking refuses a price when the maker tries to approve it
(`maker_checker`). Coming with Today, the person who approves sees the item in an approval inbox (**To approve** on
the new Booking **Approvals** page) and the maker sees it under **My submissions waiting**. Today the checker finds
it in the Booking Dashboard **To approve or pay** band and on the pricing, seasons and stop-sales pages.

| Work | Maker | Checker | Where |
|---|---|---|---|
| Tour content: a new or rewritten tour before it is published | Staff member | Business owner (enforced) | CIS Content workspace and Review Queue |
| Prices, seasons, stop-sales, add-ons | Staff member (once allowed to enter prices, see below), tech lead or business owner | Business owner, or the tech lead for the business owner's own work | Booking **Approvals** (coming with Today); today, the Booking Dashboard **To approve or pay** band and the pricing, seasons and stop-sales pages |
| A booking below the floor margin, a lower cancellation fee, an allotment | Staff member at the B2B desk | Business owner (tech lead as backup) | Booking approval inbox (coming with Today) |
| CIS settings, compliance exceptions, data erasure | One admin | The other admin | CIS **Needs your approval** |
| Supplier payments, supplier bank changes, terms | - | Business owner only | Booking (Decide band, coming with Today) |

What is true in the code today:

- **Tour content.** Enforced. The staff member's CIS custom role "Content writer" holds `review.act` and
  `content.write` but not `content.publish`, and a custom role without `content.publish` never publishes, whatever the
  setting `cis.content.publish_two_person`. In CIS the staff member does not see Publish, Approve, Make current or Unpublish: in
  their place each page says who approves ("Waiting for approval: an administrator or a content lead publishes
  this"), and a Review Queue row says who it waits for and when. A rewrite the staff member starts waits in the Review Queue. On a saved
  tour wording draft the staff member presses **Send for approval**; it then waits on the business owner's CIS Today
  as "Sent for your approval", next to every open fact draft (a fact draft needs no send step). Saving the draft
  again takes it back until it is sent again. Nothing rings or e-mails: the business owner sees it when opening
  Today. A rewrite the shadow auto-publish switch would have published is marked "Would have published" in the
  Review Queue, where the business owner can approve such rows together.
- **Replacing a published tour from a supplier sheet.** In CIS **Upload › Duplicate Review** the staff member is not
  offered Replace on a tour that was ever published (on sale, paused or retired); the row says why. The staff member chooses
  Merge (the changes wait for the business owner as one draft) or Keep both (the sheet is kept as an extra version).
  An administrator or a content lead replaces the tour.
- **Prices.** The Booking Sales role cannot enter prices. When the staff member starts to enter prices or add-ons,
  the tech lead gives a Booking custom role cloned from Sales. Custom roles can never hold an approve permission, so
  every price the staff member makes waits for the business owner.
- **Self-approval** covers only work the business owner made, never the staff member's work.

## Agency side

Every agency member sees AA tours and AA net prices. Margins stay hidden from assistants and viewers. Owners and
editors rewrite tours and write articles in the Content studio; CRM members use the CRM as a sales tool.
TripPlanner is the agency's channel to travellers: a tour appears there once the agency has a version of it allowed
for publishing. An agency always lands on Content first.

> [!NOTE]
> Today a CRM member gets a Content studio membership only through a separate invitation, and only owners, editors
> and consultants see AA net prices. Coming with Today: every CRM member also holds a studio membership (owner →
> owner, consultant → editor, assistant → viewer), and AA net prices are on by default for assistants and viewers.
> The agency owner can switch them off per agency.

### Agency owner

Your roles: owner in the Content studio and in the CRM; you also manage the agency's TripPlanner.

- **Where you land.** Today: the Content studio dashboard. Coming with Today: Agency **Today** (`/portal/today`):
  1. A work band (Late, Due today, Decide): refunds, discounts and partner commissions to approve, AA holds about to
     expire, changed final quotes, new TripPlanner leads.
  2. A fixed **What you sell** frame: search AA tours, tours new or re-priced this week, a link to AA prices.
  3. Content work: articles to approve, articles ready to publish.
  4. Up to four KPIs. Plan and invoices move to **Account › Plan & bill**.
- **What you see.** AA tours (Marketplace) and your AA prices (net B2B by tier or contract); My Tours, Articles,
  Social posts and publishing to WordPress or Facebook; the whole CRM with margins, net and cost; TripPlanner leads.
  You never see another agency's data.
- **Daily.** Approve refunds above the threshold, discounts and partner commissions. Watch AA holds near expiry and
  AA price changes. Hand new TripPlanner leads to a consultant.
- **Weekly.** Pick AA tours for your catalogue and approve the rewrites, so they go live on your TripPlanner. Approve
  and publish articles. Check sales, win rate, the AA invoices you owe, your team and your plan.
- **Only you approve.** Refunds at any amount, discounts, partner commissions; team invitations and roles; payment
  settings; terms; reassigning and deleting or exporting clients; agency export; AA support access to your agency;
  TripPlanner settings; add-on requests; studio channels, members and billing.

| Job | App |
|---|---|
| What to sell and at what price | Content studio (Marketplace, AA prices) |
| Rewrite a tour, write an article | Content studio |
| Sell, quote, hold and confirm with AA, collect payment | CRM |
| Reach travellers | TripPlanner (your page or your own domain); leads arrive in the CRM |

### Agency consultant

Your roles: agent in the CRM. In the Content studio: none today unless invited; editor by default (coming with
Today), and the owner can lower it to viewer. You can read the TripPlanner settings.

- **Where you land.** Today: the Content studio dashboard if you have a studio membership; without one you see "No
  Content studio access", so ask the owner for a studio invitation. Coming with Today: Agency **Today** with "my
  trips" by next step (client replied, deposit due, documents missing), a **New trip** button, the **What you sell**
  frame and, for newcomers, three steps: create a trip, find an AA tour, send a proposal.
- **What you see.** AA tours, AA net prices and the AA booking terms; the whole CRM; most Settings read only; My Tours
  and Articles when you are an editor. Hidden: team, the agency's plan and invoices, exports, client import and
  merge, settings changes.
- **Daily.** Create trips from calls, WhatsApp and e-mail; build proposals from AA tours; hold and confirm with AA.
  Answer clients, chase deposits and collect documents before departure. Take TripPlanner leads.
- **Weekly.** Rewrite one or two tours or one article for the agency site (as an editor). Check new or re-priced AA
  tours.
- **What you approve.** Confirming an AA line (with the owner): it creates a real booking at AA. Refunds below the
  owner's threshold.

| Job | App |
|---|---|
| Tours and prices | Content studio, or the AA tab in the CRM trip builder |
| Sell, quote, hold and confirm with AA | CRM |
| Rewrite a tour, write an article | Content studio |
| A traveller plans alone | TripPlanner; the lead arrives in the CRM |

### Studio viewer

Your role: viewer in the Content studio (read only). A CRM assistant gets this membership by default (coming with
Today).

- **Where you land.** Today: the Content studio dashboard. Coming with Today: Agency **Today** with the **What you
  sell** frame and the agency's published content.
- **What you see.** AA tours, the "from" prices, and AA net prices (on by default, coming with Today; today the AA
  prices page says to ask the owner). Published content, brand and facts.
- **What stays hidden.** Margins; plan and invoices (owner only, coming with Today). Today some write buttons still
  show and the save is refused; coming with Today they are hidden.
- **Daily.** Read and copy published content.
- **What you approve.** Nothing.

If you are also a CRM assistant: the CRM hides margins, money-field edits, AA confirmation, AA prices in the CRM,
proposal publishing and marketing, and you message clients only on trips assigned to you. Your daily work is
passports, rooming lists and vouchers on your assigned trips.

## Traveller

TripPlanner, as a guest. There is no account: a browser cookie proves the trip is yours, and you come back through the
link the agency sends from its CRM.

- **What you see.** On the AA demo site, the AA catalogue. On an agency page (`/{agency}` or the agency's own domain),
  only that agency's tours with the agency's "from" prices. The map planner, the AI helper, share, print and calendar
  export.
- **What stays hidden.** Other people's trips, net prices. AA pages on an agency domain answer "not found".
- **Send your plan.** On an agency page, **Send to {agency}** turns your trip into a lead in that agency's CRM. The
  AA demo site offers **Share this trip** only.
- Coming with Today: a **Continue your trip** card when your browser already holds a trip, and an agency welcome
  screen with its tours before the map.

## Other roles in the code (unused today)

These roles exist in the apps, but nobody holds them. The three team members cover their work.

| Role (app) | Purpose | Covered today by |
|---|---|---|
| Content Team, Tenant content QA (CIS) | Write AA content; check agency content | Staff member (custom "Content" role); tech lead for agency-content checks |
| Product & operations (Booking) | Make and approve prices and contracts | Business owner and tech lead |
| Finance (CIS, Booking) | Agency invoices and payments, billing settings | Business owner |
| AI Operations (CIS) | Providers, caps, AI spend | Tech lead |
| Support, Customer Success (CIS, Partner `/staff`) | Help agencies in their portfolio, support sessions | Tech lead |

## Read more

- [App access and operations](app-access-and-operations.md): accounts and sign-in for each app.
- [Business owner onboarding and pricing](business-owner-onboarding-and-pricing.md): the price system step by step.
- Runbooks: [CIS admin](cis-admin-runbook.md), [Booking admin](booking-admin-runbook.md),
  [Booking price setup](booking-price-setup.md), [CRM](crm-runbook.md), [Content studio](content-studio-runbook.md),
  [TripPlanner](tripplanner-runbook.md).
