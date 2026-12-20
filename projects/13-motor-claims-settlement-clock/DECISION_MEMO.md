# Decision memo — Motor Claims Settlement Clock

**Problem.** See the framing in [README.md](README.md).

**Finding.** Median FNOL→payment was 15.7 days (p90 30.3) in the simulated claim lifecycle; parts wait was the largest bottleneck and import-parts claims took 24.1 vs 12.5 days in-stock.

**Data basis.** Mixed: published aggregates + simulated claim lifecycle. Simulated layers are labelled simulated and are never presented as a real company's data; published aggregates are sourced per row in `data/`.

**Recommendation.** Attack parts availability and inspection-evidence quality first; the combined scenario cut median settlement to 12.2 days and SLA breach to 4.5%.

**Sensitivity.** No published Saudi stage-level settlement distribution exists, so stage times are simulated and must not be quoted as market performance. Operations only: no fraud, pricing or driver profiling.

**Evidence.** [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/13-motor-claims-settlement-clock/dashboard/) · [Full README](README.md) · [Arabic summary](README_AR.md) · [results.json](reports/results.json) · headline figure: `reports/figures/bottleneck_pareto.svg`

**Before acting on real operations:** replace simulated layers with the organisation's own data, refit, and re-check the sensitivity note above. Scenario riyal figures are arithmetic under stated assumptions, not guaranteed savings.
