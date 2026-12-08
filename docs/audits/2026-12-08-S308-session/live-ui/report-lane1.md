# S308 live UI checks (08/12/2026, Dev) — 5/5 PASS, 0 console errors
Read-only (every non-GET blocked except auth refresh). Identities: e2e-booking (read-only), e2e-cis-admin (read-only), CRM identity A (synthetic agency owner).
1a Booking B2B desk Inbox PASS (empty state; ?test=1: 37 items, 6 KPI tiles, kind chips, sort, 25 rows/page; 390 px no overflow) — 01-*.png
1b Booking Agency bookings PASS — 02-*.png
2  CIS Platform > Settings CRM tab PASS: 19 new values in 5 areas (pipeline, reports, duty, limits, staff console) with names/units; crm/cis mail_role_mailboxes at defaults — 03-*.png, 04-*.png
3  CIS Photos > Import sheet PASS: folder-name table by country, "Folders to rename (199)", "912 active tours have no SKU", template + dry-run controls — 05-*.png
4  CIS warm-depth visual PASS: --aa-elev-1/2 live, KPI tiles + chips with border/icon — 06-*.png
5  CRM Settings > Your password PASS: "Confirm it's you" → 307 to partner-auth authorize with prompt=login, state pw., PKCE S256, scope incl. aws.cognito.signin.user.admin (not followed) — 07-*.png
