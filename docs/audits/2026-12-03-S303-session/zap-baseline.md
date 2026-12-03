# ZAP baseline triage, S303 (03/12/2026): OC-062, first monthly scan

Workflow ZAP Baseline (`.github/workflows/zap-baseline.yml`), run 47046606532, 7 targets, passive only. The cron entry
(the 3rd of each month, 05:29 UTC) had not started by 05:59 UTC, so the run was dispatched by hand. Check on 03/01/2027
that the schedule fires (a late or skipped GitHub schedule is not an error by itself). Public repo: alerts, decision
only, no reproduction steps.

## Result

**FAIL-NEW 0 on every target: no High alert.** Only WARN-level (Medium / Low / Informational) passive alerts:

| Target | FAIL | WARN kinds | Notable |
|---|---:|---:|---|
| booking-admin | 0 | 4 | Server version (ALB), CSP wildcard, non-storable, COEP |
| booking-api-health | 0 | 3 | cache-control, non-storable, CORP |
| cis-admin | 0 | 4 | Server version (ALB), CSP wildcard, non-storable, COEP |
| cis-api-health | 0 | 3 | cache-control, non-storable, CORP |
| crm-portal | 0 | 9 | Permissions-Policy not set (x1), SRI, content-type, COEP |
| tripplanner | 0 | 13 | Application Error Disclosure (x12), debug error messages, user-controllable attribute, CSP wildcard, SRI, COEP |
| tripplanner-plan | 0 | 12 | as tripplanner without the error disclosure |

## Against S294

- **Gone:** "CSP header not set" and "HSTS not set" on cis-admin / booking-admin (the WAF custom block response with the
  security headers shipped in S294/S295: Infra #1038 / #1040 / #1044).
- **Same, decision unchanged:** CSP wildcard / `unsafe-inline` (nonce hardening with the kit), `Server` version from
  the ALB's own responses (accepted), COOP/COEP/CORP and SRI (accepted for Dev, review at prod), cache-control /
  non-storable / retrieved-from-cache (informational), "modern web application" / session management (informational).
- **To check (Low, not a blocker):**
  - TripPlanner "Application Error Disclosure" x12 and "Debug error messages" x2: TripPlanner #307 (S29x) moved error
    bodies to a generic message with a request id; re-check which responses ZAP flags (likely the Next.js error page
    text) in the next security slice.
  - crm-portal "Permissions-Policy not set" x1: one CRM web response without the header (the CRM web sends it on
    pages; likely a static asset or redirect). Same slice.

No High finding, so OC-062 is closed. The two Low checks go to the next AA-1111 security slice.
