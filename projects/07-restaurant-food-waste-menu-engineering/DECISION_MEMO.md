# Decision memo — Project 7: Saudi Food Loss & Waste and Restaurant Activity — Published Aggregates

**Data:** Fully real published Saudi public aggregates (25 rows:
0 primary, 25 secondary, 15 press-only; one source URL per row).
No simulated layer.

## Finding

Published national aggregates put combined food loss and waste at 27.9% in 2025, down from 33.1% in 2019 (GASTAT via SPA), while restaurants and cafes took 12.4% of weekly card POS value in the week ended 5 Dec 2026 — the waste problem is measured nationally, the restaurant opportunity weekly, and neither gives a single outlet's waste rate.

## Scope — what public aggregates can and cannot answer

Published Saudi food loss/waste facts (GASTAT/GFSA/SAGO/UNEP aggregates, each with its own definition) plus restaurant-sector activity aggregates (SAMA POS shares via press, GASTAT structural business statistics). No menu-item, branch or waste-log analysis: that requires an operator's own POS and waste records.

## Recommendation

Use the national rates to size the prize and set a measurement baseline, then measure inside the outlet: waste by reason and item, food cost per cover, and channel margin from the operator's own POS — public aggregates cannot rank menu items or branches.

## What to measure next (inside the organisation)

The public aggregates set context and a baseline. The operational decision
needs the organisation's own records at the unit the public data cannot see
(contract, employee, outlet/item, or district-metered area), measured with
the same definitions as the published series where possible.

## Limitations

- Definitions differ: GASTAT combined loss+waste %, SAGO per-capita kg over targeted commodities, and UNEP household-only kg are not interchangeable and are never averaged here.
- Several headline figures are press-reported (press_only=true); verify against the primary GASTAT/GFSA release before operational use.
- POS shares cover card payments in the stated week only — not cash, not delivery-platform orders, and not a full year.
- Cost figures (e.g. SAR 40.4bn) are study estimates with stated scope, not audited national accounts.
- No causal claim links restaurant activity to waste levels from these aggregates.

## Sources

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
