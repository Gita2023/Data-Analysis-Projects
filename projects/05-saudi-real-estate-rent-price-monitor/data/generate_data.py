"""Generate SIMULATED Saudi real-estate listings/transactions (seed 42).

Calibration anchors (published aggregates, see published_aggregates.csv):
- REGA-based Q1 2026 apartment sale price/m2 ~SAR 5,862 Riyadh, 3,876 Jeddah;
  apartment rent ~SAR 275/m2/yr Riyadh, 210 Jeddah (secondary reporting of
  REGA/Ejar figures).
- GASTAT REPI: national +4.3% YoY Q1 2025 (Riyadh region +10.7%, Makkah
  +1.5%, Eastern -5.5%), cooling through 2025 (Q3 +1.3%, Q4 -0.7% YoY),
  commercial stronger than residential.
Microdata below is fictional and must never be presented as real listings.
"""
import numpy as np
import pandas as pd
from pathlib import Path

rng = np.random.default_rng(42)
OUT = Path(__file__).parent
N = 8000

cities = ["Riyadh", "Jeddah", "Dammam/Khobar", "Makkah", "Madinah"]
city_p = [0.38, 0.24, 0.16, 0.12, 0.10]
types = ["apartment", "villa", "duplex", "office", "retail"]
type_p = [0.52, 0.20, 0.10, 0.10, 0.08]
tiers = ["prime", "central", "suburban", "emerging"]
tier_p = [0.15, 0.35, 0.35, 0.15]

# Base sale SAR/m2 at 2023Q1, central tier, new-ish, unfurnished
sale_base = {
    "Riyadh":        {"apartment": 4700, "villa": 3600, "duplex": 4000, "office": 6500, "retail": 8000},
    "Jeddah":        {"apartment": 3400, "villa": 3100, "duplex": 3300, "office": 5200, "retail": 6800},
    "Dammam/Khobar": {"apartment": 3300, "villa": 3000, "duplex": 3200, "office": 4800, "retail": 6000},
    "Makkah":        {"apartment": 3800, "villa": 3200, "duplex": 3400, "office": 5500, "retail": 9000},
    "Madinah":       {"apartment": 3000, "villa": 2700, "duplex": 2900, "office": 4200, "retail": 5500},
}
# Gross yield anchors by type (rent = sale value * yield, before adjustments)
yield_base = {"apartment": 0.052, "villa": 0.042, "duplex": 0.047, "office": 0.075, "retail": 0.082}
tier_mult = {"prime": 1.45, "central": 1.10, "suburban": 0.88, "emerging": 0.72}
area_range = {"apartment": (55, 260), "villa": (250, 750), "duplex": (180, 420),
              "office": (60, 600), "retail": (40, 400)}

quarters = pd.period_range("2023Q1", "2025Q4", freq="Q")
# City sale-price index path (2023Q1=100): Riyadh surge then cooling,
# Eastern decline then flat, others moderate — mirrors published patterns.
city_index = {
    "Riyadh":        [100,102,104,107,110,113,117,121,125,124,122,120],
    "Jeddah":        [100,101,101,102,103,104,105,106,107,107,106,106],
    "Dammam/Khobar": [100,99,98,97,96,95,94,94,93,93,94,94],
    "Makkah":        [100,101,102,103,104,105,106,107,108,108,107,107],
    "Madinah":       [100,100,101,102,102,103,104,104,105,105,105,105],
}
# Rent index: Riyadh rents rose faster, flattening after Sep-2025 freeze.
rent_index = {
    "Riyadh":        [100,103,106,110,114,118,122,126,130,132,133,133],
    "Jeddah":        [100,101,102,103,104,105,106,107,108,108,108,107],
    "Dammam/Khobar": [100,100,99,99,98,98,99,99,100,100,100,100],
    "Makkah":        [100,102,103,105,106,108,109,110,111,111,111,111],
    "Madinah":       [100,101,101,102,103,104,104,105,105,105,105,105],
}

rows = []
for i in range(N):
    qi = rng.choice(len(quarters), p=np.linspace(0.7, 1.3, len(quarters)) / np.linspace(0.7, 1.3, len(quarters)).sum())
    q = quarters[qi]
    date = q.start_time + pd.Timedelta(days=int(rng.integers(0, 89)))
    city = rng.choice(cities, p=city_p)
    ptype = rng.choice(types, p=type_p)
    tier = rng.choice(tiers, p=tier_p)
    purpose = rng.choice(["rent", "sale"], p=[0.55, 0.45])
    lo, hi = area_range[ptype]
    area = float(np.clip(rng.lognormal(np.log((lo + hi) / 2.4), 0.42), lo, hi))
    rooms = int(np.clip(round(area / rng.uniform(32, 48)), 1, 12)) if ptype not in ("office", "retail") else int(np.clip(round(area / 60), 1, 10))
    bathrooms = int(np.clip(round(rooms * rng.uniform(0.4, 0.8)), 1, 8))
    age = float(np.clip(rng.gamma(2.2, 4.5), 0, 40))
    furnished = bool(rng.random() < (0.38 if purpose == "rent" else 0.12))

    ppsqm = sale_base[city][ptype] * tier_mult[tier]
    ppsqm *= (area / 150) ** -0.07                      # diminishing returns to size
    ppsqm *= np.exp(-0.006 * age)                       # age depreciation
    ppsqm *= 1 + 0.012 * max(rooms - 3, 0)
    if ptype in ("office", "retail"):
        ppsqm *= 1.06                                   # commercial strength
    sale_ppsqm = ppsqm * city_index[city][qi] / 100
    rent_ppsqm_yr = ppsqm * yield_base[ptype] * rent_index[city][qi] / 100
    if furnished:
        rent_ppsqm_yr *= 1.18
        sale_ppsqm *= 1.03
    noise = rng.lognormal(0, 0.16)
    if purpose == "sale":
        price = sale_ppsqm * area * noise
    else:
        price = rent_ppsqm_yr * area * noise            # annual rent SAR
    rows.append({
        "record_id": f"SIM-{i+1:05d}", "date": date.date(), "quarter": str(q),
        "city": city, "district_tier": tier, "property_type": ptype,
        "purpose": purpose, "area_sqm": round(area, 1), "rooms": rooms,
        "bathrooms": bathrooms, "building_age_years": round(age, 1),
        "furnished": furnished, "price_sar": round(price),
        "price_basis": "total sale price" if purpose == "sale" else "annual rent",
        "data_label": "simulated",
    })

df = pd.DataFrame(rows)
# Documented messy data
df = pd.concat([df, df.sample(30, random_state=1)], ignore_index=True)   # duplicates
idx = rng.choice(len(df), 40, replace=False); df.loc[idx, "area_sqm"] = np.nan
idx = rng.choice(len(df), 25, replace=False); df.loc[idx, "price_sar"] = np.nan
idx = rng.choice(len(df), 10, replace=False); df.loc[idx, "price_sar"] *= 10  # typing outliers
idx = rng.choice(len(df), 5, replace=False); df.loc[idx, "area_sqm"] = -df.loc[idx, "area_sqm"].abs()
df = df.sample(frac=1, random_state=2).reset_index(drop=True)
df.to_csv(OUT / "listings_simulated.csv", index=False)
print(f"simulated records written: {len(df)} (incl. documented messy rows)")

# Published aggregates transcribed from official/secondary public sources.
agg = [
    # GASTAT REPI year-on-year % (official releases)
    ("2025Q1","national_all","yoy_pct",4.3,"GASTAT REPI Q1 2025 (stats.gov.sa)"),
    ("2025Q1","residential","yoy_pct",5.1,"GASTAT REPI Q1 2025"),
    ("2025Q1","commercial","yoy_pct",2.5,"GASTAT REPI Q1 2025"),
    ("2025Q1","Riyadh_region_all","yoy_pct",10.7,"GASTAT REPI Q1 2025"),
    ("2025Q1","Makkah_region_all","yoy_pct",1.5,"GASTAT REPI Q1 2025"),
    ("2025Q1","Eastern_region_all","yoy_pct",-5.5,"GASTAT REPI Q1 2025"),
    ("2025Q2","national_all","yoy_pct",3.2,"GASTAT REPI Q2 2025 (stats.gov.sa)"),
    ("2025Q2","residential","yoy_pct",0.4,"GASTAT REPI Q2 2025"),
    ("2025Q2","commercial","yoy_pct",11.7,"GASTAT REPI Q2 2025"),
    ("2025Q3","national_all","yoy_pct",1.3,"GASTAT REPI Q3 2025 (stats.gov.sa)"),
    ("2025Q3","residential","yoy_pct",-0.9,"GASTAT REPI Q3 2025"),
    ("2025Q3","commercial","yoy_pct",6.8,"GASTAT REPI Q3 2025"),
    ("2025Q4","national_all","yoy_pct",-0.7,"GASTAT REPI Q4 2025 via SPA 2026-01-20"),
    ("2025Q4","residential","yoy_pct",-2.2,"GASTAT REPI Q4 2025 via SPA"),
    # REGA/Ejar-based city levels Q1 2026 via secondary reporting
    ("2026Q1","Riyadh_apartment","sale_sar_per_sqm",5862,"REGA figures reported by Omnia/KW Saudi Arabia"),
    ("2026Q1","Jeddah_apartment","sale_sar_per_sqm",3876,"REGA figures reported by Omnia/KW Saudi Arabia"),
    ("2026Q1","Riyadh_apartment","annual_rent_sar",30797,"REGA/Ejar reported by Omnia/KW Saudi Arabia"),
    ("2026Q1","Jeddah_apartment","annual_rent_sar",24519,"REGA/Ejar reported by Omnia/KW Saudi Arabia"),
    ("2026Q1","Riyadh_villa","annual_rent_sar",108874,"REGA/Ejar reported by Omnia"),
    ("2026Q1","Jeddah_villa","annual_rent_sar",86938,"REGA/Ejar reported by Omnia"),
]
pd.DataFrame(agg, columns=["period","series","metric","value","source"]).assign(
    retrieved="2026-12-20", data_label="published aggregate").to_csv(
    OUT / "published_aggregates.csv", index=False)
print(f"published aggregate rows written: {len(agg)}")
