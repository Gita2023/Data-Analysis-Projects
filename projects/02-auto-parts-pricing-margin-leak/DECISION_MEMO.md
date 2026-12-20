# Decision memo — Auto Parts Pricing & Margin Leak

**Problem.** See the framing in [README.md](README.md).

**Finding.** Only 33.5% of simulated SKUs were priced in-market; discount leakage was SAR 138,843 and lost-quote value SAR 1.73M.

**Data basis.** Simulated. Simulated layers are labelled simulated and are never presented as a real company's data; published aggregates are sourced per row in `data/`.

**Recommendation.** Reprice out-of-market SKUs first, gate flash offers on margin, and treat cash and credit as separate price lists.

**Sensitivity.** Win-rate and leakage figures recover the generator's price-elasticity assumptions; the repricing workflow and market-index method transfer to real quote data, the riyal amounts do not.

**Evidence.** [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/02-auto-parts-pricing-margin-leak/dashboard/) · [Full README](README.md) · [Arabic summary](README_AR.md) · [results.json](reports/results.json) · headline figure: `reports/figures/price_index_distribution.svg`

**Before acting on real operations:** replace simulated layers with the organisation's own data, refit, and re-check the sensitivity note above. Scenario riyal figures are arithmetic under stated assumptions, not guaranteed savings.
