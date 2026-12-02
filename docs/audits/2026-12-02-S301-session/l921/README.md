# S301 lane l921 — AA-921, the LLM part of pinned examples and tenant voice summaries

Agent: Claude Code (subagent lane of the S301 orchestrator). No paid call made in the lane.

## Finding

The voice-summary drafter (S260) and its switch, approval path and Brand & voice UI (S300, CIS 510) were built. The
three open Done-when items (WM-27 paired R2 result, WM-28 approved summary with R2 results, WM-29 release-level check)
all need an R2 run of a **tenant** release. Such a run could never count: it calibrated the judge on the owner tenant's
golden items only, and one tenant holds 2 to 8 labelled items per writer (gate: >= 10 pairs, >= 3 of each label). Every
tenant release was refused at $0, so a tenant summary could never be approved through a release. WM-27's "lower edit
distance" had no measurement at all.

## Change (AA-CIS-App, branch `feat/aa-921-preference-summary-llm`, no migration)

- R2 calibrates the judge on the writer's labelled items of every owner; candidates stay the owner's.
- R2 of a tenant release measures voice: word edit distance of candidate and control to the tenant's own hand edits
  (golden `post_edit` items), plus the pinned-example carry-over count; shown on the release's Eval card.

## Trial (prepared, not run)

<= 3 golden items: 1 summary draft + an R2 run on the tenant's 2 post_edit items (~0.85 USD estimate, cap 1.5 USD).
Scripts and order: the lane scratch folder (`.tmp-session/S301/l921/README.md`, not in git).
