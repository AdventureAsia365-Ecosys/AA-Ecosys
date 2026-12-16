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
  proposal and a second administrator approves it. It proposes only when the state file holds the version now in force, so
  it never reverts another person's change, and it reports WAITING (exit 6) while the switch is on.
- **A walk finds its leftovers in Booking, not in the state file.** Bills carry `SYNTHETIC-E2E-WALK-<time>` and the pending
  supplier carries its own name prefix; both are matched with the maker's id as well. A rerun of `bank-bill` approves the
  bill an earlier run left `received`. The money and checker sessions open before its first write.
- **Synthetic targets are proven, not assumed.** `bank-bill` checks that the trip case belongs to the rehearsal agency
  (tenant id, as `b2b-e2e.cjs` does). `price-self` needs a tour title that starts with SYNTHETIC.
- **The CIS identities are matched by address.** `GET /admin/session` names only the role, and an administrator's own saved
  session has the same role as the E2E owner. The address comes from the `email` claim of the access token in the session
  cookie, which the WORKFORCE trigger adds and CIS itself uses to bind the staff row.
- **Default supplier `SUP-000018`.** The E2E owner, the only E2E identity that may enter a bank account, changed the
  contacts of `SUP-000019` on 15/12/2026, so Booking would refuse the approval (409 `contacts_recently_changed`).

## Changed

- New tool, pure library and unit tests. `signin.cjs`: `booking-custom-maker`, `cis-owner`, `cis-content-lead` (the
  addresses exist since S286 and S288; this adds only how the tool signs in).

## Tradeoffs

- An approved synthetic bank account stays on file: Booking has no removal, only a newer account replaces it.
- `bank-bill` leaves its supplier booking confirmed on the synthetic trip case; `bank-cleanup` cancels only the bill.

## Should know

- Publishing the synthetic tour queues a paid atomize job, whoever publishes it. `publish-second --run` needs `--paid`.
- Not run live in this change. The first live run is the orchestrator's.
