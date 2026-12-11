---
id: OPS-04
title: Incident response
description: Severity levels, who to tell and when, the first steps for an incident during the dev phase, and the personal-data breach branch (agency as controller; AA as controller, notifying within the period the law of the country where AA's legal entity is registered sets, 72 hours as the internal target).
type: how-to
status: active
owner: nghiep
audience: [engineer, devops, cto, agent]
applies_to: [ecosystem]
last_reviewed: 2026-11-06
review_every_days: 90
related: [OPS-01, OPS-02-cis, OPS-04-5xx-spike, OPS-10, SEC-01, SEC-04, SEC-04-dpa-agreement, skill/aa-ship/SKILL.md, AA-869, AA-892, AA-873, AA-820, AA-1209]
---

# Incident response

Owner: the tech lead (on call for everything during the dev phase). Created S241 (AA-869). Runbooks and playbooks:
[operations index](README.md) (rollback runbooks moved there from `skill/aa-ship/SKILL.md` §5, AA-892). Alarms e-mail
on ALARM and on OK (D-20).

## Severity

| SEV | Meaning | Examples | Response |
|---|---|---|---|
| SEV1 | Customers or tenants cannot use a product, or data is exposed or lost | API 5xx for everyone, tenant sees another tenant's data, secret leaked, DB down | Start now, any hour. Tell the business owner within 30 min. Tenants told within 2 h if they are affected. |
| SEV2 | A feature is broken or degraded, with a workaround | One page 500s, pipeline jobs stuck, e-mail codes delayed, one alarm firing for > 30 min | Same working day. The business owner is told if a tenant noticed or a deadline is at risk. |
| SEV3 | Internal only, no customer impact | Dev-only error, flapping alarm, CI broken | Backlog item. |

When unsure, pick the higher severity and lower it later.

### Alert severity (page / ticket)

Every CloudWatch alarm and every EventBridge rule that e-mails carries the tag `Severity` (AA-1171, S287 decision D5):

- **page**: a person acts now, any hour: security and identity signals, the NAT instance (all private egress), the
  database down or stopped, and failed delivery of the alerts topic itself. A page alarm notifies the alerts topic
  and the page topic (`aa-ecosys-<env>-page-alerts`), so a pager or phone channel added to the page topic later gets
  only these.
- **ticket**: handled in working hours. On Dev that includes a service with no healthy task (no real users yet);
  re-rate the service-down alarms to `page` when the first prod service goes live (a one-line Infra change).

An alert's severity is not its SEV: a page alert usually opens a SEV1 or SEV2, a ticket alert a SEV2 or SEV3. The full
list of alert conditions, with severity, threshold, where it is changed and the live state, is the CIS admin page
**Platform › Alerts › Catalogue**; the generated list of Terraform alarms is [alarms](../generated/alarms.md).

## First 15 minutes

1. **Confirm.** Reproduce it on the live URL (curl or browser). Read the alarm e-mail and the app log
   (`/ecs/aa-cis-dev`, `/ecs/aa-booking-dev`, `/ecs/aa-crm-dev` for the CRM API, CRM web and portal, Lambda logs).
   Note the start time.
2. **Stop the bleeding.**
   - Bad deploy: roll back ([CIS](runbooks/rollback-cis.md), [Booking](runbooks/rollback-booking.md),
     [any ECS service](runbooks/rollback-ecs.md): the staff admins, the CRM API and web, the TripPlanner web,
     [TripPlanner Lambdas](runbooks/rollback-tp-lambda.md), [Terraform](runbooks/rollback-terraform.md)). No frontend
     runs on Vercel any more (AA-911, AA-1038).
   - Leaked secret: rotate it first and investigate second ([secret rotation](runbooks/secret-rotation.md)).
   - Runaway job or cost: cancel the job or lower its cost-guard budget ([queue stuck](playbooks/queue-stuck.md),
     [cost spike](playbooks/llm-cost-spike.md)). There is no per-kind pause switch ([job kinds](job-kinds.md)).
   - Data exposure: close the route (tenant-pool flag, WAF rule or rollback) before looking for the cause
     ([feature flags](feature-flags.md)).
3. **Freeze.** No merges to the affected repo until it is stable. Pipeline waves are paused.
4. **Write it down.** Open a Linear issue `[Incident] <short title>` with a timeline as you go (times in
   ICT). Commands and outputs go in the issue, never secret values.
5. **Tell people** (below) once the severity is clear.

## Security alert e-mails

Subjects start with `[aa-sec]`; the rules and the live check are listed in [the security baseline](../security/baseline.md).

- **`sso_admin_signin`**: an Identity Center session on an administrator permission set started. Expected only when the
  tech lead signs in. If it was not you, treat it as SEV1: sign out every session and reset the user in Identity
  Center, then read what the session did (next item, or CloudTrail Event history by user name).
- **`admin session digest`**: the follow-up for the same session, sent within about two hours of its last call (or when
  its credentials expire): calls per service, every DELETE then every other WRITE call with its resource name and
  error code, read-only calls by count. Read the delete and write lists first; an unknown call is SEV1 even if the
  sign-in was yours. A digest marked `(continued)` covers calls made after an earlier digest of the same session; one
  marked `(partial)` covers calls up to the time it states only (the run ran short of time), and a continued digest
  follows within the hour. `WARNING: the lookup hit its page cap` means the counts are a lower bound: read the rest
  in CloudTrail Event history. The digest reads the regions the organization region policy allows (us-east-1,
  us-west-1, us-west-2). Calls to services that policy exempts from the region rule (global services, Bedrock, KMS,
  ACM and the like), made in any other region, are not in the digest: for a session you did not start, also read
  CloudTrail Event history in those regions.
  No digest after a sign-in alert: check the function's `-errors` alarm and its log group
  (`/aws/lambda/aa-sec-dev-admin-session-digest`).
- Other `[aa-sec]` rules (IAM, security-group, trail, root, Access Analyzer): expected only from Terraform or a
  planned change; otherwise follow the first 15 minutes above.

## Who is told

| Who | SEV1 | SEV2 | Channel |
|---|---|---|---|
| Business owner | within 30 min | if a tenant noticed or a deadline is at risk | Zalo (plain text, short) |
| Affected tenants | within 2 h, then on each change and on resolution | only if they reported it | E-mail from the tech lead (no agent names, no internal issue keys) |
| Agency (as controller of its clients' data) | if the agency's personal data is involved: the [processor path](#personal-data-breach) below | no | E-mail to the agency owner |
| Authority and data subjects | if personal data AA controls is involved: the [controller path](#personal-data-breach) below (the personal data law of the country where AA's legal entity is registered) | no | Business owner, with counsel |

## Personal data breach

Any SEV1 where personal data may have been exposed, lost, changed or read by someone who should not have it also
follows this branch. The timings come from the [DPA](../legal/dpa.md) clause 8 and, for the records AA controls
itself, from the personal data law of the country where AA's legal entity is registered: AA notifies within the period
that law sets, and works to **72 hours from awareness as its internal target** whatever the law allows. **Counsel
confirms the triggers, the authority, the form and the channel before the first real personal data** (DPA C5).

*AA's legal entity and its law (the business owner fills this in after prod goes live):* entity [●]; registered in
[●]; personal data authority and its breach deadline [●].

**1. Whose data is it?** Decide in the first hour; count rows, never read them (the agent hook refuses row reads).

| Data | AA's role | Path |
|---|---|---|
| An agency's data: CRM clients, leads, trips and messages (schema `crm`); its Content studio inputs; Trip Planner leads sent to it | Processor (DPA clause 1.2) | Processor path |
| AA's own records: staff, agency account and billing contacts, AA's own Booking and Trip Planner customers held today, AI and usage ledgers, security logs | Controller (DPA clause 1.4) | Controller path |

Both paths can apply to one incident. Which tables and personal-data classes are involved: the
[compliance register](../legal/register.md) (records of processing and the `pii:` column inventory).

**2. Processor path (the agency is the controller).**

| When | Do |
|---|---|
| T0 + 2 hours (target) | E-mail the agency owner with the template below: what is known, from when, what the agency sees |
| T0 + [24] hours (DPA clause 8.3, counsel) | The breach notice of DPA clause 8.2: nature, categories and approximate numbers of people and records, likely consequences, measures taken, a contact |
| On each change, at least every 24 hours | An update to the agency |
| Resolution + [5] business days | A written summary to the agency: timeline, cause, data, fix, prevention |

AA does not notify an authority or the agency's clients itself unless the agency asks in writing or the law requires
it (DPA 8.4). The agency carries its own deadline, within the period its own law sets (an EU agency: 72 hours under
GDPR Article 33). Give it the facts it needs for that.

**3. Controller path (AA is the controller).**

| When | Who | Do |
|---|---|---|
| T0 + 30 minutes | Tech lead | Tell the business owner (the SEV1 rule above), saying that personal data AA controls is involved |
| As soon as the facts allow | Tech lead | Prepare the facts: what happened and when, which data categories and how many people and records, likely consequences, the measures taken, the AA contact |
| **T0 + 72 hours (internal target), and never later than the applicable law allows** | Business owner | When the breach meets the notification threshold of the law of the country where AA's legal entity is registered: notify its personal data authority, on the form and channel counsel confirms. Treat a breach that may cause serious harm to the people concerned as notifiable until counsel says otherwise |
| With counsel | Business owner | Whether to tell the people concerned, and the duties of the laws of their countries (for example GDPR Articles 33 and 34) |

This path applies whatever AA's size: plan for it even if the applicable law exempts small businesses, until counsel
confirms. Keep in the incident issue: the times, who decided, what was sent to whom (copies without personal data).

## Notice template (tenant e-mail)

```text
Subject: [Adventure Asia] Service issue — <product>, <date>

Hello <name>,

From <start time ICT> <product> <what the tenant sees, one sentence>.
We are <what we are doing now, one sentence>. Your data <is / is not> affected.
Next update by <time ICT>, or sooner when it is resolved.

<tech lead name>, Adventure Asia
```

Resolution notice: what happened (one sentence), when it ended, what the tenant needs to do (usually
nothing), and what changes so it does not happen again.

## After the incident

- SEV1 and SEV2: a short write-up in the Linear issue within 2 working days. Cover the timeline, the
  cause, what detected it (an alarm or a person), and the follow-up issues.
- A missing alarm or log becomes an issue. A wrong assumption becomes a line in `skill/aa-lessons/lessons.md`.
