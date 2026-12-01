---
id: OPS-08-s300-uiux-full-content-studio-4-access-legal
title: "S300 full UI/UX audit: Content studio, batch 4 (access and legal)"
description: "Page-by-page audit of the six access and legal routes of the Content studio inside the AA-Partner web (agency chooser, no access and unavailable, partner terms, privacy notice, how we handle your data, sub-processors)."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-partner]
last_reviewed: 2026-12-01
review_every_days: 90
related: []
---

# Content studio, batch 4: access and legal (S300 full audit)

Agent: Claude Code (read-only advisory lane). Nothing was pushed, merged, deployed or written to Dev.

## How the evidence was taken

- **Live** on `https://portal.lumiguides.it.com`, 01/12/2026 12:52-12:55 (UTC+7), plus GET-only probes at about 13:05.
  Identities from `tools/uat/lib/signin.cjs` (saved sessions reused, `ensureState` answered `reused=true` for
  `studio-audit`, `studio` and `studio-rehearsal`, so no sign-in code was read); public pages with no session.
- **No writes.** Every non-GET request was aborted in the browser and logged. The only one was the Sentry error
  envelope the page posts on load (`POST /api/<id>/envelope/`); no form was pressed. Not pressed: "Open" on the chooser
  (`POST /api/auth/tenant-select`, `select/page.tsx:60-66`) and "Sign out" (`signOutEverywhere`).
- **Captures:** 24 page loads. 1440 light for every route, 390 light for all six, 1440 dark for the chooser (the
  access-card frame) and `/legal/data` (the legal frame); three identities on `/portal-access/none`; the chooser's
  `?error=` state; the two old paths `/terms` and `/privacy` (both 308 to the new ones, confirmed). axe-core 4.11.3
  (`wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`, `wcag22aa`, `best-practice`) on every capture, plus title, `h1`,
  `<main>` count, headings, rendered text sizes, targets under 24 px, the first 10 Tab stops, load times. Compact
  results (no page text, e-mail addresses masked):
  [content-studio--batch-4-access-and-legal.axe.json](content-studio--batch-4-access-and-legal.axe.json). Key shots:
  `../shots/content-studio/b4-*.webp` (15 files, 10-262 KB, e-mail addresses masked in the page before capture).
- **Code:** AA-Partner `origin/main` `a42e67ce` (exported with `git archive` to the scratchpad). Paths below are
  relative to `apps/AA-Partner/web/` unless they name another repo.
- **Builds on** the first pass ([../../audit/crm-portal.md](../../audit/crm-portal.md)), the README plan
  ([../../README.md](../../README.md) §5) and the CRM batch 1 report
  ([crm-web--batch-1-entry-home-and-help.md](crm-web--batch-1-entry-home-and-help.md): X-2 product names, page 1 and
  page 7 chooser ideas). Already filed and not argued again: **[AA-1199]** kit accessibility quick wins (Q3 gold text,
  Q5 focus, Q6 title / `h1` / skip link, Q8 route states, Q11 uppercase, Q14, Q15 Google Fonts CSP), **[AA-1200]**
  copy Q9/Q10, **[AA-1201]** type/spacing tokens, lint, axe in CI.
- **Interruption:** at about 13:00 the host answered **429 to every request from this machine**, public legal pages
  included (`server: awselb/2.0`, CloudFront POP SGN50), for a few minutes; it cleared without action. Likely other
  lanes' load on the same address; noted under "Not checked".

## Role re-check (drift S299 O2)

`GET /api/tenant/me` with each saved session (live, 13:05):

| Identity | `signin.cjs` says | Live `content_studio_role` | Active tenant | Studio memberships on the chooser |
|---|---|---|---|---|
| `studio` | viewer | **owner** | Atlas & Hearth | 1 (Atlas & Hearth · Owner), b4-select-studio (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b4-select-studio-1440-light.webp`) |
| `studio-audit` | editor in 4 audit tenants | editor | Atlas & Hearth (Audit) | **5**: Atlas & Hearth · **Owner** + the 4 "(Audit)" tenants · Editor, b4-select-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b4-select-1440-light.webp`) |
| `studio-rehearsal` | owner | owner | E2E Pilot Rehearsal Travel | (not opened on the chooser) |

The drift is still there and wider than S299 O2 says: the `studio` identity is an **owner**, and the `studio-audit`
person also holds an owner membership of the same tenant. **Dev has no E2E viewer identity today**, so no lane of this
audit can fill the viewer column live; the inventory's viewer column (`full/inventory/content-studio.md`, E2E
identities table) should be read as code-only until one exists. For this batch roles only change the chooser's labels.

## axe summary (by rule and impact)

| Capture | Violations |
|---|---|
| `/portal-access/select` 1440 / 390 light, `?error=` | `color-contrast` serious 2: "Go to AA Partner" and the support address, 13.5 px `#9E6E16` on white **4.47:1** (`portal-access/AccessCard.tsx:38` `linkStyle`). See X-1: the kit token fixed this colour, these pages bypass the token |
| `/portal-access/select` **1440 dark** | `color-contrast` serious **8**: the five "Open" buttons and "Sign out", 11 px `#F0C070` on white **1.68:1**, plus the two links. The card stays light, the kit Button turns dark (b4-select-1440-dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b4-select-1440-dark.webp`)); X-1 |
| `/portal-access/none` (three identities, 1440 / 390) and `?reason=unavailable` | `color-contrast` serious 1-2: "Open the CRM" / "Try again" and the support address, 4.47:1 (same cause) |
| `/legal/partner-terms`, `/legal/privacy`, `/legal/data` (1440, 390, dark), `/terms`, `/privacy` | **none** (body links are ink + underline, `_legal/LegalPage.tsx:20`, chosen because `accentDeep` fails; comment at `:5`) |
| `/legal/subprocessors` 1440 / 390 | `heading-order` moderate 1: the vendor cards are `h3` right under the `h1` (`_legal/LegalPage.tsx:56`); new |

Not flagged by axe but measured: the tab title of both access pages is the generic "Adventure Asia — Partner Portal"
(`app/_kit/local/studio/studio.messages.ts:10`) **[AA-1199 Q6]**; the Google Fonts CSP error on every page
**[AA-1199 Q15]**; the draft banner's uppercase label (`_legal/LegalPage.tsx:91`) **[AA-1199 Q11]**. No horizontal
overflow on any capture; one `<main>` and one `h1` on every page.

## Batch-wide findings (new evidence)

### X-1. The two frames of this batch are the only code that bypasses the kit tokens (high, S)

- `grep -rl "BRAND\."` over the whole AA-Partner web finds **exactly five files**, all in this batch:
  `portal-access/AccessCard.tsx`, `SignedInAs.tsx`, `none/page.tsx`, `select/page.tsx` and `_legal/LegalPage.tsx`.
  `BRAND` (`app/_kit/core/brand.ts:11-37`) is a table of fixed hex values; every other page uses `K` / CSS variables.
- Two visible results:
  1. **The contrast fix already made does not reach them.** The kit token was darkened to `--aa-accent-deep: #875D12`
     (5.83:1 on card, `app/_kit/core/tokens.css:32`, AA-994), but `BRAND.accentDeep` is still the old `#9E6E16`
     (`brand.ts:14`), **4.47:1 on white and 4.14:1 on the cream ground**. Every action link on the access pages
     (`AccessCard.tsx:38`) fails by that margin. Note for **[AA-1199 Q3]**: "use accentDeep" passes only if it means the
     token; the `BRAND` constant of the same name fails, and the lint planned in Q3 should flag `BRAND.accentDeep` too.
  2. **Dark mode breaks the chooser.** The card and text are fixed light (`AccessCard.tsx:15`, `:20`, `BRAND.bg` /
     `BRAND.card`), but the kit `Button` follows the theme, so on a dark system the "Open" buttons and "Sign out"
     render `#F0C070` on white, 1.68:1 (`tokens.css:162`: "on dark it must be light"),
     b4-select-1440-dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b4-select-1440-dark.webp`). The legal frame avoids this by pinning
     its article light (`LegalPage.tsx:132`, `data-theme="light"`) while its ground follows the theme
     (`:131`, `var(--bg-primary)`): a white sheet on near-black, b4-data-1440-dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b4-data-1440-dark.webp`).
- And a duplicate frame: the CRM already has the same "one card centred on the cream ground" as
  `components/CenteredCard.tsx` (tokens, used by 10 CRM pages incl. `/select-agency`, `/signed-out`); the studio has
  its own `AccessCard` (`portal-access/AccessCard.tsx:10-35`). Two frames in one app for the same job is a per-page
  variant of a cross-cutting piece (ADR 0016 rule).
- Do: move `CenteredCard` into the kit (CIS canonical `frontend/app/_kit/core`, then `kit-sync`) with a `logo` slot,
  render the two access pages with it, and switch `LegalPage` to `K` tokens; then mark `BRAND` as source data for
  `tokens.css` only (lint: no `BRAND.` import outside `_kit/core`). Not filed.

### X-2. Four product names on six pages, sometimes two on one page (medium, S)

Extends CRM batch 1 X-2 with new evidence from this batch:

| Where | Name used |
|---|---|
| Tab title of `/portal-access/*` (`studio.messages.ts:10`) | "Adventure Asia — Partner Portal" |
| Access page copy (`portal-access/access.messages.ts:14`, `:23`; `lib/studio/crmIdentity.ts:59`) | "AA Partner" ("Signed in to AA Partner as …", "Go to AA Partner") |
| Terms and privacy titles and version line (`legal/partner-terms/terms.messages.ts:36`, `legal/privacy/privacy.messages.ts:25`, `_legal/legal.messages.ts:13`) | "Adventure Asia Partner Portal" |
| Data and sub-processor titles and intro (`_legal/annex.messages.ts:21`, `:25`, `:27`) | "Adventure Asia agency app" |
| CRM centred cards (`components/CenteredCard.tsx:18`) | "Adventure Asia Partner" |

On `/legal/data` the intro says "the Adventure Asia agency app" and the draft banner right above it says "before the
Partner Portal leaves its development phase" (`legal.messages.ts:10`),
b4-data-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b4-data-1440-light.webp`). The legal documents name the service a
contract applies to, so the name matters more here than in the UI. Do: one product-name constant in the kit (the
same fix CRM X-2 proposes), used by the tab titles, the frames and the legal documents' generated parts; the legal
text itself changes through the counsel review.

### X-3. The legal set is split across two route groups and three partial link lists (medium, M)

- Since the merge into one agency app (ADR 0019 d6) there are **two terms documents**: the public studio
  `/legal/partner-terms` (this batch) and the signed-in CRM `/legal/terms` (`app/(crm)/legal/terms/page.tsx`, AI
  section only, inside the CRM shell with `Panel`s). Nobody sees both from one place:
  - the legal frame's footer lists privacy, partner terms, data, sub-processors and "Partner login"
    (`_legal/LegalPage.tsx:160-168`), not the CRM terms;
  - the CRM footer lists only the CRM terms (`app/_kit/local/CrmShell.tsx:345-347`);
  - the studio top bar lists privacy and partner terms only (`app/_kit/local/studio/PortalTopbar.tsx:209-210`);
  - the data and sub-processor pages are linked from CRM Help and CRM Settings › Data (`app/(crm)/help/page.tsx:133-136`,
    `app/(crm)/settings/data/page.tsx:53-54`) but not from the studio.
- "Partner login" in the legal footer goes to `/portal/dashboard` (the studio), so a CRM-only agency lands on "No
  Content studio access" (page 2) on its way in.
- Do: one legal index (`/legal`) listing every document with its own version and status, the same footer list
  everywhere (kit footer component), and the CRM terms moved into the same frame. Not filed.

### X-4. Version and date are per frame, not per document (low, S)

Terms and privacy both print "Draft v0.7 · last updated 12 November 2026" from the frame's messages
(`_legal/legal.messages.ts:14-15`, rendered at `LegalPage.tsx:140`); the documents carry no version of their own
(`legalDoc.ts:25-35` has none). The next edit of one document either leaves its date wrong or changes the other's.
The annex pages already pass their own (`LegalPage.tsx:124-125`). Do: `version` and `updated` move into each
`LegalDoc`, and a test checks the date changes with the text (hash of the English text recorded next to the version).

## Page by page

Scores 1-5 (5 best). Columns: H hierarchy, D density/scannability, IA wayfinding, F forms, T tables, S states
(empty/loading/error), A accessibility, R responsiveness, C copy, K kit consistency. "–" = not applicable; the mean is
over the applicable columns.

| Page | H | D | IA | F | T | S | A | R | C | K | Mean |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `/portal-access/select` | 3 | 4 | 2 | 3 | – | 3 | 2 | 4 | 2 | 2 | **2.8** |
| `/portal-access/none` (+ `?reason=unavailable`) | 2 | 4 | 2 | – | – | 2 | 3 | 4 | 3 | 2 | **2.8** |
| `/legal/partner-terms` | 4 | 3 | 2 | – | – | 4 | 4 | 4 | 3 | 3 | **3.4** |
| `/legal/privacy` | 4 | 3 | 3 | – | – | 4 | 4 | 4 | 3 | 3 | **3.5** |
| `/legal/data` | 3 | 3 | 3 | – | – | 4 | 4 | 4 | 2 | 3 | **3.3** |
| `/legal/subprocessors` | 3 | 2 | 3 | – | 2 | 3 | 3 | 4 | 3 | 3 | **2.9** |

Standing rules checked on all six: English by default (`<html lang="en">`, English copy without a language cookie),
no issue IDs in the rendered text, no internal scores, no currency on these pages. All pass.

### 1. `/portal-access/select` — agency chooser (score 2.8)

Shots: b4-select-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b4-select-1440-light.webp`),
b4-select-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b4-select-390-light.webp`),
b4-select-1440-dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b4-select-1440-dark.webp`) (dark capture of the batch),
`b4-select-studio-1440-light.webp` (one membership). axe: 2 serious light, 8 serious dark (X-1). Identity
`studio-audit`: five memberships.

Top issues (new):
1. **No "current" marker, no memory** (medium, S). The person already had an open studio session on "Atlas & Hearth
   (Audit)" (`/api/tenant/me`), yet all five rows look the same; nothing says which one is open or was used last
   (`select/page.tsx:49-69`). With "Atlas & Hearth" and "Atlas & Hearth (Audit)" next to each other, an editor can
   easily open the owner workspace by mistake.
2. **The sentence above the list contradicts the page** (medium, S). "Signed in to AA Partner as …, **with no agency
   selected**." (`crmIdentity.ts:59`) talks about the CRM's agency choice, on a page whose only job is choosing an
   agency, and while a studio agency is open.
3. **The one action per row is the weakest control on the card** (medium, S). "Open" is the kit `Button` default
   variant at `size="sm"` (`select/page.tsx:63`): secondary style, **11 px** text (`app/_kit/core/Buttons.tsx:195-197`),
   rendered next to a 16 px bold agency name. Only the button is clickable, not the row. "Sign out" has the same
   weight as "Open" (`SignOutButton.tsx:11`).
4. **"Go to AA Partner" depends on who you are** (low, S). It now goes to `/home` (`select/page.tsx:72`; the CRM batch
   saw `/`, so that part is fixed). Live, for the `studio` identity (no CRM agency) `/home` answers
   `/auth/agency` → `/select-agency` → `/portal/dashboard`: the link promises the CRM and lands in the studio, and for
   a multi-studio person with no studio session it leads back to this chooser (`proxy.ts:337`). `/portal-access/none`
   already shows its CRM link only when the person has a CRM agency (`none/page.tsx:34`, `:46-51`); the chooser does
   not check.
5. Role is a 12 px muted line (`select/page.tsx:58`); the error state is one generic red line
   (`access.messages.ts:17`, "That agency could not be opened. Choose again.") with no reason and no retry on the row
   that failed (seen with `?error=1`, capture in the axe JSON; same layout as the light shot plus that line).

Redesign idea: **the shared kit account switcher** (the component CRM batch 1 page 7 proposes, built once and used
here, on `/select-agency` and in the shell's agency menu). Header: the person (name, masked e-mail) with Sign out as a
text action on the right. Rows: the whole row is the button (48 px tall), agency name, role badge, what the agency
holds ("Content studio · CRM"), "Current" badge from `/api/tenant/me`, "Last opened 2 days ago"; rows sorted current,
then last used. A failed choice marks its row with the reason and "Try again". Footer: "Open the CRM" only when the
person has a CRM agency, and the support contact. Search appears above eight rows.

### 2. `/portal-access/none` — no access and unavailable (score 2.8)

Shots: b4-none-audit-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b4-none-audit-1440-light.webp`) (has a CRM agency),
b4-none-studio-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b4-none-studio-1440-light.webp`) (no CRM agency),
b4-none-unavailable-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b4-none-unavailable-1440-light.webp`),
b4-none-unavailable-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b4-none-unavailable-390-light.webp`). Signed out, the URL
sends the visitor to the partner sign-in (checked). axe: 1-2 serious (X-1).

Top issues (new):
1. **It states something false for members** (medium, S). Opened directly, it tells all three E2E identities "This
   account has no access to a Content studio yet" although they hold 5, 1 and 1 memberships (role table above). The
   page never checks (`none/page.tsx:29-62`), while the chooser does the reverse check (`select/page.tsx:35`, no
   memberships → here). A stale bookmark, the browser's back button after an outage, or a shared link all reach this
   wrong state. Do: read the memberships first and redirect to the chooser (several) or the studio (one).
2. **Sign out is the strongest action on the page** (medium, S). The way on ("Open the CRM", "Try again") is a 13.5 px
   gold text link 20 px tall (`none/page.tsx:49`, `:54-56`, `AccessCard.tsx:38`), and the only button is "Sign out"
   (`:58`); in the shot the outlined button is what the eye finds first. On a phone the way on is a 98 x 20 px text
   link (axe JSON, `targetsUnder24`).
3. **"Try again" loses where the person was going** (medium, S). The gate passes `next` (`proxy.ts:301`), the page
   reads only `reason` (`none/page.tsx:29-30`) and "Try again" always opens `/portal/dashboard` (`:54`), so a person
   who followed a link to a piece of content ends on the dashboard. The unavailable state also gives no time, no
   status and no automatic retry, though CIS outages are usually short.
4. The no-access copy asks the person to "ask Adventure Asia for an invitation", but in this app invitations come
   from the agency's owner for everyone except the first owner (partner terms §2, "Your account owner invites team
   members"). A team member should be told to ask their owner first.

Redesign idea: **a cause-specific access page.** The server decides which of four states to show: (a) member of
one or more studios → redirect (never shown); (b) no studio but a CRM agency → title "Content studio is not part of
your plan yet", primary button "Open the CRM", secondary "Ask for Content studio" (prefilled mail to the owner or AA);
(c) nothing → "You have no agency yet", primary "Ask your agency owner for an invitation" with the address the
invitation must go to; (d) unavailable → "Content studio is not responding", primary "Try again" that keeps `next`,
an automatic retry after 15 s, a link to a status line. Sign out becomes a text action under the card on every state.

### 3. `/legal/partner-terms` — draft partner terms (score 3.4)

Shots: b4-partner-terms-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b4-partner-terms-1440-light.webp`) (full page),
b4-partner-terms-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b4-partner-terms-390-light.webp`). axe: none. `noindex, follow`
live on all four legal pages; `/terms` 308 → here.

Top issues (new):
1. **No contents for a long document** (medium, S). Ten numbered sections, 3,077 px at 1440 and 5,504 px at 390;
   sections already have ids (`LegalPage.tsx:106`) but nothing links to them, so "§3 AI" cannot be shared or jumped to.
2. **Which terms apply?** (medium, M): X-3. An agency using the CRM gets a second terms page that this one never
   mentions; the intro says these terms "will form part of, or sit next to, the partner agreement … [relationship to
   be confirmed]" (`terms.messages.ts:38-40`), so the reader has three documents and no map.
3. Version shared with privacy (X-4); product name "Partner Portal" (X-2). The draft banner (role `note`,
   `LegalPage.tsx:75-102`) is clear and correctly always shown.

Redesign idea: **a legal centre layout**: at 1024 px and up a sticky contents rail on the left (section titles, the
current one highlighted), the document in a 720 px column on the right; at phone width an "On this page" disclosure
under the title. Header: title, a "Draft · not yet approved" badge, the document's own version and date, "Download PDF"
and "Copy link to section" on hover of each heading. Footer: the full legal index (X-3).

### 4. `/legal/privacy` — draft privacy notice (score 3.5)

Shots: b4-privacy-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b4-privacy-1440-light.webp`); 390 and signed-in captures in the
JSON (identical layout; signed in it shows no shell and no way back to the app other than "Partner login"). axe: none.
`/privacy` 308 → here.

Top issues (new):
1. Eleven sections, 2,683 px at 1440, no contents (same as page 3).
2. **Signed-in readers have no way back to where they came from** (low, S): the legal pages have no app shell, the
   links between them open in the same tab, and the only link out is "Partner login" to the studio
   (`LegalPage.tsx:167`). A CRM user who opened the data page from CRM Help and then followed "Privacy notice" ends
   in the studio, or on "No Content studio access" (X-3). The studio top bar opens privacy in a new tab
   (`PortalTopbar.tsx:209`), which avoids this from the studio only.
3. Version shared with the terms (X-4).

Redesign idea: same legal centre layout as page 3, with a short "In brief" box at the top (what we collect, why,
where it is stored, how long, how to ask for a copy or deletion), each line linking to its section; the full text
stays below unchanged.

### 5. `/legal/data` — how we handle your data (score 3.3)

Shots: b4-data-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b4-data-1440-light.webp`),
b4-data-1440-dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b4-data-1440-dark.webp`) (dark ground, light sheet, X-1). axe: none.

Top issues (new):
1. **Two names in the first two blocks** (medium, S): X-2.
2. **Two intros, then a bullet list as the whole page** (low, S). The frame's intro ("Where the data … is kept … This
   page is generated from Annex 3", `annex.messages.ts`) is followed by the annex's own opening paragraph saying much
   the same, then seven bullets whose bold lead-ins ("Where it is kept.", "Encryption.", "AI in the CRM.") are the real
   topics but are not headings (the page has one heading, the `h1`). A reader scanning for "AI" or a screen-reader user
   moving by heading finds nothing. The bullets come from `lib/legal/annexMarkdown.ts`, so the fix is in the renderer
   (bold lead-in of a top-level item → `h2`) or in the annex's markdown.
3. "This page is generated from Annex 3" is internal process wording for a page meant to be shared with clients
   (`app/(crm)/settings/data/page.tsx:53` links it for that purpose).

Redesign idea: **an at-a-glance page**: under the title, a row of four facts as small cards ("Stored in the United
States (AWS us-west-1)", "Client data encrypted with your agency's own key", "CRM AI off until you switch it on",
"We tell you before adding a sub-processor"), each linking to a section below with its own `h2`; then the sections;
then "Who may receive your data" as a link to page 6 with the count of sub-processors.

### 6. `/legal/subprocessors` — sub-processor list (score 2.9)

Shots: b4-subprocessors-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b4-subprocessors-1440-light.webp`),
b4-subprocessors-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b4-subprocessors-390-light.webp`). axe: `heading-order`
moderate (`h1` → `h3`, `LegalPage.tsx:56`).

Top issues (new):
1. **Tabular data as cards** (medium, S). Seven vendors × three fields (what it does, data it receives, where) take
   2,113 px at 1440 (`LegalPage.tsx:53-67`, one card per row), 27 nodes of 12 px field labels; comparing "where" across
   vendors means scrolling the whole page. On a phone the cards are right; on a desktop a table is the usual form for
   this list.
2. **"To be confirmed" looks like an answer** (medium, S). For 4 of 7 vendors the "Where" field reads "To be
   confirmed" in the same body style as real values. On a page an agency shows its clients, an open point should look
   open (a badge) and say what is pending.
3. **The page promises notice of changes but gives no way to receive it** (low, S): "we tell your agency in advance
   before we add or replace one" (`annex.messages.ts:27-28`, also in the page intro); no change date per vendor, no change history, no
   "notify me" (a mailto or the CRM notification the agency already gets would do).
4. Heading order (axe above): the card titles should be `h2` (the page has no other `h2`).

Redesign idea: **a kit `DataTable` at 1024 px and up, cards below it**: columns Vendor, What it does, Your data it
receives, Where, Status (a badge: "Confirmed" or "Location to be confirmed"), Added; a "Last changed" line above the
table with a link to the change history and "Get notified of changes"; at phone width the same rows as the current
cards with `h2` titles.

## Not checked

- The chooser's "Open" and both pages' "Sign out" (writes / session end). The failed-choice state was seen only as
  the `?error=` layout, not after a real refused choice.
- A real CIS outage: `?reason=unavailable` was opened by URL, so the gate's own redirect into it was not observed.
- A person with a partner sign-in and no studio and no CRM agency (no such E2E identity): the "no CRM" variant was seen
  with `studio`, who does have a studio.
- The viewer role (no E2E viewer exists, role table above).
- Vietnamese versions of the six pages; keyboard beyond the first 10 Tab stops; print styles of the legal pages.
- The 429 interval at about 13:00 (all requests from this machine refused for a few minutes, legal pages included):
  not investigated; if it was the WAF rate rule, an agency office behind one address could see it too, and the
  response then has no branded page. Worth one look by the infra lane.

## Proposed follow-ups (not filed; for the tech lead)

| # | What | Where | Size |
|---|---|---|---|
| S4-1 | Kit `CenteredCard` (from the CRM's) used by both access pages; `LegalPage` on `K` tokens; lint no `BRAND.` outside `_kit/core`; fixes the 4.47:1 links and the 1.68:1 dark buttons (X-1) | Kit (CIS canonical) + Partner | S |
| S4-2 | Kit account switcher for both choosers: current badge, last used, whole-row action, CRM link only with a CRM agency (page 1) | Kit + Partner | M |
| S4-3 | Access page decides by cause: redirect members, primary action per state, keep `next`, auto-retry when unavailable (page 2) | Partner | S |
| S4-4 | Legal centre: `/legal` index, one footer list everywhere, CRM terms in the same frame, contents rail, per-document version (X-3, X-4, pages 3-4) | Partner | M |
| S4-5 | One product-name constant for titles, frames and generated legal text (X-2; joins CRM B1-3) | Kit + Partner | S |
| S4-6 | Annex pages: headings from bold lead-ins, at-a-glance facts, sub-processor table with status badges and change date (pages 5-6) | Partner (`lib/legal/annexMarkdown.ts`) | S |
| S4-7 | E2E viewer identity for the studio (the `studio` secret is an owner today) so the viewer column can be audited live | `tools/uat` + Dev data | S |
