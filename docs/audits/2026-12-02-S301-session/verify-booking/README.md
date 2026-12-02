# S301 live verification: Booking supplier pickers, write confirms, hand-priced tours (02/12/2026)

Agent-run checks on Dev, read only. Staff admin `booking.lumiguides.it.com` and Booking API both on commit
`924d3022` (`/api/healthz` sha and `/booking/health` git_sha, Booking API 0.19.0). Signed in as the Dev-only E2E owner
(a plain Booking administrator). A browser guard aborted every non-GET call to the Booking API (except the read-only
quote preview), and every confirm dialog was cancelled. **Writes sent: 0** at 1440 and at 390. HTTP 4xx/5xx from the
Booking API: 0. Screenshots are 1440 x 900 and 390 x 844, light theme.

## Supplier pickers no longer answer 422 (Booking #370)

| Check | Result | Evidence |
|---|---|---|
| `/add-ons` > Import activities: Supplier picker | **PASS**. `GET /suppliers?category=activity&status=active&sort=company_name&limit=100&offset=0` answered 200; 5 suppliers listed; no field error | `aa1214-import-activities-supplier-{1440,390}-light.png` |
| `/finance` > Departure costs > departure 4 Dec 2026 > Add shared cost: Service picker | **PASS**. `GET /supply/options?kind=service&limit=50` answered 200; 12 services listed | `aa1214-shared-cost-service-{1440,390}-light.png` |
| Same dialog, Priced "By hand": Supplier picker | **PASS**. `GET /suppliers?status=active&sort=company_name&limit=100&offset=0` answered 200; 10 suppliers listed; Service (optional) still shows 12 | `aa1214-shared-cost-by-hand-supplier-{1440,390}-light.png` |

## Irreversible writes stop at a confirm (Booking #371)

Each confirm named the object. Cancel closed it and sent no request.

| Action | Result | What the dialog said (short) | Evidence |
|---|---|---|---|
| Agency invoice (draft, E2E Pilot Rehearsal Travel): Issue invoice | **PASS** | "Issue tour settlement to E2E Pilot Rehearsal Travel, Total 877.69 USD, Due date from the agency's payment terms; takes the next gap-free invoice number … can only be voided" | `aa1216-issue-invoice-{1440,390}-light.png` |
| Same invoice: Remove line 1 | **PASS** | "Remove line 1 'Full payment: TC-000037 …, departs 2026-12-04' · 168.84 USD" | `aa1216-remove-line-{1440,390}-light.png` |
| B2B desk: Accept an on-request line | **PASS** (see F1) | "Accept on-request line of TC-000025: Tropical Jewels … on 30 Nov 2026 for TC-000025 (agency name), 0 seats. … the agency sees it in its CRM at once" | `aa1216-desk-accept-{1440,390}-light.png` |
| Add-ons: Back to draft (published add-on) | **PASS** | "Move SYNTHETIC S289 Mekong delta day trip back to draft, SVC-000015 · supplier; Agencies stop seeing this add-on until a second person publishes it again" | `aa1216-addon-back-to-draft-{1440,390}-light.png` |
| Add-ons: Retire (published add-on) | **PASS** | "Retire SYNTHETIC S289 Mekong delta day trip … Agencies stop seeing this add-on at once" | `aa1216-addon-retire-published-{1440,390}-light.png` |
| Add-ons: Retire (draft add-on) | **Not checked live**: Dev has no draft add-on today. The layout-mock E2E test covers it | — |
| Frozen proposal draft TC-000008 V2 (traveller case, B2C part closed) | **PASS**. Read-only banner shown; **0 enabled inputs** in the page (4 disabled) | `aa1216-proposal-TC-000008-v2-{1440,390}-light.png` |
| Approved version TC-000041 V1 | **PASS**. Banner "Approved: this version is locked."; 0 enabled inputs (3 disabled) | `aa1216-proposal-TC-000041-v1-{1440,390}-light.png` |

**F1 (small, not blocking).** The desk Accept confirm says "0 seats" for a line whose card shows "2 adults". The
dialog prints `line.seats` from the on-request API. For a whole-tour line, that value is 0. Suggested follow-up: show
the pax counts (adults / children) as the card does, or leave the seat count out when it is 0.

## Price tools and tours priced by hand (Booking #372)

| Check | Result | Evidence |
|---|---|---|
| A tour priced only by a published hand price version shows Make sellable / Ready to sell, not Add hotels & services | **BLOCKED (no data)**. Dev has no such tour today. Workbench: 893 plans, `hand_quotable` 0, `hand_priced` 0. The S300 proof tour "Luang Prabang Temples, Kuang Si and Pak Ou Caves — 4 Days" had its v1 withdrawn in the S300 clean-up. Its only version is `withdrawn`, so the tour correctly shows "Add hotels & services" and "Not for sale". No pending version. The new `hand_quotable` field is served on every row. | `aa1256-workbench-laos-tour-1440-light.png`, `aa1256-laos-tour-not-for-sale-1440-light.png` |
| Workbook Read me (`GET catalog/price-import/template`) | **PASS**. Sellable line: "A sellable tour needs its components (hotels and services), or a published price version when it has none: an agency is then quoted from that version." The Read me also has the Net cost line. The Prices sheet has the columns `Net cost / person` and `Net currency`. | workbook read in the lane scratch (not committed) |
| UI skip reason text "no hotels or services, and no approved price version yet" | **PASS (deployed)**. The string is in the served Price setup JS chunk. It shows only after a bulk Make sellable, which was not run (read only). | — |
| Guide `docs/guides/booking-price-setup.md` (+ `.vi.md`) | **NOT LIVE**. The new text is on the lane branch `docs/aa-1256-hand-price-guide` (commit `da3e278c`). No root PR is open and `master` still says "Hand prices alone never make a tour Ready to sell". | — |

To prove the next step live, a second person must publish a SYNTHETIC hand price version on a tour that has no
components. Then the tour shows `make_sellable`, or `approve_rule` while no b2b rule is in force. Do not make it
sellable. Withdraw the version afterwards.

## Notes

- The 390 pass logged two browser-console 404s on a non-API resource. A focused re-run on the same pages logged
  none. Not linked to these changes.
- Synthetic data used (already on Dev, nothing created): draft agency invoice of "E2E Pilot Rehearsal Travel", add-on
  SVC-000015 (SYNTHETIC S289), desk line of TC-000025, cases TC-000008 and TC-000041, departure of 4 Dec 2026.
