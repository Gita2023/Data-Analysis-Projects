"""A-to-Z analysis: water non-revenue-water (NRW) hotspots (SIMULATED data).

Operations question: which district metered areas (DMAs) lose the most water,
why, and where should leak crews, pressure management and meter replacement
go first? Every number is computed from the simulated CSVs in ../data.
Savings are labelled scenarios with stated unit-cost assumptions.
"""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["svg.hashsalt"] = "ormita-analytics-lab"
from scipy import stats
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
plt.rcParams.update(
    {
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "text.color": "#0f2a43",
        "axes.labelcolor": "#0f2a43",
        "xtick.color": "#475569",
        "ytick.color": "#475569",
        "axes.edgecolor": "#274b6d",
        "savefig.facecolor": "white",
        "font.size": 10,
    }
)
TEAL, BLUE, AMBER, RED = "#2dd4bf", "#38bdf8", "#fbbf24", "#f87171"
FIG = ROOT / "reports/figures"
FIG.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(7)

# Stated scenario unit values (assumptions, not tariffs or quoted prices).
REAL_LOSS_VALUE_SAR_M3 = 3.2      # avoided production + pumping + treatment
APPARENT_LOSS_VALUE_SAR_M3 = 2.0  # recovered billed revenue per m3

dma = pd.read_csv(ROOT / "data/dma_attributes_simulated.csv")
raw = pd.read_csv(ROOT / "data/dma_monthly_simulated.csv")
log = [f"Raw DMA-month rows {len(raw)}, DMAs {len(dma)}"]

# ---------- cleaning (logged) ----------
m = raw.drop_duplicates().copy()
log.append(f"After de-duplication: {len(m)}")
components = ["billed_authorised_m3", "unbilled_authorised_m3",
              "apparent_losses_m3", "real_losses_m3"]
# x10 system-input typos: input far exceeds the sum of known components.
known = m[components].sum(axis=1)
typo = m.billed_authorised_m3.notna() & (m.system_input_m3 > 3 * known)
m.loc[typo, "system_input_m3"] /= 10
log.append(f"Fixed {int(typo.sum())} system-input x10 typos (balance check)")
# Missing billed volume rebuilt from the water balance.
miss_billed = m.billed_authorised_m3.isna()
m.loc[miss_billed, "billed_authorised_m3"] = (
    m.loc[miss_billed, "system_input_m3"]
    - m.loc[miss_billed, ["unbilled_authorised_m3", "apparent_losses_m3", "real_losses_m3"]].sum(axis=1)
)
log.append(f"Rebuilt {int(miss_billed.sum())} missing billed volumes from the water balance")
# Negative burst placeholders -> missing -> DMA median.
neg = m.burst_count < 0
m.loc[neg, "burst_count"] = np.nan
log.append(f"Set {int(neg.sum())} negative burst placeholders to missing")
for col in ["mean_pressure_bar", "customer_complaints", "burst_count"]:
    miss = m[col].isna()
    m[col] = m.groupby("dma_id")[col].transform(lambda s: s.fillna(s.median()))
    log.append(f"Imputed {int(miss.sum())} missing {col} with DMA median")
m["burst_count"] = m.burst_count.round().astype(int)
m["customer_complaints"] = m.customer_complaints.round().astype(int)
# Recompute NRW from components; verify the balance closes.
m["nrw_m3"] = m.system_input_m3 - m.billed_authorised_m3
m["nrw_pct"] = 100 * m.nrw_m3 / m.system_input_m3
residual = (m.system_input_m3 - m[components].sum(axis=1)).abs()
log.append(f"Water-balance max residual after cleaning: {residual.max():.2f} m3")
assert residual.max() < 1.0, "water balance does not close"
m = m.merge(dma, on=["dma_id", "city"], suffixes=("", "_dma"))
print("\n".join(log))

YEARS = m.month.nunique() / 12.0
DAYS = 365.25 * YEARS

# ---------- water balance & KPIs ----------
tot = {c: float(m[c].sum()) for c in ["system_input_m3"] + components}
nrw_total = tot["system_input_m3"] - tot["billed_authorised_m3"]
water_balance = [
    dict(component="Billed authorised", m3_per_year=tot["billed_authorised_m3"] / YEARS,
         pct_of_input=100 * tot["billed_authorised_m3"] / tot["system_input_m3"]),
    dict(component="Unbilled authorised", m3_per_year=tot["unbilled_authorised_m3"] / YEARS,
         pct_of_input=100 * tot["unbilled_authorised_m3"] / tot["system_input_m3"]),
    dict(component="Apparent losses", m3_per_year=tot["apparent_losses_m3"] / YEARS,
         pct_of_input=100 * tot["apparent_losses_m3"] / tot["system_input_m3"]),
    dict(component="Real losses", m3_per_year=tot["real_losses_m3"] / YEARS,
         pct_of_input=100 * tot["real_losses_m3"] / tot["system_input_m3"]),
]

# DMA-level aggregate (the unit crews are dispatched to).
dma_agg = m.groupby(["dma_id", "city"], as_index=False).agg(
    system_input_m3=("system_input_m3", "sum"),
    billed_m3=("billed_authorised_m3", "sum"),
    apparent_m3=("apparent_losses_m3", "sum"),
    real_m3=("real_losses_m3", "sum"),
    bursts=("burst_count", "sum"),
    complaints=("customer_complaints", "sum"),
    mean_night_flow_lps=("minimum_night_flow_lps", "mean"),
    mean_pressure_bar=("mean_pressure_bar", "mean"),
    mean_repair_hours=("mean_repair_response_hours", "mean"),
).merge(dma, on=["dma_id", "city"])
dma_agg["nrw_pct"] = 100 * (dma_agg.system_input_m3 - dma_agg.billed_m3) / dma_agg.system_input_m3
dma_agg["real_m3_per_year"] = dma_agg.real_m3 / YEARS
dma_agg["real_litres_per_conn_day"] = dma_agg.real_m3 * 1000 / (dma_agg.connections * DAYS)
dma_agg["real_m3_per_km_day"] = dma_agg.real_m3 / (dma_agg.network_km * DAYS)
dma_agg["nrw_litres_per_conn_day"] = (dma_agg.system_input_m3 - dma_agg.billed_m3) * 1000 / (dma_agg.connections * DAYS)
dma_agg["night_flow_litres_per_conn_hour"] = dma_agg.mean_night_flow_lps * 3600 / dma_agg.connections
dma_agg["bursts_per_km_year"] = dma_agg.bursts / (dma_agg.network_km * YEARS)
dma_agg = dma_agg.sort_values("real_m3_per_year", ascending=False).reset_index(drop=True)
dma_agg["cum_real_share_pct"] = 100 * dma_agg.real_m3_per_year.cumsum() / dma_agg.real_m3_per_year.sum()

def bootstrap_nrw_ci(frame, reps=2000):
    """Bootstrap NRW% resampling DMAs (cluster unit), volume-weighted."""
    inp = frame.system_input_m3.values
    billed = frame.billed_m3.values
    idx = rng.integers(0, len(frame), size=(reps, len(frame)))
    vals = 100 * (inp[idx].sum(axis=1) - billed[idx].sum(axis=1)) / inp[idx].sum(axis=1)
    return [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))]

nrw_pct = 100 * nrw_total / tot["system_input_m3"]
kpis = dict(
    dma_count=int(len(dma_agg)),
    connections=int(dma_agg.connections.sum()),
    network_km=float(dma_agg.network_km.sum()),
    system_input_m3_per_year=tot["system_input_m3"] / YEARS,
    nrw_pct=float(nrw_pct),
    nrw_pct_ci95=bootstrap_nrw_ci(dma_agg),
    nrw_m3_per_year=nrw_total / YEARS,
    real_losses_m3_per_year=tot["real_losses_m3"] / YEARS,
    real_losses_pct_input=100 * tot["real_losses_m3"] / tot["system_input_m3"],
    apparent_losses_m3_per_year=tot["apparent_losses_m3"] / YEARS,
    apparent_losses_pct_input=100 * tot["apparent_losses_m3"] / tot["system_input_m3"],
    unbilled_pct_input=100 * tot["unbilled_authorised_m3"] / tot["system_input_m3"],
    loss_value_sar_per_year=float(
        tot["real_losses_m3"] / YEARS * REAL_LOSS_VALUE_SAR_M3
        + tot["apparent_losses_m3"] / YEARS * APPARENT_LOSS_VALUE_SAR_M3
    ),
    top10_real_loss_share_pct=float(dma_agg.head(10).real_m3_per_year.sum() / dma_agg.real_m3_per_year.sum() * 100),
    top20_real_loss_share_pct=float(dma_agg.head(20).real_m3_per_year.sum() / dma_agg.real_m3_per_year.sum() * 100),
    bursts_per_year=float(m.burst_count.sum() / YEARS),
    bursts_per_km_year=float(m.burst_count.sum() / YEARS / dma_agg.network_km.sum()),
    median_dma_nrw_pct=float(dma_agg.nrw_pct.median()),
    median_real_litres_per_conn_day=float(dma_agg.real_litres_per_conn_day.median()),
)

city_table = []
for city, g in dma_agg.groupby("city"):
    city_table.append(dict(
        city=city, dmas=int(len(g)), connections=int(g.connections.sum()),
        nrw_pct=float(100 * (g.system_input_m3.sum() - g.billed_m3.sum()) / g.system_input_m3.sum()),
        nrw_pct_ci95=bootstrap_nrw_ci(g),
        real_litres_per_conn_day=float(g.real_m3.sum() * 1000 / (g.connections.sum() * DAYS)),
        real_m3_per_year=float(g.real_m3_per_year.sum()),
        median_pipe_age=float(g.mean_pipe_age_years.median()),
        corrosive_share_pct=float(100 * g.corrosive_soil_flag.mean()),
    ))
city_table.sort(key=lambda d: -d["nrw_pct"])
worst, best_city = city_table[0], city_table[-1]
city_takeaway = (
    f"{worst['city']} runs hottest at {worst['nrw_pct']:.1f}% NRW vs {best_city['city']} "
    f"{best_city['nrw_pct']:.1f}% — consistent with its older pipes (median "
    f"{worst['median_pipe_age']:.0f} years) and {worst['corrosive_share_pct']:.0f}% of DMAs on "
    f"corrosive soil. City averages still hide the DMA hotspots below."
)

pareto_top15 = dma_agg.head(15)[["dma_id", "city", "real_m3_per_year", "cum_real_share_pct"]].to_dict("records")

# ---------- statistics ----------
def spearman(x, y):
    r = stats.spearmanr(x, y)
    return dict(rho=float(r.statistic), p=float(r.pvalue))

def rank_biserial(u, n1, n2):
    return float(1 - 2 * u / (n1 * n2))

old = dma_agg[dma_agg.mean_pipe_age_years >= 25].real_litres_per_conn_day
new = dma_agg[dma_agg.mean_pipe_age_years < 15].real_litres_per_conn_day
mw = stats.mannwhitneyu(old, new, alternative="two-sided")
kw_city = stats.kruskal(*[g.real_litres_per_conn_day for _, g in dma_agg.groupby("city")])
kw_mat = stats.kruskal(*[g.real_litres_per_conn_day for _, g in dma_agg.groupby("dominant_pipe_material")])
# Chi-square: burst occurrence in a DMA-month vs corrosive soil.
burst_tab = pd.crosstab(m.corrosive_soil_flag, m.burst_count > 0)
chi2, chi_p, _, _ = stats.chi2_contingency(burst_tab)
cramers_v = float(np.sqrt(chi2 / burst_tab.values.sum()))
statistics = dict(
    spearman_age_leakage=spearman(dma_agg.mean_pipe_age_years, dma_agg.real_litres_per_conn_day),
    spearman_pressure_leakage=spearman(dma_agg.mean_pressure_bar, dma_agg.real_litres_per_conn_day),
    spearman_nightflow_leakage=spearman(dma_agg.night_flow_litres_per_conn_hour, dma_agg.real_litres_per_conn_day),
    spearman_meterage_apparent=spearman(
        dma_agg.mean_meter_age_years, dma_agg.apparent_m3 / dma_agg.billed_m3),
    old_vs_new=dict(
        old_dmas=int(len(old)), new_dmas=int(len(new)),
        old_median=float(old.median()), new_median=float(new.median()),
        p=float(mw.pvalue), rank_biserial=rank_biserial(mw.statistic, len(old), len(new)),
    ),
    kruskal_city=dict(h=float(kw_city.statistic), p=float(kw_city.pvalue),
                      median_by_city={c: float(g.real_litres_per_conn_day.median())
                                      for c, g in dma_agg.groupby("city")}),
    kruskal_material=dict(h=float(kw_mat.statistic), p=float(kw_mat.pvalue),
                          median_by_material={c: float(g.real_litres_per_conn_day.median())
                                              for c, g in dma_agg.groupby("dominant_pipe_material")}),
    chi2_burst_soil=dict(
        chi2=float(chi2), p=float(chi_p), cramers_v=cramers_v,
        burst_month_rate_corrosive=float(burst_tab.loc[1, True] / burst_tab.loc[1].sum()),
        burst_month_rate_other=float(burst_tab.loc[0, True] / burst_tab.loc[0].sum()),
    ),
)

# ---------- driver model + anomaly priority queue ----------
features_num = ["mean_pipe_age_years", "mean_pressure_bar", "connections_per_km",
                "mean_elevation_m", "corrosive_soil_flag"]
X = pd.get_dummies(dma_agg[features_num + ["dominant_pipe_material"]],
                   columns=["dominant_pipe_material"], drop_first=True, dtype=float)
y = dma_agg.real_litres_per_conn_day.values
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)
scaler = StandardScaler().fit(X_train)
model = LinearRegression().fit(scaler.transform(X_train), y_train)
pred_test = model.predict(scaler.transform(X_test))
test_r2 = float(r2_score(y_test, pred_test))
test_mae = float(mean_absolute_error(y_test, pred_test))
baseline_mae = float(mean_absolute_error(y_test, np.full_like(y_test, y_train.mean(), dtype=float)))

# Refit on all DMAs for the priority queue; excess = actual - predicted.
scaler_all = StandardScaler().fit(X)
model_all = LinearRegression().fit(scaler_all.transform(X), y)
dma_agg["predicted_real_litres_per_conn_day"] = model_all.predict(scaler_all.transform(X))
dma_agg["excess_litres_per_conn_day"] = (
    dma_agg.real_litres_per_conn_day - dma_agg.predicted_real_litres_per_conn_day)
dma_agg["excess_real_m3_per_year"] = np.clip(
    dma_agg.excess_litres_per_conn_day, 0, None) * dma_agg.connections * 365.25 / 1000
resid_sd = float(dma_agg.excess_litres_per_conn_day.std())
dma_agg["anomaly_z"] = dma_agg.excess_litres_per_conn_day / resid_sd

nice_names = {
    "mean_pipe_age_years": "Pipe age", "mean_pressure_bar": "Pressure",
    "connections_per_km": "Connection density", "mean_elevation_m": "Elevation",
    "corrosive_soil_flag": "Corrosive soil",
}
effects = []
for name, coef in zip(X.columns, model_all.coef_):
    label = nice_names.get(name, name.replace("dominant_pipe_material_", "Material: "))
    effects.append(dict(feature=label, effect=float(coef)))
effects.sort(key=lambda d: -abs(d["effect"]))

def first_action(row):
    if row.mean_pressure_bar >= 5.2:
        return "Pressure check + acoustic survey"
    if row.mean_pipe_age_years >= 30 and row.dominant_pipe_material in ("Cast iron", "Asbestos cement"):
        return "Acoustic survey; plan mains renewal"
    if row.corrosive_soil_flag:
        return "Acoustic survey; check service connections"
    return "Night-flow step test + acoustic survey"

priority = dma_agg.sort_values("excess_real_m3_per_year", ascending=False).head(12).copy()
priority["first_action"] = priority.apply(first_action, axis=1)
priority_queue = priority[[
    "dma_id", "city", "connections", "nrw_pct", "real_litres_per_conn_day",
    "predicted_real_litres_per_conn_day", "excess_real_m3_per_year", "anomaly_z",
    "mean_pipe_age_years", "dominant_pipe_material", "mean_pressure_bar",
    "corrosive_soil_flag", "first_action",
]].round(2).to_dict("records")

driver_model = dict(
    target="Real losses, litres/connection/day (DMA level)",
    features=list(X.columns), test_r2=test_r2, test_mae=test_mae,
    baseline_mae=baseline_mae, standardised_effects=effects,
    anomaly_flag_count=int((dma_agg.anomaly_z > 1.5).sum()),
)

# ---------- intervention scenarios (labelled assumptions) ----------
# 1) Pressure management: -0.5 bar in DMAs averaging above 4.5 bar.
hot = dma_agg[dma_agg.mean_pressure_bar > 4.5]
pressure_saved = float((hot.real_m3_per_year
                        * (1 - ((hot.mean_pressure_bar - 0.5) / hot.mean_pressure_bar) ** 1.15)).sum())
pressure_capex = len(hot) * 180_000
pressure_opex = 300_000
# 2) Active leakage control: survey + repair in top-20 real-loss DMAs, -18% there.
top20 = dma_agg.head(20)
alc_saved = float(top20.real_m3_per_year.sum() * 0.18)
alc_cost = len(top20) * 420_000  # survey, pinpointing, excavation, repair per DMA-year
# 3) Meter replacement: DMAs with oldest meters (top quartile by apparent rate).
dma_agg["apparent_rate"] = dma_agg.apparent_m3 / dma_agg.billed_m3
meter_target = dma_agg.nlargest(21, "apparent_rate")
meter_recovered = float(meter_target.apparent_m3.sum() / YEARS * 0.45)
meter_capex = int(meter_target.connections.sum()) * 320
meter_opex = 250_000

def scenario(name, m3, value_per_m3, capex, annual_cost, cost_note, assumption):
    value = m3 * value_per_m3
    net = value - annual_cost
    return dict(
        scenario=name, m3_per_year=float(m3), value_sar_per_year=float(value),
        capex_sar=float(capex), annual_cost_sar=float(annual_cost),
        cost_per_m3_saved_sar=float((capex / 10 + annual_cost) / m3) if m3 else None,
        payback_years=float(capex / net) if (net > 0 and capex > 0) else None,
        cost_assumption=cost_note, assumption=assumption,
    )

scenarios = [
    scenario(
        f"Active leakage control in top-20 DMAs (-18% real losses there)",
        alc_saved, REAL_LOSS_VALUE_SAR_M3, 0, alc_cost,
        "SAR 420k per DMA-year survey + repair (assumption)",
        "Acoustic survey, pinpointing and repair; effectiveness decays without repeat survey"),
    scenario(
        f"Pressure management: -0.5 bar in {len(hot)} DMAs above 4.5 bar",
        pressure_saved, REAL_LOSS_VALUE_SAR_M3, pressure_capex, pressure_opex,
        "SAR 180k per DMA valves/controllers + SAR 300k/yr O&M (assumption)",
        "Leakage exponent 1.15; minimum service pressure protected"),
    scenario(
        f"Meter replacement in 21 highest apparent-loss DMAs (-45% apparent losses there)",
        meter_recovered, APPARENT_LOSS_VALUE_SAR_M3, meter_capex, meter_opex,
        "SAR 320 per meter installed + SAR 250k/yr reading/billing QA (assumption)",
        "Recovered volume becomes billed; value at SAR 2.0/m3 recovered revenue"),
]
scenarios.sort(key=lambda s: -s["value_sar_per_year"])
scenario_takeaway = (
    f"Unit values are assumptions: real losses at SAR {REAL_LOSS_VALUE_SAR_M3}/m3 avoided "
    f"production/pumping cost, apparent losses at SAR {APPARENT_LOSS_VALUE_SAR_M3}/m3 recovered "
    "revenue. Leakage control pays fastest because losses are concentrated; meter replacement "
    "is a revenue and data-quality play with a longer payback. Sequence, then re-measure night flow."
)

results = dict(
    simulated=True,
    period=f"{m.month.min()} to {m.month.max()}",
    cities=sorted(dma_agg.city.unique().tolist()),
    dma_months_clean=int(len(m)),
    cleaning_log=log,
    kpis=kpis,
    water_balance=water_balance,
    city_table=city_table,
    city_takeaway=city_takeaway,
    pareto_top15=[{k: (float(v) if isinstance(v, (int, float, np.floating)) else v)
                   for k, v in r.items()} for r in pareto_top15],
    statistics=statistics,
    driver_model=driver_model,
    priority_queue=priority_queue,
    scenarios=scenarios,
    scenario_takeaway=scenario_takeaway,
    unit_value_assumptions=dict(real_loss_sar_m3=REAL_LOSS_VALUE_SAR_M3,
                                apparent_loss_sar_m3=APPARENT_LOSS_VALUE_SAR_M3),
)
(ROOT / "reports/results.json").write_text(json.dumps(results, indent=1))

# ---------- figures (SVG) ----------
def save(fig, name):
    fig.tight_layout()
    fig.savefig(FIG / name, format="svg", metadata={"Date": None})
    plt.close(fig)

fig, ax = plt.subplots(figsize=(7, 4.2))
ax.bar([d["component"] for d in water_balance],
       [d["pct_of_input"] for d in water_balance], color=[TEAL, BLUE, AMBER, RED])
ax.set_ylabel("% of system input")
ax.set_title("Water balance (simulated, annual average)")
for i, d in enumerate(water_balance):
    ax.text(i, d["pct_of_input"] + 0.7, f"{d['pct_of_input']:.1f}%", ha="center")
save(fig, "water_balance.svg")

top15 = dma_agg.head(15)
fig, ax = plt.subplots(figsize=(7.5, 4.2))
ax.bar(top15.dma_id, top15.real_m3_per_year / 1e6, color=RED)
ax2 = ax.twinx()
ax2.plot(top15.dma_id, top15.cum_real_share_pct, color=AMBER, marker="o", linewidth=2)
ax2.set_ylabel("Cumulative share of real losses (%)")
ax.set_ylabel("Real losses (million m3/year)")
ax.set_title("Real-loss Pareto by DMA (simulated)")
plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
save(fig, "dma_pareto.svg")

fig, ax = plt.subplots(figsize=(6.5, 4.2))
cities = [c["city"] for c in city_table]
vals = [c["nrw_pct"] for c in city_table]
errs = [[v - c["nrw_pct_ci95"][0] for v, c in zip(vals, city_table)],
        [c["nrw_pct_ci95"][1] - v for v, c in zip(vals, city_table)]]
ax.bar(cities, vals, yerr=errs, capsize=6, color=[RED, AMBER, TEAL][:len(cities)])
ax.set_ylabel("NRW (% of system input)")
ax.set_title("NRW by city with bootstrap 95% CI (simulated)")
save(fig, "nrw_by_city.svg")

fig, ax = plt.subplots(figsize=(7, 4.4))
eff = effects[::-1]
ax.barh([d["feature"] for d in eff], [d["effect"] for d in eff],
        color=[RED if d["effect"] >= 0 else TEAL for d in eff])
ax.axvline(0, color="#475569", linewidth=1)
ax.set_xlabel("Effect on real losses (L/connection/day per +1 SD)")
ax.set_title("Leakage driver model — standardised effects (simulated)")
save(fig, "driver_effects.svg")

fig, ax = plt.subplots(figsize=(7.5, 4.2))
labels = ["Leakage control\n(top-20 DMAs)", "Pressure\nmanagement", "Meter\nreplacement"]
by_key = {s["scenario"].split(":")[0].split(" in ")[0]: s for s in scenarios}
ordered = [next(s for s in scenarios if s["scenario"].startswith("Active")),
           next(s for s in scenarios if s["scenario"].startswith("Pressure")),
           next(s for s in scenarios if s["scenario"].startswith("Meter"))]
ax.bar(labels, [s["value_sar_per_year"] / 1e6 for s in ordered], color=[TEAL, BLUE, AMBER])
ax.set_ylabel("Scenario value (SAR million/year)")
ax.set_title("Intervention scenario value at stated unit costs (simulated)")
for i, s in enumerate(ordered):
    ax.text(i, s["value_sar_per_year"] / 1e6 + 0.4,
            f"{s['m3_per_year']/1e6:.1f}M m3/yr", ha="center")
save(fig, "scenario_value.svg")

# ---------- dashboard injection ----------
dash = ROOT / "dashboard/index.html"
html = dash.read_text()
payload = "/*DATA_START*/\nconst DATA = " + json.dumps(results) + ";\n/*DATA_END*/"
html = re.sub(r"/\*DATA_START\*/.*?/\*DATA_END\*/", lambda _: payload, html, flags=re.S)
dash.write_text(html)

print(f"\nNRW {nrw_pct:.1f}% of input | real losses {tot['real_losses_m3']/YEARS/1e6:.1f}M m3/yr "
      f"| apparent {tot['apparent_losses_m3']/YEARS/1e6:.1f}M m3/yr")
print(f"Top-10 DMA share of real losses: {kpis['top10_real_loss_share_pct']:.1f}% | "
      f"top-20: {kpis['top20_real_loss_share_pct']:.1f}%")
print(f"Driver model held-out R2 {test_r2:.2f}, MAE {test_mae:.0f} vs baseline {baseline_mae:.0f} L/conn/day")
for s in scenarios:
    print(f"Scenario: {s['scenario']} -> {s['m3_per_year']/1e6:.2f}M m3/yr, "
          f"SAR {s['value_sar_per_year']/1e6:.1f}M/yr, payback {s['payback_years']}")
print("Wrote reports/results.json, 5 SVG figures, injected dashboard data.")
