# Motor Claims Settlement Clock

## At a glance

**Headline finding:** Median FNOL→payment was 15.7 days (p90 30.3) in the simulated claim lifecycle; parts wait was the largest bottleneck and import-parts claims took 24.1 vs 12.5 days in-stock.

**Data:** Mixed: published aggregates + simulated claim lifecycle. Simulated layers are labelled simulated everywhere they appear and are never presented as a real company's data.

**Decision:** Attack parts availability and inspection-evidence quality first; the combined scenario cut median settlement to 12.2 days and SLA breach to 4.5%.

**Live dashboard:** [https://gita2023.github.io/Data-Analysis-Projects/projects/13-motor-claims-settlement-clock/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/13-motor-claims-settlement-clock/dashboard/) · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md)

![Motor Claims Settlement Clock — headline figure](reports/figures/bottleneck_pareto.svg)

> **Sensitivity — what is assumed vs robust:** No published Saudi stage-level settlement distribution exists, so stage times are simulated and must not be quoted as market performance. Operations only: no fraud, pricing or driver profiling.

**Problem:** Saudi motor insurance is growing and losing money at the same time, and customers feel the claims process first. The operations question is not "how long does settlement take on average?" — it is "where does the clock actually stall — inspection, estimate approval, workshop queue, parts, repair or payment — and which lever buys the most cycle time per riyal?" Averages hide the answer: a glass claim, a cash-settled third-party claim and a dealer-repair own-damage claim waiting on imported parts are three different operations wearing one label.

**Scope:** operations only. No fraud detection, no underwriting or pricing model, and no driver characteristics (nationality, gender, age) anywhere in the data or the model. Claim amount is used only as an operations workload band.

**Data honesty:** published aggregates are **real** — 45 figures transcribed 2026-12-20 from the Insurance Authority's *Saudi Insurance Market Report 2025* and *Insurance Market Pulse Q1 2026* and a SAMA settlement-procedures announcement (primary sources opened), plus Unified Compulsory Motor Policy settlement periods and Najm case volumes via secondary reporting, flagged per row (`data/published_aggregates.csv`). The claim-level layer is **simulated**: 12,000 fictional claims for one unnamed insurer, accidents Jan 2024 – Dec 2025, followed to 31 Jan 2026 (23 still open), seed 42, with a full lifecycle timestamp chain and documented messy data. No published Saudi stage-level settlement-time distribution was found, so no simulated stage number may be quoted as market performance. See `data/README.md`.

## Published context (real)

- **Scale and margin pressure (Insurance Authority):** motor GWP SAR 15.6bn in 2025 (+12.2%), 11.0m insured vehicles (+6.8%), net combined ratio **107.3%** (2024: 87.2%), gross claims ratio 84.0% (70.4%), attributable expense ratio 22.3% (16.0%), motor claims about SAR 12.1bn (2024: SAR 9.9bn), retention about 99.1% — claims experience lands almost entirely on insurers' own books. Q1 2026 net combined ratio **102.5%**: improved, still above breakeven.
- **Cover mix:** about 75% compulsory third-party liability / 25% comprehensive by insured vehicles in 2025 (71% / 29% in Q1 2026). Indicative average TPL premium +16.6% in Q4 2025 year on year; indicative average claims severity +3.9% in 2025.
- **Claims experience is the consumer signal:** more than 440,000 complaints across all lines in 2025, monthly volume rising from about 26,000 (January) to about 44,000 (December); motor complaint intensity **12.4 per 10,000 active insured**, the highest of any line (health 9.0, general 6.4); **76% of complaints claims-related**. The Authority's 2026 conduct focus includes settlement timeliness and claims-procedure quality, and its customer-experience maturity baseline is 2 out of 5.
- **Settlement-time rules are complete-file clocks, not accident-to-payment clocks:** third-party individual claims up to SAR 2,000 with complete documents within 5 working days, and vehicle inspection within 3 days of submission under the standard form (SAMA, primary). The Unified Compulsory Motor Insurance Policy period is reported as 15 working days for individuals and 45 for juristic persons from a complete claim file, where settlement can mean an offer to repair (secondary legal summary, flagged for re-verification). This project never claims regulatory breach; its SLA figures use stated internal targets below.
- **Najm scale (secondary, flagged):** recorded traffic accidents reported up 15% in 2025; Najm handling 10,000–14,000 cases daily. The simulated book (about 6,000 claims a year) is one mid-size insurer, far below market scale.

## The settlement clock (simulated)

Stated internal SLA assumptions (calendar days, FNOL → payment): own-damage and third-party property 30 days, glass 7 days, total loss 45 days. Of 12,000 claims, 11,977 settled by follow-up end.

| Measure | Value |
|---|---:|
| Median FNOL → payment | **15.7 days** (95% CI 15.5–15.9) |
| p90 FNOL → payment | 30.3 days |
| Median accident → payment | 16.9 days (p90 31.7) |
| Median accident → FNOL delay | 0.79 days |
| SLA breach vs stated targets | **14.1%** |
| Complete-file → payment > 21 calendar days (proxy, not compliance) | 25.0% |

By claim type, the clock is four different operations:

| Claim type | Claims | Median | p90 | SLA breach |
|---|---:|---:|---:|---:|
| Own damage | 5,020 | 19.3d | 33.0d | 15.0% |
| Third-party property | 4,596 | 15.7d | 30.2d | 10.2% |
| Total loss | 813 | 13.4d | 20.6d | 0.0% |
| Glass | 1,548 | 5.9d | 9.2d | 30.4% |

Glass is the fastest claim and the worst SLA performer — a tight 7-day target against a 5.9-day median leaves no slack for inspection or fitting delays. Total loss never breaches a loose 45-day target. Route matters more than channel: cash settlement median 8.6 days (0.1% breach) vs repair 18.7 days (19.4% breach) — the repair-vs-cash choice is a cycle-time decision, not only a cost decision. Channel medians run from 14.7 days (app) to 16.3 (branch), but SLA breach by channel is **not** significantly different (chi-square p = 0.57, Cramér's V = 0.01): channel mix effects wash out once claim type and route differ. Regions differ statistically (Kruskal–Wallis p < 0.001) but trivially in size (epsilon-squared 0.003; Riyadh and Other median 16.1d vs Dammam/Jeddah 15.0d) — a reminder to report effect size next to every p-value.

## Where the clock stalls: stage decomposition and Pareto (simulated)

Stage days partition the FNOL → payment clock exactly (document completion is a parallel track). Mean stage days and share of all stage-days:

| Stage | Mean | Median | p90 | Share of clock | Mean if breached | Mean if within SLA |
|---|---:|---:|---:|---:|---:|---:|
| Parts wait | 3.23d | 0.33d | 10.17d | **18.7%** | 10.92d | 1.96d |
| Workshop queue | 2.73d | 1.67d | 6.71d | 15.8% | 5.35d | 2.30d |
| Estimate approval (incl. revisions) | 2.68d | 1.75d | 6.08d | 15.5% | 3.06d | 2.62d |
| Inspection wait | 2.61d | 2.08d | 4.96d | 15.1% | 2.83d | 2.58d |
| Payment | 2.61d | 2.17d | 4.75d | 15.1% | 3.42d | 2.47d |
| Repair (incl. supplementary) | 1.96d | 1.12d | 5.08d | 11.4% | 3.29d | 1.74d |
| Estimate preparation | 1.46d | 1.21d | 2.75d | 8.4% | 1.42d | 1.46d |

Two readings matter. First, **parts wait is a tail problem, not a typical-claim problem**: median 0.33 days but p90 10.17 days, and breached claims average 10.92 parts-wait days vs 1.96 within SLA. Import-parts claims settle at a median of 24.1 days vs 12.5 for in-stock parts (Mann–Whitney rank-biserial r = 0.54, a large effect). Second, **inspection wait and payment are broad, shallow delays** — they move every claim a little, so they move the median, while parts and workshop queue decide who breaches. Estimate preparation is the smallest stage and identical for breached and non-breached claims: spending there buys almost nothing. Dealer workshop queues (median 4.3d) run far longer than independent queues (1.6d; r = 0.59), and Ramadan stretches inspection wait (median 2.9d vs 2.0d; r = 0.31) — capacity planning must be seasonal, not annual-average.

Kaplan–Meier time-to-settle curves (manual estimator, 23 open claims censored at follow-up end) give KM medians of 20 days (own damage), 16 (third-party property), 14 (total loss) and 6 (glass); by channel, app 15 days vs 17 for branch, call centre and Najm.

## Inspection evidence quality cuts rework (simulated)

This is the field-evidence lever, and it is where inspection experience transfers directly into claims operations. Evidence was complete at inspection for 76.2% of settled claims; documents were incomplete at FNOL for 24.8%; 24.3% of claims had at least one estimate revision and 7.2% a supplementary claim.

| Measure | Evidence complete | Evidence incomplete |
|---|---:|---:|
| Median settlement | 15.4d | 16.9d (r = 0.08, small but real) |
| Estimate revision rate | 17.4% | **46.2%** (Cramér's V = 0.29) |
| Supplementary claim rate | 5.2% | **13.7%** |

Incomplete evidence nearly triples revision loops. In the driver model below, evidence completeness has an odds ratio near 1 **after** conditioning on the revision flag — because evidence works *through* revisions. Controlling for the mediator hides the lever; the operations reading is to fix evidence at inspection (photo set, damage report, estimate inputs captured first time), not to chase revisions faster downstream.

## Early-warning driver model (simulated)

Logistic regression for SLA breach in the main repair queue (settled own-damage and third-party property repair claims; glass fast-track and cash/total-loss routes are managed separately), using only process features known by estimate approval — no later stage durations, no supplementary-claim flag, so no leakage. Train 5,339 / held-out test 1,780; breach prevalence 17.0%.

- **Held-out AUC 0.855**, Brier 0.119. Highest-risk decile breaches at **61.8%** vs **1.1%** in the lowest — a usable daily triage queue for expediters, parts pre-orders and proactive customer updates.
- Strongest odds ratios: in-stock parts **0.03** and regional parts **0.12** vs import parts (parts availability is the single biggest breach signal known at approval); amount band > SAR 40k **3.33** and SAR 20–40k 1.58 vs ≤ SAR 2k; dealer workshop **1.90**; inspection wait **1.54 per standard deviation**; estimate revision already occurred **1.54**; Najm channel 1.27 and branch 1.23 vs app; Riyadh 1.26 vs Dammam; summer accident 1.19.
- Reading: by approval time the breach risk is already largely written — in the parts bin, the workshop queue and the revision history. The model's job is to surface those claims while there is still time to pre-order, re-slot or set customer expectations, not to judge claimants.

## Operations scenarios (labelled assumptions)

Each scenario applies a stated stage effect to every settled simulated claim; costs annualised over about 6,000 claims a year. Effects and costs are assumptions to replace with an insurer's own numbers — the ranking method is the deliverable.

| Scenario | Median | p90 | SLA breach | Annual cost | Cost/claim | Breaches avoided/yr | Cost/breach avoided |
|---|---:|---:|---:|---:|---:|---:|---:|
| Current process | 15.7d | 30.3d | 14.1% | — | — | — | — |
| Workshop slot booking (queue −30%) | 14.9d | 28.6d | 11.5% (−2.6pp) | SAR 300k | SAR 50 | 155 | **SAR 1,929** |
| Digital estimate approval (approval −45%) | 14.3d | 28.6d | 11.7% (−2.4pp) | SAR 450k | SAR 75 | 146 | SAR 3,093 |
| Parts pre-ordering (regional −40%, import −45%) | 15.1d | 27.0d | **9.6% (−4.5pp)** | SAR 1.08m | SAR 180 | 272 | SAR 3,968 |
| Add inspection capacity (+6 inspectors, wait −35%) | 14.7d | 29.0d | 12.3% (−1.9pp) | SAR 1.08m | SAR 180 | 112 | SAR 9,686 |
| Combined programme | **12.2d** | **22.2d** | **4.5% (−9.6pp)** | SAR 2.76m | SAR 461 | 577 | SAR 4,787 |

Parts pre-ordering barely moves the median (−0.6d) but cuts breaches most, because it attacks the tail; digital approval moves the median most per riyal among single levers; slot booking is the cheapest breach avoided; extra inspectors help the median and Ramadan resilience but are the most expensive way to avoid a breach — hire for seasonal cover and evidence quality, not as the breach fix. Sequencing: slot booking and digital approval first (cheap, broad), parts pre-ordering for the tail, inspection capacity targeted at Ramadan/summer peaks and evidence standards.

## Operations playbook

1. **Instrument the clock by stage, weekly.** Report median and p90 days per stage, share of stage-days, and breached-vs-within stage means. Manage the tail (p90, breach) separately from the median — they have different owners.
2. **Pre-order parts at estimate approval** for regional/import availability flags; the approval timestamp, not workshop arrival, should start the parts clock. Track import-parts claims as a named queue with customer updates.
3. **Book the workshop slot at approval**, with queue visibility by tier; steer overflow from dealer queues where repair quality allows, and price dealer capacity honestly in cycle time.
4. **Digitise estimate approval**: straight-through approval for low-value, evidence-complete estimates; human review reserved for large amounts and revisions. Every revision loop needs a reason code.
5. **Enforce an evidence standard at inspection** — photo set, damage report, estimate inputs — audited by channel; incomplete-evidence rate is a leading indicator of revisions and supplementary claims weeks later.
6. **Staff inspection seasonally** (Ramadan and summer rosters, Riyadh/Other-region cover) and protect the 3-day inspection discipline; measure inspection wait by week, not by year.
7. **Triage at approval with the breach model**: top-decile claims get an expediter, a parts check and a proactive customer message with a realistic date. A promised date kept beats a fast average with a silent tail.
8. **Fix the glass clock separately**: a 7-day target needs same-week inspection and fitting capacity, or an honest target. Fast claims breaching a tight target still generate complaints.
9. **Measure regulatory clocks correctly**: complete-file dates, working-day calendars and the correct settlement definition, reported apart from internal FNOL-to-payment SLAs.

## Limitations

The claim-level layer is simulated from stated assumptions: stage medians, channel and tier effects, evidence and rework probabilities, Ramadan/summer patterns and scenario effects are not measured Saudi market values, and Ramadan Gregorian alignment is approximate. Published aggregates anchor scale, mix and complaint pressure only; they do not calibrate settlement times, because no published stage-level distribution was found. Bodily-injury, legal-dispute, subrogation and salvage paths are not modelled; amount is an operations band only; scenario costs are illustrative. Real deployment: the insurer's timestamped claims extract with complete-file dates, workshop and parts capacity data, revision reason codes, and complaint linkage — then re-estimate every number here before acting on it.

## Sources

- Insurance Authority, *The Saudi Insurance Market Report 2025* (July 2026): https://www.ia.gov.sa/SectorReports/The%20Saudi%20Insurance%20Market%20Report%202025.pdf
- Insurance Authority, *Saudi Arabia Insurance Market Pulse Q1 2026* (September 2026): https://www.ia.gov.sa/SectorReports/Quarterly%20Insurance%20Sector%20Report%20for%201st%20Quarter%202026.pdf
- SAMA, announcement on procedures for settlement of compulsory motor insurance claims for individuals: https://www.sama.gov.sa/en-us/mediacenter/news/pages/news01122016.aspx
- Unified Compulsory Motor Insurance Policy settlement periods via legal summary (secondary, flagged): https://hindlaws.com/en/blog/saudi-insurance-claim-file-denial-notice-deadlines.html
- Najm case volumes via Atlas Magazine reporting of Najm CEO statement (secondary, flagged): https://www.atlas-mag.net/en/articles/traffic-accidents-surge-saudi-roads-2025

## Skills demonstrated

Published-aggregate transcription with provenance and secondary-source flagging, regulatory-clock interpretation, calibrated lifecycle simulation with causal stage structure and rework loops, logged data cleaning, exact stage decomposition of a cycle-time clock, bottleneck Pareto analysis, manual Kaplan–Meier survival curves with censoring, hypothesis tests with effect sizes, leakage-safe early-warning logistic model with held-out AUC and odds ratios, operations scenario costing (days saved and breaches avoided per riyal), SVG figures, standalone HTML dashboard.

Run: `python data/generate_data.py && python notebooks/analysis.py`, then open `dashboard/index.html`.
