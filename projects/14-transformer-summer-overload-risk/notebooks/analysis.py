"""Project 14 analysis: transformer summer overload risk.

Real layers: published_aggregates.csv (Saudi Electricity Company / Saudi
Energy, GASTAT primary sources; FY2025 results and smart-meter statements
via secondary reporting, flagged per row) and nasa_power_daily_real.csv
(NASA POWER daily temperature, Riyadh/Jeddah/Dammam 2023-2025).
Simulated layer: 480 fictional distribution transformers simulated at
daily-peak resolution 2023-2025 (seed 42), stored as asset register,
unit-month, fleet-daily, hourly-shape and event tables.
Question: which transformers overload first as summer peak grows, how
much life does the heat consume, and which intervention buys the most
risk reduction per riyal?
Every number in reports/results.json and the dashboard is computed here.
"""
import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["svg.hashsalt"] = "ormita-analytics-lab"
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import brier_score_loss, mean_absolute_error, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "reports" / "figures"
FIG.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(42)
SUMMER = [6, 7, 8, 9]  # June-September, stated definition
NORMAL_LIFE_HOURS = 180_000

pub = pd.read_csv(ROOT / "data/published_aggregates.csv")
nasa = pd.read_csv(ROOT / "data/nasa_power_daily_real.csv", parse_dates=["date"])
raw = pd.read_csv(ROOT / "data/transformers_simulated.csv")
monthly = pd.read_csv(ROOT / "data/transformer_monthly_simulated.csv")
fleet = pd.read_csv(ROOT / "data/fleet_daily_simulated.csv", parse_dates=["date"])
events = pd.read_csv(ROOT / "data/events_simulated.csv", parse_dates=["event_date"])
shapes = pd.read_csv(ROOT / "data/hourly_shape_simulated.csv")

# --- Cleaning (logged) ---
log = [f"raw register rows {len(raw)}; published aggregate rows {len(pub)}; "
       f"NASA POWER rows {len(nasa)}; unit-month rows {len(monthly)}"]
# Duplicate register rows can carry the x10 rating typo on one copy only:
# resolve each transformer's rating to the minimum across its copies first.
raw["rating_kva"] = raw.groupby("transformer_id")["rating_kva"].transform("min")
reg = raw.drop_duplicates(subset=["transformer_id"]).copy()
log.append(f"duplicate transformer rows dropped {len(raw) - len(reg)} -> {len(reg)}")
reg["city"] = reg["city"].astype("string").str.strip().str.title()
log.append("city variants standardised (case/whitespace)")
big = reg.rating_kva > 1500
reg.loc[big, "rating_kva"] = reg.loc[big, "rating_kva"] / 10
log.append(f"rating x10 typos (>1,500 kVA) divided by 10: {int(big.sum())}")
missing_cool = int(reg.cooling_type.isna().sum())
reg["cooling_type"] = reg.cooling_type.fillna(pd.Series(
    np.where(reg.rating_kva >= 800, "ONAF", "ONAN"), index=reg.index))
log.append(f"missing cooling_type imputed by rating rule (>=800 kVA ONAF): {missing_cool}")
assert reg.transformer_id.is_unique and len(reg) == 480
assert set(monthly.transformer_id) == set(reg.transformer_id)
monthly["month_dt"] = pd.to_datetime(monthly["month"] + "-01")
monthly["year"] = monthly.month_dt.dt.year
monthly["cal_month"] = monthly.month_dt.dt.month
monthly["season"] = np.where(monthly.cal_month.isin(SUMMER), "summer", "rest_of_year")
m = monthly.merge(reg, on="transformer_id", how="left", validate="many_to_one")
# Consistency: stored load factor vs peak kVA / cleaned rating
check = (m.peak_load_kva / m.rating_kva * 100 - m.max_load_factor_pct).abs()
log.append(f"load-factor consistency check max abs diff {check.max():.2f} pp")
failures = events[events.event_type == "failure_outage"].copy()
log.append(f"failure/outage events {len(failures)}; inspection events "
           f"{int((events.event_type == 'inspection').sum())}")
for line in log:
    print("CLEAN:", line)


def r(x, nd=2):
    return round(float(x), nd)


def boot_median_ci(values, n=2000):
    v = np.asarray(values, dtype=float)
    meds = [np.median(rng.choice(v, size=len(v), replace=True)) for _ in range(n)]
    return [r(np.quantile(meds, 0.025), 1), r(np.quantile(meds, 0.975), 1)]


# --- Unit-summer summary ---
def unit_period(df):
    g = df.groupby("transformer_id").agg(
        max_lf=("max_load_factor_pct", "max"),
        mean_daily_peak_lf=("mean_daily_peak_load_factor_pct", "mean"),
        overload_days=("overload_days", "sum"),
        overload_days_110=("overload_days_110", "sum"),
        max_hotspot=("max_hotspot_c", "max"),
        days_hs_110=("days_hotspot_over_110", "sum"),
        ageing_hours=("equivalent_ageing_hours", "sum"))
    return g.join(reg.set_index("transformer_id"))

summer = {y: unit_period(m[(m.year == y) & (m.season == "summer")])
          for y in [2023, 2024, 2025]}
winter25 = unit_period(m[(m.year == 2025) & m.cal_month.isin([12, 1, 2])])
s25 = summer[2025]
year25 = unit_period(m[m.year == 2025])

kpis = dict(
    transformers=int(len(reg)),
    total_rating_mva=r(reg.rating_kva.sum() / 1000, 1),
    median_rating_kva=int(reg.rating_kva.median()),
    median_age_years=r(reg.age_years_2025.median(), 1),
    pct_age_over_20=r((reg.age_years_2025 > 20).mean() * 100, 1),
    pct_inspection_overdue=r(reg.inspection_overdue.mean() * 100, 1),
    customers_connected=int(reg.customers_connected.sum()),
    summer2025_pct_overloaded_ever=r((s25.max_lf > 100).mean() * 100, 1),
    summer2025_pct_over_110=r((s25.max_lf > 110).mean() * 100, 1),
    summer2025_overload_unit_days=int(s25.overload_days.sum()),
    summer2025_median_max_lf=r(s25.max_lf.median(), 1),
    summer2025_median_max_lf_ci95=boot_median_ci(s25.max_lf),
    summer2025_p90_max_lf=r(s25.max_lf.quantile(0.9), 1),
    winter2025_median_max_lf=r(winter25.max_lf.median(), 1),
    summer_pct_overloaded_ever={str(y): r((summer[y].max_lf > 100).mean() * 100, 1)
                                for y in summer},
    failures_2023_2025=int(len(failures)),
    failure_rate_per_100_unit_years=r(len(failures) / (len(reg) * 3) * 100, 2),
    median_outage_minutes=int(failures.outage_minutes.median()),
    customer_minutes_millions=r(
        (failures.outage_minutes * failures.customers_affected).sum() / 1e6, 2),
)

# Fleet peak by city/year (simulated coincident peak, real temperatures)
fleet["year"] = fleet.date.dt.year
fleet_peak = {}
for (city, y), g in fleet.groupby(["city", "year"]):
    fleet_peak.setdefault(city, {})[str(y)] = r(g.fleet_peak_mw.max(), 1)
peak_growth = {c: r((v["2025"] / v["2023"] - 1) * 100, 1)
               for c, v in fleet_peak.items()}
temp_summary = {}
for city, g in nasa.groupby("city"):
    summer_g = g[g.date.dt.month.isin(SUMMER)]
    temp_summary[city] = dict(
        max_tmax_c=r(g.temperature_max_c.max(), 1),
        summer_mean_tmax_c=r(summer_g.temperature_max_c.mean(), 1),
        days_tmax_over_45=int((g.temperature_max_c > 45).sum()),
        days_tmax_over_40=int((g.temperature_max_c > 40).sum()))

# Load-factor distribution (unit summer maximum, 2025)
lf_quantiles = {f"p{int(q*100)}": r(s25.max_lf.quantile(q), 1)
                for q in [0.1, 0.25, 0.5, 0.75, 0.9, 0.95, 0.99]}

def segment_table(df, col):
    out = {}
    for k, g in df.groupby(col):
        out[str(k)] = dict(
            units=int(len(g)), median_max_lf=r(g.max_lf.median(), 1),
            pct_overloaded=r((g.max_lf > 100).mean() * 100, 1),
            overload_days_per_unit=r(g.overload_days.mean(), 2),
            median_ageing_hours=r(g.ageing_hours.median(), 0))
    return out

by_city = segment_table(s25, "city")
by_mix = segment_table(s25, "dominant_mix")
by_cooling = segment_table(s25, "cooling_type")
s25b = s25.copy()
s25b["age_band"] = pd.cut(s25b.age_years_2025, [0, 10, 20, 100],
                          labels=["under_10y", "10_20y", "over_20y"])
by_age = segment_table(s25b, "age_band")

# --- Thermal ageing / loss of life (simplified, stated) ---
ageing = dict(
    formula=("hot-spot = ambient Tmax + rated rise (ONAN 65C / ONAF 57C) x K^1.8; "
             "ageing rate = 2^((hot-spot-98)/6); equivalent ageing hours summed "
             "over peak-duration hours at peak hot-spot and remaining hours at "
             "60% load; loss of life % = equivalent hours / 180,000 h"),
    median_equiv_hours_2025=r(year25.ageing_hours.median(), 0),
    p90_equiv_hours_2025=r(year25.ageing_hours.quantile(0.9), 0),
    median_loss_of_life_pct_2025=r(year25.ageing_hours.median()
                                   / NORMAL_LIFE_HOURS * 100, 3),
    p90_loss_of_life_pct_2025=r(year25.ageing_hours.quantile(0.9)
                                / NORMAL_LIFE_HOURS * 100, 3),
    max_loss_of_life_pct_2025=r(year25.ageing_hours.max()
                                / NORMAL_LIFE_HOURS * 100, 3),
    summer_share_of_ageing_pct=r(s25.ageing_hours.sum()
                                 / year25.ageing_hours.sum() * 100, 1),
    top_decile_share_pct=r(year25.ageing_hours.nlargest(48).sum()
                           / year25.ageing_hours.sum() * 100, 1),
    pct_units_hotspot_over_110_summer=r((s25.max_hotspot > 110).mean() * 100, 1),
    pct_units_hotspot_over_120_summer=r((s25.max_hotspot > 120).mean() * 100, 1),
    median_max_hotspot_summer_c=r(s25.max_hotspot.median(), 1),
)

# --- Temperature-load relationship + forecast (fleet daily) ---
corr = {}
for city, g in fleet.groupby("city"):
    pear = stats.pearsonr(g.temperature_max_c, g.fleet_peak_mw)
    spear = stats.spearmanr(g.temperature_max_c, g.fleet_peak_mw)
    z = np.arctanh(pear.statistic)
    se = 1 / np.sqrt(len(g) - 3)
    corr[city] = dict(
        pearson_r=r(pear.statistic, 3),
        pearson_ci95=[r(np.tanh(z - 1.96 * se), 3), r(np.tanh(z + 1.96 * se), 3)],
        spearman_rho=r(spear.statistic, 3), days=int(len(g)))

fc = fleet.copy()
fc["trend_years"] = (fc.date - pd.Timestamp("2023-01-01")).dt.days / 365.25
fc["heat"] = np.maximum(0, fc.temperature_max_c - 35)
X = pd.get_dummies(fc[["trend_years", "temperature_max_c", "heat",
                       "is_ramadan", "is_weekend", "city"]],
                   columns=["city"], drop_first=True, dtype=float)
y = fc.fleet_peak_mw
train = fc.year <= 2024
model_fc = LinearRegression().fit(X[train], y[train])
pred_test = model_fc.predict(X[~train])
# Seasonal-naive baseline: same city, same calendar date previous year
naive = fc.set_index(["city", "date"]).fleet_peak_mw
naive_pred = np.array([naive.get((c, d - pd.Timedelta(days=365)), np.nan)
                       for c, d in zip(fc.city[~train], fc.date[~train])])
ok = ~np.isnan(naive_pred)
coefs = dict(zip(X.columns, model_fc.coef_))
# 2026 summer scenario: 2025 summer weather +1C, trend +1 year
scen = fc[(fc.year == 2025) & fc.date.dt.month.isin(SUMMER)].copy()
Xs = X.loc[scen.index].copy()
Xs["trend_years"] += 1
Xs["temperature_max_c"] += 1
Xs["heat"] = np.maximum(0, Xs.temperature_max_c - 35)
scen_pred = model_fc.predict(Xs)
forecast = dict(
    design=("OLS fleet daily coincident peak (MW) on trend, Tmax, heat above "
            "35C, Ramadan, weekend, city; train 2023-2024, hold-out 2025"),
    holdout_mae_mw=r(mean_absolute_error(y[~train], pred_test), 2),
    holdout_mape_pct=r(np.mean(np.abs(y[~train] - pred_test) / y[~train]) * 100, 2),
    seasonal_naive_mae_mw=r(mean_absolute_error(y[~train][ok], naive_pred[ok]), 2),
    coef_mw_per_c=r(coefs["temperature_max_c"], 3),
    coef_mw_per_c_above_35=r(coefs["temperature_max_c"] + coefs["heat"], 3),
    coef_trend_mw_per_year=r(coefs["trend_years"], 2),
    coef_ramadan_mw=r(coefs["is_ramadan"], 2),
    coef_weekend_mw=r(coefs["is_weekend"], 2),
    summer2026_scenario=dict(
        assumption="2025 summer daily weather +1C, one more year of trend",
        max_city_peak_mw={c: r(scen_pred[scen.city.to_numpy() == c].max(), 1)
                          for c in ["Riyadh", "Jeddah", "Dammam"]},
        summer2025_actual_max_city_peak_mw={
            c: fleet_peak[c]["2025"] for c in ["Riyadh", "Jeddah", "Dammam"]}),
)

# Monthly series for dashboard chart (fleet peak + temperature, all cities)
monthly_series = (fleet.assign(month=fleet.date.dt.to_period("M").astype(str))
                  .groupby("month").agg(
                      peak_mw=("fleet_peak_mw", lambda s: s.groupby(
                          fleet.loc[s.index, "date"]).sum().max()),
                      mean_tmax=("temperature_max_c", "mean"))
                  .reset_index())
# Simpler coincident total: sum cities per date first
daily_total = fleet.groupby("date").agg(peak_mw=("fleet_peak_mw", "sum"),
                                        mean_tmax=("temperature_max_c", "mean"))
monthly_series = (daily_total.groupby(daily_total.index.to_period("M").astype(str))
                  .agg(peak_mw=("peak_mw", "max"), mean_tmax=("mean_tmax", "mean"))
                  .reset_index().rename(columns={"date": "month"}))
monthly_series["peak_mw"] = monthly_series.peak_mw.round(1)
monthly_series["mean_tmax"] = monthly_series.mean_tmax.round(1)

# --- Hypothesis tests ---
def mw(a, b, note):
    a, b = np.asarray(a, float), np.asarray(b, float)
    u, p = stats.mannwhitneyu(a, b, alternative="two-sided")
    return dict(u=r(u, 0), p=float(p),
                rank_biserial=r(2 * u / (len(a) * len(b)) - 1, 3),
                median_a=r(np.median(a), 2), median_b=r(np.median(b), 2),
                n_a=int(len(a)), n_b=int(len(b)), note=note)

old = s25[s25.age_years_2025 >= 20]
new = s25[s25.age_years_2025 < 10]
fail_by_unit = failures.groupby("transformer_id").size()
s25["failures_3y"] = fail_by_unit.reindex(s25.index).fillna(0)
old_f = s25[s25.age_years_2025 >= 20].failures_3y
new_f = s25[s25.age_years_2025 < 10].failures_3y
mix_groups = [g.overload_days for _, g in s25.groupby("dominant_mix")]
h_kw, p_kw = stats.kruskal(*mix_groups)
eps2 = (h_kw - len(mix_groups) + 1) / (len(s25) - len(mix_groups))
tests = dict(
    old_vs_new_overload_days=mw(old.overload_days, new.overload_days,
                                "summer 2025 overload days, age >=20y vs <10y"),
    old_vs_new_failures=mw(old_f, new_f,
                           "failure/outage events 2023-2025 per unit, age >=20y vs <10y"),
    mix_kruskal=dict(h=r(h_kw, 1), p=float(p_kw), epsilon_squared=r(eps2, 3),
                     note="summer 2025 overload days by dominant customer mix"),
    overdue_vs_not_overload=mw(
        s25[s25.inspection_overdue == 1].overload_days,
        s25[s25.inspection_overdue == 0].overload_days,
        "summer 2025 overload days, inspection overdue vs not"),
)

# --- Overload risk model (features known end-2024, target summer 2025) ---
s24 = summer[2024]
feat = pd.DataFrame(index=reg.transformer_id)
feat["age_years"] = reg.set_index("transformer_id").age_years_2025 - 1
feat["log_rating"] = np.log(reg.set_index("transformer_id").rating_kva)
feat["share_residential"] = reg.set_index("transformer_id").share_residential
feat["months_since_inspection_2024"] = np.clip(
    reg.set_index("transformer_id").months_since_inspection - 12, 0, None)
feat["inspection_overdue_2024"] = (
    feat.months_since_inspection_2024 > 24).astype(int)
feat["summer2024_max_lf"] = s24.max_lf
feat["summer2024_overload_days"] = s24.overload_days
feat["ageing_hours_2024"] = unit_period(m[m.year == 2024]).ageing_hours
feat["onaf"] = (reg.set_index("transformer_id").cooling_type == "ONAF").astype(int)
for col in ["dominant_mix", "city"]:
    d = pd.get_dummies(reg.set_index("transformer_id")[col], prefix=col,
                       drop_first=True, dtype=float)
    feat = feat.join(d)
fail_summer25 = failures[(failures.event_date.dt.year == 2025)
                         & failures.event_date.dt.month.isin(SUMMER)]
failed25 = pd.Series(0, index=s25.index)
failed25.loc[failed25.index.intersection(fail_summer25.transformer_id)] = 1
target = ((s25.overload_days >= 3) | (failed25 == 1)).astype(int).reindex(feat.index)
Xr, yr = feat.astype(float), target
Xtr, Xte, ytr, yte = train_test_split(Xr, yr, test_size=0.25, random_state=42,
                                      stratify=yr)
scaler = StandardScaler().fit(Xtr)
clf = LogisticRegression(max_iter=1000).fit(scaler.transform(Xtr), ytr)
p_test = clf.predict_proba(scaler.transform(Xte))[:, 1]
p_all = pd.Series(clf.predict_proba(scaler.transform(Xr))[:, 1], index=Xr.index).reindex(s25.index).to_numpy()
order = np.argsort(p_test)
quint = np.array_split(order, 5)
risk_model = dict(
    target="overloaded on >=3 days or failure/outage in summer 2025 (simulated)",
    prediction_point="end of 2024; asset/process features and summer-2024 loading only",
    train_n=int(len(Xtr)), test_n=int(len(Xte)),
    prevalence_pct=r(yr.mean() * 100, 1),
    held_out_auc=r(roc_auc_score(yte, p_test), 3),
    brier=r(brier_score_loss(yte, p_test), 3),
    top_quintile_rate_pct=r(yte.to_numpy()[quint[-1]].mean() * 100, 1),
    bottom_quintile_rate_pct=r(yte.to_numpy()[quint[0]].mean() * 100, 1),
    odds_ratios=sorted(
        [dict(feature=f, odds_ratio=r(np.exp(c), 3))
         for f, c in zip(Xr.columns, clf.coef_[0])],
        key=lambda d: -abs(np.log(d["odds_ratio"]))),
    note=("numeric features standardised (OR per 1 SD); categorical OR vs "
          "dropped reference; associations under the simulated process"),
)

# --- Risk ranking (transparent composite) ---
rank = s25.copy()
rank["p_overload"] = p_all
rank["ageing_pctile"] = year25.ageing_hours.rank(pct=True)
rank["customers_pctile"] = rank.customers_connected.rank(pct=True)
rank["risk_score"] = (0.55 * rank.p_overload + 0.25 * rank.ageing_pctile
                      + 0.20 * rank.customers_pctile)
top20 = rank.nlargest(20, "risk_score")
risk_ranking = [dict(
    transformer_id=i, city=u.city, feeder=u.feeder,
    rating_kva=int(u.rating_kva), cooling=u.cooling_type,
    age_years=r(u.age_years_2025, 0), mix=u.dominant_mix,
    summer2025_max_lf=r(u.max_lf, 1), overload_days=int(u.overload_days),
    max_hotspot_c=r(u.max_hotspot, 0), customers=int(u.customers_connected),
    inspection_overdue=bool(u.inspection_overdue),
    p_overload_next_summer=r(u.p_overload, 3), risk_score=r(u.risk_score, 3))
    for i, u in top20.iterrows()]

# --- Intervention scenarios for summer 2026 (labelled assumptions) ---
# Baseline: summer-2025 unit peak load factor scaled by +5.6% (one year of
# load growth plus +1C heat sensitivity, stated approximation).
base_lf = s25.max_lf.to_numpy() * 1.056
rating_arr = s25.rating_kva.to_numpy(dtype=float)
age_arr = s25.age_years_2025.to_numpy()
overdue_arr = s25.inspection_overdue.to_numpy()
od25 = s25.overload_days.to_numpy(dtype=float)

def expected_failures(lf, overdue_factor=1.0, treated_idx=None):
    od_proxy = np.where(lf > 100, np.maximum(od25, 3), od25 * 0.5)
    p = 0.006 * np.exp(0.07 * np.maximum(0, age_arr - 15)) \
        * (1 + od_proxy / 8.0) * np.where(overdue_arr == 1, 1.5, 1.0)
    if treated_idx is not None:
        p = p.copy()
        p[treated_idx] *= overdue_factor
    return float(np.clip(p, 0, 0.25).sum())

def scenario(name, assumption, lf, annual_cost, capex=0,
             treated_idx=None, fail_factor=1.0):
    return dict(
        name=name, assumption=assumption,
        units_overloaded=int((lf > 100).sum()),
        pct_units_overloaded=r((lf > 100).mean() * 100, 1),
        excess_kva=r(np.maximum(0, lf - 100).sum() / 100 * rating_arr.mean(), 0)
        if False else r((np.maximum(0, lf - 100) / 100 * rating_arr).sum(), 0),
        expected_failures=r(expected_failures(lf, fail_factor, treated_idx), 2),
        annual_cost_sar=int(annual_cost), capex_sar=int(capex))

base = scenario("Do nothing (2026 baseline)",
                "Summer-2025 unit peaks +5.6% (growth + 1C heat)", base_lf, 0)
# 1. Load transfer: overloaded units shed up to 12% of rating to neighbours
lf_t = np.where(base_lf > 100, np.maximum(100, base_lf - 12), base_lf)
n_treated = int((base_lf > 100).sum())
transfer = scenario(
    "Load transfer to neighbours",
    "Each overloaded unit transfers up to 12% of rating via feeder ties; "
    "SAR 18,000/unit/year switching and tie work (assumption)",
    lf_t, n_treated * 18_000)
# 2. Uprate top-20 risk units by +40% rating
idx20 = np.array([list(s25.index).index(i) for i in top20.index])
lf_u = base_lf.copy(); lf_u[idx20] /= 1.40
added_kva = rating_arr[idx20].sum() * 0.40
capex_u = added_kva * 420 + 20 * 60_000
uprate = scenario(
    "Uprate / replace top-20 risk units",
    "+40% rating on top-20 risk-ranked units; SAR 420/kVA added + SAR 60k "
    "install per unit, annualised straight-line over 25 years (assumption)",
    lf_u, capex_u / 25, capex=capex_u)
# 3. Demand response: residential-dominant peak shaved 8%
res_mask = (s25.dominant_mix == "residential").to_numpy()
lf_d = np.where(res_mask, base_lf * 0.92, base_lf)
shaved_kw = (rating_arr[res_mask] * base_lf[res_mask] / 100 * 0.08 * 0.95).sum()
dr = scenario(
    "Demand response peak shaving",
    "8% peak shave on residential-dominant units on hot days; "
    "SAR 180/kW-year programme cost (assumption)",
    lf_d, shaved_kw * 180)
# 4. Targeted inspection of top-50 risk units: failure risk -30%, no LF change
idx50 = np.array([list(s25.index).index(i)
                  for i in rank.nlargest(50, "risk_score").index])
insp = scenario(
    "Targeted inspection (top 50)",
    "Inspection + minor remediation on top-50 risk units; SAR 6,500/unit; "
    "assumed 30% failure-risk reduction on treated units, no load change",
    base_lf, 50 * 6_500, treated_idx=idx50, fail_factor=0.70)
# 5. Combined: transfer + uprate + DR
lf_c = np.where(res_mask, base_lf * 0.92, base_lf)
lf_c[idx20] /= 1.40
lf_c = np.where(lf_c > 100, np.maximum(100, lf_c - 12), lf_c)
combined = scenario(
    "Combined programme",
    "Demand response + top-20 uprating + load transfer for remaining "
    "overloaded units; costs summed as above",
    lf_c, dr["annual_cost_sar"] + uprate["annual_cost_sar"]
    + int((lf_c > 100).sum() + n_treated) * 0 + n_treated * 18_000,
    capex=capex_u)
scenarios = [base, transfer, uprate, dr, insp, combined]
for s in scenarios:
    s["overloaded_units_avoided"] = base["units_overloaded"] - s["units_overloaded"]
    s["expected_failures_avoided"] = r(base["expected_failures"]
                                       - s["expected_failures"], 2)
    s["cost_per_overloaded_unit_avoided_sar"] = (
        int(s["annual_cost_sar"] / s["overloaded_units_avoided"])
        if s["overloaded_units_avoided"] > 0 else None)

# Hourly shape summary (peak hour by mix, summer, Ramadan vs not)
shape_summary = {}
for (mix, ram), g in shapes[(shapes.season == "summer")].groupby(
        ["dominant_mix", "is_ramadan"]):
    peak = g.loc[g.load_pct_of_daily_peak.idxmax()]
    shape_summary.setdefault(mix, {})["ramadan" if ram else "normal"] = dict(
        peak_hour=int(peak.hour),
        load_at_15h_pct=r(g[g.hour == 15].load_pct_of_daily_peak.iloc[0], 0),
        load_at_03h_pct=r(g[g.hour == 3].load_pct_of_daily_peak.iloc[0], 0))

# --- Real published block (transcribed values, kept separate) ---
def pub_val(metric, period):
    row = pub[(pub.metric == metric) & (pub.period.astype(str) == str(period))]
    return float(row.value.iloc[0]) if len(row) else None

real = dict(
    rows=int(len(pub)),
    secondary_rows=int(pub.verification.str.contains("secondary").sum()),
    peak=dict(gw_2024=pub_val("Grid peak load", 2024),
              growth_2024_pct=pub_val("Grid peak load growth", 2024),
              gw_2025=pub_val("Peak load", 2025),
              growth_2025_pct=pub_val("Peak load growth", 2025),
              note="2025 via secondary reporting of Saudi Energy press release, flagged"),
    distribution=dict(
        transformers_2024=int(pub_val("Distribution transformers", 2024)),
        transformers_2023=int(pub_val("Distribution transformers", 2023)),
        capacity_mva_2024=int(pub_val("Distribution transformer capacity", 2024)),
        network_circuit_km_2024=int(pub_val("Distribution network length", 2024)),
        customers_m_2024=pub_val("Customers", 2024),
        automation_pct_2024=pub_val("Distribution automation", 2024)),
    smart_meters=dict(
        meters_m=pub_val("Smart meters in service", "2026-12"),
        data_points_bn_per_day=pub_val("Smart meter data exchanged approx", "2026-12"),
        transformers_monitored_approx=int(
            pub_val("Distribution transformers monitored approx", "2026-12")),
        prediction_horizon_months=int(
            pub_val("Overload prediction horizon up to", "2026-12")),
        installed_2023_2025_m=pub_val("Smart meters installed", "2023-2025"),
        note="Arab News reporting of Saudi Energy executive statement, flagged"),
    gastat=dict(
        sent_gwh_2024=int(pub_val("Electrical energy sent to network", 2024)),
        consumption_gwh_2024=int(pub_val("Electricity consumption", 2024)),
        residential_share_pct=pub_val(
            "Residential share of electricity consumption", 2024),
        industrial_share_pct=pub_val(
            "Industrial share of electricity consumption", 2024),
        commercial_share_pct=pub_val(
            "Commercial share of electricity consumption", 2024),
        losses_pct_2024=pub_val("Transmission and distribution losses", 2024),
        residential_gwh_2024=int(pub_val("Residential electricity consumption", 2024)),
        household_kwh_2024=int(pub_val(
            "Average household electricity consumption", 2024))),
)

results = dict(
    project="Transformer Summer Overload Risk",
    data_labelling=("Published aggregates real (flagged per row); NASA POWER "
                    "daily temperature real; transformer fleet simulated, "
                    "480 fictional units, 2023-2025, seed 42"),
    cleaning_log=log,
    real_published=real,
    real_temperature=temp_summary,
    simulated=dict(
        kpis=kpis, fleet_peak_mw=fleet_peak, fleet_peak_growth_2023_2025_pct=peak_growth,
        lf_quantiles_summer2025=lf_quantiles, by_city=by_city, by_mix=by_mix,
        by_cooling=by_cooling, by_age=by_age, ageing=ageing,
        temperature_correlation=corr, forecast=forecast,
        monthly_series=monthly_series.to_dict("records"),
        tests=tests, risk_model=risk_model, risk_ranking_top20=risk_ranking,
        scenarios=scenarios, hourly_shapes=shape_summary,
        risk_score_formula=("0.55 x model P(overload >=3 days next summer) + "
                            "0.25 x 2025 ageing percentile + 0.20 x customers "
                            "percentile"),
    ),
)

# --- Figures (SVG) ---
plt.rcParams.update({"font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False})
fig, ax1 = plt.subplots(figsize=(9, 3.6))
ax1.plot(monthly_series.month, monthly_series.peak_mw, color="#b45309", lw=2)
ax1.set_ylabel("Fleet coincident peak (MW, simulated)")
ax1.tick_params(axis="x", rotation=60, labelsize=8)
ax2 = ax1.twinx()
ax2.plot(monthly_series.month, monthly_series.mean_tmax, color="#1d4ed8", lw=1.5)
ax2.set_ylabel("Mean daily Tmax, 3 cities (C, NASA POWER real)")
ax1.set_title("Monthly fleet peak vs temperature, 2023-2025")
fig.tight_layout(); fig.savefig(FIG / "monthly_peak_temperature.svg", metadata={"Date": None}); plt.close(fig)

fig, ax = plt.subplots(figsize=(7.5, 3.6))
ax.hist(s25.max_lf, bins=np.arange(30, 145, 5), color="#b45309", alpha=0.85,
        label="Summer 2025 unit maximum")
ax.hist(winter25.max_lf, bins=np.arange(30, 145, 5), color="#1d4ed8", alpha=0.6,
        label="Winter 2025 unit maximum")
ax.axvline(100, color="#991b1b", ls="--", label="100% rating")
ax.set_xlabel("Daily-peak load factor (% of rating)")
ax.set_ylabel("Transformers"); ax.legend()
ax.set_title("Load-factor distribution: summer tail crosses rating")
fig.tight_layout(); fig.savefig(FIG / "load_factor_distribution.svg", metadata={"Date": None}); plt.close(fig)

fig, axes = plt.subplots(1, 2, figsize=(9, 3.6), sharey=True)
for ax, table, title in [(axes[0], by_mix, "By dominant customer mix"),
                         (axes[1], by_age, "By age band")]:
    names = list(table)
    ax.bar(names, [table[n]["median_ageing_hours"] for n in names],
           color="#0f766e")
    ax.set_title(title); ax.tick_params(axis="x", rotation=20, labelsize=8)
axes[0].set_ylabel("Median equivalent ageing hours, summer 2025")
fig.suptitle("Thermal ageing consumed in one summer (simplified model)")
fig.tight_layout(); fig.savefig(FIG / "thermal_ageing.svg", metadata={"Date": None}); plt.close(fig)

fig, ax = plt.subplots(figsize=(8.5, 3.8))
sc = scenarios[1:]
ax.barh([s["name"] for s in sc],
        [s["overloaded_units_avoided"] for s in sc], color="#134e4a")
for i, s in enumerate(sc):
    ax.text(s["overloaded_units_avoided"] + 1, i,
            f"SAR {s['annual_cost_sar']/1e6:.2f}m/yr", va="center", fontsize=9)
ax.set_xlabel("Overloaded units avoided vs 2026 baseline (simulated scenario)")
ax.set_title("Intervention scenarios: risk reduction and annual cost")
fig.tight_layout(); fig.savefig(FIG / "scenario_risk_reduction.svg", metadata={"Date": None}); plt.close(fig)

(ROOT / "reports/results.json").write_text(
    json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
dash = ROOT / "dashboard/index.html"
if dash.exists():
    html = dash.read_text(encoding="utf-8")
    html_new = re.sub(r"const DATA = .*?;\n",
                      "const DATA = " + json.dumps(results, ensure_ascii=False) + ";\n",
                      html, count=1, flags=re.S)
    dash.write_text(html_new, encoding="utf-8")

print(f"\nFleet {kpis['transformers']} units, {kpis['total_rating_mva']} MVA; "
      f"summer 2025 overloaded ever {kpis['summer2025_pct_overloaded_ever']}% "
      f"(2023 {kpis['summer_pct_overloaded_ever']['2023']}%), "
      f"median max LF {kpis['summer2025_median_max_lf']}%, "
      f"overload unit-days {kpis['summer2025_overload_unit_days']}")
print(f"Ageing: median loss of life 2025 {ageing['median_loss_of_life_pct_2025']}%, "
      f"p90 {ageing['p90_loss_of_life_pct_2025']}%, summer share "
      f"{ageing['summer_share_of_ageing_pct']}%")
print(f"Forecast hold-out MAE {forecast['holdout_mae_mw']} MW "
      f"(MAPE {forecast['holdout_mape_pct']}%) vs seasonal-naive "
      f"{forecast['seasonal_naive_mae_mw']} MW; +{forecast['coef_mw_per_c_above_35']} "
      f"MW/C above 35C")
print(f"Risk model AUC {risk_model['held_out_auc']}, prevalence "
      f"{risk_model['prevalence_pct']}%, top/bottom quintile "
      f"{risk_model['top_quintile_rate_pct']}% / {risk_model['bottom_quintile_rate_pct']}%")
for s in scenarios:
    print(f"  {s['name']}: overloaded {s['units_overloaded']} "
          f"(avoided {s['overloaded_units_avoided']}), expected failures "
          f"{s['expected_failures']}, SAR {s['annual_cost_sar']:,}/yr")
print("results.json + 4 SVG figures + dashboard data written")
