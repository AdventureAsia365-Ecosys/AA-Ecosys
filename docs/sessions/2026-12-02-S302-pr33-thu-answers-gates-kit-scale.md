# S302 — 18 việc Done/ship, PR-33 phân tích + 18 issue mới, chặn PR thiếu ghi chú, kit thang chữ, master plan 15 điểm/phiên

**Tác nhân:** Claude Code (Ultracode) — VSCode/WSL. **Thời gian:** 02/12 14:15 → ~19:30 +07 (đổi tài khoản Claude 1 lần giữa phiên).
**Snapshot:** [state-snapshot.md](../audits/2026-12-02-S302-session/state-snapshot.md) · **Bằng chứng:** [2026-12-02-S302-session/](../audits/2026-12-02-S302-session/) · **Jira:** đã đăng — [jira-posted.md](../audits/2026-12-02-S302-session/jira-posted.md) (PR-33, PR-25, PR-26, PR-27, PR-22).

## Quyết định của Nghiệp (theo giờ)

- 14:2x chốt 10 việc, làm hết, kéo thêm tới 21h; "cần duyệt gì thì đưa".
- Dọn 5 file lạ; PR mở làm hết theo đề xuất; OC-101 đồng ý; OC-024 dời sau AA-1291; AA-1122 Preview rồi đóng.
- AA-1136: chặn PR thiếu ghi chú ở 4 app; "làm đi" thêm required check.
- AA-1291: giữ acc1 như hiện tại (reseller không bán Bedrock, acc2 gọi Bedrock qua acc1).
- AA-1274: "giữ 4 dòng như cũ, chỉ dọn rác; lệnh hay dùng giữ, rủi ro bỏ".
- AA-921: duyệt R1 + phần trả phí; AA-1169 r8 sau AA-921, trần nâng 2 → 2,7 USD.
- PR-33: tạo 10 issue, làm từ phiên sau; "việc nào cần thì tạo issue đầy đủ"; rà kỹ ý kiến chị Thư; master plan mỗi phiên làm nhiều hơn (phiên 06:30–21:00).
- Giữ đóng băng TL-11; buổi với chị Thư chờ anh báo tuần.

## Done (bằng chứng live)

AA-1122 (nghiên cứu tự động 01/12, 0,30/5 USD), AA-1291, AA-1274 (root #1110), AA-1136 (root #1112 + 5 PR con + required
check, PR thử Booking #385 bị BLOCKED), AA-1221 + epic AA-1203 (CIS #1791, Partner #452/#455; live 3/3), AA-1258/1259/1260
(Booking #381; live 19/19), AA-1233 (CIS #1795, root #1115), **AA-1356** (FIT: Booking #387 bk-080 + #388, Partner #459, root #1117; live 8/8).

## Ship nhưng chưa Done

- AA-1050: CIS #1789 + #1790 (migration 517 gỡ route t10_claims, live đúng); phần còn lại chờ AA-1048.
- AA-921: CIS #1794 (R1 + migration 518 ngưỡng judge là setting) + root #1113 (ADR 0020 Note). **R1 trượt**: kappa 0,0 / 32 cặp,
  0,0696 USD → dừng phần trả phí; lỗi ở rubric judge.
- AA-1201 lát 1: CIS #1796 (token chữ/khoảng cách/bo góc + lint chỉ giảm) + TP #332 + kit sync 3 app. AA-1288: CIS #1799
  codemod (suppression chữ 1.950 → 115, khoảng cách 3.030 → 1.499; live 38/38).
- AA-1169 r8: CIS #1797 (CIS 519) + #1798 prompt v14; W5 `w5-t9-r8` 1,43 USD: claim non-inferior nhưng FPY 0,167 < 0,3 và
  1 hard stop → **trượt** → CIS #1800 trả về v13 (giữ prereg làm hồ sơ).

## Sửa thêm trong phiên

CIS #1788 test flaky; CIS #1467; release CIS 0.24.0 / Booking 0.20.0 / Partner 0.17.0 / TP 0.20.0; Infra #1111 (dependency,
thay Dependabot #1092/#1093); Partner #456 (danh sách agreement mất waiver khi > 100 bản booking terms — lỗi sản phẩm làm
E2E Dev đỏ từ S301); Partner #458 (E2E chờ deploy, chạy lại test đỏ khi deploy chồng); root #1103 schema.

## PR-33 và 15 câu chị Thư

- PR-33 (B2B: FIT, nhà cung cấp xác nhận trước, giá tham khảo): phân tích code theo 11 bước → epic **AA-1355** + **AA-1356…1365**.
  Trang so sánh: https://claude.ai/artifact/VCCLTKuEbz1Ww3YVTUTaWF.
- 15 câu: 13/15 trả lời. Kiểm 4 ý với code → **AA-1366…1372** (trang Bảo mật QR, mẫu nhập ảnh, người phụ trách tour giữ,
  bảng giá ghi rõ gồm gì, giá gói = 0 khi ra mắt, CRM từ 1 người dùng, đại lý duyệt nội dung trước khi lên trang). Jev: đã đúng.
- Bản sao yêu cầu: `docs/research/business-owner/` (không ghi link Drive — thư mục đang "anyone with link", repo public).

## Hạ tầng / vận hành

- DB Migrate apply CIS 517, 518, 519. Không Terraform apply.
- OC-101: acc4 Cost Management — "Linked account access" đã bật sẵn, bật thêm "refunds and credits"; acc2 vẫn 0 → kiểm 03/12.
- Required check `change guard notes-present` thêm vào main của 4 repo app (login admin của tech lead).
- Allowlist agent: `.claude/settings.json` 45 mẫu; `settings.local.json` xoá 241 dòng một lần (bản sao lưu trong .tmp-session).
- Master plan xếp lại S303–S314, ~15 điểm/phiên; AA-1158/1189/1148 parked (buổi chị Thư chờ anh báo tuần).

## Còn lại / phiên sau (S303)

AA-1357, AA-1360, AA-1370, AA-1366, AA-1372 + AA-1111/1004/1183; ghi ADR 0005b Q8/Q9 (luật đoàn đã retire); OC-101 kiểm lại 03/12;
Badge kit `nowrap`; pre-push CIS chạy cả file test đã xoá (sửa selector).

## Lưu ý kỹ thuật

- Danh sách nhiều loại + `ORDER BY kind LIMIT n` làm mất loại xếp sau (Partner #456).
- Merge web/api trong lúc E2E Dev của repo đó chạy → test đỏ do 2 build (Partner #458 guard).
- Codemod token CSS không được chạm `global-error.tsx`.
- Gia hạn MFA qua mã gửi trong chat: tech lead duyệt + mã mới, agent cất cache STS rồi pipe mã vào `aws sts get-caller-identity` (19:2x, phiên mới tới 07:13 03/12).
