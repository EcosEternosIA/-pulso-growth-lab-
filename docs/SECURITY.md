# Security, privacy, reliability and audit boundaries

**Status:** exploratory localhost prototype. Not suitable for real financial data or untrusted public access.

### Implemented

- HTTP server refuses non-loopback host configuration; local use only.
- `X-Content-Type-Options`, clickjacking and basic same-origin CSP headers.
- Static serving resolves paths and restricts access to the public content root.
- CSV parsing validates required columns, numeric constraints, a descending funnel, allowed markets/variants, and size/row limits.
- Uploaded CSV saved in `runtime/` separately from synthetic fixtures; directory gitignored.
- Local `audit.jsonl` logs only action names and limited metadata, not complete prompts, IPs or access tokens.
- Optional write token supported for localhost requests, if `PULSO_ADMIN_TOKEN` is set.
- Optional provider integration uses environment variables. Default behavior makes no outbound API requests.
- Slack manual endpoint disabled unless explicit environment flags and a webhook exist.
- Never automatically changes media budgets or publishes creatives.
- Explicit confirmation required before any optional alert delivery; basic daily deduplication.
- Demo landing interactions never modify the synthetic paid-media dataset.

### Not implemented (required for production)

- HTTPS termination, real authentication / SSO, tenant isolation, RBAC, role audits, SCIM or token rotation.
- Managed secrets, centralized encrypted database, secure backup/retention policy.
- Real job queue, rate limits, robust retries with jitter/dead-lettering, webhook signature validation.
- Data residency reviews, consent handling, financial-ad regulatory counsel, PII filtering and legal approval.
- Independent accessibility audit / pen test / SOC 2 certification.

### Threat examples and mitigation path

| Threat | Demo control | Production requirement |
| --- | --- | --- |
| Accidental publication of customer campaign data | Repo contains synthetic fixtures only; imported CSV ignored by git | DLP, scopes, anonymization and encrypted storage |
| Token leakage | Optional keys read from environment | Managed secrets, rotation and redacted logs |
| Crafted file injection | CSV validation, max request size, no dynamic code execution | Antivirus/malware scanning, richer parser hardening |
| Unauthorized modifications | Localhost binding and optional admin token | OIDC, RBAC, audit review, approvals |
| Misleading statistical claims | Synthetic provenance and limitations surfaced in UI/docs | Randomization logs, attribution verification and governance |
| Alert floods | Manual sending and basic daily key | Retry-safe queue, backoff, per-owner rate limits |

### Licensing / brands

PULSO and ORBE visuals are original illustrative concepts; they do not claim official relationship with any financial institution. Do not rebrand existing providers or insert unsupported real client claims.
