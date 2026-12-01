---
id: OPS-08-s300-uiux-full-crm-web-1-entry-home-help
title: "S300 full UI/UX audit: CRM web, batch 1 (entry, home and help)"
description: "Page-by-page audit of the eleven entry, home and help routes of the AA-Partner CRM web (Home, Getting started, Help, terms, 404 and role states, agency chooser, invitation, signed out, plan ended)."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-partner]
last_reviewed: 2026-12-01
review_every_days: 90
related: []
---

# CRM web, batch 1: entry, home and help (S300 full audit)

Agent: Claude Code (read-only advisory lane). Nothing was pushed, merged, deployed or written to Dev.

## How the evidence was taken

- **Live** on `https://portal.lumiguides.it.com`, 01/12/2026 09:25-09:35 (UTC+7). Identities from
  `tools/uat/lib/crm-signin.cjs` (partner pool, password + authenticator read at run time with the MFA admin profile,
  never printed): `RO` = owner and `RA` = agent of the synthetic "E2E Pilot Rehearsal Travel", `B` = assistant of the
  synthetic "Lữ hành Sen Vàng"; public pages with no session. Sessions kept in the scratchpad only.
- **No writes.** Every non-GET request to the portal host was aborted in the browser and logged: the log is empty (no
  form was pressed). Not pressed: "I understand and accept", "Mark done" / "Later" (Getting started), "Open
  invitation" (`POST /join/claim`), "Accept invitation" (`POST /join/confirm`), "Open" (agency chooser, `POST /auth/agency`),
  the language select (it submits on change, see X-2).
- **Captures:** 29 page loads: 1440 light for every route, 390 light for the main ones, Home also 1440 dark and
  `/join/invite` 1440 dark; owner, agent and assistant for Home, Getting started and the role state. One browser at a
  time (`free -h` before each launch: 3.4-5.2 GiB available), closed after each run. axe-core 4.11.3 (`wcag2a`,
  `wcag2aa`, `wcag21a`, `wcag21aa`, `wcag22aa`) on every capture, plus page title, `h1`, `<main>` count, headings,
  text under 12 px, targets under 24 px, the first 8 Tab stops, DOMContentLoaded and network-idle times. Compact
  results (no page text, no e-mail addresses):
  [crm-web--batch-1-entry-home-and-help.axe.json](crm-web--batch-1-entry-home-and-help.axe.json). Key shots:
  `../shots/crm-web/b1-*.webp` (19 files, all under 300 KB).
- **Code:** AA-Partner `origin/main` `21371d1f` (exported with `git archive` to the scratchpad; the local checkout is
  `af2f652c`). Paths below are relative to `apps/AA-Partner/web/`.
- **Builds on** the first pass ([../../audit/crm-portal.md](../../audit/crm-portal.md) F1-F13, shot
  `shots/crm-portal/crm-home-1440-light.png`), the README plan ([../../README.md](../../README.md) §5, Q/M/L items) and
  the system inventory ([../system/inventory.md](../system/inventory.md) rows 191-195, K5). Already filed, tagged and not
  argued again: **[AA-1199]** kit accessibility quick wins (Q3 gold text, Q4 nav group labels, Q5 focus ring, Q6 title /
  `h1` / skip link, Q7, Q8 route loading/error, Q11 uppercase, Q14, Q15 Google Fonts CSP), **[AA-1200]** copy Q9/Q10,
  **[AA-1201]** type/spacing tokens, lint, axe in CI. README items not filed are tagged with their number (M2).

## axe summary (by rule and impact)

| Capture | Violations |
|---|---|
| Every shell page at 1440 light (Home, Getting started, Help, terms, 404, role state; all roles) | `color-contrast` serious 4-5 nodes: the four sidebar group titles CRM / Money / Grow / Apps, 10 px `#6E7681` on `#1F2933` 3.21:1 (3.8:1 dark) **[AA-1199 Q4]**, and the agency card role line "Owner · Test agency", 11 px `#8A929D` on `#2A333E` **4.06:1** (4.49:1 dark) - a node Q4 does not list (new, same fix) |
| Every centred-card page (`/select-agency`, `/join/*`, `/signed-out`, `/plan-ended`, the 404) at 1440 and 390 | `color-contrast` serious 1: the brand mark "Adventure Asia Partner", 20 px gold `#DB9628` on `#F8F6F2` **2.31:1** (`components/CenteredCard.tsx:33-41`). 20 px regular is not large text, so 4.5:1 applies. Same cause as **[AA-1199 Q3]**, new node: the first thing every visitor sees fails |
| `/legal/terms` 1440 and 390 | + 3 nodes: the AI provider policy links in gold `#DB9628` on white 2.49:1 (`app/(crm)/legal/terms/page.tsx:101`, `color: K.accent`) **[AA-1199 Q3]** |
| `/` (owner) | lands on the studio chooser: 2 nodes, "Go to AA Partner" and the support address `#9E6E16` on white **4.47:1** (just under 4.5) - studio page, noted for the studio batch |
| 390 captures | none except the centred-card brand mark and the terms links (the sidebar is off-canvas) |
| `/join/invite` 1440 dark | none |

Not flagged by these axe tags but measured: the in-shell 404 has **two `<main>` landmarks** (X-3); every tab is titled
"Adventure Asia Partner" and the first 7 Tab stops are sidebar items, no skip link **[AA-1199 Q6]**; the Google Fonts
CSP error is logged on every page **[AA-1199 Q15]**. No horizontal overflow on any capture.

## Batch-wide findings (new evidence)

### X-1. Failures on Home read as "all clear" (high, S)
- `AgendaTiles` returns nothing when `GET /reports/agenda` fails (`components/finance/AgendaTiles.tsx:24`), `HomeTiles`
  returns nothing when `GET /reports/tiles` fails (`components/reports/HomeTiles.tsx:28`), and "Needs you" turns a
  missing agenda into an empty list (`components/home/NeedsYou.tsx:11`) and then says **"Nothing needs you right now.
  New inquiries, overdue tasks and late payments show here."** (`lib/i18nAgencyUi.ts:17`). An agency with 32 late
  payments (b1-home-assistant-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b1-home-assistant-1440-light.webp`)) would be told nothing
  needs it whenever the reports API is slow or down. "Home stays usable" was the intent (comment at
  `AgendaTiles.tsx:4-5`); it now hides the failure.
- Do: each panel gets three states, all from the kit: loading (skeleton), data, and an inline `ErrorState` with Retry
  ("Today's numbers could not load. Retry"). "Nothing needs you" only when the read succeeded with zero items. This is
  section-level, not the route `error.tsx` of **[AA-1199 Q8]**. Not filed.

### X-2. Entry pages: language select reloads on change; three names for the product (medium, S)
- The language select submits its form on change (`components/LocaleSwitch.tsx:56`,
  `onChange={(e) => e.currentTarget.form?.requestSubmit()}`), so choosing an option reloads the page. That is a change
  of context on input with no warning ([WCAG 2.2 SC 3.2.2 On Input](https://www.w3.org/WAI/WCAG22/Understanding/on-input.html));
  keyboard users moving through the options with the arrow keys trigger it on the first key press in some browsers.
  It sits on `/signed-out`, `/join/invite` and in the CRM top bar. The kit already has a `LangSwitch` (a button group,
  `app/_kit/core/LangSwitch.tsx:13`) that is used 0 times in the CRM (system inventory row 195).
- Names: the sidebar logo and the invitation say **"AA Partner"** ("Your invitation to AA Partner", "Go to AA
  Partner", `lib/i18n.ts:883,897`), the card above every entry page and the tab title say **"Adventure Asia Partner"**
  (`components/CenteredCard.tsx:17`, `app/layout.tsx:23`), the signed-out text says **"the Adventure Asia Partner CRM"**
  (`lib/i18n.ts:357`), the studio chooser says "Signed in to AA Partner" under the title "Adventure Asia — Partner
  Portal" (b1-root-studio-chooser (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b1-root-studio-chooser-1440-light.webp`)). A new member meets
  four names in the first minute. Extends first pass F4 (chrome) to the entry pages.
- Do: one product name in one kit constant (first pass F4 proposes "Adventure Asia Partner"), used by `CenteredCard`,
  the shell logo, `<title>` and the messages; the CRM switches to the kit `LangSwitch` (or a select with an explicit
  "Apply"), and the locale part (date order) moves to Settings > Profile.

### X-3. The 404 inside the CRM is a page inside a page, English only, and its Home leads to the studio (medium, S)
- `/reportz` while signed in (b1-404-in-shell-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b1-404-in-shell-1440-light.webp`)): the
  shell renders, then the root `not-found.tsx` renders the whole `CenteredCard` frame inside it: a second brand mark,
  a `min-height: 100vh` centred card, and a **second `<main>`** (the card's `PageFrame`; 2 `main` landmarks measured).
  The text is hard-coded English, "This page does not exist. Home" (`app/not-found.tsx:28`), although the CRM is
  bilingual. "Home" goes to `/`, which on Dev answers **307 to `/portal/dashboard`** (`proxy.ts:198`,
  `WEB_CONTENT_HOME` on; checked with `curl`), so a CRM user who mistypes a URL is sent to the Content studio, and an
  owner of two studios to the studio chooser (b1-root-studio-chooser (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b1-root-studio-chooser-1440-light.webp`)).
- The role state is the opposite problem: "Not available for your role" is answered with **HTTP 200** and is copied in
  five files (`app/(crm)/[section]/page.tsx:22`, `aa-bookings/page.tsx:32`, `aa-tariff/page.tsx:74`,
  `commissions/page.tsx:31`, `marketing/page.tsx:48`), with a clipboard icon and no way on
  (b1-forbidden-assistant-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b1-forbidden-assistant-1440-light.webp`)).
- Do: a `(crm)/not-found.tsx` that renders a kit `EmptyState` in the shell's own `<main>` (title, "Go to CRM Home" →
  `/home`, search box), translated; a kit `RoleGate` (`<RoleGate roles={NO_ASSISTANT}>`) that renders the forbidden
  state once, names the roles that can open the page and links to Home and to "Ask your owner" (Settings > Team); the
  five copies go. `/[section]` can then be deleted: every key with an `empty` entry has its own route
  (`lib/nav.ts:48-68`), so today it only ever calls `notFound()`.

### X-4. Home makes its three reads one after another (medium, S)
- `app/(crm)/page.tsx:30` awaits `onboarding`, then `:33` awaits `reports/agenda`, then `:41` renders `HomeTiles`,
  which awaits `reports/tiles`. Measured network idle on the first `/home` load: owner **9.1 s**, agent 5.3 s,
  assistant 5.8 s (DOMContentLoaded 1.2-2.1 s; axe JSON `timing_ms`). With no `loading.tsx` **[AA-1199 Q8]** the user
  sees the previous page for that time.
- Do: `Promise.all` the three reads (they are independent), or stream each panel in its own `Suspense` boundary with a
  kit skeleton so the page header and "Needs you" paint first.

## Page by page

Scores 1-5 (5 best). Columns: H hierarchy, D density/scannability, IA wayfinding, F forms, T tables, S states
(empty/loading/error), A accessibility, R responsiveness, C copy, K kit consistency. "–" = not applicable (no form or
table); the mean is over the applicable columns.

| Page | H | D | IA | F | T | S | A | R | C | K | Mean |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `/` | 3 | 3 | 2 | – | – | 3 | 3 | 4 | 3 | 3 | **3.0** |
| `/home` | 3 | 2 | 3 | – | – | 2 | 3 | 3 | 2 | 3 | **2.6** |
| `/onboarding` | 2 | 2 | 3 | 3 | – | 3 | 3 | 3 | 3 | 3 | **2.8** |
| `/help` | 2 | 2 | 2 | – | – | 3 | 3 | 3 | 3 | 2 | **2.5** |
| `/legal/terms` | 3 | 4 | 3 | – | – | 3 | 2 | 4 | 3 | 3 | **3.1** |
| `/[section]` (404 / role state) | 2 | 3 | 1 | – | – | 2 | 3 | 3 | 2 | 2 | **2.3** |
| `/select-agency` | 3 | 4 | 3 | 4 | – | 3 | 3 | 4 | 3 | 3 | **3.3** |
| `/join/invite` | 3 | 4 | 2 | 3 | – | 2 | 3 | 4 | 3 | 3 | **3.0** |
| `/join/accept` | 3 | 4 | 3 | 3 | – | 3 | 3 | 4 | 3 | 3 | **3.2** |
| `/signed-out` | 3 | 4 | 3 | – | – | 2 | 3 | 4 | 2 | 3 | **3.0** |
| `/plan-ended` | 2 | 2 | 3 | 3 | – | 3 | 2 | 4 | 3 | 3 | **2.8** |

### 1. `/` — bare host (score 3.0)

Shot: b1-root-studio-chooser-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b1-root-studio-chooser-1440-light.webp`). axe: 2 nodes
(studio page, 4.47:1).

What is live: on Dev `WEB_CONTENT_HOME` is on, so `/` never shows the CRM Home: it answers 307 to
`/portal/dashboard` (`proxy.ts:198`, `curl -I`), and the rehearsal owner, who owns two studios, then lands on
"Choose a Content studio". The CRM Home code at `app/(crm)/page.tsx` is reached only through `/home`.

Top issues (new):
1. **Every link to `/` leaves the CRM** (medium, S): the 404's Home (X-3), "Go to AA Partner" on `/join/accept`
   (`app/join/accept/page.tsx:237`) and on the studio chooser all point at `/`, so they open the studio. Point CRM links
   at `CRM_HOME_PATH` (`/home`, already exported from `lib/nav.ts` and used by `plan-ended/page.tsx:174`).
2. **Two choosers with two different lists** (medium, M): `/select-agency` lists CRM memberships (1 agency for this
   owner, b1-select-agency (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b1-select-agency-1440-light.webp`)); the studio chooser lists CIS
   studios (2). Same person, same host, two lists and two wordings ("Choose an agency" / "Choose a Content studio").

Redesign idea: **one door, then one chooser.** `/` decides once: a person with exactly one agency goes to that
agency's last-used area (CRM Home or studio), remembered per person; a person with several goes to one chooser that
lists each agency once with what it holds ("CRM · Content studio") and opens either. The CRM and studio choosers
merge into that page; the CRM Home moves fully to `/home` and `app/(crm)/page.tsx` becomes a redirect.

### 2. `/home` — CRM Home (score 2.6)

Shots: b1-home-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b1-home-1440-light.webp`),
b1-home-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b1-home-390-light.webp`),
b1-home-1440-dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b1-home-1440-dark.webp`),
b1-home-assistant-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b1-home-assistant-1440-light.webp`). axe 1440: sidebar 4 + agency role
line 1 **[AA-1199 Q4]**; 390: none. Already known, not repeated: trends written as text and cents in tiles (first pass
F13), folded nav (F9), README **M2** (`NeedsYouNow` kit band). Failures shown as "nothing needs you" and the
sequential reads: X-1, X-4.

Top issues (new):
1. **"Needs you" is the last thing on the page** (high, S). Order today: Today tiles → Last 12 months → Needs you +
   Getting started (`app/(crm)/page.tsx:39-44`). At 390 "Needs you" starts about 1,250 px down, after 10 tiles
   (b1-home-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b1-home-390-light.webp`)); at 1440 it starts at 595 px. It is the only panel
   that is about the person.
2. **The same counts twice** (medium, S): "Overdue payments 2" (Today) and "2 late payments" (Needs you); for the
   assistant "32" twice (b1-home-assistant (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b1-home-assistant-1440-light.webp`)). Open proposals 3
   in Today and the pipeline link again in the Last 12 months tiles.
3. **The greeting greets the agency** (low, S): "Welcome · E2E Pilot Rehearsal Travel" / "Welcome · Lữ hành Sen
   Vàng": the title uses `ctx.me.display_name` (`app/(crm)/page.tsx:37`), which is the agency's name on `/me`. The
   person's name is not on the page; the agency name is already in the sidebar card.
4. **The setup checklist is shown to people who cannot do it** (medium, S): the assistant's Home lists "Connect your
   mailbox · Required", "Set your deposit rules", "Privacy settings" as links
   (b1-home-assistant (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b1-home-assistant-1440-light.webp`)); `homeSteps(view)` has no role filter
   (`lib/onboarding.ts:69-71`) and only the owner can mark steps (`app/(crm)/onboarding/page.tsx:32`). For an agent
   or assistant it is noise in the most valuable place.
5. **Footnote copy reads as a riddle** (low, S): "Your tasks and trips; late payments are the agency's."
   (`lib/i18nAgencyUi.ts:18`). Say it on the rows: "3 of your tasks are overdue", "2 agency payments are late".
6. **Phone: tile labels cut off** (low, S): "Deposits due this w…", "Passport details mi…" at 390
   (b1-home-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b1-home-390-light.webp`)); kit `KpiTile` `size="sm"` truncates to one line.
   Wrap to two lines in the kit tile.
7. **Tile links carry the tooltip in their name** (low, S): the Last 12 months tiles are links whose accessible name
   is the label + the info text + value + trend ("InquiriesTrips created in the period.7La…", axe JSON `links`), long
   and repeated for screen readers. Give the link `aria-label="Inquiries: 7"` in the kit tile when it has `href`
   (README M2 proposes `href` on the kit `KpiTile`).

Redesign idea: **a personal start page, then the agency's numbers.** Header: "Good morning, <person>" + date, primary
"New trip". First band = kit `NeedsYouNow` (README M2): only non-zero items, oldest first, each with one action
("3 overdue tasks · oldest 6 days · Open"), and a quiet "All clear" only after a successful read. Second: Today as one
compact row of counts that are not already in the band (open proposals, deposits this week, passports, departures
with the next departure inline). Third: the 12-month KPIs as kit tiles with sparkline + delta (F13), folded on phone
behind "Agency numbers". Getting started: owner only, a slim progress bar ("2 of 3 required · Connect your mailbox
→") that disappears when the required steps are done; agents and assistants never see it.

### 3. `/onboarding` — Get started (score 2.8)

Shots: b1-onboarding-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b1-onboarding-1440-light.webp`),
b1-onboarding-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b1-onboarding-390-light.webp`). axe: sidebar only. Owner, agent and
assistant checked (agent / assistant: no buttons, "The agency owner accepts this once.").

Top issues (new):
1. **The page's one primary action is a legal acknowledgement, above the steps** (medium, S). The first panel is
   "Shared responsibility" with a solid gold "I UNDERSTAND AND ACCEPT" (`components/onboarding/OnboardingChecklist.tsx:114-132`),
   while the subtitle promises "Three steps make the CRM work" (`lib/i18nOnboarding.ts:7`) and the progress line
   "2 of 3 required steps done" does not count the acknowledgement (`OnboardingChecklist.tsx:134-135`). Is it
   required or not? The page does not say. (Uppercase button: **[AA-1199 Q11]**.)
2. **Up to four equal actions per row, 22 on the page** (medium, S): "Set up →", "Help", "Mark done", "Later" on every
   optional row (`OnboardingChecklist.tsx:72-99`), all small and the same weight; the two text links measure
   48-56 × 20 px (b1-onboarding-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b1-onboarding-1440-light.webp`); they pass SC 2.5.8 only
   through the spacing exception).
3. **"Set up" where nothing is set up** (low, S): "Open the help centre → Set up →", "Book a kickoff call → Set up →"
   (`onb.go`, `lib/i18nOnboarding.ts:18`); "Mark done" for reading the help centre.
4. **Done rows say nothing about when or who** (low, S): a green check only; a done step loses its "Set up" link, so
   an owner cannot reopen the place it was set up from here.
5. **No progress visual, 1,741 px long** at 1440 and 2,106 px at 390; done steps stay in their original order.

Redesign idea: **a setup guide, not a list of forms.** Top: progress bar "Required 2 / 3" and one primary "Connect
your mailbox" (the next required step). Below: the three required steps as large cards (icon, one line, primary
"Set up", secondary "How it works" opening the kit `GuidePanel` in a drawer instead of leaving for `/help`). Then
"When you are ready" as a compact list with one action each and "Later" in the row menu; done steps collapse into
"Done (4)" with date and who. The shared-responsibility text becomes a required step of its own ("Accept the shared
responsibility terms"), counted in the progress, with the text in a drawer and the accept button inside it.

### 4. `/help` — Help and what's new (score 2.5)

Shots: b1-help-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b1-help-1440-light.webp`),
b1-help-390-light-top (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b1-help-390-light-top.webp`) (first 1,700 px of 5,332). axe: sidebar only.
The Preview panel was not seen (neither agency is on preview).

Top issues (new):
1. **One 3,730 px column with no search and no contents** (high, M): What's new (10 entries) first, then 12
   getting-started cards, 5 "Using the CRM" cards and Your data (`app/(crm)/help/page.tsx:75-144`); 5,332 px at 390.
   The page name says "Help" (`lib/i18nOnboarding.ts:244`) but the sidebar says "Help & what's new"
   (`lib/i18n.ts:139`), and the release feed pushes the help topics below the first screen.
2. **What's new is two weeks stale** (medium, S): the newest entry is 16 Nov 2026 (`lib/whatsNew.ts:31`), while
   agency-visible features shipped since then are absent: calendar push into Google / Microsoft 365 (#395), AA
   prices with twin-share columns (#405), USD-only currencies (#411), the proposal map on the shared engine (#397),
   plan-ended handling (#422) (`git log origin/main --since=2026-11-17`). The feed is a hand-kept array.
3. **Guides name places instead of linking them** (medium, S): "Open Settings > Mailbox", "Settings > Forms",
   "Clients > Duplicates", "Settings > Connections and privacy" are plain text in every card (`onb.h.*.b` in
   `lib/i18nOnboarding.ts`), and the What's new rows end in a bare "Open →" ×10 (`help/page.tsx:99`), which reads as
   ten identical links to a screen reader.
4. **Heading levels are flat** (low, S): the section headings "Getting started" / "Using the CRM" are `h2`
   (`help/page.tsx:39`) and every card title under them is also an `h2` (the CRM `Panel`, `components/PageTitle.tsx:33`),
   11 px uppercase (Panel is system inventory K5; uppercase **[AA-1199 Q11]**).
5. **Developer words in agency help** (low, S): "client_ref, trip_ref", "Account SID and Auth Token", "restricted
   key", "SMTP with an app password", "24-hour WhatsApp window" with no explanation (help shot, Import / SMS cards).
   Some are unavoidable (Twilio's own field names); say what they are ("the two codes on your Twilio console home").

Redesign idea: **a help centre with search, and a changelog that writes itself.** Top: search box over all topics +
4 task tiles (Set up your mailbox, Add your team, Import clients, Get paid). Left rail on desktop: Getting started ·
Using the CRM · Your data · What's new; each topic its own anchor with real links to the setting it names ("Open
Settings › Mailbox"). "What's new" moves to its own tab or the bell, fed from a release note each agency-visible
`feat` PR must add (a CI check like the docs-as-code rule: a `feat:` touching `web/app/(crm)` without a `whatsNew`
entry fails, or the entry is generated from the release-please changelog). Topic bodies use the kit `GuidePanel`
so the same text opens in context from Getting started and each settings page.

### 5. `/legal/terms` — Terms of use (score 3.1)

Shot: b1-terms-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b1-terms-1440-light.webp`). axe: sidebar 5 + 3 gold links 2.49:1
**[AA-1199 Q3]** (new location: `app/(crm)/legal/terms/page.tsx:101`, the only link on the page using `K.accent`
instead of `K.accentDeep`).

Top issues (new):
1. **A numbered list with one item** (low, S): "1. AI-GENERATED CONTENT" (`terms/page.tsx:92`) on a page titled
   "Terms of use" whose subtitle says "Draft, pending legal review. This version covers the use of AI in the CRM."
   Fine as honesty; but the page does not say where the rest of the terms are (the studio terms at `/terms` on the
   same host, `lib/legal.ts`), and the footer link "Terms of use" on every page lands here.
2. **No version or date** (low, S): the shared-responsibility text on Getting started shows "Text version
   2026-10-31.1"; these terms show none, so an agency cannot tell which text it read.
3. **External links open a new tab without saying so** (low, S): `target="_blank"` (`terms/page.tsx:101`) with no
   icon or hidden text ([WCAG technique G201](https://www.w3.org/WAI/WCAG22/Techniques/general/G201)).

Redesign idea: **one legal page with a version header and a contents list**: "Terms of use · version 2026-11 · draft,
pending legal review", contents (1 Service, 2 Your data and shared responsibility, 3 AI-generated content, 4 Payments
you take, …), sections as anchors so Settings > AI keeps linking `#ai`; the shared-responsibility text and its
version move here and Getting started links to it; external links with the kit external-link icon.

### 6. `/[section]` — fallback route: 404 and the role state (score 2.3)

Shots: b1-404-in-shell-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b1-404-in-shell-1440-light.webp`),
b1-404-in-shell-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b1-404-in-shell-390-light.webp`),
b1-forbidden-assistant-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b1-forbidden-assistant-1440-light.webp`) (assistant on
`/commissions`, the same state as this route's forbidden branch). axe 1440: sidebar 5 + brand mark 1.

What is live: the route's empty-state and role branches are unreachable (X-3), so in practice it is the 404.

Top issues (new): X-3 (nested frame, two `<main>`, English only, Home goes to the studio, the role state served as
200 and copied five times). Plus:
1. **"404" is the heading** (low, S): the `h1` is the status code (`app/not-found.tsx:26`), not words.
2. **The forbidden state is a dead end** (medium, S): "Ask an owner of the agency if you need this page." with no
   owner named and no link; the page title still shows "Commissions" with an empty body.

Redesign idea: **one kit `NotFoundState` and one kit `RoleGate`, rendered inside the shell.** 404: title "We could not
find that page", one line with the address that was asked for, primary "Go to CRM Home", the search box, and the
three most used sections. Role state: title "Commissions is for owners and agents", body "You are signed in as an
assistant. <Owner name> can change your role.", actions "Back to Home" and "Ask for access" (opens a prefilled
message to the owner, no role change). Status 404 / 403 in both cases.

### 7. `/select-agency` — agency chooser (score 3.3)

Shot: b1-select-agency-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b1-select-agency-1440-light.webp`) (owner, `?manual=1`); the
assistant was also checked. axe: brand mark 1. Both identities are in one CRM agency, so a real multi-agency list was
not seen.

Top issues (new):
1. **The text says "more than one agency" above a list of one** (low, S): the subtitle "You belong to more than one
   agency. Pick the one to open." (`lib/i18n.ts:348`) is rendered for any list (`app/select-agency/page.tsx:72`),
   including the manual "Switch agency" case with one agency.
2. **The current agency is only a tint** (low, S): the active membership gets `K.accentTint` as background
   (`select-agency/page.tsx:85`), with no "Current" label; the tint is the same colour as the locked banner
   (`:65`), whose title is red on gold tint.
3. **Locked agencies show a red word and nothing to do** (low, S): "Locked" (`:101`); the reason and the support
   contact are only in the banner, which appears only with `?locked=1`.
4. **No search or sort** for people with many agencies (an AA staff member or a consultant); not a problem with
   today's data.

Redesign idea: **an account switcher card**: the person (name, e-mail) at the top with Sign out; agencies as rows
with initials avatar, name, role, what it holds (CRM · Content studio), a "Current" badge, a status badge for locked
or offboarding with its one-line reason and "Contact Adventure Asia"; search when there are more than 8; the same
component used by the shell's agency card menu so switching never needs this page.

### 8. `/join/invite` — invitation landing (score 3.0)

Shots: b1-join-invite-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b1-join-invite-390-light.webp`),
b1-join-invite-1440-dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b1-join-invite-1440-dark.webp`) (dark capture of the batch). axe: brand
mark 1 (light), none (dark). Captured states: no invitation cookie and `?error=invitation_expired`. The claimed state
(address + one-time password) needs `POST /join/claim`, a write: code read only (`app/join/invite/page.tsx:154-177`).

Top issues (new):
1. **Every error is a dead end** (medium, S): "No invitation found. Open the link in your invitation e-mail again." or
   "This invitation has expired. Ask the agency owner for a new one." in red, then only the language select
   (b1-join-invite-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b1-join-invite-390-light.webp`); `invite/page.tsx:150-153`). No "I
   already have an account → Sign in", no support contact, no hint which agency invited them.
2. **The language select is the only control on the page and reloads it on change** (X-2), and it defaults to
   "English (Australia)" for a browser that asked for en-US (`locale: 'en-US'` context), which tells an invitee
   nothing about why Australia.
3. **The one-time password is shown in a selectable box with no copy button** (low, S, code read):
   `userSelect: "all"` (`invite/page.tsx:134`) but no kit copy button and no "copied" feedback; the person must keep
   this tab open ("Keep this page open until you have signed in", `lib/i18n.ts:888`) while a new tab opens the login.
4. Heading is the generic product line "Your invitation to AA Partner" (X-2 naming) instead of the agency's name.

Redesign idea: **an invitation card that names the inviter and always offers a way on.** Title "Join <Agency> on
Adventure Asia Partner", one line "Invited by <owner name> as an agent", primary "Open invitation"; after the claim:
the address and the one-time password each with a kit copy button, a numbered 3-step strip (Sign in → Choose your
password → Set up the authenticator app), primary "Continue to sign in" opening in the same tab. Errors keep the card
and add "Sign in instead" + "Contact Adventure Asia" (support address from a setting). Language as the kit switch in
the card footer.

### 9. `/join/accept` — accept the invitation (score 3.2)

Shot: b1-join-accept-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b1-join-accept-1440-light.webp`) (signed in, no invitation cookie).
`?studio=activated` was also captured. axe: brand mark 1. "Accept invitation" is a write (`POST /join/confirm`): not
pressed; the form state was read in code (`app/join/accept/page.tsx:242-247`).

Top issues (new):
1. **Accept without saying what is accepted** (medium, S, code read): "You are signed in. Accept the invitation to
   join the agency's team." (`lib/i18n.ts:895`): no agency name, no role, no "signed in as". The invitee is asked to
   bind a membership blind; the identity-mismatch case is handled only after the POST (`join.error.invitation_identity_mismatch`).
2. **"Go to AA Partner" goes to `/`**, i.e. the studio on Dev (`accept/page.tsx:237`; issue 1 of page 1).
3. **The studio branch keeps the CRM title** "Join the agency" above "Your Content studio access is ready"
   (`accept/page.tsx:214-216`).

Redesign idea: **a confirmation card with the facts**: "Join <Agency> as <role>?", "Signed in as <e-mail> · Not you?
Sign out", primary "Join <Agency>", secondary "Decline"; after success, the same card says what comes next (Home,
or the studio) instead of a separate page.

### 10. `/signed-out` — signed out or sign-in failed (score 3.0)

Shot: b1-signed-out-failed-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b1-signed-out-failed-1440-light.webp`); plain `/signed-out`
at 1440 and 390 also captured. axe: brand mark 1.

Top issues (new):
1. **A failed sign-in is titled "You are signed out"** (medium, S): the `h1` is always `auth.signedOut`
   (`app/signed-out/page.tsx:275`) and only the line under it changes ("Sign-in did not complete. Please try
   again."). The person was never signed in; no reason, no support reference, no time.
2. **"Sign-in is not configured on this server yet."** (`lib/i18n.ts:359`) is operator language shown to agencies.
3. Thanks line "Thanks for using the Adventure Asia Partner CRM." with the product's third name (X-2).

Redesign idea: **three explicit outcomes on one card**: Signed out ("You signed out. Sign in again" + "Open Content
studio"), Sign-in failed ("We could not sign you in" + the likely causes as a short list: wrong authenticator code,
expired link, another account; primary "Try again", secondary "Contact Adventure Asia" with a support reference id),
Unavailable ("Sign-in is down for maintenance, try again in a few minutes" + status link). Language switch in the
footer.

### 11. `/plan-ended` — your CRM plan has ended (score 2.8)

Shot: b1-plan-ended-open-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b1-plan-ended-open-1440-light.webp`) (deployed: the page
answers on Dev). No agency in the checked identities has an ended plan, so the ended state (renewal, export,
offboarding, calendar) was read in code only (`app/plan-ended/page.tsx:54-213`). axe: brand mark 1. Already known: no
`h1` in the open state (first pass F5, **[AA-1199 Q6]**), "open again" wording (S299 O7, fixed #427).

Top issues (new):
1. **The ended state is styled as an error** (medium, S, code read): the title "Your CRM plan has ended" is red
   (`K.danger`, `plan-ended/page.tsx:151`) inside `role="alert"` (`:150`), while the next line says "Closing the CRM
   deletes nothing: the agency's data stays as it was." (`lib/i18n.ts:1153`). Red + alert tells the owner something
   broke; it is a billing state with a clear way back.
2. **The owner gets three heavy panels stacked in a 640 px card** (medium, M, code read): add-ons list with request
   buttons, data export + request log, and the offboarding panel with its own erase flow (`plan-ended/page.tsx:73-85`),
   in that order, then calendar, then links. "Leave Adventure Asia Partner" (erase) sits in the same column as "Renew"
   with no separation of risk.
3. **Open state is one sentence and a small link** (low, S): "The CRM is open for this agency." + "Open the CRM",
   93 × 19 px (b1-plan-ended-open (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b1-plan-ended-open-1440-light.webp`)); fine as a fallback, but
   it should simply redirect to `/home` (`CrmOpen`, `:168-179`).

Redesign idea: **a calm "plan ended" page with one primary path.** Neutral heading "The CRM for <Agency> is paused",
one line on what still works (Content studio, your data is kept) and the date. Primary card "Renew the CRM" (the
add-on request, one button). Secondary row of two cards: "Export your data" and "Disconnect calendars". The
offboarding/erase flow moves behind a separate "Leave Adventure Asia Partner…" link that opens its own page with the
existing confirm steps. Non-owners see only the explanation, "Ask <owner name> to renew" and their calendar card.
The active state redirects to `/home`.

## Not checked

- The ended state of `/plan-ended` (no ended agency among the E2E identities; code read only).
- The claimed `/join/invite` state, "Accept invitation", the agency chooser "Open", Getting started marks and the
  acknowledgement (all writes).
- A real multi-agency `/select-agency` list (both CRM identities are single-agency in the CRM).
- The Help Preview panel (no agency on preview), Vietnamese UI, keyboard beyond the first 8 Tab stops, the staff
  console (other batch).

## Proposed follow-ups (not filed; for the tech lead)

| # | What | Where | Size |
|---|---|---|---|
| B1-1 | Home panels: loading / data / error states, "nothing needs you" only on success; parallel reads (X-1, X-4) | CRM page + kit `KpiTile` | S |
| B1-2 | Kit `NotFoundState` + `RoleGate` in the shell, `(crm)/not-found.tsx`, delete `/[section]`, CRM links to `/home` (X-3, page 1) | Kit + CRM | S |
| B1-3 | Kit `LangSwitch` instead of the auto-submitting select; one product name constant; brand mark in a passing tone (X-2) | Kit + CRM | S |
| B1-4 | Home re-order (Needs you first, owner-only setup bar) - folds into README M2 | CRM | M |
| B1-5 | Help centre: search, contents, linked settings paths, What's new fed per `feat` PR | CRM + CI check | M |
| B1-6 | Entry cards: invitation and accept name the agency and role; error states with a way on; sign-in failure page | CRM | S |
| B1-7 | Plan ended: neutral tone, renew as the one primary, offboarding on its own page; open state redirects | CRM | S |
