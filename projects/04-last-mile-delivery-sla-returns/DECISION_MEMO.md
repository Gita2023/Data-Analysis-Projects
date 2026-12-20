# Decision memo — Last-Mile Delivery SLA & Returns

**Problem.** See the framing in [README.md](README.md).

**Finding.** On-time delivery was 62.3%; COD orders failed at 19.5% vs 6.7% prepaid, and the top 3 failure reasons caused 72% of failures.

**Data basis.** Simulated. Simulated layers are labelled simulated and are never presented as a real company's data; published aggregates are sourced per row in `data/`.

**Recommendation.** Score orders before dispatch, fix address/COD checks pre-dispatch, and price prepaid incentives by break-even — a blanket discount did not pay.

**Sensitivity.** Failure rates are simulated; the pre-dispatch scoring design and break-even test are the deliverable. A blanket prepaid discount failing under stated assumptions is a genuine negative result, not a tuning artefact.

**Evidence.** [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/04-last-mile-delivery-sla-returns/dashboard/) · [Full README](README.md) · [Arabic summary](README_AR.md) · [results.json](reports/results.json) · headline figure: `reports/figures/cod_vs_prepaid.svg`

**Before acting on real operations:** replace simulated layers with the organisation's own data, refit, and re-check the sensitivity note above. Scenario riyal figures are arithmetic under stated assumptions, not guaranteed savings.
