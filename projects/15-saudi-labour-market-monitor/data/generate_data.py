"""Write the published GASTAT labour-market table (Project 15).

FULLY REAL DATA: every value below was transcribed from Table 1 ("Key
Indicators of Saudi Labor Market by Quarter") of a GASTAT Labor Market
Statistics bulletin. There is no simulated layer in this project.

Source rule: each quarter is taken from the latest bulletin that contains it
(bulletins print the current quarter, the previous quarter and the same
quarter a year earlier, and occasionally revise). Q2 2024-Q1 2026 rows come
from the primary GASTAT PDFs on stats.gov.sa. The Q2 2026 bulletin PDF was
not retrievable from stats.gov.sa at retrieval time, so Q2 2026 rows are
transcribed from a secondary reproduction of the same GASTAT bulletin and
flagged source_type="secondary" on every row.

Run: python data/generate_data.py
Writes: data/published_labour_market.csv (one row per indicator observation,
with source_url, source_type and press_only on every row).
press_only is false on every row: the secondary quarter is a reproduction
of the full GASTAT bulletin, not a figure known only from press reporting.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "published_labour_market.csv"
RETRIEVED = "2026-12-20"

# bulletin label -> (source name, source_url, source_type)
SOURCES = {
    "Q2 2025 bulletin": (
        "GASTAT Labor Market Statistics Q2 2025, Table 1",
        "https://www.stats.gov.sa/documents/20117/2435273/LMS+Q2_2025_EN.pdf/c596f7f3-bfce-007a-b0ed-83792da1654f",
        "primary",
    ),
    "Q3 2025 bulletin": (
        "GASTAT Labor Market Statistics Q3 2025, Table 1",
        "https://stats.gov.sa/documents/d/guest/lms-q3_2025-en-pdf",
        "primary",
    ),
    "Q4 2025 bulletin": (
        "GASTAT Labor Market Statistics Q4 2025, Table 1",
        "https://www.stats.gov.sa/documents/20117/2435273/LMS_Q4_2025_PR_EN_Press_Release.pdf_fixed_13014555/0864f377-d570-e8bd-a899-114b41ae572e?version=1.0&t=1774932615506&download=true",
        "primary",
    ),
    "Q1 2026 bulletin": (
        "GASTAT Labor Market Statistics Q1 2026, Table 1",
        "https://stats.gov.sa/documents/20117/2435273/Labor+Market+Statistics-+Q1+2026-EN+1.pdf/30ff8f67-d121-d9f8-4740-c68d394c38f9?t=1782815866165",
        "primary",
    ),
    "Q2 2026 bulletin (secondary reproduction)": (
        "GASTAT Labor Market Statistics Q2 2026, Table 1, via secondary reproduction of the bulletin (primary PDF not retrievable from stats.gov.sa at retrieval)",
        "https://ent.news/2026/09/1325.pdf",
        "secondary",
    ),
}

# quarter -> bulletin used. Values: measure -> population -> [male, female, total] (%)
TABLE = {
    "2024Q2": ("Q2 2025 bulletin", {
        "unemployment_rate": {"total": [1.7, 10.8, 3.3], "saudi": [4.0, 12.8, 7.1], "non_saudi": [0.8, 5.0, 1.1]},
        "employment_ratio": {"total": [82.1, 29.8, 64.0], "saudi": [63.6, 30.8, 47.2], "non_saudi": [92.7, 27.5, 79.4]},
        "participation_rate": {"total": [83.6, 33.4, 66.2], "saudi": [66.3, 35.4, 50.8], "non_saudi": [93.4, 28.9, 80.3]},
    }),
    "2024Q3": ("Q3 2025 bulletin", {
        "unemployment_rate": {"total": [2.0, 11.9, 3.7], "saudi": [4.7, 13.6, 7.8], "non_saudi": [0.9, 7.2, 1.4]},
        "employment_ratio": {"total": [82.3, 29.6, 64.1], "saudi": [63.7, 31.3, 47.4], "non_saudi": [92.7, 25.9, 79.1]},
        "participation_rate": {"total": [84.0, 33.6, 66.6], "saudi": [66.9, 36.2, 51.5], "non_saudi": [93.6, 27.9, 80.2]},
    }),
    "2024Q4": ("Q4 2025 bulletin", {
        "unemployment_rate": {"total": [2.0, 10.4, 3.5], "saudi": [4.3, 11.9, 7.0], "non_saudi": [1.1, 6.2, 1.5]},
        "employment_ratio": {"total": [81.9, 30.0, 64.0], "saudi": [63.4, 31.8, 47.5], "non_saudi": [92.2, 26.1, 78.7]},
        "participation_rate": {"total": [83.6, 33.5, 66.4], "saudi": [66.2, 36.0, 51.1], "non_saudi": [93.2, 27.9, 79.9]},
    }),
    "2025Q1": ("Q1 2026 bulletin", {
        "unemployment_rate": {"total": [1.6, 8.1, 2.8], "saudi": [4.0, 10.5, 6.3], "non_saudi": [0.6, 3.0, 0.8]},
        "employment_ratio": {"total": [83.4, 33.5, 66.3], "saudi": [63.8, 32.5, 48.0], "non_saudi": [94.0, 35.6, 82.0]},
        "participation_rate": {"total": [84.7, 36.5, 68.2], "saudi": [66.4, 36.3, 51.3], "non_saudi": [94.6, 36.7, 82.7]},
    }),
    "2025Q2": ("Q2 2025 bulletin", {
        "unemployment_rate": {"total": [2.0, 8.7, 3.2], "saudi": [4.3, 11.3, 6.8], "non_saudi": [1.2, 3.4, 1.4]},
        "employment_ratio": {"total": [81.8, 32.3, 65.0], "saudi": [61.3, 30.6, 45.9], "non_saudi": [92.8, 35.8, 81.2]},
        "participation_rate": {"total": [83.5, 35.4, 67.1], "saudi": [64.0, 34.5, 49.2], "non_saudi": [93.9, 37.1, 82.4]},
    }),
    "2025Q3": ("Q4 2025 bulletin", {
        "unemployment_rate": {"total": [2.2, 9.4, 3.4], "saudi": [5.0, 12.1, 7.5], "non_saudi": [1.2, 4.0, 1.4]},
        "employment_ratio": {"total": [82.0, 31.0, 64.6], "saudi": [61.1, 29.7, 45.3], "non_saudi": [92.9, 33.7, 80.9]},
        "participation_rate": {"total": [83.8, 34.2, 66.9], "saudi": [64.3, 33.7, 49.0], "non_saudi": [94.0, 35.1, 82.1]},
    }),
    "2025Q4": ("Q1 2026 bulletin", {
        "unemployment_rate": {"total": [2.5, 8.2, 3.5], "saudi": [5.6, 10.3, 7.2], "non_saudi": [1.5, 3.9, 1.7]},
        "employment_ratio": {"total": [81.9, 32.1, 65.0], "saudi": [61.1, 31.0, 45.9], "non_saudi": [92.5, 34.5, 80.7]},
        "participation_rate": {"total": [84.0, 35.0, 67.4], "saudi": [64.7, 34.5, 49.5], "non_saudi": [93.9, 36.0, 82.1]},
    }),
    "2026Q1": ("Q1 2026 bulletin", {
        "unemployment_rate": {"total": [2.2, 7.2, 3.1], "saudi": [4.9, 9.0, 6.4], "non_saudi": [1.2, 3.8, 1.5]},
        "employment_ratio": {"total": [82.2, 31.8, 65.1], "saudi": [61.0, 30.8, 45.8], "non_saudi": [93.0, 33.7, 80.7]},
        "participation_rate": {"total": [84.0, 34.3, 67.2], "saudi": [64.2, 33.9, 49.0], "non_saudi": [94.1, 35.1, 81.9]},
    }),
    "2026Q2": ("Q2 2026 bulletin (secondary reproduction)", {
        "unemployment_rate": {"total": [2.1, 7.6, 3.0], "saudi": [4.8, 9.6, 6.5], "non_saudi": [1.1, 3.8, 1.3]},
        "employment_ratio": {"total": [82.5, 31.5, 65.2], "saudi": [60.8, 30.5, 45.5], "non_saudi": [93.6, 33.4, 81.1]},
        "participation_rate": {"total": [84.3, 34.0, 67.2], "saudi": [63.9, 33.7, 48.7], "non_saudi": [94.6, 34.7, 82.2]},
    }),
}

SEXES = ["male", "female", "total"]


def main():
    rows = []
    for quarter, (bulletin, measures) in TABLE.items():
        source, url, stype = SOURCES[bulletin]
        for measure, pops in measures.items():
            for pop, vals in pops.items():
                for sex, value in zip(SEXES, vals):
                    rows.append({
                        "quarter": quarter,
                        "measure": measure,
                        "population": pop,
                        "sex": sex,
                        "value_pct": value,
                        "source": source,
                        "source_url": url,
                        "source_type": stype,
                        "press_only": "false",
                        "retrieved": RETRIEVED,
                    })
    rows.sort(key=lambda r: (r["quarter"], r["measure"], r["population"], r["sex"]))
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    primary = sum(r["source_type"] == "primary" for r in rows)
    print(f"wrote {OUT.name}: {len(rows)} rows "
          f"({primary} primary, {len(rows) - primary} secondary)")


if __name__ == "__main__":
    main()
