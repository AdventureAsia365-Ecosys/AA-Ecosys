# AA-1209 S311 — retire the Vercel wording left after the S272 move to ECS

Session S311 (11/12/2026), lane l6, Claude Code. Every frontend left Vercel in S272 (AA-911 staff admins, AA-1038
TripPlanner; the tenant portal earlier, AA-979): live tools, skills and docs still said some apps run there.

## Decisions

- **The UAT egress check stays; only its reason changes.** `tools/uat` (b2b-e2e, b2b-fixture, dryrun, run.sh,
  intro/run_intro.sh, scenarios/crm/run-all.sh) still stops with exit 3 when the public IP is not VN; the message now
  says the CloudFront WAF and the E2E allow-list refuse VPN IPs, not Vercel.
- **The "Security Checkpoint" wait stays** in `record.cjs` / `intro/record_intro.cjs` (harmless), its error is renamed
  from `VERCEL_CHECKPOINT` to a neutral `CHECKPOINT` (nothing parses the code). The `/_vercel/` telemetry pattern in
  `lib/net-guard.cjs` stays (its test pins it); only the comment changes.
- **The dry-run version table** labels the two staff admins `(main head)` instead of `(Vercel)`: they run on ECS and
  still expose no version endpoint, so the head of main stands in, as before.
- **The aa-session close step that read Vercel production deployments was already gone** (root #624, S272); its last
  Vercel line (setting env vars with `vercel api`) in `references/working-habits.md` now names Secrets Manager.
- **History is not rewritten**: ADRs, implementation notes, lessons, the cutover runbooks, `rollback-vercel.md`
  (superseded), the secrets register history rows, the backlog state lines and the D-18 decision rows keep their text.

## Changed

- `tools/uat/*` (10 files), skills `aa-session/references/working-habits.md`, `aa-uat-video`, `aa-ui-verify`
  (description), `ai-nghiep`.
- Docs: `README.md`, `docs/engineering-handbook.md` + `.vi.md` (release evidence, env-config source, frontend SHA,
  per-environment build, PR preview row), `docs/ops/README.md`, `docs/ops/feature-flags.md`,
  `docs/ops/runbooks/secret-rotation.md` (TripPlanner edge key: redeploy the ECS web instead of the Vercel copy),
  `docs/guides/new-engineer.md`, `docs/guides/app-access-and-operations.md` + `.vi.md`,
  `docs/security/vulnerability-management.md`, `docs/reports/catalog.yaml` (session snapshot sections).

## Tradeoffs

- The architecture diagrams (`docs/architecture/diagrams/*.py` + `.svg`) still draw the admins in a Vercel group.
  Fixing them needs a regeneration with the diagrams toolchain; left for a follow-up.
- D-18 ("Vercel Pro at the first paying tenant") still sits in the handbook, the CEO / CIO guides and the reports
  catalogue: a decision row, not a claim that an app runs on Vercel; closing it is the tech lead's call.

## Should know

- `tools/docs/check_docs_text.py` already refuses "Vercel preview" in docs (warn in skills); other present-tense Vercel
  claims have no lint.
