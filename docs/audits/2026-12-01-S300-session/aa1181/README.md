# AA-1181 follow-ups: live proof of (d) and (b), photo credits (f), nearest photos (O8)

Session S300, lane l1181, 1 December 2026 (UTC 23:39 on 30 November to 00:30). Tester: the orchestrating agent's lane,
signed in to the CIS admin as the Dev-only E2E owner (root ADR 0006a A10h; managed login, e-mail code from the E2E
mailbox). Live CIS API and admin `4a7cdc82` (main before this lane's PR). 1440 px light unless named.

Settings read before the run (read only): `GET /admin/content-workspace/options` → `two_person_publish: false`, so
one person may publish a hand-made tour and its facts draft on Dev; the publish was not gated by a second person.

## Dev data created

| What | Key | State at the end |
|---|---|---|
| Hand-made tour "SYNTHETIC S300 AA-1181 Taiwan old towns and mountain lakes (live check, not real)", Taiwan, 3 days, supplier "SYNTHETIC S248 Supplier" | tour `80072396-bcd1-490c-a566-e417583237d9`, catalog key `07d2d49d-332c-4204-ab5f-310c6c2c562d` | **published** (live on TripPlanner Dev), facts draft published once (History: 3 changes) |
| Its picks from the photo library: a cover (Alishan) and 5 day photos (Anping, Tainan, Alishan x2, Sun Moon Lake) | `shared.place_photo` ids, no new photo | — |
| One wording version v1 (customer text), checks run 5 times | `generated_content` `88ba0176-…` | live |

To retire after the issue closes: Content workspace › the tour › retire (or `POST …/status` trash), which writes a
lifecycle event and purges TripPlanner.

Paid calls: 5 re-validation runs of the wording (judge + brand audit through the Model Gateway, logged in
`shared.llm_call_log`); the run log shows 0.0017 USD for one run, about 0.01 USD for the five.

## (b) TripPlanner preview link of a real hand-made tour with images: PASS

| Check | Result | Files |
|---|---|---|
| Editor side panel "Preview on TripPlanner" › Make a preview link → a link to `https://tripplanner.lumiguides.it.com/preview/tours/tp1.…` with its expiry (30 min) | **PASS** | `b4-cis-preview-panel.png` |
| TripPlanner page: banner "Preview — not published … booking is off. The link works until 00:10 UTC … or until the tour is changed", the draft name and summary, **6 photos** (cover Alishan + the 5 day photos, gallery), 3 days with their places, Duration / Places (4) / Best time / Group size, the "Preview" card instead of booking actions, no booking button | **PASS** | `b1-tripplanner-preview-1440-light.png`, `b2-…-390-light.png`, `b3-…-1440-dark.png` |
| Response headers of the TripPlanner page (1440 light, 390, dark): `x-robots-tag: noindex, nofollow, noarchive`, `cache-control: private, no-store, max-age=0`, `referrer-policy: no-referrer`; `<meta name="robots" content="noindex, nofollow, nocache">` | **PASS** | — |
| CIS `GET /content/tour-previews/<token>`: 200, `cache-control: no-store`, `x-robots-tag: noindex, nofollow`, `referrer-policy: no-referrer`; body: country Taiwan, `cover_photo_path` = the picked cover, `photo_count` 6, 3 days, 4 places, `from_price` null. A made-up token: 404 | **PASS** | — |
| The same link after the tour changed (facts saved): CIS 410, TripPlanner 404 page | **PASS** | — |
| Console errors 0, failing requests 0, no horizontal overflow at 390 px | **PASS** | — |

## (d) Facts draft of a published hand-made tour: PASS

Steps: the tour was made in the Content workspace (create, places from the catalog picker, cover picked in the photo
library in the UI, day photos), the customer wording completed, **Run checks** (passed on the fifth run, see F1),
**Publish** → state `live`. Then on the published tour, Facts › "What is not included" › quick add "Tips", reason
"S300 live check of AA-1181 slice d: tips are not included (synthetic change)", **Save as draft for review**.

| Check | Result | Files |
|---|---|---|
| Published editor: badge PUBLISHED, the notice "A change to its facts is saved as a draft that waits for review: customers keep seeing the published facts…", the save button reads **Save as draft for review** | **PASS** | `d1-published-editor.png`, `d0-wording-checks-passed.png` |
| After the save: the panel **Draft pending review** above the tabs: who saved it and why, "Customers still see the published facts", the diff row What is not included: "International flights Travel insurance" → "… Tips", **Publish the draft** / **Discard the draft** | **PASS** | `d2-draft-pending-review.png`, `d3-draft-panel.png` |
| API: `GET /admin/content-workspace/tours/{id}` → `state: live_changes`, `facts_draft` {kind workspace, author, editors, reason, version}; `GET /admin/tours/{id}/fact-draft` → 200, `draft.kind: workspace`, `fields[0]` exclusions with before / after | **PASS** | — |
| The public TripPlanner tour page still lists Not included: International flights, Travel insurance (no Tips) while the draft waits | **PASS** | `d4-public-page-keeps-published-facts.png` |
| **Publish the draft** (one person, switch off): `state: live`, `facts_draft: null`, served exclusions `[International flights, Travel insurance, Tips]`; History tab: Change 3 "Changed: exclusions, manual_facts" with the reason; raw revisions API: revision 3 `staff_edit` with the reason | **PASS** | `d5-history-after-draft-publish.png` |
| Public TripPlanner page after the draft publish (23:59 UTC): still the old list at 00:12; "Tips" listed at 00:15, after the page cache refreshed (no purge, see F2) | **PASS** (eventually) | `d6-public-page-after-cache-refresh.png` |
| Console errors 0, failing requests 0 (Sentry beacons aside) | **PASS** | — |

Not checked: the two-person path (switch off on Dev: a second person publishing the draft is covered by the
integration tests of slice d, not live).

## (f) Empty photo credits: cause found, fixed in code (CIS PR of this lane)

- **Cause: the data was never captured.** Nothing writes `shared.place_photo.credit`: the photo sync (AA-708) stores
  the files, sizes and matches and never read who made a photo. The API returns `credit: null`, and the picker
  correctly hides "Photo: <credit>" when there is none (`f1-cover-picked-no-credit.png`). Not a UI bug.
- **Where credits are:** inside the image files (EXIF Artist / Copyright, IPTC By-line / Credit / Copyright Notice,
  XMP creator / rights / credit), not in Drive fields the sync can read with its API key. Sample of stored originals
  (4 per country, 28 files, read-only S3 reads): 4 name someone ("Atamvir Singh Multani", "f11photo / Shutterstock",
  "Chaplygina Anna", "nattanai chimjanon/Alamy Stock Photo"); 24 carry nothing.
- **Fix:** the sync reads the credit of every file it downloads; a one-off script fills the photos stored before
  from the stored originals (DRY RUN first). Most photos will still have no credit (their files name nobody).

## O8: the library suggests the photos nearest to the tour's places: fixed in code

Before: after the photos of the day places, the library listed photos alphabetically by place (for this Taiwan tour:
Alangyi Historic Trail, Batongguan, Caoling… before Alishan; for a Thailand tour with the country filter off: Taiwan,
Korea, Mongolia…) — `o8-library-order-before-fix.png`. After the fix the order is: photos of the day places, an exact
place match, then nearest first (distance from the tour's places, looked up in the tour's country), with
"N km from the tour" under each photo; checked on Postgres by an integration test. Live check after deploy below.

## Findings

- **F1 — "Run checks" of a hand edit fails on the article "a" (FIXED in the lane's CIS PR).** The re-validation reads
  the brand rule's forbidden words on a connection without a jsonb codec, so the list arrived as JSON text and was
  read character by character: every letter became a forbidden "word" and any standalone "a", "is", "as" in the copy
  fired FORBIDDEN_WORD. Live: the same draft failed three times with FORBIDDEN_WORD and passed once the copy had no
  one-letter word. It blocks the first publish of every hand-made tour whose wording uses "a".
- **F2 — a published facts draft reaches the TripPlanner page only after its 30-minute cache.** The purge
  (`tripplanner_purge`) runs on lifecycle events (publish, retire); a facts-draft publish (and a sheet-draft publish)
  writes the served columns without one, so the public page kept "International flights, Travel insurance" after the
  draft was published until the cache refreshed (about 15 minutes here, at most 30). Follow-up, not fixed here.
- **O-1 — the draft panel and the History tab name the author as `admin:<uuid>`**, not the person's name
  (`d3-draft-panel.png`, `d5-history-after-draft-publish.png`). Follow-up.

## Live checks after the CIS PR deploys (for the orchestrator)

1. Backfill DRY RUN, then apply: `scripts/aa1181/photo_credit_backfill.py` (see the lane report for the command).
2. `GET /admin/content-workspace/photos?country=CN&limit=24` (admin) → items with `credit` where the file names one.
3. `GET /admin/content-workspace/photos?place=Alishan&near_country=TW&limit=24` → after the Alishan photos,
   `distance_km` ascending; the image picker of the SYNTHETIC S300 tour shows "N km from the tour" captions.
4. "Run checks" on a hand edit whose text has the article "a" passes FORBIDDEN_WORD.

## Preview map (S300 evening): FAIL, the map of a preview page can never load

The "Where you go" box in `b1-…-1440-light.png` and `b3-…-1440-dark.webp` is empty with a broken-image corner icon. The
(b) table above did not look at it. Checked from code and on the live published pages (read only: page loads, GETs). No
new preview link was made.

| Check | Result | Evidence |
|---|---|---|
| The preview has coordinates: CIS `services/content_workspace/preview.py:224-232` sends `lat`, `lng`, `located_by`, `precision` per place from the catalog; TripPlanner `lib/tourPreview.ts:171` passes `places` through; `routePoints` (`lib/tourMap.ts:22-33`) keeps only places with lat/lng, and the preview lists 4 numbered places, so the map URL was built | **PASS** (data is there) | `b1` place list 1–4 |
| Why `b1`/`b3` are empty: the map is a `NearViewImage` (AA-995) that sets `src` only within 300 px of the viewport; the lane script took `fullPage` at 1440x1000 without scrolling, and the map sits about 1600 px down. Repeated on a live published tour (`/tours/taiwan-lakes-trains-and-temples-9-days-taiwan-300f1118`): before scrolling `src=null` and no Mapbox request; after scrolling Mapbox 200 `image/png`, `naturalWidth` 1600 | screenshot artefact | `s300-preview-map-1-published-loads.webp` |
| Even when scrolled, the preview map fails: the public Mapbox token is URL-restricted. The same static-map URL: Referer `https://tripplanner.lumiguides.it.com/` → **200** image/png (107 KB); no Referer → **403**; another site's Referer → **403**. `/preview/*` sends `Referrer-Policy: no-referrer` (`frontend/next.config.mjs:68`) plus the meta `referrer: "no-referrer"` (`app/preview/tours/[token]/page.tsx:19`), so the browser sends no Referer on the map image. Live repro: the published page with that header applied on the client only → the map request goes out with `referer=(none)` and the image ends broken (`naturalWidth` 0) | **FAIL** | `s300-preview-map-2-no-referrer-403.webp` |

Root cause: the AA-1181 (b) rule "the token in the URL never leaves in a Referer" was applied page-wide as
`no-referrer`, which also strips the origin that the Mapbox token's URL restriction needs. The preview "laid out exactly
like its public tour page" can therefore never show its map. The photos still load because they are same-origin
(`/photo-cdn` rewrite).

Proposed fix (not applied): send only the origin on the map image, which still never leaks the token path. In
`frontend/components/site/StaticMap.tsx:39` pass `referrerPolicy="strict-origin"` to `NearViewImage` (it spreads
`...rest` onto both the `<img>` and the `<noscript>` copy, `NearViewImage.tsx:55-66`). An element's `referrerpolicy` overrides
the document policy. Published pages already send only the origin cross-origin (`strict-origin-when-cross-origin`,
`next.config.mjs:37`), so they do not change. Add a test in `lib/tourPreview.test.ts` that the static map renders with
`referrerPolicy="strict-origin"`. Another option is `strict-origin` for the whole `/preview/*` header and meta, which is
also token-safe but broader. Also: the UI checks of a page with a map should scroll the map into view and check
`naturalWidth > 0` before a full-page shot.

## Live checks after deploy (S300 evening)

1 December 2026, about 19:10 local. Read only: page loads and GETs through Playwright, signed in as the Dev-only E2E
CIS admin (`cis-admin`, a read-only session); every non-GET request of the browser was aborted by the script (only the
admin's own `POST /api/auth/refresh` was attempted, and refused). Live CIS API `5d73bcc3` (`/health` `git_sha`), admin
`7a3efa24`; the lane's CIS PR (#1757, `b393a62f`) is an ancestor of both. 1440 px light.

| # | Check | Result | Observation |
|---|---|---|---|
| 1 | Photo credit backfill (`scripts/aa1181/photo_credit_backfill.py`) | **Ran (data), output not filed** | No DRY RUN / apply output in this folder or in `.tmp-session/S300` (only the script copy and the PR body). The live data shows it ran: credits are present on photos stored before the fix, and the last `photo_sync` jobs (scheduler, 30 Nov 21:09 UTC, before the deploy) downloaded 0 files, so no sync wrote them. The run's aggregate output (rows read / credits found / written per country) should be added here. |
| 2 | `GET /api/admin/content-workspace/photos?country=CN&limit=24` | **PASS** | 200, `available: true`, 24 items (the search limit setting caps at 24; `limit=200` also returns 24); **6 of 24 carry a non-empty `credit`**. Across the CN, Alishan and all-countries answers: 11 distinct credits (agency lines such as "… / Shutterstock", personal names, one Chinese-script credit kept intact). |
| 3a | `GET …/photos?place=Alishan&near_country=TW&limit=24` | **PASS** | 200, 24 items: 3 Alishan photos first (`distance_km` 0), then `distance_km` ascending 2, 12, 13, 13, 15, 15, 16 ×5, 17, 18 ×3, 29, 34, 34, 34, 35, 35 (Alishan National Forest, Shizhuo, Sun Link Sea, Paiyun Lodge, Jade Mountain, Danayigu, Xitou, Jiaming Lake, Xiangyang). 7 of 24 with a credit. |
| 3b | Image picker of the SYNTHETIC S300 AA-1181 Taiwan tour | **NOT-TESTABLE on that tour** | The tour is now retired (badge "Deleted", `state: retired`, `editable: false`, `locked: true`), so the editor is read-only and the picker buttons are not rendered (`g2-synthetic-tour-retired-readonly.webp`). Substitute, view only: an **unsaved** new-tour form (country Taiwan, day 1 place Alishan from the catalog picker, "Add photos" opened; no Create / Save, nothing sent): the library shows "N km from the tour" under each photo in the API order (none under the 0 km Alishan photos, by design), `g1-library-km-captions.webp`. **PASS** for the captions. |
| 4 | Article "a" fix (FORBIDDEN_WORD) | **Code live: PASS; behaviour: NOT-TESTABLE read-only** | `api/routers/admin_pipeline/_revalidate.py:125` passes `parse_forbidden_words(_br.get("forbidden_words"))` (`services/content_generation/forbidden_words.py:84`, JSON text decoded to a list) in the deployed SHA. The only stored check result (`GET /admin/tours/80072396…/versions/1`: `failure_codes: []`, brand audit pass) is the lane's fifth run before the deploy, on copy that had no one-letter word, so it proves nothing about the fix. Needs one "Run checks" on a hand edit whose copy has "a" (a paid write, ~0.002 USD: the orchestrator's call). |

### New finding

- **F3 — a credit with a "©" written as UTF-8 in EXIF shows as "Â Neil Wade".** Live on two Jade Mountain photos
  ("Photo: Â Neil Wade", `g1-library-km-captions.webp`). Cause: Pillow decodes EXIF ASCII tags (Artist, Copyright)
  as Latin-1, so the UTF-8 bytes of "©" arrive as "Â©"; `_text` (`services/photos/credit.py:85-97`) only re-decodes
  `bytes`, so the `str` from `exif.get(...)` (`credit.py:183-184`) passes through, and `clean_rights` then removes the
  "©" and leaves "Â". Reproduced locally: an EXIF Copyright of `"© Neil Wade".encode("utf-8")` → `extract_credit` →
  `'Â Neil Wade'`. Proposed fix (not done): in `_text`, for a `str` whose characters are all below U+0100, try
  `value.encode("latin-1").decode("utf-8")` and keep it when it decodes (mojibake repair), plus a unit test for an
  EXIF Artist / Copyright with "©" and an accented name; then clear the affected rows (`credit LIKE 'Â%'` or with
  "Ã") and re-run the backfill for them (it only fills NULL credits).
- Minor: one credit reads "Look/ age fotostock" (likely the file's own text, "Look/age fotostock" or "LOOK / age
  fotostock"); not checked against the file.

Files: `g1-library-km-captions.webp`, `g2-synthetic-tour-retired-readonly.webp`.

### Preview map fix, live (S300 evening)

TripPlanner #322 merged (4a7bd9cc, live `/api/health` git_sha 4a7bd9cc). The live map `<img>` and its `<noscript>`
copy carry `referrerPolicy="strict-origin"`. Read-only check (`.tmp-session/S300/gaps/preview-map/after2.cjs`): a
published Taiwan tour loaded normally and again with the preview's page policy forced (`Referrer-Policy: no-referrer`
on the document): in both, the Mapbox request carried only the origin `https://tripplanner.lumiguides.it.com/`,
answered 200, and the map image loaded (naturalWidth 1600). Before the fix the forced case had no Referer and a
broken image. A real preview link was not created (a write), so the preview page itself was not re-shot.

### Credit encoding fix, live (S300 evening)

CIS #1770 merged and live (154278fc). Data repair through ECS exec (counts only): DRY RUN found 56 stored credits with
the UTF-8-read-as-Latin-1 artefact (China 49, Taiwan 4, Philippines 2, Mongolia 1; every one with its original file);
apply cleared 56; the credit backfill (CREDIT_APPLY=1) re-read 2,895 photos and wrote 56 credits with the fixed
decoder (6 distinct credits, 393 rows with a credit now, 0 unreadable); a second DRY RUN of the repair finds 0.
