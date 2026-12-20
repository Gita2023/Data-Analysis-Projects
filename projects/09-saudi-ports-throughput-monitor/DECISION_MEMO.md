# Decision memo — Saudi Ports Throughput Monitor

**Problem.** See the framing in [README.md](README.md).

**Finding.** Published Mawani throughput was 8.32M TEU in 2025 (+10.6% YoY) but below the 2023 peak; transshipment share fell from 38.3% to 23.2% while gateway cargo grew 22.7% (2023–2025).

**Data basis.** Mixed: published Mawani aggregates + simulated port layer. Simulated layers are labelled simulated and are never presented as a real company's data; published aggregates are sourced per row in `data/`.

**Recommendation.** Plan capacity on durable gateway growth, not headline TEU, and stress-test transshipment recovery and further loss.

**Sensitivity.** Annual totals, mix and shares are published figures; the monthly port split is a labelled simulated layer reconciled to those totals. The trend model failed across the structural break (MAPE 19.6%) — reported, not hidden.

**Evidence.** [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/09-saudi-ports-throughput-monitor/dashboard/) · [Full README](README.md) · [Arabic summary](README_AR.md) · [results.json](reports/results.json) · headline figure: `reports/figures/annual_teu_mix.svg`

**Before acting on real operations:** replace simulated layers with the organisation's own data, refit, and re-check the sensitivity note above. Scenario riyal figures are arithmetic under stated assumptions, not guaranteed savings.
