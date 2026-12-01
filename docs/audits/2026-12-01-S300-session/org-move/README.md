# Nonprod account joins the AA organization (S300, 01/12/2026, a day early)

Runbook: AA-CIS-Infra `docs/runbooks/org-move-day-of-checklist.md`. The reseller confirmed the Billing Transfer complete
at 17:17 ICT and asked for the invite the same day; the tech lead said go. IDs masked; the private session notes hold them.

| Step | Time (UTC) | Result |
|---|---|---|
| 1 Pre-move snapshot | 10:19-10:22 | org = reseller's; ECS 7/7 running = desired, COMPLETED, latest revision running (CIS api 1336 / worker 905 / admin 137, Booking api 191 / admin 92, CRM api 241 / web 218); health 200 everywhere (CIS 512, bk-079, crm-092); RDS available; 3 TripPlanner Lambdas Active, same code hash; Bedrock 6/6 models AVAILABLE + AUTHORIZED; `shared.job` 0 queued / running |
| 1.8 Final Cost Explorer refresh 25/11-02/12 | 10:22 | 214 service rows + 437 App-tag rows, no errors, 0.03 USD (run in the CIS container through `cost_explorer_daily.refresh`; the E2E admin is read only). Daily refresh switch left on (default). |
| 2 Billing Transfer | 10:23 | `ACCEPTED`, start 2026-12-01 07:00 ICT, no end |
| 3 Invite (management) | 10:23 | handshake `OPEN` |
| 4 Accept (nonprod) | 10:23 | `ACCEPTED`; the org is now the AA organization, account under the root |
| 5 Smoke | 10:25-10:27 | 1.2-1.6 identical; LLM probe 42 calls, 35 ok: every nonprod-account route (incl. Cohere Embed v4, judge / validate models), the serving account, Anthropic API and OpenAI API answer; 7 refused = the fallback account's known account-level block (unchanged since 29/10); 0.008 USD |
| 6 Apply 3 (local) | 10:28 | plan 1 import, 7 add, 2 change, 0 destroy; applied. Account in OU Transitional (SCPs FullAWSAccess + aa-scp-deny-leave-close), budget 350 USD, org budget 300 -> 450 USD (tech lead), anomaly monitor + subscription, Identity Center AA-Admin / AA-Developer, governance tags. Email and name unchanged. `MGMT_TFVARS` secret updated 10:30. |
| 6.7 CI checks | 10:30-10:45 | Terraform Drift: management plan exit 0 (in sync). Terraform Apply root=management run 46627632753: plan "No changes", `org` deployment approved by the tech lead, apply success |
| 7 Close the day | 10:47 | ECS and health identical to step 1; membership OU Transitional |

Left for the tech lead: one sign-in through the access portal as AA-Admin into the nonprod account (6.6). From 03/12:
the README list (pro forma billing view, anomaly monitor stops, CloudTrail second copy after 7 days, reseller access
after R3, apply 4 after a quiet week). The November AWS figure for the nonprod account stays the CIS estimate stored
before the move (269.88 USD, protected by the weak-answer guard) until the reseller's invoice.

## RCP and tag policies (same evening)

Infra #1103 (083982a7), Terraform Apply root=management run 46634726562 (`org` approved by the tech lead): 5 to add, 2 to
change, 0 to destroy. Root policy types SCP + RCP + TAG_POLICY enabled; RCP `aa-rcp-enforce-tls` on Transitional and
NonProd; report-only tag policy `aa-tag-policy-core` at the root (11 keys effective on the nonprod account).

| Check | Time (ICT) | Result |
|---|---|---|
| Same signed S3 request over HTTPS / HTTP | ~18:25 | HTTPS ok; HTTP AccessDenied "explicit deny in a resource control policy" |
| App health after the apply | ~18:27 | 8/8 = 200 |
| Deliveries about 1 h later | 19:45 | ALB access logs newest object 19:45; CloudTrail logs bucket newest 19:16; account trail delivered 19:41 and organization trail 19:37, no delivery error; health ready 3/3 = 200 |
