"""Generate SIMULATED district-metered-area (DMA) water data.

The simulation mirrors an IWA-style water balance for a fictional Saudi urban
distribution network. It is not National Water Company data and no real DMA,
customer, or network is represented.

Causal design
-------------
- Older pipes, higher pressure, cast-iron/asbestos-cement material and
  corrosive soil increase real (physical) losses and bursts.
- Older customer meters increase apparent (commercial) losses.
- Summer raises legitimate demand and pressure-related leakage.
- A small set of latent hotspot DMAs carries a leakage multiplier, creating
  the concentration a crew-prioritisation analysis should find.
- Documented messy rows are injected after generation for the cleaning step.
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
rng = np.random.default_rng(42)

CITIES = {
    # connections scale, typical pipe age, corrosive-soil probability, elevation
    "Riyadh": dict(conn_scale=1.15, age=(8, 42), soil_p=0.28, elev=(560, 760)),
    "Jeddah": dict(conn_scale=1.00, age=(10, 48), soil_p=0.62, elev=(5, 180)),
    "Dammam": dict(conn_scale=0.82, age=(7, 38), soil_p=0.55, elev=(3, 60)),
}
DMAS_PER_CITY = 28
MONTHS = pd.period_range("2024-01", "2025-12", freq="M")


def dominant_material(age: float) -> str:
    """Older DMAs are more likely to retain legacy pipe materials."""
    if age >= 32:
        probs = [0.42, 0.34, 0.10, 0.14]      # CI, AC, DI, PVC/HDPE
    elif age >= 22:
        probs = [0.24, 0.28, 0.24, 0.24]
    elif age >= 13:
        probs = [0.08, 0.14, 0.36, 0.42]
    else:
        probs = [0.02, 0.04, 0.34, 0.60]
    return rng.choice(
        ["Cast iron", "Asbestos cement", "Ductile iron", "PVC/HDPE"], p=probs
    )


dma_rows = []
for city, cfg in CITIES.items():
    for i in range(1, DMAS_PER_CITY + 1):
        age = float(np.clip(rng.normal(np.mean(cfg["age"]), 9), 3, 55))
        connections = int(np.clip(rng.lognormal(np.log(5200 * cfg["conn_scale"]), 0.48), 1400, 15000))
        density = float(np.clip(rng.normal(165, 42), 75, 300))  # connections / km
        network_km = connections / density
        pressure = float(np.clip(rng.normal(4.55, 0.78) + 0.012 * age, 2.7, 7.2))
        dma_rows.append(
            dict(
                dma_id=f"{city[:3].upper()}-{i:02d}",
                city=city,
                connections=connections,
                network_km=round(network_km, 2),
                connections_per_km=round(density, 1),
                mean_pipe_age_years=round(age, 1),
                dominant_pipe_material=dominant_material(age),
                pressure_zone_bar=round(pressure, 2),
                mean_elevation_m=round(float(rng.uniform(*cfg["elev"])), 1),
                corrosive_soil_flag=int(rng.random() < cfg["soil_p"]),
                mean_meter_age_years=round(float(np.clip(rng.normal(8.5, 3.4), 1, 19)), 1),
                # Latent simulation state; deliberately not exported as a feature.
                _leak_propensity=float(rng.lognormal(0, 0.34)),
            )
        )

dmas = pd.DataFrame(dma_rows)
# Twelve latent hotspots: old/high-pressure/corrosive DMAs get a multiplier.
hotspot_score = (
    0.045 * dmas.mean_pipe_age_years
    + 0.55 * dmas.pressure_zone_bar
    + 0.8 * dmas.corrosive_soil_flag
    + rng.normal(0, 0.55, len(dmas))
)
hotspots = hotspot_score.nlargest(12).index
dmas["_hotspot_multiplier"] = 1.0
dmas.loc[hotspots, "_hotspot_multiplier"] = rng.uniform(1.75, 2.65, len(hotspots))

MATERIAL_FACTOR = {
    "Cast iron": 1.42,
    "Asbestos cement": 1.30,
    "Ductile iron": 0.92,
    "PVC/HDPE": 0.74,
}

records = []
for _, d in dmas.iterrows():
    for period in MONTHS:
        month = period.month
        days = period.days_in_month
        summer = 1.0 + 0.20 * np.exp(-((month - 7.5) ** 2) / 5.5)
        winter_dip = 0.94 if month in (12, 1, 2) else 1.0
        demand_m3_conn_month = rng.normal(24.5, 1.7) * summer * winter_dip
        billed = d.connections * demand_m3_conn_month

        pressure = float(np.clip(rng.normal(d.pressure_zone_bar, 0.16) + 0.16 * (summer - 1), 2.4, 7.6))
        # Real losses in litres / connection / day.
        leak_l_conn_day = (
            104
            * d._leak_propensity
            * d._hotspot_multiplier
            * MATERIAL_FACTOR[d.dominant_pipe_material]
            * (1 + 0.030 * max(d.mean_pipe_age_years - 10, 0))
            * (pressure / 4.2) ** 1.15
            * (1.38 if d.corrosive_soil_flag else 1.0)
            * (1 + 0.10 * (summer - 1))
            * rng.lognormal(0, 0.13)
        )
        real_losses = leak_l_conn_day * d.connections * days / 1000.0

        # Apparent losses grow with meter age; expressed against billed volume.
        apparent_rate = np.clip(0.018 + 0.0042 * d.mean_meter_age_years, 0.02, 0.105)
        apparent_losses = billed * apparent_rate * rng.lognormal(0, 0.10)
        unbilled = billed * rng.uniform(0.012, 0.028)
        system_input = billed + unbilled + apparent_losses + real_losses

        # Minimum night flow: legitimate night use plus a leakage component.
        legitimate_night_lps = d.connections * rng.normal(0.0021, 0.00035)
        leakage_lps = real_losses * 1000 / (days * 86400)
        min_night_flow = max(0.5, legitimate_night_lps + leakage_lps * rng.normal(0.92, 0.07))

        burst_rate = (
            d.network_km
            * 0.010
            * (1 + 0.035 * max(d.mean_pipe_age_years - 12, 0))
            * (pressure / 4.2) ** 1.6
            * (1.55 if d.corrosive_soil_flag else 1.0)
            * MATERIAL_FACTOR[d.dominant_pipe_material]
            * d._hotspot_multiplier
        )
        bursts = int(rng.poisson(burst_rate))
        repair_hours = float(np.clip(rng.normal(13 + 2.4 * bursts, 4.5), 3, 60))
        complaint_rate = 2.0 + 5.5 * bursts + max(0, 3.4 - pressure) * 16 + leak_l_conn_day / 28
        complaints = int(rng.poisson(complaint_rate * d.connections / 5000))

        records.append(
            dict(
                month=str(period),
                dma_id=d.dma_id,
                city=d.city,
                connections=int(d.connections),
                system_input_m3=round(system_input, 1),
                billed_authorised_m3=round(billed, 1),
                unbilled_authorised_m3=round(unbilled, 1),
                apparent_losses_m3=round(apparent_losses, 1),
                real_losses_m3=round(real_losses, 1),
                nrw_m3=round(system_input - billed, 1),
                nrw_pct=round(100 * (system_input - billed) / system_input, 2),
                minimum_night_flow_lps=round(min_night_flow, 2),
                burst_count=bursts,
                mean_repair_response_hours=round(repair_hours, 1),
                customer_complaints=complaints,
                mean_pressure_bar=round(pressure, 2),
            )
        )

monthly = pd.DataFrame(records)
dma_export = dmas.drop(columns=["_leak_propensity", "_hotspot_multiplier"]).copy()

# ---- documented messy data (cleaning is demonstrated in analysis.py) ----
messy = monthly.copy()
idx = messy.sample(30, random_state=1).index
messy.loc[idx, "mean_pressure_bar"] = np.nan
idx = messy.sample(20, random_state=2).index
messy.loc[idx, "customer_complaints"] = np.nan
idx = messy.sample(18, random_state=3).index
messy.loc[idx, "billed_authorised_m3"] = np.nan
idx = messy.sample(6, random_state=4).index
messy.loc[idx, "system_input_m3"] = messy.loc[idx, "system_input_m3"] * 10
idx = messy.sample(8, random_state=5).index
messy.loc[idx, "burst_count"] = -1
# 24 exact duplicate DMA-months, added after the other mess so they stay exact.
messy = pd.concat([messy, messy.sample(24, random_state=42)], ignore_index=True)
messy = messy.sample(frac=1, random_state=42).reset_index(drop=True)

dma_export.to_csv(DATA / "dma_attributes_simulated.csv", index=False)
messy.to_csv(DATA / "dma_monthly_simulated.csv", index=False)

clean_nrw = 100 * (monthly.system_input_m3.sum() - monthly.billed_authorised_m3.sum()) / monthly.system_input_m3.sum()
print(f"DMAs: {len(dma_export)} | clean DMA-months: {len(monthly)} | raw rows with mess: {len(messy)}")
print(f"Period: {monthly.month.min()} to {monthly.month.max()}")
print(f"Clean simulated NRW: {clean_nrw:.1f}% of system input")
print("Wrote dma_attributes_simulated.csv and dma_monthly_simulated.csv (SIMULATED)")
