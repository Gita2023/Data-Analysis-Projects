# Project 5 — Saudi Real Estate Prices & Rents — Published Aggregates Monitor

## At a glance

**Headline finding:** GASTAT's Real Estate Price Index swung from +4.3% year-on-year in Q1 2025 to -0.7% in Q4 2025 and +1.2% in Q3 2026, while actual housing rents in the CPI were still rising 3.3% year-on-year in November 2026 — sale prices and rents are different statistical worlds and must not be read as one number.

**The problem:** A landlord, tenant or valuer in Saudi Arabia hears one number — "real estate is up/down X%" — and prices a contract on it. But sale prices, rents actually paid, and registered contract mix move differently, and Riyadh now has a 5-year freeze on rent increases. Pricing on the wrong index is how money is left on the table or a deal dies.

**The decision:** Before pricing, renting or valuing: check whether the property sits inside Riyadh's urban boundary (5-year freeze on rent increases from 25 Sep 2025), whether a prior Ejar contract sets a reference rent, and read the price index as national/sector direction — then anchor on documented local comparables, not a single asking price or a single headline index.

| KPI | Value | Note |
|---|---|---|
| REPI general, Q3 2026 (YoY) | **+1.2%** | Back above zero after -1.6% in Q1 2026 |
| Peak-to-trough swing | **5.9 pp** | +4.3% (Q1 2025) to -1.6% (Q1 2026) |
| CPI actual housing rents, Nov 2026 | **+3.3%** | Rents paid still rising while sale prices swung |
| Ejar contracts that are residential | **82.3%** | Sep 2024; commercial is 17.6% |

**Live dashboard:** [https://gita2023.github.io/Data-Analysis-Projects/projects/05-saudi-real-estate-rent-price-monitor/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/05-saudi-real-estate-rent-price-monitor/dashboard/) · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md) · **SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql)

![Saudi Real Estate Prices & Rents — Published Aggregates Monitor — headline figure](reports/figures/figure_1_repi_yoy_change.svg)

## What the analysis found

- The general REPI trend over 8 quarters slopes down about -0.57 pp per quarter (95% CI -1.19 to +0.04, p=0.062, R²=0.47): a cooling market, but the interval just touches zero — direction, not certainty, and the last two quarters turned back up.
- Rank tests agree on direction: Spearman rho=-0.75 (exact p=0.036) and Mann-Kendall tau=-0.61 (p=0.046) for the general index — the fall was fairly monotone until the 2026 rebound.
- Residential prices track the general index closely (Pearson r=0.85, Fisher 95% CI 0.35 to 0.97, n=8; Spearman rho=0.85), while commercial prices do not (r≈0.0, n=7) — commercial is the volatile segment (SD 5.5 pp vs 2.1 pp general) and must be priced separately.
- Residential vs commercial quarterly changes are not distinguishable by Mann-Whitney (U=21, p=0.46, rank-biserial -0.25): the segments differ in volatility and timing, not in average level over this window.
- Bootstrap 95% CI for the mean general REPI change is roughly +0.2% to +2.9% (seed 42): the average quarter in this window was still positive even though the trend fell — level and trend answer different questions.
- Rents are a different world: CPI actual rentals rose 3.3% YoY in Nov 2026, 1.6 pp above all-items inflation (1.7%), at a time when sale-price growth was near zero.

## How the analysis was done

1. **Problem** — Separate three questions clients conflate: Are sale prices rising? Are rents paid rising? What does the Riyadh freeze allow? Each gets its own series, never one blended number.
2. **Data** — 42 published aggregates: quarterly GASTAT REPI by sector/region, GASTAT CPI rent components, REGA/Ejar contract aggregates and the freeze rule — one source URL per row.
3. **Cleaning** — Aligned quarters (2024Q4–2026Q3), kept own-quarter bulletin values where later bulletins revise, flagged press-only quarters instead of silently mixing vintages.
4. **EDA** — Sector paths plotted quarter by quarter; peak (+4.3%) to trough (-1.6%) swing and the residential/commercial divergence identified before any test.
5. **Statistics** — Descriptive spread per sector, OLS trend with 95% CI, Spearman + Mann-Kendall rank trends, Pearson/Spearman correlation with Fisher CI, Mann-Whitney segment comparison, bootstrap CI for the mean (seed 42).
6. **Modelling / evaluation** — Trend model evaluated by R², residual df and whether the slope CI excludes zero; no forecast is issued from 8 quarters — the model summarises direction only.
7. **Dashboard** — Hero finding, KPI cards, sector charts plus an OLS trend chart with its 95% confidence band, statistics table in plain language.
8. **Recommendation** — Two-number pricing discipline, freeze/Ejar checks for Riyadh, separate commercial pricing, quarterly re-run.

## Statistics, in plain language

n is stated for every test. Observations are published quarterly aggregates, not property-level microdata; no causal claim (including about the Riyadh freeze) is made. Full machine-readable statistics (descriptive, OLS trends,
rank trends, correlation, group comparison, bootstrap, decomposition) are in
[`reports/results.json`](reports/results.json) under `statistics`, with the
stage list under `method_stages`.

| Test | Statistic | p-value | Effect size | Plain interpretation |
|---|---|---|---|---|
| OLS trend — general REPI (n=8 quarters) | slope -0.57 pp/quarter, 95% CI [-1.19, 0.04], R²=0.47 | 0.062 | R²=0.47 | Cooling trend of about half a point per quarter; the CI just touches zero, so read it as direction with uncertainty, not a forecast. |
| Mann-Kendall + Spearman trend — general REPI (n=8) | tau=-0.61, rho=-0.75 | MK 0.046; Spearman 0.036 | tau=-0.61 | Rank tests confirm a fairly monotone fall before the 2026 rebound, without assuming a straight line. |
| Pearson + Spearman correlation — general vs residential (n=8) | r=0.85, Fisher 95% CI [0.35, 0.97]; rho=0.85 | 0.008 | r=0.85 (large) | Residential prices move with the headline index; the headline is mostly a residential story. |
| Correlation — general vs commercial (n=7 paired quarters) | r=-0.01; rho=-0.05 | 0.983 | r≈0 (none) | Commercial prices follow their own cycle — do not price commercial assets off the general index. |
| Mann-Whitney — residential vs commercial changes | U=21 (n=8 vs 7), medians 1.35% vs 3.40% | 0.463 | rank-biserial -0.25 | No level difference between segments over this window; they differ in volatility (SD 2.9 vs 5.5 pp), not average. |
| Bootstrap 95% CI — mean general REPI change (seed 42) | mean 1.57%, CI [0.24, 2.86] | — | mean 1.57% | The average quarter was still positive even as the trend fell — level and trend are different answers. |

### Descriptive statistics

| Series | n | Mean | Median | SD | IQR | CV | Range | Unit |
|---|---:|---:|---:|---:|---:|---:|---|---|
| REPI general YoY change | 8 | 1.57 | 1.30 | 2.06 | 2.58 | 1.31 | -1.60 to 4.30 | percent |
| REPI residential YoY change | 8 | 0.85 | 1.35 | 2.94 | 3.95 | 3.46 | -3.60 to 5.10 | percent |
| REPI commercial YoY change | 7 | 2.60 | 3.40 | 5.46 | 7.25 | 2.10 | -3.20 to 11.70 | percent |

## Recommendations

1. Quote two numbers in every pricing discussion — REPI direction for sale prices and CPI actual rentals for rents paid — and never substitute one for the other.
2. For Riyadh units, verify freeze eligibility and the prior Ejar reference rent before negotiating; the 5-year freeze changes who has pricing power.
3. Price commercial assets on their own comparables: commercial REPI volatility (SD 5.5 pp) makes the general index a poor proxy (r≈0).
4. Re-run this monitor each quarter as new REPI bulletins land; treat the -0.57 pp/quarter slope as a watch indicator, and retire it if the 2026 rebound persists two more quarters.
5. For a specific unit, commission local comparable evidence (documented Ejar contracts in the district) — national aggregates set context, they cannot value a unit.

## How to run

```bash
python data/generate_data.py   # validates the committed CSV only; generates nothing
python notebooks/analysis.py   # reports/results.json + reports/figures/*.svg + dashboard/index.html
python sql/run_sql.py          # KPI queries on the published CSV
```

## Work with ORMITA

Need this analysis on your own numbers? ORMITA Analytics Solutions builds decision dashboards like this one — problem first, statistics you can defend, recommendations you can act on: [ormita.netlify.app](https://ormita.netlify.app)

## Sources & limitations

Fully real data: published Saudi public aggregates only; no simulated layer.
42 sourced rows (29 primary, 13 secondary, 11 press-only), one source URL per row in [`data/published_aggregates.csv`](data/published_aggregates.csv), retrieved 2026-12-22. Press-only rows must be verified against the primary release before operational use.

- REPI measures price change from registered transactions (base 2023), not price levels; it cannot value a specific unit.
- CPI actual rentals measure rents paid by sampled households nationally, not new-contract rents in a city or district.
- Q1-Q2 2026 REPI rows are press-reported (press_only=true) pending the primary bulletin; Q1 2025 commercial was revised in later bulletins — the own-quarter figure is kept and flagged in the source name.
- Ejar contract counts are cumulative registrations, not active leases; shares need not sum to 100% due to rounding/other categories.
- No causal claim is made about the Riyadh freeze and later index moves; timing alone does not prove effect.

- [GASTAT CPI November 2026 as reported in press](https://www.arabnews.com/business/saudi-inflation-and-wpi-story-3016508)
- [GASTAT REPI Q1 2026 as reported in press](https://economymiddleeast.com/news/saudi-real-estate-prices-rise-1-3-percent-in-q2-as-may-business-revenues-climb-11-4-percent/)
- [GASTAT REPI Q2 2026 as reported in press](https://www.arabnews.pk/node/2651585/business-economy)
- [GASTAT Real Estate Price Index Q1 2025](https://www.stats.gov.sa/documents/20117/2435267/RPI+Q1+2025+EN.pdf/6385a45f-e30d-5744-0b2d-661512e15bec?t=1744621968371)
- [GASTAT Real Estate Price Index Q1 2025 (own-quarter bulletin; later bulletins revise this figure)](https://www.stats.gov.sa/documents/20117/2435267/RPI+Q1+2025+EN.pdf/6385a45f-e30d-5744-0b2d-661512e15bec?t=1744621968371)
- [GASTAT Real Estate Price Index Q2 2025](https://stats.gov.sa/documents/20117/2435267/RPI+Q2+2025+EN+(1).pdf/7f84a535-b9f7-9eb2-917d-a4c483096144?t=1754202887510)
- [GASTAT Real Estate Price Index Q3 2025](https://stats.gov.sa/documents/20117/2435267/RPI+Q3+2025+EN.pdf/8ce33fb9-b5ce-8a8d-8b50-4ffaddd7b277)
- [GASTAT Real Estate Price Index Q3 2026](https://stats.gov.sa/documents/20117/2435267/RPI+Q3+2026-EN.pdf/bb3d3d86-89c4-d57a-c6a0-c2f0995b6312?t=1792395027642)
- [GASTAT Real Estate Price Index Q4 2024](https://stats.gov.sa/documents/20117/2435267/RPI_Q4_2024_EN.pdf_fixed_2507357/42b2b3dd-309c-91de-0117-89060f413782?version=1.0&t=1737031308603&download=true)
- [GASTAT Real Estate Price Index Q4 2025 (GASTAT news release)](https://stats.gov.sa/en/w/news/157)
- [GASTAT Real Estate Price Index Q4 2025 via secondary reproduction of bulletin](https://ent.news/2026/1/836.pdf)
- [REGA regulatory provisions for landlord-tenant relationship in Riyadh](https://rega.gov.sa/en/media-center/news-announcements/in-line-with-hrh-crown-prince-s-directive-to-take-several-measures-to-achieve-balance-in-the-real-estate-sector-in-riyadh-approval-has-been-issued-for-regulatory-provisions-aimed-at-regulating-the-relationship-between-landlords-and-tenants)
- [REGA: Ejar registers over 10 million rental contracts since launch](https://rega.gov.sa/en/media-center/news-announcements/ejar-registers-over-10-million-rental-contracts-since-launch/)
