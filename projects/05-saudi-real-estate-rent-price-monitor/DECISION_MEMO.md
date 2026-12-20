# Decision memo — Saudi Real Estate Rent & Price Monitor

**Problem.** See the framing in [README.md](README.md).

**Finding.** Median apartment sale price was SAR 5,150/m² in Riyadh vs SAR 3,345/m² in Jeddah (simulated microdata calibrated to published GASTAT/REGA aggregates); gross yields were 5.6–5.8%.

**Data basis.** Mixed: published aggregates + simulated microdata. Simulated layers are labelled simulated and are never presented as a real company's data; published aggregates are sourced per row in `data/`.

**Recommendation.** Negotiate inside a hedonic price interval by city × tier × type and check yield against financing cost.

**Sensitivity.** City rankings are anchored to published aggregates; hedonic R² (0.94–0.95) is optimistic because simulated prices are generated from the same attributes the model fits. Use intervals, not point estimates.

**Evidence.** [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/05-saudi-real-estate-rent-price-monitor/dashboard/) · [Full README](README.md) · [Arabic summary](README_AR.md) · [results.json](reports/results.json) · headline figure: `reports/figures/gross_yield_by_city_type.svg`

**Before acting on real operations:** replace simulated layers with the organisation's own data, refit, and re-check the sensitivity note above. Scenario riyal figures are arithmetic under stated assumptions, not guaranteed savings.
