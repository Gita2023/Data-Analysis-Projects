"""
Project 01 — Construction Delay & Cost Early Warning (SIMULATED data).

Full A-to-Z analysis following docs/A_TO_Z_PROCESS.md:
  framing -> cleaning/validation -> EDA -> statistics -> regression ->
  early-warning classification -> anomaly watchlist -> dashboard export.

Every number in the README and dashboard comes from this script's output
(reports/results.json). Data is simulated (data/generate_data.py, seed 42);
no real company or project is represented.

Run from the project folder:
    python data/generate_data.py
    python notebooks/analysis.py
"""

import json
import math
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
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    mean_absolute_error,
    precision_score,
    r2_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

SEED = 42
PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_DIR / "data" / "projects_simulated.csv"
REPORTS_DIR = PROJECT_DIR / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
DASHBOARD_PATH = PROJECT_DIR / "dashboard" / "index.html"

NAVY, TEAL, SKY, AMBER, RED = "#0f2a43", "#0d9488", "#0284c7", "#d97706", "#dc2626"
plt.rcParams.update(
    {
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.edgecolor": "#cbd5e1",
        "axes.labelcolor": NAVY,
        "xtick.color": "#334155",
        "ytick.color": "#334155",
        "text.color": NAVY,
        "font.family": "DejaVu Sans",
    }
)

DRIVER_COLS = [
    "design_changes_count",
    "change_orders_count",
    "rfi_count",
    "ncr_count",
    "inspection_pass_rate",
    "material_delay_days",
    "labour_shortage_flag",
    "weather_delay_days",
    "payment_delay_days",
]
EARLY_FEATURES = [
    "progress_pct_at_midpoint",
    "spi_at_midpoint",
    "cpi_at_midpoint",
    "design_changes_count",
    "change_orders_count",
    "rfi_count",
    "ncr_count",
    "inspection_pass_rate",
    "material_delay_days",
    "labour_shortage_flag",
    "payment_delay_days",
]
LABELS = {
    "design_changes_count": "Design changes",
    "change_orders_count": "Change orders",
    "rfi_count": "RFIs",
    "ncr_count": "NCRs",
    "inspection_pass_rate": "Inspection pass rate",
    "material_delay_days": "Material delay (days)",
    "labour_shortage_flag": "Labour shortage",
    "weather_delay_days": "Weather delay (days)",
    "payment_delay_days": "Payment delay (days)",
    "progress_pct_at_midpoint": "Progress % at midpoint",
    "spi_at_midpoint": "SPI at midpoint",
    "cpi_at_midpoint": "CPI at midpoint",
}


def pct(x: float, digits: int = 1) -> str:
    return f"{100 * x:.{digits}f}%"


def wilson_ci(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson score interval for a proportion."""
    if n == 0:
        return (0.0, 0.0)
    p = successes / n
    denom = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


# ----------------------------------------------------------------------
# 1-3. Framing, loading, cleaning & validation
# ----------------------------------------------------------------------
# Decision: where should a PMO intervene this month to protect schedule/cost?
# KPIs: on-time % (delay_days<=0), over-budget % (cost_overrun_pct>0),
# median delay_pct / cost_overrun_pct, severe-delay rate (delay_pct>20%),
# cost at risk = sum of positive cost overruns in SAR.


def load_and_clean() -> tuple[pd.DataFrame, dict]:
    raw = pd.read_csv(DATA_PATH)
    log: dict = {"raw_rows": int(len(raw)), "raw_columns": int(len(raw.columns))}

    dupes = int(raw.duplicated(subset="project_id").sum())
    df = raw.drop_duplicates(subset="project_id").reset_index(drop=True)
    log["duplicate_rows_dropped"] = dupes

    log["missing_before"] = {
        c: int(v) for c, v in df.isna().sum().items() if v > 0
    }
    for col in ["inspection_pass_rate", "payment_delay_days"]:
        medians = df.groupby("sector")[col].transform("median")
        filled = int(df[col].isna().sum())
        df[col] = df[col].fillna(medians)
        log[f"imputed_{col}"] = filled

    # Contract-value outlier: IQR fence on log value (typed extra zero).
    log_value = np.log10(df["contract_value_sar"])
    q1, q3 = log_value.quantile([0.25, 0.75])
    fence = q3 + 1.5 * (q3 - q1)
    outlier_mask = log_value > fence
    log["contract_value_outliers_flagged"] = int(outlier_mask.sum())
    df["contract_value_flagged"] = outlier_mask.astype(int)
    cap = df.groupby("sector")["contract_value_sar"].transform(
        lambda s: s.quantile(0.99)
    )
    df["contract_value_sar_capped"] = np.where(
        outlier_mask, cap, df["contract_value_sar"]
    )

    # Validation — fail loudly.
    assert df["project_id"].is_unique, "project_id not unique after cleaning"
    assert df.notna().all().all(), "missing values remain after cleaning"
    assert (df["planned_duration_days"] > 0).all()
    assert (df["actual_duration_days"] > 0).all()
    assert df["inspection_pass_rate"].between(0, 1).all()
    recomputed_delay = (
        df["actual_duration_days"] - df["planned_duration_days"]
    ) / df["planned_duration_days"]
    assert np.allclose(recomputed_delay, df["delay_pct"], atol=1e-3)
    log["clean_rows"] = int(len(df))
    return df, log


# ----------------------------------------------------------------------
# 4. EDA + KPI summary
# ----------------------------------------------------------------------
def kpi_summary(df: pd.DataFrame) -> dict:
    n = len(df)
    on_time = int(df["on_time_flag"].sum())
    lo, hi = wilson_ci(on_time, n)
    cost_at_risk = float(
        ((df["actual_cost_sar"] - df["planned_cost_sar"]).clip(lower=0)).sum()
    )
    return {
        "projects": n,
        "on_time_rate": on_time / n,
        "on_time_ci95": [lo, hi],
        "late_rate": 1 - on_time / n,
        "over_budget_rate": float(df["over_budget_flag"].mean()),
        "severe_delay_rate": float(df["severe_delay_flag"].mean()),
        "median_delay_pct": float(df["delay_pct"].median()),
        "mean_delay_pct": float(df["delay_pct"].mean()),
        "delay_pct_iqr": [
            float(df["delay_pct"].quantile(0.25)),
            float(df["delay_pct"].quantile(0.75)),
        ],
        "delay_pct_p90": float(df["delay_pct"].quantile(0.90)),
        "median_delay_days": float(df["delay_days"].median()),
        "median_cost_overrun_pct": float(df["cost_overrun_pct"].median()),
        "mean_cost_overrun_pct": float(df["cost_overrun_pct"].mean()),
        "cost_at_risk_sar": cost_at_risk,
        "portfolio_contract_value_sar_capped": float(
            df["contract_value_sar_capped"].sum()
        ),
        "risk_label_counts": df["risk_label"].value_counts().to_dict(),
    }


def group_medians(df: pd.DataFrame, by: str) -> list[dict]:
    g = (
        df.groupby(by)
        .agg(
            projects=("project_id", "count"),
            median_delay_pct=("delay_pct", "median"),
            median_cost_overrun_pct=("cost_overrun_pct", "median"),
            severe_rate=("severe_delay_flag", "mean"),
            late_rate=("on_time_flag", lambda s: 1 - s.mean()),
        )
        .reset_index()
        .sort_values("median_delay_pct", ascending=False)
    )
    return [
        {
            "group": str(r[by]),
            "projects": int(r["projects"]),
            "median_delay_pct": float(r["median_delay_pct"]),
            "median_cost_overrun_pct": float(r["median_cost_overrun_pct"]),
            "severe_rate": float(r["severe_rate"]),
            "late_rate": float(r["late_rate"]),
        }
        for _, r in g.iterrows()
    ]


# ----------------------------------------------------------------------
# 5. Statistics
# ----------------------------------------------------------------------
def correlations(df: pd.DataFrame) -> list[dict]:
    rows = []
    for col in DRIVER_COLS + ["progress_pct_at_midpoint", "spi_at_midpoint", "cpi_at_midpoint"]:
        rho, p = stats.spearmanr(df[col], df["delay_pct"])
        rows.append(
            {
                "variable": col,
                "label": LABELS[col],
                "spearman_rho_delay": float(rho),
                "p_value": float(p),
            }
        )
    return sorted(rows, key=lambda r: abs(r["spearman_rho_delay"]), reverse=True)


def hypothesis_tests(df: pd.DataFrame) -> dict:
    # H0: delay_pct distribution is the same with/without labour shortage.
    a = df.loc[df["labour_shortage_flag"] == 1, "delay_pct"]
    b = df.loc[df["labour_shortage_flag"] == 0, "delay_pct"]
    u, p_mw = stats.mannwhitneyu(a, b, alternative="two-sided")
    rank_biserial = 1 - (2 * u) / (len(a) * len(b))

    # H0: delay_pct distribution is the same across sectors.
    sector_groups = [g["delay_pct"].values for _, g in df.groupby("sector")]
    h_stat, p_kw = stats.kruskal(*sector_groups)
    k, n = len(sector_groups), len(df)
    epsilon_sq = max(0.0, (h_stat - k + 1) / (n - k))  # effect size

    # H0: delay_pct distribution is the same across procurement types.
    proc_groups = [g["delay_pct"].values for _, g in df.groupby("procurement_type")]
    h2, p_kw2 = stats.kruskal(*proc_groups)
    k2 = len(proc_groups)
    epsilon_sq2 = max(0.0, (h2 - k2 + 1) / (n - k2))

    return {
        "labour_shortage_mannwhitney": {
            "n_shortage": int(len(a)),
            "n_no_shortage": int(len(b)),
            "median_delay_shortage": float(a.median()),
            "median_delay_no_shortage": float(b.median()),
            "U": float(u),
            "p_value": float(p_mw),
            "effect_size_rank_biserial": float(rank_biserial),
        },
        "sector_kruskal": {
            "H": float(h_stat),
            "p_value": float(p_kw),
            "effect_size_epsilon_sq": float(epsilon_sq),
        },
        "procurement_kruskal": {
            "H": float(h2),
            "p_value": float(p_kw2),
            "effect_size_epsilon_sq": float(epsilon_sq2),
        },
    }


# ----------------------------------------------------------------------
# 6. Modelling — regression (explain delay) + logistic early warning
# ----------------------------------------------------------------------
def regression_model(df: pd.DataFrame) -> dict:
    X, y = df[DRIVER_COLS], df["delay_pct"]
    X_tr, X_te, y_tr, y_te = train_test_split(
        X, y, test_size=0.25, random_state=SEED
    )
    model = make_pipeline(StandardScaler(), LinearRegression())
    model.fit(X_tr, y_tr)
    pred = model.predict(X_te)
    baseline_mae = mean_absolute_error(y_te, np.repeat(y_tr.median(), len(y_te)))
    coefs = model.named_steps["linearregression"].coef_
    residuals = y_te - pred
    return {
        "target": "delay_pct",
        "features": DRIVER_COLS,
        "test_r2": float(r2_score(y_te, pred)),
        "test_mae_pct_points": float(mean_absolute_error(y_te, pred) * 100),
        "baseline_mae_pct_points": float(baseline_mae * 100),
        "residual_mean": float(residuals.mean()),
        "residual_std": float(residuals.std()),
        "coefficients_per_1sd": [
            {
                "variable": c,
                "label": LABELS[c],
                "coef_delay_pct_per_1sd": float(v),
            }
            for c, v in sorted(
                zip(DRIVER_COLS, coefs), key=lambda t: abs(t[1]), reverse=True
            )
        ],
    }


def early_warning_model(df: pd.DataFrame) -> tuple[dict, pd.DataFrame]:
    X, y = df[EARLY_FEATURES], df["severe_delay_flag"]
    X_tr, X_te, y_tr, y_te = train_test_split(
        X, y, test_size=0.25, random_state=SEED, stratify=y
    )
    model = make_pipeline(
        StandardScaler(),
        LogisticRegression(max_iter=1000),
    )
    model.fit(X_tr, y_tr)
    prob_te = model.predict_proba(X_te)[:, 1]
    pred_te = (prob_te >= 0.5).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_te, pred_te).ravel()

    # Score the whole portfolio for the manager watchlist (illustrative:
    # in production only live projects at midpoint would be scored).
    scored = df.copy()
    scored["severe_delay_probability"] = model.predict_proba(X)[:, 1]
    scored["risk_band"] = pd.cut(
        scored["severe_delay_probability"],
        bins=[-0.01, 0.25, 0.55, 1.01],
        labels=["Low", "Medium", "High"],
    ).astype(str)
    median_severe_overrun = float(
        df.loc[df["severe_delay_flag"] == 1, "cost_overrun_pct"]
        .clip(lower=0)
        .median()
    )
    scored["expected_cost_at_risk_sar"] = (
        scored["severe_delay_probability"]
        * scored["contract_value_sar_capped"]
        * median_severe_overrun
    )

    metrics = {
        "target": "severe delay (delay_pct > 20%)",
        "features_early_only": EARLY_FEATURES,
        "test_projects": int(len(y_te)),
        "test_severe_projects": int(y_te.sum()),
        "accuracy": float(accuracy_score(y_te, pred_te)),
        "precision": float(precision_score(y_te, pred_te, zero_division=0)),
        "recall": float(recall_score(y_te, pred_te, zero_division=0)),
        "roc_auc": float(roc_auc_score(y_te, prob_te)),
        "confusion_matrix": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
        "baseline_accuracy_always_not_severe": float(1 - y_te.mean()),
        "risk_band_counts": scored["risk_band"].value_counts().to_dict(),
        "risk_band_thresholds": {"Low": "<25%", "Medium": "25-55%", "High": ">55%"},
        "median_severe_cost_overrun_pct": median_severe_overrun,
    }
    return metrics, scored


def anomaly_watchlist(scored: pd.DataFrame) -> list[dict]:
    """IQR outliers on delay/cost plus highest expected cost at risk."""
    def iqr_outliers(s: pd.Series) -> pd.Series:
        q1, q3 = s.quantile([0.25, 0.75])
        return s > q3 + 1.5 * (q3 - q1)

    flagged = scored[
        iqr_outliers(scored["delay_pct"]) | iqr_outliers(scored["cost_overrun_pct"])
    ]
    top_risk = scored.nlargest(10, "expected_cost_at_risk_sar")
    watch = (
        pd.concat([top_risk, flagged])
        .drop_duplicates(subset="project_id")
        .sort_values("expected_cost_at_risk_sar", ascending=False)
        .head(12)
    )
    return [
        {
            "project_id": r["project_id"],
            "region": r["region"],
            "sector": r["sector"],
            "contractor_size": r["contractor_size"],
            "risk_band": r["risk_band"],
            "severe_delay_probability": float(r["severe_delay_probability"]),
            "delay_pct": float(r["delay_pct"]),
            "cost_overrun_pct": float(r["cost_overrun_pct"]),
            "contract_value_sar": float(r["contract_value_sar_capped"]),
            "expected_cost_at_risk_sar": float(r["expected_cost_at_risk_sar"]),
            "progress_pct_at_midpoint": float(r["progress_pct_at_midpoint"]),
            "change_orders_count": int(r["change_orders_count"]),
            "ncr_count": int(r["ncr_count"]),
            "payment_delay_days": float(r["payment_delay_days"]),
        }
        for _, r in watch.iterrows()
    ]


def early_warning_triggers(df: pd.DataFrame) -> dict:
    """Median early-indicator values for severe vs non-severe projects."""
    severe = df[df["severe_delay_flag"] == 1]
    normal = df[df["severe_delay_flag"] == 0]
    cols = [
        "progress_pct_at_midpoint",
        "spi_at_midpoint",
        "cpi_at_midpoint",
        "change_orders_count",
        "ncr_count",
        "rfi_count",
        "inspection_pass_rate",
        "material_delay_days",
        "payment_delay_days",
    ]
    return {
        c: {
            "label": LABELS[c],
            "median_severe": float(severe[c].median()),
            "median_not_severe": float(normal[c].median()),
        }
        for c in cols
    }


# ----------------------------------------------------------------------
# Figures (SVG — text files, diff-able and push-friendly)
# ----------------------------------------------------------------------
def save_figures(df: pd.DataFrame, corr: list[dict], sector_rows: list[dict]) -> list[str]:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    saved = []

    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ax.hist(df["delay_pct"] * 100, bins=18, color=TEAL, edgecolor="white")
    ax.axvline(0, color=NAVY, linewidth=1.2)
    ax.axvline(20, color=RED, linestyle="--", linewidth=1.2, label="Severe delay (>20%)")
    ax.axvline(df["delay_pct"].median() * 100, color=AMBER, linestyle=":", linewidth=1.6,
               label=f"Median ({df['delay_pct'].median() * 100:.1f}%)")
    ax.set_xlabel("Schedule delay (% of planned duration)")
    ax.set_ylabel("Projects")
    ax.set_title("Delay distribution — simulated Saudi portfolio (n=160)")
    ax.legend(frameon=False)
    fig.tight_layout()
    p = FIGURES_DIR / "delay_distribution.svg"
    fig.savefig(p, format="svg", metadata={"Date": None})
    plt.close(fig)
    saved.append(str(p.relative_to(PROJECT_DIR)))

    labels = [r["group"] for r in sector_rows]
    values = [r["median_delay_pct"] * 100 for r in sector_rows]
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ax.barh(labels[::-1], values[::-1], color=SKY)
    ax.axvline(0, color=NAVY, linewidth=1.0)
    ax.set_xlabel("Median schedule delay (%)")
    ax.set_title("Median delay by sector — simulated data")
    for i, v in enumerate(values[::-1]):
        ax.text(v + 0.4, i, f"{v:.1f}%", va="center", fontsize=9)
    fig.tight_layout()
    p = FIGURES_DIR / "median_delay_by_sector.svg"
    fig.savefig(p, format="svg", metadata={"Date": None})
    plt.close(fig)
    saved.append(str(p.relative_to(PROJECT_DIR)))

    top = corr[:8]
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    colours = [RED if r["spearman_rho_delay"] > 0 else TEAL for r in top]
    ax.barh([r["label"] for r in top][::-1],
            [r["spearman_rho_delay"] for r in top][::-1], color=colours[::-1])
    ax.axvline(0, color=NAVY, linewidth=1.0)
    ax.set_xlabel("Spearman correlation with delay %")
    ax.set_title("What moves with delay? (rank correlation, simulated data)")
    fig.tight_layout()
    p = FIGURES_DIR / "delay_correlations.svg"
    fig.savefig(p, format="svg", metadata={"Date": None})
    plt.close(fig)
    saved.append(str(p.relative_to(PROJECT_DIR)))

    fig, ax = plt.subplots(figsize=(6.4, 4.6))
    ax.scatter(df["delay_pct"] * 100, df["cost_overrun_pct"] * 100,
               c=df["severe_delay_flag"], cmap=matplotlib.colors.ListedColormap([TEAL, RED]),
               alpha=0.75, edgecolors="white", linewidths=0.4)
    ax.axhline(0, color=NAVY, linewidth=0.9)
    ax.axvline(20, color=RED, linestyle="--", linewidth=1.0)
    ax.set_xlabel("Schedule delay (%)")
    ax.set_ylabel("Cost overrun (%)")
    ax.set_title("Late projects usually cost more (red = severe delay)")
    fig.tight_layout()
    p = FIGURES_DIR / "delay_vs_cost.svg"
    fig.savefig(p, format="svg", metadata={"Date": None})
    plt.close(fig)
    saved.append(str(p.relative_to(PROJECT_DIR)))
    return saved


# ----------------------------------------------------------------------
# Dashboard export — inject exact results into dashboard/index.html
# ----------------------------------------------------------------------
def histogram_bins(df: pd.DataFrame) -> list[dict]:
    counts, edges = np.histogram(df["delay_pct"] * 100, bins=12)
    return [
        {
            "label": f"{edges[i]:.0f} to {edges[i + 1]:.0f}%",
            "count": int(counts[i]),
        }
        for i in range(len(counts))
    ]


def inject_dashboard(payload: dict) -> None:
    html = DASHBOARD_PATH.read_text(encoding="utf-8")
    block = (
        "/*DATA_START*/\nconst DATA = "
        + json.dumps(payload, indent=2)
        + ";\n/*DATA_END*/"
    )
    new_html, count = re.subn(
        r"/\*DATA_START\*/.*?/\*DATA_END\*/", block, html, flags=re.DOTALL
    )
    if count != 1:
        raise RuntimeError("Dashboard DATA markers not found exactly once")
    DASHBOARD_PATH.write_text(new_html, encoding="utf-8")


def main() -> None:
    print("=" * 72)
    print("Project 01 — Construction Delay & Cost Early Warning")
    print("SIMULATED DATA — no real company or project is represented.")
    print("=" * 72)

    df, cleaning_log = load_and_clean()
    print(f"\nCleaning: {cleaning_log}")

    kpis = kpi_summary(df)
    print(
        f"\nKPIs (n={kpis['projects']}): on-time {pct(kpis['on_time_rate'])} "
        f"(95% CI {pct(kpis['on_time_ci95'][0])}-{pct(kpis['on_time_ci95'][1])}), "
        f"late {pct(kpis['late_rate'])}, over budget {pct(kpis['over_budget_rate'])}, "
        f"severe delay {pct(kpis['severe_delay_rate'])}"
    )
    print(
        f"Median delay {pct(kpis['median_delay_pct'])} "
        f"({kpis['median_delay_days']:.0f} days), "
        f"median cost overrun {pct(kpis['median_cost_overrun_pct'])}, "
        f"cost at risk SAR {kpis['cost_at_risk_sar']:,.0f}"
    )

    by_sector = group_medians(df, "sector")
    by_region = group_medians(df, "region")
    by_contractor = group_medians(df, "contractor_size")
    by_procurement = group_medians(df, "procurement_type")
    print("\nMedian delay by sector:")
    for r in by_sector:
        print(f"  {r['group']:<22} n={r['projects']:<3} {pct(r['median_delay_pct'])}")

    corr = correlations(df)
    print("\nStrongest Spearman correlations with delay %:")
    for r in corr[:5]:
        print(f"  {r['label']:<26} rho={r['spearman_rho_delay']:+.2f}  p={r['p_value']:.2g}")

    tests = hypothesis_tests(df)
    mw = tests["labour_shortage_mannwhitney"]
    print(
        f"\nLabour shortage: median delay {pct(mw['median_delay_shortage'])} vs "
        f"{pct(mw['median_delay_no_shortage'])} without "
        f"(Mann-Whitney p={mw['p_value']:.2g}, rank-biserial r={mw['effect_size_rank_biserial']:.2f})"
    )
    for name in ["sector_kruskal", "procurement_kruskal"]:
        t = tests[name]
        print(
            f"{name}: Kruskal-Wallis p={t['p_value']:.2g}, "
            f"epsilon-squared={t['effect_size_epsilon_sq']:.3f}"
        )

    regression = regression_model(df)
    print(
        f"\nRegression delay_pct: test R2={regression['test_r2']:.2f}, "
        f"MAE={regression['test_mae_pct_points']:.1f} pts vs baseline "
        f"{regression['baseline_mae_pct_points']:.1f} pts"
    )
    for c in regression["coefficients_per_1sd"][:4]:
        print(
            f"  {c['label']:<26} {c['coef_delay_pct_per_1sd'] * 100:+.1f} pts delay per +1 SD"
        )

    warning, scored = early_warning_model(df)
    print(
        f"\nEarly-warning model (severe delay >20%, early features only): "
        f"AUC={warning['roc_auc']:.2f}, precision={warning['precision']:.2f}, "
        f"recall={warning['recall']:.2f}, accuracy={warning['accuracy']:.2f} "
        f"(baseline {warning['baseline_accuracy_always_not_severe']:.2f})"
    )
    print(f"Risk bands: {warning['risk_band_counts']}")

    watchlist = anomaly_watchlist(scored)
    triggers = early_warning_triggers(df)
    figures = save_figures(df, corr, by_sector)
    print(f"\nFigures saved: {figures}")

    results = {
        "simulated_data": True,
        "seed": SEED,
        "cleaning_log": cleaning_log,
        "kpis": kpis,
        "by_sector": by_sector,
        "by_region": by_region,
        "by_contractor_size": by_contractor,
        "by_procurement_type": by_procurement,
        "correlations_with_delay": corr,
        "hypothesis_tests": tests,
        "regression": regression,
        "early_warning_model": warning,
        "early_warning_triggers": triggers,
        "watchlist": watchlist,
        "figures": figures,
    }
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    results_path = REPORTS_DIR / "results.json"
    results_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Wrote {results_path}")

    payload = {
        "kpis": kpis,
        "bySector": by_sector,
        "byRegion": by_region,
        "byContractor": by_contractor,
        "histogram": histogram_bins(df),
        "correlations": corr[:8],
        "regression": regression,
        "model": warning,
        "triggers": triggers,
        "watchlist": watchlist,
        "tests": tests,
    }
    inject_dashboard(payload)
    print(f"Injected exact results into {DASHBOARD_PATH}")
    print("\nDone. Open dashboard/index.html in any browser (works offline).")


if __name__ == "__main__":
    main()
