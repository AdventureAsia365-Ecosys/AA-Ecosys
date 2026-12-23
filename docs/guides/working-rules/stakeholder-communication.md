---
id: GUIDE-15-stakeholders
title: Working rules - stakeholder communication
description: The canonical English rules for writing to people outside the technical team - progress posts for the business owner, decision requests to the tech lead, business questions and vendor messages.
type: reference
status: draft
owner: nghiep
audience: [engineer, devops, cto, pm, agent]
applies_to: [ecosystem]
last_reviewed: 2026-12-10
review_every_days: 90
related: [GUIDE-15, GUIDE-15-sessions, GUIDE-15-planning, CAT-01, GUIDE-04, AA-1104]
lang: en
---

# Working rules - stakeholder communication

A message to someone outside the technical team goes straight to a person who decides. That is why every rule below
puts a review before the send. This page holds the **rules**. The procedures, with the formats, mentions and upload
steps, are the skills [`skill/aa-jira-update/SKILL.md`](../../../skill/aa-jira-update/SKILL.md) (Jira) and
[`skill/ai-nghiep/SKILL.md`](../../../skill/ai-nghiep/SKILL.md) with its voice guide (other channels). If a skill and
this page disagree, the stricter rule applies until one PR fixes both.

## Who reads what

| Reader | Channel | What they get |
|---|---|---|
| Business owner | Jira: one epic per app, features as stories updated every session, one weekly platform report | Product progress: what shipped and where to see it |
| Business owner, for a decision | The business-owner agenda the tech lead takes to the weekly meeting, with a report page or neutral question form when needed (never a Jira question) | Options, a recommendation, the default the system uses meanwhile |
| Tech lead, for a decision | One weekly decision page, at most 10 human-class choices | What he will see, the monthly cost, how to undo, the proposed answer |
| Vendors and resellers | Chat, under the tech lead's name | The situation, the need, numbered questions |

## Progress for the business owner

1. **Draft, approve, then post.** Every Jira comment, comment edit and status change is drafted, shown to the tech
   lead word for word, and posted only after an explicit "post". "Do not post yet, post when it is done" means wait
   for the work, not skip the approval.
2. **Agents never create Jira issues or change their status** to report progress. A new request goes under the right
   app epic only when the tech lead asks for it.
3. **Report only what shipped.** No "noted, will do". Say "it works" only for a channel tested live end to end, with
   a screenshot; otherwise say what is in the system and what was not tested, and why.
4. **Plain Vietnamese, short sentences, under the tech lead's name.** No agent names, table or function names, Linear
   keys or internal decision codes. Describe the feature and where to see it; no "as promised", no filler politeness.
5. **Numbers come from this session**: a query, an endpoint or the session snapshot, each with its date and time.
6. **Product progress only.** Infrastructure and architecture choices are the tech lead's call and are not posted as
   questions to the business owner. Internal cost detail and errors already fixed stay out unless the tech lead
   wants them.
7. **Batch the drafts, daily plus weekly.** Jira is updated every session: all drafts of a session are shown once,
   together, at the session close, before the logs are written ([session rules](sessions.md#session-close)). On
   Friday the same round adds one weekly summary report. Only the weekly report mentions the business owner; the
   per-session comments mention no one, and a feature issue gets at most three or four comments. A page made for the business owner goes into the draft of
   the issue it belongs to, not loose in a chat.
8. **Material for a decision is one report page** with tables, Dev numbers marked as unstable, long-term advice
   first (W6).
9. **No questions in a progress comment, no research as progress.** A progress comment reports what was built and
   tested; open choices (a price, a margin) keep the system default, and a real question goes on the business-owner
   agenda, never into Jira. Research, advisories and
   planned directions are not posted until something is built and shipped.
10. **Post on the app's epic.** Progress goes on the matching app epic of the reports project, never on a content or
    marketing board ticket, even when that ticket first raised the topic; if no epic fits, ask first. The platform
    report is one per calendar week, not one per session.

## Business and legal questions

- First ask whether a change to the system removes the question. Only a question that truly needs the business
  owner goes to them: price, fee, contract, legal counsel.
- It goes on the waiting list, not on Jira. On Friday the agent generates the business-owner agenda from that list:
  the top five items, each with the default the system uses meanwhile. The tech lead takes it to the weekly meeting
  and the answers come back into the issues ([session rules](sessions.md#business-owner-agenda)).
- Write it as a calm proposal: the options side by side, a recommendation, no deadline pressure, no default
  assumption that a lawyer is needed. The technical part of the work continues meanwhile.
- A question page is a neutral survey form grouped by domain, each question tied to the part of the spec it serves,
  with clear choices.
- For a vendor or reseller choice, show every option on the same terms (time, cost, fees, deposit, commitments,
  whether a new contract is needed). With a contract already signed, give the best technical option without pushing
  for a new contract or more cost. Keep a recommendation once given.

### Agenda items open now

The open items for the next weekly meeting, at most five, each with the default the system uses meanwhile. When an
answer comes back, the item leaves this table and its page and setting are updated in the same pull request.

| # | Question for the business owner | Default meanwhile | Page |
|---|---|---|---|
| 1 | Who holds the AA duty phone outside working hours? | Weekly rotation between the content + B2B staff member and the business owner; the tech lead only for platform incidents | [Pilot service model](../../ops/go-live/pilot-service-model.md#the-247-escalation-chain) |
| 2 | Are the complaint answer times right for luxury trips? | Urgent: acknowledge in 30 minutes, a plan in 2 hours; standard: 1 business day, answer in 5; money claim: decided in 10 business days | [Pilot service model](../../ops/go-live/pilot-service-model.md#classes-and-answer-times) |
| 3 | Up to what amount may AA pay goodwill when AA itself caused a problem, and who decides? | 0 USD delegated: the business owner approves every goodwill payment; a DMC-caused cost is claimed from the DMC and passed on | [Pilot service model](../../ops/go-live/pilot-service-model.md#who-pays) |
| 4 | Which monthly fixed costs (people, tools, accountant) and target margin should the break-even use? | Placeholders on the page; the margin is the approved agency pricing rule | [Pilot cash flow](../../ops/go-live/pilot-cash-flow.md#break-even) |
| 5 | How large a cash float does AA keep for DMC deposits due before the agency pays? | No float set; each booking's DMC deposit is paid from AA's account when due | [Pilot cash flow](../../ops/go-live/pilot-cash-flow.md#the-cash-gap) |

## Decisions asked of the tech lead

- Never a bare question: plain-words context plus the proposed answer. Act on the proposal and report it so the tech
  lead can overrule it (W1); an open question is not a reason to stop.
- Only human-class choices are asked: new spend, prod, legal, real data or real money, irreversible steps, and
  changes to the agent's own guards. A choice that is reversible on Dev is made and reported in the session log.
- Human-class choices go on one weekly decision page, made on Friday, at most 10 choices
  ([session rules](sessions.md#weekly-decision-page)). Each card says what the tech lead will see, the monthly cost
  and how to undo it; "explain first" keeps the card open and the work undone. An urgent item may get its own page.
- Each answer is a click and the approval is saved. The page works on a phone, and a bulk action asks for a second click in the page itself (the page frame blocks browser
  confirmation dialogs).

## Vendors and resellers

- Plain everyday chat, short sentences, numbered questions, under the tech lead's name. Refer to the business owner
  as "our management" (in a Vietnamese chat, "sếp mình"), never by name or title.
- Paste only what may leave the company: no account IDs, internal cost figures, issue keys or links to internal
  pages. Summarise such pages in words.

## Related

- [Session rules](sessions.md) and [planning and issue rules](planning-and-issues.md)
- [CEO guide](../ceo.md), the business owner's own entry point
- [Release-note template](../../templates/release-note.md), its Jira draft part
