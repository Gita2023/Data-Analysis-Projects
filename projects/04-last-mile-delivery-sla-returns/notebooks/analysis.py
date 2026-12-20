"""Project 4 A-to-Z analysis: last-mile delivery SLA & returns (SIMULATED data).

Run: python notebooks/analysis.py
Writes reports/results.json, reports/figures/*.svg, injects dashboard DATA.
"""
import json, re
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["svg.hashsalt"] = "ormita-analytics-lab"
from scipy import stats
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score, accuracy_score, precision_score, recall_score

PROJECT = Path(__file__).resolve().parents[1]
DATA, REPORTS, FIG = PROJECT/"data", PROJECT/"reports", PROJECT/"reports"/"figures"
FIG.mkdir(parents=True, exist_ok=True)
NAVY, TEAL, AMBER, RED, GREY = "white", "#0d9488", "#d97706", "#dc2626", "#64748b"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": GREY, "axes.labelcolor": NAVY,
                     "text.color": NAVY, "xtick.color": NAVY, "ytick.color": NAVY})

def wilson(k, n, z=1.96):
    if n == 0: return (0.0, 0.0)
    p = k/n; d = 1 + z*z/n
    c = (p + z*z/(2*n))/d; h = z*np.sqrt(p*(1-p)/n + z*z/(4*n*n))/d
    return (float(c-h), float(c+h))

def save(fig, name):
    fig.tight_layout(); fig.savefig(FIG/name, format="svg", metadata={"Date": None}); plt.close(fig)

# ---------- 1-3. Load, quality, cleaning ----------
raw = pd.read_csv(DATA/"orders_simulated.csv", parse_dates=["order_date", "promised_date", "delivery_date"])
log = [f"raw rows {len(raw)}"]
df = raw.drop_duplicates(subset="order_id").copy(); log.append(f"duplicates removed -> {len(df)}")
bad_dist = (df["distance_km"] < 0).sum()
df.loc[df["distance_km"] < 0, "distance_km"] = np.nan
log.append(f"negative distances set missing: {bad_dist}")
for col in ["address_quality_score", "distance_km", "order_value_sar"]:
    n = df[col].isna().sum(); df[col] = df[col].fillna(df[col].median())
    log.append(f"{col}: {n} missing -> median imputed")
n = df["payment_method"].isna().sum()
df["payment_method"] = df["payment_method"].fillna("Unknown")
log.append(f"payment_method: {n} missing -> 'Unknown' (excluded from payment tests)")
df["is_cod"] = df["payment_method"] == "COD"
df["problem"] = ~df["on_time"]                     # failed OR late
df["month"] = df["order_date"].dt.to_period("M").astype(str)
df["extra_attempt_cost"] = (df["attempts"] - 1) * 9.5
print("CLEANING:", "; ".join(log))

# ---------- 4. KPIs ----------
delivered = df[df["delivered"]]
k = {
 "orders": int(len(df)), "period": f"{df.order_date.min().date()} to {df.order_date.max().date()}",
 "on_time_pct": round(100*df.on_time.mean(), 1),
 "on_time_ci": [round(100*x, 1) for x in wilson(df.on_time.sum(), len(df))],
 "first_attempt_pct": round(100*df.first_attempt_success.mean(), 1),
 "failed_pct": round(100*(~df.delivered).mean(), 1),
 "late_pct": round(100*((df.delivered) & (~df.on_time)).mean(), 1),
 "return_rate_delivered_pct": round(100*delivered.returned.mean(), 1),
 "cod_share_pct": round(100*df.is_cod.mean(), 1),
 "median_delivery_days": float(delivered.delivery_days.median()),
 "cost_per_successful_sar": round(float(df.delivery_cost_sar.sum()/max((df.delivered & ~df.returned).sum(), 1)), 2),
 "total_delivery_cost_sar": round(float(df.delivery_cost_sar.sum()), 0),
 "total_return_cost_sar": round(float(df.return_cost_sar.sum()), 0),
 "extra_attempt_cost_sar": round(float(df.extra_attempt_cost.sum()), 0),
 "failed_order_value_sar": round(float(df.loc[~df.delivered, "order_value_sar"].sum()), 0),
}
cod, pre = df[df.is_cod], df[(~df.is_cod) & (df.payment_method != "Unknown")]
k["cod_failed_pct"] = round(100*(~cod.delivered).mean(), 1)
k["prepaid_failed_pct"] = round(100*(~pre.delivered).mean(), 1)
k["cod_first_fail_pct"] = round(100*(~cod.first_attempt_success).mean(), 1)
k["prepaid_first_fail_pct"] = round(100*(~pre.first_attempt_success).mean(), 1)
k["cod_on_time_pct"] = round(100*cod.on_time.mean(), 1)
k["prepaid_on_time_pct"] = round(100*pre.on_time.mean(), 1)
print("KPIs:", json.dumps(k, indent=1))

def breakdown(col):
    g = df.groupby(col).agg(orders=("order_id", "count"), on_time=("on_time", "mean"),
                            failed=("delivered", lambda s: 1-s.mean()),
                            first_ok=("first_attempt_success", "mean"),
                            avg_cost=("delivery_cost_sar", "mean")).reset_index()
    for c in ["on_time", "failed", "first_ok"]: g[c] = (100*g[c]).round(1)
    g["avg_cost"] = g["avg_cost"].round(1)
    return g.sort_values("on_time").to_dict("records")

by_city, by_zone, by_courier, by_payment = (breakdown(c) for c in
    ["city", "zone_type", "courier", "payment_method"])

# cohorts
cohort_month = df.groupby("month").agg(orders=("order_id", "count"),
    on_time_pct=("on_time", lambda s: round(100*s.mean(), 1)),
    failed_pct=("delivered", lambda s: round(100*(1-s.mean()), 1)),
    return_pct=("returned", lambda s: round(100*s.mean(), 1))).reset_index().to_dict("records")
cohort_segment = breakdown("customer_segment")

# Pareto root causes
def pareto(series, cost_series=None):
    counts = series.dropna().value_counts()
    out, cum = [], 0
    for name, n in counts.items():
        share = 100*n/counts.sum(); cum += share
        row = {"reason": name, "count": int(n), "share_pct": round(share, 1),
               "cum_pct": round(cum, 1)}
        if cost_series is not None:
            row["cost_sar"] = round(float(cost_series[series == name].sum()), 0)
        out.append(row)
    return out

fail_pareto = pareto(df["failure_reason"], df["extra_attempt_cost"] + df["delivery_cost_sar"]*0)
# cost impact: extra attempts + full delivery cost for ultimately failed
fail_cost = df["extra_attempt_cost"] + np.where(df["delivered"], 0, df["delivery_cost_sar"])
fail_pareto = pareto(df["failure_reason"], fail_cost)
return_pareto = pareto(df["return_reason"], df["return_cost_sar"])

# ---------- 5. Statistics ----------
known = df[df.payment_method != "Unknown"]
ct = pd.crosstab(known["is_cod"], ~known["delivered"])
chi2, p_chi, _, _ = stats.chi2_contingency(ct)
cramers_v = float(np.sqrt(chi2/len(known)))
def mw(a, b):
    u, p = stats.mannwhitneyu(a, b, alternative="two-sided")
    r = 1 - 2*u/(len(a)*len(b))
    return {"median_a": float(np.median(a)), "median_b": float(np.median(b)),
            "p": float(p), "rank_biserial_r": round(float(r), 3)}
stats_out = {
 "chi2_cod_vs_failed": {"chi2": round(float(chi2), 1), "p": float(p_chi),
                        "cramers_v": round(cramers_v, 3)},
 "mw_delivery_days_cod_vs_prepaid": mw(delivered[delivered.is_cod].delivery_days,
                                       delivered[(~delivered.is_cod)].delivery_days),
 "mw_delivery_days_urban_vs_remote": mw(delivered[delivered.zone_type == "urban"].delivery_days,
                                        delivered[delivered.zone_type == "remote"].delivery_days),
 "spearman_distance_cost": {"rho": round(float(stats.spearmanr(df.distance_km, df.delivery_cost_sar).statistic), 3)},
 "spearman_attempts_cost": {"rho": round(float(stats.spearmanr(df.attempts, df.delivery_cost_sar).statistic), 3)},
}
print("STATS:", json.dumps(stats_out, indent=1))

# ---------- 6. Early-warning model (pre-dispatch features only) ----------
features_num = ["distance_km", "order_value_sar", "address_quality_score", "sla_days"]
features_cat = ["city", "zone_type", "category", "weight_band", "payment_method",
                "customer_segment", "time_window", "courier"]
X = pd.get_dummies(df[features_num + features_cat + ["is_peak_period", "address_complete"]],
                   columns=features_cat, drop_first=True, dtype=float)
y = df["problem"].astype(int)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, C=1.0))
model.fit(Xtr, ytr)
pred_p = model.predict_proba(Xte)[:, 1]; pred = (pred_p >= 0.5).astype(int)
coef = model.named_steps["logisticregression"].coef_[0]
odds = sorted(({"feature": f, "odds_ratio": round(float(np.exp(c)), 2)}
               for f, c in zip(X.columns, coef)), key=lambda d: -abs(np.log(d["odds_ratio"])))[:10]
df["risk_prob"] = model.predict_proba(X)[:, 1]
df["risk_band"] = pd.cut(df["risk_prob"], [-0.01, 0.20, 0.40, 1.01],
                         labels=["Low (<20%)", "Medium (20-40%)", "High (>40%)"])
bands = df.groupby("risk_band", observed=True).agg(
    orders=("order_id", "count"), problem_pct=("problem", lambda s: round(100*s.mean(), 1)),
    failed_pct=("delivered", lambda s: round(100*(1-s.mean()), 1)),
    avg_cost=("delivery_cost_sar", "mean")).reset_index()
bands["avg_cost"] = bands["avg_cost"].round(1)
model_out = {"target": "failed OR late (not on time)", "test_n": int(len(yte)),
    "roc_auc": round(float(roc_auc_score(yte, pred_p)), 3),
    "accuracy": round(float(accuracy_score(yte, pred)), 3),
    "baseline_accuracy": round(float(max(yte.mean(), 1-yte.mean())), 3),
    "precision": round(float(precision_score(yte, pred)), 3),
    "recall": round(float(recall_score(yte, pred)), 3),
    "top_odds_ratios": odds, "risk_bands": bands.to_dict("records")}
print("MODEL:", json.dumps(model_out, indent=1))

# ---------- 7. Intervention scenarios (assumptions labelled) ----------
avg_problem_extra = float(df.loc[df.problem, "delivery_cost_sar"].mean()
                          + df.loc[df.problem, "return_cost_sar"].mean())
def scenario(name, target_mask, rel_reduction, cost_per_order, note):
    t = df[target_mask]; problems = int(t.problem.sum())
    avoided = problems * rel_reduction
    gross = avoided * avg_problem_extra
    cost = len(t) * cost_per_order
    return {"intervention": name, "targeted_orders": int(len(t)),
            "problem_orders_in_target": problems,
            "assumed_relative_reduction_pct": round(100*rel_reduction),
            "avoided_problem_orders": round(avoided),
            "gross_saving_sar": round(gross), "intervention_cost_sar": round(cost),
            "net_saving_sar": round(gross-cost),
            "break_even_reduction_pct": round(100*cost/max(problems*avg_problem_extra, 1), 1),
            "assumption": note}
scenarios = [
 scenario("Address verification (WhatsApp pin + landmark) for incomplete addresses",
          ~df.address_complete, 0.25, 1.5, "25% fewer problem orders in target group; SAR 1.5/order"),
 scenario("COD confirmation call/message before dispatch",
          df.is_cod, 0.20, 2.0, "20% fewer problem orders among COD; SAR 2/order"),
 scenario("High-risk dispatch playbook (call + window change) for High band",
          df.risk_band == "High (>40%)", 0.22, 3.0, "22% fewer problem orders in High band; SAR 3/order"),
 scenario("Prepaid incentive: shift 10% of COD to prepaid at 2% discount",
          df.is_cod, 0.0, 0.0, "modelled separately below"),
]
# prepaid shift: 10% of COD orders move to prepaid problem rate; discount cost 2% of value
shift_n = int(0.10*len(cod))
avoided = shift_n * (cod.problem.mean() - pre.problem.mean())
gross = avoided * avg_problem_extra
disc = 0.02 * cod.order_value_sar.mean() * shift_n
scenarios[3].update({"targeted_orders": shift_n,
    "assumed_relative_reduction_pct": None,
    "avoided_problem_orders": round(float(avoided)),
    "gross_saving_sar": round(float(gross)), "intervention_cost_sar": round(float(disc)),
    "net_saving_sar": round(float(gross-disc)),
    "break_even_reduction_pct": None,
    "assumption": "10% of COD shift to prepaid problem rate; 2% discount on shifted orders"})
print("SCENARIOS:", json.dumps(scenarios, indent=1))

# ---------- 8. Figures ----------
fig, ax = plt.subplots(figsize=(7.5, 3.6))
zc = df.groupby(["city", "zone_type"])["on_time"].mean().unstack()*100
zc = zc.reindex(columns=["urban", "suburban", "remote"])
zc.plot(kind="bar", ax=ax, color=[TEAL, AMBER, RED])
ax.set_ylabel("On-time %"); ax.set_xlabel(""); ax.set_title("On-time % by city and zone (simulated)")
ax.legend(title="Zone"); plt.setp(ax.get_xticklabels(), rotation=20, ha="right")
save(fig, "sla_by_city_zone.svg")

fig, ax = plt.subplots(figsize=(7.5, 3.6))
names = [r["reason"] for r in fail_pareto]; shares = [r["share_pct"] for r in fail_pareto]
cum = [r["cum_pct"] for r in fail_pareto]
ax.barh(names[::-1], shares[::-1], color=TEAL); ax.set_xlabel("Share of first-attempt failures %")
ax2 = ax.twiny(); ax2.plot(cum[::-1], names[::-1], color=RED, marker="o")
ax2.set_xlabel("Cumulative %"); ax.set_title("First-attempt failure Pareto (simulated)")
save(fig, "failure_pareto.svg")

fig, ax = plt.subplots(figsize=(6.5, 3.4))
labels = ["First-attempt\nsuccess", "On-time", "Ultimately\nfailed"]
cod_v = [100-k["cod_first_fail_pct"], k["cod_on_time_pct"], k["cod_failed_pct"]]
pre_v = [100-k["prepaid_first_fail_pct"], k["prepaid_on_time_pct"], k["prepaid_failed_pct"]]
x = np.arange(3); ax.bar(x-0.2, cod_v, 0.4, label="COD", color=AMBER)
ax.bar(x+0.2, pre_v, 0.4, label="Prepaid", color=TEAL)
ax.set_xticks(x, labels); ax.set_ylabel("% of orders"); ax.legend()
ax.set_title("COD vs prepaid delivery outcomes (simulated)")
save(fig, "cod_vs_prepaid.svg")

fig, ax = plt.subplots(figsize=(7.5, 3.4))
cm = pd.DataFrame(cohort_month)
ax.plot(cm.month, cm.on_time_pct, marker="o", color=TEAL, label="On-time %")
ax.plot(cm.month, cm.failed_pct, marker="s", color=RED, label="Failed %")
ax.plot(cm.month, cm.return_pct, marker="^", color=AMBER, label="Returned %")
ax.set_ylabel("%"); ax.legend(); ax.set_title("Monthly cohorts 2025 (simulated)")
plt.setp(ax.get_xticklabels(), rotation=35, ha="right")
save(fig, "monthly_cohorts.svg")

fig, ax = plt.subplots(figsize=(6.5, 3.4))
b = pd.DataFrame(model_out["risk_bands"])
ax.bar(b.risk_band, b.problem_pct, color=[TEAL, AMBER, RED][:len(b)])
for i, r in b.iterrows():
    ax.text(i, r.problem_pct+1, f"{int(r.orders)} orders", ha="center", fontsize=9)
ax.set_ylabel("Actual problem (failed/late) %")
ax.set_title("Model risk bands vs actual outcomes (simulated)")
save(fig, "risk_bands.svg")

payload = {"kpis": k, "cleaning_log": log, "by_city": by_city, "by_zone": by_zone,
           "by_courier": by_courier, "by_payment": by_payment,
           "cohort_month": cohort_month, "cohort_segment": cohort_segment,
           "failure_pareto": fail_pareto, "return_pareto": return_pareto,
           "statistics": stats_out, "model": model_out, "scenarios": scenarios,
           "avg_problem_extra_cost_sar": round(avg_problem_extra, 2)}
(REPORTS/"results.json").write_text(json.dumps(payload, indent=1), encoding="utf-8")

dash = PROJECT/"dashboard"/"index.html"
html = dash.read_text(encoding="utf-8")
block = "/*DATA_START*/\nconst DATA = " + json.dumps(payload) + ";\n/*DATA_END*/"
html, n = re.subn(r"/\*DATA_START\*/.*?/\*DATA_END\*/", lambda _: block, html, flags=re.DOTALL)
assert n == 1, "dashboard DATA markers"
dash.write_text(html, encoding="utf-8")
print("Wrote reports/results.json, 5 SVG figures, dashboard DATA injected.")
