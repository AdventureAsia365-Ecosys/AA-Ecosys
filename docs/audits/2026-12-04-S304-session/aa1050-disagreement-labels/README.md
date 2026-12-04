# AA-1050 W4 item 1 — labelled claim-shadow disagreements (S304, 04/12/2026)

Phiên S304, Claude Code. Chi phí 0 USD (không gọi model trả phí qua gateway; panel là agent Claude Code).

## Nguồn

- `shared.claim_shadow_verdict` trên Dev: 24 dòng, tất cả `run_kind = replay`; **23 `disagree`** (12 T2, 11 T9 blog),
  1 `agree`. Mục tiêu "~30 ca" của Done-when chỉ có 23 ca tồn tại, dùng hết 23.
- Xuất bằng script chỉ đọc qua ECS exec (qua guard PII `--check`), che tên đại lý / CTA / e-mail / URL / số điện thoại.
  Kiểm toàn vẹn: 23/23 `content_sha_ok`, 22/23 `cache_key_match`, 219/219 câu khớp `claim_hash`.
- Text từng ca và lý do của từng người gán nhãn nằm ngoài repo (`.tmp-session/S304/`), repo chỉ giữ id, phiếu, đếm
  (`labels.json`).

## Cách gán nhãn

3 agent độc lập mỗi ca, không thấy phiếu nhau, mỗi agent một góc đọc (theo nguồn trước / theo câu trước / biên tập viên
kiểm sự thật). Mỗi câu bị gắn cờ: `unsupported` / `supported` / `voice` (D3: suy tư không nêu sự thật về chuyến đi).
Kết luận đối tượng = đa số 2/3. "Instrument đúng" = kết luận đa số trùng verdict của shadow.

## Kết quả

| | Ca | Shadow đúng | Tỉ lệ |
|---|---|---|---|
| T9 blog | 11 | 10 | 91 % |
| T2 rewrite | 12 | 6 | 50 % |
| **Tổng** | **23** | **16** | **70 %** |

- 21/23 ca cả 3 phiếu giống nhau; 0 ca hoà.
- Mức câu: 219 câu bị shadow gắn cờ → đa số nói 33 `unsupported` (15 %), 161 `supported`, 24 `voice`, 1 hoà.
  Shadow đúng ở mức đối tượng chủ yếu nhờ một câu thật sự sai trong nhiều câu gắn cờ thừa.
- T9: baseline (F9) đã `warn` ở 9/11 ca và các cờ của nó đúng; bất đồng chủ yếu là mức nặng (warn vs hold), không phải
  có lỗi hay không.
- T2: baseline (brand_claims, xác định) `pass` ở cả 12 ca; 6 ca shadow bắt được lỗi thật mà baseline bỏ sót, 6 ca shadow
  gắn cờ nhầm hoàn toàn.

## Kết luận cho AA-1050

- Thước đo W4 mục 1 (≥ 80 % ca bất đồng shadow đúng): **70 % — không đạt**. Không lật enforce cho lớp nào
  (`ENFORCE_OVERRIDES` / `CALIBRATED` giữ rỗng). T9 riêng đạt 91 % nhưng chỉ 11 ca và độ chính xác mức câu 15 %, nên
  một lần hold dựa trên shadow sẽ kèm rất nhiều câu gắn cờ sai cho người duyệt.
- Đề xuất: đóng AA-1050 Done-with-scope (shadow giữ vai trò đo, không enforce); việc nâng độ chính xác mức câu thuộc
  cổng T10 (AA-790) / epic AA-1212.
