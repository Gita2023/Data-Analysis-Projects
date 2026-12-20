# Decision memo — Water NRW Hotspots

**Problem.** See the framing in [README.md](README.md).

**Finding.** Non-revenue water was 30.2% of input in the simulated network; the top 10 of 84 DMAs held 43.4% of real losses, and pressure management was cheapest at SAR 0.31/m³ saved.

**Data basis.** Simulated (context: published national figures). Simulated layers are labelled simulated and are never presented as a real company's data; published aggregates are sourced per row in `data/`.

**Recommendation.** Send leak crews to the Pareto hotspot DMAs first and sequence pressure management before meter replacement.

**Sensitivity.** Hotspot concentration is a generator property calibrated to published loss levels; the ranking method and intervention sequencing are the transferable output. No real network data is represented.

**Evidence.** [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/08-water-nrw-hotspots/dashboard/) · [Full README](README.md) · [Arabic summary](README_AR.md) · [results.json](reports/results.json) · headline figure: `reports/figures/dma_pareto.svg`

**Before acting on real operations:** replace simulated layers with the organisation's own data, refit, and re-check the sensitivity note above. Scenario riyal figures are arithmetic under stated assumptions, not guaranteed savings.
