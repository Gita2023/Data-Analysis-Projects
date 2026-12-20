"""Generate SIMULATED Saudi last-mile delivery orders (seed 42).

Fictional e-commerce operation, 2025. No real company/customer data.
Causal structure: COD, incomplete address, remote zone, peak periods and
new customers raise failure/late/return risk; distance and attempts drive cost.
Messy data is added deliberately and documented in data/README.md.
"""
import numpy as np
import pandas as pd
from pathlib import Path

rng = np.random.default_rng(42)
N = 12_000
OUT = Path(__file__).parent / "orders_simulated.csv"

cities = ["Riyadh", "Jeddah", "Dammam/Khobar", "Makkah", "Madinah", "Smaller cities"]
city_p = [0.38, 0.22, 0.14, 0.09, 0.07, 0.10]
city = rng.choice(cities, N, p=city_p)

def zone_for(c):
    if c == "Smaller cities":
        return rng.choice(["urban", "suburban", "remote"], p=[0.25, 0.40, 0.35])
    return rng.choice(["urban", "suburban", "remote"], p=[0.58, 0.32, 0.10])
zone = np.array([zone_for(c) for c in city])

start = pd.Timestamp("2025-01-01")
# seasonal volume weights: Ramadan (Mar), White Friday (late Nov), payday bumps
days = pd.date_range(start, periods=365, freq="D")
w = np.ones(365)
for i, d in enumerate(days):
    if pd.Timestamp("2025-03-01") <= d <= pd.Timestamp("2025-03-29"): w[i] *= 1.55  # Ramadan
    if pd.Timestamp("2025-11-24") <= d <= pd.Timestamp("2025-11-30"): w[i] *= 1.9   # White Friday
    if d.day >= 27 or d.day <= 2: w[i] *= 1.18                                     # payday
    if d.weekday() in (4, 5): w[i] *= 1.12                                         # Fri/Sat weekend
order_date = rng.choice(days, N, p=w / w.sum())
order_date = pd.to_datetime(order_date)
peak = np.array([ (pd.Timestamp("2025-03-01") <= d <= pd.Timestamp("2025-03-29")) or
                  (pd.Timestamp("2025-11-24") <= d <= pd.Timestamp("2025-11-30")) or
                  d.day >= 27 or d.day <= 2 for d in order_date])

cats = ["Fashion", "Electronics", "Home & Kitchen", "Beauty", "Grocery", "Toys & Gifts", "Sports"]
category = rng.choice(cats, N, p=[0.26, 0.18, 0.16, 0.14, 0.10, 0.08, 0.08])
cat_value = {"Fashion": 220, "Electronics": 650, "Home & Kitchen": 300, "Beauty": 180,
             "Grocery": 160, "Toys & Gifts": 190, "Sports": 280}
order_value = np.round(rng.lognormal(np.log([cat_value[c] for c in category]), 0.55), 2)
weight_band = rng.choice(["small", "medium", "large/bulky"], N, p=[0.55, 0.32, 0.13])
segment = rng.choice(["new", "repeat"], N, p=[0.42, 0.58])

# payment: COD more likely for new customers, remote zones, smaller cities
cod_p = 0.30 + 0.10*(segment == "new") + 0.10*(zone == "remote") + 0.06*(city == "Smaller cities")
is_cod = rng.random(N) < cod_p
payment = np.where(is_cod, "COD",
                   rng.choice(["mada", "Apple Pay", "Card", "BNPL"], N, p=[0.38, 0.32, 0.18, 0.12]))

address_quality = np.clip(rng.beta(5, 2, N) - 0.12*(zone == "remote") - 0.08*(segment == "new"), 0.05, 1.0)
address_complete = address_quality >= 0.65
distance = np.round(rng.lognormal(np.log(np.where(zone == "urban", 9,
                        np.where(zone == "suburban", 22, 65))), 0.55), 1)
courier = rng.choice(["Courier A", "Courier B", "Courier C", "In-house fleet"], N,
                     p=[0.34, 0.28, 0.20, 0.18])
courier_skill = {"Courier A": 0.10, "Courier B": -0.05, "Courier C": -0.22, "In-house fleet": 0.18}
time_window = rng.choice(["morning", "afternoon", "evening", "any"], N, p=[0.22, 0.28, 0.30, 0.20])

sla_days = np.where(zone == "urban", rng.choice([1, 2], N, p=[0.45, 0.55]),
            np.where(zone == "suburban", rng.choice([2, 3], N, p=[0.6, 0.4]),
                     rng.choice([3, 4, 5], N, p=[0.4, 0.4, 0.2])))

# first-attempt failure risk (logit)
logit = (-2.35 + 0.85*is_cod + 1.7*(1 - address_quality)
         + 0.35*(zone == "suburban") + 0.75*(zone == "remote")
         + 0.45*peak + 0.35*(segment == "new")
         + 0.30*(weight_band == "large/bulky")
         + 0.25*(time_window == "any")
         - np.array([courier_skill[c] for c in courier]))
p_first_fail = 1 / (1 + np.exp(-logit))
first_success = rng.random(N) > p_first_fail

attempts = np.ones(N, dtype=int)
failed = np.zeros(N, dtype=bool)
for i in range(N):
    if first_success[i]:
        continue
    # retry: success chance improves if address/payment issue can be fixed by call
    p_retry = 0.62 - 0.25*(not address_complete[i]) - 0.15*is_cod[i] + 0.10*(segment[i] == "repeat")
    if rng.random() < p_retry:
        attempts[i] = 2
    elif rng.random() < p_retry * 0.75:
        attempts[i] = 3
    else:
        attempts[i] = 3
        failed[i] = True

fail_reasons = ["Customer unavailable", "Wrong/incomplete address", "Refused COD payment",
                "Phone unreachable", "Access/security gate", "Damaged in transit"]
failure_reason = np.array([None]*N, dtype=object)
for i in range(N):
    if not first_success[i]:
        if is_cod[i] and rng.random() < 0.34:
            failure_reason[i] = "Refused COD payment"
        elif not address_complete[i] and rng.random() < 0.55:
            failure_reason[i] = "Wrong/incomplete address"
        else:
            failure_reason[i] = rng.choice(fail_reasons, p=[0.34, 0.14, 0.04, 0.22, 0.18, 0.08])

base_days = np.where(zone == "urban", 1.15, np.where(zone == "suburban", 1.9, 3.4))
delivery_days = np.maximum(1, np.round(base_days + (attempts - 1)*1.05
                             + 0.55*peak + rng.normal(0, 0.55, N))).astype(float)
delivery_days[failed] = np.nan
on_time = (~failed) & (delivery_days <= sla_days)

# returns among delivered
ret_base = {"Fashion": 0.16, "Electronics": 0.06, "Home & Kitchen": 0.07, "Beauty": 0.05,
            "Grocery": 0.02, "Toys & Gifts": 0.08, "Sports": 0.09}
p_return = np.array([ret_base[c] for c in category]) + 0.05*(~on_time & ~failed) + 0.02*is_cod
returned = (~failed) & (rng.random(N) < p_return)
return_reason = np.array([None]*N, dtype=object)
for i in range(N):
    if returned[i]:
        if category[i] == "Fashion" and rng.random() < 0.55:
            return_reason[i] = "Fit/size"
        elif not on_time[i] and rng.random() < 0.4:
            return_reason[i] = "Arrived late"
        else:
            return_reason[i] = rng.choice(["Changed mind", "Wrong item", "Damaged", "Arrived late", "Fit/size"],
                                           p=[0.38, 0.16, 0.18, 0.10, 0.18])
return_cost = np.where(returned, np.round(14 + distance*0.22 + rng.normal(0, 3, N), 2), 0.0)
return_cost = np.maximum(return_cost, 0)

delivery_cost = np.round(11 + distance*0.34 + (attempts - 1)*9.5
                         + np.where(zone == "remote", 14, np.where(zone == "suburban", 5, 0))
                         + np.where(weight_band == "large/bulky", 12, 0)
                         + rng.normal(0, 2.2, N), 2)
delivery_cost = np.maximum(delivery_cost, 6)
delivery_fee = np.where(order_value >= 200, 0.0, np.where(zone == "remote", 35.0, 25.0))

df = pd.DataFrame({
    "order_id": [f"SIM-{i+1:05d}" for i in range(N)],
    "order_date": order_date.strftime("%Y-%m-%d"),
    "city": city, "zone_type": zone, "hub": [c + " hub" for c in city],
    "distance_km": distance, "category": category, "weight_band": weight_band,
    "order_value_sar": order_value, "delivery_fee_sar": delivery_fee,
    "payment_method": payment, "customer_segment": segment,
    "address_quality_score": np.round(address_quality, 3),
    "address_complete": address_complete, "time_window": time_window,
    "courier": courier, "is_peak_period": peak, "sla_days": sla_days,
    "promised_date": (order_date + pd.to_timedelta(sla_days, unit="D")).strftime("%Y-%m-%d"),
    "attempts": attempts, "first_attempt_success": first_success,
    "failure_reason": failure_reason, "delivered": ~failed,
    "delivery_days": delivery_days,
    "delivery_date": [None if failed[i] else (order_date[i] + pd.Timedelta(days=int(delivery_days[i]))).strftime("%Y-%m-%d") for i in range(N)],
    "on_time": on_time, "returned": returned, "return_reason": return_reason,
    "return_cost_sar": return_cost, "delivery_cost_sar": delivery_cost,
})

# --- documented messy data ---
messy = df.sample(40, random_state=1)
df = pd.concat([df, messy], ignore_index=True)                       # duplicates
idx = rng.choice(df.index, 60, replace=False); df.loc[idx, "address_quality_score"] = np.nan
idx = rng.choice(df.index, 35, replace=False); df.loc[idx, "payment_method"] = np.nan
idx = rng.choice(df.index, 25, replace=False); df.loc[idx, "order_value_sar"] = np.nan
idx = rng.choice(df.index, 12, replace=False); df.loc[idx, "distance_km"] = -df.loc[idx, "distance_km"]
df = df.sample(frac=1, random_state=7).reset_index(drop=True)
df.to_csv(OUT, index=False)
print(f"Wrote {OUT.name}: {len(df)} raw rows (incl. 40 duplicates), "
      f"{df['order_date'].min()} to {df['order_date'].max()}")
