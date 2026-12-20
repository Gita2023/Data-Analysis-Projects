"""
Project 02 — Auto Parts Pricing & Margin Leak (SIMULATED data).

Full A-to-Z analysis following docs/A_TO_Z_PROCESS.md:
  framing -> cleaning/validation -> market price index -> ABC -> statistics
  -> win-rate (elasticity) model -> margin-leak & repricing scenarios
  -> flash-offer gate -> dashboard export.

Every number in the README and dashboard comes from this script's output
(reports/results.json). Data is simulated (data/generate_data.py, seed 42);
no real company, brand or customer is represented. Repricing impacts are
labelled scenarios under stated assumptions, never promises.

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
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split

SEED = 42
PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data"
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

MARGIN_FLOOR = 0.15        # minimum acceptable gross margin on a quote
STANDARD_DISCOUNT = 0.05   # discount allowance before it counts as leakage
# Market benchmark = independent channels. Agency/dealer carries an OEM-channel
# premium and tashleeh sells used parts; neither is like-for-like for pricing
# an aftermarket catalogue, so both are reported separately, not benchmarked.
LIKE_FOR_LIKE = ["Aftermarket chain", "Online marketplace"]


def wilson_ci(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def rank_biserial(u: float, n1: int, n2: int) -> float:
    return 1 - (2 * u) / (n1 * n2)


def save_fig(fig, name: str) -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / name, format="svg", metadata={"Date": None})
    plt.close(fig)


# ---------------------------------------------------------------- cleaning
def load_and_clean() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict]:
    log: dict = {}
    cat_raw = pd.read_csv(DATA_DIR / "parts_catalogue_simulated.csv")
    comp_raw = pd.read_csv(DATA_DIR / "competitor_prices_simulated.csv")
    quotes_raw = pd.read_csv(DATA_DIR / "quotes_simulated.csv")
    log["raw_rows"] = {
        "catalogue": int(len(cat_raw)),
        "competitor": int(len(comp_raw)),
        "quotes": int(len(quotes_raw)),
    }

    cat = cat_raw.drop_duplicates("part_id").copy()
    log["catalogue_duplicates_dropped"] = int(len(cat_raw) - len(cat))
    missing_stock = int(cat["stock_qty"].isna().sum())
    cat["stock_qty"] = cat["stock_qty"].fillna(0)  # unknown stock = cannot promise it
    log["missing_stock_set_zero"] = missing_stock

    comp = comp_raw.drop_duplicates().copy()
    log["competitor_duplicates_dropped"] = int(len(comp_raw) - len(comp))
    missing_price = int(comp["competitor_price_sar"].isna().sum())
    comp = comp.dropna(subset=["competitor_price_sar"]).copy()
    log["competitor_missing_price_dropped"] = missing_price
    # Outlier fence: price vs the SKU's own median observation.
    med = comp.groupby("part_id")["competitor_price_sar"].transform("median")
    ratio = comp["competitor_price_sar"] / med
    outliers = (ratio > 3) | (ratio < 0.2)
    log["competitor_price_outliers_dropped"] = int(outliers.sum())
    comp = comp[~outliers].copy()

    quotes = quotes_raw.drop_duplicates("quote_id").copy()
    log["quote_duplicates_dropped"] = int(len(quotes_raw) - len(quotes))
    quotes["quote_date"] = pd.to_datetime(quotes["quote_date"])
    quotes["won"] = (quotes["outcome"] == "Won").astype(int)

    assert cat["part_id"].is_unique
    assert quotes["quote_id"].is_unique
    assert (cat["list_price_sar"] > 0).all() and (cat["cost_sar"] > 0).all()
    assert quotes["part_id"].isin(cat["part_id"]).all()
    assert comp["part_id"].isin(cat["part_id"]).all()
    log["clean_rows"] = {
        "catalogue": int(len(cat)),
        "competitor": int(len(comp)),
        "quotes": int(len(quotes)),
    }
    return cat, comp, quotes, log


# ------------------------------------------------------------------- index
def market_index(cat: pd.DataFrame, comp: pd.DataFrame) -> pd.DataFrame:
    """Market price = median independent-channel competitor price (aftermarket
    chain + online). Agency premium and tashleeh used prices are reported
    separately — neither is like-for-like. Split cash vs credit."""
    lfl = comp[comp["competitor_channel"].isin(LIKE_FOR_LIKE)]
    cash = (
        lfl[lfl["payment_terms"] == "Cash"]
        .groupby("part_id")["competitor_price_sar"]
        .median()
        .rename("market_cash_sar")
    )
    credit = (
        lfl[lfl["payment_terms"] == "Credit"]
        .groupby("part_id")["competitor_price_sar"]
        .median()
        .rename("market_credit_sar")
    )
    n_obs = lfl.groupby("part_id").size().rename("market_obs")
    channel_med = (
        comp.groupby(["part_id", "competitor_channel"])["competitor_price_sar"]
        .median()
        .unstack()
    )
    sku = cat.set_index("part_id").join(cash).join(credit).join(n_obs)
    sku["market_obs"] = sku["market_obs"].fillna(0).astype(int)
    # Fallback for SKUs with no cash observation: credit median deflated by the
    # observed credit premium, else list price (index 1.0, flagged low-evidence).
    premium = float((sku["market_credit_sar"] / sku["market_cash_sar"]).median())
    fallback = sku["market_cash_sar"].isna()
    sku.loc[fallback, "market_cash_sar"] = (
        sku.loc[fallback, "market_credit_sar"] / premium
    )
    still = sku["market_cash_sar"].isna()
    sku.loc[still, "market_cash_sar"] = sku.loc[still, "list_price_sar"]
    sku["low_evidence_index"] = still | (sku["market_obs"] < 3)
    sku["price_index"] = sku["list_price_sar"] / sku["market_cash_sar"]
    sku["list_margin_pct"] = (sku["list_price_sar"] - sku["cost_sar"]) / sku["list_price_sar"]
    sku["annual_revenue_potential"] = sku["annual_demand_units"] * sku["list_price_sar"]
    sku["annual_margin_potential"] = sku["annual_demand_units"] * (
        sku["list_price_sar"] - sku["cost_sar"]
    )
    sku["price_band"] = pd.cut(
        sku["price_index"],
        bins=[0, 0.95, 1.05, 1.12, np.inf],
        labels=["Underpriced (<0.95)", "In market (0.95–1.05)", "Above market (1.05–1.12)", "Overpriced (>1.12)"],
    )
    channel_summary = {
        ch: {
            "median_price_vs_market_cash": round(
                float((channel_med[ch] / sku["market_cash_sar"]).median()), 3
            )
            if ch in channel_med
            else None,
            "observations": int((comp["competitor_channel"] == ch).sum()),
        }
        for ch in comp["competitor_channel"].unique()
    }
    return sku.reset_index(), premium, channel_summary


def abc_classification(sku: pd.DataFrame) -> pd.DataFrame:
    sku = sku.sort_values("annual_margin_potential", ascending=False).copy()
    total = sku["annual_margin_potential"].clip(lower=0).sum()
    sku["cum_margin_share"] = sku["annual_margin_potential"].clip(lower=0).cumsum() / total
    sku["abc_class"] = np.where(
        sku["cum_margin_share"] <= 0.70, "A", np.where(sku["cum_margin_share"] <= 0.90, "B", "C")
    )
    return sku


# -------------------------------------------------------------------- main
def main() -> None:
    cat, comp, quotes, cleaning_log = load_and_clean()
    sku, credit_premium, channel_summary = market_index(cat, comp)
    sku = abc_classification(sku)

    q = quotes.merge(
        sku[["part_id", "category", "brand_tier", "abc_class", "cost_sar",
             "list_price_sar", "market_cash_sar", "price_index"]],
        on="part_id", how="left", suffixes=("", "_sku"),
    )
    q["quote_price_index"] = q["quoted_price_sar"] / q["market_cash_sar"]
    q["quote_value"] = q["quoted_price_sar"] * q["quantity"]
    q["gross_profit"] = (q["quoted_price_sar"] - q["cost_sar"]) * q["quantity"]
    won_q = q[q["won"] == 1]
    lost_q = q[q["won"] == 0]

    # ---------------------------------------------------------------- KPIs
    n_quotes, n_won = len(q), int(q["won"].sum())
    win_rate = n_won / n_quotes
    win_ci = wilson_ci(n_won, n_quotes)
    won_revenue = float(won_q["quote_value"].sum())
    won_profit = float(won_q["gross_profit"].sum())
    avg_margin_won = won_profit / won_revenue
    # Margin leak components (kept separate to avoid double counting):
    excess_discount = (won_q["discount_pct"] - STANDARD_DISCOUNT).clip(lower=0)
    discount_leakage = float((excess_discount * won_q["list_price_sar"] * won_q["quantity"]).sum())
    floor_price = won_q["cost_sar"] / (1 - MARGIN_FLOOR)
    below_floor = won_q[won_q["quoted_price_sar"] < floor_price]
    below_floor_shortfall = float(
        ((floor_price.loc[below_floor.index] - below_floor["quoted_price_sar"])
         * below_floor["quantity"]).sum()
    )
    lost_value = float(lost_q["quote_value"].sum())
    lost_by_reason = (
        lost_q.groupby("lost_reason")["quote_value"].agg(["sum", "count"])
        .sort_values("sum", ascending=False)
    )
    band_counts = sku["price_band"].value_counts()
    kpis = {
        "skus": int(len(sku)),
        "competitor_observations": int(len(comp)),
        "quotes": int(n_quotes),
        "win_rate": round(win_rate, 4),
        "win_rate_ci95": [round(win_ci[0], 4), round(win_ci[1], 4)],
        "won_revenue_sar": round(won_revenue),
        "won_gross_profit_sar": round(won_profit),
        "avg_margin_won_pct": round(avg_margin_won, 4),
        "discount_leakage_beyond_5pct_sar": round(discount_leakage),
        "below_floor_won_quotes": int(len(below_floor)),
        "below_floor_shortfall_sar": round(below_floor_shortfall),
        "lost_quote_value_sar": round(lost_value),
        "credit_price_premium": round(credit_premium, 4),
        "skus_underpriced_pct": round(float((sku["price_index"] < 0.95).mean()), 4),
        "skus_in_market_pct": round(float(sku["price_index"].between(0.95, 1.05).mean()), 4),
        "skus_overpriced_pct": round(float((sku["price_index"] > 1.12).mean()), 4),
        "median_price_index": round(float(sku["price_index"].median()), 3),
        "low_evidence_index_skus": int(sku["low_evidence_index"].sum()),
    }

    # ------------------------------------------------------------- ABC view
    abc_summary = {}
    for cls in ["A", "B", "C"]:
        part = sku[sku["abc_class"] == cls]
        abc_summary[cls] = {
            "skus": int(len(part)),
            "sku_share": round(len(part) / len(sku), 3),
            "margin_potential_share": round(
                float(part["annual_margin_potential"].clip(lower=0).sum()
                      / sku["annual_margin_potential"].clip(lower=0).sum()), 3),
            "median_price_index": round(float(part["price_index"].median()), 3),
            "stock_value_sar": round(float((part["stock_qty"] * part["cost_sar"]).sum())),
        }

    # ------------------------------------------------------------ statistics
    rho, rho_p = stats.spearmanr(q["quote_price_index"], q["won"])
    # Win rate by quoted price band
    q["quote_band"] = pd.cut(
        q["quote_price_index"],
        bins=[0, 0.90, 0.97, 1.03, 1.10, np.inf],
        labels=["<0.90", "0.90–0.97", "0.97–1.03", "1.03–1.10", ">1.10"],
    )
    win_by_band = q.groupby("quote_band", observed=True)["won"].agg(["mean", "count"])
    # Mann-Whitney: margin on won quotes, cash vs credit
    cash_m = won_q.loc[won_q["payment_terms"] == "Cash", "margin_pct"]
    credit_m = won_q.loc[won_q["payment_terms"] == "Credit", "margin_pct"]
    u1, p1 = stats.mannwhitneyu(cash_m, credit_m, alternative="two-sided")
    # Mann-Whitney: discount on won vs lost quotes
    u2, p2 = stats.mannwhitneyu(
        won_q["discount_pct"], lost_q["discount_pct"], alternative="two-sided"
    )
    # Chi-square: lost reason by customer segment
    ct = pd.crosstab(lost_q["customer_segment"], lost_q["lost_reason"])
    chi2, chi_p, _, _ = stats.chi2_contingency(ct)
    cramers_v = math.sqrt(chi2 / (ct.values.sum() * (min(ct.shape) - 1)))
    # Cash vs credit win rates
    terms_win = q.groupby("payment_terms")["won"].agg(["mean", "count"])
    stock_win = q.groupby("stock_available")["won"].agg(["mean", "count"])
    seg_win = q.groupby("customer_segment").agg(
        win_rate=("won", "mean"), quotes=("won", "size"),
        median_discount=("discount_pct", "median"),
    )
    statistics_out = {
        "spearman_price_index_vs_won": {"rho": round(float(rho), 3), "p": float(rho_p)},
        "win_rate_by_quote_price_band": {
            str(k): {"win_rate": round(float(v["mean"]), 3), "quotes": int(v["count"])}
            for k, v in win_by_band.iterrows()
        },
        "mannwhitney_margin_cash_vs_credit_won": {
            "median_cash": round(float(cash_m.median()), 4),
            "median_credit": round(float(credit_m.median()), 4),
            "p": float(p1),
            "rank_biserial_r": round(float(rank_biserial(u1, len(cash_m), len(credit_m))), 3),
        },
        "mannwhitney_discount_won_vs_lost": {
            "median_won": round(float(won_q["discount_pct"].median()), 4),
            "median_lost": round(float(lost_q["discount_pct"].median()), 4),
            "p": float(p2),
            "rank_biserial_r": round(float(rank_biserial(u2, len(won_q), len(lost_q))), 3),
        },
        "chi_square_lost_reason_by_segment": {
            "chi2": round(float(chi2), 1), "p": float(chi_p),
            "cramers_v": round(float(cramers_v), 3),
        },
        "win_rate_by_terms": {
            str(k): {"win_rate": round(float(v["mean"]), 3), "quotes": int(v["count"])}
            for k, v in terms_win.iterrows()
        },
        "win_rate_by_stock": {
            str(k): {"win_rate": round(float(v["mean"]), 3), "quotes": int(v["count"])}
            for k, v in stock_win.iterrows()
        },
        "by_segment": {
            str(k): {
                "win_rate": round(float(v["win_rate"]), 3),
                "quotes": int(v["quotes"]),
                "median_discount": round(float(v["median_discount"]), 4),
            }
            for k, v in seg_win.iterrows()
        },
    }

    # ------------------------------------------------- win model / elasticity
    feats = pd.DataFrame(
        {
            "price_index_x10": (q["quote_price_index"] - 1.0) * 10,  # per +10% vs market
            "discount_x10": q["discount_pct"] * 10,                  # per +10pts discount
            "credit": (q["payment_terms"] == "Credit").astype(int),
            "stock_available": q["stock_available"].astype(int),
            "delivery_days": q["delivery_days_promised"],
            "fleet": (q["customer_segment"] == "Fleet").astype(int),
            "retail": (q["customer_segment"] == "Retail").astype(int),
            "insurer": (q["customer_segment"] == "Insurer").astype(int),
        }
    )
    X_train, X_test, y_train, y_test = train_test_split(
        feats, q["won"], test_size=0.25, random_state=SEED, stratify=q["won"]
    )
    model = LogisticRegression(max_iter=1000, C=1.0)
    model.fit(X_train, y_train)
    pred_p = model.predict_proba(X_test)[:, 1]
    pred = (pred_p >= 0.5).astype(int)
    baseline_acc = max(y_test.mean(), 1 - y_test.mean())
    odds = {
        name: round(float(math.exp(coef)), 3)
        for name, coef in zip(feats.columns, model.coef_[0])
    }
    # Log-log elasticity from banded win rates (ecological, caveated).
    band_mid = np.array([0.86, 0.935, 1.0, 1.065, 1.16])
    band_win = win_by_band["mean"].to_numpy()
    slope, intercept, r_val, p_val, _ = stats.linregress(np.log(band_mid), np.log(band_win))
    model_out = {
        "held_out_roc_auc": round(float(roc_auc_score(y_test, pred_p)), 3),
        "held_out_accuracy": round(float(accuracy_score(y_test, pred)), 3),
        "baseline_accuracy": round(float(baseline_acc), 3),
        "held_out_precision": round(float(precision_score(y_test, pred)), 3),
        "held_out_recall": round(float(recall_score(y_test, pred)), 3),
        "confusion_matrix": confusion_matrix(y_test, pred).tolist(),
        "odds_ratios": odds,
        "odds_ratio_notes": {
            "price_index_x10": "per +10% quoted price vs market",
            "discount_x10": "per +10 points of discount (price held in index)",
            "credit": "credit vs cash terms",
            "stock_available": "in stock vs not",
            "delivery_days": "per extra promised day",
        },
        "banded_log_log_elasticity": {
            "elasticity": round(float(slope), 2),
            "r": round(float(r_val), 3),
            "p": float(p_val),
            "caveat": "Ecological estimate from 5 price bands; use the logistic model for quote-level decisions.",
        },
    }

    # ------------------------------------------------------ margin leak cuts
    won_q = won_q.copy()
    won_q["leakage_sar"] = (
        (won_q["discount_pct"] - STANDARD_DISCOUNT).clip(lower=0)
        * won_q["list_price_sar"] * won_q["quantity"]
    )
    leak_by_category = won_q.groupby("category")["leakage_sar"].sum().sort_values(ascending=False)
    leak_by_segment = won_q.groupby("customer_segment")["leakage_sar"].sum().sort_values(ascending=False)
    leak_by_abc = won_q.groupby("abc_class")["leakage_sar"].sum().sort_values(ascending=False)
    lost_reason_out = {
        str(k): {"value_sar": round(float(v["sum"])), "quotes": int(v["count"]),
                 "share_of_lost_value": round(float(v["sum"] / lost_value), 3)}
        for k, v in lost_by_reason.iterrows()
    }

    # ------------------------------------------------------ repricing actions
    quote_stats = q.groupby("part_id").agg(
        quotes=("won", "size"), win_rate=("won", "mean"),
        won_revenue=("quote_value", lambda s: s[q.loc[s.index, "won"] == 1].sum()),
    )
    sku2 = sku.set_index("part_id").join(quote_stats)
    sku2["quotes"] = sku2["quotes"].fillna(0).astype(int)

    # Raise: priced well below market, stocked, real demand. Scenario: move
    # list to 0.98x market, keep 85% of annual demand (volume-risk haircut).
    raise_c = sku2[
        (sku2["price_index"] < 0.92) & (sku2["stock_qty"] > 0)
        & (sku2["annual_demand_units"] >= 60)
    ].copy()
    raise_c["new_price"] = 0.98 * raise_c["market_cash_sar"]
    raise_c["scenario_gain_sar"] = (
        (raise_c["new_price"] - raise_c["list_price_sar"])
        * raise_c["annual_demand_units"] * 0.85
    )
    raise_c = raise_c.sort_values("scenario_gain_sar", ascending=False).head(10)

    # Cut: priced well above market with weak win rate. Scenario: move list
    # to 1.03x market; expected win uplift from the logistic model applied to
    # that SKU's historical quotes at the new index (discount unchanged).
    cut_c = sku2[
        (sku2["price_index"] > 1.12) & (sku2["quotes"] >= 5)
        & (sku2["win_rate"] < win_rate) & (sku2["stock_qty"] > 0)
    ].copy()
    cut_rows = []
    for part_id, row in cut_c.iterrows():
        hist = q[q["part_id"] == part_id]
        f = feats.loc[hist.index].copy()
        new_index = (1.03 * row["market_cash_sar"] * (1 - hist["discount_pct"])) / row["market_cash_sar"]
        f_new = f.copy()
        f_new["price_index_x10"] = (new_index - 1.0) * 10
        uplift = float(model.predict_proba(f_new)[:, 1].mean() - model.predict_proba(f)[:, 1].mean())
        expected_extra_margin = float(
            (uplift * hist["quantity"] * (1.03 * row["market_cash_sar"] * (1 - hist["discount_pct"]) - row["cost_sar"])).sum()
        )
        cut_rows.append(
            {
                "part_id": part_id, "category": row["category"],
                "abc_class": row["abc_class"],
                "price_index": round(float(row["price_index"]), 2),
                "list_price_sar": round(float(row["list_price_sar"]), 2),
                "market_cash_sar": round(float(row["market_cash_sar"]), 2),
                "suggested_price_sar": round(float(1.03 * row["market_cash_sar"]), 2),
                "quotes": int(row["quotes"]),
                "win_rate": round(float(row["win_rate"]), 3),
                "stock_qty": int(row["stock_qty"]),
                "scenario_win_uplift_pts": round(uplift * 100, 1),
                "scenario_extra_margin_on_hist_quotes_sar": round(expected_extra_margin),
            }
        )
    cut_rows = sorted(
        cut_rows, key=lambda r: r["scenario_extra_margin_on_hist_quotes_sar"], reverse=True
    )[:10]
    raise_rows = [
        {
            "part_id": pid, "category": r["category"], "abc_class": r["abc_class"],
            "price_index": round(float(r["price_index"]), 2),
            "list_price_sar": round(float(r["list_price_sar"]), 2),
            "market_cash_sar": round(float(r["market_cash_sar"]), 2),
            "suggested_price_sar": round(float(r["new_price"]), 2),
            "annual_demand_units": int(r["annual_demand_units"]),
            "stock_qty": int(r["stock_qty"]),
            "scenario_annual_gain_sar": round(float(r["scenario_gain_sar"])),
        }
        for pid, r in raise_c.iterrows()
    ]

    # -------------------------------------------------------- flash-offer gate
    # Thresholds read off the analysis: win rate collapses above index ~1.10,
    # margin floor 15%, discounts beyond 5% are where leakage concentrates.
    flash_gate = [
        {"rule": "Margin floor", "test": "Quoted margin after discount >= 15%",
         "why": f"{len(below_floor)} won quotes broke the floor, shortfall SAR {below_floor_shortfall:,.0f}"},
        {"rule": "Price-index ceiling", "test": "Quoted price index vs market cash median <= 1.10",
         "why": "Win rate in the >1.10 band is the lowest of all bands (see win-by-band)"},
        {"rule": "Discount cap by class", "test": "A-class <= 8%, B <= 12%, C <= 15% without manager approval",
         "why": "Leakage concentrates where discount exceeds the 5% standard allowance"},
        {"rule": "Stock cover", "test": "Flash offer only if stock cover >= 2 months or lead time <= 7 days",
         "why": "Out-of-stock quotes win far less and create delivery promises that fail"},
        {"rule": "Credit pricing", "test": "Credit quotes priced at cash price x (1 + credit premium), never cash price on credit terms",
         "why": f"Observed market credit premium is {(credit_premium - 1) * 100:.1f}%"},
        {"rule": "Expiry", "test": "Every flash offer carries an end date <= 14 days and a quantity cap",
         "why": "Open-ended discounts become the new list price and reset customer expectations"},
    ]

    # ---------------------------------------------------------------- figures
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ax.hist(sku["price_index"].clip(0.6, 1.5), bins=28, color=TEAL, edgecolor="white")
    ax.axvline(1.0, color=NAVY, linestyle="--", label="Market median (1.00)")
    ax.axvline(0.95, color=AMBER, linestyle=":", label="Underpriced < 0.95")
    ax.axvline(1.12, color=RED, linestyle=":", label="Overpriced > 1.12")
    ax.set_xlabel("List price index vs market cash median")
    ax.set_ylabel("SKUs")
    ax.set_title("Price position of 400 SKUs vs market (simulated)")
    ax.legend(frameon=False, fontsize=8)
    save_fig(fig, "price_index_distribution.svg")

    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    bands = [str(b) for b in win_by_band.index]
    ax.bar(bands, win_by_band["mean"] * 100, color=[TEAL, TEAL, SKY, AMBER, RED])
    for i, (rate, n) in enumerate(zip(win_by_band["mean"], win_by_band["count"])):
        ax.text(i, rate * 100 + 1.2, f"{rate * 100:.0f}%\nn={int(n)}", ha="center", fontsize=8)
    ax.set_ylabel("Quote win rate %")
    ax.set_xlabel("Quoted price index band (quoted price / market cash median)")
    ax.set_title("Win rate collapses as quoted price rises above market (simulated)")
    ax.set_ylim(0, max(win_by_band["mean"] * 100) * 1.25)
    save_fig(fig, "win_rate_by_price_band.svg")

    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    reasons = lost_by_reason.index.tolist()
    ax.barh(reasons[::-1], (lost_by_reason["sum"] / 1000).tolist()[::-1], color=NAVY)
    ax.set_xlabel("Lost quote value (SAR thousands)")
    ax.set_title("Where lost-quote value goes, by reason (simulated)")
    save_fig(fig, "lost_value_by_reason.svg")

    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    leak_plot = leak_by_category.sort_values()
    ax.barh(leak_plot.index, leak_plot.values / 1000, color=AMBER)
    ax.set_xlabel("Discount leakage beyond 5% allowance, won quotes (SAR thousands)")
    ax.set_title("Margin leakage by category (simulated)")
    save_fig(fig, "margin_leak_by_category.svg")

    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    labels = ["Cash\nwin rate", "Credit\nwin rate", "In stock\nwin rate", "Out of stock\nwin rate"]
    values = [
        terms_win.loc["Cash", "mean"] * 100, terms_win.loc["Credit", "mean"] * 100,
        stock_win.loc[True, "mean"] * 100, stock_win.loc[False, "mean"] * 100,
    ]
    ax.bar(labels, values, color=[SKY, TEAL, TEAL, RED])
    for i, v in enumerate(values):
        ax.text(i, v + 1.2, f"{v:.0f}%", ha="center", fontsize=9)
    ax.set_ylabel("Quote win rate %")
    ax.set_title("Credit terms and stock availability win quotes (simulated)")
    ax.set_ylim(0, max(values) * 1.25)
    save_fig(fig, "win_rate_terms_stock.svg")

    # ---------------------------------------------------------------- payload
    payload = {
        "meta": {
            "project": "02 — Auto Parts Pricing & Margin Leak",
            "data": "SIMULATED (seed 42). No real company, brand or customer is represented.",
            "seed": SEED,
        },
        "cleaning_log": cleaning_log,
        "kpis": kpis,
        "channel_summary": channel_summary,
        "price_bands": {str(k): int(v) for k, v in band_counts.items()},
        "abc_summary": abc_summary,
        "statistics": statistics_out,
        "model": model_out,
        "lost_by_reason": lost_reason_out,
        "leak_by_category_sar": {str(k): round(float(v)) for k, v in leak_by_category.items()},
        "leak_by_segment_sar": {str(k): round(float(v)) for k, v in leak_by_segment.items()},
        "leak_by_abc_sar": {str(k): round(float(v)) for k, v in leak_by_abc.items()},
        "repricing_raise_candidates": raise_rows,
        "repricing_cut_candidates": cut_rows,
        "flash_offer_gate": flash_gate,
    }
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    (REPORTS_DIR / "results.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    inject_dashboard(payload)

    print("=" * 72)
    print("Project 02 — Auto Parts Pricing & Margin Leak (SIMULATED data)")
    print("=" * 72)
    print(f"SKUs {kpis['skus']} | competitor obs {kpis['competitor_observations']:,} | quotes {kpis['quotes']:,}")
    print(f"Win rate {win_rate:.1%} (95% CI {win_ci[0]:.1%}–{win_ci[1]:.1%}) | avg margin won {avg_margin_won:.1%}")
    print(f"Won revenue SAR {won_revenue:,.0f} | gross profit SAR {won_profit:,.0f}")
    print(f"Discount leakage beyond 5%: SAR {discount_leakage:,.0f} | below-floor shortfall SAR {below_floor_shortfall:,.0f} ({len(below_floor)} quotes)")
    print(f"Lost quote value SAR {lost_value:,.0f} | top reason: {lost_by_reason.index[0]}")
    print(f"Price index median {kpis['median_price_index']} | underpriced {kpis['skus_underpriced_pct']:.0%} | overpriced {kpis['skus_overpriced_pct']:.0%}")
    print(f"Win model AUC {model_out['held_out_roc_auc']} | accuracy {model_out['held_out_accuracy']} vs baseline {model_out['baseline_accuracy']}")
    print(f"Odds ratio per +10% vs market: {odds['price_index_x10']} | credit {odds['credit']} | in stock {odds['stock_available']}")
    print("Wrote reports/results.json, reports/figures/*.svg, dashboard DATA injected.")


def inject_dashboard(payload: dict) -> None:
    html = DASHBOARD_PATH.read_text(encoding="utf-8")
    block = (
        "/*DATA_START*/\nconst DATA = "
        + json.dumps(payload, ensure_ascii=False)
        + ";\n/*DATA_END*/"
    )
    new_html, n = re.subn(
        r"/\*DATA_START\*/.*?/\*DATA_END\*/", block, html, flags=re.DOTALL
    )
    if n != 1:
        raise RuntimeError("Dashboard DATA markers not found exactly once")
    DASHBOARD_PATH.write_text(new_html, encoding="utf-8")


if __name__ == "__main__":
    main()
