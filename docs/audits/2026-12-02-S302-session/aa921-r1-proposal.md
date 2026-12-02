# AA-921 — an R1 pass for the t9_blog writer: proposal

Session S302 (02/12/2026), advisory lane, docs only. No model call, no DB read, no write outside this folder.

Sources read: Linear AA-921 and its comments; S301 lane record `docs/audits/2026-12-02-S301-session/l921/` and its
scratch runbook; S301 / S300 / S271 session logs; the S271 writing-quality audit (§4.4 ladder, critic F4); root ADR 0020
(D7, Amendment S278); AA-1048, AA-900 Linear exports; AA-1169 r7 panel
(`docs/audits/2026-12-02-S301-session/aa1169-r7-panel/README.md`); CIS code: `services/writing_memory/r1_gate.py`,
`r2.py`, `releases.py`, `preference.py`, `mining.py`, `config.py`, `eval_checks.py`, `services/ground_truth/r1.py`,
`api/routers/admin_eval_runs.py`, migration 284, `docs/context/writing-memory.md`, `services/quality/writing_policy.yaml`.

## 1. What exactly blocks AA-921

The open Done-when items (WM-27 paired R2 result, WM-28 approved tenant summary with R2 results, WM-29 release-level
check) all need a **tenant release with content** for `t9_blog`. Content can only come from two producers, and both
are frozen by the R1 gate (`services/writing_memory/r1_gate.py`, ADR 0020 W0, S271 critic F4):

| Path | Frozen? | Code |
|---|---|---|
| Preference-summary drafter (the WM-28 summary, kind `preference_summary`) | **Yes** — refuses at $0 with `r1_missing` when no writer has an R1 record, and drafts only for writers that have one | `preference.admission`, `preference._preflight` |
| Mining (`writing_memory_mine`, rule candidates from signals) | **Yes** — first check of `mining.decide_run` | `mining.py` |
| A hand-written rule | No such path: there is no admin endpoint that creates a `writing_rule` row | `admin_writing_memory.py` |
| Release draft, R0, R2, shadow, approval | No | `r1_gate` docstring |
| First activation of a release with content | Yes (`r1_missing`); not needed for the AA-921 Done-when | `releases.check` |

Pinned exemplars only ride on a `rules`-class release, so WM-27 is blocked too. The S301 lane built and shipped
everything else (CIS #1778: writer-wide judge calibration and the voice measurement in R2).

## 2. What "an R1 pass for t9_blog" is in this codebase

**It is one database row, not a rule set, a release or a pre-registration:** a finished `shared.prompt_eval_runs` row
with `pipeline = 'writing_memory'`, `run_kind = 'r1'`, `verdict = 'pass'`, `writer = 't9_blog'`
(`r1_gate._R1_SQL`; the vocabulary is CIS migration 284). The gate reads the newest one per writer.

**Nothing in the code writes that row.** The R2 runner accepts only `run_kind` `r2` and `reverify`
(`r2.RUN_KINDS`); no script, job or endpoint inserts `r1`. So today the freeze can only be lifted by the break-glass
environment switch `WRITING_MEMORY_R1_GATE=off` (api and worker, all four writers at once) or by new code.

**Two meanings of "R1" live in the repo, and the bridge between them was never built:**

1. **The claim-instrument R1** (ADR 0020 D7, `services/ground_truth/r1.py`, AA-1048): judge-only calibration of a
   pinned claim instrument on human claim labels, per writer and class, bar precision ≥ 0.90 with a Wilson-95 lower
   bound ≥ 0.80 and n_pos ≥ 20 (pooled since S278). Its records are report files, not `prompt_eval_runs` rows. On
   `t9_blog` the best instrument (two-step v7) reached precision 0.73 / recall 0.88: **no_go**, AA-1048 closed
   Done-with-scope, the re-test (AA-1050) waits for real pilot pieces. This bar decides whether a gate may **hold live
   content**.
2. **The writing-memory ladder R1** (S271 audit §4.4: "R0 free, then R1 cents, then R2 paid"; "R1 judge-only
   calibration, writes measurement record"): a check that the judge which produces release evidence agrees with the
   human labels of that writer before any release evidence is trusted. The R2 runner already does exactly this
   measurement as its first block and can stop there: `--calibrate-only` (S271 W0) runs the judge on the writer's
   labelled golden items, stores `judge_kappa` and `judge_counts` (kappa ≥ 0.6 on ≥ 10 pairs with ≥ 3 pass and
   ≥ 3 fail labels, CHECK-enforced), and calls no writer. It records the result as `run_kind = 'r2'`,
   `verdict = 'informative'`.

The r1_gate docstring ties the writing-memory freeze to meaning 1. Read strictly, AA-921 stays blocked until real
agency pieces exist (AA-1050), which has no date.

## 3. Options to lift the freeze for t9_blog

| | What | Cost | Assessment |
|---|---|---|---|
| A | Strict: wait for the claim instrument to pass its bar on t9_blog (AA-1050 shadow on pilot pieces) | 0 now | AA-921 blocked with no date. |
| **B** | **Writing-memory R1 = a judge-only calibration run of the pinned R2 eval judge, recorded as `run_kind 'r1'`; `pass` iff `judge_counts`** | ~0.05–0.15 USD, cap 0.5 | Matches the audit ladder and the purpose of F4 (no writing-memory evidence from a judge that disagrees with the labels). Content-holding gates keep the ADR 0020 bar unchanged. Needs one small CIS PR. **Recommended.** |
| C | Break-glass `WRITING_MEMORY_R1_GATE=off` | 0 | Unfreezes all four writers, mining and activation at once, with no measurement. Not recommended. |
| D | Write an "advisory" r1 row from existing W5 evidence (null run `w5-null-t9-blog-v7-g150`, r7 non-inferior) | 0 | Records a pass that no calibration measured; the W5 proofs skip the kappa block. Not recommended. |

Why B is sound: in the writing-memory loop the judge does not hold content; it decides whether a release's R2 run
passes, and a human still approves and activates. The question F4 asks of that judge is agreement with the human
labels of the writer, which is what kappa measures. The S271 history shows the check has teeth: the t9_blog R2 judge
scored kappa 0.137 and then 0.000 on 18 labelled items (AA-900, 06/11); the judge prompt (eval v2, CIS 384), the
evidence cap and control pairing were fixed after that, but no t9_blog kappa has been measured since. B may fail,
and that would be a real finding.

## 4. Proposed R1 (option B) — definition, gating, code

**Definition (to record as an ADR 0020 Note and in CIS `docs/context/writing-memory.md`):**

- A writing-memory R1 record of writer W is a `calibrate_only` run of the R2 runner on W's labelled golden items
  (writer-wide since CIS #1778), judge pinned to one model and one connection (no route, no fallback), stored with
  `run_kind = 'r1'`, no release, `stop_reason = 'completed'`, `verdict = 'pass'` iff `judge_counts` (else `fail`),
  details: kappa, pairs, label counts, kappa per stratum, judge pin, golden set version, the writer-wide scope.
- It unlocks only what the gate freezes, for that writer: mining and the preference-summary drafter, and the first
  activation of a release with content. It does not let any gate hold live content (that stays on the claim-instrument
  bar, AA-1050).
- Every release still passes its own ladder: R2 `pass` (the eval run) and shadow `pass` for a `rules` release
  (`releases.evidence_problem`), maker-checker approval, one human activation click, the post-activation check.

**Gating of the record itself:** no shadow and no release (it changes no output). It is evidence only. Proposed
follow-up, not a blocker: the gate should accept an R1 record only on the active golden set version and the current
judge pin (today it reads the newest pass whatever changed since; the release `reverify` flag covers releases, not R1).

**Code (one CIS PR, $0, agent):**

- `services/writing_memory/r2.py`: `RUN_KINDS += ("r1",)`; `R2Config.validate`: `run_kind == "r1"` requires
  `calibrate_only`, no `release_id`, no `seed_fault`, `judge_model` and `judge_connection` set, `log_stage ==
  EVAL_STAGE`; at the calibrate stop, a run of kind r1 finishes with `verdict = 'pass' if judge_counts else 'fail'`
  (an r2 calibrate-only run stays `informative`).
- CLI: `--run-kind r1` (already a flag; its choices come from `RUN_KINDS`), job payload unchanged.
- Tests: refusal matrix (r1 without calibrate-only, with a release, without a pin), pass / fail verdict mapping, the
  r1_gate read picks it up, the Releases drawer stops showing `r1_missing` for t9_blog only.
- Risk class: eval evidence path → independent agent review before merge (as CIS #1778).

## 5. The rules from the AA-1169 r7 findings — where they belong

R1 contains no rules. The r7 panel (12 blogs, 0 contract text, 0 clear promises, every sample with borderline items)
recommended a non-blocking follow-up. Those patterns are **writer-prompt / policy changes for all agencies**, so they go
through the W5 proof path (a `t9_write` v14 + `writing_policy.yaml` claim examples, a pre-registered run `w5-t9-r8` on
the same 12 GATE items, about 1.4 USD like r7), not through writing memory: platform writing-memory rules can only
come from mining and need edits from ≥ 3 tenants.

Proposed rule texts (each constrains only, under the 280-character lint limit, no tenant text):

1. **Place words:** "In the title, meta description and headings, keep the source's place word for each stop
   ('near', 'outside', 'on the way to'). Never move a place, view or camp closer to another place than the source
   does." (t9b-006, 008, 020, 033)
2. **Day framing:** "Describe a day by what the source lists for it. Do not say a day is spent doing one thing, begins
   or ends somewhere, or includes an overnight unless the source says so." (t9b-028, 033, 025, 020)
3. **Trip-wide labels:** "Do not label the whole trip by one mode or activity ('by bicycle', 'safari trip') unless
   every day in the article's scope supports it." (t9b-014, 033, 029)
4. **Scope:** "Stay inside the article's day range. Do not close on a place or day outside it." (t9b-019, 029, 034)
5. **Brief words stay internal:** "Words from the brief and status labels ('anchor', 'included', 'available') are
   for planning only. Write what the traveller does, not how the article is built." (t9b-008, 019, 020, 028)
6. **No SEO talk:** "Never write about keywords, searches or what people look for online in the article body or FAQ."
   (t9b-033)
7. **Audience framing:** "Use family, group or private framing only where the brand pack's audience fields or the
   source state it." (t9b-014; ADR 0020 D14)

Rules 1, 2, 4 and 7 restate existing policy (D1, D14, D15, F12 scope) more concretely for metas and headings, where
r7 shows the drift; 3, 5 and 6 are new. Add a claim example per rule to the policy contradiction suite before the r8
run (fictional places, like the `scp-*` rows), so the run has a $0 regression check first.

## 6. Paid runs after R1, with cost

Numbers from the ledger figures recorded in audits: t9_blog writer 0.056 USD per blog (r7, `t9_write` v13); R2 judge
on t9_blog 44–70 calls for 0.054–0.087 USD per run (AA-900, S271); S301 lane estimates for the AA-921 steps.

| Step | What | Estimate | Cap |
|---|---|---|---|
| R1 | Calibrate-only run, t9_blog, pinned judge, ~18–25 labelled items | 0.05–0.15 USD | 0.5 USD |
| A | One voice-summary draft (synthetic tenant, t9_blog), after the setting is switched on (maker-checker) | 0.002–0.02 USD | in the run's $1 cap |
| B | R2 voice trial on the tenant's 2 `post_edit` items (2 candidates + 2 voice controls + writer-wide calibration), `--sample-ids`, informative | ~0.85 USD (S301 lane) | 1.5 USD |
| WM-28 | Full tenant R2 (~7 items × 2 writes × 0.056 + judge) | ~1.0–1.3 USD | 3 USD (the runner allows ≤ 10) |
| WM-28 | Shadow, t9_blog size 20 real inputs × ~0.056 (fewer real inputs on Dev → informative, cheaper) | ~0.5–1.2 USD | 2 USD (the runner allows ≤ 7) |
| **Total** | | **~2.4–3.6 USD** | **≤ 7.5 USD** |

All within the tech lead's S301 ceiling for AA-921 (20 USD) and the writing-memory month cap
(`cis.writing_memory.month_cap_usd`, 25 USD default; read month spend before each step). The r8 proof of section 5
(~1.4 USD, D12 T9 cap 15) is separate and optional.

If R1 fails (kappa < 0.6): stop, no further spend on AA-921; run `kappa_diag` on the R1 run ($0) for the confusion
matrix and threshold counterfactuals; bring the result to the tech lead (choices then: label more t9_blog items, try
the second D7 candidate judge, or accept option A and park AA-921).

## 7. What the orchestrator can do at 0 USD today

There is no admin click or script that creates an R1 record today (section 2). At $0 the orchestrator can:

1. **Read the gate state** — admin: Writing Lab › Writing memory › summary (`mine_trigger.r1`: switch, writers with a
   record, frozen writers); Writing Lab › Eval runs, filter writer `t9_blog`, run kind `r1` (expect none). Or the S301
   check script `.tmp-session/S301/l921/aa921_s301_check.py` over S3-mediated ECS exec (api task, `DATABASE_URL`).
2. **Size R1 with a DRY RUN** (ECS exec on the api or worker task; plan + estimate only, no job queued):
   `python -m services.writing_memory.r2 --writer t9_blog --calibrate-only --judge-model gpt-6-luna-openai --judge-connection openai-direct --cap-usd 0.5 --requested-by s302-aa921-r1`
   Read `calibration_judged_items`, the label counts, `estimate` and `would_refuse` (expect `[]`; a refusal "calibration
   cannot be measured" means fewer than 10 labelled items or fewer than 3 of a label, which ends option B before any
   spend).
3. **Look at the last stored t9_blog kappa** — `scripts/aa919/kappa_diag.py --writer t9_blog --limit 4` (read-only,
   exec'd as the file says); it shows whether any stored t9_blog R2 calibration exists after the S271 fixes.
4. **Build the CIS PR of section 4** (code + tests + review), and the ADR 0020 Note.

Then, after the tech lead's yes and the merge + deploy: the same command as step 2 with `--run-kind r1 --enqueue`
(paid, cap 0.5 USD), and the S301 l921 runbook steps 3–9 if it passes.

## 8. Decisions for the tech lead

| # | Question | Proposed answer |
|---|---|---|
| 1 | Define the writing-memory R1 as a judge-only calibration run of the pinned R2 eval judge (kappa ≥ 0.6 on ≥ 10 labelled items, ≥ 3 of each label), recorded as `run_kind 'r1'`, separate from the claim-instrument bar that governs holding live content? | **Yes**, recorded as an ADR 0020 Note; content-holding gates unchanged. |
| 2 | Run R1 for t9_blog with the judge pinned to GPT-6 Luna on the OpenAI API (the claim instrument's model, allowed for the check role by D16), cap 0.5 USD, then the AA-921 runs (total ~2.4–3.6 USD, caps ≤ 7.5 USD) inside the S301 ceiling of 20 USD? | **Yes**; stop at the first failed step and report. |
| 3 | Send the r7 borderline patterns (section 5, rules 1–7) to the T9 writer prompt through one W5 proof `w5-t9-r8` (~1.4 USD, cap 2) rather than through writing memory? | **Yes**, after AA-921, as the AA-1169 follow-up. |
