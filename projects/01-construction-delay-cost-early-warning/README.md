# 01 — Construction Delay & Cost Early Warning

## At a glance

**Headline finding:** 65.0% of simulated projects finished late and 56.9% over budget; midpoint progress was the strongest early-warning signal (Spearman ρ = −0.71).

**Data:** Simulated (benchmark-calibrated). Simulated layers are labelled simulated everywhere they appear and are never presented as a real company's data.

**Decision:** Review projects at midpoint against progress, change-order and material-delay triggers, not at month-end.

**SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql) (run `python sql/run_sql.py`) · **Live dashboard:** [https://gita2023.github.io/Data-Analysis-Projects/projects/01-construction-delay-cost-early-warning/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/01-construction-delay-cost-early-warning/dashboard/) · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md)

![Construction Delay & Cost Early Warning — headline figure](reports/figures/delay_distribution.svg)

> **Sensitivity — what is assumed vs robust:** The AUC 0.97 early-warning score is an upper bound: midpoint progress in the generator is partly derived from final delay, so a real deployment must re-estimate it on completed-project history. Driver rankings are more robust than the headline AUC.

**Can we see a Saudi construction project going late and over budget early enough to act — and what drives it?**

> Status: ✅ Complete · Data: **clearly labelled simulated portfolio** (160 projects), benchmarked against published Saudi construction studies · Stack: Python (pandas, SciPy, scikit-learn, matplotlib), standalone HTML dashboard
>
> **Dashboard:** [open the live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/01-construction-delay-cost-early-warning/dashboard/) or [`dashboard/index.html`](dashboard/index.html) locally — works offline, no server. Every number on it is injected by the analysis code from [`reports/results.json`](reports/results.json), so dashboard and code cannot drift apart.

## The problem

Published research on Saudi construction delivery reports persistent overruns — Alotaibi, Sohail & Soetanto (2025, *Buildings* 15(18), 3426; https://doi.org/10.3390/buildings15183426), a study of 222 completed projects, cites 64% of projects exceeding planned time and 53% exceeding cost, with change orders, estimation accuracy, stakeholder coordination and corrective scheduling among the priority improvement areas. Project teams typically discover the overrun through monthly reports, after recovery is expensive.

This project builds the analysis a project-controls team actually needs: how large overruns are, which factors drive them, which differences are statistically credible, and whether a live project's risk of severe delay can be scored from midpoint indicators — early enough to intervene.

**Who this is for:** contractors, consultants, PMOs and developers running portfolios of building/infrastructure projects in Saudi Arabia — and hiring managers assessing whether an analyst understands engineering operations, not just charts. It draws on the author's 15+ years of civil inspection/supervision in Saudi Arabia and Primavera P6 training.

## Questions and headline answers

1. **How large are overruns?** 65.0% of projects finish late (on-time rate 35.0%, 95% CI 28.0–42.7%), 56.9% finish over budget, and 15.6% finish severely late (>20% schedule overrun). Median delay is 5.0% (24 days); the worst decile exceeds 25.3%. Median cost overrun is 1.2%, but positive overruns sum to **SAR 594.6 million** of cost at risk across the portfolio — the tail, not the average, is where money is lost.
2. **What drives delay?** Change orders (+4.1 delay points per +1 SD in regression), material delay (+3.9), labour shortage (+3.1) and NCRs (+2.2). Midpoint progress is the strongest single signal (Spearman ρ = −0.71): by halfway, late projects are already visibly behind.
3. **Which differences are credible?** Labour-shortage projects show median delay 10.4% vs 2.1% without (Mann-Whitney p = 0.00015, |rank-biserial r| = 0.37). Sector differences are real (Kruskal-Wallis p = 0.00042, ε² = 0.11): Healthcare median delay 15.9% and Commercial 12.1% vs Education 0.1%. Procurement-type differences are **not** statistically credible in this portfolio (p = 0.061, ε² = 0.03) despite Framework projects looking best on medians — a good example of not over-claiming from a chart.
4. **Can we score risk early?** Yes, in simulation: a logistic-regression score using **midpoint indicators only** (progress, SPI/CPI, change orders, RFIs, NCRs, inspection pass rate, material/payment delays, labour shortage) reaches held-out ROC-AUC 0.97, recall 1.00 and precision 0.55 for severe delay (>20%). It catches every severe case in the test set at the cost of false alarms a PMO can afford to review. Accuracy 0.88 vs 0.85 for always predicting "not severe".
5. **Where to intervene first?** A watchlist ranked by expected cost at risk (severe-delay probability × contract value × median severe cost overrun), with Low/Medium/High risk bands (125 / 9 / 26 projects). Top exposure: SIM-017, a small-contractor commercial project in Dammam/Eastern, 98% severe-delay probability and SAR 34.9 million expected cost at risk.

## Data — simulated, honestly

Real portfolio data from Saudi contractors/PMOs is commercially sensitive and not public, so [`data/generate_data.py`](data/generate_data.py) generates a **simulated** portfolio of 160 projects (fixed seed 42, identical CSV every run). No real company, contractor or project is represented; IDs are synthetic (`SIM-001`…).

- **Fields (29):** region, sector, contractor size, procurement type, contract value, planned/actual duration and cost, delay and overrun %, design changes, change orders, RFIs, NCRs, inspection first-pass rate, material/labour/weather/payment delays, midpoint progress, SPI/CPI at midpoint, outcome flags and risk label. Full dictionary: [`data/README.md`](data/README.md).
- **Causal structure:** a latent project-difficulty factor drives early indicators together; change orders, design changes, RFIs, NCRs/rework, inspection failures, material delays, labour shortage, weather and payment delays extend duration; cost overrun follows delay plus change orders, NCRs and delays — all with noise, so relationships must be discovered, not read off.
- **Benchmarking:** intercepts calibrated to published Saudi findings (~64% time overrun, ~53% cost overrun). The generated portfolio lands at 65.0% late and 56.9% over budget — a plausibility check, not a reproduction of any study.
- **Messy-data realism, documented:** 3 exact duplicate rows, 5 missing inspection pass rates, 4 missing payment delays, 1 contract-value outlier (typed extra zero). Cleaning decisions are logged in code and in `results.json`.

## A-to-Z process

Following [`docs/A_TO_Z_PROCESS.md`](../../docs/A_TO_Z_PROCESS.md):

1. **Framing** — decision: where should a PMO intervene this month? KPIs defined before touching data (on-time %, over-budget %, median delay/overrun, severe-delay rate >20%, cost at risk in SAR).
2. **Sourcing** — documented simulation (above); data dictionary written.
3. **Cleaning & validation** — 163 raw rows → 160 projects: duplicates dropped by ID, missing values median-imputed within sector, contract-value outlier flagged by IQR fence on log value and capped at sector 99th percentile for value maths; assertions fail loudly (unique IDs, ranges, delay % recomputed from days).
4. **EDA** — delay distribution (IQR −3.7% to +14.3%), medians by sector/region/contractor size/procurement. Small contractors: median delay 8.4% and 27.8% severe rate vs large contractors 1.1% and 4.4%.
5. **Statistics** — Spearman correlations with p-values; Mann-Whitney and Kruskal-Wallis tests with effect sizes; Wilson 95% CI for on-time rate. Weather delay is the honest null: ρ = +0.08, p = 0.33 — not every plausible driver matters.
6. **Modelling** — linear regression for delay drivers (held-out R² = 0.42, MAE 8.6 delay points vs 10.9 for a median baseline; residual mean ≈ 0). Logistic regression early-warning score from midpoint features only — outcome fields never used as inputs, no leakage — with stratified held-out evaluation and Low (<25%) / Medium (25–55%) / High (>55%) risk bands. IQR anomaly flags feed the watchlist.
7. **Evaluation** — baseline comparisons throughout; limitations below.
8. **Dashboard** — standalone HTML, KPI cards, delay histogram, sector/region medians, correlation chart, ranked watchlist, trigger table, methods and limitations, prominent simulated-data badge.
9. **Recommendations** — pain → evidence → decision → impact (below).
10. **Reproducibility** — scripted pipeline, fixed seeds, `results.json` as the single source of numbers, SVG figures in [`reports/figures/`](reports/figures/).

## Key findings (pain → evidence → decision → impact)

**1. The tail is the problem.**
Pain: average delay looks manageable while a minority of projects destroy budget. Evidence: median delay 5.0%, but 15.6% of projects exceed 20% and positive cost overruns total SAR 594.6M. Decision: manage a severe-delay watchlist, not portfolio averages. Impact: recovery effort concentrates where SAR exposure is largest.

**2. Midpoint progress already tells the story.**
Pain: overruns surface in monthly reports too late. Evidence: severe-delay projects sit at a median 38.3% progress at planned midpoint (SPI 0.77) vs 49.2% (SPI 0.98) for the rest; ρ = −0.71 with final delay. Decision: escalate any project below ~40% progress or SPI 0.80 at midpoint to a recovery plan within two weeks. Impact: half the programme remains to recover, instead of discovering delay at handover.

**3. Change orders are a schedule decision, not paperwork.**
Pain: changes approved without schedule-impact pricing. Evidence: change orders are the largest regression driver (+4.1 delay points per +1 SD); severe projects carry a median 6 change orders vs 3. Decision: no change order approved without a schedule- and cost-impact statement. Impact: fewer "free" changes converting directly into delay and claims.

**4. Quality records are schedule risks.**
Pain: NCRs and inspection failures treated as QA administration. Evidence: NCRs ρ = +0.45 with delay; inspection pass rate ρ = −0.44; severe projects median 9 NCRs and 0.80 first-pass rate vs 6 and 0.86. Decision: review NCR ageing and first-pass rate in the same meeting as progress. Impact: rework is caught while it is still cheap.

**5. Labour, materials and payments starve progress first.**
Pain: resource and cash-flow problems show up as delay months later. Evidence: labour-shortage median delay 10.4% vs 2.1% (p = 0.00015); severe projects median 37 material-delay days and 37 payment-delay days vs 16 and 25. Decision: track material-delivery and payment-delay days as leading indicators with named owners. Impact: expediting and payment escalation happen before the programme slips.

## Early-warning triggers (from the analysis)

Median midpoint indicator values, severe-delay vs other projects — crossing the severe-side value is an escalation trigger:

| Indicator | Severe-delay projects | Other projects |
|-----------|----------------------|----------------|
| Progress % at midpoint (planned 50%) | 38.3% | 49.2% |
| SPI at midpoint | 0.77 | 0.98 |
| CPI at midpoint | 0.92 | 1.00 |
| Change orders | 6 | 3 |
| NCRs | 9 | 6 |
| RFIs | 37 | 29 |
| Inspection pass rate | 0.80 | 0.86 |
| Material delay | 37 days | 16 days |
| Payment delay | 37 days | 25 days |

## How to run

```bash
# from the repository root
python -m venv .venv
# Windows: .venv\Scripts\activate   |   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

cd projects/01-construction-delay-cost-early-warning
python data/generate_data.py     # simulated CSV, fixed seed
python notebooks/analysis.py     # cleaning -> statistics -> models -> results.json + dashboard
# then open dashboard/index.html in any browser
```

Outputs: `reports/results.json` (every headline number), `reports/figures/*.svg` (delay distribution, median delay by sector, correlations, delay vs cost), and the dashboard with exact results injected.

## Limitations — read before quoting any number

- **Simulated data.** Effect sizes reflect the documented generation rules plus noise. This project proves method and decision logic; it cannot prove how any real contractor, sector or region performs. Sector/region rankings here must not be quoted as Saudi market facts.
- **Benchmarking is approximate.** Matching published overrun *rates* does not validate the simulated *mechanisms*.
- **Model optimism.** Midpoint progress is generated partly from final delay, so early-warning performance (AUC 0.97) is an upper bound; real progress data is noisier and sometimes gamed. Back-test on completed real projects before trusting thresholds.
- **Small subgroups.** Healthcare (n=11) and Madinah (n=7) medians rest on few projects; the analysis flags this rather than hiding it.
- **Missing real-world variables:** client type, contract form detail, design completeness at award, ground conditions, permit delays, and escalation/claims outcomes would all matter in deployment.

**What a real deployment needs:** live feeds from the PMO's planning (Primavera P6/MS Project), document control (RFIs, submittals), QA/QC (NCRs, inspection requests), procurement (material deliveries) and finance (payment certificates); a completed-projects back-test; threshold calibration with project-controls managers; and a weekly watchlist review with named owners.

## Skills demonstrated

Problem framing with a decision owner · simulation design with documented assumptions · data cleaning/validation with logged decisions · EDA · descriptive statistics with median/IQR · Spearman correlation · Mann-Whitney/Kruskal-Wallis with effect sizes · Wilson confidence intervals · multiple regression with held-out evaluation and baseline comparison · logistic-regression risk scoring without leakage (precision/recall/ROC-AUC/confusion matrix) · anomaly detection · standalone HTML dashboard design · pain → evidence → decision → impact recommendations · reproducible Python pipeline.
