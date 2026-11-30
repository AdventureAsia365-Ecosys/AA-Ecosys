---
id: OPS-08-s299-ui-evidence
title: "S299 UI evidence: CIS admin root and Content workspace, Booking self-approval and price versions, Content studio AA prices"
description: "Read-only Playwright evidence on Dev, 30/11/2026: the features shipped in S299 on CIS admin, Booking staff admin and the Partner Content studio."
type: report
status: active
owner: nghiep
audience: [engineer, agent]
applies_to: [ecosystem]
last_reviewed: 2026-11-30
review_every_days: 30
related: [AA-1181, AA-1189, AA-1190]
---

# S299 UI evidence (30/11/2026, about 09:00 to 09:30 +07)

Headless Chromium (Playwright from `tools/uat`), one browser at a time, against the live Dev deploys:

| App | Live version checked |
|---|---|
| CIS API `/health/ready` | git_sha `1e8a5251` (schema 502) |
| CIS admin (ECS `aa-cis-dev-admin`) | image `dev-de292958` (contains #1736 bare `/admin` and #1737 Content workspace), rollout COMPLETED |
| Booking API + staff admin | git_sha `223b1b53` (#353), rollout COMPLETED |
| Partner CRM web (Content studio) | image `af2f652c` (#418), rollout COMPLETED |

**Identities** (sessions from `tools/uat/lib/signin.cjs`; e-mail codes and passwords read at run time, never written
down; no screenshot of a sign-in page):

- CIS: the Dev-only E2E CIS admin (read-only: the API answers writes with 403 `e2e_read_only`).
- Booking: the E2E Booking admin (`booking-admin`, read-only).
- Content studio: the E2E owner of the synthetic pilot rehearsal agency ("E2E Pilot Rehearsal Travel") and the E2E
  studio user of the test agency Atlas & Hearth. The Atlas & Hearth user is documented in `signin.cjs` as a studio
  *viewer*, but `/api/tenant/me` answers `content_studio_role: owner` today, so it saw the prices as an owner. No
  viewer identity was available, so the viewer refusal (403 `role_forbidden`) was not checked in the browser.

**Read-only guard.** The browser context aborted every request except GET / HEAD / OPTIONS. The only requests it
aborted were the Sentry error-report beacons and the CIS session keep-alive (`POST /api/auth/refresh`); each abort
shows up once as a `net::ERR_FAILED` console line, which is left out of the error counts below. Nothing was saved,
approved, published or created. In the Content workspace the form was filled in memory only (supplier, one catalog
place, one typed place) and the page was left without saving.

**Shots.** Each page at 1440 px and 390 px, light and dark (the browser colour scheme; both apps follow it). Before a
shot, e-mail addresses, 12-digit numbers and E2E user handles in the page text are replaced, and the account chip is
blurred. Raw records: `data/results.json` (ids replaced with `<uuid>`). All PNGs compressed with
`tools/docs/compress_images.py` (each under 300 KB).

Console errors = `console.error` and uncaught page errors. Failing requests = responses >= 400. `net::ERR_ABORTED` on
GETs of other admin pages are Next.js link prefetches cancelled by the next navigation, not failures.

## Results

| # | Feature | Check | Result | Files |
|---|---|---|---|---|
| 1a | CIS bare `/admin` | Signed in: `/admin` lands on **`/admin/my-work`** (heading "My work"), all 4 variants | **PASS** | `cis-admin-root/01-admin-root-landed-{1440,390}-{light,dark}.png` |
| 1a | CIS bare `/admin` | Signed out: `curl https://aa-cis.lumiguides.it.com/admin` → 307 to `/login` | **PASS** | (curl) |
| 1b | Content workspace › New tour | Supplier "SYNTHETIC S251 AA-835 Evidence Supplier (SUP-000004, VN)" picked: Country goes from empty to **Vietnam**, note "Country filled in from the supplier's Booking record: Vietnam. Change it if the tour runs elsewhere." | **PASS** | `cis-content-workspace/02-new-supplier-prefill-*.png` |
| 1b | Content workspace › New tour | Read-only card "Booking supplier record (read-only)": name, Code SUP-000004, Categories Hotel, Activity, Country VN, Status Active | **PASS** | `cis-content-workspace/02b-new-supplier-card-*.png` |
| 1b | Day 1 place picker | Typing "Hoi An" lists catalog chips **"Hoi An · VN"** and **"Hoi An to My Son · VN"**; clicking the first adds it as a plain chip | **PASS** | `cis-content-workspace/03-day1-catalog-chips-*.png` |
| 1b | Day 1 typed place | "Zzyzx test hamlet": "No catalog place has this name." and the button "Add “Zzyzx test hamlet” as typed"; once added the chip carries the **warning mark** (title "typed, not in the catalog") and the hint "Marked places are typed: …" shows | **PASS** | `cis-content-workspace/04-day1-typed-warning-*.png` |
| 1b | Existing hand-made tour (SYNTHETIC S294 demo, 3 days, Draft) | "Before you publish" 100 % complete, 15 required items. The item **"Every place picked from the catalog" is not listed**: by design it is a hint shown only while unmet (setting "allow places outside the catalog" on; `Panels.tsx` lists hints only when not ok). The API answers `day_places_catalog ok:true, required:false, places:[]` for this tour (its places Chiang Mai, Doi Suthep are catalog places) | **PASS (item hidden because satisfied)**; the unmet state was seen only on the unsaved New form (hint text), not in the list of a saved tour | `cis-content-workspace/05-existing-tour-before-you-publish-*.png`, `05b-existing-tour-page-*.png` |
| 2a | Booking › Pricing › Agency tiers | Tiers, Discount history and Rate cards render; **no pending row** exists (3 discounts and 2 rate cards, all In force / Superseded, none owner-self-approved), so neither "Approve (self)" nor "Self-approved" can appear | **NOT CHECKABLE** (no data; creating a pending row is a write) | `booking-agency-tiers/01-agency-tiers-*.png`, `02-rate-cards-*.png` |
| 2a | Booking › Audit log | Tab **"Business-owner self-approvals"** opens (`aria-selected=true`, URL `?owner_self_approved=true`), empty state "No entries match these filters" | **PASS** | `booking-audit-log/01-owner-self-approvals-tab-*.png` |
| 2b | Price setup › Versions drawer | Drawer opens for the only tours with versions (Tropical Jewels: 6 components, 4 versions; Okinawa: 4 components, 3 versions). Every version is a bk-054 migrated one whose stored diff is `{"rows": [], "migrated": true}`; no version is pending. So the **margin column / "below floor" flag cannot be shown** without submitting a new draft | **NOT CHECKABLE** (no submitted version with a diff) | `booking-price-versions/01-versions-drawer-*.png` |
| 2b | Price setup › Versions drawer | Clicking a version card (v4 Published) **crashes the page**: "This page couldn’t load", page error `TypeError: Cannot read properties of undefined (reading 'length')`. See finding F1 | **FAIL** at first pass (pre-existing, not from #353); **fixed** by #355, re-checked PASS (see F1) | `booking-price-versions/02-published-version-click-crash-*.png` |
| 2b | Staff tariff page | `/pricing/agency-tiers/tariff` for E2E Pilot Rehearsal Travel renders (14 rows, USD). No tour without components holds hand-price rows (workbench: 889 "no components" tours, 0 with hand rows; 0 hand-price rows in all 31 agency tariffs), so **"From the price list (no components)" cannot appear** | **NOT CHECKABLE** (no data) | `booking-tariff/01-agency-tariff-*.png` |
| 3 | Content studio › AA prices (rehearsal owner) | Price table: "Prices as of 30 Nov 2026 · Priced tours: 2 of 844", **14 of 14 rows**; country filter All / Philippines / Thailand → Philippines **7 of 14**; search "Tropical" → **7 of 14** | **PASS** | `partner-aa-prices/01-aa-prices-rehearsal-owner-*.png`, `02-aa-prices-search-rehearsal-owner-*.png` |
| 3 | Export CSV | With the search "Tropical" active: file `aa-prices-usd-2026-11-30.csv`, **7 data lines = the 7 rows shown**, every shown tour title in the file. Header: `Tour,Country,Days,Season,Valid from,Valid to,Group size,Availability,"Per person, twin share",Single supplement,Child,Infant,Your discount,Suggested retail (RRP) per person,Departure with its own price,Currency`. File deleted locally afterwards | **PASS** | (download) |
| 3 | Print preview | `print` media: toolbar and studio sidebar hidden, all 14 rows printed | **PASS** (finding F2 applied at first pass; fixed by #420, re-checked PASS) | `partner-aa-prices/03-aa-prices-print-preview-rehearsal-owner-1440-light.png` |
| 3 | Same page, Atlas & Hearth owner | Same 14 rows, export 7 lines with the search, print hides the controls | **PASS** | `partner-aa-prices/0{1,2,3}-*-atlas-owner-*.png` |
| 3 | Curl gate | `GET https://portal.lumiguides.it.com/api/studio/aa-prices` signed out → **401** `application/json` `{"error":"Unauthorized"}` | **PASS** | (curl) |
| 4 | CIS Monthly bills tab | First pass at 09:32 +07: not deployed yet. Checked again once CIS api / worker / admin ran `cbbdac5e` (#1740): see the section "Monthly bills (AA-1197)" below | **PASS** | `cis-monthly-bills/` |
| all | — | Console errors 0 and failing requests 0 on every page except the Booking version-card crash (1 page error per variant); no horizontal overflow at 390 px (document and `main`) on any page | **PASS** except F1 at first pass (fixed by #355, re-check clean) | — |

## Monthly bills (AA-1197), second pass about 10:00 +07

Live: CIS API `/health/ready` git_sha `cbbdac5e`, `aa-cis-dev-admin` task definition 121 rollout COMPLETED. Bills had
been backfilled (Main infrastructure Jul–Nov, LLM serving, LLM fallback, Organization management). Same identity (the
read-only E2E CIS admin) and the same GET-only browser guard; Close month, Refresh from AWS and every correction were
left alone. The page shows AWS account IDs at runtime: every 12-digit number was replaced in the page text before each
shot (it reads `[number]`), and a check after masking found no 12-digit number left on the page or in the drawer.

| Check | Result | Files |
|---|---|---|
| AI & spend › Spend › **Monthly bills** (`/admin/spend?tab=bills`) renders 20 bills (4 accounts × Jul–Nov 2026): Account, Month, Total, Net, Tax, Credits, Marketplace, Status (November Estimated, earlier months Final), Fetched; close-day line "Close day: 5 of the next month · daily refresh on" | **PASS** | `cis-monthly-bills/01-bills-table-{1440,390}-{light,dark}.png` |
| Drawer **Main infrastructure · October 2026**: Final, Total (unblended) **$213.87**, Net $213.87, Tax $0.00, Credits $0.00, Refunds $0.00, Marketplace $0.14 | **PASS** | `cis-monthly-bills/02-bill-drawer-infra-2026-10-{1440,390}-{light,dark}.png` |
| "By service": 34 lines (33 services and Tax), each with its record type (ECS $54.92, ELB $37.82, RDS $30.80, CloudWatch $19.90, ElastiCache $15.77, WAF $12.09, Secrets Manager $11.72, VPC $11.17, …, Tax $0.00); "By billing entity": AWS $213.73 + AWS Marketplace $0.14 = $213.87 | **PASS** | same |
| **Download CSV** (read-only GET): file `aws-bill-infra-2026-10-r1-final.csv`, 45 lines, no account ID in it. Header: `account_key,month,revision,status,fetched_at,row,dimension,key,record_type,unblended_usd,net_unblended_usd,estimated`. Totals rows: `…,total,,unblended_total,,213.87,213.87,false` and `…,total,,net_unblended_total,,213.87,,false` (plus tax, credit, refund 0.00 and marketplace 0.14). File deleted locally afterwards | **PASS** | (download) |
| **Close month** button for the read-only admin: **not shown** in the drawer footer (only Download CSV), on a Final month. "Refresh from AWS" is not shown either (both sit behind the read-only guard) | **PASS** (hidden, not merely disabled) | drawer shots |
| Console errors 0, failing requests 0, no horizontal overflow at 390 px (all 4 variants) | **PASS** | — |

Not checked: the Close month flow itself and its confirm dialog (a write; needs a writable administrator session), the
Refresh from AWS queueing, and the Vietnamese strings.

## Cost statement and bill PDF (AA-1197 slice 3), about 11:35 +07

Live: CIS API and admin `b442bc5c` (#1744; admin task definition 123, rollout COMPLETED). Same read-only identity and
GET-only guard; only GET downloads. Account IDs are replaced in the page text before each shot (`[number]`); a check
after masking found none left. All downloaded files were deleted locally afterwards.

| Check | Result | Files |
|---|---|---|
| AI & spend › Spend › **Statement** (`?tab=statement`), month picker defaults to **October 2026** | **PASS** | `cis-cost-statement/01-statement-2026-10-{1440,390}-{light,dark}.png` |
| AWS rows (basis "AWS bill", all Final): Main infrastructure **$213.87** (net 213.87, tax 0.00, credits 0.00, refunds 0.00, Marketplace 0.14), LLM fallback $0.20, LLM serving $0.76, Organization management $0.08; no "AWS accounts without a stored bill" block | **PASS** | same |
| Ledger rows (System ledger, estimate): OpenAI API (no connection key) 161 calls $0.73, OpenAI API (direct) 12 calls $0.00, Anthropic API (direct) 1 call $0.00, Jev 288,883 calls $19.10, DataForSEO 1,136 calls $19.30 | **PASS** | same |
| Totals: AWS bill **$214.91**, System ledger **$39.13**, Fixed plan **$0.00**, Grand total **$254.04** (adds up) | **PASS** | same |
| Left out (already inside the AWS bills): Bedrock model calls Main infrastructure 3,859 calls $0.49, LLM fallback 67,621 calls **$248.33**, LLM serving 139 calls $0.69; "Not on this statement": Partner CRM's own model calls, services with no call ledger; the no-double-count rule text | **PASS** (UI), see O5 on the numbers | same |
| Statement **CSV**: `cost-statement-2026-10.csv`, 17 lines, no account ID. Header `month,row,group,name,basis,status,calls,amount_usd,detail`; infra line `2026-10,item,aws,AWS - Main infrastructure,AWS bill - final,final,,213.87,…`; totals `Total - AWS bill 214.91`, `Total - System ledger (estimate) 39.13`, `Total - Fixed plan 0.00`, `Grand total 254.04` | **PASS** | (download) |
| Statement **PDF**: `cost-statement-2026-10.pdf`, `application/pdf`, starts with `%PDF-`, 1 page; text holds every row, `AWS - Main infrastructure … 213.87`, the totals and `Grand total 254.04` | **PASS** | (download) |
| Monthly bills drawer, infra 2026-10: footer now has **Download CSV** and **Download PDF**; no seal line (the month is not closed). Bill **PDF** `aws-bill-infra-2026-10-r1-final.pdf`, starts with `%PDF-`, 2 pages; text shows Total (unblended) **213.87**, Net 213.87, the by-service lines and the account ID field (only in the file, not captured) | **PASS** | `cis-cost-statement/02-bill-drawer-infra-2026-10-pdf-button-1440-light.png` |
| `X-Pdf-Seal` header | **Not visible**: neither PDF response through the admin BFF carries `X-Pdf-Seal` (nor `Content-Disposition`); the bill detail API answers `pdf_seal: null` for this open month, so the drawer shows no seal line. Expected `not_closed` could not be read (O6) | — |
| Console errors 0, failing requests 0, no horizontal overflow at 390 px (4 variants) | **PASS** | — |

### Re-check after the coverage fix (CIS `b1cacff1`, #1746), about 12:15 +07

Admin task definition 124, rollout COMPLETED. Same identity and guard; GET downloads only, files deleted afterwards.

| Check | Result | Files |
|---|---|---|
| Left-out row of LLM fallback now reads "Amazon Bedrock model calls (LLM fallback) (67,621 calls): Its AWS bill (0.20) **does not cover it** (payer change or Marketplace billed elsewhere): the uncovered 248.14 is counted as a ledger row", $248.33; Main infrastructure ($0.49) and LLM serving ($0.69) stay "Already inside the AWS bill" | **PASS** | `cis-cost-statement/02-after-coverage-fix-statement-2026-10-{1440,390}-{light,dark}.png` |
| New ledger row **"Amazon Bedrock model calls not on the LLM fallback AWS bill"**, 67,621 calls, detail "ledger 248.33 - AWS bill 0.20: payer change or Marketplace billed elsewhere", **$248.14** (exact 248.1378974938; the 248.13 estimate came from the rounded 248.33 − 0.20) | **PASS** | same |
| Totals: AWS bill $214.91, System ledger **$287.27**, Fixed plan $0.00, Grand total **$502.18** (= 254.04 + 248.14); the rule text adds the coverage test (ledger above the bill by more than max(1 USD, 20 %)) | **PASS** | same |
| "1 call" (singular) on the Anthropic row | **PASS** | same |
| Statement CSV `cost-statement-2026-10.csv` (`Content-Disposition: attachment; filename="cost-statement-2026-10.csv"`), 18 lines, totals 214.91 / 287.27 / 0.00 / Grand total 502.18, no account ID | **PASS** | (download) |
| Statement PDF: saved as **`cost-statement-2026-10.pdf`** (Content-Disposition carries the same name), 11,031 bytes, **every byte < 0x80**, `%PDF-`, 2 pages, holds the new ledger row, "does not cover" and 502.18. **No `X-Pdf-Seal` header** on the statement PDF (the seal belongs to the bill PDF; see below) | **PASS** (no seal header on the statement, expected if only bills are sealed) | (download) |
| Bill PDF infra 2026-10 from the Monthly bills drawer: saved as **`aws-bill-infra-2026-10-r1-final.pdf`** (Content-Disposition the same), 17,816 bytes, **every byte < 0x80**, `%PDF-`, 2 pages, Total (unblended) 213.87; **`X-Pdf-Seal: not_closed`** | **PASS** | `cis-cost-statement/02-after-coverage-fix-bill-drawer-infra-2026-10-1440-light.png` |
| Console errors 0, failing requests 0, no overflow at 390 px; no 12-digit number on the page after masking (4 variants) | **PASS** | — |

O5 and O6 are resolved by #1746 (the uncovered Bedrock spend is counted; `X-Pdf-Seal` and `Content-Disposition`
reach the browser; "1 call").

## Impact box (AA-1181 e), about 11:40 +07

Live: CIS admin `b442bc5c` (contains #1742). Tour "SYNTHETIC S294 demo: three-day hand-made tour" (Draft).

| Check | Result | Files |
|---|---|---|
| Box **"Who this change reaches"** renders under "Before you publish", intro "What a publish of this tour changes outside CIS. For information: it never blocks publishing." | **PASS** | `cis-impact-box/01-impact-box-expanded-{1440,390}-{light,dark}.png`, `02-impact-box-in-page-*.png` |
| **Agencies**: "Agencies: none holds this tour yet" (plain line, nothing to expand: by design a part opens only with at least one agency) | **PASS** | same |
| **TripPlanner pages**, expanded: "TripPlanner pages: 1 (0 on agency sites, 0 of them online)", "AA site: the tour page appears when you publish", basis note | **PASS** | same |
| **Booking**, expanded: "Booking: no trip plan uses this tour", "Booking has no from price for this tour yet.", "Booking shares plan keys only, so plans are counted, not named." | **PASS** | same |
| API `GET …/tours/<id>/impact` 200: tenants count 0, tripplanner aa_page `appears`, agency_pages 0, booking plans 0, sellable 0, from_price false (matches the box) | **PASS** | — |
| Console errors 0, failing requests 0, no overflow at 390 px | **PASS** | — |

Not checked: the Agencies list with names, own-text badges and the "more outside your tenant scope" line (this tour is
held by no agency), and a tour with Booking plans.

## CRM plan lapse gate (AA-1189 D6), no-regression check, about 12:00 +07

Live: CRM api and web `a63591c3` (#422; web task definition 207, api 237, rollouts COMPLETED). Identities: the E2E CRM
owner of the test agency Lữ hành Sen Vàng and the E2E owner of the pilot rehearsal agency (E2E Pilot Rehearsal Travel),
sessions from `tools/uat/lib/signin.cjs` (`crm`, `crm-rehearsal`). GET-only browser guard as above (only Sentry
beacons were blocked). 1440 px light.

| Check | Sen Vàng owner | Rehearsal owner | Files |
|---|---|---|---|
| `GET /bff/me` (the web's proxy to `/crm/v1/me`) | 200, `plan_lapse: null`, `crm_entitled: true`, role owner | 200, `plan_lapse: null`, `crm_entitled: true`, role owner | — |
| `/home`, `/bookings`, `/aa-tariff`, `/automations` (workflows), `/settings`: each loads on its own path (no redirect to `/plan-ended`), heading shown, **no** `plan-grace-banner`, 0 console errors, 0 failing requests, no overflow | **PASS** (5/5) | **PASS** (5/5) | `crm-plan-lapse/{sen-vang-owner,rehearsal-owner}-{home,bookings,aa-tariff,automations,settings}-1440-light.png` |
| `/plan-ended` opened directly | Renders on `/plan-ended` (no redirect) with the open-plan card: "The CRM is open again for this agency." + "Open the CRM" (`plan-ended-active`; no `plan-ended` locked card) | same | `crm-plan-lapse/{sen-vang-owner,rehearsal-owner}-plan-ended-direct-1440-light.png` |

Result: **PASS**, no agency locked. Observation O7: for an agency whose plan never ended, the card still says "open
**again**"; a neutral "The CRM is open for this agency." would fit both cases.

## Images, live-tour draft and spend settings (CIS `3334a216`), about 17:00 +07

Live: CIS API and admin `3334a216` (#1748 images, #1749 / #1750 spend settings, #1751 facts draft; admin task
definition 127, rollout COMPLETED). Same read-only identity and GET-only guard; nothing picked or saved (the draft tour
autosaves, so no field was edited and no photo was picked). 1440 px and 390 px light.

### Images on hand-made tours (AA-1181 f): PASS, credit display not checkable

| Check | Result | Files |
|---|---|---|
| `GET /admin/content-workspace/options` → `images: {cover_required: false, max_day_photos: 6, search_limit: 24}` | **PASS** | — |
| SYNTHETIC tour › **Images** section: "Cover image", "No cover yet: the tour shows the placeholder image.", button **Choose from the photo library** | **PASS** | `cis-images/01-images-section-{1440,390}-light.png` |
| Cover library opens: search box, "Only photos of Thailand" (on by default: **no Thailand photo matches**, "No photo of the library matches…"); unticked → **24 photos** (= search_limit), all thumbnails loaded, captions with the place (Alangyi Historic Trail, Alishan, Andong, Anping, Barkhor Street, …), the rights note | **PASS** | `cis-images/02-cover-library-open-{1440,390}-light.png` |
| Day 1 › "Photos of this day (0 of 6)" › **Add photos** opens the same library (24 photos, all loaded) | **PASS** | `cis-images/03-day1-add-photos-library-{1440,390}-light.png` |
| Photo **credit** in the captions | **NOT CHECKABLE**: the library API returns `credit: null` for all 24 photos listed, so the caption shows only the place (the "Photo: <credit>" part appears only when a credit exists) | — |
| Console errors 0, failing requests 0, no overflow at 390 | **PASS** | — |

Observation O8: the tour's places are Chiang Mai / Doi Suthep (Thailand) and the library holds no matching Thailand
photo; with the country filter off, the first page is alphabetical photos of other countries (Taiwan, Korea, Mongolia…),
not places near the tour.

### Facts draft of a live hand-made tour (AA-1181 d): NOT CHECKABLE (no published hand-made tour on Dev)

| Check | Result | Files |
|---|---|---|
| Hand-made tours on Dev: SYNTHETIC S294 demo = **draft**, SYNTHETIC S290 Chiang Rai = deleted/retired; **no published hand-made tour on Dev**, so the "Save as draft for review" button cannot appear | **NOT CHECKABLE** | `cis-live-draft/01-hand-made-tours-list-{1440,390}-light.png` |
| `GET /admin/content-workspace/tours/{id}` (the draft tour) has `state: "draft"` and the new **`facts_draft` key (null)**; `has_draft: true`, `facts_two_person: false`, `editable: true` | **PASS** (API shape) | — |
| Draft tour editor: no save button (autosave, "Saved 25 Nov 2026, 21:58"), as before for a draft | **PASS** | `cis-live-draft/02-draft-tour-editor-top-1440-light.png` |

### Spend settings and forecast (AA-1197 item 4, CIS 506): PASS

| Check | Result | Files |
|---|---|---|
| Platform › Settings › Spend lists `cis.spend.aws_monthly_budgets_usd` = **{"infra":300,"llm_fallback":100} USD/month** (default, 0–100000, never changed); `cis.spend.aws_app_monthly_budgets_usd` = {"cis":90,"tripplanner":10,"booking":25,"crm":35,"identity":10,"shared":120}; `cis.spend.aws_credits_usd` = {} USD; `cis.spend.statement_cover_tolerance_usd` = $1 (0–100 USD); `cis.spend.statement_cover_tolerance_share` = 0.2 (20 %) (0–1) | **PASS** | `cis-spend-settings/01-settings-spend-aws-{1440,390}-light.png`, `02-settings-statement-cover-{1440,390}-light.png` |
| Spend › Overview › Month-end forecast, AWS rows: main infrastructure month to date $259.82, forecast $268.43, **budget $300.00**, Near budget 90 %; LLM (fallback) $1.24, **budget $100.00**, Within budget 1 % | **PASS** | `cis-spend-settings/03-forecast-{1440,390}-light.png` |
| Budget source: the API (`/cost-ops/forecast`) gives `budget_source` "Platform settings: AWS budget per account (mirrors the AWS Budget)" for both AWS rows, shown as the **tooltip** of the budget cell; the footnote under the table still says "budget = the account's AWS Budget" (O9) | **PASS** (tooltip) | same |
| Console errors 0, failing requests 0, no overflow at 390 | **PASS** | — |

Observation O9: the visible footnote of the AWS table could name the new source ("budget = Platform › Settings, AWS
budget per account"), since the source shows only as a tooltip.

## Findings

- **F1 — Booking Price setup: opening a migrated price version crashes the page (pre-existing) — FIXED.** In the Versions
  drawer, clicking any version card of a migrated version (v1 to v4 "before versions", Published or Withdrawn) replaces
  the page with "This page couldn’t load". Cause: `VersionsDrawer.tsx` `DiffView` renders when `diff.rows` exists and
  then reads `diff.removed.length`, but a migrated diff is stored as `{"rows": [], "migrated": true}` (no `removed`,
  no `summary`). The GET serves the stored diff unchanged both before and after #353, and #353 only added the margin
  column to this component, so the crash predates today's change (it dates from AA-1091 / bk-054). Every tour with
  versions on Dev is affected today (both of them). Fix: guard `diff.removed ?? []` (and treat a migrated diff as "no
  diff recorded"), plus a unit test with a migrated diff.
  **Fixed (re-checked about 10:40 +07)**: Booking admin `19ca8b4d` (#355), rollout COMPLETED. Every migrated version
  card of both tours opened without a crash (Tropical Jewels v1–v4, Okinawa v1–v3 at 1440 light; v4 / v3 at 1440 dark
  and 390 light / dark), each showing "Migrated version: no line-by-line diff (the prices were entered before price
  versions)." under "Changes against the prices in force", then the price rows. 0 console errors, 0 failing requests,
  no overflow at 390. Evidence: `booking-price-versions/03-after-fix-versions-drawer-{tropical,okinawa}-*.png`,
  `04-after-fix-migrated-version-{tropical,okinawa}-*.png`.
- **F2 — Content studio AA prices, desktop: the Tour column is squeezed to a few characters — FIXED.** At 1440 px the table
  is wider than its box (a horizontal scroller with "Scroll sideways to see every column"), and the Tour column gets
  about 40 px, so titles wrap letter by letter ("Trop / ical / Jewe / ls"), making each row ~180 px tall. The same in
  the print preview (where the table's "Columns" button also stays visible). The phone layout (cards) is fine. The
  table is the CRM's `components/aaTariff/AaTariffView.tsx`, so the CRM `/aa-tariff` page may show the same; give the
  Tour column a minimum width (or hide the low-value columns by default in the studio).
  **Fixed (re-checked about 10:50 +07)**: CRM web `80bc3865` (#420), rollout COMPLETED.
  - Studio `/portal/aa-prices` (rehearsal owner), 1440 light and dark: Tour column 308 px, titles on two lines, a row
    82 px tall (was ~180 px); no sideways scroller in the table and no "Scroll sideways" hint; 14 rows. Print preview:
    toolbar hidden, **no Columns button**, Tour column 376 px, no scroller. 390 light / dark: unchanged card layout,
    no overflow. Evidence: `partner-aa-prices/05-after-fix-aa-prices-rehearsal-owner-{1440,390}-{light,dark}.png`,
    `05-after-fix-aa-prices-rehearsal-owner-print-preview-1440-light.png`.
  - CRM `/aa-tariff` (E2E CRM owner of the test agency Lữ hành Sen Vàng), 1440 light and dark: Tour column 319 px, row
    83 px, no scroller, no hint, 14 rows; print preview: no Columns button, toolbar hidden. Evidence:
    `partner-aa-prices/06-after-fix-crm-aa-tariff-owner-1440-{light,dark}.png`,
    `06-after-fix-crm-aa-tariff-owner-print-preview-1440-light.png`.
  - 0 console errors, 0 failing requests on every shot. Observation O4: the default columns are now Tour, Dates,
    Group size, Per person, Single supp., Child, Infant, RRP per person; Season and Your discount are no longer shown by
    default (the CRM page subtitle still says "with your agency's discount"); presumably still offered under Columns
    (not opened, to keep the run read-only and the layout default).
- **O1 — Booking Versions drawer title shows the tour key — FIXED.** Opened by URL (`?versions=<key>`), the drawer title is
  "Prices · 000e3340-…" instead of the tour name. **Fixed** in #355: `?versions=<key>` now titles the drawer "Prices ·
  Tropical Jewels: Bohol, Dumaguete and Siquijor — 6 Days" and "Prices · Okinawa from Naha: History, Coast and
  Tokashiki Island — 5 Days" (no key in the title).
- **O2 — Studio E2E identity drift.** The Atlas & Hearth studio E2E user is an owner today, not the viewer that
  `tools/uat/lib/signin.cjs` documents; there is no studio viewer identity left to test viewer refusals.

- **O3 — `tools/uat/lib/signin.cjs` cis-admin sign-in times out after the deploy.** Around 10:00 the helper's final
  `page.waitForURL` (which waits for the `load` event) timed out twice although the browser had already landed on
  `/admin/my-work`; the same flow with a commit-level wait signed in at once. The session expired before because the
  read-only guard blocks the keep-alive refresh (about one hour). Worth a `waitUntil: 'commit'` in the helper. The
  Booking identity hit the same timeout at about 10:35 (at `booking.lumiguides.it.com/`). Suggested change, not applied
  (the coordinator edits the helper): in `staffLogin` (and `crmStaffLogin`) pass `waitUntil: 'commit'` to both
  `page.waitForURL` calls, as the scratch copy `.tmp-session/s299-ui/staff-signin.cjs` does; it signed in both
  identities at the first try.

- **O5 — Cost statement: the Bedrock "left out" amount of LLM fallback is far above that account's bill — RESOLVED by #1746.** The
  statement leaves out 67,621 Bedrock calls on LLM fallback priced at $248.33 by the gateway ledger, "already inside
  the AWS bill of LLM fallback", but that October bill is $0.20 (Marketplace $0.12). Either the ledger price is far off
  for those calls, or most of that usage is billed somewhere else (for example to the payer account through
  Marketplace), in which case it is in no AWS row and the grand total ($254.04) misses it. Worth a check of where the
  October Bedrock spend of that account was billed before the statement is used as a record.
- **O6 — `X-Pdf-Seal` does not reach the browser — RESOLVED by #1746.** The PDF responses from the admin BFF carry neither `X-Pdf-Seal`
  nor `Content-Disposition` (the file name comes from the page); the seal state is visible only through `pdf_seal` in
  the bill detail (null for this open month). Expected `not_closed` could not be seen. Minor wording: "1 calls" on the
  Anthropic row.

## Not checked, and why

- "Approve (self)" button and "Self-approved" pill (2a): no pending or owner-self-approved discount / rate card row on
  Dev, and the Booking E2E admin is not the business owner; creating one is a write (out of scope).
- Margin column and "below floor" flag (2b): needs a submitted price version with a computed diff; all versions on Dev
  are migrated with empty diffs, and creating or submitting a draft is a write.
- "From the price list (no components)" tag (2b): no hand-priced tour without components exists on Dev.
- Viewer refusal on the studio AA prices page (3): no viewer identity (O2).
- Monthly bills tab (4): checked in the second pass; only the write actions (Close month, Refresh) stay unchecked.
