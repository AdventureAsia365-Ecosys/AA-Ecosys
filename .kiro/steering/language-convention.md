# Language convention (Nghiệp chốt 19/09/2026; bổ sung S243 N-7; đổi S255)

Bắt buộc mọi phiên trong workspace này:

- **Trao đổi với Nghiệp → tiếng Việt**: chat, giải thích, tư vấn, câu hỏi, báo cáo tiến độ, trạng thái đầu/cuối phiên.
- **Mọi thứ khác → tiếng Anh**: code, comment, commit message, PR title/description, tên branch, Linear issue
  (title/description/comment), docstring, tên biến/hàm, tài liệu kỹ thuật.

**Ngoại lệ giữ tiếng Việt:** log session local (`docs/sessions/*`), memory Notion (`Program Brain/memory.md`), bản tư
vấn / audit viết cho Nghiệp trong `docs/audits/` (S243, N-7).

**Tài liệu công ty (S255, thay N-7):**
- Thân trang trong `docs/` (catalog, guide theo vai trò, guide cho chủ doanh nghiệp) **chỉ tiếng Anh**; không song ngữ
  cạnh nhau, không đoạn trộn hai thứ tiếng.
- Bản tiếng Việt (khi cần) là file anh em `<cùng tên>.vi.md`: giữ front-matter của trang tiếng Anh (cùng `id`), thêm
  `lang: vi` và `translation_of: <đường dẫn trang tiếng Anh>`, `title` tiếng Việt, dịch đầy đủ, trung thành. Trang tiếng
  Anh là bản gốc: sửa nó trước, cập nhật `.vi.md` trong cùng PR. Lint `tools/docs/check_frontmatter.py` kiểm cặp này;
  `/admin/docs` có nút EN/VI. Chi tiết: `docs/STYLE.md` mục Language.
- Gọi theo vai trò, không gọi tên người: "tech lead", "business owner" (CEO), "engineer on duty" (log session, audit và
  memory giữ cách viết của chúng).
