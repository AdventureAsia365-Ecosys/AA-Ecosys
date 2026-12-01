# S300 lane l1199 — AA-1199 kit accessibility quick wins: evidence

Issue: Linear AA-1199 (audit items Q3–Q8, Q11, Q14, Q15 of `docs/audits/2026-12-01-S300-uiux-advisory/README.md` §5.1).

## What shipped where

| Repo | Branch | What |
|---|---|---|
| AA-CIS-App | `feat/aa1199-kit-a11y-quick-wins` | Kit core (focus ring tokens + global rule, NavGroup titles, `no-accent-text` lint rule, PageHeader tab-title hooks + `PageHeader.tsx`, ShellFrame skip link + tab title, sticky error toasts, `RouteStates.tsx`, sentence-case Badge / Button, `ButtonSizeScope`, `fonts.ts`) and the CIS wiring (layout fonts, CSP, 56 gold-text call sites, login, Spend select, sparkline). |
| AA-Partner | `feat/aa1199-kit-a11y-wiring` | CRM + studio + staff: fonts, CSP, focus rule, nav title override, `appName`, route states, literal fonts. After Kit Sync. |
| AA-Booking | `feat/aa1199-kit-a11y-wiring` | Fonts (kit + Satisfy via next/font), CSP, focus rule, `appName`, route states. After Kit Sync. |
| AA-TripPlanner-Web | `feat/aa1199-a11y-titles` | `/plan` skip link + hidden h1. Independent. |

## Done-when evidence (after the PRs are live on Dev)

Run from the root checkout (Playwright + the UAT sign-in helpers; $0, read only):

```
node tools/uat/aa1199-a11y-capture.cjs                # cis booking crm studio tp
```

It writes `run-<time>/results.json`, `summary.md` and 1440 / 390 x light / dark screenshots of the audited pages:
axe (contrast nodes listed apart), tab title, h1 count, skip link, the first Tab stop's focus ring, Google Fonts
requests and CSP console errors. Keep a few compressed shots (`python3 tools/docs/compress_images.py`) and the summary
here; the full set goes to S3 `archive/repo-media/`.

The sticky error toast is covered by the kit unit test (`frontend/lib/kitShellFrame.test.mjs`, "toasts") and needs a
hand check on a failing write for a screenshot.

The screenshot sets of the capture runs (`run-*/shots/`) are in the repo media archive (`archive/repo-media/AA-Ecosys/docs/audits/2026-12-01-S300-session/l1199/`, see `docs/ops/repo-media-archive.md`); `summary.md` and `results.json` of each run stay here.
