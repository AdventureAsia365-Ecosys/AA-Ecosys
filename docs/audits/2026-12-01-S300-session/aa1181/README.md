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
