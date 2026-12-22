# Project Roadmap

> **2026-12-22 rebuild:** superseded — all 16 projects rebuilt to real public data only; dataset strategies below are historical.


Six projects, ranked by **Saudi market demand** and **Mohamed's unfair advantage** (15+ years civil/engineering and operations, category-pricing work, Power BI/Python/SQL). Each project follows the [A-to-Z process](A_TO_Z_PROCESS.md): Python analysis with statistics, ending in a standalone HTML dashboard and ranked recommendations.

Data honesty rule for all six: public/open data or clearly labelled simulated data. Never a real company's data, never invented results.

---

## 1. Construction Delay & Cost Early Warning ⭐ Flagship

- **Problem:** Saudi construction projects routinely overrun schedule and budget — published studies report around 64% of projects exceeding planned time and 53% exceeding cost — and managers usually see the overrun after it is expensive to fix. Change orders, slow approvals, material delays and weak progress tracking are recurring causes.
- **Who has it:** contractors, consultants, PMOs, project-controls teams, developers — the same world as Mohamed's 15+ years of inspection/supervision and Primavera P6 training.
- **Dataset strategy:** simulated portfolio of ~120 building/infrastructure projects (planned vs actual duration/cost, change orders, NCRs, inspection pass rates, material delays, contractor, region, project type), generated with documented rules and a fixed seed. Benchmark ranges informed by published Saudi studies, cited in the project README.
- **Python methods:** EDA; descriptive stats and distributions of overrun %; correlation; hypothesis tests (overrun by project type/contractor); multiple regression for delay drivers; logistic regression risk score for "overrun > 20%"; anomaly flags for projects drifting from plan; confidence intervals on portfolio KPIs.
- **HTML dashboard:** portfolio KPI cards (on-time %, average overrun, cost at risk), overrun distribution, driver chart, project risk table with traffic lights, filters by region/type/contractor.
- **What hiring managers see:** domain credibility no bootcamp portfolio has, statistics used properly, and a dashboard a PMO could actually run weekly. Directly relevant to Power BI/project-controls roles in engineering firms.

## 2. Auto Parts Pricing & Margin Leak

- **Problem:** spare-parts sellers lose quotes and margin because prices are set without market evidence: agency vs aftermarket vs used (tashleeh) channels price the same part number very differently, cash and credit prices diverge, and slow-moving stock ties up cash.
- **Who has it:** parts distributors, workshops, e-commerce sellers (Salla/Zid stores), category/pricing analysts — mirrors Mohamed's category-pricing dashboard work.
- **Dataset strategy:** simulated catalogue of ~2,000 SKUs with part numbers, channel prices (agency/aftermarket/online/used), cost, stock, sales velocity, quote win/loss and payment terms; labelled simulated, price bands informed by published Saudi market structure.
- **Python methods:** margin and price-index analysis (price vs market median); ABC/Pareto classification; RFM-style SKU segmentation; price-elasticity estimation via regression; hypothesis tests (win rate cash vs credit); anomaly detection for mispriced SKUs.
- **HTML dashboard:** margin leak summary, price-position scatter, ABC matrix, top repricing actions with estimated SAR impact.
- **What hiring managers see:** commercial judgement with data — pricing, margin and inventory in one story; strong fit for retail, automotive and category-analyst roles.

## 3. Ramadan Retail Demand Forecasting

- **Problem:** Saudi retail demand follows a calendar global models miss: Ramadan shifts shopping to late night and specific categories, Eid and White Friday spike orders, and summer heat changes behaviour. Wrong forecasts mean stockouts in peak weeks and waste after.
- **Who has it:** retail chains, grocery, e-commerce and quick-commerce operators, F&B groups.
- **Dataset strategy:** simulated daily sales for ~30 stores/SKUs over 3 years with Hijri-aware Ramadan/Eid flags, promotions, payday and weather effects; generation rules documented. Optionally benchmarked against GASTAT retail indicators.
- **Python methods:** time-series decomposition; seasonality analysis; forecasting (exponential smoothing / SARIMA-style) with time-based validation vs naive baseline; forecast error metrics (MAE/MAPE); inventory simulation (reorder point, safety stock) under forecast uncertainty.
- **HTML dashboard:** forecast vs actual with confidence band, Ramadan uplift by category, stockout/waste risk table, reorder recommendations.
- **What hiring managers see:** forecasting done honestly (baseline, error metrics, uncertainty) on a distinctly Saudi problem.

## 4. Last-Mile Delivery SLA & Returns

- **Problem:** last-mile delivery in Riyadh/Jeddah/Dammam faces traffic, informal addressing and cash-on-delivery refusals; late and failed deliveries destroy margin and customer trust, especially outside major cities.
- **Who has it:** e-commerce retailers, 3PLs, courier operations teams, quick-commerce.
- **Dataset strategy:** simulated order-level data (~50k orders): city/district, courier, promised vs actual time, payment method (mada/Apple Pay/BNPL/COD), return reason, order value, address quality flag.
- **Python methods:** SLA and cohort analysis by city/courier/payment; chi-square and proportion tests (COD vs prepaid failure rates); logistic regression for failed-delivery risk; root-cause Pareto of return reasons; cost-per-successful-delivery modelling.
- **HTML dashboard:** SLA heatmap by city, failure-driver chart, COD economics panel, courier scorecard.
- **What hiring managers see:** operations analytics with clear SAR impact; relevant to logistics, e-commerce and operations-analyst roles.

## 5. Saudi Real Estate Rent & Price Monitor

- **Problem:** rents and prices move at different speeds by city, district and property type; tenants, landlords, employers relocating staff and small investors decide on anecdotes instead of evidence.
- **Who has it:** real-estate firms, corporate housing/HR teams, investors, anyone pricing a lease or a listing.
- **Dataset strategy:** **real open data** — GASTAT Real Estate Price Index, REGA/Ejar rental indicators and Saudi open data portal extracts, with source URLs and access dates recorded; cleaned from published Excel/CSV files.
- **Python methods:** open-data ETL and schema harmonisation (Arabic/English headers); index and growth-rate analysis; regression of rent on city/type/size where microdata allows; distribution analysis (median vs mean rents); change-point/trend checks with confidence intervals.
- **HTML dashboard:** city comparison, rent/price trend lines, district table, "what changed this quarter" summary.
- **What hiring managers see:** real Saudi open data handled end to end — messy government files turned into a decision tool; proof he can work with Arabic-source data.

## 6. Workforce Turnover & Saudization Planning

- **Problem:** Nitaqat classification depends on the Saudi-national share of the workforce, benchmarked against peers; high turnover among Saudi hires destabilises the ratio, visa capacity and hiring plans. Companies manage this in spreadsheets, reactively.
- **Who has it:** HR and workforce-planning teams in every mid/large Saudi employer, especially retail, hospitality, healthcare and construction.
- **Dataset strategy:** simulated employee-level HR data (~3,000 employees): nationality group, department, tenure, salary band, manager span, training, exit date/reason — generated with documented rules, no real people. Fairness note: nationality is used only for ratio planning, never to judge individuals.
- **Python methods:** cohort retention curves; survival-style tenure analysis; logistic regression for early-exit risk; hypothesis tests on turnover drivers; scenario simulation of Nitaqat ratio under hiring/attrition assumptions.
- **HTML dashboard:** ratio gauge with scenario sliders (static snapshots), retention curves, at-risk department table, hiring-needed calculator output.
- **What hiring managers see:** a uniquely Saudi HR-analytics problem handled with statistical care and ethical framing.

---

## Build order and pacing

1. **Flagship first** (construction) — strongest story for engineering/BI employers; target a complete, polished project before starting the next.
2. Then **auto parts pricing** — reuses category-pricing thinking and shows commercial range.
3. Then **real estate open data** — proves real-data ETL; can be updated quarterly as new GASTAT/REGA data lands.
4. Forecasting, delivery and workforce projects follow, one at a time.

Three finished projects with written conclusions beat six half-built ones. Each project ships only when it passes the quality checklist in [A_TO_Z_PROCESS.md](A_TO_Z_PROCESS.md).
