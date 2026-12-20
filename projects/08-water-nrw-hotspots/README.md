# Project 8 — Water NRW Hotspots

## At a glance

**Headline finding:** Non-revenue water was 30.2% of input in the simulated network; the top 10 of 84 DMAs held 43.4% of real losses, and pressure management was cheapest at SAR 0.31/m³ saved.

**Data:** Simulated (context: published national figures). Simulated layers are labelled simulated everywhere they appear and are never presented as a real company's data.

**Decision:** Send leak crews to the Pareto hotspot DMAs first and sequence pressure management before meter replacement.

**Live dashboard:** [https://gita2023.github.io/Data-Analysis-Projects/projects/08-water-nrw-hotspots/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/08-water-nrw-hotspots/dashboard/) · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md)

![Water NRW Hotspots — headline figure](reports/figures/dma_pareto.svg)

> **Sensitivity — what is assumed vs robust:** Hotspot concentration is a generator property calibrated to published loss levels; the ranking method and intervention sequencing are the transferable output. No real network data is represented.

**Finding the leaks before the water is lost:** which district metered areas
(DMAs) lose the most water, why, and where leak crews, pressure management and
meter replacement should go first.

> ⚠ **Simulated data.** A fictional network of 84 DMAs (28 each in Riyadh,
> Jeddah, Dammam), 451,169 connections, 2,828 km of mains, 24 months of
> DMA-month records (2,016 clean rows). No National Water Company data or real
> network is represented. The simulation is calibrated to the order of
> magnitude of published Saudi NRW levels; savings are labelled scenarios with
> stated unit-cost assumptions, never guaranteed riyals.

## The problem (pain)

Non-revenue water (NRW) — water put into the network but never billed — is
desalinated, pumped and treated at real cost, then lost to leakage, metering
error or unbilled use. Published Saudi figures put losses far above target:
KAPSARC reports a government investment programme to cut water-system losses
from **36% in 2024 to 15% by 2031**, and Strategy& Middle East estimates NRW at
about **33% in 2025** against the same 15%-by-2031 ambition (secondary sources;
verify against primary MEWA/NWC releases before quoting externally — links
below). A national percentage does not tell a crew where to dig. DMA-level
analysis does: it separates physical leakage from metering losses, ranks
districts by recoverable volume, and prices each intervention.

## Questions

1. How big is NRW, and how does it split into real losses, apparent losses and
   unbilled authorised use?
2. How concentrated are real losses — how few DMAs carry most of the leakage?
3. What drives leakage: pipe age, pressure, material, soil, density?
4. Which DMAs lose far more than their characteristics predict (inspection list)?
5. What are pressure management, active leakage control and meter replacement
   worth, per m³ and per riyal, under stated assumptions?

## Headline findings (simulated, computed)

- **NRW 30.2% of system input** (bootstrap 95% CI 26.8–33.8%, resampling DMAs),
  60.6M m³/year on 200.5M m³/year input. Water balance: billed authorised
  69.8%, **real losses 25.0%** (50.1M m³/yr), apparent losses 3.8%
  (7.7M m³/yr), unbilled authorised 1.4%. NRW is mostly physical leakage, so
  crews and pressure outrank billing fixes — but apparent losses are still
  large enough to justify targeted meter work.
- At stated unit values (real losses SAR 3.2/m³ avoided production/pumping
  cost; apparent losses SAR 2.0/m³ recovered revenue), losses are worth about
  **SAR 175.6M/year** at this simulated network scale.
- **Losses are concentrated:** the **top 10 DMAs carry 43.4% of all real
  losses** and the top 20 carry 60.3%, out of 84 DMAs. An evenly spread
  network-wide programme would spend most of its budget where little water is
  recoverable.
- **Jeddah runs hottest:** NRW 39.3% (CI 33.3–44.5) vs Riyadh 26.9% and Dammam
  22.1%; median pipe age 28 years and 68% of Jeddah DMAs on corrosive soil.
  Real losses per connection: Jeddah 490 vs Dammam 174 L/connection/day.
- **Drivers behave like the field story:** leakage tracks pipe age (Spearman
  ρ = 0.63, p ≈ 1.6×10⁻¹⁰) and pressure (ρ = 0.45, p ≈ 1.8×10⁻⁵). Old-network
  DMAs (≥25 years) leak a median **317 vs 140 L/connection/day** for newer
  DMAs (<15 years), Mann-Whitney p ≈ 9.2×10⁻⁶, rank-biserial −0.80.
  Kruskal-Wallis confirms credible differences by city (p ≈ 4.5×10⁻⁴) and by
  dominant pipe material (p ≈ 4.8×10⁻⁶; cast iron median 302, asbestos cement
  262, ductile iron 167, PVC/HDPE 121 L/connection/day).
- **Corrosive soil bursts more:** 60.1% of DMA-months on corrosive soil record
  at least one burst vs 45.2% elsewhere (chi-square p ≈ 3.6×10⁻¹¹, Cramér's
  V = 0.15 — real but modest; soil is one factor, not destiny).
  Network bursts total 1,264/year, 0.45 per km per year.
- Minimum night flow and meter-age relationships are near-mechanical in this
  simulation (ρ ≈ 0.996 and 0.995) because night flow and apparent losses were
  generated from leakage and meter age. Real SCADA/billing data will be
  noisier; the direction — night flow as the field leakage signal, meter age
  as the apparent-loss driver — is the point.
- **Driver model** (linear regression, DMA level, held-out test): R² = 0.55,
  MAE 128 L/connection/day vs 211 baseline. Largest standardised effects:
  corrosive soil +98, pipe age +73, pressure +70 L/connection/day per +1 SD;
  PVC/HDPE −70. The model explains the systematic part; the residual is the
  inspection list.
- **Priority queue:** JED-22 (NRW 61.7%, excess ≈ 1.99M m³/yr above model
  prediction), RIY-25 (≈ 1.75M m³/yr), JED-23 (≈ 1.26M m³/yr), JED-08 and
  JED-03 follow. Six DMAs sit more than 1.5 residual SDs above prediction.

## Intervention scenarios (labelled assumptions)

| Scenario | Saved / recovered | Value | Cost assumption | Payback |
|---|---:|---:|---|---|
| Active leakage control, top-20 DMAs (−18% real losses there) | 5.44M m³/yr | SAR 17.4M/yr | SAR 420k per DMA-year survey + repair | Within year 1 (annual programme cost SAR 8.4M) |
| Pressure management, −0.5 bar in 52 DMAs above 4.5 bar | 4.00M m³/yr | SAR 12.8M/yr | SAR 180k per DMA valves/controllers + SAR 300k/yr O&M | 0.7 years |
| Meter replacement, 21 highest apparent-loss DMAs (−45% apparent losses there) | 1.14M m³/yr recovered | SAR 2.3M/yr | SAR 320 per meter installed + SAR 250k/yr QA | 17.3 years |

Cost per m³ saved (capex amortised over 10 years + annual cost): pressure
management SAR 0.31/m³, leakage control SAR 1.54/m³, meter replacement
SAR 3.31/m³ recovered. Meter replacement is honestly the weakest pure-payback
play at these unit values — its case rests on revenue assurance, billing
fairness and data quality, not volume alone. Scenarios are **not additive**:
cut pressure first, re-measure night flow, then size the survey programme on
what remains.

## Crew playbook (decision rules)

1. **Verify before digging:** minimum-night-flow step test in each priority
   DMA; if night flow does not confirm the balance, fix DMA boundary/metering
   first — a balance that adds up is not proof its inputs are correct.
2. **Survey in queue order:** acoustic survey + pinpointing in the top-20
   real-loss DMAs, starting with the excess-vs-model list (JED-22, RIY-25,
   JED-23…). Repair, then re-measure night flow within one month.
3. **Cut pressure where zones run hot:** DMAs averaging above 4.5 bar get
   pressure-reducing valves/controllers, protecting minimum service pressure
   at the critical point; watch low-pressure complaints weekly.
4. **Replace meters where apparent losses concentrate,** oldest-meter DMAs
   first; pair with billing-data QA so recovered volume actually bills.
5. **Renew, don't repeatedly repair,** cast-iron/asbestos-cement mains in
   corrosive soil where burst rate stays high after leakage control — the
   civil-works decision this analysis hands to asset planning.
6. **Report monthly by DMA:** NRW %, real L/connection/day, night flow,
   bursts/km, complaints. Judge the programme on DMA movement, not only the
   national percentage.

## Methods

IWA-style water balance with row-level closure checks; logged cleaning of
documented messy data (duplicates, ×10 input typos caught by the balance,
missing billed volumes rebuilt from components, median imputation); Pareto
concentration; Spearman correlations; Mann-Whitney, Kruskal-Wallis and
chi-square tests with effect sizes; DMA-resampling bootstrap CIs; linear
driver model with held-out evaluation and residual anomaly flags; scenario
economics with cost-per-m³ and payback. Full data design and dictionary:
[data/README.md](data/README.md).

## Limitations

- Simulated microdata: DMA values, hotspot identities and effect sizes
  illustrate method at a realistic NRW level; they are not measurements of
  any real network and must not be quoted as such.
- Published Saudi NRW context comes from secondary sources (below); primary
  MEWA/NWC figures should be re-verified before external use, and definitions
  (NRW vs distribution losses) checked for comparability.
- Real deployment needs DMA boundary integrity checks, bulk-meter accuracy
  assessment, pressure logging at critical points, and field confirmation
  (night-flow step tests, acoustic survey) before excavation budgets.
- Unit values and intervention costs/effectiveness are stated assumptions for
  ranking, not tariffs, quotations or guaranteed savings; local costs and
  measured pilot results should replace them.
- The driver model is associational; pressure and age effects are consistent
  with leakage physics but DMA-level regression alone does not prove causation
  for any single district.

## Sources (context, accessed for this project)

- KAPSARC, *The Cost of Water in a Desert: How Much Can Saudi Arabia Save From
  Water Loss Reduction?* — losses 36% in 2024, programme target 15% by 2031:
  https://www.kapsarc.org/our-offerings/publications/the-cost-of-water-in-a-desert-how-much-can-saudi-arabia-save-from-water-loss-reduction/
- Strategy& Middle East, *Cognitive Water Ecosystem* — NRW estimated 33% in
  2025, target 15% by 2031:
  https://www.strategyand.pwc.com/m1/en/industries/telecommunications/the-cognitive-water-ecosystem.html
- Alliance for Water Efficiency, *The Water Audit* — IWA/AWWA water-balance
  definitions (authorised consumption, apparent vs real losses, NRW):
  https://allianceforwaterefficiency.org/resource/water-audit/

## Run it

```bash
python data/generate_data.py     # regenerate simulated CSVs (seed 42)
python notebooks/analysis.py     # cleaning, statistics, model, scenarios,
                                 # results.json, SVG figures, dashboard data
# then open dashboard/index.html in any browser (standalone, offline)
```

## Skills demonstrated

Python (pandas, NumPy, SciPy, scikit-learn, matplotlib) · water-balance
accounting · data cleaning/validation · hypothesis testing with effect sizes ·
bootstrap confidence intervals · regression with held-out evaluation · anomaly
detection for inspection prioritisation · scenario economics (cost per m³,
payback) · standalone HTML dashboard · civil-network domain knowledge applied
to utility operations.
