# ADR 0026: Agency Q&A assistant v1

- **Status:** **Accepted** 28/12/2026 (S326, tech lead: build the design's slice 1 on Dev, switched off by default).
- **Origin:** design [agency-qa-assistant-v1-design.md](../research/agency-qa-assistant-v1-design.md) (AA-704). The design
  holds the tool table, the settings, the red-team cases and the slice plan; this ADR holds what binds more than one
  repo and what the build changed.
- **Scope:** AA-Partner (API, web panel), the CIS admin card, the UI kit notice variant and this repo's guides (the
  assistant's source text).
- **Builds on, unchanged:** ADR 0008a §5 (the CRM has its own AI gateway and ledger and never writes `shared.*`),
  ADR 0009 (gateway v2), ADR 0016 (UI kit), ADR 0017 (migration classes), ADR 0019 (tenants only).

## Context

Agency members ask two kinds of question: how something works, and what the state of their own work is. The answers
exist, spread over two runbooks, the in-app help and some ten pages. A chat panel can find them, but it sits next to
another agency's data, money and high-risk travel advice, and it costs money per question.

## Decision

1. **It runs in the CRM API, on the CRM gateway.** One new stage `crm_assistant`, on a copy of the route that reply
   drafts run on when the migration applies. Every call is a `crm.llm_call` row; the turn id is its `job_id`.
2. **The model proposes, code disposes.** Two calls per question. Call 1 sees the question and the page only and names
   tools from a closed list of ten reads. Call 2 writes the answer from fenced tool results and retrieved guide text. No
   tool runs after call 2. Tool names, arguments, topics, refusal codes, citations and link keys are checked against
   closed sets; links are built by code; web addresses, e-mail addresses and Markdown links are taken out of the text.
3. **It reads as the person, and never writes.** The agency web's server runs the tools through the allow-lists the
   pages use, with the person's own session. No tool takes a free id: a record is only "the one on this page". The CRM
   API never holds a Content studio token. Results are projected to codes, numbers and dates; free text people wrote is
   left out.
4. **An answer can be asked for once**, only by the member and agency that opened the turn, and only with results of
   the tools the turn's own plan named. The database holds the "once" (`planned -> answering` in a guarded row).
5. **Caps come before spend.** Member day cap, then the platform month cap (10 USD to start). The month cap reserves an
   amount per running call under a row lock, so questions at the same time cannot pass it together. The agency's own AI
   budget, AI switch and rate cap apply as to every CRM call.
6. **Questions and answers are stored sealed**, with personal details already replaced by placeholders, for 90 days
   (setting). They are never in a log line and never in the ledger.
7. **Knowledge is the reviewed guide text of this repo**, copied into AA-Partner at build time (no fetch at run time) and
   searched in memory at no cost. Sources: `crm-runbook`, `content-studio-runbook` (EN and VI), and the in-app help and
   What's new texts. See "The corpus" below.
8. **Off by default**, per platform and per agency (`crm.assistant.enabled`). Switching it on for a real agency waits for
   slices 2 and 3, the paid red-team run and the legal wording.

## The corpus

- **`docs/glossary.md` is left out**, against the design's first list. It defines engineering vocabulary (waves,
  atoms, medallion layers); an agency member would get wrong or internal words from it. The menu and status words an
  agency needs are in the runbooks and the help.
- **Every heading of the four guide pages is classified in the generator's configuration**: in, out, or in with only the
  named rows or paragraphs. A new or renamed heading that is not classified fails the generator, so staff text cannot
  slip in with a guide edit. The "Roles" and "When something looks wrong" tables keep their agency rows only.
- Addresses, the staff console, agency creation, Dev caveats and maintainer sources stay out. A list of forbidden words
  and the CRM's own personal data detectors run over the result in CI.
- **A guide edit here reaches the assistant only through an AA-Partner PR** that regenerates the copy. The CI job "Vendored
  CIS copies" of AA-Partner reports the drift.

## Consequences

- The two runbooks are now product text. Write their agency sections so that a paragraph is either for the agency or for
  staff, never both in one sentence.
- Differences from the design, made while building slice 1:
  - three migration files instead of one expand file: tables (expand), stage route (contract), settings with their
    readers in the code PR (contract), because ADR 0017 makes any config row a contract change;
  - when the page holds a trip, the trip's known names are replaced in both calls, not only in the second;
  - the month cap reserves for running calls instead of only reading the spend under a lock.
- The member day cap counts UTC days. One question uses two of the agency's AI calls per minute.
- Until the purge job of slice 3 ships, nothing deletes old turns. This is one more reason for decision 8.

## Alternatives rejected

- **In CIS.** Agency data in a CIS prompt breaks the "no grants in either direction" rule of ADR 0008a.
- **Tools inside the CRM API.** They would skip the checks of the HTTP routes and need a studio token the CRM must not
  hold.
- **Embeddings for the guides.** More cost and a new ledger role for a few hundred short texts; lexical search first,
  measured by the share of questions without an answer.

Refs: AA-704.
