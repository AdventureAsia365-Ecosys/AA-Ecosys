# ECS exec + S3 — query DB từ container

RDS trong private subnet → chạy script Python (asyncpg) trong container qua ECS exec, lấy kết quả qua S3. Bản chuẩn là
runbook `docs/ops/runbooks/ecs-exec-s3-mediated.md` ở repo gốc (tiếng Anh, có bước verify + dọn file S3); file này là
bản tóm tắt nhanh — khi lệch, runbook thắng và file này được sửa theo.

**Chỉ phiên điều phối chạy ECS exec.** Hook `.claude/hooks/subagent-guardrails.sh` chặn subagent gọi
`aws ecs execute-command` (và `run-task`, `update-service`…). Subagent soạn script + lệnh, trả về cho điều phối; đừng
lách qua script trung gian (`bash run.sh`) — hook chỉ đọc dòng lệnh, nhưng luật thì vẫn áp.

**Điều phối cũng chỉ chạy qua `tools/ecs/ecsx.sh`** (AA-1024 G3, S272): hook `aa_shell_guard` rule ECS-1 chặn
`aws ecs execute-command` gõ tay và script `.tmp-session` có lệnh đó (terminal SSM cắt output im lặng 10 lần). ecsx tự
chạy lại một lần khi lượt khởi động bị mất, giữ bản output ở `.tmp-session/ecsx/<run id>.out`, ghi heartbeat
(`scripts/out/<id>.txt.running`, deploy gate CIS đọc nó: heartbeat < 120 s chưa có `.done` thì chặn deploy, AA-CIS-App `shared/jobs/exec_heartbeat.py`). Mẫu lệnh trần bên dưới chỉ để hiểu ecsx làm gì.

## Ai đăng nhập DB, được làm gì

- Container CIS (`aa-cis-dev-api`, `aa-cis-dev-worker`): `DATABASE_URL` = **`cis_app`** (secret `aa-cis/dev/rds-cis-app`):
  đọc/ghi mọi bảng CIS (kể cả bảng RLS), không DDL, không ghi `shared.schema_versions`. `booking.*` / `tripplanner.*`
  chỉ vài view hợp đồng (`booking.v_ops_*`, `booking.v_supply_*`, `tripplanner.v_ops_traffic_daily`); bảng gốc → 42501.
  Không có quyền gì trên `crm`.
- Task role CIS bị **Deny** `GetSecretValue` trên `aa-cis/dev/rds` (master), `aa-cis/dev/db-migrator`, `booking/*`,
  `tripplanner/*` → không lấy DSN master trong script.
- Container CRM (`aa-crm-dev-api`): login `crm_app`, chỉ schema `crm`, đọc dữ liệu tenant qua `app.tenancy.tenant_tx()`
  (RLS theo `app.tenant_id`). Từ AA-1440 **ECS exec vào CRM api/web đã tắt**: script CRM chạy ở *task mode* (task
  một lần `aa-crm-dev-ops-read`, KHÔNG task role → không KMS/S3/SES, chỉ `DATABASE_URL`, mọi phiên DB read-only; output
  lấy từ log task). Script cần ghi hoặc cần AWS → staff route / `crm.job` / cửa sổ break-glass của tech lead
  (`docs/ops/runbooks/crm-exec-break-glass.md`).
- Việc cần master (bảng `booking.*` / `tripplanner.*` / `crm.*` ngoài quyền trên, role, `catalog.*`, sửa liên chủ sở
  hữu) → **DB Migrate `mode=run-script`** với file `db/scripts/<name>.py` đã review trong AA-CIS-Infra
  (`db/scripts/README.md`; `READ_ONLY = True` cho script chỉ đọc). Đổi cấu trúc DB là migration của repo chủ.

## Script mẫu (asyncpg, kết quả ra S3)

```python
import asyncio, json, os, boto3, asyncpg

async def main():
    # cis_app; không đọc secret master. application_name "cis-exec" (chuẩn C1.1a; asyncpg bỏ qua PGAPPNAME)
    conn = await asyncpg.connect(os.environ["DATABASE_URL"], ssl="require",
                                 server_settings={"application_name": "cis-exec"})
    rows = await conn.fetch("SELECT ...")  # luôn schema-qualify
    with open("/tmp/result.json", "w") as f:
        json.dump([dict(r) for r in rows], f, indent=2, default=str)
    await conn.close()
    boto3.client("s3", region_name="us-west-1").upload_file(
        "/tmp/result.json", "aa-cis-bronze-005097885195", "scripts/result.json")

asyncio.run(main())
```

Script cần code app → `sys.path.insert(0, "/app")` (có `shared.secrets.get_database_url`).

## Chạy — dùng `tools/ecs/ecsx.sh` (S253), không tự viết wrapper

```bash
tools/ecs/ecsx.sh .tmp-session/S<nnn>/script.py MODE=dry          # task api (mặc định)
ECSX_SERVICE=aa-cis-dev-worker tools/ecs/ecsx.sh .tmp-session/S<nnn>/script.py   # container worker tự chọn
ECSX_SERVICE=aa-booking-dev-api tools/ecs/ecsx.sh .tmp-session/S<nnn>/bk.py        # chế độ local (không S3), S257
ECSX_SERVICE=aa-crm-dev-api tools/ecs/ecsx.sh .tmp-session/S<nnn>/crm.py         # task mode (task một lần, không exec), AA-1440
tools/ecs/ecsx.sh --help                                                          # mọi biến ECSX_*
```

Công cụ đưa script + `tools/ecs/ecsx_runner.py` lên S3. Phiên SSM chỉ khởi động runner. Runner tự tách khỏi phiên
(`setsid`), chạy script với cwd `/app` (đã có `/app` trên `sys.path`), rồi ghi toàn bộ stdout+stderr lên
`scripts/out/` của bucket bronze. Máy local chờ file `.done`, in output, xoá object và thoát bằng exit code của script.
Phiên SSM đứt cũng không mất output, và script không chết theo phiên. Script chỉ cần `print`, không phải tự upload S3.
`VAR=value` thành biến môi trường của script. Chế độ S3 chỉ cho container CIS (task role CRM/Booking không ghi được
bucket bronze).

**Chế độ local (S257, mặc định cho mọi service không phải `aa-cis-*`: Booking, CRM).** Output nằm lại
`/tmp/ecsx-<id>.out` trong container (runner tách nền, ghi dần); máy local gọi các exec ngắn
`ecsx_runner.py read <id> <offset> <len>` in từng dòng `ECSX_CHUNK` (base64 + CRC32), kiểm offset/độ dài/CRC, in ra,
hỏi lại đoạn bị terminal SSM cắt; xong thì xoá file `/tmp`. Script tới container qua URL presign S3 (container tải
bằng Python urllib — image Booking/CRM không có curl; GET presign không cần quyền task role) hoặc, nếu không được /
`ECSX_SHIP=inline`, theo từng mẩu base64 ngay trong lệnh exec; cả hai kiểm sha256 trước khi chạy. Bỏ dở (hết
`ECSX_TIMEOUT`) → đọc tiếp bằng `tools/ecs/ecsx.sh --resume <id> <offset>` (cùng `ECSX_SERVICE`). Output rất lớn đọc
chậm (~1 KB mỗi exec, vài giây mỗi lần): script nên in tóm tắt gọn.

(File tạm trên máy: dùng `.tmp-session/` trong workspace thay cho `/tmp` như runbook.)

## Lưu ý

- `--command` không qua shell: `;`, `&&`, pipe phải nằm trong `sh -c '…'`.
- **Không đọc kết quả qua terminal SSM.** Output dài (JSON một dòng vài KB, nhiều dòng liền) làm phiên đóng sớm
  (`Cannot perform start session: EOF`) và mất dữ liệu im lặng (S237, S248, S251, S253). Mọi container: `tools/ecs/ecsx.sh` (CIS qua S3; Booking/CRM chế độ local
  đọc theo đoạn, S257).
- `execute-command` có thể treo tới ~120 giây → chạy nền, poll S3. Script > 5 phút không chạy qua exec (deploy thay task
  là chết giữa chừng; exec nền cũng tự ngắt) → one-off ECS task, job trên worker, hoặc chạy sau khi mọi PR backend đã merge.
- zsh không word-split biến chứa nhiều flag → `bash -c` hoặc flag rời.
- Dùng task của `aa-cis-dev-api` cho query. Việc dài thì enqueue job vào `shared.job` (chạy trên worker).

## Log

- ECS CIS: `/ecs/aa-cis-dev` — một log group cho api và worker, phân biệt bằng stream prefix (retention 30 ngày);
  nhật ký phiên exec `/ecs/aa-cis-dev/exec-sessions` (365 ngày). Booking: `/ecs/aa-booking-dev`; CRM: `/ecs/aa-crm-dev`.
- Lambda còn lại trên acc2: `aa-cis-dev-dfs-balance-check` (kiêm ops probe gọi `/admin/waves/check`),
  `aa-cis-dev-rds-snapshot-expiry`, `aa-identity-dev-*` (Cognito trigger), `aa-tripplanner-dev-browse` / `-assembly`.
  Các Lambda pipeline CIS cũ đã gỡ (AA-750). Log group: `/aws/lambda/<tên>`.

## DBeaver qua SSM port-forward

```bash
TASK_ID=$(echo $TASK_ARN | cut -d'/' -f3)
RUNTIME_ID=$(aws ecs describe-tasks --cluster aa-cis-dev-cluster --tasks $TASK_ARN --profile aa365-sso --region us-west-1 --query 'tasks[0].containers[0].runtimeId' --output text)
aws ssm start-session --target "ecs:aa-cis-dev-cluster_${TASK_ID}_${RUNTIME_ID}" --document-name AWS-StartPortForwardingSessionToRemoteHost --parameters "{\"host\":[\"<RDS endpoint>\"],\"portNumber\":[\"5432\"],\"localPortNumber\":[\"15432\"]}" --profile aa365-sso --region us-west-1
```

DBeaver: `localhost:15432`, db `aa_cis_dev`.
