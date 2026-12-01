# AA-1200 live Done-when evidence (Dev, 01/12/2026)

Agent: Claude Code (subagent of the S300 orchestrator). Read only: page loads, URL filters and GETs through each app's
own proxy, with the E2E sign-ins of `tools/uat/lib/signin.cjs` (cis-admin, booking: read-only staff; crm: review-set
owner, page loads only; studio: E2E tenant Atlas & Hearth). Nothing was saved, proposed, approved or clicked that writes.
Scripts and raw JSON: `.tmp-session/S300/l1200-live/` (not committed). Cost: $0 LLM. The TripPlanner searches each made
one embedding call through the planner's own search endpoint, the same as a visitor's search.

| # | Done-when | Result |
|---|---|---|
| 1 | Nonsense query on `/plan` shows the empty state; a real query still matches | **PASS**, with one data caveat (below) |
| 2 | Threshold visible and editable in CIS admin settings | **PASS** |
| 3 | CIS Jobs "By" shows no `aa-` principal, old or new rows | **PASS** (0 of 151 cells) |
| 4 | Q10 copy fixed live (Booking, CRM, Content studio) | **PASS** |
| 5 | CI guards (copy check, issue-ID check) pass on main; PRs merged | **PASS** |

## 1. TripPlanner planner search (https://tripplanner.lumiguides.it.com)

- `/plan?country=Vietnam`, query `zqxwvkjhg`, at 1440 and 390 (light): `GET /api/browse/search?q=zqxwvkjhg&lang=en&country=Vietnam`
  returned 200 with `match: "none"` and 0 destinations. The page shows "No experiences match “zqxwvkjhg”.", the box
  keeps `zqxwvkjhg`, "Try other words, or start from an activity:" with 4 chips (Trekking, Cultural Heritage, Wildlife
  Nature, Water Activities), "Search all countries" and "Back to map". The live region announces the same line.
  Screenshots: `1a-tp-nonsense-1440-light.webp`, `1c-tp-nonsense-390-light.webp`.
- Real queries: "Hoi An" (Vietnam) gives "1 place match “Hoi An”, best first." (`1b-tp-real-hoian-1440-light.webp`);
  "temples" (Nepal) gives 15 places, "trekking" (Nepal) 60, "temples" (Thailand) 4, "pagoda" (Vietnam) 1 (Thien Mu
  Pagoda). `zqxwvkjhg` and `asdfghjklqw` give `match: "none"` with and without a country.
- **Caveat (data coverage, not a code fault):** with `country=Vietnam`, many real English queries now end in the empty
  state: "street food", "temples", "rice terraces", "cooking class", "Mekong Delta", "Ha Long Bay cruise", "sunrise
  trek" (all `match: "none"`, 0 places). The same words without a country return 11-60 places (for example "street
  food" 18, "temples" 60). "Ha Long" in Vietnam returns Hoi An as its only place. The Vietnam map shows no place markers
  on Dev, so few Vietnam places seem to have embeddings. Before the floor these queries showed the nearest places,
  which were unrelated. The floor works as designed. The Vietnam place coverage on Dev should get a follow-up check.
  Raw rows: `.tmp-session/S300/l1200-live/out/tp-api.json`, `tp-api2.json`.

## 2. Threshold in CIS admin settings

`https://aa-cis.lumiguides.it.com/admin/platform/settings?app=tripplanner&area=search&key=tripplanner.search.min_similarity`:
the TripPlanner tab, area "Search", 2 matching settings. Each row shows the value in force, the default, the allowed
range, "Never changed", and the Change and History buttons:

- "TripPlanner: minimum match score for planner search (English)" `tripplanner.search.min_similarity`: value in force
  0.35 score (default), allowed 0 – 0.9.
- "... (Vietnamese)" `tripplanner.search.min_similarity_vi`: 0.3 score (default), allowed 0 – 0.9.

The registry GET `/api/admin/settings/registry?app=tripplanner` answers the same values (`source: default`). Nothing
was changed. Screenshot: `2-cis-settings-min-similarity.webp`.

## 3. CIS Jobs "By" column

The `/admin/jobs` table was read at 1440, and every "By" cell was checked against `/\baa-\d+/i`:

| View | "By" cells | `aa-` hits | Rendered labels | Raw `created_by` from the API |
|---|---|---|---|---|
| default (newest) | 25 | 0 | Scheduler · ops external check / ops status sample / ai usage rollup / ... | new `scheduler:<kind>` values |
| `page=2` | 25 | 0 | Scheduler · ... | mix, incl. `scheduler:aa-1140`, `aa-1142`, `aa-1045`, `aa-1042`, `aa-816` |
| `page=3` | 25 | 0 | Scheduler · ... | mostly old `scheduler:aa-*` |
| `created_by=scheduler:aa-1140` | 25 | 0 | "Scheduler · ops status sample" | 2,078 old rows |
| `created_by=scheduler:aa-1003` | 25 | 0 | report email / report generate / kpi snapshot daily | 337 old rows (shared value, the row's kind wins) |
| `created_by=scheduler:aa-1093` | 1 | 0 | "Scheduler · tenant erasure saga" | 1 old row |
| `created_by=scheduler:ops-status-sample` | 25 | 0 | "Scheduler · ops status sample" | 41 new rows |

The page text outside the table had no `aa-<n>` either. The old values are still stored as `scheduler:aa-*`, as
designed, and the UI label helper relabels them. Screenshot `3-cis-jobs-old-principal-relabelled.webp` shows the old
`scheduler:aa-1140` rows. The filter box shows the value typed into the URL, and every "By" cell reads "Scheduler · ops
status sample".

## 4. Q10 copy

Booking admin (https://booking.lumiguides.it.com, AA-Booking #360):
- `/pricing/agency-tiers` banner: "... enter a new row with a later date. B2B rule in force: target margin 20%, ..." (a
  space between the sentences, no "date.B2B"). The tiers column header is "Waiting for approval"; "Pending rows" is
  gone.
- `/settings` deposit help: "... (a tour may have its own). Agency billing › Settings" (with a space).
- `/audit-log`: 50 "By" lines, all "By System" (no "BySystem"; no `By[A-Z0-9]` join on the page).
- Initials: 51 avatar cells on `/`, `/cases`, `/staff` and `/suppliers` (LH, EP, A, N, E, ZS ...). All are letters
  or "?", and none hold punctuation. The proposals page listed no "Traveller (B2C history)" row today, so that exact
  case was not seen live. It is covered by `ui/booking/initials.test.mjs` ("Traveller (B2C history)" → "TB").
- Screenshot: `4-booking-banner-and-audit-by.webp` (banner on top, audit log below).
- Outside Q10, noticed while there: the audit log shows full entity UUIDs under "Price list version" and "Trip plan"
  (6 lines) and a raw ISO time in the hold summary ("until 2026-12-03T09:46+00:00"). These are the audit's separate P2
  item (internal keys on staff screens, page note `booking-admin--b3-b2b-and-operations.md`), not the Q10 tour-name UUID.
  The Q10 tour-name UUID is the CRM tag reason below.

CRM web (https://portal.lumiguides.it.com, AA-Partner #428):
- Tag reasons: `/bff/trips/<id>/tags` was read for all 122 trips of the review-set agency. 33 trips carry system tags
  with `aa_tour` reasons, 165 reasons in total, and all 165 have a `title`. A trip page shows "From the AA tour
  Tropical Jewels: Bohol, Dumaguete and Siquijor — 6 Days" on all 5 system tags. No UUID is shown. Screenshot:
  `5-crm-trip-tag-reasons-tour-titles.webp`.
- `/settings` intro: "Everything about your agency account, grouped." The old "arrive with the next cards" text is gone.

Content studio (E2E tenant Atlas & Hearth, no API calls this month):
- `/portal/dashboard`: the plan card shows "Rewrites per month 200", and the quota card shows only "Rewrites used 0 /
  200". No "API Calls", "Rate limit" or "RPM" appears anywhere on the page.
- `/portal/account/billing`: no API-call usage, no rate limit and no API note (`billing-api-calls-note` count 0).
  "API calls" and "RPM" appear only in the plan comparison list (5,000 / 60 RPM, ...), which is kept on purpose (Partner
  implementation note: it describes the plan offer).
- Country names: Brand "Search data for your markets" lists "UAE", "Saudi Arabia", "Singapore", "Hong Kong" (no
  AE/SA/SG/HK). The Create › Social Posts warning reads "Your configured markets (UAE, Saudi Arabia, Singapore, Hong Kong)
  aren't supported for SEO research yet ...".
- Screenshot: `6-studio-usage-and-country-names.webp` (dashboard on top, Social Posts warning below).
- Not seen live: an agency with API calls this month (the only studio tenant has none), so the "show API/RPM when
  used" branch is covered only by the unit tests.

## 5. CI guards and merged PRs

Merged: CIS #1764 (06:33Z, `da9e7b07`), CIS #1765 (06:33Z, `6d4512a0`), Booking #369 (08:58Z, `f601a55b`), Partner
#435 (08:57Z, `a63575c0`). Also merged: Booking #360 (`77369169`), Partner #428 (`55eff7f8`), TripPlanner #317
(`1d07b098`).

Latest main CI (merge-queue runs, which hold main's head; all `completed/success`):

| Repo | Run | Head | Copy check | Issue-ID check |
|---|---|---|---|---|
| AA-Booking | 46610873975 | `f601a55b` (#369, main HEAD) | Frontend Build › "Kit core integrity (check-kit-copy.mjs)" runs `node ui/core/check-kit-copy.mjs --copy-text .`: success | node tests "no user-visible string in the staff app names an internal issue ID", "no file served as is ... names an internal issue ID": ok |
| AA-Partner | 46616641768 | `e6840358` (#437, main HEAD) | Web Build › "Kit core integrity (check-kit-copy.mjs)" runs `node app/_kit/core/check-kit-copy.mjs --copy-text .`: success | Unit Tests: `test_s298_no_issue_ids_in_setting_text.py`, `test_aa1096_settings_guides.py::test_labels_and_guides_carry_no_issue_ids_or_stage_codes`: PASSED |
| AA-CIS-App | 46613028208 | `7a3efa24` (#1769, main HEAD) | Frontend Build › "Kit core self-check" runs `node app/_kit/core/check-kit-copy.mjs --copy-text .`: success | Unit shard 1/4: `test_aa994_no_issue_ids_in_ui.py` (8 tests incl. `test_job_principals_never_name_an_issue`, `test_the_principal_pattern`): PASSED |
