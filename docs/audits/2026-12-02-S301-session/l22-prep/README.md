# S301 lane l22-prep: the business owner's remaining items, prepared to a click (rows #11, #14, #18)

Session S301, 2 December 2026. Sources: the sheet "open asks to the business owner" (rows #11, #14, #18) and the
plan `.tmp-session/S301/sheet22/done-plan.md`. Everything below was read on Dev through the read-only E2E staff
sessions (CIS admin, Booking) and the Jira ticket of the price system (read only). No business decision was taken:
each item ends with the one click or answer that is the business owner's.

Files here:

| File | What |
|---|---|
| `candidate-priority-tours.xlsx` | 15 candidate tours for the business owner to tick (sheet "Shortlist", column "Pick?") |
| `build_shortlist.py` | How the list was made (criteria in the docstring); rebuilds the file from the Dev reads |

Kept out of git (scratch `.tmp-session/S301/l22-prep/`, lean repo and business prices): the filled price workbook
`out/pr31-example-prices-bhutan-honeymoon.xlsx`, the import script `imp2.cjs`, the photo script
`scripts/ph_assign_destinations.py` and the raw reads (`out/*.json`).

## Row #11: test import of the business owner's example prices, and the tour shortlist

### What her price sheet is

The price ticket holds her example as text in its description, not as a file: valid 20 January to 31 March 2027,
price per person in a double room, 2 guests 2,190 USD, 4 guests 1,770 USD, 5 to 7 guests 1,745 USD, 8 guests
1,550 USD. The only file on the ticket is the blank intake workbook AA sent on 1 December (844 tours, nothing filled
in yet). The example names no tour.

### What was prepared

- A filled price setup workbook built from the Booking template itself (`app.catalog.price_import.template`,
  AA-Booking main): sheet Prices only, 4 rows for one tour, channel b2b, USD, the dates above; the 8-guest price is put
  in the 8-10 band (her own band list on the ticket is 1, 2, 4, 5-7, 8-10). No Components, Departures or Sellable
  rows, so an import can only create a **draft** price version. The importer's own parser reads it (1 tour key, no
  departure). Test tour: "Bhutan Honeymoon: Thimphu, Punakha and Paro — 7 Days" (on the shortlist; its source page
  says "from 2,100 USD per person", the closest to her figures). The tour is a test target only: the ticket does not
  say which tour the prices belong to.
- Season label in the version: "Example prices from the business owner (20 Jan-31 Mar 2027), Dev test".

### What is blocked, and the one step that unblocks it

The DRY RUN and the draft import were **not run**. The only Dev identity an agent may import with is the E2E pricing
maker, and Booking refuses its sign-in (`/login?reason=forbidden`): its Booking group was removed at the S290
clean-up, as planned. Two ways forward, either is enough:

1. Tech lead, 1 minute: CIS admin › Platform › Staff › the E2E customer-success row › preset "Pricing team" › Apply.
   Then the orchestrator runs `node .tmp-session/S301/l22-prep/imp2.cjs dry` (Check only, writes nothing), reads the
   preview, then `node .tmp-session/S301/l22-prep/imp2.cjs apply` (draft version only; never Submit, Approve or
   Sellable), and removes the preset again.
2. Or the tech lead imports by hand: Booking › Pricing › Price setup › "Import workbook" › choose the filled file ›
   "Check" (nothing is written) › "Import". The result is a draft version on the tour's Versions tab.

### Will the tour be quotable after approval? (read from AA-Booking main, not yet tried live)

Yes, for some group sizes, after three clicks by AA staff:

1. The maker clicks **Submit** on the draft (tour › Versions tab, with a reason).
2. A **second person** with price approval clicks **Approve** on it (the maker cannot approve their own version; the
   business owner can approve her own only when the self-approval switch of the pricing policy is on).
3. Someone switches the tour on for agencies: Catalog › Trip plans › the tour › Commercial › tick **Sellable** › Save.
   Approval alone does not open the tour.

Then, for service dates from 20 January to 31 March 2027 only, an agency gets a quote for 2, 4, 5-7 and 8 guests
(the price is the row's price per person; a tour without components is priced from its approved version). Gaps:

- 1 or 3 guests: no price row, so the quote is refused ("price not published"). She gave no 1- or 3-guest price.
- 9 guests and more: quoted on request by staff (the on-request threshold is 9).
- Single supplement, child and infant prices: none given, so an odd party gets no single supplement and children pay
  the adult price unless the b2b rule's child percentage applies.
- Net cost: the workbook takes sell prices only, so the margin is not tracked (net 0). If her figures are supplier
  costs, they go in through the Versions tab's "Net cost / person" field instead.

### Tour shortlist for her to tick

`candidate-priority-tours.xlsx`: 15 tours (China 5, Bhutan 7, South Korea 3). Criteria: in the live catalogue, at
least one photo, a plausible USD reference price on the source page, no price yet, not held for content review; 5-12
days first, then most photos. Taiwan and Mongolia have photos but no usable USD reference (Taiwan pages quote TWD),
so none qualified. The countries without tour photos (India, Sri Lanka, Nepal, Japan, Laos, Thailand, Pakistan,
Philippines) are left out of the list, not out of the catalogue. Her part: "Pick?" = Yes, then the prices of those
tours in the intake workbook.

## Row #18: Philippines photo folder, 113 photos, 0 tours matched

**Cause: not a mapping bug.** The 18 Drive folders under the Philippines photo folder are half-day and day
**excursions** with their supplier's codes ("GB-01 MANILA and SUBURBS - 4 hours", "GBC-01 CEBU HERITAGE TOUR - 4
hours", "GB-15 VILLA ESCUDERO" ...). The catalogue's 46 Philippines tours are all multi-day circuits ("Tropical Jewels",
"Palawan Odyssey", "Luzon's Heritage" ...). The photo sync matches a folder to a tour by its title
(`services/photos/match.py` `match_tour`, after stripping the code and the duration): no folder names a catalogue
tour, so 0 of 113 photos got a tour, and with no tour no place is matched either (by design since S257, a photo is
matched only against the places of its own tour). So no Philippines tour has a photo today: 0 of 46.

**What the existing tools can do (prepared, DRY RUN first):** give a photo the place its file name names exactly, the
same write as the Photos page "assign destination" (place set by a person, tour left empty, so a later tour folder
still matches). The CIS matching rules, run against the 449 Philippines places, find:

- 18 photos whose file name is exactly a place name (rule "exact", place name at the start of the label) on 11
  places: Fort Santiago, Manila, Casa Manila, San Agustin Church, Intramuros, Makati, Tagaytay, Basilica Minore del
  Santo Niño, Cebu Taoist Temple, Magellan's Cross, Mactan Island. These are in the script
  `scripts/ph_assign_destinations.py` (DRY RUN by default, prints a fingerprint; APPLY=1 PIN=<fingerprint> writes;
  PII guard: OK). After it, the cover fallback (tour photo, else a photo of the tour's main place, a nearby place or
  its country) can give Philippines tours a cover.
- 57 more photos only partly name a place ("Pagsanjan Falls Adventure", "Villa Escudero Plantations and Resor",
  "Mactan Island Cultural Tour", "Manila Ocean Park" -> Manila ...): proposals for a reviewer on the Photos page,
  not written by the script (a city-wide match like "Manila American Cemetery" -> Manila needs a person).
- 37 photos name no known place (Rizal Park, Corregidor Island, Binondo, Malacañang Palace are not in the place list).

| Drive folder (day excursion) | Photos | Applied by the script (exact name) | Proposed for a reviewer | No place found |
|---|---|---|---|---|
| GB-01 MANILA and SUBURBS - 4 hours | 4 | Fort Santiago (1), Manila (1) | Manila or Makati (1) | 1 |
| GB–02 MANILA HERITAGE - 5 hours | 6 | Casa Manila (3), Fort Santiago (2) | - | 1 |
| GB-03 MAKATI SKYLINE - 5 hours | 4 | - | Manila (2) | 2 |
| GB-04 MANILA OCEAN PARK Plus INTRAMUROS - 5 hours | 10 | Fort Santiago (2), San Agustin Church (1) | Casa Manila (3), Manila (2), San Agustin Church (1) | 1 |
| GB-05 HOP ON HOP OFF | 9 | Intramuros (1) | Manila (2) | 6 |
| GB-06 PASIG RIVER CRUISE | 8 | Makati (1) | Manila (2), Pasig River (2) | 3 |
| GB-08 SHOPPING GALORE - 6 hours | 8 | - | Manila (3), Pasig River (2), Pasig (1) | 2 |
| GB-09 BINONDO FOOD TRIP - 5 hours | 6 | - | Manila (2) | 4 |
| GB-10 INTRAMUROS WALKING TOUR - 5 hours | 4 | - | Fort Santiago (1), Manila (1) | 2 |
| GB-11 CORREGIDOR ISLAND - 5 hours | 5 | Manila (1) | Manila (1) | 3 |
| GB-12 CULTURENTERTAINMENT - 4 hours | 5 | - | - | 5 |
| GB-13 TAGAYTAY | 7 | Tagaytay (1) | Tagaytay or Taal Volcano (1), Tagaytay (1), unclear (1) | 3 |
| GB-14 PAGSANJAN - 8 hours | 5 | - | Pagsanjan Falls (5) | 0 |
| GB-15 VILLA ESCUDERO | 4 | - | Villa Escudero (4) | 0 |
| GB-16 HIDDEN VALLEY | 3 | - | Alaminos (1) | 2 |
| GBC-01 CEBU HERITAGE TOUR - 4 hours | 7 | Basilica Minore del Santo Niño (1), Cebu Taoist Temple (1), Magellan's Cross (1) | Cebu City (3) | 1 |
| GBC–02 MACTAN ISLAND - 3 hours | 4 | - | Mactan Island (2), Mactan (2) | 0 |
| GBC-03 TWIN CITY TOUR | 14 | Mactan Island (1) | Mactan Island (5), Cebu (3), Casa Gorordo (2), Casa Gorordo Museum (1), Cebu or Mactan Island (1) | 1 |

**Matched count:** tours matched stays 0 of 46 after the fix, because no folder is a catalogue tour; places matched
goes from 0 to 18 photos on 11 places once the script runs (up to 75 photos if a reviewer accepts the proposals). No
code change: matching the excursion folders to multi-day tours would be a guess, and matching photos without a tour
against every place of the country was turned down in the S257 review. The lasting fix is a data one: photo folders
named after the catalogue tours (the business owner's part of #18: who sends the folders for the 7 countries).

## Row #14: blanks left in the pilot invitation letter v0.1

Source: the letter draft v0.1 of 27 November 2026 (ISMS pilot letter, private, kept outside the repo). It has 24
"[●]" blanks plus 7 bracketed choices. Grouped by who can fill them:

| # | Clause | Blank | Filled by | From the system / docs today |
|---|---|---|---|---|
| 1 | Header, 1, signature | AA contracting entity: name, address, company number | business owner (row #3) | No. The website legal pages shipped today say "legal entity being confirmed" |
| 2 | Header, "Dear", signature | Agency legal name, address, number, contact person, signatory | business owner (pilot agency choice) | No. Only the synthetic rehearsal agency exists |
| 3 | Date, signatures | Letter date, signing dates | at signature | - |
| 4 | 2.2 | Trip Planner included or not | business owner | Partly: Trip Planner is a separate product (49 / 99 USD a month, price list); proposal "not included" |
| 5 | 2.3 | AI features on or off at the start | the agency (Portal switch) | Yes: the agency owner sets it in the Portal; the letter can say "as set by the Agency's owner" |
| 6 | 2.3 | Monthly AI allowance in USD | business owner | Yes: plan allowance in the CIS plans settings: Starter 15, Growth 40, Business 80 USD a month (+10 / +25 with Trip Planner); recommended Growth = 40 (S300 decision page; re-read from CIS › Tenants › Plans & add-ons when filling) |
| 7 | 2.4 | Free or a fee | business owner | Partly: company decision S295 (no payment before counsel's review) gives "free of charge" |
| 8 | 3.2 | Confirm recovery targets (15 min / 24 h, 4 h) | business owner | Yes: the numbers are already written in the draft (from the pilot go-live checklist v0.2); only her confirmation is missing |
| 9 | 3.2 | Agency business hours for batch jobs | the agency | No: the agency's own working hours (asked at onboarding) |
| 10 | 3.2 | Support e-mail, reply time [1] business day | business owner | Partly: the public contact address on the price list is the info@ mailbox; no separate support address exists |
| 11 | 5.3 | Breach notice [24] hours | counsel | Yes: DPA v0.5 clause 8 proposes 24 hours (counsel point C5) |
| 12 | 7.2 | Two-step sign-in for owner and administrators | - | Yes: the Portal requires it (Partner CONTEXT: sign-in with required MFA); fill "which the Portal requires" |
| 13 | 7.2 | Address for suspected misuse | business owner | Partly: same mailbox as 10 unless a security address is created |
| 14 | 9.1 | Confidentiality period [2] years | counsel | No |
| 15 | 10.2 | Liability cap; DPA breach cap | counsel + business owner | No |
| 16 | 11.1 | Exit windows [90] CRM / [30] others | business owner (counsel C7) | Yes: DPA v0.5 clause 11 and the offboarding schedule decided 13/11/2026 (row #15 takes the brackets off) |
| 17 | 11.2 | Early-end notice days | business owner / counsel | No |
| 18 | 13 | Governing law; courts or arbitration | counsel + business owner | No (depends on the entity, row #3) |

So the system and the repo can fill 6 items now (5, 6, 8, 11, 12, 16) and part of 4 more (4, 7, 10, 13); the rest
waits for the entity (#3), the pilot agency (#14), the business owner's commercial choices and counsel. The letter
stays unsigned until the entity exists (decision page, section "pilot").
