# PULSO — Creative Growth Intelligence

**A working Growth Design × Performance Marketing × AI Operations spec product.**

[Leer en español](README.es.md) · [Case study](docs/CASE_STUDY.md) · [Experiment framework](docs/EXPERIMENTATION.md) · [AI workflow](docs/AI_WORKFLOW.md) · [Architecture](docs/ARCHITECTURE.md) · [Brand system](docs/brand/IDENTIDAD.md)

![PULSO — Growth Intelligence dashboard](docs/screenshots/dashboard.png)

> **INDEPENDENT SPEC PROJECT · NOT A CLIENT CAMPAIGN.** ORBE Business is a **fictional brand**. Every ad impression, dollar of spend, customer, conversion and A/B result in the demo is generated from a **deterministic synthetic dataset**, not from real accounts, customers or advertising platforms. The user interface and computation engine are genuine functional software. Creative assets are illustrative CSS/SVG work. AI and Slack integration are **off by default** and have not been exercised against a real provider during this build. **No affiliation with Clara or any named employer.**

## Why this exists

Performance design is not just making more ads. A creative team needs to connect **brief → market context → variants → landing page → metrics → a human decision → next iteration**, without exaggerating what the data can prove. PULSO brings those steps into one demonstrable prototype.

### Included, actually implemented

| Capability | Status | Evidence |
| --- | --- | --- |
| Responsive dashboard with aggregated CTR, lead CVR, customer CVR, CPL and CPA | **Working** | `public/`, `backend/metrics.py` |
| Three A/B specs for Meta, LinkedIn and Google across ES-MX, ES-CO and PT-BR | **Working, synthetic only** | `data/synthetic_campaigns.csv`, `data/experiments.json` |
| Source-tagged CSV import with validation | **Working on localhost** | `POST /api/import` |
| Two-sided pooled z-test and Wilson confidence intervals | **Working, illustrative** | `backend/metrics.py`, `tests/` |
| Rules-based recommendations, alert preview and human approval audit | **Working on localhost** | `/api/alerts`, `/api/decision`, `/api/audit` |
| Branded A/B visual previews and localized mock landing | **Working** | `/public/index.html`, `/public/landing.html` |
| Optional OpenAI creative suggestions | **Integration code exists; disabled without credentials** | `POST /api/ai/brief`, `docs/INTEGRATIONS.md` |
| Optional Slack webhook delivery | **Manual-only; disabled without credentials** | `POST /api/alerts/send` |
| Actual Meta Ads, Google Ads, LinkedIn Ads or Salesforce account integration | **NOT integrated** | API adapters are future roadmap items |
| End-to-end production authentication / live deployments / paid experiments | **NOT implemented** | This is a localhost prototype |

## Key scenario: CTR can improve while acquisition gets worse

The synthetic experiment results (aggregated across three markets, generated with seed `260226`) show:

| Experiment | Channel | B vs A CTR | B vs A customer CVR | B vs A CPA | Proposed response |
| --- | --- | ---: | ---: | ---: | --- |
| EXP-101 · Benefit-led creative | Meta | **+27.0%** | +32.0% | **−24.0%** | Candidate for carefully controlled follow-up test |
| EXP-102 · Proof-led layout | LinkedIn | +6.4% | +45.6% | **−31.3%** | Validate the quality/fit of increased conversions |
| EXP-103 · Low-friction CTA | Google | **+23.2%** | **−20.4%** | **+25.5%** | **Do not scale based on CTR alone** |

These values are **computed correctly for fictional input**. The p-values are mathematically illustrative, not proof of real growth. A production experiment requires genuine assignment logs, consistent attribution, adequate sample/power, and safeguards against p-hacking and repeated peeking.

## Visual experience

The interface uses a custom signal mark, a plum and warm paper palette, locally served Open Sans, and distinct identities for the PULSO workspace and fictional ORBE Business. The overview links directly to EXP-103 so reviewers can investigate the relationship between CTR and CPA. See the [brand system](docs/brand/IDENTIDAD.md) and [portfolio copy in Spanish](docs/PORTAFOLIO.es.md).

| Creative Studio | A/B Analytics |
| :---: | :---: |
| ![Creative previews](docs/screenshots/studio.png) | ![A/B comparison](docs/screenshots/experiments.png) |

| Regional adaptation | Responsive mobile |
| :---: | :---: |
| ![Localization](docs/screenshots/localization.png) | ![Mobile dashboard](docs/screenshots/mobile.png) |

## Start locally (zero Python dependencies)

Requires **Python 3.11+**. The included web assets use local fonts and work offline without a CDN.

```bash
python backend/generate_demo.py
python scripts/export_static.py
python -m backend.server --port 8765
```

Open **http://127.0.0.1:8765**. The API binds to loopback only. It is **not safe to run as an internet-facing production app**. After startup, review API health at `/api/health`.

Run tests:

```bash
python -m unittest discover -s tests -v
```

**Verified in the original build:** 59 Python unit/integration tests passed; `node --check` passed for both browser scripts; manual browser rendering covered dashboard, experiment comparison, Creative Studio, localization, mobile and PT-BR landing page. [Test scope](docs/QA.md).

### Static preview / GitHub Pages

`public/` contains a read-only, self-contained site. `public/data/dashboard-*.json` are generated fixtures used if the backend is absent. CSV import, persistent audit, AI requests, and Slack are **not available** in this static preview; browser-only simulated reviews are identified as such. To publish from GitHub, enable **Settings → Pages → GitHub Actions**, then manually run **Deploy static preview** (`.github/workflows/deploy-pages.yml`). The deployment workflow is intentionally manual to avoid accidental public publication.

> If you deploy a public preview, keep synthetic data disclosure prominent. Do not upload proprietary assets, real customer PII, tokens or real marketing files.

## Project map

```text
public/               Real UI, creative variants, locale-ready landing page, static fixtures
backend/              Standard-library HTTP API, data generation, metrics, analytics
 data/                Versioned synthetic CSV and experimental hypotheses
 tests/               Unit tests and localhost HTTP integration tests
 scripts/             Fixture export, visual preview and release verification
 docs/                Case study, decisions, experimentation, AI, security, localization
 .github/workflows/   Continuous integration; optional manual GitHub Pages deploy
 runtime/             Local-only import and audit files (gitignored)
```

## Architecture, in one minute

```mermaid
flowchart LR
  subgraph Sources
    CSV[CSV export]
    SYN[Deterministic synthetic data]
  end
  CSV --> V[Validation + provenance]
  SYN --> V
  V --> API[Local Python REST API]
  API --> M[CTR / CVR / CPA + statistical tests]
  M --> UI[Dashboard + Creative Studio]
  M --> Q[Rules engine / alert preview]
  Q --> H{Human approves?}
  H -->|Yes| LOG[Local audit log]
  API -. optional, disabled .-> AI[OpenAI Responses API]
  H -. explicit, disabled .-> S[Slack webhook]
```

## Principles

1. **Provenance first.** Synthetic output is never disguised as campaign performance or an employment achievement.
2. **Measure downstream.** CTR is an input signal; acquisition costs and quality guide the decision.
3. **Localization is transcreation.** ES-MX, ES-CO and PT-BR have different headlines and CTAs, subject to native cultural and legal review.
4. **Human in the loop.** No ad budget or creative is published automatically. Reviews only create local audit entries.
5. **No secrets in code.** Optional third-party calls use environment variables and explicit opt-in; see `docs/SECURITY.md`.

## What this demonstrates, and what it does not

**Demonstrates:** UX/UI direction, responsive front-end, reusable creative systems, multilingual growth copy, experimental reasoning, Python data processing, a minimal HTTP API, basic security controls, tests, docs, and a cautious optional AI integration.

**Does not demonstrate:** responsibility for real paid-media spend, live A/B tests or conversions, production-grade auth, a working Salesforce integration, running paid campaigns in all three countries, or model-driven performance forecasts. Those would require real permissions, review, and evidence.

Designed and authored as an independent portfolio case study for **Creative Pilgrim Studio / FarmsPilgrim**. Scope: 2026. Code MIT-licensed; the illustrative PULSO/ORBE brand artwork is not a third-party asset.
