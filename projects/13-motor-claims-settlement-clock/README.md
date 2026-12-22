# 13 — Saudi Motor Insurance: Premiums, Claims and the Settlement Clock

## At a glance

**Headline finding:** Saudi motor insurance moved above breakeven in 2025 — the net combined ratio rose from 87.2% (2024) to **107.3%** (2025) and was still **102.5%** in 2026-Q1. The published claims chart value grew about 22.2% (SAR 9.9bn → 12.1bn, derived from rounded chart values), faster than motor GWP growth of 12.2% (SAR 13.9bn → 15.6bn) and insured-vehicle growth of 6.8% (10.3m → 11.0m). Motor also had the highest complaint intensity of the three lines in 2025 (12.4 per 10,000 active insured).

**Data:** Fully real published data, no simulated layer. 45 published-aggregate rows (39 primary, 6 secondary, of which 3 press-only), each with one source URL, a primary/secondary flag (`source_type`) and a press-only flag (`press_only`). The earlier simulated claim-lifecycle layer has been deleted; no settlement duration is quoted as market performance, because no published Saudi stage-level settlement-time distribution was found.

**Decision:** Treat 2025 as a claims-cost and claims-experience problem to investigate with internal claim-level data — not as proof of any single cause. Public aggregates can size the pressure and state the deadline rules; they cannot locate where an individual insurer's clock stalls.

**SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql) (run `python sql/run_sql.py`) · **Live dashboard:** [https://gita2023.github.io/Data-Analysis-Projects/projects/13-motor-claims-settlement-clock/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/13-motor-claims-settlement-clock/dashboard/) · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md)

![Saudi motor net combined ratio](reports/figures/combined_ratio.svg)

> **Sensitivity — what is assumed vs robust:** Nothing here is simulated, so there are no generator assumptions to recover. The robust facts are the published ratios and totals. The fragile parts are derived per-vehicle figures (arithmetic on rounded published totals), chart-read claims values, secondary legal-summary deadline rows, and press-only Najm figures. Two annual points cannot support a forecast, so no single forecast headline is quoted.

**Problem.** "How long does motor claim settlement take in Saudi Arabia?" cannot be answered from public data: what is published is market scale, premiums, claims, ratios, complaints, and complete-file deadline rules. This project answers the answerable version — how much financial and consumer pressure the motor line is under, and what clocks the rules actually set — and says plainly where public evidence stops.

**Data honesty — plain statement on sources.** 39 rows are primary: Insurance Authority *Saudi Insurance Market Report 2025* and *Insurance Market Pulse Q1 2026*, plus a SAMA settlement-procedures announcement. 3 rows are secondary (Unified Compulsory Motor Insurance Policy Article 7 via a legal summary; re-verify against the primary policy text before external use). 3 rows are **press-only** (`press_only = true`): Najm accident/case-volume figures reported by Atlas Magazine from a CEO statement; re-verify against a primary Najm release before operational use.

## Findings (published data)

| Measure | 2024 | 2025 | 2026-Q1 |
|---|---:|---:|---:|
| Motor GWP (SAR bn) | 13.9 | 15.6 | ~5.0 (quarter) |
| Motor claims, chart value (SAR bn) | 9.9 | 12.1 | — |
| Insured vehicles (million) | 10.3 | 11.0 | 11.2 |
| Net combined ratio | 87.2% | 107.3% | 102.5% |
| Gross claims ratio | 70.4% | 84.0% | — |
| Attributable expense ratio | 16.0% | 22.3% | — |

- **Above breakeven, then partly back.** The combined ratio rose 20.1 pp in 2025 and eased to 102.5% in 2026-Q1 — improved, still above 100%. Both published component ratios rose in 2025 (gross claims 70.4% → 84.0%; attributable expense 16.0% → 22.3%); they are reported as published and are not forced into an accounting identity here.
- **Claims outran premiums and exposure.** Claims chart value +22.2% (derived, rounded) vs GWP +12.2% and insured vehicles +6.8% (both published). Derived claims per insured vehicle rose about 14.5% (SAR 961 → 1,100) against derived GWP per insured vehicle up about 5.0% (SAR 1,350 → 1,418). These per-vehicle figures are indicative arithmetic on rounded totals, not published averages.
- **Cover mix and severity context.** About 75% third-party liability / 25% comprehensive by insured vehicles in 2025 (71% / 29% in 2026-Q1). Indicative average TPL premium +16.6% in 2025-Q4 year on year; indicative average claims severity +3.9% in 2025. Retention was about 99.1%, so claims experience lands almost entirely on insurers' own books.
- **Complaints are the consumer signal.** More than 440,000 complaints across all lines in 2025; 76% claims-related. Motor complaint intensity 12.4 per 10,000 active insured vs health 9.0 and general 6.4. On a different denominator, motor complaints were 16 per 10,000 policies in 2025-Q4 and 14 in 2026-Q1 — do not merge the two series.
- **The clock that exists publicly is a rule, not a measurement.** SAMA (primary): third-party individual claims up to SAR 2,000 with complete documents within 5 working days; vehicle inspection within 3 days of submission under the standard form. Unified policy periods reported via a secondary legal summary: 15 working days (individual) and 45 working days (juristic person) from a complete claim file, with acknowledgement/missing-documents notice in 3 working days. None of these measures actual settlement performance, and this project makes no regulatory-breach claim.
- **Press-only scale context.** Atlas Magazine reported recorded traffic accidents up 15% in 2025 and Najm handling 10,000–14,000 cases daily (`press_only = true`). Useful context, not a primary statistic.

![Premiums vs claims](reports/figures/premiums_vs_claims.svg)

![Published motor ratios](reports/figures/ratio_components.svg)

![Complaint intensity and settlement-deadline rules](reports/figures/complaints_and_clocks.svg)

## Limitations

- No claim-level or stage-level timing is published in the sources used, so settlement speed, bottlenecks and SLA performance cannot be measured here. Any such claim needs internal insurer data.
- Annual aggregates (2024–2025) plus one quarter cannot identify causes: frequency, severity, mix, reserving and expense effects cannot be separated from these rows alone, and no causal claim is made.
- Claims totals are chart values and several figures are rounded or approximate (units say so); derived growth and per-vehicle numbers inherit that rounding.
- Secondary deadline rows and press-only Najm rows must be re-verified against primary texts before external or operational use.
- Complaint intensity uses active insured (annual) and policies (quarterly) denominators; the two are not interchangeable, and complaint volume also reflects awareness and access, not only service quality.
- No forecast is quoted: two annual observations and one quarter cannot support a single-number outlook.

## Skills demonstrated

Real published-data transcription with per-row source URLs, primary/secondary and press-only flags; validation-only data pipeline; ratio and per-exposure arithmetic with rounding caveats; complaint-denominator discipline; SQL KPI queries against the published CSV; standalone offline HTML dashboard; Arabic summary; reproducible pipeline with no simulated layer.

## Source list

- Insurance Authority, The Saudi Insurance Market Report 2025 — https://www.ia.gov.sa/SectorReports/The%20Saudi%20Insurance%20Market%20Report%202025.pdf (primary, 30 rows)
- Insurance Authority, Saudi Arabia Insurance Market Pulse Q1 2026 — https://www.ia.gov.sa/SectorReports/Quarterly%20Insurance%20Sector%20Report%20for%201st%20Quarter%202026.pdf (primary, 7 rows)
- SAMA announcement on procedures for settlement of compulsory motor insurance claims for individuals — https://www.sama.gov.sa/en-us/mediacenter/news/pages/news01122016.aspx (primary, 2 rows)
- Unified Compulsory Motor Insurance Policy Article 7 via legal summary — https://hindlaws.com/en/blog/saudi-insurance-claim-file-denial-notice-deadlines.html (secondary, 3 rows)
- Atlas Magazine reporting Najm Insurance Services CEO statement — https://www.atlas-mag.net/en/articles/traffic-accidents-surge-saudi-roads-2025 (secondary, press-only, 3 rows)

## Run it

```bash
python data/generate_data.py     # validates published_aggregates.csv only; writes nothing
python notebooks/analysis.py     # KPIs, figures, results.json, dashboard DATA
python sql/run_sql.py            # SQL KPI queries against the published CSV
# live dashboard: https://gita2023.github.io/Data-Analysis-Projects/projects/13-motor-claims-settlement-clock/dashboard/
# or open dashboard/index.html locally (works offline)
```
