"""Generate Project 12 data: Hotel RevPAR and New Supply Absorption.

REAL layer: published_aggregates.csv - figures transcribed 2026-12-20 from
GASTAT, DataSaudi (Ministry of Economy and Planning), Knight Frank and
JLL figures reported by Hotelier Middle East, plus a Ministry of
Tourism-based secondary analysis (AJ&Co.). Every row carries its source,
URL, retrieval date and a verification flag. Secondary rows are flagged
for re-verification against the primary release before external use.
No figure is invented; where a city figure was not published in an
accessible source, it is simply absent.

SIMULATED layer: monthly panel for 64 fictional hotels in Riyadh, Jeddah,
Makkah and Madinah, Jan 2022 - Dec 2025 (seed 42). Calibrated in level to
the published 2025 city anchors below; dynamics (supply dilution,
Ramadan/Hajj/event seasonality, price elasticity) are stated assumptions.
This is not data from any real hotel, brand or operator.
"""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
OUT = Path(__file__).parent
RETRIEVED = "2026-12-20"

# ---------------------------------------------------------------- real layer
# metric, geography, period, value, unit, source, url, verification
GASTAT_Q4 = ("https://stats.gov.sa/documents/20117/2435281/"
             "Tourism+Establishments+Statistics+Q4+of+2025+EN.pdf/"
             "08283ea6-b020-e20e-a0c8-e8b6c0539eaf?t=1775958820923")
DATASAUDI = "https://datasaudi.sa/en/sector/tourism"
KF = "https://www.knightfrank.ae/newsroom/article/2026/2/the-saudi-report-part-2-hospitality"
HOTELIER = ("https://dev.hoteliermiddleeast.com/saudi-arabia/"
            "what-2025-data-says-about-western-saudi-hotel-performance")
AJ = "https://ajcosa.com/project/the-hospitality-sector-in-the-saudi-market/"
P = "primary source opened and transcribed"
S = "secondary reporting - re-verify against primary release before external use"

ROWS = [
    # GASTAT Tourism Establishments Statistics Q4 2025 (licensed hotels)
    ("Hotel room occupancy", "Saudi Arabia", "2025-Q4", 57.3, "%", "GASTAT Tourism Establishments Statistics Q4 2025", GASTAT_Q4, P),
    ("Hotel room occupancy", "Saudi Arabia", "2024-Q4", 56.0, "%", "GASTAT Tourism Establishments Statistics Q4 2025", GASTAT_Q4, P),
    ("Hotel average daily room rate", "Saudi Arabia", "2025-Q4", 389, "SAR", "GASTAT Tourism Establishments Statistics Q4 2025", GASTAT_Q4, P),
    ("Hotel average daily room rate", "Saudi Arabia", "2024-Q4", 440, "SAR", "GASTAT Tourism Establishments Statistics Q4 2025", GASTAT_Q4, P),
    ("Hotel average length of stay", "Saudi Arabia", "2025-Q4", 3.8, "nights", "GASTAT Tourism Establishments Statistics Q4 2025", GASTAT_Q4, P),
    ("Licensed tourism hospitality facilities", "Saudi Arabia", "2025-Q4", 5937, "facilities", "GASTAT Tourism Establishments Statistics Q4 2025", GASTAT_Q4, P),
    ("Licensed hotels", "Saudi Arabia", "2025-Q4", 2847, "hotels", "GASTAT Tourism Establishments Statistics Q4 2025", GASTAT_Q4, P),
    ("Licensed tourism hospitality facilities", "Saudi Arabia", "2024-Q4", 4425, "facilities", "GASTAT Tourism Establishments Statistics Q4 2025", GASTAT_Q4, P),
    # DataSaudi tourism sector page
    ("Tourists, inbound + domestic", "Saudi Arabia", "2025", 123, "million tourists", "DataSaudi tourism sector page", DATASAUDI, P),
    ("Inbound tourists", "Saudi Arabia", "2025", 29.3, "million tourists", "DataSaudi tourism sector page", DATASAUDI, P),
    ("Domestic tourists", "Saudi Arabia", "2025", 93.3, "million tourists", "DataSaudi tourism sector page", DATASAUDI, P),
    ("Inbound tourists, religious purpose share", "Saudi Arabia", "2025", 48.3, "% of inbound", "DataSaudi tourism sector page", DATASAUDI, P),
    ("Hotel occupancy", "Saudi Arabia", "2025-12", 59.4, "%", "DataSaudi tourism sector page", DATASAUDI, P),
    # Knight Frank, The Saudi Report hospitality release, 11 Feb 2026
    ("Quality hotel stock", "Saudi Arabia", "2025-09", 171650, "rooms", "Knight Frank The Saudi Report (hospitality release 2026-02-11)", KF, P),
    ("Rooms under construction or advanced planning", "Saudi Arabia", "2026-02", 94500, "rooms", "Knight Frank The Saudi Report (hospitality release 2026-02-11)", KF, P),
    ("Planned hotel rooms, all stages", "Saudi Arabia", "2026-02", 358000, "rooms", "Knight Frank The Saudi Report (hospitality release 2026-02-11)", KF, P),
    ("Quality supply growth projection to 2027", "Saudi Arabia", "2025-2027", 18, "%", "Knight Frank The Saudi Report (hospitality release 2026-02-11)", KF, P),
    ("Hotel ADR, Jan-Aug", "Saudi Arabia", "2025-01/08", 746, "SAR", "Knight Frank The Saudi Report (hospitality release 2026-02-11)", KF, P),
    ("Hotel occupancy, Jan-Aug", "Saudi Arabia", "2025-01/08", 61, "%", "Knight Frank The Saudi Report (hospitality release 2026-02-11)", KF, P),
    ("RevPAR change, Jan-Aug YoY", "Saudi Arabia", "2025-01/08", 1.3, "% YoY", "Knight Frank The Saudi Report (hospitality release 2026-02-11)", KF, P),
    ("Quality rooms, largest concentration", "Makkah", "2025-09", 40200, "rooms", "Knight Frank The Saudi Report (hospitality release 2026-02-11)", KF, P),
    ("Quality rooms", "Riyadh", "2025-09", 18500, "rooms", "Knight Frank The Saudi Report (hospitality release 2026-02-11)", KF, P),
    ("Quality rooms projected 2027 (+19%)", "Riyadh", "2027", 30330, "rooms", "Knight Frank The Saudi Report (hospitality release 2026-02-11)", KF, P),
    ("Planned rooms in holy-city mega projects (Rua Al Haram, Rua Al Madinah, Knowledge Economic City, Masar Makkah)", "Makkah + Madinah", "pipeline", 252000, "rooms (more than)", "Knight Frank The Saudi Report (hospitality release 2026-02-11)", KF, P),
    # JLL 2025 city figures reported by Hotelier Middle East (secondary)
    ("Hotel ADR, city average", "Makkah", "2025", 683, "SAR", "JLL 2025 data via Hotelier Middle East", HOTELIER, S),
    ("Hotel occupancy, city average", "Makkah", "2025", 64, "%", "JLL 2025 data via Hotelier Middle East", HOTELIER, S),
    ("Hotel ADR, city average", "Jeddah", "2025", 617, "SAR", "JLL 2025 data via Hotelier Middle East", HOTELIER, S),
    ("Hotel occupancy, city average", "Jeddah", "2025", 64, "%", "JLL 2025 data via Hotelier Middle East", HOTELIER, S),
    ("Hotel ADR, city average (Ministry of Tourism-based, indicative)", "Madinah", "2025", 458, "SAR", "JLL / Ministry of Tourism via Hotelier Middle East", HOTELIER, S),
    ("Hotel occupancy, city average", "Madinah", "2025", 76, "%", "JLL 2025 data via Hotelier Middle East", HOTELIER, S),
    ("All tourism hospitality facilities occupancy", "Saudi Arabia", "2025", 55.3, "%", "Ministry of Tourism figures via Hotelier Middle East", HOTELIER, S),
    ("All tourism hospitality facilities ADR", "Saudi Arabia", "2025", 385, "SAR", "Ministry of Tourism figures via Hotelier Middle East", HOTELIER, S),
    ("All tourism hospitality facilities RevPAR", "Saudi Arabia", "2025", 213, "SAR", "Ministry of Tourism figures via Hotelier Middle East", HOTELIER, S),
    ("Active pipeline rooms", "Saudi Arabia", "2025-Q4", 106500, "rooms (more than, 394 projects)", "Industry pipeline data via Hotelier Middle East", HOTELIER, S),
    ("Pipeline rooms (107 projects)", "Riyadh", "2025-Q4", 20936, "rooms", "Pipeline data via Hotelier Middle East", HOTELIER, S),
    ("Pipeline rooms (63 projects)", "Jeddah", "2025-Q4", 14358, "rooms", "Pipeline data via Hotelier Middle East", HOTELIER, S),
    ("Pipeline rooms (35 projects)", "Makkah", "2025-Q4", 22829, "rooms", "Pipeline data via Hotelier Middle East", HOTELIER, S),
    ("Newly licensed hotel room keys", "Saudi Arabia", "2025", 120497, "rooms", "Licensing figures via Hotelier Middle East", HOTELIER, S),
    # AJ&Co. analysis of Ministry of Tourism / GASTAT 2025 data (secondary)
    ("Hotel occupancy, licensed hotels", "Saudi Arabia", "2025", 55.8, "%", "AJ&Co. analysis of Ministry of Tourism 2025 data", AJ, S),
    ("Hotel ADR, licensed hotels", "Saudi Arabia", "2025", 449, "SAR", "AJ&Co. analysis of Ministry of Tourism 2025 data", AJ, S),
    ("Hotel RevPAR, licensed hotels", "Saudi Arabia", "2025", 250, "SAR", "AJ&Co. analysis of Ministry of Tourism 2025 data", AJ, S),
    ("Hotel rooms, licensed", "Saudi Arabia", "2025", 491700, "rooms", "AJ&Co. analysis of Ministry of Tourism 2025 data", AJ, S),
    ("Total licensed rooms incl. apartments/other", "Saudi Arabia", "2025", 597000, "rooms", "AJ&Co. analysis of Ministry of Tourism 2025 data", AJ, S),
    ("Hotel room growth YoY", "Saudi Arabia", "2025", 23.4, "% YoY", "AJ&Co. analysis of Ministry of Tourism 2025 data", AJ, S),
    ("Hotel ADR change YoY", "Saudi Arabia", "2025", -5.5, "% YoY", "AJ&Co. analysis of Ministry of Tourism 2025 data", AJ, S),
    ("Hotel RevPAR change YoY", "Saudi Arabia", "2025", -3.4, "% YoY", "AJ&Co. analysis of Ministry of Tourism 2025 data", AJ, S),
    ("Rooms, all licensed facilities", "Makkah region", "2025", 380346, "rooms", "AJ&Co. analysis of Ministry of Tourism 2025 data", AJ, S),
    ("Occupancy, all licensed facilities", "Makkah region", "2025", 52, "%", "AJ&Co. analysis of Ministry of Tourism 2025 data", AJ, S),
    ("ADR, all licensed facilities", "Makkah region", "2025", 380, "SAR", "AJ&Co. analysis of Ministry of Tourism 2025 data", AJ, S),
    ("RevPAR, all licensed facilities", "Makkah region", "2025", 196, "SAR", "AJ&Co. analysis of Ministry of Tourism 2025 data", AJ, S),
    ("Rooms, all licensed facilities", "Madinah region", "2025", 76642, "rooms", "AJ&Co. analysis of Ministry of Tourism 2025 data", AJ, S),
    ("Occupancy, all licensed facilities", "Madinah region", "2025", 73, "%", "AJ&Co. analysis of Ministry of Tourism 2025 data", AJ, S),
    ("ADR, all licensed facilities", "Madinah region", "2025", 425, "SAR", "AJ&Co. analysis of Ministry of Tourism 2025 data", AJ, S),
    ("RevPAR, all licensed facilities", "Madinah region", "2025", 310, "SAR", "AJ&Co. analysis of Ministry of Tourism 2025 data", AJ, S),
    ("Rooms, all licensed facilities", "Riyadh region", "2025", 57677, "rooms", "AJ&Co. analysis of Ministry of Tourism 2025 data", AJ, S),
    ("Occupancy, all licensed facilities", "Riyadh region", "2025", 62, "%", "AJ&Co. analysis of Ministry of Tourism 2025 data", AJ, S),
    ("ADR, all licensed facilities", "Riyadh region", "2025", 478, "SAR", "AJ&Co. analysis of Ministry of Tourism 2025 data", AJ, S),
    ("RevPAR, all licensed facilities", "Riyadh region", "2025", 295, "SAR", "AJ&Co. analysis of Ministry of Tourism 2025 data", AJ, S),
    ("RevPAR change YoY, all licensed facilities", "Riyadh region", "2025", -10, "% YoY", "AJ&Co. analysis of Ministry of Tourism 2025 data", AJ, S),
    ("Room supply growth YoY", "Riyadh region", "2025", 34, "% YoY", "AJ&Co. analysis of Ministry of Tourism 2025 data", AJ, S),
]

pub = pd.DataFrame(ROWS, columns=["metric", "geography", "period", "value",
                                  "unit", "source", "source_url", "verification"])
pub["retrieved"] = RETRIEVED
pub.to_csv(OUT / "published_aggregates.csv", index=False)
print(f"published_aggregates.csv: {len(pub)} rows")

# ----------------------------------------------------------- simulated layer
# City anchors: 2025 level calibration targets. Makkah/Jeddah/Madinah from
# the JLL city figures above; Riyadh has no accessible published city
# ADR/occupancy in the sources opened, so its anchor is a stated
# assumption between the licensed-region average (SAR 478, 62%) and the
# national quality-hotel ADR (SAR 746) - a mid/upscale panel, not a
# published figure.
CITIES = {
    #          n   base_occ base_adr demand_growth/yr supply_openings_23_25
    "Riyadh":  dict(n=18, occ=0.58, adr=720, growth=0.055, new=7),
    "Jeddah":  dict(n=14, occ=0.64, adr=617, growth=0.045, new=4),
    "Makkah":  dict(n=18, occ=0.64, adr=683, growth=0.065, new=5),
    "Madinah": dict(n=14, occ=0.76, adr=458, growth=0.060, new=3),
}
TIER_ADR = {3: 0.62, 4: 0.88, 5: 1.38}      # ADR multiplier vs city base
TIER_OCC = {3: 0.03, 4: 0.01, 5: -0.04}     # occupancy shift (pp)
ELASTICITY = {"Riyadh": -0.85, "Jeddah": -0.75, "Makkah": -0.45, "Madinah": -0.50}
# Approximate Ramadan/Hajj Gregorian months (stated approximation; the
# Hijri calendar shifts ~11 days/year). ramadan_share = share of month.
RAMADAN = {(2022, 4): 1.0, (2023, 3): 0.7, (2023, 4): 0.65, (2024, 3): 1.0,
           (2024, 4): 0.3, (2025, 3): 1.0}
HAJJ = {(2022, 7), (2023, 6), (2024, 6), (2025, 6)}   # Hajj month approx.
MONTHS = pd.period_range("2022-01", "2025-12", freq="M")

props = []
pid = 0
for city, c in CITIES.items():
    for i in range(c["n"]):
        pid += 1
        tier = int(rng.choice([3, 4, 5], p=[0.30, 0.40, 0.30]))
        rooms = int(np.clip(rng.lognormal(np.log(180), 0.55), 60, 650))
        if i < c["new"]:  # new supply opening during 2023-2025
            open_idx = int(rng.integers(12, 46))
        else:
            open_idx = 0
        props.append(dict(property_id=f"H{pid:03d}", city=city, star_tier=tier,
                          rooms=rooms, opening_month=str(MONTHS[open_idx]),
                          open_idx=open_idx,
                          quality=float(rng.normal(0, 0.05)),
                          price_strategy=float(rng.normal(0, 0.07))))
props = pd.DataFrame(props)

# City supply (rooms open) per month -> supply pressure vs Jan 2022
supply = {}
for city in CITIES:
    sub = props[props.city == city]
    supply[city] = np.array([sub.loc[sub.open_idx <= t, "rooms"].sum()
                             for t in range(len(MONTHS))], dtype=float)

SEG_BASE = {  # business, leisure, religious, groups (shares, pre-season)
    "Riyadh":  [0.52, 0.22, 0.04, 0.22],
    "Jeddah":  [0.34, 0.34, 0.12, 0.20],
    "Makkah":  [0.05, 0.10, 0.65, 0.20],
    "Madinah": [0.06, 0.12, 0.62, 0.20],
}
LOS_BASE = {"Riyadh": 2.4, "Jeddah": 2.6, "Makkah": 4.6, "Madinah": 3.6}
BW_BASE = {"Riyadh": 14, "Jeddah": 18, "Makkah": 38, "Madinah": 32}  # days

rows = []
for _, p in props.iterrows():
    city, c = p.city, CITIES[p.city]
    price_shock = 0.0
    for t, per in enumerate(MONTHS):
        if t < p.open_idx:
            continue
        y, m = per.year, per.month
        ram = RAMADAN.get((y, m), 0.0)
        hajj = 1.0 if (y, m) in HAJJ else 0.0
        # City seasonality (log demand index)
        seas = 0.0
        if city in ("Makkah", "Madinah"):
            seas += 0.42 * ram + 0.55 * hajj
            seas -= 0.18 if m in (7, 8) and not hajj else 0.0   # post-Hajj/summer soft
            seas += 0.10 if m in (11, 12, 1) else 0.0           # Umrah winter
        elif city == "Riyadh":
            seas += 0.16 if m in (10, 11, 2) else 0.0           # events/conferences
            seas -= 0.30 * ram                                  # Ramadan business dip
            seas -= 0.22 if m in (7, 8) else 0.0                # summer heat exodus
            seas -= 0.10 if m == 12 else 0.0
        else:  # Jeddah
            seas += 0.14 if m in (3, 4) else 0.0                # spring events/F1 window
            seas += 0.10 if m in (6, 7, 8) else 0.0             # summer leisure
            seas += 0.08 * ram + 0.12 * hajj                    # pilgrim gateway spillover
            seas -= 0.08 if m in (9, 10) else 0.0
        event = 1 if (city == "Riyadh" and m in (10, 11)) or \
                     (city == "Jeddah" and m in (3, 4)) else 0
        years = t / 12.0
        demand = np.log1p(c["growth"]) * years + seas
        supply_pressure = np.log(supply[city][t] / supply[city][0])
        # ADR: city base deflated to 2022, tier, quality, strategy, season
        # premium, supply discounting, persistent price shock (elasticity ID)
        price_shock = 0.7 * price_shock + rng.normal(0, 0.045)
        log_adr = (np.log(c["adr"]) - 0.035 * (2025.5 - (2022 + years))
                   + np.log(TIER_ADR[p.star_tier]) + p.quality + p.price_strategy
                   + 0.55 * seas - 0.25 * supply_pressure + 0.20 + price_shock  # 0.20 = tier-mix calibration
                   + rng.normal(0, 0.03))
        adr = float(np.exp(log_adr))
        # Occupancy: demand lifts, supply dilutes, price elasticity bites.
        # Calibrated so 2025 city means land near the anchors: the level
        # term offsets average 2025 seasonality/supply pressure roughly.
        logit = (np.log(c["occ"] / (1 - c["occ"])) - 0.02
                 + 1.00 * demand - 0.55 * supply_pressure
                 + TIER_OCC[p.star_tier] + p.quality
                 + ELASTICITY[city] * (price_shock + p.price_strategy)
                 + rng.normal(0, 0.09))
        occ = float(1 / (1 + np.exp(-logit)))
        occ = float(np.clip(occ, 0.08, 0.985))
        days = per.days_in_month
        avail = p.rooms * days
        sold = occ * avail
        seg = np.array(SEG_BASE[city], dtype=float)
        if city in ("Makkah", "Madinah"):
            seg[2] += 0.18 * ram + 0.22 * hajj; seg[3] += 0.05 * hajj
        if city == "Riyadh":
            seg[0] -= 0.20 * ram; seg[1] += 0.12 * ram
        seg = np.clip(seg * rng.lognormal(0, 0.12, 4), 0.005, None)
        seg = seg / seg.sum()
        rows.append(dict(
            property_id=p.property_id, city=city, star_tier=p.star_tier,
            rooms=int(p.rooms), opening_month=p.opening_month,
            month=str(per), year=y, month_num=m, days_in_month=days,
            ramadan_share=ram, hajj_month=int(hajj), event_month=event,
            city_supply_rooms=int(supply[city][t]),
            occupancy_pct=round(occ * 100, 2), adr_sar=round(adr, 2),
            revpar_sar=round(occ * adr, 2),
            available_room_nights=int(avail),
            sold_room_nights=int(round(sold)),
            room_revenue_sar=int(round(sold * adr)),
            seg_business_pct=round(seg[0] * 100, 2),
            seg_leisure_pct=round(seg[1] * 100, 2),
            seg_religious_pct=round(seg[2] * 100, 2),
            seg_groups_pct=round(seg[3] * 100, 2),
            avg_length_of_stay_nights=round(float(np.clip(
                rng.normal(LOS_BASE[city] + 0.8 * ram + 0.6 * hajj, 0.35), 1, 9)), 2),
            avg_booking_window_days=round(float(np.clip(
                rng.normal(BW_BASE[city] * (1 + 0.5 * hajj + 0.3 * ram), 4), 2, 120)), 1),
        ))

panel = pd.DataFrame(rows)

# Documented messy data (handled and logged in notebooks/analysis.py)
messy = panel.copy()
perm = rng.permutation(messy.index.values)
messy.loc[perm[:30], "adr_sar"] = np.nan                 # missing ADR
messy.loc[perm[30:36], "adr_sar"] *= 10                  # x10 typo
messy.loc[perm[36:44], "occupancy_pct"] *= 10            # >100%
idx = perm[44:59]
messy.loc[idx, "seg_leisure_pct"] = messy.loc[idx, "seg_leisure_pct"] + 12  # shares != 100
dup = messy.loc[perm[59:83]]  # duplicates of untouched rows
messy = pd.concat([messy, dup], ignore_index=True)
messy = messy.sample(frac=1, random_state=23).reset_index(drop=True)
messy.to_csv(OUT / "hotel_monthly_panel_simulated.csv", index=False)
print(f"hotel_monthly_panel_simulated.csv: {len(messy)} rows (incl. 24 duplicates), "
      f"{props.property_id.nunique()} properties")

# Simulated openings by city-quarter (from the panel design)
props["opening_period"] = pd.PeriodIndex(props.opening_month, freq="M")
openings = (props[props.open_idx > 0]
            .assign(quarter=lambda d: d.opening_period.dt.asfreq("Q").astype(str))
            .groupby(["city", "quarter"])
            .agg(properties_opened=("property_id", "count"),
                 rooms_opened=("rooms", "sum")).reset_index())
openings.to_csv(OUT / "city_supply_openings_simulated.csv", index=False)
print(f"city_supply_openings_simulated.csv: {len(openings)} rows")
print("panel supply growth Jan2022->Dec2025:",
      {k: f"{v[-1]/v[0]-1:.1%}" for k, v in supply.items()})
