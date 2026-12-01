# S300 Jira tidy-up — posted (01/12/2026, ~21:30 ICT)

Approved by the tech lead in the session (plan rev 2, `.tmp-session/S300/tracker/jira-plan.json`): post everything plus
one new ticket. Posted as the tech lead through REST + his API token (`tools/jira/post_comment.py` auth), script
`.tmp-session/S300/tracker/post_jira_s300.py`.

- Merged (content copied as a comment on the target first, then closed): PR-11 → PR-24, PR-12 → PR-25, PR-19 → PR-26
  (spec + design link copied; the competitor-scraping suggestion not copied).
- Closed with a one-line note: PR-1 (reporter: content team), PR-7, PR-10, PR-15, PR-16, PR-21, PR-28, PR-29 and PR-30
  (opened by the business owner 18/11), KAN-20 (English note), KAN-90.
- Epic comments (2-6 lines, @mention of the business owner): PR-22 (Reference prices shot only; the public-page shot was
  dropped because its map box was empty in the capture), PR-23, PR-24, PR-25, PR-26, PR-27 (the error-toast shot dropped:
  it shows the session test label), PR-31 (the price intake workbook attached as xlsx).
- New ticket PR-32 "Duyệt các quyết định trên trang tổng hợp" (Task, parent PR-20) with the decision page link.
- PR-20 last: the tidy-up note, the decision page link, "Việc cần chị: PR-32".
- Open PR issues after: 15 (was 26): PR-6, PR-9, PR-13, PR-14, PR-17, PR-18 kept; epics PR-20, PR-22…PR-27; PR-31; PR-32.
- KAN / CON business tickets: untouched (103).
