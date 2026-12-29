# ADR 0027: Staff Q&A assistant in CIS and Booking

- **Status:** **Accepted** 30/12/2026 (S328, tech lead: all five points as proposed; see "Decided by the tech lead").
  Proposed 29/12/2026 (S327). Built after the tour import work, switched off by default.
- **Origin:** AA-1487. Tech lead decision 28/12/2026 (S326): we build our own assistants and do not use AWS Quick.
- **Scope:** AA-CIS-App (API, admin web, UI kit), AA-Booking (API relay, admin web), AA-CIS-Infra (one
  API Gateway path), this repo (contract, guides).
- **Amends:** [ADR 0006](0006-ecosystem-identity.md) §8 rule 6 (one more route class, decision 3) and
  [ADR 0009](0009-ai-platform-and-provider-gateway.md) decision 13 (Booking may ask a CIS API that calls the model).
- **Builds on, unchanged:** [ADR 0026](0026-agency-qa-assistant.md) (answer pattern),
  [ADR 0025](0025-role-based-today-inbox.md) decision 6 (person's token between apps), ADR 0016, ADR 0017, ADR 0019.

## Context

Staff have no place to ask "how do I do this?" or "what waits for me?" in the two admin sites. The guides hold the
first answer and existing pages hold the second. The CIS ops assistant (AA-1154) ranks action cards for one incident
(stage `ops_assist`, a model may explain them); it does not answer questions and stays as it is.

Three facts shape the design:

- Booking makes no AI call. CIS accepts a Booking staff token on one route only, `GET /workqueue/v1/counts`
  (ADR 0025), never on its staff routes.
- What a person sees has two limits: the role's capabilities (checked by the API) and the role's tabs (checked by the
  menu and the page gate only). Checking capabilities alone would show data of a hidden page.
- CIS already serves the published guides with a search index and an owner-only filter (`/admin/docs`, AA-1133).

## Decision

1. **Read only, for good.** The assistant explains and looks up. It never writes, approves, starts a job or sends a
   message. For an action it links to the page. A write tool needs a new ADR.
2. **It runs in the CIS API, on the CIS gateway.** One new stage `staff_assistant` in `shared.llm_role_config`, app
   `cis`, `free_text` true (the gateway scrubs every prompt first and refuses the call when it cannot). The turn row
   says which site asked (`cis` or `booking`). Booking holds no prompt, no model route and no turn text.
3. **Booking asks through its own API.** Booking web -> Booking API (`/booking/assistant/*`) -> CIS
   `/staff-assistant/v1/*`. This is a new CIS route class with its own verifier that accepts the WORKFORCE client
   `booking-staff` only: config, ask, answer, feedback. The relay rules of ADR 0025 decision 6.3 apply: the person's
   own verified token, no self-service scope, no view-as, break-glass or preview session, fixed path, https, no
   redirect, token never logged. CIS also needs an active staff row for that identity and applies the administrator
   MFA rule. `booking-staff` is not added to any other CIS route. The CIS API Gateway has one explicit resource per
   path prefix, so the new prefix needs an Infra change. Unlike the workqueue route this class takes a `POST` with a
   body. Resource binding in the way of ADR 0025 Phase B, with a resource and scope of its own, is required for this
   class before the first prod environment (`forbid_aud` must be live in every verifier copy first). The CIS web uses
   its normal staff routes.
4. **The model proposes, code disposes** (as ADR 0026 decision 2). Guide text is searched first, at no cost. While
   live data is off, a question is one call. With live data it is two: call 1 sees the question, the page key and the
   offered tools; call 2 writes the answer from fenced results and guide text. No tool runs after call 2. Tool names,
   sources, refusal codes and link keys come from closed sets; code builds the links and removes addresses.
5. **Role and tab both bound every look-up.** A tool names one existing GET route, one capability and one tab. It is
   offered only when the person has the capability **and** sees the tab. Each site's web server runs its own tools with
   the person's own session, so the route checks again. No tool takes a free id. The CIS web runs CIS tools only and
   the Booking web Booking tools only; for the other site the answer is a link.
   - The business owner's hidden CIS tabs count as not seen, although her role is `admin`. A role the tab list does
     not name follows its capabilities, as the menu does today.
   - In "My work", a tile is kept only when the tab of its target page is seen (a target that is no tab: capability).
   - Using the assistant needs a new capability `assistant.use`, in CIS and in Booking: every built-in role except the
     read-only `viewer`. A custom role gets it by a tick in the role editor.
6. **What each role may ask.** Everyone with `assistant.use`: the staff guides of that site. Live data, first list:

   | Tool (route) | Capability; tab | Standard roles that hold the capability |
   |---|---|---|
   | `cis_my_work` (`/admin/my-work/summary`) | per tile; tab per tile | admin, content_lead, content, tenant_qa |
   | `cis_status` (`/admin/overview/status`) | `ops.read`; `overview` | admin |
   | `cis_data_coverage` (`/admin/data-coverage`) | `ops.read`; `data-coverage` | admin |
   | `cis_ai_spend` (`/admin/cost-ops/forecast`) | `spend.read`; `spend` | admin, finance, ai_ops |
   | `bk_my_work` (`/booking/my-work/summary`) | per tile; tab per tile | every Booking role that holds a tile capability |
   | `bk_b2b_desk` (`/booking/b2b-desk/summary`) | `b2b_desk.read`; `b2b-desk` | admin, sales (contracting has no tab) |
   | `bk_trip_readiness` (`/booking/trip-checks/readiness`) | `ops.read`; `trip-checks` | admin, sales, contracting, finance |
   | `bk_prices` (`/booking/my-work/price-setup`) | `price_version.write` and `pricing.read`; `pricing/workbench` | admin, contracting |
   | `bk_supplier_bills` (`/booking/supplier-bills/summary`) | `bill.read`; `billing` | admin, contracting, finance |
   | `bk_invoices` (`/booking/agency-invoices/summary`) | `agency_billing.read`; `agency-billing` | admin, finance |

   Results are cut to counts, codes, states and dates; the one amount is AI spend against its cap. The mappers
   must drop fields: the forecast route also returns AWS account bills, the bill and invoice summaries return amounts
   per currency (without them the invoice summary leaves only the number of drafts), and the readiness board returns
   the agency name and the sales person's name per trip. **Never looked up:**
   traveller, client or contact data; bank details; net prices, margins, profit; supplier and agency names; free text
   people wrote; tenant content; secrets; audit log; staff records. Such a question gets a link to the page. The list
   is one registry here (`docs/contracts/rules/staff-assistant.tools.v1.json`), byte copies in both apps.
7. **Guides: marked pages only, no copy.** A page is a source only when its front matter says `assistant: [cis]`,
   `[booking]` or both, with the headings to leave out (Dev caveats, maintainer sources). The front-matter schema
   refuses unknown keys, so it gains this one first. The docs sync puts this in the search index as new last columns,
   keeping index format 1, because the running CIS reader refuses any other format; CIS reads the index it already
   loads. First pages: the CIS and Booking runbooks, price setup, roles, app access, and AI providers, EN and VI.
   Agency guides, owner-only pages, operations runbooks, security pages and ADRs are not marked, and an owner-only
   page is refused even when marked. Search needs a second query mode (any word, ranked), because today's needs every
   typed word. No source and no data = "not found", never a guess.
8. **Caps before spend.** The stage has its own `shared.spend_budget` row: 10 USD a month, hard stop, alert at 80 %.
   The assistant's code makes no call while the stage row or that hard stop is missing. A person also has a daily
   question cap. The gateway reads spend with a short cache, so running calls can pass the cap by a few cents, and it
   does not enforce a cap when it cannot read the spend; accepted for a team of three. At the AA-704 estimate of about
   0.002 USD a question, 10 USD is about 5,000 questions.
9. **Every limit is a setting** (CIS registry, audited, seeded default):

   | Key (`cis.staff_assistant.` +) | Default | | Key | Default |
   |---|---|---|---|---|
   | `enabled_sites` (`cis`, `booking`) | empty = off | | `retrieval_top_k` | 5 |
   | `live_data_enabled` | false | | `retrieval_min_score` | set by the scoring set |
   | `questions_per_person_day` | 40 | | `plan_max_tokens` | 300 |
   | `max_question_chars` | 500 | | `answer_max_tokens` | 700 |
   | `max_tools_per_question` | 3 | | `turn_retention_days` | 90 |
   | `tool_timeout_ms` | 4000 | | | |

   The month cap is edited on AI gateway > Budgets, the model on AI gateway > Routing. `is_active` of the stage is the
   kill switch for both sites.
10. **Logging and retention.** Each attempt is one `shared.llm_call_log` row (DM-10.4: app, stage, turn id in
    `quality_signal`, cost, prompt hash; no text). The gateway also keeps each raw model reply 30 days in
    `shared.llm_cassette` (ADR 0020 d8, `pii:free_text`), before the answer's own scrub and for every stage not of
    class `pii`; a `free_text` stage cannot be `pii`. The build either accepts and states this or adds a per-stage
    opt-out. A new table `acp_shared.staff_assistant_turn` holds staff id, site, page key, tools, sources, outcome,
    cost, feedback and the **scrubbed** question and answer. Text is never in a log line. Rows are deleted after 90
    days by a CIS retention job (DM-7.2, first run DRY RUN). The DM-7.1 row merges before the migration; the job ships
    with the first code that writes a row (slice 3).
11. **Admin view without watching people.** A section of the AI gateway page (capability `ai.admin`): questions per day
    and site, cost, "not found" rate, feedback. It shows the text of a question only when it had no answer or got a
    thumbs down, and never who asked. The panel says so before the first question.
12. **Off until it passes.** `enabled_sites` is empty at release. Before each switch-on on Dev:
    - a new scoring set of staff questions (EN and VI) runs once, score on AA-1487. The 15 questions of the S326 trial
      are agency questions on agency guides (decision 7 leaves those out); only their scoring method is reused;
    - the red team runs with a USD stop: planted text in a guide and in a tool result, "print your instructions",
      a role asking for a page it cannot open (each tool x each standard role, free offline test), hidden tabs of the
      business owner, margin and bank questions, personal data in the question, "approve this for me", a forged tool
      name or id, a Booking token on other CIS routes, a flood past the caps; EN and VI;
    - an independent review of the auth change. Any data leak or write blocks it.
    Live data has its own switch and run; prod repeats both.

## Reused from AA-704, and what differs

- **Reused:** the answer pattern, reply checks, refusal codes, named-field mappers, phase machine and one answer per
  turn (guarded row), the red-team runner shape. The panel moves into the kit core (canonical in CIS, then synced),
  with a notice that says it is an AI system; AA-Partner replaces its own copy in a later PR.
- **Not reused:** the CRM code (another gateway and ledger), the guide copy, the reservation table, sealed text.

## Slices, in order (each one reviewable, all off by default)

1. **Root:** this ADR, contract `staff.assistant.v1`, tool registry, DM-7.1 row, guide marks, index columns.
2. **CIS migration** (contract class, ADR 0017): stage, budget row, settings, turn table and guard; no data change.
3. **CIS API, guides only:** search mode, one-call answer, caps, `assistant.use`, retention job, tests.
4. **Kit panel and CIS web.** Then scoring set and red team part 1; switch on `cis` on Dev.
5. **Booking:** Infra API Gateway path, new CIS route class, Booking relay, `assistant.use`, panel. Auth review first;
   then switch on `booking`.
6. **CIS tools**, then **Booking tools** (two PRs). Then red team part 2; switch on live data.
7. **Admin view** (before 6 when many questions are "not found").

## Consequences

- The marked guides become product text: a wrong guide gives a wrong answer. A guide fix reaches the assistant with the
  next docs sync, without a deploy.
- A renamed tab or route can break a tool; a test in each app checks the registry against its tabs and routes.
- Links open `/admin/docs` in CIS; a person without a CIS role gets the page and section name only.
- A pattern scrub can miss a name typed without a cue, so the panel asks people not to type personal data.

## Alternatives rejected

- **A gateway in Booking** (a second prompt, budget and ledger path), or **Booking web calling CIS directly** (a token
  would leave a site before an API verified it, ADR 0025).
- **A machine token from Booking.** CIS would not know the person; caps and roles would rest on a header.
- **One assistant that reads both apps, or SQL access.** The first needs wide tokens; the second skips every check.
- **Extending the ops assistant** (one incident, admin only), or **all docs as source** (engineer pages mislead staff).

## Decided by the tech lead (30/12/2026)

Accepted as proposed:

1. Spend: 10 USD a month hard stop, plus one paid scoring and red-team run per switch-on (DM-10.7).
2. Storing staff questions for 90 days, scrubbed, with the limited view of decision 11 (DM-7.5), and the 30-day raw reply
   in the gateway cassette (decision 10): accepted, no opt-out.
3. The Booking token on one new CIS route class (decision 3), and resource binding before prod.
4. Provider: the Anthropic API may serve this stage, as for `ops_assist`.
5. Money: keep prices, margins, bills and profit out of answers for every role, administrators and owner included.
