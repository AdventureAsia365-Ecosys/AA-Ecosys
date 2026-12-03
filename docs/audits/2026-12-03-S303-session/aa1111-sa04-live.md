# AA-1111 SA-04 live check: no header trust for the main admin secret (S303, 03/12/2026)

CIS #1807 merged 38d9eaa1, Deploy Dev api + worker + admin green. Read-only GET probes against the CIS API (the secret
was read into memory from Secrets Manager and never printed):

| Probe | Expected | Result |
|---|---|---|
| main secret alone on a machine route (`/admin/job-runner/summary`) | 200 | 200 |
| main secret + `x-admin-role: admin` on a staff path | 403 `staff_header_trust_disabled` | 403 `staff_header_trust_disabled` |
| main secret + forged `x-admin-user-id` | 403 `staff_header_trust_disabled` | 403 `staff_header_trust_disabled` |
| no secret + `x-admin-role: admin` | refused, not by header trust | 403 `Invalid admin secret` (the script expected 401; the refusal is right) |
| `/health` | 200 | 200 |

Kit Badge (one line, ellipsis) shipped in the same PR. The kit-sync bot opens the AA-Partner / AA-Booking copies.
