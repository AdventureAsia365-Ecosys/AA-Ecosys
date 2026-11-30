# booking.assortment.v1 — the per-agency assortment of AA tours (AA-Booking → AA-CIS-App)

Which AA tours one agency sees and sells (root ADR 0019 b15 as amended S299, S295 pricing decision D2, AA-1189 D2).
AA-Booking owns the rules with the agency's other commercial terms (tier, rate cards, tariff); staff change them in
Booking admin (Pricing → Agency tiers → Commercial) with a second person. Booking applies them itself to everything it
answers an agency (booking.b2b.v1 1.13, including `GET /assortment` for the partner CRM) and publishes them here for
the CIS Content studio. Readers never write the rules and never keep a copy.

| | |
|---|---|
| View | `booking.v_tenant_assortment_v1` (Booking migration `bk-079`, AA-1189 D2), owner `bk_owner`, `security_barrier` |
| Readers | role `cis_app` (CIS `shared/booking_assortment.py`: `GET /v1/tours/pool`, `GET /v1/marketplace`, `POST /v1/tours/pool/{id}/rewrite`; read on the main pool), `SELECT` + `USAGE` on schema `booking`, nothing else of `booking` (AA-CIS-Infra `db/owners.yaml` consumer grant, isolation probe cell `consumer.contract_grants.bk-079`); role `booking` itself |
| Key | `tenant_id` = the CIS tenant of the agency (`booking.b2b_partners.tenant_id`) |
| Rows | one per rule in force of each **restricted** agency (allow-list mode, or at least one allow / deny rule); an allow-list agency with no rule has one row with `scope` NULL. **An agency with no row sees every tour.** |

## Columns

| Column | Type | Meaning |
|---|---|---|
| `tenant_id` | uuid | the agency's CIS tenant |
| `mode` | text | `all` (every tour not denied) or `allow_list` (only allowed countries and tours); the same on every row of a tenant |
| `scope` | text, null | `country` or `trip_plan` (one tour); NULL on the single row of an allow-list agency without a rule |
| `country_code` | text, null | ISO 3166-1 alpha-2 of a country rule: the tour's catalogue country (`catalog.v_country` of `catalog.v_tour.country`; in CIS `raw_tours.country_iso2`) |
| `source_system` | text, null | `cis` on a tour rule |
| `source_id` | text, null | the catalogue key of a tour rule (`catalog.tour.v1`; in CIS `COALESCE(raw_tours.source_group_id, raw_tours.tour_id)::text`) |
| `effect` | text, null | `allow` or `deny` |
| `approved_at` | timestamptz | when the rule (or the mode) was approved |

## Rule

A tour is offered to the agency when, in this order:

1. a **tour** rule names it: `allow` → offered, `deny` → not;
2. else, when the tour has **no known country** (no catalogue country, or one that does not resolve to ISO-2) and the
   agency denies **any** country: not offered (`country_unknown`, fail closed);
3. else a **country** rule names its country: `allow` → offered, `deny` → not;
4. else the **mode**: `all` → offered, `allow_list` → not.

Readers resolve the country with a stable key where they have one (CIS `raw_tours.country_iso2`; the CRM cache
`country_code`); Booking reads `catalog.v_tour.country`, a `catalog.v_country` name (CIS 288), and logs and counts the
tours that do not resolve.

| mode | country rule | tour rule | offered |
|---|---|---|---|
| all | — | — | yes |
| all | deny (its country) | — | no |
| all | deny (its country) | allow | yes |
| all | — | deny | no |
| allow_list | — | — | no |
| allow_list | allow (its country) | — | yes |
| allow_list | allow (its country) | deny | no |
| allow_list | — | allow | yes |
| all | deny (another country) | — (tour has no known country) | no (`country_unknown`) |
| all | deny (another country) | allow (tour has no known country) | yes |
| all | allow (another country) | — (tour has no known country) | yes |
| allow_list | — | — (tour has no known country) | no |

## Rules of the contract

- Never a staff identity, a note, a price or a rule id: only what a reader needs to filter.
- Columns are **append-only**; a change of meaning is `booking.assortment.v2` (a new view).
- A reader treats `UndefinedTable` / `InsufficientPrivilege` as "no restriction" (the view not deployed yet) and logs
  it; any other read error is an error (an entitlement read never fails open silently). No row = every tour.
- Changes are in force at approval (no dated rules in v1). Inherited rules (`inherit`, the removal of a rule) are not
  listed.
