# 02 — Saudi Vehicle Fleet, Transport-Equipment Imports & Parts Regulation — Market Evidence for Pricing Decisions

## At a glance

**Headline finding:** The registered roadworthy fleet exceeded 16.7 million vehicles at end-2025 (+5.3%), while transport equipment and parts swung from +24.3% year on year in February 2025 imports to −13.2% in June 2025 — demand base growing, supply cost volatile.

**Data:** Fully real published data, no simulated layer. 27 rows in
[`data/published_aggregates.csv`](data/published_aggregates.csv)
(14 primary, 13 secondary, 13 press-only).
Every row carries one source URL, a primary/secondary flag and a press-only flag.

**Decision:** Price with fitment/availability gates and short quote validity tied to replacement cost; the 14-day rare-parts rule makes lead-time promises a regulated commitment, not a sales tactic.

**SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql) (run `python sql/run_sql.py`) ·
**Live dashboard:** [https://gita2023.github.io/Data-Analysis-Projects/projects/02-auto-parts-pricing-margin-leak/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/02-auto-parts-pricing-margin-leak/dashboard/) ·
**Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md)

![Headline figure](reports/figures/fleet_series.svg)

## Scope (honest reframing)

Vehicle fleet size/composition, new registrations, transport-equipment-and-parts import shares and growth, and Ministry of Commerce spare-parts availability rules. It contains no seller-level prices, quotes, win rates or margins: those are not published, so no margin-leak rate is estimated.

## Findings (published data only)

- Fleet: more than 16.7m registered roadworthy vehicles at end-2025, +5.3% year on year; private registration 71.2%, private transport 20.0%, public transport 4.4%.
- New registrations about 1.1m in 2025, +3.6%; valid driving licences more than 11.3m (press-reported).
- Imports: transport equipment and parts were 15.4% of imports in Feb 2025 (+24.3% yoy), 12.5% in Jun 2025 (−13.2% yoy), 13.4% in Q2 2025 (+12.1% yoy), and 13.6% for full-year 2025 (+3.6%, press-reported).
- The February-to-June swing in year-on-year import growth is 37.5 percentage points — a descriptive change between two published months, not a price movement.
- Regulation: agents must keep required spare parts continuously available at reasonable prices; rare-demand parts within 14 days of consumer request (exceptions for specially manufactured parts agreed in writing).

Descriptive first-to-last changes for repeated series are computed in
[`reports/results.json`](reports/results.json). No correlation is reported
(series too short / not paired at a common frequency) and no single forecast
headline is quoted. Nothing here is a causal claim.

## Limitations

- No public SKU price, quote, conversion or margin data: pricing rules here are a decision framework to calibrate on internal data, not measured market rates.
- Import category is 'transportation equipment and parts' (HS section), broader than aftermarket spare parts; it must not be read as a parts price index.
- Fleet totals published as 'more than 16.7 million' are stored at the stated floor; the 2022–2025 fleet series is secondary press reporting and rounded.
- Regulation rows state the rule (e.g. 14 days for rare-demand parts), not measured compliance.

## Sources

- [primary] GASTAT International Trade February 2025 — https://www.stats.gov.sa/documents/20117/2435267/ITR_FEB2025A.pdf_fixed_2982106/8e6109a5-3cc1-ec50-4279-1748f0b318d5?t=1745417485840
- [primary] GASTAT International Trade June 2025 — https://www.stats.gov.sa/documents/20117/2435267/ITR+Jun+2025+AR.pdf/be3b4980-916d-f29f-9c28-5df94a7d41a5?t=1756018366498
- [primary] GASTAT International Trade Q2 2025 — https://www.stats.gov.sa/documents/20117/2435267/ITR+Q2+2025+EN.pdf/7456e2e8-1b52-fefb-2427-b291514788ae?t=1756018080829
- [primary] GASTAT Road Transport Statistics 2025 — https://stats.gov.sa/documents/20117/2435281/Road+Transport+Statistics++2025_AR.pdf/d08ebcbd-730b-b5eb-60d5-53a0213f798c?t=1793612597230
- [primary] Ministry of Commerce, maintenance, spare-parts provision and manufacturing-quality warranty rules — https://mc.gov.sa/regapis?siteURL=https://regulations.mc.gov.sa/&dt=01041448121716&lng=ar&op=Download&isInline=false&attId=028a3602-2963-43de-bda5-ac7b00a95e9a&display=true
- [secondary, press-only] SPA report of GASTAT Road Transport Statistics 2025 (press report only) — https://www.spa.gov.sa/en/N2718753
- [secondary, press-only] Saudi Shopper summary of GASTAT vehicle fleet series (press report only) — https://saudishopper.com.sa/en/vehicles-in-saudi-arabia-gastat-report-2025/
- [secondary, press-only] Zawya report of GASTAT International Merchandise Trade 2025 (press report only) — https://www.zawya.com/en/economy/gcc/saudi-non-oil-exports-surge-19-in-2025-petzdbzu

## How to run

```bash
python data/generate_data.py   # validates the committed CSV only; generates nothing
python notebooks/analysis.py   # results.json, figures, dashboard/index.html
python sql/run_sql.py          # SQL KPI queries against the published CSV (SQLite)
# then open dashboard/index.html (works offline)
```

## Skills demonstrated

Real published-data curation with per-row source URLs and primary/secondary
and press-only flags; descriptive change/share analysis with stated limits;
SQL KPI queries against the published CSV; standalone offline HTML dashboard;
Arabic summary; reproducible pipeline with no simulated layer.
