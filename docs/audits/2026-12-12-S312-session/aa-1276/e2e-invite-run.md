# AA-1276 slice 2 — Dev E2E invite run (S312, 12/12/2026)

Run: AA-Partner e2e-dev.yml invite=true, run 48969867725 (conclusion success), main 0c8bf062 (#547 f7fd4061, #552 cafa307b, #553 0c8bf062).

```
{"event":"crm_e2e_invite_first_password","path":"chosen"}
{"event":"crm_e2e_invite_leftover_removed","members":1}
{"event":"crm_e2e_invite_to_active","seconds":11}
{"event":"crm_e2e_password_reset","outcome":"signed_in"}
  ✓   9 tests/invite.spec.ts:104:7 › CRM-11 invite -> active on Dev › an invited assistant is active in under five minutes (48.1s)
  2 skipped
  16 passed (9.5m)
  2 passed (35.3s)
```

CRM: /crm/health/ready schema crm-106; web /auth/forgot 200.
