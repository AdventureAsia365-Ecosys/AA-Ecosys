---
id: OPS-08-s300-uiux-full-content-studio-3-account
title: "S300 full UI/UX audit: Content studio, batch 3 (Account)"
description: "Page-by-page audit of the eight Account routes of the Content studio inside the AA-Partner web (redirect, account settings, members, billing, activity, add-ons, integrations, trip planner)."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-partner]
last_reviewed: 2026-12-01
review_every_days: 90
related: []
---

# Content studio, batch 3: Account (S300 full audit)

Agent: Claude Code (read-only advisory lane). Nothing was pushed, merged, deployed or written to Dev.

## How the evidence was taken

- **Live** on `https://portal.lumiguides.it.com`, 01/12/2026, in two runs:
  1. 13:06-13:09 (UTC+7), build `a42e67ce`: every route as owner (`studio-rehearsal`), the `studio` identity and the
     editor (`studio-audit`, tenant "Atlas & Hearth (Audit)"); 390 light for the seven pages with content; 1440 dark
     for Billing and Integrations; the Disconnect confirm and the Change plan dialog opened, not confirmed; the
     Activity filter set to an empty range; the first 25 Tab stops on Integrations.
  2. 13:24-13:26, build **`55eff7f8`** (`aa-crm-dev-web:213`, rollout COMPLETED 13:19; image tag read with
     `aws ecs describe-task-definition`): Billing again (it is the page AA-1200 PR #428 changed, deployed between the
     two runs), plus simulations made **in the browser only** (Playwright `route.fulfill`, nothing reached Dev):
     *viewer-sim* (`/api/tenant/me` answered with `content_studio_role: "viewer"` for the editor's session),
     *add-ons available* (the CRM add-on not added, the planner requested), and *error-sim* (Members 500, Activity 502,
     quota 503). The saved sessions had expired between the runs; `tools/uat/lib/signin.cjs studio-rehearsal
     studio-audit` signed in again (codes read by the script with the `aa365-admin` profile, never printed).
- **No writes.** Every non-GET request was aborted in the browser and logged (`blockedWrites_*` in the JSON: none
  fired, Sentry envelopes aside). Not pressed: Test & Connect, Test connection, Disconnect (stopped at the confirm),
  Change credentials, Request CRM, Copy code, Save (Trip planner), Create a key, Connect (Google Calendar), Contact us /
  e-mail links, Sign out. The one "403" shown below is a local simulation (`editor-integrations-connect403`).
- **axe-core** (`apps/AA-CIS-App/frontend/node_modules/axe-core`, tags `wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`,
  `wcag22aa`, `best-practice`) on 30 captures, plus title, `h1`, headings, text sizes, targets under 24 px, words,
  load times. Compact results (no page text, e-mail addresses masked):
  [content-studio--batch-3-account.axe.json](content-studio--batch-3-account.axe.json). Key shots:
  `../shots/content-studio/b3-*.webp` (35 files, 15-75 KB, e-mail addresses and 12-digit numbers masked before capture).
- **Code:** AA-Partner `origin/main` `55eff7f8` (= the deployed build), exported with `git archive`. Paths are
  relative to `apps/AA-Partner/web/` unless they name another repo; `_c/` = `app/(studio)/portal/_components/`.
- **Builds on** the first pass ([../../audit/crm-portal.md](../../audit/crm-portal.md), which loaded only
  `/portal/account/settings` of this batch), the README plan ([../../README.md](../../README.md) §5), and the two
  sibling batches: [batch 2](content-studio--batch-2-create-and-content.md) (B2-1 raw `studio_role_forbidden` on
  Create/Publish, B2-3 Facebook Page id, B2-4 connect forms without `htmlFor` and with `outline: none`) and
  [batch 4](content-studio--batch-4-access-and-legal.md) (identity drift). Those are not argued again; where this
  batch adds evidence it says so. Already filed and only tagged here: **[AA-1199]** (Q4 nav group labels, Q6 titles
  / skip link, Q8 route states, Q11 uppercase, Q15 font CSP), **[AA-1200]** (Q10 "API calls / RPM" copy),
  **[AA-1201]** (type and spacing tokens, lint, axe in CI).

## Role re-check (drift S299 O2)

`GET /api/tenant/me` with each fresh session (13:24):

| Identity | `signin.cjs` says | Live `content_studio_role` | Active tenant |
|---|---|---|---|
| `studio` | viewer | **owner** | Atlas & Hearth (14-character name; 3 owners, 1 editor, 2 invited viewers on Members, b3-members-atlas-hearth (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-members-atlas-hearth-1440-light.webp`)) |
| `studio-audit` | editor in 4 audit tenants | editor | Atlas & Hearth (Audit) |
| `studio-rehearsal` | owner | owner | E2E Pilot Rehearsal Travel |

Same as batch 4: **Dev still has no E2E viewer identity**, so every viewer statement below comes from the
browser-only simulation (the UI reads the role from `/api/tenant/me`, `app/_kit/local/studio/useShellData.ts:31-38`)
or from code. The simulation shows what the UI renders; the server answer for a viewer write is the documented 403
(`apps/AA-CIS-App/api/middleware/tenant_role.py:58-66`, body `{"detail": "studio_role_forbidden", …}` at `:123-125`).

## axe summary (by rule and impact)

| Capture set | Violations |
|---|---|
| All 1440 captures with the Account group open (Settings, Members, Billing, Activity, Add-ons, Integrations; light and dark; owner and editor) | `color-contrast` serious **6** + `target-size` serious **1**, all in the **sidebar**: the five collapsed group labels at 9.5 px `#6E7681` on `#1F2933` (3.21:1) and the open group's toggle (208 x 20.3 px). **[AA-1199 Q4]**, no new evidence |
| `/portal/account/trip-planner` 1440 | `color-contrast` serious 6 only (no target-size: the Account group is *collapsed* on this page; see B3-3) |
| All 390 captures (seven pages, owner) | **none** (the sidebar is off-canvas) |
| Page content of all eight routes | **none**. The page bodies pass the automated rules; the defects below are ones axe does not test (label wiring, error wording, role logic, wayfinding) |

Measured, not flagged by axe: every tab is titled "Adventure Asia — Partner Portal" **[AA-1199 Q6]**; Integrations
needs 19 Tab presses through the shell before the first page control ("Test connection", JSON `tab@owner-integrations`)
**[AA-1199 Q6 skip link]**; the Google Fonts CSP error on every page **[AA-1199 Q15]**; on Integrations a click on the
visible "SITE URL" label leaves focus on `<body>` (JSON `labelclick@editor-integrations`) and the inputs' accessible
names are their placeholders (`aria@editor-integrations`) — the B2-4 defect, same components, confirmed on this page.
No horizontal overflow on any capture; one `h1` on every page; no issue IDs, no internal scores, only `$` amounts
(`currencies` in the JSON).

## Batch-wide findings (new evidence)

### B3-1. Account writes are gated by the server only: editors get the owner's forms and then a machine code (high, S-M)

Batch 2 (B2-1) showed the viewer case on Create/Publish. Account is worse because **editors** are refused here too:
`ACCOUNT_WRITE_PREFIXES = ("/v1/integrations", "/v1/account", "/v1/webhooks")` (`tenant_role.py:48`, `:62-63`).

- **Integrations** renders the full owner UI for every role (`app/(studio)/portal/account/integrations/page.tsx`
  reads no role): as editor, two connect forms with three and two fields and "Test & Connect"
  (b3-integrations-editor (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-integrations-editor-1440-light.webp`)); same for a viewer
  (b3-viewer-sim-integrations (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-viewer-sim-integrations-1440-light.webp`)). The editor
  types a WordPress application password, presses Test & Connect, and gets the raw code **`studio_role_forbidden`**
  in a red box (b3-integrations-editor-connect403-sim (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-integrations-editor-connect403-sim-1440-light.webp`);
  `_c/WordPressConnect.tsx:87-90` shows `body.detail` as is; `_c/FacebookConnect.tsx:104-107` the same).
- On a connected channel, "Test connection" **discards the answer**: `retest()` awaits the POST and refreshes,
  whatever the status (`_c/WordPressConnect.tsx:172-180`; Facebook card the same pattern). For an editor the click
  looks like it worked; the health badge just does not change. "Disconnect WordPress" and "Change credentials" are
  shown to every role (b3-integrations-owner (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-integrations-owner-1440-light.webp`) is the
  owner; the editor sees the same buttons on a connected tenant, code path `page.tsx:66-70`).
- **Billing** shows "Change plan" (primary) and two "Switch" buttons to editors and viewers
  (b3-billing-postfix (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-billing-postfix-1440-light-full.webp`); `_c/PlaceholderTabs.tsx:191-193`,
  `:265`). They open a contact dialog, not an API call, so nothing fails, but a plan change is the owner's decision.
- **The right pattern already exists twice in this batch** and should become the kit one:
  - Trip planner: "Only the agency owner can change these settings." above the form, every field disabled, no Save
    button for an editor (b3-trip-planner-editor (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-trip-planner-editor-1440-light.webp`);
    `lib/i18nTripPlanner.ts:11`, `components/settings/TripPlannerModuleView.tsx:206,253,260,306`);
  - Add-ons: the request form only for the owner, a sentence for the others
    (b3-viewer-sim-add-ons (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-viewer-sim-add-ons-1440-light.webp`) vs
    b3-add-ons-owner-request-sim (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-add-ons-owner-request-sim-1440-light.webp`);
    `_c/AccountAddOns.tsx:230-245`).
- Do: the kit `RoleGate` / read-only banner B2-1 proposes, with an `account` capability that is owner-only, used by
  Integrations (status cards without actions, one line "Only the workspace owner can change connections"), Billing
  (plan actions owner-only) and Members (B3-4). Map `studio_role_forbidden` in `plainError` as B2-1 says, and make
  `retest()` read its answer. Not filed.

### B3-2. The viewer role is "read only" everywhere except the Trip planner, where it sees nothing (medium, S)

A viewer (and so every AA staff member in view-as, `apps/AA-CIS-App/api/core/view_as.py:233`) gets "Your role cannot
see the Trip planner. Ask your agency owner." as a bare paragraph
(b3-viewer-sim-trip-planner (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-viewer-sim-trip-planner-1440-light.webp`);
`app/(studio)/portal/account/trip-planner/page.tsx:52-55`, `lib/studio/tripPlanner.ts:33-36` lets only owner and
editor read). Members, Billing, Activity and Integrations all show a viewer the data. The page holds the webhook URL
and lead route, which is a reason to hide the key and targets, not the usage and leads. Do: let a viewer read the page
with targets masked (same `owner={false}` view the editor gets), and use the kit `EmptyState` with a lock icon when a
section is really hidden.

### B3-3. Trip planner is an orphan page (medium-high, S)

- Not in `ROUTES`, `NAV_GROUPS` or `EXTRA_PAGES` (`app/_kit/local/studio/portalNav.tsx:17-41`, `:65-98`, `:101-105`),
  so: the top bar shows **"Workspace /"** with an empty title at 1440 and nothing at 390
  (b3-trip-planner-owner (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-trip-planner-owner-1440-light-full.webp`),
  b3-trip-planner-390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-trip-planner-390-light-top.webp`);
  `app/_kit/local/studio/PortalTopbar.tsx:63`); the sidebar has no active item and the Account group is **collapsed**
  (same shots; the axe target-size count drops to 0 because the open-group toggle is gone); Cmd K does not find it.
- The page draws its own second breadcrumb "Add-ons / Trip planner" (`trip-planner/page.tsx:81`), so 1440 shows two
  breadcrumbs that disagree.
- The only way in is "Manage the Trip planner", a plain `<a href>` (full page reload) inside the Add-ons card
  (`_c/AccountAddOns.tsx:155`).
- Do: add it to `EXTRA_PAGES` under the Account group (title "Trip planner", parent Add-ons) so the top bar, the
  active sidebar item and Cmd K follow, drop the in-page breadcrumb, and use `next/link`. One-line fix in nav data.

### B3-4. Four ways to say "could not load", two of them leak machine text (medium, S)

| Page | What the person sees on a failed read | Source |
|---|---|---|
| Billing (quota) | "Couldn't load your rewrite usage. Check your connection and try again." + Try again | `_c/PlaceholderTabs.tsx:38-49`, b3-billing-quota-error-sim (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-billing-quota-error-sim-1440-light.webp`) — **the model to copy** |
| Members | "Could not load" / **"internal"** (the API's `detail`) + Retry, under the clipboard *empty* icon; "Request a change" still offered | `_c/AccountMembers.tsx:132` → `plainError`, b3-members-error-sim (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-members-error-sim-1440-light.webp`) |
| Activity | "Could not load" / **"Request failed (502)"**; filters and a disabled Export CSV stay | `_c/AccountActivity.tsx:145`, b3-activity-error-sim (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-activity-error-sim-1440-light.webp`) |
| Integrations connect | the raw API `detail`, e.g. `studio_role_forbidden` | `_c/WordPressConnect.tsx:89`, B3-1 |

The DataTable error slot reuses the empty-state look, so an outage reads like "nothing here". Do: `plainError` never
returns a bare `detail` that is a code (snake_case or single word) or a status line; the kit DataTable error state
gets its own icon and "Try again"; one kit `LoadError` (the Billing one, moved to the kit) for card-level failures.
**[AA-1199 Q8]** covers route-level loading/error files, not these in-page reads.

### B3-5. "Contact Adventure Asia" is built three ways on four pages (low-medium, S)

Settings "Contact us" (kit `Button` → `ContactModal`, `_c/PlaceholderTabs.tsx:378`), Billing "Change plan" / "Switch"
(same modal, `:191`, `:265`), Billing invoices (inline `mailto:` text link, `:238-239`), Members "Request a change" (a
hand-styled pill `<a href="mailto:">` with inline padding/border, `_c/AccountMembers.tsx:100-109`). Same intent,
three looks, two behaviours. Do: one kit `ContactAaAction` (button that opens the modal with a prefilled subject),
used by all four; it is also where a future in-app request form plugs in (AA-979 invitations).

### B3-6. The Account group mixes three section styles (medium, M) [AA-1201]

Billing and Settings use the legacy studio `Card` with hand-rolled 11 px uppercase captions (10 inline
`textTransform: "uppercase"` in `_c/PlaceholderTabs.tsx`, 35 numeric `fontSize`); Integrations puts an uppercase
caption *outside* the card and repeats it as the card title ("WORDPRESS · WORKING" over "WordPress Connection",
`integrations/page.tsx:23-40`, `_c/WordPressConnect.tsx:187`); Add-ons and Trip planner use the kit `Section` with an
`h2` title. Heading navigation on Billing therefore finds only "Billing"; on Add-ons it finds every product. Do: the
B2-4 move (kit `Section` everywhere) applied to the Account group in one PR; it also removes the uppercase captions
**[AA-1199 Q11]** without a per-page decision.

## Page by page

Scores 1-5 (5 best). Columns: H hierarchy, D density/scannability, IA wayfinding, F forms, T tables, S states
(empty/loading/error), A accessibility, R responsiveness, C copy, K kit consistency. "–" = not applicable; the mean is
over the applicable columns.

| Page | H | D | IA | F | T | S | A | R | C | K | Mean |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `/portal/account` (redirect) | – | – | 4 | – | – | – | – | – | – | 4 | **4.0** |
| `/portal/account/settings` | 3 | 4 | 3 | 3 | – | 3 | 3 | 4 | 3 | 2 | **3.1** |
| `/portal/account/members` | 3 | 2 | 3 | – | 2 | 2 | 3 | 3 | 2 | 3 | **2.6** |
| `/portal/account/billing` | 2 | 2 | 3 | – | – | 4 | 3 | 3 | 2 | 2 | **2.6** |
| `/portal/account/activity` | 3 | 2 | 3 | 3 | 3 | 2 | 3 | 3 | 3 | 3 | **2.8** |
| `/portal/account/add-ons` | 3 | 3 | 3 | 3 | – | 3 | 3 | 4 | 2 | 4 | **3.1** |
| `/portal/account/integrations` | 2 | 3 | 3 | 2 | – | 2 | 2 | 4 | 2 | 2 | **2.4** |
| `/portal/account/trip-planner` | 3 | 3 | 1 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | **2.8** |

Standing rules on all eight: English by default (yes); no issue IDs in rendered text (none found, JSON
`issueIdsInText`); tenants see content only (no internal scores on these pages); USD only (only `$` amounts; the plan
price follows the agency's billing currency, `lib/studio/billingMoney` via `_c/PlaceholderTabs.tsx:153,188`, which is
USD on Dev); thresholds: the retirement delay is owner-editable on Settings, plan quotas come from CIS
`shared.membership_plans`. Kit rule: see B3-5 / B3-6.

### 1. `/portal/account` — redirect (NEW, score 4.0)

Server `redirect()` to Account settings (`app/(studio)/portal/account/page.tsx:5-7`); live it landed on
`/portal/account/settings` in 1.6 s (JSON `owner-account-redirect`). Works.

Top issue: the Account group has no landing page, so "Account" in the top bar breadcrumb is plain text and the
person always starts on the least-used page of the group.

Redesign idea: **make `/portal/account` an overview instead of a redirect**: four tiles in one row (Plan and this
month's amount due, Rewrites used / quota, Members count with pending invitations, Connections with one health dot per
channel), each tile linking to its page; below them the two add-on cards in their compact state. The first thing an
owner checks ("are we OK this month?") becomes one screen.

### 2. `/portal/account/settings` — Account settings (covered by the first pass; score 3.1)

Shots: b3-settings-owner (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-settings-owner-1440-light.webp`),
b3-settings-390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-settings-390-light.webp`). axe: shell only.

New evidence only:
1. **"Signed in to AA Partner as …, with no agency selected."** on the page of an agency that is open
   (`lib/studio/crmIdentity.ts:59`, rendered at `_c/PlaceholderTabs.tsx:373`). Batch 4 saw the same sentence on the
   chooser; here it contradicts the "Company" row right below it (medium, S).
2. The page holds one real setting (discontinued-tour drafts, `_c/TourRetirementSettingsCard.tsx`) between two
   read-only facts cards; the Save button is shown disabled to the owner before any change (pale amber, 11 px,
   b3-settings-owner (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-settings-owner-1440-light.webp`)) and the state line "Off: you are
   told, and your site is left as it is." sits next to it like a result message (low, S).
3. Sign out is a page section here and also in the user menu; three "contact" patterns, see B3-5.

Redesign idea: **Settings keeps only settings.** Facts (company, plan) move to the Account overview (page 1), sign out
stays in the user menu only, and the page becomes a list of setting rows (label, one-line effect, control, saved
state) starting with "Discontinued tours"; future settings (default language, notification e-mails) add rows, not
cards.

### 3. `/portal/account/members` — Members (NEW, score 2.6)

Shots: b3-members-owner (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-members-owner-1440-light.webp`),
b3-members-atlas-hearth (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-members-atlas-hearth-1440-light.webp`) (6 rows),
b3-members-editor-no-owner (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-members-editor-no-owner-1440-light.webp`),
b3-members-390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-members-390-light.webp`),
b3-members-error-sim (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-members-error-sim-1440-light.webp`). axe: shell only.

Top issues:
1. **People are shown as UUID fragments** (high, M): "Member 504c·f1ff·bd7d", "Member 5d6e·e12c·e763"
   (`lib/studio/members.ts:51-55`, slices of `member_ref`). Nobody can tell who is who, which row is "me", or which of
   Atlas & Hearth's **three owners** to ask. The code comment says the CIS directory holds no name or e-mail
   (`_c/AccountMembers.tsx:4-6`), but the same person's e-mail is shown on Settings ("Signed in as …") and the CRM
   knows names. Same class as B2-3 / Q10 ("replace UUIDs"), new place.
2. **No "You" row and no role explanation on the page**: the role hint is a `title` tooltip only
   (`_c/AccountMembers.tsx:57`), not reachable by touch or keyboard (medium, S).
3. **Full table chrome for one row**: "Columns" picker, "25 / page" and a pager on a one-member table
   (b3-members-owner (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-members-owner-1440-light.webp`)) **[README Q13]**.
4. "Request a change" is the only action for every role (owner, editor, viewer alike), as a hand-styled mailto pill
   (B3-5); the explanatory paragraph under the header is longer than the table it explains.
5. Error state leaks "internal" (B3-4).

Redesign idea: **a people list, not a data table**: avatar initials + name (or e-mail) + "You" badge, role as a
plain word with its one-line meaning under it, status only when not active ("Invitation sent 27 Oct"); owners first.
Pending invitations in their own small section. The owner sees "Invite" and a per-row "Change role" (owner-only via
the kit role gate, B3-1) that open the request to AA until AA-979 ships self-service; others see the list only. CIS
`/v1/account/members` adds `is_you` and a display name from the partner directory.

### 4. `/portal/account/billing` — Billing (NEW, score 2.6)

Shots: b3-billing-postfix-1440-light-full (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-billing-postfix-1440-light-full.webp`) (build
`55eff7f8`), b3-billing-postfix-1440-dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-billing-postfix-1440-dark.webp`) (dark frame of
the batch), b3-billing-390-light-top (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-billing-390-light-top.webp`),
b3-billing-change-plan-modal (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-billing-change-plan-modal-1440-light.webp`), pre-fix
b3-billing-1440-light-full (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-billing-1440-light-full.webp`). axe: shell only (light and dark).

**AA-1200 Q10 verified live:** before 13:19 the plan card showed "API CALLS / MONTH 20,000 · RATE LIMIT 300 RPM", the
period card "API CALLS 0 / 20,000" and the API note (pre-fix shot); after the deploy all three are gone for an agency
with no metered calls (`_c/PlaceholderTabs.tsx:97-108`, postfix shot).

Top issues:
1. **Q10 leftover**: "Compare plans" still lists "5,000 API calls · 60 RPM", "20,000 API calls · 300 RPM", "100,000 API
   calls · 1,000 RPM" for every plan (`_c/PlaceholderTabs.tsx:257`, not behind `billingApiView`), postfix shot
   bottom. Add to AA-1200 before it closes (medium, S).
2. **The amount due is the least prominent number** (medium, S): the page leads with the plan name at 32 px and
   "$349 / month" (`:186-188`), while what the agency pays is $409.50 (Growth + CRM Core x 3 + TripPlanner Hosted −
   10 %), printed twice further down: "Monthly total" in the bill and "Amount due so far" in a period card that, after
   Q10, holds only that one tile (`:215-224`).
3. **Copy**: "Your monthly bill below, no overage" (`_c/account.messages.ts:186`) sits *below* the bill it points to;
   catalogue names "CRM Core" with a bare "× 3", "TripPlanner Hosted" (one word, unlike "Trip planner" on Add-ons)
   come straight from the quote lines (`_c/QuoteCard.tsx`); "Paid yearly: $4,095 (10 months)" does not say it is an
   option (low-medium, S).
4. **Dark mode loses the hierarchy**: the "dark" plan card is the same surface as every other card on a dark page
   (postfix dark shot); the current-plan tile in Compare plans is the only emphasis left.
5. Plan actions for every role (B3-1); 10 hand-rolled uppercase captions at 10.5-11 px (B3-6, **[AA-1199 Q11]**,
   **[AA-1201]**).

What works: loading skeletons per section and the quota error with Try again
(b3-billing-quota-error-sim (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-billing-quota-error-sim-1440-light.webp`)); the Change plan
dialog is the kit `Modal` with focus trap.

Redesign idea: **a statement page**. Header row: "December 2026 · $409.50 due" as the hero with "Resets 1 Jan 2027"
and the rewrite meter next to it (used / 200, one bar). Then "What you pay" = the bill lines (product names from one
product-name table, quantities spelled "3 CRM seats"), then "Invoices", then a collapsed "Plans" section that opens
the comparison (rewrites per month and price only; API rows only when `billingApiView.show`) with "Ask to change plan"
for the owner only. The dark-card treatment goes; the hero uses the kit accent surface in both themes.

### 5. `/portal/account/activity` — Activity Log (NEW, score 2.8)

Shots: b3-activity-1440-light-full (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-activity-1440-light-full.webp`),
b3-activity-390-light-top (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-activity-390-light-top.webp`),
b3-activity-filtered-empty (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-activity-filtered-empty-1440-light.webp`),
b3-activity-error-sim (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-activity-error-sim-1440-light.webp`). axe: shell only.

Top issues:
1. **Sign-ins drown the trail** (medium, S): all 25 rows of page 1 (107 in total) are "Signed in · Content studio ·
   ACCOUNT · You" (full shot). The rows an owner looks for (a publish, a disconnect, a plan change) are pages away;
   there is no "hide sign-ins" and the type filter has only three coarse values (`_c/AccountActivity.tsx:34-35`).
2. **Low information per row**: four columns where three carry the same value on every row ("Content studio",
   "ACCOUNT", "You"); at 390 each row becomes a 160 px card with four label/value pairs, so one screen shows five
   sign-ins (390 shot (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-activity-390-light-top.webp`); 127 text nodes under 12 px, JSON).
3. **Native date inputs** "mm/dd/yyyy" (US order in an en-GB page that prints "1 Dec 2026") with a UTC note in
   small print (`_c/AccountActivity.tsx:175`, `:181`, `:200-202`). README **Q12** lists CIS and Booking; this is the
   same defect in the agency app, add it to the Q12 lint scope.
4. Heading "Activity Log" vs nav "Activity" (`_c/account.messages.ts:99`, `app/_kit/local/studio/studio.messages.ts`
   `navActivity`); error leaks "Request failed (502)" (B3-4).

What works: server paging and a server-side CSV of the filtered set (`:77-89`); the filtered-empty state has its own
sentence and a Clear action.

Redesign idea: **a day-grouped timeline**: day headers ("Today", "30 Nov"), one line per event "12:54 · You signed
in", consecutive sign-ins folded ("Signed in 6 times" with expand), filter chips (All, Content, Publishing, Account,
Sign-ins off by default), a kit date-range picker in the page locale, Export CSV in the header actions. On 390 the same
lines, no cards.

### 6. `/portal/account/add-ons` — Add-ons (NEW, score 3.1)

Shots: b3-add-ons-owner (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-add-ons-owner-1440-light.webp`),
b3-add-ons-editor (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-add-ons-editor-1440-light.webp`),
b3-add-ons-studio-owner-no-crm-role (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-add-ons-studio-owner-no-crm-role-1440-light.webp`),
b3-add-ons-owner-request-sim (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-add-ons-owner-request-sim-1440-light.webp`),
b3-viewer-sim-add-ons (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-viewer-sim-add-ons-1440-light.webp`),
b3-add-ons-390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-add-ons-390-light.webp`). axe: shell only.

Top issues:
1. **An owner is told "Ask your owner for CRM access."** (medium, S): the `studio` identity is the Content studio
   **owner** of Atlas & Hearth but holds no CRM role, and the line is chosen on `crmMember` only
   (`_c/AccountAddOns.tsx:197-203`, message `_c/account.messages.ts:334`),
   b3-add-ons-studio-owner-no-crm-role (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-add-ons-studio-owner-no-crm-role-1440-light.webp`).
   For the owner it should say how to get a CRM seat (and the bill shows CRM seats are paid per person).
2. **A stale decision sits under an active add-on**: "Approved on 5 Nov 2026." in a tinted status box below the
   launcher (same shot; `:218-229` shows `last_decision` whenever the state is not `requested`). Once active it is
   history, not news.
3. **The launcher setup lives on Add-ons, the module settings on Trip planner**: the Trip planner page tells the reader
   to fetch "the launcher code from the Add-ons page" (`lib/i18nTripPlanner.ts:15`), and Add-ons
   says the settings are elsewhere. Two pages for one module.
4. No price on the cards: the bill (page 4) prices "CRM Core" per seat and "TripPlanner Hosted", the request card
   (request sim (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-add-ons-owner-request-sim-1440-light.webp`)) asks the owner to request
   without saying what it costs; "Copy code" in uppercase **[AA-1199 Q11]**.

What works: owner-only request form with a plain sentence for the others (the B3-1 model); the `requested` state
shows the date and the owner's note; the request maps 403/409/429 to sentences (`:58-69`).

Redesign idea: **a two-card product shelf**: per add-on a card with name, one-line value, monthly price in USD from
the CIS price list, and one state-dependent primary action — owner + available: "Request" (opens the note in a
dialog); requested: "Requested 30 Nov · AA replies here"; active: "Open CRM" / "Manage Trip planner" as a real button.
The launcher snippet and everything else about the planner move to the Trip planner page (page 8).

### 7. `/portal/account/integrations` — Integrations (NEW, score 2.4)

Shots: b3-integrations-owner (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-integrations-owner-1440-light.webp`),
b3-integrations-owner-1440-dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-integrations-owner-1440-dark.webp`),
b3-integrations-editor (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-integrations-editor-1440-light.webp`),
b3-integrations-editor-connect403-sim (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-integrations-editor-connect403-sim-1440-light.webp`),
b3-viewer-sim-integrations (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-viewer-sim-integrations-1440-light.webp`),
b3-integrations-disconnect-confirm (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-integrations-disconnect-confirm-1440-light.webp`),
b3-integrations-390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-integrations-390-light.webp`). axe: shell only.

Top issues:
1. **Owner-only page shown to everyone** (high): editor and viewer get connect forms, Test, Change and Disconnect;
   the refusal is `studio_role_forbidden` after typing a password; retest results are dropped (B3-1).
2. **Each channel is said three times**: caption "WORDPRESS" + health badge outside the card, card title "WordPress
   Connection", then a "Change credentials" link floating *below* the card (`integrations/page.tsx:64-71`); the owner
   page is 1,121 px tall for two connected channels and a calendar.
3. **Forms**: labels not wired, `outline: none` on focus — the B2-4 defects, same components, confirmed here (JSON
   `labelclick@editor-integrations`, `aria@editor-integrations`).
4. **Facebook shows "Page 1322105971158088"**, not the Page name (B2-3, same component on a second page).
5. **The Calendar card is a per-person CRM feature on an owner page** (low-medium): "Put your departures and tasks into
   your own Google or Microsoft 365 calendar. The CRM writes them…" (owner), or "You have no CRM role in this agency,
   so there is nothing to connect here" (editor without CRM,
   viewer-sim (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-viewer-sim-integrations-1440-light.webp`)); "Microsoft 365 calendar — Not
   available yet: Adventure Asia has not finished setting this provider up" exposes AA's set-up state
   (`_c/CalendarSyncCard.tsx:1-9`).

What works: per-section skeletons (`page.tsx:49-52`), the health badge from the last test, the kit `ConfirmModal`
before Disconnect with the consequence spelled out
(confirm shot (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-integrations-disconnect-confirm-1440-light.webp`)).

Redesign idea: **a connections list**: one kit `Section` "Publishing channels" with one row per channel (logo, name
or Page name, health badge, "Checked 13 Nov 20:53", and for the owner a row menu Test / Change / Disconnect); a
not-connected channel shows "Connect" (owner) that opens the form in a drawer, or "Not connected — ask your owner"
(others). A second section "Your calendar" is labelled as personal ("only you see this"), shown only to people with a
CRM role, with unavailable providers hidden instead of explained.

### 8. `/portal/account/trip-planner` — Trip planner (NEW, score 2.8)

Shots: b3-trip-planner-owner-1440-light-full (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-trip-planner-owner-1440-light-full.webp`),
b3-trip-planner-editor (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-trip-planner-editor-1440-light.webp`),
b3-viewer-sim-trip-planner (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-viewer-sim-trip-planner-1440-light.webp`),
b3-trip-planner-390-light-top (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b3-trip-planner-390-light-top.webp`). axe: shell only.

Top issues:
1. **Orphan page** (high for findability): "Workspace /" top bar, no active nav item, collapsed Account group, not in
   Cmd K, two breadcrumbs (B3-3).
2. **Meant for agencies without the CRM, shown to agencies with it** (medium, S): the file says "for an agency WITHOUT
   the CRM add-on" (`trip-planner/page.tsx:2-4`), but both tenants checked have the CRM, so the page leads with "Where
   leads go: NOW: CRM … Without the CRM, leads would go to: Nowhere" and an active Save for a setting that has no
   effect while the CRM is on (owner shot). Either hide the route card behind "Only used if the CRM add-on stops", or
   collapse it.
3. **Viewer refused entirely** (B3-2), with a bare paragraph instead of a state component.
4. Mixed type: usage numbers in the display serif at 28 px ("0 of 300") next to Poppins elsewhere on the same card
   (`components/settings/TripPlannerModuleView.tsx`, the CRM component reused here); lead ids as 8-character hashes
   ("fbe446c4") in the Leads table; "No key created in the agency app yet." (`lib/i18nTripPlanner.ts:64`) uses an
   internal product term. At 390 "Open" wraps under the long URL as an unstyled word (390 shot).

What works: one component shared with the CRM page (no per-app variant), the owner-only edit model with a plain
read-only sentence for editors (B3-1 model), kit `ErrorState` with retry and react-query keys.

Redesign idea: **the Trip planner module page, reached from the nav**: Account › Trip planner (shown when the add-on
is active), header with the planner address, Copy and Open; three tabs — **Overview** (this month's AI sessions and
leads as kit stat tiles, the launcher snippet moved here from Add-ons), **Leads** (the table, lead link instead of a
hash), **Settings** (look and language; the lead route only when the CRM is off, else a one-line note; the webhook key
for the owner). Viewers see Overview and Leads.

## Prioritised fixes for this batch

| # | Fix | Where | Size |
|---|---|---|---|
| 1 | Kit role gate with an owner-only `account` capability; Integrations and Billing actions behind it; map `studio_role_forbidden`; `retest()` reads its answer (B3-1, extends B2-1) | CIS kit canonical + `_c/WordPressConnect.tsx`, `_c/FacebookConnect.tsx`, `integrations/page.tsx`, `_c/PlaceholderTabs.tsx` | S-M |
| 2 | Register Trip planner in `EXTRA_PAGES` (Account group), drop the in-page breadcrumb, `next/link` from Add-ons (B3-3) | `portalNav.tsx`, `trip-planner/page.tsx`, `_c/AccountAddOns.tsx:155` | S |
| 3 | Compare plans: API / RPM rows behind `billingApiView` (Q10 leftover); fix "bill below" copy | `_c/PlaceholderTabs.tsx:257`, `_c/account.messages.ts:186` | S (add to AA-1200) |
| 4 | `plainError` refuses bare codes / status lines; DataTable error state with its own icon; kit `LoadError` (B3-4) | `_c/studioError.ts`, kit DataTable | S |
| 5 | Members: names or e-mail + "You" from CIS, no UUID fragments (page 3) | CIS `/v1/account/members`, `lib/studio/members.ts` | M |
| 6 | Add-ons: owner without CRM role gets a "get a CRM seat" line; hide the old decision once active (page 6) | `_c/AccountAddOns.tsx:197-229` | S |
| 7 | Viewer can read the Trip planner with targets masked (B3-2) | `lib/studio/tripPlanner.ts:33-36`, `trip-planner/page.tsx:52-55` | S |
| 8 | One `ContactAaAction`; Account group on kit `Section` (B3-5, B3-6) | kit + 4 Account files | M |

## Not checked

- A **real** viewer (no E2E viewer identity on Dev, see role re-check) and a real editor-side 403 (simulated locally).
- Staff view-as into these pages (needs the CIS admin E2E session; covered by the view-as captures of the CIS lane).
- The CRM add-on *request* and the Trip planner *Save* / *Create a key* round trips (writes).
- The Account pages in Vietnamese; keyboard-only walk beyond the first 25 Tab stops on Integrations.
