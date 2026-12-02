# S301 verify-3 — live checks on Dev (read-only)

Agent: Claude Code (subagent of the S301 orchestrator), 02/12/2026 (ICT). Dev only. Every non-GET request from the
browser was aborted (Playwright route guard), except the one deliberate refused write of item 1 and the AWS WAF
challenge. No dialog was confirmed. Dev data written: none.

Builds checked first: CIS api `/health` 693f7794, CIS admin `/api/healthz` 693f7794, TripPlanner `/api/health`
92d8bd46 (first read was 7ce867e1, the #325 deploy landed a few minutes later), Booking admin `/api/healthz` 2e2a7cec,
CRM web (portal) `/healthz` 8ae8dc1e.

Scripts (scratch, not committed): `.tmp-session/S301/verify-3/v1215.cjs`, `v1218.cjs`, `v1223.cjs`, `v1224.cjs`,
`v1226.cjs`, `v1226b.cjs`; raw JSON results next to them.

## 1. Hide write controls from read-only sessions (CIS #1783)

Identity: the Dev E2E CIS admin. `GET /api/admin/session` answers `{"role":"admin","read_only":true,"reason":"e2e"}`.

| Done-when line | Result | Evidence |
|---|---|---|
| Tenants Directory: no New tenant, no Offboard / Restore, status pill not a button (23 rows loaded) | PASS (0 / 0 / 0) | `1215-tenants-directory.webp` |
| Plans: no `plan-new` / New plan | PASS (0) | `1215-plans.webp` |
| Compliance: no `compliance-refresh` / Refresh evidence | PASS (0) | `1215-compliance.webp` |
| Reports drawer: read-only line instead of Generate now | PASS ("Read-only session: actions that change data are hidden.", Generate now 0) | `1215-reports-drawer.webp` |
| Also listed: Alerts recipients (Add, Send test, Refresh status, Resend, Remove), Staff Check now, Settings Change / Save and approve | PASS (all 0) | `1215-alerts.webp`, `1223-cis-settings-planner-days.webp` |
| Recipients API refuses a read-only session | PASS: `POST /api/admin/platform/alert-recipients` → 403 `e2e_read_only`; `GET ?refresh=true` → 403 `e2e_read_only` | v1215.json |
| View-as viewer screenshots | GAP: view-as is owner-only and the E2E admin is not an owner, so no view-as session was available to this run. The read-only rule was proven with the E2E read-only session (reason `e2e`). |

## 2. Studio notifications bell confirm (Partner #445)

Identity: the E2E studio user of Atlas & Hearth, page `/portal/content/publish`. The bell holds one
"Pages to put back online" note and one "tour no longer offered" note, so both actions were tested.

| Done-when line | Result | Evidence |
|---|---|---|
| "Put back online" opens a confirm naming the page | PASS: `Put "https://test-wp.lumiguides.it.com/cycling-tour-bentota-sri-lanka-…/" back online?` | `1218-bell-confirm-put-back-online-studio-0.webp` |
| "Move to draft" opens a confirm naming the page (destructive) | PASS: `Move "https://test-wp…/" to draft?` | `1218-bell-confirm-move-to-draft-studio-0.webp` |
| Cancel sends nothing | PASS (no request after either Cancel) | v1218-studio.json |
| The bell stays open behind the confirm and after Cancel | PASS (both) | `1218-bell-after-cancel-move-to-draft-studio-0.webp` |

Note: opening the bell sends `POST /api/tenant/v1/notifications/read-all` (mark all read); the guard aborted it.

## 3. Synthetic tours out of traveller views, trip trust details (CIS 516 + TripPlanner #325)

| Done-when line | Result | Evidence |
|---|---|---|
| No SYNTHETIC / E2E name on the TripPlanner home and destinations (1440 + 390) | PASS | `1223-home-1440.webp`, `1223-home-390.webp`, `1223-destinations-*.png` |
| Browse API, whole catalogue (`resource=catalog-tours`, 844 of 844 tours), `by-country` for 21 countries, sitemap (860 URLs) | PASS (0 synthetic names) | v1223-browse.json |
| `/plan?tour=…` (Hue tour) without synthetic add-ons; "Getting there" not Siem Reap | GAP, not verified: the planner builds the trip with `POST /api/trip` (creates a guest trip on Dev), which the read-only guard aborts, so the page stays blank. The tour route (GET) starts at Hue, country Vietnam. To finish: run the planner once with that POST allowed (one guest trip). |
| Days field: typing "12" keeps 12 | PASS (typed 12, after blur 12) | `1223-plan-days-12-1440.webp` |
| Range comes from Platform settings | PASS: `tripplanner.planner.days_min` = 2 (allowed 1–7), `days_max` = 30 (allowed 14–60), both default, never changed; the field brings 45 → 30 and 1 → 2 with "Choose 2–30 days." | `1223-cis-settings-planner-days.webp` |
| Commercial panel opens for staff | Not checked (outside this run's brief) | — |

Note: the before state already had 0 synthetic tours in the public catalogue (lane l1223 README), so the catalogue
checks show the rule holds; they cannot show the change itself.

## 4. No Adventure Asia marks or gold on agency pages (CIS #1781 + TripPlanner #327)

Light and dark, 1440. Checked per page: `--aa-accent` on `body`, icon links, any element whose color / background /
border / fill / stroke is the AA gold `rgb(219,150,40)`, "Adventure Asia" text or logo.

| Page | Light | Dark | Evidence |
|---|---|---|---|
| `/audit-atlas-hearth/plan` (202 WAF challenge on first load, then the page) | PASS: `#35495e`, `data:image/svg+xml` icon, 0 gold, 0 AA text/logo | PASS: `#5d6d7e`, same | `1224-agency-plan-*.png` |
| `/audit-atlas-hearth/privacy` | PASS (same values) | PASS | `1224-agency-privacy-*.png` |
| `/audit-atlas-hearth/no-such-page` (404) | PASS (same values) | PASS | `1224-agency-404-*.png` |
| `/pilot-rehearsal-01/plan` keeps its teal | PASS: `#1f6f8b`, data icon, 0 gold | PASS: `#2a7691` | `1224-themed-plan-light.webp` |
| `/plan` keeps AA gold + icon | PASS: `#db9628`, `/icon.svg` | PASS: `#e8a838` (AA dark gold), `/icon.svg` | `1224-aa-plan-light.webp` |
| `/aa-tripplanner/plan` keeps AA gold + icon | PASS: `#db9628`, `/icon.svg` | PASS: `#e8a838`, `/icon.svg` | `1224-aa-demo-plan-dark.webp` |

## 5. Booking audit log in words (Booking #376)

Identity: the Booking E2E staff (read-only). Viewer time zone Asia/Ho_Chi_Minh. Every "Show changes" on the page
was opened before reading the text of `main`.

| Done-when line | Result | Evidence |
|---|---|---|
| 0 UUIDs as a primary label (all rows, trip case, proposal version, B2B hold, supplier bill, trip check filters; 1440 + 390) | PASS (0 id-like record labels; no full UUID anywhere in the text) | `1226-audit-all-*.png` |
| No raw ISO strings | PASS (0 matches of `YYYY-MM-DD[THH:MM]`) | same |
| No raw keys in diffs | PASS (0 snake_case tokens in any opened diff) | `1226-audit-supplier_bill-*.png` |
| Supplier bill row | PASS: "BIL-000003 SYNTHETIC S290 … ground DMC", Status To approve → To pay, dates "8 Dec 2026" | `1226-audit-supplier_bill-1440.webp`, `-390.png` |
| Trip-case assignment row | PASS: "sales: - → e2e-claude-code", diff "Staff user — e2e-claude-code" | `1226-audit-assign-*.png` |
| B2B confirm-from-hold row | PASS: "Created TC-000047 (B2B, confirmed) from hold" (id fragment dropped), diff Hold "E2E Pilot Rehearsal Travel · TC-000047", Quote "Linked record" | `1226-audit-fromHold-*.png` |
| Kit copy check flags a UUID-looking label | Not checked live (a CI / unit check) | — |

Minor observations (not Done-when failures): hash values still show in full in two diffs ("Diff sha256" on a price
list version, "Plan hash" on a trip case: 64 hex characters); enum labels "B2b", "Crm" and the summary prefix
"sales:" read as raw-ish words.
