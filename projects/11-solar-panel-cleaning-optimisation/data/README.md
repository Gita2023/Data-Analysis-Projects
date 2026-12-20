# Data — Solar Panel Cleaning Optimisation

## Real vs simulated (read first)

- **`nasa_power_daily_real.csv` — REAL published satellite/reanalysis data.**
  Daily NASA POWER data (Daily API v2.10.6, sources MERRA2/SYN1DEG) for four
  Saudi sites — Sakaka (29.97, 40.21), Riyadh (24.71, 46.68), NEOM area
  (28.00, 35.30), Jeddah (21.49, 39.19), approximate coordinates chosen for
  this study — 2023-01-01 to 2025-12-31 (1,096 days per site, 4,384 rows).
  Retrieved 2026-12-20 from the public, no-key NASA POWER API; the exact
  request URL and retrieval date are on every row. Parameters:
  `ALLSKY_SFC_SW_DWN` (all-sky surface shortwave downward irradiance,
  kWh/m²/day), `T2M` / `T2M_MAX` (°C), `WS10M` (m/s), `RH2M` (%),
  `PRECTOTCORR` (mm/day). No fill values (-999) occurred in this pull.
  NASA POWER is gridded satellite/reanalysis data (solar at 1°×1°,
  meteorology at 0.5°×0.625°), not ground measurements at a specific plant.
  API documentation: https://power.larc.nasa.gov/docs/services/api/
- **`plant_daily_operations_simulated.csv` — SIMULATED.** Daily operations of
  one fictional 300 MWp utility-scale plant at the Sakaka coordinates over
  the same 2023–2025 period, driven by the real Sakaka irradiance,
  temperature and rainfall series above. Soiling, dust events, cleaning,
  yield, water use and costs are simulated (seed 42) under the assumptions
  below. This is not data from the real Sakaka plant or any other operator,
  and simulated values must never be quoted as measurements.

## Calibration anchors (published, for order of magnitude only)

- A study of the 300 MW Sakaka Solar Power Plant (2020–2024 operational and
  environmental data) reports soiling losses of roughly 5–20% and optimal
  mechanised cleaning intervals of about 15 days in the arid season and
  18 days annually (manual cleaning 37–45 days):
  https://iopscience.iop.org/article/10.1088/2631-8695/ae7d96
- A review of soiling in Saudi Arabia reports PV performance reductions of
  2–50% depending on region and exposure, about 20% from a single sandstorm,
  and recommends cleaning at least monthly and immediately after dust storms:
  Al Garni (2022), *Energies* 15, 8033, https://doi.org/10.3390/en15218033
- The simulated base accumulation rates below were chosen so losses between
  monthly cleans land in that published range. They are assumptions to be
  replaced by plant soiling-station data in any real deployment.

## Plant and economics assumptions (simulated layer)

| Assumption | Value |
|---|---|
| Plant capacity | 300 MWp (fictional, Sakaka-scale) |
| System factor (inverter, wiring, availability, mismatch) | 0.86 |
| Temperature coefficient | −0.38%/°C of cell temperature above 25 °C; cell ≈ daily-mean ambient + 15 °C |
| Module degradation | 0.5%/year from 2023 |
| Electricity value | 120 SAR/MWh (0.12 SAR/kWh), illustrative offtake value — sensitivity 60–300 |
| Module area | ≈1,500,000 m² |
| Wet-clean water use | 0.4 L/m² → 600 m³ per full-plant clean |
| Wet-clean cost | 60,000 SAR/clean = 48,000 crew/equipment + 600 m³ × 15 SAR/m³ delivered water + 3,000 consumables |
| Residual soiling after wet clean | 0.3% |
| Soiling saturation cap (long uncleaned periods) | 40% |
| Current schedule | Fixed cleaning every 30 days |
| Rain cleaning (real NASA rainfall, assumed effectiveness) | ≥2 mm/day removes 40% of soiling; ≥5 mm/day removes 70% |
| Robotic dry cleaning scenario | Pass every 2 days, 4,500 SAR/pass all-in (incl. amortisation/maintenance), no water, resets soiling to max(0.8%, 15% of current) |

Seasonal soiling process (base accumulation in percentage points/day, plus
dust-event jumps of 1.5–4.0 pp):

| Season | Months | Base rate pp/day | Dust-event probability/day |
|---|---|---:|---:|
| Winter | Dec–Feb | 0.12 | ~1.0% |
| Dusty spring | Mar–May | 0.38 | 4.0–5.0% |
| Summer | Jun–Sep | 0.30 | 2.2–3.0% |
| Autumn | Oct–Nov | 0.20 | 1.2–1.5% |

Daily order of operations: scheduled clean (if due) → rain partial clean →
generation at the day's soiling level → end-of-day accumulation
(base × lognormal noise + dust jump) for tomorrow.

Clean-panel potential yield per day =
300 MWp × GHI (kWh/m²/day) × 0.86 × temperature factor × degradation factor.
Actual yield = potential × (1 − soiling %/100).

## Dictionary (simulated file)

`date, season` day and season label · `ghi_kwh_m2_day, temperature_c,
precipitation_mm_day` real NASA POWER values for Sakaka copied in ·
`dust_event_flag, dust_jump_pct_points` simulated dust event and its soiling
jump · `soiling_increment_pct_points` total accumulation applied at end of
day · `days_since_clean, cum_dust_events_since_clean` exposure counters ·
`soiling_loss_pct` soiling level during generation · `cleaning_event` 1 on a
wet-clean day · `clean_potential_mwh, yield_mwh, soiling_loss_mwh` modelled
energy · `water_used_m3, cleaning_cost_sar` cleaning inputs that day.

## Documented messy data (handled in `notebooks/analysis.py`)

- 18 duplicate dates → dropped.
- 3 irradiance values ×10 (unit/typing error) → detected as physically
  impossible (>12 kWh/m²/day) and restored from the real NASA series.
- 25 missing `temperature_c` → restored from the real NASA series.
- 15 missing `yield_mwh` → recomputed as clean potential × (1 − soiling).
- 4 `cleaning_cost_sar = -1` placeholders on cleaning days → set to the
  standard 60,000 SAR clean cost.

## Reproducibility

`python data/generate_data.py` re-fetches the NASA POWER series (public API,
no key) and regenerates the simulated layer with seed 42. If the API is
unreachable and `nasa_power_daily_real.csv` already exists, the committed
real CSV is reused so the simulated layer still reproduces offline. A later
online re-fetch may return slightly revised NASA values; the retrieval date
column records when the committed file was pulled.
