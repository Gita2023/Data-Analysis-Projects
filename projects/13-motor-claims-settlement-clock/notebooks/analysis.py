"""Project 13 analysis: Saudi motor insurance published aggregates (FULLY REAL).

Reframed from a simulated claim lifecycle to what is publicly measurable:
Insurance Authority / SAMA published premiums, claims, ratios, complaints
and settlement-deadline rules. No simulated layer, no claim-level timing
claim: no published Saudi stage-level settlement distribution was found, so
this analysis never quotes a settlement duration as market performance.
Every number comes from data/published_aggregates.csv (one source_url,
source_type and press_only flag per row). Derived figures are arithmetic on
rounded published values and are labelled as such.

Outputs: reports/results.json, reports/figures/*.svg, dashboard DATA.
Run: python notebooks/analysis.py
"""
import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["svg.hashsalt"] = "ormita13-real"
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA, REPORTS, FIG = ROOT / "data", ROOT / "reports", ROOT / "reports" / "figures"
FIG.mkdir(parents=True, exist_ok=True)
NAVY, TEAL, SKY, AMBER, RED, GREY = "#0f2a43", "#0d9488", "#0284c7", "#d97706", "#dc2626", "#94a3b8"
plt.rcParams.update({
    "figure.facecolor": "white", "axes.facecolor": "white",
    "axes.edgecolor": "#cbd5e1", "axes.labelcolor": NAVY,
    "xtick.color": "#334155", "ytick.color": "#334155",
    "text.color": NAVY, "font.family": "DejaVu Sans", "font.size": 10,
    "axes.spines.top": False, "axes.spines.right": False,
})

df = pd.read_csv(DATA / "published_aggregates.csv", dtype={"period": str, "press_only": str})
assert list(df.columns) == ["period", "metric", "segment", "value", "unit",
                            "source", "source_url", "source_type",
                            "press_only", "retrieved"]
assert len(df) >= 12 and df.source_url.str.startswith("http").all()
assert set(df.source_type) <= {"primary", "secondary"}
assert set(df.press_only.astype(str)) <= {"true", "false"}
assert not list(DATA.glob("*simulated*")), "simulated layer must stay deleted"


def get(period, metric):
    s = df[(df.period == str(period)) & (df.metric == metric)]
    assert len(s) == 1, (period, metric, len(s))
    return float(s.value.iloc[0])


def pct_change(new, old):
    return round((new / old - 1) * 100, 1)


gwp24, gwp25 = get(2024, "Motor gross written premiums"), get(2025, "Motor gross written premiums")
cl24, cl25 = get(2024, "Motor insurance claims (chart value)"), get(2025, "Motor insurance claims (chart value)")
veh24, veh25 = get(2024, "Insured vehicles"), get(2025, "Insured vehicles")
comb24, comb25 = get(2024, "Motor net combined ratio"), get(2025, "Motor net combined ratio")
comb_q1 = get("2026-Q1", "Motor net combined ratio")

kpis = {
    "rows": int(len(df)),
    "primary_rows": int((df.source_type == "primary").sum()),
    "secondary_rows": int((df.source_type == "secondary").sum()),
    "press_only_rows": int((df.press_only.astype(str) == "true").sum()),
    "distinct_source_urls": int(df.source_url.nunique()),
    "motor_gwp_sar_bn": {"2024": gwp24, "2025": gwp25,
                         "2026-Q1_approx": get("2026-Q1", "Motor gross written premiums")},
    "motor_gwp_growth_2025_pct_published": get(2025, "Motor GWP growth"),
    "motor_claims_chart_sar_bn": {"2024": cl24, "2025": cl25},
    "motor_claims_chart_growth_pct_derived_rounded": pct_change(cl25, cl24),
    "insured_vehicles_million": {"2024": veh24, "2025": veh25,
                                 "2026-Q1": get("2026-Q1", "Insured vehicles")},
    "insured_vehicle_growth_2025_pct_published": get(2025, "Insured vehicle growth"),
    # Arithmetic on rounded published totals; indicative only.
    "gwp_per_insured_vehicle_sar_derived_rounded": {
        "2024": round(gwp24 * 1000 / veh24), "2025": round(gwp25 * 1000 / veh25)},
    "claims_chart_per_insured_vehicle_sar_derived_rounded": {
        "2024": round(cl24 * 1000 / veh24), "2025": round(cl25 * 1000 / veh25)},
    "motor_net_combined_ratio_pct": {"2024": comb24, "2025": comb25, "2026-Q1": comb_q1},
    "combined_ratio_change_2024_2025_pp": round(comb25 - comb24, 1),
    "motor_gross_claims_ratio_pct": {"2024": get(2024, "Motor gross claims ratio"),
                                     "2025": get(2025, "Motor gross claims ratio")},
    "motor_expense_ratio_pct": {"2024": get(2024, "Motor attributable expense ratio"),
                                "2025": get(2025, "Motor attributable expense ratio")},
    "complaint_intensity_2025_per_10000_active_insured": {
        "motor": get(2025, "Motor complaint intensity"),
        "health": get(2025, "Health complaint intensity"),
        "general": get(2025, "General insurance complaint intensity")},
    "claims_related_share_of_complaints_2025_pct": get(2025, "Claims-related share of complaints"),
    "motor_complaints_per_10000_policies": {
        "2025-Q4": get("2025-Q4", "Motor complaints per 10000 policies"),
        "2026-Q1": get("2026-Q1", "Motor complaints per 10000 policies")},
    "settlement_deadline_rules_working_days": {
        "sama_tpl_individual_up_to_sar2000_complete_docs_primary": get(
            "2016 instruction",
            "Settlement limit third-party individual claims up to SAR 2000 complete documents"),
        "unified_policy_individual_complete_file_secondary": get(
            "current policy wording as reported",
            "Settlement period individual complete claim file Unified Compulsory Motor Policy"),
        "unified_policy_juristic_complete_file_secondary": get(
            "current policy wording as reported",
            "Settlement period juristic person complete claim file Unified Compulsory Motor Policy")},
    "najm_press_only": {
        "recorded_traffic_accidents_growth_2025_pct": get(
            2025, "Recorded traffic accidents growth reported by Najm CEO"),
        "cases_per_day_range": [
            get("2025-2026 reporting", "Najm cases handled daily lower bound"),
            get("2025-2026 reporting", "Najm cases handled daily upper bound")]},
    "forecast": None,  # no single forecast headline from two annual points
}
kpis["gwp_per_insured_vehicle_growth_pct_derived_rounded"] = pct_change(
    kpis["gwp_per_insured_vehicle_sar_derived_rounded"]["2025"],
    kpis["gwp_per_insured_vehicle_sar_derived_rounded"]["2024"])
kpis["claims_per_insured_vehicle_growth_pct_derived_rounded"] = pct_change(
    kpis["claims_chart_per_insured_vehicle_sar_derived_rounded"]["2025"],
    kpis["claims_chart_per_insured_vehicle_sar_derived_rounded"]["2024"])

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


_comb = [comb24, comb25, comb_q1]
_ci = list(kpis["complaint_intensity_2025_per_10000_active_insured"].values())
statistics = {
 "basis": "Existing published aggregates only. n is tiny (2 annual points, 1 quarter), so intervals are wide or undefined by design; that honesty is the finding about what public data can support.",
 "descriptive": {
   "net_combined_ratio_pct_2024_2025_2026Q1": _describe(_comb, "%"),
   "complaint_intensity_2025_by_line": _describe(_ci, "per 10,000 active insured"),
   "gwp_per_insured_vehicle_sar": _describe(list(kpis["gwp_per_insured_vehicle_sar_derived_rounded"].values()), "SAR derived, rounded inputs"),
   "claims_per_insured_vehicle_sar": _describe(list(kpis["claims_chart_per_insured_vehicle_sar_derived_rounded"].values()), "SAR derived, rounded inputs")},
 "ols_trend": {"net_combined_ratio": _ols(_comb, "observed period step (2024, 2025, 2026-Q1; unequal spacing)", "% per step")},
 "rank_trend": {"net_combined_ratio": _rank_trend(_comb)},
 "pair_correlation": {"gwp_vs_claims_chart_2024_2025": _pair([gwp24, gwp25], [cl24, cl25], "Motor GWP SAR bn", "Motor claims chart SAR bn")},
 "group_test": _wilcoxon([get(2025, "Motor gross claims ratio"), get(2025, "Motor attributable expense ratio"), comb25],
                         [get(2024, "Motor gross claims ratio"), get(2024, "Motor attributable expense ratio"), comb24],
                         "2025 published ratios", "2024 published ratios", "pp"),
 "bootstrap": {"mean_net_combined_ratio": _bootstrap_mean(_comb, "Mean net combined ratio, 3 observed periods", "%"),
               "mean_complaint_intensity_across_lines": _bootstrap_mean(_ci, "Mean complaint intensity across 3 lines, 2025", "per 10,000")},
 "growth_decomposition": {
   "cagr_note": "One annual interval only, so CAGR equals the one-year growth rate; no multi-year CAGR is claimed.",
   "gwp_2024_2025_pct": _cagr(gwp24, gwp25, 1),
   "claims_chart_2024_2025_pct": _cagr(cl24, cl25, 1),
   "insured_vehicles_2024_2025_pct": _cagr(veh24, veh25, 1),
   "combined_ratio_change_pp": _r(comb25 - comb24, 2),
   "gross_claims_ratio_change_pp": _r(get(2025, "Motor gross claims ratio") - get(2024, "Motor gross claims ratio"), 2),
   "expense_ratio_change_pp": _r(get(2025, "Motor attributable expense ratio") - get(2024, "Motor attributable expense ratio"), 2),
   "arithmetic_residual_pp": _r((comb25 - comb24) - (get(2025, "Motor gross claims ratio") - get(2024, "Motor gross claims ratio")) - (get(2025, "Motor attributable expense ratio") - get(2024, "Motor attributable expense ratio")), 2),
   "claims_per_vehicle_growth_pct": kpis["claims_per_insured_vehicle_growth_pct_derived_rounded"],
   "gwp_per_vehicle_growth_pct": kpis["gwp_per_insured_vehicle_growth_pct_derived_rounded"],
   "reading": "Both published component ratios rose; the residual is arithmetic only because the published ratios are not forced into an identity here. Claims per insured vehicle grew faster than premium per vehicle (derived, rounded inputs)."},
 "interpretation": [
   "The 2025 jump above 100% is a published fact; a trend through 3 unequal periods is not statistically established (OLS CI spans zero by a wide margin).",
   "With n=2, GWP-vs-claims correlation is mechanically +1 and its Fisher CI is undefined; it is reported to show why no association claim is made.",
   "All 3 published ratios rose in 2025 (paired effect large), but 3 items cannot yield a small Wilcoxon p-value."],
}

method_stages = [
 {"stage": 1, "name": "Frame the decision", "detail": 'Can public data locate a settlement bottleneck, or only size motor-line pressure and state the deadline rules?'},
 {"stage": 2, "name": "Audit every row", "detail": '45 rows checked for one source URL, source_type and press_only; press-only Najm and secondary deadline rows kept labelled and out of headline ratios.'},
 {"stage": 3, "name": "Validate and reconcile", "detail": "Schema, source URL and primary/secondary + press-only flags asserted in code; derived figures labelled derived and computed only from published values."},
 {"stage": 4, "name": "Describe before modelling", "detail": 'Combined ratio, complaint intensity and derived per-vehicle amounts summarised with n, median, spread and first-to-last change.'},
 {"stage": 5, "name": "Trend and association", "detail": 'OLS + Spearman/Mann-Kendall on the 3 observed combined-ratio periods; GWP-claims pair shown with undefined Fisher CI at n=2.'},
 {"stage": 6, "name": "Group test and bootstrap", "detail": 'Paired Wilcoxon across the 3 published ratios (2025 vs 2024) with Cohen dz and rank-biserial effect; seeded bootstrap of observed means.'},
 {"stage": 7, "name": "Decide, then state limits", "detail": 'Recommend an internal claim-level investigation; sources and limitations are stated last, after the decision.'},
]

results = {
    "published": True,
    "simulated_layer": False,
    "period": "2024-2025 annual, 2026-Q1 pulse, plus dated settlement rules",
    "kpis": kpis,
    "statistics": statistics,
    "method_stages": method_stages,
    "sources": (df.groupby(["source", "source_url", "source_type", "press_only"])
                  .size().reset_index(name="rows").to_dict("records")),
    "table": df.to_dict("records"),
}
REPORTS.mkdir(exist_ok=True)
(REPORTS / "results.json").write_text(json.dumps(results, indent=1), encoding="utf-8")


def save(fig, name):
    fig.tight_layout()
    fig.savefig(FIG / name, format="svg", metadata={"Date": None})
    plt.close(fig)


# 1 headline: combined ratio above breakeven
fig, ax = plt.subplots(figsize=(8.5, 4.2))
labels = ["2024", "2025", "2026-Q1"]
vals = [comb24, comb25, comb_q1]
ax.bar(labels, vals, color=[TEAL, RED, AMBER], width=.55)
ax.axhline(100, color=NAVY, lw=1.4, ls="--")
ax.text(2.42, 101, "breakeven 100%", ha="right", fontsize=9)
for i, v in enumerate(vals):
    ax.text(i, v + 1.5, f"{v:.1f}%", ha="center", fontweight="bold")
ax.set_ylim(0, 122); ax.set_ylabel("Motor net combined ratio (%)")
ax.set_title("Saudi motor net combined ratio: 87.2% to 107.3%, still 102.5% in 2026-Q1\n(Insurance Authority, published; fully real)")
ax.grid(axis="y", alpha=.25)
save(fig, "combined_ratio.svg")

# 2 GWP vs claims chart values
fig, ax = plt.subplots(figsize=(8.5, 4.2))
x = np.arange(2); w = .36
ax.bar(x - w/2, [gwp24, gwp25], w, label="Motor GWP", color=NAVY)
ax.bar(x + w/2, [cl24, cl25], w, label="Motor insurance claims (chart value)", color=RED)
for i, v in enumerate([gwp24, gwp25]):
    ax.text(i - w/2, v + .3, f"{v:.1f}", ha="center")
for i, v in enumerate([cl24, cl25]):
    ax.text(i + w/2, v + .3, f"{v:.1f}", ha="center")
ax.set_xticks(x, ["2024", "2025"]); ax.set_ylabel("SAR billion")
ax.set_title("Claims (chart) grew faster than premiums in 2025 (published, rounded)")
ax.legend(frameon=False); ax.grid(axis="y", alpha=.25)
save(fig, "premiums_vs_claims.svg")

# 3 ratio decomposition components (published ratios, not an identity claim)
fig, ax = plt.subplots(figsize=(8.5, 4.2))
cats = ["Gross claims\nratio", "Attributable\nexpense ratio", "Net combined\nratio"]
v24 = [get(2024, "Motor gross claims ratio"), get(2024, "Motor attributable expense ratio"), comb24]
v25 = [get(2025, "Motor gross claims ratio"), get(2025, "Motor attributable expense ratio"), comb25]
x = np.arange(3); w = .36
ax.bar(x - w/2, v24, w, label="2024", color=SKY)
ax.bar(x + w/2, v25, w, label="2025", color=RED)
ax.axhline(100, color=NAVY, lw=1.2, ls="--")
ax.set_xticks(x, cats); ax.set_ylabel("%")
ax.set_title("Both published motor ratios rose in 2025 (Insurance Authority)")
ax.legend(frameon=False); ax.grid(axis="y", alpha=.25)
save(fig, "ratio_components.svg")

# 4 complaint intensity + settlement clocks (rules, not measured durations)
fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.2))
ci = kpis["complaint_intensity_2025_per_10000_active_insured"]
axes[0].bar(list(ci), list(ci.values()), color=[RED, SKY, TEAL])
axes[0].set_ylabel("per 10,000 active insured (2025)")
axes[0].set_title("Complaint intensity by line")
axes[0].grid(axis="y", alpha=.25)
for i, v in enumerate(ci.values()):
    axes[0].text(i, v + .25, f"{v:.1f}", ha="center")
rules = ["SAMA TPL ≤SAR2,000\n(primary)", "Unified policy\nindividual (secondary)",
         "Unified policy\njuristic (secondary)"]
rv = list(kpis["settlement_deadline_rules_working_days"].values())
axes[1].barh(rules, rv, color=[TEAL, AMBER, AMBER])
axes[1].set_xlabel("working days from complete file (rule, not measured duration)")
axes[1].set_title("Settlement-deadline rules")
axes[1].grid(axis="x", alpha=.25)
for i, v in enumerate(rv):
    axes[1].text(v + .7, i, f"{v:.0f}d", va="center")
save(fig, "complaints_and_clocks.svg")

# 5 NEW: decomposition of the 2024->2025 combined-ratio jump
fig, ax = plt.subplots(figsize=(8.5, 4.2))
_dec = statistics["growth_decomposition"]
_labels = ["Gross claims\nratio", "Expense\nratio", "Arithmetic\nresidual", "Combined\nratio change"]
_vals = [_dec["gross_claims_ratio_change_pp"], _dec["expense_ratio_change_pp"],
         _dec["arithmetic_residual_pp"], _dec["combined_ratio_change_pp"]]
ax.bar(_labels, _vals, color=[RED, AMBER, GREY, NAVY], width=.55)
for i, v in enumerate(_vals):
    ax.text(i, v + .5, f"{v:+.1f} pp", ha="center", fontweight="bold")
ax.set_ylabel("Percentage points, 2024 to 2025")
ax.set_title("What moved the combined ratio? Both published components rose\n(residual is arithmetic only, not an accounting identity)")
ax.grid(axis="y", alpha=.25)
save(fig, "combined_ratio_decomposition.svg")


dash = ROOT / "dashboard" / "index.html"
html = dash.read_text(encoding="utf-8")
html = re.sub(r"/\*DATA_START\*/.*?/\*DATA_END\*/",
              "/*DATA_START*/\nconst DATA = " + json.dumps(results) + ";\n/*DATA_END*/",
              html, flags=re.S)
dash.write_text(html, encoding="utf-8")
print("Wrote reports/results.json, reports/figures/*.svg, dashboard DATA injected.")
print(json.dumps(kpis, indent=1))
