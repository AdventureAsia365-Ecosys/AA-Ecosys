# Master plan tracker (HTML)

A one-page view of the living backlog for Nghiệp: milestones (since S265 the ADR 0019 phases: M-R0, M-R1, M-R3, M-R2, M-P1 pilot milestone 1, M-R4, M-P2 R5 + pilot milestone 2, M-R6, M-R7, plus M1b gateway/FinOps, M2a CIS quality, M5 prod, CRM-after-R3 and parked) with their Done-when criteria, the per-session queue, time-gated checks, items waiting on people, every open Linear issue (filter + sort) and a per-session log.

- Live page (private claude.ai artifact, owner Nghiệp): <https://claude.ai/artifact/Q4LvqJyX5wsqRgZZQ75aoF>
- Files: `index.html` (layout + script, rarely changes) and `plan.json` (all content). The page reads `plan.json` next to it.
- Source of truth stays `docs/backlog/README.md` + Linear. `plan.json` mirrors them; when they disagree, fix `plan.json`.

## Session tab (S264)

The page has a second tab, "Phiên (checklist sống)". It renders `sessions/<S>.md` (the session's live checklist,
`.tmp-session/S<nnn>-checklist.md`) listed in `sessions/index.json` (`[{session, date, status, updated, file}]`, newest
first). Both files are published with the artifact only and never committed (the repo is public; the checklist names
people, tenants and private work). Publish at session start, after each major step, and at the close (status
`đã chốt`); keep the earlier sessions' files in `index.json` so the picker shows them.

## Sync from Linear (`tools/linear/plan_sync.py`, S263)

One way, Linear to `plan.json`; the script never writes to Linear. Design: `docs/audits/2026-11-01-S262-assessment-followup/README.md` section 6.

| Owner | Fields |
|---|---|
| Linear (the script overwrites) | which issues are listed (every open issue of team AA: triage, backlog, unstarted, started), `id`, `title`, `status`, `priority` (`No priority`, `Urgent`, `High`, `Medium`, `Low`), `project` (by Linear project name prefix; an unknown name warns and becomes `other`), `due` |
| People (the script never touches) | per issue `milestone`, `session`, `size`, `next`, `needs`; the blocks `milestones`, `checks`, `waiting`, `log`, `projects`, `next_session` |

- A closed issue (Done, Canceled, Duplicate, deleted) leaves `issues[]` and shows in the diff. A new open issue enters with `milestone: "later"`, `session: "unscheduled"`, `needs: "cần xếp slot"` (diff: `NEW … slot needed`).
- `due`: Linear wins when it has one; a date only the plan has is kept with a warning to set it in Linear.
- Unknown session / milestone / project values only warn. The public-safety guard (a 12-digit account ID or `arn:`) fails and nothing is written.
- `--write` keeps the file format (indent 1, UTF-8, final newline) and sets `updated` + `synced_at`; the page shows "Đồng bộ Linear".

| When | Command (from the root; MFA profile unlocked, or `LINEAR_API_KEY` set) |
|---|---|
| See the drift (dry run, default) | `python3 tools/linear/plan_sync.py` |
| Session start (local, not committed) | `python3 tools/linear/plan_sync.py --write` |
| Session close | `python3 tools/linear/plan_sync.py --write --session S<nnn> --log-draft` |
| Session close, after the line above: session / next_session, `log[0]` and the next-session slots from the session record (AA-1286) | `python3 tools/session/close_outputs.py --write .tmp-session/S<nnn>-session.json` (writes through `plan_sync.close_session` + `dumps`) |
| Exit 1 when drifted | `python3 tools/linear/plan_sync.py --check` |
| Offline checks (Docs lint runs this) | `python3 tools/linear/plan_sync.py --validate` |
| Session start: WIP, waiting and forecast lines (AA-1283) | `python3 tools/linear/plan_sync.py --validate` (RED lines into the status block; `--fail-on-red` exits 1 on them) |
| Weekly report block (PR-20 draft) | `python3 tools/linear/plan_sync.py --weekly-report` (`--with-ids` for an internal copy) |

Optional nightly bot: `.github/workflows/plan-sync.yml` (manual dispatch only until the repo secret `LINEAR_PLAN_SYNC_KEY` and the aa-ecosys-ci-bot App exist; header of the workflow). It opens or updates PR `bot/plan-sync` and merges it only when `--check-scope` shows Linear-owned changes alone and the Docs lint and gitleaks check runs passed on the PR head (polled by `tools/linear/bot_pr_checks.py`; root master has no required checks).

## Update at the end of every session

Do it in the same root PR that updates `docs/backlog/README.md`.

1. After the session's Linear updates: `python3 tools/linear/plan_sync.py --write --session S<nnn> --log-draft`. Read the diff: every `NEW` issue needs a slot, every `WARN` a decision.
2. Edit the hand-owned parts of `plan.json`:
   - `next_session` when it is not the next S number.
   - `issues[]`: `milestone`, `session`, `size`, `next`, `needs` in line with backlog §3/§4 (new issues first). `session` uses the labels in `SES_ORDER` in `index.html` (`S265`…`S280`, the date-gated `≤11/11`, `≥10/11`, `≥19/11`, `≥01/12`, and `after S280`, `LLM path`, `TL-11 lift`, `at go-live`, `unscheduled`, `later`, `05/2027`, `parked`); the lanes show `S265`…`S280` (window re-cut at S265 after the ADR 0019 plan review, `docs/audits/2026-11-03-S265-plan-issue-review/`). `next` starts with the phase (`R0`…`R7`, `Gateway`, `M2a`, `Prod`, `CRM`, `UAT`, …) and a short Vietnamese line. When the window moves, update `SES_ORDER`, `LANES` and `MS_ORDER` in `index.html`.
   - `milestones[].criteria[].done`: tick what the session proved with live evidence; change `status` (`active` / `next` / `blocked` / `later`).
   - `milestones[].risks[]` and `due` (optional, below): review them with the weekly report (PR-20); add a risk when a session finds one, drop it when its trigger can no longer fire.
   - `checks[]` and `waiting[]`: mirror backlog §1 and §2.
   - `log[]`: prepend the `--log-draft` entry (`closed`, `canceled`, `created`, `reopened`), with short `notes` in Vietnamese.
3. Validate: `python3 tools/linear/plan_sync.py --validate`.
4. Republish the artifact to the same URL: Artifact tool, `url` = the link above, `file_path` = `docs/backlog/tracker/index.html`, `files` = `{"plan.json": "docs/backlog/tracker/plan.json", "sessions/index.json": …, "sessions/S<nnn>.md": …}` (session files from `.tmp-session/`, see Session tab). Read the artifact first when the session did not publish it (the tool refuses otherwise).

## Optional fields (TL-4, S262)

The tech lead approved dated milestones and a risk register (S261 architecture review TL-4, record
`docs/audits/2026-10-31-S262-tl-decisions/README.md`). Both fields are optional; the page shows them when present.

| Field | On | Shape | Meaning |
|---|---|---|---|
| `due` | a milestone or an issue | ISO date `YYYY-MM-DD` | A real date the work is due (a Linear due date, a policy date, a vendor deadline). Not a guess: no date known → no field. `checks[].due` keeps its free-text meaning ("hằng đêm"). |
| `risks` | a milestone | array of `{ "text", "owner_role", "trigger" }` | `text`: what can go wrong (Vietnamese, like the rest of the file). `owner_role`: `tech lead`, `business owner` or `engineer on duty`, never a name. `trigger`: the observable condition or date at which the owner acts. |

`python3 tools/linear/plan_sync.py --validate` checks both fields (Docs lint runs it on every docs PR).

## Flow rules, baseline and forecast (AA-1283, S306)

These are the agent's proposed answers to the tech lead decision AA-1283 asked for (WIP rule and weekly page); they
take effect when the tech lead accepts the PR.

| Field / rule | On | Shape | Meaning |
|---|---|---|---|
| `baseline` | a milestone (optional) | ISO date | The finish date as first planned (for M-PILOT: the end of its window, 05/12/2026). Set once, never moved. |
| `forecast` | a milestone (optional) | ISO date | The finish date expected today. Moved by hand when the plan changes. |
| `waiting:human since YYYY-MM-DD [until YYYY-MM-DD]` | an issue's `needs` text | tag + ISO dates | The issue waits for a person (decision, approval, hand step) since that day; `until` is the day the person said they would answer. |
| `waiting:date until YYYY-MM-DD` | an issue's `needs` text | tag + ISO date | The issue waits for a day (vendor report, retention window), not for work. |
| `rules` | top level (optional) | `{"wip_cap": 8, "waiting_human_max_days": 21}` | Overrides the two numbers below; absent = the defaults. |

`--validate` prints three kinds of lines besides the shape errors. They never fail the Docs lint (a WIP count is a
state to act on, not a broken file):

- **RED**: more than `wip_cap` (8, tech lead TL-3) issues In Progress **or In Review**; an issue whose session is a
  dated trigger still ahead (`≥dd/mm`, `>=dd/mm/yyyy`, `mm/yyyy`), `at go-live`, `parked`, or whose needs carry a
  `waiting:date` still ahead, is listed apart ("waiting for a date, not counted"); once the date has come it counts
  again. Also RED: a `waiting:human` older than `waiting_human_max_days` (21) with no `until`.
- **WARN**: a `waiting:human` without `since`, a passed `until`, a `waiting:date` without or past its `until`, an open
  milestone whose `forecast` is in the past, or whose `baseline` passed with no `forecast`.
- **INFO**: the WIP count when under the cap, the list waiting for a date, and how many days a forecast is after its
  baseline.

`--weekly-report` prints the block the PR-20 weekly report starts with (Vietnamese, pasted into the Jira draft): the
three fixed lines (go-live gate x/N lines met with both gate dates, from `docs/ops/go-live/checklist.yaml`; M-PILOT
x/N criteria; the expected date = M-PILOT `forecast`, with its slip against `baseline`) and **Việc chờ người**, the
generated human-review section: every open issue whose `needs` waits on a person (not a dependency `Sau AA-…`, a
`Trigger:` or a `waiting:date`), business owner rows first, then the tech lead, In Progress / In Review before Backlog.
It replaces a separate weekly human-review page. With `--snapshot <state-snapshot.md>` it adds the live-tour and
sellable-today numbers of that session snapshot (section `sellable`), so the report never counts the catalogue itself. The default output is the Jira copy: business owner rows only (tech
lead rows become one count line, since infra and architecture choices stay off Jira), with Linear ids (also inside
paths), repo paths, internal decision codes and USD amounts scrubbed. `--with-ids` prints the full internal table.

No secrets, passwords, account IDs or ARNs in `plan.json` (the page can be shared).
