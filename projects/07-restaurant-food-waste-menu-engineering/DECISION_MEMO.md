# Decision memo — Project 7 — Saudi Food Loss & Waste and Restaurant Activity — Published Aggregates

## Finding

Published national aggregates put combined food loss and waste at 27.9% in 2025, down from 33.1% in 2019 (GASTAT via SPA), while restaurants and cafes took 12.4% of weekly card POS value in the week ended 5 Dec 2026 — the waste problem is measured nationally, the restaurant opportunity weekly, and neither gives a single outlet's waste rate.

## The problem

A Saudi restaurant operator knows food is wasted but not how much money is on the table, where it leaks (loss before the kitchen vs waste after it), or whether the national improvement is fast enough. National aggregates cannot rank menu items — but they can size the prize and set the baseline the outlet must beat.

## The decision

Use the national rates to size the prize and set a measurement baseline, then measure inside the outlet: waste by reason and item, food cost per cover, and channel margin from the operator's own POS — public aggregates cannot rank menu items or branches.

| KPI | Value | Note |
|---|---|---|
| Combined food loss + waste, 2025 | **27.9%** | Down from 33.1% in 2019 |
| Improvement 2019 → 2025 | **-5.2 pp** | Waste contributed ~60% of the fall, loss ~40% |
| Per person per year (study estimate) | **184 kg** | Targeted commodities; cost ≈ SAR 40.4bn/year |
| Restaurants & cafes share of weekly POS value | **12.4%** | Week ended 5 Dec 2026, card payments |

## Evidence

- Combined loss+waste fell from 33.1% (2019) to 27.9% (2025): -5.2 pp, -15.7% relative, a two-point slope of -0.87 pp/year (CAGR -2.8%/year). With n=2 published points, no CI or p-value is estimable — the slope is arithmetic, not inference, and is labelled as such.
- Decomposition: food waste (18.9% → 15.8%, -3.1 pp) delivered about 60% of the improvement; food loss (14.2% → 12.1%, -2.1 pp) about 40%. Waste is still the bigger component — 56.6% of the combined rate in 2025.
- Waste exceeds loss in both published years (Mann-Whitney on the 2 vs 2 component rates: U=0, exact p=0.33, rank-biserial -1.0): the direction is consistent, the tiny n cannot prove it — exactly why outlet-level measurement matters.
- Halving the 2025 rate by 2030 would need about -2.79 pp/year (CAGR -12.9%/year) — roughly 3.2× the observed 2019–2025 pace. That gap, not the headline improvement, is the planning number (scenario arithmetic; the programme target's baseline is stated separately in sources).
- Per-capita figures converge on scale, not precision: 184 kg/person/year in the SAGO study (105 waste + 78 loss, rounding) and 105 kg household-only in UNEP — different definitions, never averaged here.
- Demand context: restaurants and cafes took 12.4% of weekly card POS value (≈SAR 1.97bn) in the week ended 5 Dec 2026 vs 11.9% (≈SAR 1.99bn) in May 2026 — share up, value flat across two non-comparable weeks; no trend is claimed from n=2.
- Bootstrap 95% CI for the mean component rate (loss and waste, 2019 and 2025, n=4, seed 42) is roughly 13.0% to 17.7% — a spread summary of four published aggregates, not a sampling interval for any outlet.

### Statistics, in plain language

Honest small-n statistics: several series have only n=2 published points, so guards replace p-values where inference is impossible. Observations are national aggregates (secondary/press-reported; details in the final section), not outlet microdata; no causal claim is made.

| Test | Statistic | p-value | Effect size | Plain interpretation |
|---|---|---|---|---|
| OLS trend — combined rate, 2019→2025 (n=2) | slope -0.87 pp/year; CAGR -2.8%/year | — (guarded) | -5.2 pp total | Two published points give exact slope arithmetic; CI, p and R² are not estimable (0 residual df) and are reported as null, not invented. |
| Spearman / Mann-Kendall direction — combined rate (n=2) | rho=-1, tau=-1 | — (guarded) | direction: down | Direction only at n=2; no significance is claimed. |
| Correlation — loss vs waste rate (n=2 years) | r=1 (trivial at n=2) | — (guarded) | not estimable | Both components fell together, but two points always correlate perfectly; Fisher CI is not estimable. |
| Mann-Whitney — loss vs waste rates (n=2 vs 2) | U=0, medians 13.2% vs 17.4% | 0.333 | rank-biserial -1.0 | Waste exceeds loss in both years (maximal effect), but n=2 per group cannot reach significance — measure at outlet level. |
| Bootstrap 95% CI — mean component rate (n=4, seed 42) | mean 15.2%, CI [13.0, 17.7] | — | mean 15.2% | Spread of the four published component aggregates; not a sampling interval for any single outlet. |
| Decomposition — who delivered the -5.2 pp? | waste 60%, loss 40%; waste is 56.6% of the 2025 combined rate | — | waste ≈ 60% of improvement | Waste-side fixes delivered most progress and remain the bigger target. |

## Recommendation

1. Size the prize with the national baseline (27.9% combined; waste the larger share), then set the outlet target as a rate to beat — and measure waste by reason and item weekly from POS + waste logs.
2. Attack waste first (plate/buffet/prep) since it is ~57% of the combined rate, but track loss (spoilage, storage, receiving) separately — they have different owners and fixes.
3. Plan on the required pace, not the historical pace: closing to half the 2025 rate by 2030 needs ~3.2× the 2019–2025 improvement rate.
4. Report food cost per cover alongside waste kg: a falling waste rate with rising covers can still mean rising absolute waste and cost.
5. Do not benchmark a single outlet against 184 kg/person or SAR 40.4bn directly — those are national study scopes; build the outlet baseline first, then compare direction.

## What to measure next (inside the organisation)

The public aggregates set context and a baseline. The operational decision
needs the organisation's own records at the unit the public data cannot see
(contract, employee, outlet/item, or district-metered area), measured with
the same definitions as the published series where possible.

## Work with ORMITA

Need this analysis on your own numbers? ORMITA Analytics Solutions builds decision dashboards like this one — problem first, statistics you can defend, recommendations you can act on: [ormita.netlify.app](https://ormita.netlify.app)

## Sources & limitations

Fully real data: published Saudi public aggregates only; no simulated layer.
25 sourced rows (0 primary, 25 secondary, 15 press-only), one source URL per row in [`data/published_aggregates.csv`](data/published_aggregates.csv), retrieved 2026-12-22. Press-only rows must be verified against the primary release before operational use.

- Definitions differ: GASTAT combined loss+waste %, SAGO per-capita kg over targeted commodities, and UNEP household-only kg are not interchangeable and are never averaged here.
- Several headline figures are press-reported (press_only=true); verify against the primary GASTAT/GFSA release before operational use.
- POS shares cover card payments in the stated week only — not cash, not delivery-platform orders, and not a full year.
- Cost figures (e.g. SAR 40.4bn) are study estimates with stated scope, not audited national accounts.
- No causal claim links restaurant activity to waste levels from these aggregates.

- [GASTAT Food Security Statistics 2025, via SPA release](https://www.spa.gov.sa/en/N2751913)
- [GASTAT Structural Business Statistics 2025, via secondary summary](https://www.qoyod.com/en/reports/saudi-structural-business-statistics/)
- [GFSA field study cited in peer-reviewed article](https://link.springer.com/article/10.1007/s43621-025-02040-9)
- [GFSA field study cited in peer-reviewed article (105+78=183; published total 184, rounding)](https://link.springer.com/article/10.1007/s43621-025-02040-9)
- [National Program to Reduce Food Loss and Waste, cited in study](https://www.thefreelibrary.com/Quantifying+Food+Loss+and+Waste+in+Saudi+Arabia.-a0811449331)
- [Quantifying Food Loss and Waste in Saudi Arabia (MEWA/SAGO-funded study)](https://www.thefreelibrary.com/Quantifying+Food+Loss+and+Waste+in+Saudi+Arabia.-a0811449331)
- [SAGO field study as reported in press](https://gulfnews.com/world/gulf/saudi/saudi-arabia-accounts-for-50-of-global-food-waste-united-nations-data-shows-1.100413238)
- [SAMA weekly POS data as reported in press (card payments only)](https://www.argaam.com/en/article/articledetail/id/1903249)
- [SAMA weekly POS data as reported in press (card payments only)](https://www.argaam.com/en/article/articledetail/id/1959834)
- [UNEP Food Waste Index Report 2024, via secondary table](https://arccjournals.com/blogs/guest-post/food-waste-in-the-gcc)
