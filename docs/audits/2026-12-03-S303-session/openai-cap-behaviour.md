# What the gateway does when the OpenAI direct monthly cap is reached (S303, 03/12/2026)

Question from the tech lead: when the openai-direct cap (10 USD a month, hard stop on Dev) is used up, do the calls
move to Bedrock on the LLM serving account?

## Live configuration read (03/12, 06:5x ICT)

- The catalog holds two entries for GPT-6 Luna: `gpt-6-luna` (Bedrock: LLM serving account first, fallback account
  second) and `gpt-6-luna-openai` (the OpenAI API "twin", one deployment on openai-direct only).
- Pipeline judge and validate stages (t2/t10/s1 judge, a3 validate, writing_memory) use `gpt-6-luna` or
  `gpt-5.6-luna` first; the OpenAI twin is the last rung of their fallback chain.
- The month-to-date openai-direct spend (3.91 USD of 10) comes from the AA-1169 W5 experiment jobs, which pin the
  twin `gpt-6-luna-openai` on purpose (tech lead S303: keep experiments on the direct API and watch the cap).

## Drill (gateway code, real providers, no setting changed)

Script `.tmp-session/S303/openai_cap_drill.py` (session scratch), run in the CIS api container: the budget read for
openai-direct alone is replaced by a reached budget (10.01 of 10.00 USD, hard stop) inside that process.

| Call | Result |
|---|---|
| model pinned to `gpt-6-luna-openai` | refused, `ConnectionBudgetExceeded` ("every usable connection reached its monthly budget (openai-direct: $10.01 of $10.00)"); nothing sent |
| model `gpt-6-luna` | answered by Bedrock on the LLM serving account, 0.000006 USD (ledger stage `adhoc_s303_capdrill`) |

## Conclusion

- Pipeline stages: unaffected by the OpenAI cap (Bedrock first).
- Experiment jobs pinned to the OpenAI twin: they stop (`stopped_budget`) at the cap and do not move to Bedrock,
  because the twin is a different model key. Kept as is by the tech lead's decision; the agent reports the
  openai-direct month-to-date spend before every paid run. The gateway also raises its own alert at 80 % (8 USD).
