"""
Project analysis skeleton — follows docs/A_TO_Z_PROCESS.md.

Copy this file into a project folder and fill in each section.
Every number reported in the README/dashboard must come from code that ran here.
"""

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

RANDOM_SEED = 42
np.random.seed(RANDOM_SEED)

PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data"


# ----------------------------------------------------------------------
# 1. Problem framing
# ----------------------------------------------------------------------
# Decision this analysis supports:
# KPI definitions (formula, unit, threshold):
# Questions to answer:


# ----------------------------------------------------------------------
# 2. Data sourcing
# ----------------------------------------------------------------------
def load_data() -> pd.DataFrame:
    """Load raw data. Record source URL/access date or simulation script here."""
    path = DATA_DIR / "raw.csv"
    if not path.exists():
        raise FileNotFoundError(
            f"{path} not found — add the dataset or run the generation script first."
        )
    return pd.read_csv(path)


# ----------------------------------------------------------------------
# 3. Cleaning & validation
# ----------------------------------------------------------------------
def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Document every fix with row counts. Never silently drop rows."""
    before = len(df)
    df = df.drop_duplicates()
    # TODO: type fixes, category standardisation, range checks, missing-value policy
    print(f"Rows: {before} -> {len(df)} after de-duplication")
    return df


def validate(df: pd.DataFrame) -> None:
    """Checks that fail loudly if the data breaks expectations."""
    assert df.notna().all().all(), "Unexpected missing values remain"
    # TODO: range checks, totals reconciliation, referential integrity


# ----------------------------------------------------------------------
# 4. EDA
# ----------------------------------------------------------------------
def explore(df: pd.DataFrame) -> None:
    print(df.describe(include="all").T)
    # TODO: distributions, grouped summaries, time patterns.
    # Write hypotheses here, then test them in section 5.


# ----------------------------------------------------------------------
# 5. Statistics
# ----------------------------------------------------------------------
def compare_groups(a: pd.Series, b: pd.Series) -> dict:
    """Example: Mann-Whitney U with effect size. State hypotheses before testing."""
    # H0: no difference between groups. H1: distributions differ.
    stat, p_value = stats.mannwhitneyu(a, b, alternative="two-sided")
    # Rank-biserial correlation as effect size
    r_rb = 1 - (2 * stat) / (len(a) * len(b))
    return {"U": float(stat), "p_value": float(p_value), "effect_size_r": float(r_rb)}


# ----------------------------------------------------------------------
# 6. Modelling
# ----------------------------------------------------------------------
# Choose the simplest model that answers the question:
# regression / forecasting / segmentation / anomaly detection / cohort analysis.
# Always compare against a naive baseline in section 7.


# ----------------------------------------------------------------------
# 7. Evaluation & limitations
# ----------------------------------------------------------------------
# Held-out metrics, baseline comparison, assumptions that would flip the answer.


# ----------------------------------------------------------------------
# 8. Dashboard data export
# ----------------------------------------------------------------------
def export_dashboard_data(df: pd.DataFrame) -> None:
    """Export the exact aggregates the HTML dashboard displays."""
    out = PROJECT_DIR / "dashboard" / "data.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    summary = {"rows": int(len(df))}
    out.write_text(pd.Series(summary).to_json(), encoding="utf-8")
    print(f"Wrote {out}")


def main() -> None:
    df = load_data()
    df = clean(df)
    validate(df)
    explore(df)
    export_dashboard_data(df)


if __name__ == "__main__":
    main()
