---
id: ARCH-01-photo-delivery
title: Photo delivery without the CIS API host
description: Where every app builds or stores an AA photo URL on the CIS API host today, what the /content/photos route does, and the design that serves photos straight from the photos CDN (CloudFront + private S3) behind one CIS setting, cut into PR-sized slices with a live proof each.
type: explanation
status: draft
owner: nghiep
audience: [engineer, devops, cto, agent]
applies_to: [ecosystem, aa-cis-api, tripplanner-lambda, aa-tripplanner, aa-booking-api, aa-booking-admin, aa-crm-web, aa-website]
last_reviewed: 2026-12-27
review_every_days: 90
related: [ARCH-01-degraded-mode, OPS-03-game-day-cis-down, ARCH-01, AA-1480]
---

# Photo delivery without the CIS API host

AA photos are served through the CIS API host: every add-on shows an image whose URL is
`https://api-cis.lumiguides.it.com/content/photos/<id>?size=...`, and that route answers a 302 to the photos CDN. When
the CIS API is down, every photo breaks in TripPlanner, Booking and the CRM, although the bytes sit in S3 and the CDN
is up. The first CIS-down game day saw it on Dev: an AA photo URL answered 503 while the TripPlanner pages still
rendered ([game day audit](../audits/2026-12-24-S321-game-day-cis-down/README.md), finding F-2;
[degraded mode](degraded-mode.md) lines TP-C2 and BK-C3).

This page is phase 1 of the fix (design only, no code change). It holds:

1. [Inventory](#1-inventory): every place an app builds or stores a photo URL on the CIS API host.
2. [The /content/photos route today](#2-the-contentphotos-route-today).
3. [Target design](#3-target-design).
4. [Slices](#4-slices), each one PR, in order, with the live proof of each.
5. [Cost inputs](#5-cost-inputs) to fill from CloudWatch.

Code references point at `origin/main` of each repo on 2026-12-24: AA-CIS-App `2fb880422`, AA-TripPlanner-Web
`12ee29e`, AA-Booking `ce43af5b`, AA-Partner `19cf56c8`, AA-Website `9b82cea`, AA-CIS-Infra `dadfc7b9`.

## The short answer

The CDN already exists. AA-844 (S246) put CloudFront with origin access control in front of the bucket's `photos/`
prefix at `https://img.lumiguides.it.com` (AA-CIS-Infra `accounts/aa365/photos_cdn.tf`), and `curl -I` on that host
answers from CloudFront today. What is missing is that nobody hands the CDN URL to the browser: CIS publishes a
*path* (`/content/photos/<id>`), and each add-on glues the CIS API host in front of it. The fix is to publish the
final CDN URL per size from CIS (in the catalog views and in the CIS API answers), behind one CIS setting, and to make
each add-on use that URL as is.

## 1. Inventory

"Builds" = code that joins a host and a photo path. "Stores" = a URL with the CIS host written into a table.
"Passes" = the app shows a full URL it received from CIS, so it changes nothing once CIS sends the CDN URL.

### AA-CIS-App (the source)

| Where | What | Kind |
|---|---|---|
| `services/photos/sync.py:89` | `public_base()`: `PUBLIC_API_BASE`, code default the CIS API host. Every builder below uses it | builds |
| `api/migrations/290_photo_path_by_content.sql:28`, `:40` | `shared.v_tour_photos` / `shared.v_destination_photos`: `path = '/content/photos/' \|\| <canonical id>`; current bodies in `555_aa1435_tour_cover_choice.sql:112` and `562_aa1452_place_cover_choice.sql:134` (first written in `200_photo_read_views.sql:12`, `:20`) | path only |
| `api/migrations/225_catalog_views.sql:367`, `253_catalog_l4_read_model.sql:137` | `catalog.v_destination_photo`, `catalog.v_tour_photo` and `catalog.v_tour.cover_photo_path` pass the shared views' `path` to TripPlanner and Booking (grants `tripplanner`, `booking`) | path only |
| `services/photos/sync.py:688`, `:696`, `:706` | `fill_destination_covers` writes `shared.destinations.cover_image_url = <CIS host>/content/photos/<id>?size=large`; the CIS host prefix also marks a cover as job-owned (`:718`) | stores |
| `services/photos/place_cover.py:67`, `:89` | a staff cover choice stores the same URL form; `_url()` builds the picker URLs | stores, builds |
| `services/jobs/photo_destination_match_job.py:86`, `:259` | the cover preview compares against the same CIS-host prefix | builds |
| `services/photos/tour_cover.py:72` | tour cover picker URLs | builds |
| `api/routers/admin_photos.py:92` (`_photo`), `:253` (`_url`) | admin photo lists (`url_small`, `url_large`) | builds |
| `services/content_workspace/images.py:105` | `urls()`: hand-made tour photo picks (picks are stored by photo id, not URL) | builds |
| `api/routers/v1_tours.py:190` | the agency tour pool (`cover_image_url`, `cover_image_large_url`) the CRM studio marketplace shows | builds |
| `services/catalog_http/mapping.py:206`, `api/routers/catalog_http.py:188`, `:207` | the catalog HTTP API (`photo_base=public_base()`) the CRM reads with its M2M client | builds |
| `api/migrations/358_supply_content_ai_mark.sql:161` | `catalog.v_supply_content.photo_urls`: already CDN URLs | already right |

The CIS admin (`frontend/`) shows the URLs above through its own BFF. It is CIS itself, so it is out of scope: when
the CIS API is down the admin is down too.

### AA-TripPlanner-Web

State before slice 3 (live 25/12/2026). The browse API now reads the URLs from the catalog views and builds none.

| Where | What | Kind |
|---|---|---|
| `backend/config.py:105` | `CIS_PUBLIC_API_BASE`, default the CIS API host | builds |
| `backend/browse/catalog.py:301` | `photo_url(path, size)` = `{CIS_PUBLIC_API_BASE}{path}?size=`; called at `:384`, `:385`, `:557`, `:587`, `:588`, `:665`, `:733`, `:745` | builds |
| `backend/browse/covers.py:47`, `stops.py:80`, `tenant_tours.py:105`, `:204`, `:214` | the same helper for covers, stops and tenant tours | builds |
| `backend/browse/destinations.py:49` | `catalog.v_destination.cover_image_url` (the stored CIS-host URL above), shown by `frontend/components/DestinationPopup.tsx:58` | passes a stored URL |
| `frontend/lib/photoResolve.ts:1`, `:105` | at ISR render, follows the CIS 302 for the hero and first-row photos to put the CDN file URL in the page; every other photo keeps the CIS URL | works around |
| `frontend/lib/photoResolve.ts:86`, `frontend/next.config.mjs:50`, `:89` | `/photo-cdn/*` same-origin proxy to the photos CDN (AA-CIS-Infra `tripplanner_web_edge.tf:187`) | already right |
| `frontend/app/tours/[slug]/page.tsx:47`, `frontend/app/destinations/[country]/page.tsx:78` | `og:image` = the browse API `cover_url` (CIS host) | passes |

### AA-Booking

State before slice 4 (live 25/12/2026). `CIS_MEDIA_URL` and `cisPhotoUrl` no longer exist; `CisPhoto` takes a URL.

| Where | What | Kind |
|---|---|---|
| `frontend/lib/config.ts:52` | `CIS_MEDIA_URL` = the CIS API URL | builds |
| `frontend/ui/booking/CisPhoto.tsx:19`, `:62` | `cisPhotoUrl(path, size)` = `{CIS_MEDIA_URL}{path}?size=`; every staff admin photo goes through `CisPhoto` (trip plans, countries, destinations, cases) | builds |
| `backend/app/catalog/trip_plans.py:102`, `:138`, `:413`, `:597`; `backend/app/catalog/geo.py:77`, `:185`, `:292`, `:425` | the API returns view `path` / `cover_photo_path` (and `cover_image_url`) for the frontend to build on | path only |
| `backend/app/b2b/vouchers.py` | B2B vouchers carry no photo | none |

### AA-Partner (CRM web and the Content studio)

| Where | What | Kind |
|---|---|---|
| `web/app/(studio)/portal/_components/marketplace/marketplaceApi.ts:37`, `TourCard.tsx:71`, `TourDrawer.tsx:136`, `CatalogBrowse.tsx:235` | the studio marketplace shows `cover_image_url` / `cover_image_large_url` from CIS `/v1` (the pool above) | passes |
| `web/lib/studio/tours.ts:184` | `coverSrcSet` over the two rendition URLs | passes |
| `api/app/catalog/*` | the CRM's hourly AA tour cache stores no photo URL | none |

The CRM builds no photo URL itself. Its photos come from CIS answers, so they follow the CIS URL builder. The studio
pages proxy to CIS and are down anyway while CIS is down (degraded mode CRM-C2).

### AA-Website

No AA photo: the site uses its own static assets and never calls CIS (degraded mode: "Website: Nothing").

### Infra

- API Gateway `GET /content/{content_proxy+}` carries the photo route with its own rate and burst
  (`accounts/aa365/variables.tf:357`, `:363`).
- `accounts/aa365/photos_cdn.tf`: the photos CDN (below).

## 2. The /content/photos route today

`GET /content/photos/{photo_id}?size=large|medium|small|original`, AA-CIS-App `api/routers/admin_photos.py:781`
(router `public_router`, `:70`; mounted in `api/main.py:476`).

| Aspect | Today |
|---|---|
| Auth | None. API Gateway `/content/*` has no authorizer; the route has no dependency. |
| Read | One row of `shared.place_photo` by id, `status <> 'rejected'`; columns `s3_key_large`, `s3_key_medium`, `s3_key_small`, `s3_key_original`, `sha256`. Unknown id, rejected photo or no file of that size: 404. |
| Sizes | Pre-generated at sync: WebP `large` 1600 w, `medium` 960 w, `small` 600 w (`services/photos/render.py:27`), plus the Drive original. `medium` falls back to `large` until the backfill rendered it (`services/photos/sync.py:67`, `SIZE_FALLBACK`). `original` is never a fallback. |
| Storage key | `photos/<country slug>/<drive file id>-<1600\|960\|600>.webp` and `photos/<slug>/<drive file id>-orig.<ext>` in the bronze bucket (`services/photos/sync.py:124`), uploaded with `Cache-Control: public, max-age=31536000` (`:379`, `:385`). |
| 302 target (CDN on) | `https://img.lumiguides.it.com/<slug>/<file>?v=<sha256[:12]>` (`cdn_url`, `services/photos/sync.py:111`; base from `PHOTO_CDN_BASE`, code default that host), with `Cache-Control: public, max-age=86400` on the redirect. |
| 302 target (CDN off) | `PHOTO_CDN_BASE=off`, or a key outside `photos/`: a 1-hour presigned S3 URL, redirect cached `max-age=3000`. |
| Private photos | None behind this route: every photo with a file and a status other than `rejected` (matched, unmatched, error, gone) is public, the original included. A rejected photo is 404 here, but a CDN URL handed out before the reject keeps working because the object stays in S3 (comment at `admin_photos.py:34`). |

The photos CDN (AA-CIS-Infra `accounts/aa365/photos_cdn.tf`, AA-844):

- CloudFront with origin access control (SigV4) to the bronze bucket, `origin_path = /photos`, so a viewer path can
  only reach `photos/*`. The bucket stays private (Block Public Access on); one bucket-policy statement lets the
  CloudFront service principal read `photos/*`, conditioned on this distribution. No ListBucket: a missing key is 403.
- Cache key = path + query string `v` only; no cookies or headers. TTL min 1 day, default and max 1 year (literals in
  `aws_cloudfront_cache_policy.photos_cdn`). Response headers: nosniff + HSTS, no Cache-Control override.
- Price class `PriceClass_100` (variable `photos_cdn_price_class`), no access logs, no WAF.

## 3. Target design

### 3.1 One URL, built once, by CIS

CIS publishes the final URL of every photo size; no add-on joins a host and a path any more.

- **URL shape:** `https://img.lumiguides.it.com/<country slug>/<drive file id>-<1600|960|600>.webp?v=<sha256[:12]>`,
  the same URL the route redirects to today. The `v` parameter changes when a Drive edit overwrites the same key, so
  the long edge cache never serves an old picture.
- **Catalog views (TripPlanner and Booking read these):** `shared.v_tour_photos` and `shared.v_destination_photos`
  gain `url_large`, `url_medium`, `url_small`; `catalog.v_tour_photo` and `catalog.v_destination_photo` pass them
  through; `catalog.v_tour` and `catalog.v_destination` gain `cover_url_large`, `cover_url_medium`,
  `cover_url_small`. New columns go at the end of each view; `path` and `cover_photo_path` stay unchanged (the
  `/content/photos/<canonical id>` path is still the identity readers deduplicate on, `services/catalog_http/mapping.py`
  comment at `:298`).
- **One SQL function builds them:** `shared.photo_public_url(photo_id, size, s3_key_large, s3_key_medium,
  s3_key_small, sha256, public_host)`, IMMUTABLE, owned by `cis_owner`. The views read the photo row and the switch
  (one-row view `shared.v_photo_public_host`) and hand the values over; the function reads no table, because
  PostgreSQL runs a function called in a view as the querying role (`booking`, `tripplanner`), which may not read
  `shared.place_photo`. It returns the CDN URL (with the `medium` -> `large` fallback), or the legacy CIS route URL
  when the switch says so, when the photo has no file of that size, or when its key is not a plain `photos/` key. It
  never returns a URL for `original` (see 3.4).
- **One Python builder:** `services/photos/urls.py` (`photo_url(photo, size)`), the only place CIS code builds a photo
  URL. `admin_photos._photo` / `_url`, `tour_cover._url`, `place_cover._url`, `content_workspace.images.urls`,
  `v1_tours._pool_facets` and `catalog_http.mapping` use it. An integration test asserts that the Python builder and
  the SQL function give the same URL for the same row over every fallback; a unit test fails when another CIS module
  writes the route into a URL. Two readers cannot see the photo row: the agency pool reads it on the main pool after
  the tenant block, and the catalog HTTP API (role `aa_app_user`) serves the view's `url_large`, the same SQL
  function. While the switch is `cis_api` no extra row is read.
- **Stored covers (`shared.destinations.cover_image_url`):** no data migration. The stored value keeps its current
  form, so the "job-owned cover" test (`sync.py:718`, `photo_destination_match_job.py:92`) keeps working unchanged.
  `catalog.v_destination.cover_url_*` is computed from the cover photo id instead (the chosen
  `destinations.cover_photo_id`, else the position-1 photo of `shared.v_destination_photos`). A cover URL a person
  typed by hand (another host) is passed as is.

### 3.2 The switch: one CIS setting

`cis.photos.public_host`, a CIS Platform setting (`shared.setting_definition` + value row, administrator role, audited,
EN + VI guide like `cis.photos.sync_max_file_mb` in CIS 544), values:

| Value | URLs the views and the CIS API hand out |
|---|---|
| `cis_api` (seeded default, today's behaviour) | `<CIS API host>/content/photos/<id>?size=<size>` |
| `cdn` | `https://img.lumiguides.it.com/<slug>/<file>?v=<sha12>` |

- The views and the Python builder read the same setting row; the compiled default is `cis_api`, so the code
  ships with no behaviour change, and the flip to `cdn` is a settings change after the consumers moved.
- Switching back is setting `cis_api` again. The legacy route stays in service the whole time (scope item 3 of the
  issue), so both URL forms always work; only the CIS-down resilience goes away while it is `cis_api`.
- The host names are not settings: the CDN host is `PHOTO_CDN_BASE` (code default, Terraform output
  `photos_cdn_host`) and the CIS host is `PUBLIC_API_BASE`, as today. The SQL function holds the same two defaults;
  the unit test above fails if they drift.
- Caveat: TripPlanner ISR pages and browser caches keep the URL they already got. A switch back reaches those pages at
  their next revalidation, not at once. Both URL forms keep working, so nothing breaks in between.

### 3.3 Cache policy

- Keep the current CDN behaviour: cache key path + `v`, objects `max-age=31536000`, no Cache-Control override (an
  override would also apply to a 403 for a key not synced yet).
- Infra: the three TTLs of `aws_cloudfront_cache_policy.photos_cdn` become Terraform variables
  (`photos_cdn_min_ttl`, `photos_cdn_default_ttl`, `photos_cdn_max_ttl`) with today's values as defaults, so the plan
  shows no change. No new number in app code.
- The legacy route keeps its redirect `max-age` values unchanged (existing literals, not new ones). If the route
  outlives the cutover, moving them to settings is a follow-up.
- Price class stays `PriceClass_100` in this work. `PriceClass_200` adds Asia edges (most travellers) at a higher
  per-GB price; it is a one-variable change for the tech lead to decide from the cost table in section 5.

### 3.4 Private, rejected and original photos

- No photo on this path is private today (section 2), so no signed URL is needed. Signed CloudFront URLs (key group,
  private key in Secrets Manager, rotation) would add cost and moving parts for no reader that needs them.
- **Originals stay on CIS.** `size=original` (up to 14 MB, may carry camera metadata) is never handed out as a CDN
  URL. The route keeps serving it for staff. Whether the route should also stop serving originals to the public is a
  separate question for the tech lead (follow-up), not part of this cutover.
- **Rejected photos:** after the cutover a reject must also stop the CDN URL, because the 302 no longer sits in
  between. Slice 2 adds to the reject path: the views drop the row at once (they already filter on status), and a
  CloudFront invalidation of `/<slug>/<file>-*` follows, the same pattern `supply_media_purge_job.py:57` uses
  (`PHOTO_CDN_DISTRIBUTION_ID`; CIS `services/photos/cdn_invalidation.py`, after the answer, an error is only logged).
  It runs in the CIS **API** task, after the answer.
- **A rejected photo is closed at the source** (live on Dev since 26/12/2026, CIS 572). An invalidation alone only empties
  the edge caches: CloudFront would read the file from S3 again. So each file of a rejected photo gets the S3 object tag
  `aa-photo-access=rejected`, the bucket policy denies tagged files to the CDN (AA-CIS-Infra
  `accounts/aa365/photos_cdn.tf`), and its edge copies are invalidated. An undo removes the tag and invalidates again.
  - Photos with the same bytes share their files: a file is closed only when a rejected photo uses it and no live one does.
  - `shared.place_photo.cdn_in_sync` marks the photos to check. A failed S3 call never fails the reject: the last step of
    every `photo_sync` job checks the photo again and reports it (`reject_tags`: pending, checked, closed, failed).
  - Live proof: one photo answered 200, then 403 six seconds after the reject, then 200 after the undo. One sync closed
    the 278 photos rejected earlier, 0 failed.
- Photos that never were AA catalog photos (agency uploads, traveller photos, Academy videos) use their own presigned
  S3 paths in the CRM and are not touched.

### 3.5 Image sizes: pre-generated

Keep the three pre-generated WebP renditions (1600, 960, 600 w) made at sync. On-the-fly resizing (an image Lambda or
CloudFront Functions in front of the bucket) is not needed: every screen today uses one of the three widths, and it
would add a compute path, cold starts and a new cost line. A new size, if ever needed, is a new rendition plus a
backfill, like `medium` was (AA-995).

### 3.6 What each add-on does after the cutover

| App | Change |
|---|---|
| TripPlanner | The browse Lambda reads `url_*` / `cover_url_*` from the catalog views instead of calling `photo_url(path)`; `CIS_PUBLIC_API_BASE` stays only for the tour preview and Web Vitals. `photoResolve` has nothing left to resolve (the URL is already the CDN file); it keeps the `/photo-cdn/*` same-origin rewrite. |
| Booking | The API returns `cover_url_small` / `cover_url_large` (and `url_*` per photo) next to the paths; `CisPhoto` takes a URL; `CIS_MEDIA_URL` goes away. |
| CRM | No code change: the studio pool and catalog HTTP answers carry the CDN URL once CIS flips. CSP already allows any `https:` image (`web/lib/securityHeaders.ts:83`); same in Booking and TripPlanner. |
| Website | Nothing. |

## 4. Slices

Each slice is one PR in one repo, in this order. Slices 3, 4 and 5 can ship in one wave after slice 2.

Progress, 26/12/2026: slices 1 to 6 are live on Dev. `cis.photos.public_host` is `cdn`: the 4,159 photo links of
`catalog.v_tour_photo` point at `img.lumiguides.it.com`, and TripPlanner tour pages and the Booking trip plan and country
pages load their photos from there. A cached TripPlanner page keeps the old address until its next revalidation (30
minutes). Slice 7, the CIS-down drill, passed on 26/12/2026
([audit](../audits/2026-12-26-S324-game-day-photos/README.md)).

| # | Repo | Slice | Live proof |
|---|---|---|---|
| 1 | AA-CIS-Infra | TTL variables for the photos cache policy (3.3); output `photos_cdn_host` for the apps (already in `outputs_inventory.tf:99`, check). | `terraform plan` shows no change; `curl -sI https://img.lumiguides.it.com/<a known key>` answers 200 from CloudFront with `x-cache`. |
| 2a | AA-CIS-App | Migration (contract: function + views + settings seed row): `shared.photo_public_url`, the `url_*` / `cover_url_*` view columns, the `cis.photos.public_host` definition seeded `cis_api`; DM-7.1 needs no row (no new table). | The migration-apply run shows it applied; `SELECT url_large FROM catalog.v_tour_photo LIMIT 1` returns the CIS route URL (switch still `cis_api`). |
| 2b | AA-CIS-App | `services/photos/urls.py` and every CIS builder moved to it (3.1); the reject invalidation (3.4); the parity test SQL vs Python; catalog contracts `catalog.tour` / `catalog.http` add the URL fields (minor version). | Deploy COMPLETED; `GET /v1/...` pool and `GET /admin/photos` answer the same URLs as before; the parity test is green in CI. |
| 3 | AA-TripPlanner-Web | Browse Lambda reads `url_*` / `cover_url_*`; drops `photo_url(path)`; destination popup and `og:image` use the view URL. | With the switch still `cis_api`, a tour page shows photos (URLs on the CIS host, as before). |
| 4 | AA-Booking | API returns the URL fields; `CisPhoto` takes a URL; `CIS_MEDIA_URL` removed. | Staff admin trip plan list and country pages show photos. |
| 5 | each add-on repo | CI check: a unit test per repo (TripPlanner, Booking, Partner) that fails when source code joins a configured CIS host with a `/content/photos` path or keeps `CIS_MEDIA_URL`; plus a TripPlanner ready-check probe that the first catalog photo URL is not on the CIS API host (degraded mode follow-up 4). Per-repo tests, no org-level resource. | The check is green in CI of each repo; a test commit that adds `CIS_API + "/content/photos/"` turns it red. |
| 6 | (setting, no PR) | Only after the decision of section 3.4 on making a rejected photo's object unreadable is taken and shipped. Flip `cis.photos.public_host` to `cdn` from CIS Platform settings (orchestrator, audited). | `catalog.v_tour_photo.url_large` starts with the CDN host; a TripPlanner tour page and the Booking admin load images from `img.lumiguides.it.com` (DevTools / curl of the page). |
| 7 | (drill) | Repeat the [CIS-down game day](../ops/runbooks/game-day-cis-down.md) with the CIS API scaled to 0 (tech lead confirms the scale-down). | TP-2 and BK-2 show photos while CIS answers 503; the audit records it and degraded mode lines TP-C2 and BK-C3 move to "holds today". This is the Done-when proof of the issue. |

After step 7 and one day of traffic, fill section 5 (Done-when: cost and cache numbers recorded).

Not in these slices: removing the legacy route (keep it until no stored URL or cached page points at it; a later
clean-up), moving the route's redirect `max-age` to settings, and the price class decision.

## 5. Cost inputs

Measured on 27/12/2026 for the 24 hours before and after the switch (26/12/2026 08:40Z). Dev traffic is mostly our own
checks, so the counts show the direction, not a price per visitor. CloudFront metrics are in `us-east-1`, dimension
`DistributionId` (Terraform output) and `Region=Global`.

| Input | Source | Before (1 day) | After (1 day) |
|---|---|---|---|
| CDN requests | CloudWatch `AWS/CloudFront` `Requests`, Sum | 922 | 1,821 |
| CDN bytes out | CloudWatch `AWS/CloudFront` `BytesDownloaded`, Sum | 61 MB | 126 MB |
| CDN 4xx / 5xx rate | `4xxErrorRate`, `5xxErrorRate`, weighted by requests | 0.5% / 0% | 2.8% / 0% |
| CDN cache hit ratio | CloudFront console, Reports, Cache statistics (free), whole hours from 09:00Z | 93.2% (894 hits, 60 misses, 5 errors) | 84.9% (1,603 hits, 235 misses, 51 errors) |
| CIS photo route hits | CIS API log group, lines with `/content/photos/` | 1,034 | 12, all in the second minute after the switch |
| TripPlanner web requests, all paths | the TripPlanner web distribution (CloudWatch does not split by path, so `/photo-cdn/*` alone is not known) | 3,495 | 7,757 |
| S3 GET, whole account | Cost Explorer, `USW1-Requests-Tier2` (not split by bucket), 25/12 and 26/12 UTC | 9,548 (0.004 USD) | 10,295 (0.005 USD) |
| CloudFront cost, whole account | Cost Explorer, by usage type, 25/12 and 26/12 UTC, still estimated | 0.018 USD | 0.014 USD |

What it says:

- The old route is unused: from 1,034 log lines to 12, and none after 26/12/2026 08:41Z.
- CDN requests did not stay the same as expected but doubled, like all TripPlanner traffic that day (our own checks).
- The cost is a cent or two a day. All of it is CloudFront function runs of the web distributions and transfer back to the
  origin; photo requests and bytes are inside the free tier.
- The hit ratio is lower in the day after the switch than in the day before (84.9% against 93.2%). The report does not say
  why; at this traffic one page of photos that were never asked for before moves it. Read it again under real traffic.
- About 51 CDN answers were 4xx, in bursts; which pages asked is not known (no access log). On 27/12/2026, 17 Booking and
  TripPlanner pages were opened: 101 photos loaded, none refused. A rejected photo answers 403 on purpose (3.4).

## Should know

- The game day finding is real but narrower than "photos are not on a CDN": the CDN has served the bytes since AA-844.
  Only the hop through the CIS API host is the single point of failure.
- `catalog.v_supply_content.photo_urls` already carries CDN URLs: supply photos keep working when CIS is down.
- Readiness (`api/core/readiness.py:44`) lists the photo route's dependency on migration 301. Slice 2a does not raise
  it: no CIS code reads the new function or columns yet.
- Account ids, distribution ids and ARNs are not written here: read them from Terraform outputs.
