# Travel B2B market: UX benchmark for DMC back offices, agent portals and trip planners

S300 UI/UX advisory, research lane `travel-b2b-market`, 01/12/2026. Read-only. Public material only (product pages,
help centres, vendor news, research summaries); no demo logins. Vendor pages are marketing: they say what a product
offers, not how well it works. All sources accessed 01/12/2026.

Repo background read first: `docs/research/2026-11-05-asian-trails-b2b-benchmark/README.md` (supersedes the
15/10 first look). It already maps Asian Trails eConnect and Lemax against AA-Booking R4. This note does not repeat it;
it adds the UX patterns behind those products and their peers.

## 1. What each product shows publicly

| Product | Kind | UX patterns worth noting | Source |
|---|---|---|---|
| Tourplan | DMC back office | B2B website for "online quoting and booking, tariff viewing and Excel download", a "brochure-style media library"; quotes with "add-ons, variations, and pricing for different group passenger numbers"; quote converts to booking; itinerary recalculates on change; "unlimited, fully user-defined templates" for supplier/agent/client documents | https://www.tourplan.com/products/ |
| Lemax | DMC back office | One quote with "multiple product offerings at once"; prices, supplements and offers "calculated automatically"; commission rules per market; agents see purchase and payment history; filters for "unpaid reservations"; assigned vs unassigned bookings per employee; automatic follow-up mails "until a customer replies" | https://lemax.net/sales/ |
| Lemax | Operations | "centralized overview of all booked services" to "quickly identify unconfirmed reservations"; supplier YES/NO confirm links; overview of "reservations with no drivers and guides assigned"; per-booking email history | https://lemax.net/operations/ |
| Asian Trails eConnect | Agent portal | Real-time rates and availability; "compares prices from multiple contracting models"; special and last-minute offers. Search screens are behind a login | https://www.asiantrails.travel/econnect/ |
| Bókun | Tour operator + marketplace | Price catalogue: "different prices across different channels", exclusive prices per OTA/reseller, layered seasonal schedules, guest-based prices, early-bird rules | https://www.bokun.io/sell/pricing-tools |
| Bókun Marketplace | Supplier-reseller | Resellers filter operators by country, rating, experience type; agree commission and payment terms; reseller access can be switched off at any time | https://www.bokun.io/grow/marketplace |
| Rezdy | Tour operator + agents | Agent portal to "book for customers"; agents customise product range and site look; track bookings and commissions with reports "by source, order, product, and date"; live availability | https://www.rezdy.com/resellers/ |
| FareHarbor | Tour operator | Daily Manifest is the operator hub: check-in with custom status names and colours, reorderable, print keeps filters; daily manifest link sent only on days with bookings; offline QR scanning in the mobile app | https://fareharbor.com/blog/smarter-scheduling-better-service-optimize-your-manifest-in-minutes , https://apps.apple.com/app/id1053611279 |
| TourRadar operator dashboard | Marketplace supplier side | Departures added from a calendar, several dates or whole months at once; seats and guide languages per departure; gross price per room type; select-all checkbox for bulk edit; one "Booking Conversation Page" per booking | https://help.tourradar.com/en/operators/how-to-add-edit-tour-pricing-and-availability , https://help.tourradar.com/en/operators/enquiries-bookings |
| Viator (supplier side) | Booking status | Three confirmation types: instant, instant-then-manual (after a cut-off), manual ("on request"); pending bookings must be accepted/rejected in a time window; customer charged only after confirmation | https://helpdesk.bokun.io/docs/otas-online-travel-agencies/viator/changing-products-in-viator-and-bokun-from-on-request-to-instant-confirmation , https://partnerresources.viator.com/travel-commerce/merchant/cancellation-policies/ |
| GetYourGuide supplier portal | Content + ops | One product-details view with photos, description and itinerary in one place; day-by-day multi-day itineraries; "Pickup Planner" that flags pickups needing attention; commission per ticket type on the bookings page; bulk cancellations with automatic traveller notice; traveller cards redesigned to surface "reviews, badges, and key info" | https://www.getyourguide.supply/fall2025 |
| Wetu | Itinerary builder (DMC/operator) | Six ordered steps: details, accommodation, Route Builder (map updates while building), Planner with one tab per day, Review (blue ticks for completed fields), outputs; many outputs from one source (web themes, map itinerary, Word/PDF, offline TravelKey app, vouchers, rack pricing sheet) | https://knowledge.wetu.com/how-do-i-build-a-basic-itinerary-using-the-itinerary-builder , https://knowledge.wetu.com/what-output-options-does-wetu-give-me-for-my-itineraries |
| Wetu content | Content library | 250k+ curated images and descriptions; suppliers maintain their own profiles; operator overrides do not follow later supplier updates | https://wetu.helpscoutdocs.com/article/590-suppliers-how-to-customise-activity-or-point-of-interest-information , https://wetu.helpscoutdocs.com/article/147-hybrid-content-customising-your-destination-content |
| Travefy | Agent itinerary + proposal | Drag-and-drop builder, reusable templates, branded per-client landing pages, own domain; drag items from a Library or "+" to add to the current day; traveller app with offline mode | https://www.travefy.com/ , https://intercom.help/travefy/en/articles/5640598-moving-events-from-day-to-day-drag-and-drop , https://intercom.help/travefy/en/articles/1589772-from-library-to-itinerary |
| Safari Portal | Itinerary builder (advisors, DMCs) | Three builder modes (narrative Classic, day-by-day Calendar, Lookbooks for inspiration); quote on a "costs" page of the proposal; users complain that flights/transfers cannot go into the first quote | https://www.capterra.com/p/10011413/Safari-Portal/reviews/ , https://hostagencyreviews.com/travel-agency-software/safari-portal |
| Airbnb | Consumer | Total price incl. fees shown by default worldwide; map auto-refresh while browsing; fullscreen map on desktop | https://news.airbnb.com/total-price-display-is-now-standard-globally , https://news.airbnb.com/2022-summer-release/ |

## 2. Research findings that apply to tour pages and map-first planners

- **Split view beats separate map/list.** 70 % of OTA/hotel sites defaulted to a list without map; 65 % of their users
  never used the map; 95 % engaged the map in Hilton's split view; 75 % of Expedia users who zoomed the map then went
  back to the list got a list that ignored the zoom. Zooming the map should narrow the list. Use horizontal filter bars,
  no overlays that hide sort. https://baymard.com/blog/accommodations-split-view
- **Tour lists need price and a photo on every card.** Tour detail pages should show duration and start time, meeting
  point (with map; 57 % of sites miss it), requirements, full description, cancellation policy (up to 83 % of sites
  lack full info). Offer 5-10 industry filters (duration, family friendly, lunch included, difficulty; 40 % of sites
  don't). Link ratings to their source. https://baymard.com/blog/travel-site-ux-best-practices
- **Mobile filters**: a tray over the results, results and result count still visible, text labels not icons.
  https://www.nngroup.com/articles/mobile-faceted-search/ . Show applied filters as removable chips above results.
  https://baymard.com/blog/how-to-design-applied-filters
- **Data tables in back offices** serve four tasks: find, compare, view/edit one row, act on many. Human-readable first
  column, frozen header, visible "filters active" state, column hide/reorder, side panel for row detail instead of
  modals, checkbox + bulk bar for batch actions. https://www.nngroup.com/articles/data-tables/
- **Status indicators** sit next to the item they describe, change only on conditions, and are used sparingly.
  https://www.nngroup.com/articles/indicators-validations-notifications/
- **Meeting-point photo** with a landmark lowers no-shows (GetYourGuide supplier guidance, via search summary; the
  original help page was not opened, treat as indicative). https://www.getyourguide.supply/connectivity/partners-faqs

## 3. Patterns by area: copy / avoid

### Search and filter of tours
- Copy: cards with photo, duration, "from" price, rating, policy badge (free cancellation / instant confirm)
  [Baymard best practices; GYG fall 2025]. Domain filters: country, duration, travel style, difficulty, private/group,
  confirmation type. Applied-filter chips. Bókun lets resellers filter suppliers by country, rating, type
  (https://www.bokun.io/grow/marketplace).
- Avoid: lists without price (users must open every tour); a filter sidebar that squeezes a map
  (https://baymard.com/blog/accommodations-split-view).

### Itinerary / day-by-day builder
- Copy: one ordered flow with a completion state per step (Wetu blue ticks); a map that redraws while the route is
  built; one tab or column per day; a reusable content library with drag-in or "+ add to this day"
  (Wetu, Travefy links above). Templates for recurring trips (Lemax, Travefy).
- Copy: build once, output many (web link, map view, PDF, offline mobile) from the same itinerary source (Wetu outputs).
- Avoid: library edits that silently do or do not propagate; Wetu documents that overrides stop following supplier
  updates, so show "source changed" indicators. Avoid builder modes that cannot hold all line types in the first quote
  (Safari Portal review complaint).

### Pricing and quote screens
- Copy: multiple options in one quote (Lemax); add-ons and per-group-size prices (Tourplan); automatic recalculation on
  change (Tourplan); tariff view with Excel download for agents (Tourplan); per-channel/per-partner price catalogues
  (Bókun); commission or net shown next to each line (GYG commission per ticket type).
- Copy: total price up front, fees included, with a breakdown before confirm (Airbnb).
- Avoid: hidden totals that appear only at checkout; prices without the cancellation terms beside them (Baymard).

### Booking status flows
- Copy: explicit confirmation type per product (instant / on request / instant until cut-off) and a visible time box
  for pending requests (Viator via Bókun help). A "needs action" overview of unconfirmed reservations and of bookings
  without guide/driver (Lemax operations). Daily manifest as the operator home, with check-in statuses (FareHarbor).
  One conversation thread per booking (TourRadar; Lemax email history).
- Avoid: status only as colour; statuses that do not say who must act next.

### Supplier management
- Copy: YES/NO confirm links for suppliers instead of supplier logins (Lemax operations); suppliers own their content
  where they have one (Wetu); bulk departure creation from a calendar and select-all bulk edit (TourRadar).
- Avoid: building a full supplier extranet before volume needs it (repo benchmark already says "not to copy now").

### Content and media library
- Copy: brochure-style media library for agents (Tourplan); large curated image library reused across itineraries
  (Wetu 250k+); one product-details view with photos, text, itinerary together (GYG).
- Avoid: copies of content that drift from the source without a visible marker (Wetu override behaviour).

### Map + list layouts
- Copy: split view on desktop, list narrows with the map, map auto-refresh (Baymard; Airbnb 2021/2022). Day-by-day
  route lines and pins on the itinerary map (Wetu Map Itinerary).
- Avoid: separate map mode that loses the list state or breaks Back (Baymard: Expedia, IHG).

### Mobile use
- Copy: operator tasks on the phone (manifest, check-in, offline QR scan, call/message guest: FareHarbor app);
  traveller itinerary offline (Wetu TravelKey, Travefy). Filter tray over results (NN/g).
- Avoid: desktop-only builders for field staff; drag-and-drop as the only way to reorder (offer "+ add"/move menus;
  Travefy offers both).

## 4. Fit with AA standing rules

- Per-partner prices and tier tables (Bókun, Lemax) fit AA-1030 tiers; show them only to the agency that owns them.
- "Tenants see content only": agent portals show net/commission and status, never internal quality scores.
- USD only: per-channel currency features (Lemax, Rezdy) are not to copy.
- Thresholds (pending windows, hold hours, cut-offs) should be admin-editable values, as Viator makes the cut-off a
  supplier choice.
- Patterns above (filter chips, status badge, side-panel row detail, bulk bar, split map) belong in the shared UI kit
  once (ADR 0016), not per page.
