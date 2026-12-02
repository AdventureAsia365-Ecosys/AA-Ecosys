# S301 lane l1222 — AA-1222 (CRM: add a relationship, branded 429 page)

Tác nhân: Claude Code (subagent lane l1222).

## Edge 429 page (AA-CIS-Infra)

`edge-429-{1440,390}-{light,dark}.png`: the page WAF rule `CloudFrontViewerRateLimit` will answer, rendered by
`terraform console` from `modules/waf/rate_limited_page.html.tftpl` + `.css` (1,724 bytes), served locally with
status 429 and the exact CSP the module builds (`style-src 'sha256-<base64sha256 of the style>'`). Chrome applied
the style (body background light `rgb(248, 246, 242)`, dark `rgb(15, 20, 27)`) and logged no CSP violation; the
only console line is the expected "status of 429". Not yet live: needs the Infra PR merged and a Terraform Apply.

## Relationship search (AA-Partner)

No screenshot yet: the fix needs a Dev deploy of the CRM web. The Dev E2E `e2e/tests/client-relation.spec.ts`
(run by `e2e-dev.yml`) saves `client-relation-01..04-*.png` in its run artifact: no match, picked, added,
duplicate refused.
