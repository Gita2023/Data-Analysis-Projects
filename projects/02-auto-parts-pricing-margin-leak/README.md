# 02 — Saudi Auto-Parts Pricing — Growing Fleet, Volatile Supply, Where Margin Leaks

## At a glance

**37.5pp — swing in import growth in four months (+24.3% Feb → −13.2% Jun 2025).** The fleet that buys parts grows steadily; the cost of supplying them does not. Quote validity is where margin leaks.

**Headline finding:** The registered roadworthy fleet exceeded 16.7 million vehicles at end-2025 (+5.3%), while transport equipment and parts swung from +24.3% year on year in February 2025 imports to −13.2% in June 2025 — demand base growing, supply cost volatile.

**Decision:** Price with fitment/availability gates and short quote validity tied to replacement cost; the 14-day rare-parts rule makes lead-time promises a regulated commitment, not a sales tactic.

**SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql) (run `python sql/run_sql.py`) ·
**Live dashboard:** [https://gita2023.github.io/Data-Analysis-Projects/projects/02-auto-parts-pricing-margin-leak/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/02-auto-parts-pricing-margin-leak/dashboard/) ·
**Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md)

![Headline figure](reports/figures/fleet_series.svg)

## The business problem

A Saudi parts seller quotes today and delivers weeks later, while replacement cost swings with import conditions and the vehicle parc keeps growing. How long can a quote safely stay open, where does availability risk sit, and what does the 14-day rare-parts rule force into the promise?

Vehicle fleet size/composition, new registrations, transport-equipment-and-parts import shares and growth, and Ministry of Commerce spare-parts availability rules. It contains no seller-level prices, quotes, win rates or margins: those are not published, so no margin-leak rate is estimated.

## How the analysis was done

1. **Problem** — Framed as a quote-validity and availability decision under volatile replacement cost and a growing vehicle parc.
2. **Data** — 27 published aggregates: GASTAT road-transport and international-trade releases, fleet series, and Ministry of Commerce spare-parts rules.
3. **Cleaning / validation** — Flag/source validation per row; 'more than' fleet kept at floor; monthly, quarterly and annual import figures kept labelled by period — never silently pooled as one frequency.
4. **EDA** — Fleet level/composition, import share vs growth across published periods, Feb–Jun swing, registration mix concentration.
5. **Statistics** — Descriptive statistics; OLS fleet trend with slope CI/p/R²; Spearman and Mann-Kendall time trend; Pearson/Spearman import share vs growth with Fisher CI; Mann-Whitney monthly vs aggregated-period growth; bootstrap CI for mean import growth.
6. **Modelling / evaluation** — Fleet trend model evaluated by R², residual SD and CI width at n=4 — strong fit, wide interval, stated plainly. Import correlation flagged as mixed-frequency (month/quarter/year) and descriptive only.
7. **Dashboard** — Hero swing figure, KPI cards, fleet/import charts, trend-with-95%-CI chart, method stages, statistics table, recommendations; sources and limitations last.
8. **Recommendation** — Short replacement-cost-linked quote validity, fitment/availability gates, and lead-time promises built around the 14-day rule.

## Statistics

- Fleet 2022–2025 (n=4): mean 15.4325m, median 15.37m, SD 1.0934, CV 0.0708; CAGR 5.4692%/yr, increments [0.6, 1.02, 0.85]m.
- OLS fleet trend: slope +0.843m/yr (95% CI [0.5957, 1.0903], p=0.005, R²=0.9908, residual SD 0.1285m).
- Mann-Kendall tau=1.0 (exact p=0.083, n=4 — the smallest p achievable at this n); Spearman rho=1.0.
- Import share vs growth (n=4, mixed frequency): Pearson r=0.9142 (p=0.086, Fisher 95% CI [-0.3862, 0.9982]), Spearman rho=0.8 (p=0.333).
- Import growth descriptive (n=4): mean 6.7%, median 7.85%, SD 15.7537pp, range 37.5pp; bootstrap mean 95% CI [-6.875, 19.125] (seed 20261222) — volatility, not level, is the pricing risk.
- Mann-Whitney monthly vs aggregated growth: U=2.0, p=1.000, rank-biserial r=0.0 (2 vs 2, no power — reported with that label).

| Test | Statistic | p | Effect size | n | Interpretation |
|---|---|---|---|---|---|
| OLS fleet trend 2022-2025 | slope m/yr = 0.843 | 0.005 | R-squared = 0.9908 | 4 | About +0.843m vehicles a year (95% CI [0.5957, 1.0903]) — demand base growth you can plan stock depth against, with n=4 precision limits. |
| Mann-Kendall / Spearman time trend, fleet | tau = 1 | 0.083 | Spearman rho = 1 | 4 | Perfectly monotonic growth in the published series; at n=4 the exact p cannot go below 0.083, so direction is clear, formal significance is capped by sample size. |
| Pearson/Spearman: import share vs import growth | r = 0.9142 | 0.086 | Spearman rho = 0.8 | 4 | Share and growth move together in these 4 mixed-frequency periods (Fisher 95% CI [-0.3862, 0.9982]) — descriptive co-movement, not a pricing elasticity. |
| Mann-Whitney: monthly vs quarterly/annual import growth | U = 2 | 1.000 | rank-biserial r = 0 | 2 vs 2 | No detectable difference — monthly figures are simply more extreme in both directions, which is exactly why quote validity should be short. |
| Bootstrap 95% CI, mean import growth | mean % = 6.7 | — | 95% CI = -6.875 to 19.125 | 4 | The interval straddles zero: average import growth tells you nothing safe to price on — the swing, not the mean, is the risk. |

| Series | n | Mean | Median | SD | IQR | CV | Min–Max |
|---|---|---|---|---|---|---|---|
| Registered fleet 2022-2025 (press-reported series) (million vehicles) | 4 | 15.43 | 15.37 | 1.093 | 1.383 | 0.0708 | 14.26–16.73 |
| Transport equipment & parts import growth, published periods (percent yoy) | 4 | 6.7 | 7.85 | 15.75 | 15.75 | 2.351 | -13.2–24.3 |
| Transport equipment & parts share of imports, published periods (percent) | 4 | 13.72 | 13.5 | 1.215 | 0.875 | 0.0885 | 12.5–15.4 |

Aggregates are not microdata: n is stated for every test, effect sizes and
intervals are reported alongside p-values, and nothing here is a causal claim.
Full machine-readable output: [`reports/results.json`](reports/results.json)
(`statistics` and `method_stages` keys).

## Findings

- Fleet: more than 16.7m registered roadworthy vehicles at end-2025, +5.3% year on year; private registration 71.2%, private transport 20.0%, public transport 4.4%.
- New registrations about 1.1m in 2025, +3.6%; valid driving licences more than 11.3m (press-reported).
- Imports: transport equipment and parts were 15.4% of imports in Feb 2025 (+24.3% yoy), 12.5% in Jun 2025 (−13.2% yoy), 13.4% in Q2 2025 (+12.1% yoy), and 13.6% for full-year 2025 (+3.6%, press-reported).
- The February-to-June swing in year-on-year import growth is 37.5 percentage points — a descriptive change between two published months, not a price movement.
- Regulation: agents must keep required spare parts continuously available at reasonable prices; rare-demand parts within 14 days of consumer request (exceptions for specially manufactured parts agreed in writing).

## Recommendation & impact

- **Shorten quote validity, tie it to replacement cost.** With a 37.5pp import-growth swing inside four months, long fixed quotes donate margin. Re-price on supplier confirmation, not on the calendar.
- **Gate quotes on fitment and availability first.** Private vehicles are 71.2% of the parc — depth in fast-moving private fitments beats breadth; check stock/lead time before price.
- **Build the 14-day rule into the promise.** Rare-demand parts must be provided within 14 days; quote lead times you can evidence, with the written-exception route for special manufacture.

Want this method applied to your own internal data? **ORMITA Analytics
Solutions** — [https://ormita.netlify.app](https://ormita.netlify.app)

## How to run

```bash
python data/generate_data.py   # validates the committed CSV only; generates nothing
python notebooks/analysis.py   # results.json, figures, dashboard, README/memo
python sql/run_sql.py          # SQL KPI queries against the published CSV (SQLite)
# then open dashboard/index.html (works offline)
```

## Skills demonstrated

Problem framing and decision design; published-data curation and validation;
EDA; descriptive statistics, OLS with confidence intervals, rank and
correlation tests with effect sizes, bootstrap intervals and growth
decomposition (stdlib, fixed seed, reproducible); SQL KPI queries; standalone
offline HTML dashboard; Arabic summary.

## Sources & limitations

Fully real published data, no simulated layer. 27 rows in
[`data/published_aggregates.csv`](data/published_aggregates.csv)
(14 primary, 13 secondary,
13 press-only). Every row carries one source URL, a
primary/secondary flag and a press-only flag.

- No public SKU price, quote, conversion or margin data: pricing rules here are a decision framework to calibrate on internal data, not measured market rates.
- Import category is 'transportation equipment and parts' (HS section), broader than aftermarket spare parts; it must not be read as a parts price index.
- Fleet totals published as 'more than 16.7 million' are stored at the stated floor; the 2022–2025 fleet series is secondary press reporting and rounded.
- Regulation rows state the rule (e.g. 14 days for rare-demand parts), not measured compliance.

Import share vs growth correlation uses 4 published periods of mixed frequency (Feb, Jun, Q2, full-year 2025) and is descriptive only; it is not a price elasticity. No single forecast headline is quoted; public aggregates here describe published periods only, and every statistic states its n.

- [primary] GASTAT International Trade February 2025 — https://www.stats.gov.sa/documents/20117/2435267/ITR_FEB2025A.pdf_fixed_2982106/8e6109a5-3cc1-ec50-4279-1748f0b318d5?t=1745417485840
- [primary] GASTAT International Trade June 2025 — https://www.stats.gov.sa/documents/20117/2435267/ITR+Jun+2025+AR.pdf/be3b4980-916d-f29f-9c28-5df94a7d41a5?t=1756018366498
- [primary] GASTAT International Trade Q2 2025 — https://www.stats.gov.sa/documents/20117/2435267/ITR+Q2+2025+EN.pdf/7456e2e8-1b52-fefb-2427-b291514788ae?t=1756018080829
- [primary] GASTAT Road Transport Statistics 2025 — https://stats.gov.sa/documents/20117/2435281/Road+Transport+Statistics++2025_AR.pdf/d08ebcbd-730b-b5eb-60d5-53a0213f798c?t=1793612597230
- [primary] Ministry of Commerce, maintenance, spare-parts provision and manufacturing-quality warranty rules — https://mc.gov.sa/regapis?siteURL=https://regulations.mc.gov.sa/&dt=01041448121716&lng=ar&op=Download&isInline=false&attId=028a3602-2963-43de-bda5-ac7b00a95e9a&display=true
- [secondary, press-only] SPA report of GASTAT Road Transport Statistics 2025 (press report only) — https://www.spa.gov.sa/en/N2718753
- [secondary, press-only] Saudi Shopper summary of GASTAT vehicle fleet series (press report only) — https://saudishopper.com.sa/en/vehicles-in-saudi-arabia-gastat-report-2025/
- [secondary, press-only] Zawya report of GASTAT International Merchandise Trade 2025 (press report only) — https://www.zawya.com/en/economy/gcc/saudi-non-oil-exports-surge-19-in-2025-petzdbzu
