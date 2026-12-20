# Decision memo — Ramadan Retail Demand Forecasting

**Problem.** See the framing in [README.md](README.md).

**Finding.** Ramadan uplift reached +84.6% for dates & Ramadan foods; a Hijri-aware calendar model cut hold-out MAPE to 13.5% vs ~29–33% for baselines.

**Data basis.** Simulated. Simulated layers are labelled simulated and are never presented as a real company's data; published aggregates are sourced per row in `data/`.

**Recommendation.** Order by category-specific Ramadan phase (pre-Ramadan, last 10 days, Eid), not by Gregorian month.

**Sensitivity.** Uplift percentages are generator assumptions; the transferable result is that Hijri-aware features beat Gregorian seasonality on held-out data. Refit on real POS history before ordering.

**Evidence.** [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/03-ramadan-retail-demand-forecasting/dashboard/) · [Full README](README.md) · [Arabic summary](README_AR.md) · [results.json](reports/results.json) · headline figure: `reports/figures/ramadan_uplift_by_category.svg`

**Before acting on real operations:** replace simulated layers with the organisation's own data, refit, and re-check the sensitivity note above. Scenario riyal figures are arithmetic under stated assumptions, not guaranteed savings.
