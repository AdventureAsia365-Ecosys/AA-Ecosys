# Page audit: commercial site, batch D (agency prospect)

S300 full UI/UX audit, page-by-page lane, batch D of the public sites inventory
([../inventory/public-sites.md](../inventory/public-sites.md) "Batch D"). Host <https://partners.lumiguides.it.com>,
code `apps/AA-Website` at `6ec225d`. Read-only: no form exists on the site; the product demos are local scripts
(the walk saw **0 requests to any other origin** across all runs, results JSON key `external-requests`), the copy
buttons only wrote to the local clipboard, and no `mailto:` link was followed.

- How: headless Chromium (Playwright 1.59.1 from `tools/uat`), 1440x900 light for every unit, 390x844 touch light for
  every unit, 1440x900 dark (`prefers-color-scheme: dark`) for Products and Pricing, a separate
  `prefers-reduced-motion: reduce` run. The edge CSP (`script-src 'self'`) refuses an injected script, so the axe runs
  used a context with `bypassCSP` (page behaviour unchanged; 0 console errors in all runs). axe-core 4.x injected,
  tags WCAG 2.0/2.1 A+AA, 2.2 AA, best practice, **scoped per section** (`include` = the section, plus the header for
  D1 and the footer for D6) and once on the whole page.
- Raw results (axe per section, text-size histogram, small targets, headings): [public-sites (AA-TripPlanner-Web +
  AA-Website)--d-commercial-site-partners-lumiguides-it-com-agency-prospect-.axe.json](public-sites%20(AA-TripPlanner-Web%20+%20AA-Website)--d-commercial-site-partners-lumiguides-it-com-agency-prospect-.axe.json).
- Screenshots (WebP, compressed): `../shots/site/d<unit>-*.webp` (paths below are relative to this folder).

Builds on, and does not repeat: the first pass [../../audit/tripplanner-and-site.md](../../audit/tripplanner-and-site.md)
(F10 literal font sizes, F11 cut-off section bar, F12 no tier comparison, F14 no Open Graph, F15 decorative pill
contrast) and the journey [../journeys/traveller.md](../journeys/traveller.md) §2 (S1 estimate lost at "Book a demo",
S2 no link to a real product, S3 no reply time). Those appear below only with new evidence. Known by design, not
findings: `mailto:` demo until slice 2, `noindex`, legal pages in slice 5 (`apps/AA-Website/CONTEXT.md` "Slices").

Coverage tags: **[AA-1199]** kit a11y quick wins (Q3-Q8, Q11, Q14, Q15); **[AA-1200]** planner search, issue IDs, copy
(Q9, Q10); **[AA-1201]** type/spacing tokens + lint + axe/Web Vitals in CI (M1, M15); **[first pass Fn / Sn]**
reported, not in Linear; **NEW** = first reported here.

## 0. Measured facts

| Unit | Section height 1440 / 390 | Text < 12 px (1440) | axe violations (1440 / 390 / dark) | Small targets (< 24 px) |
|---|---|---|---|---|
| D1 `#top` + header | 982 / **1,605** px | 44 (map labels 9.5 px, kickers 11-11.5 px) | 0 / 0 / - | 0 |
| D2 `#products` | 958 / **2,061** px | 4 | 0 / 0 / 0 | 0 |
| D3 `#how` | 819 / 1,770 px | 8 (stop labels 11.5 px) | **1 serious** `color-contrast` 4.44:1 (`.off` pill) / 1 / - | 0 |
| D4 `#pricing` | 1,339 / **3,242** px | 16 | 0 / 0 / 0 | 2 ("Contact us" inline link 79x20, founding checkbox 18x18 inside its label) |
| D5 `#founding` | 803 / 1,219 px | 1 | 0 / 0 / - | 0 |
| D6 `#contact` + footer | 552 / 828 px | 4 | 0 / 0 / - | 0 |
| D7 `/no-such-page` | 715 / 717 px | 0 | 0 / - / - (HTTP **404**, own page) | 0 |

- Whole page axe: 1 violation (the D3 pill above, already first pass F15; parent is `aria-hidden`, `index.html:418`),
  99 `color-contrast` "incomplete" (text on gradients/SVG, axe cannot decide; spot checks in the shots read fine).
- Keyboard: the first 14 Tab stops (skip link, brand, 4 nav links, 2x "Book a demo", "See prices", address, Copy, 3
  legend tours) all show a visible ring (`site.css:53`). Product tabs follow the APG tabs pattern: ArrowRight moved
  focus and selection to CRM and swapped the panel (results `d:D2:arrow`); **Home/End do nothing** (`site.js:126-131`).
- Reduced motion: ticker static and wrapped, duplicate list hidden, motion toggle hidden, route tour-through starts
  paused (results `rm:state`; `site.css:573-584`, `site.js:97`). Strength.
- 12 `aria-live` regions on one page (results `liveRegions`), 6 of them in Pricing (see D4-4).
- Every one of the 9 `mailto:` links is the same `mailto:<company-mailbox>?subject=Demo%20request%3A…` (results
  `d:D1:hrefs`; `tools/build.py:162`).
- Standing rules: English only (`lang="en"`), USD only (no other currency string in `index.html` / `site.js`), no issue
  IDs (grep `AA-[0-9]` = 0), seat minimum and every price/term read from `content/pricing.json` (snapshot of CIS admin
  values). No internal score exists on the site.

## 1. Scores (1-5; n/a where the page has no such element)

| Unit | Hier. | Density | IA | Forms | Tables | States | A11y | Resp. | Copy | Kit | Avg |
|---|---|---|---|---|---|---|---|---|---|---|---|
| D1 Hero | 5 | 4 | 4 | n/a | n/a | 4 | 4 | 3 | 5 | 3 | **4.0** |
| D2 Products | 4 | 4 | 4 | n/a | n/a | 4 | 4 | 3 | 4 | 3 | **3.8** |
| D3 How it works | 4 | 4 | 3 | n/a | n/a | n/a | 4 | 4 | 3 | 4 | **3.7** |
| D4 Pricing | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 2 | **2.9** |
| D5 Founding | 4 | 4 | 4 | n/a | n/a | n/a | 4 | 4 | 3 | 4 | **3.9** |
| D6 Contact + footer | 4 | 4 | 3 | 3 | n/a | n/a | 5 | 4 | 3 | 4 | **3.8** |
| D7 404 | 5 | 5 | 3 | n/a | n/a | 4 | 5 | 5 | 4 | 4 | **4.4** |

Pricing is the weak page: it is the one interactive "form" on the site and the page a prospect decides on.

## 2. D1 Hero (`#top`): map, legend, ticker, motion toggle, copy button

Shots: d1-top-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/site/d1-top-1440-light.webp`), d1-top-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/site/d1-top-390-light.webp`).

Strengths (keep): one h1 with the value in plain words, two CTAs (gold primary, outline "See prices"), the copy
button is visible on the phone too (it works: "Copied: <company-mailbox>", results `d:D1:copy`), the map is a real
`role="img"` with a `title` + `desc` that lists the six routes (`index.html:70-72`), legend buttons use
`aria-pressed` and are 32 px tall.

Top issues

1. **The hero is almost two phone screens; the products start at ~1,700 px** (medium / S) NEW. At 390 the hero
   section is 1,605 px (table §0): h1 + lead + CTAs fill the first screen, then the 816x860 map, six full-width legend
   buttons and the landscape strip fill the second. The first proof of product (the Products demos) starts after
   ~2 screens of decoration. Evidence: `d1-top-390-light.webp`; `site.css` has no phone rule that shrinks `.map-fig`.
2. **The sticky header costs 117 px (14 %) of every phone screen** (low-medium / S) NEW. Brand row + section bar stay
   pinned (`site.css:78`, `.mnav` `:87-91`), visible in every 390 shot (it even overlays the element captures, e.g.
   `d2-products-390-light.webp`). F11 (bar cut off) is the first-pass item; this is the height cost.
3. **Two separate pause controls for motion** (low / S) NEW. "Pause motion" stops the ticker, boat and glints only
   (`.ambient-paused`, `site.css:208`); the route tour-through and the moving traveller dot have their own 32 px icon
   button in the legend (`index.html:200`, `site.js:77-85`). WCAG 2.2.2 is met (each has a control) but a visitor who
   presses "Pause motion" still sees the map animate every 5 s.
4. 44 text nodes under 12 px in the hero (map labels 9.5 px, kickers 11.5 px; results `d:D1-top:facts`) [AA-1201 M1;
   first pass F10]. The map labels are inside the labelled `role="img"`; acceptable as a picture, but the "Sample tour
   routes / Illustrative" kickers are real text.

Redesign idea: keep the desktop split. On phones (< 720 px) order the hero as h1 → lead → CTAs + address/Copy → a
**compact 16:10 map crop** (Mainland SE Asia) with the six tours as one horizontally scrollable chip row with an edge
fade, and drop the landscape strip below 720 px. Make "Pause motion" the single control for every ambient animation
(ticker, landscape, map tour-through) and keep the legend button only as "select a tour". Collapse the sticky header
on scroll-down (brand row hides, section bar stays, 48 px) and show it again on scroll-up.

## 3. D2 Products (`#products`): three tabs with demos

Shots: d2-products-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/site/d2-products-1440-light.webp`),
d2-products-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/site/d2-products-390-light.webp`),
d2-products-crm-played-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/site/d2-products-crm-played-1440-light.webp`),
d2-products-crm-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/site/d2-products-crm-390-light.webp`).

Strengths (keep): every demo is labelled "Sample data"; each one shows the product's core promise in one gesture
(voice switch rewrites the tour; "Play: enquiry to booking" walks Emma Clarke from Enquiry to Booked and the totals
move to 12,940 / 6,220 USD; the TripPlanner day list zooms the map). The CRM demo states the human-review rule ("AI
draft · waiting for your team", Send disabled until reviewed, `site.js:250-252`), which matches the product. axe 0 in
light and dark.

Top issues

1. **On phones the Content Studio tour list scrolls sideways with the second card cut and no cue** (low / S) NEW, same
   pattern as F11. The list is 788 px wide in a 356 px box (results `m:D2:pipe.cslist`; `site.css:308`
   `.cs-list{flex-direction:row;overflow-x:auto}`): "Chiang Mai & the northl…" is clipped in `d2-products-390-light.webp`.
2. **Three tabs become three stacked cards on phones, ~200 px before any content** (low / S) NEW. `site.css:262`
   turns `.ptabs` into a 1-column grid; the tab bar no longer looks like tabs and the selected product's demo starts
   below the copy block, ~1,000 px into the section (`d2-products-390-light.webp`; section 2,061 px tall).
3. **Sample data writes headings into the page outline** (low / S) NEW. The demo's tour title is an `h4`
   (`index.html:301`) and the WordPress preview adds an `h5` (`site.js:173`); a screen-reader heading list shows "Hanoi
   & Ha Long Bay, 4 days" twice under "Content Studio". Sample UI content should use styled `p`/`span`.
4. Tabs: Home/End keys not handled (`site.js:126-131`); the APG pattern lists them as optional but expected
   ([APG tabs](https://www.w3.org/WAI/ARIA/apg/patterns/tabs/)) NEW, trivial.
5. Still no way to try a real product [journey S2]: new evidence that the demos are fully offline (0 external
   requests) so a "Try the live demo planner" link is the only route to a real product.

Redesign idea: keep "one catalogue, three products" but on phones turn the tab cards into a **compact segmented tab
bar** (3 equal pills, 44 px) that sticks under the section bar while the section is in view, and put each demo
**before** the bullet copy (the demo is the proof; the copy repeats the hero). Give the Content Studio list an edge
fade or a 2x2 grid of tour chips. Primary action per tab: "Book a demo" stays global; add a secondary "See it live"
only for TripPlanner once journey S2's preconditions are met.

## 4. D3 How it works (`#how`)

Shot: d3-how-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/site/d3-how-1440-light.webp`).

Top issues

1. **The four stops say what happens but not how long or who acts** (medium / S) NEW. Stop copy: "Book a demo",
   "Start a pilot", "Go live", "Simple invoices" (`index.html:411-427`); no time per stop and no owner ("we" vs "you").
   A prospect's first two questions after price are "how long to go live?" and "what do I have to do?". Any duration
   shown must come from a setting (admin-editable rule) and pass the claims review in CONTEXT "Claims".
2. **No action inside the steps** (low / S) NEW. Stop 1 is "Book a demo" but holds only a decorative To/Subject card
   (`aria-hidden`, `index.html:412`), not a link; the reader has to scroll to Contact or back up to the header.
3. **Copy repeated verbatim with Founding** (low / S) NEW: "It runs on demo data until our contracts are final and you
   have signed the pilot letter and the data processing agreement." appears at `index.html:417` and `:547`.
4. Known: the decorative "Your data" pill 4.44:1 (axe serious, F15) [first pass F15]; stop labels at 11.5 px [AA-1201 M1].
   The scroll-linked "current stop" highlight (`site.js:375-390`) marks a stop by scroll position, not progress; harmless
   but it reads as "you are at stop 2".

Redesign idea: a 4-column timeline where each stop carries **who** (You / Adventure Asia), **typical time** (from
settings, or omitted until approved) and **one link** (stop 1 "Book a demo", stop 4 "See prices"). Move the
pilot/DPA condition to one place (Founding) and link to it from stop 2 ("Pilot terms").

## 5. D4 Pricing (`#pricing`): plan cards and estimator

Shots: d4-pricing-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/site/d4-pricing-1440-light.webp`),
d4-pricing-1440-dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/site/d4-pricing-1440-dark.webp`),
d4-pricing-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/site/d4-pricing-390-light.webp`),
d4-pricing-estimator-yearly-founding-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/site/d4-pricing-estimator-yearly-founding-1440-light.webp`).

Strengths (keep): USD only, "excluding taxes" everywhere, the estimator explains which discount applies and why
("The founding offer (1,422 USD) is larger than the 10% combo discount (474 USD), so the founding offer applies. They do
not add up.", results `d:D4:est`), every number from `content/pricing.json` with a build check. Dark theme renders
cleanly, axe 0.

Top issues

1. **In "Yearly", each card shows yearly and monthly prices side by side** (medium / S) NEW. After Yearly the stub says
   "GROWTH 3,490 USD / year" while the sentence beside it still says "Starter 149, Growth 349, Business 699 USD a
   month"; the CRM card says "(57 USD a month on Core)" next to "At least 3 seats: 570 USD a year" (results `d:D4:card`).
   Cause: `.pass-desc` is static build text (`index.html:460,473,486`); `renderPass` (`site.js:411-423`) updates only the
   stub. Extends F12 (which noted the repeated sentence, not the period mismatch).
2. **Three different controls for "pick an option" in one section, and the two tier pickers disagree** (medium / S)
   NEW. Card tier chips: outline pills, selected = slate fill (`.classes`, `site.css:457-459`); estimator tiers: grey
   track, selected = gold (`.seg`, `:232-235`); billing: white track, uppercase, gold (`.billing`, `:443-446`). The card
   defaults to Starter, the estimator to Growth (`site.js:444`), and choosing a tier on a card does not change the
   estimator. The kit already owns this control as `SegmentedControl` (`apps/AA-CIS-App/frontend/app/_kit/core/Buttons.tsx:513`);
   the site only receives `tokens.css`, so it reinvents it three times.
3. **The seat stepper has no upper bound and no Enterprise hand-off** (medium / S) NEW. 61 more clicks gave "64 seats",
   11,298 USD a year, `+` still enabled (results `d:D4:seats-60`; `site.js:450`). Nothing suggests the Enterprise
   contract at that size. Switching CRM to "None" leaves "64 seats" shown, dimmed (`d:D4:crm-none`; `site.js:491-494`).
   The seat count is also click-only (no typed value), slow for a 15-seat agency.
4. **Enterprise "From 699 USD / month" equals the Business price and says nothing else** (low-medium / S) NEW. By
   design the floor is Business (ADR 0019 b2, `docs/adr/0019-b2b-only-ecosystem-model.md:317`), but the card shows only
   "A contract shaped to your volume and your team. Contact us." so the two 699 offers look identical
   (`d4-pricing-1440-light.webp`). Approved differentiators exist (b13 named owner, b19 AI allowance "per contract");
   SLA/uptime must stay off the page until approved (CONTEXT "Claims").
5. **One click announces up to six live regions** (low-medium / S) NEW. Each `.pass-stub` is `aria-live="polite"`
   (`index.html:462,475,488`) plus `#billNote` (`:448`), `.est-total` (`:529`) and `#e-why` (`:530`); "Yearly" rewrites
   all of them in one call (`site.js:430-435`), so a screen reader queues three card prices, the note, the total and
   the explanation. One `role="status"` summary ("Showing yearly prices; estimate 3,318 USD a year") is enough.
6. **On phones the period switch is 2,000 px above the estimator** (low / S) NEW. Pricing is 3,242 px tall at 390;
   Monthly/Yearly sits under the h2 only (`d4-pricing-390-light.webp`).
7. Already reported, new data: no tier comparison [first pass F12 / M14]; ADR 0019 b19 already gives a concrete
   per-tier row the comparison can use (AI included: Starter 15, Growth 40, Business 80 USD a month,
   `0019-b2b-only-ecosystem-model.md:334`). Estimate not carried into the e-mail [journey S1].

Redesign idea: **one configurator instead of cards + estimator.** Top: Monthly/Yearly kit segmented control. Then
three product rows (Content Studio required, CRM and TripPlanner optional), each with the kit segmented control for
the tier, a typed seat field with stepper (min from `seats_min`), and 3-5 "what you get" lines for the chosen tier
from the same price file; a sticky summary column (desktop) / sticky bottom bar (phone) with the total, the discount
explanation and the one primary action "Book a demo with this plan" (journey S1 body). Below, a compact comparison
table (F12/M14). When seats exceed an **admin-set threshold** (new list setting copied into `pricing.json`, not a
constant) the summary shows "Over N seats? Ask about an Enterprise contract". Enterprise becomes a row under the
table, "From the Business price, on contract", with only approved differentiators.

## 6. D5 Founding (`#founding`)

Shots: d5-founding-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/site/d5-founding-1440-light.webp`),
d5-founding-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/site/d5-founding-390-light.webp`).

Strengths: terms come from the price file and are clear (30 % for 12 months, not on Starter, locked 12 months, no
onboarding fee, does not stack with the combo), axe 0.

Top issues

1. **Ten filled pins read as "ten taken"** (low-medium / S) NEW. All ten pins are identical solid gold markers
   (`site.js:499-509`) with the label "10 founding places" (`index.html:557`). Visually it is a full board; a reader may
   think the offer is gone. Showing a live "places left" count would be a customer count, which the claims rules forbid
   until approved (CONTEXT "Claims"), so do not add a number: draw the places as **open** outline pins.
2. **"Apply for the founding pilot" sends the same "Demo request" e-mail** (low / S) NEW, extends journey S1. The CTA
   (`index.html:553`) uses `{{contact.demo_mailto}}` like the other eight links; the mailbox cannot tell a founding
   application from a demo request. Add `contact.founding_subject` to `pricing.json` and a second derived mailto in
   `tools/build.py:162`.
3. Pilot/DPA sentence duplicated from How it works (D3-3).

Redesign idea: a two-column "offer card": left, the five terms as a definition list with the price impact shown
once ("Growth: 349 → 244.30 USD a month for 12 months", computed from the price file); right, ten outline pins with
the caption "10 places for the first agencies". Primary action "Apply for a founding place" with its own subject;
secondary "See how the pilot works" back to D3.

## 7. D6 Contact + footer (`#contact`)

Shots: d6-contact-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/site/d6-contact-1440-light.webp`),
d6-contact-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/site/d6-contact-390-light.webp`).

Top issues

1. **Three links to the same mailbox in one 550 px section, and no expectation** (low / S). The lead text link, the
   big address link and "Book a demo" all open the same mailto (`index.html:571,576,581`); the reply time is still
   missing [journey S3]. New evidence for S3: "Copy address" works and confirms ("Copied: …", results `d:D6:copy`),
   and the hero Copy button **is** visible on phones (`d1-top-390-light.webp`), so S3's "make Copy visible on phones"
   part is already done; only the reply-time line remains.
2. **The footer has no links at all** (low / S) NEW. Footer text: "Adventure Asia Partner, by Adventure Asia. This site
   sets no cookies and uses no trackers." (results `d:D6:footer`, 0 links; `index.html:591-596`): no section links,
   no "Back to top", no contact. Legal links are slice 5 (known); the rest can ship now.

Redesign idea: Contact = one card: h2 "Book a demo", the three things to include, one primary "Write to us" (mailto
with the plan from the estimator, S1), the address with Copy, and "We reply within N business days" (setting). Footer:
three columns (Products, Pricing, Company) with the section links, the contact address, and a reserved slot for the
slice 5 legal links.

## 8. D7 Site 404 (`/no-such-page`)

Shots: d7-404-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/site/d7-404-1440-light.webp`), d7-404-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/site/d7-404-390-light.webp`).

Strengths: true HTTP 404, own title "Page not found: Adventure Asia Partner", one h1, a clear primary "Go to the home
page", axe 0, same header/footer and theme.

Top issues

1. **The address is styled as a link but is plain text, with no Copy button** (low / S) NEW. `404.html:41` renders
   `<span class="mail-addr">` with the same gold underline as the hero's real link (`index.html:64`), so it looks
   clickable and is not; the home page pairs it with Copy.
2. **No way to the sections** (low / S) NEW. The 404 header keeps only "Book a demo" (`404.html:24-27`); a prospect who
   followed an old link to "/pricing" lands one click further from prices than needed.

Redesign idea: keep it short; add a row of three links under the h1 ("Products", "Pricing", "Founding agencies" to
`/#…`), make the address a mailto link with the Copy button from the home page, keep "Go to the home page" primary.

## 9. Cross-page notes (kit-first and standing rules)

- **Kit for a static site** (ADR 0016): the site receives only `tokens.css`, so every control is a one-off
  (`.seg`, `.classes`, `.billing`, `.stepper`, `.ptab`, `.copy-btn`). Recommendation: the kit publishes a small
  framework-free **pattern sheet** (CSS for segmented control, chip, stepper, tab bar, copy button, built from the same
  tokens and matching `SegmentedControl` / `Tabs` in `Buttons.tsx:513` / `primitives.tsx:580`), copied byte for byte
  like `tokens.css` and pinned in `kit.lock.json`. Then D4-2 becomes "use `.aa-seg`" rather than a site decision.
- **axe in the site's CI**: `tests/browser/site.spec.mjs` checks the CSP and the 404 but runs no axe (grep). The only
  violation found (F15 pill) would be caught there. Suggest adding the site to [AA-1201] M15 scope (it is not a
  Next.js app, so it falls outside the "UI smoke of each Next.js app" wording).
- **Admin-editable values**: new thresholds proposed here (Enterprise seat hint D4-3, reply time D6-1, any stop
  duration D3-1, founding e-mail subject D5-2) belong in the CIS settings and reach the site through the
  `pricing.json` snapshot, never page copy.
- English only, USD only, no issue IDs, no tenant-internal data: all hold on every unit (§0).

## 10. Not checked

- Lighthouse / field Web Vitals (not installed; first pass §1 has the timings: 169 KB, LCP 1.4 s cold).
- Real screen-reader output (the live-region count in D4-5 is from the markup, not from NVDA/VoiceOver).
- The `mailto:` hand-off itself (no mail app in the headless browser; links read from the DOM).
