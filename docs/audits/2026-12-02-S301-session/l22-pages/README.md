# S301 lane l22-pages: website legal pages (sheet row #2)

AA-Website branch `feat/legal-pages`: `/privacy`, `/terms`, `/cookies`, `/security` on partners.lumiguides.it.com,
entity line "Operated by Adventure Asia (legal entity being confirmed)", privacy / terms / cookies marked
"Draft – pending legal review", noindex kept.

Screenshots (local build under the production CSP, Playwright, compressed):

| File | Page |
|---|---|
| `privacy-desktop-light.png` | Privacy notice, 1440 px, light |
| `cookies-desktop-light.png` | Cookie statement, 1440 px, light |
| `terms-phone-dark-reduced-motion.png` | Terms of use, 390 px, dark |
| `security-phone-dark-reduced-motion.png` | Security and data, 390 px, dark |

Facts behind the privacy text (read-only, 02/12/2026): the site's CloudFront distribution has standard logging off,
no log delivery source, no real-time log config, no function and no web ACL; responses carry no `Set-Cookie`.
Live proof after the deploy: the AA-Website Deploy run summary ("legal pages checked") and the orchestrator's curl.
