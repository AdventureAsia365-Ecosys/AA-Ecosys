# l1218 — AA-1218 confirm or undo money, legal and delete actions (AA-Partner web + studio)

Branch `feat/aa-1218-confirm-money-legal-delete` (AA-Partner). No migration (crm-094 not used), no Dev data written.

## What the lane changed
- One hook `web/components/useConfirm.tsx` over the kit `ConfirmModal` (kit core untouched); Escape closes only the
  confirm (capture listener), not a drawer or modal under it.
- Confirm on: refund Approve / Reject (Reject needs a reason), partner commission Approve / Send back / Cancel,
  partner link Revoke, partner Delete, mailbox Disconnect, template / saved reply / price rule / inclusion / visa
  guidance / AI voice Delete, team role change / Remove / invitation Revoke, agreement Publish, legal hold Release,
  cancellation policy Publish / Retire / Delete, payment method "Stop using", trip Delete; studio Publish (and
  Publish anyway), Put back online, Move to draft, Skip topic, Start over, unsaved brand-fact close, every rewrite.
- Undo toast on: partner Deactivate, inquiry form Turn off, client Archive, archived client Delete (trash), trip
  planner colour reset.
- "Request Rewrite" in My Tours shows the plan's remaining rewrites beside the button and in the confirm.
- No `window.confirm` left under `web/app` and `web/components` (unit test guard).

## Evidence (local, 02/12/2026)
- `npm run typecheck` ok; eslint on changed files: 0 errors (1 old warning in MailboxSettings.tsx line 88).
- `npm test` (vitest): 160 files, 1668 tests passed; new `web/tests/aa1218ConfirmDom.test.ts` (no POST before the
  confirm, Reject blocked until a reason is typed, Cancel sends nothing, role select reverts, Escape scoped, no
  window.confirm).
- `scripts/pre-push.sh`: every check ok except code-health's python kind (ruff not installed locally; no Python
  changed); `code_health.py check --kind files,typescript` clean.
- Not done here: screenshots on Dev (needs the deployed web + an E2E owner session). Live step for the orchestrator.
