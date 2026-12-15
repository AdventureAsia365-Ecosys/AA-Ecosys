# AA-1413 live check on Dev: Drive sources added and synced (S313, 15/12/2026)

Dev CIS admin, deploy `8ddf870a` (CIS #1892), schema 542. Signed in as the Dev-only E2E owner. Details and the Done-when
map: `live-verify.json`. Drive folder ids and links are kept out of this folder.

## What was done

- Before: 7 sources (the seeded ones), 7 active.
- Preview of the 5 CON-44 folders that were not sources yet. All 5 were readable and complete, with no `depth_limit` skip.
- The 5 were added with their country and kind (Laos `auto`, Pakistan `tour_folders`, three `place_library`).
  After: 12 sources, 12 active, no deploy.
- Sync now for Pakistan and the Thailand place library. The two jobs ran in parallel and both succeeded
  (Pakistan 5 min 0 s, Thailand 3 min 31 s).

## Round 1: counts against the CON-44 inventory (critic-verified 12/12, md5)

| Source | Inventory photos (distinct md5) | Preview photos (distinct) | Stored after sync | Downloaded / reused by md5 | Skipped by reason |
|---|---|---|---|---|---|
| Laos (auto) | 2,070 (904), 119 folders | 2,070 (904), 119 folders, depth 4 | not synced yet | — | doc 97, sheet 7 |
| Pakistan (tour_folders) | 328 (136) | 328 (136) | **328** | 136 / 192 | sheet 2 |
| Sri Lanka place library | 177 (173) | 177 (173) | not synced yet | — | desktop.ini 1 |
| Thailand place library | 92 (90) | 92 (90) | **92** | 90 / 2 | none |
| Vietnam place library | 43 (43) | 43 (43) | not synced yet | — | desktop.ini 1 |

The Preview counts equal the inventory for all 5. The two synced sources store exactly the inventory count, with 0 gone
and 0 errors. The lane notes expected these numbers: Pakistan about 328 (about 136 downloaded), Thailand about 92.

Matching:
- Pakistan: 291 photos were matched to tours by folder name (16 of 18 folders). 37 photos in 2 folders have no tour yet:
  "20 days - K2 BC Concordia Trek via Gondogoro La" (28) and "6 days - Skardu Adventure" (9). Destination matches:
  217 matched, 17 ambiguous, 9 weak.
- Thailand: all 92 photos are unmatched. This is expected for a place library until the place matcher runs.

Other sources: the 7 seeded rows are identical before and after the two runs (counts, stored, gone, last walk,
updated_at, latest job).

## Round 2 (02:16Z): Sync now for Laos, the Sri Lanka place library and Vietnam

| Source | Job | Stored after | Downloaded / reused | Deferred | Skipped by reason |
|---|---|---|---|---|---|
| Vietnam place library | succeeded (queued 4 min behind the parallel limit, ran 02:20-02:22Z) | **43** | 43 / 0 | 0 | desktop.ini 1 |
| Laos, run 1 | **failed**: "lease expired (worker stopped); no attempts left", stopped at 150/2,070 | 154 | not reported | not reported | — |
| Sri Lanka place library | **failed**: same error at the same second (02:26:51Z), stopped at 140/177 | 149 | not reported | not reported | — |

Both attempts of both jobs lost their worker. During the runs, the CIS #1895 deploy rolled out (`/health/ready`
git_sha `9d0673cb` at 02:27Z). Laos was **not** re-run, for two reasons:
- The failure is a worker stop, not `deferred > 0`.
- The CIS 543 migration apply and the #1896 deploy were in flight. A new job would hold the apply and would probably be
  stopped again.

Re-run Laos and the Sri Lanka place library once the #1896 rollout is COMPLETED. The photos already stored are kept.

## Round 3 (03:05Z, main 862fafbb, no CIS deploy shipping)

| Source | Job | Stored after | Downloaded / reused / unchanged | Deferred | Skipped by reason |
|---|---|---|---|---|---|
| Sri Lanka place library | succeeded (03:05:58-03:07:00Z) | **177** | 25 / 3 / 149 | 0 | desktop.ini 1 |
| Laos, run 2 | **failed** at 03:24:42Z: "lease expired (worker stopped); no attempts left", stopped at 1,750/2,070 | 1,758 | not reported | not reported | — |

There was no deploy in this window: `/health/ready` showed `862fafbb` before and after. Both attempts of the Laos
run still lost their worker:
- attempt 1 started at 03:05:58Z and was lost before attempt 2 started at 03:18:09Z;
- attempt 2 was lost before 03:24:42Z.

The worker task itself probably dies while it walks Laos (files up to 32.6 MB, 3.58 GB in all). As instructed, the
runs stopped here: 2 of the 5 allowed Laos runs were made. To confirm, read the `aa-cis-dev-worker` stopped-task
reason and its memory for 03:10-03:25Z. This lane did not read AWS.

## Laos turned off (about 03:35Z)

The orchestrator confirmed the cause of the Laos failures: the worker task (`aa-cis-dev-worker:973`, 1024 MiB) was
OOM-killed twice while it synced Laos (exit 137 at 03:16:58Z and 03:23:33Z).

So that the 04:00 ICT nightly run skips Laos, the Laos source was turned off with
`PATCH /api/admin/photos/sources/{id} {"active": false}`, the route behind the page's "Turn off" button. The answer
was 200. A GET afterwards showed 12 sources, 11 active; only Laos is off, and its 1,758 stored photos are kept. No
other source was touched.

Turn Laos back on after the worker memory fix lane ships.

## Stored photos against the CON-44 inventory (all 12, 03:25Z)

| Source | Stored | Inventory | Match |
|---|---|---|---|
| Bhutan (CON-32) | 753 | 753 | yes |
| China (CON-24) | 1,156 | 1,156 | yes |
| South Korea (CON-18) | 360 | 360 | yes |
| Laos - Tiger Trail Travel (CON-44) | 1,758 | 2,070 | **no** (both runs failed: worker stopped) |
| Mongolia - Jinchin Tour (CON-19) | 230 | 230 | yes |
| Pakistan (CON-44) | 328 | 328 | yes |
| Philippines (CON-30) | 113 | 113 | yes |
| Sri Lanka tours (CON-36) | 54 | 54 | yes |
| Sri Lanka place library (CON-44) | 177 | 177 | yes (round 3) |
| Taiwan (CON-28) | 566 | 566 | yes |
| Thailand place library (CON-44) | 92 | 92 | yes |
| Vietnam place library (CON-44) | 43 | 43 | yes |
| **Total** | **5,630** | **5,942** | 312 still to sync (Laos) |

## Screenshots

- `sources-desktop-1440.png`: the Sources tab, desktop, light theme.
- `sources-desktop-1440-all-rows.png`: all 12 rows.
- `sources-preview-laos-desktop.png`: the Preview of Laos (the pasted link is blurred).
- `sources-mobile-390.png`: mobile cards, 0 px horizontal overflow.

During the shots the network guard allowed only reads and Preview. Nothing was blocked, and there were no HTTP errors
and no console errors.

## Done-when status (detail in `live-verify.json`)

- Every one of the 12 CON-44 sources is added with no deploy, and the stored counts equal the inventory: **not proven**.
  11 of 12 match. Laos has 1,758 of 2,070, because the worker stopped in both runs.
- A new country is added by link and syncs with no code change: **pass** (Pakistan, Thailand, Vietnam).
- Skipped items have a reason, and the Lao folders at depth 4 are read: **pass**. Depth 4 is proven by the Laos
  Preview walk only, because the Laos sync stopped.
- `gone`: **proven by test, not live**. No Drive folder was created. The tests are in `AA-CIS-App`:
  - `tests/unit/test_aa1413_drive_sources.py`: gone only after a complete walk (l.366), other sources' folders spared
    (l.397), an empty walk never marks gone (l.431), matching a gone photo refused (l.502).
  - `tests/integration/test_aa1413_photo_sources_pg.py`: mark gone and the way back (l.101), another source's folder
    spared (l.137).
- Two sources of one country sync on the same night: **not proven** (Sri Lanka).
- Live check with screenshots: **pass**. Review, CI and rollout status are with the orchestrator.

## Follow-ups

- The kind badges read "Auto" but lowercase "tour folders" and "place library".
  - Cause: the English messages in `frontend/app/admin/photos/SourcesPanel.messages.ts:39-43` are lowercase. The kit
    `Badge` (`enumLabel`) puts a one-word string into sentence case but leaves a multi-word string as it is.
  - Fix: write the messages in sentence case.
- The worker stops during a Laos sync even with no deploy (round 3). Find the cause (memory or the stop reason) before
  the night run reaches Laos again.
- The CIS #1895 rollout went out while `photo_sync` jobs were queued or running. Check why the `shared.job` deploy guard
  let it through.

## Round 4 (04:31Z): Laos complete after the memory fix (CIS #1898, migration 544)

Deploy `a7995ceb`, worker task definition 974, schema 544. The Laos source was turned back on and synced once.

| Run | Result | Stored | Downloaded / reused / unchanged | Deferred | Too large | Errors | Time |
|---|---|---|---|---|---|---|---|
| Laos, run 3 | succeeded | **2,070 of 2,070** (904 distinct md5) | 257 / 55 / 1,758 | 0 | 0 | 0 | 8 min 20 s |

- No worker task stopped during the run. Worker memory peaked at 79 % of 1,024 MiB (CloudWatch, 5-minute maximum).
- Settings in force: `sync_max_file_mb` 40, `sync_decode_budget_mb` 256.
- Matching: 914 photos matched to tours by folder name (35 folders); 1,156 photos in 60 folders have no tour match yet.
- All 12 CON-44 folders are sources (one to one) and store 5,942 of 5,942 photos, all 12 active.

## Two sources of one country on the same day (04:41Z)

Sync now for both Sri Lanka sources, started together: two separate jobs, both started at 04:41:32Z and succeeded
within 2 s (place library 177 photos unchanged, tours 54 photos unchanged, 0 errors). The per-country key collision is
gone: **pass**.

Done-when after round 4: all items pass, except `gone`, which is proven by tests and not yet live (it needs a synthetic
link-shared Drive folder).

## `gone` proven live (07:36–07:50Z)

A throwaway link-shared Drive folder with 3 invented images (solid colour blocks, no real photo), owned by the tech
lead's Drive account, added as a Thailand `place_library` source "S313 synthetic gone test". The 12 CON-44 folders were
not touched. The folder id is kept out of this repo.

| Step | Sync result | Source counts |
|---|---|---|
| Add + Sync now | images 3, downloaded 3, gone 0, errors 0 | stored 3, gone 0 |
| One image removed from the Drive folder, Sync now | images 2, unchanged 2, **gone 1**, errors 0 | stored 2, **gone 1** |
| The other two removed (folder empty), Sync now | images 0, gone 0 | stored 2, gone 1 (unchanged) |

- The removed photo was marked `gone` by the next complete walk; the two still in the folder were kept. **pass**.
- An empty walk marks nothing gone, by design: a folder that reads empty (sharing removed, broken link) never wipes a
  source (`tests/unit/test_aa1413_drive_sources.py`, "an empty walk never marks gone").
- Clean-up: the source was deactivated (no delete route exists); the two synthetic photos still `unmatched` were
  rejected (`POST /admin/photos/{id}/assign {reject: true}`), so no matcher can pick them; the Drive folder was trashed.
  Thailand unmatched photos are back to 312.

Done-when after this check: every item passes.
