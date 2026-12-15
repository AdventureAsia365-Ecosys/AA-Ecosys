# AA-1411 (lane l8, S313): the B2B E2E tool may give a synthetic DMC an e2e-mail address

`tools/uat/lib/b2b-e2e.cjs` (allow-list rule, proof check), `tools/uat/b2b-e2e.cjs` (the guard's supplier read, the
`--set-synthetic-dmc-email` step), `tools/uat/tests/b2b-e2e.test.cjs`, runbook section X5 in
`docs/ops/runbooks/pilot-rehearsal.md`.

## Decisions

- **Tech lead S313 option (b): one narrow allow-list rule, not a general supplier write.** The live link proof needs
  the two synthetic DMCs to have an e-mail address: without one Booking records `mail_status` `no_email` and issues no
  DMC link. The guard refused the proof script's `PATCH /api/booking/suppliers/SUP-...` (not on the allow-list).
- **A proof rule.** `dmc_email` (PATCH, path `suppliers/<SUP-code>` only, not a UUID, no sub-path) carries
  `proof: 'synthetic_supplier'`. `L.decideWrite` takes a fifth argument `{ body, supplier }`; for a proof rule it
  refuses unless the supplier read has the path's code and a company name starting with `SYNTHETIC` (the same
  `isSynthetic` the supplier guard uses) and the body is exactly `{ contact_email }` with an address on
  `e2e-mail.lumiguides.it.com` (one `@`, no sub-domain). No proof = refused, so any route handler that still calls
  `decideWrite` with four arguments (the AA-1411 script's phone context) stays fail closed.
- **The guard reads the supplier itself.** `Run.decide(ctx, req)` (now used by every context's route handler) does the
  GET through `ctx.request` (the context's own cookies, not routed) right before deciding, so the decision never
  trusts the caller's word that the supplier is synthetic.
- **Preflight may make this one write.** `PREFLIGHT_RULES = ['dmc_email', 'session']`: the AA-1411 script patches
  right after the sign-ins, in the preflight phase; the cleanup never has the rule. Cap 4 per phase (two DMCs, each set
  by the step and once more by a caller such as the proof script).
- **A supported step.** `--set-synthetic-dmc-email` (or env `AA1411_DMC_EMAIL=1`, which the proof script already sets)
  runs after the supplier guard: as the E2E administrator (`DEFAULTS.payer`, A10h), it reads each tour's DMC, refuses
  a non-synthetic one, skips one that already has its address and otherwise sets `dmc-sup<n>@e2e-mail...`
  (`SUP-000015` -> `dmc-sup15`, the address the proof script uses). Not allowed with `--cleanup`.

## Changed

- lib: `E2E_MAIL_DOMAIN`, `PREFLIGHT_RULES`, `dmcE2eEmail`, `proofNeeded`, `dmcEmailProblem`, the `dmc_email` rule,
  `decideWrite(..., proof)`, `parseArgs` `dmcEmail`, usage line.
- runner: `Run.decide`, async route handler in `context()`, `setSyntheticDmcEmails()` called at the end of
  `preflight()` when `opts.dmcEmail`.
- tests: allowed case; refused for no proof, an unreadable / other / non-synthetic supplier, an extra or other key,
  another domain, another method or path, the cleanup phase; `Run.decide` reads the supplier only for the PATCH; the
  step's skip and refusal.

## Tradeoffs

- The guard's supplier read adds one GET per allowed-looking PATCH (at most four a phase); cheap and keeps the proof
  next to the decision.
- `--check` is no longer strictly write-free when the option or env is set; without them it still writes nothing.
- The cap 4 is a technical constant of a test tool (like the tool's other caps), not a product threshold.

## Should know

- Booking itself decides whether the E2E administrator may PATCH a supplier; this change only stops the tool's own
  guard from refusing it. If Booking answers 403 the step fails `dmc-email-<kind>` with the code.
- The proof script `.tmp-session/S313/aa1411/dmc_link_test.cjs` works unchanged: with `AA1411_DMC_EMAIL=1` the tool's
  step sets (or finds) both addresses, then the script's own loop patches the same values again within the cap.
