# Project 6 — Workforce Turnover & Saudization Planning

## At a glance

**Headline finding:** Simulated turnover was 21.3%; 29.2% of leavers exited within 12 months, and retention alone barely moved the 36.4% Saudization ratio without targeted Saudi hiring (scenario: 44.2%).

**Data:** Simulated. Simulated layers are labelled simulated everywhere they appear and are never presented as a real company's data.

**Decision:** Fix early-exit process drivers (pay vs market, onboarding, overtime) and plan Saudi hiring against 12-month ratio scenarios with a buffer.

**Live dashboard:** [https://gita2023.github.io/Data-Analysis-Projects/projects/06-workforce-turnover-saudization-planning/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/06-workforce-turnover-saudization-planning/dashboard/) · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md)

![Workforce Turnover & Saudization Planning — headline figure](reports/figures/retention_curves.svg)

> **Sensitivity — what is assumed vs robust:** Nationality is used only for ratio accounting and excluded from the risk model. Turnover drivers recover generator assumptions; the ratio arithmetic and fairness design transfer directly.

**Pain:** Nitaqat classification depends on the Saudi-national share of the workforce. When Saudi hires leave early, the ratio slides, visa capacity and permit renewals are threatened, and HR rehires reactively. Most companies manage this in spreadsheets, after the damage.

**Evidence → Decision → Impact:** measure retention with cohorts, find the *process* drivers of early exit (pay vs market, onboarding, overtime, manager span), intervene by risk band, and plan Saudi hiring against 12-month ratio scenarios with a buffer above the band floor.

> ⚠ **Simulated data.** 2,400 simulated employees at a fictional Saudi construction/services employer, generated with documented rules (seed 42). No real people or company. Nationality is used only for Saudization ratio accounting and is **excluded** from the risk model; gender is not collected.

## Fairness framing

This project is about retention and workforce planning — not screening or ranking people by nationality. In the simulation, Saudi hires face a higher outside-option hazard (a labour-market/pay-competition assumption, stated openly). The model's job is to find fixable process conditions for **everyone**: pay fairness, onboarding quality, workload, training and career paths. Any real deployment needs PDPL-compliant HRIS handling, purpose limitation, and human review of interventions.

## Questions

1. How high is turnover, and how much is early exit (<6 / <12 months)?
2. Which departments and cohorts retain worst?
3. Which process factors predict early exit — without using nationality or gender?
4. Where is the Saudization ratio heading in 12 months under current turnover, improved retention, and targeted hiring?
5. How many Saudi hires are needed to reach/hold illustrative band thresholds?

## Headline findings (simulated)

- **Turnover 2025: 21.3%** (278 exits; 95% CI ≈19.1–23.6%). Descriptive accounting by group: Saudi 27.3%, non-Saudi 17.7% — driven in this simulation by outside options and pay competition, which is exactly why retention levers matter.
- **Early exit: 15.8% within 6 months, 29.2% within 12 months** of hires with 12 months observed. Median leaver tenure 8.6 months.
- Retention at 12 months by cohort: 2022 **68.3%**, 2023 **70.6%**, 2024 **72.1%** (Kaplan-Meier); at 24 months ≈57–61%.
- Highest early exit: **Sales 34.1%** and **Customer Service 32.1%**; lowest IT 24.3%. Department differences overall are **not** statistically credible here (chi-square p=0.24, Cramér's V=0.07) — process factors matter more than department labels.
- Leavers' median salary vs market **−2.0%** vs stayers **+2.9%** (Mann-Whitney p≈3.5×10⁻¹⁶, rank-biserial 0.24).
- Exit reasons: Better offer 26.8%, Pay 22.0%, Workload 15.8%, Manager 11.2%.
- Turnover cost scenario (50% of annual salary per exit): **SAR 16.3M in 2025** — an assumption-labelled scenario, not a measured cost.
- Saudization ratio: 35.5% (Jan 2023) → **36.4%** (Dec 2025; 503 Saudi of 1,383 active).

## Early-exit model (process features only)

Logistic regression predicting exit <12 months from salary-vs-market, overtime, manager span, training, commute, onboarding, department, level, contract and city. **Excluded: nationality, gender.**

- Held-out **ROC-AUC 0.65**, precision 0.39, recall 0.56 (accuracy below the majority baseline — reported honestly; the ranking/bands are the useful output, not hard classification).
- Strongest protective factor: salary vs market (odds ratio 0.62 per +1 SD); onboarding 0.77; training 0.80. Risk raisers: overtime 1.30, manager span 1.23, commute 1.20 per +1 SD.
- Risk bands separate cleanly: Low 10.4% actual early exit, Medium 18.3%, High **38.0%** — the High band gets stay interviews and pay/workload/manager action plans.

## Nitaqat scenarios (illustrative thresholds)

Developed Nitaqat places entities in five bands — Red, Low Green, Mid Green, High Green, Platinum — with minimum ratios set by a formula varying by economic activity and entity size (MHRSD Procedural Guideline, Nitaqat Mutawar Program v2.0: https://www.hrsd.gov.sa/sites/default/files/2023-06/E20210523.pdf; the Yellow band no longer exists). Higher bands preserve visa requests, transfers and permit renewals; Red blocks them. Sources: https://rw.sa/en/knowledge/saudization-nitaqat-guide · https://www.qoyod.com/en/calculators/nitaqat-calculator/ · https://mercans.com/glossary/saudi-arabia-saudization-nitaqat/

Thresholds used here (Low 30%, Mid 35%, High 40%, Platinum 50%) are **illustrative only** and do not match any single real entity. That was already true under the 2021 guide, where each band minimum is a formula (y = m·ln(x) + c) varying by economic activity and workforce size. It is more true now: MHRSD announced a new three-year Nitaqat Mutawar phase on 19 February 2026 (applying April 2026 to December 2028, targeting 340,000+ additional Saudi jobs), with a 2026 procedural guide whose band entry thresholds vary by sector and year (2026–2028 constants), Qiwa-documented contracts required for a Saudi employee to count from 15 April 2026, and the under-six-employees exemption removed. The five band names are unchanged, but a fixed 30/35/40/50 ladder will misclassify real entities in both directions — construction and cleaning contracting start far below it, some retail activities far above. Verify your entity's actual thresholds on Qiwa/MHRSD before using any scenario here.

12-month projection from Dec 2025 (36.4%):

| Scenario | Ratio after 12m |
|---|---:|
| Current turnover, replacement hiring 40% Saudi | 35.1% |
| Improved retention (−30% exits), same hiring | 35.4% |
| Improved retention + 20 extra Saudi hires/month | **44.2%** |

Saudi hires needed today to reach illustrative thresholds: High Green **+84**, Platinum **+377** (Low/Mid already met). Retention alone barely moves the ratio when replacement hiring mix is unchanged — hiring mix and retention must move together. Qualitatively, holding a buffer above your band floor protects visa/transfer capacity; drifting into Low Green/Red freezes it.

## HR playbook

1. Stay interviews at months 3 and 9 for High-band employees; close the loop on pay/workload/manager issues.
2. Pay-review trigger: >10% below market in high-turnover role families.
3. Onboarding quality gate: buddy, 30-60-90 plan, training booked in quarter one.
4. Cap sustained overtime and manager span in frontline rosters.
5. Monthly ratio forecast with a buffer target; hire ahead of projected dips.
6. Audit the risk model for proxy leakage; never score individuals by nationality or gender.

## How to run

```bash
pip install -r ../../requirements.txt
python data/generate_data.py
python notebooks/analysis.py
# open dashboard/index.html in a browser (standalone, offline)
```

## Limitations & real deployment

Simulated hazard structure; model AUC is modest by design (real early exit is noisy). Real deployment needs HRIS/GOSI/Qiwa-aligned records, PDPL-compliant processing, validated market-pay benchmarks, manager-level aggregation safeguards (small-team privacy), and prospective validation before any intervention targeting. Nitaqat thresholds must come from the entity's actual MHRSD activity/size formula.

## Skills demonstrated

Kaplan-Meier retention cohorts, chi-square/Mann-Whitney with effect sizes, logistic regression with fairness exclusions and honest baselines, monthly headcount/ratio simulation, scenario planning, standalone HTML dashboard.
