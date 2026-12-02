# AA-1221 live check — CRM web cards show LoadError on a failed read (Dev)

- **Change:** AA-Partner #455 (AA-1221): every card shows the kit `LoadError` (`role=alert`, `[data-kit-load-error]`,
  Retry button) when its read fails, never an empty list or an all-clear sentence.
- **Target:** `https://portal.lumiguides.it.com` (CRM web, Dev). Service `aa-crm-dev-web`, image `4fd1a411…`, rollout
  COMPLETED (checked with the ECS API before the run).
- **When:** 2026-12-02 09:46 UTC (16:46 ICT), after the `E2E Dev` run on the same commit had finished (no overlap on the
  shared rate-limit bucket).
- **Who:** the owner of the invented review-set agency (`tools/uat/lib/crm-signin.cjs` identity A, saved session reused,
  no new sign-in). UI language forced to the English default with the `aa_crm_locale` browser cookie (the saved session
  carried `vi-VN` from an earlier take). Light theme.
- **Method:** one Playwright script (headless Chromium), page loads and Retry clicks only. No write, no ECS exec, no paid
  call. 829 requests to the portal host in about 2 min 20 s (about 355 per minute; under the 600-per-minute bucket and
  well under the WAF limit of 5,000 per 5 minutes). Raw numbers per page: `results.json`.
- **Evidence hygiene:** the screenshots mask the mailbox addresses and links (helper `TRAVELLER_MASK`), the lead
  traveller line on pipeline cards, and a member's personal mailbox handle (grey bars). Everything else on screen is
  data from the invented agency.

## Result

| # | Check | Result |
|---|---|---|
| 1 | Normal load: Home, /pipeline, /calendar, /settings/import, Settings › Mailbox, Settings › Team, Settings › Data and privacy (plus /automations): each renders, 0 LoadError, 0 console errors | **PASS** |
| 2 | Browser data reads blocked (`page.route('**/bff/**')` aborted): client-read cards show LoadError with Retry and no all-clear copy | **PASS** (only one card on these pages reads in the browser, see below) |
| 2b | Server-rendered sections (cannot be broken from the browser) | **Covered by CI**, not live: `web/tests/aa1221LoadErrors.test.ts` (Unit Tests on #455, CI green on `main` 4fd1a411) |
| 3 | Unblock, click Retry once: the card loads | **PASS** |

### 1. Normal load

| Page | LoadError | Console errors | HTTP ≥ 400 | Browser `/bff/*` reads | 390 px overflow (document / `main`) |
|---|---|---|---|---|---|
| /home (today's numbers, 12-month tiles, Needs you) | 0 | 0 | 0 | `GET /bff/bell` | no / no |
| /pipeline | 0 | 0 | 0 | `GET /bff/bell` | no / no |
| /calendar | 0 | 0 | 0 | `GET /bff/bell` | no / no |
| /settings/import | 0 | 0 | 0 | `GET /bff/bell` | no / no |
| /settings/mailbox | 0 | 0 | 0 | `GET /bff/bell` | no / no |
| /settings/team | 0 | 0 | 0 | `GET /bff/bell` | no / no |
| /settings/data | 0 | 0 | 0 | `GET /bff/bell` | no / no |
| /automations (extra) | 0 | 0 | 0 | `GET /bff/bell`, `GET /bff/workflows/coverage` | no / no |

All-clear copy seen on a normal load comes from a successful read and is correct: Team shows "Nothing to reassign."
(empty reassign queue), Automations shows "Every trip has its automations." The Home cards show real numbers
(7 open proposals, 298 inquiries, 4 "Needs you" rows); Import shows the recent-imports table; Data shows the trash
(200 items).

Screenshots: `normal-<page>-1440.png`, `normal-<page>-390.png`.

### 2. Browser reads blocked

The seven listed pages read their cards on the server (Next.js server components through `crmCall`); the only request
the browser makes on them is the notification bell (`GET /bff/bell`, not a card). Blocking `/bff/**` therefore aborts
the bell only, and every card on those pages still renders from its server read: 0 LoadError, nothing hidden, no new
all-clear copy. "Nothing to reassign." on Team is the server's successful read, unchanged by the block. The only
console errors under the block are the browser's own `net::ERR_FAILED` lines for the aborted requests (expected).

The one card in this area that reads in the browser is **Trips missing an automation** (`CoveragePanel`,
`GET /bff/workflows/coverage`, on /automations; on /pipeline the same panel is seeded by the server read):

| Card | Blocked read | Shown | All-clear copy | Retry button |
|---|---|---|---|---|
| Trips missing an automation (/automations) | `GET /bff/workflows/coverage` | `LoadError`, `role=alert`, `data-testid=workflow-coverage-error`: "Could not load the trips missing an automation. Check your connection and try again." | none ("Every trip has its automations." absent) | yes |

Screenshots: `blocked-automations-1440.png`, `blocked-automations-390.png` (full page, the card is below the 2,600 px
cut at 390 px), `blocked-automations-390-card.png` (the card at 390 px).

**Server-rendered sections**, covered by `web/tests/aa1221LoadErrors.test.ts` (every read blocked, each card checked),
not by this live run: Home today's numbers (`crm-home-agenda-error`), 12-month tiles (`crm-home-tiles-error`), Needs
you (`crm-home-needs-error`, never "Nothing needs you"); Pipeline coverage panel (`pipeline-coverage-error`); Calendar
team links (`calendar-team-error`); Import history (`onb-import-recent-error`, never "No imports yet", Retry reads
again); Mailbox senders and forward-in address (`mailbox-senders-error`, `mailbox-forward-error`); Team reassign queue
(`team-reassign-error`, never "Nothing to reassign"); Data trash and support access (`data-trash-error`, never "The
trash is empty"). The same file has a guard that fails on any `x.ok && <Section/>` in the CRM, the studio and the
components.

### 3. Retry after unblocking

Route unblocked, Retry clicked once: the card read again (`GET /bff/workflows/coverage` 200), the LoadError went away
(0 left on the page) and the card shows its real answer, "Every trip has its automations.", now from a successful
read. Screenshots: `retry-automations-1440.png`, `retry-automations-390-card.png`.

## Not covered here

- Live failure of a server-rendered section: it would need the CRM API to fail for this agency (no write or
  infrastructure change was allowed). CI covers it (2b).
- Dark theme: not asked for this check.
- Out of scope, seen in passing: the `E2E Dev` run on the same commit (run 46851994717) failed one test,
  `tests/lifecycle-thin.spec.ts:106` "CRM-18 thin full lifecycle on Dev › proposal accept, mark paid, portal, Stage 3
  lock, e-sign v0" (`toHaveAttribute`: element not found). Not looked into here.

## Files

- `normal-*-1440.png`, `normal-*-390.png`: check 1 (16 images).
- `blocked-automations-*.png`: check 2. `retry-automations-*.png`: check 3.
- `results.json`: per-page probe output (LoadError list, console errors, `/bff` reads, aborted reads, overflow).
- Images compressed with `tools/docs/compress_images.py` (palette PNG; largest under 300 KB).
