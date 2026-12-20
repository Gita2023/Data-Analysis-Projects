# Hotel RevPAR and New Supply Absorption

## At a glance

**Headline finding:** 2025 simulated RevPAR was SAR 433 in Makkah, 417 in Jeddah, 392 in Riyadh and 361 in Madinah; Riyadh's supply-absorption gap was −4.5pp and its 2028 base-case RevPAR (SAR 370) fell below break-even.

**Data:** Mixed: published aggregates + simulated hotel panel. Simulated layers are labelled simulated everywhere they appear and are never presented as a real company's data.

**Decision:** Defend rate in supply-heavy Riyadh/Jeddah; pilgrimage markets can chase occupancy. Underwrite new supply against the absorption gap, not demand growth alone.

**Live dashboard:** [https://gita2023.github.io/Data-Analysis-Projects/projects/12-hotel-revpar-new-supply/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/12-hotel-revpar-new-supply/dashboard/) · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md)

![Hotel RevPAR and New Supply Absorption — headline figure](reports/figures/revpar_trend_by_city.svg)

> **Sensitivity — what is assumed vs robust:** The quarterly supply–RevPAR regression was honestly weak (p = 0.48); elasticities and 2028 figures are scenario arithmetic on a simulated panel calibrated to published anchors, not forecasts of record.

**Problem:** Saudi Arabia is adding hotel rooms at a pace few markets have ever attempted, while tourist numbers keep rising. The commercial question is not "is demand growing?" — it is "which cities can absorb new rooms without giving the growth back in discounting, and should each city chase occupancy or defend rate?" National averages hide the answer: a business market absorbing an events-driven supply wave, a gateway leisure market, and two pilgrimage markets with Ramadan/Hajj seasonality behave nothing alike.

**Data honesty:** published aggregates are **real** — 60 figures transcribed 2026-12-20 from GASTAT, DataSaudi and Knight Frank (primary sources opened), plus JLL 2025 city figures and a Ministry of Tourism-based analysis via secondary reporting, flagged per row for re-verification (`data/published_aggregates.csv`). The property layer is **simulated**: 64 fictional hotels in Riyadh, Jeddah, Makkah and Madinah, monthly Jan 2022 – Dec 2025 (seed 42), calibrated to published 2025 city anchors. No real hotel or operator data. See `data/README.md`.

## Published context (real)

Two published universes must not be mixed — much market commentary goes wrong exactly here:

| Scope | 2025 occupancy | 2025 ADR | 2025 RevPAR | Stock |
|---|---:|---:|---:|---|
| All licensed hotels (Ministry of Tourism scope, via secondary analysis) | 55.8% | SAR 449 | SAR 250 | 2,847 hotels, 491,700 rooms |
| Quality/branded stock (Knight Frank, Jan–Aug 2025) | 61% | SAR 746 | — | 171,650 rooms (Sep 2025) |

- GASTAT (primary): Q4 2025 hotel occupancy 57.3% (Q4 2024: 56.0%), ADR SAR 389 (Q4 2024: SAR 440, −11.7%), length of stay 3.8 nights, 5,937 licensed facilities (Q4 2024: 4,425).
- Knight Frank (primary release, 11 Feb 2026): ~94,500 rooms under construction or in advanced planning, ~358,000 planned at all stages, quality supply projected +18% by 2027; Riyadh quality rooms 18,500 rising a projected 19% to 30,330 by 2027; Makkah 40,200 quality rooms; holy-city mega projects (Rua Al Haram, Rua Al Madinah, Knowledge Economic City, Masar Makkah) contributing more than 252,000 rooms longer term.
- Secondary (flagged): licensed hotel rooms +23.4% in 2025 while ADR fell 5.5% and RevPAR 3.4% — occupancy was bought with price. Riyadh region room supply +34% with RevPAR −10%, the steepest regional fall. Pipeline rooms Q4 2025: Riyadh 20,936 (107 projects), Makkah 22,829 (35), Jeddah 14,358 (63).
- DataSaudi: 123M tourists in 2025 (29.3M inbound, 93.3M domestic); 48.3% of inbound trips religious; December 2025 hotel occupancy 59.4%.

## City performance 2025 (simulated panel, calibrated)

| City | Occupancy | ADR | RevPAR (95% CI) | Anchor gap |
|---|---:|---:|---:|---|
| Makkah | 66.8% | SAR 648 | **SAR 433** (373–522) | +2.8pp / −5.1% |
| Jeddah | 63.8% | SAR 653 | **SAR 417** (351–489) | −0.2pp / +5.9% |
| Riyadh | 55.4% | SAR 707 | **SAR 392** (341–449) | −2.6pp / −1.8% |
| Madinah | 78.4% | SAR 461 | **SAR 361** (295–432) | +2.4pp / +0.7% |

Anchors: JLL 2025 city figures via Hotelier Middle East (Makkah 64%/SAR 683, Jeddah 64%/SAR 617, Madinah 76%/SAR 458); Riyadh 58%/SAR 720 is a stated assumption — no accessible published Riyadh city pair was found, so none is quoted. Madinah fills rooms; Makkah monetises them. By tier (2025, simulated): 5-star RevPAR SAR 621 at 66.3% occupancy, 4-star SAR 388, 3-star SAR 295 at the highest occupancy (68.4%) — the mid-market fills, the top end earns.

## RevPAR decomposition: which lever moved? (simulated)

Log RevPAR change split exactly into occupancy effect + ADR effect:

| City | RevPAR 2022→2025 | Occupancy effect | ADR effect | Reading |
|---|---:|---:|---:|---|
| Riyadh | +9.5% | −3.1pp | +12.1pp | Rate-led: pricing carried growth while new supply diluted occupancy |
| Jeddah | +0.6% | −2.1pp | +2.7pp | Rate barely offset occupancy dilution |
| Makkah | +0.4% | +0.7pp | −0.3pp | Occupancy-led: demand absorbed supply, rate flat |
| Madinah | +2.7% | +1.0pp | +1.7pp | Both levers positive — least supply pressure |

2024→2025 the pattern sharpened in Riyadh (+3.5% RevPAR: occupancy −1.9pp, ADR +5.3pp). The decomposition is the antidote to "occupancy is up, all is well": it prices the occupancy.

## Supply absorption (simulated panel, 2022→2025)

| City | Supply (available room-nights) | Demand (sold room-nights) | Gap | Occupancy |
|---|---:|---:|---:|---|
| Riyadh | +47.4% | +42.9% | **−4.5pp** | 57.2% → 55.4% |
| Jeddah | +43.3% | +40.3% | −3.0pp | 65.2% → 63.8% |
| Makkah | +37.5% | +38.4% | +0.9pp | 66.4% → 66.8% |
| Madinah | +17.9% | +19.1% | +1.2pp | 77.6% → 78.4% |

Demand grew everywhere — absorption failed only where supply grew faster. At city-quarter grain the signal is noisier: correlation between supply growth and occupancy change r = −0.15 (n = 60), and the controlled regression estimate is −0.07pp occupancy per +1pp quarterly supply growth (95% CI −0.28 to +0.13, p = 0.48) — directionally consistent with dilution but not significant at quarterly grain in this panel; the four-year absorption gap is the stronger evidence. City RevPAR distributions differ overall (Kruskal–Wallis H = 43.7, p ≈ 2×10⁻⁹), driven by Madinah vs the rest (Cohen's d 0.40–0.61); Riyadh/Jeddah/Makkah property-month RevPAR overlaps substantially.

## Price elasticity and segments (simulated)

Two-way fixed-effects (property + city-month) log-log elasticity of occupancy to ADR: **Riyadh −0.30, Jeddah −0.17, Makkah −0.11, Madinah −0.09** (all cities −0.16). Pilgrimage demand is far less price-sensitive than business demand — a 10% rate rise costs Riyadh roughly three times the occupancy it costs Madinah. Caveat: property-month ecological estimate under the simulated process; price and occupancy are jointly determined in real hotels, so this is not a causal estimate for any real property.

Segment mix 2025 (sold room-nights): Riyadh 50% business / 23% leisure / 22% groups; Jeddah 34/35/12/20 business/leisure/religious/groups; Makkah 66% religious, Madinah 63% religious. Length of stay: Makkah 4.7 nights, Madinah 3.7, Jeddah 2.7, Riyadh 2.5. Booking window: Makkah ~40 days vs Riyadh ~15 — holy-city revenue is largely locked in weeks ahead; Riyadh pricing can (and must) react late.

## Forecast 2026–2028 under supply scenarios (stated assumptions)

Assumptions, not published forecasts: demand growth 4.0–5.5%/yr by city; supply growth low/base/high (Riyadh 4/8/12%/yr, Jeddah 3/6/9, Makkah 3/5.5/9, Madinah 2/4/7 — anchored qualitatively to the published pipeline); ADR +3%/yr underlying minus pricing pressure when supply outruns demand. 2028 RevPAR (80% interval from Monte Carlo demand shocks):

| City | Low supply | Base supply | High supply | Break-even occupancy 2028 (base) |
|---|---:|---:|---:|---:|
| Riyadh | SAR 435 | SAR 370 | SAR 315 | 53.1% at forecast ADR (vs 50.2% forecast) |
| Jeddah | SAR 472 | SAR 419 | SAR 371 | 60.0% (vs 60.3% forecast) |
| Makkah | SAR 504 | SAR 462 | SAR 400 | 61.2% (vs 66.8% forecast) |
| Madinah | SAR 446 | SAR 416 | SAR 370 | 71.3% (vs 80.7% forecast) |

Break-even = performance needed in 2028 to hold 2025 RevPAR. Under base supply, Riyadh falls short (needs SAR 780 ADR at forecast occupancy, or 53.1% occupancy at forecast ADR); Jeddah is on the line; Makkah and Madinah hold RevPAR with headroom. The spread between low and high supply in Riyadh (SAR 435 vs 315) is the value of pipeline timing — openings slipping a year is worth more than most pricing tactics.

## Recommendations

1. **Riyadh — defend rate, buy occupancy selectively.** Supply is outrunning demand and elasticity is the highest of the four cities, so public discounting is doubly destructive. Use fenced offers (advance purchase, length-of-stay, corporate/group blocks), price event compression nights explicitly, and protect the ADR lever that carried 2022–2025 growth.
2. **Jeddah — balanced.** Hold rate on spring-event and summer-leisure peaks; stimulate soft autumn months with leisure packages rather than rate cuts. Base-case 2028 sits exactly on break-even — small absorption wins decide the sign.
3. **Makkah — rate-led on peaks.** Inelastic pilgrimage demand plus a 40-day booking window means Ramadan/Hajj pricing should be set early and held; yield occupancy only in post-Hajj/summer shoulders, where distance-from-Haram properties are most exposed.
4. **Madinah — protect the occupancy engine, test rate.** Highest occupancy, lowest elasticity, least supply pressure: gradual ADR testing (especially Ramadan and Hajj-adjacent weeks) has the best risk/reward of the four cities.
5. **Everywhere — manage to RevPAR decomposition, not occupancy.** Report occupancy effect vs ADR effect monthly by comp set; an occupancy gain bought with a larger ADR loss is a RevPAR decline wearing a costume. Track the actual opening pipeline by comp set against break-even occupancy, and re-base scenarios when openings slip.

## Limitations

Simulated property panel calibrated only to published 2025 city levels (dynamics are stated assumptions: demand growth, supply dilution, elasticity, seasonality; Ramadan/Hajj Gregorian month alignment approximate). Riyadh's anchor is an assumption, clearly flagged. Secondary published figures need re-verification against primary Ministry of Tourism/JLL releases before external use. No costs or GOPPAR, channel mix/commissions, competitor-set or forward-booking data; monthly grain hides weekday/weekend and within-Ramadan patterns. Real deployment: PMS/STR-type property data, comp-set pipeline with opening dates, and booking-pace curves.

## Sources

- GASTAT, Tourism Establishments Statistics Q4 2025: https://stats.gov.sa/documents/20117/2435281/Tourism+Establishments+Statistics+Q4+of+2025+EN.pdf/08283ea6-b020-e20e-a0c8-e8b6c0539eaf?t=1775958820923
- DataSaudi tourism sector page: https://datasaudi.sa/en/sector/tourism
- Knight Frank, The Saudi Report hospitality release (11 Feb 2026): https://www.knightfrank.ae/newsroom/article/2026/2/the-saudi-report-part-2-hospitality
- JLL 2025 city data via Hotelier Middle East (secondary): https://dev.hoteliermiddleeast.com/saudi-arabia/what-2025-data-says-about-western-saudi-hotel-performance
- AJ&Co. analysis of Ministry of Tourism 2025 data (secondary): https://ajcosa.com/project/the-hospitality-sector-in-the-saudi-market/

## Skills demonstrated

Published-aggregate transcription with provenance and scope reconciliation, calibrated panel simulation, logged data cleaning, room-night-weighted KPIs with cluster-bootstrap CIs, exact log RevPAR decomposition, supply-absorption accounting, controlled regression, hypothesis tests with effect sizes, two-way fixed-effects elasticity, segment analysis, scenario forecasting with Monte Carlo intervals and break-even analysis, SVG figures, standalone HTML dashboard.

Run: `python data/generate_data.py && python notebooks/analysis.py`, then open `dashboard/index.html`.
