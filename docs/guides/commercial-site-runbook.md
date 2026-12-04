---
id: GUIDE-12-commercial-site
title: Commercial site runbook
description: What the Adventure Asia Partner commercial site shows to travel agencies, where its prices come from, how a text or price change goes live, what is checked after each change, and what to do when something looks wrong.
type: how-to
status: draft
owner: nghiep
audience: [owner, staff, engineer]
applies_to: [website]
last_reviewed: 2026-12-04
review_every_days: 90
related: [GUIDE-12, GUIDE-12-cis-admin]
---

# Commercial site runbook

Part of [app access and operations](app-access-and-operations.md). A Vietnamese version of this page is
[commercial-site-runbook.vi.md](commercial-site-runbook.vi.md).

## 1. What the site is

- **Address:** `https://partners.lumiguides.it.com` (a sub-domain of the Dev domain until the company domain is ready).
- **Audience:** travel agencies only (business to business). It presents one offer, **Adventure Asia Partner**, with
  three modules: Content Studio (the base plan), CRM (per seat) and TripPlanner (per site).
- **What it is not:** it opens no account, takes no payment and has no form. A demo request is an e-mail link to the
  company mailbox. Accounts, invitations and invoices stay in the apps (CIS, the agency apps, Booking).
- **Language and currency:** English only, prices in USD only.
- **Search engines:** hidden from Google (`noindex`) until the business owner names the contracting company and a lawyer
  has read the legal pages.
- **Pages:** the home page, a 404 page and four legal pages: `/privacy`, `/terms`, `/cookies`, `/security`. Privacy,
  terms and cookies say "Draft – pending legal review"; every page says "Operated by Adventure Asia (legal entity being
  confirmed)".
- **No data collected:** no cookie, no browser storage, no tracker, no third-party script or font.

## 2. Who does what

| Task | Who |
|---|---|
| Decide prices, plans, the founding offer and launch pricing | Business owner |
| Change a price or a commercial setting in the CIS admin (Plans and Settings) | Administrator (tech lead), with the business owner's decision |
| Copy the new values into the site and publish | Engineer (the agent), through a reviewed change of the site repository |
| Approve wording about legal matters (entity, privacy, terms) | Business owner, then the lawyer |

## 3. Prices on the site

- The source of every price is the CIS admin: **Plans & add-ons** and the commercial settings (founding-offer plans,
  combo products, plan fees mode).
- The site holds a reviewed copy of those values in one file (`content/pricing.json` in the site repository). The page
  never contains a number of its own; the build writes every price from that file.
- **Launch pricing (02/12/2026):** while the CIS setting "Plan fees: charged or reference only" is `reference_only`,
  the site shows the list as **reference prices** and says plan fees are **free at launch**. The numbers stay the same.
  When the setting changes, the copy of the setting in the site file changes in the same release.
- A price change on the site therefore takes two steps: change it in the CIS admin, then ask the engineer to publish
  the site. The site build refuses an unknown plan, a wrong price or a currency other than USD.

## 4. How a change goes live

1. The engineer edits the page text or the price file in the site repository and opens a pull request.
2. Automatic checks run: the build, the site rules (English only, `noindex`, USD only, no forbidden claim, the four
   legal links in every footer, a valid `security.txt`), HTML validation and a headless browser check under the real
   security policy.
3. After the merge, the **Deploy** workflow builds the site, uploads it to the private storage behind the CDN and
   clears the CDN cache. The new version is live within a few minutes.

## 5. Checks after a change

- Open `https://partners.lumiguides.it.com` and the four legal pages: each loads, light and dark both readable.
- The prices and the "reference prices / free at launch" wording match the CIS admin.
- The page is still hidden from search engines (`noindex`).
- The demo button opens an e-mail to the company mailbox.

## 6. What the site must never claim

Until it is true and approved: a certification or compliance label, an uptime or support promise (SLA), penetration
tests, customer logos, testimonials or customer counts, and features that have not shipped (agency booking through
AA, open API or embed, self sign-up, online payment).

## 7. When something looks wrong

| You see | Do |
|---|---|
| The site does not load | Tell the engineer: they check the CDN and the last Deploy run; the previous version can be published again from the repository. |
| A price differs from the CIS admin | The site copy is behind: ask the engineer to publish the current values. The CIS admin is right. |
| A wrong or risky sentence (a claim, a legal promise) | Ask the engineer to remove it in a new release; legal wording waits for the business owner and the lawyer. |
| An agency asks to sign up on the site | There is no sign-up: Adventure Asia staff create the agency in the CIS admin and send the invitation. |

## 8. What comes next

A CRM inquiry form (after the lawyer approves the privacy notice), a pricing page with a calculator that reads the CIS
plans directly, product pages, and the official company domain with search indexing.
