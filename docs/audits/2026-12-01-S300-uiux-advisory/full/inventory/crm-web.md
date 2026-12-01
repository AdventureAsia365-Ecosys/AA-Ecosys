# Route inventory: AA-Partner CRM web (agency CRM + AA staff console)

- App: `apps/AA-Partner/web` (Next.js), route groups `app/(crm)/**` (agency CRM) and `app/staff/**` (AA staff console),
  plus the agency entry pages that sit outside the shell (`/select-agency`, `/join/*`, `/signed-out`, `/plan-ended`).
- Host (Dev): `https://portal.lumiguides.it.com` (the agency host; `/crm*` goes to the API, every other path to this web;
  `docs/ecosystem-architecture.md:64`). The staff console is `/staff/*` on the same host.
- Source read: local checkout `af2f652c` of `main`; `origin/main` is `21371d1f` (2026-12-01) and differs only by one new
  page, `web/app/plan-ended/page.tsx` (AA-1189 D6, commit `b6f7ccda`), included below. 59 page files under
  `(crm)` + `staff` on both.
- Out of scope here (other inventories): the Content studio `(studio)/portal/**`, `(studio)/portal-access/*`,
  `(studio)/legal/*`; the Academy `academy/**`, `verify/[code]`; the client-host pages `c/*`, `trip/[tourId]`;
  `health`, `kit-gallery` (CI visual job only).

## Roles

| Role | Where it comes from | Sign-in for the audit |
|---|---|---|
| `owner`, `agent`, `assistant` (agency) | `crm.member` role; `web/lib/nav.ts:11` (`Role`), `nav.ts:43-44` (`ALL`, `NO_ASSISTANT`). Sidebar hiding is a convenience; the API enforces the matrix (`nav.ts:6-7`) | `tools/uat/lib/crm-signin.cjs` identities `A` = owner, `B` = assistant (synthetic agency "Lữ hành Sen Vàng"), `RO` = owner, `RA` = agent (rehearsal agency) |
| `crm-ops`, `crm-support` (AA staff, WORKFORCE client `crm-staff`) | `web/lib/staffSession.ts:44` (`STAFF_GROUPS`); `crm-platform-admin` exists in Cognito (`docs/ecosystem-architecture.md:451`) but no console page checks it | `tools/uat/lib/signin.cjs:77` `crm-staff` = `e2e-crm-staff@e2e-mail…` (groups crm-ops + crm-support), `crmStaffLogin` (`signin.cjs:141`) |
| Public / any session | No role: invitation landing, signed-out pages | none, or the session of `A` for `/join/accept` |

Role notation below: **All** = owner, agent, assistant. **O+A** = owner and agent (assistant gets the kit
"not available for your role" state). **O** = owner only page. "read all / write O" = every role opens the page, only
the owner's controls are live (others see a read-only view or an "owner only" note).

## First-pass coverage

The first pass (`../../audit/crm-portal.md`, shots `../../shots/crm-portal/`) loaded 6 CRM pages: Home, Pipeline, trip
workspace, proposal builder, Clients, Settings index (`crm-home`, `crm-pipeline`, `crm-trip`, `crm-proposal`,
`crm-clients`, `crm-settings`). The staff console was **not** checked (`../../README.md:30`). Every other route below
is new ground. Cross-cutting kit findings already filed (do not repeat without new evidence): AA-1199 (kit
accessibility Q3-Q8, Q11, Q14, Q15: gold text, nav group labels, focus ring, page title / H1 / skip link, loading and
error routes, uppercase badges), AA-1200 (copy Q9/Q10, issue IDs in Jobs, planner search), AA-1201 (type/spacing
tokens, lint, axe and Web Vitals in CI).

## Batches (8 batches, 64 routes)

### Batch 1: Entry, home and help (11)

| Route | File | Purpose | Roles |
|---|---|---|---|
| `/` | `app/(crm)/page.tsx` | CRM Home: "today" agenda tiles, KPI tiles, "Needs you", getting-started checklist. With `WEB_CONTENT_HOME=true` the bare host 307s to `/portal/dashboard` (`web/proxy.ts:198`) | All |
| `/home` | `app/(crm)/home/page.tsx` | Same Home at its own path (sidebar Home, app switcher, studio "Open CRM") | All |
| `/onboarding` | `app/(crm)/onboarding/page.tsx` | Getting started: full checklist, shared-responsibility acknowledgement, links to Connections / Import / Help | read all / write O (`onboarding/page.tsx:26`) |
| `/help` | `app/(crm)/help/page.tsx` | Help & what's new: guides per onboarding step, What's new feed, Preview panel (preview agencies only), help topics, data and sub-processor links | All |
| `/legal/terms` | `app/(crm)/legal/terms/page.tsx` | CRM terms of use (draft), section "AI-generated content" | All |
| `/[section]` | `app/(crm)/[section]/page.tsx` | Empty-state fallback for a not-yet-built nav section; every section with an `empty` entry now has its own page, so in practice it answers 404 for unknown keys and the "not available for your role" state (`[section]/page.tsx:14-22`) | All (404 / forbidden states only) |
| `/select-agency` | `app/select-agency/page.tsx` | Agency chooser for people in more than one agency (auto-picks a single active one unless `?manual`) | Any signed-in member |
| `/join/invite` | `app/join/invite/page.tsx` | Public invitation landing: Open invitation, address, one-time temporary password, Continue to sign in | Public (invitation link) |
| `/join/accept` | `app/join/accept/page.tsx` | After sign-in: accept the invitation (binds the membership) | Signed-in invitee |
| `/signed-out` | `app/signed-out/page.tsx` | After sign-out or failed / unconfigured sign-in (`?reason=failed|unavailable`) | Public |
| `/plan-ended` | `app/plan-ended/page.tsx` (origin/main only) | "Your CRM plan has ended": renewal message, owner add-on request / export / offboarding, calendar disconnect, switch agency. Check it is deployed before auditing | All (owner sees the owner blocks) |

### Batch 2: Pipeline, trip workspace and daily work (7)

| Route | File | Purpose | Roles |
|---|---|---|---|
| `/pipeline` | `app/(crm)/pipeline/page.tsx` | Pipeline board; filters are links (`?waiting_on=…&owner=me`); no margin / e-mail / phone on cards | All |
| `/pipeline/[tripId]` | `app/(crm)/pipeline/[tripId]/page.tsx` | Trip workspace: header, party (reveal audited), tasks, notes, inquiry answers, documents, Stage 2 traveller info, bookings, money, messages, AI drafts, activity | All; owner-only controls (`[tripId]/page.tsx:129,169`) |
| `/pipeline/[tripId]/proposal/[proposalId]` | `app/(crm)/pipeline/[tripId]/proposal/[proposalId]/page.tsx` | Day-list proposal builder with map, terms version, supplier / catalogue drawer | All; net and margin O+A |
| `/pipeline/[tripId]/proposal/[proposalId]/text` | `app/(crm)/pipeline/[tripId]/proposal/[proposalId]/text/page.tsx` | Text (e-mail) proposal of one version with the template library | All |
| `/tasks` | `app/(crm)/tasks/page.tsx` | My tasks / team / done last 7 days, assign menu | All |
| `/inbox` | `app/(crm)/inbox/page.tsx` | Unmatched mail conversations ("Link to client") and SMS / WhatsApp from clients with no open trip | All |
| `/calendar` | `app/(crm)/calendar/page.tsx` | Month agenda (departures, returns, due dates, deadlines, tasks, calls), kind filter `?kinds=`, private ICS feed card; owner sees team feeds | All; team feeds O (`calendar/page.tsx:78-79`) |

### Batch 3: Clients and travel operations (6)

| Route | File | Purpose | Roles |
|---|---|---|---|
| `/clients` | `app/(crm)/clients/page.tsx` | Client directory (display names only), exact blind-index search via POST, add client form | All |
| `/clients/[travelerId]` | `app/(crm)/clients/[travelerId]/page.tsx` | Client profile: masked identity / contact / health fields with audited Reveal + reason | All |
| `/clients/duplicates` | `app/(crm)/clients/duplicates/page.tsx` | Possible duplicate pairs and merge | read all / merge O (`duplicates/page.tsx:30`) |
| `/travelling` | `app/(crm)/travelling/page.tsx` | Travelling now: trips in a window grouped by region, day plan place, AA incident flags, "Reach travellers here" | All |
| `/departures` | `app/(crm)/departures/page.tsx` | AA departure roster list (dates, state from Booking, trips, pax, Stage 3 completeness) | All |
| `/departures/[ref]` | `app/(crm)/departures/[ref]/page.tsx` | One departure: roster, merged manifest; group costs and P&L | All; costs / P&L O+A |

### Batch 4: Money (6)

| Route | File | Purpose | Roles |
|---|---|---|---|
| `/payments` | `app/(crm)/payments/page.tsx` | Receivables: invoices by due date, status tabs, overdue flags, refund requests | All |
| `/bookings` | `app/(crm)/bookings/page.tsx` | Booking lines across trips with status filter; totals / cost / margin from the API by role | All; totals O+A |
| `/aa-bookings` | `app/(crm)/aa-bookings/page.tsx` | Bookings with AA: AA holds / bookings, AA invoices to the agency, billing status banner | O+A (`aa-bookings/page.tsx:28-32`) |
| `/aa-tariff` | `app/(crm)/aa-tariff/page.tsx` | AA prices: agency's B2B tariff per tour / season / group size, currency select, CSV, Print | O+A (`aa-tariff/page.tsx:72-74`) |
| `/commissions` | `app/(crm)/commissions/page.tsx` | Supplier commissions owed to the agency, expected vs received, follow-up actions | O+A (`commissions/page.tsx:27-31`) |
| `/partners` | `app/(crm)/partners/page.tsx` | Sales partners, their terms and links, partner commissions (`?status=`) | names All; terms O+A; manage O (`partners/page.tsx:29-30`) |

### Batch 5: Grow (6)

| Route | File | Purpose | Roles |
|---|---|---|---|
| `/reports` | `app/(crm)/reports/page.tsx` | Period KPIs vs last year, funnel, stalled trips, lost reasons, sources, revenue / margin by month, CSV per section (419 lines, the largest page) | All; money O+A |
| `/marketing` | `app/(crm)/marketing/page.tsx` | "Ready to travel again" list with reasons and consent, campaigns and editor | O+A (`marketing/page.tsx:44-48`) |
| `/suppliers` | `app/(crm)/suppliers/page.tsx` | AA (pinned) and the agency's own suppliers, contact behind reveal | All |
| `/services` | `app/(crm)/services/page.tsx` | Agency service catalogue (flights, insurance, visas, transfers, fees) for the builder | read all; supplier cost and edit O+A |
| `/library` | `app/(crm)/library/page.tsx` | Picker of ready-made texts and steps (templates, workflow library, inclusions, studio pieces when the person has the studio) | All |
| `/automations` | `app/(crm)/automations/page.tsx` | Workflow rules and the AA library; templates and editor for the owner | read all / edit O (`automations/page.tsx:24`) |

### Batch 6: Settings, agency, team and channels (9)

| Route | File | Purpose | Roles |
|---|---|---|---|
| `/settings` | `app/(crm)/settings/page.tsx` | Settings index: agency and role, language and dates, links to every sub-page (owner-only links swap to notes for others) | All |
| `/settings/team` | `app/(crm)/settings/team/page.tsx` | Team & roles: members, invitations, plan, reassign queue | O (`team/page.tsx:24`) |
| `/settings/mailbox` | `app/(crm)/settings/mailbox/page.tsx` | My mailbox, agency mailbox (owner), forward-in address, sender table, OAuth return `?code&state` | All; agency mailbox O |
| `/settings/saved-replies` | `app/(crm)/settings/saved-replies/page.tsx` | Saved replies | All |
| `/settings/templates` | `app/(crm)/settings/templates/page.tsx` | Message template library and AA starters | All |
| `/settings/channels` | `app/(crm)/settings/channels/page.tsx` | SMS and WhatsApp on the agency's Twilio: connection, webhooks, test, approved templates | read all / write O |
| `/settings/forms` | `app/(crm)/settings/forms/page.tsx` | Inquiry forms, hosted link, iframe embed, allowed sites; pipeline settings | read all / write O (`forms/page.tsx:37`) |
| `/settings/connections` | `app/(crm)/settings/connections/page.tsx` | Connections and privacy: status of every BYO connection, controller settings | read all / write O (`connections/page.tsx:30`) |
| `/settings/import` | `app/(crm)/settings/import/page.tsx` | Phased CSV client import with dry run | O (`import/page.tsx:19`) |

### Batch 7: Settings, commercial, data and AI (12)

| Route | File | Purpose | Roles |
|---|---|---|---|
| `/settings/agreements` | `app/(crm)/settings/agreements/page.tsx` | Booking terms, traveller waiver, insurance declination versions | read all / publish O (`agreements/page.tsx:31`) |
| `/settings/payments` | `app/(crm)/settings/payments/page.tsx` | Base currency, validation level, FX, invoice settings, payment method, retail markup, schedule template, VNPay gateway, "Book now" | O (`payments/page.tsx:45`) |
| `/settings/pricing` | `app/(crm)/settings/pricing/page.tsx` | Age bands, staff discount limit, retail price rules | O (`pricing/page.tsx:25`) |
| `/settings/cancellation` | `app/(crm)/settings/cancellation/page.tsx` | Cancellation charge table by days before departure, versions | read all / write O (`cancellation/page.tsx:27-29`) |
| `/settings/inclusions` | `app/(crm)/settings/inclusions/page.tsx` | Proposal lines: Included / Not included library | read all / write O+A (`inclusions/page.tsx:24`) |
| `/settings/tags` | `app/(crm)/settings/tags/page.tsx` | Trip and client tags with counts, system tags | read all / manage O (`tags/page.tsx:27`) |
| `/settings/travel` | `app/(crm)/settings/travel/page.tsx` | Passport validity rule, visa guidance per country | read all / write O (`travel/page.tsx:25`) |
| `/settings/add-ons` | `app/(crm)/settings/add-ons/page.tsx` | Agency add-ons and request (Trip planner / CRM) | O (`add-ons/page.tsx:23`) |
| `/settings/add-ons/trip-planner` | `app/(crm)/settings/add-ons/trip-planner/page.tsx` | TripPlanner module: address, domains, lead route, theme, locale, leads, usage, webhook key | O+A; write O (`trip-planner/page.tsx:42,52`) |
| `/settings/ai` | `app/(crm)/settings/ai/page.tsx` | AI drafts on/off, monthly budget and use with 75/90/100 % alerts, writing voices | read all / write O |
| `/settings/data` | `app/(crm)/settings/data/page.tsx` | Retention, trash, legal holds, archive, lifecycle runs, exports, data-request log, AA support access, leave AA Partner | rules All; rest O (`data/page.tsx:37`) |
| `/settings/access-log` | `app/(crm)/settings/access-log/page.tsx` | Access log, 12 months, filters in URL, download | O (`access-log/page.tsx:28`) |

### Batch 8: AA staff console (7)

| Route | File | Purpose | Roles |
|---|---|---|---|
| `/staff` | `app/staff/(console)/page.tsx` | Redirect to the first section the groups open (`homeFor`, `web/lib/staffConsole.ts:375`) | crm-ops, crm-support |
| `/staff/ops` | `app/staff/(console)/ops/page.tsx` | S-02 ops release board and agencies' extra-night requests | crm-ops (`ops/page.tsx:20`) |
| `/staff/ops/[tenantId]/[tripId]` | `app/staff/(console)/ops/[tenantId]/[tripId]/page.tsx` | One ops release for AA ground ops; each render counts a view and writes the agency's access log (OpenStep for cross-origin navigation) | crm-ops (`[tripId]/page.tsx:43`) |
| `/staff/support` | `app/staff/(console)/support/page.tsx` | S-04 start: agencies allowing support now + start session with ticket (crm-support); emergency break-glass with reason, ticket, 15-60 min (crm-ops) | crm-support, crm-ops (`support/page.tsx:20,23`) |
| `/staff/support/[tenantId]` | `app/staff/(console)/support/[tenantId]/page.tsx` | One agency in a live support / emergency session: banner, End session, overview, trips read-only | crm-support / crm-ops in a live session |
| `/staff/support/[tenantId]/trips/[tripId]` | `app/staff/(console)/support/[tenantId]/trips/[tripId]/page.tsx` | One trip in the session: stage, dates, party size, history; names only with owner's "show identity" | crm-support / crm-ops in a live session |
| `/staff/signed-out` | `app/staff/signed-out/page.tsx` | After staff sign-out or failed / unavailable / no-group sign-in | Public |

## Audit notes per batch

- Dynamic routes need real Dev ids: take `tripId` / `proposalId` from the first card on `/pipeline` (the first pass used
  one, see `../../shots/crm-portal/crm-trip-1440-light.png`), `travelerId` from `/clients`, `ref` from `/departures`,
  `tenantId` / `tripId` for staff from the `/staff/ops` board.
- Batch 8 writes: every ops-release render increments `view_count` and writes the agency's access log; starting a support
  or emergency session is a write (stop at the confirm step). Opening `/staff/support/[tenantId]` without a live session
  reads nothing more and shows why it ended, which is itself a state worth auditing.
- Role states to capture: owner (`A`) for the full page, assistant (`B`) for the O+A and O pages (the
  "not available for your role" / "owner only" states), agent (`RA`) for the read-only-for-agent views
  (`/settings/add-ons/trip-planner`, `/settings/inclusions`, `/services`).
- Do not submit: add client, invitation accept, import, merge, publish terms, mailbox connect, any Save in settings,
  campaign send, Reveal (each Reveal writes an audit row with a reason).
