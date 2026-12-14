# OC-107 — Rà soát runbook còn "untested" (S313, 15/12/2026)

Dòng lịch vận hành: OC-107 (`docs/ops/calendar.yaml`, hằng tháng). Tác nhân: Claude Code (lane
l3-ops-calendar-due-1512, chỉ đọc). Không lệnh ghi nào lên AWS; không Terraform apply.

## 1. Danh sách runbook còn `last_tested: untested`

Đọc front-matter của 29 file trong `docs/ops/runbooks/`: **12 runbook còn untested** (S300 đếm 11/28; thêm
`load-test-cis-tp` viết S309).

| Runbook | Loại | Chạy tháng này? | Lý do |
|---|---|---|---|
| `certificate-expiry` | xử lý cảnh báo ACM | **Có, phần chỉ đọc** | Mục "Read the state" và "Verify the result" chạy được hoàn toàn chỉ đọc trên mọi chứng chỉ thật; mục Fix chỉ đi qua Terraform PR và không cần vì không chứng chỉ nào lỗi (mục 2) |
| `chat-alert-channel` | bật kênh Slack cho cảnh báo | Không | Bật kênh = Terraform apply + kết nối Slack workspace bằng tay; chưa có quyết định bật kênh (kênh đang tắt theo mặc định) |
| `crm-keys` | xử lý alarm khoá KMS CRM | Không | Chỉ diễn tập được khi bắn sự kiện thử lên EventBridge (`put-events`, là lệnh ghi) hoặc đổi key policy; lane chỉ đọc |
| `deploy-gate-override` | tech lead cho deploy vượt gate | Không | Cần một wave hoặc job đang chặn thật và quyết định override của tech lead; không có tình huống đó hôm nay |
| `embedding-re-embed` | đổi không gian vector | Không | Ghi DB (cột shadow, fill), gọi model embed có phí; cần quyết định đổi model |
| `key-ceremony` | xoay mọi secret trước pilot | Không | Một buổi có kế hoạch với tech lead, toàn lệnh ghi (xoay secret); hẹn trước dữ liệu pilot thật |
| `load-test-cis-tp` | load test go-live | Không | Tải lên Dev (ghi/tốn tài nguyên), cần cửa sổ không job/wave; không thuộc lane chỉ đọc |
| `pilot-agency-onboarding` | onboard agency pilot | Không | Tạo tenant, mời owner (ghi dữ liệu thật); chờ agency pilot thật |
| `pilot-rehearsal` | diễn tập pilot tổng hợp | Không | 13 bước ghi qua mọi app + trần chi LLM; là một phiên riêng (S311: agent chứng minh luồng) |
| `rollback-booking` | rollback Booking API | Không | Bước 1-3 chỉ đọc đã chạy 19/10 (S243); phần còn lại đổi task definition đang chạy (ghi). Cách làm đã được diễn tập trên ECS chung (DRL-01, S310) |
| `rollback-terraform` | rollback thay đổi Infra | Không | Cần revert PR + Terraform apply (ghi); orchestrator/tech lead mới được apply |
| `ses-bounce` | xử lý alarm bounce/complaint SES | Không | Phần chỉ đọc đã kiểm 19/10 và 28/10; chạy thật cần gửi thư tới hộp thư mô phỏng bounce của SES (ghi, gửi mail) |

Đề xuất tháng sau (01/2027): `ses-bounce` (gửi 1 thư tới `bounce@simulator.amazonses.com` khi orchestrator cho phép
lệnh ghi) hoặc `crm-keys` (một `put-events` thử, cùng mẫu `test-event-pattern` của AA-932).

## 2. Chạy `certificate-expiry` (chỉ đọc) — kết quả: đạt

Lệnh (profile `aa365-sso`, mỗi lệnh một dòng; ARN lấy từ `list-certificates`, không ghi vào đây):

```bash
aws acm list-certificates --region <us-west-1|us-east-1> --profile aa365-sso --certificate-statuses ISSUED PENDING_VALIDATION EXPIRED FAILED INACTIVE --query 'CertificateSummaryList[].[CertificateArn,DomainName,Status,NotAfter]' --output text
aws acm describe-certificate --certificate-arn <arn> --region <region> --profile aa365-sso --query 'Certificate.{Domain:DomainName,NotAfter:NotAfter,Status:Status,Renewal:RenewalSummary,InUseBy:InUseBy,Eligible:RenewalEligibility}' --output json
aws acm describe-certificate --certificate-arn <arn> --region <region> --profile aa365-sso --query 'Certificate.DomainValidationOptions[].ResourceRecord' --output table
dig +short CNAME <ResourceRecord.Name>
```

| Vùng | Tên | SAN thêm | Hết hạn (NotAfter) | Trạng thái | Renewal | Eligible | Đang dùng (số) | CNAME xác thực resolve |
|---|---|---|---|---|---|---|---|---|
| us-west-1 | api-booking.lumiguides.it.com | api-tripplanner | 2027-05-01 | ISSUED | — | ELIGIBLE | 6 | 2/2 |
| us-west-1 | *.lumiguides.it.com | lumiguides.it.com | 2027-05-23 | ISSUED | — | ELIGIBLE | 1 | 2/2 |
| us-west-1 | api-cis-aa365.lumiguides.it.com | — | 2027-06-23 | ISSUED | SUCCESS | ELIGIBLE | 4 | 1/1 |
| us-west-1 | api-cis.lumiguides.it.com | — | 2027-06-24 | ISSUED | SUCCESS | ELIGIBLE | 3 | 1/1 |
| us-east-1 | auth.lumiguides.it.com | staff-auth | 2027-05-01 | ISSUED | — | ELIGIBLE | 2 | 2/2 |
| us-east-1 | img.lumiguides.it.com | — | 2027-05-07 | ISSUED | — | ELIGIBLE | 1 | 1/1 |
| us-east-1 | partner-dev.lumiguides.it.com | — | 2027-05-08 | ISSUED | — | ELIGIBLE | 1 | 1/1 |
| us-east-1 | go-dev.lumiguides.it.com | — | 2027-05-10 | ISSUED | — | ELIGIBLE | 1 | 1/1 |
| us-east-1 | partner-auth.lumiguides.it.com | — | 2027-05-10 | ISSUED | — | ELIGIBLE | 1 | 1/1 |
| us-east-1 | *.lumiguides.it.com | — | 2027-05-12 | ISSUED | — | ELIGIBLE | 2 | 1/1 |
| us-east-1 | partners.lumiguides.it.com | — | 2027-06-15 | ISSUED | — | ELIGIBLE | 1 | 1/1 |

(Ngày NotAfter theo giờ ICT như CLI in ra. "—" ở Renewal = chứng chỉ chưa tới kỳ gia hạn, không có RenewalSummary.)

Kiểm thêm theo runbook:

- Rule cảnh báo: `aa-sec-dev-acm-expiry` (us-west-1) và `aa-sec-dev-acm-expiry-forward` (us-east-1) đều `ENABLED`,
  mẫu sự kiện = Approaching Expiration (30/14/7/3/1 ngày) + Renewal Action Required + Expired; target = topic cảnh báo
  `aa-cis-dev-acp-alerts`.
- Cấu hình tài khoản ACM: `DaysBeforeExpiry` = 45 (đúng như runbook ghi).
- TLS thật (`openssl s_client`, khớp ACM): api-cis 24/06/2027, api-booking 30/04/2027, aa-cis 23/05/2027,
  staff-auth 30/04/2027, partners 15/06/2027.

Kết luận: 11/11 chứng chỉ ISSUED, ELIGIBLE, đang được dùng, mọi CNAME xác thực resolve đúng; không có việc ở mục Fix.
Các bước runbook chạy đúng như viết (lệnh copy được, kết quả đọc được theo các gạch đầu dòng của runbook).

### Phát hiện (đã sửa trong PR này)

1. **Register lệch thực tế**: `api-cis-aa365` và `api-cis` ghi hết hạn 21/01/2027 và 22/01/2027, nhưng ACM đã tự gia
   hạn (RenewalStatus SUCCESS) tới 23/06/2027 và 24/06/2027. Đã sửa `docs/security/secrets-register.yaml` và chạy
   `python3 tools/security/secrets_register.py md --write` (đúng bước "Verify the result" của runbook).
2. **Thiếu một dòng register**: chứng chỉ `partners.lumiguides.it.com` (us-east-1, trang thương mại, S298) không có
   trong register; đã thêm dòng (class auto, hết hạn 15/06/2027).
3. Runbook: thêm mục "Tested log" với dòng chạy chỉ đọc này; giữ `last_tested: untested` vì mục Fix (Terraform) chưa
   từng chạy (cùng cách ghi với `rollback-booking`).
