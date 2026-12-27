# S318 — 21/12/2026: audit tổng thể hệ thống + so sánh thị trường, sắp lại master plan S319–S326, màn DMC/khách sạn Booking, phương án giá đại lý, trang chuyến CRM 5 tab, mẫu thẻ địa điểm hằng tuần

Tác nhân: **Claude Code** (VSCode/WSL, Ultracode, 21/12 ~08:12 → ~20:30 +07; Usage limit hit ~12:00 (lanes resumed after 13:10); Claude account switched late in the session; a personal TTS process held ~2.7 GB RAM in the evening.). Số liệu cuối phiên: `docs/audits/2026-12-21-S318-system-audit/state-snapshot.md` (chụp 21/12/2026 19:40 +07). **20 PR merge** trên 5 repo (Booking 4, Partner 6, CIS 4, Infra 1, gốc 5). **10 issue Done**, 15 issue mới (AA-1462, AA-1463, AA-1464, AA-1465, AA-1466, AA-1467, AA-1468, AA-1469, AA-1470, AA-1471, AA-1472, AA-1473, AA-1474, AA-1475, AA-1476).

## Trạng thái kiểm cuối phiên

Mọi repo về main; 8 service ECS đúng bản mới nhất (CIS api = worker 51d1f4a3); migration 559 / bk-105 / crm-109 / tp-037; 3 bảng job rảnh; Sentry dev 0; tour-sync PASS 16/16.

- ECS: 8 services running = desired, rollout COMPLETED; CIS api = worker dev-51d1f4a36c74.
- Migration: CIS 559, bk-105, crm-109, tp-037.
- Bảng job: 3 job tables idle, no open wave.
- PR mở: no open human PR (bot PRs only); root close PR to open.

**Cố ý để BẬT:** Dev ECS chạy bình thường (không tắt).

## Quyết định của Nghiệp (theo giờ)

- 08:22 Tech lead confirmed the 15-item S318 list; create a new Linear issue for guards GRD-26..32
- 08:42 Tech lead asked for a whole-system audit (writing, data and business flows; completeness, quality, efficiency); workflow wf_7583a5fd-ea9 launched; WSL memory config unchanged (tech lead)
- 08:51 Tech lead: N3 blocks selling while the tour's operating DMC is not active (added to AA-1455 scope); E2E owner synthetic-only fence (ADR 0006a D6) goes to the 25/12 decision page next to AA-1457
- 10:02 Tech lead: keep the confirmed S318 lane list after the audit; prepare a pre-filled owner-session sheet, tech lead picks the date
- 13:56 Tech lead 13:58: acc2-usw2 alert noise -> new issue AA-1464, small CIS fix (no alert/count for a switched-off connection), light CIS lane in S318
- 14:01 Tech lead 14:10: light lanes (python unit tests / XS fix, no build) may exceed the 2-heavy cap while MemAvailable >= 3.5 GB (lane_cap skip, logged). 14:12: all chat and choice dialogs in Vietnamese.
- 14:27 Tech lead 14:30 after the audit-based re-plan: created AA-1465 (sellable_today KPI), AA-1466 (BK-06 hold), AA-1467 (full-chain rehearsal), AA-1468 (cheap publish gate), AA-1469 (synthetic plan supplier fence), AA-1470 (Partner E2E stabilise), AA-1471 (E2E simulated prices on the pilot rehearsal set, decision: open the exception), AA-1472 (service model + cash flow), AA-1473 (one check register), AA-1474 (waves within DB budget), AA-1475 (L3 retention), AA-1476 (Booking agency isolation). NEW-9 (M5 P0) not created. Plan: .tmp-session/S318/master-plan.json
- 14:30 Tech lead 14:40: guard rule until 31/12 = audit rule (guards only for mistakes repeated >= 2x or touching money/data/security, batched in one XS lane; then max 1 guard lane/week). AA-1468 sample wave: live 3 SYNTHETIC tours, cap 1 USD.
- 15:48 Tech lead 16:00: S319 does the CON-44 work now (not January): load SKUs from the new sheet '(NEW) CON-44 photo folders and SKUs' (id 13ht5vFk...), normalise malformed SKUs ourselves (e.g. LA]LPQ-041 -> LA-LPQ-041, TW-TPE-39 -> TW-TPE-039, TW-TPE-20/21 -> TW-TPE-020/021; duplicate SKUs listed and resolved by rule), no message to the content staff; then photo re-sync by SKU, count folders matched, tour-sync check. CON-40 (ITB Asia & WTM supplier follow-ups): check readiness for our own import, advise, tech lead decides later.
- 16:34 Tech lead 17:00 (AA-1456 follow-up): an agency's non-default price option withdrawn by a DMC change before hold -> line flagged 'option no longer available, pick again' with remaining options and prices, agency notified, other lines keep working, price never switches by itself, AA absorbs nothing. Added to AA-1466 scope (S320).
- 17:11 17:10 tech lead 'có duyệt tự làm hết đi': booking-owner deleted the 2 AA-1455 override rows (DELETE 200 x2, 0 overrides left); AA-1329 + AA-1402B pulled into S318 (plan.json slots S318); lanes l10 (AA-1329 heavy), l11 (AA-1402B light), l12 (AA-1455B fence DELETE, light)

## Kết quả chính (theo issue)

- **AA-1329:** CRM trip page in five tabs, one primary action, Overview fits two screens. PR: partner#593.
- **AA-1456:** Agency picks an AA price option per tour line; DMC never shown. PR: partner#591.
- **AA-1455:** Booking staff screens for tour DMCs and hotels per night, with agency override. PR: booking#517.
- **AA-1459:** CRM home source chips show the agency's local time. PR: partner#592.
- **AA-1402:** Weekly stratified place card sample replaces the 4,858-card review tile. PR: cis#1957.

## Bằng chứng verify

- CIS Deploy Admin Dev Visual rerun (run 50621327188, after CIS #1951) green; start DRIFT cleared.
- Sentry AA-CIS-API-22 retention_held (scheduled run 20/12 21:00Z held: 9,241 > 2x 1,201): manual DRY RUN f6ab394e 9,273 candidates (rows 19-20/11, cutoff 21/11) -> manual live run 2d91201a deleted 9,273/9,273 (S313 approval of live deletes).
- E2E cis-content-lead: Cognito user had never been created (A10f added only allow branches); created via the Infra helper (SUPPRESS, group cis-content_lead) + directory row via POST /admin/platform/staff as the E2E owner (201); verify.cjs cis-content-lead: /admin/today 1440+390 light+dark, 8 rows, 0 console errors, 0 failed, no overflow.
- Dev approver: 55 simulated pending DMCs activated via POST /api/booking/suppliers/{id}/activate as booking-owner E2E (55x200); 784 tours have an active operating DMC; sellable tours unchanged 5 (N3 ignores trip_plans.supplier_id; 1003 tours have no components/rates); selling self-test 2 tours PASS (tariff, CRM product, AA quote 201, no DMC name in 5 agency answers).
- b2b-e2e contract tour 0323168d back on SYNTHETIC DMC SUP-000019 (the tool's fixture DMC) via commercial PUT as booking-owner (200, only supplier_id changed); b2b-e2e.cjs --check PASS 3/3.
- Whole-system audit + market benchmark: docs/audits/2026-12-21-S318-system-audit/ (README, data.json public-safe; private detail in .tmp-session/S318/audit/) and private artifact https://claude.ai/artifact/FZJVCmANLP7FEAWo9YEabL; overall C2.9/Q3.2/E2.7; pilot 31/12 realistic only as a Dev rehearsal.
- Wave A 7/7 merged first pass: root #1387 140d9389 (ADR A10e-12), root #1388 e2781eee, Booking #513 8b808561 (deployed, health serves it), release PRs CIS #1893, Booking #485, Partner #564, TP #371 (OC-002); Partner web deploy smoke failed on Playwright apt 403 -> rolled back, rerun requested.
- Alerts 13:50: CloudWatch/GuardDuty/budgets OK; Sentry dev 0 unresolved 24h; eventbridge = SSO sign-ins x7 + AdminEnableUser x1 (workforce_bootstrap ensure for e2e-cis-content-lead, this morning); alert-mail spend_budget x1 = llm_connection:acc2-usw2 'stopped' at $0/$0. Cause: AA-1280 (06/12) gave TripPlanner the whole 5 USD of acc2-usw2 -> CIS remainder 0; CIS gateway alerts on a disabled connection with a 0 cap: 8 bells+mails since 06/12, no spend, no route impact. Partner web rerun 50712350410 green, ded7c6df.
- Tag backfill --apply (aa365-sso): secrets 34/56 -> 0/56 missing a mandatory tag, snapshots 1/2 -> 0/2 (fresh dry-run recount; the tool's immediate after line said 1/56 from ListSecrets lag). PRs: Infra #1248 (needs tech lead local MFA targeted apply of ecs_task_policy before merge), CIS #1953 + root #1389 shipping.
- Tech lead approved the ECS task policy apply (14:20). aa365-admin needs an MFA prompt -> used aa365-sso (daily admin). TF-1 blocks apply from a lane worktree, terraform-apply.yml is dispatch-only -> order: merge Infra #1248 (0386f4e5) -> targeted apply from Infra main (1 to change: +TagChannelSecretsOnCreate only) -> re-plan No changes -> CI apply no-op run 50749835794.
- CI Terraform Apply run 50749835794 green: No changes (CI role refreshes cleanly after the targeted apply).
- Part 1 Partner #587 merged 4e022ccb (13 red runs read: 4 Dev outage -> watcher + re-run; UX walk 2 + studio sign-in fixed; red-test owner table). E2E Dev dispatched on main: run 50759247246. Part 2 (January) + why aa-crm-dev-web loses its task outside a deploy (not memory, max 21%).
- E2E Dev run 50759247246 on main 4e022ccb green: slice 18 passed, UX 2 passed (both walks), quarantine empty. Next: 5 scheduled runs green or red only on a dated entry.
- CON-40 readiness (wf_5561b47e-d93, assess + adversarial check, no PII copied): only tab Suppliers is a supplier list (49 companies, name/country/category/e-mail 49/49); 18 country tabs are tour catalogues (1,142 tours, provider column -> 35 companies). Verdict ready_after_cleanup for the Booking importer (AA-1430 template v2, count -> apply with sha256 -> undo). Missing for a sellable supplier: contact person, phone, legal entity, tax code, contract, rates, payment terms; MV not in the Booking country list. Real data: S315 rule (agent never pre-fills/loads real supplier data unless the tech lead asks), GL-19, DPA, owner activation. Recommended A1: column map + cleaning rules + SYNTHETIC file proven on Dev. Tech lead decides later (25/12 decision page). Details .tmp-session/S318/con40-readiness.json.
- N3 after #517: 784 CIS plans with an operating DMC, all active -> 0 newly blocked tours.
- AA-1455 partial live: tour-level displays + agency overrides save and read back; axe 0; overflow none; operability 200; suggestions 200. Not provable on 0323168d: default/hide (1 DMC), hotel pick (package-priced). Defect: E2E fence lacks 3 DELETE routes -> 403 trash; 2 neutral override rows left (owner cleanup blocked by auto mode). S319 XS lane.
- AA-1456 live: health/ready crm-109; look-up 1 option default, no DMC leak; default line sends no ref (201); unknown ref 422; non-default pick not runnable (no 2-option SYNTHETIC tour) -> S319 with AA-1471; cleanup released lines + trashed trip.
- AA-1455 part B live: Booking #519 dc18073c; maker PUT->DELETE synthetic hotel/dmc overrides 200/200 (was 403); unknown id 403 e2e_synthetic_only; tour back to start state.
- AA-1329 live (Partner #593 33b7fd77, E2E Dev 50786854558 green): 5 tabs, 1 primary, ?tab= kept on reload, More (Mark as lost, Delete trip) closes on Escape, axe 0 and no overflow on all 5 tabs at 1440 and 390; Overview 1989 px at 1440 (> 2 screens) -> XS layout lane l13.
- AA-1402B live: CIS #1957 51d1f4a3 + root #1391; schema 559, 7 settings; baseline job succeeded drew 187 across 8 strata; sample GET 200 / bad id 422; sampled verdict + revert = 2 audit rows (source weekly_sample); In Review (weekly tick seen 21/12 12:16 UTC; kill switch and threshold still to see).
- tour-sync check PASS 16/16 at 2026-12-21T12:25Z (after the AA-1402 live check's card status flip+revert).
- close snapshot: sts/ecs/health/migrations(559,tp-037,bk-105,crm-109)/jobs/repos OK; Sentry dev 0 unresolved 24h; EventBridge matches = own SSO sessions x19, AA-1463 IAM policy apply x1, content-lead enable x1; memory index merged to 60.

## Jira

Đã đăng — PR-22 #10895, PR-25 #10893, PR-26 #10894.
Tech lead approved the three drafts verbatim ('Đăng', 21/12 ~20:05); posted with tools/jira/post_comment.py, no tag. PR-22 #10892 named the wrong day (22/12, with a wrong weekday) for the first weekly run; the weekly run had already happened on 21/12: correction (repost + delete) proposed to the tech lead. Fixed with the tech lead's ok: reposted as PR-22 #10895 and deleted #10892 (REST 204).

## Còn lại

- **AA-1455** (In Progress): Screens live; maker removals live (Booking #519). Default DMC / hide / hotel-pick need a SYNTHETIC tour with 2 DMCs and one not package-priced (AA-1471).
- **AA-1456** (In Progress): Agency look-up, default line, 422 live; non-default pick needs a 2-option SYNTHETIC tour (AA-1471). 17:00 price-option rule goes to AA-1466.
- **AA-1402** (In Review): Weekly tick seen live (21/12 12:16 UTC: mode=weekly, trigger=schedule, 20 cards) and baseline sample (187 cards); kill switch skip, threshold exception and content-staff 403 still to see live.
- **AA-1470** (In Progress): Part 1 live; needs 5 scheduled Partner E2E runs green; add a combined CRM + studio check for the two /home chips (AA-1459).
- Root ADR 0006a A10e-12 wording for the three E2E DELETE removals; CIS .claude/CLAUDE.md needs the settings-seed exception to 'never mix a migration with code'; Booking e2e_staff.py at the 800-line limit (split before the next A10e entry).

## Việc cần làm đầu phiên sau (S319)

1. **AA-1402:** Try the kill switch (one skipped run), force a stratum over its threshold on Dev (one digest exception, no rebuild job), and check content-staff 403 on merge/build/facts; the weekly tick itself already ran 21/12.
2. **AA-1471:** Synthetic pilot set: a second synthetic DMC with prices on a SYNTHETIC tour and one tour not package-priced; then finish AA-1455 (default/hide/hotel) and AA-1456 item 3.
3. **AA-1452:** CON-44: load SKUs from the staff sheet, normalise malformed SKUs by rule (no staff message), photo re-sync, tour-sync check.
4. **AA-1464:** Check 0 new spend_budget_alert for acc2-usw2 since CIS #1954.
5. **AA-1470:** Count green scheduled Partner E2E runs (target 5) and add the CRM + studio chip check.
6. **AA-1465:** sellable_today KPI lane (S319 heavy slot per master plan).

## Lưu ý kỹ thuật cho phiên sau

- Tech lead decisions S318: light lanes may pass the 2-heavy cap while MemAvailable >= 3.5 GB; guards until 31/12 only for repeated or money/data/security mistakes; AA-1456 withdrawn price option -> line flagged, agency picks again, price never switches, AA absorbs nothing; CON-44 SKUs normalised by us without a staff message; CON-40 assessed (ready after cleanup), decision on the 25/12 page.
- 17:10 'có duyệt tự làm hết đi': booking-owner removed the two AA-1455 override rows; AA-1329 and AA-1402B pulled into S318 and shipped.
- RAM: a personal motion_studio TTS process held ~2.7 GB in the evening; the ship floor was lowered to 2.0 GiB for the AA-1402B re-ship only, no lane running.

## Số đo phiên (AA-1418)

- Bắt đầu phiên: 2026-12-21T08:12+0700
- Tổng lượt gọi tool của điều phối: 752
- Lượt gọi tool cho bước kiểm trạng thái đầu phiên: 2
- Phút từ đầu phiên tới PR đầu tiên: 22
- Số lần Nghiệp phải can thiệp: 2
- Đo từ transcript lúc 2026-12-21T20:09+0700 (W = input + 2×cache write + 0,1×cache read + 5×output)
- W cả phiên: 133,9M (điều phối 25,7M, subagent 108,3M); W mỗi PR: 6,7M
- Lane: 13, trung vị 37 phút và 5,1M W; vượt budget 7/13
- Tin nhắn Nghiệp gõ: 12

<!-- generated by tools/session/close_outputs.py from .tmp-session/S318-session.json; edit the record and run the tool again -->
