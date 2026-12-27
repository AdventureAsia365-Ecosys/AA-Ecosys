---
id: GUIDE-12-tripplanner
title: TripPlanner runbook
description: How TripPlanner works on Adventure Asia's own pages and on each partner agency's site, which tours and prices an agency site shows, where a traveller's trip request goes, what agency and Adventure Asia staff check, and what to do when something looks wrong.
type: how-to
status: draft
owner: nghiep
audience: [owner, staff, engineer]
applies_to: [tripplanner-web, tripplanner-lambda]
last_reviewed: 2026-12-03
review_every_days: 90
related: [GUIDE-12, GUIDE-12-content-studio, GUIDE-12-crm, GUIDE-12-cis-admin, GUIDE-04, OPS-04, AA-1020]
---

# TripPlanner runbook

Part of [app access and operations](app-access-and-operations.md). A Vietnamese version of this page is
[tripplanner-runbook.vi.md](tripplanner-runbook.vi.md).

## What changed (2026-12-03)

- **An agency site shows only tour text the agency approved or edited.** AI-written tour text goes live on an agency's
  site only after the agency approves it in the Content studio. Its own edits are always shown. A tour with no
  approved or edited version is not on the agency's planner, and its tour page says "We couldn't find that tour".
  An approval or a rejection reaches the site within 30 minutes. See [Tours on an agency site](#5-tours-on-an-agency-site).
- **Adventure Asia's own pages are unchanged.** They keep Adventure Asia's own tour text from CIS Master Content.
- **Prices are for reference only.** An agency's tour page and day cards show the agency's own "From … per person"
  price with the note "Indicative price; your final price is in <agency>'s quote." The final price is always in the
  agency's quote. The TripPlanner plan price list that agencies see is a reference price: agencies use the planner
  free at launch.
- **Agency pages carry only the agency's brand.** No Adventure Asia logo, gold colour or mountain mark: the agency's
  colour (a neutral grey-blue when it set none) and a browser-tab icon with its initial.
- **Hand-made tour preview.** A content writer can open a hand-made tour on TripPlanner before it is published, from
  a preview link made in CIS.
- **Planner fixes.** A search with no good match says so and offers activity chips. The days field keeps what you
  type and, when the number is outside the allowed range (2 to 30 days by default, a CIS setting), says the range. "Getting there" names an airport in the country of the trip's first stop. Test
  add-ons are never listed on a day card. A quick touch drag of a stop lands where the finger lets go. A "Skip to the
  planner" link helps keyboard users.
- **The planning chat can be on or off for each agency.** An administrator sets it in the CIS admin, Platform ›
  Settings › TripPlanner › "Planning chat on the trip planner", for one agency or for all. An agency in its pilot has no
  chat until it is turned on for that agency. With the chat off, the planner shows no chat tab; everything else works
  as before.
- **Privacy in the planning chat.** Phone numbers, e-mail addresses and ID, passport, card or bank numbers are
  removed from a message before the AI sees it. When personal details cannot be removed cleanly (for example a social
  media handle or a home address), the chat does not answer the message and asks the traveller to send the question
  again without them.
- **Report AI content.** Adventure Asia's own pages have a **Report AI content** link under the AI label. Agency pages
  show no such link.

## 1. Who uses it

TripPlanner is a map-based trip planner. Adventure Asia sells it to partner agencies, and each agency offers it to its
own travellers under its own brand.

| Who | What they do |
|---|---|
| Traveller on an agency site | Explores the agency's tours, builds a trip on the map and sends it to the agency |
| Traveller on Adventure Asia's own pages | Explores the full Adventure Asia catalogue and plans a trip. **Send to an advisor** is a demo here: nothing is sent and no contact details are collected |
| Agency owner and editors | Approve tour text in the Content studio, choose where trip requests go, follow requests and this month's use |
| Adventure Asia staff | Set up an agency's planner, watch AI spend and the planner settings in the CIS admin |

Travellers never sign in. Sign-in and **My trips** were retired: `/sign-in` and `/trips` show the "not found" page.

## 2. Address

| What | Dev address |
|---|---|
| Adventure Asia home page | `https://tripplanner.lumiguides.it.com` |
| Adventure Asia map planner | `https://tripplanner.lumiguides.it.com/plan` |
| Destinations | `https://tripplanner.lumiguides.it.com/destinations` |
| An agency's planner | `https://tripplanner.lumiguides.it.com/<agency>/plan`, or the agency's own domain once it is live |
| An agency's tour page | `https://tripplanner.lumiguides.it.com/<agency>/tours/<tour>` |
| A hand-made tour preview | The link a content writer makes in CIS (`/preview/tours/...`); it expires |

The agency finds its exact address under **Planner address** on its Trip planner page (section 7).

## 3. Get access

- **Travellers** need no account.
- **An agency** gets its planner when Adventure Asia adds the TripPlanner add-on to its account and publishes the site.
  Until then its Trip planner page says "The planner is not published yet. Adventure Asia sets it up with you."
- **Agency staff** use their Content studio or CRM sign-in ([Content studio runbook](content-studio-runbook.md),
  [CRM runbook](crm-runbook.md)).

## 4. Adventure Asia pages and agency pages

| | Adventure Asia's own pages | An agency's pages |
|---|---|---|
| Brand | Adventure Asia | The agency's name, colour and icon only |
| Tours | The full Adventure Asia catalogue | Only the agency's tours with an approved or agency-edited version |
| Tour text | Adventure Asia's own text (CIS Master Content) | The version the agency approved or edited |
| Price | "From … per person" when Adventure Asia has one | The agency's own "From … per person", marked indicative |
| Send the trip | Demo notice "This planner is a demo"; nothing is sent | Sent to the agency (section 6) |
| Language | English | The planner opens in the agency's planner language (English or Vietnamese) |
| Privacy and Terms | Adventure Asia's draft pages | The agency's own draft pages |

## 5. Tours on an agency site

1. By default an agency's site shows AI-written tour text only after the agency approves it. In the Content studio,
   **My Tours**, the agency opens a tour that is **Waiting for my approval** and chooses **Show on my site**
   ([Content studio runbook](content-studio-runbook.md#approve-tour-text-for-your-tripplanner-site)).
2. The agency's own edits and the versions it approved are always shown.
3. The site refreshes its tour list every 30 minutes. After an approval or a rejection, allow up to 30 minutes.
4. A tour with no approved or edited version is not on the agency's planner. Its tour page says "We couldn't find
   that tour".
5. Text that Adventure Asia's quality check holds never goes live, approved or not.
6. A tour Adventure Asia pauses or stops selling leaves the agency's site too.
7. On the agency's written request, an administrator can switch approval off for that agency in the CIS admin
   ([CIS admin runbook](cis-admin-runbook.md)). The agency's site then also shows AI text that passed the quality check.

## 6. Day-to-day use (traveller)

### Plan a trip

1. On the home page, fill **Where to**, **How long** and **Travellers**, then **Plan my trip**. Or open a tour page and
   choose **Customise this trip**, **Ask an advisor** or **Make it yours**.
2. On the map planner, click a marker and **+ Add to trip**. Switch between **Map** and **List of tours**. A search
   with no good match shows "No experiences match" with activity chips to try.
3. Use **Reorder & send** to put days and stops in order: drag a handle, or use the arrow keys on it. Extra days and
   free days can be added.
4. Each day card lists Adventure Asia add-ons for the day's places. A ticked add-on travels with the trip request.
5. The share view prints the trip (**Print or save as PDF**) and makes a calendar file (**Add to calendar (.ics)**).

### Send it to the agency (agency site only)

1. Open the trip panel and choose **Send to <agency>**.
2. Fill **Full name**, **Email**, the party, and optionally phone (with `+` and the country code), start date, budget
   and a message.
3. Tick "<agency> may contact me about this trip." (required) and choose **Send my request**.
4. The page says "Sent to <agency>. They will contact you about this trip."

On Adventure Asia's own pages the same button shows the demo notice instead.

## 7. What staff do

### Agency owner and editors

- **Approve tour text**: section 5.
- **Trip planner page**: in the CRM, **Settings › Add-ons › Trip planner**; for an agency without the CRM, the Content
  studio's **Account › Trip planner**. Only the owner changes the settings; CRM agents and Content studio editors can read them.
  - **Planner address**: the address to share, and the agency's own domains with their state.
  - **Where leads go**: with the CRM, requests arrive in the CRM as new inquiries (form "Trip planner") on
    **Pipeline**, column **Inquiry**. When the CRM is not taking planner requests, they go to the agency's e-mail or
    webhook instead. An e-mailed request shows the agency's name as the sender; replying goes to the traveller.
  - **Look and language**: brand colour and planner language.
  - **This month**: AI sessions used against the plan's allowance, and requests in the last 24 hours and this month.
    When the AI sessions are used up, new travellers plan without AI until next month, and the agency's Content
    studio bell shows a notice.
  - **Leads**: the newest requests and their delivery: **Waiting**, **Retrying**, **Delivered**, **Refused** or
    **Expired**. Open a delivered request where it was delivered.
- The agency's "From" prices on the planner come from its CRM. When the agency has switched prices off, or its CRM
  has not published prices for 6 hours (a CIS setting), no price is shown.

### Adventure Asia staff

- **CIS admin › Platform › Apps** has a TripPlanner card with today's AI spend against the daily cap and the caps per
  stage. When the spend cannot be read, TripPlanner pauses AI and serves the planner without AI text.
- **CIS admin › Platform › Settings**, tab **TripPlanner**, holds the planner's settings (for example the search
  match floor, the day range and how old an agency price list may be). Agency approval is a CIS content setting
  (section 5).
- **Hand-made tour preview**: in the CIS content workspace of a hand-made tour, panel **Preview on TripPlanner**,
  choose **Make a preview link**. The page shows "Preview — not published", is not indexed and the link expires.
- Tour pages on Adventure Asia's site are built from CIS Master Content. A tour that Adventure Asia stops selling
  disappears from lists within minutes and its page answers "gone".

## 8. When something looks wrong

| The traveller or staff see | Then |
|---|---|
| A tour is missing from an agency site, or its tour page says "We couldn't find that tour" | In the Content studio, **My Tours**: **Waiting for my approval** means choose **Show on my site**; the panel names any other reason. After a decision, allow up to 30 minutes |
| An agency site shows text the agency did not approve | Check whether approval is switched off for that agency (CIS admin › Platform › Settings); if not, tell the engineer on duty |
| "<agency> cannot take requests from the planner right now" | The agency has no working lead route: the owner checks **Where leads go** on the Trip planner page |
| "<agency> has received many requests from the planner today" | The agency's daily request cap is reached; it resets over 24 hours. An administrator can change the cap in Platform › Settings |
| "You have sent several requests already" | The traveller waits a little before sending again |
| "We could not confirm this request came from a browser" | The traveller reloads the page and tries again |
| A request shows **Refused** or **Expired** under **Leads** | Fix the CRM, e-mail or webhook route; an expired request is no longer held, so ask the traveller to send again if needed |
| No "From" price on an agency page | The agency switched prices off, or its CRM has not published a price list in the last 6 hours |
| "We could not open this trip planner" | Choose **Try again**; if it stays, tell the engineer on duty |
| The AI text or chat is paused | A spend cap or the agency's AI allowance is reached, or the spend cannot be read; planning, maps and sending still work |
| A notice says the browser is not keeping the planner's cookie | Allow cookies for the site; without them changes to the trip cannot be saved |
| An Adventure Asia tour page shows "not found" | The tour may be paused or no longer sold; check it in CIS admin › **Master Content** |

When you report a problem, note the time and the page address. During the dev phase the tech lead is the engineer on
duty. Rollback for engineers: [TripPlanner Lambda rollback](../ops/runbooks/rollback-tp-lambda.md) and, for the web
app on ECS, [ECS rollback](../ops/runbooks/rollback-ecs.md) (service `aa-tripplanner-dev-web`).

## 9. Dev-phase caveats

- The site is a **preview**: search engines are told not to index it, and the footer says "Preview site".
- **Terms** and **Privacy**, Adventure Asia's and each agency's, are drafts pending legal review.
- Data on Dev is test data; real travellers are not invited yet.

## Sources (for maintainers)

Read from AA-TripPlanner-Web `main` on 2026-12-03 (release 0.21.0): `CONTEXT.md` (sections "Pages", "An agency's own
domain", "The /{slug} path", "Leads, brand and the per-tenant AI cap", "Contracts with other apps"), the git log since
2026-11-18, `frontend/lib/planner.messages.ts`, `lib/advisorDemo.ts`, `components/site/AgencyFromPrice.tsx`,
`components/TenantNotFound.tsx` and the `app/[tenant]` not-found files, `backend/assembly/chat_pii.py`. AA-Partner
`main`: `web/lib/i18nTripPlanner.ts` (Trip planner page) and `CONTEXT.md` (job `crm_tp_lead_pull`). AA-CIS-App `main`:
`frontend/app/admin/content-workspace/messages.ts` (preview link) and `frontend/app/admin/platform/apps/`. Decisions:
root ADR 0019 (d10 amendment S303, agency approval; note S303, plan fees at zero), contract
`catalog.tenant_tour.v1.1`, root `docs/implementation-notes/AA-1372.md`. Keep
[tripplanner-runbook.vi.md](tripplanner-runbook.vi.md) in step with this page.
