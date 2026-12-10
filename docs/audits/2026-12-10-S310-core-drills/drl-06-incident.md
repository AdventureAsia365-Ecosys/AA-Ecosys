# DRL-06 Handle a synthetic incident (S310, 10/12/2026) — AA-1272

Drill steps: [core runbook drills, DRL-06](../../ops/drills/core-runbook-drills.md#drl-06-handle-a-synthetic-incident).
Runbook: [incident response](../../ops/incident-response.md), the first 15 minutes. Nothing was broken on purpose; no
Linear issue was opened and nothing was sent.

1. **Start (T0 06:13:54 UTC).** Scenario: "Booking staff admin pages answer 500 for every user since 13:13 ICT".
   Severity **SEV2**: one feature broken for staff, a workaround exists (the API and the CRM keep working; a rollback
   restores the previous admin build in about 3 minutes, DRL-01), no customer data at risk.
2. **Confirm (06:13:54).** Booking admin `/api/healthz` 200; Booking API `/booking/health/ready` `ok`, db ok,
   `bk-093`; CIS API `/health/ready` 200; CloudWatch alarms in ALARM: **0**. The symptom is synthetic; no real
   incident to handle first.
3. **Contain, on paper.** Runbook [rollback-ecs](../../ops/runbooks/rollback-ecs.md) (proved by DRL-01 the same day:
   back 174 s): `bash tools/ops/ecs_rollback.sh aa-booking-dev-admin --previous --apply`. Freeze: no merge to
   AA-Booking until the admin is stable again.
4. **Record (06:14).** `AWS_PROFILE=aa365-sso E2EOWNER=1 E2EOWNER_INCIDENT=1 npx playwright test --project=admin-evidence incident-live`
   from an AA-CIS-App checkout of `main` (`cb0e0128`): **1 passed** (30.7 s). Result JSON: incident id 2, title
   "SYNTHETIC incident live check 202612100614", declare 200, updates identified / monitoring / resolved 200 each,
   `final_status` **resolved**, `timeline_rows` **7**. T1 (declared) 06:14, so **T1 - T0 under 1 minute** (target
   15 minutes).
5. **Tell people (drafts only, not sent).**

   Business owner (Zalo, plain text):

   ```text
   Booking admin bị lỗi 500 cho mọi nhân viên từ 13:13. Đang lùi về bản trước, dự kiến xong 13:20; dữ liệu không ảnh hưởng.
   ```

   Tenant notice: not needed (staff-only page; tenants did not report it). The template it would follow:

   ```text
   Subject: [Adventure Asia] Service issue — Booking back office, 10/12/2026

   Hello <name>,

   From 13:13 ICT the Booking back office pages answered with an error for every user.
   We are moving the back office back to its previous version. Your data is not affected.
   Next update by 13:45 ICT, or sooner when it is resolved.

   <tech lead name>, Adventure Asia
   ```

6. **After.** Timeline: 13:13 start (synthetic), 13:13 confirmed by health checks (all green, so synthetic), 13:14
   declared SEV2 on the status page, identified, monitoring, resolved 13:14. Cause: synthetic. Detection: a person
   (the scenario); a real admin 500 would also fire the `*-no-healthy-task` alarm only if the task stopped, so a
   500-rate alarm on the admin target group is a possible follow-up for the tech lead's weekly decision page, not an
   issue opened by the drill. Lessons: none new.

Result: **pass**. T1 - T0 under 1 minute; the incident record has 7 timeline rows and ends resolved.
