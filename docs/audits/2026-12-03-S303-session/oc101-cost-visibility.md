# OC-101 — infrastructure account sees its own costs (S303, 03/12/2026)

Check run by the agent with the infrastructure account's admin session (CLI, us-east-1 Cost Explorer endpoint):

| Period | Unblended cost read by the infrastructure account |
|---|---|
| 01/11–30/11 | 0 USD (before the move the reseller's payer account held these costs) |
| 01/12–02/12 | 16.59 USD |

The account reports its organization as the company organization (management account = aa-management).
Cost Explorer for the member account is filled; OC-101 is closed. The console widget reads from the same API.
