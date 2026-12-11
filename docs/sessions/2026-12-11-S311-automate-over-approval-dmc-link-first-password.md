# S311 — 11/12/2026 (thứ Sáu): tự động hơn duyệt tay, trang quyết định tuần đầu tiên, link DMC, mật khẩu đầu tiên của đại lý, Review Queue voi, cảnh báo huỷ làm AA lỗ

Tác nhân: **Claude Code** (VSCode/WSL, Ultracode, 11/12 ~06:00 → ~21:00 +07). Lịch làm việc chuẩn từ phiên này:
06:00–21:00 mỗi ngày (Nghiệp chốt). Sự cố trong phiên: màn hình xanh 09:21 (Chromium headless dùng GPU cạnh việc encode
video của phiên khác → từ đó mọi Chromium chạy `--disable-gpu`), máy khởi động lại 11:44 (Nghiệp cài driver NVIDIA),
hai lần chạm giới hạn 5 giờ của subagent (lần dài nhất 14:30–16:20), phiên SSO hết hạn 16:25 (Nghiệp đăng nhập lại),
RAM thấp buổi tối vì phiên dựng video khác (~5 GiB). Số liệu cuối phiên: `docs/audits/2026-12-11-S311-session/state-snapshot.md`.

## Trạng thái

Snapshot 13:11 UTC: ECS 8/8 COMPLETED, 1/1. CIS api `:1393` / worker `:962` / admin `:191` cùng `dev-46d4b3c1bc3e`;
Booking api `:241` / admin `:164` `5823dfc832`; CRM api `:279` `178add2520`, web `:283` `afa5ccf135`; TripPlanner
`:69` `efcb461b36`. Health/ready 200 ở mọi app. Migration: CIS 537, **bk-097**, crm-105, tp-037. Lambda 11 Active.
**45 PR merge** hôm nay (gốc 15, CIS 3, Booking 8, Partner 9, TripPlanner 1, Infra 9) + sau snapshot: gốc #1252
(schema reference). PR mở của phiên: Booking #476 (AA-1412, đã rebase, đang ship), Partner #547 + gốc #1265 (AA-1276
slice 2, CodeQL báo nhầm 2 cảnh báo "password hash" → phiên sau). **7 issue Done**, 13 issue mới (AA-1400…1412).

## Quyết định của Nghiệp (theo giờ)

- ~06:10 Jira: chỉ chuyển In Progress các PR của anh (PR-41, 42, 38, 44, epic PR-23); không đụng CON-43 của Trang.
- ~06:30 "làm hết danh sách", lịch 06:00–21:00 mỗi ngày, "kéo thêm việc tăng tốc".
- ~07:30 DRL-04 break-glass: anh nhập MFA, đổi khoá MFA ở bước 4 (diễn tập đạt).
- ~08:30 hỏi vai Trang (Content + B2B) và hướng "hệ thống tự động hơn, ít người ngồi duyệt" → sau đó chỉnh: "tự động ít
  duyệt nhưng đúng nghiệp vụ, thân thiện, không bỏ quy trình an toàn", duyệt tạo issue đợt 1 (AA-1400…1410).
- ~11:30 duyệt trang quyết định tuần đầu tiên (D1–D10) + trả lời agenda chủ doanh nghiệp (5 mục: tour cưỡi voi chỉ là
  người viết sửa vài chữ; không đổi phí huỷ, chỉ cảnh báo AA; link DMC là tính năng hỗ trợ, không căng; chưa lo ngày Trang
  bắt đầu; không có buổi với chủ doanh nghiệp, agent kiểm thông luồng, anh tự chạy tay rồi báo chị Thư).
- ~12:00 pháp nhân AA không ở VN (Úc hoặc Dubai, chưa chốt) → viết trung tính, chị Thư cập nhật sau khi lên prod.
- ~12:15 tạo AA-1411 (link DMC) và làm luôn; tắt auto mode để gắn nhãn PR #539 và tự chạy script secret E2E.
- ~12:20 D8: đổi phiên SSO Identity Center thành 12 giờ.
- ~16:30 tạo AA-1412 (cảnh báo khi huỷ làm AA trả phí NCC) và làm luôn.
- ~16:45 D10 mở rộng: trang Quên mật khẩu riêng + gửi lại lời mời bằng link, "giống các trang thương mại".
- ~17:40 hỏi GuardDuty (đã trả lời: 3 finding đều là thử lúc cài, đường cảnh báo chạy, ~3–4 USD/tháng).

## Thay đổi Codebase (theo issue)

- **Done:** AA-1365 (huỷ/đổi ngày sau xác nhận, walk TC-000057), AA-1395 (CRM Today theo vai, 34/34), AA-1399 (mời +
  ghế + đăng xuất mọi nơi, 11/11; lỗ silent SSO vá qua Infra #1204/#1205 + Partner #540), AA-1398 (chứng từ kế toán,
  GL-26 trung tính), AA-1287 (preflight ship_wave), AA-1403 (#470 điền sẵn mã NCC), AA-1408 (#471 stop-sale ngày hiệu lực).
- **In Review (đã lên Dev):** AA-1411 link DMC (#1261, #472 bk-096, #473; tự động PASS, đi trọn = Nghiệp kiểm tay),
  AA-1404 + AA-1409 (CIS #1877 + 536/537, gốc #1262; mốc A: 45 dòng voi ở BO), AA-1405 (#474 bk-097, #475).
- **AA-1276 (D10):** ADR 0006f Accepted; slice 1 mật khẩu đầu tiên trên trang mời (Partner #545, gốc #1263; e2e invite
  chạy trọn tới bước dọn); slice 2 Quên mật khẩu + gửi lại lời mời bằng link (Partner #547, gốc #1265, chưa merge).
- **AA-1412:** cảnh báo khi đại lý huỷ mà AA trả phí NCC (Booking #476, gốc #1264, registry CIS #1879 + Partner #546).
- **AA-1209 (docs/hook):** gốc #1258 (chặn cứng ECS bypass cho Claude), #1259 (bỏ chữ Vercel), #1260 (pháp lý trung tính).
- **AA-1273:** Partner #538, TP #365, gốc #1255, Partner #539. **AA-1268:** lượt xoá thật đầu tiên 64 đại lý, crm-104.
- **CIS #1878:** langgraph-sdk 0.4.16 → orjson (PYSEC-2026-4403..4406, không có bản vá) rời cây phụ thuộc.
- **D2:** vai Booking `custom_content_b2b_desk_entry` cho info@ (22 quyền, 0 quyền duyệt; View-as 200×4, 403×5).

## Kiểm live

Bằng chứng: `docs/audits/2026-12-11-S311-session/` (wave1-verification, trang-role-guide, decisions, ảnh aa1395/aa1398/
aa1399), `docs/audits/2026-12-11-S311-core-drills/drl-04-break-glass.md`, comment Linear từng issue; DRL-04 PASS; D10 e2e
CI run 48765641879 (luồng trọn, đỏ ở bước dọn vì giới hạn 240 s); GuardDuty: 3 finding đều là thử lúc cài.

## Bài học

Chuyển vào `skill/aa-lessons/lessons.md` (13 mục từ `.tmp-session/S311-lessons-pending.md`).

## Việc mở / phiên sau

- Phiên sau: ship #476 (nếu tối nay chưa xong) + kiểm live AA-1405/1412; AA-1276 slice 2 (tách code để CodeQL không
  báo nhầm hoặc Nghiệp đánh dấu false positive) + nới timeout invite.spec; đọc mốc B Review Queue sau tick hằng ngày;
  lượt crm_lifecycle 19:00 UTC (kept = 0); lane CIS AA-1401+1407, AA-1402+1406, Booking AA-1400, CIS AA-1410 (kế hoạch
  ở `.tmp-session/S311/plans/`).
- Nghiệp kiểm tay: link DMC (case thử, email về hộp nhân viên); kiểm lại SSO 12 giờ (phiên 16:30 hết lúc 20:00).
- Trang quyết định tuần sau: danh tính E2E ghi được cho stop-sale / content writer (đổi hàng rào agent).
