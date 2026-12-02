# l1256: price tools match hand-priced tours

- AA-Booking branch `feat/aa-1256-hand-price-gates`: workbench next step, bulk Make sellable and workbook Sellable
  accept a tour quoted from its published hand price version; optional Net cost / person column; tests incl. hold /
  confirm / desk accept of a hand-priced quote line. Notes: `docs/implementation-notes/AA-1256.md` in that repo.
- Root branch `docs/aa-1256-hand-price-guide`: guide EN + VI.
- Local evidence: AA-Booking pre-push (fast) green; integration suite on a throwaway PostgreSQL 16: 954 passed,
  3 skipped (root-checkout tests).
- Live check after deploy (read only, aggregates): `.tmp-session/S301/l1256/check_hand_quotable.py`.
