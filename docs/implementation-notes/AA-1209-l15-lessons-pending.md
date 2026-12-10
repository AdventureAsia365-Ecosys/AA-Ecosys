# AA-1209 lane l15 — lessons lint accepts a pending issue only while it is open (S310 A5 step 1 part 3)

Session S310 (10/12/2026), lane l15-lessons-pending-open, Claude Code. Proposal: `docs/audits/2026-12-10-S310-ways-of-working/README.md`
A5 (3): "check_lessons.py: a pending id must still be open; point the stale lines at GRD rows".

## Decisions

- **Open means "in plan.json `issues`".** `tools/linear/plan_sync.py` keeps only the issues that are not Done in
  `docs/backlog/tracker/plan.json` `issues`, so that list is the open set the lint can read offline (no Linear call in
  CI). A mention of the id anywhere else (backlog prose, `waiting`, `log`) no longer counts: the old rule searched the
  whole text of the backlog README and plan.json, so 15 lines stayed "pending" on closed issues.
- **GRD ids must be a row of the "Guards to build (GRD)" table** of `docs/backlog/README.md` (first cell of a table row
  under that heading). A GRD mentioned in prose or in a table under another heading is refused.
- **Old lines stay unchecked in `--base` mode** (as before: the backfill is not a gate). `--sweep` (report only, exit 0)
  now lists every line, old or new, whose pending id is closed or unknown, next to the existing "delete me" lines.
- **The 15 stale lines** (12 closed issues: AA-1047, 1048 x3, 1049, 1055 x2, 1077, 1084, 1136, 1141, 1192, 1196, 1362,
  1374; each confirmed closed: absent from plan.json `issues`, exported under `docs/linear-export/`, and Linear
  read-only for AA-1048, 1077, 1141, 1374) now point at a guard that exists on the child main and covers the lesson,
  or at a new GRD row:
  - existing guards: CIS `admin-routes.yml` (admin page rendered as the administrator before merge), Partner
    `pre-push.sh` (`need_node_modules`), Partner `e2e-dev.yml` (nightly + after deploy, red opens an issue), root
    `test_ci_hygiene.py`, CIS `test_aa1048_r1_fire.py` (checkpoint, resume, time estimate), Infra
    `iam_role_policies.py` (policy size guard of Terraform Plan), CIS `test_aa1048_two_step_v7.py`,
    `test_aa1047_contradictions.py`, `test_aa1047_policy_registry.py`, `test_aa1122_research_auto.py`,
    `test_aa1055_buy_side.py`;
  - new GRD rows: GRD-13 session helpers outside the repo, GRD-14 rehearsal tools (default list filters, one live run),
    GRD-15 Partner visual fails instead of skipping CRM pages, GRD-16 catalogue rewrite close compares every Master on
    sale.
- **`test_ci_hygiene.py` made a real guard** for the S298 lesson: `KNOWN_PUBLIC - REPOS` must be exactly
  `{"project-template"}` and `LOCAL_DIRS` must cover `REPOS`, so a new repo added to the known list only fails.
- No lesson deleted; one line's text updated (CIS #1526 merged, it said "still open").

## Changed

- `tools/docs/check_lessons.py`: `Planned` (open issues + GRD rows), `open_issues`, `grd_rows`, `planned_ids`,
  `pending_problem`; `check_line` takes a `Planned`; `sweep` reports closed/unknown pending ids. Docstring updated.
- `tools/docs/test_check_lessons.py`: fixture backlog with a GRD table, a prose GRD and a row under another heading;
  plan.json with a closed id in `waiting`; tests for open AA ok, closed AA refused, GRD row ok, GRD missing refused,
  the sweep line for an old line.
- `tools/github/test_ci_hygiene.py`: the two assertions above.
- `skill/aa-lessons/lessons.md` (15 Guard fields), `skill/aa-lessons/SKILL.md` section 3 (and the sweep note in
  section 4), `docs/backlog/README.md` (GRD-13 to GRD-16, the GRD intro), `tools/docs/README.md` (check_lessons row).
- `.kiro/steering/session-workflow.md` and `skill/aa-session/SKILL.md` close step: closed issues leave the backlog
  (export + archive keep them); no "move to section 5".

## Tradeoffs

- The open set is as fresh as the last `plan_sync.py --write`: an issue closed in Linear after the last sync still
  counts as open until the next sync (the session close syncs it). Reading Linear in CI would need a token and break
  the offline lint.
- A pending line on an issue that closes later is caught only by `--sweep` (or when the line is edited), not by the
  PR that closes the issue: the lint reads lessons.md changes, not plan.json changes.

## Should know

- Child-repo guard paths are checked in the local checkout when there is one, else on the child main through the
  GitHub API in CI (`LESSONS_REMOTE_CHECK=1`); all 11 paths above exist on the child mains of 10/12/2026.
- No note needed for the steering / skill wording changes beyond this file.
