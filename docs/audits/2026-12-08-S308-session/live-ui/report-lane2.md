# S308 live UI checks lane 2 (Dev, ~19:55 ICT 08/12/2026) — 4 PASS, 1 PASS with finding
Read-only (non-GET aborted except auth refresh / WAF challenge). Identities: e2e-cis-admin (admin), Dev E2E content reviewer (role content), e2e-booking (booking-admin), Dev E2E owner (GET preview ?view=owner), CRM identity A.
Console: only ERR_BLOCKED_BY_CLIENT from the lane's own telemetry aborts; no pageerror, no first-party 4xx/5xx.

1 CIS /admin/today (admin) PASS: today-ready, 7 NeedsYouNow rows (Late 45: Review Queue 25, AA content draft, Supply drafts 19; Keep an eye on: Place cards 4858, Held by policy 45, Unread alerts 36, Live tours without cover 683); /admin/my-work?x=1 -> /admin/today?x=1; 390 px no overflow. 01-*.png
2 CIS content role PASS: photos.write, places.read, place_cards.review, no ops.write; /admin/photos (14 rows), /admin/places/cards (Verify/Reject), /admin/places read-only (845 live tours); /admin/today 6 rows incl. tours_without_cover 683. 02-*.png
3 Booking /today PASS with F1: booking-admin Today (Needs you now 63, 4 KPI tiles, price setup, sales); owner preview ?view=owner: Only you decide (payouts 1, terms 2, CIS tour content), Needs you now 60, Money this month, B2B funnel 410/156/9, sellable tours by country, pilot agencies. 03-*.png
4 Visual tokens CRM + TripPlanner PASS on tokens (--aa-elev-1/2 on :root) — F2: cards still use the old --aa-shadow-* values. 04-*.png
5 CIS /admin/docs role guide PASS: GUIDE-16 opens, EN/VI switch works. 05-*.png

F1 Booking owner Today at 390 px: main 403 px wide; "Money this month" values overflow/cut (frontend/app/(staff)/today/_parts/OwnerBusiness.tsx money grid).
F2 CRM /pipeline cards and TripPlanner home cards do not use the v2 elevation tokens yet.
