# S301 — Alarm "aa-cis-dev-crm-edge-rate-blocked" (02/12/2026)

**Hiện tượng:** alarm bật/tắt 7 lần 07:52 → 12:14 ICT, mail AWS Notifications gửi tech lead.

**Nguồn (log WAF, đếm, không dump):** 447 request bị luật `CloudFrontViewerRateLimit` chặn (429), toàn bộ vào host
portal (`/portal/account/*`, `/portal/content`…), user agent HeadlessChrome, viewer IP là IP đám mây của runner GitHub
(Azure / AWS), 8 lượt từ 07:51 tới 11:58 ICT — đúng giờ job **Visual (agency host, signed in)** chạy sau mỗi Deploy Web
Dev của AA-Partner. Một run chụp mọi trang × 2 cỡ × 2 theme vượt 5000 request / 5 phút / viewer → các trang sau nhận
429 → 9/9 run Visual sau deploy ngày 02/12 đỏ. Không phải tấn công.

**Sửa:** AA-Partner #450 (87425c1d) — spec Visual trên host thật đếm request cùng origin trong cửa sổ 5 phút, chờ
trước trang kế khi chạm 4000 (80 % ngưỡng). Luật WAF giữ nguyên.

**Bằng chứng sau sửa:** run tay `visual.yml` base_url = portal, pages = all (run 46819270171): success; public 28 passed,
signed-in 77 passed / 190 skipped (trang phiên e2e bị chuyển hướng); log "request budget" chờ 6 lần (2–154 s); metric
`BlockedRequests` của luật = 0 trong 05:40–06:15 UTC; alarm OK từ 12:14 ICT.
