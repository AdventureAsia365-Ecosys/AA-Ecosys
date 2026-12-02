# AA-1136: M7 after one warn week, and the block-vs-warn decision for `notes-present`

Session S302 (02/12/2026), read-only measurement. No push, no merge, no workflow run, no setting changed.
Ops calendar item OC-065. Sources: Linear AA-1136 and its comments, `docs/implementation-notes/AA-1136.md`
(measuring plan M1-M8, S292 log-week readout), `tools/sync/change_guard.py`, `tools/sync/hookio.py`,
`.claude/settings.json`, `.github/workflows/change-guard.yml` of the five child repos, git history of the six repos
(fetched 02/12 ~14:30 ICT), `gh pr list` / `gh pr view` / check-run annotations (read-only), and the local hook log
`.tmp-session/hooklog.jsonl` (`change_guard.py report`).

## 1. What is measured

**The guard.** `tools/sync/change_guard.py` (root repo) classifies changed files: code (`.py .ts .tsx .js .jsx .mjs
.cjs .sh`), schema (`.sql .tf .tfvars .hcl`), tests, implementation notes (`docs/implementation-notes/<ISSUE>[-lane].md`
or a session note `S<nnn>-<slug>.md`). Two findings:

- `no-note`: code or schema changed and no note of the PR's issue changed, no `No note needed: <reason>` waiver.
- `no-test`: code changed and no test file changed, no `No test needed: <reason>` waiver.

It runs in three places:

| Place | Mode during the week | Who it can reach |
|---|---|---|
| Claude Code `PostToolUse` + `Stop` (root `.claude/settings.json` line 21, `AA_SYNC_HOOKS=warn`) | warn | the main session only |
| Claude Code `SubagentStop` (lane agents) | log (`hookio.mode()`: warn acts as log without `AA_SYNC_HOOKS_SUBAGENT`) | nobody |
| CI `change-guard.yml`, jobs `change guard notes-present` / `change guard test-cochange` (CIS, Booking, Partner, TripPlanner, Infra) | warn annotation, job always green, not a required check; skipped on `bot/*`, `release-please--*`, `dependabot/*` branches and on `merge_group` | whoever opens the PR's checks page |

The root repo has no CI change guard; only the session hooks cover it.

**M7** (written before the log week, `docs/implementation-notes/AA-1136.md`): the uncovered-commit rate on the default
branch for the week after `AA_SYNC_HOOKS=warn` (code or schema commits with no implementation-note change and no
waiver, `change_guard.py commits`). Pass: <= 15 % in every app repo and at least halved against M6. Block for
`notes-present` needs M7 pass, M5 <= 10 %, and the tech lead's yes.

**Window.** Warn was switched on by root #1003, merged 25/11/2026 08:59 ICT. Warn window = 25/11 09:00 ICT to
02/12 ~14:30 ICT (7 days). The baseline window recomputed the same way is 19/11 00:00 to 25/11 09:00 ICT. Every
default-branch commit is one squash-merged PR, so "commit" and "PR" are the same unit below.

## 2. Numbers per repo

### 2.1 Strict M7 (the guard's own `commits` command, as defined)

| Repo | M6 (S292 readout) | Baseline recomputed (19/11-25/11) | **M7 warn week** | <= 15 %? | Halved vs M6? |
|---|---|---|---|---|---|
| AA-CIS-App | 32.5 % | 26/83 = 31.3 % | **13/83 = 15.7 %** | no (just over) | yes (-52 %) |
| AA-Booking | 36.0 % | 17/50 = 34.0 % | **14/40 = 35.0 %** | no | no |
| AA-Partner | 29.4 % | 9/35 = 25.7 % | **11/38 = 28.9 %** | no | no |
| AA-TripPlanner-Web | 46.7 % | 6/15 = 40.0 % | **8/20 = 40.0 %** | no | no |
| AA-CIS-Infra | 85.1 % | 82/98 = 83.7 % | **51/80 = 63.8 %** | no | no |
| AA-Ecosys (root) | 59.1 % | 13/25 = 52.0 % | **11/26 = 42.3 %** | (not an app repo) | no |

As written, **M7 fails**.

### 2.2 Without the mechanical false positives (section 4)

`commits` counts bot commits that no human or agent writes notes for: release-please version bumps, `bot/kit-sync`
copies of the CIS UI kit, `bot/*` migration copies into Infra, plus three agent-opened kit-sync PRs. Taking them out of
both numerator and denominator ("agent-made" PRs):

| Repo | Baseline agent-made | **Warn week agent-made** | of which the note came in a later PR of the same issue | Uncovered at the end of the week | `no-test` (agent-made) |
|---|---|---|---|---|---|
| CIS | 25/82 = 30.5 % | **11/81 = 13.6 %** | 10 | 1/81 = 1.2 % | 1/81 = 1.2 % |
| Booking | 17/50 = 34.0 % | **8/34 = 23.5 %** | 4 | 4/34 = 11.8 % | 2/34 = 5.9 % |
| Partner | 9/35 = 25.7 % | **5/32 = 15.6 %** | 2 | 3/32 = 9.4 % | 1/32 = 3.1 % |
| TripPlanner | 6/15 = 40.0 % | **3/15 = 20.0 %** | 0 | 3/15 = 20.0 % | 1/15 = 6.7 % |
| Infra | 20/36 = 55.6 % | **13/42 = 31.0 %** | 2 | 11/42 = 26.2 % | 6/42 = 14.3 % |
| root | 13/25 = 52.0 % | **11/26 = 42.3 %** | 1 | 10/26 = 38.5 % | 4/26 = 15.4 % |

Mechanical commits removed in the warn week: CIS 2 (release-please), Booking 6 kit-sync, Partner 6
kit-sync, TripPlanner 5 kit-sync (each including one agent-opened kit sync), Infra 38 migration copies. In the baseline week: CIS 1 release, Infra 62 migration
copies.

Even on this fairer count only CIS is under 15 % and halved. Booking, Partner and TripPlanner improved but stay above
15 % (TripPlanner on 15 PRs, a small sample). "Note came later" means the issue's note was changed by a later PR
before 02/12; in the baseline column that look-ahead runs to 02/12 as well, which flatters the baseline.

### 2.3 Did the warning reach anyone?

From the hook log (`change_guard.py report --since 2026-11-25T02:00`, 3,764 events, 0 errors; wall p95: PostToolUse
108 ms, Stop 157 ms, SubagentStop 132 ms, all inside the M2/M3 budgets):

- **Stop in warn mode said a change-guard reminder 2 times in the whole week** (2 of 570 warn-mode Stop events had a
  finding). The main session rarely writes code itself.
- **SubagentStop, where lane agents finish, logged 33 findings and said none** (log by design, S292).
- 12 more Stop findings came from sessions still running the old `log` setting (settings load at session start).
- **CI annotated correctly but nothing reads the annotation.** Sampled uncovered PRs CIS #1769, #1700, Booking #364,
  #374, Partner #434, TripPlanner #329, Infra #1040: each has the `notes-present` warning annotation, the job is green,
  and the PR merged through the queue.

So the warn week did not test "do reminders change behaviour": the reminder had almost no delivery channel to the
agents that write the code. The drop in CIS (30.5 % to 13.6 %) and the smaller drops elsewhere cannot be credited to
warn mode; the mix of work changed too (CIS had about half as many migration-only PRs as in the baseline week: 10 against 22 uncovered ones whose note came later).

## 3. Uncovered PRs in the warn week (agent-made, plus agent-opened kit syncs)

Bot PRs (`bot/kit-sync`, `bot/*` migration copies, release-please) are left out here; they are listed in section 4.
"Note later" = the issue's note changed in a later PR; "note not updated" = the issue has a note on main that this PR did
not touch; "no note file" = no note exists for any `Refs` id of the PR.

| PR | Finding | Refs | Code / schema changed | Why uncovered |
|---|---|---|---|---|
| CIS#1686 | no-note | AA-1154 | ops_assist_settings.py, migration 487 | migration-only PR, note later (AA-1154.md) |
| CIS#1690 | no-note | AA-1141 | ops_thresholds.py, migration 488 | migration-only PR, note later |
| CIS#1691 | no-note | AA-1178 | lanes.py, migration 489 | migration-only PR, note later |
| CIS#1696 | no-note | AA-1154 | ops_assist_settings.py, migrations 490-491 | migration-only PR, note later |
| CIS#1698 | no-note | AA-1142 | ops_external_settings.py, migrations 492-493 | migration-only PR, note later |
| CIS#1700 | no-note | AA-1180 | migration 494 | migration-only PR, note later |
| CIS#1712 | no-note | AA-1166 | redteam_run.py | fix, lane note later (AA-1166-t2-...) |
| CIS#1728 | no-note | AA-1054 | pilot_fence_settings.py, migrations 495-496 | migration PR, note later |
| CIS#1730 | no-note | AA-1191 | currency.py, migrations 497-498 | migration PR, note later |
| CIS#1769 | no-note | AA-1091 | ReferencePricesConsole.tsx, referencePrices.ts | fix, note not updated |
| CIS#1776 | no-note | AA-1169 | trip_claim_settings.py, settings_keys.py, migration 515 | migration PR, note later |
| Booking#347 | no-note | AA-1191 | invoices.py, AgencyBillingView.tsx +1 | fix, note not updated |
| Booking#348 | no-note | AA-1061, AA-1187 | migration bk-077 | migration-only PR, note later |
| Booking#352 | no-note | AA-1189 | migration bk-078 | migration-only PR, note later |
| Booking#355 | no-note | AA-1189 | VersionsDrawer.tsx, WorkbenchView.tsx +3 | fix, note later |
| Booking#356 | no-note | AA-1189 | migration bk-079 | migration-only PR, note later |
| Booking#364 | no-note | AA-1189 | assortment.py, CommercialView.tsx +2 | fix, note not updated |
| Booking#367 | no-note | AA-1199 | BottomNav.tsx | fix, note not updated |
| Booking#369 | no-note, no-test | AA-1200 | scripts/pre-push.sh | CI wiring chore, note not updated |
| Booking#374 | no-note, no-test | AA-994, AA-1217 | 9 files under frontend/ui/core/ | **false positive**: agent-run kit sync (copy of the CIS canonical kit) |
| Partner#394 | no-note | AA-1011 | migration crm-089 | migration-only PR, note later |
| Partner#417 | no-note | AA-1186 | aa1166_redteam_crm.py | fix, note not updated |
| Partner#421 | no-note | AA-1189 | migration crm-091 | migration-only PR, note later |
| Partner#434 | no-note | AA-1199 | BrandTab.tsx, BellMenu.tsx | fix, note not updated |
| Partner#435 | no-note, no-test | AA-1200 | scripts/pre-push.sh | CI wiring chore, note not updated |
| Partner#444 | no-note, no-test | AA-1217 | 9 files under web/app/_kit/core/ | **false positive**: agent-run kit sync |
| TripPlanner#311 | no-note | AA-1186 | backend/assembly/redteam.py | fix, note not updated |
| TripPlanner#322 | no-note | AA-1181 | StaticMap.tsx, staticMap.ts | fix, note not updated |
| TripPlanner#324 | no-note, no-test | AA-994, AA-1217 | frontend/eslint.config.mjs, ui/core/eslint-kit.mjs | **false positive**: agent-run kit sync (one consumer config file) |
| TripPlanner#329 | no-note | AA-1041 | DayList.tsx | fix, note not updated |
| Infra#1027 | no-note | AA-1179 | two db/scripts run-scripts | one-off run-script, no note file |
| Infra#1040 | no-note | AA-1111 | modules/api_gateway/main.tf, environment/booking.tf | Terraform fix, lane note later |
| Infra#1043 | no-note, no-test | AA-1061 | db/rls_catalogue_rules.py | copy of the CIS allowlist (copy class), note later |
| Infra#1053 | no-note, no-test | AA-1196 | db/scripts/aa973_b2b_seed.py | one-off run-script toggle |
| Infra#1054 | no-note, no-test | AA-1196 | db/scripts/aa973_b2b_seed.py | one-off run-script toggle back |
| Infra#1066 | no-note, no-test | AA-1191 | db/scripts/aa1191_vnd_dry_run.py | one-off read-only run-script |
| Infra#1075 | no-note | AA-1186 | db/scripts/aa1186_redteam_ai_toggle.py | one-off run-script |
| Infra#1077 | no-note | AA-1186 | db/scripts/aa1186_redteam_ai_toggle.py | one-off run-script toggle back |
| Infra#1078 | no-note, no-test | AA-838 | db/scripts/aa838_s291_savepoint_counts.py | one-off run-script |
| Infra#1080 | no-note | AA-838 | 4 db/scripts deleted, 1 changed | clean-up of one-off scripts |
| Infra#1091 | no-note | AA-1189 | db/isolation_probe.py, db/rls_catalogue_rules.py | RLS allowlist entry, no note file |
| Infra#1097 | no-note, no-test | AA-1189 | db/scripts/aa1189_quote_pin_check.py | one-off read-only run-script |
| Infra#1103 | no-note | AA-1004 | accounts/management/organization.tf, rcp.tf +2 | Terraform feature, lane notes exist, none updated |
| root#1012 | no-note | AA-1103 | tools/github/ship_common.py | tool change, note later |
| root#1013 | no-note, no-test | AA-1142 | tools/ops/external_checks.py | tool inside a docs PR, no note file |
| root#1038 | no-note | AA-1024 | tools/linear/linear_export.py | tool inside a session-close PR |
| root#1060 | no-note | AA-1182 | tools/security/dsn_new_password.py | tool inside a docs PR, no note file |
| root#1065 | no-note | AA-1191 | tools/ops/aa1191_vnd_dry_run.py | tool inside a docs PR, no note file |
| root#1069 | no-note | AA-1054, AA-1183 | tools/security/rotation_check.py +1 | fix, note not updated |
| root#1073 | no-note | AA-1186 | tools/security/aa1186_redteam_pair.py | tool inside a docs PR, no note file |
| root#1074 | no-note | AA-1192 | tools/github/ci_hygiene.py, ship_common.py | tools inside a docs PR |
| root#1086 | no-note, no-test | AA-1181, AA-1189, AA-1195, AA-1197 | tools/uat/lib/signin.cjs | tool inside a session-close PR |
| root#1099 | no-note, no-test | AA-1199 | tools/uat/aa1199-a11y-capture.cjs | capture script, no note file |
| root#1100 | no-note | AA-1024 | tools/github/ship_wave.py | fix, note not updated |

`no-test` only (note present): root#1053 (check_docs_text.py), CIS#1754 (a messages file), Booking#366 (route
states, fonts), TripPlanner#316 (skip link). `test-cochange` is not part of this decision.

## 4. False-positive classes

| Class | Warn-week count | Already skipped by CI? | Real false positive? | Fix |
|---|---|---|---|---|
| release-please version bump (`api/version.py`) | CIS 2 | yes (`release-please--*`) | yes | count fix in `commits` only |
| `bot/kit-sync` kit copies | Booking 5, Partner 5, TripPlanner 4 | yes (`bot/*`) | yes | count fix in `commits` only |
| Infra migration copies (`bot/*`, `db/migrations/<owner>/`) | Infra 38 | yes (`bot/*`) | yes | count fix in `commits` only |
| Agent-opened kit sync (`chore/aa-1217-kit-sync`) | Booking#374, Partner#444, TripPlanner#324 | **no** | yes: consumer kit core is a copy, edits are forbidden outside CIS | exempt consumer kit-core paths in `classify()` |
| Copy of a CIS file into Infra (`db/rls_catalogue_rules.py`) | Infra#1043 | no | arguably | waiver line, or leave Infra in warn |
| Migration-only PR whose note lands in the follow-up code PR | CIS 9, Booking 3, Partner 2 | no | **no** under the rule "notes while working" (true finding); yes under "note by end of wave" | keep: a block makes the migration PR carry its note entry |
| One-off Infra run-scripts (`db/scripts/*`) | Infra 10 | no | low value, not false: the rule's answer is a `No note needed:` waiver | leave Infra in warn, or exempt `db/scripts/` later |
| Tool scripts inside root docs / session-close PRs | root 10 | no CI guard in root | true by rule | out of scope (root has no CI job) |
| Docs-only PRs | 0 | n/a | n/a | `.md` and `docs/` already classify as doc, never counted |

M5-style false rate on what CI would have blocked in the four app repos (CIS, Booking, Partner, TripPlanner):
30 `notes-present` findings, 3 false (the agent-opened kit syncs) = **10.0 %**; with the kit-core exemption, 1 false
out of 28 (TripPlanner#324 still touches `frontend/eslint.config.mjs`) = **3.6 %**. CIS alone: 11 findings, 0 false.

## 5. Recommendation

Reading of the pre-set rule: M7 fails as written, so the rule says "stay warn and look at the reminder text". The
measurement shows the text is not the problem: the warning had no delivery channel (2 in-session reminders in 7 days,
lanes silent by design, CI annotations unread). Another warn week would measure the same thing.

**Proposal: block with exemptions, for `notes-present` only, in the four app repos (CIS, Booking, Partner,
TripPlanner).**

- CIS passes M7 on the fair count (13.6 %, halved from 30.5 %) with 0 false findings: block meets the pre-set rule there.
- Booking, Partner, TripPlanner do not pass M7, but 27 of their 28 remaining findings are true (the note was written in a
  later PR or never), and each costs one note entry or one waiver line to clear. A required red check is the only signal
  that reaches lane agents without refusing their final stop. This part departs from the letter of the pre-set rule and
  needs the tech lead's explicit yes.
- Exemption: consumer copies of the UI kit core (`frontend/ui/core/` in Booking and TripPlanner, `web/app/_kit/core/` in
  Partner). Bot, release-please and Dependabot branches are already skipped.
- Stay warn: `test-cochange` everywhere (agent-made `no-test` is 1-7 % in the app repos); AA-CIS-Infra `notes-present`
  (10 of 13 findings are one-off `db/scripts/` run-scripts, which run inside ops flows where a block adds friction for
  little value); the root session hooks (`block` acts as `warn` inside a session anyway).
- Measurement fix either way: `change_guard.py commits` should skip bot and release commits so M7 stops counting the
  60 mechanical commits of this week.

Fallback if the tech lead wants to keep the pre-set rule strictly: block CIS only, keep the other three in warn, and fix
delivery first (lane brief step, below) for one more measured week.

## 6. Exact change to switch mode (not applied)

Line numbers are at root `origin/master` f1c28791 and the child repos' `origin/main` of 02/12.

1. **Root `tools/sync/change_guard.py`** (kit-core exemption):
   - after line 56 (`IGNORED = re.compile(...)`) add
     `KIT_COPY = re.compile(r"(?:^|/)(?:frontend/ui/core|web/app/_kit/core)/")` (the CIS canonical
     `frontend/app/_kit/core/` does not match, so CIS kit edits still need a note);
   - in `classify()` after lines 76-77 (the `IGNORED` check) add `if KIT_COPY.search("/" + rel): return "other"`;
   - add a test next to `test_session_note_covers_the_issue` in `.claude/hooks/test_sync_change_guard.py`.
   - measurement fix: in `uncovered_commits()` (line 362; the `git log` args at line 364) skip commits whose author is
     `aa-ecosys-ci-bot[bot]` or whose subject starts with `chore(main): release` (e.g. add `%an` and `%s` to the
     format and `continue` before `code_commits += 1` at line 377).
2. **`.github/workflows/change-guard.yml` in AA-CIS-App, AA-Booking, AA-Partner, AA-TripPlanner-Web** (identical
   files):
   - line 61 `ref: ff8d33e3...`: re-pin to the root commit that carries step 1, together with the same pin in
     `spec-trace.yml` (the file's header asks to re-pin both in all five repos at once; Infra gets the new pin too but
     keeps warn);
   - line 67 `name: ${{ matrix.guard }} (warn only)` -> `name: ${{ matrix.guard }}`;
   - lines 111-112 `if text: print(f"::warning title={guard}::{line}")` -> print `::error` instead of `::warning`
     when `guard == "notes-present"` and `not rep.get("error")`;
   - after line 120 (the summary write, last line before `PY`) add
     `sys.exit(1 if text and guard == "notes-present" and not rep.get("error") else 0)`
     (a checker that could not be checked out or could not read the report still passes: fail open);
   - lines 3-8 of the header comment: say `notes-present` blocks, `test-cochange` warns;
   - line 120 summary heading `(warn only)` -> the guard's real mode.
3. **Required checks**: add the context `change guard notes-present` to the required status checks of `main` in the
   branch protection of CIS, Booking, Partner and TripPlanner. Without it a red job does not stop the merge queue.
   The job is skipped on `merge_group` and on bot branches; a skipped required check counts as passing, but verify that
   on one queued PR before relying on it. How the ship tools treat a red check that is not required was not checked in
   this read-only pass.
4. **Unchanged**: root `.claude/settings.json` line 21 `"AA_SYNC_HOOKS": "warn"`; AA-CIS-Infra `change-guard.yml`
   (stays warn).
5. **Delivery fix (useful whatever the decision)**: root `tools/workflows/lane.js` line 133 (the "Keep
   docs/implementation-notes/..." brief line): add "before returning, run
   `python3 /home/nghiep/projects/AA-Ecosys/tools/sync/change_guard.py check --repo-dir <worktree>` and fix or waive each
   finding", in the same style as the docs-impact step at line 134.

## 7. Method notes

- Commit lists: `git log <default branch> --no-merges --since=<window start>` per repo after `git fetch`; each
  commit classified with `change_guard.classify()` and `evaluate()`; waivers read from the notes files at that commit
  (same logic as `commits`). The strict numbers equal `change_guard.py commits` output.
- PR head branches and authors: `gh pr list --state merged --search "merged:>=2026-11-25"`. Annotations:
  check-run annotations of the `change guard notes-present` job on seven sampled PRs.
- Waivers used in the week: 0 in every repo (`report`), as in the log week.
- Scratch data (local only): the session scratchpad `m7/` folder (`warn3.json`, `base3.json`, `classify.py`).
