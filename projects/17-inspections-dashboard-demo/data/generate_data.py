"""Demo project: validates labelling only; generates no data."""
from pathlib import Path
html=(Path(__file__).resolve().parents[1]/"dashboard/index.html").read_text(encoding="utf-8")
assert "تجريبية" in html, "demo labelling missing"
print("demo labelling OK; no data generated")
