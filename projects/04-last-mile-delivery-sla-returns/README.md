# Project 4 — Last-Mile Delivery SLA & Returns

## At a glance

**Headline finding:** On-time delivery was 62.3%; COD orders failed at 19.5% vs 6.7% prepaid, and the top 3 failure reasons caused 72% of failures.

**Data:** Simulated. Simulated layers are labelled simulated everywhere they appear and are never presented as a real company's data.

**Decision:** Score orders before dispatch, fix address/COD checks pre-dispatch, and price prepaid incentives by break-even — a blanket discount did not pay.

**SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql) (run `python sql/run_sql.py`) · **Live dashboard:** [https://gita2023.github.io/Data-Analysis-Projects/projects/04-last-mile-delivery-sla-returns/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/04-last-mile-delivery-sla-returns/dashboard/) · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md)

![Last-Mile Delivery SLA & Returns — headline figure](reports/figures/cod_vs_prepaid.svg)

> **Sensitivity — what is assumed vs robust:** Failure rates are simulated; the pre-dispatch scoring design and break-even test are the deliverable. A blanket prepaid discount failing under stated assumptions is a genuine negative result, not a tuning artefact.

**Pain:** In Saudi e-commerce the last mile is where margin dies — COD refusals,
incomplete addresses, remote zones and peak-period overload turn paid orders
into three-attempt losses. **Evidence → decision → impact** is the frame of
this project: score every order *before dispatch*, apply a different playbook
per risk band, and price the interventions with break-even logic.

> ⚠ **Simulated data.** 12,000 fictional orders for a Saudi e-commerce
> operation in 2025, generated with a fixed seed and documented causal
> assumptions (see [data/README.md](data/README.md)). No real company data;
> intervention savings are labelled scenarios, not measured results.

## Questions

1. How bad are SLA, first-attempt failure and returns — and where (city, zone, courier, payment)?
2. What actually causes first-attempt failures and returns (Pareto, in SAR)?
3. Can we predict failed/late orders before dispatch well enough to act?
4. Which interventions pay for themselves, and at what break-even effect size?

## Headline findings (simulated, n = 12,000)

- **On-time 62.3%** (95% CI 61.4–63.1), first-attempt success **69.2%**,
  ultimately failed **11.4%**, late **26.4%**, returns **11.1%** of delivered.
- Cost per successful (delivered, not returned) delivery **SAR 36.21**;
  extra attempts alone cost **SAR 53,874**; failed orders strand
  **SAR 464,384** of order value.
- **COD is the big lever:** 36.3% of orders, but **19.5% failed vs 6.7%
  prepaid**, first-attempt failure 42.2% vs 24.3%, on-time 53.3% vs 67.4%
  (chi-square p ≈ 0, Cramér's V 0.19).
- **Remote zone:** on-time 45.5%, failed 20.9%, average cost SAR 59.9 vs
  SAR 19.9 urban. Smaller cities are the weakest city group (56.8% on-time);
  major cities cluster at 62–64% — geography mix, not city management, is
  most of the story.
- **Failure Pareto:** wrong/incomplete address 32.0% + refused COD 20.1% +
  customer unavailable 19.9% = **72% of first-attempt failures** — all three
  are addressable before dispatch.
- **Return Pareto:** fit/size 35.7%, changed mind 23.7%, arrived late 17.4%.
- **Cohorts:** Ramadan (March) on-time collapses to **48.5%**; new customers
  fail at 16.6% vs 7.7% for repeat customers.
- Cost drivers: distance (Spearman ρ 0.67) and attempts (ρ 0.61).

## Early-warning model

Logistic regression on **pre-dispatch features only** (payment, address
quality, zone, distance, category, segment, peak flag, time window, courier,
SLA) predicting failed-or-late: **ROC-AUC 0.752**, accuracy 0.717 vs 0.623
baseline, precision 0.667, recall 0.498 on 3,000 held-out orders.

| Risk band | Orders | Actual problem % | Failed % | Dispatch action |
|---|---:|---:|---:|---|
| Low (<20%) | 3,089 | 13.2% | 6.2% | Standard dispatch |
| Medium (20–40%) | 3,939 | 29.9% | 8.6% | WhatsApp confirmation + address pin |
| High (>40%) | 4,972 | 59.2% | 16.8% | Call, fix address/window, prepaid incentive or hold |

Strongest odds ratios: urban zone 0.15 and suburban 0.30 (vs remote),
longer SLA promise 0.27 per SD, peak period 1.74, COD 1.37.

## Intervention scenarios (assumptions stated, break-even shown)

| Intervention | Net saving/yr | Break-even reduction |
|---|---:|---:|
| Address verification for incomplete addresses (25% effect, SAR 1.5/order) | **SAR 14,299** | 8.7% |
| High-band dispatch playbook (22% effect, SAR 3/order) | **SAR 10,069** | 13.1% |
| COD confirmation before dispatch (20% effect, SAR 2/order) | **SAR 6,998** | 11.1% |
| Prepaid incentive shifting 10% of COD at 2% discount | **−SAR 684** | does not pay at these assumptions |

The negative prepaid-incentive result is kept deliberately: blanket discounts
destroy the saving; target the incentive at High-band COD only, or test a
smaller discount.

## Dispatch playbook

1. No dispatch for High-band COD with incomplete address until confirmed.
2. Address pin + landmark mandatory for remote; incomplete = Medium minimum.
3. Peak periods: extend the promised SLA honestly instead of breaching silently.
4. Maximum two blind attempts, then contact and reschedule.
5. Courier scorecard weekly, adjusted for city/zone/payment mix.
6. Fashion fit/size guidance; late-arrival returns tracked back to SLA breaches.

## A-to-Z process used

Problem framing → simulated data with documented causal rules → cleaning log
(duplicates, missing values, negative distances) → KPIs and breakdowns →
monthly/segment cohorts → failure & return Pareto in SAR → chi-square,
Mann-Whitney with effect sizes, Wilson CI, Spearman → logistic early-warning
model with risk bands → intervention scenarios with break-even → standalone
HTML dashboard → playbook. Method detail: [../../docs/A_TO_Z_PROCESS.md](../../docs/A_TO_Z_PROCESS.md).

## How to run

```bash
pip install -r ../../requirements.txt
python data/generate_data.py     # regenerate simulated data (seed 42)
python notebooks/analysis.py     # KPIs, stats, model, scenarios, figures, dashboard data
# then open dashboard/index.html in a browser (works offline)
```

## Limitations & real deployment

Simulated causal structure means effect sizes reflect the documented
assumptions, not a real operation. A real deployment needs live
address-quality scoring at checkout, courier capacity/route data, actual
attempt-level timestamps, and an A/B test of each intervention (one city,
one intervention) before scaling. Model recall (0.498 at 0.5 threshold) is
tuned by the risk bands, not the threshold — operations should choose the
band cut-offs by call-centre capacity.

## Skills demonstrated

Operations analytics, cohort analysis, root-cause Pareto with SAR impact,
chi-square/Mann-Whitney/Wilson CI/Spearman, logistic regression with
odds-ratio interpretation and leakage control, scenario/break-even modelling,
reproducible Python, standalone HTML dashboard.
