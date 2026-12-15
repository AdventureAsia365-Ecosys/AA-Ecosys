# AA-1410 and AA-1406 F3/F4: live UI check on Dev (S313)

Read-only check of the CIS admin on Dev (`https://aa-cis.lumiguides.it.com`, CIS main `862fafbb`, CIS migration 543
applied), 15/12/2026. Signed in as the Dev-only E2E owner (administrator). Item 3 used View-as the Content writer
role, which was ended after the check. Browser: Playwright default chromium (build 1217), `--disable-gpu`, desktop
1440 light and mobile 390.

A network guard let through only GET, HEAD and OPTIONS, plus POST and DELETE `/api/view-as/roles`. It aborted every
other write. Only background calls were aborted (token refresh, web-vitals, Sentry), so no setting proposal was ever
sent. Each dialog was closed with Cancel. Details: `live-verify.json`.

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | AA-1410 guide direction of `cis.content.s1.custom_role_auto_publish`: registry `guide.en.raise` starts "Off, the stricter choice", `guide.en.lower` "On, the looser choice", VI "Off, lựa chọn chặt hơn" / "On, lựa chọn nới hơn". In the Change dialog "The stricter choice" describes off (EN, VI, mobile) | Pass | `i1-auto-publish-dialog-en-desktop.png`, `i1-auto-publish-guide-en-desktop.png`, `i1-vi-desktop-auto-publish-dialog.png`, `i1-en-mobile-auto-publish-dialog.png` |
| 2 | AA-1410 Change dialog with a looser value on the four CIS 538 keys: `custom_role_max_tours` 10→11, `custom_role_daily_usd` 10→11, `custom_role_auto_publish` shadow→on, `custom_role_auto_publish_daily_max` 5→6. Each shows "sent as a proposal, and a second administrator approves it". There is no "Approve it now" or self-approval checkbox, and the button reads "Propose" | Pass | `i2-custom_role_*-looser-en-desktop.png`, `i2-daily_usd-looser-en-mobile.png` |
| 3 | AA-1406 F3: as the Content writer (View-as), the Today "Keep an eye on" rows show no due date. That held for 5 rows folded and 8 rows with "Show 3 more" open, on desktop and mobile. The API also sends `due_at` null on every watch tile and item | Pass | `i3-writer-today-watch-en-desktop.png`, `i3-writer-today-watch-expanded-en-desktop.png`, `i3-writer-today-watch-en-mobile.png`, `i3-writer-today-watch-expanded-en-mobile.png` |
| 4 | AA-1406 F4: as the owner, `/admin/review?would_publish=1` has 0 matches (`facets.would_publish` 0, no rows). The empty state reads "No tour would have published", and "Review queue is empty" does not appear | Pass | `i4-owner-review-would-publish-en-desktop.png`, `i4-owner-review-would-publish-en-mobile.png` |

No defects found.

Observation, not a defect: when the would-publish filter is on, the Review Queue headline counter reads "0 Pending",
which is the count under that filter. In the same run, Today showed 24 tours ready to review.
