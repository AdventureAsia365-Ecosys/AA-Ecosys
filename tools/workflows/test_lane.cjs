// Tests for tools/workflows/lane.js (AA-1137 spec lanes; S309 T6 review count by risk). Run: node --test tools/workflows/test_lane.cjs
// The Workflow harness gives the script `args`, `agent`, `phase` and `parallel` and runs it as an async body; this
// test does the same with a scripted agent() that records each prompt and schema and returns canned results.
'use strict'
const test = require('node:test')
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')

const SRC = fs.readFileSync(path.join(__dirname, 'lane.js'), 'utf8').replace(/^export const meta/m, 'const meta')
const AsyncFunction = Object.getPrototypeOf(async function () {}).constructor

// The Record stage (AA-1425 B) gets the lane detail between <<<JSON / JSON>>> lines; by default the scripted agent
// "writes" it faithfully (recorded holds the parsed detail); recordResult overrides what it returns.
const recordedOf = prompt => {
  const m = String(prompt).match(/\n<<<JSON\n([\s\S]*)\nJSON>>>$/)
  return m ? m[1] : null
}
// GRD-24: the Recheck stage answers PASS for every worktree unless recheckResults (one answer per recheck, in order) says otherwise.
const recheckPass = prompt => ({ results: [...String(prompt).matchAll(/^- (\S+)$/gm)].map(m => ({ worktree: m[1], head: 'f'.repeat(40), status: 'PASS' })) })
async function runLane(args, { implResult, reviewFindings = [], fixResult, rereviewFindings = [], fix2Result, fix3Result, recheckResults = [], prepResult = null, recordResult } = {}) {
  const calls = []
  const logs = []
  let recorded = null
  const agent = async (prompt, opts) => {
    calls.push({ prompt, ...opts })
    if (opts.phase === 'Implement') return implResult
    if (opts.phase === 'Prep') return prepResult
    if (opts.phase === 'Record') {
      const text = recordedOf(prompt)
      recorded = text === null ? null : JSON.parse(text)
      if (recordResult !== undefined) return typeof recordResult === 'function' ? recordResult(text, prompt) : recordResult
      const file = (String(prompt).match(/write the JSON .*? to (\S+), character/s) || [])[1]
      return { detail_file: file, written: true, chars: [...text].length }
    }
    if (opts.phase === 'Review') return { verdict: reviewFindings.length ? 'changes' : 'approve', findings: reviewFindings }
    if (opts.phase === 'Re-review') return { verdict: rereviewFindings.length ? 'changes' : 'approve', findings: rereviewFindings }
    if (opts.phase === 'Recheck') {
      const next = recheckResults.length ? recheckResults.shift() : null
      return next ? (typeof next === 'function' ? next(prompt) : next) : recheckPass(prompt)
    }
    if (String(opts.label).startsWith('fix3:')) return fix3Result || { ...implResult, fix_touched: [] }
    if (String(opts.label).startsWith('fix2:')) return fix2Result || { ...implResult, fix_touched: [] }
    return fixResult || { ...implResult }
  }
  const parallel = async fns => Promise.all(fns.map(f => f()))
  const phase = () => {}
  const log = msg => logs.push(msg)
  const fn = new AsyncFunction('args', 'agent', 'phase', 'parallel', 'log', SRC)
  const out = await fn(args, agent, phase, parallel, log)
  return { out, calls, logs, recorded }
}

const BASE = { key: 'l1-demo', goal: 'AA-900: demo slice', session: 'S285', date: '19/11/2026', tier: 'M', budget: 8,
  settings: 'none: a demo slice with no number' }
const PR = { repo: 'AA-Ecosys', worktree: '/w', branch: 'b', pr_title: 'docs: demo slice', pr_body: 'Refs AA-900', tests: [], live_steps: [] }
const IMPL = { ready: true, prs: [PR], summary: 's', notes_vi: 'n' }

test('a lane without spec keeps its schema, lenses and prompt', async () => {
  const { calls } = await runLane(BASE, { implResult: IMPL })
  const impl = calls.find(c => c.phase === 'Implement')
  assert.ok(!('trace' in impl.schema.properties))
  assert.ok(!impl.schema.required.includes('trace'))
  assert.ok(!impl.prompt.includes('SPEC (AA-1137)'))
  const reviews = calls.filter(c => c.phase === 'Review')
  assert.equal(reviews.length, 3)
  assert.ok(reviews.some(r => /lens: settings, not hard-coded/.test(r.prompt)))
})

test('a spec lane requires trace, briefs the tasks and adds the spec lens', async () => {
  const trace = [{ task: 'T1', requirements: ['R1.1'], tests: ['tests/unit/test_bell.py'], live_steps: [], status: 'done' }]
  const { calls } = await runLane({ ...BASE, spec: '.kiro/specs/AA-900-demo', tasks: ['T1', 'T2'] },
    { implResult: { ...IMPL, trace } })
  const impl = calls.find(c => c.phase === 'Implement')
  assert.ok(impl.schema.required.includes('trace'))
  assert.deepEqual(impl.schema.properties.trace.items.required, ['task', 'requirements', 'tests', 'live_steps', 'status'])
  assert.match(impl.prompt, /implements ONLY tasks T1, T2 of the spec \.kiro\/specs\/AA-900-demo/)
  assert.match(impl.prompt, /trace_check\.py show \/home\/nghiep\/projects\/AA-Ecosys\/\.kiro\/specs\/AA-900-demo --tasks T1,T2/)
  const reviews = calls.filter(c => c.phase === 'Review')
  assert.equal(reviews.length, 4)
  assert.ok(reviews.some(r => /lens: spec \(tasks T1, T2/.test(r.prompt)))
  assert.ok(reviews.every(r => r.prompt.includes('"task":"T1"')))
})

test('custom lenses get the spec lens once', async () => {
  const lenses = ['ui kit', 'spec: my own wording']
  const { calls } = await runLane({ ...BASE, spec: 's', tasks: ['T1'], lenses }, { implResult: { ...IMPL, trace: [] } })
  // custom lenses + the always-on settings lens; the spec lens is not added twice
  assert.equal(calls.filter(c => c.phase === 'Review').length, 3)
  const { calls: c2 } = await runLane({ ...BASE, spec: 's', tasks: ['T1'], lenses: ['ui kit'] },
    { implResult: { ...IMPL, trace: [] } })
  assert.equal(c2.filter(c => c.phase === 'Review').length, 3)
  assert.ok(c2.some(c => c.phase === 'Review' && /lens: settings, not hard-coded/.test(c.prompt)))
})

test('the fix pass of a spec lane also returns trace', async () => {
  const finding = { severity: 'major', file: 'x', issue: 'y' }
  const { calls } = await runLane({ ...BASE, spec: 's', tasks: ['T1'] },
    { implResult: { ...IMPL, trace: [] }, reviewFindings: [finding] })
  const fix = calls.find(c => c.phase === 'Fix')
  assert.ok(fix.schema.required.includes('trace'))
  assert.match(fix.prompt, /full updated trace\[\]/)
  assert.ok(!fix.schema.required.includes('resumed_state'))
})

test('every fix pass runs the end-of-lane checks again after its last commit (S315)', async () => {
  const finding = { severity: 'major', file: 'x', issue: 'y' }
  const { calls } = await runLane({ ...BASE }, { implResult: IMPL, reviewFindings: [finding] })
  const fixes = calls.filter(c => c.phase === 'Fix')
  assert.ok(fixes.length >= 1)
  for (const f of fixes) assert.match(f.prompt, /run the end-of-lane checks again on every worktree/)
})

test('bad spec args are refused before any agent runs', async () => {
  await assert.rejects(runLane({ ...BASE, tasks: ['T1'] }, { implResult: IMPL }), /tasks needs args\.spec/)
  await assert.rejects(runLane({ ...BASE, spec: 's' }, { implResult: IMPL }), /non-empty list of task ids/)
  await assert.rejects(runLane({ ...BASE, spec: 's', tasks: [] }, { implResult: IMPL }), /non-empty list/)
  await assert.rejects(runLane({ ...BASE, spec: 7, tasks: ['T1'] }, { implResult: IMPL }), /folder path/)
})

// --- S309 T6: review count by risk -------------------------------------------------------------------------------
// The risk block of lane.js is evaluated on its own, so the classifier is unit-tested without running a lane.
function riskBlock() {
  const m = SRC.match(/\/\/ --- risk:begin[^\n]*\n([\s\S]*?)\/\/ --- risk:end ---/)
  assert.ok(m, 'lane.js keeps its risk block between the risk:begin / risk:end markers')
  return new Function(`${m[1]}\nreturn { riskOf, RISKY_PATH_PATTERNS, LOW_RISK_PATH_PATTERNS }`)()
}
const pr = (repo, files, extra = {}) => ({ ...PR, repo, changed_files: files, ...extra })

test('riskOf: docs, tests, UI copy and safe root tools are low risk', () => {
  const { riskOf } = riskBlock()
  const low = [
    [pr('AA-Ecosys', ['docs/ops/runbook.md', 'docs/ops/runbook.vi.md', 'skill/aa-session/SKILL.md'])],
    [pr('AA-CIS-App', ['api/tests/unit/test_digest.py', 'frontend/app/admin/__tests__/page.test.tsx'])],
    [pr('AA-Partner', ['web/messages/en.json', 'web/app/i18n/vi.json'])],
    [pr('AA-Ecosys', ['tools/docs/gen_sections.py', 'tools/catalogue/surface.py', 'tools/adr/check_adr_numbers.py'])],
    [pr('AA-CIS-App', ['frontend/app/locales/en/admin.yaml', 'docs/diagrams/flow.svg', 'README'])],
    // a page that only describes auth, money or deletion is still a docs change
    [pr('AA-Ecosys', ['docs/security/auth-overview.md', 'docs/business/pricing-guide.md'])],
    [pr('AA-Booking', ['README.md']), pr('AA-Ecosys', ['docs/catalogue/features.yaml'])],
  ]
  for (const prs of low) assert.equal(riskOf(prs).level, 'low', JSON.stringify(prs.map(p => p.changed_files)))
})

test('riskOf: CI, secrets, IAM, migrations, auth, money, deletion and app code are high risk', () => {
  const { riskOf } = riskBlock()
  const high = [
    ['AA-Ecosys', '.github/workflows/docs-lint.yml', /CI \/ workflow/],
    ['AA-Ecosys', '.claude/hooks/lane_start_guard.py', /agent guardrails/],
    ['AA-Ecosys', 'tools/github/merge_tool.py', /ship, repo-guard/],
    ['AA-CIS-Infra', 'modules/iam/main.tf', /infra/],
    ['AA-Booking', 'migrations/093_add_x.sql', /migration/],
    ['AA-CIS-App', 'api/services/auth/session.py', /auth/],
    ['AA-CIS-App', 'api/tests/unit/test_permissions_matrix.py', /auth/],
    ['AA-Booking', 'api/services/invoice_totals.py', /money/],
    ['AA-Partner', 'api/jobs/purge_old_rows.py', /data deletion/],
    ['AA-CIS-App', 'api/config/secrets_loader.py', /secret/],
    ['AA-CIS-App', 'requirements.txt', /dependencies/],
    ['AA-CIS-App', 'frontend/app/admin/tours/page.tsx', /code or config/],
    ['AA-Ecosys', 'skill/aa-session/tool.py', /code or config/],
    // root tools are low only in the root repo
    ['AA-CIS-App', 'tools/docs/x.py', /code or config/],
    // code inside a docs, messages, locales, i18n or copy folder is code (review S309 l21)
    ['AA-CIS-App', 'api/messages/handler.py', /code or config/],
    ['AA-CIS-App', 'frontend/app/copy/route.ts', /code or config/],
    ['AA-CIS-App', 'api/i18n/loader.py', /code or config/],
    ['AA-Ecosys', 'docs/run.sh', /code or config/],
    ['AA-Ecosys', 'README.sh', /code or config/],
    // UI kit core is high risk whatever the file
    ['AA-CIS-App', 'frontend/app/_kit/core/messages/x.ts', /UI kit core/],
    ['AA-Partner', 'web/app/_kit/core/messages/en.json', /UI kit core/],
    ['AA-Partner', 'web/app/ui/core/README.md', /UI kit core/],
    // root tools: an allowlist of read / lint / docs tools; secret, AWS-write, sync and lane tools are high
    ['AA-Ecosys', 'tools/security/ci_bot_key_consolidate.sh', /security/],
    ['AA-Ecosys', 'tools/security/dsn_new_password.py', /security/],
    ['AA-Ecosys', 'tools/security/rotation_check.py', /security/],
    ['AA-Ecosys', 'tools/ops/service_rollback.sh', /ops/],
    ['AA-Ecosys', 'tools/llm/bedrock_account_check.sh', /LLM/],
    ['AA-Ecosys', 'tools/kit/kit-sync.sh', /kit/],
    ['AA-Ecosys', 'tools/llm-core/llm-core-sync.sh', /LLM/],
    ['AA-Ecosys', 'tools/data/gen_pii_inventory.py', /data/],
    ['AA-Ecosys', 'tools/compliance/seal.py', /security/],
    ['AA-Ecosys', 'tools/skills/package.py', /skill/],
    ['AA-Ecosys', 'tools/workflows/lane.js', /lane tool/],
    ['AA-Ecosys', 'tools/workflows/test_lane.cjs', /lane tool/],
    ['AA-Ecosys', 'tools/newfolder/x.py', /code or config/],
    // secret and AWS-write names in code or tests outside the guarded folders
    ['AA-CIS-App', 'api/tests/unit/test_password_reset.py', /secret/],
    ['AA-CIS-App', 'api/tests/unit/test_api_keys.py', /secret/],
    ['AA-CIS-App', 'api/tests/unit/test_ecs_scaler.py', /AWS write/],
    ['AA-Ecosys', 'tools/docs/aws_sync.py', /AWS write/],
    ['AA-Ecosys', 'tools/uat/rollback_take.py', /AWS write/],
  ]
  for (const [repo, file, why] of high) {
    const r = riskOf([pr(repo, ['docs/a.md', file])])
    assert.equal(r.level, 'high', file)
    assert.ok(r.reasons.some(x => why.test(x)), `${file}: ${r.reasons.join('; ')}`)
  }
  assert.equal(riskOf([pr('AA-Ecosys', ['docs/a.md'], { risky: true })]).level, 'high')
  assert.equal(riskOf([pr('AA-Ecosys', ['docs/a.md'], { migrations: ['x.sql'] })]).level, 'high')
  assert.equal(riskOf([{ ...PR }]).level, 'high', 'no changed_files listed counts as high')
  assert.equal(riskOf([]).level, 'high')
})

test('a low-risk lane gets one reviewer holding every lens and the file list', async () => {
  const impl = { ...IMPL, prs: [pr('AA-Ecosys', ['docs/ops/runbook.md'])] }
  const { out, calls } = await runLane(BASE, { implResult: impl })
  const reviews = calls.filter(c => c.phase === 'Review')
  assert.equal(reviews.length, 1)
  assert.match(reviews[0].prompt, /correctness \+ spec fit/)
  assert.match(reviews[0].prompt, /security \+ data safety/)
  assert.match(reviews[0].prompt, /settings, not hard-coded/)
  assert.match(reviews[0].prompt, /risk class understated/)
  assert.match(reviews[0].prompt, /AA-Ecosys: docs\/ops\/runbook\.md/)
  assert.deepEqual({ reviewers: out.review_plan.reviewers, risk: out.review_plan.risk }, { reviewers: 1, risk: 'low' })
})

test('a high-risk lane keeps the full lens set, and args.reviewers forces either way', async () => {
  const risky = { ...IMPL, prs: [pr('AA-Ecosys', ['.github/workflows/x.yml'])] }
  let r = await runLane(BASE, { implResult: risky })
  assert.equal(r.calls.filter(c => c.phase === 'Review').length, 3)
  assert.equal(r.out.review_plan.risk, 'high')
  r = await runLane({ ...BASE, reviewers: 1 }, { implResult: risky })
  assert.equal(r.calls.filter(c => c.phase === 'Review').length, 1)
  assert.equal(r.out.review_plan.forced, true)
  const docs = { ...IMPL, prs: [pr('AA-Ecosys', ['docs/a.md'])] }
  r = await runLane({ ...BASE, reviewers: 2 }, { implResult: docs })
  assert.equal(r.calls.filter(c => c.phase === 'Review').length, 3)
  // a spec lane with one reviewer still gets the spec lens inside it
  r = await runLane({ ...BASE, spec: 's', tasks: ['T1'] }, { implResult: { ...docs, trace: [] } })
  const [one] = r.calls.filter(c => c.phase === 'Review')
  assert.match(one.prompt, /spec \(tasks T1 of s/)
  await assert.rejects(runLane({ ...BASE, reviewers: 3 }, { implResult: IMPL }), /reviewers must be 1 or 2/)
  await assert.rejects(runLane({ ...BASE, reviewers: '1' }, { implResult: IMPL }), /reviewers must be 1 or 2/)
})

test('the implement prompt and schema ask for changed_files', async () => {
  const { calls } = await runLane(BASE, { implResult: IMPL })
  const impl = calls.find(c => c.phase === 'Implement')
  assert.match(impl.prompt, /changed_files: every path of git -C <worktree> diff --name-only/)
  assert.equal(impl.schema.properties.prs.items.properties.changed_files.type, 'array')
})

// --- GRD-17 (S311): a fix pass that touches a migration with DELETE / erase steps is reviewed again by two lenses ---
function deletionBlock() {
  const m = SRC.match(/\/\/ --- deletion:begin[^\n]*\n([\s\S]*?)\/\/ --- deletion:end ---/)
  assert.ok(m, 'lane.js keeps its deletion block between the deletion:begin / deletion:end markers')
  return new Function(`${m[1]}\nreturn { deletionMigrations }`)()
}
const MAJOR = { severity: 'major', file: 'api/migrations/101_x.sql', issue: 'erase list misses a table' }
const touched = (file, deletes, repo = 'AA-Partner') => ({ repo, file, deletes })

test('deletionMigrations: a migration the fix touched counts by content or by name', () => {
  const { deletionMigrations } = deletionBlock()
  assert.deepEqual(deletionMigrations({ fix_touched: [touched('api/migrations/101_client_close.sql', true)] }),
    ['AA-Partner:api/migrations/101_client_close.sql'])
  assert.deepEqual(deletionMigrations({ fix_touched: [touched('./migrations/093_erase_closed_trip.sql', false, 'AA-Booking')] }),
    ['AA-Booking:migrations/093_erase_closed_trip.sql'])
  for (const name of ['096_purge_rows.sql', '097_retention_window.sql', '098_trash_bin.sql', '099_anonymise.sql']) {
    assert.equal(deletionMigrations({ fix_touched: [touched(`api/migrations/${name}`, false)] }).length, 1, name)
  }
  // not a migration, or a migration that neither deletes nor says so
  assert.deepEqual(deletionMigrations({ fix_touched: [touched('api/app/erase.py', true), touched('api/migrations/102_add_col.sql', false)] }), [])
  assert.deepEqual(deletionMigrations({ fix_touched: [] }), [])
  assert.deepEqual(deletionMigrations(null), [])
  // the fix pass listed nothing: every migration in its prs counts (conservative)
  assert.deepEqual(deletionMigrations({ prs: [pr('AA-Partner', ['api/migrations/102_add_col.sql', 'api/app/x.py'])] }),
    ['AA-Partner:api/migrations/102_add_col.sql'])
})

test('a fix pass that touched a deletion migration gets the two-lens review again', async () => {
  const impl = { ...IMPL, prs: [pr('AA-Partner', ['api/migrations/101_client_close.sql'])] }
  const fixResult = { ...impl, fix_touched: [touched('api/migrations/101_client_close.sql', true)] }
  const { out, calls, recorded } = await runLane(BASE, { implResult: impl, reviewFindings: [MAJOR], fixResult })
  const fix = calls.find(c => c.phase === 'Fix')
  assert.ok(fix.schema.required.includes('fix_touched'))
  assert.match(fix.prompt, /fix_touched: one entry \{repo, file, deletes\}/)
  const re = calls.filter(c => c.phase === 'Re-review')
  assert.equal(re.length, 2)
  assert.match(re[0].prompt, /lens: correctness \+ spec fit/)
  assert.match(re[1].prompt, /lens: security \+ data safety/)
  assert.ok(re.every(r => r.prompt.includes('AA-Partner:api/migrations/101_client_close.sql')))
  assert.ok(re.every(r => /WHOLE diff/.test(r.prompt)))
  assert.deepEqual(out.review_plan.rereview, { reasons: ['AA-Partner:api/migrations/101_client_close.sql'], agents: 2, findings: 0 })
  assert.equal(recorded.rereviews.length, 2)
  assert.equal(recorded.fix2, null)
})

test('no re-review without a fix pass, or when the fix touched no migration and no auth path', async () => {
  const impl = { ...IMPL, prs: [pr('AA-Partner', ['api/migrations/101_client_close.sql'])] }
  let r = await runLane(BASE, { implResult: impl })
  assert.equal(r.calls.filter(c => c.phase === 'Re-review').length, 0)
  assert.equal(r.out.review_plan.rereview, undefined)
  const fixResult = { ...impl, fix_touched: [touched('api/app/trips.py', false), touched('docs/security/auth.md', false), touched('api/tests/unit/test_roles.py', false)] }
  r = await runLane(BASE, { implResult: impl, reviewFindings: [MAJOR], fixResult })
  assert.equal(r.calls.filter(c => c.phase === 'Fix').length, 1)
  assert.equal(r.calls.filter(c => c.phase === 'Re-review').length, 0)
  assert.deepEqual(r.recorded.rereviews, [])
})

test('re-review findings get one more fix pass; a second deletion change is flagged, never looped', async () => {
  const impl = { ...IMPL, prs: [pr('AA-Booking', ['migrations/093_erase_closed_trip.sql'])] }
  const fixResult = { ...impl, fix_touched: [touched('migrations/093_erase_closed_trip.sql', true, 'AA-Booking')] }
  let r = await runLane(BASE, { implResult: impl, reviewFindings: [MAJOR], fixResult, rereviewFindings: [MAJOR] })
  const fixes = r.calls.filter(c => c.phase === 'Fix')
  assert.equal(fixes.length, 2)
  assert.match(fixes[1].label, /^fix2:/)
  assert.match(fixes[1].prompt, /SECOND FIX PASS/)
  assert.ok(fixes[1].schema.required.includes('fix_touched'))
  assert.equal(r.out.review_plan.rereview.findings, 2)
  assert.equal(r.out.review_plan.rereview.needs_review, undefined)
  r = await runLane(BASE, { implResult: impl, reviewFindings: [MAJOR], fixResult, rereviewFindings: [MAJOR],
    fix2Result: fixResult })
  assert.equal(r.calls.filter(c => c.phase === 'Re-review').length, 2, 'no third review round')
  assert.equal(r.out.review_plan.rereview.needs_review, true)
  assert.ok(r.logs.some(l => /review it before merging/.test(l)))
})

// --- AA-1420 (S313) / AA-1425 slice I (S314): model per stage; the review model follows the tier ----------------
function modelsBlock() {
  const m = SRC.match(/\/\/ --- models:begin[^\n]*\n([\s\S]*?)\/\/ --- models:end ---/)
  assert.ok(m, 'lane.js keeps its models block between the models:begin / models:end markers')
  return new Function(`${m[1]}\nreturn { stageModels, DEFAULT_STAGE_MODELS, REVIEW_MODELS, laneTier, reviewModelFor }`)()
}

test('stageModels: defaults, overrides of implement / prep / review / fix, refusals', () => {
  const { stageModels } = modelsBlock()
  assert.deepEqual(stageModels(undefined, 'M'), { implement: null, prep: 'sonnet', review: null, fix: null, rereview: 'opus', record: 'haiku' })
  assert.deepEqual(stageModels({ implement: 'sonnet', prep: 'haiku', fix: null, record: 'sonnet' }, 'M'),
    { implement: 'sonnet', prep: 'haiku', review: null, fix: null, rereview: 'opus', record: 'sonnet' })
  assert.equal(stageModels({ review: 'opus' }, 'S').review, 'opus')
  assert.equal(stageModels({ review: 'sonnet' }, 'M').review, 'sonnet')
  assert.equal(stageModels({ review: 'opus' }, 'L').review, 'opus')
  assert.throws(() => stageModels({ review: 'haiku' }, 'S'), /sonnet at least/)
  assert.throws(() => stageModels({ review: 'sonnet' }, 'L'), /opus for an L lane/)
  assert.throws(() => stageModels({ rereview: 'opus' }, 'M'), /re-reviews always run on the strongest model/)
  assert.throws(() => stageModels({ deploy: 'haiku' }, 'M'), /not a stage/)
  assert.throws(() => stageModels({ implement: 'gpt' }, 'M'), /must be one of haiku, sonnet, opus or null/)
  assert.throws(() => stageModels('sonnet', 'M'), /must be an object/)
  assert.throws(() => stageModels(['sonnet'], 'M'), /must be an object/)
})

test('laneTier: tier XS / S / M / L and a budget in millions of W are required', () => {
  const { laneTier } = modelsBlock()
  for (const tier of ['XS', 'S', 'M', 'L']) assert.deepEqual(laneTier({ tier, budget: 4 }), { tier, budget: 4 })
  assert.deepEqual(laneTier({ tier: 'S', budget: 2.5 }), { tier: 'S', budget: 2.5 })
  assert.throws(() => laneTier({ budget: 4 }), /args\.tier is required/)
  assert.throws(() => laneTier({ tier: 'm', budget: 4 }), /args\.tier is required/)
  assert.throws(() => laneTier({ tier: 'XL', budget: 4 }), /args\.tier is required/)
  assert.throws(() => laneTier({ tier: 'M' }), /args\.budget is required/)
  for (const budget of [0, -1, '8', '8M', 8000000, NaN, Infinity]) {
    assert.throws(() => laneTier({ tier: 'M', budget }), /args\.budget is required/, String(budget))
  }
})

test('a lane without tier or budget is refused before any agent runs', async () => {
  const { tier, ...noTier } = BASE
  const { budget, ...noBudget } = BASE
  assert.equal(tier, 'M')
  assert.equal(budget, 8)
  await assert.rejects(runLane(noTier, { implResult: IMPL }), /args\.tier is required/)
  await assert.rejects(runLane(noBudget, { implResult: IMPL }), /args\.budget is required/)
})

test('reviewModelFor: sonnet for XS, S and a low-risk M; opus for a risky diff and for L; a stronger wish is kept', () => {
  const { reviewModelFor, REVIEW_MODELS } = modelsBlock()
  assert.deepEqual(REVIEW_MODELS, { low: 'sonnet', risky: 'opus' })
  for (const tier of ['XS', 'S', 'M']) {
    assert.deepEqual(reviewModelFor(tier, 'low'), { model: 'sonnet', raised: false })
    assert.deepEqual(reviewModelFor(tier, 'high'), { model: 'opus', raised: false })
  }
  assert.deepEqual(reviewModelFor('L', 'low'), { model: 'opus', raised: false })
  assert.deepEqual(reviewModelFor('S', 'low', 'opus'), { model: 'opus', raised: false })
  assert.deepEqual(reviewModelFor('M', 'high', 'sonnet'), { model: 'opus', raised: true })
})

const lowImpl = { ...IMPL, prs: [{ ...PR, changed_files: ['docs/a.md'] }] }
test('a low-risk M lane is reviewed on sonnet; the same diff in an L lane on opus', async () => {
  let r = await runLane(BASE, { implResult: lowImpl })
  const reviews = () => r.calls.filter(c => c.phase === 'Review')
  assert.equal(reviews().length, 1)
  assert.ok(reviews().every(c => c.model === 'sonnet'))
  assert.equal(r.out.review_plan.models.review, 'sonnet')
  assert.equal(r.out.review_plan.tier, 'M')
  assert.equal(r.out.review_plan.budget, 8)
  r = await runLane({ ...BASE, tier: 'L', budget: 20 }, { implResult: lowImpl })
  assert.ok(reviews().every(c => c.model === 'opus'))
  r = await runLane({ ...BASE, tier: 'S', budget: 3, models: { review: 'opus' } }, { implResult: lowImpl })
  assert.ok(reviews().every(c => c.model === 'opus'))
  r = await runLane({ ...BASE, tier: 'XS', budget: 1 }, { implResult: lowImpl })
  assert.ok(reviews().every(c => c.model === 'sonnet'))
})

test('the brief states the tier and the budget', async () => {
  const { calls } = await runLane({ ...BASE, tier: 'S', budget: 3 }, { implResult: lowImpl })
  assert.match(calls.find(c => c.phase === 'Implement').prompt, /TIER S, BUDGET about 3M W/)
})

test('a risky diff is reviewed on opus whatever the tier; re-reviews stay on opus; implement and fix inherit', async () => {
  const impl = { ...IMPL, prs: [pr('AA-Partner', ['api/migrations/101_client_close.sql'])] }
  const fixResult = { ...impl, fix_touched: [touched('api/migrations/101_client_close.sql', true)] }
  let r = await runLane({ ...BASE, tier: 'S', budget: 3, models: { review: 'sonnet' } },
    { implResult: impl, reviewFindings: [MAJOR], fixResult, rereviewFindings: [MAJOR] })
  const byPhase = ph => r.calls.filter(c => c.phase === ph)
  assert.ok(byPhase('Review').length >= 1 && byPhase('Review').every(c => c.model === 'opus'))
  assert.ok(r.logs.some(l => /args\.models\.review sonnet raised to opus/.test(l)))
  assert.ok(byPhase('Re-review').length === 2 && byPhase('Re-review').every(c => c.model === 'opus'))
  assert.equal(byPhase('Implement')[0].model, undefined)
  assert.ok(byPhase('Fix').every(c => c.model === undefined))
  assert.equal(byPhase('Prep')[0].model, 'sonnet')
  assert.equal(byPhase('Prep')[0].effort, 'low')
  assert.deepEqual(r.out.review_plan.models, { implement: null, prep: 'sonnet', review: 'opus', fix: null, rereview: 'opus', record: 'haiku' })
  assert.equal(byPhase('Record')[0].model, 'haiku')
  assert.equal(byPhase('Record')[0].effort, 'low')
  r = await runLane({ ...BASE, models: { implement: 'sonnet', fix: 'sonnet' } },
    { implResult: impl, reviewFindings: [MAJOR], fixResult, rereviewFindings: [MAJOR] })
  assert.equal(byPhase('Implement')[0].model, 'sonnet')
  assert.ok(byPhase('Fix').length === 2 && byPhase('Fix').every(c => c.model === 'sonnet'))
  assert.ok(byPhase('Review').every(c => c.model === 'opus'))
  assert.ok(byPhase('Re-review').every(c => c.model === 'opus'))
  // the lens set does not change with the models: three lenses for a high-risk lane
  assert.equal(byPhase('Review').length, 3)
  await assert.rejects(runLane({ ...BASE, models: { review: 'haiku' } }, { implResult: IMPL }), /sonnet at least/)
})

test('the agent types of .claude/agents agree with the lane stage models', () => {
  const dir = path.join(__dirname, '..', '..', '.claude', 'agents')
  const model = name => (fs.readFileSync(path.join(dir, `${name}.md`), 'utf8').match(/^model:\s*(\S+)/m) || [])[1]
  const { DEFAULT_STAGE_MODELS, REVIEW_MODELS } = modelsBlock()
  assert.equal(model('aa-reviewer'), REVIEW_MODELS.risky)
  assert.equal(model('aa-review-prep'), DEFAULT_STAGE_MODELS.prep)
  assert.equal(model('aa-designer'), 'opus')
})

// --- AA-1420: the Prep stage can only add changed paths ------------------------------------------------------------
test('prep adds the paths git shows to the review count, never removes one', async () => {
  const docs = { ...IMPL, prs: [pr('AA-Ecosys', ['docs/a.md'])] }
  // the lane listed only a docs page; git also shows a workflow: two reviewers, and the log says so
  let r = await runLane(BASE, { implResult: docs,
    prepResult: { prs: [{ repo: 'AA-Ecosys', branch: 'b', changed_files: ['docs/a.md', '.github/workflows/x.yml'] }] } })
  assert.equal(r.out.review_plan.risk, 'high')
  assert.equal(r.calls.filter(c => c.phase === 'Review').length, 3)
  assert.deepEqual(r.out.review_plan.prep_missing, ['AA-Ecosys: .github/workflows/x.yml'])
  assert.ok(r.logs.some(l => /changed_files missed paths/.test(l)))
  // prep returning fewer paths keeps the lane's own (high risk) list
  const risky = { ...IMPL, prs: [pr('AA-Ecosys', ['docs/a.md', '.claude/hooks/x.py'])] }
  r = await runLane(BASE, { implResult: risky, prepResult: { prs: [{ repo: 'AA-Ecosys', branch: 'b', changed_files: ['docs/a.md'] }] } })
  assert.equal(r.out.review_plan.risk, 'high')
  // no prep result (agent failed): the lane's lists decide, as before
  r = await runLane(BASE, { implResult: docs, prepResult: null })
  assert.equal(r.out.review_plan.risk, 'low')
  assert.deepEqual(r.out.review_plan.prep_missing, [])
  const prep = r.calls.find(c => c.phase === 'Prep')
  assert.match(prep.prompt, /diff --name-only <base>\.\.\.HEAD/)
  // GRD-32 (S317 l8): the prep fetches before its diff and reports a branch behind its base
  assert.match(prep.prompt, /first run git -C <worktree> fetch -q origin \(GRD-32/)
  assert.ok(prep.prompt.indexOf('fetch -q origin') < prep.prompt.indexOf('diff --name-only'))
  assert.deepEqual(r.out.review_plan.prep_stale, [])
  r = await runLane(BASE, { implResult: docs,
    prepResult: { prs: [{ repo: 'AA-Ecosys', branch: 'b', changed_files: ['docs/a.md'] }], stale: ['AA-Ecosys: branch 3 commit(s) behind origin/master'] } })
  assert.deepEqual(r.out.review_plan.prep_stale, ['AA-Ecosys: branch 3 commit(s) behind origin/master'])
  assert.ok(r.logs.some(l => /stale base after fetch: AA-Ecosys: branch 3/.test(l)))
  assert.match(prep.prompt, /never edit, stage, commit, stash or push/)
})

// --- S310 C3 item 1: PR title / body checked like the root pr-title.yml before the lane returns ----------------------
function prtextBlock() {
  const m = SRC.match(/\/\/ --- prtext:begin[^\n]*\n(?:\/\/[^\n]*\n)*([\s\S]*?)\/\/ --- prtext:end ---/)
  assert.ok(m, 'lane.js keeps its prtext block between the prtext:begin / prtext:end markers')
  return new Function(`${m[1]}\nreturn { prTextProblems }`)()
}
const BODIES = [
  // [body, refused by the body rule of pr-title.yml]
  ['Refs AA-900\n\nAdds the lantern page.', false],
  ['Refs AA-900, AA-901 (two slices)\n\nAA-901 adds the other half.', false],
  ['Refs AA-900\n\nNotes in docs/implementation-notes/AA-777.md and AA-778-l2.md.', false],
  ['Refs AA-900\n\nFixes AA-900', true],
  ['Refs AA-900\n\nThis closes: AA-900 at last', true],
  ['Refs AA-900\n\nresolves https://linear.app/x/issue/AA-900/slug', true],
  ['Refs AA-900\n\nAlso touches AA-901.', true],
  ['Refs AA-900 (see AA-902 for the rest)', true],
  ['Prefix (no Refs line) and nothing else', false],
]

test('prTextProblems: titles, closing keywords, stray ids, file paths', () => {
  const { prTextProblems } = prtextBlock()
  const ok = (title, body) => prTextProblems({ pr_title: title, pr_body: body })
  assert.deepEqual(ok('feat: lantern page', 'Refs AA-900'), [])
  assert.deepEqual(ok('fix(api)!: lantern page', 'Refs AA-900'), [])
  assert.match(ok('Lantern page', 'Refs AA-900').join(), /not "<type>: <description>"/)
  assert.match(ok('feat: AA-900 lantern', 'Refs AA-900').join(), /carries an issue id/)
  assert.match(ok('[AA-900] feat: x', 'Refs AA-900').join(), /carries an issue id/)
  assert.match(ok('feat: x', 'Fixes AA-900').join(), /closing keyword/)
  assert.match(ok('feat: x', 'Adds the page').join(), /no "Refs AA-<n>/)
  assert.match(ok('feat: x', 'Refs AA-900\nAlso AA-901 and AA-902').join(), /AA-901, AA-902 in the body but not on its Refs line/)
  assert.deepEqual(ok('docs: x', 'Refs AA-900\nSee docs/implementation-notes/AA-901.md'), [])
})

test('prTextProblems agrees with the body step of .github/workflows/pr-title.yml', () => {
  const { spawnSync } = require('node:child_process')
  const yml = fs.readFileSync(path.join(__dirname, '..', '..', '.github', 'workflows', 'pr-title.yml'), 'utf8')
  const m = yml.match(/- name: Linear ids only on the Refs line, no closing keywords\n[\s\S]*?\n( +)run: \|\n((?:\1  [^\n]*\n|\s*\n)+)/)
  assert.ok(m, 'pr-title.yml keeps its body step')
  const indent = m[1].length + 2
  const script = m[2].split('\n').map(l => l.slice(indent)).join('\n')
  const { prTextProblems } = prtextBlock()
  for (const [body, refused] of BODIES) {
    const res = spawnSync('python3', ['-c', script], { env: { ...process.env, BODY: body, HEAD_REF: 'chore/demo', AUTHOR: 'aa-agent[bot]' }, encoding: 'utf8' })
    assert.equal(res.status === 1, refused, `pr-title.yml on ${JSON.stringify(body)}: ${res.stdout}${res.stderr}`)
    // the lane check refuses at least what CI refuses; beyond it only the missing Refs line (a lane rule)
    const lane = prTextProblems({ pr_title: 'docs: x', pr_body: body }).filter(p => !/no "Refs AA-<n>/.test(p))
    assert.equal(lane.length > 0, refused, `lane check on ${JSON.stringify(body)}: ${lane.join('; ')}`)
  }
})

test('a refused PR text goes to the fix pass; what is still wrong after it is returned in pr_text', async () => {
  const bad = { ...IMPL, prs: [pr('AA-Ecosys', ['docs/a.md'], { pr_title: 'Lantern page', pr_body: 'Fixes AA-900' })] }
  const good = { ...IMPL, prs: [pr('AA-Ecosys', ['docs/a.md'])], fix_touched: [] }
  let r = await runLane(BASE, { implResult: bad, fixResult: good })
  const fix = r.calls.filter(c => c.phase === 'Fix')
  assert.equal(fix.length, 1)
  assert.match(fix[0].prompt, /pr_text AA-Ecosys b/)
  assert.match(fix[0].prompt, /closing keyword/)
  assert.deepEqual(r.out.pr_text, [])
  r = await runLane(BASE, { implResult: bad, fixResult: { ...bad, fix_touched: [] } })
  assert.equal(r.out.pr_text.length, 1)
  assert.ok(r.out.pr_text[0].problems.some(p => /closing keyword/.test(p)))
  assert.ok(r.logs.some(l => /pr-title\.yml would refuse/.test(l)))
  // a clean lane with no review finding gets no fix pass
  r = await runLane(BASE, { implResult: { ...IMPL, prs: [pr('AA-Ecosys', ['docs/a.md'])] } })
  assert.equal(r.calls.filter(c => c.phase === 'Fix').length, 0)
  assert.deepEqual(r.out.pr_text, [])
})

// --- AA-1425 A: context pack -----------------------------------------------------------------------------------------
const PACK = '/home/nghiep/projects/AA-Ecosys/.tmp-session/S313/pack-l1-demo.md'

test('with a context pack every stage reads only the pack; reviewers get the diff and the review-prep facts', async () => {
  const impl = { ...IMPL, prs: [pr('AA-Partner', ['api/migrations/101_client_close.sql'])] }
  const fixResult = { ...impl, fix_touched: [touched('api/migrations/101_client_close.sql', true)] }
  const { calls } = await runLane({ ...BASE, context_pack: PACK }, { implResult: impl, reviewFindings: [MAJOR], fixResult })
  const by = ph => calls.filter(c => c.phase === ph)
  for (const c of [...by('Implement'), ...by('Fix')]) {
    assert.match(c.prompt, new RegExp(`read ONLY the context pack ${PACK.replace(/[.*+?^${}()|[\]\\/]/g, '\\$&')}`))
    assert.match(c.prompt, /do not re-read them \(no Linear get_issue, no whole CONTEXT\.md, no lessons\.md\)/)
    assert.ok(!/read the repo CONTEXT\.md, the area sections of skill\/aa-lessons\/lessons\.md, the Linear issue/.test(c.prompt))
  }
  assert.match(by('Prep')[0].prompt, /do not read the Linear issue, CONTEXT\.md, lessons\.md or the context pack/)
  for (const c of [...by('Review'), ...by('Re-review')]) {
    assert.ok(c.prompt.includes(`read ONLY the context pack ${PACK}`), c.label)
    assert.match(c.prompt, /no fresh exploration of the repo/)
  }
  for (const c of by('Review')) {
    assert.match(c.prompt, /Review-prep facts \(git, already gathered/)
    assert.match(c.prompt, /risk class high/)
    assert.match(c.prompt, /AA-Partner: api\/migrations\/101_client_close\.sql/)
  }
})

test('without a context pack the prompts keep the old reading rule and no pack text', async () => {
  const { calls } = await runLane(BASE, { implResult: IMPL })
  const impl = calls.find(c => c.phase === 'Implement')
  assert.match(impl.prompt, /read the repo CONTEXT\.md, the area sections of skill\/aa-lessons\/lessons\.md, the Linear issue/)
  for (const c of calls) {
    assert.ok(!/context pack \//.test(c.prompt), `${c.label} names no pack`)
    assert.ok(!/Review-prep facts/.test(c.prompt), `${c.label} has no review-prep block`)
  }
})

test('a bad context_pack is refused before any agent runs', async () => {
  await assert.rejects(runLane({ ...BASE, context_pack: '' }, { implResult: IMPL }), /context_pack must be the path/)
  await assert.rejects(runLane({ ...BASE, context_pack: 7 }, { implResult: IMPL }), /context_pack must be the path/)
})

test('COMMON carries the lane_checks, mig_number, q.sh and short-result rules, each conditional', async () => {
  const { calls } = await runLane(BASE, { implResult: IMPL })
  const p = calls.find(c => c.phase === 'Implement').prompt
  assert.match(p, /if \/home\/nghiep\/projects\/AA-Ecosys\/tools\/workflows\/lane_checks\.py exists, run/)
  assert.match(p, /Without the tool, run the checks one by one/)
  assert.match(p, /if tools\/github\/mig_number\.py exists on the root origin\/master, write a NEW migration with\s+the NEXT_<owner> placeholder/)
  assert.match(p, /tools\/db\/q\.sh \(ECS exec, AA-1425 G\) are orchestrator-only/)
  assert.match(p, /at most 8 live_steps per PR, each one line, and notes_vi at most 6 lines/)
})

// --- AA-1425 B: short lane result + detail file ------------------------------------------------------------------------
function compactBlock() {
  const risk = SRC.match(/\/\/ --- risk:begin[^\n]*\n([\s\S]*?)\/\/ --- risk:end ---/)[1]
  const m = SRC.match(/\/\/ --- compact:begin[^\n]*\n([\s\S]*?)\/\/ --- compact:end ---/)
  assert.ok(m, 'lane.js keeps its compact block between the compact:begin / compact:end markers')
  return new Function(`${risk}\n${m[1]}\nreturn { compactPr, compactResult, capLines, detailPath }`)()
}

test('capLines / compactPr: live steps capped at 8 one-line entries, title and counts only', () => {
  const { capLines, compactPr, detailPath } = compactBlock()
  const steps = Array.from({ length: 11 }, (_, i) => `step ${i}\n  continued`)
  const capped = capLines(steps, 8, 'live steps')
  assert.equal(capped.length, 8)
  assert.equal(capped[0], 'step 0 continued')
  assert.equal(capped[7], '... 4 more live steps in detail_file')
  assert.equal(capLines(['x'.repeat(900)], 8, 'x')[0].length, 400)
  const c = compactPr(pr('AA-Ecosys', ['docs/a.md', 'docs/b.md'], { pr_body: 'Refs AA-900\n\nlong body', tests: ['t1'] }))
  assert.deepEqual(Object.keys(c).sort(), ['branch', 'changed_files_count', 'live_steps', 'repo', 'risk', 'title', 'worktree'])
  assert.equal(c.changed_files_count, 2)
  assert.equal(c.risk, 'low')
  assert.equal(c.title, 'docs: demo slice')
  assert.equal(detailPath('S313', 'l1-demo'), '/home/nghiep/projects/AA-Ecosys/.tmp-session/S313/lane-l1-demo-detail.json')
  assert.equal(detailPath('S3/13', 'a b'), '/home/nghiep/projects/AA-Ecosys/.tmp-session/S3_13/lane-a_b-detail.json')
})

test('the lane returns the short result; the full detail goes to the detail file', async () => {
  const notes = ['l1', 'l2', 'l3', 'l4', 'l5', 'l6', 'l7', 'l8'].join('\n')
  const steps = Array.from({ length: 10 }, (_, i) => `curl check ${i}`)
  const impl = { ...IMPL, notes_vi: notes, followups: ['lesson: a | guard: none: one-off'],
    prs: [pr('AA-Ecosys', ['docs/a.md'], { pr_body: 'Refs AA-900\n\nA long body with tests.', tests: ['node --test x'], live_steps: steps })] }
  const { out, recorded, calls } = await runLane(BASE, { implResult: impl, reviewFindings: [{ severity: 'minor', file: 'docs/a.md', issue: 'typo' }],
    prepResult: { prs: [{ repo: 'AA-Ecosys', branch: 'b', changed_files: ['docs/a.md', 'docs/c.md'] }] } })
  const rec = calls.find(c => c.phase === 'Record')
  assert.match(rec.prompt, /With the Write tool \(not Bash/)
  assert.equal(out.detail_file, '/home/nghiep/projects/AA-Ecosys/.tmp-session/S285/lane-l1-demo-detail.json')
  assert.equal(out.detail, undefined)
  assert.equal(out.ready, true)
  assert.equal(out.prs.length, 1)
  assert.equal(out.prs[0].live_steps.length, 8)
  assert.equal(out.prs[0].changed_files_count, 2, 'the union with the Prep list')
  assert.equal(out.prs[0].pr_body, undefined)
  assert.equal(out.notes_vi.split('\n').length, 6)
  assert.deepEqual(out.findings, { blocking: 0, major: 0, minor: 1 })
  assert.deepEqual(out.followups, ['lesson: a | guard: none: one-off'])
  assert.equal(out.impl, undefined)
  assert.equal(out.reviews, undefined)
  // the detail file holds what the short result leaves out
  assert.equal(recorded.prs[0].pr_body, 'Refs AA-900\n\nA long body with tests.')
  assert.deepEqual(recorded.prs[0].tests, ['node --test x'])
  assert.deepEqual(recorded.prs[0].changed_files, ['docs/a.md', 'docs/c.md'])
  assert.equal(recorded.prs[0].live_steps.length, 10)
  assert.equal(recorded.notes_vi, notes)
  assert.equal(recorded.reviews[0].findings[0].issue, 'typo')
  assert.ok(JSON.stringify(out).length < JSON.stringify(recorded).length)
})

test('a detail file that was not written as given brings the full detail back inline', async () => {
  for (const recordResult of [null, { detail_file: 'x', written: true, chars: 1 }, (text, prompt) => ({
    detail_file: (prompt.match(/to (\S+), character/) || [])[1], written: false, chars: [...text].length })]) {
    const { out, logs } = await runLane(BASE, { implResult: IMPL, recordResult })
    assert.equal(out.detail_file, null)
    assert.equal(out.detail.prs[0].pr_body, 'Refs AA-900')
    assert.ok(logs.some(l => /full detail returned inline/.test(l)))
  }
})

test('a lane that is not ready returns at once with ready=false and its reason', async () => {
  const { out, calls } = await runLane(BASE, { implResult: { ready: false, blocked_reason: 'lamp oil missing', prs: [], summary: 's', notes_vi: 'n' } })
  assert.equal(out.ready, false)
  assert.equal(out.blocked_reason, 'lamp oil missing')
  assert.equal(calls.length, 1)
})

// --- AA-1425 C (S313): lessons that became lane rules ------------------------------------------------------------------
const implPrompt = async (extra = {}) => (await runLane({ ...BASE, ...extra }, { implResult: IMPL })).calls.find(c => c.phase === 'Implement').prompt

test('COMMON claims an approval only when the launch quotes it, and a stop from the user still counts', async () => {
  const p = await implPrompt()
  assert.match(p, /^AUTHORIZATION: launched by the orchestrator for session S285; no approval quote was given\. The lane covers/m)
  assert.ok(!/tech lead('s approv| approved this lane)|APPROVED WORK|plan check was skipped/.test(p))
  assert.match(p, /they do not widen this lane; if one clearly tells you to stop, stop and report/)
  assert.ok(!/neither stop nor widen/.test(p))
  assert.match(p, /nothing the HARD RULES forbid/)
  assert.match(p, /not addressed to you/)
  assert.match(await implPrompt({ authorization: 'yes, build it' }), /for session S285 and quotes the tech lead's approval: "yes, build it"\./)
  assert.match(await implPrompt({ authorization: '  ' }), /no approval quote was given/)
  assert.match(await implPrompt({ plan_gate: 'skip: hotfix' }), /no approval quote was given\. The master plan check was skipped \(skip: hotfix\)\./)
  await assert.rejects(runLane({ ...BASE, authorization: true }, { implResult: IMPL }), /args\.authorization must be a string/)
})

test('args.settings is required and printed as the SETTINGS line of the brief (AA-1449)', async () => {
  assert.match(await implPrompt({ settings: 'hold window = cis.ops.hold_days (new)' }), /^SETTINGS \(tech lead S279;.*\): hold window = cis\.ops\.hold_days \(new\)$/m)
  for (const settings of [undefined, '  ', 7]) {
    await assert.rejects(runLane({ ...BASE, settings }, { implResult: IMPL }), /args\.settings is required/)
  }
})

test('args.not_mine is printed in the brief, and only when given', async () => {
  assert.ok(!(await implPrompt()).includes('NOT YOURS'))
  assert.match(await implPrompt({ not_mine: 'l2 holds the retention variables' }), /^NOT YOURS \(.*\): l2 holds the retention variables$/m)
})

test('COMMON carries the rules of the S313 lessons', async () => {
  const p = (await implPrompt()).replace(/\s+/g, ' ')
  for (const re of [
    /a change to a shared validator or rule module runs every unit and integration test that imports it \(git grep -l <module> tests\/\)/,
    /Before adding an import to a test, git grep its folder in \.github\/workflows: every job that runs that folder must install the import/,
    /opens a write route to a new role adds a role x route test for EVERY write route, invite and role-change routes included/,
    /has not converged after 2 rounds ships behind an opt-in flag that defaults to main, with a test proving the default output equals main/,
    /takes origin\/main with git merge, never git rebase/,
    /A live call to the TripPlanner planner API sends x-tp-tenant-slug: <tenant>/,
    /Never create a repository or an org-level GitHub resource/,
    /goes into prs\[\]\.intended_deletes/,
  ]) assert.match(p, re)
})

function riskBlockAll() {
  const m = SRC.match(/\/\/ --- risk:begin[^\n]*\n([\s\S]*?)\/\/ --- risk:end ---/)
  return new Function(`${m[1]}\nreturn { riskOf, rereviewPaths, mustFix, isAuthRisk }`)()
}

test('rereviewPaths: a migration or an auth path the fix touched counts; docs, tests and other code do not', () => {
  const { rereviewPaths } = riskBlockAll()
  for (const f of ['migrations/0450_grant.sql', './backend/app/auth/roles.py', 'api/app/tenant_access.py']) {
    assert.equal(rereviewPaths({ fix_touched: [touched(f, false)] }).length, 1, f)
  }
  for (const f of ['docs/auth.md', 'docs/guide.md', 'tests/unit/test_auth_roles.py', 'web/app/trips/page.tsx']) {
    assert.deepEqual(rereviewPaths({ fix_touched: [touched(f, false)] }), [], f)
  }
  assert.deepEqual(rereviewPaths({ prs: [pr('AA-Partner', ['api/app/auth.py', 'api/app/x.py'])] }), ['AA-Partner:api/app/auth.py'])
  assert.deepEqual(rereviewPaths(null), [])
})

test('a fix pass on an auth path gets the two-lens review again, with the escalation questions', async () => {
  const impl = { ...IMPL, prs: [pr('AA-Partner', ['api/app/auth/roles.py'])] }
  const fixResult = { ...impl, fix_touched: [touched('api/app/auth/roles.py', false)] }
  const r = await runLane(BASE, { implResult: impl, reviewFindings: [MAJOR], fixResult, rereviewFindings: [MAJOR], fix2Result: fixResult })
  const re = r.calls.filter(c => c.phase === 'Re-review')
  assert.equal(re.length, 2)
  assert.match(re[0].prompt, /changed a migration or an auth \/ permission path: AA-Partner:api\/app\/auth\/roles\.py/)
  assert.match(re[0].prompt, /more than the role matrix says/)
  assert.ok(!/erase list/.test(re[0].prompt))
  assert.equal(r.out.review_plan.rereview.needs_review, true)
})

test('in an auth lane a minor finding about a bypass, default-active or a gate runs the fix pass', async () => {
  const { mustFix } = riskBlockAll()
  const minor = issue => ({ severity: 'minor', file: 'a.py', issue })
  for (const issue of ['maker creates hotel active by column default', 'rows are default-active', 'the check can be bypassed', 'the role gate is missing here']) {
    assert.deepEqual(mustFix([minor(issue)], true), [{ ...minor(issue), severity: 'major', raised_from: 'minor' }], issue)
    assert.deepEqual(mustFix([minor(issue)], false), [], issue)
  }
  for (const issue of ['typo in a comment', 'aggregate the counts in SQL', 'navigate back after save', 'an active voice reads better']) {
    assert.deepEqual(mustFix([minor(issue)], true), [], issue)
  }
  const reviewFindings = [minor('maker creates hotel active by column default'), minor('typo')]
  const auth = { ...IMPL, prs: [pr('AA-Booking', ['backend/app/auth/roles.py'])] }
  let r = await runLane(BASE, { implResult: auth, reviewFindings, fixResult: { ...auth, fix_touched: [] } })
  const fix = r.calls.find(c => c.phase === 'Fix')
  assert.match(fix.prompt, /"raised_from": "minor"/)
  assert.ok(!fix.prompt.includes('"issue": "typo"'))
  const plain = { ...IMPL, prs: [pr('AA-Booking', ['backend/app/hotels.py'])] }
  r = await runLane(BASE, { implResult: plain, reviewFindings })
  assert.equal(r.calls.filter(c => c.phase === 'Fix').length, 0)
})

test('a PR that deletes files on purpose returns its ship target with @allow-deletes', async () => {
  const impl = { ...IMPL, prs: [pr('AA-Ecosys', ['docs/a.md', 'docs/old.md'], { intended_deletes: ['docs/old.md', 'docs/older.md'] }),
    pr('AA-Booking', ['docs/b.md'], { intended_deletes: [] })] }
  const { out, calls } = await runLane(BASE, { implResult: impl })
  assert.ok(calls.find(c => c.phase === 'Implement').schema.properties.prs.items.properties.intended_deletes)
  assert.equal(out.prs[0].ship_target, "'AA-Ecosys#<pr>@allow-deletes=docs/old.md,docs/older.md'")
  assert.ok(!('ship_target' in out.prs[1]))
})

// --- GRD-24 (S316 l6): the workflow re-runs the pre-push on HEAD after the last fix commit -----------------------------
function recheckBlock() {
  const m = SRC.match(/\/\/ --- recheck:begin[^\n]*\n([\s\S]*?)\/\/ --- recheck:end ---/)
  assert.ok(m, 'lane.js keeps its recheck block between the recheck:begin / recheck:end markers')
  return new Function(`${m[1]}\nreturn { recheckPrompt, recheckVerdict, RECHECK }`)()
}
const RFINDING = { severity: 'major', file: 'x', issue: 'y' }
const failOn = (wt, reason = 'flake8 E501 api/x.py:12') => ({ results: [{ worktree: wt, head: 'c'.repeat(40), status: 'FAIL', reason }] })

test('recheckPrompt / recheckVerdict: one prepush command over every worktree; FAIL and missing lines are kept apart', () => {
  const { recheckPrompt, recheckVerdict, RECHECK } = recheckBlock()
  const prs = [{ repo: 'AA-Booking', worktree: '/w/b' }, { repo: 'AA-CIS-App', worktree: '/w/c' }, { repo: 'AA-CIS-App', worktree: '/w/c' }]
  const p = recheckPrompt('S317', 'l1', prs, '/root')
  assert.match(p, /python3 \/root\/tools\/workflows\/lane_checks\.py \/w\/b \/w\/c --only prepush --integration --json/)
  assert.match(p, /do not try to fix/)
  assert.doesNotMatch(recheckPrompt('S317', 'l1', [prs[0]], '/root'), /--integration/)
  assert.deepEqual(RECHECK.required, ['results'])
  const pass = { results: [{ worktree: '/w/b', head: 'a', status: 'PASS' }, { worktree: '/w/c', head: 'b', status: 'skip' }] }
  assert.deepEqual(recheckVerdict(prs, pass), { ok: true, failed: [], missing: [] })
  const v = recheckVerdict(prs, { results: [{ worktree: '/w/b', head: 'abcdef1234', status: 'FAIL', reason: 'flake8 E501' }] })
  assert.deepEqual(v, { ok: false, failed: ['/w/b @ abcdef12: flake8 E501'], missing: ['/w/c'] })
  assert.deepEqual(recheckVerdict(prs, null).missing, ['/w/b', '/w/c'])
})

test('no fix pass, no recheck; after a fix pass the Recheck stage runs the prepush on HEAD', async () => {
  const quiet = await runLane({ ...BASE }, { implResult: IMPL })
  assert.equal(quiet.calls.filter(c => c.phase === 'Recheck').length, 0)
  const { calls, out } = await runLane({ ...BASE }, { implResult: IMPL, reviewFindings: [RFINDING] })
  const rc = calls.filter(c => c.phase === 'Recheck')
  assert.equal(rc.length, 1)
  assert.match(rc[0].prompt, /lane_checks\.py \/w --only prepush --json/)
  assert.equal(rc[0].effort, 'low')
  assert.equal(calls.filter(c => String(c.label).startsWith('fix3:')).length, 0)
  assert.equal(out.ready, true)
  assert.deepEqual(out.review_plan.recheck, { ok: true, failed: [], missing: [] })
})

test('a red prepush on HEAD gets one pre-push fix pass and a second recheck; its prs[] are returned', async () => {
  const fixed = { ...IMPL, summary: 'fixed E501', prs: [{ ...PR, pr_title: 'docs: demo slice, wrapped' }], fix_touched: [] }
  const { calls, out } = await runLane({ ...BASE }, { implResult: IMPL, reviewFindings: [RFINDING], recheckResults: [failOn('/w')], fix3Result: fixed })
  const fix3 = calls.find(c => String(c.label).startsWith('fix3:'))
  assert.ok(fix3, 'the pre-push fix pass ran')
  assert.match(fix3.prompt, /\/w @ cccccccc: flake8 E501 api\/x\.py:12/)
  assert.match(fix3.prompt, /run the end-of-lane checks again on every worktree/)
  assert.equal(calls.filter(c => c.phase === 'Recheck').length, 2)
  assert.equal(out.ready, true)
  assert.equal(out.prs[0].title, 'docs: demo slice, wrapped')
  assert.equal(out.review_plan.recheck.fixed, true)
})

test('a fixed major finding that nobody reviewed again is named in needs_review (S327)', async () => {
  let r = await runLane({ ...BASE }, { implResult: IMPL })
  assert.equal(r.out.needs_review, undefined)
  r = await runLane({ ...BASE }, { implResult: IMPL, reviewFindings: [MAJOR] })
  assert.equal(r.calls.filter(c => c.phase === 'Re-review').length, 0)
  assert.equal(r.out.ready, true)
  assert.ok(r.out.needs_review.length >= 1)
  assert.match(r.out.needs_review[0], /^major /)
  assert.ok(r.logs.some(l => /no review of the fix/.test(l)))
  // a clean re-review of the fix clears it; its own fix pass is unreviewed again
  const impl = { ...IMPL, prs: [pr('AA-Booking', ['migrations/093_erase_closed_trip.sql'])] }
  const fixResult = { ...impl, fix_touched: [touched('migrations/093_erase_closed_trip.sql', true, 'AA-Booking')] }
  r = await runLane(BASE, { implResult: impl, reviewFindings: [MAJOR], fixResult })
  assert.equal(r.out.needs_review, undefined)
  r = await runLane(BASE, { implResult: impl, reviewFindings: [MAJOR], fixResult, rereviewFindings: [MAJOR] })
  assert.ok(r.out.needs_review.length >= 1)
})

test('a prepush still red after the pre-push fix pass returns ready false with the failing lines', async () => {
  const { out, logs } = await runLane({ ...BASE }, { implResult: IMPL, reviewFindings: [RFINDING], recheckResults: [failOn('/w'), failOn('/w', 'ruff format')] })
  assert.equal(out.ready, false)
  assert.match(out.blocked_reason, /pre-push red on HEAD after the fix passes: \/w @ cccccccc: ruff format/)
  assert.ok(logs.some(l => /still red/.test(l)))
})

test('an unanswered recheck is logged, never a silent pass, and does not block', async () => {
  const { out, logs } = await runLane({ ...BASE }, { implResult: IMPL, reviewFindings: [RFINDING], recheckResults: [{ results: [] }] })
  assert.equal(out.ready, true)
  assert.deepEqual(out.review_plan.recheck.missing, ['/w'])
  assert.ok(logs.some(l => /no pre-push result on HEAD for \/w/.test(l)))
})

test('the brief tells an auth / role lane to run lane_checks with --integration (GRD-24)', async () => {
  const { calls } = await runLane({ ...BASE }, { implResult: IMPL })
  assert.match(calls.find(c => c.phase === 'Implement').prompt, /role \/ capability \/ permission file runs lane_checks with\n  --integration/)
})
