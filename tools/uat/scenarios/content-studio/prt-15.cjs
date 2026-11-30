// Dry-run scenario PRT-15 (S300, UI observation O2): the Content studio VIEWER on AA prices, read only. AA prices
// (AA-Partner web app/(studio)/portal/aa-prices, AA-1189 D1) is for the owner and editors; the studio route handler
// answers a viewer {kind: "no_access"} without asking the CRM API, and the page tells the viewer to ask the owner.
// Given: the studio viewer of the rehearsal agency (lib/signin.cjs studio-viewer, role checked as viewer at sign-in).
// When: they open AA prices. Then: the page heading renders with the "ask your owner" line and no price table; nothing
// is written. $0.
const { HOSTS, step, ro, check } = require('../../lib/dryrun-page.cjs');

module.exports = ro({
  id: 'PRT-15',
  app: 'content-studio',
  identity: 'studio-viewer',
  title: 'AA prices: a viewer is told to ask the owner',
  titleVi: 'Giá AA: người xem được nhắn hỏi chủ đại lý',
  baseURL: HOSTS.partner,
  steps: [
    step('A viewer opens AA prices for the agency. The prices are for the owner and editors only.',
      'Người xem mở trang Giá AA của đại lý. Giá chỉ dành cho chủ đại lý và biên tập viên.',
      async (page, h) => {
        await check(page, h, '/portal/aa-prices', { heading: 'AA prices for your agency' });
      }),
    step('The page asks the viewer to get access from the owner, and shows no price. This is the end of the scenario.',
      'Trang nhắn người xem xin quyền từ chủ đại lý và không hiện giá nào. Kết thúc kịch bản.',
      async (page, h) => {
        await h.expect(page.getByTestId('studio-prices-no-access')).toBeVisible({ timeout: 30_000 });
        await h.expect(page.getByTestId('studio-prices-toolbar')).toHaveCount(0);
      }),
  ],
});
