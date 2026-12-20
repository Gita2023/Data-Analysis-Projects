# Decision memo — Construction Delay & Cost Early Warning

**Problem.** See the framing in [README.md](README.md).

**Finding.** 65.0% of simulated projects finished late and 56.9% over budget; midpoint progress was the strongest early-warning signal (Spearman ρ = −0.71).

**Data basis.** Simulated (benchmark-calibrated). Simulated layers are labelled simulated and are never presented as a real company's data; published aggregates are sourced per row in `data/`.

**Recommendation.** Review projects at midpoint against progress, change-order and material-delay triggers, not at month-end.

**Sensitivity.** The AUC 0.97 early-warning score is an upper bound: midpoint progress in the generator is partly derived from final delay, so a real deployment must re-estimate it on completed-project history. Driver rankings are more robust than the headline AUC.

**Evidence.** [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/01-construction-delay-cost-early-warning/dashboard/) · [Full README](README.md) · [Arabic summary](README_AR.md) · [results.json](reports/results.json) · headline figure: `reports/figures/delay_distribution.svg`

**Before acting on real operations:** replace simulated layers with the organisation's own data, refit, and re-check the sensitivity note above. Scenario riyal figures are arithmetic under stated assumptions, not guaranteed savings.
