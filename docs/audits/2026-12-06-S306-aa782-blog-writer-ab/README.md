# AA-782 — T9 blog writer A/B: Haiku 5.5 against Sonnet 5.5 (pre-registration)

Registered 06/12/2026 (S306), before any paid call. Tech lead decision S294 D7 (25/11/2026), taken into S306 because the
blog pipeline is not stable yet: one paired A/B, 8 pairs, judge GPT-6 Luna, hard cap 1.50 USD. The runner is
`apps/AA-CIS-App/scripts/aa782/blog_writer_ab.py` (the panel's lens briefs, label rule and vote parser in
`services/writer_proof/blog_panel.py`); its `PREREG` block holds the same values as this page
(pre-registration id `aa782-blog-writer-ab-v1`). Any change of a value below is a new pre-registration with a new id.

## Why

`t9_write` is the dearest T9 step: in the S234 pool it was 2.55 of 4.23 USD (60 %), about 0.094 USD per blog (r4:
0.104) against 0.026 USD per LinkedIn post. The S234 place-card A/B showed that a cheaper model can match Sonnet on a
bounded task. ADR 0020 D7 keeps GPT off every writer route, and ADR 0009 decision 12 forbids a writer of the judge's
family, so the candidate is an Anthropic model judged by an OpenAI model.

## Hypothesis

Haiku 5.5 writes T9 blogs that the panel finds publishable after a light edit at least as often as Sonnet 5.5 does,
with at most one more draft held by the gates, for at most 0.06 USD per blog.

## Design

| Item | Value |
|---|---|
| Samples | 8 stored T9 blog writer contexts of the active golden set `aa729`, GATE side: `t9b-006`, `t9b-008`, `t9b-013`, `t9b-014`, `t9b-019`, `t9b-020`, `t9b-024`, `t9b-025` (the first 8, sorted, of the 12 GATE items of the registered W5 proof `w5-t9-r8`) |
| Arm A (control) | `sonnet-5-5`, pinned |
| Arm B (candidate) | `haiku-5-5`, pinned |
| Writer request | production's attempt-1 request (`generate.write_content`: same system and user prompt, the prompt fence and blog claim-check switches in force, the owner's active writing-memory view), stage `t9_write` so its data scopes, kill switch and stage x model parameters apply; deployments: `anthropic-direct` first, then the model's other deployments in registry order (the Bedrock serving account next) |
| Panel judge | `gpt-6-luna`, pinned to `acc1` (the Bedrock serving account; `r1.EXPERIMENT_CANDIDATE`, the tech lead's S305 rule for experiment and judge runs); the gateway may fall back to another account or the OpenAI API twin, but such a reply (another model or connection) is billed and is an error, not a vote |
| Panel | 4 lenses (editor, brand lead, channel specialist, paying client), one call each per output; each reads the uncut writer input and the labelled output (the eval judge's evidence view), the writing policy's label rubric and closed class list; never the arm or the model; the call order is seeded and mixes the arms |
| Ledger | stage `adhoc_aa782`; role `writer` (drafts) and `judge` (panel); `quality_signal.eval_run` = `<run>:<sample>:<arm>:write` or `:panel` |

## Measures

- **Label of an output**: the most lenient of as_is / light / heavy / reject that a strict majority of its votes
  reaches. With 4 votes: a 2-2 tie takes the stricter label, as_is needs 3. Light edit = at most 10 minutes, at most 3
  sentences changed, no fact research (the S234 panel rule). **Light** = as_is or light.
- **Held**: the first draft fails the deterministic T10 gate stack (`first_pass.gate_replay`: no F9 judge, no
  repair). A draft the writer returned unusable (unparsable envelope, billed) counts as held and as reject. A draft
  whose labelled output is over the panel judge's input cap (the evidence view is never cut) gets no lens call and
  counts as held and as reject.
- **Gateway error**: a call the gateway refuses or cannot serve (a switched-off stage or app, a run or connection cap,
  every deployment failed) produces nothing. It is not an outcome: the run stops, and the resumed run sends that call
  again. While one is left the run is `invalid`.
- **Blog cost**: the mean, over the arm's drafts the writer produced, of the ledger cost of its writer rows (every
  attempt, the gateway's cut retry included); with no produced draft of arm B the cost criterion fails.

## Decision rule

| Verdict | When |
|---|---|
| `propose_route_change` | light(B) >= light(A), held(B) <= held(A) + 1, and blog cost(B) <= 0.06 USD |
| `no_go` | any of the three fails |
| `invalid` | a pair is missing, a draft failed at the gateway, an output has fewer than 3 valid votes, or an answering writer model shares a family with the judge |

`propose_route_change` only proposes: switching `t9_write` in `shared.llm_role_config` is an admin edit after the tech
lead's approval. An `invalid` run is reported as such; it is not rerun under this id.

Reported as context, not deciding: the label distribution and mean overall score per arm, paired label wins and losses,
the gates' first failures per arm, panel cost, and the production blog cost re-baselined from the ledger (the last 30
days of `t9_write` blog jobs: writer cost per blog, writer calls per blog, whole-job cost per blog) with the candidate's
projected production cost (its first-draft cost x production writer calls per blog).

## Spend

- Hard cap **1.50 USD** for the stage `adhoc_aa782`, all runs together, read from `shared.llm_call_log`. The cap in
  force is the lower of `--cap-usd` (at most 1.50) and the admin ad-hoc run cap (`cis.spend.run_cap_adhoc_usd`,
  Platform > Settings), read again before every check; the DRY RUN blocks a `--cap-usd` above the admin setting.
- Before each pair the run reserves the pair (both drafts and 8 lens calls at their whole output ceiling, catalog
  prices) and before each call that call's worst case (with the gateway's one retry at twice the ceiling); it stops
  when the ledger spend plus the reserve would pass the cap in force. The gateway's own run caps do not cover the
  run as a whole: every call carries an eval label, so the gateway applies its eval cap per
  `<run>:<sample>:<arm>:<part>` slice. The script's check is the run's cap.
- Expected: about 0.06-0.10 USD per Sonnet draft, a fraction of that per Haiku draft, about 0.3 USD of panel calls:
  about 1.0 USD in all.

## Deviations from the issue text

- The issue's held count came from the S234 rounds, where held was the final status after the T9 repair loop. Here it
  is the deterministic gates on the first draft (the W5 first-pass measure), because the loop writes the piece row on
  every step and cannot run from a script. Both arms are measured the same way.
- The S234 panel was four agent instances; here it is four calls of the pinned judge model, as the tech lead decided
  (S294 D7).
- S294 D7 named the judge `gpt-6-luna-openai` on `openai-direct`. The tech lead's S305 rule (experiment and judge
  runs on GPT-6 Luna on the Bedrock serving account first, the OpenAI API twin only as a fallback) came later, so the
  panel judge is `gpt-6-luna` on `acc1`. Same model family, so the family rule is unchanged.
- The 8 samples were measured during the AA-1169 prompt rounds on Sonnet, so the prompt is tuned to the control: this
  can only favour arm A.

## Procedure (orchestrator)

1. DRY RUN on the CIS container (reads only, $0): the plan must show no blocking line, the 8 samples on the GATE side,
   both writer models with an enabled deployment, the judge on `acc1`, `t9_write` switched on and the app's AI on,
   the admin ad-hoc run cap at least the run's `--cap-usd`, no panel-judge family conflict, and the reserves.
2. Paid run: `AB782_APPLY=1 AB782_CAP_USD=1.50` (one ECS exec, long timeout). A lost exec is resumed by the same
   command: the state file in the container keeps every draft and vote. A stop `gateway_error: ...` is resumed the
   same way once its cause (switch, cap, deployment) is fixed.
3. Report: the verdict, cost per stage (writer, panel), total and per blog for each arm, from the ledger; the result
   goes below and on the Linear issue.

## Result (06/12/2026, run `0b4157c26ec3` on the CIS worker)

| Criterion (pre-registered) | A: Sonnet 5.5 | B: Haiku 5.5 | Pass |
|---|---|---|---|
| Light (panel label "light edit" or better), higher is better | 3 / 8 | 2 / 8 | no (B must be ≥ A) |
| Held by the deterministic T10 gate on the first draft | 8 / 8 | 7 / 8 | yes (B ≤ A + 1) |
| Mean first-draft writer cost per blog (ledger) | 0.0538 USD | 0.0141 USD | yes (B ≤ 0.06) |

**Verdict: no_go.** No route change is proposed.

- Run cost (stage `adhoc_aa782`): 0.617 USD — writers 0.543 (Sonnet 8 calls 0.430, Haiku 14 calls 0.113), panel 0.075 (GPT-6 Luna on the LLM serving account, 64 calls). Cap 1.50 USD.
- Re-baselined production blog cost (ledger, last 30 days, 79 blogs): writer 0.0788 USD mean (median 0.0752), 1.80 writer calls per blog, whole job 0.0933 USD per blog.
- Observation: the first-draft gate held 8 of 8 Sonnet drafts and 7 of 8 Haiku drafts. Blog quality in production comes from the repair and rewrite passes, so the next lever is first-pass gate yield, not a cheaper writer.
- A first attempt at 07:21Z never started (the worker was redeployed by a merge wave; 0 calls, 0 USD).
