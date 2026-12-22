# 12 — Hotel RevPAR & New Supply: Fuller Hotels, Lower Rate

## At a glance

## The problem and the decision

In primary GASTAT data, Saudi hotel occupancy rose to 57.3% in 2025-Q4 (from 56.0%) while ADR fell to SAR 389 (from SAR 440), so derived RevPAR (occupancy × ADR) fell 9.5% to about SAR 223 — fuller hotels, lower rate. At the same time, Knight Frank puts rooms under construction or advanced planning at 94,500, equal to 55% of the 171,650 quality-stock rooms (derived ratio). **Decision:** underwrite new supply against rate pressure, not occupancy growth. No single RevPAR forecast is quoted because published levels differ by definition across sources.

**Dashboard:** [dashboard/index.html](dashboard/index.html) · live: https://gita2023.github.io/Data-Analysis-Projects/projects/12-hotel-revpar-new-supply/dashboard/

## Findings

- Log decomposition: occupancy added +2.3 log points, ADR subtracted −12.3, net −10.0 — the RevPAR fall is ~84% a rate story.
- Tourists 2025 (DataSaudi, primary): 123.0M total — 29.3M inbound, 93.3M domestic; religious purpose 48.3% of inbound. Demand volume is not the constraint the published data identify.
- Regions 2025, all licensed facilities (secondary): Makkah 380,346 rooms, 52% occupancy, RevPAR SAR 196; Madinah 76,642 rooms, 73%, SAR 310; Riyadh 57,677 rooms, 62%, SAR 295. Identity checks (occupancy × ADR) match published RevPAR within SAR 1.6 (rounding).
- Supply (Knight Frank, primary): quality stock 171,650 rooms (Sep 2025), 94,500 under construction/advanced planning (26.4% of the 358,000 planned at all stages; derived), holy-city mega-projects over 252,000 planned rooms (≈70% of planned, derived).
- City 2025 (JLL via secondary): Makkah ADR SAR 683 / 64% occupancy; Jeddah SAR 617 / 64%; Madinah SAR 458 / 76%.

![GASTAT Q4](reports/figures/gastat_q4_occupancy_adr.svg)
![RevPAR decomposition](reports/figures/revpar_decomposition.svg)
![Occupancy vs ADR scatter](reports/figures/occupancy_adr_scatter.svg)
![RevPAR by region](reports/figures/revpar_by_region.svg)
![Supply pipeline](reports/figures/supply_pipeline.svg)
![City ADR occupancy](reports/figures/city_adr_occupancy.svg)

## How the analysis was done

1. **Frame the decision** — underwrite on occupancy growth or rate resilience, within each source's own definition.
2. **Collect published aggregates only** — 60 rows, one source URL plus `source_type`/`press_only` flags per row. Fully real published data, no simulated layer; no simulated hotel panel, definitions never blended.
3. **Reconcile identities** — RevPAR = occupancy × ADR checked per region; residuals reported as rounding.
4. **Describe within definitions** — region and city distributions kept separate.
5. **Test what tiny cross-sections allow** — OLS/correlation on n=3 declared descriptive, Fisher CI undefined at n=3, chi-square composition effect, bootstrap (seed 42), Q4 trend not estimable from 2 points.
6. **Decompose** — RevPAR log decomposition; pipeline by stage and holy-city share.
7. **Decide with limits stated** — sources and limitations close this document.

## Statistics, in plain language

Full block in `reports/results.json` under `statistics` (stages under `method_stages`).

- **Regions descriptive (n=3, secondary):** occupancy median 62% (52–73%), RevPAR median SAR 295 (SAR 196–310), rooms CV 106% — Makkah's scale dominates. Bootstrap 95% CI for median RevPAR spans SAR [196, 310]: a warning against quoting a single "Saudi RevPAR".
- **GASTAT Q4 trend (n=2):** occupancy +1.3 pp, ADR −SAR 51; OLS CI/p/R², Spearman and Mann-Kendall are not estimable from 2 points and are declared as such.
- **Correlation, region occupancy vs RevPAR (n=3):** Pearson r=0.91 (p=0.274), Spearman rho=1.00 (exact permutation p=0.333), Fisher CI undefined at n=3. Directionally occupancy-led; inference is not supported.
- **Correlation, region rooms vs RevPAR (n=3):** r=−0.98 (p=0.111), rho=−0.50 — the largest room base has the lowest RevPAR in this cross-section; no causal supply claim follows.
- **Group test (chi-square occupied-room composition across regions):** Cramer's V=0.15, occupancy range 21 pp. The p-value is not sampling inference on room-stock counts; the occupancy gap is the effect. Mann-Whitney across region/city definitions is deliberately not run.
- **CAGR/decomposition:** licensed facilities +34.2% YoY Q4-to-Q4 (GASTAT primary, count not rooms); advanced pipeline is 26.4% of planned and 55.1% of quality stock (derived ratios).

## Recommendations

1. Stress-test openings at flat-to-falling ADR even if occupancy holds.
2. Differentiate by market: Madinah occupancy-led, Makkah volume-heavy with the largest room base and lowest occupancy, Riyadh rate-led.
3. Phase exposure by pipeline stage and city: most planned rooms are not yet advanced and concentrate in holy-city mega-projects.
4. Re-verify secondary city/region figures against primary Ministry/GASTAT releases before committing capital.

**Want this analysis for your operation?** ORMITA Analytics Solutions — https://ormita.netlify.app

## Skills demonstrated

Multi-source published-data harmonisation without blending definitions; RevPAR identity checks and log decomposition; honest tiny-cross-section statistics; supply-pipeline ratios; per-row provenance flags; SQL KPI queries; standalone offline dashboard; Arabic summary.

## Run it

```bash
python data/generate_data.py   # validates only: schema, sourcing flags, no simulated files
python notebooks/analysis.py   # statistics -> reports/results.json, figures, dashboard/index.html
python sql/run_sql.py          # SQL KPI queries against the published CSV
```

**SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql) · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md) · **Data:** [data/README.md](data/README.md)

## Sources & limitations

**Data:** fully real published data, no simulated layer. `data/published_aggregates.csv`: 60 rows (24 primary GASTAT/DataSaudi/Knight Frank, 36 secondary/press-only JLL/Ministry/AJ&Co reporting), one source URL per row with `source_type` and `press_only` flags. Sources cover different universes and are never blended.

- GASTAT Tourism Establishments Statistics Q4 2025 (primary) — https://stats.gov.sa/documents/20117/2435281/Tourism+Establishments+Statistics+Q4+of+2025+EN.pdf/08283ea6-b020-e20e-a0c8-e8b6c0539eaf?t=1775958820923
- DataSaudi tourism sector page (primary) — https://datasaudi.sa/en/sector/tourism
- Knight Frank The Saudi Report, hospitality (primary) — https://www.knightfrank.ae/newsroom/article/2026/2/the-saudi-report-part-2-hospitality
- JLL / Ministry of Tourism figures via Hotelier Middle East (secondary, press-only) — https://dev.hoteliermiddleeast.com/saudi-arabia/what-2025-data-says-about-western-saudi-hotel-performance
- AJ&Co analysis of Ministry of Tourism 2025 data (secondary, press-only) — https://ajcosa.com/project/the-hospitality-sector-in-the-saudi-market/

**Limitations:** occupancy/ADR/RevPAR levels are not comparable across sources (GASTAT licensed establishments vs Knight Frank quality stock vs secondary licensed-facility sets); compare within a source only. 36 of 60 rows are secondary/press-only (flagged per row). Pipeline rooms are announced/planned supply, not openings; per-project timing is not published here. Derived RevPAR, log decomposition and pipeline ratios are arithmetic on published rounded inputs, labelled derived. No causal claim that new supply caused ADR/RevPAR moves, and no blended RevPAR forecast.
