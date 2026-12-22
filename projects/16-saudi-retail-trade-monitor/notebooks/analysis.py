"""Analysis of published GASTAT wholesale/retail trade YoY indices.

Reads only data/published_retail_trade.csv. Writes reports/results.json,
light-style SVG figures, and injects DATA into dashboard/index.html.
"""
import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
plt.rcParams.update({"svg.hashsalt": "ormita16", "figure.facecolor": "white",
                     "axes.facecolor": "white", "font.size": 10})
COLORS = {"general": "#0f766e", "retail": "#2563eb", "wholesale": "#d97706",
          "motor_vehicles": "#dc2626"}
LABELS = {"general": "General index", "retail": "Retail (excl. motor vehicles)",
          "wholesale": "Wholesale (excl. motor vehicles)",
          "motor_vehicles": "Sale/repair of motor vehicles"}

df = pd.read_csv(ROOT / "data" / "published_retail_trade.csv",
                 dtype={"press_only": str})
assert set(df.source_type) <= {"primary", "secondary"}
assert set(df.press_only) <= {"true", "false"}
assert df.source_url.str.startswith("http").all()
assert not ((df.press_only == "true") & (df.source_type == "primary")).any()
quarters = sorted(df.quarter.unique())

def series(measure, activity):
    s = df[(df.measure == measure) & (df.activity == activity)].set_index("quarter")
    return [None if q not in s.index else float(s.loc[q, "value_pct"]) for q in quarters]

def save(fig, name):
    fig.tight_layout()
    fig.savefig(ROOT / "reports" / "figures" / name, format="svg",
                metadata={"Date": None})
    plt.close(fig)

def line_chart(measure, title, ylabel, fname, activities=("general", "retail", "wholesale", "motor_vehicles")):
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    for act in activities:
        vals = series(measure, act)
        xs = [i for i, v in enumerate(vals) if v is not None]
        ax.plot(xs, [vals[i] for i in xs], marker="o", label=LABELS[act],
                color=COLORS[act], linewidth=2)
    ax.set_xticks(range(len(quarters)), quarters)
    ax.set_title(title); ax.set_ylabel(ylabel); ax.grid(alpha=.3); ax.legend(fontsize=8)
    save(fig, fname)

line_chart("operating_revenues_yoy", "Operating revenues index, year-on-year change",
           "% YoY", "operating_revenues_yoy.svg")
line_chart("ecommerce_sales_yoy", "E-commerce sales index, year-on-year change",
           "% YoY", "ecommerce_yoy.svg")
line_chart("employees_compensation_yoy", "Employees compensation index, year-on-year change",
           "% YoY", "compensation_yoy.svg")

# E-commerce premium over operating revenues, retail
prem = [round(e - r, 1) for e, r in zip(series("ecommerce_sales_yoy", "retail"),
                                        series("operating_revenues_yoy", "retail"))]
fig, ax = plt.subplots(figsize=(7.2, 4.2))
ax.bar(quarters, prem, color="#2563eb")
ax.set_title("Retail e-commerce growth minus retail revenue growth (pp)")
ax.set_ylabel("percentage points"); ax.grid(axis="y", alpha=.3)
save(fig, "ecommerce_premium.svg")

gen = np.array(series("operating_revenues_yoy", "general"), dtype=float)
trend = stats.linregress(np.arange(len(gen)), gen)
# Holdout check: train first 3 quarters, predict last 2 (trend vs naive)
tr = stats.linregress(np.arange(3), gen[:3])
pred_trend = tr.intercept + tr.slope * np.array([3, 4])
mae_trend = float(np.mean(np.abs(pred_trend - gen[3:])))
mae_naive = float(np.mean(np.abs(gen[2] - gen[3:])))

kpis = {
    "quarters": quarters,
    "rows": int(len(df)),
    "primary_rows": int((df.source_type == "primary").sum()),
    "secondary_rows": int((df.source_type == "secondary").sum()),
    "press_only_rows": int((df.press_only == "true").sum()),
    "general_revenue_yoy_first": float(gen[0]),
    "general_revenue_yoy_last": float(gen[-1]),
    "general_revenue_yoy_min": float(gen.min()),
    "general_revenue_yoy_min_quarter": quarters[int(gen.argmin())],
    "retail_revenue_yoy": series("operating_revenues_yoy", "retail"),
    "retail_ecommerce_yoy": series("ecommerce_sales_yoy", "retail"),
    "retail_ecommerce_premium_pp": prem,
    "compensation_general_yoy": series("employees_compensation_yoy", "general"),
    "automobile_yoy": series("automobile_sales_yoy", "general"),
    "general_trend_pp_per_quarter": round(float(trend.slope), 3),
    "general_trend_p": round(float(trend.pvalue), 3),
    "forecast_eval": {"holdout_quarters": quarters[3:], "actual": gen[3:].tolist(),
                      "trend_mae_pp": round(mae_trend, 2),
                      "naive_mae_pp": round(mae_naive, 2)},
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


_retail_rev = np.array(series("operating_revenues_yoy", "retail"), dtype=float)
_retail_eco = np.array(series("ecommerce_sales_yoy", "retail"), dtype=float)
_whole_rev = np.array(series("operating_revenues_yoy", "wholesale"), dtype=float)
_prem_arr = np.array(prem, dtype=float)
statistics = {
 "basis": "5 published quarters of YoY growth rates. Slopes describe this short window; with n=5 every interval is wide and no forecast or cause is claimed.",
 "descriptive": {
   "general_revenue_yoy_pct": _describe(gen, "% YoY"),
   "retail_revenue_yoy_pct": _describe(_retail_rev, "% YoY"),
   "retail_ecommerce_yoy_pct": _describe(_retail_eco, "% YoY"),
   "retail_ecommerce_premium_pp": _describe(_prem_arr, "pp")},
 "ols_trend": {
   "general_revenue_yoy": _ols(gen, "quarter step, 2025Q3-2026Q3", "pp per quarter"),
   "retail_ecommerce_premium": _ols(_prem_arr, "quarter step, 2025Q3-2026Q3", "pp per quarter"),
   "retail_ecommerce_yoy": _ols(_retail_eco, "quarter step, 2025Q3-2026Q3", "pp per quarter")},
 "rank_trend": {"general_revenue_yoy": _rank_trend(gen),
                "retail_ecommerce_premium": _rank_trend(_prem_arr)},
 "pair_correlation": {
   "retail_ecommerce_vs_retail_revenue": _pair(_retail_rev, _retail_eco, "Retail revenue YoY %", "Retail e-commerce YoY %"),
   "general_revenue_vs_automobile": _pair(gen, series("automobile_sales_yoy", "general"), "General revenue YoY %", "Automobile sales YoY %")},
 "group_test": _wilcoxon(_retail_rev, _whole_rev, "Retail revenue YoY", "Wholesale revenue YoY", "pp"),
 "bootstrap": {"mean_ecommerce_premium": _bootstrap_mean(_prem_arr, "Mean retail e-commerce premium, 5 quarters", "pp"),
               "mean_general_revenue_yoy": _bootstrap_mean(gen, "Mean general revenue YoY, 5 quarters", "% YoY")},
 "growth_decomposition": {
   "cagr_note": "Inputs are already YoY growth rates, so CAGR would compound a rate; change is decomposed in pp instead.",
   "premium_change_pp": _r(_prem_arr[-1] - _prem_arr[0], 2),
   "ecommerce_yoy_change_pp": _r(_retail_eco[-1] - _retail_eco[0], 2),
   "retail_revenue_yoy_change_pp": _r(_retail_rev[-1] - _retail_rev[0], 2),
   "check_ecommerce_minus_revenue_pp": _r((_retail_eco[-1] - _retail_eco[0]) - (_retail_rev[-1] - _retail_rev[0]), 2),
   "general_revenue_yoy_change_pp": _r(gen[-1] - gen[0], 2),
   "reading": "Premium change = e-commerce growth change minus retail revenue growth change. E-commerce cooled faster, so the premium narrowed even though it stayed positive."},
 "interpretation": [
   "Cooling is consistent across OLS and rank trend, but 5 quarters and preliminary values make the slope a window description, not a trajectory.",
   "Retail e-commerce and retail revenue growth move together almost perfectly in rank terms; both cooling together is not evidence one causes the other.",
   "Retail revenue growth beat wholesale in all 5 quarters; at n=5 the smallest possible Wilcoxon p is 0.0625, so effect size carries the message."],
}

method_stages = [
 {"stage": 1, "name": "Frame the decision", "detail": 'Is Saudi retail growth cooling, is e-commerce still pulling away, and is pay growth cooling with revenue?'},
 {"stage": 2, "name": "Audit every row", "detail": '61 rows with source URL and flags; absent general e-commerce/compensation cells for 2025Q3-Q4 left absent, never estimated; 2026Q2 secondary-flagged.'},
 {"stage": 3, "name": "Validate and reconcile", "detail": "Schema, source URL and primary/secondary + press-only flags asserted in code; derived figures labelled derived and computed only from published values."},
 {"stage": 4, "name": "Describe before modelling", "detail": 'General/retail revenue, retail e-commerce and the e-commerce premium summarised over 5 quarters before modelling.'},
 {"stage": 5, "name": "Trend and association", "detail": 'OLS with 95% CI, p and R-squared plus Spearman/Mann-Kendall on growth and premium; Pearson/Spearman with Fisher CIs for e-commerce vs revenue.'},
 {"stage": 6, "name": "Group test and bootstrap", "detail": 'Paired Wilcoxon retail vs wholesale revenue growth with Cohen dz / rank-biserial effect; seeded bootstrap means.'},
 {"stage": 7, "name": "Decide, then state limits", "detail": 'Budget on the cooled pace and watch compensation vs revenue next bulletin. Sources and limitations last.'},
]


# 5 NEW: retail e-commerce vs retail revenue growth, labelled quarters
fig, ax = plt.subplots(figsize=(7.2, 4.2))
ax.scatter(_retail_rev, _retail_eco, s=90, color="#2563eb", zorder=3)
_lo, _hi = 0, 38
ax.plot([_lo, _hi], [_lo, _hi], color="#0f2a43", ls="--", lw=1.2)
ax.text(30, 32.5, "equal growth", rotation=38, fontsize=9, color="#0f2a43")
for _q, _x, _y in zip(quarters, _retail_rev, _retail_eco):
    ax.annotate(_q, (_x, _y), textcoords="offset points", xytext=(7, 7), fontsize=9)
ax.set_xlabel("Retail operating-revenue growth (% YoY)")
ax.set_ylabel("Retail e-commerce growth (% YoY)")
ax.set_title("Above the line every quarter, but converging toward it\n(retail e-commerce premium narrowed 16.9 pp to 2.7 pp)")
ax.grid(alpha=.3)
save(fig, "ecommerce_vs_revenue_scatter.svg")

results = {"published": True, "simulated_layer": False,
           "period": f"{quarters[0]} to {quarters[-1]}", "kpis": kpis,
           "statistics": statistics, "method_stages": method_stages,
           "sources": (df.groupby(["source", "source_url", "source_type", "press_only"])
                       .size().reset_index(name="rows").to_dict("records")),
           "series": {m: {a: series(m, a) for a in LABELS}
                      for m in df.measure.unique()}}
(ROOT / "reports" / "results.json").write_text(
    json.dumps(results, indent=2) + "\n", encoding="utf-8")

dash = ROOT / "dashboard" / "index.html"
html = dash.read_text(encoding="utf-8")
html = re.sub(r"/\*DATA_START\*/.*?/\*DATA_END\*/",
              "/*DATA_START*/\nconst DATA = " + json.dumps(results) + ";\n/*DATA_END*/",
              html, flags=re.S)
dash.write_text(html, encoding="utf-8")
print(json.dumps(kpis, indent=2))
