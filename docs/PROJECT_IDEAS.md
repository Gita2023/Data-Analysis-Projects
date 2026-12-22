# Project Ideas — next-project: All Saudi Economic Sectors

> **2026-12-22 rebuild:** the 16 built projects use real public data only, no simulated layer. Ideas below are historical research.


Research for Mohamed Sameer's next data-analytics portfolio projects, beyond the six completed Phase 1 projects (construction delay/cost, auto-parts pricing, Ramadan retail forecasting, last-mile delivery, real-estate monitor, workforce/Saudization).

**Format rule for every idea:** real Saudi business problem → Python A-to-Z analysis with statistics → standalone HTML dashboard → ranked recommendations. Data is real open data with sources, or clearly labelled simulated data calibrated to published aggregates. Never a real company's internal data, never invented results.

**Evidence rule:** claims below carry source URLs retrieved during this research (2026-12-20). Statements marked *Inference* are interpretation, not published fact. Several figures come from secondary/vendor/market-research sources as cited — re-verify headline numbers against the primary regulator/company release before publishing any project.

---

## Why next-project, why now

- Vision 2030 is in a delivery/impact phase: the official 2025 annual report page reports 55% non-oil GDP contribution and 123M tourists in 2025 (https://www.vision2030.gov.sa/en/annual-reports), and reporting on it describes Phase 3 as accelerating delivery, maximising impact and expanding private-sector participation (https://saudigazette.com.sa/article/660839/saudi-arabia/saudi-vision-2030-enters-final-phase-as-93-of-kpis-meet-2025-targets). *Inference:* analytics demand shifts from announcing projects to operating performance, KPI assurance and variance explanation — exactly Mohamed's operations-plus-BI profile.
- Giga-project assets are opening/operating (Red Sea resorts, Qiddiya, Diriyah phases) while others are reprioritised (https://www.mepmiddleeast.com/news/saudi-arabia-11-giga-projects-stand-2026). *Inference:* operations analytics for live assets (ports, airports, venues, utilities) is a stronger non-duplicative angle than another construction model.
- Saudi data-job postings sampled in this research recur on: **SQL everywhere; Power BI + DAX + Power Query as the dominant BI stack; Excel still required; Python/R usually desirable; star-schema/ETL/data-quality; Arabic + English, sometimes Arabic must-have; PL-300 preferred in places.** Examples: Emdad by Elm (https://alion.io/job/emdad-by-elm-consultant-data-analyst-bi-developer), CoorB Jeddah (https://uncover.work/jobs/coorb-io-data-analyst-788027000006475006), Cigna Healthcare Riyadh (https://www.linkedin.com/jobs/view/4501634852), Datamatics BI Consultant KSA (https://builtin.com/job/bi-developer-consultant/11015652). *Inference:* every next-project project page should visibly show SQL schema/queries, Power Query cleaning, DAX-style measures, Python statistics with error metrics, a data-quality log, and an Arabic/English executive summary.

---

## 1. Sector map

| Sector | Saudi problem worth analysing | Evidence / source | Open data availability | Demand signal |
|---|---|---|---|---|
| Energy & utilities | Summer cooling peak; transformer/feeder overload; network losses (7.9% in 2025 per GASTAT reporting) | Smart-meter overload forecasting from 11.7M meters: https://www.arabnews.pk/saudi-arabia/saudi-energy-taps-smart-meter-data-to-forecast-grid-overloads-3010046 · GASTAT energy stats via https://www.stats.gov.sa/en/news?delta=9&start=2 | Ministry of Energy open data (peak load, capacity, SAIDI/SAIFI, consumption): https://www.moenergy.gov.sa/en/digital-documents/open-data/energy-data | Saudi Energy, National Grid SA, SPPC, SERA, Marafiq, metering/SCADA contractors *(inference)* |
| Oil, gas & petrochemicals | Unplanned downtime, maintenance cost, asset reliability | Aramco ML/IoT downtime claims (vendor-reported): https://www.vastdata.com/blog/the-new-nervous-system-inside-saudi-aramco · SABIC Asset Healthcare: https://aicases.chaekzom.com/cases/sabic-asset-healthcare-predictive-maintenance | Ministry of Energy aggregates only; plant sensor data not open — simulate | Aramco/SABIC performance & reliability reporting; high credential barrier for process roles |
| Mining | Recovery/yield variance, unit cost, ramp-up reliability as sector scales toward SAR 240bn GDP target by 2030 (reported) | https://forbesmiddleeast.com/industry/energy/how-saudi-arabias-$25t-mining-boom-is-reshaping-its-economy · Ma'aden sustainability databook (production, emissions intensity) | Ma'aden annual/sustainability reports; no open grade/recovery microdata verified — simulate | Ma'aden-centric; exploration juniors, ESG/reporting consultancies *(inference)* |
| Renewable energy | Dust soiling losses; cleaning cost vs energy loss; storage need at 50% renewables target | Kearney 50%-by-2030 roadmap: https://www.kearney.com/industry/energy/article/ksas-path-to-50-percent-renewables-by-2030-a-strategic-road-map · ACWA Power advanced-analytics hiring: https://gulfhire.com/jobs/associate-manager-advanced-analytics-and-performance-intelligence-kz6632 | **Real:** NASA POWER + PVGIS-SARAH3 solar/weather by coordinates; GASTAT renewable capacity | ACWA Power, PIF developers, O&M contractors — specific analytics postings exist |
| Water & desalination | Non-revenue water (leakage + apparent losses) far above target; desalination scale-up | NRW figures reported vs targets (verify primary NWC/SWA release): https://ourfuturewaterintelligence.com/reports/water-security-and-supply-outlook-in-saudi-arabia · NWC SCADA Data Analyst/BI posting (Power BI, SQL, anomaly detection): https://mifzza.com/jobs/17958866-data-analyst-bi-specialists?lang=en | GASTAT Water Accounts / MEWA statistical books; DMA flow data not open — simulate | **Exact-stack posting found** (NWC); SWA, SWPC, IWP operators, leak-detection vendors |
| Waste / circular economy | Diversion targets (municipal, C&D) with immature data systems; recycling rate still low | MWAN targets summaries (sources differ on C&D phasing — cite specific one): https://zerowaste.com.sa/government-sector-waste-management-in-ksa-meeting-vision-2030-sustainability-goals · SIRC Riyadh C&D facility: https://ieomsociety.org/proceedings/saudiarabia2025/441.pdf | MWAN strategic plan/targets; weighbridge data not open — simulate | MWAN, SIRC (PIF), municipalities, waste contractors *(inference)*; early-mover data void |
| Manufacturing / industrial cities | Energy per tonne, scrap/rework, unplanned stops; proving automation ROI for SIDF financing | MODON 36 industrial cities, Future Factories 4,000-factory programme, SIDF Tanafusiya financing: https://optruss.com/en-sa/blog/future-factories-saudi-arabia-asset-intelligence/ | MODON/Future Factories aggregates; plant data not open — simulate | Many mid-size MODON tenants + transformation consultancies; broad but diffuse |
| Tourism & hospitality | Protecting occupancy/ADR/RevPAR as room supply expands; seasonality and visitor mix | 150M tourists / 10% GDP / 1.6M jobs by 2030 target: https://mt.gov.sa/strategy · 122.6M tourists in 2025: https://mt.gov.sa/tourism-in-numbers · Dec 2025 hotel occupancy 59.4%: https://datasaudi.sa/en/sector/tourism | Ministry of Tourism statistics, DataSaudi indicators, Tourism Intelligence Center open data | **Direct:** hotel revenue analyst/manager postings (Accor, IHG Makkah, Rosewood Red Sea) |
| Hajj & Umrah services | Peak-load smoothing: arrivals, buses, hotel check-in, transport capacity without unsafe crowding or idle capacity | 30M Umrah pilgrims/yr by 2030 target; 16.92M foreign Umrah performers in 2024 reported: https://www.qoyod.com/en/reports/serving-pilgrims-vision-2030/ · GASTAT Hajj 2025: 1,673,230 pilgrims: https://www.stats.gov.sa/documents/d/guest/hajj-report-1446h-en · Ministry analytics/AI for crowd & transport: https://haj.gov.sa/en/Media-Center/Ministry-News/2026/Ministry-of-Hajj-and-Umrah-Enhances-AI-Applications-to-Elevate-Services-for-the-Guests-of-Allah | GASTAT Hajj statistics; Ufuq platform datasets via national open-data portal (reported) | Ministry/Pilgrim Experience Program, Nusuk providers, operators, transport/hotel contractors — institutional, often via programmes/consultancies |
| Entertainment & events | Sell-through prediction, pricing, competing-event cannibalisation, ticket-release timing | 89M+ entertainment visitors, 1,690 events in 2025 (GEA via SPA): https://spa.gov.sa/en/N2551734 · GEA statistics: https://www.gea.gov.sa/en/entertainment-numbers/ | GEA aggregate statistics; event-level sales not open — simulate | **Direct:** Webook senior data analyst / head of data postings; venues, promoters, ticketing platforms |
| Sports | Stadium fill, ticket yield, membership retention, competitive balance as league revenue targets grow | League revenue target SAR 450M → 1.8bn by 2030 reported: https://www.arabnews.com/opinion/volatility-requires-judgment-it-does-not-alter-the-kingdoms-sports-trajectory-2638536 · Competitive-imbalance study: https://pmc.ncbi.nlm.nih.gov/articles/PMC12512241/ | GASTAT sports-practice tables; public match results; ticketing/CRM not open — simulate | SPL/clubs ticketing & fan-experience roles (SQL/Power BI named); specialised, senior-leaning |
| Healthcare | Lost clinic capacity from no-shows/late cancellations; access KPIs (ED 4-hour, surgery/clinic waits) | Health transformation indicators 2024: https://www.spa.gov.sa/en/N2398528 · Single-centre no-show study 17.8% (not national): https://pmc.ncbi.nlm.nih.gov/articles/PMC13838366/ | MOH Open Data Library (regional indicators, yearbooks): https://www.moh.gov.sa/en/ministry/opendata/pages/open-data-library.aspx | Private clinic/hospital groups, insurers, health-tech BI — aggregate operations only, governance-led |
| Education | Kindergarten enrolment 17% → 90% by 2030: where seats/classrooms/teachers are needed, district by district | Ministry goal: https://www.moe.gov.sa/en/education/general-education/kindergarten · Enrolment 36.7% in 2024 reported: https://oxfordbusinessgroup.com/reports/saudi-arabia/2025-report/education-training/prime-expansion-the-establishment-of-new-educational-facilities-aim-to-raise-the-competitiveness-of-universities-and-offer-more-diverse-learning-overview/ | **Real:** Ministry of Education open data + real-time downloads (JSON/Excel/CSV): https://www.moe.gov.sa/en/services/data-and-statistics-center/opendata | Ministry/regional departments, private school groups, edtech (Noon Academy analyst posting) |
| Banking / fintech / insurance | Motor insurance combined ratio above breakeven; claims cycle time and complaints; payment-exception scale | Insurance Authority Q1 2026: motor combined ratio 102.5%: https://www.ia.gov.sa/SectorReports/Quarterly%20Insurance%20Sector%20Report%20for%201st%20Quarter%202026.pdf · Electronic payments 85% of retail payments in 2025 reported from SAMA figures: https://paymentexpert.com/2026/04/13/saudi-vision-2030-payments-explained/ | SAMA open data / Monthly Statistical Bulletin / weekly POS: https://www.sama.gov.sa/en-us/statistics/pages/advancedreleasecalendar.aspx · Insurance Authority reports | Insurers, claims administrators, aggregators, banks/fintechs — claims/service operations fit, not actuarial |
| Telecom | Complaints, customer effort and churn vs network experience; CX differentiation | CST CX Index 2025 (CSAT/NPS/CES/complaints per 100k): https://www.cst.gov.sa/en/knowledge-center/reports/cx-index-2025 · Meqyas speed/latency: https://www.cst.gov.sa/en/knowledge-center/reports/meqyas-dashboard | **Real:** CST CX Index + Meqyas published indicators | stc/Mobily/Zain/Salam/MVNOs; Zain churn-role posting is a direct signal |
| Government digital services | Complaint handling and inclusion lag platform maturity; repeat contacts and assisted-channel dependence | DGA Digital Experience Maturity Index 2026: 59 platforms, 87.06% overall, complaints handling 81.02%: https://dga.gov.sa/en/indicators/digitalexperience/2026 | DGA index scores; national open-data platform | DGA/SDAIA/ministries, Elm-type vendors, transformation consultancies |
| Cybersecurity operations | SOC alert triage capacity, MTTA/MTTR, SLA breaches, analyst overload by shift | NCA: SAR 15.2bn market, 16 licensed MSOCs, 12,000+ alerts shared, 2,000+ incidents: https://nca.gov.sa/en/nca-achievements/ · Saudi CERT alerts: https://nca.gov.sa/en/cert/ | NCA/CERT published counts and alert summaries; ticket data simulated only | MSOC providers, bank/telecom/government SOCs — operations-performance analytics, not threat hunting |
| Agriculture & food security | Water productivity under extreme scarcity; dates/cereals water share; irrigation over-application | Agriculture 67% of freshwater, ~1/3 of food supply (MEWA-data review): https://repository.kaust.edu.sa/items/2c6053ae-3698-4b1a-a405-774bd9aaff63 · Dates >1.9M tonnes, 37.1M palms in 2023: https://www.spa.gov.sa/en/N2243146 | GASTAT agricultural statistics methodology/registers; MEWA releases; published crop-water ranges | MEWA, food-security entities, Almarai/NADEC-type producers (Power BI/DAX analyst posting found), date processors |
| SMEs / restaurants / F&B | Food waste (≥20% of served food in family-restaurant study), menu margin, branch benchmarking | https://doaj.org/article/4c8b014139234b4d8c07585b54ac7c8a · Monsha'at 1.7M commercial registrations Q2 2025: https://www.monshaat.gov.sa/en/node/374177 | Monsha'at SME Monitor; SAMA POS context; POS/waste logs simulated | Foodics-type restaurant tech (direct analyst posting), multi-branch groups, cloud kitchens — freelance-diagnostic sellable |
| Ports & shipping | Berth/crane/yard sequencing, arrival prediction, landside congestion, transshipment volatility, KPI definition reconciliation | Mawani ports 8.3M TEU in 2025 (+10.58%): https://www.arabnews.com/eye-on-ai/how-ai-could-ease-congestion-at-saudi-ports-3010791 · Logistics 6% → 10% of GDP strategy: https://www.amer.sa/articles/transportation-logistics-how-saudi-arabia-is-becoming-a-global-hub | **Real monthly:** Mawani TEU releases (import/export/transshipment), ZATCA open-data library, MOT open data | Mawani, terminal operators, Global Ports & Logistics Co., customs/logistics ecosystem |
| Aviation | Hub capacity above design (Jeddah/Madinah/Dammam), monthly OTP ranking, Hajj/Ramadan peaks, cargo imbalance | GACA 2025: ~140.9M passengers, Jeddah daily average exceeding designed capacity: https://gaca.gov.sa/en/News/saudi-aviation-growth-2025-140-million-passengers · Monthly punctuality reports: https://gaca.gov.sa/en/News/gaca-on-time-performance-report-2025 | GASTAT air-transport statistics (29 airports); GACA monthly OTP releases (leaders, not flight-level) | GACA/airport operators/airlines/ground handlers; regulator-style KPI reporting |

---

## 2. Ranked TOP 10 new project ideas

Ranking criteria: evidenced Saudi pain, who hires/pays, data credibility (real open data > calibrated simulation), Mohamed's unfair advantage, hiring signal strength, build difficulty.

### 1. Finding the Leaks Before the Water Is Lost: NRW Hotspots by District
- **Sector:** Water & desalination
- **Problem:** Non-revenue water (physical leakage + apparent/metering losses) sits far above strategic targets; leak crews and meter-replacement budgets need district-level prioritisation, not national averages.
- **Who pays/hires:** NWC, SWA, SWPC, IWP operators, SCADA/O&M contractors, leak-detection vendors. A live-style NWC SCADA Data Analyst/BI posting asks for Power BI, SQL, KPI dashboards and anomaly detection — Mohamed's exact stack.
- **Dataset:** Real national NRW/desalination context from GASTAT/MEWA/SWA publications (verify primary figures before publishing) + simulated labelled district-metered-area night-flow, pressure, pipe age/material, meter age, bursts.
- **Python methods:** Water-balance decomposition; minimum-night-flow analysis; regression of leakage on pressure/pipe age; anomaly detection (isolation forest / control limits); DMA clustering; cost-benefit crew ranking with uncertainty intervals; hypothesis tests by pipe material/age band.
- **HTML dashboard:** DMA risk map/table, night-flow anomaly alerts, NRW waterfall, crew-priority queue with expected SAR/m³ saved.
- **Difficulty:** Medium. **Mohamed fit:** Excellent — pipelines, inspection and civil networks are his home ground. **Hiring signal:** Strongest exact-match signal in this research.

### 2. Saudi Ports Throughput & Transshipment Risk Monitor
- **Sector:** Ports & shipping (logistics)
- **Problem:** Mawani volume is growing (8.3M TEU in 2025 reported) but growth quality matters: domestic import/export vs volatile transshipment, peak-month congestion risk, and KPI definitions that reconcile across Mawani, operators and customs.
- **Who pays/hires:** Mawani, terminal operators, Global Ports & Logistics Co., freight/logistics firms, ZATCA-adjacent trade analytics.
- **Dataset:** **Real monthly panel** built from Mawani releases (total/import/export/transshipment TEU, tonnage, vessel calls) cross-checked to SPA/Mawani originals; ZATCA open-data trade context. Missing splits recorded as not-published, never silently imputed. No invented vessel-level dwell data.
- **Python methods:** Reconciliation checks (components vs total, residual flags); seasonality decomposition; rolling YoY; CUSUM/anomaly flags; ETS/SARIMAX forecast vs seasonal-naive benchmark with MAE/MAPE; transshipment-shock scenarios; SQL star schema (fact_port_month, dim_port, dim_cargo_type).
- **HTML dashboard:** Executive KPIs, mix/transshipment share, peak-risk heatmap, forecast + scenario table, data-quality/reconciliation log; Arabic/English labels.
- **Difficulty:** Medium (collection/reconciliation is the hard part). **Mohamed fit:** High — Jeddah operations credibility, logistics-hub strategy. **Hiring signal:** Strong; proves SQL modelling + forecasting + data governance postings ask for.

### 3. Smoothing the Peak: Umrah Arrival, Hotel and Bus Capacity Planning
- **Sector:** Hajj & Umrah services
- **Problem:** Pilgrim-service demand is extremely concentrated; arrivals, buses, hotel check-in and site transport must meet waiting-time limits without unsafe crowding or idle capacity. Vision 2030 targets 30M Umrah pilgrims/year by 2030.
- **Who pays/hires:** Ministry of Hajj and Umrah / Pilgrim Experience Program, Nusuk-linked providers, licensed operators, Makkah/Madinah hotels, transport and crowd-management contractors, consultancies.
- **Dataset:** Real GASTAT Hajj totals/arrival modes + published Umrah totals as calibration anchors; simulated labelled daily arrivals by gateway/zone/group size/length of stay and operational data (bus capacity, journey/check-in times, rosters, queues). No individual pilgrim data or profiling.
- **Python methods:** Hijri/Gregorian calendar features; Poisson/negative-binomial demand models; time-series forecasting with Ramadan/Hajj effects; M/M/c queueing and Erlang-C; Monte Carlo/discrete-event simulation of buses and desks; capacity optimisation under waiting-time constraints; sensitivity to delayed flights/breakdowns.
- **HTML dashboard:** Arrival forecast with uncertainty bands, peak-hour queue simulation, required buses/desks/staff by service target, bottleneck table, scenario comparison (staggered arrivals, extra buses, extended hours).
- **Difficulty:** High. **Mohamed fit:** Very strong — large-scale operations, facilities, transport interfaces, safety and inspection discipline. **Hiring signal:** Strong institutionally; access often via programmes/operators/consultancies. Most distinctive Saudi-specific project in the list.

### 4. Clean or Wait? Optimising Solar Panel Cleaning in the Saudi Desert
- **Sector:** Renewable energy
- **Problem:** Dust soiling cuts PV output (published modelled losses ~10–13% in one Saudi study; market-research estimates higher — treat cautiously), while cleaning costs money and scarce water. Optimal cleaning interval differs by site and season.
- **Who pays/hires:** ACWA Power (advanced-analytics/performance-intelligence hiring found), PIF developers, EPC/O&M contractors, cleaning/robotics vendors.
- **Dataset:** **Real open** NASA POWER + PVGIS-SARAH3 irradiance/temperature/humidity/wind by site coordinates (e.g. Sakaka, Hafar Al-Batin, Riyadh); transparent soiling model; plant output labelled modelled.
- **Python methods:** Time-series EDA; soiling accumulation/decay modelling; regression of loss on dry days/dust proxies; cleaning-interval optimisation; Monte Carlo tariff/cleaning-cost sensitivity; hypothesis tests by season/site.
- **HTML dashboard:** Site comparison, loss-accumulation curve, optimal cleaning calendar, cost-sensitivity tornado.
- **Difficulty:** Medium. **Mohamed fit:** Good — O&M/inspection mindset, water-scarcity awareness. **Hiring signal:** Strong and specific. Best real-data scientific credibility in next-project.

### 5. RevPAR Under Pressure: Which Saudi Hotel Markets Can Absorb New Rooms?
- **Sector:** Tourism & hospitality
- **Problem:** With 122.6M tourists in 2025 and expanding room supply, the commercial fight is occupancy/ADR/RevPAR by city, season and property class — national averages hide saturated districts and discounting leaks.
- **Who pays/hires:** Hotel groups, owners, resort operators, tourism developers, hospitality advisers. Revenue analyst/manager postings (Accor, IHG Makkah, Rosewood Red Sea) explicitly request forecasting, pricing and competitor dashboards.
- **Dataset:** Real Ministry of Tourism/DataSaudi aggregates; simulated labelled property-month panel (rooms, occupancy, ADR, lead time, cancellations, channel mix, event/pilgrimage calendar, competitor supply) calibrated to published totals.
- **Python methods:** STL seasonal decomposition; panel regression with property/month fixed effects; log-log price elasticity with endogeneity caveats; difference-in-differences around simulated supply openings; SARIMAX/ETS forecasts with intervals; Monte Carlo supply/discount scenarios.
- **HTML dashboard:** Regional RevPAR/occupancy/ADR trends, supply-growth vs RevPAR scatter, seasonal heatmap, scenario controls, at-risk market table with uncertainty.
- **Difficulty:** Medium-high. **Mohamed fit:** Strong — asset-capacity/service-quality interpretation plus BI stack. **Hiring signal:** Strong and direct.

### 6. Why Motor Claims Miss the Settlement Clock
- **Sector:** Insurance (banking/fintech/insurance)
- **Problem:** Motor combined ratio above breakeven (102.5% in Insurance Authority Q1 2026 reporting) and high complaint intensity point to claims cycle-time, leakage and service-recovery analytics: where do claims wait — documents, estimation, approval, repair/cash choice, payment?
- **Who pays/hires:** Insurers, claims administrators, Najm/Taqdeer-ecosystem vendors, aggregators, consultancies. Portfolio-safe framing: operations/service analytics only — no fraud-detection or premium-pricing claims.
- **Dataset:** Aggregate calibration from Insurance Authority publications; simulated labelled claim-level timestamps, region, channel, claim type, document completeness, estimation centre, settlement route.
- **Python methods:** Kaplan-Meier time-to-settlement; Cox/accelerated-failure-time model; Pareto delay analysis; Little's Law queueing; logistic regression for SLA breach; bootstrap CIs.
- **HTML dashboard:** Notification-to-settlement funnel, median/P90 cycle time by stage, SLA heatmap by region/channel, complaint-risk drivers, staffing/document-checklist what-if.
- **Difficulty:** Medium-high. **Mohamed fit:** Strong — damage assessment, evidence completeness, repair follow-up and SLA control map directly from inspection experience. **Hiring signal:** Strong pain signal; differentiator is field-evidence understanding.

### 7. The Rice-and-Bread Leak: Menu Engineering and Food-Waste Control
- **Sector:** SMEs / restaurants / F&B
- **Problem:** Family-restaurant study found ≥20% of served food wasted, bread/rice waste >50% for those items, most sampled restaurants with no waste-reduction strategy. Thin margins make waste a direct SAR leak.
- **Who pays/hires:** Foodics-type restaurant tech (direct analyst posting: SQL, Python/R, Power BI/Tableau, predictive analytics), multi-branch groups, cloud kitchens, F&B consultancies. Also sellable as a freelance diagnostic to operators.
- **Dataset:** Simulated labelled POS orders, recipes, ingredient costs, prep batches, waste logs, 8-branch chain; waste ranges calibrated to the published study.
- **Python methods:** Menu-engineering matrix; Pareto waste analysis; regression of waste drivers; newsvendor prep-quantity optimisation; A/B-test design/power for portion changes; branch benchmarking with CIs.
- **HTML dashboard:** Waste % by branch/item/daypart, food-cost variance, menu stars/plowhorses/puzzles/dogs, prep recommendations, savings simulator.
- **Difficulty:** Easy-medium — fastest build, easiest for owners to understand. **Mohamed fit:** Very strong commercially (operations control, inspection checklists, branch supervision). **Hiring signal:** Direct, plus freelance revenue path.

### 8. Which Transformers Break First? Summer Peak-Overload Risk
- **Sector:** Energy & utilities
- **Problem:** Cooling-driven summer peak (77.1 GW reported for 2025) overloads distribution assets; Saudi Energy reportedly uses 11.7M smart meters to predict overloads months ahead — the need is proven, the portfolio angle is a transparent risk-ranking method.
- **Who pays/hires:** Saudi Energy, National Grid SA, SPPC, SERA, Marafiq, metering/SCADA contractors, efficiency consultancies.
- **Dataset:** Real GASTAT/Ministry of Energy aggregates for calibration; simulated labelled hourly transformer load, temperature, customer mix, asset age/rating.
- **Python methods:** Load-duration curves; temperature-load regression with interactions; decomposition/forecasting; logistic/gradient-boosting overload classifier with calibration; Monte Carlo heatwave scenarios; intervention cost-benefit.
- **HTML dashboard:** District risk heatmap/table, transformer league table, forecast-vs-capacity gauge, temperature what-if.
- **Difficulty:** Medium-high. **Mohamed fit:** Strong — asset constraints and field-intervention practicality. **Hiring signal:** Strong utility signal; overlaps conceptually with Project 4's risk-band pattern, so frame around assets/temperature, not generic classification.

### 9. 90% by 2030: Where Saudi Arabia Needs Kindergarten Seats and Teachers
- **Sector:** Education
- **Problem:** Kindergarten enrolment must rise from reported 36.7% (2024) toward 90% by 2030; seats, classrooms and qualified teachers must land in districts where child-population growth and under-enrolment coincide.
- **Who pays/hires:** Ministry of Education/regional departments, private/international school groups, early-childhood operators, edtech (Noon Academy analyst signal), school developers/investors.
- **Dataset:** **Real aggregate** Ministry of Education open data + GASTAT education statistics; simulated labelled district layer where public data are too aggregated (child population, seats, classrooms, teachers, distance, planned openings). Aggregate planning only — no student-level prediction or labelling.
- **Python methods:** Cohort-component population projection; gap analysis vs staged targets; composite prioritisation index with transparent weights; linear/integer programming for classroom/teacher allocation under budget; Monte Carlo uncertainty; equity sensitivity checks.
- **HTML dashboard:** Regional gap heatmap, seats/teachers required by year/scenario, district priority ranking with component scores, budget-allocation simulator.
- **Difficulty:** Medium-high. **Mohamed fit:** Strong crossover — school capacity, facilities readiness, geographic rollout, compliance. **Hiring signal:** Moderate-strong; public-sector access slower, private operators clearer.

### 10. Saudi Airports Capacity & Punctuality Observatory
- **Sector:** Aviation
- **Problem:** Passenger growth (~140.9M in 2025 per GACA) is outrunning designed capacity at Jeddah/Madinah/Dammam while OTP is publicly ranked monthly; operators need peak forecasting and capacity alerts by airport/airline/season.
- **Who pays/hires:** GACA, airport operators, airlines, ground handlers, aviation consultancies.
- **Dataset:** Real GASTAT/GACA passengers/flights/cargo by airport; manually extracted GACA monthly OTP table with source URL per row; published designed-capacity figures. Coverage gaps shown; no synthetic flights presented as real.
- **Python methods:** Table/PDF extraction + validation; capacity-utilisation calculation; OTP vs volume regression with small-n caveats; Hijri-aligned seasonal peak index; ETS/ARIMA passenger forecasts with intervals; alert rules (>100% utilisation, OTP drop >3pp MoM).
- **HTML dashboard:** National KPIs, airport capacity traffic lights, OTP league by category/airline, peak-season forecast, cargo imbalance view; bilingual labels.
- **Difficulty:** Medium-high (extraction + Hijri seasonality). **Mohamed fit:** High — Jeddah/KAIA and Hajj-flow relevance, regulator-style KPI reporting. **Hiring signal:** Strong; distinct from Ramadan retail (operations vs sales) and last-mile (hub vs final mile).

**Strong alternates just outside the top 10:** entertainment ticketing sell-through/pricing (Webook hiring signal), aggregate clinic-capacity recovery (governance-led), government digital complaint/inclusion (DGA scores + simulated journeys), telecom CX/churn tied to CST data, dates water-productivity (litres per kg), C&D waste diversion optimisation, MODON factory energy-per-tonne, mining recovery, petrochemical reliability Pareto, SOC alert-queue analytics, football ticket yield. See sector map for evidence and data routes.

---

## 3. Top 3 recommendation and build order

### Build 1 — Water NRW hotspots (Project 7)
Exact-stack hiring signal already exists (NWC SCADA/BI: Power BI, SQL, anomaly detection), the pain is quantified against national targets, and Mohamed's pipeline/inspection background makes the recommendations credible in a way a generic analyst cannot copy. Medium difficulty, fast to a defensible dashboard. This is the best *job-application* project: it can be attached to utility/SCADA/BI applications immediately.

### Build 2 — Saudi ports throughput & transshipment monitor (Project 8)
Real monthly Mawani data gives next-project its credibility anchor: reconciliation, missing-split honesty, forecasting vs benchmark, SQL star schema — the exact items Saudi postings screen for. Jeddah fit is personal. It also opens logistics/government-KPI employers beyond utilities.

### Build 3 — Hajj/Umrah peak-capacity planning (Project 9)
The signature project: uniquely Saudi, institutionally evidenced (ministry already uses analytics/AI for crowd and transport), and matched to Mohamed's large-scale operations experience. Higher difficulty and slower hiring access, so build it third, after two quicker wins — then use it as the differentiator in interviews and ORMITA pitches.

*Inference:* Together the three prove utility operations, real-open-data logistics, and national-priority service planning — three different employer conversations, none repeating Phase 1. If freelance income becomes the priority, swap Build 1 for the F&B food-waste diagnostic (fastest sellable to private operators) and keep water as Build 2.

---

## 4. Ideas rejected and why

- **Generic churn / customer segmentation (banking, telecom, retail without Saudi data):** crowded portfolio topic; only defensible when tied to CST CX data or a specific Saudi service failure — kept as alternate, not top 10.
- **Credit scoring, fraud detection, insurance underwriting models:** regulated decisioning; portfolio claims would be unsafe and non-credible without real data, validation and governance. Replaced with claims-operations analytics.
- **Patient-level healthcare prediction / triage / diagnosis:** sensitive, clinically governed, PDPL risk. Replaced with aggregate clinic-session capacity analytics as alternate.
- **Student-level prediction/labelling in education:** profiling risk, no hiring value. Replaced with aggregate seat/teacher planning.
- **Individual pilgrim profiling or religious-guidance analytics:** inappropriate and unnecessary; capacity/queue operations only.
- **Threat detection / malware / pentesting portfolio claims:** Mohamed has no security credential base; SOC queue/SLA operations analytics is the honest angle (alternate).
- **Player scouting / elite sports performance analytics:** specialised, data-access poor, weak conversion to employment vs ticketing/CRM operations.
- **Oil/gas process optimisation:** requires process-engineering credibility he should not overstate; reliability/performance reporting is the stretch version (alternate).
- **Another construction-delay, pricing, forecasting, delivery, real-estate or Saudization variant:** duplicates Phase 1 proof; C&D waste and giga-project operations were only kept where the decision problem is genuinely different (material flow, live-asset operations).
- **Titanic / generic Kaggle / tutorial datasets:** no Saudi pain, no hiring signal, contradicts the repo's founding rule.
- **Scraping platforms against terms or implying access to Absher/Nusuk/operator internal data:** honesty and legality failure; published aggregates + labelled simulation only.
- **Crypto/trading-signal projects:** no evidenced Saudi employer demand in this research, high scam association, weak fit.

---

## Sources index (key)

Vision 2030 / demand: https://www.vision2030.gov.sa/en/annual-reports · https://saudigazette.com.sa/article/660839/saudi-arabia/saudi-vision-2030-enters-final-phase-as-93-of-kpis-meet-2025-targets · https://www.mepmiddleeast.com/news/saudi-arabia-11-giga-projects-stand-2026
Jobs/tools: https://alion.io/job/emdad-by-elm-consultant-data-analyst-bi-developer · https://uncover.work/jobs/coorb-io-data-analyst-788027000006475006 · https://builtin.com/job/bi-developer-consultant/11015652 · https://mifzza.com/jobs/17958866-data-analyst-bi-specialists?lang=en
Water/energy/renewables: https://ourfuturewaterintelligence.com/reports/water-security-and-supply-outlook-in-saudi-arabia · https://www.arabnews.pk/saudi-arabia/saudi-energy-taps-smart-meter-data-to-forecast-grid-overloads-3010046 · https://www.moenergy.gov.sa/en/digital-documents/open-data/energy-data · https://gulfhire.com/jobs/associate-manager-advanced-analytics-and-performance-intelligence-kz6632
Ports/aviation: https://www.arabnews.com/eye-on-ai/how-ai-could-ease-congestion-at-saudi-ports-3010791 · https://zatca.gov.sa/en/e-participation/PublicData/Pages/Open-Data-Domains.aspx · https://gaca.gov.sa/en/News/saudi-aviation-growth-2025-140-million-passengers · https://gaca.gov.sa/en/News/gaca-on-time-performance-report-2025
Tourism/Hajj/events: https://mt.gov.sa/strategy · https://mt.gov.sa/tourism-in-numbers · https://datasaudi.sa/en/sector/tourism · https://www.stats.gov.sa/documents/d/guest/hajj-report-1446h-en · https://spa.gov.sa/en/N2551734
Insurance/F&B/education: https://www.ia.gov.sa/SectorReports/Quarterly%20Insurance%20Sector%20Report%20for%201st%20Quarter%202026.pdf · https://doaj.org/article/4c8b014139234b4d8c07585b54ac7c8a · https://www.moe.gov.sa/en/education/general-education/kindergarten · https://www.moe.gov.sa/en/services/data-and-statistics-center/opendata

*Research note:* sector research was split across parallel passes (industry/energy, tourism/health/education, finance/telecom/agriculture/SME, Vision 2030/ports/aviation/jobs). Figures from secondary sources are flagged in the sector map; verify against primary releases before publishing.
