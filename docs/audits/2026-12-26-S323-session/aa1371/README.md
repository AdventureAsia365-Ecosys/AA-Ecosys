# CRM priced per user from one user: live evidence (2026-12-26, S323)

Checked on Dev with a synthetic demo agency that holds CRM Core with 1 seat.

| Check | Result |
|---|---|
| Tenant 360 quote ([image](tenant360-quote.png)) | CRM Core, quantity 1, unit price 19.00, amount 19.00 USD; monthly total 0.00 (free at launch) |
| Booking SaaS draft, December 2026 (run e795d42e) | one `subscription` line `crm.core`, quantity 1, "list 19.00 USD", billed 0.00 (launch, free) |
| CRM Team page ([image](crm-team-1-of-1.png)) | "CRM Core, 1 of 1 seats used"; the send button is disabled, "Your plan's member limit is reached" |
| Second invitation through the API | 409 `member_limit_reached`, `member_limit` 1 |
| Commercial site ([image](site-pricing-1440.png)) | "19 USD per user a month", no minimum, the estimator starts at 1 |

Small wording left: the draft line says "1 seats" (Booking `agency_billing/drafts.py`), the Team page "1 of 1 seats used".
