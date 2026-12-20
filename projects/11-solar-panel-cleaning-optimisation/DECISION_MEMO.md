# Decision memo — Solar Panel Cleaning Optimisation

**Problem.** See the framing in [README.md](README.md).

**Finding.** Monthly cleaning lost 4.58% of yield to soiling (SAR 2.95M/year) at the simulated 300 MWp plant driven by real NASA POWER weather; the optimised seasonal schedule gained SAR 748,439/year vs monthly.

**Data basis.** Mixed: real NASA POWER weather + simulated plant. Simulated layers are labelled simulated and are never presented as a real company's data; published aggregates are sourced per row in `data/`.

**Recommendation.** Clean on a seasonal interval (≈11 days in spring, ≈25 in winter), not a fixed monthly calendar.

**Sensitivity.** Irradiance is real; soiling rates, cleaning cost and tariff are stated assumptions, and the optimum moves from 23 days at SAR 60/MWh to 9 days at SAR 300/MWh — see the sensitivity analysis before quoting a single interval.

**Evidence.** [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/11-solar-panel-cleaning-optimisation/dashboard/) · [Full README](README.md) · [Arabic summary](README_AR.md) · [results.json](reports/results.json) · headline figure: `reports/figures/cost_curve.svg`

**Before acting on real operations:** replace simulated layers with the organisation's own data, refit, and re-check the sensitivity note above. Scenario riyal figures are arithmetic under stated assumptions, not guaranteed savings.
