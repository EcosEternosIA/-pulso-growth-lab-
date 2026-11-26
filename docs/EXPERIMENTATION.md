# Experiment design: from a hypothesis to a defensible decision

## 1. Outcomes and measurement

- **CTR** = clicks / impressions. Useful for upper-funnel creative response, not proof of commercial value.
- **Lead CVR** = leads / clicks. Post-click lead generation rate.
- **Customer CVR** = acquired customers / clicks. Strictly defined within the synthetic funnel.
- **MQL rate** = marketing-qualified leads / leads.
- **CPL** = advertising spend / leads.
- **CPA** = advertising spend / acquired customers; this is **ad-spend-only** CPA, **not** fully loaded customer acquisition cost (CAC).
- **CPC** = advertising spend / clicks.

All spend in the demo is in **illustrative USD**, across three markets. We do not conduct currency exchange or normalize for purchasing power. No cost values are actual customer data.

## 2. Fair comparison design (for a future live pilot)

1. Select a primary outcome **before launching** (e.g. qualified lead CPA), with customer CVR as a downstream check.
2. Randomly assign independent eligible visitors at 50/50, ideally hold audience, geo, placements, attribution window and tracking configuration constant.
3. Run enough traffic/duration to cover day-of-week effects and calculate power/sample size **a priori**.
4. Keep budgets and interventions consistent; document changes and stop rules to avoid optional stopping bias.
5. Examine CTR, MQL quality and CPA simultaneously; a high CTR with lower quality can be worse.
6. Review by market and device to avoid pooled results hiding important differences. Do not cherry-pick the best country.
7. Correct or contextualize for multiple tests and do not overread a small p-value.
8. Review final creatives, legal claims and privacy implications with an accountable person before shipping.

## 3. What the prototype actually does

- Validates counts `impressions >= clicks >= leads >= mqls >= customers >= 0`.
- Aggregates weighted totals instead of averaging daily percentages (prevents wrong denominator math).
- Uses a two-sided pooled two-proportion z-test for CTR and customer CVR.
- Provides Wilson 95% intervals for customer CVR and checks normal approximation eligibility.
- Shows point-estimate differences in CPA; it does **not** compute CPA confidence intervals or model causal effects.
- Has no sequential multiple-comparison correction; all inferential output is illustrative.

## 4. Learnings from synthetic examples

- **EXP-101:** messages about time saved improve the simulator's click and conversion probabilities, leading to a lower calculated CPA.
- **EXP-102:** proof-led layout in a B2B context shows smaller CTR movement but a larger CVR change, which could merit a live hypothesis.
- **EXP-103:** low-friction CTA improves click response but lowers downstream conversion enough to increase CPA. **Do not scale B based only on CTR.**

The dataset intentionally creates these contrasts, which are useful for demonstration but make it unsuitable as independent evidence of any business hypothesis.

## 5. Real data protocol

For a real pilot, store: campaign IDs, arm assignment method, exposure timestamps, attribution windows, currency exchange policy, event definitions, consent/permissions, holdouts, ad account identifiers, and provenance metadata. A source CSV import into this demo is not sufficient for a production conclusion.
