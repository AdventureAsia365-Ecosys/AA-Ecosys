# S301 lane l1216 — AA-1216 evidence

Booking staff admin, layout-mock E2E (production build, Booking API mocked, invented data). Each shot is the confirm
the listed write now stops at; the test cancels it and asserts 0 write requests.

| Shot | What it shows |
|---|---|
| `aa1216-issue-invoice-1440-light.webp` | Draft agency invoice: Issue invoice names kind, agency, total, due date and the gap-free number rule |
| `aa1216-remove-line-390-light.webp` | Remove on a draft line names the line, description and amount (phone) |
| `aa1216-desk-accept-1440-light.webp` | B2B desk Accept names the item, date, case, agency, seats; the agency sees it in its CRM |
| `aa1216-addon-back-to-draft-1440-light.webp` | Add-on Back to draft on a published offer: agencies stop seeing it until a second person publishes |
| `slice4-aa1037-builder-b2c-closed-1440.webp` | Frozen b2c proposal draft: read-only banner, price settings and cost lines disabled (0 enabled inputs; 16 before) |

Spec: `apps/AA-Booking/frontend/e2e/layout/confirm-writes.spec.ts` and `case-workspace.spec.ts` (AA-1037 builder test).
