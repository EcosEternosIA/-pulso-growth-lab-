# Case study: PULSO Creative Growth Intelligence

**Type:** Independent speculative project. **Discipline:** Growth Design, UX/UI, Creative Operations, Python-based analytics, optional AI integration. **Author context:** Creative Pilgrim Studio / FarmsPilgrim. **Client scenario:** ORBE Business, an entirely fictional B2B finance operations brand. **Markets:** ES-MX, ES-CO, PT-BR.

> No paying customer, media account, randomized study or real business outcome is claimed. All numbers are computed from synthetic data for a hypothetical brand.

## 01. The design brief

Imagine a three-country B2B acquisition team launching performance creatives on Meta, LinkedIn and Google. The creative team produces static ads and conversion landing pages, the media team reviews CTR and downstream conversions, and localization requires multiple markets. Information is spread across exports, messages and review threads. The question is not only *which ad looks better* but *which hypothesis should be tested next, and with what safeguards?*

**Target operators:** growth designer, performance marketer, localization lead and marketing operations lead. **End audiences (illustrative):** business decision-makers looking for simplified financial operations.

## 02. Hypotheses and experimental design

| ID | Control | Challenger | Hypothesis | Guardrail |
| --- | --- | --- | --- | --- |
| EXP-101 / Meta | Product features | Time saved | A benefit-led headline performs better than a features-led message | Quality of leads, CPA |
| EXP-102 / LinkedIn | Clean product shot | Proof-led layout | Specific proof context reduces friction in a professional audience | CVR and quality, no invented testimonials |
| EXP-103 / Google → landing | Book a demo | Explore the platform | Lower-friction language raises clicks, but may decrease lead intent | CPA and lead quality |

**Simulation method:** fixed 14-day window, equal illustrated variant allocation, 3 markets, fixed random seed, daily metrics. Controlled assignment is a **model assumption**, not a log from a real platform. No real A/B test took place. CTR, customer CVR, CPL and CPA derive from `data/synthetic_campaigns.csv`.

## 03. Concrete creative decisions

- **Visual hierarchy:** lead with audience benefit, not tool features; frame the financial dashboard as an illustration, never a screenshot of a real provider.
- **Message matching:** the ad CTA and mock landing page use the same market-specific verbal angle, reducing conceptual discontinuity.
- **Design system:** a plum and warm paper workspace, orange primary actions, a custom pulse mark, and a separate forest-green identity for ORBE. The overview takes readers to the EXP-103 evidence and the review keeps the experiment context.
- **Localization:** separate ES-MX / ES-CO / PT-BR strings and CTAs for editorial review, not literal machine translation.
- **Human QA:** claims, language, visual coherence and accessibility must be approved prior to any real release.

## 04. Results of the synthetic exercise (not actual campaign impact)

On the generated dataset, the EXP-101 challenger yields **−24.0% CPA**, EXP-102 yields **−31.3% CPA**, and EXP-103 yields **+23.2% CTR but +25.5% CPA**. The third case intentionally illustrates how clicks alone can mislead. These are **not paid-media outcomes**; they are deterministic simulator outputs used to exercise the analytics, interface and decision rules.

The app includes two-proportion z-tests and Wilson intervals with caveats. We do not claim statistical certainty of hypothetical real-world uplift.

## 05. Functional workflow

1. User selects market and compares experiment performance via HTTP API or bundled static JSON.
2. User visits Creative Studio, inspects control/challenger, and opens the locale-matched landing page.
3. User requests a rule-based creative brief (or an optional AI draft when separately configured).
4. User can import source-tagged CSV on localhost and compare validated input separately from the synthetic fixture.
5. Alerts are previewed; manual owner review creates an append-only audit entry. No budgets, ad accounts or assets are changed.

## 06. Business value if deployed in a real company

PULSO could reduce time spent copying figures between channels, create shared vocabulary between designers and media teams, and centralize experimental learnings. Those are **potential benefits**, not measured savings. The production roadmap includes real API adapters, enterprise identity, durable database, governed permissions and monitored integrations.

## 07. What I contributed

- Product framing and interaction structure with the help of an AI coding assistant.
- Original front-end presentation, responsive design, campaign creative mockups and locale-specific copy system.
- The implemented Python metrics engine, CSV validator, local API, rules engine, audit and integration boundaries.
- Unit/integration tests and documentation; QA of a rendered browser preview.

> Attribution note: the code, documentation and visuals were drafted with AI assistant support and reviewed/tested in this project. This is not evidence that I personally hand-coded every module unaided. Honesty about assistance is part of the case study.

## 08. Next iteration

Move from simulator to a pilot with explicit API credentials, anonymized real export data, design QA and a pre-registered experimental plan. Verify any improvement against a real control group before public claims.
