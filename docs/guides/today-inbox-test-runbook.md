---
id: GUIDE-17
title: "Today inbox: test runbook"
description: How to test the Today pages of CIS admin and Booking admin by hand - what Today shows for each role, numbered checks with the click path, the expected result and where a check can fail, and the checks only the tech lead can run (View as, presets, owner decisions, settings switches).
type: how-to
status: draft
owner: nghiep
audience: [engineer, owner, staff]
applies_to: [aa-cis-admin, aa-cis-api, aa-booking-admin, aa-booking-api, aa-crm-api]
last_reviewed: 2026-12-09
review_every_days: 30
related: [GUIDE-16, GUIDE-12-cis-admin, GUIDE-12-booking, GUIDE-12-crm, GUIDE-12]
nav: guides
nav_order: 2
lang: en
---

# Today inbox: test runbook

This page tells the tech lead how to test the **Today** pages of CIS admin and Booking admin on Dev. Each check has a
click path, what to expect and where it can fail. The Vietnamese translation is
[today-inbox-test-runbook.vi.md](today-inbox-test-runbook.vi.md). Who does what is in
[Roles: who does what](roles-who-does-what.md).

> [!NOTE]
> Part A ran read-only on Dev on 2026-12-09 with the E2E staff accounts, and ran again that afternoon after the fixes
> for the defects it found. The results, the recheck and the screenshots are in the
> [S309 Today UAT report](../audits/2026-12-09-S309-today-uat/README.md). Part B needs the tech lead's own account and
> has not run yet.

## What Today is

Today is the landing page of each staff app. It lists what waits for you, the most urgent first. Each row opens the
page that handles it, with the same filter, so the number on that page matches the number on Today.

| App | Address | Bands | Who sees what |
|---|---|---|---|
| CIS admin | `/admin/today` (Home › Today; `/admin/my-work` redirects here) | Late, Due today, Decide, Do, Keep an eye on | The tech lead (admin) sees every row, the **Deploys** chip and the platform rows. The business owner does not see the engineering rows or the Deploys chip. The content + B2B staff member sees the content queues: Review Queue, photos, place cards, supply copy. |
| Booking admin | `/today` (the old Dashboard address `/` redirects here) | Late, Due today, Waiting (Decide and Do queues), Keep an eye on | Admins see every queue, at most four number tiles, the price setup card and the sales block. The business owner gets the **Only you decide** band first. The B2B desk role sees B2B work: on-request lines, supplier requests, trip cases. |

Common rules on both pages:

- A band with no rows is not drawn. Queues with 0 items fold into one line, "Nothing waiting in N queues".
- A queue that sends its items by name and has five items or fewer shows each item by name. A queue that does not
  send items (approvals, contracts ending soon, suppliers to activate) is one row with its count.
- **Keep an eye on** rows are never added to the total.
- The source chip ("CIS · checked 10:00", "Booking · checked 10:44") says when the page was read. **Refresh** reads it
  again without reloading the page.
- A count that could not be read says so ("not available" or "Could not load ..."). It never shows 0.

## Before you start

1. Use a desktop browser at 1440 px wide. For the mobile checks, use the browser's device mode at 390 px.
2. Sign in to CIS admin at <https://aa-cis.lumiguides.it.com> and to Booking admin at
   <https://booking.lumiguides.it.com> with the account the step names.
3. Keep the browser console open (F12). A check fails on any red console error or any failed `/api/` call.
4. The Dev E2E staff accounts are read-only by design. A write from them answers `403 e2e_read_only`. That is
   expected, not a defect.
5. Never press Approve, Reject, Publish, Assign or Save during Part A. Open a dialog, read it, press **Cancel**.

## Part A: checks anyone with an admin account can run

### CIS admin

1. **A1. Sign-in lands on Today.** Sign in to CIS admin.
   - Expect: the address ends in `/admin/today` and the breadcrumb reads **Home / Today**. Rows sit under Late, Due
     today, Decide, Do and Keep an eye on, most urgent first. The **Deploys** chip reads **Deploys: hold**,
     **Deploys: clear (CIS)** or **Deploys: not checked**; its tooltip says Booking and Partner job tables are not
     read. Wait one minute and press **Refresh**: the chip time moves and the page does not reload.
   - Can fail: a console error, a failed `/api/` call, an empty band drawn, or Refresh reloading the whole page.

   ![CIS Today with the Late, Decide and Keep an eye on bands, the Deploys chip and the source chips](images/today-test/cis-today-1440-light.png)

2. **A2. Each row count equals the page it opens.** For each row, note the count, press **Open** and read the total on
   the page that opens (for example "1–25 of 25").
   - Expect: the two numbers are equal, and the address carries the same filter. A small queue shows its items by
     name with how long each waited, and is not counted again as a queue row. **Unread alerts** and **Held by
     policy** sit under Keep an eye on and are not in the total.
   - **Live tours without a cover photo** opens **Photos › Tours** at `/admin/photos?cover=missing&tab=tours`. The bar
     reads "N live tours without a cover photo" and the list has N rows, the row's number.
   - **Unread alerts** opens `/admin/notifications?unread=1` with the unread filter on: the list has as many rows as
     the row's number, all unread.
   - Review Queue rows are late by the reviewer's due date, the same rule the Review Queue uses. A row whose reviewers'
     due date has not passed sits under Decide with its due chip ("due 12 Dec 2026"), not under Late. Its late and
     due-today counts equal the totals of `/admin/review?due=late` and `?due=today`.
   - Can fail: a row that opens a page without its number, a Review Queue row under Late while `?due=late` is empty,
     or the Unread alerts row opening every notification.

3. **A3. One platform number.** Read the platform rows on Today, then open **Home › Overview**.
   - Expect: Today's platform number equals the status page's number of things that need you. There is no separate
     "Platform problems open" tile. If the status read is slow, the **Platform status** chip says "checking…" and the
     CIS rows still show.
   - Can fail: two different platform numbers, or the CIS rows waiting for the status read.

4. **A4. Bell and notifications.** Press the bell in the top bar.
   - Expect: the badge equals the **Unread alerts** row on Today, and equals the unread rows on **View all**
     (`/admin/notifications`, **Unread only**). Each row is a plain sentence and opens the page that handles it. The
     panel has **View all** and **Open Today**. A review reminder reads "Tours wait for your review" and opens
     `/admin/review?assignee=me`. From sign-in, the handling page is at most three clicks away. A row that names a
     setting gives its label (for example "Ops check: replies cut at their token ceiling alert (%)"), never the
     setting key.
   - Can fail: a raw event type or a dotted setting key in a row, a row with no link, or a badge that differs from the
     Unread alerts row.

   ![CIS Notifications page opened from the Unread alerts row, with the unread filter on](images/today-test/cis-bell-1440-light.png)

5. **A5. Review Queue reviewer filter.** Open **AA Catalogue › Review Queue**.
   - Expect: a **Reviewer** column and a reviewer filter with All reviewers, Assigned to me, Unassigned, Late and Due
     today. Late and Due today are offered only for Pending; choose another status and the filter goes back to all.
     Every pending row with a reviewer shows a due chip ("Due 12 Dec 2026"). No sideways scroll at 390 px.
   - Can fail: a pending row with a reviewer but no due chip, or Late rows whose due date is not in the past.

6. **A6. Review Queue deep links.** Open `/admin/review?assignee=me`, then `?due=late`, then `?due=today` directly.
   - Expect: each address selects its filter option on load. The **Review Queue: assigned to you** tile on Today
     equals the `?assignee=me` total. Its band follows the earliest due row: Late, Due today, else Decide. With
     nothing assigned, the tile is in "Nothing waiting" and the list says "Nothing is assigned to you". An empty
     `?due=late` says "No tour is late" and an empty `?due=today` says "No tour is due today".
   - Can fail: the filter not selected on load, or the generic "Review queue is empty" on a filtered list. Choosing a filter by hand does not change the address; that is how
     it works today, so share the deep link, not the address after a click.

   ![Review Queue opened at assignee=me with the filter pre-selected and the Nothing is assigned to you empty state](images/today-test/cis-review-assigned-to-me-1440-light.png)

7. **A7. "Your job here" opens the role guide.** On Today, press **Your job here**.
   - Expect: the docs reader opens [Roles: who does what](roles-who-does-what.md) at your role's section
     (**Tech lead (admin)** for an admin). Switch the top bar to **VI**, reload, and press **Việc của bạn ở đây**:
     the Vietnamese page opens at its Vietnamese heading (**Tech lead (quản trị)**). Switch back to **EN** and press
     **Your job here** again: the English page opens at **Tech lead (admin)**. The link carries its language
     (`&lang=en` or `&lang=vi`) and the reader does not remember the language of a link you followed.
   - Can fail: the English link opening the Vietnamese page, or a page that opens at the top instead of your section.

   ![Docs reader open at the Tech lead (admin) section of the role guide](images/today-test/cis-role-guide-1440-light.png)

8. **A8. Guides match the pages.** In the docs reader, open the role guide, the CIS admin runbook section **7. Day-to-day
   tasks › Start your day on Today**, and the Booking admin runbook section **6. The menu**.
   - Expect: every role section is present and names roles, not people. The EN/VI switch shows the same sections in
     Vietnamese. The runbook text matches what steps A1 to A4 showed: the bands, the Deploys chip, View all and Open
     Today.
   - Can fail: a page or section missing, or text that describes a page that looks different.

9. **A9. Old addresses and sign-in.** In a private window with no session, open `/admin/my-work?x=1`, then
   `/admin/review?assignee=me`, then the role guide link
   `/admin/docs?path=docs%2Fguides%2Froles-who-does-what.md#doc-tech-lead-admin`.
   - Expect: `/admin/my-work?x=1` goes to `/admin/today?x=1`, then to the sign-in page. `/admin/review?assignee=me`
     goes to the sign-in page with the page kept in `next=`. The docs link keeps both the docs path and the
     `#doc-tech-lead-admin` heading. After you sign in, you land on the page you asked for, at the heading.
   - Can fail: page content shown before sign-in, or landing on Today instead of the deep-linked page.

### Booking admin

1. **A10. Booking Today.** Sign in to Booking admin.
    - Expect: the address is `/today`. Bands Late, Due today, Waiting and Keep an eye on; Decide and Do queues show
      under Waiting. A queue that sends items and has five or fewer shows them by name; a bigger one is one row. At
      most four number tiles; **Profit** says "N with no cost yet" when cases have no cost. The **Booking** source chip
      shows a check time. 0 console errors. A supplier bill that sits in two queues shows twice, and each row names
      its queue: **Overdue supplier bill**, **Supplier bill to pay** or **Supplier bill to approve**. Press Tab once:
      **Skip to content** gets focus first, and Enter moves focus to the main content.
    - Can fail: a missing source chip or a console error, or two rows for one bill with the same label.
      **Contracts ending soon** is always one row (it sends no items by design).

    ![Booking Today: Needs you now with the Late and Waiting bands](images/today-test/booking-today-1440-light.png)

    ![Booking Today at 390 px](images/today-test/booking-today-390-light.png)

2. **A11. Each Booking row and tile equals the list it opens.** For each row and tile, note the number, press it and
    read the total on the list.
    - Expect: equal numbers with the same filter. A tile that could not count says "Could not load ...", never 0.
      **Supplier answers pending** counts the supplier bookings still requested and opens
      `/suppliers?bookings=requested`, the **Waiting for a supplier's answer** list, whose total ("N waiting") equals
      the tile.
    - Can fail: a tile that opens a list of other things (for example trip cases instead of supplier bookings).

3. **A12. "Your job here" on Booking.** Press **Your job here** at the top right of Today.
    - Expect: a new tab opens the CIS role guide at your role's section. In VI, the link points to the Vietnamese
      page. The link does not show until your role has been read. If you are not signed in to CIS, the CIS sign-in
      page keeps the guide address and its heading, and you land on your section after you sign in. In the owner
      preview (`/today?view=owner`) the link still opens the tech lead's own section.
    - Can fail: landing on CIS Today or at the top of the guide after the CIS sign-in.

4. **A13. Supplier 360.** Open **Supply › Suppliers**, then a supplier.
    - Expect: the readiness strip (Contract, Rates, Bank account, Bookings to send) is visible without scrolling at
      1440 px, and each item opens its tab. **Recent activity** shows at most 5 rows. An admin sees the **Bills** and
      **Bank accounts** tabs.
    - Can fail: the strip below the fold, or more than 5 activity rows.

    ![Supplier 360 with the readiness strip on the first screen](images/today-test/booking-supplier-360-1440-light.png)

5. **A14. Hotels.** Open **Supply › Hotels**, open a row, then **Open hotel page**.
    - Expect: the table shows first, with a **Sellable** column: a green "Sellable · N rate(s) in force" chip or "Not
      sellable" with the reason. The drawer fits one screen at 1440 × 900. The hotel page shows the same verdict. At
      390 px only the table scrolls sideways, never the page.
    - Can fail: a scroll bar inside the drawer, or a different verdict on the hotel page.

    ![Hotel drawer that fits one screen, with the Sellable verdict](images/today-test/booking-hotel-drawer-1440-light.png)

6. **A15. Services and add-ons.** Open **Supply › Services** and **Supply › Add-ons**.
    - Expect: both lists have a **Sellable** column. A service with no rate in force reads "Not sellable · No rate in
      force", never sellable.
    - Can fail: a service with 0 rates shown as sellable.

7. **A16. B2B desk.** Open **B2B › B2B desk**, turn on **Show test data**.
    - Expect: each chip count (All, Quote requested, Supplier answered, Price changed, Agency confirmed, Payment
      received, Hold ends soon) equals the rows it filters to. The default order is **Waited longest**. **Open** links
      go to the right tab, for example `/b2b-desk?tab=supplier-requests&q=SR-...`, and **Show test data** stays on.
    - Can fail: a chip count that differs from its rows, or the test-data switch turning off after Open.

    ![B2B desk inbox with test data on, chips and the Waited longest order](images/today-test/booking-b2b-desk-1440-light.png)

### Cross-app counts

1. **A17. Counts from the other apps.** With an account that has a role in both apps, open CIS Today, then Booking Today.
    CIS and Booking show no CRM row or chip: the CRM gives no counts yet. An account with CRM Operations or Support also
    opens the AA staff console (`/staff` on the agency host).
    - Expect: on CIS Today a **Booking** chip with its check time, and rows that start with "Booking:"; each opens
      Booking in a new tab, and its number equals the list it opens. In the CIS menu, **Booking** under Apps shows the
      total of those rows, "–" when it is not known. On Booking Today, the same with CIS.
    - Expect, on the staff console: **CIS** and **Booking** chips and rows under the CRM's own, and **Apps** in the top bar
      with the total of each app. Its switch is the CRM setting `crm.ops.workqueue.relay_enabled` (CIS Platform › Settings).
    - Expect: an account without a role in the other app sees no chip, row or number of it.
    - Can fail: "All clear" while the other app's chip says it did not answer, or a 0 for a number that is not known.

## Part B: checks only the tech lead can run

These checks use the tech lead's own account (platform owner) or another real staff account. Several write real
data: run them on purpose, one at a time.

1. **B1. View as "Content + B2B desk".** In CIS, open **Platform › Roles & permissions**, choose the **Content writer**
    role, press **View as**, give a reason and a length (15, 30 or 60 minutes), then **Start view**. In Booking, open
    **Admin › Roles**, choose **View as a role** with the B2B desk role, and start the view the same way.
    - Expect in CIS: Today, Review Queue, Photos, Places (read only) and Place cards with their status buttons.
    - Expect in Booking: B2B desk, trip cases and supplier requests. **Supplier bills** (`/billing`), payouts and the
      supplier **Bank accounts** tab are hidden, the bank list answers `403 forbidden`, and the notification feed
      has no money rows. A publish button answers `403 approval_required`.
    - Can fail: a hidden page that opens, or a money row in the feed. Compare with an admin: the admin sees the
      Bills and Bank accounts tabs (control check).

2. **B2. Apply the preset before the first sign-in.** In CIS, open **Platform › Staff & access**, open the staff
    member's row, **Manage access**, and press **Apply** on **Content + B2B desk**. Then run
    `scripts/ops/staff_preset_check.py` of AA-CIS-App through the S3-mediated ECS exec
    ([runbook](../ops/runbooks/ecs-exec-s3-mediated.md)).
    - Expect: the JSON holds counts only, with `presets.content_b2b_desk = 1`.
    - Can fail: the save says the sign-in update is pending. Press **Update sign-in again** and run the check again.

3. **B3. The third admin account.** Read the admin-by-last-sign-in lines of the same check (`admins_idle_30d`,
    `admins_never_signed_in`). Find the admin account last signed in on 2026-10-19 in **Staff & access**, then lock
    it or record why it stays.
    - Expect: one decision recorded, and the next check shows no idle admin you did not choose to keep.

4. **B4. The business owner's own pages.** Ask the business owner to sign in, or watch her session.
    - Expect in Booking `/today`: **Only you decide** first, then **Money this month**, the **B2B funnel**,
      **Sellable tours by country** and **Pilot agencies**. **Staff** and **Roles** are hidden in her menu.
    - Expect in CIS Today: no engineering rows, no Deploys chip, and the note "Engineering rows are hidden on your
      Today page."

5. **B5. Owner preview.** As the tech lead, open Booking `/today?view=owner` at 1440 px and at 390 px.
    - Expect: the note "Preview of the business owner's Today" at the top, the bands in the same order as hers, and
      approvals in a drawer that follow your own rights. **Back to my Today** returns to your page. Save both
      screenshots to the Booking runbook evidence.
    - Can fail: no preview note. An administrator without the platform owner marker sees the ordinary Today; that is
      correct.

    ![Booking owner preview with the Preview note and the Only you decide band](images/today-test/booking-owner-preview-1440-light.png)

6. **B6. Decide one real item in a drawer.** In **Only you decide**, open a row (a supplier bill, a bank change, an agency
    price or a terms clause), then approve or reject in the drawer.
    - Expect: the row has no Approve button; the decision is made only in the drawer. The row leaves the band and
      the item's own page shows the decision.

7. **B7. Decide one real held tour.** Open **AA Catalogue › Review Queue**, open a held tour. **Approve** to sell it, or
    **Reject** with a note to the writer to have it fixed.
    - Expect: the tour leaves the pending list, and **Platform › Audit log** shows one `review.decided` row.

8. **B8. Assign unassigned tours.** On the Review Queue, filter **Unassigned**, press **Assign unassigned**, pick the
    reviewer and the due date, then **Assign**.
    - Expect: every held tour shows a reviewer and a due date. The reviewer list offers staff reviewers only, no
      break-glass account. A due date in the past or more than a year ahead is refused with a message under the field
      ("Pick a day from today (...) on." / "Pick a day up to a year ahead, ... at the latest.") and **Assign** stays
      off.

9. **B9. The daily review reminder.** The `review_assignment_tick` job runs at 08:00 Vietnam time.
    - Expect: the reviewer's bell shows "Tours wait for your review"; another staff member's bell does not. The
      reviewer's Today tile **Review Queue: assigned to you** equals `/admin/review?assignee=me`.

10. **B10. Switches and SLA settings.** Turn a workqueue serve switch off, check, then turn it back on:
    - CIS: **Platform › Settings**, key `cis.platform.workqueue.serve_enabled`. The other direction, CIS asking Booking, is
      `cis.platform.workqueue.relay_enabled`: off, CIS Today shows no Booking chip, row or number.
    - CRM: **Platform › Settings**, CRM tab, keys `crm.ops.workqueue.*` (needs the CRM platform administrator group).
    - Booking: **Settings › General**, the workqueue switch (admins only).
    - Expect: while a switch is off, its counts route answers `503 workqueue_disabled`, and one audit row records
      each change. Then, in **Platform › Settings**, area **today**, change a queue's time limit: rows move between
      Late and Due today. Put the value back.

11. **B11. E-mail checks.** Read the system e-mail that CIS, Booking and the CRM send (an invitation, a code, a
    notification).
    - Expect: **Reply-To** is the role mailbox of the sending team, not a personal address. The E2E mailbox is read
      only by the sign-in tool for codes; do not use it for this check.

12. **B12. Security review of the counts route.** Post the security review verdict on the AA-1389 pull requests. Decide
    Phase B (audience-bound token, `forbid_aud`) before the first production system or the first paying agency.

## Read more

- [Roles: who does what](roles-who-does-what.md)
- [CIS admin runbook](cis-admin-runbook.md), section 7
- [Booking admin runbook](booking-admin-runbook.md), section 6
- [S309 Today UAT report](../audits/2026-12-09-S309-today-uat/README.md)

Keep [today-inbox-test-runbook.vi.md](today-inbox-test-runbook.vi.md) in step with this page.
