# Data Analysis Projects — ORMITA Analytics Lab

**Data analytics projects solving real business problems in Saudi Arabia — Python analysis, statistics, SQL and HTML dashboards, end to end.**

By **Mohamed Sameer** — Data Analyst / Power BI Developer based in Saudi Arabia.

- 3+ years in data analytics & BI (freelance since 2023): Power BI, DAX, Power Query, SQL, Python/Pandas, Excel
- IBM Data Analyst Professional Certificate
- 15+ years in civil engineering, inspection and operations in Saudi Arabia and Sudan — the domain edge behind the construction and operations projects here
- Portfolio: [ORMITA Analytics Solutions](https://ormita.netlify.app)
- Engineering services & container-home plans: [ORMITA Engineering](https://ormita.netlify.app/engineering.html)
- Arabic guide: [Power BI dashboards in Saudi Arabia](https://ormita.netlify.app/power-bi-dashboards-saudi-guide.html)
- LinkedIn: [Mohamed Sameer](https://www.linkedin.com/in/mohamedssameer)
- **Live dashboards:** [https://gita2023.github.io/Data-Analysis-Projects/](https://gita2023.github.io/Data-Analysis-Projects/)

## Why this repo exists

The sixteen projects below start from problems Saudi businesses actually pay to solve: construction projects finishing late and over budget, spare-parts pricing that leaks margin, Ramadan demand that breaks inventory plans, deliveries that miss their SLA, rents that move faster than spreadsheets, workforce turnover that threatens Saudization ratios, water networks losing a third of supply before it is billed, ports whose headline growth hides transshipment risk, desert solar plants losing output to dust between cleans, hotels absorbing a record room-supply pipeline, motor claims stalling between inspection and parts waits, distribution transformers overloading as air-conditioning drives summer peak higher every year, and a Saudi unemployment rate that improves while participation falls.

Every project follows the same process, from problem to decision:

**Problem → Data → Cleaning & validation → EDA → Statistics → Modelling → Evaluation → HTML dashboard → Recommendation**

The full method is in [docs/A_TO_Z_PROCESS.md](docs/A_TO_Z_PROCESS.md), the ranked plan in [docs/PROJECT_ROADMAP.md](docs/PROJECT_ROADMAP.md), sector research in [docs/PROJECT_IDEAS.md](docs/PROJECT_IDEAS.md), and every published source in [docs/SOURCES.md](docs/SOURCES.md). The [projects index](projects/README.md) lists all sixteen with Arabic summaries and decision memos.

> Data honesty rule: every project uses published/open data, clearly labelled simulated data designed to mirror a real Saudi business process, or a labelled mix of the two. Simulated data is never presented as a real company's data, and no results are invented. Each README leads with a sensitivity note stating which conclusions are assumed by the generator and which are robust — read it before quoting a headline number, because simulated models partly recover the rules built into their generators.

## Projects

| # | Project | Headline finding | Data | Dashboard |
|---|---------|------------------|------|-----------|
| 01 | [Construction Delay & Cost Early Warning](projects/01-construction-delay-cost-early-warning/) | 65.0% of simulated projects finished late and 56.9% over budget; midpoint progress was the strongest early-warning signal (Spearman ρ = −0.71). | Simulated (benchmark-calibrated) | [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/01-construction-delay-cost-early-warning/dashboard/) |
| 02 | [Auto Parts Pricing & Margin Leak](projects/02-auto-parts-pricing-margin-leak/) | Only 33.5% of simulated SKUs were priced in-market; discount leakage was SAR 138,843 and lost-quote value SAR 1.73M. | Simulated | [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/02-auto-parts-pricing-margin-leak/dashboard/) |
| 03 | [Ramadan Retail Demand Forecasting](projects/03-ramadan-retail-demand-forecasting/) | Ramadan uplift reached +84.6% for dates & Ramadan foods; a Hijri-aware calendar model cut hold-out MAPE to 13.5% vs ~29–33% for baselines. | Simulated | [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/03-ramadan-retail-demand-forecasting/dashboard/) |
| 04 | [Last-Mile Delivery SLA & Returns](projects/04-last-mile-delivery-sla-returns/) | On-time delivery was 62.3%; COD orders failed at 19.5% vs 6.7% prepaid, and the top 3 failure reasons caused 72% of failures. | Simulated | [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/04-last-mile-delivery-sla-returns/dashboard/) |
| 05 | [Saudi Real Estate Rent & Price Monitor](projects/05-saudi-real-estate-rent-price-monitor/) | Median apartment sale price was SAR 5,150/m² in Riyadh vs SAR 3,345/m² in Jeddah (simulated microdata calibrated to published GASTAT/REGA aggregates); gross yields were 5.6–5.8%. | Mixed: published aggregates + simulated microdata | [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/05-saudi-real-estate-rent-price-monitor/dashboard/) |
| 06 | [Workforce Turnover & Saudization Planning](projects/06-workforce-turnover-saudization-planning/) | Simulated turnover was 21.3%; 29.2% of leavers exited within 12 months, and retention alone barely moved the 36.4% Saudization ratio without targeted Saudi hiring (scenario: 44.2%). | Simulated | [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/06-workforce-turnover-saudization-planning/dashboard/) |
| 07 | [Restaurant Food Waste & Menu Engineering](projects/07-restaurant-food-waste-menu-engineering/) | Waste cost SAR 1.53M/year (11.8% of food purchases) in the simulated 3-branch group; 12 Star items carried 46.4% of revenue and delivery margin was 34.5% vs 62.5% dine-in/takeaway. | Simulated | [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/07-restaurant-food-waste-menu-engineering/dashboard/) |
| 08 | [Water NRW Hotspots](projects/08-water-nrw-hotspots/) | Non-revenue water was 30.2% of input in the simulated network; the top 10 of 84 DMAs held 43.4% of real losses, and pressure management was cheapest at SAR 0.31/m³ saved. | Simulated (context: published national figures) | [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/08-water-nrw-hotspots/dashboard/) |
| 09 | [Saudi Ports Throughput Monitor: Gateway Strength, Transshipment Risk](projects/09-saudi-ports-throughput-monitor/) | Published Mawani throughput was 8.32M TEU in 2025 (+10.6% YoY) but below the 2023 peak; transshipment share fell from 38.3% to 23.2% while gateway cargo grew 22.7% (2023–2025). | Mixed: published Mawani aggregates + simulated port layer | [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/09-saudi-ports-throughput-monitor/dashboard/) |
| 10 | [Hajj & Umrah Peak-Capacity Planning](projects/10-hajj-umrah-peak-capacity-planning/) | Simulated peak demand reached 12,182 guests/day at Hajj vs 4,204 normal; night-shift check-in was the bottleneck (34 desks needed at 01:00 vs 18 rostered). | Mixed: published aggregates + simulated operations | [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/10-hajj-umrah-peak-capacity-planning/dashboard/) |
| 11 | [Solar Panel Cleaning Optimisation](projects/11-solar-panel-cleaning-optimisation/) | Monthly cleaning lost 4.58% of yield to soiling (SAR 2.95M/year) at the simulated 300 MWp plant driven by real NASA POWER weather; the optimised seasonal schedule gained SAR 748,439/year vs monthly. | Mixed: real NASA POWER weather + simulated plant | [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/11-solar-panel-cleaning-optimisation/dashboard/) |
| 12 | [Hotel RevPAR and New Supply Absorption](projects/12-hotel-revpar-new-supply/) | 2025 simulated RevPAR was SAR 433 in Makkah, 417 in Jeddah, 392 in Riyadh and 361 in Madinah; Riyadh's supply-absorption gap was −4.5pp and its 2028 base-case RevPAR (SAR 370) fell below break-even. | Mixed: published aggregates + simulated hotel panel | [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/12-hotel-revpar-new-supply/dashboard/) |
| 13 | [Motor Claims Settlement Clock](projects/13-motor-claims-settlement-clock/) | Median FNOL→payment was 15.7 days (p90 30.3) in the simulated claim lifecycle; parts wait was the largest bottleneck and import-parts claims took 24.1 vs 12.5 days in-stock. | Mixed: published aggregates + simulated claim lifecycle | [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/13-motor-claims-settlement-clock/dashboard/) |
| 14 | [Transformer Summer Overload Risk](projects/14-transformer-summer-overload-risk/) | Simulated units overloaded at least once in summer rose from 4.6% (2023) to 16.2% (2025); the hottest decile caused 92.0% of thermal ageing. | Mixed: published aggregates + real NASA POWER temperature + simulated fleet | [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/14-transformer-summer-overload-risk/dashboard/) |
| 15 | [Saudi Labour Market Monitor](projects/15-saudi-labour-market-monitor/) | Saudi unemployment fell 7.1% (2024Q2) to 6.5% (2026Q2), but Saudi participation fell from a 51.5% peak to 48.7%, so the Saudi employment ratio dropped 1.7 pp to 45.5% — the lower unemployment rate does not mean more Saudis are working. | Fully real: GASTAT Labour Force Survey Table 1 (216 primary rows, 27 secondary-flagged for 2026Q2), no simulated layer | [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/15-saudi-labour-market-monitor/dashboard/) |
| 16 | [Saudi Retail Trade Monitor](projects/16-saudi-retail-trade-monitor/) | Wholesale/retail revenue growth cooled 13.5% YoY (2025Q3) to 4.0% (2026Q3) while retail e-commerce growth fell 33.9% to 6.6%, narrowing its premium over retail revenue growth from 16.9 pp to 2.7 pp; compensation growth stayed near 10%. | Fully real: GASTAT Wholesale and Retail Trade bulletins (48 primary rows, 13 secondary-flagged for 2026Q2), no simulated layer | [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/16-saudi-retail-trade-monitor/dashboard/) |

Each project README embeds its headline figure, links the live dashboard, an Arabic summary (`README_AR.md`) and a one-page decision memo (`DECISION_MEMO.md`), and states its limitations. Numbers in READMEs and dashboards come from one `reports/results.json` per project, written by the analysis script, so they cannot drift apart.

## Earlier course work (archive)

- [Excel-Projects](Excel-Projects/) — earlier Excel course projects (tutorial datasets, labelled as such in that folder)
- [PowerBI-Projects](PowerBI-Projects/) — earlier Power BI course dashboards, including Adventure Works tutorial data

These are kept as a learning record. The sixteen projects above are the current portfolio: Saudi-market problems, published aggregates where available, labelled simulation where operational data is not open, and two fully real-data projects (15, 16) with no simulated layer.

## Tech stack (as actually used in this repo)

- **Analysis:** Python (pandas, NumPy, SciPy, scikit-learn), SQL (SQLite KPI queries in every project — see each project's `sql/` folder), Excel and Power BI in the archive folders
- **Statistics:** descriptive statistics, distributions, correlation, hypothesis testing with effect sizes, confidence intervals, regression, forecasting with held-out evaluation against baselines
- **Visualisation:** matplotlib (one consistent light style across all projects), standalone HTML/CSS/JavaScript dashboards
- **Reproducibility:** pinned `requirements.txt` (exact versions, Python 3.12), scripted data generation with fixed seeds, figures regenerated by the scripts (SVG bytes can still differ between machines; reproducibility is checked on `results.json`, not SVG bytes), data-quality tests in `tests/`, and a GitHub Actions workflow ([.github/workflows/ci.yml](.github/workflows/ci.yml)) that reruns every pipeline, runs its SQL and checks `docs/SOURCES.md` is current

## How to run a project

```bash
git clone https://github.com/Gita2023/Data-Analysis-Projects.git
cd Data-Analysis-Projects
python -m venv .venv
# Windows: .venv\Scripts\activate   |   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cd projects/01-construction-delay-cost-early-warning
python data/generate_data.py
python notebooks/analysis.py
```

`notebooks/` contains plain `.py` analysis scripts, not Jupyter notebooks — deliberately, so the identical code runs headlessly in CI with no notebook dependency. Dashboards are live at [https://gita2023.github.io/Data-Analysis-Projects/](https://gita2023.github.io/Data-Analysis-Projects/) and also open offline from each project's `dashboard/index.html`.

Project datasets under `projects/*/data/` are committed on purpose, including a few multi-MB simulated CSVs, so reviewers can inspect exact inputs without rerunning generators; see `.gitignore` for the policy.

## Repository structure

```
Data-Analysis-Projects/
├── README.md                  ← you are here
├── index.html                 ← live-dashboard landing page (GitHub Pages)
├── docs/                      ← method, roadmap, sector research, sources
├── projects/                  ← 16 projects, see projects/README.md
├── tests/                     ← data-quality and packaging checks
├── Excel-Projects/            ← earlier course work (archive)
├── PowerBI-Projects/          ← earlier course work (archive)
└── templates/project_template/
```

## Contact

- Portfolio: https://ormita.netlify.app
- LinkedIn: https://www.linkedin.com/in/mohamedssameer

Open to Data Analyst / Power BI Developer roles in Saudi Arabia and remote roles open to Saudi-based candidates.
