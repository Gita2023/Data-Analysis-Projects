# Data — Saudi Ports Throughput Monitor

Two layers, kept strictly separate. **Published** figures are transcribed from
Saudi Ports Authority (Mawani) releases as reported by the Saudi Press Agency
and trade press, retrieved 2026-12-20, with a source on every row. The
**simulated** layer is a port-month operational model calibrated to those
published totals; it is not measured port performance.

## Files

| File | Layer | Contents |
|---|---|---|
| `published_annual_mawani.csv` | Published | Mawani-supervised ports, 2022–2025: total/import/export/transshipment TEU, cargo tonnes, vessel calls, source, note |
| `published_monthly_mawani.csv` | Published | Monthly TEU: selected 2024 months, all of 2025, Jan–Feb 2026. Splits only where the release stated them |
| `published_port_anchors.csv` | Published | Jeddah 2024/2025 and Dammam 2025 annual TEU from secondary reporting |
| `published_capacity.csv` | Published | Stated terminal capacities: RSGT Jeddah 6.2M, DP World Jeddah SCT 4.0M, SGP Dammam 3.8M TEU/yr |
| `port_month_simulated.csv` | **Simulated** | Monthly by port, Jan 2023–Dec 2025 (180 port-months + 3 documented duplicate rows) |
| `generate_data.py` | Code | Transcription + simulation, fixed seed 42, reproducible |

## Definitions

- **TEU**: twenty-foot equivalent unit, the standard container volume measure.
- **Gateway cargo**: imports + exports serving Saudi trade. Durable, demand-driven.
- **Transshipment**: containers transferred between vessels at the port without
  entering Saudi customs territory. Follows carrier network decisions; volatile.
- **Mawani-supervised ports**: ports under the Saudi Ports Authority. This scope
  excludes King Abdullah Port (privately operated, ECZA) and other non-Mawani
  facilities, so Kingdom-wide totals are higher (11.38M TEU in 2023 vs Mawani
  8.44M, same release).

## Reconciliation findings (reported, not hidden)

- Annual components (imports + exports + transshipment) sum **exactly** to the
  published total in all four years 2022–2025.
- 2025 monthly totals sum to 8,306,639 vs the annual 8,317,235 — a 10,596 TEU
  (0.13%) gap consistent with release revisions.
- Two monthly splits do not reconcile as printed and are flagged in the source
  column: Feb 2024 components exceed the total by 40,000 TEU; Oct 2025 exports
  as printed leave a 128,515 TEU residual. Neither is silently "fixed".
- Missing monthly splits stay missing. They are never back-derived from
  percentage changes.
- Cargo tonnage: the 2025 release figure (242.07M t) is not scope-comparable
  with the 2024 release figure (320.78M t) as reported; tonnage is carried for
  reference and not used in headline analysis.

## Simulated layer assumptions

- Annual port shares: Jeddah 2024 (3,722,865) and 2025 (4,295,874) and Dammam
  2025 (2,581,213) are published anchors. All other shares (including Jeddah
  2023 at 62% and the Jubail/Yanbu/other split) are stated assumptions.
- Monthly shape: seasonal weights (Feb trough, Q4/December peak, pre-Ramadan
  build) + noise; Jeddah carries a 2024 disruption ramp, Dammam a diversion
  gain. Monthly values are normalised so each port-year sums to its annual
  share of the published Mawani total (reconciliation within rounding).
- Transshipment intensity by port is assumed (Jeddah highest) and rescaled so
  port transshipment sums to the published national transshipment total.
- Operational metrics (berth occupancy, crane moves/hour, dwell days, truck
  turnaround, vessel calls) are generated from a utilisation-pressure mechanism
  for method demonstration. Capacities for Jubail/Yanbu/other are assumptions.
- Documented mess for the cleaning step: 3 duplicate rows, 2 missing dwell
  values, 1 TEU ×10 typo (Yanbu, Jun 2024).

## Sources (retrieved 2026-12-20)

- Mawani 2023 annual release via Hellenic Shipping News / Maritime Gateway
- Mawani 2024 annual release via SPA / Argaam, 15 Jan 2025
- Mawani 2025 annual release via Argaam / Container News, 17 Jan 2026
- Mawani monthly releases via Robban Assafina (May/Aug/Sep/Oct 2025), Arab News
  (Jan 2026), Borsat Al Khaleej (Feb 2026), and the Riyadh Cargo data-desk
  compilation of Mawani monthly releases (remaining 2025 months)
- Jeddah port anchors: Lloyd's List One Hundred Ports 2026 via GCC Freight guide
- Dammam 2025 anchor: GASTAT-based reporting via Dantful port ranking
  (secondary — re-verify against Mawani/GASTAT primary release)
- Capacity: RSGT company profile; DP World/Mawani expansion reporting;
  Saudi Global Ports release, 24 Nov 2025

Secondary reporting of official releases throughout: re-verify against
Mawani/SPA primary releases before operational or investment use.
