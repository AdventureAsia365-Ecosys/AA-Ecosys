# S320 pilot rehearsal on Dev (AA-1467), 23/12/2026

Ids and amounts only. Synthetic data only; no real agency, person or supplier. Run by the orchestrating agent as the
Dev-only E2E identities (root ADR 0006a A10h / A10h-2).

## 1. B2B pipeline end to end (`tools/uat/b2b-e2e.cjs --run`)

| Run | Result | Notes |
|---|---|---|
| `b2b20261223-1` | 45/46 | `notice-builder` failed: since the CRM trip page has five tabs, the bell line "AA updated the price" opened Overview, while the notice sits on the Quote tab. Fixed the same day: AA-Partner #601 (the bell opens the tab of its event), root #1411 (the check opens `?tab=quote`) |
| `b2b20261223-2` | **46/46** | after AA-Partner #601 deployed (`af386725`) |

Run 2, the done-when evidence:
- Supplier identity: 0 DMC names in 92 agency-facing answers and 4 screens (4 name forms walked over every JSON leaf); none of 15 supplier values and 2 supplier nets.
- Mail recipients: 3 supplier mail records (2 sent, 1 to the staff inbox), all to SYNTHETIC suppliers on E2E addresses; **0 to a real supplier**.
- Pipeline: lead and trip → proposal with a contract-priced and a hand-priced tour → hold → one supplier request per DMC → answers (one at +20 % net) → final price applied in the CRM, same margin → client accepts → deposit → AA lines confirmed → deposit invoice → supplier booking + bill → payout gate refused while the agency balance is unpaid → reconfirmation → vouchers waiting for payment and date → agency cancel → cleanup.
- Report: `tools/uat/work/b2b-e2e/2026-12-23T05-05-34-572Z/report.json` (local).

`b2b-e2e --check` before the runs: 7/7.

## 2. Agency onboarding runbook (`docs/ops/runbooks/pilot-agency-onboarding.md`)

| Tenant | Kind | Steps run | Result |
|---|---|---|---|
| `239f63be-e481-486c-b524-9553e5cde6f8` | agency (pilot) | 1, 3.1, 4, 6 (CIS), 8, 9 | PASS. Steps 2 and 3.2 were refused 403 `missing_group`: the E2E owner did not yet hold `crm-platform-admin` |
| `5fb12fc5-9e4d-4add-b737-a834f32e9f61` | demo (synthetic) | 1 to 6, 9, CIS and CRM | PASS, after the tech lead's decision: the Dev-only E2E owner also holds `crm-platform-admin` (Infra #1257, root #1412, CIS #1966, AA-Booking #528, AA-Partner #603) |

On the synthetic tenant:
- Provisioning with `crm_owner_email` answered `crm_onboarding` `done` (`crm_agency_created`, `crm_owner_invited`).
- The CRM agency is `is_synthetic` true, on plan core with 3 seats.
- Both owner invitations were claimed and accepted. The brand was imported (version 2). The CIS AI budget is 2 USD, and the owner switched the CRM AI on at 2 USD.
- The CRM leave was started (export ready, erase not confirmed). The CIS offboard locked the CRM agency (`lock_source cis_tenant`) and the TripPlanner page answers 404.

Negative check: an E2E owner CRM write (`owner-invite`) on the pilot-kind tenant is refused 403 `e2e_synthetic_only` in
CIS before the CRM relay.

Not run, on purpose: the pilot-day fence (it turns off the Dev E2E identities) and step 7 (observation). The M2M account
snapshot was not read.

Cost: 0 USD (no model call on either tenant).

End state: both tenants are offboarded with no active subscription. The erasure requests are open: the synthetic one can
be applied after 2027-01-22, while the pilot-kind one stays open on Dev, where erasure applies to synthetic tenants only.

The runbook got `last_tested: 2026-12-23` and the corrections the rehearsal found (root #1413).
