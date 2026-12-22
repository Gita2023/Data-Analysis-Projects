"""Transcribe published GASTAT Wholesale and Retail Trade Statistics.

No simulated data. Each value is the year-on-year change (%) printed in that
quarter's GASTAT bulletin (preliminary as first published). Every row carries
its source URL, a primary/secondary flag and a press_only flag
(false throughout: the secondary quarter reproduces the full bulletin,
it is not a figure known only from press reporting). Q2 2026 is transcribed from a
secondary reproduction of the bulletin because the primary PDF on
stats.gov.sa was not directly retrievable at retrieval (2026-12-20); the
release page exists at
https://www.stats.gov.sa/en/w/wholesale-and-retail-trade-statistics-q2-of-2026
"""
import csv
from pathlib import Path

OUT = Path(__file__).parent / "published_retail_trade.csv"
RETRIEVED = "2026-12-20"

BULLETINS = {
    "2025Q3": ("GASTAT Wholesale and Retail Trade Statistics Q3 2025",
               "https://www.stats.gov.sa/documents/20117/2435267/Wholesale+and+Retail+Trade+Statistics-Q3-+2025+EN.pdf/b93b2a7a-482c-0c7d-28a3-1f047904cd77",
               "primary"),
    "2025Q4": ("GASTAT Wholesale and Retail Trade Statistics Q4 2025",
               "https://stats.gov.sa/documents/20117/2435267/WR_T._Q4_2025_EN.pdf_fixed_11995404/f8a629ee-c924-79c9-2b73-dce554ab4bb1?t=1772106316761",
               "primary"),
    "2026Q1": ("GASTAT Wholesale and Retail Trade Statistics Q1 2026",
               "https://www.stats.gov.sa/documents/20117/2435267/WR_T._Q1_2026_EN.pdf_fixed_14796610/615507b2-563d-c979-518d-4d11a9d52657?t=1780157645252",
               "primary"),
    "2026Q2": ("GASTAT Wholesale and Retail Trade Statistics Q2 2026 (secondary reproduction)",
               "https://ent.news/2026/08/307.pdf",
               "secondary"),
    "2026Q3": ("GASTAT Wholesale and Retail Trade Statistics Q3 2026",
               "https://www.stats.gov.sa/documents/20117/2435267/WR+T+Q3+2026+EN.pdf/e7918ab3-982c-32e8-dfdf-51e2f6492005?t=1795943101323",
               "primary"),
}
Q = ["2025Q3", "2025Q4", "2026Q1", "2026Q2", "2026Q3"]
# measure -> activity -> YoY % by quarter (None = not printed in that bulletin)
DATA = {
    "operating_revenues_yoy": {
        "general": [13.5, 10.5, 7.3, 3.2, 4.0],
        "retail": [17.0, 13.6, 9.6, 5.2, 3.9],
        "wholesale": [13.3, 8.5, 5.5, 0.8, 2.0],
        "motor_vehicles": [6.8, 7.3, 5.4, 2.7, 7.6],
    },
    "ecommerce_sales_yoy": {
        "general": [None, None, 13.6, 9.8, 4.8],
        "retail": [33.9, 31.3, 18.4, 13.4, 6.6],
        "wholesale": [13.5, 13.0, 10.0, 6.5, 2.7],
        "motor_vehicles": [5.4, 3.7, 3.2, 2.4, 1.6],
    },
    "employees_compensation_yoy": {
        "general": [None, None, 10.1, 9.0, 10.0],
        "retail": [12.6, 12.3, 11.4, 10.8, 12.8],
        "wholesale": [8.3, 8.8, 8.1, 6.6, 8.3],
        "motor_vehicles": [9.5, 9.9, 8.2, 5.7, 3.7],
    },
    "automobile_sales_yoy": {
        "general": [8.9, 6.0, 3.4, 0.6, 4.3],
    },
}

rows = []
for measure, acts in DATA.items():
    for activity, vals in acts.items():
        for quarter, value in zip(Q, vals):
            if value is None:
                continue
            source, url, stype = BULLETINS[quarter]
            rows.append({
                "quarter": quarter, "measure": measure, "activity": activity,
                "value_pct": value, "source": source, "source_url": url,
                "source_type": stype, "press_only": "false",
                "retrieved": RETRIEVED,
            })
rows.sort(key=lambda r: (r["quarter"], r["measure"], r["activity"]))
with OUT.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
print(f"wrote {len(rows)} rows to {OUT.name}")
