# Integrations: a deliberate distinction between connected and proposed

| System | Current level | Credential handling | Data impact |
| --- | --- | --- | --- |
| Local CSV (Meta/Google/LinkedIn-shaped generic export) | Working parser for the documented CSV schema | None | Reads/uploaded CSV as a separate **unverified** data source |
| Local REST API | Working on `127.0.0.1` | Optional `PULSO_ADMIN_TOKEN` for writes | Read and local JSONL audit |
| OpenAI Responses API | Optional adapter, **not connected by default** | `OPENAI_API_KEY` env | Sends fictional brief context on explicit user action |
| Slack webhook | Optional manual endpoint, **disabled by default** | `SLACK_WEBHOOK_URL` env and `ENABLE_SLACK_SEND=1` | Sends preview alert only on explicitly invoked endpoint |
| Meta Ads API | Roadmap only | Would require platform OAuth and role permissions | Nothing connected |
| Google Ads API | Roadmap only | Would require OAuth and developer token | Nothing connected |
| LinkedIn Ads API | Roadmap only | Would require approved app and OAuth scopes | Nothing connected |
| Salesforce / CRM | Roadmap only | Would require scoped connected app and consent | Nothing connected |
| n8n | Roadmap only | Would require dedicated worker / webhooks | Nothing connected |
| GitHub Actions | CI workflow provided | GitHub token supplied by the Actions runner | Runs local tests upon repository updates |

## Slack routing (prototype)

An alert is previewed only when rules detect meaningful CPA deterioration. A daily key composed from market, experiment and severity acts as a de-duplication mechanism **if explicitly sending**. Teamwide changes are designed as a shared-channel digest; time-critical anomalies should DM the accountable owner, but **the DM routing is a documented design proposal, not an implemented Slack user lookup**.

To allow **one explicit webhook call** from a locally trusted client:

```bash
export PULSO_ADMIN_TOKEN='replace-with-local-secret'
export SLACK_WEBHOOK_URL='https://hooks.slack.com/services/...'
export ENABLE_SLACK_SEND=1
```

Invoke `POST /api/alerts/send` with header `X-Admin-Token` and body `{"experiment_id":"EXP-103","market":"ALL"}`. The UI intentionally does not include a send button. No automatic scheduled sending occurs.

Do not place live keys in source files, prompts, issues, recorded demos or GitHub screenshots. Rotating keys, retries/backoff and OAuth renewal require a production integration layer.
