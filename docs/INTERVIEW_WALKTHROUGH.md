# Talking about this project during an interview

## A reliable 45-second version (English)

> "PULSO is an independent spec project I developed with AI-assisted coding to connect growth design with performance data. I designed a responsive dashboard, creative A/B previews, and regional copy for Mexico, Colombia and Brazil. The app computes CTR, CVR and CPA from a reproducible synthetic dataset, exposes a local API, and includes rules-based insights and human approval logs. One deliberately constructed case illustrates why a higher CTR can still lead to a worse CPA. The application works, but the campaigns and performance results are simulated; I have not presented them as real client outcomes."

## Versión en español con tecnicismos

> «Desarrollé PULSO como un spec project de Growth Design y Creative Operations utilizando AI-assisted coding. Conecta un dashboard de performance con métricas CTR, CVR, CPA, comparaciones A/B, visualización de variantes y localization ES-MX, ES-CO y PT-BR. El frontend es responsive y el backend tiene una API local, validación CSV, un rules engine y audit logs de decisiones humanas. Me interesaba demostrar la disciplina de test and learn: una de las pruebas simuladas aumenta CTR pero perjudica CPA. Todo el rendimiento es synthetic data, no resultados de campañas que haya operado. Sí es código real y verificable».

## Questions you should be ready to answer

- **What is real?** Code, visual design, localization drafts, calculations, tests and documentation.
- **What is fake?** Brand, media spend, conversion rates, users and campaign outcomes.
- **Where is AI used?** AI-assisted coding and a documented prompt framework; actual provider calls are optional and off by default. Built-in copy uses templates/rules.
- **How does the A/B test work?** Two simulated arms with a shared window, synthetic audience assignment assumptions, CPA and quality guardrails, plus a two-proportion z-test/intervals as educational diagnostics.
- **What would ship next?** Real, approved ad account connectors, data warehouse, OIDC, secure alert delivery and live experiments with preregistered metrics.
- **What did you learn?** More clicks can mean worse acquisition efficiency. Localizing copy requires judgment, not just translation. Creative work needs traceability and human review.

**Do not say:** "I ran this experiment for Clara", "this grew customers by 30%", "the app is integrated with all ad platforms", "AI predicted these results" or "this is a production-ready fintech app".
