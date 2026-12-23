"""Writes results.json describing the demo structure (no real figures)."""
import json
from pathlib import Path
out=Path(__file__).resolve().parents[1]/"reports/results.json"
data={"demo":True,"data_basis":"illustrative demo data only, not real published data","audience_levels":["Quality Team","Quality Manager","Management"],"kpis":["First-Pass Rate","NCR Ageing","Overdue","Avg. Closure Days"],"statistics":{"note":"KPI definitions fixed across audiences; figures illustrative"},"method_stages":["Problem","KPI definitions","Audience levels","Filters","Build Your Report","Export"]}
out.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(out)
