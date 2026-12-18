# Nháp Jira S314 (16/12/2026) — CHƯA ĐĂNG, chờ Nghiệp duyệt

Sinh bởi `tools/session/jira_drafts.py` từ bản ghi phiên (`.tmp-session/S314-session.json`) và snapshot cuối phiên. Không đăng gì: Nghiệp duyệt nguyên văn rồi mới đăng bằng `tools/jira/post_comment.py` (dry run mặc định, `--post` để đăng). Không tag ai (chỉ báo cáo tuần PR-20 thứ Sáu mới tag, soạn tay).

Số liệu lấy từ snapshot lúc 17/12/2026 19:31.

**Snapshot có dòng lệch — kiểm trước khi đăng:**

- DRIFT guards: 2 red scheduled run(s), 1 RED start line(s): AA-CIS-Infra Image Scan (running images) failure; AA-Ecosys Ops calendar failure; [dirty] main checkout root (AA-Ecosys): 3 changed/untracked file(s): docs/
- DRIFT lanes: 6 of 17 lane worktree(s) with commits on no remote: s314-close-root (1, 29 minutes ago), s314-l16-subagent-guard-root-root (1, 12 minutes ago), s314-l9-tour-sync-cis-root-catalogue (2, 19 hours ago) ..

---

## 1. PR-36

**Trước khi đăng:** đọc comment gần nhất trên PR-36 để không lặp; mỗi issue tính năng tối đa 3–4 comment (sắp vượt → tách story mới, `aa-jira-update`).

**Nội dung sẵn đăng:**

Dạ chị,

* Trang duyệt ảnh và báo cáo độ phủ ảnh theo nước đã chạy trên Dev
* Review Queue hiện đoạn gốc của nhà cung cấp cạnh câu cần xem

**Câu → bằng chứng** (nội bộ, không đăng):

| Câu | Bằng chứng | Ghi lúc |
|---|---|---|
| Trang duyệt ảnh và báo cáo độ phủ ảnh theo nước đã chạy trên Dev | ⚠ thiếu bằng chứng | 18:17 |
| Review Queue hiện đoạn gốc của nhà cung cấp cạnh câu cần xem | ⚠ thiếu bằng chứng | 18:17 |

---

## 2. PR-42

**Trước khi đăng:** đọc comment gần nhất trên PR-42 để không lặp; mỗi issue tính năng tối đa 3–4 comment (sắp vượt → tách story mới, `aa-jira-update`).

**Nội dung sẵn đăng:**

Dạ chị,

* Trang Hôm nay của chủ doanh nghiệp hiện các giá tour đang chờ duyệt

**Câu → bằng chứng** (nội bộ, không đăng):

| Câu | Bằng chứng | Ghi lúc |
|---|---|---|
| Trang Hôm nay của chủ doanh nghiệp hiện các giá tour đang chờ duyệt | ⚠ thiếu bằng chứng | 18:17 |

---

## Không lên Jira

- CI hygiene: đọc release trivy không còn đỏ khi GitHub giới hạn lượt gọi ẩn danh — không gắn issue Jira (việc kỹ thuật / nội bộ)
- Phần guard của snapshot: ci_hygiene từ khoảng 350 giây còn 39 giây — không gắn issue Jira (việc kỹ thuật / nội bộ)
- GL-11 đạt: khôi phục một đại lý Booking (đại lý thử) 1.726/1.726 dòng, 48 bảng; gate go-live 4/26 — không gắn issue Jira (việc kỹ thuật / nội bộ)
- Trang Đối chiếu sheet + Upload preview tách dòng bị bỏ; live 8de432aa, CIS 547; còn kiểm số + ảnh — không gắn issue Jira (việc kỹ thuật / nội bộ)
- S1 đọc đủ mọi đoạn của một ngày bị lặp tiêu đề; live da83e7af, đếm Dev 929 tour — không gắn issue Jira (việc kỹ thuật / nội bộ)
- Thư mục ảnh không còn gắn vào tour trùng tên khác số ngày; live 1e659dd0, chờ sync để sửa 8 thư mục — không gắn issue Jira (việc kỹ thuật / nội bộ)
- Worker lease keeper fixes lost recompute leases — không gắn issue Jira (việc kỹ thuật / nội bộ)
- Photo recheck dry run + 31-tour fanout — không gắn issue Jira (việc kỹ thuật / nội bộ)
- Review reworded badge wraps at 390 px (admin visual check green) — không gắn issue Jira (việc kỹ thuật / nội bộ)
- Booking price dates inside the version travel dates, owner decisions — không gắn issue Jira (việc kỹ thuật / nội bộ)
- View-as hint links the owner Today view — không gắn issue Jira (việc kỹ thuật / nội bộ)
- Partner vite 8.4.4 (security advisory) — không gắn issue Jira (việc kỹ thuật / nội bộ)
- Slice I shipped: root #1333 (session metrics + memory cap 60), #1334 (lane tier + budget, reviewer follows tier), #1335 (ship cred-wait, MERGED from exit line, PIPE-2, deploy coverage test). All first-pass. — không gắn issue Jira (việc kỹ thuật / nội bộ)

---

## Bản đã soạn lại để duyệt (17/12 tối) — thay cho 2 nháp tự sinh ở trên

### A. PR-36 (comment, không tag)

Dạ chị, cập nhật 17/12:

* **Luật duyệt mới đã lên Dev (việc 1 sau buổi họp 17/12):** ai không có quyền đăng bài thì luôn gửi bài cho chị hoặc anh duyệt, kể cả vai Content Team chuẩn, dù công tắc "duyệt hai người" đang bật hay tắt. Giới hạn chi phí AI mỗi ngày áp cho mọi vai này. Đầu tuần sau em thử trọn vòng bằng tài khoản thử (gửi duyệt, rồi vai chủ doanh nghiệp đăng), xong mới chuyển Trang sang vai chuẩn.
* **Ảnh stock theo quyết định 17/12:** 276 ảnh Shutterstock/Getty đã ẩn khỏi tour, khôi phục được. 103 tour từng dùng các ảnh này vẫn còn ảnh khác, không tour nào hết ảnh. 18 ảnh bìa địa điểm bị gỡ, 14 đã thay bằng ảnh khác, 4 đang trống chờ ảnh mới.
* **Trang duyệt ảnh và báo cáo độ phủ ảnh theo nước** đã chạy trên Dev. Nước nào chưa có ảnh thì trang ghi rõ và dẫn sang trang Sources.
* **Review Queue hiện đoạn gốc của nhà cung cấp** ngay cạnh câu cần xem, để đối chiếu nhanh. Nút "Giữ" đã chạy. Nút "Bỏ câu" (viết lại phần bị ảnh hưởng trong tour) đang làm, xong trong tuần tới.

Câu → bằng chứng (nội bộ, không đăng): luật duyệt = CIS #1922 (6ec375af, deploy api + admin xanh, /health 200), thử trọn vòng còn lại = AA-1429; ảnh stock = checklist 17:24 (restore s3 scripts/restore/s314/stock-photos-276-…json, tour-sync PASS 13/13); duyệt ảnh + độ phủ = CIS #1909–#1916 live; đoạn gốc = CIS #1921 (36906813, visual check xanh); "Bỏ câu" = l11 PR2 sang S315.

### B. PR-42 (comment, không tag)

Dạ chị, cập nhật 17/12:

* **Trang Hôm nay của chị hiện các giá tour đang chờ chị duyệt.**
* **Dòng giá điền sẵn khi đề xuất giờ luôn nằm trong khoảng ngày đi của bản giá:** đã sửa lỗi anh gặp khi chạy thử lúc họp 17/12 (dòng 1/1–31/12 nằm ngoài bản giá hết hạn 31/10).
* **Còn lại của mục này:** chị tự duyệt một lần trên tài khoản của chị, gồm cài ứng dụng xác thực rồi duyệt 1 bản giá, khoảng 5 phút. Tới 17/12 hệ thống chưa ghi nhận lần tự duyệt nào nên mục này vẫn mở.

Câu → bằng chứng (nội bộ): Booking #491 (bfa67194, deploy xanh), test tripPlans.test.mjs; audit_logs owner_self_approved = 0 dòng (17/12 17:45).

### C. PR-20 báo cáo tuần 14–18/12 (story mới + comment tag @thule)

Nội dung: `jira-weekly-PR20.md` (cùng thư mục), thêm dòng sau vào mục CIS:
"6. Việc 1 trong 12 việc đã lên Dev: ai không có quyền đăng bài thì luôn gửi duyệt; thử trọn vòng bằng tài khoản thử đầu tuần sau."

### Kết quả đăng (17/12 ~20:00, tools/jira/post_comment.py, REST)

- A. PR-36: đã đăng, comment 10842.
- B. PR-42: chưa đăng, tech lead giữ lại để gom vào lần cập nhật sau (đưa duyệt lại).
- C. PR-20: chưa đăng, tech lead chốt báo cáo tuần gom vào cuối tuần (hết thứ Sáu 18/12) → phiên S315.
- 9 comment 17/12 đăng nhầm qua connector: đã đăng lại qua REST và xoá bản cũ (tech lead yêu cầu): PR-32 10833→10843, PR-34 10834→10844, PR-35 10835→10845, PR-39 10836→10846, PR-40 10837→10847, PR-43 10839→10848, PR-44 10838→10849, PR-23 10840→10850, PR-26 10841→10851 (DELETE 204 cả 9; đọc lại chỉ còn bản mới).
- Guard: .claude/settings.json deny addOrEditJiraIssueComment + createJiraIssue của connector (root PR chốt phiên).
