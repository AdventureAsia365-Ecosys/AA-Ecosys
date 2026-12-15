---
id: GUIDE-12-booking-pricing
title: Booking price setup
description: How the customer-service team enter tour prices - access, Price setup, hotels and services from the CIS itinerary, hotel contracts in Excel and room inventory, the price workbook with its DRY RUN, price versions, seasons, provisional and CIS reference prices, and checking a tour is on sale.
type: how-to
status: draft
owner: nghiep
audience: [staff, owner]
applies_to: [aa-booking-admin, aa-booking-api, aa-cis-frontend, aa-cis-api]
last_reviewed: 2026-12-08
review_every_days: 90
related: [GUIDE-12, GUIDE-12-booking, GUIDE-12-cis-admin, AA-1091, AA-1153, AA-1177, AA-1187, AA-1189, AA-1256, AA-1379, AA-1380, AA-1381, AA-1382]
---

# Booking price setup

This guide is for the customer-service team who enter tour prices. It walks through each page in the order you use
it. Sign-in, roles and the other Booking work are in the [Booking admin runbook](booking-admin-runbook.md). A
Vietnamese version of this page is [booking-price-setup.vi.md](booking-price-setup.vi.md).

Button and page names below are the English screen text. **Price setup**, **Seasons**, **Holiday events** and the
CIS **Reference prices** page also have an EN | VI switch.

## 1. Get access

1. Ask a platform owner (today the tech lead).
2. The owner opens CIS admin › **Platform › Staff & access**, opens your row and chooses **Apply pricing preset**.
   One save gives you CIS **Customer Success** (Reference prices) and Booking **Contracting** (supplier rates,
   pricing rules, trip plans, departures, price versions, seasons).
3. Sign out and sign in again in both apps.

The preset only adds rights. If you already hold another role in one app (for example Booking **Sales** or
**Finance**), the button is disabled and names that role: each app gives one role per person, so the owner changes
it by hand. Booking **Sales** can open **Price setup**, **Agency tiers**, **Pricing policy**,
**Seasons** and **Holiday events** read-only (not **Pricing rules & FX**) and changes nothing.

Every price change needs **two people**: you make it, a second person with Contracting or Booking admin approves it.
You never approve your own change.

## 2. Read the Price setup page

Start at **Today**, the Booking landing page. Its **Price setup progress** card says how many tours are **sellable** of
the tours agencies can be served ("30 sellable of 55 served tours (3 not served)") and counts the others by their next
step (the same numbers as the **Next step** filter below; the last step is **Ready to make sellable**); each number
opens Price setup filtered on that step. Approvals waiting for you (price versions, add-ons, season changes, holiday
events) are rows of **Needs you now** at the top of Today.

Open Booking › **Supply › Price setup**. Each row is one tour (trip plan) with seven checks: **Hotels & services**,
**Supplier rates**, **Exchange rate**, **Pricing rule**, **Price**, **Sellable** and **Departures** (optional: tailor-made
tours have none). The tiles on top count every tour; filter by **Next step**, **Missing**, **Price status** or
**Country**, or search a title or key.

The **Next step** column says what the tour waits for:

| Next step | What to do |
|---|---|
| **Add hotels & services** | Open **Hotels & services** for the tour (section 3) or use the workbook (section 4) |
| **Replace an inactive item** | A hotel, room type or service was switched off: replace it in **Hotels & services** |
| **Load supplier rates** | A component has no published supplier rate: load the supplier's rate sheet (section 3, last step) |
| **Approve an exchange rate** | A rate currency has no approved exchange rate today: propose one on **Pricing rules & FX**; a second person with Contracting or Booking admin approves it |
| **Approve a pricing rule** | No approved agency pricing rule is in force: propose it on **Pricing rules & FX**; a second person with Contracting or Booking admin approves it |
| **Recompute prices** | Everything is there but prices are not computed yet: select the tours, **Recompute prices** (50 at a time) |
| **Make sellable** | Select the tours, **Make sellable** |
| **Sellable** | Nothing left to do |

**A tour priced by hand.** A tour with no hotels or services but with an approved (published) price version is
quoted to agencies from that version: the agency price is the version's `b2b` row for the travel date and group size.
Its next step skips the hotel and rate steps: **Approve a pricing rule** while no agency rule is in force, then
**Make sellable**, then **Sellable**. Its **Hotels & services** and **Supplier rates** checks stay red because it
has none; that does not stop the sale. Every agency request for it is **on request**: ops confirm it with the
supplier on the on-request desk. A party smaller than the version's smallest group size (1 traveller on a version
priced from 2) is quoted from that smallest row, plus the single supplement for a traveller alone in a room (AA has no
minimum number of travellers); a date, or a group size between or above the rows, the version has no row for cannot
be quoted. Linking the tour
to supplier hotels and services can come later; once it has them, they price it instead of the version.

Approving a price version publishes the price; it does not put the tour on sale. **Make sellable** (here, in the
workbook or in the tour's Commercial drawer) is a separate step.

## 3. Add hotels and services from the CIS itinerary

1. On **Price setup**, click the tour or its **Hotels & services** link.
2. For each day Booking suggests the hotel of the night and the services the CIS itinerary names (transfer, guide,
   entrance, activity, lunch or dinner), with **Why** and a strength (strong, likely or weak match).
3. For each suggestion choose **Accept**, pick an **Other match** or another **Room type**, or **Reject**. **Remove**
   items that are wrong; **Already on the tour** means nothing is needed.
4. Click **Save N changes**. Nothing changes on the tour before you save; a rejected suggestion comes back
   the next time you open the tour.
5. **No match** means no hotel or service was suggested for that need. Stay in the drawer: **Choose existing** searches
   the active room types (a night) or services by name or code; **Create hotel** / **Create service** makes it in a
   small form (supplier, name, room type or service type and unit, country) and adds it to the tour on **Save**.
   **Create hotel** / **Create service** shows only when you can also activate supply (Booking admin, Contracting): a
   hotel or service made by anyone else starts inactive until a second person activates it, so it could not join the
   tour yet. Without that right you see **Choose existing** and a line that says why; create the item on **Hotels** or
   **Services** and ask a second person to activate it. Only a supplier that does not exist yet needs **New supplier
   (new tab)** (or, for a new supplier with all its hotels and services, the supplier pack below).
6. For a component without a rate: **Supply › Suppliers**, open the supplier, **Import rate sheet**, **Download the
   template**, fill it, **Check**, then **Import as draft**. A second person publishes the draft contract.

### A new supplier in one file: the supplier pack

One workbook per supplier carries the supplier, its hotels and room types, its services, its rates and its contract
terms.

1. **Supply › Suppliers**, **Import supplier pack**, **Download the blank pack**. The **Read me** sheet explains every
   column; the **Lists** sheet shows the codes (categories, countries, payment basis and method, service types, units,
   meal plans).
2. Fill it:
   - **Supplier** (label and value): **Company name** and **Categories** are required. To add to a supplier already in
     Booking, put its SUP- code in **Supplier code**.
   - **Hotels & room types**: one row per room type. **Hotel code** is the supplier's own code for the hotel; the
     **Rates** sheet uses it. For a hotel already in Booking (sold by another DMC), put its HTL- code in **AA hotel
     code**: it is linked, not created. When the check says a similar hotel is close by, write why it is a different
     hotel in **Not a duplicate because**. **Supplier room name** is the supplier's own name for the room type.
   - **Services**: **Service code** is an SVC- code or your own short reference (the **Rates** sheet uses it).
     **Type**, **Title** and **Unit** are required for a new service.
   - **Rates**: one row per price. A row names a **Hotel code** and **Room type**, or a **Service code**. **Net**, or
     **Published** + **Commission %**. Empty dates take the contract's.
   - **Terms** (label and value): **Title**, **Valid from** and **Currency** (required when there are rates),
     **Cancellation tiers** (days before : fee %, for example `60:0, 30:25, 0:100`), deposit, balance or credit days,
     child %.
   - Never bank details: the import refuses any IBAN, SWIFT or account number column. Bank accounts are entered on
     the supplier's **Bank** tab.
3. **Check**. Nothing is saved. You get every problem by sheet, row and column, or a table of what **Import** will do
   for each row (**New**, **Linked**, **Already there**, **Replaced**).
4. **Import**. One step creates the supplier **pending activation**, its hotels and services (inactive until the
   supplier is activated), the room types, the DMC links with the supplier's codes, and one **draft** contract with
   its rates and terms.

Who approves what:

| Step | Who |
|---|---|
| Fill, check and import the pack | You (Contracting) |
| Activate the supplier: the hotels and services of its pack go live with it | A second person who may activate suppliers, never the person who imported |
| Publish the draft contract (and acknowledge any rate warning) | A second person who may publish contracts |
| The supplier's bank account | Entered on the **Bank** tab, approved by a second person |

Importing the same file again never duplicates anything. While the supplier is pending, the file's values replace its
data; an active supplier is not changed (the result lists what differs: edit it on its page). A hotel already in
Booking keeps its facts, and a supplier pending activation does not become its preferred DMC yet (the result says so:
set **Preferred** after the activation). A draft contract with the same **Title** and **Valid from** is replaced by the
file's rates and terms, and the person who publishes it sees the latest import (file, rows, checks); a published one is
refused: give the new terms a new **Title** or **Valid from**.

Rows whose first cell starts with EXAMPLE are skipped (every Booking import does this). A pack holds at
most **Rate sheet: most rows in one workbook** rows (**Supply › Pricing policy**) over all its sheets.

### DMC package price: one row per tour

Many DMCs quote one net price per person for a whole tour, with no hotel or service breakdown. Enter it in the
**package grid**, one workbook per DMC. The grid keys each tour on its **tour key** (most tours have no SKU).

1. **Pricing › Price setup**, click **DMC package prices** (shown to Contracting and Booking admin). Pick the DMC and
   click **Download the DMC's package grid**.
2. The file has a **Read me** sheet, a **Contract** sheet and the **Package grid** sheet:
   - **Contract**: check the **Title** and **Valid from**, add **Valid to** when the prices end, and pick the
     **Currency** from the list. Every price in the file is in that currency.
   - **Package grid**: the DMC's tours are listed already (its tours on Price setup, the tours of its packages, and the
     tours that use its services). **Tour key**, **SKU**, **Tour name** and **Price source today** are grey: read
     them, do not change them. **Price source today** says whether the tour is priced by this DMC's package, another
     DMC's package, or by hotels and services.
   - To add a tour that is not listed, copy its tour key from the **Tour list** sheet into a new row.
3. For each tour the DMC sells, fill:

   | Column | What to enter |
   |---|---|
   | **Net 1 traveller** … **Net 11+ travellers** | The net per person sharing a twin room, for a private tour of that many travellers. One column per group size set on **Supply › Pricing policy** (**Per-person price for N travellers**). Leave a column empty when the DMC gives no price for that size |
   | **Single supplement** | The extra per traveller in a single room |
   | **Child net**, **Child age min**, **Child age max** | The net per child and the ages it applies to |
   | **Valid from**, **Valid to** | Empty = the contract's dates. For a high and a low season, give the tour two rows with dates that do not overlap |
   | **Notes** | Optional |

   Leave the rows of tours the DMC does not sell empty: a row with no price is skipped.
4. Back in **DMC package prices**, pick the filled file and click **Check the grid**. Nothing is written. Problems are
   listed by row and column (for example `Package grid row 5 · Net 5-7 travellers: a number is expected`). The check
   also lists each tour's package: **Goes live when the contract is published**, and whether it replaces the tour's
   hotels and services or another DMC's package.
5. **Import as draft** creates one draft contract with the prices. Importing the same file again (same **Title** and
   **Valid from**) replaces that draft; nothing is duplicated.
6. A second person publishes the draft: **Supply › Suppliers**, the DMC, tab **Contracts**, **Publish**. The publish
   dialog lists the packages it switches on. Publishing is the only approval: the packages go live at once and their
   tours read **Priced** on Price setup right away. The person who entered the prices cannot publish them (the business
   owner may, and it is recorded as her own approval).

The same packages can still be entered row by row on the **Package** sheet of the full rate sheet.

### One tour at a time: the package price form

For one tour (a new tour, or a price change), type the price on Price setup instead of a file.

1. **Pricing › Price setup**, find the tour, click **Package price** in its row (shown to Contracting and Booking
   admin).
2. Pick the DMC. A DMC still **waiting for activation** (just added with **Quick add DMC**, below) can be priced too.
3. The drawer says where the price goes: **Saves into the draft "Package prices 2026" (USD)** when the DMC already has a
   draft of package prices, or **Creates the draft …** when it has none (then pick the **Currency**). When the DMC
   already prices this tour, the cells are filled from that draft or from the price in force.
4. Fill the same cells as one row of the grid: the net per person for each group size (empty = no price for that
   size; at least one), **Single supplement**, **Child net** with **Child age min** and **Child age max**, and
   **Valid from** / **Valid to** (empty = the draft's dates).
5. **Save draft**. A problem shows under its cell (for example under **5-7 travellers**: `a number is expected`) and
   nothing is saved. Saving again for the same tour replaces that tour's prices in the draft; the other tours of the
   draft stay.
6. A second person publishes the draft, as in step 6 above: one draft per DMC collects all the tours entered this way.

Importing a package grid with the same **Title** and **Valid from** as that draft replaces the whole draft, including
the tours entered with the form: use one or the other for a DMC's draft.

### A new DMC in five fields: Quick add DMC

**Supply › Suppliers** (or **Price setup**), **Quick add DMC**: **Company name**, **Country**, **Contact e-mail**,
**Currency** and **Payment terms** (the basis, a deposit % for a deposit and balance, and the due days). It creates the
DMC **waiting for activation** and its draft of package prices in that currency, with the payment terms on the draft.
Then enter its tours with the package price form or the grid. A second person activates the DMC (Suppliers, the DMC,
**Activate**) and then publishes the draft. The rest of the DMC's details (address, contacts by role, bank account) are
added on its page.

### Advanced: the item-by-item files

The supplier pack, the full rate sheet and the price workbook (section 4) are **Advanced**: their drawers and the first
line of their **Read me** say so. For a pilot FIT tour, use the DMC package price (grid or form) above. In these files
every code column has a dropdown (type, unit, payment basis and method, meal plan, channel, pax type, currency,
country, yes / no, status); the values come from the **Lists** sheet. A column that also accepts another spelling (a
country name, a board name, several categories) warns instead of refusing. On the **Package** sheet of the rate sheet,
**Tour key** also accepts the tour's SKU.

### Change a hotel contract in Excel

A supplier's contract goes out and comes back as the same rate sheet.

1. **Supply › Suppliers**, open the supplier (the DMC), tab **Rates**, pick the contract, click **Excel**. The file
   holds the contract, every rate (net, and **Published** + **Commission %** when the DMC gave a published price),
   the **Seasons**, the **Hotel children** prices and the **Inventory** sheet (below). A hotel is written with the
   DMC's own code for it.
2. Edit the file: a new price, a new season, an allotment. Keep the column headers.
3. **Import rate sheet**, pick the file, **Check**. Nothing is written yet. The check lists problems by sheet, row
   and column, the business warnings (half board cheaper than bed and breakfast, a season gap, a big price rise) and
   the changes against the contract you exported (added, changed, removed rates).
4. **Import as draft**. It is a new draft contract; the published one stays as it is until a second person
   publishes the new one (and acknowledges any warning).

A rate sheet holds at most the number of rows set on **Supply › Pricing policy** (section hotels, **Rate sheet: most
rows in one workbook**). A contract with more rows cannot be downloaded: split it into two contracts.

### Room inventory: allotment, free sale, on request

On the **Rates** tab, **Room and service inventory** lists what the DMC holds for AA on the contract. While the
contract is a draft, **Add term** adds one (or fill the **Inventory** sheet of the rate sheet: Hotel code, Room type
or Service code, Kind, From, To, Units, Release days, Max pax, Notes).

| Kind | What it means for an agency booking of the room |
|---|---|
| **Allotment** | The DMC keeps this many rooms a night for AA. While rooms are left and the night is more than the release days away, the agency booking is confirmed at once. Past that: on request |
| **Free sale** | AA confirms at once without asking, up to **Max pax** travellers a booking (empty = any party) |
| **On request** | Every booking is asked of the DMC on the B2B desk. Also what happens with no term at all |

- **Release days** empty = the value of **Allotment: release days when the contract gives none** on **Supply ›
  Pricing policy** (7 days to start with). It is written on the term, so a later policy change does not move it.
- Each DMC's inventory counts only for the bookings its rate prices: when two DMCs sell the same hotel, the
  cheaper (or preferred) DMC prices the room and only its allotment is used.
- Example: an allotment of 2 rooms with 7 release days. An agency asking for 2 rooms is confirmed at once; a 3rd
  room, or any room fewer than 7 days before the night, goes to the B2B desk as on request.

### Contracts ending soon: the reminder

A supplier contract holds its prices for a period (often one year). Before it ends, Booking reminds the people who
renew it, for every kind of contract (hotel, transport, guide, activity, ...):

- **Where you see it**: the dashboard tile **Contracts ending soon** under **My work** (Booking admin and Contracting),
  the **Contracts ending soon** list at the top of **Suppliers** (the tile opens it), the same list for one supplier on
  its **Contracts** tab, and **Add-ons**. Each line shows the days left, the supplier, the kind, the contract and its
  end date, and whether the reminder was **Notified** (in-app) or **E-mailed**.
- **When**: a published contract is listed once its end date is within **Contract expiring warning (days)** on
  **Supply › Pricing policy** (60 days to start with). Changing that value changes the lists at once.
- **The e-mail**: once a day (01:00 UTC) the reminder posts one notification and sends one e-mail per contract and end
  date to every active Booking staff member of the roles in **Contract expiring e-mail: staff roles** (Booking admin
  and Contracting to start with) who has an e-mail address. A custom role counts as the built-in role it was cloned
  from while it is not archived and can still read suppliers. The e-mail is in English and Vietnamese and links to the
  supplier's Contracts tab. A contract is never mailed twice for the same end date; if its end date changes, it is
  announced again. An empty role list sends no e-mail (the notification and the lists stay).
- **What to do**: agree the new rates with the supplier and enter the next contract (or import its rate sheet) before
  the end date; a second person publishes it. What an ended contract prices stops selling.

## 4. Many tours at once: the workbook

### Download and fill it

1. On **Price setup**, filter the tours you want, then **Download workbook (Advanced)** (prefilled with those tours, at
   most 300). For new tours, open **Import workbook (Advanced)** and choose **Blank workbook**.
2. Fill the sheets. Keep **Tour key**; **Title** and **Country** are for reading only. Dates are `YYYY-MM-DD`.

| Sheet | Columns | Rule |
|---|---|---|
| **Tours** | Tour key, Sellable, and the tour pack columns (below) | Sellable: `yes` or `no`; empty keeps it as it is. A sellable tour needs hotels and services, or an approved price version when it has none |
| **Components** | Tour key, Day, Hotel code + Room type, or Service code, Meal plan | One item a row. A tour listed here gets exactly these items (the rest are removed). **Meal plan** is the board of a hotel night: `RO` room only, `BB` bed and breakfast, `HB` half board, `FB` full board, `AI` all inclusive (the name works too, for example `Half board`). Empty keeps the board the night already has; a new night gets `BB`. Leave it empty on a service row |
| **Prices** | Tour key, Channel, Season, Peak, Valid from, Valid to, Pax min, Pax max, Currency, Price per person, Child price, Infant price, Single supplement, Net cost / person, Net currency | See below |
| **Departures** | Tour key, Start date, Capacity, Min to operate, Sales cutoff days, Decision days before, Auto confirm, Status | New dates only, after today; a date the tour already has is skipped. Status `scheduled` (default) or `guaranteed` |
| **Room boards** | Tour key, Day, Hotel code, Room type, Meal plan | All required. The board of one hotel night the tour already has (or gets on **Components** in the same file), without listing the whole tour on **Components** |
| **Departure meeting** | Tour key, Start date, Meeting point, Meeting time | Where and when the group meets on a departure the tour has (or gets on **Departures** in the same file). Empty keeps it as it is |

**Prices** sheet, one row per group-size band and date range:

- **Channel**: `b2b` (default) is the price per person for agencies; the agency tariff and the TripPlanner
  **From** price read only these rows. `fixed_departure` is the price of one seat on a scheduled group departure,
  worked out with the fixed-departure pricing rule. **Currency**: empty = USD; the **Check** names any currency that
  is not a selling currency.
- **Pax min** / **Pax max** (pax = travellers): the group size of the band, for example 2–2, 3–4, 11 and empty
  (empty = no upper limit). Rows of one channel and currency must not overlap in dates and group size. A hand row may
  use any group sizes; prices worked out from a cost use the **Group size bands** of **Supply › Pricing policy** (the
  workbook's first sheet names them).
- **Valid from** / **Valid to**: travel dates; the last day is included.
- **Season** is a label for people. **Peak** is still read but decides nothing: the tour's season calendar decides
  the season and the peak uplift (section 6).
- **Price per person** or **Net cost / person**: each row needs one of them.
  - **Price per person** alone is the selling price as typed.
  - **Net cost / person** is the supplier's cost per person. The draft version works out the selling price from it
    with the channel's pricing rule (the same as the **Net cost / person** cell on the tour's **Versions** tab) and
    keeps the cost, so the margin can be followed. **Net currency** is the cost's currency; empty = the row's
    **Currency**. A cost in another currency (for example `VND`) needs an approved exchange rate today, and the
    channel needs a pricing rule in force: the **Check** names the row otherwise.
  - Both on one row: the price overrides the worked-out price (a sales override, as on the form).
  - The downloaded file leaves **Net cost / person** empty: a price worked out from a cost is not exported and stays
    on the tour unless a row of the file covers the same dates and group size.
- A tour listed here gets a **draft price version** with exactly these hand prices. Prices worked out from supplier
  rates stay, unless a hand row covers the same dates and group size.

**Departures** sheet, one row per new departure date:

- **Capacity** (required): the number of seats on the departure, at most 1,000.
- **Min to operate**: the fewest sold seats the departure needs to run (at most the capacity); 0 or empty = no
  minimum. Once sold seats reach it, the daily check marks the departure guaranteed.
- **Sales cutoff days**: sales close this many days before the start date (that day included), at most 90; 0 or
  empty = sales stay open until the day before the start.
- **Decision days before**: how many days before the start the minimum is checked (empty = 21, at most 365). If
  too few seats are sold by then, the departure is flagged at risk and staff decide on the B2B desk to run it anyway
  or cancel it.
- **Auto confirm**: `yes` (or empty) = an agency booking with free seats is confirmed at once; `no` = every booking
  on this departure waits for operations to confirm it.

### The tour pack: one file per country

The same workbook is the **tour pack**: filter **Price setup** on one **Country**, **Download workbook**, and one file
carries every commercial detail of that country's tours. Fill the supplier packs first: a tour's ground handler must be
an active supplier.

**Tours** sheet, the tour pack columns (every empty cell keeps the tour as it is; a value equal to the tour's changes
nothing):

| Column | What to type |
|---|---|
| **Supplier code** | The SUP- code of the ground handler (DMC) that runs the tour. A new or changed one must be an active supplier |
| **Default channel** | `b2b`, `fixed_departure` or `b2c_tailor_made` |
| **Trip style** | A short label, at most 60 characters (for example `Small group`) |
| **Child age max** | The oldest age at the child price, 2 to 17 (empty = the Pricing policy default) |
| **Infant age max** | The oldest age at the infant price, 0 to 4, below the child age |
| **No-hotel nights** | The nights that need no hotel, separated by `;` (for example `3; 4`), or `none` to clear them. Night N is between day N and day N + 1, so a 5-day tour has nights 1 to 4. Separate with `;`, not `,`: a number cell with a comma reads as a decimal |
| **No-hotel reason** | Why those nights need no hotel (a sleeper train, a camp), 20 to 500 characters; required when the nights change |

**Room boards**: set the meal plan of one hotel night without retyping the tour's other items (the **Components**
sheet replaces the whole set of a tour it lists). Name the night by Tour key, Day, Hotel code and Room type exactly
as the tour has it; **Meal plan** takes the same codes or names as on **Components**. A night the tour does not have is
a problem (add it on **Components**). A **Components** row of the same night with another Meal plan is a problem too.

**Departure meeting**: the meeting point (a public place such as a hotel lobby or a square, never a traveller's
address, at most 300 characters) and the meeting time (`HH:MM`, 24 hours, local time). Changing it tells every agency
booked on the departure; a cancelled departure takes no meeting. You need the right to change departures (Contracting,
Sales or Booking admin); sending back an unchanged row needs nothing.

The downloaded file is prefilled with each tour's current values and the meetings of its future departures; **Room
boards** stays empty because **Components** already shows every night's board. Send it back unchanged and nothing
changes.

An old download never undoes a newer edit. The file remembers the values it was downloaded with. When someone changes
a tour detail or a meeting on its form after your download, a cell you left as it was keeps the form's newer value;
**Check** lists it under **Kept**. When you typed a new value in a cell that someone also changed on the form since,
**Check** reports a problem on that cell: download a fresh file, or make the change on the form. A file you built
yourself (the blank template) has no download values: every value that differs from the tour is a change.

Changing a night's board on **Room boards** saves the tour's whole list of hotels and services again. If that list
holds a room type, hotel or service that is no longer active, **Check** reports it on the **Room boards** row: replace
that item on **Components** first.

Who approves what in the tour pack: the hand prices of the **Prices** sheet become a draft price version that a second
person approves (section 5). The other columns (hotels and services, boards, the ground handler, channel, trip style,
age bands, no-hotel nights, departures and meetings) are saved at **Import**, as on their own forms, each with a line in
the audit log. The season calendar is not in the file: change it on the tour's **Versions** tab (section 6).

### Check, then import

1. Open **Import workbook**, pick the file under **Filled workbook (.xlsx)** (at most 2 MB) and click **Check**.
   This is the DRY RUN: nothing is written.
2. Read the result. Each problem names the sheet, the row and the column. Fix the file and **Check** again until no
   problem is left. For each tour the result shows what changes (hotels and services, prices, departures, sellable,
   and from the tour pack the changed **Details**, **Boards** and **Meetings**) and its price status **now** and
   **after**. Under the table, **Tour pack changes** shows each changed detail and meeting with its value now and
   after; a meeting change is marked because the agencies on that departure are told.
3. Click **Import**. Importing the same file again changes nothing.
4. Open each tour's **Versions** tab and submit its draft (section 5). Its new prices count only after approval.

### A CIS re-upload (T01 Merge) does not start a paid rewrite

Tour facts (name, itinerary, inclusions) live in CIS, not in the workbook. When content staff re-upload a tour sheet
in CIS and choose **Merge** in Duplicate Review, CIS only saves a **sheet draft** of the tour's facts; the tour itself
does not change. When a person publishes that draft (a second person when the two-person publish switch is on), CIS
writes the facts and marks the written texts that came from the old facts as "source changed" for review. That mark
costs nothing: no AI model is called and no writer run starts by itself. A rewrite happens only when staff start one on
purpose (a rerun or wave in CIS). Booking prices and components are not touched by a CIS merge.

## 5. Price versions: submit and approve

Every price change is a new **version**; nothing is overwritten or deleted.

1. On **Price setup**, open the tour's **Price versions** link (or the tour, tab **Versions**).
2. A workbook import already made the draft. To change prices by hand: **New draft from the prices in force**, edit
   the rows and the travel window, **Save draft**.
3. Type the **Reason for the change** (required, at most 300 characters) and click **Submit for approval**.
4. The second person finds it on **My work**, tile **Price versions to approve** (it opens Price setup with the
   list of versions waiting for them), opens the tour's tab and reads **Changes against the prices in force**: each row before and
   after, large changes highlighted, rows below the lowest margin allowed flagged, and the price rows that end with
   this version. **What it touches** counts
   open quotes, departures and agency price rows in those dates.
5. The second person clicks **Approve** (or **Reject** with a reason). The version is **Published** and the tour's
   prices are updated.

What changes after approval:

- New quotes, the agency tariff and the suggested retail price use the new prices for the travel dates the version
  covers. Future departures in those dates take them.
- An open quote keeps its price until it expires; a re-quote after that uses the new version. A confirmed booking
  never changes price.
- **Withdraw** stops a version for anything new; the dialog shows which older version prices those dates again and
  which dates can no longer be quoted. A published version is withdrawn by a second person.

Quote validity, the group size quoted on request, the group size bands of computed prices and other business rules
are on **Supply › Pricing policy**. Their
changes also need a second person; see the [Booking admin runbook](booking-admin-runbook.md).

## 6. Season calendars and holiday events

Each destination has a season calendar; a tour uses the calendar of its first day's destination. Until a calendar
has an approved range or another default season (**Season of the other dates** set to something other than Low),
quotes and the agency tariff treat every date as low season and existing prices keep their old peak flags: no price
moves.

1. Open **Supply › Seasons** and open the calendar.
2. **Add a range**: **Kind** (**Season** or **Stop-sale**), **Season** (Low, High, Peak, Festive), **First day**,
   **Last day**, a **Reason**, then **Propose**. A festive range can **Follow a holiday event** instead of fixed
   dates (event country, event code, days before and after).
3. A second person clicks **Approve**. **Season of the other dates** sets the season of every date no range covers
   (**Ask to change**, then approval).
4. Holiday dates are data: **Supply › Holiday events**, **New holiday event** for each country and year (for example
   the Lunar New Year), approved by a second person.

Peak and festive dates take the peak uplift of the pricing rule. A festive date also shortens the quote validity. A
stop-sale range puts the tour on request on those dates; it never changes the price. To give a tour another
calendar, use **Season calendar** on its **Versions** tab: the change waits for a second person.

## 7. Provisional price from the CIS reference

For a tour with no supplier price yet you may show the CIS reference price as a **provisional** retail price.

1. On **Price setup**, select the tours and click **Show CIS price as provisional**.
2. The workbench marks them **Provisional: no supplier price yet**. **Clear provisional price** removes it.

A provisional price is never a contract price. It is never quoted to an agency and never appears in the agency
tariff or on TripPlanner: they use supplier and hand prices only. A tour is skipped when CIS has no reference
amount, when it already has a supplier price, or when staff typed a price hint by hand.

The **Pricing policy** switch **Quote provisional CIS prices** (off by default) is stored only and does not change
this yet: a provisional price stays display-only.

## 8. CIS reference prices

The reference price is the price the source sheet names for a tour: amount, currency and basis. Booking staff
compare it with the computed price. It is never a selling price.

Open CIS admin › **AA Catalogue › Reference prices**. Statuses: **No price**, **Suggested** (CIS read a price in the
text), **Not reviewed**, **Needs review** (doubts, or the source text changed), **Confirmed**.

- **One tour**: type the **Amount**, pick the **Currency** and the **Basis** (**Per person**, **Per group**, **From
  (per person)**), an optional note without personal data, then **Save**. **Accept** confirms a suggestion as it is.
- **Many tours on screen**: **Read source texts** (a DRY RUN), then **Save these suggestions**. Filter **Not
  reviewed**, select the rows and click **Accept N selected**.
- **Excel**: **Export Excel** (follows the filter), fill Amount, Currency, Basis and keep **Key**. Type `yes` in
  **Confirm** to confirm a price as it is. **Import Excel**, **Check the file (DRY RUN)**, fix every error line, then
  **Apply import**. A file with one error saves nothing.

A **Per group** price gives Booking no per-person amount, so it cannot become a provisional price.

## 9. Check that a tour is on sale

1. **Price setup**: the tour's next step is **Sellable**, its status **Priced** (or **Priced by hand**, for a
   tour quoted from its approved price version), and **Sellable** is ticked.
   The **Status** and **Can operate** filters of Price setup list every tour in the same state.
2. **Agency tariff**: **Supply › Agency tiers**, tab **Agencies**, **View tariff** on an agency. The tour is listed
   with its price per season and group size. A sellable tour that a quote cannot price is listed apart with the reason.
3. **TripPlanner**: the tour page shows **From $X**, the lowest suggested retail price per person for 2 travellers
   among the agency prices still valid. A provisional price never shows there.

## 10. When something looks wrong

| You see | Then |
|---|---|
| **Check** lists problems | Fix each named sheet, row and column in the file and check again; nothing was written |
| **Check** says a cell changed on the form after the file was downloaded | Someone saved a newer value on the tour or departure form: download a fresh file and type your change there, or make it on the form |
| A tour stays on **Load supplier rates** | A rate sheet is still a draft, or a rate does not cover the coming year: ask a second person to publish it |
| The approve button is missing | You made this version: a second person approves it |
| **No approved agency pricing rule is in force** banner | No tour prices from supplier rates; propose a rule on **Pricing rules & FX**; a second person with Contracting or Booking admin approves it |
| A page refuses a change | Your role does not include it; ask the platform owner |
| **Import supplier pack** refuses a column about bank details | Bank details (IBAN, SWIFT, account number) are never imported: delete the column and enter them on the supplier's **Bank** tab |
| The supplier pack says the contract is published | New terms are a new contract: change **Title** or **Valid from** on the **Terms** sheet |
| A room the DMC holds in allotment shows on request | The night is inside the release days, the allotment is used up, or another DMC priced the room (only its own inventory counts) |
| **Excel** says the contract has too many rows | Split the contract, or raise **Rate sheet: most rows in one workbook** on **Supply › Pricing policy** |
| A contract ending soon was not e-mailed to you | Your role (or, for a custom role, the role it was cloned from) is not in **Contract expiring e-mail: staff roles**, your custom role cannot read suppliers, your staff account has no e-mail address, or you got the role after it was mailed; the list on **Suppliers** still shows it |

During the dev phase the tech lead is the engineer on duty: a Jira issue for normal problems, a direct message when
urgent. Give the page address, the tour key, the time and a screenshot.

## Sources (for maintainers)

Read from AA-Booking `main` on 2026-11-13: `frontend/ui/local/nav.tsx`, the `(staff)/pricing` pages and their
`messages.ts` (workbench, versions, seasons), `suppliers/_parts/RateSheetDrawer.tsx`,
`backend/app/catalog/price_import.py` (workbook columns, checks and the Read me lines), `CONTEXT.md` ("Tour price
chain", "Agency price tiers"), `docs/implementation-notes/AA-1091*.md`; AA-CIS-App `frontend/lib/adminIa.ts`,
`frontend/app/admin/reference-prices/messages.ts`, `frontend/app/admin/platform/staff/messages.ts`,
`docs/implementation-notes/AA-1091-cis.md`. AA-1153 part 2 (S290): `suppliers/_parts/InventoryTerms.tsx`,
`backend/app/supply/rate_sheet_export.py`, `rate_sheet_inventory.py`, `availability.py`, `CONTEXT.md` ("Hotel contracts
through DMCs"). AA-1177 (S290): `suppliers/_parts/ExpiringContracts.tsx`, `backend/app/supply/contract_expiry_mail.py`,
`CONTEXT.md` ("Add-on offers", contract expiry e-mail). AA-1187 step 2 (S297): `suppliers/_parts/SupplierPackDrawer.tsx`,
`backend/app/suppliers/pack_sheet.py`, `pack_template.py` (Read me lines), `pack_import.py`, `CONTEXT.md` ("Supplier
pack"). AA-1187 step 3 (S298): `backend/app/catalog/price_import_pack.py` (tour pack columns, sheets, checks and Read
me lines), `price_import_cells.py`, `pricing/workbench/_parts/ImportDrawer.tsx`; the T01 Merge answer from AA-CIS-App
`api/routers/admin_pipeline/uploads.py` (`_decide_merge`), `fact_drafts.py` (`publish_fact_draft`) and
`services/quality/source_fanout.py`. AA-1379 / AA-1380 (S307): `backend/app/supply/rate_sheet_grid.py`,
`package_grid_export.py` (Read me lines), `package_grid.py`, `backend/app/catalog/package_rates.py`
(`publish_contract`), `pricing/workbench/_parts/PackageGridDrawer.tsx`, `CONTEXT.md` ("DMC package rate"). AA-1381 /
AA-1382 (S307): `backend/app/supply/package_price.py`, `backend/app/suppliers/quick_add.py`,
`backend/app/supply/template_lists.py` (the dropdown columns), `workbook_lists.py` (the Read me line),
`pricing/workbench/_parts/PackagePriceDrawer.tsx`, `suppliers/_parts/QuickAddDmcDrawer.tsx`.
Since AA-1353 (S313) those `CONTEXT.md` sections are on AA-Booking `docs/context/pricing.md` ("Tour price chain",
"Agency price tiers", "DMC package rate") and `docs/context/supply-model.md` ("Hotel contracts through DMCs", "Add-on
offers", "Supplier pack").
Decisions: root ADR 0005, 0005b and 0019. Keep
[booking-price-setup.vi.md](booking-price-setup.vi.md) in step with this page.
