---
id: OPS-08-s300-aa1198-status-leftovers
title: "S300 AA-1198 evidence: SEV1/2 push, Actions cache source, admin route data render"
description: "Branch evidence of the Ecosystem status page leftovers (CIS 509): the Actions cache forecast rows, the page rendering its data views in the admin route check, and a planted render error caught by it; live Dev evidence added after deploy."
type: report
status: active
owner: nghiep
audience: [engineer, agent]
applies_to: [ecosystem]
last_reviewed: 2026-12-01
review_every_days: 30
related: [AA-1198]
---

# AA-1198 — Ecosystem status leftovers: evidence (S300, 01/12/2026)

Branch evidence from lane l1198 (AA-CIS-App `feat/aa-1198-ops-status-leftovers`, CIS migration 509). Live evidence
(the Dev drill, the incident, the CI proof run) is added here by the orchestrator after deploy.

| File | What it shows |
|---|---|
| `forecast-actions-cache-light.png`, `-dark.png` | The capacity forecast with one GitHub Actions cache row per repo (limit 10 GB, "as of" chip, grey "stale" chip, a rate-limited repo "not measured yet"). Rendered by `next start` against the admin route check stub and its new fixture (invented values; the AA-CIS-App 10.6 GB figure is the real GitHub reading of 01/12). |
| `overview-fixture-light.png` | `/admin/overview` as the administrator on the same stub: the page's data views render (the old stub answered 503 to every read). |
| `proof-planted-render-error-red.png` | Local run of the admin route check with a render error planted in the page's data view (`Body`): the check fails ("console error: Error: AA-1198 deliberate render error", "error boundary on screen"). The same planted error PASSED against the main-branch stub (503 only): the gap this change closes. |

Local checks (01/12): admin route check `admin-only /admin/overview` + the three planted-fault self-tests green on the
fixture build; planted error red with the fixture, green (missed) without it.

Real finding: on 01/12 the AA-CIS-App Actions cache was 10.6 GB of the 10 GB per-repo limit (88 caches; GitHub
evicts the oldest). The page will list it as one SEV3 "full" item from the first read.

## Live incident declare (item 3, 01/12 09:27–09:30 +07)

Run by the lane as the A10h E2E owner (`tests/e2e/admin-evidence/incident-live.spec.ts`, agent-only) on Dev.

| File | What it shows |
|---|---|
| `incident-live-1-before.webp` | `/admin/overview` as the E2E owner before declaring (Declare incident button shown: ops.write). |
| `incident-live-2-declared.webp` | Incident #1 "SYNTHETIC AA-1198 live check incident 202612010227" declared through the UI dialog (SEV3). |
| `incident-live-3-timeline.webp` | The incident drawer after it was closed: status RESOLVED, owner "E2E owner (agent, Dev only)", 14 timeline rows: declared, investigating → identified → monitoring → resolved with their notes, plus the deploys of the window and the push drill markers ("Notified: SEV2 … drill A", "Watching: SEV2 … drill B"). |
| `incident-live.json` | Ids and statuses only: incident 1, final status resolved, 14 timeline rows (kinds event, update). |

The first run declared (UI, 2xx) and made the three API updates (200 each). Its last step missed the incident because
the card lists resolved incidents only after "Show resolved". The spec now clicks it, and with
`E2EOWNER_INCIDENT_ID=1` it re-recorded the drawer without writing anything (follow-up branch
`fix/aa1198-incident-live-resolved`).
