# Data Analysis Projects — ORMITA Analytics Lab

**Data analytics projects solving real business problems in Saudi Arabia — Python analysis, statistics, and HTML dashboards, end to end.**

By **Mohamed Sameer** — Data Analyst / Power BI Developer based in Saudi Arabia.

- 3+ years in data analytics & BI (freelance since 2023): Power BI, DAX, Power Query, SQL, Python/Pandas, Excel
- IBM Data Analyst Professional Certificate
- 15+ years in civil engineering, inspection and operations in Saudi Arabia and Sudan — the domain edge behind the construction and operations projects here
- Portfolio: [ORMITA Analytics Solutions](https://ormita.netlify.app)
- LinkedIn: [Mohamed Sameer](https://www.linkedin.com/in/mohamedssameer)

## Why this repo exists

Most portfolio projects analyse tutorial datasets. These projects start from problems Saudi businesses actually pay to solve: construction projects finishing late and over budget, spare-parts pricing that leaks margin, Ramadan demand that breaks inventory plans, deliveries that miss their SLA, rents that move faster than spreadsheets, workforce turnover that threatens Saudization ratios, water networks losing a third of supply before it is billed, ports whose headline growth hides transshipment risk, desert solar plants losing output to dust between cleans, hotels absorbing a record room-supply pipeline without giving growth back in discounting, motor claims stalling between inspection, estimate approval, workshop queues and parts waits, and distribution transformers overloading as air-conditioning drives summer peak higher every year.

Every project follows the same clear process, from problem to decision:

**Problem → Data → Cleaning & validation → EDA → Statistics → Modelling → Evaluation → HTML dashboard → Recommendation**

The full method is documented in [docs/A_TO_Z_PROCESS.md](docs/A_TO_Z_PROCESS.md), the ranked project plan is in [docs/PROJECT_ROADMAP.md](docs/PROJECT_ROADMAP.md), and sector research for future projects is in [docs/PROJECT_IDEAS_PHASE2.md](docs/PROJECT_IDEAS_PHASE2.md).

> Data honesty rule: every project uses public/open data or clearly labelled simulated data designed to mirror a real Saudi business process. Simulated data is never presented as a real company's data, and no results are invented.

## Projects

| # | Project | Saudi business problem | Core methods | Status |
|---|---------|------------------------|--------------|--------|
| 1 | [Construction Delay & Cost Early Warning](projects/01-construction-delay-cost-early-warning/) | Projects overrun time and budget; managers see it too late | EDA, hypothesis tests, regression, risk scoring, anomaly detection | ✅ Complete |
| 2 | [Auto Parts Pricing & Margin Leak](projects/02-auto-parts-pricing-margin-leak/) | Wrong price vs market, cash vs credit, lost quotes | Market price index, ABC classification, elasticity modelling, margin-leak accounting | ✅ Complete |
| 3 | [Ramadan Retail Demand Forecasting](projects/03-ramadan-retail-demand-forecasting/) | Seasonal demand spikes cause stockouts and waste | Hijri-aware forecasting, seasonality decomposition, inventory simulation | ✅ Complete |
| 4 | [Last-Mile Delivery SLA & Returns](projects/04-last-mile-delivery-sla-returns/) | Late deliveries, failed COD orders, costly returns | Cohort analysis, logistic regression, root-cause analysis | ✅ Complete |
| 5 | [Saudi Real Estate Rent & Price Monitor](projects/05-saudi-real-estate-rent-price-monitor/) | Rents/prices move by city and district; decisions need evidence | Published GASTAT/REGA aggregates + calibrated simulated microdata, hedonic-adjusted indices, hedonic regression, yield analysis | ✅ Complete |
| 6 | [Workforce Turnover & Saudization Planning](projects/06-workforce-turnover-saudization-planning/) | Turnover destabilises Nitaqat ratios and hiring plans | Kaplan-Meier cohorts, fairness-audited logistic model, Nitaqat scenario simulation | ✅ Complete |
| 7 | [Restaurant Food Waste & Menu Engineering](projects/07-restaurant-food-waste-menu-engineering/) | Waste, menu mix and delivery commissions leak margin invisibly | Menu-engineering matrix, waste-driver regression, demand forecasting, newsvendor prep quantities, savings scenarios | ✅ Complete |
| 8 | [Water NRW Hotspots](projects/08-water-nrw-hotspots/) | Non-revenue water far above target; crews need district-level priorities | IWA water balance, Pareto hotspot ranking, driver regression, anomaly detection, intervention scenarios | ✅ Complete |
| 9 | [Saudi Ports Throughput Monitor](projects/09-saudi-ports-throughput-monitor/) | Headline TEU growth hides volatile transshipment vs durable gateway cargo | Published Mawani aggregates + labelled simulated port layer, reconciliation, structural-break test, forecast comparison, shock scenarios | ✅ Complete |
| 10 | [Hajj & Umrah Peak-Capacity Planning](projects/10-hajj-umrah-peak-capacity-planning/) | Ramadan/Hajj demand concentration overwhelms check-in, buses and rooms at peak hours | Published GASTAT/PEP aggregates + simulated operations, Erlang-C staffing, queue simulation, scenario analysis | ✅ Complete |
| 11 | [Solar Panel Cleaning Optimisation](projects/11-solar-panel-cleaning-optimisation/) | Dust soiling cuts PV output; cleaning costs money and scarce desert water | Real NASA POWER irradiance (4 Saudi sites) + simulated plant operations, soiling-rate regression, cleaning-interval optimisation, water-constraint and sensitivity analysis | ✅ Complete |
| 12 | [Hotel RevPAR and New Supply Absorption](projects/12-hotel-revpar-new-supply/) | Record room-supply pipeline; which cities absorb new rooms without discounting RevPAR away | Published GASTAT/DataSaudi/Knight Frank aggregates + calibrated simulated hotel panel, RevPAR decomposition, supply-absorption and elasticity analysis, supply-scenario forecasts with break-evens | ✅ Complete |
| 13 | [Motor Claims Settlement Clock](projects/13-motor-claims-settlement-clock/) | Motor claims stall between inspection, approval, workshop queue and parts wait; complaints follow the tail | Published Insurance Authority/SAMA aggregates + labelled simulated claim lifecycle, stage decomposition, bottleneck Pareto, Kaplan-Meier time-to-settle, leakage-safe breach model, operations scenarios | ✅ Complete |
| 14 | [Transformer Summer Overload Risk](projects/14-transformer-summer-overload-risk/) | Cooling-driven summer peak overloads a minority of distribution transformers; which units first, and which intervention per riyal | Published SEC/Saudi Energy/GASTAT aggregates + real NASA POWER temperature + labelled simulated fleet, thermal ageing/loss-of-life, temperature-load forecasting, leakage-safe overload risk ranking, intervention scenarios | ✅ Complete |

## Earlier work in this repo

- [Excel-Projects](Excel-Projects/) — Excel data analysis projects
- [PowerBI-Projects](PowerBI-Projects/) — Power BI dashboards and reports

Fourteen projects are complete, from construction and pricing to water-network leakage, Saudi ports throughput, Hajj/Umrah peak-capacity planning, solar panel cleaning optimisation, hotel RevPAR under new supply, the motor claims settlement clock and transformer summer overload risk. They build on that foundation with Python, statistics and HTML dashboards.

## Tech stack

- **Analysis:** Python (pandas, NumPy, SciPy, scikit-learn), SQL, Excel
- **Statistics:** descriptive statistics, distributions, correlation, hypothesis testing, confidence intervals, regression, forecasting, clustering, A/B testing
- **Visualisation:** matplotlib, seaborn, Plotly, Power BI
- **Dashboards:** standalone HTML/CSS/JavaScript (open in any browser, no server needed)
- **Reproducibility:** pinned `requirements.txt`, scripted data generation with fixed seeds, documented assumptions

## How to run a project

```bash
git clone https://github.com/Gita2023/Data-Analysis-Projects.git
cd Data-Analysis-Projects
python -m venv .venv
# Windows: .venv\Scripts\activate   |   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Then open the project folder, read its README, run the analysis script/notebook, and open `dashboard/index.html` in your browser.

## Repository structure

```
Data-Analysis-Projects/
├── README.md                  ← you are here
├── docs/
│   ├── A_TO_Z_PROCESS.md      ← the end-to-end method used in every project
│   ├── PROJECT_ROADMAP.md     ← ranked projects and why each one matters
│   └── PROJECT_IDEAS_PHASE2.md ← all-sector research for the next projects
├── projects/
│   ├── 01-construction-delay-cost-early-warning/
│   ├── 02-auto-parts-pricing-margin-leak/
│   ├── 03-ramadan-retail-demand-forecasting/
│   ├── 04-last-mile-delivery-sla-returns/
│   ├── 05-saudi-real-estate-rent-price-monitor/
│   ├── 06-workforce-turnover-saudization-planning/
│   ├── 07-restaurant-food-waste-menu-engineering/
│   ├── 08-water-nrw-hotspots/
│   ├── 09-saudi-ports-throughput-monitor/
│   ├── 10-hajj-umrah-peak-capacity-planning/
│   ├── 11-solar-panel-cleaning-optimisation/
│   ├── 12-hotel-revpar-new-supply/
│   ├── 13-motor-claims-settlement-clock/
│   └── 14-transformer-summer-overload-risk/
└── templates/
    └── project_template/      ← reusable README, Python and dashboard templates
```

## Contact

- Portfolio: https://ormita.netlify.app
- LinkedIn: https://www.linkedin.com/in/mohamedssameer

Open to Data Analyst / Power BI Developer roles in Saudi Arabia and remote roles open to Saudi-based candidates.
