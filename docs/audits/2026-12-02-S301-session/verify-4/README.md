# Verify 4: enabled currencies only, and no internal labels (Dev, 2 Dec 2026)

Live check on Dev of two issues: the currency pickers (CIS, Booking, CRM) and internal labels on staff and tenant
screens. Read only: every request other than GET was aborted in the browser (none was needed), dialogs were cancelled,
nothing was saved. E2E staff and tenant sign-ins only.

Builds checked first:

| App | Live build | Expected | Result |
|---|---|---|---|
| CIS admin (`/api/healthz`) | c4b4e4a9 | c4b4e4a9 or later | OK |
| CIS API (`/health`) | 15176f40 | c4b4e4a9 or later | **Behind.** The Deploy Dev run for 8578fa02 stopped at the job gate (a `writing_memory_r2` job was running); no later API deploy ran. |
| Booking admin (`/api/healthz`) | f1b6984a | f1b6984a or later | OK |
| CRM web (`/healthz`) | 8ad0c09c | 8ad0c09c or later | OK |

## Enabled currencies only

The setting: CIS Platform › Settings › Billing › **Enabled currencies** (`cis.billing.enabled_currencies`), value
`["USD"]` (the default, never changed), allowed values USD and VND. It decides which currencies staff and agencies can
pick. It hides the others: stored records in another currency stay as they are
(`aa1219-cis-settings-enabled-currencies.webp`).

Every option list below was read from the page itself, not from the code.

| Control | Options offered | Evidence |
|---|---|---|
| CIS Reference prices, row editor (50 rows on page 1) | USD | `aa1219-cis-reference-prices.webp` |
| CIS Reference prices, row with a EUR parser suggestion | USD; the suggestion "EUR 5950" is shown as text, no Accept button, the editor starts in USD with no amount | `aa1219-cis-reference-prices-foreign-suggestion.webp` |
| Booking departure, Charge fee dialog (opened, then Cancel) | USD | `aa1219-bk-charge-fee-modal.webp` |
| Booking departure, price adjustment "Amount per traveller" | USD | `aa1219-bk-departure-price-adjustment.webp` |
| Booking agency tariff | USD | `aa1219-bk-tariff.webp` |
| Booking trip case, Edit details | USD | `aa1219-bk-case-edit-details.webp` |
| Booking B2B desk, New agency booking | USD | `aa1219-bk-b2b-new-booking.webp` |
| Booking trip plan, Commercial (price hint currency) | USD | `aa1219-bk-trip-plan-commercial.webp` |
| Booking calculator, selling currency | USD | `aa1219-bk-calculator.webp` |
| Booking calculator and proposal builder, **net cost line** currency | USD, BTN, EUR, VND | `aa1219-bk-calculator.webp`, `aa1219-bk-proposal-builder.webp` |
| CRM typed client invoice (New invoice) | USD | `aa1219-crm-typed-invoice.webp` |
| CRM visa template fee (Settings › Travel) | USD | `aa1219-crm-visa-template-fee.webp` |
| CRM AA prices (tariff) | USD | `aa1219-crm-aa-tariff.webp` |
| CRM Add AA item (tour picked) | USD | `aa1219-crm-aa-item.webp` |
| CRM sales partner, fixed commission per traveller | USD | `aa1219-crm-partner-form-commission.webp` |

Stored amounts in a closed currency are kept and marked:

- Booking Agency billing: the VND settlement draft shows "8,432,300 VND **Not enabled**"; the "Drafts to issue" tile
  reads "27 · 2 more in a currency that is not enabled" (`aa1219-bk-agency-billing.webp`).
- Booking invoice page of that draft: "Not enabled" next to the total, **Issue invoice is disabled**
  (`aa1219-bk-invoice-vnd-draft.webp`).
- Booking Proposals: five older VND totals marked "Not enabled", not converted (`aa1219-bk-proposals.webp`).

Not reached without writing Dev data:

- CRM cancellation policy picker: shown only on a draft policy, and tenant A has none ("New version" creates one).
- CRM ledger line "Sell price currency": none of tenant A's 34 pipeline trips has a booking line.
- CRM Settings › Payments base currency: hidden while USD is the only enabled currency (the earlier USD-only rule).

| Done-when | Result |
|---|---|
| Dev offers only USD in every listed control | **PASS with one open point.** Every selling, billing and client control offers USD only. The net cost line of the calculator and proposal builder offers USD plus every currency with an FX rate (BTN, EUR, VND). The implementation notes call these supplier-side costs, outside the rule, and leave that call to the tech lead. The CIS API part (the list's `enabled_currencies`, the 422 refusals) is not live yet, because the API deploy is blocked. The CIS page offers USD only anyway, because without the list it shows USD only. |
| The currency-literal lint reports 0 in the three repos | **PASS.** `check-currency-literals`: 0 in 605 / 491 / 656 files (CIS frontend, Booking frontend, CRM web, lane branches = merged content); CI green on all five PRs. |

## No internal labels

Each page's text was searched for issue IDs (`AA-123`), session codes (`S` + three digits), Jira keys
(`PR-`, `KAN-`, `CON-`), account keys (`acc1`…`acc4`), `Score <n>`, and full UUIDs on the staff console.

| Page | Result | Evidence |
|---|---|---|
| CIS Docs, Guides › App access and operations (cross-links: CEO guide, onboarding, the other runbooks) | No label; a cross-link (CRM runbook) opens its page | `aa1220-cis-docs-app-access.webp` |
| CIS Reports, all 25 drawers | No label in the drawer body. One finding is listed under the table. | `aa1220-cis-reports-drawer.webp`, `aa1220-cis-reports-drawer-how.webp` |
| CIS Overview, spend by connection | "Bedrock · <12-digit account ID>" at run time, no account key | `aa1220-cis-ecosystem-status-connections.webp` |
| CIS AI gateway, Usage, Spend | No label | `aa1220-cis-ai-gateway.webp`, `aa1220-cis-usage.webp`, `aa1220-cis-spend.webp` |
| CRM staff console, ops board | Trips named "Tropical Jewels: … — 6 Days · 20 Nov 2026", short reference as a second line, no full UUID | `aa1220-crm-staff-ops-board.webp` |
| CRM staff console, one release | Title "Tropical Jewels: … · 20 Nov 2026"; "Open the departure in Booking ↗" links to `/departures?departure=<id>`; no full UUID | `aa1220-crm-staff-release.webp` |
| Content studio, Write / Articles | No score badge and no label (no subject in progress, so the subject header itself was not shown) | `aa1220-studio-portal-create-write.webp`, `aa1220-studio-portal-create-article.webp` |

Finding (minor): in 5 of 25 Reports drawers, the collapsed "How it is made" block shows the template path
`docs/audits/2026-10-29-S258-report-catalog/templates/…` and the placeholder `-S<nnn>-`. Those are file paths in the
process block the lane moved out of the main view. The strip leaves paths unchanged on purpose. Report and doc codes
(`EX-01`, `GUIDE-12`) are the register's own IDs and stay.

Not reached: the CRM support trip page (no agency allows AA support right now; turning it on is a tenant write).

| Done-when | Result |
|---|---|
| The copy guard catches each pattern (test) | **PASS.** `lib/kitCore.test.mjs`: 38/38, including the issue ID, session code, Jira key, account key and tenant-only score label cases; CI green on CIS #1786 and Partner #448. |
| Screenshots of the listed pages show no internal label | **PASS**, with the Reports path note above. |

Account IDs in the CIS shots were replaced with `<account id>` in the browser before the screenshot (this repo is
public). Dev data written: none.
