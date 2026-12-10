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

async function runLane(args, { implResult, reviewFindings = [], fixResult, rereviewFindings = [], fix2Result } = {}) {
  const calls = []
  const logs = []
  const agent = async (prompt, opts) => {
    calls.push({ prompt, ...opts })
    if (opts.phase === 'Implement') return implResult
    if (opts.phase === 'Review') return { verdict: reviewFindings.length ? 'changes' : 'approve', findings: reviewFindings }
    if (opts.phase === 'Re-review') return { verdict: rereviewFindings.length ? 'changes' : 'approve', findings: rereviewFindings }
    if (String(opts.label).startsWith('fix2:')) return fix2Result || { ...implResult, fix_touched: [] }
    return fixResult || { ...implResult }
  }
  const parallel = async fns => Promise.all(fns.map(f => f()))
  const phase = () => {}
  const log = msg => logs.push(msg)
  const fn = new AsyncFunction('args', 'agent', 'phase', 'parallel', 'log', SRC)
  const out = await fn(args, agent, phase, parallel, log)
  return { out, calls, logs }
}

const BASE = { key: 'l1-demo', goal: 'AA-900: demo slice', session: 'S285', date: '19/11/2026' }
const PR = { repo: 'AA-Ecosys', worktree: '/w', branch: 'b', pr_title: 't', pr_body: 'Refs AA-900', tests: [], live_steps: [] }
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
  const { out, calls } = await runLane(BASE, { implResult: impl, reviewFindings: [MAJOR], fixResult })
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
  assert.equal(out.rereviews.length, 2)
  assert.equal(out.fix2, null)
})

test('no re-review without a fix pass, or when the fix touched no deletion migration', async () => {
  const impl = { ...IMPL, prs: [pr('AA-Partner', ['api/migrations/101_client_close.sql'])] }
  let r = await runLane(BASE, { implResult: impl })
  assert.equal(r.calls.filter(c => c.phase === 'Re-review').length, 0)
  assert.equal(r.out.review_plan.rereview, undefined)
  const fixResult = { ...impl, fix_touched: [touched('api/app/routes.py', false), touched('api/migrations/102_add_col.sql', false)] }
  r = await runLane(BASE, { implResult: impl, reviewFindings: [MAJOR], fixResult })
  assert.equal(r.calls.filter(c => c.phase === 'Fix').length, 1)
  assert.equal(r.calls.filter(c => c.phase === 'Re-review').length, 0)
  assert.deepEqual(r.out.rereviews, [])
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
