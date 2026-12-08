# ADR 0024: Contract-driven B2B policies per DMC and per agency, with global defaults

- **Status:** **Accepted** 05/12/2026 (S305, tech lead: open questions 1–4 answered yes, with question 2 changed: AA carries no gap, see decision 12). Nothing is built yet; slices follow under the B2B pipeline epic.
- **Origin:** tech lead decisions of 05/12/2026 on the B2B price-change questions:
  1. the final DMC price applies at once with the same AA margin, and the agency is notified;
  2. there is no free-cancel right before confirmation;
  3. the hold stays at least 48 h after a price change;
  4. a line is auto-accepted when the DMC confirms every item;
  5. the post-confirmation surcharge rule (20-day notice, more than 8 % gives a free cancel) is kept, and its enforcement comes later.

  The tech lead also asked that these business rules live in the policy and contract of **each DMC and each agency**, and not in code, with Pricing > Policy holding only the defaults.
- **Amends:** [ADR 0023](0023-provisional-and-final-b2b-quote.md), decision 7 (it retires the free cancel above X % after the hold) and decision 3 (after a rise, a confirm that presents the old hash no longer books). ADR 0023 carries the behaviour change in its Note S305 (05/12/2026); ADR 0024 holds the model.
- **Respects, unchanged:**
  - [ADR 0005](0005-pricing-and-supplier-rates.md): one pricing formula, and the net and margin never leave Booking.
  - [ADR 0005a](0005a-b2b-resale-warn-and-vnd.md) §4: AA's fee to the agency and the DMC's fee to AA stay separate.
  - [ADR 0019](0019-b2b-only-ecosystem-model.md): AA sells to agencies, and plans and entitlements cover software access only, never commercial terms.
  - ADR 0017 (migration flow) and data standards DM-6.1, DM-7.1 and DM-11.4.
- **Sources:**
  - `docs/architecture/db-schema-reference.md` (dump verified to bk-082; the bk-083/084/085 objects were read from the AA-Booking migration files);
  - contract `booking.b2b.v1` 1.18;
  - legal register section (c), rows of 2026-12-02 and 2026-12-04 (D4b);
  - `docs/legal/pilot-contract-set.md` §2;
  - AA-Booking `pricing/policy_params*.py`, `b2b/final_quote.py`, `agency_billing/booking_terms.py` (AA-1361);
  - three design proposals and one judge review (S305, summarised under Alternatives considered).

## Context

### Where the B2B rules live today

- **Global only.** Every `booking.pricing_policy` value is the same for all agencies and DMCs. That covers:
  - hold 48 h, extension 72 h, at most one extension, the re-hold limit;
  - quote validity 14 days, or 3 days at festive dates;
  - supplier-request answer and reminder times;
  - the final-quote free-cancel value (8 %);
  - `agency_deposit_due_business_days`;
  - the surcharge values, which are stored but not enforced (`SURCHARGES_PENDING`).

  The table has no partner, contract or tier column. Maker-checker is enforced by a DB CHECK.
- **Already per counterparty:**
  - agency payment terms: a per-agency `booking.billing_terms` row, and `booking.trip_plan_billing_terms` per tour or per tour and agency;
  - the agency discount: `partner_tier_discounts` by tier, or `partner_rate_cards` per agency with `contract_ref`, where the rate card beats the tier;
  - DMC terms per contract and per offer: `booking.supplier_contract_terms` (cancellation tiers, deposit, balance, credit, child %), locked by `supplier_contract_terms_guard` once published.
- **AA-1361 is the precedent.** The agency deposit takes the strictest DMC terms of the priced lines, then the agency terms, then the AA default. `agency_invoice.terms_basis` records which source set each value.
- **Gaps:**
  1. **Agency cancellation schedule.** `booking.cancellation_policies` is scoped by `(channel, trip_plan_id, valid_from)` only, so there is no agency schedule.
  2. **No maker-checker on agency terms.** Per-agency `billing_terms` rows have none: the `booking` role has UPDATE and DELETE.
  3. **No agency contract template.** No agency Commercial Schedule exists. Partner terms v0.7 §7 reads "[to be confirmed]".
  4. **No DMC contract template.**

### Price change after a DMC confirms (the tech lead's question)

Before AA confirms, the agency holds a quote, not a booking, so nothing has to be cancelled. ADR 0023 applies the final price at once. Decision 2 removes the free cancel above 8 %. Decision 3 makes releasing the hold the agency's way out: the hold stays at least 48 h after the change, and releasing it is free.

After confirmation, a price can change only through the surcharge clause (20-day notice; more than 8 % gives a free cancel). That clause protects AA only if the DMC contract gives AA the same right "back to back".

**A correctness gap opens.** ADR 0023 §3 books at the final price when the agency confirms with the provisional hash. Without the free-cancel right, an agency could then confirm a rise it never saw.

**AA's selling price to agencies already exists.** It is the DMC net, plus the AA margin per channel (`booking.pricing_rules`), minus the tier discount or the agency's own rate card. A final quote keeps each line's price-to-net ratio. The margin is AA-internal and is never a contract term.

## Decision

1. **Each negotiable rule has one owner and one home.** A small rule registry in Booking code (`app/terms/registry.py`, extending `Param`) declares for every key:
   - its owner: agency agreement, DMC contract, or AA-internal (never in a contract);
   - its default home (a `pricing_policy` key) and its override home (a typed column);
   - its range (the same `normalise()` and min/max as Pricing > Policy);
   - its approver group: pricing, finance or admin;
   - when it is snapshotted;
   - whether the agency may see it;
   - its line text in the Commercial Schedule.

   A CI test enforces one home per key and a default for every overridable key.
2. **Pricing > Policy becomes "AA default terms".** It is used whenever an agency agreement or a DMC contract sets nothing. In an override column, NULL means "inherit the default". With no override set, the behaviour is exactly today's.
3. **Typed columns on existing tables, not a generic rule table.**
   - DMC rules are new nullable columns on `booking.supplier_contract_terms`. They follow the existing draft → second-person publish → locked flow.
   - Agency rules are new nullable columns on the per-agency `booking.billing_terms` row. On the default row they stay NULL, so Pricing > Policy remains the single default source.
   - The agency cancellation schedule is a new nullable `partner_id` on `booking.cancellation_policies`. It is still pinned on the hold at confirm through `b2b_holds.cancellation_policy_id`.
4. **One resolver, in Booking only** (`app/terms/resolve.py`).
   - It holds a pure `merge(layers) -> {key: {value, source, ref}}`, plus loaders.
   - Agency side order: agency × tour > tour > agency agreement > AA default. Tour above agency keeps today's `config.plan_terms` order.
   - Deposit and balance take the strictest DMC terms first (AA-1361 unchanged).
   - Supplier side order: offer override > contract terms > AA default (`effective()` unchanged).
   - The CRM and CIS never resolve terms.
   - A CI lint refuses reading contractable keys through `policy_values.require` outside `app/terms/`. This enforces "not hard-coded".
5. **A booking keeps its terms.**
   - At hold creation, the resolved agency terms (with source) and the DMC keys of the priced contracts are frozen in `b2b_holds.terms_snapshot`. Extend, re-hold, final quote, confirm and invoice read the snapshot and never re-resolve.
   - The cancellation schedule stays pinned at confirm.
   - Each decision stores its basis, following the `agency_invoice.terms_basis` precedent: the quote, the final quote, the supplier request and the cancellation each record value + source + ref. The basis is shown to staff only.
6. **Agency overrides are maker-checked and dated.**
   - A new table `booking.counterparty_terms_changes` holds each proposal with:
     - `proposed` and `previous`;
     - `reason`;
     - `contract_ref` (required: the clause in the signed schedule or amendment);
     - `doc_ref` and `schedule_hash` (sha256 of the Commercial Schedule rendered from the resolved values);
     - `valid_from`: today or later, never backdated;
     - `status`;
     - `created_by`, `decided_by` and `owner_self_approved`.
   - CHECK `decided_by <> created_by OR owner_self_approved` (the AA-1189 D4 precedent; it is reviewed at the first paying tenant).
   - Approval applies the change on `valid_from`, the same day or through a Booking job on the date. A guard trigger refuses any change to the override columns of `billing_terms` outside that path.
   - DMC rules keep the existing contract publish maker-checker.
7. **Behaviour from the 05/12 decisions** (text in ADR 0023 Note S305):
   - **(a) Final price.** It applies at once with the same margin and the agency is notified (unchanged).
   - **(b) Free cancel retired.** `final_quote_free_cancel_increase_pct` moves to `RETIRED`. New `b2b_final_quotes` rows write `free_cancel = false` and a NULL threshold, which the existing CHECK allows. Old rows keep the right they were given.
   - **(c) Hold kept after a price change.** `expires_at = max(expires_at, now + hold_after_price_change_hours)`, default 48 h, set per agency, and recorded as `b2b_final_quotes.hold_kept_until`. The extension fields (`extended_count`, `extended_at`, `extend_reason`) are **not** touched: `b2b_holds_extend_chk` allows only the reasons `payment_claimed` and `client_recheck`. Releasing the hold stays free.
   - **(d) A confirm after a rise must present the new hash.** Otherwise Booking answers 409 `final_quote_changed`, and the body carries the final quote. After a fall, the old hash still books at the final price.
   - **(e) Auto-accept.** A supplier line is accepted with no staff step when the DMC confirms every item, unless that contract sets `auto_accept_full_confirm = false`.
   - **(f) Surcharge clause.** It becomes per-agency values (`surcharge_notice_days` ≥ 20, `surcharge_free_cancel_pct`) with the AA defaults 20 and 8. It stays "stored, not enforced" until a later slice.
8. **Back-to-back warnings.** Staff see these on the contract and agency pages and in the publish/approve preview. They are warnings, not blocks:
   - the agency surcharge free-cancel % is above the DMC's;
   - the agency notice is longer than the DMC notice minus AA handling time;
   - the agency hold is shorter than the DMC answer time;
   - the DMC holds a confirmed new net for less than the agency's hold-after-change hours;
   - the agency cancellation fee is below the DMC fee at the same days. This one is checked at cancel time and recorded in the basis.
9. **Rule inventory.**

| Rule | Owner | Override levels |
|---|---|---|
| Hold hours, extension hours, max extensions (0–1, the `b2b_holds_extended_chk` limit), re-holds per day | Agency agreement | agency > default |
| Hold kept after a price change (48 h) | Agency agreement | agency > default |
| Quote validity, normal and festive | Agency agreement | agency > default |
| Deposit %, balance days, deposit due business days | Agency agreement + strictest DMC | DMC > agency × tour > tour > agency > default |
| Agency cancellation schedule | Agency agreement | agency × tour > tour > agency > default; pinned at confirm |
| Post-confirmation surcharge (notice ≥ 20 days, free cancel above X %) | Agency agreement, mirrored in the DMC contract | agency > default; DMC per contract |
| FX surcharge, festive non-refundable, FIT full payment | Agency agreement (clause text) | default only for now; one column each later |
| DMC answer time, auto-accept on full confirm, confirmed-net hold hours, DMC surcharge notice and threshold | DMC contract | offer > contract > default |
| DMC deposit, balance, credit, cancellation tiers, child % | DMC contract | existing typed columns |
| Reminder cadences, ops alerts, rounding, pax bands, provisional uplift, child % defaults | AA-internal | default only |
| Margin, peak uplift, card fee | AA-internal | per channel; never shown, never in a contract |
| Tier discount / rate card | Agency agreement | rate card > tier (existing) |

### Decision 10 — what the agency sees

**What the agency sees** (`booking.b2b.v1` 1.19, an additive minor).

- `GET /terms` returns only that agency's resolved, agency-visible values: hold rules, hold-after-change hours, quote rules, deposit/balance, its own cancellation schedule, the surcharge values (with `enforced: false`), and per-value `scope` = agreement | standard.
- Hold payloads and `hold.final_quote` carry `hold_kept_until`, plus the new 409 code.
- Never exposed: DMC terms, net, margin, basis internals, tier codes.
- The CRM keeps no copy. `AaTermsPanel` shows the values and the "free release until …" notice, and drops the free-cancel badge.

### Decision 11 — contract documents

**Contract documents.**

- Agency side: the master agency terms (one text, `partner_terms_clause`) plus a **Commercial Schedule per agency**, rendered from the resolved values. Its hash is stored on the approved change. An agency with no signed schedule is under "AA standard terms", which are the defaults.
- DMC side: a new **DMC contract schedule** covering answer time, a full confirmation binding at the stated net, confirmed-net hold time, the surcharge clause mirrored back to back, cancellation, deposit/balance/credit and child policy.
- The root repo holds templates and defaults only, never real counterparty values.

### Decision 12 — DMC price hold, no gap for AA

**DMC price hold, no gap for AA** (tech lead, S305, answer to open question 2). A DMC that confirms at a new net
must state clearly how long it holds that net (`price_hold_hours` on its contract terms; the DMC template asks for
at least 48 h). The agency's hold after a price change ends at the earlier of the agency's hold-after-change hours
(default 48) and the DMC's stated price hold, and the CRM shows that end time. A DMC that states no hold is asked
again before the price is passed on. If the DMC changes the price again, the new price passes through the same way.
AA never absorbs a difference, never pays a supplier more than the agency confirmed, and the rule is written in the
DMC template, the agency Commercial Schedule and the legal register.

### Decision 13 — data filter exception: traveller vouchers

**Data filter exception: traveller vouchers** (tech lead, S305: "the best way that causes AA no loss"). The only
place a service provider is named to the agency side is the traveller voucher or confirmation, because the
traveller presents it at check-in. It names only the place of service (hotel or service name, address, dates and
the venue's confirmation number when the venue needs it); never the DMC company, its net, contract terms, contact
or notes. The support contact and the main reference on the voucher are AA's (or the agency's). Vouchers are issued
only once the booking is fully paid and close to departure (a policy value, default 7 days before the first
service), to limit booking around AA. Data standards DM-6.11 records this as the single exception.

## Consequences

- The tech lead's rule holds: each agency and each DMC carries its own approved values, and code holds only defaults and ranges.
- Day one changes nothing. A golden test asserts that the resolved values equal today's for every agency and contract.
- Per-agency billing terms gain maker-checker, which closes today's gap.
- Every hold, quote, final quote, supplier request and cancellation records which contract, agency agreement or default set each value. Disputes and counsel review can trace it.
- AA carries no price gap: the agency's hold after a price change never outlasts the DMC's stated price hold (decision 12). For the other back-to-back mismatches (notice, cancellation fees) the warnings make them visible; the DMC and agency templates are written so that the DMC terms always cover what AA grants the agency.
- `booking.b2b.v1` 1.19 and the CRM must ship in one wave, because of the 409 change.
- More configuration surfaces. This is mitigated by adding columns only for rules that are actually negotiated, by "overridden for N agencies / contracts" on Pricing > Policy, and by a read-only explain endpoint and page ("what does agency X get for tour Y on date Z").

## Alternatives considered

Three designs were compared by an independent judge. Scores out of 60: D0 46, D1 33, D2 41.

- **D0, minimal (chosen as the base).**
  - What it is: nullable override columns on the existing tables, `partner_id` on `cancellation_policies`, a hold snapshot, and a change-request table with a guard trigger.
  - Why it won: it reuses the tables that already hold these rules, the golden test proves no day-one change, it has the best fit with existing code and the lowest effort (about 11 days), and it closes the `billing_terms` maker-checker gap.
- **D1, policy templates.**
  - What it is: `terms_templates` with pinned versions, `partner_agreements` mirroring supplier contracts, and a schedule hash.
  - Why not: it has the best legal traceability, but it is built for 10 or more agencies. It has a 7-level lookup order, a temporary second source of truth during the legacy migration, 19–23 days of work, and a "template + overrides + re-pin" screen that is harder for a non-technical owner.
  - Grafted: `doc_ref` + `schedule_hash`, and the lint guard.
- **D2, generic rule-set table.**
  - What it is: one append-only `counterparty_policy` row per rule value, with an events table and a registry.
  - Why not:
- the agency cancellation tiers would sit as untyped JSON outside `cancellation_policies`, so they cannot be pinned through `cancellation_policy_id`;
- it has two homes for some keys;
- "no owner self-approval" can block a team of 3;
- its hold extension on a price change writes `extend_reason = 'price_change'`, which `b2b_holds_extend_chk` refuses.
  - Grafted: the stale-hash 409, dated changes (`valid_from`), the registry, the explain endpoint, and the DMC confirmed-net hold warning.
- **Fixes the judge found before building:**
  - the 48 h hold must not use the extension fields;
  - `hold_max_extensions` stays 0–1 unless `b2b_holds_extended_chk` is widened;
  - `partner_tiers` has an UPDATE grant on `label` and `sort_order` only. A tier layer would need its own grant, so it is deferred.

## Migration

One contract-class migration, **bk-086** (AA-Booking `migrations/086_counterparty_terms.sql`). It is additive, re-runnable, copied byte for byte to AA-CIS-Infra `db/migrations/booking/`, and applied with DB Migrate while the job tables are idle. The root retention and schema-ownership rows come first (DM-7.1).

1. `supplier_contract_terms` gets nullable columns:
   - `request_answer_hours`;
   - `auto_accept_full_confirm`;
   - `confirmed_net_hold_hours`;
   - `surcharge_notice_days`;
   - `surcharge_free_cancel_pct`.
2. `billing_terms` gets nullable columns. Each CHECK mirrors the Param range.
   - `hold_hours`, `hold_extend_hours`, `hold_max_extensions` (0–1), `rehold_limit_per_day`;
   - `hold_after_price_change_hours`;
   - `quote_validity_days`, `quote_validity_festive_days`;
   - `deposit_due_business_days`;
   - `surcharge_notice_days` (≥ 20), `surcharge_free_cancel_pct`.
3. `cancellation_policies.partner_id` (FK `b2b_partners`, nullable). `cancellation_policies_scope_uq` is replaced by a unique index on `(channel, trip_plan_id, partner_id, valid_from) NULLS NOT DISTINCT`.
4. Basis columns, each a nullable jsonb object:
   - `b2b_holds.terms_snapshot`;
   - `b2b_quotes.terms_basis`;
   - `b2b_final_quotes.terms_basis` and `hold_kept_until timestamptz` (`b2b_final_quotes` comes from bk-083, after the dump);
   - `supplier_requests.terms_basis`;
   - `b2b_cancellations.terms_basis`.
5. A new `booking.counterparty_terms_changes` (Decision 6) plus the guard trigger on the `billing_terms` override columns.
6. Seeded policy rows `b2b_hold_after_price_change_hours` = 48 and `b2b_auto_accept_full_confirm` = true. `final_quote_free_cancel_increase_pct` moves to `RETIRED` in code, and its row stays for history.
7. Active holds at deploy get a `terms_snapshot` backfilled from today's globals (`source: default`).
8. Overrides are entered only when a signed schedule differs. Nothing is seeded per counterparty, and no column or table is dropped.

**Slices** (one PR each). S1, S3 and S4 get an independent review before merge.

| # | Repo | Slice | Est. |
|---|---|---|---|
| S0 | root | this ADR + 0023 Note S305, register rows, `booking.b2b.v1` 1.19 draft | 0.5 d |
| S1 | Booking + Infra | bk-086, DB Migrate, schema-dump PR | 1 d |
| S2 | Booking | registry, resolver, snapshot/basis at every call site, lint guard, explain endpoint, golden test | 2.5 d |
| S3 | Booking | 05/12 behaviour: 48 h hold kept, free release, retire the free cancel, stale-hash 409, auto-accept | 2 d |
| S4 | Booking | change-request API, dated apply, guard trigger, approval queue | 1 d |
| S5 | Booking web | DMC "Commercial rules" card, agency "Agreement terms" panel, Pricing > Policy relabel + override counts, case snapshot note, back-to-back warnings, explain page | 2.5 d |
| S6 | Booking + Partner | 1.19 `/terms`, hold payload, 409, `AaTermsPanel` | 2 d |
| S7 | root | agency Commercial Schedule + DMC schedule templates (EN, `.vi.md` if needed), schedule renderer + hash | 1.5 d |

Total about 13 engineer-days. Pilot critical path: S1 → S2 → S3 → S6.

## Open questions

1. **Tier layer.** Should tiers also carry terms (agency > tier > default)? Proposal: not for the pilot. Tiers keep only the discount. Add it later with its own grant.
2. **DMC holds a new net for less than 48 h.** Decided (tech lead, S305): AA bears no gap. See decision 12.
3. **Owner self-approval.** Proposal: allowed and flagged during the dev and pilot phase, and replaced by tech-lead approval at the first paying tenant.
4. **For counsel (GL-16):**
   - 8 % per market;
   - partial cancellation;
   - AA's exposure to supplier cancellation terms;
   - enforceability of a pre-confirmation auto-applied price before a schedule is signed (until then the pilot letter must carry the clause).
5. **Later:**
   - enforcing the post-confirmation surcharge per agreement ("5 sau");
   - columns for the FX surcharge, festive non-refundable and FIT full payment;
   - per-agency clause variants;
   - `net_change_on_confirm` (staff review for DMCs on firm rates) and `margin_on_price_change`.

## Note — 07/12/2026 (S307): which rule wins when the hold is kept, and when the DMC hold caps an extension

Recorded while building slice S3 (AA-1355, bk-089, contract `booking.b2b.v1` 1.20). It clarifies decisions 7c and 12
and does not change either.

- **Decision 12 wins over 7c's "never shorter".** 7c keeps the hold at `max(expires_at, now + hours)`, so a hold is
  never shortened by the agency rule. Decision 12 ends it no later than the earliest DMC price hold behind the new
  price. When both apply, decision 12 wins: the kept time may be earlier than the expiry the hold already had,
  because AA carries no gap. Each DMC's hold counts from that DMC's answer. The basis on the final quote row says which
  rule set the time (`limited_by` = agency / hold / dmc / departure).
- **The DMC hold caps an extension only after a price change.** The consequence above ("the agency's hold after a
  price change never outlasts the DMC's stated price hold") applies to the hold of a final quote. An extension is
  capped at the DMC lapse that final quote was kept on, because those are the nets inside the price the agency holds.
  Before any price is passed on (the hold still holds its provisional quote, and other suppliers may still be
  pending), no DMC hold caps an extension: the agency has seen no new price. A DMC price hold that lapses before the
  price is passed on is handled by asking the DMC again; the supplier gate blocks that price until then.
- **"Set per agency" (7c)** reads the AA default (`b2b_hold_after_price_change_hours`, editable in Pricing > Policy)
  until the per-agency agreement slice lands. The source is recorded in the basis (`default`).
- **Open for the tech lead: "a DMC that states no hold is asked again before the price is passed on" (decision
  12).** Slice S3 flags it to staff and does not block it. A block would clear: staff publish `price_hold_hours` on the
  DMC contract, withdraw the request and ask again, and the new request freezes the stated hours. But no Dev DMC
  states a hold yet, so a block would stop every final quote until each DMC contract is filled in. The options are:
  (a) block, as for a lapsed hold; (b) add a "price held for N hours" field to the supplier answer, so the gate blocks
  until it is filled in; (c) keep flagging (the current behaviour).

## Note S308 — 08/12/2026: any party size, one traveller included (business owner, Jira PR-35 item 1)

The business owner asked on 07/12/2026: "AA only runs tours that customers book, so there are no conditions or terms
on the number of people in a trip: if only 1 person asks, the trip still goes." It follows the FIT-only decision of
04/12/2026 (AA sells FIT only) and Jira PR-33 rule R1 (AA-1356: no group price, no group size). This note records how
the B2B rules apply it. It changes no decision above; it adds the party size to the rules that live on the DMC side.

- **AA has no minimum party.** No AA rule refuses, surcharges or puts on request a line for its number of travellers.
  Nothing on the agency side (Pricing > Policy, agency terms, the CRM) states a minimum.
- **A DMC may still state its own minimum.** It is recorded as the DMC wrote it (rates whose pax bands start above 1, a
  hand price list version whose rows start at 2, an add-on offer's `min_pax`) and is never the agency's condition.
  It sits with the other DMC contract terms (decision 1: one owner, one home, on the DMC side): AA settles it with
  its supplier.
- **How one traveller is priced (no invented price).** When no band holds the party and the party is below the
  supplier's smallest band, Booking prices it from that smallest band, per person or per unit as the rate is, and a
  traveller alone in a room adds the single supplement the supplier gave. The same rule serves the quote, the agency
  tariff (its 1-traveller row), the DMC package, the hand price version and the departure cost. A gap between bands or
  a party above the largest band is not this rule (still "no rate"). The real answer comes through the supplier
  request (pipeline step 3), and a different net reaches the agency as a final quote with the same margin (ADR 0023,
  decision 7 here).
- **What staff see; what the agency sees.** The quote line keeps a staff note (`price_note.party`: the DMC's minimum
  and its source), shown on the B2B desk as "Below the supplier's minimum" so staff ask the DMC to confirm it runs and
  its price. The note is not part of `price_hash` and never reaches an agency answer (decision 10, data filter). The
  CRM no longer shows "From N travellers" on AA add-ons. A new desk decline never uses `minimum_not_met`; the code
  stays readable for lines declined before.
- **Contract:** `booking.b2b.v1` 1.21 (behaviour only, no schema change).
- **Out of scope, reported:** fixed departures keep their `min_to_operate` while the departures switch
  (`b2b_fixed_departures_offered`) is off (dormant, AA-1356). CIS tour content still carries the source "Group size"
  text (for example "Min 2"), shown on the TripPlanner tour page and in agency projections; changing that content is a
  CIS content task. TripPlanner day add-on cards still show the supplier's minimum. Both are listed in the AA-Booking
  implementation note `AA-1355-fit-any-party.md`.
- **Open for the tech lead:** whether AA, rather than the DMC's smallest band, should hold a cost for a solo traveller
  (for example a "1 traveller" band filled for every DMC package), so that the provisional price of one traveller is
  closer to the final price. Today the DMC package grid already offers a "Net 1 traveller" column; when a DMC fills it,
  it prices one traveller exactly and no note is set.

## Note S308 (b) — 08/12/2026: traveller vouchers as built (decision 13), surcharges still open

How AA-Booking applies decision 13 (contract `booking.b2b.v1` 1.22, data standards DM-6.11 v1.21). It changes no
decision above.

- **What a voucher names.** The place of service only: the hotel of a hotel night (name and address), the service, the
  dates and times, the pick-up and drop-off points, and the venue's confirmation number when the DMC passed one on
  (else the supplier's own reference). The DMC company is no longer printed (1.7 printed it). AA's booking reference
  comes first, and AA's operations desk is the support contact.
- **When the agency gets it.** All four must hold: the booking is confirmed and not cancelled; it is paid in full (its
  settlement invoice lines: a `full` line, or the `deposit` and the `balance` lines, the rule of the supplier payout
  gate); no supplier booking still waits; and the first service day is at most `b2b_voucher_release_days_before` days
  away (Pricing > Policy, seeded 7 by bk-091, range 0–60, in the ops time zone). Until then the agency's answer has no
  voucher and says what it waits for and from which day. Staff always see a preview on the B2B desk.
- **The CRM's own voucher of an AA line** names "Adventure Asia", never the DMC, and is released by the agency's trip
  stage. Whether it should also wait for AA's release rule is open (below).

**Open for the tech lead (surcharges, decision 7f and open question 5).** No text yet specifies supplier surcharge
lines, so none were built:

1. Is a supplier surcharge a line of the final quote (a new final quote, same margin, its own `price_hash`), or a
   separate charge on the balance or a settlement invoice?
2. Who enters it: staff on the desk from the DMC's notice, or the DMC's answer link later?
3. Before confirmation it is already a final quote (decision 7). After confirmation, is the notice check
   (`surcharge_notice_days`) a block, or a warning to staff?
4. Above `surcharge_free_cancel_pct`, the agency may cancel for free: does Booking waive the cancellation fee itself,
   or does staff record a waiver?
5. Should the CRM's voucher of an AA line follow AA's release rule (paid in full, close to departure), by reading
   Booking's `release`?
