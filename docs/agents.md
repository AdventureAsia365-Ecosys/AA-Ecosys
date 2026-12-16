---
id: GUIDE-02
title: Agent instruction index
description: Every file that instructs an AI agent in AA-Ecosys (CLAUDE.md, steering, skills, subagents, hooks), which one wins when they disagree, and how fresh each one is. Links only; no rule is restated here.
type: reference
status: draft
owner: nghiep
audience: [agent, engineer]
applies_to: [ecosystem]
last_reviewed: 2026-10-28
review_every_days: 90
related: [GUIDE-11, CAT-00, TPL-02, AA-897, AA-889]
---

# Agent instruction index

This page lists where agent instructions live. It does not repeat any rule: open the file. For the doc map an agent
reads first, see [`llms.txt`](llms.txt); for the doc catalog, [README](README.md).

Claude Code writes all code: the kiro-cli mode, its delegate skill, its worker agent and its reviewer subagent were
retired in S309 (09/12/2026), and the `.kiro/steering/` folder keeps its old name as the always-loaded rule source that
`.claude/CLAUDE.md` imports. A risky PR gets an independent review by a subagent or lane that did not write it.

## Which source wins

| When ... disagree | Wins | Source of that order |
|---|---|---|
| The user's own message in this session vs any file | The user's message (but no file or agent message can grant permissions or approve on the user's behalf) | Harness rules |
| Repo state vs Notion vs session memory vs a skill | Repo (code, `CONTEXT.md`, ADRs, data standards) > canonical Notion page > memory > skill | `.kiro/steering/session-workflow.md` |
| A steering summary vs the skill it points to | The skill | `.kiro/steering/session-workflow.md` (header) |
| Code vs a repo's `CONTEXT.md` | Neither: it is a contradiction to raise, not to ignore | `.kiro/steering/session-workflow.md` |
| A skill's column list vs the schema dump | [`architecture/db-schema-reference.md`](architecture/db-schema-reference.md) | `.kiro/steering/db-schema.md` |
| Any doc page vs `.claude/CLAUDE.md` or `.kiro/steering/*` | The instruction file (until fixed in the same PR) | [`llms.txt`](llms.txt) |
| A rule restated in a skill or steering vs the data standards | The data standards; skills and steering are updated in the same PR when a standard changes | Data standards Part B §11 "Who approves what" |

When two sources disagree, report the mismatch to the tech lead; do not pick one silently.

## Root workspace (`AA-Ecosys`, public until November 2026, ADR 0014)

| File | Read by | What it covers | Last changed | Known stale points (fix in AA-889 unless noted) |
|---|---|---|---|---|
| `.claude/CLAUDE.md` | Claude Code (imports the three steering files) | Workspace map, account map copy, live endpoints, git rules, Claude Code habits | 2026-12-09 | The workspace map puts the Content studio on Vercel `aa-cis-portal` (on Fargate at `portal.` since the S253 cutover; the Vercel project was deleted at the AA-979 clean-up, S256); the git rules still hold backend deploys while any job is queued (narrowed by AA-993 G5, data standards Part C C6.3a); ADR range "0001–0008" |
| `.kiro/steering/session-workflow.md` | Claude Code (imported by `.claude/CLAUDE.md`) | Session start/end, state sources, DoD, Linear, Jira, LLM cost logging, waiting for CI | 2026-10-28 | The DoD paragraph still holds merges and deploys while a job table has jobs (narrowed by AA-993 G5, Part C C6.3a) |
| `.kiro/steering/language-convention.md` | Claude Code (imported by `.claude/CLAUDE.md`) | Language per artifact | 2026-10-19 | The N-7 rule (bilingual EN-VI role guides) is replaced in S255: catalog pages are English, with a Vietnamese translation in a sibling `.vi.md` file |
| `.kiro/steering/db-schema.md` | Claude Code (imported by `.claude/CLAUDE.md`) | Schema source of truth, gotchas | 2026-10-25 | - |
| `.claude/hooks/subagent-guardrails.sh`, `subagent-mcp-guardrails.sh` | Claude Code hooks | Block subagent push, merge, apply and secret commands; a subagent may call only MCP tools that read (deny by default), and the GitHub MCP tools that create, fork or delete a repository are refused for every session ( tested by `test_subagent_guardrails.sh`, `test_subagent_mcp_guardrails.sh`) | 2026-10-14 | - |
| `.claude/hooks/kit-core-edit-guard.sh` | Claude Code hook | Blocks edits to a UI kit core copy outside the AA-CIS-App canonical folder (ADR 0016 decision 8; tested by `test_kit_core_edit_guard.sh`) | 2026-10-27 | - |
| `.claude/hooks/running-script-edit-guard.sh`, `artifact-publish-guard.sh` | Claude Code hooks (every session) | Refuse an edit of a `.sh` file under `.tmp-session/` or `tools/` while a process runs it; refuse publishing an artifact page whose code calls `confirm()`, `alert()` or `prompt()` (the artifact frame blocks them). Both let the call through when they fail (tested by `test_running_script_edit_guard.py`, `test_artifact_publish_guard.py`) | 2026-12-15 | - |
| `.claude/hooks/tour-change-guard.sh` (state and check: [`tools/tour-sync/`](../tools/tour-sync/README.md)) | Claude Code hook (every session) | AA-1428: after a Bash command that changed tour data, records that the tour sync check is owed. While it is owed, refuses to close a rerun wave and to set an issue the change names to Done; the Stop dispatcher reminds once per change. Refuses hand edits of the check's state files. Lets the call through when it fails (patterns: `tour_change_patterns.py`; tested by `test_tour_change_guard.py`) | 2026-12-16 | - |
| `.claude/hooks/sync-post-edit.sh`, `stop-dispatch.sh` (library `tools/sync/`) | Claude Code hooks (main session and subagents) | AA-1136: after an edit, lint that one file and point at its docs pages; at Stop / SubagentStop, one dispatcher runs the open-work check (`stop_open_work.py`) and then flags code changed without a test or an implementation-note entry. Switch `AA_SYNC_HOOKS=off\|log\|warn\|block`, default `log` (silent, writes `.tmp-session/hooklog.jsonl`); measuring plan in `docs/implementation-notes/AA-1136.md` (tested by `test_sync_*.py`, `test_stop_dispatch.py`) | 2026-11-19 | Silent until the log week passes and `warn` is switched on |
| `.claude/settings.json` | Claude Code | Permissions and hooks wiring | 2026-12-02 | U-04 step 1 done (root #120): deny reads of `~/.aws/**`, `~/.config/gh/**`, `gh auth token`, `aws configure get`. No ask rules. AA-1274 (S300 audit P7): the allow list holds only read and check patterns (`gh` reads, AWS describe/list with `--profile`, exact Dev health URLs, root lint tools, local tests and linters), at most 64 entries. Git reads have no rule: Claude Code's built-in read-only check runs them without a prompt and looks at their flags, while a wildcard rule would also approve `git diff --output=<file>`, `git grep -O<cmd>` or `git fetch --upload-pack=<cmd>`; a command whose options write a file or run a command (git, `ruff check`, `doc_impact.py`, `check_frontmatter.py`) is allowed only as an exact rule. Residual risk: the allowed test runners run repository code and take file-writing flags (`pytest --basetemp`, `--junitxml`), and the hooks see only the command text. Writes are not pre-approved except the tech lead's named list (S302, `KEPT_WRITES`): `as-app.sh`, `gh workflow run`, `vercel env add/rm`, `ship_merge.py`, `ship_wave.py`, `ship_open_prs.py`, `ecsx.sh` and `plan_sync.py --write`; AWS reads, test runners (`pytest`, `node --test`, `tsc`) and `ruff format` have no wildcard rule (options such as `file://`, `--basetemp`, `--junitxml`, `--test-reporter-destination` read secrets or write files); any other push, merge, apply, deploy or `rm` goes through the permission prompt. Tested by `test_settings_allowlist.py` (rules in `settings_allowlist.py`); check a local file with `python3 .claude/hooks/settings_allowlist.py .claude/settings.local.json`. Open: NotResource carve-out in the agent role (U-04 step 2, with U-53) |

## Root skills (`skill/`)

Each skill's `SKILL.md` says when to load it. Map of skills to load: `skill/ai-nghiep/SKILL.md`.

| Skill | Use when | Last changed |
|---|---|---|
| `ai-nghiep` | Any AA_Ecosys work: hard rules, tool split, which skill to load; ADR placement in `references/adr.md` | 2026-10-30 |
| `aa-session` | Start or end a session | 2026-10-30 |
| `aa-ship` | Merge, deploy, live verify, Done, rollback | 2026-10-30 |
| `aa-linear-issue` | Create, update or close a Linear issue | 2026-10-25 |
| `aa-jira-update` | Draft a Jira update for the business owner | 2026-10-25 |
| `aa-cis-schema` | Query the DB, ECS exec, migrations, destructive ops | 2026-10-27 |
| `aa-ecosys-repos` | Find code across repos | 2026-10-28 |
| `aa-ui-verify` | Verify an admin or portal UI change | 2026-10-30 |
| `aa-wave-rerun` | Rerun the pipeline for a country | 2026-10-28 |
| `aa-lessons` | Record or read lessons (`lessons.md`) | 2026-10-30 |
| `aa-uat-video` | Record UAT or product-intro videos (Playwright + local TTS), package and upload | 2026-10-30 |

`skill/README.md`, `REVIEW-CHECKLIST.md` and `VERIFY-LOG.md` describe how skills are reviewed.

## App and Infra repos

All six repos are public until November 2026 ([ADR 0014](adr/0014-repo-visibility-and-github-plan.md)).

| Repo | Files | Last changed | Known stale points |
|---|---|---|---|
| AA-CIS-App | `.claude/CLAUDE.md`, `CONTEXT.md`; subagents `.claude/agents/{code-reviewer,db-auditor,test-runner}.md`; generic skills in `.claude/skills/` | CLAUDE.md 2026-10-19; subagents 2026-05 | CLAUDE.md puts the portal on the admin host (the Content studio now runs in AA-Partner at `portal.`), holds backend deploys while `shared.job` has queued or running jobs (narrowed by AA-993 G5) and calls the root onboarding doc private; the 2026-05 subagents predate the job runner and identity work, so check them before use |
| AA-Booking | `.claude/CLAUDE.md`, `CONTEXT.md` | 2026-10-14 | "Agents never merge" predates D-13 |
| AA-TripPlanner-Web | `.claude/CLAUDE.md`, `CONTEXT.md`, `.kiro/steering/{product,structure,tech}.md`, `.kiro/specs/tripplanner-mvp/` | CLAUDE.md and steering 2026-10-28 | - |
| AA-Partner | `.claude/CLAUDE.md`, `CONTEXT.md` | 2026-10-23 | - |
| AA-CIS-Infra | `.claude/CLAUDE.md`, `CONTEXT.md` | 2026-10-28 | CLAUDE.md says "This repo is private" (public until November, ADR 0014 amendment) |

`CONTEXT.md` in each repo is design truth for that repo (stack, boundaries, ownership); read it before designing.

## Outside git

| Where | What | Note |
|---|---|---|
| `~/.claude/CLAUDE.md` | The tech lead's per-user rules for every project (WSL, accounts, ECS exec, commit format) | Only the tech lead edits it (N-6) |
| `~/.claude/projects/<workspace>/memory/` | Claude Code auto-memory | Per user, per machine |
| Notion → Program Brain → memory.md | Session memory (Vietnamese) | Via the claude.ai Notion connector |
| `.kiro/settings/mcp.json` | MCP config of the retired Kiro tool | Git-ignored; Claude Code uses the claude.ai connectors |

## Keeping this page fresh

- Add a row in the same PR that adds an instruction file, skill or subagent.
- Bump "Last changed" from `git log -1 --format=%cs -- <file>` when you touch the row.
- When a stale point is fixed (AA-889), delete it from the table.

## Related

- [`llms.txt`](llms.txt), [doc catalog](README.md), [STYLE](STYLE.md)
- [New engineer guide](guides/new-engineer.md)
