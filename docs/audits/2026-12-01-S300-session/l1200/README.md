# S300 lane l1200 — AA-1200 (planner search floor, Jobs principals, copy fixes)

Agent: Claude Code (subagent of the S300 orchestrator).

## Measurement for the search floor default (01/12/2026, Dev)
Script `.tmp-session/S300/l1200/measure_search_similarity.py`, run once in the CIS api container: one Cohere Embed v4
call (8 invented queries, `search_query` input type, cost 4e-06 USD, ledger stage `adhoc_aa1200`), then nearest
`geo.tour_place` rows. Cosine similarity:

| Query kind | Length | Top 1 | Top 10 | Top 60 |
|---|---|---|---|---|
| random letters | 5 | 0.278 | 0.218 | 0.192 |
| random letters | 13 | 0.262 | 0.240 | 0.220 |
| random letters | 17 | 0.246 | 0.212 | 0.180 |
| real | 18 | 0.476 | 0.424 | 0.330 |
| real | 12 | 0.437 | 0.376 | 0.332 |
| real | 11 | 0.440 | 0.394 | 0.313 |
| real | 7 | 0.494 | 0.438 | 0.408 |
| real | 8 | 0.463 | 0.405 | 0.291 |

Vietnamese, same method (script `.tmp-session/S300/l1200/measure_search_similarity_vi.py`, cost 6e-06 USD): 6 real
queries ("chùa cổ", "ẩm thực đường phố", "leo núi", "biển đẹp", "chợ nổi", "làng nghề") and 3 Vietnamese-looking random
queries. Top-1 cosine similarity:

| Query kind | Top 1 |
|---|---|
| random (3) | 0.320, 0.260, 0.329 |
| real (6) | 0.417, 0.420, 0.371, 0.324, 0.355, 0.350 |

Real Vietnamese top-10 values are 0.280-0.382. The two groups overlap, so no single floor separates them, and 0.35 would
empty 3 of the 6 real queries.

Defaults chosen (CIS 511): `tripplanner.search.min_similarity` = 0.35 (English and the default) and
`tripplanner.search.min_similarity_vi` = 0.30 (the Vietnamese planner). The Vietnamese floor fails open by design:
some random Vietnamese-looking words still show places, and a real Vietnamese query never gets the empty state.

## Branches
- AA-CIS-App `fix/aa1200-job-principals` (Q9 + settings area name), `chore/aa1200-cis511-search-threshold` (CIS 511),
  `chore/aa1200-kit-copy-check` (Q10 kit copy check).
- AA-CIS-Infra `chore/aa1200-cis511-copy`.
- AA-TripPlanner-Web `feat/aa1200-search-threshold`.
- AA-Booking `fix/aa1200-copy`; AA-Partner `fix/aa1200-studio-copy` (Q10).

Live screenshots are added after deploy (Dev `/plan` random-letter query, Jobs "By" column, Booking and CRM copy).
