# Decision memo — Hotel RevPAR and New Supply Absorption

**Problem.** See the framing in [README.md](README.md).

**Finding.** 2025 simulated RevPAR was SAR 433 in Makkah, 417 in Jeddah, 392 in Riyadh and 361 in Madinah; Riyadh's supply-absorption gap was −4.5pp and its 2028 base-case RevPAR (SAR 370) fell below break-even.

**Data basis.** Mixed: published aggregates + simulated hotel panel. Simulated layers are labelled simulated and are never presented as a real company's data; published aggregates are sourced per row in `data/`.

**Recommendation.** Defend rate in supply-heavy Riyadh/Jeddah; pilgrimage markets can chase occupancy. Underwrite new supply against the absorption gap, not demand growth alone.

**Sensitivity.** The quarterly supply–RevPAR regression was honestly weak (p = 0.48); elasticities and 2028 figures are scenario arithmetic on a simulated panel calibrated to published anchors, not forecasts of record.

**Evidence.** [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/12-hotel-revpar-new-supply/dashboard/) · [Full README](README.md) · [Arabic summary](README_AR.md) · [results.json](reports/results.json) · headline figure: `reports/figures/revpar_trend_by_city.svg`

**Before acting on real operations:** replace simulated layers with the organisation's own data, refit, and re-check the sensitivity note above. Scenario riyal figures are arithmetic under stated assumptions, not guaranteed savings.
