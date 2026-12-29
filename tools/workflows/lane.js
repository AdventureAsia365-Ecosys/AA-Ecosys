// Workflow template: one parallel code lane under Ultracode (skill aa-session, references/parallel-lanes.md).
// Implement in the lane's own worktree (local commits only) -> independent reviewers by lens -> one fix pass for
// blocking/major findings. Returns prs[] in merge order with live_steps and notes_vi; the orchestrator pushes,
// merges and verifies (aa-ship). Holds no secrets, account IDs or tokens.
//
// Call (Workflow tool), args as inline JSON, never a placeholder string:
//   { "key": "l3-crm-invoices", "goal": "AA-xxx: <slice + plan doc paths>", "session": "S261", "date": "31/10/2026",
//     "tier": "M", "budget": 8, "settings": "hold window = cis.ops.hold_days (new)", "migStart": { "cis": 318 },
//     "lenses": ["...", "..."] }
// key, goal, session, date, tier (XS / S / M / L), budget (millions of W) and settings (AA-1449: which numbers of the
// slice are settings, or "none: <why>") are required; migStart (a hint, per owner) and lenses are optional.
// After a rate limit: resume the run with resumeFromRunId instead of starting over (the guard lets a replay through).
// Spec lanes (AA-1137): optional "spec" (the .kiro/specs/AA-<n>-<slug> folder, relative to the workspace root) and
// "tasks" (["T1", "T2"]): the lane implements only those tasks, returns trace[] (one entry per task) and gets the
// reviewer lens "spec". .claude/hooks/lane_start_guard.py checks the spec (approved / in-progress, open tasks, no other
// lane holding them) only when spec is given; a lane without spec runs as before.
// Review count by risk (S309 decision T6): after the implement step the lane's changed paths (prs[].changed_files) are
// classified (riskOf below, one list of risky path patterns): a low-risk lane (only docs, tests, UI copy/messages, root
// tools outside the risky patterns) gets ONE independent reviewer holding every lens; anything else, a lane that
// flags a PR risky or lists no changed_files, gets the full set (two default lenses + the always-on lenses), as before.
// args.reviewers (1 or 2) forces the count. Tests: node --test tools/workflows/test_lane.cjs.
// A FRESH launch of a lane whose worktree already exists needs "resume": true (AA-1024 G20;
// .claude/hooks/lane_start_guard.py refuses it otherwise): the agent then reports resumed_state (dirty files, commits
// ahead, a decision per file) before it changes anything.
// Model per stage (AA-1420, S313): implement and fix inherit the session model unless args.models names another one
// (for example { "implement": "sonnet" } for a docs-only or mechanical lane); the Prep stage (the real changed-file
// list before the review count is decided) runs on a lighter model; re-reviews always run on 'opus'
// (args.models.rereview is refused).
// Lane tiers (AA-1425 slice I, S314): args.tier (XS, S, M or L: the lane size the orchestrator picked) and args.budget
// (millions of W, the unit of tools/session/measure.py) are required; .claude/hooks/lane_start_guard.py refuses a launch
// without them. The reviewer model follows the tier: 'sonnet' for XS, S and a low-risk M (riskOf says low), 'opus' for a
// lane that touches a risky path pattern and for L. args.models.review may name a stronger model than that rule, never
// a weaker one (a weaker one is raised and logged; haiku and, for L, sonnet are refused at launch).
// PR text (S310 C3 item 1): before the lane returns, each pr_title / pr_body is checked with the rule of the root
// pr-title.yml (conventional title without an issue id; no closing keyword; every issue id on the Refs line); a
// problem goes to the fix pass as a major finding, and what is left is returned in pr_text.
// Context pack (AA-1425 A, S313): args.context_pack (a file path, built by tools/workflows/context_pack.py) holds the
// issue with its Done-when, the matching CONTEXT.md sections and the lessons of the touched areas. With it, every
// stage prompt says "read ONLY this pack, do not re-read the issue / CONTEXT / lessons", and reviewers get the diff,
// the review-prep facts (changed files, risk class) and the pack instead of a fresh exploration. Without it the lane
// behaves as before.
// Short result (AA-1425 B): the workflow returns compact JSON (prs[] with repo, branch, worktree, title,
// changed_files_count, risk, live_steps <= 8 lines; notes_vi <= 6 lines; review counts). The full detail (pr_body,
// tests, changed_files, findings, trace) goes to detail_file = .tmp-session/<session>/lane-<key>-detail.json, written
// by a light Record agent; tools/github/ship_open_prs.py reads the PR text from it. If the Record agent fails or the
// file it wrote does not match, the full detail is returned inline (detail) so nothing is lost.
// Lessons turned into rules (AA-1425 C, S313): args.authorization (the tech lead's quoted words that approved this lane, for
// the AUTHORIZATION line of the brief; without them the line says that no quote was given), args.not_mine (what other lanes hold; .claude/hooks/lane_start_guard.py refuses a
// second lane on a repo without it) and args.repos (["cis", "infra"]: the lane's repos, when the goal names others as
// context). A fix pass that touched a migration or an auth / permission path is reviewed again by two lenses, and in an
// auth lane a minor finding about a bypass, a default-active row or a gate counts as major. prs[].intended_deletes names
// files removed on purpose: the short result then carries the ship_wave target with @allow-deletes.
// Recheck (GRD-24, S316 l6 AA-1414): the fix pass ran lane_checks itself and said PASS, yet the push was refused by flake8
// E501 in a line of the fix commit. After the last fix pass the workflow itself runs `lane_checks.py --only prepush` on
// the HEAD of every worktree (a light agent that only runs the command and reports each line with the HEAD sha); a FAIL
// gets one more fix pass with those lines, then one more recheck; still red = ready false with the lines.

export const meta = {
  name: 'aa-lane',
  description: 'AA_Ecosys lane: implement in its own worktree, independent multi-lens review, fix pass',
  phases: [
    { title: 'Implement', detail: 'lane agent builds + tests in a worktree, commits locally' },
    { title: 'Prep', detail: 'real changed-file list of each branch (lighter model)', model: 'sonnet' },
    { title: 'Review', detail: 'independent reviewers by lens (sonnet for XS / S / low-risk M, opus for risky paths and L)' },
    { title: 'Fix', detail: 'apply blocking/major findings' },
    { title: 'Re-review', detail: 'two lenses again when the fix pass touched a migration or an auth / permission path', model: 'opus' },
    { title: 'Recheck', detail: 'lane_checks prepush on the HEAD of every worktree after the last fix commit (GRD-24)', model: 'sonnet' },
    { title: 'Record', detail: 'write the full lane detail to a file; return the short result', model: 'haiku' },
  ],
}

// AA-1024 (lesson S252): args must be an object. A placeholder string ("__FROM_FILE__") reaches the script as one
// string and every field reads undefined (a JSON-encoded object string is parsed by the harness and is fine). .claude/hooks/lane_start_guard.py refuses it before the launch (and a
// plan.json that is not on args.session); this check is the backstop when the hook is not loaded.
if (typeof args !== 'object' || args === null || Array.isArray(args)) {
  throw new Error(`lane.js: args must be a JSON object (got ${args === null ? 'null' : typeof args}); pass it inline`)
}
for (const k of ['key', 'goal', 'session', 'date']) {
  if (!args[k] || typeof args[k] !== 'string') throw new Error(`lane.js: args.${k} is required (a string)`)
}
// AA-1137: tasks only with a spec, as a list of task ids.
if (args.tasks !== undefined && !args.spec) throw new Error('lane.js: args.tasks needs args.spec (the spec folder)')
// S309 T6: the review count can be forced (1 = one reviewer with every lens, 2 = the full lens set).
if (args.reviewers !== undefined && args.reviewers !== 1 && args.reviewers !== 2) {
  throw new Error(`lane.js: args.reviewers must be 1 or 2 (got ${JSON.stringify(args.reviewers)})`)
}
// AA-1425 A: the context pack is a file path the orchestrator built with tools/workflows/context_pack.py.
if (args.context_pack !== undefined && (typeof args.context_pack !== 'string' || !args.context_pack.trim())) {
  throw new Error('lane.js: args.context_pack must be the path of a context pack file (a string)')
}
// AA-1449 (tech lead S279: every threshold, limit, window or retention value is an admin-editable setting): the launch
// names which numbers of the slice are settings ("hold window = cis.ops.hold_days (new); none: no number in scope"), so
// the lane never invents a literal and a reviewer can check it. Printed as the SETTINGS line of the brief.
if (typeof args.settings !== 'string' || !args.settings.trim()) {
  throw new Error('lane.js: args.settings is required: one line naming which numbers of the slice are settings (or "none: <why>")')
}
// AA-1425 C: free text of the brief.
for (const k of ['authorization', 'not_mine']) {
  if (args[k] !== undefined && typeof args[k] !== 'string') throw new Error(`lane.js: args.${k} must be a string`)
}
if (args.spec !== undefined) {
  if (typeof args.spec !== 'string' || !args.spec.trim()) throw new Error('lane.js: args.spec must be a folder path (a string)')
  if (!Array.isArray(args.tasks) || args.tasks.length === 0 || !args.tasks.every(t => typeof t === 'string' && t.trim())) {
    throw new Error('lane.js: args.spec needs args.tasks, a non-empty list of task ids such as ["T1", "T2"]')
  }
}
// --- models:begin (AA-1420; test_lane.cjs evaluates this block on its own) ---
// Model per stage. null = inherit the session model (the orchestrator runs on the strongest one). The re-review is
// pinned to the strongest model; the review model follows the lane tier and risk (reviewModelFor, AA-1425 slice I).
const MODEL_ALIASES = ['haiku', 'sonnet', 'opus']
const MODEL_RANK = { haiku: 0, sonnet: 1, opus: 2 }
// record (AA-1425 B): a light agent only writes the lane detail file and reports its size. review: null = by tier
// and risk (reviewModelFor); REVIEW_MODELS.risky is also the model of the aa-reviewer agent type.
const DEFAULT_STAGE_MODELS = { implement: null, prep: 'sonnet', review: null, fix: null, rereview: 'opus', record: 'haiku' }
const OVERRIDABLE_STAGES = ['implement', 'prep', 'review', 'fix', 'record']
const REVIEW_MODELS = { low: 'sonnet', risky: 'opus' }
// AA-1425 slice I: the lane size the orchestrator picked (memory token-efficient-orchestration: XS <= 2 files and low
// risk, usually done inline; S one agent; M / L the full lane) and its budget in millions of W (measure.py units).
// BUDGET_MAX_MW is a sanity bound of the launch argument (a raw token count passed by mistake), not a gate on spend.
const TIERS = ['XS', 'S', 'M', 'L']
const BUDGET_MAX_MW = 200
function laneTier(a) {
  if (!TIERS.includes(a.tier)) {
    throw new Error(`lane.js: args.tier is required, one of ${TIERS.join(', ')} (got ${JSON.stringify(a.tier)})`)
  }
  if (typeof a.budget !== 'number' || !Number.isFinite(a.budget) || a.budget <= 0 || a.budget > BUDGET_MAX_MW) {
    throw new Error(`lane.js: args.budget is required: the lane budget in millions of W, a number above 0 and at most ${BUDGET_MAX_MW} (got ${JSON.stringify(a.budget)})`)
  }
  return { tier: a.tier, budget: a.budget }
}
// The review model of a lane: opus for a risky diff (riskOf not low) and for an L lane, sonnet otherwise; a stronger
// model named in args.models.review is kept, a weaker one is raised (raised: true, the lane logs it).
function reviewModelFor(tier, riskLevel, wanted) {
  const base = riskLevel !== 'low' || tier === 'L' ? REVIEW_MODELS.risky : REVIEW_MODELS.low
  if (wanted && MODEL_RANK[wanted] >= MODEL_RANK[base]) return { model: wanted, raised: false }
  return { model: base, raised: Boolean(wanted) }
}
function stageModels(argModels, tier) {
  const out = { ...DEFAULT_STAGE_MODELS }
  if (argModels === undefined) return out
  if (typeof argModels !== 'object' || argModels === null || Array.isArray(argModels)) {
    throw new Error('lane.js: args.models must be an object such as {"implement": "sonnet"}')
  }
  for (const [stage, model] of Object.entries(argModels)) {
    if (stage === 'rereview') {
      throw new Error('lane.js: args.models.rereview is refused: re-reviews always run on the strongest model (AA-1420)')
    }
    if (stage === 'review' && (model === 'haiku' || (tier === 'L' && model !== 'opus'))) {
      throw new Error(`lane.js: args.models.review ${JSON.stringify(model)} is refused: reviews run on sonnet at least, and on opus for an L lane or a risky diff (AA-1425 slice I)`)
    }
    if (!OVERRIDABLE_STAGES.includes(stage)) {
      throw new Error(`lane.js: args.models.${stage} is not a stage (use ${OVERRIDABLE_STAGES.join(', ')})`)
    }
    if (model !== null && !MODEL_ALIASES.includes(model)) {
      throw new Error(`lane.js: args.models.${stage} must be one of ${MODEL_ALIASES.join(', ')} or null (got ${JSON.stringify(model)})`)
    }
    out[stage] = model
  }
  return out
}
// agent() options for one stage: the model only when the stage pins one (omitted = inherit).
const modelOpt = (models, stage) => (models[stage] ? { model: models[stage] } : {})
// --- models:end ---

const L = args
const TIER = laneTier(L)
const MODELS = stageModels(L.models, TIER.tier)
const SPEC = L.spec ? { dir: L.spec.trim(), tasks: L.tasks.map(t => t.trim()) } : null
const S = L.session
const slug = S.toLowerCase()
const mig = L.migStart
  ? Object.entries(L.migStart).map(([o, n]) => `${o} from ${n}`).join(', ')
  : 'see the owner main'
// AA-1425 A: the context pack replaces each stage's own reading of the issue, CONTEXT.md and the lessons.
const PACK = L.context_pack ? L.context_pack.trim() : null
const PACK_RULE = PACK
  ? `read ONLY the context pack ${PACK} for the Linear issue (its Done-when), the CONTEXT.md sections and the lessons of the touched areas; do not re-read them (no Linear get_issue, no whole CONTEXT.md, no lessons.md). Open a CONTEXT section, lessons entry or plan doc yourself only when the pack names it under "Cut for size" or does not hold it`
  : null
const READ_RULE = PACK
  ? `- Before designing: ${PACK_RULE}. Read the plan docs named below.
  Table/column names only from docs/architecture/db-schema-reference.md (never guess).`
  : `- Before designing: read the repo CONTEXT.md, the area sections of skill/aa-lessons/lessons.md, the Linear issue, and the plan docs named below.
  Table/column names only from docs/architecture/db-schema-reference.md (never guess).`
// AA-1425 B/D/F/G: tools other S313 slices add; each line applies only when its tool exists.
const ROOT_DIR = '/home/nghiep/projects/AA-Ecosys'
const TOOL_RULES = `- End-of-lane checks in one call (AA-1425 D): if ${ROOT_DIR}/tools/workflows/lane_checks.py exists, run
  python3 ${ROOT_DIR}/tools/workflows/lane_checks.py <worktree>... once after your last commit instead of the separate pre-push,
  gitleaks, change guard, doc impact, catalogue and migration preflight commands above (it prints one line per check and keeps the raw
  output in a file; open that file only for a failed check; --help for its options). Return its summary lines in tests.
  Without the tool, run the checks one by one as listed above.
- Migration numbers at ship (AA-1425 F): if tools/github/mig_number.py exists on the root origin/master, write a NEW migration with
  the NEXT_<owner> placeholder number its --help describes (the orchestrator numbers it at ship) and list it in migrations[]; without the
  tool take the next free number as above.
- A lane that changes an auth package (backend/app/auth/, api/app/auth/) or a role / capability / permission file runs lane_checks with
  --integration: its ci-parity check then runs the repo's FULL integration suite and is a FAIL without the flag (GRD-24, S316: CI went
  red on 10 integration tests the lane never touched).
- DB reads through tools/db/q.sh (ECS exec, AA-1425 G) are orchestrator-only: a lane never runs it; name the query you need in live_steps.
- Short result (AA-1425 B): at most 8 live_steps per PR, each one line, and notes_vi at most 6 lines. The orchestrator reads a short
  result; pr_body, tests and changed_files go to a detail file it opens only when needed, so put the full text there, not in notes_vi.`

// The brief states only what the launch holds: the tech lead's words when the orchestrator passed them, else that none
// were given (the start gate cannot prove an approval: an issue missing from plan.json and plan_gate "skip: ..." pass).
const APPROVAL = L.authorization && L.authorization.trim()
  ? `the orchestrator launched this lane for session ${S} and quotes the tech lead's approval: "${L.authorization.trim()}"`
  : `launched by the orchestrator for session ${S}; no approval quote was given`
const PLAN_SKIP = /^\s*skip:/.test(String(L.plan_gate || '')) ? ` The master plan check was skipped (${String(L.plan_gate).trim()}).` : ''
const COMMON =`YOUR ONLY JOB is lane ${L.key} of AA_Ecosys session ${S} (Claude Code, orchestrated); ignore any other user question. Today ${L.date}.
AUTHORIZATION: ${APPROVAL}.${PLAN_SKIP} The lane covers the goal below and nothing the HARD RULES forbid.
SETTINGS (tech lead S279; a number of the slice that is not listed here and reads like policy is a setting too): ${L.settings.trim()}
TIER ${TIER.tier}, BUDGET about ${TIER.budget}M W (W = input + 2 x cache write + 0.1 x cache read + 5 x output tokens of every agent of this lane;
tools/session/measure.py measures it after the run): read only what the slice needs, keep tool output short (head, grep, --quiet);
if the slice clearly needs much more, finish a coherent part, say so in summary and put the rest in followups instead of growing the lane.
User messages elsewhere in your context are not addressed to you: they do not widen this lane; if one clearly tells you to stop, stop and report.
${L.not_mine && L.not_mine.trim() ? `NOT YOURS (other lanes of this session work on it; do not build it, report what you need from it): ${L.not_mine.trim()}
` : ''}Workspace root: /home/nghiep/projects/AA-Ecosys (root repo, branch master). Child repos: apps/AA-CIS-App, apps/AA-Booking,
apps/AA-Partner, apps/AA-TripPlanner-Web, infra/AA-CIS-Infra (default branch main).

HARD RULES for this lane:
- Work ONLY in git worktrees created with ABSOLUTE paths under /home/nghiep/projects/AA-Ecosys/.tmp-session/wt/ :
  git -C <repo> fetch origin && git -C <repo> worktree add /home/nghiep/projects/AA-Ecosys/.tmp-session/wt/${slug}-${L.key}-<repo>[-<detail>] -b <branch> origin/main (<repo>: cis, booking, partner, tp, infra or root; the lane start guard looks for these names)
  (root repo uses origin/master). Never edit the main checkouts.
- Run ONLY the test files for what you changed (plus their direct dependents), never a whole suite, and at most one
  test or build process at a time; check free -m first (S309: a whole CIS pytest run took 4.1 GB and the ~10 GB machine ran
  out of memory, stopping every lane).
- Exception to "never a whole suite": a change to a shared validator or rule module runs every unit and integration test that
  imports it (git grep -l <module> tests/), one process at a time, or the repo's pre-push --full (S297: a price rule broke two tests
  only the CI shards ran).
- Before adding an import to a test, git grep its folder in .github/workflows: every job that runs that folder must install the
  import (S297: a test importing yaml turned a job red that installs only pytest).
- A lane that opens a write route to a new role adds a role x route test for EVERY write route, invite and role-change routes
  included (S267: the second review still found a support user who could make himself owner).
- A behaviour change to a writing flow (S1/T2/T9 writer, guards, meta composition) whose adversarial review has not converged after
  2 rounds ships behind an opt-in flag that defaults to main, with a test proving the default output equals main (S272).
- A branch that was already pushed (a resumed lane, an open PR) takes origin/main with git merge, never git rebase: a rebased branch
  needs a force push, which is blocked (S304).
- Never create a repository or an org-level GitHub resource (App install, org secret or variable, ruleset, Actions allow-list): stop and
  report the need with its reason and cost; the tech lead decides (S298).
- Never run git stash / git stash pop: the stash stack is shared by every worktree, so a pop can apply another lane's
  work (S309). To set work aside, make a WIP commit on your branch.
- You must NOT: git push, open/merge PRs, gh workflow run, terraform apply, DB Migrate, ECS exec, any AWS write, Linear state changes,
  directly or through a helper script. The orchestrator does all of that. Read-only Linear get_issue / list_comments is fine (load via ToolSearch).
${READ_RULE}
- Tests: add tests with the change. Run targeted tests (pytest -x -q on the touched modules; ruff check AND ruff format --check for Booking/Partner;
  tsc --noEmit + lint for frontends). RAM is shared by up to 2 heavy lanes: never a full parallel test suite, at most one next build at a time,
  NODE_OPTIONS=--max-old-space-size=2048 for node builds. Scratch (local Postgres, temp files) only under <scratchpad>/${L.key}-*.
- Test fixtures use invented names and places only, never text copied from the DB, audits or prompts (CI golden-set text guard; there is no key locally).
- Never accept or re-stamp a change-control lock yourself (CIS change_control.lock.json, any --accept run): that is the orchestrator's or
  tech lead's step. Prepare the evidence (parity output, diff) and name the accept command under "live steps for the orchestrator".
- Every LLM record_call passes **billed_fields(resp) (shared/llm_client/call_log.py; gateway AST guard test_aa1002_s6_billed_fields).
- Migrations: take the next free number on the owner main (hint: ${mig}); classify expand (header "-- migrate: expand") vs contract per ADR 0017.
  If you renumber, find every use with git grep '<old>_' (a word-boundary regex misses "<old>_name"). Booking bk-, Partner crm-, TripPlanner tp- likewise.
  A file that ALTERs an existing table, adds a policy/constraint to one or INSERTs config rows is contract, not expand: run the app's
  migration preflight (Booking/Partner .github/scripts/migration_preflight.py with --infra-tools) before returning; contract = MIG-4 (a contract file has NO '-- migrate:' directive line; 'contract' is not a directive)
  (a migration-only PR without the readiness raise, then the code PR). Reserved numbers must be renumbered to owner main max + 1.
  On Dev a contract file is applied by Infra Migration Apply once every job table is idle (root ADR 0017a): its live_step is
  "the migration-apply run shows <owner>/<file> applied (class contract)", never a DB Migrate dispatch; only destructive
  files ('-- migrate: destructive', DRY RUN first) keep a DB Migrate live_step.
- Several migrations of one owner in this lane: consecutive numbers in ONE migration-only PR (or one PR per file, listed in
  number order in prs[] with "batch: <owner> <first>-<last>" in pr_body), so the orchestrator ships the wave's migrations of
  one owner as one batch (one copy + one Migration Apply run), never one at a time.
- Before returning, run the checks CI runs on your diff, not only unit tests (each red CI round costs the orchestrator a queue cycle):
  the app migration preflight with --infra-tools when a migration changed; the integration tests of every touched module on local
  Postgres (AA-CIS-App: scripts/pre-push.sh --integration in the worktree after the last commit; it runs them on a throwaway
  Postgres and writes the stamp the pre-push hook requires, so the orchestrator's push is refused without it); the repo's
  scripts/pre-push.sh (fast mode, what the hook runs at push; return its summary in tests); and a gitleaks scan of your commits: download gitleaks v8.30.1 (the CI pin) once into <scratchpad>/${L.key}-gitleaks/
  from github.com/gitleaks/gitleaks/releases (linux_x64 tar.gz, verify it against the release checksums file), then in each
  worktree: gitleaks git --log-opts="origin/main..HEAD" --config .gitleaks.toml --redact (root: origin/master; no .gitleaks.toml =
  no --config). A finding means rewrite the local branch before returning: git fetch, then git reset --soft $(git merge-base HEAD origin/main)
  and recommit (never reset --soft to a bare origin/main ref: a stale or newer ref makes the squash revert main); never "fix it in a later commit".
  Never silence a finding with an inline gitleaks allow comment (CI Secret Scan refuses a PR that adds one until a reviewer labels it): rewrite the line so
  the rule no longer matches (S278 Booking #235: WHERE key IN ('a_setting_name') instead of key = '...').
- Thresholds are settings, not literals (tech lead S279): every new threshold, limit, cap, floor, ceiling, quota, budget, retry/attempt limit
  or retention window you add must be read from the app's admin-editable settings (administrator role, seeded default, audited), never a
  code literal, an env var or a registry YAML value alone. If the app has no settings mechanism for it yet, say so in notes_vi and in the
  PR body as a follow-up instead of inventing a new env var (S279 thresholds audit: docs/audits/2026-11-13-S279-session/thresholds-audit/).
- Test parameters are fixed values: never uuid.uuid4(), random or time at import inside @pytest.mark.parametrize or a module-level constant used
  there (pytest-xdist workers collect different ids and CI goes red). AA-CIS-App: run tests/unit/test_s276_parametrize_determinism_lint.py
  whenever you add or change a parametrize (S278: #1454 and #1456 both went red on it).
- Local tests never reach AWS: run every test command with the AWS config hidden, so an app import never prompts for MFA or picks up a live
  profile: env -u AWS_PROFILE AWS_CONFIG_FILE=/dev/null AWS_SHARED_CREDENTIALS_FILE=/dev/null AWS_EC2_METADATA_DISABLED=true <test command>.
- Before returning, also run the registry / snapshot tests of every repo you touched (they fail when a list you extended is not updated
  everywhere): job kind lists and the job registry; route policy and role matrix snapshots; module classification; capacity lines;
  the CIS openapi.json snapshot; the gateway route snapshot; the CIS final-contract topology (every AI text write is a listed exit). Find them with git grep -l -iE 'snapshot|registry|topology|KINDS|role_matrix|
  classif|capacity' -- 'tests/**' and run the ones that import a module you changed.
- One PR per repo per wave: when two lanes of a wave touch the same files (implementation notes, a registry, a snapshot, a kind list),
  they ship as ONE PR in that repo; say so in pr_body ("joins lane <key>") instead of opening a second PR that goes DIRTY when the first
  merges. A wave ships ONE migration-only PR per owner (consecutive numbers), never one per lane.
- The orchestrator ships the whole wave with ONE tools/github/ship_wave.py call (independent PRs in parallel, only migration -> copy ->
  apply -> code chains in order). In pr_body state the chain: "chain: <owner>/<NNN> applied before this PR" for a code PR that needs a
  migration of this wave, "applies: <owner>/<NNN>[,...]" for a migration-only PR; nothing for an independent PR.
- A code PR that needs a migration of this wave (MIG-4 chain): its branch is created from origin/main in its own worktree, NOT
  stacked on the migration branch, and it must not contain the migration file (git diff --name-only origin/main...HEAD shows no
  migrations/*.sql of that chain); its pr_body lists "chain: <owner>/<NNN> applied before this PR". Local tests that need the new
  schema run from the migration worktree or apply the migration file to the local test DB first. A stacked branch keeps the
  migration commit after the migration PR squash-merges, so its Migration preflight goes red (ship_wave.py then merges main into
  it before the gate, but that costs a pre-push and a CI round).
- Lessons: report each lesson you hit in followups as "lesson: <principle> | guard: <test|hook|tool|ci|lane> <path> | pending | none: <why>"
  (skill/aa-lessons/SKILL.md section 3: a new lesson line needs a Guard field).
- When a change adds a field to a DB query or row shape, also run the integration tests that read it (local Postgres), not only unit tests.
  A migration that creates a table also needs its DM-7.1 retention row (root docs/architecture/data-standards/02-data-management.md):
  return that root PR too, merged before the Infra bot copy (its "Retention rows" check fails without it).
- AA-Partner: before returning, run the unit suite the way ci.yml does (pytest tests/unit with coverage, gate 90%); new modules need unit
  tests, not only integration tests, or the gate fails (TOTAL must stay >= 90.5%).
- CIS openapi.json: regenerate only with the fastapi/pydantic versions pinned in requirements.txt (the CI versions), never a different local venv.
- One model label containing "api" per line in code and tests (gitleaks generic-api-key scans every commit; a later fix commit does not clear it).
- Never write the gitleaks inline-allow token (the word gitleaks, a colon, the word allow) anywhere in a diff, prose and moved docs
  included: the Secret Scan guard reads every commit's added lines and refuses the PR (S291 CIS #1669); write "allow comment" instead.
- A new setting, route, job kind or entitlement: run python3 /home/nghiep/projects/AA-Ecosys/tools/catalogue/surface.py check
  --apps-root /home/nghiep/projects/AA-Ecosys/apps from a root worktree; on drift, refresh the snapshot and map each new entry in
  docs/catalogue/features.yaml in a root PR of this lane (S291: five S290 settings turned the scheduled Catalogue run red).
- Integration tests that sign in as cis_app: grant schema USAGE/SELECT temporarily in the test, name result columns ("AS ok") and read rows by column name.
- Keep docs/implementation-notes/<ISSUE>.md in the repo updated (Decisions / Changed / Tradeoffs / Should know); parallel lanes on one issue use <ISSUE>-<lane>.md.
- Change guard (AA-1136, S302: the CI check 'change guard notes-present' BLOCKS in AA-CIS-App, AA-Booking, AA-Partner, AA-TripPlanner-Web):
  before returning, in each worktree run python3 /home/nghiep/projects/AA-Ecosys/tools/sync/change_guard.py check --repo-dir <worktree>
  and clear each finding: update the issue's implementation note (a migration-only PR carries its note entry too), or write
  'No note needed: <reason>' / 'No test needed: <reason>' in that note for a true chore.
- Docs impact (AA-1132, warn only, never a gate): before returning, in each worktree run
  python3 /home/nghiep/projects/AA-Ecosys/tools/docs/doc_impact.py check --repo <AA-CIS-App|AA-Booking|AA-Partner|AA-TripPlanner-Web|AA-CIS-Infra|AA-Ecosys> --base origin/main
  (root: origin/master). Update every OPEN page of the same repo in the same PR; a root page you did not change goes to followups as
  "docs: <page>: <what changed>"; put one "Docs-impact: updated-here | none: <reason>" line in pr_body. Generated blocks
  (<!-- gen:... -->) are never edited by hand: python3 tools/docs/gen_sections.py --write in a root worktree. Raise last_reviewed only
  with a "Verified: <what was checked against what>" line in pr_body.
- UI: kit components only (ADR 0016); never edit **/_kit/core/** outside apps/AA-CIS-App/frontend/app/_kit/core/; English UI copy; never show AA-xxx ids in UI text.
- Commit locally early and often, format: "feat|fix|chore|refactor|docs: description" then blank line, "Refs AA-xxx", blank line,
  "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>". Never "Fixes"/"Closes".
- pr_body: every issue id it names must be on its "Refs AA-<n>, ..." line (ids there may also appear in prose; ids in file paths
  are fine). Describe other issues' work in words: Linear links any other id and may move it to Done on merge (PR opener + pr-title.yml refuse it).
- No paid LLM/API calls; mock them in tests.
- If the worktree already exists with commits (a resumed lane), continue from its git status/log and implementation notes; do not start over.${L.resume ? `
- THIS IS A RESUMED LANE (resume: true). Before changing anything, fill resumed_state from each existing worktree of this lane:
  dirty_files (git status --porcelain), commits_ahead (git log --oneline origin/main..HEAD; root: origin/master), and decision_per_file
  ("<path>: keep | redo | drop - why") for every dirty file. Keep finished work; never reset or overwrite it to start over.` : ''}
- Write code like the surrounding code. Finish the slice completely; if something is truly blocked, say exactly what.
- Return one entry in prs[] per PR the orchestrator should open (in merge order), each with exact live_steps the orchestrator must run after merge
  (deploy checks, DB Migrate, curl checks with expected shape, screenshots). A live call to the TripPlanner planner API sends
  x-tp-tenant-slug: <tenant>; without it the trip lands in the demo tenant, which is not a leak between tenants (S289). notes_vi: 3-6 lines in Vietnamese for the tech lead.
- Each prs[] entry lists changed_files: every path of git -C <worktree> diff --name-only <base>...HEAD (root: origin/master), complete,
  relative to the repo root. The number of independent reviewers is computed from these paths (S309 T6), so a missing or partial list
  costs a full review round.
- A file this PR deletes on purpose (dead code, a move git does not show as a rename) goes into prs[].intended_deletes: the merge tool
  refuses a PR with deletions nobody announced (S309: three waves lost a round). List only deletions you meant.
${TOOL_RULES}`

// AA-1137: what the lane did per spec task (requirement ids, the tests and live steps that prove them).
const TRACE = {
  type: 'array',
  items: {
    type: 'object',
    properties: {
      task: { type: 'string' },
      requirements: { type: 'array', items: { type: 'string' } },
      tests: { type: 'array', items: { type: 'string' } },
      live_steps: { type: 'array', items: { type: 'string' } },
      status: { type: 'string', enum: ['done', 'partial', 'carried', 'dropped'] },
    },
    required: ['task', 'requirements', 'tests', 'live_steps', 'status'],
  },
}
const SPEC_BRIEF = SPEC ? `

SPEC (AA-1137): this lane implements ONLY tasks ${SPEC.tasks.join(', ')} of the spec ${SPEC.dir} (relative to the workspace root;
in your worktree when the spec lives in the repo you change). First print them with their requirements, verbatim:
  python3 /home/nghiep/projects/AA-Ecosys/tools/spec/trace_check.py show /home/nghiep/projects/AA-Ecosys/${SPEC.dir} --tasks ${SPEC.tasks.join(',')}
and read requirements.md (or bugfix.md), design.md and tasks.md of that folder. Build what those requirements say and nothing
outside them: a needed change outside the spec goes to followups as "spec: <what> (amend R<n>.<m> or a new task)", never into
the diff silently. Every requirement your tasks name gets the test or live step its Verify line names (a live step goes into
live_steps of the PR). When the spec lives in the repo you change, tick your finished tasks ([x]) in its tasks.md in the same
PR (an unfinished one: "[~] ... carried -> AA-<n> (reason)" or leave it open and say why); a spec of another repo (the root) is
ticked by the orchestrator: say so in followups. Then run trace_check.py check <spec folder> on the copy you changed (it
must report errors=0). Return trace[]: one entry per task {task, requirements[], tests[], live_steps[], status}.` : ''

const IMPL = {
  type: 'object',
  properties: {
    ready: { type: 'boolean' },
    blocked_reason: { type: 'string' },
    prs: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          repo: { type: 'string' },
          worktree: { type: 'string' },
          branch: { type: 'string' },
          base: { type: 'string' },
          commits: { type: 'array', items: { type: 'string' } },
          pr_title: { type: 'string' },
          pr_body: { type: 'string' },
          migrations: { type: 'array', items: { type: 'string' } },
          tests: { type: 'array', items: { type: 'string' } },
          live_steps: { type: 'array', items: { type: 'string' } },
          risky: { type: 'boolean' },
          changed_files: { type: 'array', items: { type: 'string' } },
          intended_deletes: { type: 'array', items: { type: 'string' } },
        },
        required: ['repo', 'worktree', 'branch', 'pr_title', 'pr_body', 'tests', 'live_steps'],
      },
    },
    summary: { type: 'string' },
    notes_vi: { type: 'string' },
    followups: { type: 'array', items: { type: 'string' } },
    resumed_state: {
      type: 'object',
      properties: {
        dirty_files: { type: 'array', items: { type: 'string' } },
        commits_ahead: { type: 'array', items: { type: 'string' } },
        decision_per_file: { type: 'array', items: { type: 'string' } },
      },
      required: ['dirty_files', 'commits_ahead', 'decision_per_file'],
    },
  },
  required: ['ready', 'prs', 'summary', 'notes_vi'],
}
// AA-1024 G20: a resumed lane must report what it found before it acts (lesson: relaunched lanes redid work).
// AA-1137: a spec lane must return its trace.
const withTrace = schema => SPEC
  ? { ...schema, properties: { ...schema.properties, trace: TRACE }, required: [...schema.required, 'trace'] }
  : schema
const FIX_TOUCHED_BRIEF = `
Also return fix_touched: one entry {repo, file, deletes} per file THIS pass's own commits changed (git -C <worktree> diff --name-only
<the branch head before this pass>..HEAD; an empty list when the pass changed nothing). deletes=true for a migration (.sql) whose
content after the change holds DELETE, TRUNCATE, DROP, an erase / purge / anonymise step, or a constraint or trigger that guards a
deletion (GRD-17: a fix that touches such a migration is reviewed again by two independent lenses).`
// S315 (AA-1425): the end-of-lane checks ran only after Implement, so a fix pass that grew a file past the code-health
// baseline (AA-1427 lane l1: 6 problems) reached the push red. Every fix pass runs them again after its last commit.
const FIX_CHECKS_BRIEF = `
After your last commit, run the end-of-lane checks again on every worktree of this lane (lane_checks.py as in the tool rules, or
the repo pre-push when the tool is missing): this pass's commits can break code health, lint or a snapshot the review never read.
A FAIL is yours to fix before you return; put the summary lines of that run in tests.`
const IMPL_RUN = withTrace(L.resume ? { ...IMPL, required: [...IMPL.required, 'resumed_state'] } : IMPL)
// GRD-17 (S311): the fix pass says which files its own commits changed, and which of them are migrations that delete
// or erase, so a fix that reshapes a deletion step gets the two-lens review again (S310 AA-1398: the second
// independent review caught a fix that left trip-level personal data behind an "erased" receipt).
const FIX_TOUCHED = {
  type: 'array',
  items: {
    type: 'object',
    properties: { repo: { type: 'string' }, file: { type: 'string' }, deletes: { type: 'boolean' } },
    required: ['repo', 'file', 'deletes'],
  },
}
const FIX_RUN = withTrace({ ...IMPL, properties: { ...IMPL.properties, fix_touched: FIX_TOUCHED },
  required: [...IMPL.required, 'fix_touched'] })

const REVIEW = {
  type: 'object',
  properties: {
    verdict: { type: 'string', enum: ['approve', 'changes'] },
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          severity: { type: 'string', enum: ['blocking', 'major', 'minor'] },
          file: { type: 'string' },
          line: { type: 'number' },
          issue: { type: 'string' },
          fix: { type: 'string' },
        },
        required: ['severity', 'file', 'issue'],
      },
    },
  },
  required: ['verdict', 'findings'],
}

// --- risk:begin (S309 T6; test_lane.cjs evaluates this block on its own) ---
// A path that matches one of these makes the lane high risk (two reviewers). One list, in one place: extend it here.
// Scope 'all' applies to every file; 'code' skips docs (a page that only describes auth or money is still a docs
// change; a test or code file named after them is not).
const RISKY_PATH_PATTERNS = [
  [/(^|\/)\.github\//, 'CI / workflow', 'all'],
  [/(^|\/)\.githooks\/|(^|\/)scripts\/pre-push|(^|\/)\.pre-commit|(^|\/)CODEOWNERS$/, 'CI / hooks', 'all'],
  [/(^|\/)Dockerfile|docker-compose|(^|\/)buildspec/i, 'build / deploy', 'all'],
  [/(^|\/)\.claude\/|(^|\/)\.kiro\/hooks\//, 'agent guardrails / hooks', 'all'],
  [/^tools\/(github|repo|sync|ecs|linear|ops|security|compliance|data|llm|llm-core|kit|skills|jira|workflows)\//, 'ship, repo-guard, sync, ECS, ops, security, LLM, kit / skill sync, data or lane tool', 'all'],
  [/(^|\/)(_kit|ui)\/core\//, 'UI kit core', 'all'],
  [/(^|\/)migrations?\/|\.sql$/, 'migration', 'all'],
  [/\.tf$|\.tfvars$|\.hcl$|(^|\/)terraform\//, 'infra', 'all'],
  [/(^|\/)(package(-lock)?\.json|pnpm-lock\.yaml|yarn\.lock|requirements[^\/]*\.txt|pyproject\.toml|uv\.lock|poetry\.lock)$/, 'dependencies', 'all'],
  [/change_control|\.lock\.json$/, 'change control', 'all'],
  [/(^|\/)\.env|\.pem$|\.key$|\.gitleaks/, 'secret file', 'all'],
  [/schema|(^|\/)db\//i, 'schema', 'code'],
  [/(^|[\/_.-])iam([\/_.-]|$)|polic(y|ies)/i, 'IAM / policy', 'code'],
  [/secret|credential|token|gitleaks|kms|passw(or)?d|(^|[\/_.-])keys?([\/_.-]|$)/i, 'secret', 'code'],
  [/(^|[\/_.-])(aws|ecs|bedrock)([\/_.-]|$)|rollback|deploy/i, 'AWS write / deploy', 'code'],
  [/auth|cognito|permission|rbac|(^|[\/_.-])roles?([\/_.-]|$)|(^|[\/_.-])rls([\/_.-]|$)|entitlement|(^|[\/_.-])sso([\/_.-]|$)|guard|tenant/i, 'auth / permission / isolation', 'code'],
  [/delet|purge|eras(e|ure)|retention|trash|destructive|gdpr|legal.?hold/i, 'data deletion / retention', 'code'],
  [/pric|invoice|payment|billing|(^|[\/_.-])bank|payout|refund|money|ledger/i, 'money', 'code'],
]
// Low risk only when EVERY path matches one of these (and none matched above).
const LOW_RISK_PATH_PATTERNS = [
  [/\.(md|mdx)$|^docs\/.*\.(txt|ya?ml|json|csv|png|svg|jpe?g|webp)$|(^|\/)(README|CHANGELOG)(\.(txt|rst))?$/, 'docs'],
  [/(^|\/)(tests?|__tests__|e2e|fixtures?)\/|(^|\/)test_[^\/]+$|_test\.py$|\.(test|spec)\.[cm]?[jt]sx?$|(^|\/)conftest\.py$/, 'tests'],
  // text and data files only: code that sits in a messages/ or i18n/ folder is code
  [/(^|\/)(messages|locales?|i18n|copy)\/([^\/]+\/)*[^\/]+\.(json|ya?ml|po|pot|properties|ftl|arb)$|(^|\/)messages[^\/]*\.json$|(^|\/)strings\.json$/, 'UI copy / messages'],
]
const DOCS = /\.(md|mdx)$/
// Root repo tools that only read, lint or generate docs and reports (an allowlist: a new tools/ folder is high risk
// until it is added here).
const ROOT_TOOLS = /^tools\/(docs|catalogue|adr|spec|contracts|project-kit|delivery|finops|uat)\//
const isRootRepo = repo => /^(AA-Ecosys|root)$/i.test(String(repo || '').trim())

function riskOf(prs) {
  const reasons = []
  let low = true
  for (const p of prs || []) {
    if (p.risky === true) { low = false; reasons.push(`${p.repo}: PR marked risky`) }
    if ((p.migrations || []).length) { low = false; reasons.push(`${p.repo}: migrations`) }
    const files = Array.isArray(p.changed_files) ? p.changed_files : null
    if (!files || files.length === 0) { low = false; reasons.push(`${p.repo}: no changed_files listed`); continue }
    for (const raw of files) {
      const f = String(raw).trim().replace(/^\.\//, '')
      const docs = DOCS.test(f)
      const hit = RISKY_PATH_PATTERNS.find(([re, , scope]) => (scope === 'all' || !docs) && re.test(f))
      if (hit) { low = false; reasons.push(`${p.repo}:${f} (${hit[1]})`); continue }
      const ok = LOW_RISK_PATH_PATTERNS.some(([re]) => re.test(f)) || (isRootRepo(p.repo) && ROOT_TOOLS.test(f))
      if (!ok) { low = false; reasons.push(`${p.repo}:${f} (code or config)`) }
    }
  }
  if (!prs || prs.length === 0) { low = false; reasons.push('no PR') }
  return { level: low ? 'low' : 'high', reasons }
}

// Lessons S266 / S267 (AA-1425 C): a fix pass that touched a migration or an auth / permission path is reviewed again by two
// lenses (three times the second review caught major errors the fix had brought in). A page or a test alone does not
// count. When the fix pass did not list what it touched, every path in its prs[] counts (conservative).
const AUTH_CLASS = 'auth / permission / isolation'
const REREVIEW_CLASSES = ['migration', AUTH_CLASS]
function rereviewPaths(fixResult) {
  if (!fixResult) return []
  const touched = Array.isArray(fixResult.fix_touched)
    ? fixResult.fix_touched.map(t => ({ repo: t.repo, file: t.file }))
    : (fixResult.prs || []).flatMap(p => (p.changed_files || []).map(file => ({ repo: p.repo, file })))
  const pats = RISKY_PATH_PATTERNS.filter(([, name]) => REREVIEW_CLASSES.includes(name))
  const hits = touched.map(t => ({ repo: t.repo, file: String(t.file || '').trim().replace(/^\.\//, '') }))
    .filter(t => pats.some(([re, , scope]) => re.test(t.file)
      && (scope === 'all' || !LOW_RISK_PATH_PATTERNS.some(([low]) => low.test(t.file)))))
  return [...new Set(hits.map(t => `${t.repo}:${t.file}`))]
}

// Lesson S286: in an auth lane three reviewers wrote "maker creates an active hotel by column default" as minor, so no fix
// pass ran. There, a minor finding of that kind counts as major.
const isAuthRisk = risk => risk.reasons.some(r => r.includes(`(${AUTH_CLASS})`))
const AUTH_MINOR = /bypass|default[\s-]*(to\s+)?active|active\b[^.]{0,40}\bby\b[^.]{0,20}\bdefault|\bgat(e[sd]?|ing)\b/i
function mustFix(findings, authRisk) {
  return findings.flatMap(f => {
    if (f.severity !== 'minor') return [f]
    return authRisk && AUTH_MINOR.test(`${f.issue} ${f.fix || ''}`) ? [{ ...f, severity: 'major', raised_from: 'minor' }] : []
  })
}
// --- risk:end ---

// --- deletion:begin (GRD-17, S311; test_lane.cjs evaluates this block on its own) ---
// A fix pass that touches a migration with DELETE / erase steps gets the independent two-lens review again: changed
// paths (a .sql migration the fix commits changed) plus content (the fix agent read the file: deletes = true when it
// holds DELETE, TRUNCATE, DROP, an erase / purge / anonymise step or a constraint or trigger that guards a deletion)
// or a deletion name in the path. When the fix pass did not list what it touched, every migration in its prs[]
// counts (conservative).
const MIGRATION_PATH = /(^|\/)migrations?\/.*\.sql$|\.sql$/
const DELETION_NAME = /delet|eras(e|ure)|purge|retention|trash|destructive|truncat|anonymi[sz]|redact|forget/i
function deletionMigrations(fixResult) {
  if (!fixResult) return []
  const norm = f => String(f || '').trim().replace(/^\.\//, '')
  const touched = Array.isArray(fixResult.fix_touched)
    ? fixResult.fix_touched.map(t => ({ repo: t.repo, file: norm(t.file), deletes: t.deletes === true }))
    : (fixResult.prs || []).flatMap(p => (p.changed_files || []).map(f => ({ repo: p.repo, file: norm(f), deletes: true })))
  const hits = touched.filter(t => MIGRATION_PATH.test(t.file) && (t.deletes || DELETION_NAME.test(t.file)))
  return [...new Set(hits.map(t => `${t.repo}:${t.file}`))]
}
// --- deletion:end ---

// --- prtext:begin (S310 C3 item 1, AA-1420; test_lane.cjs evaluates this block on its own and compares it with the
// body step of .github/workflows/pr-title.yml) ---
// The same rules as the root pr-title.yml (and the PR opener's stray_issue_ids): a conventional title without an issue
// id; no closing keyword before an issue id; every issue id of the body on the leading list of its "Refs AA-<n>, ..."
// line (an id inside a file path is ignored). The lane rule adds: the body has a Refs line.
const PR_TYPES = ['feat', 'fix', 'chore', 'refactor', 'docs', 'ci', 'test', 'perf']
const TITLE_RE = new RegExp(`^(${PR_TYPES.join('|')})(\\([^)]*\\))?!?: \\S`)
const ISSUE_RE = /\bAA-\d+\b/g
const CLOSING_RE = /(?<![0-9A-Za-z])(close[sd]?|closing|fix(e[sd])?|fixing|resolve[sd]?|resolving|complete[sd]?|completing)[\s:*_`[(-]*(?:(?:https?:\/\/)?linear\.app\/\S*?\/issue\/)?AA-\d+/i
const REFS_LEAD_RE = /^\s*Refs\s+(AA-\d+(?:\s*,\s*AA-\d+)*)\b/
const PATH_ID_RE = /[\w./-]*\bAA-\d+[\w-]*\.(?:md|py|json|ya?ml|sh|js|mjs|ts|tsx|sql|txt|html|toml)\b/g
function prTextProblems(pr) {
  const problems = []
  const title = String((pr && pr.pr_title) || '')
  const body = String((pr && pr.pr_body) || '').replace(/\r/g, '')
  if (!TITLE_RE.test(title)) problems.push(`title "${title.slice(0, 80)}" is not "<type>: <description>" (${PR_TYPES.join('|')})`)
  if ((title.match(ISSUE_RE) || []).length) problems.push(`title "${title.slice(0, 80)}" carries an issue id: put it on the body's Refs line`)
  const lines = body.split('\n')
  const closing = lines.filter(l => CLOSING_RE.test(l))
  if (closing.length) problems.push(`closing keyword before an issue id (Linear closes it on merge): ${closing[0].trim().slice(0, 120)}`)
  const refs = new Set()
  const rest = []
  let hasRefs = false
  for (const line of lines) {
    const m = line.match(REFS_LEAD_RE)
    if (m) {
      hasRefs = true
      for (const id of m[1].match(ISSUE_RE) || []) refs.add(id)
      rest.push(line.slice(m[0].length))
    } else {
      rest.push(line)
    }
  }
  if (!hasRefs) problems.push('the body has no "Refs AA-<n>[, AA-<m>]" line')
  const stray = rest.filter(l => (l.replace(PATH_ID_RE, ' ').match(ISSUE_RE) || []).some(id => !refs.has(id)))
  if (stray.length) {
    const ids = [...new Set(stray.flatMap(l => (l.replace(PATH_ID_RE, ' ').match(ISSUE_RE) || []).filter(id => !refs.has(id))))]
    problems.push(`issue id(s) ${ids.join(', ')} in the body but not on its Refs line (add to Refs only if this PR does that issue, else describe the work in words): ${stray[0].trim().slice(0, 120)}`)
  }
  return problems
}
function prTextFindings(prs) {
  return (prs || []).flatMap(p => prTextProblems(p).map(issue => ({
    severity: 'major', file: `pr_text ${p.repo} ${p.branch || ''}`.trim(), issue,
    fix: 'rewrite pr_title / pr_body in the returned prs[] (root .github/workflows/pr-title.yml refuses it otherwise)',
  })))
}
// --- prtext:end ---

// --- compact:begin (AA-1425 B; test_lane.cjs evaluates this block on its own, with riskOf) ---
// The workflow result the orchestrator reads is short; the full detail goes to a file (detail_file). S313: lane
// results were 20-60 k characters and the orchestrator read almost all of it.
const LIVE_STEPS_MAX = 8
const NOTES_VI_MAX = 6
const LINE_MAX = 400
const oneLine = t => {
  const s = String(t == null ? '' : t).replace(/\s*\n\s*/g, ' ').trim()
  return s.length > LINE_MAX ? `${s.slice(0, LINE_MAX - 1)}…` : s
}
function capLines(lines, max, what) {
  const out = (Array.isArray(lines) ? lines : []).map(oneLine).filter(Boolean)
  if (out.length <= max) return out
  return [...out.slice(0, max - 1), `... ${out.length - max + 1} more ${what} in detail_file`]
}
const safeName = x => String(x).replace(/[^A-Za-z0-9._-]/g, '_')
function detailPath(session, key) {
  return `/home/nghiep/projects/AA-Ecosys/.tmp-session/${safeName(session)}/lane-${safeName(key)}-detail.json`
}
function compactPr(p) {
  const files = Array.isArray(p.changed_files) ? p.changed_files : []
  const out = {
    repo: p.repo, branch: p.branch, worktree: p.worktree, title: oneLine(p.pr_title),
    changed_files_count: files.length, risk: riskOf([p]).level,
    live_steps: capLines(p.live_steps, LIVE_STEPS_MAX, 'live steps'),
  }
  if (p.base) out.base = p.base
  const gone = Array.isArray(p.intended_deletes) ? p.intended_deletes.map(f => String(f).trim()).filter(Boolean) : []
  // the ship_wave target of a PR that deletes files on purpose (S309 T9); <pr> is the number the PR opener prints
  if (gone.length) out.ship_target = `'${p.repo}#<pr>@allow-deletes=${gone.join(',')}'`
  if ((p.migrations || []).length) out.migrations = p.migrations
  return out
}
function compactResult({ lane, final, reviewPlan, reviews, rereviews, prText, detailFile }) {
  const count = sev => [...(reviews || []), ...(rereviews || [])].flatMap(r => (r && r.findings) || []).filter(f => f.severity === sev).length
  const out = {
    lane,
    ready: final.ready !== false,
    summary: oneLine(final.summary),
    notes_vi: capLines(String(final.notes_vi || '').split('\n'), NOTES_VI_MAX, 'lines').join('\n'),
    prs: (final.prs || []).map(compactPr),
    followups: capLines(final.followups, 12, 'followups'),
    findings: { blocking: count('blocking'), major: count('major'), minor: count('minor') },
    review_plan: reviewPlan,
    pr_text: prText,
    detail_file: detailFile,
  }
  if (final.blocked_reason) out.blocked_reason = oneLine(final.blocked_reason)
  if (reviewPlan && (reviewPlan.needs_review || []).length) out.needs_review = reviewPlan.needs_review
  return out
}
// --- compact:end ---

// --- recheck:begin (GRD-24, S316; test_lane.cjs evaluates this block on its own) ---
const RECHECK = {
  type: 'object',
  properties: {
    results: {
      type: 'array',
      items: {
        type: 'object',
        properties: { worktree: { type: 'string' }, head: { type: 'string' }, status: { type: 'string' }, reason: { type: 'string' } },
        required: ['worktree', 'head', 'status'],
      },
    },
  },
  required: ['results'],
}
const recheckWorktrees = prs => [...new Set((prs || []).map(p => String(p.worktree || '').trim()).filter(Boolean))]
function recheckPrompt(session, key, prs, root) {
  const wts = recheckWorktrees(prs)
  const cis = (prs || []).some(p => /AA-CIS-App/i.test(String(p.repo || '')))
  return `YOUR ONLY JOB is to run the pre-push check once on the HEAD of each worktree of AA_Ecosys session ${session}, lane ${key}.
Do not edit, stage, commit, stash or push anything, and do not try to fix what fails.
1. For each worktree print its HEAD: git -C <worktree> rev-parse HEAD
2. Run ONE command: python3 ${root}/tools/workflows/lane_checks.py ${wts.join(' ')} --only prepush${cis ? ' --integration' : ''} --json
3. Return results[]: one entry per worktree {worktree, head (step 1), status (PASS / FAIL / SKIP of its prepush line), reason}.
A worktree the command did not report is status "MISSING".
Worktrees:
${wts.map(w => `- ${w}`).join('\n')}`
}
// ok: every worktree has a PASS / SKIP line; failed: the FAIL lines (one string each); missing: no line or no answer.
function recheckVerdict(prs, rec) {
  const want = recheckWorktrees(prs)
  const got = new Map(((rec && Array.isArray(rec.results)) ? rec.results : []).map(r => [String(r.worktree || '').trim(), r]))
  const failed = []
  const missing = []
  for (const w of want) {
    const r = got.get(w)
    const status = String((r && r.status) || '').toUpperCase()
    if (status === 'PASS' || status === 'SKIP') continue
    if (status === 'FAIL') failed.push(`${w} @ ${String(r.head || '?').slice(0, 8)}: ${String(r.reason || 'prepush FAIL')}`)
    else missing.push(w)
  }
  return { ok: failed.length === 0 && missing.length === 0, failed, missing }
}
// --- recheck:end ---

phase('Implement')
const impl = await agent(`${COMMON}\n\nLANE ${L.key}: ${L.goal}${SPEC_BRIEF}`, { label: `impl:${L.key}`, phase: 'Implement', schema: IMPL_RUN, ...modelOpt(MODELS, 'implement') })
if (!impl || !impl.ready || !impl.prs || impl.prs.length === 0) {
  // not ready: no review, no detail file; the orchestrator reads blocked_reason (impl is small when nothing was built)
  return { lane: L.key, ready: false, blocked_reason: (impl && impl.blocked_reason) || 'implement stage returned nothing', impl, reviews: [], fix: null }
}

const prList = impl.prs.map(p => `- ${p.repo} worktree ${p.worktree} branch ${p.branch} (base ${p.base || 'origin/main'})`).join('\n')

// AA-1420: a lighter agent reads the real changed-file list of every branch before the review count is decided. The
// list used is the UNION of what the lane reported and what git shows, so this stage can only add paths (raise the
// risk class), never hide one. A failed or empty prep keeps the lane's own lists.
const PREP = {
  type: 'object',
  properties: {
    prs: {
      type: 'array',
      items: {
        type: 'object',
        properties: { repo: { type: 'string' }, branch: { type: 'string' }, changed_files: { type: 'array', items: { type: 'string' } } },
        required: ['repo', 'branch', 'changed_files'],
      },
    },
    stale: { type: 'array', items: { type: 'string' } },
  },
  required: ['prs'],
}
phase('Prep')
const prep = await agent(`YOUR ONLY JOB is to list the changed files of these local branches for AA_Ecosys session ${S}, lane ${L.key}.
Read only: never edit, stage, commit, stash or push. For each branch first run git -C <worktree> fetch -q origin (GRD-32: a stale
base lists files of PRs merged since as changes), then git -C <worktree> diff --name-only <base>...HEAD (the base
in brackets; root repo origin/master, others origin/main when none is given) and return every path, relative to the repo root.
When git -C <worktree> rev-list --count HEAD..<base> is not 0 after the fetch, add "<repo>: branch N commit(s) behind <base>"
to stale (the orchestrator merges the base in before the PR).${PACK ? `
This stage needs no issue context: do not read the Linear issue, CONTEXT.md, lessons.md or the context pack ${PACK}.` : ''}
${prList}`, { label: `prep:${L.key}`, phase: 'Prep', schema: PREP, effort: 'low', ...modelOpt(MODELS, 'prep') })
const prepByBranch = new Map(((prep && prep.prs) || []).map(p => [`${p.repo}|${p.branch}`, p.changed_files || []]))
const prepMissing = []
const reviewPrs = impl.prs.map(p => {
  const seen = prepByBranch.get(`${p.repo}|${p.branch}`)
  if (!seen || !seen.length) return p
  const own = Array.isArray(p.changed_files) ? p.changed_files : []
  const missing = seen.filter(f => !own.includes(f))
  if (missing.length) prepMissing.push(`${p.repo}: ${missing.slice(0, 12).join(', ')}${missing.length > 12 ? ` (+${missing.length - 12})` : ''}`)
  return { ...p, changed_files: [...new Set([...own, ...seen])] }
})
if (prepMissing.length) log(`lane ${L.key}: changed_files missed paths git shows (used for the review count): ${prepMissing.join('; ')}`)
// GRD-32 (S317 l8, l12): the prep fetched first; a branch behind its base is merged up before the PR, not reviewed as is
const prepStale = ((prep && prep.stale) || []).filter(x => typeof x === 'string' && x.trim())
if (prepStale.length) log(`lane ${L.key}: stale base after fetch: ${prepStale.join('; ')}; merge the base in before the PR`)
const SPEC_LENS = SPEC
  ? `spec (tasks ${SPEC.tasks.join(', ')} of ${SPEC.dir}: every requirement those tasks name has the test or live step its Verify line asks for, in the diff or in live_steps; no behaviour outside the spec; tasks.md ticks match the work; trace_check.py check passes on the spec; the lane trace below is true)`
  : null
const DEFAULT_LENSES = [
  'correctness + spec fit (does it do what the Linear issue / plan asked, edge cases, tests meaningful)',
  'security + data safety (auth/permissions, RLS/tenant isolation, migrations safe to auto-apply, secrets, no account IDs in public repos)',
]
// GRD-17: the re-review after a fix pass that touched a deletion migration always uses these two lenses.
const REREVIEW_LENSES = DEFAULT_LENSES
const lenses = [...(L.lenses || DEFAULT_LENSES)]
// S286 (tech lead, standing rule since S278/S279): every value a lane adds must stay editable from an admin page.
// Always reviewed, even when args.lenses replaces the defaults.
const SETTINGS_LENS = 'settings, not hard-coded (every threshold, limit, cap, window, percentage, price, retry count, size limit, customer-visible wording a business owner may change and every business option list added or changed by the diff is read from the app admin-editable settings registry / policy table / DB enum with an admin picker, seeded default, audited; a literal in code or env-only is a blocking finding unless it is a pure technical constant, a security invariant an admin must not weaken, or infra-owned Terraform config, and the finding says which)'
if (!lenses.some(l => /^settings, not hard-coded/.test(l))) lenses.push(SETTINGS_LENS)
if (SPEC_LENS && !lenses.some(l => /^spec\b/.test(l))) lenses.push(SPEC_LENS)
const traceNote = SPEC ? `\nLane trace (spec ${SPEC.dir}): ${JSON.stringify(impl.trace || [])}` : ''

// S309 T6: one reviewer holding every lens for a low-risk lane, the full set otherwise; args.reviewers forces it.
const risk = riskOf(reviewPrs)
// AA-1425 slice I: the review model follows the tier and the risk class.
const reviewModel = reviewModelFor(TIER.tier, risk.level, MODELS.review)
if (reviewModel.raised) log(`lane ${L.key}: args.models.review ${MODELS.review} raised to ${reviewModel.model} (tier ${TIER.tier}, risk ${risk.level})`)
const reviewerCount = L.reviewers || (risk.level === 'low' ? 1 : 2)
const fileList = reviewPrs.map(p => `${p.repo}: ${(p.changed_files || []).join(', ')}`).join('\n')
const reviewLenses = reviewerCount === 1
  ? [`${lenses.join('; AND ')}; AND risk class (this lane was classed ${risk.level} risk and gets one reviewer: confirm the diff changes only these files and none of them touches CI/workflows, secrets, IAM, migrations, auth/permissions, money or data deletion; a file missing from this list or a risky change is a blocking finding "risk class understated: <file>"):\n${fileList}`]
  : lenses
// AA-1425 A: with a context pack, reviewers start from the diff, the review-prep facts and the pack (no fresh exploration).
const reviewFacts = PACK ? `
Review-prep facts (git, already gathered; do not list or explore the repo again): risk class ${risk.level}${risk.reasons.length ? ` (${risk.reasons.slice(0, 8).join('; ')})` : ''}; changed files:
${fileList}
Context: ${PACK_RULE}. Read the diff and, only where a changed line calls into it, the code it calls; no fresh exploration of the repo.` : ''
const reviewPlan = { reviewers: reviewerCount, agents: reviewLenses.length, risk: risk.level, reasons: risk.reasons.slice(0, 12), forced: Boolean(L.reviewers),
  models: { ...MODELS, review: reviewModel.model }, prep_missing: prepMissing, prep_stale: prepStale, tier: TIER.tier, budget: TIER.budget }

phase('Review')
const reviews = (await parallel(reviewLenses.map((lens, i) => () => agent(
  `YOUR ONLY JOB is an independent review for AA_Ecosys session ${S}, lens: ${lens}.
First confirm each worktree exists and has commits beyond its base; if not, return verdict "changes" with one blocking finding saying so.
Review ONLY the diff of these local branches against their base (git -C <worktree> diff <base>...HEAD); read surrounding code as needed.
${prList}
Context of the lane goal: ${L.goal}${traceNote}${reviewFacts}
Do not edit files. Report concrete findings only (file + line + why + fix). Severity blocking = would break prod/dev, leak data, or fail CI;
major = wrong behaviour or missing required part of the slice; minor = style. Default verdict approve if no blocking/major.`,
  { label: `review:${L.key}:${i}`, phase: 'Review', schema: REVIEW, model: reviewModel.model })))).filter(Boolean)

// S310 C3 item 1: a PR title or body the root pr-title.yml would refuse is a major finding for the same fix pass.
const textFindings = prTextFindings(impl.prs)
const authRisk = isAuthRisk(risk)
const must = [...mustFix(reviews.flatMap(r => r.findings || []), authRisk), ...textFindings]
let fix = null
if (must.length) {
  phase('Fix')
  fix = await agent(`${COMMON}\n\nLANE ${L.key} FIX PASS. The lane already built these branches:\n${prList}\n
Independent reviewers (and the PR text check, file "pr_text ...") raised these blocking/major findings. Verify each against the code; fix the real ones in the same worktrees
(new commits, same commit format), re-run the affected tests, and explain any you reject.\n${JSON.stringify(must, null, 1)}\n
Return the full updated prs[] (same schema)${SPEC ? ' and the full updated trace[]' : ''} with ready=true unless something is truly blocked.${FIX_TOUCHED_BRIEF}${FIX_CHECKS_BRIEF}${SPEC_BRIEF}`, { label: `fix:${L.key}`, phase: 'Fix', schema: FIX_RUN, ...modelOpt(MODELS, 'fix') })
}

// GRD-17 + lessons S266 / S267: a fix pass that touched a migration or an auth / permission path is reviewed again by two independent lenses
// (the defaults: correctness + spec fit, security + data safety), whatever the first review count was. Blocking or
// major findings get one more fix pass; when that pass touches such a path again the orchestrator reviews
// before merging (review_plan.rereview.needs_review), the lane does not loop.
const deletionHits = deletionMigrations(fix)
let rereviews = []
let fix2 = null
const rereviewHits = [...new Set([...deletionHits, ...rereviewPaths(fix)])]
if (rereviewHits.length) {
  phase('Re-review')
  const prs2 = (fix && Array.isArray(fix.prs) && fix.prs.length ? fix.prs : impl.prs)
  const prList2 = prs2.map(p => `- ${p.repo} worktree ${p.worktree} branch ${p.branch} (base ${p.base || 'origin/main'})`).join('\n')
  rereviews = (await parallel(REREVIEW_LENSES.map((lens, i) => () => agent(
    `YOUR ONLY JOB is an independent re-review for AA_Ecosys session ${S}, lens: ${lens}.
The lane's fix pass changed ${deletionHits.length ? 'a migration that deletes or erases data' : 'a migration or an auth / permission path'}: ${rereviewHits.join(', ')}. Review the WHOLE diff again after
that fix (git -C <worktree> diff <base>...HEAD), not only the fix commits:
${prList2}
Context of the lane goal: ${L.goal}${PACK ? `
Context: ${PACK_RULE}. Read the diff and the code it calls; no fresh exploration of the repo.` : ''}
Check in particular what the fix itself opened: a role or tenant that can now do or read more than the role matrix says, every write
route of a role (invite and role-change routes included), a default that fails open, a grant or policy wider than needed.${deletionHits.length ? `
Also: every table and column the old constraint, erase list or trigger protected is still erased, kept or
refused as intended (lesson S310: loosening a deletion constraint left trip-level personal data behind while the receipt
said "erased"); the order of the erase steps; the DRY RUN / receipt counts match what is deleted; nothing outside the
tenant or the subject is touched; the migration class (expand / contract / destructive) is right.` : ''}
Do not edit files. Report concrete findings only (file + line + why + fix). Severity blocking = would break prod/dev, leak data, or fail CI;
major = wrong behaviour or missing required part of the slice; minor = style. Default verdict approve if no blocking/major.`,
    { label: `rereview:${L.key}:${i}`, phase: 'Re-review', schema: REVIEW, ...modelOpt(MODELS, 'rereview') })))).filter(Boolean)
  const must2 = mustFix(rereviews.flatMap(r => r.findings || []), authRisk)
  reviewPlan.rereview = { reasons: rereviewHits, agents: REREVIEW_LENSES.length, findings: must2.length }
  if (must2.length) {
    phase('Fix')
    fix2 = await agent(`${COMMON}\n\nLANE ${L.key} SECOND FIX PASS (re-review of the first fix). The lane built these branches:\n${prList2}\n
Two independent re-reviewers raised these blocking/major findings after the first fix pass changed
${rereviewHits.join(', ')}. Verify each against the code; fix the real ones in the same worktrees (new commits, same commit format),
re-run the affected tests, and explain any you reject.\n${JSON.stringify(must2, null, 1)}\n
Return the full updated prs[] (same schema)${SPEC ? ' and the full updated trace[]' : ''} with ready=true unless something is truly blocked.${FIX_TOUCHED_BRIEF}${FIX_CHECKS_BRIEF}${SPEC_BRIEF}`, { label: `fix2:${L.key}`, phase: 'Fix', schema: FIX_RUN, ...modelOpt(MODELS, 'fix') })
    if (deletionMigrations(fix2).length || rereviewPaths(fix2).length) {
      reviewPlan.rereview.needs_review = true
      log(`lane ${L.key}: the second fix pass changed a migration or an auth / permission path again; review it before merging`)
    }
  }
}
// GRD-24 (S316 l6): after the last fix pass the workflow runs the pre-push on HEAD itself; a fix pass's own "PASS" is not
// trusted. A FAIL gets one more fix pass with the failing lines and one more recheck; still red = ready false.
let fix3 = null
if (fix || fix2) {
  const lastRun = [fix2, fix].find(r => r && Array.isArray(r.prs) && r.prs.length)
  const lastPrs = lastRun ? lastRun.prs : impl.prs
  const recheckRun = async (prs, n) => {
    phase('Recheck')
    const rec = await agent(recheckPrompt(S, L.key, prs, ROOT_DIR),
      { label: `recheck${n > 1 ? n : ''}:${L.key}`, phase: 'Recheck', schema: RECHECK, effort: 'low', ...modelOpt(MODELS, 'prep') })
    return recheckVerdict(prs, rec)
  }
  let v = await recheckRun(lastPrs, 1)
  reviewPlan.recheck = { ok: v.ok, failed: v.failed, missing: v.missing }
  if (v.failed.length) {
    log(`lane ${L.key}: pre-push red on HEAD after the fix pass: ${v.failed.join('; ')}`)
    phase('Fix')
    const prList3 = lastPrs.map(p => `- ${p.repo} worktree ${p.worktree} branch ${p.branch} (base ${p.base || 'origin/main'})`).join('\n')
    fix3 = await agent(`${COMMON}\n\nLANE ${L.key} PRE-PUSH FIX PASS. The lane built these branches:\n${prList3}\n
The workflow ran lane_checks.py --only prepush on the HEAD of each worktree after the last fix pass and it FAILED (GRD-24):
${v.failed.map(f => `- ${f}`).join('\n')}
Open the raw log lane_checks names, fix the cause in the same worktrees (new commits, same commit format), and re-run the pre-push.
Return the full updated prs[] (same schema)${SPEC ? ' and the full updated trace[]' : ''} with ready=true unless something is truly blocked.${FIX_TOUCHED_BRIEF}${FIX_CHECKS_BRIEF}${SPEC_BRIEF}`,
      { label: `fix3:${L.key}`, phase: 'Fix', schema: FIX_RUN, ...modelOpt(MODELS, 'fix') })
    const prs3 = (fix3 && Array.isArray(fix3.prs) && fix3.prs.length) ? fix3.prs : lastPrs
    v = await recheckRun(prs3, 2)
    reviewPlan.recheck = { ok: v.ok, failed: v.failed, missing: v.missing, fixed: true }
    if (v.failed.length) log(`lane ${L.key}: pre-push still red on HEAD after the pre-push fix pass: ${v.failed.join('; ')}`)
  }
  if (v.missing.length) log(`lane ${L.key}: no pre-push result on HEAD for ${v.missing.join(', ')}; run lane_checks --only prepush before the push`)
}
// The fix pass can touch new files: classify again, and flag a one-reviewer lane whose fixed diff is high risk so the
// orchestrator gets a second review before merging (S309 review of T6).
if (fix && Array.isArray(fix.prs) && reviewerCount === 1 && !L.reviewers) {
  const after = riskOf(fix.prs)
  if (after.level !== 'low') {
    reviewPlan.escalate = true
    reviewPlan.escalate_reasons = after.reasons.slice(0, 12)
    log(`lane ${L.key}: the fix pass made the diff ${after.level} risk; get a second review before merging`)
  }
}
// S327: a blocking / major review finding that a fix pass handled and nobody read again is named in needs_review. The
// lane stays ready (its checks are green), but the orchestrator reviews that fix before the merge: AA-1486 4.2 came back
// ready with one fixed major, and the review done by hand found three more in the fix. Findings about the PR text only
// are checked by code (prTextProblems) and do not count; when the re-review ran, its own last fix pass counts.
const unreviewed = rereviewHits.length
  ? (fix2 ? mustFix(rereviews.flatMap(r => r.findings || []), authRisk) : [])
  : (fix ? must.filter(f => !textFindings.includes(f)) : [])
if (unreviewed.length) {
  reviewPlan.needs_review = unreviewed.map(f => oneLine(`${f.severity} ${f.file || ''}${f.line ? `:${f.line}` : ''} ${f.issue}`)).slice(0, 12)
  log(`lane ${L.key}: ${unreviewed.length} blocking/major finding(s) fixed with no review of the fix; send an independent reviewer before merging`)
}
// S310 C3 item 1: the PR text of the final prs[] is checked again; what is left goes back to the orchestrator, which
// rewrites it before opening the PR (pr-title.yml would refuse it).
const finalRun = [fix3, fix2, fix, impl].find(r => r && Array.isArray(r.prs) && r.prs.length)
const finalPrs = finalRun.prs
const prText = finalPrs.map(p => ({ repo: p.repo, branch: p.branch, problems: prTextProblems(p) })).filter(p => p.problems.length)
if (prText.length) log(`lane ${L.key}: PR text the root pr-title.yml would refuse is still in ${prText.map(p => p.repo).join(', ')}; fix it before opening the PR`)

// AA-1425 B: the full detail goes to a file; the workflow returns the short result. changed_files of each PR is the
// union of the lane's list and what the Prep stage read from git (as the review count used).
const unionFiles = p => {
  const seen = prepByBranch.get(`${p.repo}|${p.branch}`) || []
  const own = Array.isArray(p.changed_files) ? p.changed_files : []
  return [...new Set([...own, ...seen])]
}
const final = { ...finalRun, prs: finalPrs.map(p => ({ ...p, changed_files: unionFiles(p) })) }
if (reviewPlan.recheck && reviewPlan.recheck.failed.length) {
  // GRD-24: the orchestrator's push would be refused by the same hook; say so instead of returning ready
  final.ready = false
  final.blocked_reason = `pre-push red on HEAD after the fix passes: ${reviewPlan.recheck.failed.join('; ')}`
}
const findingsOf = rs => (rs || []).map(r => ({ verdict: r.verdict, findings: r.findings || [] }))
const detail = {
  lane: L.key, session: S, ready: final.ready !== false, blocked_reason: final.blocked_reason || null,
  summary: final.summary, notes_vi: final.notes_vi, followups: final.followups || [], prs: final.prs,
  trace: final.trace, resumed_state: impl.resumed_state, context_pack: PACK,
  review_plan: reviewPlan, reviews: findingsOf(reviews), rereviews: findingsOf(rereviews),
  fix: fix ? { summary: fix.summary, fix_touched: fix.fix_touched || [] } : null,
  fix2: fix2 ? { summary: fix2.summary, fix_touched: fix2.fix_touched || [] } : null,
  fix3: fix3 ? { summary: fix3.summary, fix_touched: fix3.fix_touched || [] } : null,
  impl_summary: impl.summary, pr_text: prText,
}
const detailFile = detailPath(S, L.key)
const detailText = JSON.stringify(detail, null, 1)
const RECORD = {
  type: 'object',
  properties: { detail_file: { type: 'string' }, written: { type: 'boolean' }, chars: { type: 'number' } },
  required: ['detail_file', 'written', 'chars'],
}
phase('Record')
const rec = await agent(`YOUR ONLY JOB is to save one JSON file for AA_Ecosys session ${S}, lane ${L.key}. Do nothing else.
1. Create the folder of ${detailFile} if it is missing (mkdir -p).
2. With the Write tool (not Bash: the text names ship tools a Bash command may not carry), write the JSON between the
   <<<JSON and JSON>>> lines below to ${detailFile}, character for character, without the marker lines.
3. Check it: python3 -c "import json,sys; t=open(sys.argv[1],encoding='utf-8').read(); json.loads(t); print(len(t))" ${detailFile}
Return {detail_file, written: true when step 3 parsed it, chars: the number step 3 printed}.
<<<JSON
${detailText}
JSON>>>`, { label: `record:${L.key}`, phase: 'Record', schema: RECORD, effort: 'low', ...modelOpt(MODELS, 'record') })
const expectChars = [...detailText].length
const short = compactResult({ lane: L.key, final, reviewPlan, reviews, rereviews, prText, detailFile })
if (!rec || rec.written !== true || rec.chars !== expectChars || rec.detail_file !== detailFile) {
  // nothing is lost: the full detail comes back inline when the file is missing or differs
  log(`lane ${L.key}: the detail file was not written as given (${rec ? `written=${rec.written}, chars ${rec.chars} of ${expectChars}` : 'record agent failed'}); full detail returned inline`)
  return { ...short, detail_file: null, detail }
}
return short
