// Shared steps of the pilot rehearsal publish scenarios REH-04b-wordpress and REH-04b-facebook (AA-1086; root
// docs/ops/runbooks/pilot-rehearsal.md step 4b): connect the test channel when the agency has no connection yet (the
// test site / test Page credentials from Secrets Manager, typed into the masked form, never printed), publish the
// piece, take it down, publish it again, and check that one post only is live. Not a scenario (leading underscore).
// The studio takes a pasted WordPress Application Password and a pasted Facebook Page token (no OAuth window), so
// both channels run without a third-party login on camera.
// Precondition: the piece is not held for a final check. Since AA-1088 a held piece answers 409
// content_needs_final_check and the owner is offered "Publish anyway"; the rehearsal never takes that path (runbook
// step 4: the tech lead releases the held piece in CIS Tenant content QA > Compliance first). A 409 stops the take with
// that reason, and no second publish is sent.
// Writes, each capped by limitWrites and allowed for its own method only: the connection save and test (POST, once
// each), two publishes (POST) and one unpublish (DELETE).
'use strict';
const { step, check } = require('../../lib/dryrun-page.cjs');
const { studioCall, limitWrites, AI_MARK } = require('../../lib/uat-page.cjs');
const R = require('./_rehearsal.cjs');

const CH = {
  wordpress: {
    channel: 'blog', label: 'WordPress', heading: 'Connect WordPress', piece: 'blog', summary: 'publish-wp-summary', status: `${R.T}/integrations/wordpress`,
    save: 'wpSave', test: 'wpTest', disconnect: 'wpDisconnect', disconnectLabel: 'Disconnect WordPress', connected: 'Connected — WordPress verified successfully.',
    fields: (c) => [['e.g. https://yourblog.com', c.site_url], ['e.g. your WordPress username', c.app_user],
      ['xxxx xxxx xxxx xxxx xxxx xxxx', c.app_password]],
    // The live post's byline usually names the WordPress user (app_user): blurred on the post page too.
    // The Facebook card shares the page: its summary names the test Page owner's Page id, blurred here too (S279: a
    // WordPress take showed it in clear once the Page connection existed).
    mask: ['input[placeholder="e.g. your WordPress username"]', 'input[type="password"]', '.byline', '.author', '.entry-meta',
      '.posted-by', '.wp-block-post-author', '.wp-block-post-author-name', 'a[rel="author"]', '[data-testid="publish-fb-summary"]'],
    connectedMask: [],
    // The byline selectors of common themes; checked on the live post (any that is on screen must be blurred).
    bylineMask: ['.byline', '.author', '.posted-by', '.wp-block-post-author', '.wp-block-post-author-name', 'a[rel="author"]'],
  },
  facebook: {
    channel: 'facebook', label: 'Facebook', heading: 'Connect Facebook Page', piece: 'facebook', summary: 'publish-fb-summary', status: `${R.T}/integrations/facebook`,
    save: 'fbSave', test: 'fbTest', disconnect: 'fbDisconnect', disconnectLabel: 'Disconnect Facebook', connected: 'Connected — Facebook Page verified successfully.',
    fields: (c) => [['e.g. 104123456789012', c.page_id], ['e.g. EAAB…', c.page_access_token]],
    // The Page id is the test Page owner's own Page: blurred in the form, the summary card and the post links.
    mask: ['input[inputmode="numeric"]', 'input[type="password"]', '[data-testid="publish-fb-summary"]'],
    // On screen when the agency is already connected: must be blurred.
    connectedMask: ['[data-testid="publish-fb-summary"]'],
  },
};

/** The writes a publish scenario of `name` may make (allowWrites sources). */
function allowFor(name) {
  const c = CH[name];
  return R.allow(c.save, c.test, c.disconnect, 'publish', 'unpublish');
}

/** Publishing is a state and an action of a piece in My Content (AA-1338): the ready pieces with the channels open, and
 *  the published pieces. */
const READY = '/portal/content?view=ready-to-publish&channels=open';
const LIVE = '/portal/content?view=published';

/** The My Content row of a piece title that still offers `action` ('piece-publish' or 'piece-unpublish'). */
const pieceRow = (page, title, action) => page.locator('[data-testid="kit-datatable-row"]').filter({ hasText: title })
  .filter({ has: page.getByTestId(action) }).first();

function publishSteps(name, state) {
  const c = CH[name];
  const rowsOf = async (page) => (await R.publishLog(page)).filter((r) => r.piece_id === state.piece.piece_id && r.channel === c.channel);

  /** The piece's row of GET /v1/publish-log/pending ({ piece_id, title, channel }), or null. */
  async function pendingRow(page) {
    const d = await R.getJson(page, `${R.T}/publish-log/pending`, 'the pieces ready to publish');
    return (Array.isArray(d.data) ? d.data : []).find((p) => p.piece_id === state.piece.piece_id) || null;
  }

  async function publishOnce(page, h) {
    let row = null;
    for (const until = Date.now() + 30_000; !(row = await pendingRow(page)) && Date.now() < until;) await page.waitForTimeout(2_000);
    if (!row) throw new Error(`the ${c.label} piece is not ready to publish`);
    await check(page, h, READY, { heading: 'My Content' });
    const card = pieceRow(page, row.title, 'piece-publish');
    await h.expect(card).toBeVisible({ timeout: 30_000 });
    await h.scrollTo(card, 'center');
    await h.click(card.getByTestId('piece-publish'));
    // The confirm names the post and the channel (AA-1218); nothing is sent before it.
    const ask = page.getByTestId('publish-confirm');
    await h.expect(ask).toBeVisible({ timeout: 15_000 });
    const sent = page.waitForResponse((r) => R.isCall(r, R.PATHS.publish), { timeout: 120_000 });
    await h.click(ask.getByRole('button', { name: 'Publish now', exact: true }));
    const res = await sent;
    const body = await res.json().catch(() => ({}));
    if (res.status() === 409 && body && body.code === 'content_needs_final_check') {
      throw new Error(`the ${c.label} piece is held for a final check: the tech lead releases it first (runbook step 4, CIS `
        + 'Compliance release); the rehearsal never uses Publish anyway');
    }
    if (res.status() !== 200 || body.success !== true) throw new Error(`publishing to ${c.label} answered ${res.status()} (success ${body.success})`);
    // The row leaves the ready view as soon as the list reloads, so the evidence is the publish log row and the piece's
    // row in the published view, which stay.
    let live = null;
    for (const until = Date.now() + 30_000; !(live = (await rowsOf(page)).find((r) => r.status === 'published')) && Date.now() < until;) {
      await page.waitForTimeout(2_000);
    }
    if (!live) throw new Error(`the publish log has no live ${c.label} row for the piece`);
    await check(page, h, LIVE, { heading: 'My Content' });
    const listed = pieceRow(page, live.title, 'piece-unpublish');
    await h.expect(listed).toBeVisible({ timeout: 30_000 });
    await h.scrollTo(listed, 'center');
    return body;
  }

  /** WordPress only: the live post page carries the planner link and the AI mark on its <article>. */
  async function checkLivePost(page, h, url) {
    if (name !== 'wordpress') return;
    await h.goto(url);
    const html = await page.content();
    if (!AI_MARK.article.test(html)) throw new Error('the live post has no AI mark on its <article>');
    const a = page.locator(`a[href="${state.link}"]`).first();
    if (!(await a.count())) throw new Error('the live post has no link to the agency planner for the tour');
    const onScreen = [];
    for (const sel of c.bylineMask) if (await page.locator(sel).first().isVisible().catch(() => false)) onScreen.push(sel);
    if (onScreen.length) await h.assertMasked(onScreen);
    await h.scrollTo(a, 'center');
  }

  return [
    step(`My Content shows the pieces ready to go out and the agency's channels. The owner opens it for ${c.label}.`,
      `Nội dung của tôi hiện các bài sẵn sàng đăng và các kênh của đại lý. Chủ đại lý mở mục này cho ${c.label}.`,
      async (page, h) => {
        state.counts = await limitWrites(page, [
          { name: 'save', path: R.PATHS[c.save], method: 'POST', max: 1 }, { name: 'test', path: R.PATHS[c.test], method: 'POST', max: 1 },
          { name: 'publish', path: R.PATHS.publish, method: 'POST', max: 2 },
          { name: 'unpublish', path: R.PATHS.unpublish, method: R.methodOf('unpublish'), max: 1 },
          state.disconnectRule = { name: 'disconnect', path: R.PATHS[c.disconnect], method: 'DELETE', max: 0 },
        ]);
        await check(page, h, READY, { heading: 'My Content' });
        state.piece = await R.readyPiece(page, c.piece);
        if (!state.piece) throw new Error(`no ready ${c.label} piece on the rehearsal agency (record the step 4 scenarios first)`);
        state.link = R.reh.plannerLink((await R.findTourX(page)).tour_id);
        if ((await rowsOf(page)).some((r) => r.status === 'published')) {
          throw new Error(`the piece is already live on ${c.label}: take it down first (REH-04b-takedown), then record again`);
        }
        if (name === 'wordpress' && !String(state.piece.content_text || '').includes(state.link)) {
          throw new Error('the article does not carry the planner link yet (record REH-04-edit first)');
        }
      }),
    step(`The agency connects its ${c.label}: the details are pasted once, then tested. They never show again.`,
      `Đại lý kết nối ${c.label}: dán thông tin một lần rồi kiểm tra. Thông tin này không bao giờ hiện lại.`,
      async (page, h) => {
        let st = await studioCall(page, 'GET', c.status);
        if (st.status !== 200) throw new Error(`reading the ${c.label} connection answered ${st.status}`);
        if (st.data && st.data.connected && st.data.last_verify_error) {
          // A stored connection that failed its last check (e.g. an expired token): it is removed (the Disconnect of the
          // integrations page, sent from this page: that page shows the Page id in clear, with no hook to blur it) and
          // connected again with the current details. Exactly one disconnect is let through.
          state.disconnectRule.max = 1;
          const res = await studioCall(page, 'DELETE', c.status);
          if (res.status >= 300) throw new Error(`disconnecting the stale ${c.label} connection answered ${res.status}`);
          state.reconnected = true;
          await check(page, h, READY, { heading: 'My Content' });
          st = await studioCall(page, 'GET', c.status);
          if (st.status !== 200 || (st.data && st.data.connected)) throw new Error(`the ${c.label} connection is still there after Disconnect`);
        }
        if (st.data && st.data.connected) {
          await h.expect(page.getByTestId(c.summary)).toBeVisible({ timeout: 30_000 });
          if (c.connectedMask.length) await h.assertMasked(c.connectedMask);
          await h.hover(page.getByTestId(c.summary));
          return;
        }
        const creds = R.reh.channelCreds(name);
        if (name === 'wordpress') {
          // The free test site expires after about two weeks and then answers HTML (runbook step 0.6).
          const wp = await page.context().request.get(`${creds.site_url.replace(/\/+$/, '')}/wp-json/`, { timeout: 20_000 });
          if (wp.status() !== 200 || !/json/.test(wp.headers()['content-type'] || '')) throw new Error('the WordPress test site does not answer JSON on /wp-json/ (expired?)');
        }
        for (const [ph, value] of c.fields(creds)) {
          const f = page.getByPlaceholder(ph, { exact: true }).first();
          await h.click(f);
          await f.fill(value);
        }
        // Only the form's own fields here: the byline selectors of the mask belong to the live post page (bylineMask).
        await h.assertMasked(c.mask.filter((m) => m.startsWith('input')));
        // Both channel cards have a Test & Connect button: click the first one after this channel's card heading.
        await h.click(page.getByText(c.heading, { exact: true }).first()
          .locator('xpath=following::button[normalize-space(.)="Test & Connect"][1]'));
        await h.expect(page.getByText(c.connected).or(page.getByTestId(c.summary)).first()).toBeVisible({ timeout: 60_000 });
      }, { writes: true }),
    step(`Publish sends the piece to ${c.label}. The post goes live with the text the agency approved.`,
      `Bấm Đăng bài để gửi bài lên ${c.label}. Bài lên trực tuyến với đúng nội dung đại lý đã duyệt.`,
      async (page, h) => {
        const body = await publishOnce(page, h);
        state.firstUrl = body.external_url;
        const live = (await rowsOf(page)).filter((r) => r.status === 'published');
        if (live.length !== 1) throw new Error(`${live.length} live ${c.label} posts for the piece after publishing`);
        if (state.firstUrl) await checkLivePost(page, h, state.firstUrl);
      }, { writes: true }),
    step('Unpublish takes the post down. The publish log keeps the record, and the piece is ready to publish again.',
      'Bấm Gỡ bài để gỡ bài khỏi kênh. Nhật ký đăng bài vẫn giữ lại, và bài sẵn sàng để đăng lại.',
      async (page, h) => {
        await check(page, h, LIVE, { heading: 'My Content' });
        const live = (await rowsOf(page)).find((r) => r.status === 'published');
        if (!live) throw new Error(`no live ${c.label} post of the piece to take down`);
        const row = pieceRow(page, live.title, 'piece-unpublish');
        await h.scrollTo(row, 'center');
        await h.click(row.getByTestId('piece-unpublish'));
        const removed = page.waitForResponse((r) => R.isCall(r, R.PATHS.unpublish, 'DELETE'), { timeout: 60_000 });
        await h.click(page.getByTestId('unpublish-confirm').getByRole('button', { name: 'Unpublish', exact: true }));
        const res = await removed;
        if (res.status() !== 200) throw new Error(`unpublishing answered ${res.status()}`);
        await h.expect(page.getByText(`Removed from ${c.label}.`).first()).toBeVisible({ timeout: 30_000 });
        const rows = await rowsOf(page);
        if (rows.some((r) => r.status === 'published')) throw new Error('the post is still live after Unpublish');
        if (!rows.some((r) => r.publish_id === live.publish_id && r.status === 'unpublished')) throw new Error('the publish log has no unpublished row');
      }, { writes: true }),
    step(`Publishing again puts one post back. ${c.label} never shows the same piece twice. This is the end of the scenario.`,
      `Đăng lại sẽ đưa đúng một bài trở lại. ${c.label} không bao giờ hiện cùng một bài hai lần. Kết thúc kịch bản.`,
      async (page, h) => {
        const body = await publishOnce(page, h);
        const rows = await rowsOf(page);
        const live = rows.filter((r) => r.status === 'published');
        if (live.length !== 1) throw new Error(`${live.length} live ${c.label} posts for the piece after publishing again`);
        if (!rows.some((r) => r.status === 'unpublished')) throw new Error('the first post is not recorded as unpublished');
        if (body.external_url) await checkLivePost(page, h, body.external_url);
        const n = state.counts;
        if (n.publish !== 2 || n.unpublish !== 1 || n.save > 1 || n.test > 1 || n.disconnect !== (state.reconnected ? 1 : 0)) {
          throw new Error(`unexpected write counts ${JSON.stringify(n)}`);
        }
      }, { writes: true }),
  ];
}

module.exports = { CH, READY, LIVE, allowFor, publishSteps, pieceRow };
