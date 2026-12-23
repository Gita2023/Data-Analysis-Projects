# Data Analysis Projects — ORMITA Analytics Lab

**Saudi business problems, solved with data — problem first, full analysis stages, statistics that hold up, a decision at the end.**

Live dashboards: https://gita2023.github.io/Data-Analysis-Projects/ — each opens with a striking headline finding, shows the method and statistical evidence, and puts sources and limitations last.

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

The sixteen projects below start from problems Saudi businesses actually pay to solve — construction cost pressure, spare-parts pricing, Ramadan demand phases, delivery scale, rents, Saudization composition, food waste, water losses, port mix risk, Hajj/Umrah capacity, solar soiling, hotel supply, motor-insurance claims pressure, grid peak and summer heat, labour-market participation, and retail-trade cooling — each analysed only from published Saudi aggregates and real open data (GASTAT, SAMA, Mawani, ministries, SEC, NASA POWER).

Every project follows the same process, from problem to decision:

**Problem → Data → Cleaning & validation → EDA → Statistics → Modelling → Evaluation → HTML dashboard → Recommendation**

The full method is in [docs/A_TO_Z_PROCESS.md](docs/A_TO_Z_PROCESS.md), the ranked plan in [docs/PROJECT_ROADMAP.md](docs/PROJECT_ROADMAP.md), sector research in [docs/PROJECT_IDEAS.md](docs/PROJECT_IDEAS.md), and every published source in [docs/SOURCES.md](docs/SOURCES.md). The [projects index](projects/README.md) lists all sixteen with Arabic summaries and decision memos.

> Data honesty rule (rebuilt 2026-12-22): all sixteen projects use real Saudi public data only — no simulated layer anywhere. Every data row carries one source URL, a primary/secondary flag and a press-only flag; press-report-only figures are labelled as such. Where operational microdata is not public (a seller's quotes, a firm's delivery failures, unit-level transformer loading), the project is reframed to published aggregates and says plainly what public data cannot prove. No invented rows, no single forecast headline, no causal overclaim.

## Projects

| # | Project | Headline finding | Data | Dashboard |
|---|---------|------------------|------|-----------|
| 01 | [Saudi Construction Activity & Cost Indices — Early-Warning Evidence from Public Aggregates](projects/01-construction-delay-cost-early-warning/) | Construction grew 4.1% in real terms in 2025 and was 8.0% of GDP, while the December 2025 Construction Cost Index rose 1.1% year on year in both residential and non-residential sectors — with energy up 9.9%, far above the headline index. | Fully real published data (36 rows: 33 primary, 3 secondary, 0 press-only), no simulated layer | [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/01-construction-delay-cost-early-warning/dashboard/) |
| 02 | [Saudi Vehicle Fleet, Transport-Equipment Imports & Parts Regulation — Market Evidence for Pricing Decisions](projects/02-auto-parts-pricing-margin-leak/) | The registered roadworthy fleet exceeded 16.7 million vehicles at end-2025 (+5.3%), while transport equipment and parts swung from +24.3% year on year in February 2025 imports to −13.2% in June 2025 — demand base growing, supply cost volatile. | Fully real published data (27 rows: 14 primary, 13 secondary, 13 press-only), no simulated layer | [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/02-auto-parts-pricing-margin-leak/dashboard/) |
| 03 | [Ramadan Retail Demand in Saudi Arabia — SAMA Point-of-Sale Weeks by Phase and Category](projects/03-ramadan-retail-demand-forecasting/) | POS spending peaked twice, not once: SAR 17.58bn in the pre-Ramadan week (food-led) and SAR 20.10bn in Ramadan's last week (clothing/jewellery-led), then fell to SAR 10.54bn in Eid week. | Fully real published data (46 rows: 6 primary, 40 secondary, 10 press-only), no simulated layer | [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/03-ramadan-retail-demand-forecasting/dashboard/) |
| 04 | [Saudi Delivery & Parcel Logistics Aggregates — Volume, Geography and Payment Context](projects/04-last-mile-delivery-sla-returns/) | Delivery orders exceeded 409 million in 2025 (+42.1%) and parcels exceeded 230 million, with Riyadh, Makkah and the Eastern Region taking 82.1% of delivery orders (press-reported regional split). | Fully real published data (23 rows: 14 primary, 9 secondary, 9 press-only), no simulated layer | [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/04-last-mile-delivery-sla-returns/dashboard/) |
| 05 | [Saudi Real Estate Prices & Rents — Published Aggregates Monitor](projects/05-saudi-real-estate-rent-price-monitor/) | GASTAT's Real Estate Price Index swung from +4.3% year-on-year in Q1 2025 to -0.7% in Q4 2025 and +1.2% in Q3 2026, while actual housing rents in the CPI were still rising 3.3% year-on-year in November 2026 — sale prices and rents are different statistical worlds and must not be read as one number. | Fully real published data (42 rows: 29 primary, 13 secondary, 11 press-only), no simulated layer | [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/05-saudi-real-estate-rent-price-monitor/dashboard/) |
| 06 | [Saudi Private-Sector Workforce Composition & Saudization — Published Aggregates](projects/06-workforce-turnover-saudization-planning/) | Register-based (GOSI) private-sector employment reached 12,256,541 in Q2 2025, of which Saudis were 2,461,907 — a derived Saudi share of about 20.1% — even as HRSD reported 2.5 million Saudis in the private sector during 2025; headcount growth and share are different questions because non-Saudi employment grew too. | Fully real published data (41 rows: 5 primary, 36 secondary, 5 press-only), no simulated layer | [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/06-workforce-turnover-saudization-planning/dashboard/) |
| 07 | [Saudi Food Loss & Waste and Restaurant Activity — Published Aggregates](projects/07-restaurant-food-waste-menu-engineering/) | Published national aggregates put combined food loss and waste at 27.9% in 2025, down from 33.1% in 2019 (GASTAT via SPA), while restaurants and cafes took 12.4% of weekly card POS value in the week ended 5 Dec 2026 — the waste problem is measured nationally, the restaurant opportunity weekly, and neither gives a single outlet's waste rate. | Fully real published data (25 rows: 0 primary, 25 secondary, 15 press-only), no simulated layer | [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/07-restaurant-food-waste-menu-engineering/dashboard/) |
| 08 | [Saudi Water Losses (NRW) & Supply — Published Aggregates Monitor](projects/08-water-nrw-hotspots/) | Published figures put National Water Company non-revenue water at 35% in February 2026 against a 27% company target, with national losses reported at 36% in 2024 against a 15% programme target — roughly one in three cubic metres distributed is not billed, in a system where desalinated water was 50% of distributed water in 2023. | Fully real published data (27 rows: 0 primary, 27 secondary, 0 press-only), no simulated layer | [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/08-water-nrw-hotspots/dashboard/) |
| 09 | [Saudi Ports Throughput Monitor: Gateway Strength, Transshipment Risk](projects/09-saudi-ports-throughput-monitor/) | Published Mawani throughput recovered to 8.32M TEU in 2025 (+10.6% YoY) but stayed below the 2023 peak of 8.44M; the recovery is gateway-led — imports+exports grew +22.7% from 2023 to 2025 while transshipment fell −40.5%, taking its share from 38.3% to 23.2%. | Fully real published data (86 rows: 12 primary, 74 secondary, 74 press-only), no simulated layer | [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/09-saudi-ports-throughput-monitor/dashboard/) |
| 10 | [Hajj & Umrah Peak Capacity: Published Counts vs the 2030 Target](projects/10-hajj-umrah-peak-capacity-planning/) | Hajj is a fixed-date peak of about 1.7–1.8M pilgrims (1,673,230 in 2025, −8.7% vs 2024; 90.0% external, 95.3% of those by air), while Umrah from abroad reached 16.92M in 2024 against a Vision 2030 target of 30M — closing that gap by 2030 requires about 10.0%/yr compound growth (derived arithmetic, not a forecast). | Fully real published data (13 rows: 6 primary, 7 secondary, 7 press-only), no simulated layer | [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/10-hajj-umrah-peak-capacity-planning/dashboard/) |
| 11 | [Solar Cleaning Risk: Real Weather, Published Soiling Evidence](projects/11-solar-panel-cleaning-optimisation/) | The four Saudi sites all receive over 2,100 kWh/m²/yr in real NASA POWER daily data (2023–2025), but rain rarely resets dust: dry days (<1 mm) are 92–99% of days and the longest dry spell reaches 616 days at the NEOM-area point. Published evidence puts Sakaka soiling losses at 5–20% (2020–2024 study) with optimal mechanised cleaning intervals of 15 days (dry), 30 days (wet) and 18 days (yearly) — quoted from the study, not re-optimised here. | Fully real published data (28 rows: 13 primary, 15 secondary, 15 press-only) + 4,384 NASA POWER daily rows, no simulated layer | [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/11-solar-panel-cleaning-optimisation/dashboard/) |
| 12 | [Hotel RevPAR & New Supply: Published Occupancy, ADR and Pipeline](projects/12-hotel-revpar-new-supply/) | In primary GASTAT data, Saudi hotel occupancy rose to 57.3% in 2025-Q4 (from 56.0%) while ADR fell to SAR 389 (from SAR 440), so derived RevPAR (occupancy × ADR) fell 9.5% to about SAR 223 — fuller hotels, lower rate. At the same time, Knight Frank puts rooms under construction or advanced planning at 94,500, equal to 55% of the 171,650 quality-stock rooms (derived ratio). | Fully real published data (60 rows: 24 primary, 36 secondary, 36 press-only), no simulated layer | [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/12-hotel-revpar-new-supply/dashboard/) |
| 13 | [Saudi Motor Insurance: Premiums, Claims and the Settlement Clock](projects/13-motor-claims-settlement-clock/) | Saudi motor insurance moved above breakeven in 2025 — the net combined ratio rose from 87.2% (2024) to **107.3%** (2025) and was still **102.5%** in 2026-Q1. The published claims chart value grew about 22.2% (SAR 9.9bn → 12.1bn, derived from rounded chart values), faster than motor GWP growth of 12.2% (SAR 13.9bn → 15.6bn) and insured-vehicle growth of 6.8% (10.3m → 11.0m). Motor also had the highest complaint intensity of the three lines in 2025 (12.4 per 10,000 active insured). | Fully real published data (45 rows: 39 primary, 6 secondary, 3 press-only), no simulated layer | [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/13-motor-claims-settlement-clock/dashboard/) |
| 14 | [Saudi Grid Peak, Transformer Fleet and Summer Heat](projects/14-transformer-summer-overload-risk/) | Saudi grid peak load was 74.8 GW in 2024 (+5.8%, SEC primary) and a press-only-reported **77.1 GW in 2025** (+3% reported). The distribution fleet expanded about 8% in 2024 to **697,068 transformers / 378,624 MVA** (SEC primary), while real NASA POWER heat exposure concentrated in Riyadh: **92 days at or above 45°C in 2023–2025**, vs 18 in Dammam and 11 in Jeddah. Public data sizes the system and the heat; it cannot locate overloaded units. | Fully real published data (42 rows: 28 primary, 14 secondary, 14 press-only) + 3,288 NASA POWER daily rows, no simulated layer | [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/14-transformer-summer-overload-risk/dashboard/) |
| 15 | [Saudi Labour Market Monitor](projects/15-saudi-labour-market-monitor/) | Saudi unemployment fell from 7.1% (2024Q2) to 6.5% (2026Q2), but Saudi labour-force participation fell further — from a 51.5% peak (2024Q3) to 48.7% — so the Saudi employment-to-population ratio dropped 1.7 pp to 45.5%. The employment ratio fell because participation fell, so the lower unemployment rate does not mean more Saudis are working. | Fully real published data (243 rows: 216 primary, 27 secondary, 0 press-only), no simulated layer | [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/15-saudi-labour-market-monitor/dashboard/) |
| 16 | [Saudi Retail Trade Monitor](projects/16-saudi-retail-trade-monitor/) | Wholesale and retail operating-revenue growth cooled from 13.5% year-on-year in 2025Q3 to 4.0% in 2026Q3 (low: 3.2% in 2026Q2, as first published), while retail e-commerce growth fell faster — 33.9% to 6.6% — so its premium over retail revenue growth narrowed from 16.9 pp to 2.7 pp. Employees compensation growth stayed near 10% throughout. These are published growth rates moving at different speeds; they do not by themselves show why growth cooled or what happened to margins. | Fully real published data (61 rows: 48 primary, 13 secondary, 0 press-only), no simulated layer | [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/16-saudi-retail-trade-monitor/dashboard/) |
| 17 | [Inspections Dashboard — Interactive Demo](projects/17-inspections-dashboard-demo/) | Three audience levels (Quality Team, Quality Manager, Management), live filters, Build Your Report and fixed KPI definitions. Additional demo listed after the sixteen real-data projects. | **Demo data only** — illustrative, clearly labelled; not real published data | [Live demo on ORMITA](https://ormita.netlify.app/inspections-dashboard.html) |

Each project README embeds its headline figure, links the live dashboard, an Arabic summary (`README_AR.md`) and a one-page decision memo (`DECISION_MEMO.md`), and states its limitations. Numbers in READMEs and dashboards come from one `reports/results.json` per project, written by the analysis script, so they cannot drift apart.

## Earlier course work (archive)

- [Excel-Projects](Excel-Projects/) — earlier Excel course projects (tutorial datasets, labelled as such in that folder)
- [PowerBI-Projects](PowerBI-Projects/) — earlier Power BI course dashboards, including Adventure Works tutorial data

These are kept as a learning record. The sixteen projects above are the current real-data portfolio, plus one clearly labelled interactive demo (17, demo data only): Saudi-market problems, fully real published data in all sixteen projects, with no simulated layer; where microdata is not public the scope is reframed to public aggregates and the limit is stated.

## Tech stack (as actually used in this repo)

- **Analysis:** Python (pandas, NumPy, SciPy, scikit-learn), SQL (SQLite KPI queries in every project — see each project's `sql/` folder), Excel and Power BI in the archive folders
- **Statistics:** descriptive statistics, distributions, correlation, hypothesis testing with effect sizes, confidence intervals, regression, forecasting with held-out evaluation against baselines
- **Visualisation:** matplotlib (one consistent light style across all projects), standalone HTML/CSS/JavaScript dashboards
- **Reproducibility:** pinned `requirements.txt` (exact versions, Python 3.12), validation-only data scripts (nothing is generated; committed CSVs are transcribed published rows), figures regenerated by the scripts (SVG bytes can still differ between machines; reproducibility is checked on `results.json`, not SVG bytes), data-quality tests in `tests/`, and a GitHub Actions workflow ([.github/workflows/ci.yml](.github/workflows/ci.yml)) that reruns every pipeline, runs its SQL and checks `docs/SOURCES.md` is current

## How to run a project

```bash
git clone https://github.com/Gita2023/Data-Analysis-Projects.git
cd Data-Analysis-Projects
python -m venv .venv
# Windows: .venv\Scripts\activate   |   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cd projects/01-construction-delay-cost-early-warning
python data/generate_data.py   # validates the committed published-data CSV; generates nothing
python notebooks/analysis.py
```

`notebooks/` contains plain `.py` analysis scripts, not Jupyter notebooks — deliberately, so the identical code runs headlessly in CI with no notebook dependency. Dashboards are live at [https://gita2023.github.io/Data-Analysis-Projects/](https://gita2023.github.io/Data-Analysis-Projects/) and also open offline from each project's `dashboard/index.html`.

Project datasets under `projects/*/data/` are committed on purpose, so reviewers can inspect exact sourced inputs; see `.gitignore` for the policy.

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
