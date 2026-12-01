---
id: OPS-08-s300-uiux-full-crm-web-6-settings
title: "S300 full UI/UX audit: CRM web, batch 6 (Settings: agency, team and channels)"
description: "Page-by-page audit of nine AA-Partner CRM settings routes (index, Team, Mailbox, Saved replies, Message templates, SMS and WhatsApp, Inquiry forms, Connections, Import)."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-partner]
last_reviewed: 2026-12-01
review_every_days: 90
related: []
---

# CRM web, batch 6: Settings, agency, team and channels (S300 full audit)

Agent: Claude Code (read-only advisory lane). Nothing was pushed, merged, deployed or written to Dev.

## How the evidence was taken

- **Live** on `https://portal.lumiguides.it.com`, 01/12/2026 13:20-13:30 (UTC+7), UI forced to English with the
  `aa_crm_locale=en-US` cookie (identity A carries a saved Vietnamese choice). Identities from
  `tools/uat/lib/crm-signin.cjs` (saved partner-pool sessions renewed through `/auth/refresh`, nothing typed, no code
  printed): `A` = owner of the synthetic agency "Lữ hành Sen Vàng" (8 members, Twilio **sandbox** connected, own Gmail
  disconnected with 1 held message, 20 past client imports), `RO` / `RA` = owner / agent of "E2E Pilot Rehearsal
  Travel" (nothing connected, 2 forms, no imports), `B` = assistant of Sen Vàng. A GET-only BFF probe chose them.
- **No writes.** Every non-GET request was aborted in the browser and logged; the log is empty for every run of this
  pass. Opened but not saved: the SMTP form (Mailbox), a template in edit mode, Import phase "3. Past trips". Not
  pressed: Send invitation, Remove, Revoke, role selects, Connect / Test / Disconnect, Save in any form, Add AA starter
  templates, Preview / Import. Server-rendered read failures cannot be faked from the browser, so the failure states
  below come from the code, with one earlier capture as noted.
- **Captures:** 45 page loads: 1440 light for all nine pages (owner A), 390 light for all nine, 1440 dark for Settings,
  Team and SMS and WhatsApp, role variants (RO owner on six pages, RA agent on seven, B assistant on five). One headless
  browser at a time, closed after each run (`free -h` before each: 4.9-6.1 GiB available). axe-core (`wcag2a`,
  `wcag2aa`, `wcag21a`, `wcag21aa`, `wcag22aa`, `best-practice`) on every capture plus title, `h1`, text under 12 px,
  uppercase nodes, targets under 24 px, failed requests, DOMContentLoaded / network idle. Compact results (no page text,
  no e-mail): [crm-web--batch-6-settings-agency-team-and-channels.axe.json](crm-web--batch-6-settings-agency-team-and-channels.axe.json)
  (`captures`; `captures_earlier_run` keeps nine captures of an interrupted first pass at 13:00-13:10, in Vietnamese).
  Key shots: `../shots/crm-web/b6-*.webp` (28 files from this pass, all under 135 KB; the `b6-*` files dated 13:08-13:10
  are from the first pass and are cited only where marked). E-mail addresses, Twilio SIDs, webhook tokens and one
  personal member handle were replaced in the DOM before each shot.
- **Code:** AA-Partner `origin/main` `55eff7f8` (exported with `git archive` to the scratchpad; the local checkout is
  `af2f652c`). Paths are relative to `apps/AA-Partner/web/`.
- **Builds on** the first pass ([../../audit/crm-portal.md](../../audit/crm-portal.md) F9 "Settings is 14 single-link
  cards in one 620 px column", F10 forms), the README plan ([../../README.md](../../README.md) §5: M4, M7, M11, Q13), the
  system inventory ([../system/inventory.md](../system/inventory.md) K2 `FactList`, K5 `PageHeader`/`Section`) and the
  earlier CRM batches (batch 1 X-1 and batch 5 X-1, silent read failures). Already filed and not argued again:
  **[AA-1199]** Q4 nav group contrast, Q6 tab title, Q11 uppercase buttons/badges, Q15 fonts CSP; **[AA-1200]** Q10 copy
  (the settings intro is already fixed live: "Everything about your agency account, grouped."); **[AA-1201]** type and
  spacing tokens, lint, axe in CI.

## axe summary (by rule and impact)

| Capture | Violations |
|---|---|
| Every page, 1440 light and dark, every role | `color-contrast` serious 4-6 nodes, all in the shell: sidebar group titles CRM / Money / Grow / Apps **[AA-1199 Q4]** and the agency card role line "Owner · Test agency" 11 px `#8A929D` on `#2A333E` 4.06:1 (4.49:1 dark). No page-body contrast failure in this batch. |
| `/settings/saved-replies` (owner A, owner RO, 1440 and 390) | + **`select-name` critical 1**: the owner's "Mine / Agency" scope select has no name. Its label is a literal `&nbsp;` (`components/mail/SavedReplies.tsx:96-103`), so a screen reader announces an unnamed combobox. **New.** |
| `/settings/team` (owner A, RO, light and dark) | + `empty-table-header` minor 1: the actions column has `header: ""` (`components/team/TeamAdmin.tsx:114-115`; same pattern as batch 5 Suppliers). |
| Every 390 capture | none except the Saved replies `select-name` (the sidebar is off-canvas) |

Measured, not flagged by these tags: every tab is titled "Adventure Asia Partner" **[AA-1199 Q6]**; the Google Fonts CSP
error on every load **[AA-1199 Q15]**; text under 12 px: Import 27 nodes at 1440 and 102 at 390 (history rows become
cards with 11 px uppercase labels, README M4), Team 23 / 43 **[AA-1201]**; targets under 24 px high: every settings
link on the index (19 px, 21-23 per page; WCAG 2.5.8 passes on spacing, but the list reads as body text), the
Connections "Open setup →" / "Help" pairs (20 px). The "← Settings" back link on all eight sub-pages is a grid child
and stretches to the container: it is **900 x 20 px**, so a click anywhere on the empty line to its right leaves the
page (`app/(crm)/settings/team/page.tsx:20`, same in every sub-page). No horizontal page overflow on any capture;
DOMContentLoaded 0.6-2.3 s (Team 3.9 s on the first, cold load).

## Batch-wide findings (new evidence)

### X-1. Missing copy keys render as blank text (high, S)
- Mailbox "Who sends what" shows 13 rows; 5 have no name and one has no channel: the API returns the paths
  `studio_invitation`, `client_text_message`, `messaging_test`, `messaging_disconnected`, `task_digest` and the channel
  `agency_twilio`, but `lib/i18n.ts:1782-1789` only has the eight older paths and two channels. Shot:
  b6-mailbox-1440-light-full (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-mailbox-1440-light-full.webp`) (bottom panel, rows 8 and 10-13).
- Root cause: `t()` returns `undefined` for an unknown key (`lib/i18n.ts:5764-5766`), and six components build keys at
  run time behind a cast that switches the type check off: `const tr = (key: string) => t(lang, key as MessageKey)`
  (`MailboxSettings.tsx:57`, `SavedReplies.tsx:28`, `MessageTemplates.tsx:192`, `ChannelsSettings.tsx:40`,
  `ConnectionsView.tsx:16`, `ImportWizard.tsx:43`). Every new enum value the API adds lands on screen as nothing.
- Do: typed maps per enum (`Record<SenderPath, MessageKey>`) so a new value fails `tsc`; a unit test that loads the
  API's enum list (OpenAPI) and checks every value has an EN and VI message; a visible fallback ("Other notice") instead
  of `undefined`. Not filed.

### X-2. Read failures on settings pages look like real states (high, S)
New instances of batch 1 / batch 5 X-1, all server-side, all from the code:
- Mailbox: a failed `mail/senders` read renders an empty "Who sends what" panel (`app/(crm)/settings/mailbox/page.tsx:50`
  passes `[]`); a failed `mailbox/ingest-address` read says "The forward-in domain is not configured on this server."
  (`page.tsx:49` → `MailboxSettings.tsx:257-258`, `lib/i18n.ts:1779`), which sends the owner to AA support for a
  configuration problem that does not exist.
- Team: a failed `team/reassign-queue` read says "Nothing to reassign." (`team/page.tsx:51` → `TeamAdmin.tsx:249-250`),
  the one place an owner checks after removing someone.
- Import: a failed `client-imports` read says the agency has never imported (`import/page.tsx:30` passes `[]`).
- Do: each section read returns `{ data } | { error }` and the section renders the kit `ErrorState` with Retry. The
  Forms page already does this for its pipeline settings (`FormsAdmin.tsx:333-339`, AA-1096): copy that pattern.

### X-3. Destructive actions without confirm or undo (high, S)
| Action | Guard today | Source |
|---|---|---|
| Mailbox "Disconnect" (stops client mail) | none, one click | `MailboxSettings.tsx:155-157`, `:99-101` |
| Message template "Delete" | none | `MessageTemplates.tsx:255` |
| Saved reply "Delete" | none | `SavedReplies.tsx:57` |
| Team invitation "Revoke" | none | `TeamAdmin.tsx:216` |
| Team role select (owner to assistant) | fires a PATCH on change, no confirm | `TeamAdmin.tsx:86-91` |
| Inquiry form "Turn off" (public form stops) | none | `FormsAdmin.tsx:174` |
| Team "Remove" | browser `window.confirm` **[README M11]** | `TeamAdmin.tsx:125` |
| SMS and WhatsApp "Disconnect" | kit `ConfirmModal` (the model to copy) | `ChannelsSettings.tsx:282,325-333` |

Do: kit `ConfirmModal` naming the consequence for irreversible actions (disconnect, remove, revoke, delete); a kit
Undo toast for reversible ones (turn off, role change). One rule in the kit lint: a `variant="danger"` button needs a
confirm. Not filed (M11 covers only the `confirm()` calls).

### X-4. One settings page, three role patterns; agents and assistants open empty pages (medium, S)
- On the index the assistant sees "Only the owner changes payment settings." and "Only the agency owner changes
  pricing settings." **as underlined links** to pages they cannot use (`app/(crm)/settings/page.tsx:106-113`), next to
  a muted span for Import (`:66`) and a plain paragraph for Add-ons and Access log (`:156`, `:177`). Shot:
  b6-settings-assistant-1440-light-full (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-settings-assistant-1440-light-full.webp`) (Payments panel).
- "Who manages the team" (agent, assistant) opens a page whose only content is one sentence (21 words):
  b6-team-agent-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-team-agent-1440-light.webp`). The assistant's SMS and WhatsApp page is
  one status panel: b6-channels-assistant-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-channels-assistant-1440-light.webp`).
- Do: the README "UI by role" rule: hide what a role never uses, show the rest disabled with a lock icon and the reason,
  in one kit component (`OwnerOnly`); "Who manages the team" shows the owners' names and how to reach them. Not filed.

### X-5. Every form builds its own inputs (medium, M; new evidence for README M7)
- Five components declare the same local `field` style object and use raw `<input>` / `<select>` / `<textarea>`:
  `TeamAdmin.tsx:20`, `MailboxSettings.tsx:25`, `SavedReplies.tsx:14`, `MessageTemplates.tsx:131`, `FormsAdmin.tsx:37`.
  Only `ChannelsSettings.tsx`, `ConnectionsView.tsx` and `ImportWizard.tsx` use the kit `Field` / `Input` / `Select`.
  Visible result: 12.5 px labels without the kit's required marker and hint layout on Mailbox, Saved replies, Templates
  and Forms, kit labels on Channels and Connections (compare
  b6-mailbox-smtp-open-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-mailbox-smtp-open-1440-light.webp`) with
  b6-channels-1440-light-full (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-channels-1440-light-full.webp`)).
- Each sub-page also sets its own width (820 / 900 / 980 px: `mailbox/page.tsx:39`, `forms/page.tsx:40`,
  `team/page.tsx:45`) and hand-builds the back link, so the content edge moves between sibling pages **[K5]**.
- Status is shown three ways: kit `Badge` (Channels, Connections, Team), red text (Mailbox "Disconnected — …",
  `MailboxSettings.tsx:118-123`), and a word in a definition list (Settings index). Feedback is shown four ways: a line
  above all panels (Mailbox, Saved replies, Templates), a line between panels (Team, Channels), inline under the form
  (Forms, Connections) and a red line under the button (Import).

### X-6. Settings information architecture (medium, M; first pass F9 still open)
- The index is still 15 single-column panels, 820 px wide, 2,251 px tall at 1440, the right 380 px empty
  (b6-settings-1440-light-full (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-settings-1440-light-full.webp`); `settings/page.tsx:37`).
- Things live in the wrong or in two places: pipeline settings (timezone, Stage 2 auto-send, call windows) sit at the
  bottom of Inquiry forms (`forms/page.tsx:57`); the privacy notice link is set on Connections and again per form
  (`ConnectionsView.tsx:78-87`, `FormsAdmin.tsx:273-287`); mail history import sits on Mailbox while client import is
  its own page; Saved replies and Message templates are two libraries of reusable text with different editors; the
  "Language and dates" panel repeats the header language select; Connections lists Mailbox and SMS and WhatsApp but
  the index links them again under "Mailbox".
- Do: see the index redesign below. Not filed beyond F9.

### X-7. Policy values written into code and copy (medium, S)
Agency-facing limits that the standing rule says belong in admin settings: call-slot duration 10-240 min, horizon
1-60 days, 21 windows (`lib/intakeForms.ts:217`, `FormsAdmin.tsx:410,414`); invitation link "works once for 7 days"
(`lib/i18n.ts:926`); client import 5 MB (`lib/onboarding.ts:136-141`, copy "up to 5 MB"); mail import "25 MB at most
per file, up to 20,000 messages" (Mailbox shot). The form quota is done right: read from the API and labelled as set by
AA (`FormsAdmin.tsx:137-147`). Do: serve these from the platform settings registry with the copy filled from the value.

### X-8. Plurals and counts (low, S)
"1 messages are waiting for this mailbox." (`MailboxSettings.tsx:137` uses `fmt`, not the existing `plural()` at
`lib/i18n.ts:5776`); "2 starter template(s) are not in your library yet." (`lib/i18n.ts:2616`); "Plan: Core · 7 of 3
seats used" with no word on what being over the plan means (Team below). Do: `plural()` everywhere a count is shown; a
copy lint for `(s)`.

## Pages

Scores 1-5 (5 best). "n/a" where the page has no such element.

| Page | Hier. | Density | IA | Forms | Tables | States | A11y | Resp. | Copy | Kit | Mean |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `/settings` | 2 | 2 | 2 | 3 | n/a | 3 | 3 | 4 | 3 | 2 | 2.7 |
| `/settings/team` | 3 | 3 | 3 | 2 | 3 | 2 | 3 | 3 | 2 | 3 | 2.7 |
| `/settings/mailbox` | 2 | 2 | 3 | 2 | n/a | 2 | 3 | 4 | 2 | 2 | 2.4 |
| `/settings/saved-replies` | 3 | 3 | 2 | 2 | n/a | 3 | 2 | 4 | 3 | 2 | 2.7 |
| `/settings/templates` | 2 | 1 | 2 | 3 | n/a | 3 | 3 | 4 | 3 | 2 | 2.6 |
| `/settings/channels` | 3 | 2 | 3 | 4 | n/a | 3 | 4 | 4 | 3 | 4 | 3.3 |
| `/settings/forms` | 3 | 2 | 2 | 2 | n/a | 3 | 3 | 4 | 3 | 2 | 2.7 |
| `/settings/connections` | 4 | 4 | 3 | 4 | n/a | 3 | 4 | 4 | 4 | 4 | 3.7 |
| `/settings/import` | 3 | 3 | 3 | 3 | 2 | 2 | 3 | 3 | 3 | 3 | 2.8 |

### 1. `/settings` (index; owner, agent, assistant)

Shots: 1440 light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-settings-1440-light-full.webp`),
390 light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-settings-390-light-full.webp`),
1440 dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-settings-1440-dark-full.webp`),
assistant (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-settings-assistant-1440-light-full.webp`). Code: `app/(crm)/settings/page.tsx`.

Top issues:
1. 15 stacked panels of one to four links each, one 820 px column, 2,251 px tall; the right third of the screen empty
   (`page.tsx:37`; first pass F9, still open). Nothing tells the owner what needs attention: the same page shows a red
   "A mailbox is disconnected" banner, yet the Mailbox panel is just a link.
2. Owner-only notices rendered as links for agents and assistants (`page.tsx:106-113`, X-4).
3. "Agency" panel repeats its title as the first label ("AGENCY / Agency Lữ hành Sen Vàng", `page.tsx:39-47`); the
   "Language and dates" panel duplicates the header language select and mixes personal preference into agency settings
   (`:180-193`).
4. Links styled as body text (13-13.5 px, underlined, 19 px high), no icons or descriptions on most entries, no search.
5. One-off markup: raw `fontSize` 13 / 13.5 on 30 elements, a local `dl` **[K2]**, local `Panel` **[K5]**.

Redesign: a two-pane **Settings layout in the kit** (also usable by Booking and CIS). Left: grouped sub-nav that stays
on every settings page (Agency: Profile, Team; Communication: Connections, Mailbox, SMS and WhatsApp, Message library;
Sales: Inquiry forms, Pipeline, Agreements, Payments, Pricing, Cancellation, Proposal lines; Data: Tags, Travel, Data
and privacy, Access log, Import; Me: Language and dates), with owner-only items locked with a reason. Right: the index
becomes "Setup health": one row per connection and required setting with its status badge and one action (Reconnect
Gmail, Add a privacy link, Invite your team), most urgent first. The sub-nav replaces the eight hand-made back links.

### 2. `/settings/team` (owner; others see an owner-only note)

Shots: 1440 light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-team-1440-light.webp`), 1440 dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-team-1440-dark.webp`),
390 light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-team-390-light-full.webp`), agent (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-team-agent-1440-light.webp`).
Code: `app/(crm)/settings/team/page.tsx`, `components/team/TeamAdmin.tsx`, `lib/team.ts`.

Top issues:
1. **The owner cannot tell who a member is.** Seven of eight rows read "Owner 1", "Owner 2 · you", "Agent 1",
   "Assistant 2": a member without an invitation address gets a role-and-number label (`lib/team.ts:68-69`,
   `TeamAdmin.tsx:62-63`); the others show an e-mail local part ("e2e-test-crm-harbour-lights-assistant · Assistant").
   Changing a role or pressing Remove on "Agent 1" is a guess. The member record needs a display name (from the sign-in
   profile) and the masked e-mail.
2. "Plan: Core · 7 of 3 seats used" plus a small amber "Your plan's member limit is reached" under a disabled
   "SEND INVITATION" (`TeamAdmin.tsx:137-139,173-178`): over the plan by four seats, with no explanation of what
   happens, no link to the plan, no "remove someone" hint.
3. Role change fires on select change with no confirm (X-3); Remove uses `window.confirm` **[M11]**; Remove is shown on
   the owner's own row ("Owner 2 · you"); seven red "Remove" pills make the danger action the most visible thing on the
   page.
4. Reassign queue failure reads "Nothing to reassign." (X-2); the queue panel is always shown, even when empty.
5. 8-row table with the full "Columns" chrome **[README Q13]**; at 390 every member is a five-line card **[M4]**;
   success and error messages appear between panels, far from the row acted on (`TeamAdmin.tsx:181-185`).

Redesign: header "Team · 7 members" with a **seat meter** ("7 of 3 seats on Core — 4 over: new invitations are off.
Remove members or ask Adventure Asia to change your plan") and one primary "Invite" button that opens a kit Drawer
(e-mail, role with a one-line description of each role). Members table: name + masked e-mail, role badge, status,
open trips, last sign-in; a kit `RowMenu` per row (Change role, Remove) with `ConfirmModal`, never on your own row.
Pending invitations as a tab or a second small table only when there are any; the reassign queue as a warning band at
the top only when non-empty. Agents and assistants get a read-only list of members and who the owners are.

### 3. `/settings/mailbox` (everyone; agency mailbox owner only)

Shots: 1440 light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-mailbox-1440-light-full.webp`),
SMTP form open (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-mailbox-smtp-open-1440-light.webp`),
390 light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-mailbox-390-light-full.webp`); first pass, OAuth "denied" return:
b6-mailbox-disconnected-oauth-denied-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-mailbox-disconnected-oauth-denied-1440-light.webp`)
(Vietnamese). Code: `app/(crm)/settings/mailbox/page.tsx`, `components/mail/MailboxSettings.tsx`.

Top issues:
1. "Who sends what" has five blank rows and one blank channel (X-1).
2. The disconnected mailbox has no "Reconnect": the card shows the error in red text and the same three buttons as a
   never-connected one, "Connect Gmail" first and gold (`MailboxSettings.tsx:141-149`), while the page banner says
   "Reconnect". Disconnect is one click with no confirm (X-3).
3. "Connect Microsoft 365" disabled with "Not available yet on this server." (`lib/i18n.ts:1749`): server wording, and
   the line sits under all three buttons so it is unclear which one it explains. "1 messages are waiting" (X-8).
4. Results show above all panels (`MailboxSettings.tsx:234-238`): an SMTP save error at the bottom of the page is
   reported off-screen. The OAuth "cancelled" message is red plain text in the same place (first-pass shot).
5. Five unrelated panels on one page (your mailbox, agency mailbox, forward-in, mail history import, sender table);
   the forward-in address has no Copy button although Forms has one for its links; read failures look like
   configuration states (X-2); raw inputs (X-5).

Redesign: one **connection card** per mailbox driven by its state: Not connected → provider choice (Gmail, Microsoft
365, Other / SMTP in a Drawer); Connected → address, last check, "Send test" and a menu with Disconnect (ConfirmModal);
Needs attention → the reason in a warning band with one primary "Reconnect Gmail" and the held-message count. Forward-in
address as a copyable field with the Gmail code next to it. "Who sends what" as a compact kit table (Message, To, Sent
from) with every row named. Mail history import moves to Settings > Import as a fifth source, so Mailbox is only about
connecting.

### 4. `/settings/saved-replies` (everyone)

Shots: 1440 light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-saved-replies-1440-light.webp`),
390 light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-saved-replies-390-light.webp`). Code: `components/mail/SavedReplies.tsx`.

Top issues:
1. **axe critical**: the owner's scope select ("Mine" / "Agency") has no label (`SavedReplies.tsx:96-103`); sighted
   users see two selects under one "Language" label and may read "Mine" as a language.
2. Delete without confirm (X-3); errors show above the list with `role="status"` in red (`:39-43`), not next to the form.
3. The list prints every reply in full; there is no search or language filter, which matters once an agency has 30
   replies (the composer inserts them by title).
4. Same job as Message templates (reusable text in EN or VI), different page, different editor, different fields
   (X-6); raw inputs (X-5).
5. Empty state is one muted sentence (RO: "words=38"); no example or "start from a template" path.

Redesign: merge with templates into a **Message library** (see 5).

### 5. `/settings/templates` (everyone; owner edits)

Shots: 1440 light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-templates-1440-light-full.webp`),
390 light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-templates-390-light-full.webp`). Code: `components/settings/MessageTemplates.tsx`.

Top issues:
1. 2,492 px of raw template bodies: every template printed in full, merge fields shown as `{{traveller_first_name}}`
   and Markdown checkboxes as `- [ ]` (`MessageTemplates.tsx:264`). Four templates already fill three screens; the
   owner cannot scan titles.
2. EN and VI versions of the same template are separate rows with different titles ("Pre-departure checklist" and
   "Danh sách việc cần làm trước khi đi"), so nothing shows that one is the translation of the other.
3. Delete without confirm (X-3); "2 starter template(s)" (X-8).
4. The "New template" form is always open at the bottom; Edit swaps the body for a form inside the list.
5. Merge fields are listed as a help line under the textarea; nothing inserts them or previews the result.

Redesign (with 4): **Message library**, a list-detail page. Left: searchable list with tabs Quick replies / Templates,
a language filter and an "AA starter" badge; each item one line. Right: the selected item rendered as the client sees
it, merge fields filled with sample values and the raw text one toggle away, EN / VI shown as language tabs of one
item. "New" opens a Drawer editor with a merge-field picker and live preview; Delete behind ConfirmModal. The AA
starter offer becomes a dismissible band at the top of the list.

### 6. `/settings/channels` (SMS and WhatsApp; read all, write owner)

Shots: 1440 light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-channels-1440-light-full.webp`),
1440 dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-channels-1440-dark-full.webp`) (no dark-only issue),
390 light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-channels-390-light-full.webp`),
not set up (RO) (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-channels-not-set-up-1440-light.webp`),
assistant (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-channels-assistant-1440-light.webp`). Code: `components/messaging/ChannelsSettings.tsx`.

The best-built page of the batch (kit `Field` / `Input` / `Select`, `Badge`, `ConfirmModal`). Top issues:
1. When connected, the full eight-field "Connect again" form is always open and is the longest panel
   (`ChannelsSettings.tsx:204-248`); with the gold "CONNECT AGAIN" it is the strongest call to action on a page whose
   job is done.
2. "Disconnect" sits inside the Test panel next to "Test" (`:278-285`).
3. Webhook addresses are read-only inputs that select on focus (`:194-199`) with no Copy button; Forms has Copy buttons.
4. On Dev the status says "CONNECTED · WhatsApp: ready · SMS: ready" for the **sandbox** provider, which "sends
   nothing" (the account line says so in small text). Ready should read "Test mode" for the sandbox.
5. A failed test whose check has no message shows the raw check code (`:108`); WhatsApp template names are Twilio's
   snake_case (`deposit_reminder`), acceptable as they are the vendor's names but worth a friendly label.

Redesign: status-first. A header card with the badge, the two channels, last check and last inbound, and actions
"Send test" (opens a small Drawer with number, channel, template) plus a menu (Change connection, Refresh templates,
Disconnect). Webhooks as copyable fields with a "Check incoming" hint. The credential form appears only for first-time
setup, as a three-step stepper (Twilio account → senders → paste webhooks and test), and later behind "Change
connection".

### 7. `/settings/forms` (Inquiry forms; read all, write owner)

Shots: 1440 light, RO owner, 2 forms (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-forms-1440-light-full.webp`),
390 light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-forms-390-light-full.webp`),
agent (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-forms-agent-1440-light-full.webp`). Code: `app/(crm)/settings/forms/page.tsx`,
`components/pipeline/FormsAdmin.tsx`.

Top issues:
1. Five independent Save buttons on a two-form page ("Save websites" and "Save privacy link and owner" per form, "Save
   settings" for the pipeline; first-pass JSON `ro-forms` extras), each with its own message (`FormsAdmin.tsx:240-246,
   301-307, 424-435`): README M7 / first pass F10 in a new place.
2. Every form card is fully expanded (hosted link, embed code, websites, privacy, owner): two forms = 1,856 px; a
   disabled form takes the same space as the live one.
3. Pipeline settings (timezone, Stage 2 auto-send, call windows) live at the bottom of a page named "Inquiry forms"
   (`forms/page.tsx:57`, X-6). The timezone is a free-text input ("A timezone name such as Asia/Ho_Chi_Minh",
   `FormsAdmin.tsx:370-374`): a typo is only caught by the API.
4. "Turn off" a public form is one click (X-3); call-slot limits are hard-coded (X-7).
5. The label wraps both the read-only input and its Copy button (`FormsAdmin.tsx:206-214`); five raw inputs (X-5).

Redesign: a **forms table** (Name, Status, Inquiries last 30 days, New inquiries go to, Websites) with "New form" as the
page's primary action. A row opens a Drawer with two tabs: Share (hosted link and embed code with Copy, a preview of
the form) and Settings (websites, privacy link defaulting to the agency's, owner) with one Save. Turning off asks for
confirmation. Pipeline settings move to their own Settings > Pipeline page with a timezone select and the call windows
as a weekly grid.

### 8. `/settings/connections` (read all, write owner)

Shots: 1440 light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-connections-1440-light-full.webp`),
390 light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-connections-390-light-full.webp`). Code: `components/onboarding/ConnectionsView.tsx`.

The clearest page of the batch. Top issues:
1. Every row ends in the same "Open setup →" whether the connection is connected, disconnected or never set up; the
   disconnected mailbox (REQUIRED) is not sorted first or given a stronger action.
2. "Card payments (Stripe) · DISCONNECTED · BANK TRANSFER IS ON": two badges that read as a contradiction; the owner
   does not know whether clients can pay.
3. The privacy settings (controller details) share the page with connection status; the same privacy link can also be
   set per form (X-6). Uppercase "SAVE" **[AA-1199 Q11]**.
4. "Open setup →" and "Help" are 20 px high text links (axe target metric).

Redesign: make this the **Connections hub** in the settings sub-nav: one card per connection with its state badge and
a state-specific primary action (Reconnect / Connect / Manage), required and broken ones first, Mailbox and SMS and
WhatsApp as its child pages. The controller details move to Data and privacy, with each form showing "Uses the agency
privacy link" and an override.

### 9. `/settings/import` (owner only)

Shots: 1440 light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-import-1440-light-full.webp`),
390 light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-import-390-light-full.webp`),
empty (RO) (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-import-empty-1440-light.webp`); first pass, error placement:
b6-import-preview-error-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-import-preview-error-1440-light.webp`) (Vietnamese; the request
was aborted by the audit, so the text is the generic network error). Code: `app/(crm)/settings/import/page.tsx`,
`components/onboarding/ImportWizard.tsx`.

Top issues:
1. Four ordered phases ("1. Clients" … "4. Notes", "in this order") are presented as free tabs
   (`ImportWizard.tsx:185-192`) with no done / next state, so the owner cannot see that clients are imported and
   relationships are next.
2. Recent imports: 20 identical rows "Dec 1, 2026 · Clients · DONE · 2 · 0": no file name, no time, no who, no invalid
   count, no link to the clients created, no pagination (`ImportWizard.tsx:156-176,316-330`). The column titled "File"
   shows the phase. At 390 this becomes 20 cards and 4,360 px **[M4]**.
3. The "Country of local phone numbers" placeholder "VN" (`:226`) reads as a filled value; it is a free two-letter
   field, not a country select.
4. Raw browser file input ("Choose File / No file chosen", `:210-222`), no drop zone; outcome tiles are a one-off
   (`:341-356`) next to the kit `KpiTile`.
5. A failed history read shows "no imports yet" (X-2); the 5 MB limit is hard-coded (X-7).

Redesign: a **stepper** across the top (Clients → Relationships → Past trips → Notes) with done / next / locked states
and the last import's counts under each step. Inside a step: drop zone with template download, a country select for
local numbers, then Preview as step 2 of the step (counts as kit `KpiTile`s, issues table), Import as the primary
action. History as a paginated table (When, File, Phase, By, Created, Matched, Invalid, Status) with a link to the
created clients; mail history import joins as a fifth source.

## Proposed slices (not filed)

| # | Slice | Where | Size |
|---|---|---|---|
| B6-1 | Typed enum message maps + API-enum coverage test + visible fallback (X-1); add the six missing sender keys now | CRM | S |
| B6-2 | Section reads return error, render `ErrorState` + Retry on Mailbox, Team queue, Import history (X-2) | CRM | S |
| B6-3 | Confirm / Undo for every destructive settings action; lint "danger button needs confirm" (X-3) | Kit + CRM | S |
| B6-4 | Member display names on Team, seat meter with over-plan message, no Remove on own row | CRM + API | M |
| B6-5 | Kit Settings layout (sub-nav, owner-only lock) + Setup health index; back links removed (X-4, X-6) | Kit + CRM | M |
| B6-6 | Saved replies + templates as one Message library with preview (pages 4-5); fix `select-name` now | CRM | M |
| B6-7 | Forms table + Drawer, one Save; Pipeline settings page with timezone select (page 7) | CRM | M |
| B6-8 | Import stepper, history table with file / who / invalid / pagination (page 9) | CRM + API | M |
| B6-9 | Call-slot limits, invite expiry, import sizes from platform settings (X-7); `plural()` sweep (X-8) | CRM + CIS settings | S |
