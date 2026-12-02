# S301 verify-2: AA-1225, AA-1222, AA-1218, AA-1277 on Dev

Checked on 2026-12-02 (around 08:30–08:55 ICT) by a verification subagent. Dev only. No code change, push, merge or
ECS exec. Every browser run aborted any write that was not explicitly allowed below. Browser `confirm()` dialogs were
dismissed, and every in-app confirm was cancelled unless the step says otherwise.

Live builds at the time of the checks:

| App | Health endpoint | SHA |
|---|---|---|
| Booking admin | `/api/healthz` | `88870a93` (#375) |
| CRM web / studio | `portal…/healthz` | `8e1839ac` (#439), live from 08:39 ICT |
| CIS API | `api-cis…/health` | `175baf9c` (#1772) |
| CIS admin | `/api/healthz` | `175baf9c` |

## 1. Figma coverage matrix and retired routes (Booking #375): PASS

| Check | Result |
|---|---|
| `/cases/new` redirects | PASS: `307 → /cases`, before sign-in too. Signed in, it lands on "Trip cases" (`aa1225-cases-new-redirect.webp`) |
| `/suppliers/rate-sheets/[id]` redirects | PASS: `307 → /suppliers` (also for `…/123/x`). Signed in, it lands on "Suppliers" (`aa1225-rate-sheet-redirect.webp`) |
| Matrix is true (checked separately from the PR's own test, on the `88870a93` tree) | PASS: 120 rows and 120 unique frames: 92 live and 28 retired (ADR 0019). Every route that a live row names has a `page.tsx`. No retired row names a route. Every retired row cites ADR 0019 |
| Rate-sheet result written in `figma-coverage.md` | PASS ("Not drawn: the rate-sheet review placeholder (retired, S301)") |
| 0 page rules without a page | PASS: all 39 `rbac.ts` patterns match a real page |
| Route test in CI | PASS: the merge-group CI run on `88870a93` passed, including Frontend Build (`npm run test:unit` covers `lib/*.test.mjs`) |

Note: the Release Please run on `88870a93` failed when it created the GitHub release ("Resource not accessible by
integration"). That is not part of this issue.

## 2. Add a relationship + branded 429 (Partner #441, Infra #1106): PASS

| Check | Result |
|---|---|
| Search goes by POST and no term is in the URL | PASS: `POST /bff/travelers/search` 200. No `?q=` in any URL |
| Match picked, Add works | PASS: the single match was pre-selected, kind "Friend", and Add succeeded (`aa1222-01-found-panel.webp`, `aa1222-02-added-panel.webp`) |
| Inverse on the other profile | PASS (`aa1222-03-inverse-panel.webp`) |
| Removed again | PASS: no relation is left in either direction (`aa1222-04-removed-panel.webp`) |
| WAF rule answers 429 with the HTML page (read only, regional web ACL of the CRM edge; `get-web-acl`) | PASS: rule `CloudFrontViewerRateLimit` (rate based, 5,000 per 300 s, forwarded IP) → Block with custom response 429, body key `rate_limited_page` (`TEXT_HTML`, 1,723 bytes), and 4 headers (incl. CSP). Page title "Please wait a moment". It has a 60 s meta refresh, no script and no product name. The live body is rendered in `aa1222-waf-429-body-1440-light.webp` and `aa1222-waf-429-body-390-dark.webp` |

No load burst was run. The CloudFront scope (us-east-1) has no web ACL. The rule is on the regional ACL, as the Infra
notes say.

Side note, not fixed: on the client profile at 1440 px, the third column ("profile by group") wraps its values one
character per line (e.g. the budget "2.000–3.500 USD").

## 3. Confirm before money, legal, publish and delete actions (Partner #439): PASS, with one gap

CRM as the owner of the synthetic agency (its UI language is Vietnamese). Studio as the owner of the E2E tenant. Every
non-GET request was aborted. All confirms were cancelled.

| Action | Confirm names the object | Cancel sends nothing |
|---|---|---|
| Payments: refund Approve | PASS: "Approve the 540.00 USD refund?" (optional note) | PASS |
| Payments: refund Reject | PASS: amount named, Reason required | PASS |
| Partners: commission Approve | PASS: 30.00 USD, partner and trip T-9F0976DC named | PASS |
| Partners: commission Cancel | PASS: same, "cannot be undone" | PASS |
| Partners: link Revoke | PASS: link type and partner named; the links modal stays open after Cancel | PASS |
| Settings › Team: Remove | PASS: the member named | PASS |
| Settings › Team: role change | PASS: "Change X from Owner to Agent?" plus a warning about your own role. After Cancel the select shows the saved role again | PASS |
| Studio › My Tours: Request Rewrite | PASS: `Rewrite "<tour>"?` and "200 rewrites left this period." (also shown next to the button) | PASS |
| Studio › Publish: Publish | PASS: `Publish "<post>" to Blog?` with the button "Publish now" | PASS |
| Partner Delete, Mailbox Disconnect, Agreements Publish, Data › Release hold, Studio Put back online / Move to draft (Publish page) | NO DATA: no partner without trips, no connected mailbox, no draft agreement, no active legal hold, no page to put back or retire on the Publish page | — |

Gap found: **the studio notifications bell's "Put back online" button has no confirm.** One click posts
`POST /api/tenant/v1/publish-log/<id>/put-back` straight away. The guard aborted it, so nothing was sent. The same
action on the Publish page uses the confirm. The bell's "Move to draft" button has the same one-click code path
(`NotificationsBell.tsx`), but it had no data today. Opening the bell also posts `notifications/read-all` (aborted
here, harmless). Evidence: `aa1218-studio-bell.webp`.

## 4. Reseller invoice as the month's official bill (CIS #1772): PASS (maker-checker as configured)

Signed in as the E2E owner (admin). Allowed writes: only "record" and "reject/withdraw" on one account and month.

| Check | Result |
|---|---|
| "Record invoice" action exists | PASS: in the bill drawer's "Reseller invoice" panel |
| Month choice | The LLM fallback account's October is **closed**, so September 2026 was used (estimated, not closed). It is not November of the infrastructure account |
| Recorded | `SYNTHETIC-S301-1`, date 2026-12-02, 0.01 USD, note "SYNTHETIC S301 verification…". The PDF is required, so the lane's synthetic demo PDF was uploaded. Its body is marked "SYNTHETIC INVOICE - DEMO ONLY" and states 1.00 USD for 2026-11. The recorded amount is the one entered (0.01) (`aa1277-02-record-modal.webp`) |
| Estimate vs invoice | PASS: "Cost Explorer estimate: $0.00 · Difference: +$0.01" on the proposal (`aa1277-03-proposal-drawer.webp`) |
| Approve needs a second person | AS CONFIGURED: `two_person_approval` is **off** on Dev, so the proposer is offered Approve. The dialog says the approval is recorded as a self-approval (`aa1277-04-approve-dialog-cancelled.webp`). The dialog was cancelled. The approve call was never allowed. With the setting on, the UI hides Approve for the proposer (code: `decisionsFor`) |
| Undone | PASS: Withdraw → status `withdrawn`. The bill is unchanged: status estimated, source `ce`, no invoice, nothing pending, official total 0.00 (`aa1277-05-withdrawn-drawer.webp`) |

The invoice table keeps rows forever (no DELETE by design). The withdrawn row stays in the month's history as
"Withdrawn".

AWS account IDs are masked in every screenshot here.

## Dev data written and undone

- CRM (synthetic agency): one "Friend" relationship between the E2E clients `E2E mx5fh8x6 Builder` and
  `E2E mx5fdzw9 Client`, then removed. Neither profile has a relation left.
- CIS: one invoice `SYNTHETIC-S301-1` (0.01 USD) on the LLM fallback account, 2026-09, then withdrawn. It was never
  approved, and the bill is still the Cost Explorer estimate.
- Nothing else. All other writes were aborted in the browser.
