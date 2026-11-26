# AI-assisted performance creative workflow

## Truth in labeling

The built-in Creative Studio uses a **deterministic rules/template engine** and locally defined ES-MX / ES-CO / PT-BR strings. It **does not** claim that an LLM wrote its suggestions. An optional OpenAI Responses API adapter exists but needs a user-provided key and explicit `ENABLE_OPENAI=1`; it was not used to generate the bundled demo.

## The creative process

1. **Brief / intent:** define target audience, objective, acquisition channel, landing CTA and primary metric.
2. **Context:** fictional B2B operations tool; account for real constraints of decision-makers rather than copying generic fintech design.
3. **Evidence / references:** use only approved product claims, brand guidance and audience research. No generated financial statistics, fabricated testimonials or logos from third parties.
4. **Prompt constraints:** phrase length, hierarchy, platform aspect ratios, market-specific lexicon, readability, legal caveats, no PII.
5. **Variation:** control and challenger differ in **one important claim** when possible. Do not alter multiple factors and then attribute causality to one.
6. **Selection:** assess message-market fit, product clarity, visual hierarchy, contrast, CTA match and technical artifact quality.
7. **Manual revision:** edit copy, spacing, type, hierarchy, CTA and legal text with human review.
8. **QA + localization:** inspect in full-size feed and mobile; run language review by market; avoid machine-literal translations.
9. **Production:** export appropriately named assets and record creative version, placement, date, owner, source and hypothesis. This project includes mock previews, **not actual export to Meta/Google**.
10. **Learning:** connect asset IDs to post-click quality and CPA. Never call one fake ad variant a campaign success.

## Sample production prompt (for an authorized real tool)

```text
ROLE: Performance Creative Strategist and bilingual copy editor.
BRAND: ORBE Business — entirely fictional case-study brand.
OBJECTIVE: Generate 2 ad copy directions for a B2B financial-operations landing page.
AUDIENCE: Finance operations lead at companies of 20–200 employees.
MARKET: ES-MX. CHANNEL: Meta feed (4:5), with a 9:16 adaptation.
HYPOTHESIS: Benefit-led language (time savings) improves quality-adjusted CPA
relative to a feature-led control.
INPUT SOURCES: Approved fictional messaging in data/locales.json; no third-party brands.
CONSTRAINTS:
- Headlines max 16 words. Single clear CTA. High contrast.
- Do NOT invent results, testimonials, certifications, partners, APRs, prices or guarantees.
- Avoid unnecessary financial-risk claims.
- Do not ask for personal banking information.
OUTPUT: JSON array with angle, headline, support, CTA, visual rationale and
'claims_requiring_legal_review'. Provide 2 alternative creative angles.
HUMAN REVIEW: Required before use in public advertising.
```

## Where AI does and does not belong

| Good AI use (with review) | Keep explicitly human-controlled |
| --- | --- |
| Ideation and message variants | Brand identity and trademark compliance |
| Local draft copy and layout exploration | Legal/financial product claims |
| Content tagging and summarizing aggregated synthetic metrics | Publication and budget changes |
| Explanation drafts and experiment documentation | Data provenance, causality and statistical interpretation |
| Rough storyboard scripts | Final asset QA and native market review |

## If enabling the optional OpenAI adapter

1. Set `ENABLE_OPENAI=1`, `OPENAI_API_KEY` and optional `OPENAI_MODEL` in **environment variables**.
2. Restart the localhost API. Never paste keys into the web app or commit `.env`.
3. Click **Generate brief**. The UI will label the source `OPENAI API · AI-GENERATED` if a provider response arrives; otherwise it labels the rules fallback.
4. Validate output, remove unsupported claims and approve before publishing. Cost and privacy are your responsibility.
5. Only synthetic audience/copy context is sent by this adapter. Do **not** send private customer data without a lawful basis and an approved integration.
