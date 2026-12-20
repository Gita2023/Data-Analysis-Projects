# Data — Transformer Summer Overload Risk

Three layers, labelled everywhere they appear. **No simulated number in this
project is a Saudi Energy (formerly Saudi Electricity Company) measurement.**

## 1. Real: `published_aggregates.csv` (42 rows)

Figures transcribed by hand on 2026-12-20, with per-row source, source URL,
verification flag and retrieval date:

- **Primary sources opened:** Saudi Electricity Company FY2024 earnings
  release (6 Mar 2025) — grid peak load 74.8 GW in 2024 (+5.8%), electricity
  consumption 324 TWh, 697,068 distribution transformers / 378,624 MVA,
  805,835 circuit-km distribution network, 11.3m customers, 36.4%
  distribution automation, SAR 59.8bn capex; GASTAT *Electrical Energy
  Statistics 2024* — 402,628 GWh sent to network, 340,430 GWh consumption,
  residential share 47.4% / industrial 18.6% / commercial 17.3%,
  transmission & distribution losses 8.5%, average household 18,590 kWh/yr;
  GASTAT *Household Energy Statistics 2024* — residential consumption
  161,207 GWh.
- **Secondary reporting, flagged per row:** Saudi Energy FY2025 results via
  Saudi Press Agency reporting (peak load 77.1 GW, +3%; 11.5m customers;
  distribution network over 859,000 circuit-km; automation 40.8%; SAIDI
  −7%, SAIFI −15%) and Arab News reporting of a Saudi Energy executive
  statement at the Saudi Smart Grid Conference, 15 Dec 2026 (11.7m smart
  meters, ~1bn data points/day, ~700,000 distribution transformers
  monitored, overload prediction up to 3 months ahead, 10.5m smart meters
  and ~140,000 automated devices installed 2023–2025). Re-verify these
  against primary company releases before external use.

## 2. Real: `nasa_power_daily_real.csv` (3,288 rows)

Daily NASA POWER (MERRA2/SYN1DEG reanalysis, public API, no key) mean/max
temperature and relative humidity for Riyadh (24.71, 46.68), Jeddah
(21.49, 39.19) and Dammam (26.43, 50.10), 2023-01-01 to 2025-12-31, with
source URL and retrieval date per row. Fetched by `generate_data.py`; if
the API is unreachable on a rerun, the committed CSV is reused so the
simulated layer stays reproducible offline. Reanalysis temperature at city
coordinates is not substation ambient temperature.

## 3. Simulated (seed 42): fictional transformer fleet

480 distribution transformers (160 per city), simulated at **daily-peak**
resolution for 2023–2025 and stored aggregated to keep file sizes sane:

| File | Grain | Rows |
|---|---|---:|
| `transformers_simulated.csv` | asset register (with injected mess) | 492 raw → 480 |
| `transformer_monthly_simulated.csv` | unit × month peak, overload days, hot-spot, ageing | 17,280 |
| `fleet_daily_simulated.csv` | city × day coincident peak, temperature, units overloaded | 3,288 |
| `hourly_shape_simulated.csv` | representative hourly shape by mix × season × Ramadan | 288 |
| `events_simulated.csv` | failure/outage and inspection events | ~500 |

### Asset register fields

`transformer_id`, `city` (Riyadh/Jeddah/Dammam), `feeder`, `rating_kva`
(100–1,500), `cooling_type` (ONAN/ONAF), `install_year`,
`age_years_2025`, `dominant_mix` (residential/commercial/industrial),
customer-mix shares, `customers_connected`, `last_inspection_date`,
`last_maintenance_date`, `months_since_inspection`, `inspection_overdue`
(>24 months). Injected mess for logged cleaning: 12 duplicate rows, 40
city case/whitespace variants, 15 missing cooling types, 8 ×10 rating
typos.

### Causal structure (assumptions, not measurements)

- Base utilisation at Tmax 30°C in 2023: lognormal, median 0.50
  residential / 0.53 commercial / 0.58 industrial, clipped 0.20–0.82.
- Air-conditioning temperature sensitivity above 30°C: +1.6%/°C
  residential, +1.1%/°C commercial, +0.6%/°C industrial; −0.6%/°C below
  25°C. Driven by the real NASA POWER daily Tmax per city.
- Annual peak growth: 4.2% residential, 3.4% commercial, 2.8% industrial
  (assumptions in the range of published national peak growth), plus
  cumulative unit-level load shocks (new connections, tenant change,
  σ = 10%/year) so last summer does not perfectly predict next summer.
- Calendar: Friday–Saturday weekend (commercial ×0.72, industrial ×0.85,
  residential ×1.03); Ramadan daily-peak factors (residential ×1.04 with
  evening/suhoor shift, commercial ×0.97 with peak shifting 13:00→21:00,
  industrial ×0.95) using approximate Gregorian Ramadan windows
  (2023-03-23–04-20, 2024-03-11–04-09, 2025-03-01–03-29).
- Hourly shapes are representative normalised curves (% of daily peak):
  residential evening peak (19:00, Ramadan 22:00 plus suhoor bump),
  commercial midday (13:00, Ramadan 21:00), industrial flat daytime.
- Fleet coincident peak = sum of unit peaks × 0.92 coincidence × 0.95
  power factor.
- Failure hazard per unit-year: 0.6% base × exp(0.07 × max(0, age−15)) ×
  (1 + summer overload days/8) × 1.6 if summer hot-spot >120°C × 1.5 if
  inspection overdue; failures concentrated June–September with lognormal
  outage minutes (median ~3 h).

### Simplified thermal model (stated, screening-level)

- Hot-spot at daily peak = ambient Tmax + rated rise × K^1.8, where
  K = peak load / rating, rated rise 65°C (ONAN) / 57°C (ONAF), K capped
  at 1.30 and hot-spot capped at 140°C (emergency-loading caps).
- Ageing rate = 2^((hot-spot − 98)/6): insulation ageing doubles per
  +6°C of hot-spot above the 98°C reference (Montsinger-style
  approximation).
- Equivalent ageing hours per day = peak-duration hours (5 residential /
  7 commercial / 9 industrial) at peak hot-spot + remaining hours at 60%
  load and mean ambient. Loss of life % = equivalent hours / 180,000 h
  (~20.5 years at reference rate).
- This is **not** an IEC 60076-7 loading-guide calculation: no thermal
  time constants, oil/winding dynamics, phase imbalance, harmonics,
  moisture, or nameplate-specific parameters. Extreme tail units
  (chronic >130% loading) exceed the model's validity and would in
  practice trip, fail or be uprated long before consuming the modelled
  life.

## Reproduce

```bash
python data/generate_data.py     # fetches NASA POWER, regenerates simulated layer
python notebooks/analysis.py     # cleaning, KPIs, models, scenarios, dashboard data
```

`published_aggregates.csv` is hand-transcribed and is not overwritten by
the generator.
