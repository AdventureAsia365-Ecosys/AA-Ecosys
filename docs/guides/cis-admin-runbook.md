---
id: GUIDE-12-cis-admin
title: CIS admin runbook
description: How Adventure Asia staff get into the CIS admin console and keep their sign-in safe, what each staff role can do, the daily content flows from upload to Master Content, managing staff, tenants and agencies, launch pricing, and where to look when something is wrong.
type: how-to
status: draft
owner: nghiep
audience: [owner, staff, engineer]
applies_to: [aa-cis-frontend, aa-cis-api]
last_reviewed: 2026-12-08
review_every_days: 90
related: [GUIDE-12, GUIDE-12-ai-reports, GUIDE-04, GUIDE-01, OPS-04, AA-1020]
---

# CIS admin runbook

Part of [app access and operations](app-access-and-operations.md). A Vietnamese version of this page is
[cis-admin-runbook.vi.md](cis-admin-runbook.vi.md).

## What changed (2026-12-08)

- **Today replaces My work.** After sign-in you land on **Today** (Home › Today): what waits for you, the most urgent
  first, in bands **Late**, **Due today**, **Decide**, **Do** and **Keep an eye on**. Old links to My work open Today.
  See section 7, "Start your day on Today".
- **The bell speaks plainly.** Each notification is a sentence and opens the page that handles it. **View all** at the
  bottom of the bell opens the **Notifications** page with every notification. See section 8.
- **Sign-in keeps your page.** A link you open without being signed in (for example a Review Queue row someone sent
  you) opens again after you sign in, instead of the start page.

## What changed (2026-12-03)

- **Security page.** Every staff member can now set up an authenticator app by scanning a QR code, change their
  password, replace the authenticator after a phone change, or remove it. Open **Platform › Security** in the menu, or
  **Security** in the account menu. Each visit starts with **Confirm it's me**, and an eye button shows or hides what
  you type in a password field. See section 4.
- **Reset sign-in.** If someone loses the phone with their authenticator app, a second platform owner presses
  **Reset sign-in** on **Platform › Staff & access**. You cannot reset your own sign-in. See section 7, "Help someone
  who lost their authenticator".
- **Launch pricing.** Agencies use the products free while the setting **Plan fees: charged or reference only** is
  `reference_only` (the default). The price list stays as a reference price, totals show 0 and Tenant 360 shows
  "Free at launch". See section 7, "Plan fees at launch".
- **Agency approval of AI tour text.** On by default: an agency's TripPlanner site shows a tour text that AI wrote only
  after someone at the agency approves it. Text that AA's checks hold never reaches the agency. See section 7.
- **Held tours in the Review Queue.** Tours held by the elephant riding policy carry a badge, stay off sale until a
  reviewer approves them, and have their own filter. See section 7, "Review and publish".
- **Hand-made tours.** A change to the facts of a published tour is now a draft that another person publishes. The
  editor also has images from the photo library, a catalog place picker, a "Who this change reaches" box and a
  TripPlanner preview link. See section 7, "Make one tour by hand".
- **Menu.** The menu now has eight groups (Home, Tenants, AA Catalogue, Tenant content QA, AI & spend, Writing Lab,
  Trade, Platform), and several pages moved or were renamed. See section 6.
- **Read-only sessions** no longer show buttons they cannot use.
- **Text sizes.** The admin now uses one scale for text sizes and spacing. Pages look a little tidier; nothing works
  differently.

## 1. Who uses it

The CIS admin console is the staff website of the content system. Adventure Asia staff use it to bring tour files in,
rewrite and review tours, keep the tour catalog (Master Content), and look after tenants, partner agencies, jobs and
spend. The business owner uses it to see the whole platform. Partner agencies never use it.

## 2. Address

| What | Dev address |
|---|---|
| Admin console | `https://aa-cis.lumiguides.it.com` (opens the sign-in page) |
| Staff sign-in page | `https://staff-auth.lumiguides.it.com` (you reach it from the console; do not bookmark it) |
| API health, for engineers | `https://api-cis.lumiguides.it.com/health` |

## 3. Get an account

1. Ask a platform owner (today the tech lead) for access, with your `@adventure.asia` address and the work you do.
2. The owner opens **Platform › Staff & access**, chooses **Add staff**, types your name and work e-mail, and picks a
   preset for your job (for example **Administrator**, **Business owner** or **Content + Product & operations**). A
   preset sets your CIS, Booking and CRM roles in one go. **Show all roles** lets the owner pick the **CIS role**, the
   **Booking role** and the **CRM roles** one by one instead.
3. You receive an invitation e-mail. If it does not arrive within a few minutes, the owner opens your row, then
   **Manage access**, and presses **Resend invite** (at most once every 10 minutes and five times a day).

Only a platform owner who signed in with a company e-mail can add accounts, change roles or disable an account.
Leaving the company: the owner disables the row (it is never deleted, so the history stays).

## 4. Sign in and out

1. Open `https://aa-cis.lumiguides.it.com`.
2. Choose **Sign in with company email**.
3. On the Adventure Asia sign-in page, type your work e-mail address.
4. Without an authenticator app, type the one-time code from the e-mail. With one, choose the password option, type
   your password, then the 6-digit code from the app; the e-mail code is no longer offered to you.
5. You land on **Today** (Home › Today), or on the page you opened before signing in: the read-only viewer lands on
   the Review Queue, the tenant-desk and AI roles on their first page. Start at Today: it lists what waits for you,
   the most urgent first (section 7, "Start your day on Today").
6. To sign out, open the account menu (your initial, top right) and choose **Sign out**.

A session renews itself while you work and ends after about 12 hours.

Administrators need an authenticator app once the company switches that rule on. If the sign-in page says that
administrators must sign in with their password and authenticator code, choose **No authenticator yet? Set one up**
and follow the steps below.

### Your sign-in security (Security page)

Every staff role can open the Security page: **Platform › Security** in the menu, or **Security** in the account menu.

1. Press **Confirm it's me** and sign in once more on the usual Adventure Asia page. You come back to the Security page
   for a few minutes; the page shows how long the security session lasts. Press **Done** when you finish.
2. The page shows how this sign-in was made (an e-mail code, a password, an authenticator code) and whether your
   **Authenticator app** is **On** or **Not set up**.

To set up an authenticator app:

1. Press **Set up authenticator**.
2. In your authenticator app (Google Authenticator, Microsoft Authenticator, 1Password or similar), tap **+** and scan
   the QR code. The app adds an entry named "AA Staff". If you cannot scan, press **Copy key** and type the setup key
   into the app instead.
3. Type the 6-digit code from the app and press **Verify code**. The code changes every 30 seconds.
4. Choose a long password and type it twice. Fill **Current password (only if you have one)** only if you already had
   a password; otherwise leave it empty. Press **Turn on authenticator**.
5. Press **Sign out and sign in again**, then sign in with your password and the code.

Other actions on the page:

- **Replace (new phone)**: scan and verify on the new phone. The entry on the old phone stops working.
- **Change password** (only while the authenticator is on): type the current and the new password, then
  **Save password**. The new password works from your next sign-in.
- **Remove**: asks you to confirm and for your current password. You go back to the e-mail code and your password stops
  working. Setting up an authenticator again later needs the tech lead, because nobody knows that password.
- Every password field has an eye button (**Show password** / **Hide password**).

Every change is recorded in the **Audit log**. The automated test accounts can open the page but cannot change
anything there.

## 5. Roles

Each person has one CIS role. The main ones:

| Role | What it can do |
|---|---|
| **Administrator** (`admin`) | Every page, including the Platform group (staff, roles, audit, jobs, alerts, settings, docs) and every tenant. The business owner has this role |
| **Content Lead** | Content work, plus publishing approvals, photos, atoms, SEO, Facts edits, tenant content QA and the Writing Lab |
| **Content Team** | Content work: **Import tours**, **Content workspace**, **Rewrite (S1)**, **Review Queue**, **Master Content** and the catalogue pages it can read |
| **Tenant Content QA** | Tenant content QA pages, Facts edits and the Writing Lab; reads the content pages |
| **Customer Success** | The agencies assigned to them (Tenants directory and Tenant 360 with their money tabs, members, view as tenant), **Assignments**, **CRM agencies** (read) and **Reference prices** (edit) |
| **Support** | The agencies assigned to them and the unassigned pool: send invitations again, view as tenant; never prices or money |
| **Finance** | Billing and subscription tabs of every tenant, **Plans & add-ons**, AI & spend |
| **AI Operations** | AI & spend and the Writing Lab; reads the content pages |
| **Viewer (read-only)** | Read only, used by the automated checks; it cannot be given to a person |
| **Owner flag** | An administrator with the owner flag also manages staff accounts. Today: the tech lead and one locked emergency account |

**Platform › Roles & permissions** (administrators) lists exactly what each role can do. A platform owner can also make
a custom CIS role by copying a built-in one and ticking its permissions (section **CIS custom roles** on the Staff &
access page).

Some buttons need more than the page: for example editing **Facts**, publishing **AA content** and every tenant setting.
The server checks the role again on every change, and a read-only session sees no buttons it cannot use.

The same account also carries a **Booking role** (Booking admin, Sales, Product & operations, Finance, or none) and
any number of **CRM roles** for the CRM staff work (none by default):

| CRM role | What it allows |
|---|---|
| **Agency admin** | The write buttons of **CRM agencies**: **Create agency**, **Invite first owner**, **Lock**, **Unlock** |
| **Operations** | The CRM staff console for AA ground operations (traveller details released for a trip with a confirmed AA line) |
| **Support** | The CRM staff console for support sessions; each session also needs the agency owner's grant in the CRM |

After a role change, ask the person to sign out and in again; until then the session may keep the old access for up
to 15 minutes.

## 6. The menu

The left menu has eight groups. Each group folds on its own, and you see only the pages your role may open.

| Group | Pages |
|---|---|
| **Home** | **Today**, **Overview**, **Reports**, **Data coverage** |
| **Tenants** | **Directory**, **Assignments**, **CRM agencies**, **Data erasure**, **Plans & add-ons** |
| **AA Catalogue** | **Import tours**, **Content workspace**, **Rewrite (S1)**, **Review Queue**, **Master Content**, **Tours missing data**, **Atoms & routes**, **Places**, **Place cards**, **Photos**, **Facts**, **Reference prices**, **Supply copy**, **AA content**, **SEO Intelligence**, **Catalogue settings** |
| **Tenant content QA** | **Content quality**, **Review log**, **Slate**, **Compliance** |
| **AI & spend** | **AI gateway**, **Spend**, **Usage explorer** |
| **Writing Lab** | **Stages**, **Writing memory**, **Eval runs**, **Jev Decisions** |
| **Trade** | Pages of Booking admin: **Booking admin**, **Agency billing**, **Agency tiers**, **B2B desk** (they open in the same tab) |
| **Platform** | **Staff & access**, **Roles & permissions**, **Security**, **Audit log**, **Jobs**, **Alerts**, **Settings**, **Infra limits**, **Delivery**, **Compliance readiness**, **API Docs**, **Data model**, **Docs**, **Product map**, **UI kit** |

Old addresses of moved pages still open the new page. The UI opens in English; switch the language in the top bar.

**Supply copy** and **Compliance** review one item at a time in a side panel. Press **J** for the next item and **K**
for the previous one; after a decision the next waiting item opens by itself.

**Docs** (Platform) is the reader for this documentation: search or filter the catalog on the left, read the page on
the right, and switch between English and Vietnamese when a page has a translation.

![The Docs page of the CIS admin: the catalog list with search and filters on the left, the reading pane on the right](images/cis-admin-docs-reader.png)

Screenshot: the **Docs** page on Dev, captured 28 Oct 2026, before the menu changed.

## 7. Day-to-day tasks

### Start your day on Today

**Today** (Home › Today, the page you land on) lists what waits for you, the most urgent first:

| Band | What is in it |
|---|---|
| **Late** | Items that waited longer than their queue allows |
| **Due today** | Items that reach their time limit before 23:59 (Vietnam time) today |
| **Decide** | Approvals you may give: Review Queue tours ready to review, settings, compliance exceptions, data erasure |
| **Do** | Work your role does: supply copy drafts, hotels and services with no description, AA content drafts, compliance holds, platform items |
| **Keep an eye on** | Backlogs and unread alerts; shown, never added to the total |

- A queue with five items or fewer shows each item by name, with how long it has waited and its due time. A bigger
  queue is one row with its count; **Open** shows the list with the same filter, so the number there matches.
- The time each queue may wait before it turns late is a setting: **Platform › Settings**, area **today** (for
  example 48 hours for the Review Queue, 168 hours for hotels and services with no description).
- The **CIS** chip shows when the page was read. **Refresh** reads it again; the page does not refresh by itself.
- The platform rows come from the **Overview** status page itself: Today shows the same "things need you" number
  as that page, with its own **Platform status** chip. When the status page is slow or cannot be read, the CIS rows
  still show.
- Administrators see a **Deploys** chip: **Deploys: hold** while a CIS job is queued or running or a rerun wave is
  open (do not merge or deploy backend then), **Deploys: clear (CIS)** otherwise, **Deploys: not checked** when the
  deploy gate cannot be read. The chip reads CIS only: Booking and Partner job tables are not checked here, so their
  own deploy check still applies.
- The bell's unread count is the **Unread alerts** row under **Keep an eye on**; the bell has **Open Today** next to
  **View all**.
- The business owner does not see the engineering rows (platform items) or the Deploys chip; CIS Today shows only her
  CIS work. A Booking Today page for her is planned and not built yet.

### Bring new tours in

1. Open **Import tours**.
2. Follow the steps on the page: **Choose files** (the tour Excel files), **Upload**, **Check**, **Save**, then
   **Duplicates** for tours that look like ones already in the catalog. The page shows the largest file size and the
   most tours per file; an administrator changes them in **Platform › Settings**.
3. The new tours appear on **Rewrite (S1)** under **Tours ready for rewrite**. **Trash** removes a wrong source tour;
   **Show the trash** lets you restore it.
4. The import history on the same page lists every import with its tabs and the person. **Report** downloads one line per
   row (CSV). **Undo** first counts, then removes the new tours nobody has worked on; it lists the tours that stay with
   the reason. A tour that the import replaced is not brought back: open its old version from that list. An
   administrator changes how many days an import can be undone in **Platform › Settings**.

### Make one tour by hand

Use this when a supplier sends a single tour by e-mail or PDF instead of an Excel sheet.

1. Open **Content workspace** and press **New tour**.
2. Fill **Basics**: the tour name, the country and the **AA supplier** (pick it from Booking's list; search by name or
   code). Picking a supplier fills an empty country from its Booking record, which is shown read-only below. A
   supplier that is missing from the list is added in Booking by the contracting team. Do not type personal data
   (names, phone numbers or e-mail addresses of people).
3. Press **Create tour**. From now on the form saves by itself as you type ("Saved 10:42" under the title).
4. Add one **day card** per day: a title, at least one place, the meals included, where the travellers sleep and what
   happens. Pick each place from the catalog search; a place you type instead is marked "typed, not in the catalog"
   and is not on the map until the pipeline locates it. Then add the items under **What is included** and **What is
   not included** (the quick-add chips help). The tour types and the quick-add chips are lists an administrator edits
   on **Platform › Settings** (content area).
5. Under **Images**, press **Choose from the photo library** for the cover, and **Add photos** on each day. The most
   photos per day is a setting on **Platform › Settings**.
6. Watch **Before you publish** on the right: every item must be green. The minimums (days, included and not included
   items) are settings an administrator changes on **Platform › Settings**. The box **Who this change reaches** below
   it counts the agencies, TripPlanner pages and Booking trip plans that a publish reaches. It is for information and
   never blocks publishing.
7. Open **Customer wording**: the text starts from your facts. Rewrite it, give a reason, **Save draft**, then
   **Run checks** and, when they pass, **Publish**. With two-person publishing on, a content lead who did not write the
   wording **or the facts** publishes it. The required list is checked on every publish, also when a Rewrite (S1) run
   or a Review Queue approve would publish the tour: an incomplete hand-made tour stays unpublished.
8. **Preview** shows the tour as a traveller reads it, on a desktop or a phone width. **History** lists every change of
   the facts.
9. To show the tour on TripPlanner before it is published, press **Make a preview link**, then **Open the preview on
   TripPlanner** or **Copy link**. The link works for a limited time (a setting) and only until the facts or the
   wording change. Anyone with the link can open it, so send it only to reviewers.

Once a tour is published, a change to its facts is saved as a draft: write the reason and press **Save as draft for
review**. Customers keep seeing the published facts. The box **Draft pending review** shows each change next to the
published value. With two-person publishing on, a content lead or an administrator who did not write the draft presses **Publish the
draft**. **Discard the draft** drops the draft and keeps the published facts.

### Link old tours to their AA supplier

1. Open **Content workspace › Supplier links**. It lists the live tours whose supplier is only the text of their Excel
   sheet, with the AA supplier that text names when it names exactly one.
2. Press **Link to …** on a row to accept a suggestion, or select rows and press **Link selected** to choose the
   supplier yourself.
3. Content leads and administrators can press **Link suggestions…**: run the **Dry run** first, then **Link them**. Each
   run links at most the number set on **Platform › Settings** (100 by default); run it again for the rest.

### Rewrite tours

1. Open **Rewrite (S1)**, filter by country or file, and select the tours.
2. Check **Brand Identity** and **SEO Mode** (Standard, Aggressive or Minimal). The model is set on
   **AI gateway › Routing**, not here.
3. Press **Run Rewrite** and confirm. The box says how many tours run at a time and the most one run takes; both are
   set on **Platform › Settings**. Either every tour you chose starts or none does: when a tour cannot start (for
   example, it is already being rewritten), the box names it and **Take them out of the selection** removes it.
4. Follow the run in the **Rewrite run** box: each tour goes through Generating content, Validating & scoring, Brand
   audit and Final check, then shows its result. **You can close the page**: the run goes on, and any colleague who
   opens **Rewrite (S1)** sees it. The result of the last run stays there.
5. **Stop the waiting tours** cancels the tours that have not started. A tour being rewritten always finishes. The
   person who started the run, or someone who may publish without approval, can stop it.

> [!WARNING]
> A rewrite calls paid AI models. Start with about three tours, then at most about fifty. A larger run needs the
> business owner's approval with a price first.

### Review and publish

1. Open **Review Queue** and keep the **Pending** filter. The **Reasons** column says why each tour is held; its
   colours separate product-truth or structure problems (red) from brand, style or SEO problems (amber).
2. Open a tour. Only the itinerary days to fix are shown, each problem highlighted with its reason (**Must fix**,
   **Confirm** or **Check**); **Show all days** opens the rest, and **Source day** shows the source text of that day.
   Lines on a grey background are fact lines copied from the source day (meals, overnight, distance): keep them as
   written. Edit the text under each day heading (the heading stays as it is), say why, and press **Save edits**: your
   edits become an edited copy, the AI text is kept. Text above Day 1 has its own box (**Before Day 1**); when no day
   heading can be read, the whole itinerary is one box (**Whole itinerary**): start each day on its own line, like
   "Day 1 — Arrival", and save.
3. Press **Publish to Master** to put your edited copy live: only structural checks run (no empty day, the days of the
   source, readable headings, no broken markup, the SEO lengths), no AI re-check and no score floor. Tick the
   confirmations it asks for (elephant riding, and forbidden words or meal or clock lines the source does not state).
   Which of those a tick may clear is the setting **Points a person may confirm when publishing an edited tour**: a
   point an administrator took off that list shows as **Must fix** instead. When the setting **Publish a human-edited
   tour without AI re-validation** is off, press **Run checks** first.
4. For a tour you do not edit, choose **Approve** to publish it to Master Content as it is, **Reject** to keep it out,
   or **Regenerate** to rewrite it again (a paid call). **Dismiss** drops a stale failed version from the queue without
   editing or publishing it. **Regenerate** is refused, with the reason on the screen, while the tour is part of a
   Rewrite (S1) run that has not ended: wait for that run, no second call is paid.

Tours held by the elephant riding policy carry the badge **Elephant riding policy** and **Off sale until approved**,
with the fields where the ride was found. The filter **Elephant riding policy (n)** lists only them. **Approve** puts
the tour on sale as it is (the ride is kept, never rewritten away); **Reject** keeps it off sale. Held tours wait for a
reviewer: an agency never sees such text in its approval list, and it is never shown on an agency site.

### Find the live tours that miss data

1. Open **Tours missing data**, next to **Master Content**. Whoever has Master Content has this page.
2. Read the countries: live tours, tours with a gap, and what is missing most often.
3. Choose a country or an item under **Missing**. The tours with the most gaps come first; the link keeps the filter.
4. Open a tour to see its own page, or press **Export CSV** to take every tour of the filter with you.

"Not known" means a check could not be read just now; it is not counted as a gap. The missing counts of
**Data coverage** open this page on that item, and **Reference prices** opens on the tours that need work.
A gap can be accepted on purpose: such tours are not listed, and the list says how many there are. **Data coverage**
includes them in its count, so its number can be higher than the list.

### Read and export Master Content

1. Open **Master Content** and search for the tour.
2. Use **+ Add Panel** to compare versions side by side, **Export Comparison XLSX** or **Export this version as
   DOCX** to share one.

### Manage staff (owners only)

1. **Staff & access**: add, change role, disable or sign someone out. **Open in Booking** opens the same person in
   Booking admin. The list shows the **CIS role**, **Booking role** and **CRM role** of every account (also in the CSV
   export).
   - Change roles: open the row, then **Manage access**. Press **Apply** on a preset, or press **Show all roles**, pick
     the CIS role and Booking role, tick or untick the CRM roles, and press **Save roles**. The change is saved in CIS
     first, then in the company sign-in, and recorded in the **Audit log**. You cannot change your own CIS role; you can
     give yourself a Booking or CRM role.
   - **Presets**: **Administrator** gives CIS Administrator, Booking admin and CRM Agency admin in one save (other CRM
     roles stay); **Business owner** gives CIS Administrator and Booking admin. No preset makes the person an owner of
     the staff list; that stays a separate, recorded step by the tech lead. Owners edit the presets in the
     **People-role presets** section.
   - If a save says the sign-in update is pending, press **Update sign-in again**. It makes
     the company sign-in match the row exactly, so a CRM access given by hand outside this page is removed unless the
     row has that CRM role: set the role on the page first.
   - **Directory health** (top of the page) compares the sign-in groups with the list once a day or on **Check now**;
     a CRM role that differs is listed as a finding. The automated test accounts allowed on Dev are listed apart.
2. **Audit log**: who changed what and when. Filter on `staff.security.` to see Security page changes and sign-in
   resets.
3. **Alerts**: the **Catalogue** tab lists every alert condition of the platform (alarms, security and database rules,
   budgets, the in-app checks of CIS, Booking and the CRM) with its severity, threshold, where it is changed and its
   live state; the **Recipients** tab sets who receives alarm and budget e-mails ("All alerts" or "Page alerts only").

### Help someone who lost their authenticator

Use this when a staff member lost the phone with their authenticator app, or the app stopped working. A platform owner
does it, and never for themself: ask another owner.

1. Check first that the request really comes from this person: a call or a face-to-face check, not only an e-mail or a
   chat message.
2. Open **Platform › Staff & access**, open the person's row, then **Manage access**.
3. Press **Reset sign-in**. Type a reason (the field names its length, 20 characters by default); it is saved in the audit log with your name.
4. Press **Reset sign-in** in the dialog. Their authenticator app is turned off and they are signed out on every
   device. Their password does not change.
5. The person receives an e-mail saying what happened. If the page says that no e-mail was sent, tell them yourself.
6. The person signs in with the e-mail code and sets up a new authenticator on the Security page (section 4), typing
   their current password there if they know it. If they also forgot the password, the tech lead sets it up with them.

The button is greyed out for your own account, a disabled account and an account with no work e-mail. The emergency
(break-glass) account is managed only through its own runbook. If the dialog says resetting is not set up on this
server, nothing changed: tell the tech lead. If it says the reset did not finish, press **Reset sign-in** again.

### Tenants and partner agencies

1. **Tenants › Directory**: **New Tenant**, then **Create Tenant**, creates a partner brand for the Content studio.
   The tabs on top of the list filter by status; the row menu suspends, restores or offboards a tenant.
   Open a tenant for its Tenant 360 page with five tabs: **Content** (Tours, Activity or Pipeline, Social Content,
   Quality), **Usage & money** (Usage & Billing, Subscription, Cost, API Usage, Settings), **Brand & markets** (Brand &
   voice, Markets), **People** (Members) and **Audit**; each role sees only its sections. Old tab links still open the
   right section. **Members** invites Content studio members, sends an invitation again, changes a role or removes a member.
   **Tenants › Assignments** shows who looks after which agency; only administrators assign.
2. **Tenants › CRM agencies**: the partner agencies of the CRM. **Create agency**, **Invite first owner**, **Lock** and
   **Unlock** need the CRM role **Agency admin** (set on the Staff & access page, then sign in again) and a ticket
   reference; other admins can read the list and the usage. Details: [CRM runbook](crm-runbook.md#3-get-an-account).
3. **Agency approval of AI tour text**: by default an agency's TripPlanner site shows a tour text that AI wrote only
   after someone at the agency (an owner or editor) approves it in the Content studio. There the agency sees the tour
   as "Waiting for my approval" and presses "Show on my site". Nothing changes in the CIS admin screens. Text that AA's
   checks hold (for example in the Review Queue) never waits for the agency's approval: the agency sees it as not
   ready. To turn approval off for one agency (on its written request, or for a demo agency), open
   **Platform › Settings**, setting **Agency approval before AI tour text goes live**, **Applies to: One tenant**,
   value off, with the reason. The change is audited, and the agency's site follows within 30 minutes (TripPlanner's
   catalogue cache). Approved and agency-edited text is always shown. Turning approval off never publishes text that
   AA's checks hold.

### Plan fees at launch

No plan fee applies at launch (the business owner's decision of 2026-12-02). The setting **Plan fees: charged or
reference only** on **Platform › Settings** (billing area) decides it:

| Value | What happens |
|---|---|
| `reference_only` (default) | Every agency uses the products free. The plan price list stays as a reference price: the quote keeps its lines, totals 0, and Tenant 360 › Subscription shows "Free at launch: list prices are reference only". Booking's monthly software invoice drafts total 0 with the list price in each line. An ended trial becomes active, never past due |
| `charge` | The list prices are billed again: the next monthly software draft of every agency bills its plan, and an ended trial without a recorded payment becomes past due |

AI budgets and plan limits never depend on this setting. Switch to `charge` only when the business owner decides the
price list applies, and tell the agencies first. The change is proposed with a reason and approved by a second staff
member while two-person approval is on.

### A person asks for their data to be deleted

1. Open **Tenants › Data erasure**. Run the DRY RUN first and read what it would delete.
2. Apply only after the check, following the [data request and erasure runbook](../legal/dsar-erasure-runbook.md).
   Only the CIS part has a button; the other apps follow that runbook by hand.

### Watch the platform

- **Overview**: one screen with the state of the system. **Data coverage**: tours counted from upload to TripPlanner,
  Booking and the CRM.
- **App health**: open an app's row on **Overview** (tab **Now**, table **Apps**): is the app up and why, which commit it
  runs; for CIS also the workers (**Same commit** or **Mismatch**) and the **Deploy gate** (**Safe to deploy** or
  **Deploy waits**).
- **Jobs** (Platform): background work, queued, running and failed, with a drawer per job.
- **Notifications** (the bell's **View all**): every notification your role may read, newest first, 50 a page, with
  **Unread only** and **Mark all read**.
- Spend and reports: see the [AI providers and reports runbook](ai-providers-and-reports-runbook.md).

## 8. When something looks wrong

| You see | Look at | Then |
|---|---|---|
| A red dot on the bell (top bar) | The bell list: the newest notifications, each a sentence | Choose it to open the page that handles it; **View all** lists every notification |
| A page shows an error or stays empty | **Overview**, row **CIS** of **Apps**: is CIS up and is the commit the same on API and workers? | Take a screenshot and send it with the time |
| Rewrites or reviews do not move | **Jobs** (failed jobs) and **AI gateway** (a provider not OK) | If a provider refuses calls, tell the engineer on duty; refused jobs are put back in the queue once it answers again |
| The sign-in code does not arrive or the code page refuses you | Spam folder; wait two minutes, then ask for a new code | Still failing: the engineer on duty follows the [staff sign-in playbook](../ops/playbooks/cognito-login.md) |
| The sign-in page says administrators must use their password and authenticator code | You have no authenticator yet, or you used the e-mail code | Choose **No authenticator yet? Set one up**, or sign in again with the password option |
| You lost the phone with your authenticator app | Nothing to check | Ask another platform owner for **Reset sign-in** (section 7); if you also forgot your password, ask the tech lead |
| The Security page says your account has a password nobody knows | Do you know your current password? | Type it in the current-password field; otherwise ask the tech lead to set up your authenticator with you |
| An alarm e-mail | The alarm name in the subject | Forward it to the engineer on duty if it stays in ALARM |

During the dev phase the tech lead is the engineer on duty. Normal issues go to Jira; urgent ones by direct message.

## 9. Dev-phase caveats

- Test data only. Tours, tenants and agencies on Dev are for testing.
- **Rewrite (S1)**, **Regenerate** and the AI checks depend on the AI providers. When a provider refuses calls, these
  fail or wait; refused jobs are put back in the queue from **AI gateway** once the provider answers again.

## Sources (for maintainers)

Read from AA-CIS-App `main` on 2026-12-03 (Today, bell and sign-in parts on 2026-12-08: `frontend/app/admin/today/messages.ts`, `frontend/app/admin/notifications/messages.ts`, `frontend/app/_kit/NotificationsBell.tsx`, `api/services/notification_labels.py`, the `cis.today.*` settings, root ADR 0025): `frontend/lib/adminIa.ts` and `frontend/app/_kit/adminNav.tsx` (menu),
`frontend/lib/rbac.ts` (roles and permissions), `frontend/app/login/messages.ts`, `frontend/app/security/messages.ts`,
`frontend/app/_kit/passwordField.messages.ts`, `frontend/app/_kit/useAdminShell.tsx` (account menu), the `messages.ts`
files of `admin/platform/staff` (with `reset.messages.ts`), `content-workspace`, `upload`, `s1-rewrite`, `review`,
`master-content`, `platform/apps`, `platform/settings`, `tenants` (with `_components/commercial.messages.ts`), the
settings definitions in `shared/settings/compiled_defaults.json` (`cis.billing.plan_fees_mode`,
`cis.content.t2_requires_agency_approval`), `CONTEXT.md` with its detail pages on staff roles and on tenancy.
The Content studio wording is from AA-Partner `web/app/(studio)/portal/_components/siteState.messages.ts`. Sign-in
design: root ADR 0006, 0006a, 0006b (CRM staff groups), 0006c (administrator MFA), 0006d (Security page) and 0006e
(Reset sign-in). Keep [cis-admin-runbook.vi.md](cis-admin-runbook.vi.md) in step with this page.
