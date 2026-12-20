"""Project 11 analysis: solar panel cleaning optimisation.

Real layer: NASA POWER daily irradiance/temperature/rainfall, four Saudi
sites 2023-2025. Simulated layer: fictional 300 MWp plant operations at
Sakaka driven by that real series (see data/README.md). Every number in
reports/results.json and the dashboard is computed here.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
rng = np.random.default_rng(42)

# Assumptions - must match data/generate_data.py
CAPACITY_MWP, SYSTEM_FACTOR = 300.0, 0.86
TEMP_COEF, CELL_ABOVE_AMBIENT, DEGRADATION = -0.0038, 15.0, 0.005
PRICE = 120.0                 # SAR/MWh illustrative offtake value
CLEAN_COST = 60_000.0         # SAR per full-plant wet clean
WATER_PER_CLEAN = 600.0       # m3 per wet clean
RESIDUAL, CAP = 0.3, 40.0     # soiling % after wet clean / saturation cap
ROBOT_COST, ROBOT_EVERY = 4_500.0, 2   # SAR/pass incl. amortisation, days
SEASON_ORDER = ["Winter", "Dusty spring", "Summer", "Autumn"]

real = pd.read_csv(ROOT / "data/nasa_power_daily_real.csv", parse_dates=["date"])
raw = pd.read_csv(ROOT / "data/plant_daily_operations_simulated.csv", parse_dates=["date"])

# --- Cleaning (logged) ---
log = [f"raw simulated rows {len(raw)}; real NASA rows {len(real)}"]
df = raw.drop_duplicates(subset=["date"]).copy()
log.append(f"duplicate dates dropped {len(raw) - len(df)} -> {len(df)} days")
sak = real[real.site == "Sakaka"].set_index("date")
bad_ghi = df.ghi_kwh_m2_day > 12  # physically impossible daily GHI here: x10 typo
log.append(f"irradiance x10 typos restored from NASA series {int(bad_ghi.sum())}")
df.loc[bad_ghi, "ghi_kwh_m2_day"] = df.loc[bad_ghi, "date"].map(sak.ghi_kwh_m2_day)
miss_t = df.temperature_c.isna()
log.append(f"missing temperature restored from NASA series {int(miss_t.sum())}")
df.loc[miss_t, "temperature_c"] = df.loc[miss_t, "date"].map(sak.temperature_c)
miss_y = df.yield_mwh.isna()
log.append(f"missing yield recomputed clean_potential*(1-soiling) {int(miss_y.sum())}")
df.loc[miss_y, "yield_mwh"] = (df.loc[miss_y, "clean_potential_mwh"]
                               * (1 - df.loc[miss_y, "soiling_loss_pct"] / 100))
bad_cost = df.cleaning_cost_sar < 0
log.append(f"cleaning-cost -1 placeholders set to standard {CLEAN_COST:,.0f} SAR {int(bad_cost.sum())}")
df.loc[bad_cost, "cleaning_cost_sar"] = CLEAN_COST
df = df.sort_values("date").reset_index(drop=True)
df["year"] = df.date.dt.year
print("\n".join(log))
assert len(df) == 1096 and df.yield_mwh.notna().all()

# --- Real site comparison (NASA POWER) ---
def clean_potential(ghi, temp, dates):
    years = (dates - pd.Timestamp("2023-01-01")).dt.days / 365.25
    temp_factor = 1 + TEMP_COEF * np.maximum(0, temp + CELL_ABOVE_AMBIENT - 25)
    return CAPACITY_MWP * ghi * SYSTEM_FACTOR * temp_factor * (1 - DEGRADATION) ** years

sites = []
for site, g in real.groupby("site"):
    pot = clean_potential(g.ghi_kwh_m2_day, g.temperature_c, g.date)
    sites.append(dict(site=site, latitude=float(g.latitude.iloc[0]),
                      longitude=float(g.longitude.iloc[0]),
                      ghi_mean_kwh_m2_day=round(float(g.ghi_kwh_m2_day.mean()), 2),
                      ghi_annual_kwh_m2=round(float(g.ghi_kwh_m2_day.sum() / 3)),
                      temperature_mean_c=round(float(g.temperature_c.mean()), 1),
                      rainfall_mm_year=round(float(g.precipitation_mm_day.sum() / 3)),
                      wind_mean_ms=round(float(g.wind_speed_10m_ms.mean()), 2),
                      humidity_mean_pct=round(float(g.relative_humidity_pct.mean()), 1),
                      modelled_clean_yield_gwh_year=round(float(pot.sum() / 3 / 1000), 1)))
sites.sort(key=lambda s: -s["ghi_annual_kwh_m2"])
print("sites:", sites)

# --- KPIs under the current fixed monthly schedule (simulated ops) ---
def kpi_block(g):
    yrs = len(g) / 365.25
    return dict(yield_mwh_year=round(float(g.yield_mwh.sum() / yrs)),
                clean_potential_mwh_year=round(float(g.clean_potential_mwh.sum() / yrs)),
                soiling_loss_mwh_year=round(float(g.soiling_loss_mwh.sum() / yrs)),
                soiling_loss_pct_of_potential=round(
                    float(g.soiling_loss_mwh.sum() / g.clean_potential_mwh.sum() * 100), 2),
                soiling_loss_sar_year=round(float(g.soiling_loss_mwh.sum() / yrs * PRICE)),
                cleans_year=round(float(g.cleaning_event.sum() / yrs), 1),
                cleaning_cost_sar_year=round(float(g.cleaning_cost_sar.sum() / yrs)),
                water_m3_year=round(float(g.water_used_m3.sum() / yrs)),
                avg_soiling_pct=round(float(g.soiling_loss_pct.mean()), 2),
                dust_events_year=round(float(g.dust_event_flag.sum() / yrs), 1))

kpis = kpi_block(df)
by_year = {int(y): kpi_block(g) for y, g in df.groupby("year")}
monthly = (df.assign(ym=df.date.dt.strftime("%Y-%m"))
           .groupby("ym").agg(yield_mwh=("yield_mwh", "sum"),
                              loss_mwh=("soiling_loss_mwh", "sum"),
                              soiling_pct=("soiling_loss_pct", "mean"),
                              cleans=("cleaning_event", "sum")).round(1))
print("KPIs/yr:", kpis)

# --- Soiling accumulation by season + hypothesis tests ---
season_stats = []
for season in SEASON_ORDER:
    g = df[df.season == season]
    inc = g.soiling_increment_pct_points
    ci = stats.t.interval(0.95, len(inc) - 1, loc=inc.mean(), scale=stats.sem(inc))
    season_stats.append(dict(
        season=season, days=len(g),
        increment_mean_pp_day=round(float(inc.mean()), 3),
        increment_median_pp_day=round(float(inc.median()), 3),
        increment_ci95=[round(float(ci[0]), 3), round(float(ci[1]), 3)],
        dust_event_pct_days=round(float(g.dust_event_flag.mean() * 100), 1),
        mean_dust_jump_pp=round(float(g.loc[g.dust_event_flag == 1,
                                            "dust_jump_pct_points"].mean()), 2),
        ghi_mean=round(float(g.ghi_kwh_m2_day.mean()), 2),
        clean_revenue_sar_day=round(float(g.clean_potential_mwh.mean() * PRICE))))
kw = stats.kruskal(*[df[df.season == s].soiling_increment_pct_points for s in SEASON_ORDER])
a = df[df.season == "Dusty spring"].soiling_increment_pct_points
b = df[df.season == "Winter"].soiling_increment_pct_points
mw = stats.mannwhitneyu(a, b, alternative="greater")
cohen_d = float((a.mean() - b.mean()) / np.sqrt((a.var() + b.var()) / 2))
tests = dict(kruskal_seasons_p=float(kw.pvalue),
             mannwhitney_dusty_vs_winter_p=float(mw.pvalue),
             rank_biserial=round(float(1 - 2 * mw.statistic / (len(a) * len(b))), 3),
             cohen_d_dusty_vs_winter=round(cohen_d, 2),
             dusty_mean_pp_day=round(float(a.mean()), 3),
             winter_mean_pp_day=round(float(b.mean()), 3))
print("season stats:", season_stats)
print("tests:", tests)

# --- Regression: soiling level on days since clean, dust, season (OLS) ---
X = pd.DataFrame({"const": 1.0, "days_since_clean": df.days_since_clean,
                  "cum_dust_events": df.cum_dust_events_since_clean})
for s in SEASON_ORDER[1:]:
    X[f"season_{s}"] = (df.season == s).astype(float)
y = df.soiling_loss_pct.values
Xm = X.values
beta, *_ = np.linalg.lstsq(Xm, y, rcond=None)
resid = y - Xm @ beta
dof = len(y) - Xm.shape[1]
cov = (resid @ resid / dof) * np.linalg.inv(Xm.T @ Xm)
se = np.sqrt(np.diag(cov))
tcrit = stats.t.ppf(0.975, dof)
regression = dict(
    n=len(y), r_squared=round(float(1 - resid.var() / y.var()), 3),
    residual_sd_pp=round(float(resid.std()), 2),
    terms=[dict(term=t, coef=round(float(beta[i]), 3),
                ci95=[round(float(beta[i] - tcrit * se[i]), 3),
                      round(float(beta[i] + tcrit * se[i]), 3)],
                p=float(2 * stats.t.sf(abs(beta[i] / se[i]), dof)))
           for i, t in enumerate(X.columns)])
print("regression:", regression)

# --- Cleaning-schedule simulator over the same weather/dust sequence ---
def simulate(interval=None, seasonal_intervals=None, robotic=False,
             price=PRICE, clean_cost=CLEAN_COST, water_per_clean=WATER_PER_CLEAN,
             dust_mult=1.0):
    """interval=None + no seasonal/robotic = rain-only (no cleaning)."""
    soiling, since, cleans, passes = RESIDUAL, 0, 0, 0
    yield_mwh = loss_mwh = water = cost = soil_sum = 0.0
    for r in df.itertuples():
        if robotic and since >= ROBOT_EVERY:
            soiling = max(0.8, 0.15 * soiling)
            since = 0; passes += 1; cost += ROBOT_COST
        elif interval is not None or seasonal_intervals:
            limit = seasonal_intervals[r.season] if seasonal_intervals else interval
            if since >= limit:
                soiling = RESIDUAL; since = 0; cleans += 1
                water += water_per_clean; cost += clean_cost
        if r.precipitation_mm_day >= 5:
            soiling *= 0.30
        elif r.precipitation_mm_day >= 2:
            soiling *= 0.60
        loss = r.clean_potential_mwh * soiling / 100
        loss_mwh += loss; yield_mwh += r.clean_potential_mwh - loss
        soil_sum += soiling
        soiling = min(CAP, soiling + r.soiling_increment_pct_points * dust_mult)
        since += 1
    yrs = len(df) / 365.25
    return dict(yield_mwh_year=round(yield_mwh / yrs),
                soiling_loss_mwh_year=round(loss_mwh / yrs),
                soiling_loss_sar_year=round(loss_mwh / yrs * price),
                cleans_year=round((cleans + passes) / yrs, 1),
                cleaning_cost_sar_year=round(cost / yrs),
                water_m3_year=round(water / yrs),
                avg_soiling_pct=round(soil_sum / len(df), 2),
                total_cost_sar_year=round((cost + loss_mwh * price) / yrs))

# Fixed-interval total-cost curve (cleaning cost + value of lost energy)
curve = [dict(interval_days=t, **{k: simulate(interval=t)[k] for k in
          ["total_cost_sar_year", "cleaning_cost_sar_year",
           "soiling_loss_sar_year", "water_m3_year", "yield_mwh_year"]})
         for t in range(3, 91)]
best_fixed = min(curve, key=lambda c: c["total_cost_sar_year"])
print("best fixed interval:", best_fixed)

# Seasonal optimum (analytic): cost/day(T) = C/T + revenue*rate*T/2 (+ const)
seasonal_opt = []
for s in season_stats:
    rev, rate = s["clean_revenue_sar_day"], s["increment_mean_pp_day"] / 100
    grid = [(t, CLEAN_COST / t + rev * (RESIDUAL / 100 + rate * t / 2))
            for t in range(3, 91)]
    t_best, c_best = min(grid, key=lambda x: x[1])
    seasonal_opt.append(dict(season=s["season"], optimal_interval_days=t_best,
                             cost_sar_day_at_optimum=round(c_best),
                             increment_mean_pp_day=s["increment_mean_pp_day"],
                             clean_revenue_sar_day=rev))
seasonal_intervals = {s["season"]: s["optimal_interval_days"] for s in seasonal_opt}
print("seasonal optima:", seasonal_opt)

# --- Scenarios (labelled assumptions) ---
scenarios = {
    "Fixed monthly (current, 30 days)": simulate(interval=30),
    "Fixed quarterly (90 days)": simulate(interval=90),
    "Optimised seasonal schedule": simulate(seasonal_intervals=seasonal_intervals),
    "Robotic dry cleaning (every 2 days, no water)": simulate(robotic=True),
    "Rain only / no cleaning": simulate(),
}
base = scenarios["Fixed monthly (current, 30 days)"]
for name, sc in scenarios.items():
    sc["net_benefit_vs_monthly_sar_year"] = (
        base["total_cost_sar_year"] - sc["total_cost_sar_year"])
    dy = sc["yield_mwh_year"] - base["yield_mwh_year"]
    dw = (sc["water_m3_year"] - base["water_m3_year"]) * 1000  # litres
    sc["litres_per_extra_mwh_vs_monthly"] = round(dw / dy) if dy > 0 else None
print("scenarios:", json.dumps(scenarios, indent=1))

# Water constraint: what a desert water cap allows
water_cap = 10_000  # m3/year illustrative cap
water_block = dict(
    cap_m3_year=water_cap, max_wet_cleans_year=round(water_cap / WATER_PER_CLEAN, 1),
    monthly_water_m3_year=base["water_m3_year"],
    optimised_water_m3_year=scenarios["Optimised seasonal schedule"]["water_m3_year"],
    robotic_water_m3_year=0,
    optimised_litres_per_extra_mwh=scenarios["Optimised seasonal schedule"]
        ["litres_per_extra_mwh_vs_monthly"])

# --- Sensitivity: optimum interval + total cost under changed assumptions ---
def best_under(**kw):
    grid = [(t, simulate(interval=t, **kw)["total_cost_sar_year"]) for t in range(3, 91, 1)]
    t, c = min(grid, key=lambda x: x[1])
    return dict(optimal_interval_days=t, total_cost_sar_year=c)

sensitivity = {
    "Electricity price 60 SAR/MWh": best_under(price=60),
    "Electricity price 120 SAR/MWh (base)": best_under(price=120),
    "Electricity price 200 SAR/MWh": best_under(price=200),
    "Electricity price 300 SAR/MWh": best_under(price=300),
    "Cleaning cost 30,000 SAR/clean": best_under(clean_cost=30_000),
    "Cleaning cost 90,000 SAR/clean": best_under(clean_cost=90_000),
    "Delivered water 0 SAR/m3 (clean 51,000 SAR)": best_under(clean_cost=51_000),
    "Delivered water 40 SAR/m3 (clean 75,000 SAR)": best_under(clean_cost=75_000),
    "Dust/soiling rate x0.5": best_under(dust_mult=0.5),
    "Dust/soiling rate x1.5": best_under(dust_mult=1.5),
}
print("sensitivity:", sensitivity)

results = dict(
    plant=dict(capacity_mwp=CAPACITY_MWP, site="Sakaka coordinates (fictional plant)",
               price_sar_mwh=PRICE, clean_cost_sar=CLEAN_COST,
               water_m3_per_clean=WATER_PER_CLEAN, period="2023-01-01 to 2025-12-31",
               retrieved=str(real.retrieved.iloc[0])),
    cleaning_log=log, sites=sites, kpis_monthly_schedule=kpis,
    kpis_by_year=by_year,
    monthly=monthly.reset_index().to_dict("records"),
    season_stats=season_stats, tests=tests, regression=regression,
    cost_curve=curve, best_fixed_interval=best_fixed,
    seasonal_optima=seasonal_opt, scenarios=scenarios,
    water_constraint=water_block, sensitivity=sensitivity)
(ROOT / "reports/results.json").write_text(json.dumps(results, indent=1))

# --- SVG figures (hand-rolled, no external assets) ---
def bars(path, title, labels, values, color="#b45309", unit=""):
    W, H = 760, 380
    mx = max(max(values) * 1.18, 1); bw = (W - 120) / len(values)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="sans-serif">',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>'
         f'<text x="30" y="32" font-size="16" font-weight="bold">{title}</text>']
    for i, (l, v) in enumerate(zip(labels, values)):
        h = (H - 110) * v / mx; x = 60 + i * bw
        s.append(f'<rect x="{x:.0f}" y="{H-70-h:.0f}" width="{bw*0.62:.0f}" height="{h:.0f}" fill="{color}"/>')
        s.append(f'<text x="{x+bw*0.31:.0f}" y="{H-78-h:.0f}" font-size="12" text-anchor="middle">{v:,.2f}{unit}</text>')
        s.append(f'<text x="{x+bw*0.31:.0f}" y="{H-48}" font-size="11" text-anchor="middle">{l}</text>')
    s.append("</svg>"); Path(path).write_text("\n".join(s))

def line(path, title, xs, ys, xlabel, ylabel, color="#0f766e", mark_x=None):
    W, H, L, B, T = 760, 380, 80, 60, 50
    x0, x1, y0, y1 = min(xs), max(xs), min(ys) * 0.97, max(ys) * 1.02
    px = lambda x: L + (W - L - 30) * (x - x0) / (x1 - x0)
    py = lambda y: H - B - (H - B - T) * (y - y0) / (y1 - y0)
    pts = " ".join(f"{px(x):.0f},{py(y):.0f}" for x, y in zip(xs, ys))
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="sans-serif">',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>'
         f'<text x="30" y="32" font-size="16" font-weight="bold">{title}</text>',
         f'<line x1="{L}" y1="{H-B}" x2="{W-30}" y2="{H-B}" stroke="#94a3b8"/>',
         f'<line x1="{L}" y1="{T}" x2="{L}" y2="{H-B}" stroke="#94a3b8"/>',
         f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2.5"/>',
         f'<text x="{W//2}" y="{H-18}" font-size="12" text-anchor="middle">{xlabel}</text>',
         f'<text x="18" y="{H//2}" font-size="12" transform="rotate(-90 18 {H//2})" text-anchor="middle">{ylabel}</text>',
         f'<text x="{L}" y="{H-B+18}" font-size="11">{x0}</text>',
         f'<text x="{W-60}" y="{H-B+18}" font-size="11">{x1}</text>',
         f'<text x="{L-8}" y="{py(y1)+4:.0f}" font-size="11" text-anchor="end">{y1:,.0f}</text>',
         f'<text x="{L-8}" y="{py(y0)+4:.0f}" font-size="11" text-anchor="end">{y0:,.0f}</text>']
    if mark_x is not None:
        my = ys[xs.index(mark_x)]
        s.append(f'<circle cx="{px(mark_x):.0f}" cy="{py(my):.0f}" r="5" fill="#dc2626"/>'
                 f'<text x="{px(mark_x)+10:.0f}" y="{py(my)-8:.0f}" font-size="12">optimum {mark_x} days</text>')
    s.append("</svg>"); Path(path).write_text("\n".join(s))

fig = ROOT / "reports/figures"
bars(fig / "site_ghi.svg", "Annual solar resource by site, NASA POWER 2023-2025 (real)",
     [s["site"] for s in sites], [s["ghi_annual_kwh_m2"] for s in sites],
     color="#d97706", unit=" kWh/m2")
bars(fig / "soiling_rate_by_season.svg", "Soiling accumulation by season, pp/day (simulated)",
     [s["season"] for s in season_stats],
     [s["increment_mean_pp_day"] for s in season_stats])
line(fig / "cost_curve.svg", "Total cost vs fixed cleaning interval (simulated plant)",
     [c["interval_days"] for c in curve],
     [c["total_cost_sar_year"] for c in curve],
     "cleaning interval, days", "SAR/year (cleaning + lost energy)",
     mark_x=best_fixed["interval_days"])
line(fig / "monthly_yield_loss.svg", "Monthly yield, MWh (simulated plant, monthly cleaning)",
     list(range(len(monthly))), monthly.yield_mwh.tolist(),
     "month index from Jan 2023", "MWh/month", color="#1d4ed8")
sc_names = ["Monthly", "Quarterly", "Optimised seasonal", "Robotic dry", "Rain only"]
bars(fig / "scenario_net_benefit.svg",
     "Net benefit vs fixed monthly, SAR/year (simulated scenarios)",
     sc_names, [v["net_benefit_vs_monthly_sar_year"] for v in scenarios.values()],
     color="#0f766e")

# --- Dashboard injection ---
dash = ROOT / "dashboard/index.html"
if dash.exists():
    html = dash.read_text()
    start = html.index("const DATA = ") + len("const DATA = ")
    end = html.index(";\n", start)
    dash.write_text(html[:start] + json.dumps(results) + html[end:])
print(json.dumps(dict(kpis=kpis, best_fixed=best_fixed,
                      seasonal_optima=seasonal_opt,
                      scenarios={k: v["net_benefit_vs_monthly_sar_year"]
                                 for k, v in scenarios.items()}), indent=1))
