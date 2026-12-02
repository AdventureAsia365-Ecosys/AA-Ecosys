# l1217 — AA-1217 ConfirmModal v2, undoable toast, no browser dialogs (CIS + kit sync)

- CIS branch `feat/aa-1217-confirm-modal-v2`, commit `ed0040b9`; kit sync branches `chore/aa-1217-kit-sync` in
  AA-Partner (`c0afc06e`), AA-Booking (`1d5121ae`), AA-TripPlanner-Web (`d36b009`), each one commit.
- Kit core: ConfirmModal v2 (`object`, `objectLabel`, `consequence`, one-line reason), `useConfirm()` (awaitable,
  portalled, Escape closes only the dialog), `undoableToast()` (commit on close or page hide, Undo cancels), DataTable
  "Save view" in the kit dialog, ESLint rule 11 `no-native-dialog` (staged; on in CIS and TripPlanner).
- CIS admin: 27 browser `confirm` / `alert` / `prompt` calls replaced, lint rule on with 0 violations; tenant
  suspend / resume confirm with a reason (stored in the status audit row); Set inactive confirm; photo Reject with Undo;
  Review Queue opens without a prompt (reviewer handle from the verified identity); Unlock reason in a modal.
- Shots (kit gallery, `KIT_GALLERY=1 next dev`, Playwright): `confirm-v2-light-1440.png` (object band + consequence +
  required reason), `undo-toast-dark-1440.png` (Undo toast, useConfirm answer line), `confirm-v2-light-390.png` (phone,
  no horizontal overflow). Scripted checks: useConfirm cancel / confirm answers, Undo leaves nothing stored, the toast
  timing out stores the change, 0 console errors in light and dark.
- Local checks: CIS `scripts/pre-push.sh` 11/11 (code-health ratchet included), frontend unit 1279/1279, tsc, eslint 0
  errors; Booking 5/5, TripPlanner 7/7, Partner 8/8 pre-push.
- Not checked live (needs merge + deploy): Review Queue on Dev without a prompt, tenant suspend audit row on Dev.
