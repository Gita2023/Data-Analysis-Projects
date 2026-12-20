"""Generate Project 14 data: transformer summer overload risk.

REAL layers:
  1. published_aggregates.csv - figures transcribed by hand from Saudi
     Electricity Company / Saudi Energy, GASTAT and Arab News reporting of
     Saudi Energy statements (per-row source, URL, verification flag).
     This script does not overwrite that file.
  2. nasa_power_daily_real.csv - daily NASA POWER satellite/reanalysis
     temperature for Riyadh, Jeddah and Dammam, 2023-01-01 to 2025-12-31
     (public API, no key), fetched here; if the API is unreachable and the
     CSV already exists, the committed CSV is reused offline.

SIMULATED layer (seed 42): a fictional fleet of 480 distribution
transformers (160 per city) simulated at daily-peak resolution for
2023-2025, driven by the real temperature series above. To keep file
sizes sane the daily unit-level simulation is stored aggregated:
  - transformers_simulated.csv          asset register (480 rows, messy)
  - transformer_monthly_simulated.csv   unit x month peak/overload/ageing
  - fleet_daily_simulated.csv           city x day coincident peak + temp
  - hourly_shape_simulated.csv          representative hourly load shapes
  - events_simulated.csv                failures / outages / inspections
This is not data from Saudi Energy or any real network operator.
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
PARAMS = "T2M,T2M_MAX,RH2M"
CITIES = {  # approximate city coordinates chosen for this study
    "Riyadh": (24.71, 46.68),
    "Jeddah": (21.49, 39.19),
    "Dammam": (26.43, 50.10),
}
N_PER_CITY = 160

# --- Simulation assumptions (stated in data/README.md) ---
RATINGS_KVA = [100, 160, 250, 315, 400, 500, 630, 800, 1000, 1250, 1500]
RATING_W = [0.06, 0.10, 0.16, 0.14, 0.15, 0.13, 0.10, 0.07, 0.05, 0.025, 0.015]
# dominant customer mix -> (share of fleet, median base utilisation at
# Tmax=30C in 2023, lognormal sigma, temperature sensitivity per degC above
# 30C, annual peak growth, weekend factor, Ramadan daily-peak factor,
# typical peak hour, Ramadan peak hour, peak-duration hours for ageing)
MIX = {
    "residential": dict(share=0.55, base=0.50, sigma=0.18, sens=0.016,
                        growth=0.042, weekend=1.03, ramadan=1.04,
                        peak_hour=20, ramadan_hour=22, peak_hours=5.0,
                        kva_per_customer=3.2),
    "commercial": dict(share=0.30, base=0.53, sigma=0.18, sens=0.011,
                       growth=0.034, weekend=0.72, ramadan=0.97,
                       peak_hour=13, ramadan_hour=21, peak_hours=7.0,
                       kva_per_customer=14.0),
    "industrial": dict(share=0.15, base=0.58, sigma=0.16, sens=0.006,
                       growth=0.028, weekend=0.85, ramadan=0.95,
                       peak_hour=11, ramadan_hour=11, peak_hours=9.0,
                       kva_per_customer=65.0),
}
# Simplified thermal model (see data/README.md): hot-spot temperature at
# daily peak = ambient Tmax + rated rise * K^1.8, K = load/rating.
RATED_RISE_C = {"ONAN": 65.0, "ONAF": 57.0}
HOTSPOT_REF_C = 98.0        # reference hot-spot for normal ageing
AGEING_DOUBLING_C = 6.0     # ageing rate doubles per +6C hot-spot (approx.)
NORMAL_LIFE_HOURS = 180_000  # ~20.5 years at reference ageing rate
COINCIDENCE = 0.92          # fleet coincident peak / sum of unit peaks
POWER_FACTOR = 0.95
# Approximate Ramadan Gregorian windows (stated approximation)
RAMADAN = [("2023-03-23", "2023-04-20"), ("2024-03-11", "2024-04-09"),
           ("2025-03-01", "2025-03-29")]


def fetch_nasa() -> pd.DataFrame:
    rows = []
    for city, (lat, lon) in CITIES.items():
        url = ("https://power.larc.nasa.gov/api/temporal/daily/point"
               f"?parameters={PARAMS}&community=RE&longitude={lon}&latitude={lat}"
               f"&start={START}&end={END}&format=JSON")
        with urllib.request.urlopen(url, timeout=120) as resp:
            payload = json.load(resp)
        par = payload["properties"]["parameter"]
        for day in sorted(par["T2M_MAX"]):
            def val(name):
                v = par[name][day]
                return np.nan if v <= -100 else v  # API fill value is -999
            rows.append(dict(
                date=pd.to_datetime(day, format="%Y%m%d").date().isoformat(),
                city=city, latitude=lat, longitude=lon,
                temperature_mean_c=val("T2M"),
                temperature_max_c=val("T2M_MAX"),
                relative_humidity_pct=val("RH2M"),
                source="NASA POWER Daily API (MERRA2/SYN1DEG reanalysis)",
                source_url=url, retrieved=date.today().isoformat()))
    return pd.DataFrame(rows)


real_path = OUT / "nasa_power_daily_real.csv"
try:
    real = fetch_nasa()
    real.to_csv(real_path, index=False)
    print(f"NASA POWER fetched: {len(real)} rows, {real.city.nunique()} cities")
except Exception as exc:  # offline rerun: reuse the committed real CSV
    if not real_path.exists():
        raise
    print(f"NASA POWER fetch failed ({exc}); reusing committed {real_path.name}")
    real = pd.read_csv(real_path)

real["date"] = pd.to_datetime(real["date"])
dates = pd.date_range("2023-01-01", "2025-12-31", freq="D")
assert len(dates) == 1096
tmax = {c: real[real.city == c].set_index("date")["temperature_max_c"]
        .reindex(dates).interpolate().to_numpy() for c in CITIES}
tmean = {c: real[real.city == c].set_index("date")["temperature_mean_c"]
         .reindex(dates).interpolate().to_numpy() for c in CITIES}

is_ramadan = np.zeros(len(dates), dtype=bool)
for a, b in RAMADAN:
    is_ramadan |= np.asarray((dates >= a) & (dates <= b))
is_weekend = np.isin(dates.day_of_week, [4, 5])  # Friday-Saturday weekend
year_frac = np.asarray(dates.year - 2023) + (np.asarray(dates.day_of_year) - 1) / 365.25

# --- Asset register (simulated) ---
units = []
for city in CITIES:
    for i in range(N_PER_CITY):
        mix = rng.choice(list(MIX), p=[MIX[m]["share"] for m in MIX])
        rating = int(rng.choice(RATINGS_KVA, p=RATING_W))
        # Age: mixture of newer expansion units and an older tail
        age = (rng.gamma(2.2, 5.0) if rng.random() < 0.7
               else rng.uniform(18, 38))
        age = float(np.clip(age, 0.5, 40))
        cooling = "ONAF" if (rating >= 800 and rng.random() < 0.65) or \
            rng.random() < 0.12 else "ONAN"
        # Customer shares around the dominant mix (Dirichlet)
        alpha = {"residential": [7, 2, 0.6], "commercial": [2, 7, 0.8],
                 "industrial": [0.7, 1.5, 7]}[mix]
        shares = rng.dirichlet(alpha)
        feeder = f"{city[:3].upper()}-F{rng.integers(1, 41):02d}"
        # Inspection/maintenance recency: older units more likely overdue
        months_since_insp = float(np.clip(
            rng.gamma(2.0, 7.0) + max(0.0, age - 20) * 0.5, 1, 60))
        last_insp = pd.Timestamp("2025-12-31") - pd.Timedelta(
            days=int(months_since_insp * 30.44))
        last_maint = last_insp - pd.Timedelta(days=int(rng.integers(0, 540)))
        install_year = int(2025 - round(age))
        units.append(dict(
            transformer_id=f"TR-{city[:3].upper()}-{i + 1:03d}",
            city=city, feeder=feeder, rating_kva=rating,
            cooling_type=cooling, install_year=install_year,
            age_years_2025=round(age, 1), dominant_mix=mix,
            share_residential=round(shares[0], 3),
            share_commercial=round(shares[1], 3),
            share_industrial=round(shares[2], 3),
            customers_connected=int(max(2, rating / MIX[mix]["kva_per_customer"]
                                        * rng.uniform(0.8, 1.2))),
            last_inspection_date=last_insp.date().isoformat(),
            last_maintenance_date=last_maint.date().isoformat(),
            months_since_inspection=round(months_since_insp, 1),
            inspection_overdue=int(months_since_insp > 24),
        ))
reg = pd.DataFrame(units)
n_units = len(reg)

# --- Daily-peak simulation (unit x day matrix, stored aggregated) ---
base_util = np.array([MIX[m]["base"] * np.exp(rng.normal(0, MIX[m]["sigma"]))
                      for m in reg.dominant_mix])
base_util = np.clip(base_util, 0.20, 0.82)
sens = np.array([MIX[m]["sens"] for m in reg.dominant_mix])
growth = np.array([MIX[m]["growth"] for m in reg.dominant_mix])
weekend_f = np.array([MIX[m]["weekend"] for m in reg.dominant_mix])
ramadan_f = np.array([MIX[m]["ramadan"] for m in reg.dominant_mix])
peak_hours = np.array([MIX[m]["peak_hours"] for m in reg.dominant_mix])
rise = np.array([RATED_RISE_C[c] for c in reg.cooling_type])
rating = reg.rating_kva.to_numpy(dtype=float)
city_idx = {c: np.where(reg.city == c)[0] for c in CITIES}

K = np.empty((n_units, len(dates)))       # load factor (peak load / rating)
HS = np.empty_like(K)                     # hot-spot temp at daily peak, degC
AGE_H = np.empty_like(K)                  # equivalent ageing hours that day
for city, idx in city_idx.items():
    t = tmax[city][None, :]
    temp_f = 1 + sens[idx][:, None] * np.maximum(0, t - 30) \
        - 0.006 * np.maximum(0, 25 - t)
    cal_f = np.where(is_weekend[None, :], weekend_f[idx][:, None], 1.0) \
        * np.where(is_ramadan[None, :], ramadan_f[idx][:, None], 1.0)
    trend_f = (1 + growth[idx][:, None]) ** year_frac[None, :]
    noise = np.exp(rng.normal(0, 0.055, size=(len(idx), len(dates))))
    # Unit-level load shocks (new connections, tenant change): cumulative
    # annual drift so last summer does not perfectly predict next summer
    shocks = np.exp(np.cumsum(rng.normal(0, 0.10, size=(len(idx), 3)), axis=1))
    shock_f = shocks[:, np.asarray(dates.year - 2023)]
    k = base_util[idx][:, None] * temp_f * cal_f * trend_f * noise * shock_f
    K[idx] = k
    hs = np.minimum(t + rise[idx][:, None] * np.minimum(k, 1.30) ** 1.8, 140.0)  # emergency caps
    HS[idx] = hs
    # Equivalent ageing: peak_hours at peak hot-spot, rest of day at 60% load
    hs_off = tmean[city][None, :] + rise[idx][:, None] * (0.6 * k) ** 1.8
    AGE_H[idx] = (peak_hours[idx][:, None]
                  * 2 ** ((hs - HOTSPOT_REF_C) / AGEING_DOUBLING_C)
                  + (24 - peak_hours[idx][:, None])
                  * 2 ** ((hs_off - HOTSPOT_REF_C) / AGEING_DOUBLING_C))

peak_kva = K * rating[:, None]

# --- Monthly unit aggregation ---
month_key = dates.to_period("M")
rows = []
for per in sorted(month_key.unique()):
    cols = np.where(month_key == per)[0]
    k_m, hs_m = K[:, cols], HS[:, cols]
    rows.append(pd.DataFrame(dict(
        transformer_id=reg.transformer_id, month=str(per),
        days=len(cols),
        peak_load_kva=peak_kva[:, cols].max(axis=1).round(1),
        max_load_factor_pct=(k_m.max(axis=1) * 100).round(2),
        mean_daily_peak_load_factor_pct=(k_m.mean(axis=1) * 100).round(2),
        overload_days=(k_m > 1.0).sum(axis=1),
        overload_days_110=(k_m > 1.10).sum(axis=1),
        max_hotspot_c=hs_m.max(axis=1).round(1),
        days_hotspot_over_110=(hs_m > 110).sum(axis=1),
        equivalent_ageing_hours=AGE_H[:, cols].sum(axis=1).round(1),
    )))
monthly = pd.concat(rows, ignore_index=True)
monthly.to_csv(OUT / "transformer_monthly_simulated.csv", index=False)

# --- Fleet daily aggregation by city ---
rows = []
for city, idx in city_idx.items():
    coincident_mw = peak_kva[idx].sum(axis=0) * COINCIDENCE * POWER_FACTOR / 1000
    rows.append(pd.DataFrame(dict(
        date=dates.date, city=city,
        temperature_max_c=tmax[city].round(2),
        temperature_mean_c=tmean[city].round(2),
        is_ramadan=is_ramadan.astype(int), is_weekend=is_weekend.astype(int),
        fleet_peak_mw=coincident_mw.round(2),
        units_overloaded=(K[idx] > 1.0).sum(axis=0),
        mean_load_factor_pct=(K[idx].mean(axis=0) * 100).round(2),
        p90_load_factor_pct=(np.quantile(K[idx], 0.9, axis=0) * 100).round(2),
        max_load_factor_pct=(K[idx].max(axis=0) * 100).round(2),
    )))
fleet_daily = pd.concat(rows, ignore_index=True)
fleet_daily.to_csv(OUT / "fleet_daily_simulated.csv", index=False)

# --- Representative hourly shapes (% of daily peak) ---
def shape(mix, season, ramadan):
    h = np.arange(24)
    if mix == "residential":
        centre = 22 if ramadan else 20
        s = 0.42 + 0.58 * np.exp(-0.5 * ((h - centre) / 3.2) ** 2) \
            + 0.18 * np.exp(-0.5 * ((h - 14) / 2.6) ** 2)
        if ramadan:
            s += 0.22 * np.exp(-0.5 * ((h - 3) / 1.4) ** 2)  # suhoor
    elif mix == "commercial":
        if ramadan:
            s = 0.30 + 0.55 * np.exp(-0.5 * ((h - 13) / 3.0) ** 2) \
                + 0.70 * np.exp(-0.5 * ((h - 21) / 2.2) ** 2)
        else:
            s = 0.28 + 0.72 * np.exp(-0.5 * ((h - 13) / 3.4) ** 2)
    else:
        s = 0.62 + 0.38 * np.exp(-0.5 * ((h - 11) / 4.2) ** 2)
    if season == "summer":
        s = s + 0.10 * np.exp(-0.5 * ((h - 15) / 3.5) ** 2)  # AC plateau
    return (s / s.max() * 100).round(1)

rows = []
for mix in MIX:
    for season in ["summer", "winter"]:
        for ram in [0, 1]:
            s = shape(mix, season, bool(ram))
            for h in range(24):
                rows.append(dict(dominant_mix=mix, season=season,
                                 is_ramadan=ram, hour=h,
                                 load_pct_of_daily_peak=s[h]))
pd.DataFrame(rows).to_csv(OUT / "hourly_shape_simulated.csv", index=False)

# --- Failure / outage / inspection events (simulated) ---
summer_cols = {y: np.where((dates.year == y) & np.isin(dates.month, [6, 7, 8, 9]))[0]
               for y in [2023, 2024, 2025]}
events = []
for j, u in reg.iterrows():
    for y in [2023, 2024, 2025]:
        od = int((K[j, summer_cols[y]] > 1.0).sum())
        hs_max = float(HS[j, summer_cols[y]].max())
        # Annual failure hazard: age, overload exposure, hot-spot, overdue
        lam = 0.006 * np.exp(0.07 * max(0.0, u.age_years_2025 - (2025 - y) - 15)) \
            * (1 + od / 8.0) * (1.6 if hs_max > 120 else 1.0) \
            * (1.5 if u.inspection_overdue else 1.0)
        if rng.random() < 1 - np.exp(-lam):
            month = int(rng.choice([6, 7, 8, 9], p=[0.2, 0.35, 0.3, 0.15]))
            day = pd.Timestamp(y, month, int(rng.integers(1, 29)))
            events.append(dict(
                transformer_id=u.transformer_id, event_date=day.date().isoformat(),
                event_type="failure_outage",
                outage_minutes=int(rng.lognormal(np.log(180), 0.7)),
                customers_affected=int(u.customers_connected
                                       * rng.uniform(0.6, 1.0)),
                cause=rng.choice(["thermal_overload", "insulation_ageing",
                                  "bushing_fault", "protection_trip"],
                                 p=[0.4, 0.3, 0.15, 0.15])))
    events.append(dict(
        transformer_id=u.transformer_id,
        event_date=u.last_inspection_date, event_type="inspection",
        outage_minutes=0, customers_affected=0, cause="scheduled"))
events = pd.DataFrame(events).sort_values(["event_date", "transformer_id"])
events.to_csv(OUT / "events_simulated.csv", index=False)

# --- Messy-data injection into the asset register (cleaning is logged in
#     notebooks/analysis.py; monthly/fleet files stay keyed to true IDs) ---
messy = reg.copy()
dup = messy.sample(12, random_state=42)
messy = pd.concat([messy, dup], ignore_index=True)
variant_idx = rng.choice(len(messy), 40, replace=False)
messy.loc[variant_idx, "city"] = messy.loc[variant_idx, "city"].str.lower() + " "
cool_idx = rng.choice(len(messy), 15, replace=False)
messy.loc[cool_idx, "cooling_type"] = np.nan
rate_idx = rng.choice(np.where(messy.rating_kva >= 250)[0], 8, replace=False)
messy.loc[rate_idx, "rating_kva"] = messy.loc[rate_idx, "rating_kva"] * 10
messy = messy.sample(frac=1, random_state=42).reset_index(drop=True)
messy.to_csv(OUT / "transformers_simulated.csv", index=False)

print(f"fleet {n_units} transformers; monthly rows {len(monthly)}; "
      f"fleet-daily rows {len(fleet_daily)}; events {len(events)} "
      f"(failures {(events.event_type == 'failure_outage').sum()})")
for y in [2023, 2024, 2025]:
    cols = summer_cols[y]
    ever = (K[:, cols] > 1.0).any(axis=1).mean() * 100
    print(f"summer {y}: units overloaded at least once {ever:.1f}%, "
          f"median unit max load factor {np.median(K[:, cols].max(axis=1)) * 100:.1f}%")
