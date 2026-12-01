# Route inventory: public sites (S300 full UI/UX audit)

Scope: the two no-login hosts.

- TripPlanner web: `apps/AA-TripPlanner-Web/frontend` (head `4167bcf`), host <https://tripplanner.lumiguides.it.com>
  (Next.js 16 App Router on ECS behind CloudFront).
- Commercial site: `apps/AA-Website` (head `6ec225d`), host <https://partners.lumiguides.it.com> (static S3 + CloudFront).

Built 2026-12-01 from the page files (`find app -name page.tsx`, `not-found.tsx`, `error.tsx`) and a live HTTP probe
of each route (status codes below). Nobody signs in on either host: every route is open to an anonymous visitor.

## Roles

| Role | Who | Where |
|---|---|---|
| Traveller (AA demo) | Anonymous visitor of the AA-hosted demo planner (tenant `aa-tripplanner`, kind `demo`) | TripPlanner routes without a slug |
| Traveller (agency) | Anonymous visitor of a served agency tenant (TripPlanner add-on on, not suspended), on `/{slug}/…` or on the agency's own domain (proxy rewrite, `frontend/proxy.ts:60-75`, `lib/tenantHost.ts`) | TripPlanner `app/[tenant]/**` |
| Agency prospect | Anonymous visitor of the commercial site (B2B audience, `apps/AA-Website/CONTEXT.md`) | partners host |

## Notes before the audit

- **`/preview` is not a route.** It answers 404 live. "Preview" on TripPlanner is the site mode (TL-24,
  `frontend/lib/siteMode.ts:1-6`): every deployment without `SITE_INDEXING=on` is noindex and shows a "Preview site"
  line in the footer. Audit that footer line on every TripPlanner page instead.
- The bare `/{slug}` redirects (307) to `/{slug}/plan` (`app/[tenant]/page.tsx`); `/aa-tripplanner/privacy` and
  `/aa-tripplanner/terms` redirect (307) to AA's `/privacy` and `/terms` (the demo tenant keeps AA's pages,
  `app/[tenant]/privacy/page.tsx`, `app/[tenant]/terms/page.tsx`).
- Live sitemap (`/sitemap.xml`): 15 destination pages and 844 tour pages, so the catalog routes are sampled, not
  walked one by one.
- Known served agency slugs on Dev (from earlier audits/rehearsals): `pilot-rehearsal-01` (plan, privacy, terms,
  plan/shared all 200; tour `china-adventure-beijing-to-hong-kong-20-days-china-35784e28` 200) and
  `audit-atlas-hearth` (plan 200), a second brand for the brand-token check.
- The commercial site is **one HTML page** (`site/index.html`, 598 lines) plus `site/404.html`. Its six sections are
  audited as separate units (anchors `#top`, `#products`, `#how`, `#pricing`, `#founding`, `#contact`,
  `site/index.html:54,255,400,438,540,565`); the footer is `site/index.html:591`.
- Writes to avoid: on `/plan` the "Send to an advisor" path is a demo notice on the AA demo (`POST
  /trip/{id}/send-to-advisor` answers 410), but on an **agency** planner the lead form posts a real lead to the
  agency's CRM: stop at the confirm step. Adding stops to a trip writes a `tripplanner.trip_drafts` row (guest
  session data, the planner's normal use); keep it to one or two trips. Sharing is client-side (the trip is in the
  URL fragment, `lib/shareTrip.ts:3`).
- Already in the first pass (`../../audit/tripplanner-and-site.md`): TP home, `/destinations`, `/destinations/vietnam`,
  one tour page, `/plan` with and without a tour, a 404, the site page + 404. The full pass adds the routes the first
  pass did not open: `/plan/shared`, `/privacy`, `/terms`, the error and 410 states, the whole agency tenant set, a
  second brand, and the site section by section (incl. the products tabs and pricing calculator states).

## Distinct routes (18 route files + 1 proxy state)

| # | Route | File | Purpose | Live status |
|---|---|---|---|---|
| 1 | `/` | `app/page.tsx` | Search-first home: photo hero, search card, ways in, featured tours, destinations, how it works, CTA band | 200 |
| 2 | `/destinations` | `app/destinations/page.tsx` | Every country with tours, as photo / no-photo tiles | 200 |
| 3 | `/destinations/[country]` | `app/destinations/[country]/page.tsx` (+ `error.tsx`) | Country page: hero, tours (carousel > 3 else grid), places map + list, CTA, photo ribbon | 200 (`vietnam`) |
| 4 | `/tours/[slug]` | `app/tours/[slug]/page.tsx` (+ `error.tsx`) | Tour page (PDP): gallery, facts, highlights, day-by-day, where you go, included, "Make it yours" card / mobile sticky bar, from-price only from Booking | 200; old slug 308; retired 410 (`proxy.ts`, AA-986) |
| 5 | `/plan` | `app/plan/page.tsx`, `app/plan/layout.tsx` | Map planner; intents `?country=&days=&travellers=` (route finder) and `?tour=&source=[&ask=1]` (tour route pinned) | 200 (202 WAF challenge first) |
| 6 | `/plan/shared#v=1&s=…` | `app/plan/shared/page.tsx` | Read-only share / print view of a trip | 200 |
| 7 | `/privacy` | `app/privacy/page.tsx` | Draft privacy notice (noindex) | 200 |
| 8 | `/terms` | `app/terms/page.tsx` | Draft terms of use incl. "Use of AI" | 200 |
| 9 | any unknown path | `app/not-found.tsx` → `components/site/AaNotFound.tsx` | AA 404 | 404 |
| 10 | `/{slug}` | `app/[tenant]/page.tsx` | Redirect to the agency planner | 307 |
| 11 | `/{slug}/plan` | `app/[tenant]/plan/page.tsx`, `layout.tsx` | Agency-branded planner (brand tokens through kit `ui/core/brandTheme.ts`), lead form, optional "Powered by" badge | 200 |
| 12 | `/{slug}/plan/shared#…` | `app/[tenant]/plan/shared/page.tsx` | Agency-branded share view | 200 |
| 13 | `/{slug}/tours/{tour}` | `app/[tenant]/tours/[tour]/page.tsx` (+ `not-found.tsx`) | Agency tour page: agency text and own from-price, no AA logo or AA price | 200 |
| 14 | `/{slug}/privacy` | `app/[tenant]/privacy/page.tsx` | Agency draft privacy notice | 200 (307 for the demo slug) |
| 15 | `/{slug}/terms` | `app/[tenant]/terms/page.tsx` | Agency draft terms incl. `#ai` | 200 (307 for the demo slug) |
| 16 | `/{slug}/<anything else>` | `app/[tenant]/[...rest]/page.tsx` + `not-found.tsx` → `components/TenantNotFound.tsx` | Agency 404 | 404 (`/pilot-rehearsal-01/destinations`) |
| 17 | `/{slug}/…` lookup failure | `app/[tenant]/error.tsx` | Retryable "We could not open this trip planner" | not reproducible without breaking the browse Lambda: review from code + component |
| 18 | partners `/` | `apps/AA-Website/site/index.html` | One-page commercial site: hero + map, products (3 tabs with demos), how it works, pricing (calculator), founding offer, contact, footer | 200 |
| 19 | partners missing page | `apps/AA-Website/site/404.html` | Site 404 | 404 |

Not pages (out of the page-by-page audit; listed for completeness): `/robots.txt` (`app/robots.ts`), `/sitemap.xml`
(`app/sitemap.ts`), `/api/health`, `/api/browse`, `/api/browse/search`, `/api/revalidate/catalog`, `/api/trip`,
`/api/trip/{addons,agency-price,chat,narrate,send}` (BFF routes under `app/api/**/route.ts`), partners `/robots.txt`.

## Batches for the page-by-page audit (32 audit units)

Each batch: 1440x900 light + dark, 390x844 mobile, axe-core per page, keyboard pass, state checks named below.

### Batch A: TripPlanner catalog (traveller, AA demo), 8 units

| Unit | URL | What to check beyond the first pass |
|---|---|---|
| A1 | `/` | Search card validation, featured-tour cards, footer "Preview site" line, reveal motion with `prefers-reduced-motion` |
| A2 | `/destinations` | No-photo tiles, tile focus order, counts |
| A3 | `/destinations/vietnam` | Carousel keyboard (> 3 tours), places map + list |
| A4 | `/destinations/bhutan` | Grid branch (few tours), sparse-data intro |
| A5 | `/tours/agra-and-jaipur-tour-from-delhi-2-days-india-a4966d23` | Short tour: no CTA band, gallery with few photos |
| A6 | a long tour (>= 10 days, from `/destinations/china`) | Sticky "Make it yours" card, timeline accordion, mobile sticky bar, "More from this trip" ribbon |
| A7 | a retired tour slug (410) / an old slug (308) | Gone page copy and way back |
| A8 | `/no-such-page` | AA 404 |

### Batch B: TripPlanner planner, share and legal (traveller, AA demo), 7 units

| Unit | URL | What to check |
|---|---|---|
| B1 | `/plan` | Empty planner, filter sheet on mobile, skip link / `h1` |
| B2 | `/plan?country=Vietnam&days=7&travellers=2` | Route finder results, loading state, 11 px text |
| B3 | `/plan?tour=<id>&source=<id>` (from A5 "Plan this trip") | Pinned route, day list, narration |
| B4 | `/plan?tour=<id>&source=<id>&ask=1` | AI chat / ask flow, AI notice link |
| B5 | `/plan/shared#v=1&s=…` (from the planner "Share" button, `components/TripPanel.tsx:350`) | Print view, empty / bad fragment state |
| B6 | `/privacy` | Long-form legal layout, draft markers, anchor nav |
| B7 | `/terms` | Same, `#ai` section |

### Batch C: TripPlanner agency (tenant) site, 10 units

| Unit | URL | What to check |
|---|---|---|
| C1 | `/pilot-rehearsal-01` | Redirect to `/plan` |
| C2 | `/pilot-rehearsal-01/plan` | Agency brand tokens, agency name, lead form (stop before submit), "Powered by" badge |
| C3 | `/audit-atlas-hearth/plan` | Second brand: contrast of the brand-token layer, no AA brand leak |
| C4 | `/pilot-rehearsal-01/plan/shared#…` | Agency share view |
| C5 | `/pilot-rehearsal-01/tours/china-adventure-beijing-to-hong-kong-20-days-china-35784e28` | Agency tour page: no AA logo/price, CTA near the top, footer legal links |
| C6 | `/pilot-rehearsal-01/privacy` | Agency privacy notice |
| C7 | `/pilot-rehearsal-01/terms` | Agency terms, `#ai` |
| C8 | `/pilot-rehearsal-01/destinations` | Agency 404 (`TenantNotFound`) |
| C9 | `/aa-tripplanner/privacy` | Demo slug redirects to AA page |
| C10 | `app/[tenant]/error.tsx` | Error state, code review only |

### Batch D: Commercial site (agency prospect), 7 units

| Unit | URL | What to check |
|---|---|---|
| D1 | `https://partners.lumiguides.it.com/` (`#top`) | Hero, animated map + legend, ticker, motion toggle, copy button |
| D2 | `/#products` | Three tabs (keyboard arrows, `role=tab`), Content Studio demo, CRM "Play" demo, TripPlanner demo |
| D3 | `/#how` | Steps |
| D4 | `/#pricing` | Plan cards, seat/site calculator inputs, USD format |
| D5 | `/#founding` | Founding offer copy vs `content/pricing.json` |
| D6 | `/#contact` + footer | `mailto:` demo, footer links |
| D7 | `/no-such-page` | Site 404 |
