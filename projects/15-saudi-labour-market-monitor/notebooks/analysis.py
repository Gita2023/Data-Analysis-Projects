"""Project 15 analysis: Saudi labour market monitor (FULLY REAL DATA).

Every number comes from data/published_labour_market.csv, transcribed from
GASTAT Labor Market Statistics Table 1 (see data/generate_data.py). No
simulated layer. Outputs: reports/results.json, reports/figures/*.svg,
dashboard DATA injection.
Run: python notebooks/analysis.py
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

ROOT = Path(__file__).resolve().parents[1]
DATA, REPORTS, FIG = ROOT / "data", ROOT / "reports", ROOT / "reports" / "figures"
FIG.mkdir(parents=True, exist_ok=True)
NAVY, TEAL, SKY, AMBER, RED = "#0f2a43", "#0d9488", "#0284c7", "#d97706", "#dc2626"
plt.rcParams.update({
    "figure.facecolor": "white", "axes.facecolor": "white",
    "axes.edgecolor": "#cbd5e1", "axes.labelcolor": NAVY,
    "xtick.color": "#334155", "ytick.color": "#334155",
    "text.color": NAVY, "font.family": "DejaVu Sans", "font.size": 10,
    "axes.spines.top": False, "axes.spines.right": False,
})

df = pd.read_csv(DATA / "published_labour_market.csv", dtype={"press_only": str})
assert set(df.source_type) <= {"primary", "secondary"}
assert set(df.press_only) <= {"true", "false"}
assert not ((df.press_only == "true") & (df.source_type == "primary")).any()
assert df.source_url.str.startswith("http").all()
quarters = sorted(df.quarter.unique())
assert len(df) == len(quarters) * 27, "expected 3 measures x 3 populations x 3 sexes per quarter"

def series(measure, population, sex="total"):
    s = df[(df.measure == measure) & (df.population == population) & (df.sex == sex)]
    return s.set_index("quarter").loc[quarters, "value_pct"]

saudi_u = series("unemployment_rate", "saudi")
saudi_p = series("participation_rate", "saudi")
saudi_e = series("employment_ratio", "saudi")
total_u = series("unemployment_rate", "total")
nonsaudi_u = series("unemployment_rate", "non_saudi")
saudi_u_f = series("unemployment_rate", "saudi", "female")
saudi_u_m = series("unemployment_rate", "saudi", "male")
saudi_p_f = series("participation_rate", "saudi", "female")
saudi_p_m = series("participation_rate", "saudi", "male")

# --- identity check: employment ratio = participation x (1 - unemployment) ---
piv = df.pivot_table(index=["quarter", "population", "sex"], columns="measure",
                     values="value_pct")
identity_err = (piv.employment_ratio
                - piv.participation_rate * (1 - piv.unemployment_rate / 100)).abs()

# --- decomposition of Saudi employment-ratio change, first -> last quarter ---
p0, p1 = saudi_p.iloc[0], saudi_p.iloc[-1]
u0, u1 = saudi_u.iloc[0] / 100, saudi_u.iloc[-1] / 100
decomp = {
    "employment_ratio_change_pp": round(float(saudi_e.iloc[-1] - saudi_e.iloc[0]), 2),
    "participation_effect_pp": round(float((p1 - p0) * (1 - u0)), 2),
    "unemployment_effect_pp": round(float(-p1 * (u1 - u0)), 2),
}

# --- trend, correlation, seasonality ---
t = np.arange(len(quarters))
slope, intercept, r, pval, _ = stats.linregress(t, saudi_u)
slope_p, _, r_p, pval_p, _ = stats.linregress(t, saudi_p)
corr_levels = stats.pearsonr(saudi_p, saudi_u)
corr_diffs = stats.pearsonr(saudi_p.diff().dropna(), saudi_u.diff().dropna())
q_of_year = pd.Series([int(q[-1]) for q in quarters])
seasonal = saudi_u.groupby(q_of_year.values).mean()

# --- forecast check: hold out last 2 quarters, trend vs naive vs seasonal naive ---
y = saudi_u.values.astype(float)
train, test = y[:-2], y[-2:]
sl, ic, *_ = stats.linregress(np.arange(len(train)), train)
pred_trend = ic + sl * np.arange(len(train), len(y))
pred_naive = np.repeat(train[-1], 2)
pred_seasonal = y[-6:-4]  # same quarters a year earlier
def mae(pred): return round(float(np.mean(np.abs(np.array(pred) - test))), 3)
forecast_eval = {
    "holdout_quarters": quarters[-2:],
    "actual": [float(v) for v in test],
    "trend_mae_pp": mae(pred_trend),
    "naive_mae_pp": mae(pred_naive),
    "seasonal_naive_mae_pp": mae(pred_seasonal),
}
next_trend = float(intercept + slope * len(quarters))
next_seasonal = float(y[-4])

kpis = {
    "quarters": quarters,
    "rows": int(len(df)),
    "primary_rows": int((df.source_type == "primary").sum()),
    "secondary_rows": int((df.source_type == "secondary").sum()),
    "press_only_rows": int((df.press_only == "true").sum()),
    "saudi_unemployment_first": float(saudi_u.iloc[0]),
    "saudi_unemployment_last": float(saudi_u.iloc[-1]),
    "saudi_unemployment_min": float(saudi_u.min()),
    "saudi_unemployment_min_quarter": quarters[int(saudi_u.argmin())],
    "saudi_unemployment_max": float(saudi_u.max()),
    "saudi_unemployment_max_quarter": quarters[int(saudi_u.argmax())],
    "total_unemployment_last": float(total_u.iloc[-1]),
    "nonsaudi_unemployment_last": float(nonsaudi_u.iloc[-1]),
    "saudi_participation_first": float(saudi_p.iloc[0]),
    "saudi_participation_last": float(saudi_p.iloc[-1]),
    "saudi_participation_peak": float(saudi_p.max()),
    "saudi_participation_peak_quarter": quarters[int(saudi_p.argmax())],
    "saudi_employment_first": float(saudi_e.iloc[0]),
    "saudi_employment_last": float(saudi_e.iloc[-1]),
    "saudi_female_unemployment_first": float(saudi_u_f.iloc[0]),
    "saudi_female_unemployment_last": float(saudi_u_f.iloc[-1]),
    "saudi_male_unemployment_last": float(saudi_u_m.iloc[-1]),
    "gender_unemployment_gap_last_pp": round(float(saudi_u_f.iloc[-1] - saudi_u_m.iloc[-1]), 2),
    "gender_participation_gap_last_pp": round(float(saudi_p_m.iloc[-1] - saudi_p_f.iloc[-1]), 2),
    "identity_max_abs_error_pp": round(float(identity_err.max()), 3),
    "identity_mean_abs_error_pp": round(float(identity_err.mean()), 3),
    "decomposition_saudi_employment": decomp,
    "saudi_unemployment_trend_pp_per_quarter": round(float(slope), 3),
    "saudi_unemployment_trend_p": round(float(pval), 3),
    "saudi_participation_trend_pp_per_quarter": round(float(slope_p), 3),
    "saudi_participation_trend_p": round(float(pval_p), 3),
    "corr_participation_unemployment_levels": round(float(corr_levels[0]), 3),
    "corr_participation_unemployment_diffs": round(float(corr_diffs[0]), 3),
    "seasonal_mean_saudi_unemployment_by_quarter": {
        f"Q{int(k)}": round(float(v), 2) for k, v in seasonal.items()},
    "forecast_eval": forecast_eval,
    "next_quarter_trend_forecast_saudi_unemployment": round(next_trend, 2),
    "next_quarter_seasonal_naive_saudi_unemployment": round(next_seasonal, 2),
}

def ser(s): return [float(v) for v in s]
results = {
    "published": True,
    "simulated_layer": False,
    "period": f"{quarters[0]} to {quarters[-1]}",
    "kpis": kpis,
    "series": {
        "quarters": quarters,
        "saudi_unemployment": ser(saudi_u),
        "total_unemployment": ser(total_u),
        "nonsaudi_unemployment": ser(nonsaudi_u),
        "saudi_participation": ser(saudi_p),
        "saudi_employment": ser(saudi_e),
        "saudi_female_unemployment": ser(saudi_u_f),
        "saudi_male_unemployment": ser(saudi_u_m),
        "saudi_female_participation": ser(saudi_p_f),
        "saudi_male_participation": ser(saudi_p_m),
    },
    "table": [
        {"quarter": q,
         "saudi_unemployment": float(saudi_u[q]),
         "total_unemployment": float(total_u[q]),
         "saudi_participation": float(saudi_p[q]),
         "saudi_employment": float(saudi_e[q]),
         "saudi_female_unemployment": float(saudi_u_f[q]),
         "saudi_male_unemployment": float(saudi_u_m[q])}
        for q in quarters
    ],
}
REPORTS.mkdir(exist_ok=True)
(REPORTS / "results.json").write_text(json.dumps(results, indent=1), encoding="utf-8")

# --- figures (light style, white background) ---
x = np.arange(len(quarters))
def save(fig, name):
    fig.tight_layout()
    fig.savefig(FIG / name, format="svg", metadata={"Date": None})
    plt.close(fig)

fig, ax = plt.subplots(figsize=(8.5, 4.2))
ax.plot(x, saudi_u, marker="o", color=TEAL, lw=2.2, label="Saudi nationals")
ax.plot(x, total_u, marker="o", color=NAVY, lw=2, label="Total population")
ax.plot(x, nonsaudi_u, marker="o", color=AMBER, lw=2, label="Non-Saudi residents")
ax.set_xticks(x, quarters, rotation=35, ha="right")
ax.set_ylabel("Unemployment rate (%)")
ax.set_title("Unemployment by nationality, GASTAT Labour Force Survey (real, published)")
ax.legend(frameon=False); ax.grid(axis="y", alpha=.25)
save(fig, "unemployment_by_nationality.svg")

fig, ax = plt.subplots(figsize=(8.5, 4.2))
ax.plot(x, saudi_p, marker="o", color=SKY, lw=2.2, label="Saudi participation rate")
ax.plot(x, saudi_e, marker="o", color=TEAL, lw=2.2, label="Saudi employment-to-population ratio")
ax.set_xticks(x, quarters, rotation=35, ha="right")
ax.set_ylabel("% of working-age Saudis (15+)")
ax.set_title("Saudi participation and employment ratio fell from the Q1 2025 peak (real, published)")
ax.legend(frameon=False); ax.grid(axis="y", alpha=.25)
save(fig, "saudi_participation_employment.svg")

fig, ax = plt.subplots(figsize=(8.5, 4.2))
ax.plot(x, saudi_u_f, marker="o", color=RED, lw=2.2, label="Saudi females — unemployment")
ax.plot(x, saudi_u_m, marker="o", color=NAVY, lw=2.2, label="Saudi males — unemployment")
ax.fill_between(x, saudi_u_m, saudi_u_f, color=RED, alpha=.12)
ax.set_xticks(x, quarters, rotation=35, ha="right")
ax.set_ylabel("Unemployment rate (%)")
ax.set_title("Saudi gender unemployment gap narrowed but remains wide (real, published)")
ax.legend(frameon=False); ax.grid(axis="y", alpha=.25)
save(fig, "saudi_gender_gap.svg")

fig, ax = plt.subplots(figsize=(7.5, 4.2))
labels = ["Employment ratio\nchange", "Participation\neffect", "Unemployment\neffect"]
vals = [decomp["employment_ratio_change_pp"], decomp["participation_effect_pp"],
        decomp["unemployment_effect_pp"]]
ax.bar(labels, vals, color=[NAVY, RED, TEAL])
ax.axhline(0, color="#334155", lw=1)
for i, v in enumerate(vals):
    ax.text(i, v + (0.06 if v >= 0 else -0.16), f"{v:+.2f} pp", ha="center", fontsize=10)
ax.set_ylabel("Percentage points, 2024Q2 to 2026Q2")
ax.set_title("Why the Saudi employment ratio fell: participation, not unemployment (real)")
ax.grid(axis="y", alpha=.25)
save(fig, "employment_decomposition.svg")

# --- dashboard injection ---
dash = ROOT / "dashboard" / "index.html"
html = dash.read_text(encoding="utf-8")
html = re.sub(r"/\*DATA_START\*/.*?/\*DATA_END\*/",
              "/*DATA_START*/\nconst DATA = " + json.dumps(results) + ";\n/*DATA_END*/",
              html, flags=re.S)
dash.write_text(html, encoding="utf-8")
print("Wrote reports/results.json, reports/figures/*.svg, dashboard DATA injected.")
print(json.dumps(kpis, indent=1))
