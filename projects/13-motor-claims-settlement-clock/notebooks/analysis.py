"""Project 13 analysis: motor claims settlement clock (operations only).

Real layer: published_aggregates.csv (Insurance Authority / SAMA primary
sources; Unified Policy periods and Najm volumes via secondary reporting,
flagged per row). Simulated layer: 12,000 fictional claims with a full
lifecycle (accident -> FNOL -> documents -> inspection -> estimate ->
approval -> workshop queue -> parts -> repair -> payment), seed 42.
Question: where does the settlement clock actually stall, and which
operations lever buys the most cycle time per riyal?
No fraud, underwriting, pricing or driver-characteristic modelling.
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
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, brier_score_loss
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "reports" / "figures"
FIG.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(42)

pub = pd.read_csv(ROOT / "data/published_aggregates.csv")
raw = pd.read_csv(ROOT / "data/motor_claims_simulated.csv")

# --- Cleaning (logged) ---
log = [f"raw simulated rows {len(raw)}; published aggregate rows {len(pub)}"]
df = raw.drop_duplicates(subset=["claim_id"]).copy()
log.append(f"duplicate claim rows dropped {len(raw) - len(df)} -> {len(df)}")
for col in ["region", "channel", "claim_type", "workshop_tier",
            "settlement_route", "parts_availability"]:
    df[col] = df[col].astype("string").str.strip()
df["region"] = df["region"].str.title()
df["channel"] = df["channel"].replace({"call center": "call_centre",
                                       "mobile_app": "app"})
df["claim_type"] = df["claim_type"].replace(
    {"own damage": "own_damage", "third-party property": "third_party_property"})
log.append("category variants standardised (region case/whitespace, "
           "channel and claim-type synonyms)")
big = df.claim_amount_sar > 250_000
df.loc[big, "claim_amount_sar"] /= 10
log.append(f"claim amount x10 typos (>SAR 250,000) divided by 10: {int(big.sum())}")
ts_cols = [c for c in df.columns if c.endswith("_ts")]
for c in ts_cols:
    df[c] = pd.to_datetime(df[c], errors="coerce")
swapped = (df.payment_ts < df.repair_done_ts) & df.repair_done_ts.notna()
tmp = df.loc[swapped, "repair_done_ts"].copy()
df.loc[swapped, "repair_done_ts"] = df.loc[swapped, "payment_ts"]
df.loc[swapped, "payment_ts"] = tmp
log.append(f"swapped repair_done/payment timestamps un-swapped: {int(swapped.sum())}")
for col in ["workshop_tier", "parts_availability"]:
    miss = df[col].isna()
    mode = df.groupby(["claim_type", "region"])[col].transform(
        lambda s: s.mode(dropna=True).iloc[0] if s.notna().any() else np.nan)
    df.loc[miss, col] = mode[miss]
    log.append(f"missing {col} imputed claim-type x region mode: {int(miss.sum())}")
miss_ch = df.channel.isna()
df.loc[miss_ch, "channel"] = "unknown"
log.append(f"missing channel kept as explicit 'unknown': {int(miss_ch.sum())}")
df["follow_up_end"] = pd.to_datetime(df["follow_up_end"])
df = df.sort_values("accident_ts").reset_index(drop=True)
print("\n".join(log))
assert df.claim_id.is_unique
settled = df[df.status == "settled"].copy()
assert (settled.payment_ts >= settled.fnol_ts).all()

# --- Derived clocks and stages (days) ---
def days(a, b):
    return (df[b] - df[a]).dt.total_seconds() / 86400

df["fnol_delay_days"] = days("accident_ts", "fnol_ts")
df["docs_days"] = days("fnol_ts", "docs_complete_ts")  # parallel track
df["stage_inspection_wait"] = days("fnol_ts", "inspection_done_ts")
df["stage_estimate"] = days("inspection_done_ts", "estimate_submitted_ts")
df["stage_approval"] = days("estimate_submitted_ts", "estimate_approved_ts")
df["stage_workshop_queue"] = days("estimate_approved_ts", "workshop_start_ts")
df["stage_parts_wait"] = days("workshop_start_ts", "parts_ready_ts")
df["stage_repair"] = days("parts_ready_ts", "repair_done_ts")
pay_base = df["repair_done_ts"].fillna(df["estimate_approved_ts"])
df["stage_payment"] = (df["payment_ts"] - pay_base).dt.total_seconds() / 86400
STAGES = ["stage_inspection_wait", "stage_estimate", "stage_approval",
          "stage_workshop_queue", "stage_parts_wait", "stage_repair",
          "stage_payment"]
STAGE_LABELS = {"stage_inspection_wait": "Inspection wait",
                "stage_estimate": "Estimate preparation",
                "stage_approval": "Estimate approval (incl. revisions)",
                "stage_workshop_queue": "Workshop queue",
                "stage_parts_wait": "Parts wait",
                "stage_repair": "Repair (incl. supplementary)",
                "stage_payment": "Payment"}
for s in STAGES:  # cash / total-loss claims skip workshop stages = 0 days
    df[s] = df[s].fillna(0.0)
df["settlement_days"] = days("fnol_ts", "payment_ts")          # FNOL -> payment
df["accident_to_payment_days"] = days("accident_ts", "payment_ts")
df["complete_file_to_payment_days"] = days("docs_complete_ts", "payment_ts")
df["censor_days"] = (df["follow_up_end"] - df["fnol_ts"]).dt.total_seconds() / 86400
df["event"] = (df.status == "settled").astype(int)
df["observed_days"] = np.where(df.event == 1, df.settlement_days, df.censor_days)
stage_sum = df.loc[df.event == 1, STAGES].sum(axis=1)
assert np.allclose(stage_sum, df.loc[df.event == 1, "settlement_days"], atol=0.02), \
    "stage decomposition must partition the FNOL->payment clock"

# Stated internal SLA assumptions (calendar days, FNOL -> payment).
SLA = {"own_damage": 30, "third_party_property": 30, "glass": 7, "total_loss": 45}
df["sla_days"] = df.claim_type.map(SLA)
df["sla_breach"] = np.where(df.event == 1, df.settlement_days > df.sla_days, np.nan)
df["amount_band"] = pd.cut(df.claim_amount_sar,
                           [0, 2000, 8000, 20000, 40000, np.inf],
                           labels=["<=2k", "2-8k", "8-20k", "20-40k", ">40k"])
df["is_ramadan"] = ((df.accident_ts.dt.year == 2024) & (df.accident_ts.dt.month == 3)) | \
                   ((df.accident_ts.dt.year == 2025) & (df.accident_ts.dt.month == 3))
df["is_summer"] = df.accident_ts.dt.month.isin([6, 7, 8])
S = df[df.event == 1].copy()

def r(x, n=2):
    return round(float(x), n)

def boot_median_ci(values, reps=1000):
    v = np.asarray(values, dtype=float)
    meds = [np.median(rng.choice(v, size=len(v), replace=True))
            for _ in range(reps)]
    return [r(np.percentile(meds, 2.5), 1), r(np.percentile(meds, 97.5), 1)]

def kpi_block(g):
    return dict(
        claims=int(len(g)),
        median_days=r(g.settlement_days.median(), 1),
        p90_days=r(g.settlement_days.quantile(0.90), 1),
        mean_days=r(g.settlement_days.mean(), 1),
        sla_breach_pct=r(g.sla_breach.mean() * 100, 1),
        median_amount_sar=int(g.claim_amount_sar.median()),
    )

kpis = kpi_block(S)
kpis["median_days_ci95"] = boot_median_ci(S.settlement_days)
kpis["median_accident_to_payment_days"] = r(S.accident_to_payment_days.median(), 1)
kpis["p90_accident_to_payment_days"] = r(S.accident_to_payment_days.quantile(0.90), 1)
kpis["median_fnol_delay_days"] = r(S.fnol_delay_days.median(), 2)
kpis["complete_file_proxy_breach_pct"] = r(
    (S.complete_file_to_payment_days > 21).mean() * 100, 1)
kpis["open_claims"] = int((df.event == 0).sum())
kpis["total_claims"] = int(len(df))

by_type = {t: kpi_block(g) for t, g in S.groupby("claim_type")}
by_channel = {c: kpi_block(g) for c, g in S.groupby("channel") if c != "unknown"}
by_region = {c: kpi_block(g) for c, g in S.groupby("region")}
by_route = {c: kpi_block(g) for c, g in S.groupby("settlement_route")}

# --- Stage decomposition and bottleneck Pareto ---
stage_rows = []
total_stage_days = S[STAGES].sum().sum()
for s in STAGES:
    stage_rows.append(dict(
        stage=STAGE_LABELS[s], key=s,
        mean_days=r(S[s].mean()), median_days=r(S[s].median()),
        p90_days=r(S[s].quantile(0.90)),
        share_of_clock_pct=r(S[s].sum() / total_stage_days * 100, 1),
        mean_days_breached=r(S.loc[S.sla_breach == 1, s].mean()),
        mean_days_within_sla=r(S.loc[S.sla_breach == 0, s].mean()),
    ))
stage_rows_sorted = sorted(stage_rows, key=lambda x: -x["share_of_clock_pct"])
cum = 0.0
pareto = []
for row in stage_rows_sorted:
    cum += row["share_of_clock_pct"]
    pareto.append(dict(stage=row["stage"], share_pct=row["share_of_clock_pct"],
                       cumulative_pct=r(cum, 1), mean_days=row["mean_days"]))
stage_by_type = {}
for t, g in S.groupby("claim_type"):
    stage_by_type[t] = {STAGE_LABELS[s]: r(g[s].mean()) for s in STAGES}

# --- Kaplan-Meier time-to-settle (manual, with censoring) ---
def km_curve(g, grid=np.arange(0, 61, 2)):
    times = np.sort(g.observed_days.unique())
    surv, out, at = 1.0, [], 0
    event_times = g.loc[g.event == 1, "observed_days"].value_counts().sort_index()
    surv_at = {}
    for t in times:
        at_risk = (g.observed_days >= t).sum()
        d = event_times.get(t, 0)
        if at_risk > 0 and d > 0:
            surv *= (1 - d / at_risk)
        surv_at[t] = surv
    ts = np.array(sorted(surv_at))
    for day in grid:
        past = ts[ts <= day]
        out.append(r(surv_at[past[-1]] if len(past) else 1.0, 4))
    return [int(x) for x in grid], out

def km_median(g):
    days_grid, surv = km_curve(g, grid=np.arange(0, 121, 1))
    below = [d for d, s in zip(days_grid, surv) if s <= 0.5]
    return below[0] if below else None

survival = {"by_type": {}, "by_channel": {}}
for t, g in df.groupby("claim_type"):
    grid, surv = km_curve(g)
    survival["by_type"][t] = dict(days=grid, survival=surv,
                                  km_median_days=km_median(g), claims=int(len(g)))
for c, g in df.groupby("channel"):
    if c == "unknown":
        continue
    grid, surv = km_curve(g)
    survival["by_channel"][c] = dict(days=grid, survival=surv,
                                     km_median_days=km_median(g), claims=int(len(g)))

# --- Hypothesis tests with effect sizes ---
def mw(a, b):
    """Mann-Whitney U; rank-biserial r (positive = a tends larger)."""
    u, p = stats.mannwhitneyu(a, b, alternative="two-sided")
    return dict(u=float(u), p=float(p),
                rank_biserial=r(2 * u / (len(a) * len(b)) - 1, 3),
                median_a=r(np.median(a), 1), median_b=r(np.median(b), 1),
                n_a=int(len(a)), n_b=int(len(b)))

def chi2(table):
    chi, p, dof, _ = stats.chi2_contingency(table)
    n = table.values.sum()
    k = min(table.shape) - 1
    return dict(chi2=r(chi, 1), p=float(p), dof=int(dof),
                cramers_v=r(np.sqrt(chi / (n * k)), 3), n=int(n))

tests = {}
groups = [g.settlement_days for _, g in S.groupby("claim_type")]
h, p = stats.kruskal(*groups)
n_all = len(S)
tests["claim_type_kruskal"] = dict(
    h=r(h, 1), p=float(p), epsilon_squared=r(h / (n_all - 1), 3),
    note="settlement days by claim type")
groups = [g.settlement_days for _, g in S.groupby("region")]
h, p = stats.kruskal(*groups)
tests["region_kruskal"] = dict(h=r(h, 1), p=float(p),
                               epsilon_squared=r(h / (n_all - 1), 3),
                               note="settlement days by region")
ev_ok = S[S.evidence_complete]; ev_bad = S[~S.evidence_complete]
tests["evidence_settlement_mw"] = mw(ev_bad.settlement_days, ev_ok.settlement_days)
tests["evidence_settlement_mw"]["note"] = "incomplete vs complete inspection evidence"
rev_table = pd.crosstab(S.evidence_complete, S.estimate_revisions > 0)
tests["evidence_revision_chi2"] = chi2(rev_table)
tests["evidence_revision_chi2"].update(
    revision_rate_complete_pct=r((ev_ok.estimate_revisions > 0).mean() * 100, 1),
    revision_rate_incomplete_pct=r((ev_bad.estimate_revisions > 0).mean() * 100, 1),
    supplementary_rate_complete_pct=r(ev_ok.supplementary_claim.mean() * 100, 1),
    supplementary_rate_incomplete_pct=r(ev_bad.supplementary_claim.mean() * 100, 1))
imp = S[S.parts_availability == "import"]; stock = S[S.parts_availability == "in_stock"]
tests["parts_import_mw"] = mw(imp.settlement_days, stock.settlement_days)
tests["parts_import_mw"]["note"] = "import parts vs in-stock parts (all routes)"
repair = S[S.settlement_route == "repair"]
tests["parts_import_repair_mw"] = mw(
    repair[repair.parts_availability == "import"].stage_parts_wait,
    repair[repair.parts_availability == "in_stock"].stage_parts_wait)
tests["parts_import_repair_mw"]["note"] = "parts-wait stage, repair route only"
tests["ramadan_inspection_mw"] = mw(S[S.is_ramadan].stage_inspection_wait,
                                    S[~S.is_ramadan].stage_inspection_wait)
tests["ramadan_inspection_mw"]["note"] = "inspection wait, Ramadan vs other months"
tests["channel_breach_chi2"] = chi2(pd.crosstab(
    S[S.channel != "unknown"].channel, S[S.channel != "unknown"].sla_breach))
tests["channel_breach_chi2"]["note"] = "SLA breach by intake channel"
tests["tier_queue_mw"] = mw(
    repair[repair.workshop_tier == "dealer"].stage_workshop_queue,
    repair[repair.workshop_tier == "independent"].stage_workshop_queue)
tests["tier_queue_mw"]["note"] = "workshop queue, dealer vs independent (repair)"

# --- Driver model: P(SLA breach), process features known by approval ---
# Main repair queue only: glass runs a separate fast-track clock and
# total-loss/cash skip the workshop, so they are managed outside this model.
feat = S[(S.settlement_route == "repair") & (S.channel != "unknown")
         & (S.claim_type.isin(["own_damage", "third_party_property"]))].copy()
feat["claim_type"] = pd.Categorical(
    feat.claim_type,
    categories=["own_damage", "third_party_property"])
feat["revision_any"] = (feat.estimate_revisions > 0).astype(int)
feat["evidence_complete"] = feat.evidence_complete.astype(int)
feat["docs_incomplete_at_fnol"] = feat.docs_incomplete_at_fnol.astype(int)
feat["is_ramadan"] = feat.is_ramadan.astype(int)
feat["is_summer"] = feat.is_summer.astype(int)
cat_cols = ["claim_type", "channel", "region", "workshop_tier",
            "parts_availability", "amount_band"]
num_cols = ["stage_inspection_wait", "inspection_capacity_util",
            "workshop_queue_at_entry", "evidence_complete",
            "docs_incomplete_at_fnol", "revision_any", "is_ramadan", "is_summer"]
X = pd.get_dummies(feat[cat_cols + num_cols], columns=cat_cols,
                   drop_first=True, dtype=float)
y = feat.sla_breach.astype(int)
X_tr, X_te, y_tr, y_te = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y)
scaler = StandardScaler().fit(X_tr[num_cols])
X_tr_s, X_te_s = X_tr.copy(), X_te.copy()
X_tr_s[num_cols] = scaler.transform(X_tr[num_cols])
X_te_s[num_cols] = scaler.transform(X_te[num_cols])
model = LogisticRegression(max_iter=1000).fit(X_tr_s, y_tr)
pred = model.predict_proba(X_te_s)[:, 1]
auc = roc_auc_score(y_te, pred)
# Decile lift on held-out set (early-warning usefulness).
dec = pd.DataFrame({"pred": pred, "y": y_te.values})
dec["decile"] = pd.qcut(dec.pred.rank(method="first"), 10, labels=False)
lift = dec.groupby("decile").y.mean()
odds = sorted(
    [dict(feature=f, odds_ratio=r(np.exp(c), 3)) for f, c in
     zip(X.columns, model.coef_[0])],
    key=lambda d: -abs(np.log(d["odds_ratio"])))
driver_model = dict(
    target="SLA breach (30-day stated internal target), settled repair-route own-damage and third-party property claims",
    prediction_point="estimate approval; only process features known by then "
                     "(no later stage durations, no supplementary claim)",
    train_n=int(len(X_tr)), test_n=int(len(X_te)),
    breach_prevalence_pct=r(y.mean() * 100, 1),
    held_out_auc=r(auc, 3), brier=r(brier_score_loss(y_te, pred), 3),
    top_decile_breach_pct=r(lift.iloc[-1] * 100, 1),
    bottom_decile_breach_pct=r(lift.iloc[0] * 100, 1),
    odds_ratios=odds,
    note="numeric features standardised (OR per 1 SD); categorical OR vs "
         "dropped reference level; association under the simulated process, "
         "not causal effects for any real insurer")

# --- Scenarios (labelled assumptions; settled claims, annualised) ---
annual_claims = len(S) / 2.0  # 24 months of accidents
annual_amount = S.claim_amount_sar.sum() / 2.0

def scenario(name, stage_multipliers, annual_cost, assumption):
    new_days = S.settlement_days.copy()
    for stage, mult in stage_multipliers.items():
        if callable(mult):
            new_days = new_days - S[stage] + S[stage] * mult(S)
        else:
            new_days = new_days - S[stage] * (1 - mult)
    breach = (new_days > S.sla_days).mean() * 100
    base_breach = S.sla_breach.mean() * 100
    avoided_per_year = max(base_breach - breach, 0) / 100 * annual_claims
    return dict(
        name=name, assumption=assumption,
        median_days=r(new_days.median(), 1),
        p90_days=r(new_days.quantile(0.90), 1),
        sla_breach_pct=r(breach, 1),
        breach_change_pp=r(breach - base_breach, 1),
        median_days_saved=r(S.settlement_days.median() - new_days.median(), 1),
        annual_cost_sar=int(round(annual_cost)),
        cost_per_claim_sar=r(annual_cost / annual_claims, 0),
        breaches_avoided_per_year=r(avoided_per_year, 0),
        cost_per_breach_avoided_sar=(
            int(round(annual_cost / avoided_per_year)) if avoided_per_year > 0 else None),
    )

parts_mult = lambda g: np.where(g.parts_availability == "import", 0.55,
                                np.where(g.parts_availability == "regional", 0.60, 1.0))
scenarios = [
    dict(name="Current process (simulated baseline)",
         assumption="No change", median_days=kpis["median_days"],
         p90_days=kpis["p90_days"], sla_breach_pct=kpis["sla_breach_pct"],
         breach_change_pp=0.0, median_days_saved=0.0, annual_cost_sar=0,
         cost_per_claim_sar=0, breaches_avoided_per_year=0,
         cost_per_breach_avoided_sar=None),
    scenario("Add inspection capacity (+6 inspectors)",
             {"stage_inspection_wait": 0.65}, 6 * 15_000 * 12,
             "Inspection wait -35%; 6 inspectors at SAR 15,000/month fully loaded"),
    scenario("Digital estimate approval",
             {"stage_approval": 0.55}, 450_000,
             "Approval stage -45% (straight-through low-value approvals, "
             "photo-evidence checklist); SAR 450k/yr platform + training"),
    scenario("Parts pre-ordering at estimate approval",
             {"stage_parts_wait": parts_mult},
             0.012 * annual_amount + 200_000,
             "Parts wait -40% regional / -45% import; inventory carrying "
             "1.2% of annual claim amount + SAR 200k logistics"),
    scenario("Workshop slot booking",
             {"stage_workshop_queue": 0.70}, 300_000,
             "Workshop queue -30% (booked slots at approval, queue "
             "visibility); SAR 300k/yr system + network management"),
    scenario("Combined programme (all four levers)",
             {"stage_inspection_wait": 0.65, "stage_approval": 0.55,
              "stage_parts_wait": parts_mult, "stage_workshop_queue": 0.70},
             (6 * 15_000 * 12 + 450_000 + 0.012 * annual_amount + 200_000
              + 300_000) * 0.95,
             "All stage effects above, combined cost with 5% shared-overhead saving"),
]

# --- Real published block (transcribed values, kept separate) ---
def pub_val(metric_part, period):
    row = pub[pub.metric.str.contains(metric_part, case=False)
              & (pub.period.astype(str) == str(period))]
    return float(row.value.iloc[0]) if len(row) else None

real = dict(
    rows=int(len(pub)),
    secondary_rows=int(pub.verification.str.contains("secondary").sum()),
    motor_2025=dict(
        gwp_sar_bn=pub_val("Motor gross written premiums", 2025),
        gwp_growth_pct=pub_val("Motor GWP growth", 2025),
        insured_vehicles_m=pub_val("Insured vehicles", 2025),
        net_combined_ratio_pct=pub_val("Motor net combined ratio", 2025),
        net_combined_ratio_2024_pct=pub_val("Motor net combined ratio", 2024),
        gross_claims_ratio_pct=pub_val("Motor gross claims ratio", 2025),
        expense_ratio_pct=pub_val("Motor attributable expense ratio", 2025),
        claims_sar_bn=pub_val("Motor insurance claims", 2025),
        tpl_share_pct=pub_val("Third-party liability share", 2025),
        comprehensive_share_pct=pub_val("Comprehensive share of insured", 2025),
        severity_change_pct=pub_val("average claims severity", "2025 vs 2024"),
    ),
    complaints_2025=dict(
        total_more_than=int(pub_val("Total insurance complaints", 2025)),
        motor_per_10k=pub_val("Motor complaint intensity", 2025),
        health_per_10k=pub_val("Health complaint intensity", 2025),
        claims_related_share_pct=pub_val("Claims-related share", 2025),
        monthly_jan_approx=int(pub_val("Monthly complaints volume January", "2025-01")),
        monthly_dec_approx=int(pub_val("Monthly complaints volume December", "2025-12")),
    ),
    q1_2026=dict(
        motor_net_combined_ratio_pct=pub_val("Motor net combined ratio", "2026-Q1"),
        motor_gwp_sar_bn=pub_val("Motor gross written premiums", "2026-Q1"),
        insured_vehicles_m=pub_val("Insured vehicles", "2026-Q1"),
        motor_complaints_per_10k=pub_val("Motor complaints per 10000", "2026-Q1"),
    ),
    settlement_rules=dict(
        low_value_tp_limit_working_days=pub_val("Settlement limit third-party", "2016 instruction"),
        inspection_obligation_days=pub_val("Vehicle inspection obligation", "2016 instruction"),
        unified_policy_individual_working_days=pub_val(
            "Settlement period individual", "current policy wording as reported"),
        unified_policy_juristic_working_days=pub_val(
            "Settlement period juristic", "current policy wording as reported"),
        note="Complete-file clocks; settlement can mean an offer to repair. "
             "Unified Policy figures via secondary legal summary, flagged. "
             "Not an accident-to-payment clock and not a compliance test here.",
    ),
    najm_secondary=dict(
        accidents_growth_2025_pct=pub_val("Recorded traffic accidents growth", 2025),
        cases_per_day_low=int(pub_val("Najm cases handled daily lower", "2025-2026 reporting")),
        cases_per_day_high=int(pub_val("Najm cases handled daily upper", "2025-2026 reporting")),
        note="Trade-press reporting of Najm CEO statement; secondary, flagged.",
    ),
)

# --- Figures (SVG) ---
plt.rcParams.update({"font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False})
colors = ["#134e4a", "#0f766e", "#14b8a6", "#f59e0b", "#b45309", "#7c3aed", "#64748b"]

fig, ax = plt.subplots(figsize=(9, 4.2))
types = list(stage_by_type)
left = np.zeros(len(types))
for i, s in enumerate(STAGES):
    vals = [stage_by_type[t][STAGE_LABELS[s]] for t in types]
    ax.barh(types, vals, left=left, label=STAGE_LABELS[s], color=colors[i])
    left += np.array(vals)
ax.set_xlabel("Mean days, FNOL to payment (simulated)")
ax.set_title("Where the settlement clock goes, by claim type")
ax.legend(fontsize=8, loc="lower right", frameon=False)
fig.tight_layout(); fig.savefig(FIG / "stage_clock_by_type.svg", metadata={"Date": None}); plt.close(fig)

fig, ax = plt.subplots(figsize=(9, 4.2))
labels = [p["stage"] for p in pareto]
ax.bar(labels, [p["share_pct"] for p in pareto], color="#0f766e")
ax2 = ax.twinx()
ax2.plot(labels, [p["cumulative_pct"] for p in pareto], color="#b45309",
         marker="o", linewidth=2)
ax2.set_ylim(0, 105); ax2.set_ylabel("Cumulative share of stage-days (%)")
ax.set_ylabel("Share of all stage-days (%)")
ax.set_title("Bottleneck Pareto: share of the settlement clock by stage (simulated)")
plt.setp(ax.get_xticklabels(), rotation=22, ha="right", fontsize=8)
fig.tight_layout(); fig.savefig(FIG / "bottleneck_pareto.svg", metadata={"Date": None}); plt.close(fig)

fig, axes = plt.subplots(1, 2, figsize=(9, 4.2), sharey=True)
for ax, key, title in [(axes[0], "by_type", "By claim type"),
                       (axes[1], "by_channel", "By intake channel")]:
    for name, curve in survival[key].items():
        ax.plot(curve["days"], [s * 100 for s in curve["survival"]],
                label=name, linewidth=2)
    ax.axhline(50, color="#94a3b8", linestyle="--", linewidth=1)
    ax.set_xlabel("Days since FNOL"); ax.set_title(title)
    ax.legend(fontsize=8, frameon=False)
axes[0].set_ylabel("Claims still unsettled (%)")
fig.suptitle("Time-to-settle survival curves, Kaplan-Meier (simulated)")
fig.tight_layout(); fig.savefig(FIG / "survival_curves.svg", metadata={"Date": None}); plt.close(fig)

fig, ax = plt.subplots(figsize=(9, 4.2))
seg_labels = [f"type: {t}" for t in by_type] + [f"channel: {c}" for c in by_channel]
seg_vals = [v["sla_breach_pct"] for v in by_type.values()] + \
           [v["sla_breach_pct"] for v in by_channel.values()]
ax.barh(seg_labels, seg_vals, color="#b45309")
ax.set_xlabel("SLA breach % vs stated internal targets (simulated)")
ax.set_title("SLA breach by claim type and intake channel")
fig.tight_layout(); fig.savefig(FIG / "sla_breach_segments.svg", metadata={"Date": None}); plt.close(fig)

# --- Assemble results, write JSON, inject dashboard ---
results = dict(
    project="Motor Claims Settlement Clock",
    data_labelling="Published aggregates real (flagged per row); claim-level "
                   "operations layer simulated, 12,000 fictional claims, "
                   "accidents Jan 2024-Dec 2025, seed 42",
    cleaning_log=log,
    sla_assumptions=dict(targets_calendar_days_fnol_to_payment=SLA,
                         complete_file_proxy_days=21,
                         note="Stated internal operations targets for a fictional "
                              "insurer, not regulatory findings. Published "
                              "complete-file settlement rules are reported "
                              "separately in real_published."),
    real_published=real,
    simulated=dict(
        claims=int(len(df)), settled=int(len(S)), open_claims=kpis["open_claims"],
        period="accidents Jan 2024-Dec 2025, followed to 31 Jan 2026",
        kpis=kpis, by_type=by_type, by_channel=by_channel,
        by_region=by_region, by_route=by_route,
        stage_decomposition=stage_rows, bottleneck_pareto=pareto,
        stage_by_type_mean_days=stage_by_type,
        survival=survival, tests=tests, driver_model=driver_model,
        scenarios=scenarios,
        rework=dict(
            revision_any_pct=r((S.estimate_revisions > 0).mean() * 100, 1),
            supplementary_pct=r(S.supplementary_claim.mean() * 100, 1),
            evidence_complete_pct=r(S.evidence_complete.mean() * 100, 1),
            docs_incomplete_pct=r(S.docs_incomplete_at_fnol.mean() * 100, 1),
        ),
    ),
)
(ROOT / "reports/results.json").write_text(
    json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
dash = ROOT / "dashboard/index.html"
if dash.exists():
    html = dash.read_text(encoding="utf-8")
    html_new = re.sub(r"const DATA = .*?;\n",
                      "const DATA = " + json.dumps(results, ensure_ascii=False) + ";\n",
                      html, count=1, flags=re.S)
    dash.write_text(html_new, encoding="utf-8")

print("\n=== Motor Claims Settlement Clock (SIMULATED layer) ===")
print(f"claims {len(df)} settled {len(S)} open {kpis['open_claims']}")
print(f"median FNOL->payment {kpis['median_days']}d "
      f"(95% CI {kpis['median_days_ci95']}), p90 {kpis['p90_days']}d, "
      f"SLA breach {kpis['sla_breach_pct']}%")
print("stage shares:", [(p['stage'], p['share_pct']) for p in pareto])
print(f"driver model held-out AUC {driver_model['held_out_auc']}, "
      f"top-decile breach {driver_model['top_decile_breach_pct']}% vs "
      f"bottom {driver_model['bottom_decile_breach_pct']}%")
for sc in scenarios:
    print(f"  {sc['name']}: median {sc['median_days']}d, breach "
          f"{sc['sla_breach_pct']}% ({sc['breach_change_pp']:+}pp), "
          f"cost/claim SAR {sc['cost_per_claim_sar']}")
print("results.json + 4 SVG figures + dashboard data written")
