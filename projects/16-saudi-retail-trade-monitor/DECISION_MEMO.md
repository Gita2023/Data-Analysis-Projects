# Decision memo — Saudi Retail Trade Monitor

**Problem.** See the framing in [README.md](README.md).

**Finding.** General operating-revenue growth cooled 13.5% → 4.0% YoY (2025Q3–2026Q3, as first published); retail e-commerce growth fell faster (33.9% → 6.6%), narrowing its premium over retail revenue growth from 16.9 pp to 2.7 pp; employees-compensation growth stayed near 10%.

**Data basis.** Fully real published GASTAT bulletin figures, 61 rows, per-row source URL, primary/secondary flag and press_only flag (13 secondary rows for 2026Q2, 0 press-only). No simulated layer.

**Recommendation.** Budget Saudi retail growth on the cooled 2026 pace, not the 2025 pace; do not assume e-commerce keeps outgrowing the sector by double digits; watch compensation-vs-revenue growth in the next bulletin before committing to hiring plans.

**Sensitivity.** Five quarters, preliminary values subject to revision (Q2 2026 general growth later reported at 4.0% vs 3.2% originally), secondary-flagged Q2 2026. Growth-rate gaps are arithmetic, not evidence about margins, share or causes.

**Evidence.** [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/16-saudi-retail-trade-monitor/dashboard/) · [Full README](README.md) · [Arabic summary](README_AR.md) · [results.json](reports/results.json) · headline figure: `reports/figures/operating_revenues_yoy.svg`

**Before acting on real operations:** re-verify 2026Q2 against the primary GASTAT bulletin and check the next quarterly release; do not extrapolate a single forecast from five quarters.
