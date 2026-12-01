---
id: OPS-08-s300-uiux-full-journey-content-staff
title: "S300 full UI/UX audit: content staff journey (CIS admin)"
description: "Live end-to-end walk of five content-staff tasks in the AA-CIS admin (find a tour, review a held tour, create a hand-made tour up to publish, pick photos, check places) with steps, clicks, friction, axe results, market patterns and kit-first fixes."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-cis-app]
last_reviewed: 2026-12-01
review_every_days: 90
related: [OPS-08-s300-uiux-advisory, OPS-08-s300-uiux-cis-admin, OPS-08-s300-uiux-full-inventory-cis-admin]
---

# Content staff journey: CIS admin (S300 full audit, 01/12/2026)

Agent: Claude Code (read-only advisory lane). Nothing was pushed, merged, deployed or written to Dev.

## How the walk was done

- **Host:** `https://aa-cis.lumiguides.it.com` (Vercel production of the CIS admin, Dev data). Code read at AA-CIS-App
  `origin/main` `23c73bc81` (`git archive` into the scratchpad; the main checkout is behind at `41116bfbd` and was not
  touched). Code paths below are relative to `apps/AA-CIS-App/frontend/`.
- **Identity:** the Dev E2E CIS admin `e2e-cis-admin@` (root ADR 0006a A10b; session `role=admin read_only=true`), e-mail
  code read from `inbound-admin/` with the MFA admin profile, never printed. A content-family identity was tried first:
  the A10f `e2e-cis-content-lead@` (read-only `content_lead`) reached a **password** prompt on the managed login instead
  of an e-mail code, so it could not be used. The A10 `e2e@` content account is **not** read-only (it is outside
  `DEV_ONLY_E2E_STAFF_ROLES`, AA-CIS-App `api/core/e2e_staff.py`) and the tour editor autosaves, so it was not used.
  View-as (A10h owner) writes session and audit rows and was not used. What the plain `content` role sees differently is
  taken from `lib/rbac.ts` and called out per task.
- **Write guard:** every non-GET request from the page to the CIS API was aborted by the browser script (count at the
  end of each run: 0). No form was submitted: the new-tour form stopped before **Create**, the publish step was observed
  on the existing synthetic draft "SYNTHETIC S294 demo" (Publish not pressed), nothing was typed into an existing tour
  (the editor autosaves 1.5 s after a change, `_parts/TourWorkspaceEditor.tsx:44,146-147`).
- **Measured:** steps and clicks per task (keys and typing listed apart), approximate time to usable content
  (Playwright, `domcontentloaded` to network idle, fixed settle waits subtracted, one sample each), axe-core 4.x
  (WCAG 2 A/AA, 2.1 AA, 2.2 AA) on every page and panel of the walk, 1440 light plus 390 for four pages.
- **Screenshots:** `../shots/cis-admin/cs-01…cs-11` (WebP, 22-70 KB each).
- **Already known, not repeated** (first pass `../../audit/cis-admin.md`, README §5): every tab titled "AA-CIS" and nav
  group titles at 3.21:1 (AA-1199 items 2 and 4), uppercase badges/buttons (AA-1199 item 7), native `confirm()`/`alert()`
  (README M11), synthetic test tours with issue ids in lists (README Q2, S283 D1; seen again in Master Content row 1, the
  palette and the Content workspace list), `/` landing on Upload (inventory note), phone card walls (README M4),
  internal stage codes in the Writing Lab (first pass #19). Where this walk adds new evidence to one of them it says so.

## Summary

| # | Task | Steps | Clicks (+ keys / typed fields) | Result | Worst friction |
|---|---|---|---|---|---|
| T1 | Find a tour ("Everest Base Camp Trek — 15 Days", Nepal) | 4-5 | 2-3 (+ Ctrl K or 1 typed search) | **Partial**: found, but 4 results carry the same name with nothing to tell them apart | identical rows; no typo tolerance; panel opens on raw supplier text |
| T2 | Review a tour held by the elephant-riding policy | 8 | 5 (+ scrolling) | **Partial**: the decision is possible, but the reason is hover-only, the editor hides it, and the decision buttons are not in the editor | Regenerate offered against the policy; context lost between drawer and row |
| T2b | ... in the Writing Lab | 2 | 2 | **Fail (wrong place)**: the Lab shows ids and counts only; the `content` role cannot open it | "held" means three things in three places |
| T3 | Create a hand-made 1-day tour and reach the publish step | 23 | 19 (+ 6 typed fields + wording edits); +5 clicks per extra day | **Pass to the publish step** | two separate writing passes; "refresh in a minute" after checks; one-click Publish |
| T4 | Pick a cover and day photos for a Vietnam tour | 5 | 3 (+ 2 searches) | **Fail**: no library photo exists for 7 of the 14 AA countries | empty state suggests another country's photos |
| T5 | Check the places of the tour | 2 (picker) / 4 (place card) | 1 / 3 | **Partial**: duplicates and routes are offered as places; the `content` role cannot open Place cards | no way from a picked place to its facts |

## T1. Find a tour

| Step | Action | What happened | Evidence |
|---|---|---|---|
| 1 | Ctrl K on My work | palette opens with focus in the box (good) | `cs-01` |
| 2 | type `everest` | 8 tours; **4 rows read "Everest Base Camp Trek — 15 Days · Nepal · master"**, one "— 14 Days" | `cs-01` |
| 3 | pick one (arrow keys or click) | no supplier, code, status or version on the row: a guess | `cs-01` |
| 4 | Enter | `/admin/master-content?tour=<id>`; "Loading master content…" then the tour panel, about **7 s** | `cs-02` |
| 5 | click "Published" | panel opens on **Original Content** (the raw supplier sheet), customer text is tab 5 | `cs-02`; `app/admin/_components/TourDetailPanelV2.tsx:383` |

Route B (sidebar Master Content → search → View → Published) takes 3 clicks + 1 typed search, but the table has no
supplier, days or id column either, so the same three "— 15 Days" rows stay indistinguishable. Typing `evrest` gives
"No results" (no fuzzy match); a place name (`Roppongi`) gives "No results" (places are not in the palette).

**Friction found (new):**

1. **Identical results** (medium). The palette and the Master Content table show only name + country. Linear and Retool
   palettes show an identifier and the object type next to each result and rank the current context first
   (`../../research/b2b-patterns.md` §5).
2. **No typo tolerance in the palette** (medium). One missing letter returns nothing. Market palettes match fuzzily;
   NN/g counts typo tolerance among search basics.
3. **The tour panel is not a kit Drawer** (medium). `TourDetailPanelV2.tsx:563-578` draws its own fixed `div` with a
   backdrop: no `role="dialog"`/`aria-modal` (none found by the walk), no Escape handler (no `keydown` in the file), no
   focus trap. **View** sets React state only (`app/admin/master-content/page.tsx:897`), so the URL keeps no `?tour=`
   and the panel cannot be shared or restored with Back, although the palette's `?tour=` deep link works
   (`page.tsx:784-788`). axe on the open panel: **`label` critical, 12 inputs**: field captions are `<span>`s
   (`TourDetailPanelV2.tsx:181`), not `<label>`s. Each field saves itself on blur and its "Save failed" note fades after
   3 s (`:146-157`), which on the raw supplier tab means clicking around can write source facts.
4. **Master Content row actions** (low). Five inline actions per row (View, Versions, Set Inactive, Retire, Trash), two
   of them destructive, beside a header line `aa_internal tenant · 00000000…` and an "LLM Cost (30d)" tile that every
   content role sees. axe: `select-name` **critical, 3** (the three filter selects; new page for the README Q14 class).

**Best in class:** Linear's Cmd K ranks by context, shows the issue key and status, and fuzzy-matches; Stripe opens an
object in a side panel whose state lives in the URL (`../../research/b2b-patterns.md` §5, §6 "URL is state").

**Fix (kit first):** move `CommandPalette` into kit core (today `app/_kit/CommandPalette.tsx`, outside core, with
per-app copies) and give tour results a second line "supplier · N days · status · v<n>"; fuzzy match with the minimum
similarity as an admin setting (same pattern as the AA-1200 planner threshold); add places. Replace the hand-made
overlay with the kit `Drawer` (`app/_kit/core/Drawer.tsx:151-152` already has `role="dialog"` + `aria-modal`), write
`?tour=` on View, open on the **Published** tab, and move raw-source edits behind an explicit Edit + Save.

## T2. Review a tour held by the elephant-riding policy

| Step | Action | What happened | Evidence |
|---|---|---|---|
| 1 | My work › "Held by policy 48" | Review Queue `?policy=elephant_riding`, about 1.6 s (deep link is good) | `cs-03` |
| 2 | read the row | pills "ELEPHANT RIDING POLICY / OFF SALE UNTIL APPROVED / Held for review", a lone "—"; **where** the ride was found is only in a hover `title` | `cs-03`; `app/admin/review/page.tsx:346-347` |
| 3 | click the tour name | names cut at 212 px ("Rajasthan: Forts, Palace…"); drawer opens | `cs-03`, `cs-04` |
| 4 | read the drawer | "Needs re-validation" + Save edits / Re-validate; **no hold reason, no source text, no Approve/Reject** | `cs-04`; `app/admin/review/ReviewEditor.tsx` (no approve or policy code) |
| 5 | "Show all 48" | 15 of 48 sentences shown by default | `cs-04` |
| 6 | scroll to the ride | "45-minute elephant trek" is sentence 13 of day 1; **0 highlights** for the 3 mentions of "elephant" | walk log |
| 7 | close the drawer, find the row again | context lost: the decision is back in the table | `cs-03` |
| 8 | Approve / Reject | **stopped here**. Approve is one click with no confirm (`page.tsx:416`); Reject opens a reason modal | `page.tsx:412-418` |

The hover text reads: "Elephant riding found in: source itineraries. Approve puts the tour on sale as it is (policy:
the ride is kept, never rewritten away). Reject keeps it off sale."

**Friction found (new):**

1. **Regenerate is offered against the policy** (high). On 13 of the first 15 held rows the most prominent button is a filled
   **Regenerate** (`cs-03`; rendered when the server marks the row `retryable`, `page.tsx:397-401`). The policy text in
   the same row says the ride is never rewritten away, and the business owner's 08/10/2026 decision is "keep the tour as
   written; no strip, no regenerate" (`docs/linear-export/cis-core-pipeline-llm-platform/AA-745.md:37`). One click
   spends model money and invites the exact change the policy forbids.
2. **The reason is hover-only** (high). The evidence sits in a `title` attribute (`page.tsx:346-347`): invisible on touch,
   not reachable by keyboard, not in the drawer, not on the 390 card (`cs-11`).
3. **The editor cannot decide** (high). Approve, Reject and Dismiss live only in the table row; the drawer has Save edits
   and Re-validate. A reviewer reads in the drawer, closes it and re-finds the row. The flagged sentence is not marked or
   jumped to. axe on the drawer: **`label` critical, 8** (field inputs without labels) and `scrollable-region-focusable`
   serious, 1.
4. **Counts disagree** (medium). Sidebar and phone bottom-nav badge **73**, header **48 Pending** (filtered), My work
   "ready to review 25" + "Held by policy 48"; the country facet counts (India 55, Laos 1, Nepal 5, Philippines 2,
   Sri Lanka 4, Thailand 6 = 73) ignore the active policy filter (`cs-03`, `cs-11`).
5. **Writing Lab is not where held tours are** (low, T2b). `/admin/lab` redirects to `a1-s1` (about 6 s) and says "Lab
   pages show ids, labels, counts and hashes only. Texts stay in Writing memory" (`cs-05`). "Held" means three things:
   policy holds in Review Queue, compliance holds in Tenant content QA, held samples in the Lab. The `content` role cannot
   open the Lab (`lib/rbac.ts:199`, WRITING_LAB = admin, content_lead, tenant_qa, ai_ops).

**Best in class:** a review surface puts evidence, source and decision in one panel and moves to the next item:
GitHub/Linear review panes, Lemax's "needs action" queues with the reason on the item
(`../../research/travel-b2b-market.md` §3 "Booking status flows": "statuses that say who must act next"); a non-modal
side panel keeps context better than a modal (`../../research/fe-foundations.md:84`, §6); destructive or committing actions
get a confirm or an Undo (`../../research/b2b-patterns.md` §4).

**Fix:** (a) server: a row whose only hold is a policy review is never `retryable` (S, CIS backend); (b) kit core
`ReviewPanel`: header with the hold reason as text and "jump to evidence" links that scroll to and mark the sentence,
source | rewrite split, sticky footer **Approve · Reject · Next** with J/K, Approve followed by an Undo toast; used by
Review Queue, Tenant QA Compliance and Supply copy so the three review flows look the same (M); (c) badge and header
count the same set ("48 of 73 pending"), facets follow the active filters (S).

## T3. Create a hand-made tour up to the publish step

| Step | Action | Clicks | Evidence |
|---|---|---|---|
| 1-2 | sidebar Content workspace (list about 5.7 s) → New tour | 2 | `../../shots/cis-admin/08-content-workspace-1440-light.png` |
| 3 | Tour name | type | |
| 4 | Country: native select of **249 ISO countries** (AA sells in 14) | 2 | walk log |
| 5-6 | Supplier: search box + select | 1 + 2 | walk log |
| 7 | Nights | type | |
| 8-11 | Day 1: title, place search + chip click, "What happens this day" | 2 + 2 typed | `cs-09` |
| 12-15 | Included quick-add ×3, Not included ×1 | 4 | |
| 16 | **Create** (only the name is needed; button at the end of the form) | 1 | `_parts/TourWorkspaceEditor.tsx:325-335` |
| 17 | editor opens (about 5.6 s) → Customer wording tab | 1 | `cs-06` |
| 18-19 | edit the wording (starts from the facts), write a reason | type | |
| 20-21 | Save draft → Run checks | 2 | `app/admin/_components/TourDraftEditor.tsx:151,167` |
| 22 | toast "Checks started: refresh in a minute to see the result" → Refresh | 1+ | `TourDraftEditor.tsx:276`; `tourDraft.messages.ts:21` |
| 23 | **Publish** (stopped here; disabled until checks pass) | 1 | `TourDraftEditor.tsx:169-173` |

Total 19 clicks and 6 typed fields for one day and one place; each extra day adds "Add a day" + title + place search +
chip + description (about 5). The plain `content` role can do all of it: Publish shows for `content.publish` **or**
`review.act` (`TourDraftEditor.tsx:306`), and `content` holds `review.act` (`lib/rbac.ts:490-493`).

**Strong points:** a "Before you publish" checklist with ticks and a percentage, an impact box ("Who this change
reaches"), a signed TripPlanner preview link, autosave with "Saved 10:42" and a stale-save guard, quick-add chips for
inclusions, and a read-only Booking supplier record (`cs-06`). This is close to the Wetu builder's completion ticks
(`../../research/travel-b2b-market.md` §3 "Itinerary / day-by-day builder").

**Friction found (new):**

1. **Waiting without feedback** (medium). Run checks only toasts "refresh in a minute" and never polls
   (`TourDraftEditor.tsx:276`), while the Review Queue editor starts the same re-validation and polls
   (`app/admin/review/ReviewEditor.tsx:1-5`, `pollJob`). Same job, two behaviours.
2. **One-click Publish** (medium). Publish posts at once (`TourDraftEditor.tsx:278`) with no confirm and no summary of
   the impact box beside it; why it is disabled is only in a `title` tooltip (`:170-172`). Discard uses native
   `confirm()` (`:281`) and Unlock a native **`prompt()`** for the reason (`:284`: new, the first pass counted
   `confirm`/`alert` only).
3. **Raw principal as author** (low). "Written by admin:0059852b-35bd-…" (`cs-06`; `TourDraftEditor.tsx:318`,
   `tourDraft.messages.ts:14`). People should see a name.
4. **Wording fields have no labels** (medium, a11y). Captions are `<span>`s (`TourDraftEditor.tsx:124-133`); axe
   **`label` critical, 10** on the Customer wording tab.
5. **Form shape** (medium). Six fields are starred but only the name is needed to create; "Group size from / to" splits so
   "to" sits alone on the next row (`cs-07` top); the checklist is empty until Create; on a 390 phone "Before you publish"
   starts at about **4,465 px**, below the whole form (walk log). Two writing passes (facts, then customer wording) with
   no side-by-side view.
6. **List shows deleted tours by default** (low). Two of three rows are DELETED with no state filter
   (`../../shots/cis-admin/08-content-workspace-1440-light.png`; `app/admin/content-workspace/page.tsx:81-93`).

**Best in class:** Wetu's builder is an ordered stepper with a tick per step and a live map
(`../../research/travel-b2b-market.md` §3); Vercel's form rules: sticky save bar, focus the first error, do not
pre-disable Submit (`../../research/b2b-patterns.md` §2); destructive or publishing actions confirm or offer Undo (§4).

**Fix:** a kit `useJobStatus(jobId)` hook (poll with backoff, `aria-live` progress, "Checks passed / n failed" inline)
used by both editors; Publish opens the kit `ConfirmModal` that repeats the impact box ("1 TripPlanner page, 0 agencies")
or publishes with a 10 s Undo; author names from the staff directory; wording fields through kit `Field`; the new-tour
page as a stepper (Basics → Days → Inclusions → Images → Wording → Publish) with the checklist ticks as step states and a
sticky action bar; country select with the AA markets first (from the catalogue) and the rest under "Other".

## T4. Pick photos

| Step | Action | What happened | Evidence |
|---|---|---|---|
| 1 | Images › "Choose from the photo library" | inline picker, "Only photos of Vietnam" ticked | `cs-07` |
| 2 | (no query) | "No photo of the library matches. **Show every country** or try another search." | `cs-07` |
| 3 | search `Hoi An`, `Hanoi`, `lantern` | 0 each | walk log |
| 4 | untick the country | after about 3 s, 24 photos from Taiwan, China, South Korea, Mongolia; while loading, no spinner | walk log |
| 5 | search `Bangkok`, `Chiang Mai`, `Taj` (all countries) | 0 each; `temple` 24 | read-only GET probe of `/api/admin/content-workspace/photos` |

Photos admin page (`cs-08`, admin + content_lead only, `lib/rbac.ts:182`): 3,232 photos, **162 of 844 live tours (19 %)
have photos**, and **India, Japan, Laos, Nepal, Pakistan, Thailand and Vietnam have no Drive folder** (0 photos). The
photo API answers 0 items for VN, TH, IN, NP, JP, MM, LA, KH.

**Friction found (new):**

1. **Dead end for half the markets** (high, data + UI). A content person cannot finish "pick photos" for a tour in 7 of
   14 countries, and the page does not say why.
2. **The empty state steers to the wrong fix** (high). "Show every country" invites a Taiwan photo on a Vietnam tour.
3. **Coverage is hidden from the role that needs it** (medium). The `content` role cannot open Photos
   (`lib/rbac.ts:182`), and My work has no "tours without a cover" queue (`lib/myWork.ts:31-43`).
4. **Loading without feedback** (low). Between untick and results there is a blank box. axe on Photos:
   `select-name` critical 1, `link-in-text-block` serious 1 (link 2.07:1 against body text).

**Best in class:** Wetu and Tourplan give a large curated library reused across itineraries, so a product page is never
built without images (`../../research/travel-b2b-market.md` §3 "Content and media library"); empty states say why and
offer one way forward (`../../research/b2b-patterns.md` §3, Atlassian/NN/g).

**Fix:** empty state "No AA photos for Vietnam yet: the Vietnam Drive folder is not linked" with the next step (link to
Photos › Folders for content_lead/admin, "ask the content lead" for content) and no cross-country suggestion when the
country filter is on; a My work tile "Live tours without a cover" by country (count + oldest); link the 7 missing Drive
folders (ops task, not UI). Kit `EmptyState` already takes an action (`app/_kit/core/DataTable.tsx:569-588`).

## T5. Check places

| Step | Action | What happened | Evidence |
|---|---|---|---|
| 1 | Day card › Places, type `Hue` (country Vietnam) | 10 chips: "Hue", **"Hue Imperial Citadel" and "Hue's Imperial Citadel"**, "Hue's central streets" and "central Hue", the route "A Luoi to Hue", plus a Bhutan nunnery and two Lao caves (substring match) | `cs-09` |
| 2 | type `Hoian` | "No catalog place has this name." + **"Add 'Hoian' as typed"** | walk log |
| 3 | open the place's facts | no link from a chip; sidebar › Place cards (admin, content_lead, tenant_qa only, `lib/rbac.ts:186`) | `cs-10` |
| 4 | search `Hoi An` on Place cards | one card, search kept in the URL (good); Facts drawer lists kinds as `what_it_is`, `practical`, "IN WRITER SEED" | `cs-10`; walk log |

Places (`/admin/places`, admin only, `lib/rbac.ts:187`) is a coverage dashboard (built, in graph, stop every day), not a
place browser.

**Friction found (new):**

1. **Duplicates and routes in the picker** (medium). Near-duplicate names and "A to B" legs are offered as places; a
   typo creates a typed place. Each wrong pick later shows as a wrong pin on the TripPlanner map.
2. **No path from a picked place to its card** (medium), and the palette cannot find places (T1).
3. **Place cards for staff** (medium). **Build cards for tour** takes a raw `tour_id (uuid)` (`app/admin/places/cards/page.tsx:213`);
   status shows as `auto_checked` / `AUTO_CHECKED` (`:211`); **Verify and Reject are one click with no reason**
   (`:189-190`), unlike Review Reject which asks for one; 4,859 cards at 50 per page (98 pages); 20,499 px at 390.
4. **Role gap** (medium). My work shows "Place cards to review 4859" only to `quality.write` holders (`lib/myWork.ts:43`);
   the plain `content` role, who picks places every day, cannot read a card at all.

**Best in class:** pickers show the object type and context (Google Places style "Hue · city · Vietnam"), group "other
countries" apart, and match fuzzily; avoid copies that drift without a marker (Wetu override note,
`../../research/travel-b2b-market.md` §3 "Content and media library").

**Fix:** picker results grouped "In Vietnam" / "Other countries", each with a kind badge (city, sight, route) and a hover
card (facts summary, map thumbnail, "verified" state) that `content` can read; fuzzy match with the minimum similarity
as an admin setting; "Add as typed" asks to confirm and names the closest match; Place cards: a tour picker instead of a
UUID box, status labels from one label map, Reject with a reason chip (reuse `app/admin/review/ReasonActionModal.tsx`);
merge the duplicate pairs through the existing "Find duplicate cards".

## Phone (390 px)

No horizontal overflow on the four pages tried. Review Queue: first card starts at about 550 px under 4 filter rows
(`cs-11`), page 9,635 px for 20 rows; Place cards 20,499 px; tour editor 5,678 px with the checklist at the end; new tour
3,218 px. The card-wall pattern is README M4; the checklist position and the hover-only policy reason are new.

## Accessibility (axe, this walk)

Run on each page at 1440 light after the content loaded; 390 runs in the last rows.

| Page / state | Critical | Serious | New vs first pass |
|---|---|---|---|
| My work | — | color-contrast 9 (nav), target-size 1 | target-size: the nav group toggle is 208 × 22.3 px (WCAG 2.5.8 needs 24); same kit `NavGroup` as AA-1199 item 2, add "≥ 24 px" to its Done-when |
| Master Content list | select-name 3 | color-contrast 7, target-size 1 | new page for the Q14 class |
| Master Content tour panel | **label 12**, select-name 3 | color-contrast 8, target-size 1 | **new** (`TourDetailPanelV2.tsx:181`) |
| Review Queue (policy filter) | — | color-contrast 8, target-size 1 | — |
| Review editor drawer | **label 8** | scrollable-region-focusable 1, color-contrast 8, target-size 1 | **new** |
| Writing Lab a1-s1 | — | color-contrast 9, target-size 1 | — |
| New tour, picker open | — | color-contrast 7, target-size 1 | — |
| Tour editor, Facts | — | color-contrast 7, target-size 1 | — |
| Tour editor, Customer wording | **label 10** | color-contrast 7, target-size 1 | **new** (`TourDraftEditor.tsx:124-133`) |
| Photos | select-name 1 | link-in-text-block 1 (2.07:1), color-contrast 7, target-size 1 | **new** |
| Place cards / Places | — | color-contrast 7, target-size 1 | — |
| 390: Review / new tour / editor / Place cards | — | color-contrast 2 / 0 / 0 / 0 | — |

The `label` failures come from one pattern repeated in three editors: a caption `<span>` above a kit `Input`/`Textarea`
instead of the kit `Field` (which wires `<label>`, `aria-describedby`, `aria-invalid`, `app/_kit/core/FormControls.tsx:9-20`).
A kit lint "control without Field or aria-label" would catch all three (fits AA-1201 item 4, axe in CI).

## Time to usable content (approximate, one sample)

| Page | Time | Note |
|---|---|---|
| Review Queue from My work tile | ~1.6 s | |
| Places | ~2.1 s | |
| Master Content | ~3.2 s | |
| Tour editor | ~5.6 s | blank "…" until loaded (`TourWorkspaceEditor.tsx:72`) |
| Content workspace list | ~5.7 s | 3 rows |
| Photos | ~6.2 s | an earlier load still showed "Loading photos..." after 18 s |
| Writing Lab (redirect + stage) | ~6.3 s | |
| Palette deep link to the tour panel | ~7 s | "Loading master content…" first |

Several of these sit above the 1 s "flow" limit with a bare text loader (`../../research/fe-foundations.md` §10,
NN/g response times). Kit `RouteLoading` skeletons (AA-1199 item 6) cover the shell; the editor's "…" placeholder needs
the same.

## Ranked recommendations (kit first)

| # | Change | Where | Effort | Covered by |
|---|---|---|---|---|
| 1 | Policy-held rows never `retryable`; no Regenerate on them | CIS backend (review queue row builder) | S | new |
| 2 | Kit core `ReviewPanel` (reason as text + jump to evidence, source/rewrite split, sticky Approve · Reject · Next, J/K, Undo) for Review Queue, Tenant QA Compliance, Supply copy | Kit + 3 pages | M | new |
| 3 | Photo coverage: honest empty state, no cross-country suggestion, My work tile "tours without a cover", link the 7 Drive folders | Page + My work + ops | S + ops | new |
| 4 | Tour panel on kit `Drawer`, `?tour=` on View, opens on Published, explicit Save for source edits | Page | M | new |
| 5 | Kit `useJobStatus` polling for Run checks / Re-validate; Publish with impact confirm or Undo; author names | Kit + editor | S-M | new (extends README M11 with `prompt()`) |
| 6 | Palette in kit core: identifiers on results, fuzzy match (threshold in admin settings), places | Kit | M | new; threshold pattern of AA-1200 |
| 7 | Place picker: grouped by country, kind badge, hover card readable by `content`, confirm typed places; merge duplicate pairs | Page + data | M | new |
| 8 | New-tour stepper with checklist ticks as step states, sticky action bar, AA markets first in Country | Page | M | new |
| 9 | Labels: kit `Field` in the three editors + lint for unlabelled controls | Kit lint + pages | S | extends AA-1201 item 4 |
| 10 | Counts: badge = header = My work; facets follow filters | Page | S | new |
| 11 | Place cards: tour picker for Build, label map for statuses and fact kinds, Reject with reason | Page | S | new |
| 12 | Nav group toggle ≥ 24 px tall | Kit `NavGroup` | S | AA-1199 item 2 (add target size) |

Standing rules checked on this journey: UI opens in English (`EN` selected), USD only (prices "From US$ 1980" in raw
supplier text only), no issue ids from code on these pages (the ids seen are synthetic test data, README Q2), tenants
see none of these staff pages. Thresholds proposed above (palette and picker similarity, photos per day, places per
search) belong in Platform › Settings; the last two already are (`_parts/ImagePicker.tsx:2-6`, `_parts/PlacePicker.tsx:2-7`).
