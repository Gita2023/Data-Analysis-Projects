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

# --- statistics block (existing published/real rows only; no causal claim) ---
# Deterministic: bootstrap seed 42, 10,000 resamples. Small samples are
# reported with their n and wide/undefined intervals rather than dressed up.
from scipy import stats as _stats

def _r(v, nd=4):
    if v is None:
        return None
    v = float(v)
    if not np.isfinite(v):
        return None
    if nd == 6 and 0 < abs(v) < 1e-6:  # keep tiny p-values, never print p=0
        return float(f"{v:.2e}")
    return round(v, nd)

def _describe(values, unit):
    a = np.asarray(values, dtype=float)
    return {"n": int(len(a)), "unit": unit, "mean": _r(a.mean()),
            "median": _r(np.median(a)),
            "sd": _r(a.std(ddof=1)) if len(a) > 1 else None,
            "min": _r(a.min()), "q1": _r(np.percentile(a, 25)),
            "q3": _r(np.percentile(a, 75)), "max": _r(a.max()),
            "range": _r(a.max() - a.min()),
            "cv_pct": _r(a.std(ddof=1) / a.mean() * 100) if len(a) > 1 and abs(a.mean()) > 1e-6 else None,
            "first": _r(a[0]), "last": _r(a[-1]),
            "change_first_to_last": _r(a[-1] - a[0])}

def _ols(values, x_label, y_unit):
    y = np.asarray(values, dtype=float); x = np.arange(len(y), dtype=float)
    fit = _stats.linregress(x, y)
    if len(y) > 2 and np.isfinite(fit.stderr):
        crit = float(_stats.t.ppf(0.975, len(y) - 2))
        ci = [_r(fit.slope - crit * fit.stderr), _r(fit.slope + crit * fit.stderr)]
    else:
        ci = [None, None]
    return {"n": int(len(y)), "x": x_label, "y_unit": y_unit,
            "slope_per_step": _r(fit.slope), "intercept": _r(fit.intercept),
            "slope_se": _r(fit.stderr), "slope_95_ci": ci,
            "p_value": _r(fit.pvalue, 6), "r_squared": _r(fit.rvalue ** 2),
            "reading": "Descriptive trend over the observed window only; "
                       "not a forecast and not evidence of cause."}

def _rank_trend(values):
    y = np.asarray(values, dtype=float); x = np.arange(len(y), dtype=float)
    rho = _stats.spearmanr(x, y); tau = _stats.kendalltau(x, y)
    s_stat = int(sum(np.sign(y[j] - y[i]) for i in range(len(y))
                     for j in range(i + 1, len(y))))
    return {"n": int(len(y)), "spearman_rho_vs_time": _r(rho.statistic),
            "spearman_p": _r(rho.pvalue, 6),
            "mann_kendall_S": s_stat, "kendall_tau_b": _r(tau.statistic),
            "mann_kendall_p": _r(tau.pvalue, 6),
            "reading": "Rank/monotonic check that does not assume linearity; "
                       "small n means low power, so a large p is not proof of no change."}

def _pair(x_values, y_values, x_name, y_name):
    x = np.asarray(x_values, dtype=float); y = np.asarray(y_values, dtype=float)
    pear = _stats.pearsonr(x, y); spear = _stats.spearmanr(x, y)
    def fisher(r):
        if len(x) <= 3 or not np.isfinite(r) or abs(r) > 0.9999:
            return [None, None]
        z, se = np.arctanh(r), 1 / np.sqrt(len(x) - 3)
        return [_r(np.tanh(z - 1.96 * se)), _r(np.tanh(z + 1.96 * se))]
    return {"n": int(len(x)), "x": x_name, "y": y_name,
            "pearson_r": _r(pear.statistic), "pearson_p": _r(pear.pvalue, 6),
            "pearson_fisher_95_ci": fisher(pear.statistic),
            "spearman_rho": _r(spear.statistic), "spearman_p": _r(spear.pvalue, 6),
            "spearman_fisher_approx_95_ci": fisher(spear.statistic),
            "reading": "Association in the observed aggregate points only; "
                       "shared time trends can inflate it. No causal reading."}

def _bootstrap_mean(values, label, unit, seed=42, resamples=10000):
    a = np.asarray(values, dtype=float)
    rng = np.random.default_rng(seed)
    means = rng.choice(a, size=(resamples, len(a)), replace=True).mean(axis=1)
    return {"label": label, "n": int(len(a)), "unit": unit, "mean": _r(a.mean()),
            "bootstrap_95_ci_percentile": [_r(np.percentile(means, 2.5)),
                                           _r(np.percentile(means, 97.5))],
            "seed": seed, "resamples": resamples,
            "reading": "Resampling the observed points only; it cannot create "
                       "information the published sample does not contain."}

def _wilcoxon(a_values, b_values, a_name, b_name, unit):
    a = np.asarray(a_values, dtype=float); b = np.asarray(b_values, dtype=float)
    diff = a - b
    test = _stats.wilcoxon(a, b) if np.any(diff != 0) else None
    ranks = _stats.rankdata(np.abs(diff[diff != 0]))
    signed = ranks * np.sign(diff[diff != 0])
    rb = float(signed.sum() / ranks.sum()) if len(ranks) else None
    return {"test": "Wilcoxon signed-rank (paired)", "n_pairs": int(len(a)),
            "a": a_name, "b": b_name, "unit": unit,
            "mean_a": _r(a.mean()), "mean_b": _r(b.mean()),
            "mean_difference_a_minus_b": _r(diff.mean()),
            "median_difference": _r(np.median(diff)),
            "statistic": _r(test.statistic) if test else None,
            "p_value": _r(test.pvalue, 6) if test else None,
            "effect_size_cohen_dz": _r(diff.mean() / diff.std(ddof=1)) if len(diff) > 1 and diff.std(ddof=1) else None,
            "effect_size_matched_rank_biserial": _r(rb),
            "reading": "Paired comparison across the observed periods/items; "
                       "effect size is reported because p alone hides magnitude at small n."}

def _cagr(first, last, years):
    return _r(((last / first) ** (1 / years) - 1) * 100) if first > 0 and last > 0 and years else None


_gap = (saudi_u_f - saudi_u_m).values.astype(float)
statistics = {
 "basis": "9 published quarters. Every inferential number carries that n; participation and employment-ratio slopes exclude zero while unemployment does not, and even it is descriptive, not causal.",
 "descriptive": {
   "saudi_unemployment_pct": _describe(saudi_u, "%"),
   "saudi_participation_pct": _describe(saudi_p, "%"),
   "saudi_employment_ratio_pct": _describe(saudi_e, "%"),
   "saudi_gender_unemployment_gap_pp": _describe(_gap, "pp, female minus male")},
 "ols_trend": {
   "saudi_unemployment": _ols(saudi_u, "quarter step, 2024Q2-2026Q2", "pp per quarter"),
   "saudi_participation": _ols(saudi_p, "quarter step, 2024Q2-2026Q2", "pp per quarter"),
   "saudi_employment_ratio": _ols(saudi_e, "quarter step, 2024Q2-2026Q2", "pp per quarter")},
 "rank_trend": {"saudi_unemployment": _rank_trend(saudi_u),
                "saudi_participation": _rank_trend(saudi_p)},
 "pair_correlation": {
   "participation_vs_unemployment_levels": _pair(saudi_p, saudi_u, "Saudi participation %", "Saudi unemployment %"),
   "participation_vs_unemployment_quarterly_changes": _pair(saudi_p.diff().dropna(), saudi_u.diff().dropna(), "Change in participation, pp", "Change in unemployment, pp")},
 "group_test": _wilcoxon(saudi_u_f, saudi_u_m, "Saudi female unemployment", "Saudi male unemployment", "pp"),
 "bootstrap": {"mean_saudi_unemployment": _bootstrap_mean(saudi_u, "Mean Saudi unemployment, 9 quarters", "%"),
               "mean_gender_gap": _bootstrap_mean(_gap, "Mean female-male unemployment gap, 9 quarters", "pp")},
 "growth_decomposition": {
   "cagr_note": "Rates in percent: CAGR is not meaningful, so change is decomposed in percentage points instead.",
   **decomp,
   "identity_check_max_abs_error_pp": kpis["identity_max_abs_error_pp"],
   "annualised_participation_change_pp": _r((saudi_p.iloc[-1] - saudi_p.iloc[0]) / 2, 3),
   "reading": "Employment ratio = participation x (1 - unemployment). The participation fall more than explains the employment-ratio fall; lower unemployment offset only part of it. Arithmetic, not causation."},
 "interpretation": [
   "Participation fell on a clear descriptive trend; unemployment's slope CI includes zero, so 'unemployment is trending down' overstates 9 quarters.",
   "Participation-unemployment correlation is weak and sign-flips between levels and changes, with a Fisher CI spanning zero: no mechanical link is claimed.",
   "Female unemployment exceeded male in every quarter (paired effect very large); the gap narrowed but remains the widest structural fact in the table."],
}

method_stages = [
 {"stage": 1, "name": "Frame the decision", "detail": 'Is Saudi labour-market progress real if unemployment falls while fewer Saudis participate or work?'},
 {"stage": 2, "name": "Audit every row", "detail": '243 rows = 9 quarters x 27 indicator cells; source URL and flags on every row; 2026Q2 secondary-flagged.'},
 {"stage": 3, "name": "Validate and reconcile", "detail": "Schema, source URL and primary/secondary + press-only flags asserted in code; derived figures labelled derived and computed only from published values."},
 {"stage": 4, "name": "Describe before modelling", "detail": 'Unemployment, participation, employment ratio and gender gap summarised; identity employment = participation x (1-unemployment) reconciled (max error in KPIs).'},
 {"stage": 5, "name": "Trend and association", "detail": 'OLS with 95% CI, p and R-squared plus Spearman/Mann-Kendall for each headline rate; participation-unemployment Pearson/Spearman with Fisher CIs in levels and changes.'},
 {"stage": 6, "name": "Group test and bootstrap", "detail": 'Paired Wilcoxon female vs male unemployment across 9 quarters with Cohen dz / rank-biserial effect; seeded bootstrap means.'},
 {"stage": 7, "name": "Decide, then state limits", "detail": 'Report the trio (unemployment, participation, employment ratio) together. Sources and limitations last.'},
]

def ser(s): return [float(v) for v in s]
results = {
    "published": True,
    "simulated_layer": False,
    "period": f"{quarters[0]} to {quarters[-1]}",
    "kpis": kpis,
    "statistics": statistics,
    "method_stages": method_stages,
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
    "sources": (df.groupby(["source", "source_url", "source_type", "press_only"])
                  .size().reset_index(name="rows").to_dict("records")),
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

# 5 NEW: gender unemployment gap by quarter
fig, ax = plt.subplots(figsize=(8.5, 4.2))
ax.bar(x, _gap, color=RED, alpha=.75, width=.6)
ax.plot(x, _gap, color=NAVY, marker="o", lw=2)
for i, v in enumerate(_gap):
    ax.text(i, v + .18, f"{v:.1f}", ha="center", fontsize=9)
ax.set_xticks(x, quarters, rotation=35, ha="right")
ax.set_ylabel("Female minus male unemployment (pp)")
ax.set_title("The Saudi gender unemployment gap narrowed, from 8.8 pp to 4.8 pp\n(female rate above male in all 9 published quarters)")
ax.grid(axis="y", alpha=.25)
save(fig, "gender_gap_trend.svg")


# --- dashboard injection ---
dash = ROOT / "dashboard" / "index.html"
html = dash.read_text(encoding="utf-8")
html = re.sub(r"/\*DATA_START\*/.*?/\*DATA_END\*/",
              "/*DATA_START*/\nconst DATA = " + json.dumps(results) + ";\n/*DATA_END*/",
              html, flags=re.S)
dash.write_text(html, encoding="utf-8")
print("Wrote reports/results.json, reports/figures/*.svg, dashboard DATA injected.")
print(json.dumps(kpis, indent=1))
