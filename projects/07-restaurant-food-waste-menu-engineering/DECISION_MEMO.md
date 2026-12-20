# Decision memo — Restaurant Food Waste & Menu Engineering

**Problem.** See the framing in [README.md](README.md).

**Finding.** Waste cost SAR 1.53M/year (11.8% of food purchases) in the simulated 3-branch group; 12 Star items carried 46.4% of revenue and delivery margin was 34.5% vs 62.5% dine-in/takeaway.

**Data basis.** Simulated. Simulated layers are labelled simulated and are never presented as a real company's data; published aggregates are sourced per row in `data/`.

**Recommendation.** Cut overproduction and plate waste first (56% of the waste bill), protect Stars, and reprice or re-engineer delivery-only items.

**Sensitivity.** Savings are labelled scenarios (a 20% waste cut ≈ SAR 307k/year under stated assumptions), never guaranteed. Menu-engineering classes depend on the simulated cost structure; rerun on real POS and waste logs.

**Evidence.** [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/07-restaurant-food-waste-menu-engineering/dashboard/) · [Full README](README.md) · [Arabic summary](README_AR.md) · [results.json](reports/results.json) · headline figure: `reports/figures/waste_by_reason.svg`

**Before acting on real operations:** replace simulated layers with the organisation's own data, refit, and re-check the sensitivity note above. Scenario riyal figures are arithmetic under stated assumptions, not guaranteed savings.
