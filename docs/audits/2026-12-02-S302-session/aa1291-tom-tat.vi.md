# AA-1291 — Tóm tắt: đưa acc1 ra khỏi diện "tài khoản cá nhân"

> **Quyết định của tech lead (02/12, S302): giữ acc1 như hiện tại** — độc lập, ngoài org acc4, acc2 vẫn gọi chéo Bedrock qua acc1. Lý do: reseller không bán được Bedrock LLM. Đề xuất bên dưới (đưa acc1 vào org) không áp dụng.


1. Hiện acc1 (tài khoản cá nhân) đang phục vụ 13 model Bedrock cho gateway qua đúng 1 role, nằm ngoài org công ty, và còn là payer của org chứa acc3.
2. Có 3 hướng: (1) đưa chính acc1 vào org công ty (acc4), OU riêng `AI` + SCP chỉ cho Bedrock; (2) tạo tài khoản AI mới trong org rồi bỏ acc1; (3) giữ acc1 đứng riêng tới khi có prod.
3. Đề xuất: hướng (1), vì acc1 giữ nguyên ID, quyền model và quota (2M–30M TPM); CIS, CRM, route control và Terraform phía acc2 không phải sửa gì.
4. Không chọn tài khoản mới lúc này: bài học acc3/acc2 cho thấy tài khoản mới hay bị chặn model mới nhất hoặc quota 0, mất 1–6 tuần.
5. Rủi ro còn lại của hướng (1) là đổi payer (bill qua reseller theo Billing Transfer); kiểm trước bằng 2 lệnh gọi thử từ acc2 (~0,001 USD) và câu trả lời bằng văn bản của reseller.
6. Nếu Bedrock trên acc1 bị từ chối sau khi chuyển: Claude vẫn chạy qua Anthropic API (vốn đi đầu), GPT qua OpenAI API; chỉ nháp trả lời của CRM tụt xuống Nova Lite.
7. Điều kiện trước khi chuyển: xong việc chuyển quyền sở hữu acc1 (OC-024 trễ hạn, OC-029 từ 03/12), TripPlanner có đường qua acc1, acc2 đã sang OU NonProd.
8. Lịch đề xuất: chốt 11/12; chuyển vào OU Transitional 14–15/12; sang OU `AI` khoảng 22/12 (hoặc 05/01 nếu anh không muốn đổi org trong tuần lễ).
9. Ngay hôm nay: đóng băng danh sách ngoại lệ của acc1 (thêm gì phải có Note ADR 0001a trước) kèm test CI; sau khi chuyển xong thì đóng acc3.
10. Chi phí: 0 USD cho org/OU/SCP/role; credit Lift hết hạn 31/12 và vốn không trả cho Claude, nên không ảnh hưởng lịch.

Bản đầy đủ (tiếng Anh, có 5 quyết định cần anh bấm): `aa1291-acc1-exit-decision.md` cùng thư mục.
