// The owner approval walks on Dev, with SYNTHETIC records only and $0 unless --paid (AA-1158, AA-1189, AA-1148, AA-1429; root
// docs/ops/runbooks/pilot-rehearsal.md X6). One step per command, a dry run unless --run:
//
//   node tools/uat/owner-walks.cjs <step> [--run] [options]     (options: lib/owner-walks.cjs USAGE)
//
// AA-1158 (Booking), the E2E owner (root ADR 0006a A10h) as the maker and payer:
//   bank-bill         only when bank-enter finds no bill to try: confirms one supplier booking of the SYNTHETIC case, the
//                     E2E pricing maker enters its bill, the E2E pricing checker approves it. A rerun goes on with the bill
//                     an earlier run left unapproved
//   bank-enter        enters an invented bank account for the SYNTHETIC supplier: pending, masked for a role without
//                     supplier_bank.read; its own approval and a payout are refused. Then A PERSON (the business owner,
//                     or the tech lead as the fallback) approves it after the call-back note
//   bank-lock         within 24 h of that approval: a payout is refused 409 bank_payout_locked until the hour shown
//   bank-cleanup      withdraws the account while it is pending (an approved one stays on file: Booking has no removal)
//                     and cancels every open bill bank-bill entered for the supplier
//   supplier-pending  the content + operations role makes a supplier: pending, its own activation refused, a second
//                     person activates it; switched off at the end
//   supplier-cleanup  switches off a supplier an interrupted supplier-pending left
// AA-1189 (Booking pricing):
//   price-self        the signed-in owner makes, submits and approves her own SYNTHETIC price version. REFUSED before any
//                     write while the session is not the business owner: no E2E identity is (the output names the files)
//   price-verify      read only: the version the real business owner approved herself is flagged and listed
// AA-1148 (CIS), the E2E owner as the maker of the hand-made tour:
//   publish-on        turns cis.content.publish_two_person on. ONE WAY for an agent: turning it off needs a second
//                     administrator (409 second_person_required), so --run needs --ack-person-turns-off
//   publish-refused   the maker's publish is refused 403 same_person (sent only when the server says it would be)
//   publish-checks    the draft's checks (a paid model call, --paid), needed before anyone can publish it
//   publish-second    the second E2E identity publishes (queues a paid atomize job, --paid). REFUSED before the write while
//                     that identity is read-only
//   publish-verify    read only: the tour is live and was published after the switch went on
//   publish-cleanup   retires the synthetic tour and, when publish-on turned the switch on, proposes Off; a second
//                     administrator approves it. Exit 6 until the switch is off
// AA-1429 (CIS), the Content Team (root ADR 0006a A10i, the built-in content role) sends the same SYNTHETIC tour for
// approval and the E2E owner publishes it. With cis.content.publish_two_person on, the owner may publish only when the
// owner never edited the draft or its facts (else the server answers same_person and owner-publish stops, exit 5):
//   content-save             the Content Team saves the open draft (its own text again: the save is the proof); the
//                            checks are reset, so next: publish-checks --run --paid (the E2E owner runs them)
//   content-submit           the Content Team sends the draft for approval (needs the checks passed)
//   content-publish-refused  the server answers approval_required for that session, and its publish is refused 403;
//                            the tour stays as it was. On Dev the 403 comes from the E2E read-only cap (e2e_read_only),
//                            which runs before the approval rule: the live sign of the rule is the publish_refusal
//                            answer, and CIS CI tests cover the rule itself. Do not read the 403 as proof of the rule.
//   owner-publish            the E2E owner publishes the draft the Content Team sent (queues a paid atomize job, --paid);
//                            refused before the write while the server would refuse the owner (same_person: see above)
//
// Every write goes through one allow-list (lib/owner-walks.cjs WRITES: step, identity, path, body, and the id of a record
// the step read and found SYNTHETIC), checked by the script and again in the browser. The payout attempts name a day
// Booking refuses after the lock, so a wrong lock records nothing. Each check prints PASS or FAIL; the evidence JSON
// holds codes, states and times: never a name, an address or an account number.
// Exit 0 PASS | 1 error | 2 FAIL | 5 REFUSED (a guard or a missing right, before any write) | 6 waiting for a person.
// Before: bash tools/uat/setup.sh once, VPN off, an acc2 AWS session (lib/aws-profile.cjs reads the sign-in codes).
'use strict';
const crypto = require('crypto');
const fs = require('fs');
const path = require('path');
const E2E = require('./lib/b2b-e2e.cjs');
const W = require('./lib/owner-walks.cjs');

const WORK = path.join(__dirname, 'work', 'owner-walks');
const STATE = process.env.UAT_OWNER_WALKS_STATE || path.join(WORK, 'state.json'); // the unit tests' scratch file
const enc = encodeURIComponent;

class Refused extends Error {}

function readState() {
  try { return JSON.parse(fs.readFileSync(STATE, 'utf8')); } catch { return {}; }
}

function saveState(patch) {
  fs.mkdirSync(path.dirname(STATE), { recursive: true, mode: 0o700 });
  fs.writeFileSync(STATE, `${JSON.stringify({ ...readState(), ...patch }, null, 2)}\n`, { mode: 0o600 });
}

/**
 * One step. `api(who, method, path, body, headers)` answers { status, data } (the browser's fetch on a real run, a fake
 * in the unit tests); every call passes W.assertWrite first.
 */
class Walk {
  constructor(opts, { api, pins = W.newPins(), now = () => new Date(), digits = () => String(crypto.randomInt(0, 1e8)).padStart(8, '0'),
    sleep = (ms) => new Promise((r) => setTimeout(r, ms)), log = console.log }) {
    Object.assign(this, { opts, api, pins, now, digits, sleep, log });
    this.checks = [];
    this.writes = [];
    this.steps = []; // what a person does next
    this.waiting = false;
    this.stamp = now().toISOString().replace(/[-:.TZ]/g, '').slice(0, 14);
  }

  get today() { return E2E.dayIn(this.now()); }

  note(id, ok, detail = '') {
    const c = { id, ok: !!ok, detail: E2E.redact(detail) };
    this.checks.push(c);
    this.log(`${c.ok ? 'PASS' : 'FAIL'} ${id} ${c.detail}`.trimEnd());
    return c.ok;
  }

  /** A failed precondition: nothing (more) is written. */
  must(id, problems) {
    const list = [].concat(problems).filter(Boolean);
    this.note(id, !list.length, list.join('; '));
    if (list.length) throw new Refused(`${id}: ${list[0]}`);
  }

  person(...lines) {
    this.waiting = true;
    for (const l of lines) { this.steps.push(l); this.log(`  person: ${l}`); }
  }

  async call(who, method, p, body, headers) {
    const rule = W.assertWrite({ step: this.opts.step, who, run: this.opts.run, method, path: p, body, pins: this.pins, today: this.today });
    const r = await this.api(who, method, p, body, headers);
    const out = { status: r.status, data: r.data, code: W.codeOf(r.data) };
    if (rule !== 'read') this.writes.push({ who, call: `${method} ${p.split('?')[0]}`, status: out.status, code: out.code || null });
    return out;
  }

  async read(who, p) {
    const r = await this.call(who, 'GET', p);
    if (r.status !== 200) throw new Error(`GET ${p.split('?')[0]} answered ${r.status} ${r.code}`.trim());
    return r.data;
  }

  /** true on --run; else prints what --run would write. */
  go(...writes) {
    if (this.opts.run) return true;
    for (const x of writes) this.log(`  dry run, would: ${x}`);
    return false;
  }

  // ── AA-1158: the bank account ──

  async bankStart() {
    const me = (await this.read('owner', 'staff/me')).cis_user_id;
    const sup = await this.read('owner', `suppliers/${this.opts.supplier}`);
    this.must('supplier-synthetic', [!W.marked(sup.company_name) && `${this.opts.supplier} is not a SYNTHETIC supplier`,
      sup.status !== 'active' && `${this.opts.supplier} is ${sup.status}`]);
    const list = await this.read('owner', `suppliers/${this.opts.supplier}/bank-accounts`);
    return { me, sup, list };
  }

  async bill(me, sup) {
    const rows = await this.read('owner', `supplier-bills?supplier_id=${enc(sup.id)}&status=all&limit=100`);
    const pick = W.pickBill(rows.items, me, this.opts.bill);
    this.must('bill', pick.bill ? [] : `no approved SYNTHETIC bill another person entered and approved (${pick.why}): run bank-bill first`);
    this.pins.bill.add(pick.bill.code);
    return pick.bill;
  }

  async bankBill() {
    const { me, sup } = await this.bankStart();
    const rows = await this.read('owner', `supplier-bills?supplier_id=${enc(sup.id)}&status=all&limit=100`);
    const have = W.pickBill(rows.items, me).bill;
    if (have) { this.note('bill', true, `${have.code} is already usable`); return; }
    const ref = W.DEFAULTS.tripCase;
    this.must('case-synthetic', W.caseProblems(await this.read('owner', `trip-cases/${ref}`)));
    // Both other identities sign in before the first write: a failed sign-in half way would leave an unapproved bill.
    const maker = (await this.read('money', 'staff/me')).cis_user_id;
    await this.read('checker', 'staff/me');
    const left = (await this.walkBills(sup, maker)).find((b) => b.status === 'received' && W.personId(b.facts_edited_by) === maker);
    if (left) {
      if (this.go(`approve ${left.code}, which an earlier bank-bill left unapproved, as the pricing checker`)) await this.approveBill(left.code);
      return;
    }
    const read = await this.read('owner', `trip-cases/${ref}/supplier-bookings`);
    const pick = E2E.pickBillable(read.items, [sup.id]);
    this.must('booking', [(read.trip_case || {}).channel !== 'b2b' && `${ref} is not a B2B case`, !pick && `${ref} has no live supplier booking of ${this.opts.supplier}`]);
    if (!this.go(`confirm ${pick.booking.code} (${pick.booking.status} now)`, 'enter its SYNTHETIC bill as the pricing maker', 'approve it as the pricing checker')) return;
    let sb = pick.booking;
    this.pins.booking.add(sb.id);
    const mark = `${W.MARK}-WALK-${this.stamp}`;
    for (const [from, act, body] of [['pending', 'request'], ['requested', 'confirm', { confirmation_ref: mark }]]) {
      if (sb.status !== from) continue;
      const r = await this.call('owner', 'POST', `supplier-bookings/${sb.id}/${act}`, body);
      if (r.status !== 200) throw new Error(`${act} answered ${r.status} ${r.code}`);
      sb = r.data;
    }
    this.note('booking-confirmed', sb.status === 'confirmed', `${sb.code} ${sb.status}`);
    const free = await this.read('money', `supplier-bills/billable?supplier_id=${enc(sup.id)}&case=${ref}`);
    const line = (free.items || []).find((x) => x.id === sb.id) || { id: sb.id };
    const bill = await this.call('money', 'POST', 'supplier-bills', E2E.billBody({ run: `${W.WALK_RUN}${this.stamp}`, supplierId: sup.id, caseRef: ref, line, today: this.today }),
      { 'Idempotency-Key': `owner-walk-${this.stamp}-bill` });
    if (bill.status !== 201) throw new Error(`the bill answered ${bill.status} ${bill.code}`);
    await this.approveBill(bill.data.code);
  }

  async approveBill(code) {
    this.pins.bill.add(code);
    const r = await this.call('checker', 'POST', `supplier-bills/${code}/approve`);
    this.note('bill-approved', r.status === 200 && r.data.status === 'approved', `${code} ${r.code || (r.data && r.data.status)}`);
  }

  /** The open bills bank-bill entered for this supplier, read from Booking: a run that died has no state to go by. */
  async walkBills(sup, maker) {
    const rows = await this.read('owner', `supplier-bills?supplier_id=${enc(sup.id)}&status=open&q=${enc(W.WALK_BILL)}&limit=100`);
    return W.walkBills(rows.items, { supplierId: sup.id, maker });
  }

  async payoutRefused(id, bill, want) {
    const r = await this.call('owner', 'POST', `supplier-bills/${bill.code}/payouts`, E2E.payoutProbe({ amount: bill.balance, today: this.today }),
      { 'Idempotency-Key': `owner-walk-${this.stamp}-${want}` });
    const problems = W.payoutProblems(r, want);
    this.note(id, !problems.length, problems.join('; ') || `${bill.code}: 409 ${want}${r.data && r.data.until ? `, open at ${r.data.until}` : ''}`);
    const after = await this.read('owner', `supplier-bills/${bill.code}`);
    this.note(`${id}-nothing-paid`, after.balance === bill.balance && after.status === 'approved', `${after.status}, balance ${after.balance} ${after.currency}`);
  }

  async masked(id) {
    const list = await this.read('money', `suppliers/${this.opts.supplier}/bank-accounts`);
    const problems = W.maskProblems(list);
    this.note(id, !problems.length, problems.join('; ') || 'the E2E pricing maker (no supplier_bank.read) sees the bank and the last 4 only');
  }

  async bankEnter() {
    const { me, sup, list } = await this.bankStart();
    const from = E2E.addDays(this.today, -W.DEFAULTS.contactDays);
    const log = await this.read('owner', `audit-logs?entity_type=supplier&entity_id=${enc(sup.id)}&action=supplier.updated&from=${from}&limit=200`);
    this.must('can-enter', [(list.items || []).some((a) => a.status === 'pending') && 'a bank account already waits for approval (bank-cleanup withdraws it)',
      W.contactsChangedBy(log.items, me) && `the E2E owner changed this supplier's contacts in the last ${W.DEFAULTS.contactDays} days: Booking would refuse every approval (409 contacts_recently_changed); use another --supplier`]);
    const bill = await this.bill(me, sup);
    if (!this.go('enter an invented bank account (pending)', 'try to approve it as the person who entered it (refused)', `try a payout of ${bill.code} (refused)`)) return;

    this.pins.supplier.add(this.opts.supplier);
    const body = W.bankBody(this.digits());
    const made = await this.call('owner', 'POST', `suppliers/${this.opts.supplier}/bank-accounts`, body);
    if (made.status !== 201) throw new Error(`entering the account answered ${made.status} ${made.code}`);
    saveState({ bank: { supplier: this.opts.supplier, account: made.data.id, bill: bill.code } });
    this.note('account-pending', made.data.status === 'pending', made.data.status);
    const after = await this.read('owner', `suppliers/${this.opts.supplier}/bank-accounts`);
    this.note('number-never-returned', !W.leaks(made.data, body.account_number) && !W.leaks(after, body.account_number), 'no answer carries the full number');
    await this.masked('masked-without-read-right');
    const mine = (after.items || []).find((a) => a.id === made.data.id) || {};
    const blocked = mine.approve_blocked === 'contacts_recently_changed';
    this.note('person-can-approve', !blocked, blocked ? 'a contact change blocks every approval: run bank-cleanup' : 'no contact change blocks the approval');
    if (mine.actions && mine.actions.approve === false) {
      this.pins.refusedApprove.add(mine.id);
      const r = await this.call('owner', 'POST', `supplier-bank-accounts/${mine.id}/decision`, { action: 'approve', note: `${W.MARK} walk: this approval must be refused` });
      this.note('own-approval-refused', r.status === 403 && r.code === 'bank_approver_not_allowed', `${r.status} ${r.code}`);
    }
    await this.payoutRefused('payout-refused-pending', bill, 'bank_account_pending');
    this.person(`open /suppliers/${sup.id}, tab Bank accounts, as the business owner (or the tech lead, the fallback)`,
      `check: ${body.bank_name}, •••• ${body.account_number.slice(-4)}, Waiting for approval`,
      'click Approve, call-back note: "SYNTHETIC test account, no call made (AA-1158 walk)"',
      'then, within 24 h: node tools/uat/owner-walks.cjs bank-lock --run');
  }

  async bankLock() {
    const { me, sup, list } = await this.bankStart();
    const { account, problems } = W.lockProblems(list, this.now());
    this.must('approved-and-locked', problems);
    this.note('lock', true, `approved ${account.approved_at}, payouts open at ${list.payout_lock.until} (${list.payout_lock.hours} h)`);
    this.note('second-person', W.personId(account.approved_by) !== W.personId(account.entered_by) || account.owner_self_approved,
      account.owner_self_approved ? 'the business owner approved her own entry, flagged' : 'approved by another person than the one who entered it');
    const bill = await this.bill(me, sup);
    await this.masked('masked-without-read-right');
    if (!this.go(`try a payout of ${bill.code} (refused)`)) return;
    await this.payoutRefused('payout-refused-locked', bill, 'bank_payout_locked');
    const detail = await this.read('owner', `supplier-bills/${bill.code}`);
    this.note('bill-explains-lock', !!detail.actions && detail.actions.pay === false && detail.actions.pay_blocker === 'bank_locked', `pay_blocker ${(detail.actions || {}).pay_blocker}`);
  }

  async bankCleanup() {
    const { me, sup, list } = await this.bankStart();
    await this.withdrawAccount(me, list);
    await this.cancelBills(sup);
  }

  async withdrawAccount(me, list) {
    const mine = (list.items || []).find((a) => a.status === 'pending' && W.personId(a.entered_by) === me && W.marked(a.bank_name));
    if (!mine) {
      const kept = (list.items || []).some((a) => a.status === 'approved');
      this.note('nothing-pending', true, `payout lock ${list.payout_lock.state}${kept ? '; the approved SYNTHETIC account stays on file (Booking has no removal), payouts open by themselves' : ''}`);
      return;
    }
    if (!this.go('withdraw the pending SYNTHETIC bank account')) return;
    this.pins.account.add(mine.id);
    const r = await this.call('owner', 'POST', `supplier-bank-accounts/${mine.id}/decision`, { action: 'withdraw', note: `${W.MARK} AA-1158 walk clean-up` });
    this.note('account-withdrawn', r.status === 200 && r.data.status === 'withdrawn', `${r.status} ${r.code || (r.data && r.data.status)}`);
  }

  /** Every open bill bank-bill made for this supplier, unapproved ones included. Their supplier booking stays confirmed. */
  async cancelBills(sup) {
    const maker = (await this.read('money', 'staff/me')).cis_user_id;
    const left = await this.walkBills(sup, maker);
    if (!left.length) this.note('no-walk-bill', true, 'no open bill of bank-bill');
    for (const { code } of left) {
      if (!this.go(`cancel ${code}`)) continue;
      this.pins.bill.add(code);
      const r = await this.call('owner', 'POST', `supplier-bills/${code}/cancel`, { reason: `${W.MARK} AA-1158 walk clean-up` });
      this.note('bill-cancelled', r.status === 200 && r.data.status === 'cancelled', `${code} ${r.code || (r.data && r.data.status)}`);
    }
  }

  // ── AA-1158: a supplier made by the content + operations role ──

  async supplierPending() {
    const me = await this.read('custom', 'staff/me');
    this.must('custom-role', String(me.role || '').startsWith('custom_') ? [] : 'the maker does not hold a custom role');
    if (!this.go('make a SYNTHETIC supplier as the content + operations role', 'try its own activation (refused)', 'activate it as a second person (the E2E owner)', 'switch it off')) return;
    const made = await this.call('custom', 'POST', 'suppliers', { company_name: `${W.PENDING_NAME} ${this.stamp}`, categories: ['dmc'] });
    if (made.status !== 201) throw new Error(`making the supplier answered ${made.status} ${made.code}`);
    const code = made.data.code;
    saveState({ pendingSupplier: code });
    this.pins.supplier.add(code);
    try {
      this.note('supplier-pending', made.data.status === 'pending', `${code} ${made.data.status}`);
      const own = await this.call('custom', 'POST', `suppliers/${code}/activate`);
      const still = await this.read('owner', `suppliers/${code}`);
      this.note('own-activation-refused', own.status === 403 && still.status === 'pending', `${own.status} ${own.code}, still ${still.status}`);
      const second = await this.call('owner', 'POST', `suppliers/${code}/activate`);
      const now = await this.read('owner', `suppliers/${code}`);
      this.note('second-person-activates', second.status === 200 && now.status === 'active' && now.owner_self_approved === false,
        `${second.status} ${second.code || now.status}, owner_self_approved ${now.owner_self_approved} (an administrator, not the business owner)`);
    } finally {
      await this.supplierOff(code);
    }
  }

  async supplierOff(code) {
    const off = await this.call('custom', 'POST', `suppliers/${code}/deactivate`);
    if (this.note('cleanup-supplier-off', off.status === 200, `${code} ${off.status} ${off.code || (off.data && off.data.status)}`)
      && readState().pendingSupplier === code) saveState({ pendingSupplier: null });
  }

  /** What an interrupted supplier-pending left: the code of the state file, and Booking's own list by name and maker. */
  async supplierCleanup() {
    const maker = (await this.read('custom', 'staff/me')).cis_user_id;
    const found = new Map();
    const saved = readState().pendingSupplier;
    if (saved) found.set(saved, await this.read('owner', `suppliers/${saved}`));
    for (const status of ['pending', 'active']) {
      const rows = await this.read('owner', `suppliers?q=${enc(W.PENDING_NAME)}&status=${status}&limit=100`);
      for (const s of rows.items || []) found.set(s.code, s);
    }
    const left = [...found].filter(([, s]) => W.isPendingLeftover(s, maker)).map(([code]) => code);
    if (!left.length) this.note('no-leftover', true, 'no supplier of supplier-pending is still on');
    for (const code of left) {
      if (!this.go(`switch ${code} off`)) continue;
      this.pins.supplier.add(code);
      await this.supplierOff(code);
    }
  }

  // ── AA-1189: the business owner's own price version ──

  async selfAudit(versionId, version) {
    const audit = await this.read('owner', `audit-logs?owner_self_approved=true&entity_type=price_list_version&entity_id=${versionId}&limit=50`);
    const problems = W.selfApprovalProblems(version, audit);
    this.note('flagged-and-listed', !problems.length, problems.join('; ') || 'owner_self_approved is set and the filter "Business-owner self-approvals" lists it');
  }

  async priceSelf() {
    const tour = this.opts.tour;
    const self = await this.read('owner', 'staff/me/self-approval');
    if (!W.maySelfApprove(self)) for (const l of W.MISSING_BUSINESS_OWNER) this.log(`  ${l}`);
    this.must('may-self-approve', W.maySelfApprove(self) ? [] : `is_business_owner ${self.is_business_owner}, approve ${self.approve}: only the business owner's own session can prove this`);
    const plan = await this.read('owner', `catalog/trip-plans/${tour}`);
    this.must('tour-synthetic-reaches-nobody', W.priceTourProblems(plan, await this.read('owner', `catalog/trip-plans/${tour}/price-versions`)));
    if (!this.go('draft, save and submit a SYNTHETIC price version', 'approve it as its own maker')) return;
    this.pins.tour.add(tour);
    const b = W.priceBodies(this.today);
    const made = await this.call('owner', 'POST', `catalog/trip-plans/${tour}/price-versions`, b.draft);
    if (made.status !== 201) throw new Error(`the draft answered ${made.status} ${made.code}`);
    const id = made.data.id;
    this.pins.version.add(id);
    saveState({ price: { tour, version: id } });
    let published = false;
    try {
      for (const [m, p, body] of [['PUT', '', b.save], ['POST', '/submit', { reason: b.save.reason }]]) {
        const r = await this.call('owner', m, `catalog/price-versions/${id}${p}`, body);
        if (r.status !== 200) throw new Error(`${p || '/save'} answered ${r.status} ${r.code}`);
      }
      const seen = await this.read('owner', `catalog/price-versions/${id}`);
      const ok = await this.call('owner', 'POST', `catalog/price-versions/${id}/approve`, { diff_sha256: seen.diff_sha256 });
      published = ok.status === 200;
      this.note('self-approved', published, `${ok.status} ${ok.code || (ok.data && ok.data.status)}`);
      if (published) await this.selfAudit(id, await this.read('owner', `catalog/price-versions/${id}`));
    } finally {
      if (!published) {
        const r = await this.call('owner', 'POST', `catalog/price-versions/${id}/withdraw`, { reason: `${W.MARK} AA-1189 walk clean-up` });
        this.note('cleanup-withdrawn', r.status === 200, `${r.status} ${r.code || (r.data && r.data.status)}`);
      }
    }
    if (published) this.person(`a second person withdraws version ${id}: /pricing/workbench?tour=${tour}&tab=versions, Withdraw (its maker cannot)`);
  }

  async priceVerify() {
    await this.selfAudit(this.opts.version, await this.read('owner', `catalog/price-versions/${this.opts.version}`));
  }

  // ── AA-1148: two-person publishing ──

  async contentTour() {
    const view = await this.read('cis', `content-workspace/tours/${this.opts.tour}`);
    this.must('tour-synthetic', W.contentTourProblems(view));
    return view;
  }

  async switchNow() {
    return W.switchState(await this.read('cis', 'settings/registry?app=cis&area=content'));
  }

  async publishOn() {
    const view = await this.contentTour();
    this.must('tour-is-a-draft', [view.state !== 'draft' && `the tour is ${view.state}`, !view.has_draft && 'the tour has no open wording draft']);
    const s = await this.switchNow();
    this.must('switch-can-go-on', W.switchOnProblems(s));
    this.log('  note: while it is on, the same switch refuses every one-person publish of tour and supply content on Dev');
    if (!this.go(`turn ${W.SETTING} on (approved by its proposer, recorded as a self-approval; an alert e-mail goes out)`)) return;
    this.must('person-turns-it-off', this.opts.ack ? [] : 'pass --ack-person-turns-off: a second administrator must approve turning it off');
    const r = await this.call('cis', 'POST', W.SETTING_PATH, { value: true, apply: true, base_version: s.version, reason: `${W.MARK} AA-1148 two-person publish walk; turned off again after it` });
    // At once, with the version this walk approved: publish-cleanup proposes Off only for that version.
    if (r.status < 300 && r.data.status === 'approved') {
      saveState({ publish: { tour: this.opts.tour, previous: s.inForce, on_at: this.now().toISOString(), version: r.data.version } });
    }
    const after = await this.switchNow();
    this.note('switch-on', r.status < 300 && after.inForce, `${r.status} ${r.code || `version ${after.version}`}`);
  }

  async publishRefused() {
    await this.contentTour();
    const draft = await this.read('cis', `tours/${this.opts.tour}/draft`);
    this.must('server-would-refuse', W.refusedPublishProblems(draft));
    if (!this.go('publish the tour as its maker (refused)')) return;
    this.pins.refusedPublish.add(this.opts.tour);
    const r = await this.call('cis', 'POST', `tours/${this.opts.tour}/draft/publish`);
    this.note('maker-refused', r.status === 403 && r.code === 'same_person', `${r.status} ${r.code}`);
    const view = await this.read('cis', `content-workspace/tours/${this.opts.tour}`);
    this.note('still-a-draft', view.state === 'draft', view.state);
  }

  async publishChecks() {
    await this.contentTour();
    const d = (await this.read('cis', `tours/${this.opts.tour}/draft`)).draft;
    this.must('open-draft', d ? [] : 'the tour has no open draft');
    if (d.checks_passed === true) { this.note('checks-passed', true, 'already passed on the saved text'); return; }
    if (!this.go('run the draft checks once (a paid model call: validate + judge)')) return;
    this.must('paid', this.opts.paid ? [] : 'pass --paid: the checks call a paid model');
    this.pins.tour.add(this.opts.tour);
    const r = await this.call('cis', 'POST', `tours/${this.opts.tour}/generated/${d.id}/revalidate`);
    if (r.status !== 202) throw new Error(`the checks answered ${r.status} ${r.code}`);
    const until = this.now().getTime() + W.DEFAULTS.jobTimeoutMs;
    for (;;) {
      const job = await this.read('cis', `jobs/${r.data.job_id}`);
      if (job.finished_at) break;
      if (this.now().getTime() > until) throw new Error('the checks did not finish in time');
      await this.sleep(15_000);
    }
    const after = (await this.read('cis', `tours/${this.opts.tour}/draft`)).draft;
    this.note('checks-passed', !!after && after.checks_passed === true, after && after.checks_passed === true ? 'a second person can publish it' : 'not passed: nobody can publish this text yet');
  }

  async publishSecond() {
    await this.contentTour();
    const session = await this.read('second', 'session');
    if (session.read_only) for (const l of W.MISSING_SECOND_PUBLISHER) this.log(`  ${l}`);
    this.must('second-may-publish', [session.read_only && `the E2E content lead is read-only in CIS (reason ${session.reason}): a person publishes instead`]);
    const draft = await this.read('second', `tours/${this.opts.tour}/draft`);
    this.must('second-not-refused', [!draft.two_person_publish && 'two-person publishing is off', draft.publish_refusal && `the server would answer ${draft.publish_refusal}`,
      !(draft.draft && draft.draft.checks_passed) && 'the checks have not passed (publish-checks)']);
    if (!this.go('publish the SYNTHETIC tour as the second person (it is live until publish-cleanup; the publish queues a paid atomize job)')) return;
    this.must('paid', this.opts.paid ? [] : 'pass --paid: the publish queues a paid atomize job');
    this.pins.tour.add(this.opts.tour);
    const r = await this.call('second', 'POST', `tours/${this.opts.tour}/draft/publish`);
    this.note('second-publishes', r.status === 200 && r.data.published === true, `${r.status} ${r.code || 'published'}`);
  }

  async publishVerify() {
    const view = await this.contentTour();
    const on = (readState().publish || {}).on_at || null;
    this.must('walk-state', on ? [] : 'no publish-on run in the state file: the publish cannot be dated against the switch');
    this.note('live', ['live', 'live_changes'].includes(view.state), view.state);
    this.note('published-under-the-rule', !!view.published_at && Date.parse(view.published_at) > Date.parse(on), `switch on ${on}, published ${view.published_at}`);
    const s = await this.switchNow();
    this.note('switch-still-on', s.inForce, s.inForce ? 'the maker could not have published it (publish-refused)' : 'the switch is off: the publish does not prove the rule');
  }

  async publishCleanup() {
    const view = await this.contentTour();
    const s = await this.switchNow();
    const retire = !this.opts.keepTour && view.state !== 'retired';
    const ours = W.switchIsOurs(readState().publish, s);
    const propose = ours && !s.open.length;
    if (!retire && !s.inForce) { this.note('restored', true, `tour ${view.state}, ${W.SETTING} off`); return; }
    const todo = [retire && `retire the SYNTHETIC tour (${view.state} now; leaves the catalogue, can be restored)`, propose && `propose ${W.SETTING} off`].filter(Boolean);
    const run = todo.length > 0 && this.go(...todo);
    if (run && retire) {
      this.pins.tour.add(this.opts.tour);
      const r = await this.call('cis', 'PATCH', `tours/${this.opts.tour}/trash`);
      const after = await this.read('cis', `content-workspace/tours/${this.opts.tour}`);
      this.note('tour-retired', r.status === 200 && after.state === 'retired', `${r.status} ${r.code || after.state}`);
    }
    if (run && propose) {
      const r = await this.call('cis', 'POST', W.SETTING_PATH, { value: false, base_version: s.version, reason: `${W.MARK} AA-1148 walk done: back to the value before it` });
      this.note('off-proposed', r.status < 300, `${r.status} ${r.code || 'waits for a second administrator'}`);
    }
    if (!s.inForce) return;
    // Still in force: never a PASS, on a dry run either.
    if (!ours) {
      this.person(`${W.SETTING} is on (version ${s.version}), but not by this walk's publish-on (state file): nothing is proposed`,
        'an administrator decides on /admin/platform/settings whether it goes off');
    } else if (propose && !run) {
      this.person('the switch is still on: run publish-cleanup --run, then a second administrator approves Off');
    } else {
      this.person('the tech lead opens /admin/platform/settings on the CIS admin, "Two-person publishing of tour content"', 'check: the open proposal says Off, made by the E2E owner; click Approve',
        'then: node tools/uat/owner-walks.cjs publish-cleanup   (dry run: must say restored)');
    }
  }

  // ── AA-1429: the Content Team sends for approval, the E2E owner publishes ──

  async contentStart() {
    this.must('content-team-session', W.contentSessionProblems(await this.read('content', 'session')));
    const view = await this.read('content', `content-workspace/tours/${this.opts.tour}`);
    this.must('tour-synthetic', W.contentTourProblems(view));
    this.must('tour-not-retired', [view.state === 'retired' && 'the tour is retired: an administrator restores it first']);
    return { view, draft: await this.read('content', `tours/${this.opts.tour}/draft`) };
  }

  async contentSave() {
    const { draft } = await this.contentStart();
    this.must('open-draft', W.contentDraftProblems(draft));
    if (!this.go(`save the draft's ${W.CONTENT_FIELD} unchanged as the Content Team (resets the checks)`)) return;
    this.pins.tour.add(this.opts.tour);
    const r = await this.call('content', 'PUT', `tours/${this.opts.tour}/draft`, W.contentSaveOf(draft, this.stamp));
    this.note('content-team-saves', r.status === 200, `${r.status} ${r.code || 'saved'}`);
    if (r.status === 200) saveState({ content: { tour: this.opts.tour, saved_at: this.now().toISOString() } });
    this.log('  next: node tools/uat/owner-walks.cjs publish-checks --run --paid   (the E2E owner runs the checks)');
  }

  async contentSubmit() {
    const { draft } = await this.contentStart();
    this.must('checks-passed', W.submitProblems(draft));
    if (!this.go('send the draft for approval as the Content Team')) return;
    this.pins.tour.add(this.opts.tour);
    const r = await this.call('content', 'POST', `tours/${this.opts.tour}/draft/send`);
    const after = (await this.read('content', `tours/${this.opts.tour}/draft`)).draft;
    const sent = after && after.sent_for_approval;
    const ok = r.status === 200 && !!sent && sent.current === true;
    this.note('content-team-sends', ok, `${r.status} ${r.code || (r.data && r.data.already_sent ? 'already sent' : 'sent')}`);
    if (ok) saveState({ content: { ...(readState().content || {}), tour: this.opts.tour, sent_at: sent.at } });
  }

  async contentPublishRefused() {
    const { view, draft } = await this.contentStart();
    // Sent only when the server itself says it would refuse this person (else the publish could go live).
    this.must('server-says-approval-required', draft.publish_refusal === 'approval_required' ? []
      : `the server would answer ${draft.publish_refusal || 'no refusal'} to the Content Team, not approval_required`);
    if (!this.go('try to publish as the Content Team (refused)')) return;
    this.pins.refusedPublish.add(this.opts.tour);
    const r = await this.call('content', 'POST', `tours/${this.opts.tour}/draft/publish`);
    const problems = W.contentRefusalProblems(r);
    this.note('content-team-publish-refused', !problems.length, problems.join('; ') || `${r.status} ${r.code}`);
    const after = await this.read('content', `content-workspace/tours/${this.opts.tour}`);
    this.note('tour-unchanged', after.state === view.state && after.published_at === view.published_at, `${view.state} -> ${after.state}`);
  }

  async ownerPublish() {
    await this.contentTour();
    const draft = await this.read('cis', `tours/${this.opts.tour}/draft`);
    this.must('waits-for-approval', W.ownerPublishProblems(draft, readState().content));
    if (!this.go('publish the SYNTHETIC tour as the E2E owner (live until publish-cleanup; queues a paid atomize job)')) return;
    this.must('paid', this.opts.paid ? [] : 'pass --paid: the publish queues a paid atomize job');
    this.pins.tour.add(this.opts.tour);
    const r = await this.call('cis', 'POST', `tours/${this.opts.tour}/draft/publish`);
    this.note('owner-publishes', r.status === 200 && r.data.published === true, `${r.status} ${r.code || 'published'}`);
    const view = await this.read('cis', `content-workspace/tours/${this.opts.tour}`);
    this.note('live', ['live', 'live_changes'].includes(view.state), view.state);
  }

  async runStep() {
    const method = this.opts.step.replace(/-(\w)/g, (_, c) => c.toUpperCase());
    let verdict;
    try {
      await this[method]();
      const failed = this.checks.some((c) => !c.ok);
      verdict = failed ? 'FAIL' : this.waiting ? 'WAITING' : 'PASS';
    } catch (e) {
      this.error = E2E.redact(e.message || e);
      verdict = !(e instanceof Refused) ? 'ERROR' : this.writes.length ? 'FAIL' : 'REFUSED';
      this.log(`stopped: ${this.error}`);
    }
    return { code: W.EXIT[verdict], report: { tool: 'owner-walks', step: this.opts.step, issue: this.opts.issue, run: this.opts.run,
      at: this.now().toISOString(), verdict, checks: this.checks, writes: this.writes, person: this.steps, ...(this.error ? { error: this.error } : {}) } };
  }
}

/** The browser side: one signed-in page per identity, opened on first use, with the allow-list enforced again. */
async function browserApi(opts, pins) {
  const { chromium } = require('@playwright/test');
  const { launch } = require('./lib/launch.cjs');
  const signin = require('./lib/signin.cjs');
  const pages = {};
  let browser = null;
  const open = async (who) => {
    const { identity, app } = W.WHO[who];
    const { file } = await signin.ensureState(identity);
    browser = browser || await launch(chromium, { headless: true });
    const origin = app === 'cis' ? signin.CIS : signin.BOOKING;
    const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, locale: 'en-US', storageState: file });
    await ctx.route('**/*', (route) => {
      const req = route.request();
      const u = new URL(req.url());
      if (['GET', 'HEAD', 'OPTIONS'].includes(req.method())) return route.continue();
      if (u.origin === origin && u.pathname === '/api/auth/refresh') return route.continue();
      if (u.origin === origin && u.pathname.startsWith(W.BASE[app])) {
        try {
          const text = req.postData();
          W.assertWrite({ step: opts.step, who, run: opts.run, method: req.method(), path: `${u.pathname.slice(W.BASE[app].length)}${u.search}`,
            body: text ? JSON.parse(text) : undefined, pins, today: E2E.dayIn(new Date()) });
          return route.continue();
        } catch { /* refused below */ }
      }
      return route.abort('blockedbyclient');
    });
    const page = await ctx.newPage();
    await page.goto(`${origin}${app === 'cis' ? '/admin/today' : '/'}`, { waitUntil: 'domcontentloaded' });
    return { page, base: W.BASE[app] };
  };
  const api = async (who, method, p, body, headers = {}) => {
    pages[who] = pages[who] || await open(who);
    return pages[who].page.evaluate(async ({ url, method, body, headers }) => {
      const res = await fetch(url, { method, credentials: 'same-origin', body: body === undefined ? undefined : JSON.stringify(body),
        headers: { Accept: 'application/json', ...(body === undefined ? {} : { 'Content-Type': 'application/json' }), ...headers } });
      const text = await res.text();
      let data = text;
      try { data = JSON.parse(text); } catch { /* not JSON */ }
      return { status: res.status, data };
    }, { url: `${pages[who].base}${p}`, method, body, headers });
  };
  return { api, close: async () => { if (browser) await browser.close().catch(() => {}); } };
}

async function main(argv = process.argv.slice(2)) {
  const opts = W.parseArgs(argv);
  const pins = W.newPins();
  const { api, close } = await browserApi(opts, pins);
  let result;
  try {
    result = await new Walk(opts, { api, pins }).runStep();
  } finally {
    await close();
  }
  const { report, code } = result;
  const file = path.resolve(opts.out || path.join(WORK, `${report.at.replace(/[:.]/g, '-')}-${opts.step}.json`));
  fs.mkdirSync(path.dirname(file), { recursive: true, mode: 0o700 });
  fs.writeFileSync(file, `${JSON.stringify(report, null, 2)}\n`);
  console.log(`${report.verdict} ${report.issue} ${report.step}${report.run ? '' : ' (dry run)'}: ${report.checks.filter((c) => c.ok).length}/${report.checks.length} checks passed`);
  console.log(`evidence: ${path.relative(process.cwd(), file)}`);
  return code;
}

if (require.main === module) {
  main().then((rc) => { process.exitCode = rc; }).catch((e) => {
    const usage = /\nusage: /.test(e.message || '');
    console.error(usage ? e.message : E2E.redact(e.message || e));
    process.exitCode = W.EXIT.ERROR;
  });
}

module.exports = { Walk };
