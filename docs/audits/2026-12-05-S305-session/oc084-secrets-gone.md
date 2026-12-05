# OC-084 — retired test-tenant secrets are gone (S305, 05/12/2026)

Check (read-only, 05/12/2026 ~09:20 +07, Dev account, us-west-1):

```
aws secretsmanager list-secrets --include-planned-deletion --filters Key=name,Values=aa-cis/dev/e2e-tenant --query 'SecretList[].Name'
```

Result: an empty list. None of the four secrets under `aa-cis/dev/e2e-tenant/` exists any more, not even as
scheduled for deletion. Their recovery window ended on 04/12/2026 17:26 +07; at 17:35 that day AWS still returned them
with a DeletedDate, so the purge lands some hours after the window (S304 note).

The register rows were already set to `deleted` in S304 (`docs/security/secrets-register.yaml`).
