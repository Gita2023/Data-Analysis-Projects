# Decision memo — Workforce Turnover & Saudization Planning

**Problem.** See the framing in [README.md](README.md).

**Finding.** Simulated turnover was 21.3%; 29.2% of leavers exited within 12 months, and retention alone barely moved the 36.4% Saudization ratio without targeted Saudi hiring (scenario: 44.2%).

**Data basis.** Simulated. Simulated layers are labelled simulated and are never presented as a real company's data; published aggregates are sourced per row in `data/`.

**Recommendation.** Fix early-exit process drivers (pay vs market, onboarding, overtime) and plan Saudi hiring against 12-month ratio scenarios with a buffer.

**Sensitivity.** Nitaqat band thresholds here (Low 30% / Mid 35% / High 40% / Platinum 50%) are illustrative only and match no real entity: under the 2026 Nitaqat Mutawar phase (announced 19 Feb 2026, Apr 2026–Dec 2028) thresholds vary by sector, size and year, and only Qiwa-documented contracts count — so scenario ratios/hire counts must be re-based on the entity's actual Qiwa thresholds. Nationality is used only for ratio accounting and excluded from the risk model. Turnover drivers recover generator assumptions; the ratio arithmetic and fairness design transfer directly.

**Evidence.** [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/06-workforce-turnover-saudization-planning/dashboard/) · [Full README](README.md) · [Arabic summary](README_AR.md) · [results.json](reports/results.json) · headline figure: `reports/figures/retention_curves.svg`

**Before acting on real operations:** replace simulated layers with the organisation's own data, refit, and re-check the sensitivity note above. Scenario riyal figures are arithmetic under stated assumptions, not guaranteed savings.
