# S301 lane l1225: AA-1225 Booking Figma coverage matrix

AA-Booking branch `fix/aa-1225-figma-coverage-matrix` (one commit on origin/main `50e27682`).

## Result

- `docs/figma-coverage.md`: 120 rows = 55 built, 19 new (AA-996), 16 replaced-by, 2 duplicate / misfiled,
  28 retired (ADR 0019). Every live row names a real `page.tsx`; retired rows have route "—" and a "Was `…`" route
  that is gone.
- `/cases/new`: retired (a staff-made case was B2C; the API answers 410), page rule removed, 307 → `/cases`.
- Rate-sheet placeholder `/suppliers/rate-sheets/[id]`: retired (import + review ship on the supplier detail,
  Contracts → Import rate sheet), page + rule removed, 307 → `/suppliers`. Written in `figma-coverage.md`.
- New guards in `npm run test:unit` (Frontend Build job, every merge-queue run): `lib/figmaCoverage.test.mjs`
  (matrix ↔ pages, `?tab=` keys, retired routes gone, redirects land on pages) and
  `lib/rbacEveryPage.test.mjs` "every page rule serves a page". Both proven red on the old state
  (11+ stale routes; `/cases/new` orphan rule).

## Checks (local, 02/12/2026)

- `npm run test:unit`: 256 pass, 0 fail. `npm run typecheck`: ok. `scripts/pre-push.sh` (fast): 9/9 ok
  (resource-ids, code-health, docs frontmatter / adr / links, fe-lint with kit copy checks, fe-typecheck, lean guard).
- `next build` ok; `next start` + curl: `/cases/new` → 307 `Location: /cases`;
  `/suppliers/rate-sheets/RS-000001` and `/suppliers/rate-sheets/x/y` → 307 `Location: /suppliers` (relative,
  before the session gate); `/cases/TC-000001` still goes to the sign-in gate.
