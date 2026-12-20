# Decision memo — Hajj & Umrah Peak-Capacity Planning

**Problem.** See the framing in [README.md](README.md).

**Finding.** Simulated peak demand reached 12,182 guests/day at Hajj vs 4,204 normal; night-shift check-in was the bottleneck (34 desks needed at 01:00 vs 18 rostered).

**Data basis.** Mixed: published aggregates + simulated operations. Simulated layers are labelled simulated and are never presented as a real company's data; published aggregates are sourced per row in `data/`.

**Recommendation.** Staff the 01:00 check-in peak or move 40% of guests to digital pre-check-in; buses were not the binding constraint.

**Sensitivity.** Capacity arithmetic (Erlang-C) is exact given arrival assumptions; arrival profiles are simulated for a fictional cluster. No pilgrim profiling or nationality modelling is used.

**Evidence.** [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/10-hajj-umrah-peak-capacity-planning/dashboard/) · [Full README](README.md) · [Arabic summary](README_AR.md) · [results.json](reports/results.json) · headline figure: `reports/figures/guests_by_period.svg`

**Before acting on real operations:** replace simulated layers with the organisation's own data, refit, and re-check the sensitivity note above. Scenario riyal figures are arithmetic under stated assumptions, not guaranteed savings.
