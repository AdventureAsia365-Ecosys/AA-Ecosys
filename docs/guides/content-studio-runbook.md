---
id: GUIDE-12-content-studio
title: Content studio runbook
description: How a partner brand (tenant) gets into the Content studio, what the owner, editor and viewer roles can do, the daily flows from picking tours to approving tour text and publishing content, the bill at launch, and what to do when something is wrong.
type: how-to
status: draft
owner: nghiep
audience: [owner, staff, engineer]
applies_to: [aa-crm-web, aa-cis-api]
last_reviewed: 2026-12-03
review_every_days: 90
related: [GUIDE-12, GUIDE-12-crm, GUIDE-12-cis-admin, GUIDE-12-ai-reports, GUIDE-04, AA-1020]
---

# Content studio runbook

Part of [app access and operations](app-access-and-operations.md). A Vietnamese version of this page is
[content-studio-runbook.vi.md](content-studio-runbook.vi.md).

## What changed (03/12/2026)

- **You approve AI-written tour text before it goes live.** On your TripPlanner site a tour rewritten by AI now waits
  for you. **My Tours** shows each version as **Live on my site**, **Waiting for my approval** or **Not on my site**;
  open a tour and choose **Show on my site** or **Reject**. Your site shows the change within 30 minutes. Tours you
  rejected, and tours still waiting, are not on your site. See
  [Approve tour text for your TripPlanner site](#approve-tour-text-for-your-tripplanner-site).
- **Only the owner and editors can approve or reject.** A viewer sees the state but no buttons.
- **Every decision is in Activity.** **Account › Activity** lists "Approved a tour for my site" and "Kept a tour off my
  site" rows (type Tours), with who did it and when.
- **The bill shows reference prices, free at launch.** **Billing** and the **Dashboard** show your plan prices as
  reference prices. A **Free at launch** row takes off what is left after any discount (for example
  "− $409.50"), so the **Monthly total** is **$0** while launch pricing lasts. See [Keep an eye on the account](#keep-an-eye-on-the-account).
- **AA prices** (under **Tours**) shows what Adventure Asia charges your agency per tour, for the owner and editors.

This update also brings older parts of the page up to date: Adventure Asia now invites members from the CIS admin,
the studio has no API page any more, and the menu has **AA prices** and **Add-ons**.

## 1. Who uses it

The Content studio (the tenant portal) is where a partner brand that buys content from Adventure Asia picks tours,
rewrites them in its own brand voice, approves the tour text its TripPlanner site shows, writes social posts and
articles, and publishes them to its own website or Facebook Page. Its users are the members of a **tenant**. Adventure
Asia staff set tenants up from the CIS admin; they do not work inside the studio.

The studio shares one host, one account and one sign-out with the [CRM for agencies](crm-runbook.md): an agency
that has both opens the studio from the CRM menu (**Open Content studio**), and the studio sidebar lists the agency's
other apps (**Open CRM** for a person with CRM access).

## 2. Address

| What | Dev address |
|---|---|
| Content studio | `https://portal.lumiguides.it.com/portal/dashboard` |
| Sign-in | Starts from the address above; the partner sign-in page opens by itself |

## 3. Get an account

<!-- learn-tier: staff -->

1. **Adventure Asia creates the tenant.** An admin opens CIS admin › **Tenants**, chooses **New Tenant**, fills the
   form and presses **Create Tenant**.
2. **Adventure Asia invites the first member.** An administrator opens the tenant in CIS admin › **Tenants**, goes to
   the **Members** tab and chooses **Invite member**. They type the e-mail address, pick the role (owner, editor or
   viewer) and the e-mail language, then choose **Send invitation**. CIS keeps the role but not the address; the CRM
   sends the e-mail. If the page says the e-mail was not sent, use **Send invitation again…** from the member's row.
3. **The member opens the invitation e-mail** ("Invitation to the AA Partner Content studio"), follows its link and,
   on the page **Your invitation to AA Partner**, chooses **Open invitation**.
4. The page shows the sign-in address and a **one-time password**, shown only once. Keep the page open, choose
   **Continue to sign in**, sign in with it, then choose your own password.
5. Set up an **authenticator app** on your phone (Google Authenticator, Microsoft Authenticator, 1Password or similar)
   and type its code. Two-step sign-in is always required.
6. Choose **Accept invitation**. The page says **Your Content studio access is ready**; choose **Open the Content
   studio**.

If the address already has an AA Partner account (for example from the CRM), the person signs in with that account and
only accepts. If the one-time password is lost before the first sign-in, a new invitation is needed (**Send invitation
again…**; the old link stops working).

## 4. Sign in and out

1. Open `https://portal.lumiguides.it.com/portal/dashboard`.
2. On the sign-in page type your e-mail address, your password and the code from your authenticator app.
3. If your account belongs to several studios, choose one on **Choose a Content studio**.
4. To sign out, open the account menu (your name, top right) and choose **Sign out**, or use **Account settings**. This
   also signs you out of the CRM on the same host.

The studio opens in English. To switch to Vietnamese, open the account menu and use **Language and dates**.

A page that says **No Content studio access** means the account has no studio membership: sign in with the address
the invitation was sent to, or ask Adventure Asia for an invitation.

## 5. Roles

| Role | What it can do |
|---|---|
| **owner** | Everything in the studio, including **Integrations**, the account pages, add-on requests (**Add-ons**) and the Trip planner settings |
| **editor** | Picks tours and writes, edits and publishes content, approves or rejects tour text for the TripPlanner site, sees **AA prices**; cannot change **Integrations**, the account or the Trip planner settings |
| **viewer** | Reads only: cannot approve or reject tour text, and does not see **AA prices** |

Roles are set by Adventure Asia (CIS admin › **Tenants** › **Members** tab). The studio's **Members** page lists the
tenant's members and their roles; **Request a change** writes an e-mail to Adventure Asia to add, change or remove a
member.

## 6. The menu

- **Overview**: **Dashboard** (usage, your monthly bill and the tours waiting for your approval at a glance).
- **Tours**: **Marketplace** (every tour you can pick, and the tours you picked), **My Tours** (your rewritten
  versions and their state on your site), **AA prices** (what Adventure Asia charges your agency per tour).
- **Brand**: **Brand Identity** (voice, tone, calls to action, rules), **Facts** (prices, seasons, visas, transfers and
  terms your writer may cite).
- **Create**: **Social Posts**, **Articles**.
- **Content**: **My Content** (everything written, ready to review and publish).
- **Account**: **Billing**, **Activity**, **Account settings**, **Members**, **Add-ons**, **Integrations**.

On a phone the bottom bar shows Dashboard, Tours, Create and Content; **More** opens the rest. Press ⌘K (Ctrl+K) to
search for any page. The bell in the top bar lists notifications (for example a rewrite is ready to review, or
the AI writing allowance is used up).

## 7. Day-to-day tasks

### Set up the brand once

1. Open **Brand Identity** and fill in the voice, tone, calls to action and rules.
2. Open **Facts** and add the facts your writing may use (prices, seasons, terms), each with its source.

### Pick and rewrite tours

1. Open **Marketplace**. It lists the tours Adventure Asia offers your agency. Filter by name, country or length; new
   tours carry a "New" mark for 14 days.
2. Open a tour and choose **Rewrite this tour** (or select several). The quota note shows how many rewrites are left
   this period.
3. The rewritten version appears in **My Tours** and under **In my catalog** on Marketplace. You may change the
   wording; the tour facts (days, places, figures, what is included) come from Adventure Asia and cannot be edited.

### Approve tour text for your TripPlanner site

AI-written tour text goes live on your TripPlanner site only after you approve it (Adventure Asia can switch this off
for your agency on your written request). Your own edits and the versions you approved are always shown. A tour that
is waiting for your approval, or that you rejected, is not on your site.

1. In **My Tours** the status column shows where each version stands: **Live on my site**, **Waiting for my approval**
   or **Not on my site** (open the tour for the reason: no TripPlanner site yet, tour paused by Adventure Asia,
   rejected, a newer version is shown, or the version is not ready for your site yet).
2. Open a tour that is **Waiting for my approval** and read the text. Edit and save it if you want to change the
   wording: approving shows the saved text.
3. In the **My TripPlanner site** panel choose **Show on my site** and confirm. The tour appears on your planner and
   its tour page within 30 minutes (your site refreshes its tour list every 30 minutes). **Reject** keeps a version
   off your site (or takes a live one down within 30 minutes); you can show it again later. A version that is not
   ready for your site yet has no **Show on my site** button.
4. The Dashboard's **My Tours** card counts the tours waiting for your approval. Only the owner and editors can approve
   or reject; a viewer sees the note "Only the account owner or an editor can approve text for your site".
5. Every decision is a row in **Account › Activity**: "Approved a tour for my site" or "Kept a tour off my site", with
   who did it and when. Filter by the type **Tours** to see only these.

### Check AA prices

1. Open **Tours › AA prices**. It shows Adventure Asia's prices for your agency per tour, season and number of
   travellers, in USD.
2. Use the search box and the country filter to narrow the list. **Export CSV** saves exactly the rows shown;
   **Print** prints them.
3. The owner and editors see the prices. A viewer is asked to contact the owner; an agency Adventure Asia has not yet
   set up for B2B prices sees a note saying so.

### Write and publish content

1. Open **Create › Social Posts** or **Create › Articles**, pick a tour or an angle and choose **Write**.
2. Review the piece in **My Content**. **Write again** asks for a new version.
3. Connect your channels once in **Integrations** (**Connect WordPress**, **Connect your Facebook Page**) and run
   **Test connection**.
4. Open **Publish** from **My Content** and publish the piece. It shows as **Published**.
5. The **Publish** page also lists **Pages to put back online** (WordPress pages moved to draft while their tour was
   off sale; choose **Put back online** when you are ready) and **Posts about tours no longer offered** (choose
   **Move to draft**, rewrite the post, or keep it). Automatic drafts for discontinued tours are off unless you turn
   them on in **Account settings** (**Discontinued tours**).

### Keep an eye on the account

- **Billing**: your plan, the rewrite meter (used, quota, reset date) and your monthly bill.
  - While launch pricing lasts, the plan price reads "reference price · free at launch" and **Compare plans** says
    "reference prices, free at launch".
  - **Your monthly bill** lists every product at its reference price, then any discount, then a **Free at launch** row
    with the amount waived as a minus (for example "− $409.50"). The **Monthly total** is **$0**.
  - The Dashboard shows the same bill in short form, and its plan fee tile says "reference price, free at launch".
- **Activity**: everything that happened (sign-ins, writing, publishing, tour approvals, account changes), with
  filters by type and date and a CSV export.
- **Add-ons**: whether your agency has the CRM and the Trip planner. The owner can request an add-on; Adventure Asia
  answers on the same page. With the Trip planner on, **Manage the Trip planner** opens its settings (where leads go,
  its look, its leads and this month's use).
- **Integrations**: your WordPress site, your Facebook Page and, for members who also work in the CRM, a one-way
  **Calendar** link to Google or Microsoft 365.

## 8. When something looks wrong

<!-- learn-tier: staff -->

| You see | Then |
|---|---|
| The page reloads or asks you to sign in again | Your session ended; sign in again |
| **Content studio unavailable** | The studio could not check your access; try again in a minute |
| A card says "Could not load …" | That data could not be read just now; choose **Retry**. If it keeps failing, tell Adventure Asia |
| A rewrite or a post fails | Check **Billing** (quota used up?); then tell Adventure Asia with the page, time and a screenshot |
| "Your plan's AI writing allowance for this month is used up" | New rewrites and posts wait until the allowance resets next month, or ask Adventure Asia for a bigger plan from **Billing** (**Change plan**) |
| "This edit changes a tour fact" | Only the wording can change; the tour facts come from Adventure Asia |
| "Read this piece through once more before it goes live" | Read the piece again; if it is right, an owner chooses **Publish anyway** on the **Publish** page |
| Publishing fails | Run **Test connection** in **Integrations**; reconnect the channel if the test fails |
| A rewritten tour is not on your TripPlanner site | Open it in **My Tours**: **Waiting for my approval** means choose **Show on my site**; the panel names any other reason. Right after you approve or reject, allow up to 30 minutes |
| No **Show on my site** button | You are a viewer (ask the owner or an editor), or the version is not ready for your site yet |
| Lost phone or authenticator app | Ask Adventure Asia; the engineer on duty resets the second step |

Partner brands contact their Adventure Asia contact. Inside Adventure Asia, the engineer on duty (during the dev
phase, the tech lead) checks **Tenants** and **Content quality** in the CIS admin and the
[incident response](../ops/incident-response.md) rules.

## 9. Dev-phase caveats

<!-- learn-tier: staff -->

- Only synthetic test tenants exist on Dev.
- AI writing (rewrites, posts, articles) goes through Adventure Asia's AI gateway, which has spending caps on Dev. If
  writing fails or waits, the engineer on duty checks the gateway
  ([AI providers and reports runbook](ai-providers-and-reports-runbook.md)).
- **Billing** has no invoices yet (an empty state). **Terms** and **Privacy** are drafts pending legal review.
- There are no tenant API keys: the studio has no API page, and people sign in only with the partner sign-in.

## Sources (for maintainers)

<!-- learn-tier: staff -->

Read from AA-Partner `main` on 2026-11-01, re-read on 2026-12-03: `web/app/_kit/local/studio/portalNav.tsx` and
`PortalTopbar.tsx` (menu, account menu, language), `web/app/(studio)/portal-access/*`, `web/lib/i18n.ts` (`join.*`
strings), `api/app/members/mail.py` (invitation e-mail), `CONTEXT.md` ("One agency app", "Tenant portal", "Content studio invitations"); AA-CIS-App `CONTEXT.md`
("Tenant membership directory": studio roles), `frontend/app/admin/tenants/messages.ts` and
`frontend/app/admin/tenants/_components/members.messages.ts` (Invite member). Decisions: root ADR 0010, 0010a and
0019 (d6: no tenant API keys). Approving tour text (2026-12-03): AA-Partner `web/lib/studio/siteState.ts`,
`_components/SiteState.tsx`, `siteState.messages.ts`, `web/lib/studio/activityLabels.messages.ts`; AA-CIS-App
`api/services/tenant_account.py` (Activity rows), `docs/implementation-notes/AA-1372.md`; root ADR 0019 d10 (S303
amendment). Launch pricing (2026-12-03): AA-Partner `_components/QuoteCard.tsx`, `account.messages.ts`
(`BILLING_MESSAGES`, `QUOTE_MESSAGES`), `dashboard.messages.ts`; AA-CIS-App `docs/implementation-notes/AA-1370.md`.
AA prices: `web/app/(studio)/portal/aa-prices/page.tsx`. Keep [content-studio-runbook.vi.md](content-studio-runbook.vi.md)
in step with this page.
