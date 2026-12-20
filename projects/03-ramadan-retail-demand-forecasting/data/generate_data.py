"""
Project 03 — Ramadan Retail Demand Forecasting (SIMULATED data).

Generates daily category-level sales for a fictional multi-category Saudi
retailer, 2023-01-01 to 2025-12-31, with a Hijri-aware calendar: Ramadan
moves ~11 days earlier each Gregorian year, Eid al-Fitr follows Ramadan,
White Friday spikes in November, plus weekend (Fri/Sat), payday, promotion
and trend effects. Stockouts censor observed sales in peak weeks.

Ramadan/Eid windows are APPROXIMATIONS of the observed dates (actual start
depends on moon sighting):
  Ramadan 2023: 2023-03-23 .. 2023-04-20, Eid from 2023-04-21
  Ramadan 2024: 2024-03-11 .. 2024-04-09, Eid from 2024-04-10
  Ramadan 2025: 2025-03-01 .. 2025-03-29, Eid from 2025-03-30
  Ramadan 2026 (forecast target, not in sales): ~2026-02-18 .. 2026-03-19

No real retailer, brand or customer is represented. Seed 42, reproducible.

Run:  python data/generate_data.py
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
rng = np.random.default_rng(SEED)
DATA_DIR = Path(__file__).resolve().parent

START, END = pd.Timestamp("2023-01-01"), pd.Timestamp("2025-12-31")

# (ramadan_start, ramadan_end, eid_start) — approximations, see docstring.
RAMADAN_WINDOWS = [
    (pd.Timestamp("2023-03-23"), pd.Timestamp("2023-04-20"), pd.Timestamp("2023-04-21")),
    (pd.Timestamp("2024-03-11"), pd.Timestamp("2024-04-09"), pd.Timestamp("2024-04-10")),
    (pd.Timestamp("2025-03-01"), pd.Timestamp("2025-03-29"), pd.Timestamp("2025-03-30")),
    (pd.Timestamp("2026-02-18"), pd.Timestamp("2026-03-19"), pd.Timestamp("2026-03-20")),
]

# base_units = typical baseline units/day across the chain; price = SAR/unit.
CATEGORIES = {
    "Dates & Ramadan Foods": dict(base=420, price=38, group="grocery", elasticity=1.1,
        phase=dict(pre_ramadan=2.25, ramadan_early=1.95, ramadan_mid=1.60, ramadan_last10=1.75, eid=0.70)),
    "Beverages": dict(base=980, price=14, group="grocery", elasticity=1.3,
        phase=dict(pre_ramadan=1.85, ramadan_early=1.70, ramadan_mid=1.50, ramadan_last10=1.55, eid=0.90, summer=1.25)),
    "Sweets & Chocolate": dict(base=360, price=46, group="grocery", elasticity=1.5,
        phase=dict(pre_ramadan=1.55, ramadan_early=1.40, ramadan_mid=1.35, ramadan_last10=1.95, eid=2.20)),
    "Home & Kitchen": dict(base=210, price=165, group="discretionary", elasticity=1.6,
        phase=dict(pre_ramadan=1.65, ramadan_early=1.30, ramadan_mid=1.15, ramadan_last10=1.40, eid=1.10, white_friday=1.55)),
    "Electronics": dict(base=95, price=640, group="discretionary", elasticity=2.1,
        phase=dict(pre_ramadan=0.95, ramadan_early=0.85, ramadan_mid=0.85, ramadan_last10=1.15, eid=1.30,
                   white_friday=2.65, back_to_school=1.35, national_day=1.40)),
    "Fashion": dict(base=300, price=145, group="discretionary", elasticity=1.9,
        phase=dict(pre_ramadan=1.10, ramadan_early=0.90, ramadan_mid=0.95, ramadan_last10=2.05, eid=1.80,
                   white_friday=1.90, national_day=1.30)),
    "Beauty & Personal Care": dict(base=340, price=72, group="discretionary", elasticity=1.7,
        phase=dict(pre_ramadan=1.25, ramadan_early=1.00, ramadan_mid=1.05, ramadan_last10=1.70, eid=1.50,
                   white_friday=1.85)),
    "Toys & Gifts": dict(base=150, price=95, group="discretionary", elasticity=1.8,
        phase=dict(pre_ramadan=1.05, ramadan_early=0.95, ramadan_mid=1.00, ramadan_last10=1.95, eid=2.45,
                   white_friday=1.40)),
}


def white_friday(year: int) -> pd.Timestamp:
    """Last Friday of November."""
    d = pd.Timestamp(year=year, month=11, day=30)
    return d - pd.Timedelta(days=(d.day_of_week - 4) % 7)  # Monday=0 ... Friday=4


def calendar(date: pd.Timestamp):
    """Return (phase, ramadan_flag, eid_flag, days_to_ramadan).

    days_to_ramadan: >0 days until Ramadan starts; 0 on day 1 of Ramadan,
    then negative (-1, -2, ...) as Ramadan progresses; after Eid it counts
    down to the next Ramadan again.
    """
    for start, end, eid in RAMADAN_WINDOWS:
        if start <= date <= end:
            day = (date - start).days
            if day >= 20:
                phase = "ramadan_last10"
            elif day < 10:
                phase = "ramadan_early"
            else:
                phase = "ramadan_mid"
            return phase, 1, 0, -day
        if eid <= date <= eid + pd.Timedelta(days=2):
            return "eid", 0, 1, (start - date).days if date < start else -((date - start).days)
        if 1 <= (start - date).days <= 14:
            return "pre_ramadan", 0, 0, (start - date).days
    # Outside Ramadan/Eid/pre-Ramadan: other named seasons, else baseline.
    future = [s for s, _, _ in RAMADAN_WINDOWS if s > date]
    days_to = (future[0] - date).days if future else 354
    wf = white_friday(date.year)
    if abs((date - wf).days) <= 3:
        return "white_friday", 0, 0, days_to
    if date.month == 9 and abs(date.day - 23) <= 2:
        return "national_day", 0, 0, days_to
    if (date.month == 8 and date.day >= 18) or (date.month == 9 and date.day <= 5):
        return "back_to_school", 0, 0, days_to
    if date.month in (6, 7, 8):
        return "summer", 0, 0, days_to
    return "baseline", 0, 0, days_to


def dow_multiplier(group: str, dow: int) -> float:
    # Saudi weekend is Friday-Saturday (dow: Mon=0 ... Fri=4, Sat=5, Sun=6).
    if group == "grocery":
        return {3: 1.16, 4: 1.12, 5: 1.06, 6: 0.95}.get(dow, 1.0)  # Thu/Fri stock-up
    return {3: 1.10, 4: 1.26, 5: 1.20, 6: 0.94}.get(dow, 1.0)      # weekend mall traffic


rows = []
dates = pd.date_range(START, END, freq="D")
# Category-month random effect (local campaigns, weather, competitor moves).
month_effect = {
    (cat, y, m): float(np.exp(rng.normal(0, 0.05)))
    for cat in CATEGORIES for y in (2023, 2024, 2025) for m in range(1, 13)
}

for date in dates:
    phase, ramadan_flag, eid_flag, days_to = calendar(date)
    years_in = (date - START).days / 365.25
    trend = 1.06 ** years_in                      # ~6% annual demand growth
    price_inflation = 1.03 ** years_in
    payday = 1.0
    if date.day >= 26:                            # salary window, month-end
        payday = 1.07
    for cat, cfg in CATEGORIES.items():
        mult = cfg["phase"].get(phase, 1.0)
        # Pre-Ramadan stock-up ramps up as Ramadan approaches.
        if phase == "pre_ramadan":
            ramp = 0.75 + 0.25 * (15 - days_to) / 14
            mult = 1 + (mult - 1) * ramp
        # Promotions: more likely/deeper in peak seasons.
        promo_p = {"white_friday": 0.85, "national_day": 0.6, "pre_ramadan": 0.45,
                   "ramadan_last10": 0.5, "eid": 0.4}.get(phase, 0.18)
        promotion = int(rng.random() < promo_p)
        discount = float(rng.uniform(0.05, 0.40)) if promotion else 0.0
        if phase == "white_friday" and promotion:
            discount = float(rng.uniform(0.20, 0.50))
        promo_effect = 1 + cfg["elasticity"] * discount

        demand = (
            cfg["base"] * trend * mult
            * dow_multiplier(cfg["group"], date.day_of_week)
            * (payday if cfg["group"] == "discretionary" else 1 + (payday - 1) * 0.5)
            * promo_effect
            * month_effect[(cat, date.year, date.month)]
            * float(np.exp(rng.normal(0, 0.12)))
        )
        # Stockouts censor observed sales, mostly when demand surges.
        stockout_p = float(np.clip(0.02 + 0.11 * max(0.0, mult - 1.3), 0.01, 0.30))
        stockout = int(rng.random() < stockout_p)
        units = demand * (rng.uniform(0.55, 0.85) if stockout else 1.0)
        units = max(1, int(round(units)))

        avg_price = cfg["price"] * price_inflation * (1 - 0.7 * discount) * float(np.exp(rng.normal(0, 0.03)))
        online_share = float(np.clip(
            rng.normal(0.24 + (0.10 if ramadan_flag else 0) + (0.06 if phase == "white_friday" else 0), 0.04),
            0.05, 0.65))
        rows.append(dict(
            date=date, category=cat, phase=phase,
            ramadan_flag=ramadan_flag, eid_flag=eid_flag, days_to_ramadan=int(days_to),
            units_sold=units, avg_price_sar=round(avg_price, 2),
            revenue_sar=round(units * avg_price, 2),
            promotion_flag=promotion, discount_pct=round(discount, 3),
            online_share_pct=round(online_share, 3), stockout_flag=stockout,
        ))

df = pd.DataFrame(rows).sort_values(["date", "category"]).reset_index(drop=True)
clean_rows = len(df)

# --- Documented messy data (cleaning is the analysis script's job) ----------
messy = df.copy()
dupes = messy.sample(28, random_state=SEED)
messy = pd.concat([messy, dupes], ignore_index=True)

idx = messy.sample(35, random_state=SEED + 1).index
messy.loc[idx, "units_sold"] = np.nan
idx = messy.sample(25, random_state=SEED + 2).index
messy.loc[idx, "revenue_sar"] = np.nan
idx = messy.sample(40, random_state=SEED + 3).index
messy.loc[idx, "discount_pct"] = np.nan
idx = messy.sample(9, random_state=SEED + 4).index
messy.loc[idx, "avg_price_sar"] = (messy.loc[idx, "avg_price_sar"] * 10).round(2)  # typed extra zero
idx = messy.sample(3, random_state=SEED + 5).index
messy.loc[idx, "units_sold"] = -messy.loc[idx, "units_sold"].abs()               # sign errors

messy = messy.sample(frac=1, random_state=SEED).reset_index(drop=True)
out = DATA_DIR / "daily_sales_simulated.csv"
messy.to_csv(out, index=False)
print(f"Wrote {out.name}: {len(messy):,} raw rows ({clean_rows:,} clean category-days, "
      f"{df['date'].min().date()} to {df['date'].max().date()}, {df['category'].nunique()} categories)")
print("Messy data injected: 28 duplicates, 35 missing units, 25 missing revenue, "
      "40 missing discount, 9 price x10 outliers, 3 negative units.")
print("SIMULATED data — no real retailer is represented.")
