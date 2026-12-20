# Saudi Ports Throughput Monitor: Gateway Strength, Transshipment Risk

## At a glance

**Headline finding:** Published Mawani throughput was 8.32M TEU in 2025 (+10.6% YoY) but below the 2023 peak; transshipment share fell from 38.3% to 23.2% while gateway cargo grew 22.7% (2023–2025).

**Data:** Mixed: published Mawani aggregates + simulated port layer. Simulated layers are labelled simulated everywhere they appear and are never presented as a real company's data.

**Decision:** Plan capacity on durable gateway growth, not headline TEU, and stress-test transshipment recovery and further loss.

**Live dashboard:** [https://gita2023.github.io/Data-Analysis-Projects/projects/09-saudi-ports-throughput-monitor/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/09-saudi-ports-throughput-monitor/dashboard/) · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md)

![Saudi Ports Throughput Monitor — headline figure](reports/figures/annual_teu_mix.svg)

> **Sensitivity — what is assumed vs robust:** Annual totals, mix and shares are published figures; the monthly port split is a labelled simulated layer reconciled to those totals. The trend model failed across the structural break (MAPE 19.6%) — reported, not hidden.

**Problem.** Mawani container volumes recovered in 2025 — but headline TEU
growth hides mix risk. Gateway cargo (Saudi imports + exports) follows domestic
demand; transshipment follows carrier network decisions and can leave quickly,
as it did through the Red Sea disruption. Port and logistics planners need to
know how much growth is durable, where concentration sits, and what a
transshipment shock or recovery would do to volumes.

**Data honesty.** Annual and monthly aggregates are published Mawani figures
transcribed with per-row sources (retrieved 2026-12-20). The port-month
operational layer is simulated and labelled, calibrated so annual sums
reconcile to the published totals. See [`data/README.md`](data/README.md).

## Headline findings (published)

| Year | Total TEU | Gateway (imp+exp) | Transshipment | Trans. share |
|---|---|---|---|---|
| 2022 | 7,534,307 | 4,563,074 | 2,971,233 | 39.4% |
| 2023 | 8,443,746 | 5,206,256 | 3,237,490 | 38.3% |
| 2024 | 7,521,306 | 5,797,122 | 1,724,184 | 22.9% |
| 2025 | 8,317,235 | 6,389,887 | 1,927,348 | 23.2% |

- **2025 total 8.32M TEU, +10.6% YoY** — a recovery, but still below the 2023
  peak of 8.44M.
- **The recovery is gateway-led.** Gateway TEU grew **+22.7% from 2023 to 2025**
  (+11.3% in 2024, +10.2% in 2025) straight through the disruption, while
  transshipment fell **−40.5%** over the same period (−46.7% in 2024, +11.8%
  in 2025).
- **Transshipment share collapsed from 38.3% (2023) to 23.2% (2025)** and has
  not normalised. Published monthly 2025 mean share 23.3% (bootstrap 95% CI
  22.1–24.4%).
- **Seasonality (published monthly 2025):** December peak (800,089 TEU,
  seasonal index 1.16), February trough (552,484, index 0.80) — a 45%
  peak-to-trough swing planners must staff for.
- **Concentration:** Jeddah 51.7% and Dammam 31.0% of Mawani TEU in 2025
  (published anchors); HHI 0.37 across the five port groups in the simulated
  layer, down from 0.45 in 2023 as volume shifted Gulf-side.

## Reconciliation and data quality

- Annual components sum **exactly** to published totals in all four years.
- 2025 monthly totals sum to 8,306,639 vs annual 8,317,235 (0.13% gap,
  release revisions).
- Two monthly splits are flagged as printed, not silently fixed: Feb 2024
  components exceed the total by 40,000 TEU; Oct 2025 exports leave a 128,515
  TEU residual.
- Missing monthly splits stay missing — never back-derived from percentages.
- Simulated layer annual sums reconcile to published totals within 3 TEU
  (rounding).

## Structural break

Published transshipment share averaged 38.9% in 2022–23 and 23.0% in 2024–25.
Four annual points cannot carry a formal break test alone, so the test runs on
the simulated Jeddah monthly series (2023 vs 2024–25 transshipment share:
54.5% → 35.7%, Mann-Whitney p ≈ 1.5×10⁻⁶). The separation is simulation-tight
(rank-biserial = −1.0) and is reported as a method demonstration; the
published annual shares are the evidence.

## Forecast (simulated layer, 2025 hold-out)

| Method | National MAPE | Jeddah MAPE | Dammam MAPE |
|---|---|---|---|
| Seasonal naive | 9.6% | 13.3% | 9.9% |
| **Holt exponential smoothing + seasonal** | **4.4%** | **5.6%** | 9.3% |
| Trend + seasonality regression | 19.6% | 38.7% | **5.7%** |

The trend regression fails exactly where the structural break lives (Jeddah) —
a textbook warning against extrapolating pre-disruption trends. Using the
best national method, the 2026 forecast is **8.91M TEU** (simulated layer;
Jeddah 4.68M, Dammam 2.67M), with 80% intervals from hold-out residuals in
`reports/results.json`.

## Capacity and congestion

- Published anchors vs stated terminal capacity, 2025: **Jeddah 42.1%**
  (4.30M vs 10.2M RSGT + DP World stated capacity), **Dammam 67.9%**
  (2.58M vs 3.8M SGP capacity after the Terminal 2 expansion). Dammam runs
  materially hotter; Jeddah has headline headroom for transshipment recovery.
- Simulated congestion indicators flag Dammam peak-month berth occupancy
  (77.7% max) and dwell (6.3 days max) as the watch item. These are simulated
  mechanism outputs, not measured performance. Occupancy–dwell Spearman
  ρ = 0.65 in the simulated layer.

## Scenarios (labelled assumptions)

Revenue proxy assumes SAR 450 per transshipment TEU — an assumption for scale,
not a published tariff.

| Scenario | TEU change | New total | Total change |
|---|---|---|---|
| Transshipment −10% | −192,735 | 8,124,500 | −2.3% |
| Transshipment −25% | −481,837 | 7,835,398 | −5.8% |
| Transshipment −50% | −963,674 | 7,353,561 | −11.6% |
| Share recovers to 2023 level (gateway held) | +2,046,178 | 10,363,413 | +24.6% |

## Decision rules for port/logistics planners

1. **Plan base capacity, labour and equipment on gateway cargo**; treat
   transshipment as upside with an explicit shock plan (±25% ≈ ∓482k TEU).
2. **Watch Dammam utilisation and peak-month congestion first** — it is the
   tighter gateway; Jeddah's constraint is demand recovery, not capacity.
3. **Staff and yard-plan to the seasonal swing**: December runs ~45% above
   February on published 2025 months.
4. **Reconcile before you report**: monthly releases revise, splits go
   unpublished, and two printed splits do not sum — a KPI pack needs a
   residual log, not silent fixes.
5. **Do not extrapolate pre-2024 trends** for Red Sea ports; use methods that
   adapt level (exponential smoothing) and re-test after any network change.

## Pain → evidence → decision → impact

- **Pain:** headline TEU growth can hide mix risk; transshipment can leave
  faster than gateway cargo.
- **Evidence:** gateway +22.7% vs transshipment −40.5% (2023→2025, published);
  share 38.3% → 23.2%.
- **Decision:** base-load planning on gateway, shock-plan transshipment,
  prioritise Dammam peak capacity.
- **Impact (scenario):** a 25% transshipment drop costs ~482k TEU (−5.8% of
  total, ~SAR 217M revenue proxy) — survivable on the gateway base; full
  share recovery adds ~2.05M TEU (+24.6%).

## Limitations

- Published figures are secondary reporting of Mawani/SPA releases; re-verify
  against primary releases before operational use. Dammam 2025 anchor is
  secondary and flagged.
- Mawani scope excludes King Abdullah Port; Kingdom-wide volumes are higher.
- Port-month splits (except published anchors), operational metrics and the
  2026 forecast inherit simulation assumptions. Jeddah 2023 share is assumed.
- Stated capacities are operator figures summed across terminals; effective
  capacity depends on berth windows, yard, equipment and landside.
- Cargo tonnage scope changed between releases as reported; not analysed.

## Skills demonstrated

Published-data transcription with provenance, reconciliation and residual
logging, seasonality analysis, bootstrap confidence intervals, structural-break
testing, forecast method comparison with hold-out evaluation, concentration
(HHI) analysis, capacity utilisation, scenario modelling, standalone HTML
dashboard.

## How to run

```bash
python data/generate_data.py
python notebooks/analysis.py
# open dashboard/index.html
```
