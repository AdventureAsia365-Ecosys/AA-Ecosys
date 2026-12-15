# AA-1158, AA-1189, AA-1148 (S314): owner approval walks

`tools/uat/owner-walks.cjs`, `tools/uat/lib/owner-walks.cjs`, `tools/uat/tests/owner-walks.test.cjs`, three identities in
`tools/uat/lib/signin.cjs`, runbook section X6 in `docs/ops/runbooks/pilot-rehearsal.md`.

## Decisions

- **One step per command.** A person acts between two steps (a bank approval, a publish, a setting), so one long run
  cannot cover a walk. The state file carries only ids and times from step to step.
- **No E2E right is widened.** Booking and CIS refuse an E2E identity as the business owner, as a bank account approver
  and as the second publisher. Those steps stop before any write and print the files an auth change would touch.
- **Refusals are probed only when they cannot do harm.** The payout names a day Booking refuses after the lock. The
  maker's publish is sent only when the server already answers `same_person`. The own approval of a bank account is
  sent only when the list says this session may not approve.
- **Turning two-person publishing on is one way for an agent.** While it is on, its proposer cannot approve turning it
  off (409 `second_person_required`). `publish-on --run` needs `--ack-person-turns-off`; `publish-cleanup` opens the
  proposal and a second administrator approves it.
- **Default supplier `SUP-000018`.** The E2E owner, the only E2E identity that may enter a bank account, changed the
  contacts of `SUP-000019` on 15/12/2026, so Booking would refuse the approval (409 `contacts_recently_changed`).

## Changed

- New tool, pure library and unit tests. `signin.cjs`: `booking-custom-maker`, `cis-owner`, `cis-content-lead` (the
  addresses exist since S286 and S288; this adds only how the tool signs in).

## Tradeoffs

- An approved synthetic bank account stays on file: Booking has no removal, only a newer account replaces it.
- `bank-bill` leaves its supplier booking confirmed on the synthetic trip case; `bank-cleanup` cancels only the bill.

## Should know

- Not run live in this change. The first live run is the orchestrator's.
