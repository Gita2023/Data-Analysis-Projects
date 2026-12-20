# Project 5 — Saudi Real Estate Rent & Price Monitor

## At a glance

**Headline finding:** Median apartment sale price was SAR 5,150/m² in Riyadh vs SAR 3,345/m² in Jeddah (simulated microdata calibrated to published GASTAT/REGA aggregates); gross yields were 5.6–5.8%.

**Data:** Mixed: published aggregates + simulated microdata. Simulated layers are labelled simulated everywhere they appear and are never presented as a real company's data.

**Decision:** Negotiate inside a hedonic price interval by city × tier × type and check yield against financing cost.

**Live dashboard:** [https://gita2023.github.io/Data-Analysis-Projects/projects/05-saudi-real-estate-rent-price-monitor/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/05-saudi-real-estate-rent-price-monitor/dashboard/) · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md)

![Saudi Real Estate Rent & Price Monitor — headline figure](reports/figures/gross_yield_by_city_type.svg)

> **Sensitivity — what is assumed vs robust:** City rankings are anchored to published aggregates; hedonic R² (0.94–0.95) is optimistic because simulated prices are generated from the same attributes the model fits. Use intervals, not point estimates.

**Pain:** rents and prices move at different speeds by city, district and
property type, yet tenants, landlords and small investors decide on anecdotes.
**Evidence → decision → impact:** price from SAR/m² by city × tier × type,
check gross yield against financing cost, and negotiate inside a hedonic
interval instead of around a single asking price.

> ⚠ **Labelling:** microdata is **simulated** (7,922 clean fictional records,
> 2023–2025, seed 42) calibrated to published aggregates. The published layer
> is real: GASTAT REPI year-on-year changes Q1–Q4 2025 (official releases;
> Q4 via SPA) and REGA/Ejar-based Q1 2026 city levels via secondary reporting,
> transcribed with sources in [data/published_aggregates.csv](data/published_aggregates.csv).
> Real transaction/lease microdata is not openly downloadable (REGA platform
> requires Nafath sign-in), so none is used or scraped. See
> [data/README.md](data/README.md) for the ETL design that replaces the
> simulated layer with real feeds.

## Questions

1. What does a square metre cost to buy and to rent, by city and type?
2. How have city prices moved quarter by quarter — and does the national
   index hide opposite city stories?
3. What gross yield does each city/type offer, and where is rent unaffordable?
4. What drives price (hedonic model), and what is a given property worth
   within an honest interval?

## Headline findings (simulated microdata, calibrated)

- **City gap is the story:** median apartment sale SAR **5,150/m² Riyadh**
  (95% CI 5,020–5,266) vs **3,345 Jeddah**, 3,027 Dammam/Khobar, 3,625
  Makkah, 2,961 Madinah. Rent SAR/m²/yr: Riyadh **298** vs Jeddah **187**
  (Mann-Whitney p ≈ 4×10⁻⁸², rank-biserial −0.44).
- **Hedonic-adjusted quarterly index** (2023Q1=100): Riyadh peaks ~130 in
  2025Q1 then cools to **123.4** by 2025Q4; Dammam/Khobar drifts to **94.7**;
  Jeddah ends **105.0**. Simulated 2025 growth: Riyadh −0.6%, Jeddah +2.3%,
  Eastern −0.1% — directionally consistent with published GASTAT cooling
  (national +4.3% YoY Q1 2025 → −0.7% Q4 2025; Riyadh region +10.7% and
  Eastern −5.5% in Q1 2025), not a measurement of it.
- **Gross yields** cluster 5.6–5.8% for apartments across cities (villas
  4.1–4.8%) before vacancy, service charges and fees — price and rent
  premiums largely cancel, so yield alone rarely justifies the Riyadh premium.
- **District tier dominates within cities:** prime +64% vs suburban median
  SAR/m², central +22%, emerging −21%.
- **Affordability:** median Riyadh apartment rent SAR 39,332/yr is **41% of
  income at SAR 8k/month**, 27% at 12k, 18% at 18k (stated income scenarios).
  Jeddah median SAR 25,368/yr is 26% / 18% / 12% at the same incomes.
- Bigger homes cost less per metre (Spearman area vs SAR/m² ρ = −0.07):
  compare total price and SAR/m² together.

## Hedonic model

Log-price regression (area, rooms, age, furnished, city, tier, type, quarter),
held-out: **sale R² 0.94**, MAE SAR 141,552; **rent R² 0.95**, MAE SAR
9,803/yr. Largest sale effects: retail +103% and office +54% vs apartment
baseline type mix, Riyadh +62% vs baseline city, prime tier +31%, emerging
−35%, villa −16% per the model's reference coding. High R² partly reflects
simulated data's clean causal structure — real listings would fit worse, and
the README/dashboard say so.

Example: Riyadh central 120 m² apartment, 3 rooms, 5 years old, unfurnished →
estimated rent **SAR 39,905/yr**, 80% interval SAR 31,788–50,094. The
dashboard calculator exposes the same model interactively.

## Decision rules

1. Compare SAR/m² within city × tier × type; medians, not means.
2. Gross yield must clear financing + vacancy + maintenance, or appreciation
   is doing all the work — state it.
3. Track city indices separately; national flat can hide Riyadh up / East down.
4. Negotiate inside the hedonic interval; an asking price above the interval
   needs a feature the model can't see (view, finishing, exact location).
5. Rent-to-income >30% at your band = affordability flag.

## A-to-Z process used

Problem framing → published-aggregate research → simulated microdata with
documented calibration → cleaning log → SAR/m² standardisation → KPIs with
bootstrap CIs → hedonic-adjusted city indices → Mann-Whitney/Kruskal-Wallis
with effect sizes → hedonic regression + valuation calculator → yield &
affordability scenarios → standalone HTML dashboard. Method detail:
[../../docs/A_TO_Z_PROCESS.md](../../docs/A_TO_Z_PROCESS.md).

## How to run

```bash
pip install -r ../../requirements.txt
python data/generate_data.py     # regenerate simulated + published CSVs (seed 42)
python notebooks/analysis.py     # KPIs, indices, tests, hedonic model, figures, dashboard data
# then open dashboard/index.html in a browser (works offline)
```

## Limitations & real deployment

Simulated microdata demonstrates method, not market levels; district tiers are
fictional groupings, not real districts; yields are gross; the hedonic fit is
optimistic versus real listings. Real deployment: quarterly ETL of GASTAT REPI
tables and REGA rental indicators, Ministry of Justice aggregates where
published, Arabic/English header harmonisation, source-stamped tidy tables,
and aggregate-level reporting unless lawful microdata access is granted
(design in [data/README.md](data/README.md)).

## Skills demonstrated

Open-data research and honest real-vs-simulated labelling, ETL design,
index construction (hedonic-adjusted), bootstrap CIs, non-parametric tests
with effect sizes, hedonic regression with interpretable % effects, yield and
affordability analysis, interactive HTML dashboard with a working calculator.
