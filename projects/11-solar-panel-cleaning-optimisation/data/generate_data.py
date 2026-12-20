"""Generate Project 11 data: solar panel cleaning optimisation.

REAL layer: daily NASA POWER satellite/reanalysis data (public API, no key)
for four Saudi sites, 2023-01-01 to 2025-12-31, written to
nasa_power_daily_real.csv with source URL and retrieval date per row.
If the API is unreachable and that CSV already exists, the committed CSV is
reused so the simulated layer stays reproducible offline.

SIMULATED layer: daily operations of one fictional 300 MWp utility-scale
plant at the Sakaka coordinates, driven by the real Sakaka irradiance /
temperature / rainfall series above. Soiling, dust events, cleaning, yield,
water use and costs are simulated (seed 42) under the stated assumptions.
This is not data from any real plant or operator.
"""
import json
import urllib.request
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
OUT = Path(__file__).parent
START, END = "20230101", "20251231"
PARAMS = "ALLSKY_SFC_SW_DWN,T2M,T2M_MAX,WS10M,RH2M,PRECTOTCORR"
SITES = {  # approximate site coordinates chosen for this study
    "Sakaka": (29.97, 40.21),
    "Riyadh": (24.71, 46.68),
    "NEOM area": (28.00, 35.30),
    "Jeddah": (21.49, 39.19),
}

# --- Plant / economics assumptions (simulated layer, stated everywhere) ---
CAPACITY_MWP = 300.0          # fictional plant size, Sakaka-scale
SYSTEM_FACTOR = 0.86          # inverter, wiring, availability, mismatch
TEMP_COEF = -0.0038           # per degC of cell temperature above 25 C
CELL_ABOVE_AMBIENT = 15.0     # degC, cell vs daily-mean ambient approximation
DEGRADATION_PER_YEAR = 0.005  # module degradation from 2023
PRICE_SAR_PER_MWH = 120.0     # illustrative offtake value (0.12 SAR/kWh)
PANEL_AREA_M2 = 1_500_000     # approx. module area for 300 MWp
WATER_L_PER_M2 = 0.4          # wet mechanised cleaning
WATER_M3_PER_CLEAN = PANEL_AREA_M2 * WATER_L_PER_M2 / 1000  # 600 m3
CLEAN_CREW_EQUIP_SAR = 48_000
WATER_PRICE_SAR_M3 = 15.0     # delivered water in a desert location
CLEAN_CONSUMABLES_SAR = 3_000
CLEAN_COST_SAR = (CLEAN_CREW_EQUIP_SAR + WATER_M3_PER_CLEAN * WATER_PRICE_SAR_M3
                  + CLEAN_CONSUMABLES_SAR)  # 60,000 SAR per full-plant clean
RESIDUAL_SOILING_PCT = 0.3    # soiling left immediately after a wet clean
SOILING_CAP_PCT = 40.0        # saturation cap for long uncleaned periods
CURRENT_INTERVAL_DAYS = 30     # current fixed monthly schedule

# Seasonal soiling: base accumulation (percentage points/day) and dust-event
# probability. Calibrated to the order of magnitude in published Saudi
# studies (soiling losses of roughly 5-20% between cleans at Sakaka-scale
# plants; see data/README.md) - assumptions, not measurements.
SEASONS = {  # month -> (season, base rate pp/day, dust-event prob/day)
    12: ("Winter", 0.12, 0.010), 1: ("Winter", 0.12, 0.010), 2: ("Winter", 0.12, 0.012),
    3: ("Dusty spring", 0.38, 0.045), 4: ("Dusty spring", 0.38, 0.050), 5: ("Dusty spring", 0.38, 0.040),
    6: ("Summer", 0.30, 0.030), 7: ("Summer", 0.30, 0.028), 8: ("Summer", 0.30, 0.025), 9: ("Summer", 0.30, 0.022),
    10: ("Autumn", 0.20, 0.015), 11: ("Autumn", 0.20, 0.012),
}


def fetch_nasa() -> pd.DataFrame:
    rows = []
    for site, (lat, lon) in SITES.items():
        url = ("https://power.larc.nasa.gov/api/temporal/daily/point"
               f"?parameters={PARAMS}&community=RE&longitude={lon}&latitude={lat}"
               f"&start={START}&end={END}&format=JSON")
        with urllib.request.urlopen(url, timeout=120) as resp:
            payload = json.load(resp)
        par = payload["properties"]["parameter"]
        for day, ghi in sorted(par["ALLSKY_SFC_SW_DWN"].items()):
            def val(name):
                v = par[name][day]
                return np.nan if v <= -100 else v  # API fill value is -999
            rows.append(dict(
                date=pd.to_datetime(day, format="%Y%m%d").date().isoformat(),
                site=site, latitude=lat, longitude=lon,
                ghi_kwh_m2_day=val("ALLSKY_SFC_SW_DWN"),
                temperature_c=val("T2M"), temperature_max_c=val("T2M_MAX"),
                wind_speed_10m_ms=val("WS10M"), relative_humidity_pct=val("RH2M"),
                precipitation_mm_day=val("PRECTOTCORR"),
                source="NASA POWER Daily API v2.10.6 (MERRA2/SYN1DEG)",
                source_url=url, retrieved=date.today().isoformat()))
    return pd.DataFrame(rows)


real_path = OUT / "nasa_power_daily_real.csv"
try:
    real = fetch_nasa()
    real.to_csv(real_path, index=False)
    print(f"NASA POWER fetched: {len(real)} rows, {real.site.nunique()} sites")
except Exception as exc:  # offline rerun: reuse the committed real CSV
    if not real_path.exists():
        raise
    print(f"NASA POWER fetch failed ({exc}); reusing committed {real_path.name}")
    real = pd.read_csv(real_path)

# --- Simulated plant operations at Sakaka, driven by the real series ---
sak = real[real.site == "Sakaka"].copy()
sak["date"] = pd.to_datetime(sak["date"])
sak = sak.sort_values("date").reset_index(drop=True)

rows = []
soiling = RESIDUAL_SOILING_PCT
days_since_clean = 0
cum_dust_since_clean = 0
for _, r in sak.iterrows():
    season, base_rate, dust_p = SEASONS[r.date.month]
    cleaning = 0
    water_m3 = 0.0
    clean_cost = 0.0
    if days_since_clean >= CURRENT_INTERVAL_DAYS:
        cleaning = 1
        soiling = RESIDUAL_SOILING_PCT
        days_since_clean = 0
        cum_dust_since_clean = 0
        water_m3 = WATER_M3_PER_CLEAN
        clean_cost = CLEAN_COST_SAR
    # Rain partially cleans (real NASA precipitation, assumed effectiveness)
    rain = r.precipitation_mm_day
    if rain >= 5:
        soiling *= 0.30
    elif rain >= 2:
        soiling *= 0.60
    # Clean-panel potential yield for the day
    years = (r.date - pd.Timestamp("2023-01-01")).days / 365.25
    cell_temp = r.temperature_c + CELL_ABOVE_AMBIENT
    temp_factor = 1 + TEMP_COEF * max(0.0, cell_temp - 25)
    clean_yield = (CAPACITY_MWP * r.ghi_kwh_m2_day * SYSTEM_FACTOR
                   * temp_factor * (1 - DEGRADATION_PER_YEAR) ** years)
    yield_mwh = clean_yield * (1 - soiling / 100)
    # Accumulation applied at end of day (affects tomorrow)
    dust_event = int(rng.random() < dust_p)
    dust_jump = float(rng.uniform(1.5, 4.0)) if dust_event else 0.0
    increment = base_rate * float(rng.lognormal(0, 0.35)) + dust_jump
    rows.append(dict(
        date=r.date.date().isoformat(), season=season,
        ghi_kwh_m2_day=r.ghi_kwh_m2_day, temperature_c=r.temperature_c,
        precipitation_mm_day=rain, dust_event_flag=dust_event,
        dust_jump_pct_points=round(dust_jump, 3),
        soiling_increment_pct_points=round(increment, 4),
        days_since_clean=days_since_clean,
        cum_dust_events_since_clean=cum_dust_since_clean,
        soiling_loss_pct=round(soiling, 3),
        cleaning_event=cleaning,
        clean_potential_mwh=round(clean_yield, 2),
        yield_mwh=round(yield_mwh, 2),
        soiling_loss_mwh=round(clean_yield - yield_mwh, 2),
        water_used_m3=water_m3, cleaning_cost_sar=clean_cost))
    soiling = min(SOILING_CAP_PCT, soiling + increment)
    days_since_clean += 1
    cum_dust_since_clean += dust_event

ops = pd.DataFrame(rows)
# Documented messy data (handled and logged in notebooks/analysis.py):
# 18 duplicate dates, 25 missing temperature, 15 missing yield,
# 3 irradiance x10 typos, 4 cleaning-cost -1 placeholders on cleaning days.
mess = pd.concat([ops, ops.sample(18, random_state=1)], ignore_index=True)
mess.loc[mess.sample(25, random_state=2).index, "temperature_c"] = np.nan
mess.loc[mess.sample(15, random_state=3).index, "yield_mwh"] = np.nan
mess.loc[mess.sample(3, random_state=4).index, "ghi_kwh_m2_day"] *= 10
clean_idx = mess.index[mess.cleaning_event == 1]
mess.loc[np.random.default_rng(5).choice(clean_idx, 4, replace=False),
         "cleaning_cost_sar"] = -1
mess.to_csv(OUT / "plant_daily_operations_simulated.csv", index=False)
print(f"simulated ops raw={len(mess)} clean days={len(ops)} "
      f"cleans={int(ops.cleaning_event.sum())} yield={ops.yield_mwh.sum():,.0f} MWh "
      f"soiling loss={ops.soiling_loss_mwh.sum():,.0f} MWh")
