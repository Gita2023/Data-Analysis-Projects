"""Reproducible V2 decision analysis; keeps original published snapshot read-only."""
from pathlib import Path
import csv, json, math, statistics
from collections import Counter
from urllib.parse import urlsplit

HERE=Path(__file__).resolve().parent
COMPONENTS=("basic_materials","labour","equipment_rental","energy")
SECTORS=("residential","non_residential")
NOV_SOURCE="https://www.stats.gov.sa/en/w/news/140"
DEC_SECONDARY="https://tools.argaam.com/en/article/articledetail/id/1875024"
DEC_DETAIL="https://www.arabnews.com/business/saudi-construction-costs-steady-as-growth-holds-at-11-gastat-2630215"
GDP_SOURCE="https://www.stats.gov.sa/ar/w/news/171"
PAPER="https://openconstructionbuildingtechnologyjournal.com/VOLUME/18/ELOCATOR/e18748368318470/"

def load(path=HERE.parent/"data/published_aggregates.csv"):
    with Path(path).open(encoding="utf-8-sig",newline="") as f:
        rows=list(csv.DictReader(f))
    keys=set()
    for i,r in enumerate(rows,2):
        k=tuple(r[x] for x in ("period","metric","segment","unit"))
        if k in keys: raise ValueError(f"Duplicate observation on row {i}")
        keys.add(k)
        r["value"]=float(r["value"])
        if not math.isfinite(r["value"]): raise ValueError(f"Nonfinite value on row {i}")
        if r["source_type"] not in ("primary","secondary") or r["press_only"] not in ("true","false"):
            raise ValueError(f"Source flags on row {i}")
        if r["press_only"]=="true" and r["source_type"]!="secondary": raise ValueError(f"Press flag inconsistent on row {i}")
        if urlsplit(r["source_url"]).scheme not in ("http","https"): raise ValueError(f"URL on row {i}")
        r["row"]=i
    return rows

def audit(r):
    m,s,p=r["metric"],r["segment"],r["period"]
    if p=="2025-11" and m=="cci_change_yoy":
        return "release_discrepancy",NOV_SOURCE,"Original November release: 1.0%; stored December-vintage figure 1.1%; later revision not established."
    if m.startswith("cci_"):
        if s=="residential_cement_concrete" or s=="residential_plastic_glass":
            return "pending_detail",DEC_DETAIL,"Primary PDF inaccessible; exact residential subcomponent not independently established."
        return "secondary_corroboration",DEC_DETAIL if s.endswith(("wood_carpentry","plastic_glass")) else DEC_SECONDARY,"Primary December PDF inaccessible; value corroborated by reporting of GASTAT release."
    if r["source_url"].startswith(("https://momah.gov.sa","http://momah.gov.sa")):
        return "verified_publisher",r["source_url"].replace("http://momah.gov.sa:443","https://momah.gov.sa"),"Matched Ministry announcement; floors and approximate counts retained."
    if m.startswith("delay_review_"):
        return "verified_review_article",PAPER,"Matched original literature review; not a probability or frequency of project delay."
    if m in ("share_of_gdp_current_prices","gdp_current_prices") or (m=="real_gdp_growth_yoy" and s=="all_activities"):
        return "verified_publisher",GDP_SOURCE,"Matched GASTAT annual release summary."
    return "pending_detail",GDP_SOURCE,"Exact construction growth rate not verified; detailed GDP bulletin inaccessible."

def calculate(rows):
    lookup={(r["period"],r["metric"],r["segment"]):r["value"] for r in rows}
    def value(metric,segment): return lookup[("2025-12",metric,segment)]
    sectors={}
    for sector in SECTORS:
        entries=[{"component":c,"yoy":value("cci_component_change_yoy",sector+"_"+c)} for c in COMPONENTS]
        v=[e["yoy"] for e in entries]; headline=value("cci_change_yoy",sector)
        sectors[sector]={"headline_yoy":headline,"components":entries,"spread_pp":round(max(v)-min(v),2),
                         "median_unweighted_pct":statistics.median(v),"energy_minus_headline_pp":round(v[-1]-headline,2)}
    paired=[{"component":c,"residential":sectors["residential"]["components"][i]["yoy"],
             "non_residential":sectors["non_residential"]["components"][i]["yoy"],
             "difference_pp":round(sectors["non_residential"]["components"][i]["yoy"]-sectors["residential"]["components"][i]["yoy"],2)}
            for i,c in enumerate(COMPONENTS)]
    reviewed=[]
    for r in rows:
        status,url,note=audit(r); reviewed.append({**r,"audit_status":status,"audit_url":url,"audit_note":note})
    return {"period":"2025-12","scope":"Historical published aggregates, not live data or actual project outcomes",
            "source_audit_date":"2026-12-27","sectors":sectors,"matched_components":paired,
            "source_audit_counts":dict(Counter(r["audit_status"] for r in reviewed)),
            "records":reviewed,
            "november_release":{"original_release_yoy":1.0,"stored_snapshot_yoy":lookup[("2025-11","cci_change_yoy","general")],
                                "source_url":NOV_SOURCE,"status":"unresolved vintage difference; no trend claim"},
            "delay_review":{"studies":lookup[("2024","delay_review_studies_reviewed","saudi_construction_delay_literature")],
                            "factors":lookup[("2024","delay_review_factors_identified","saudi_construction_delay_literature")],
                            "unacceptable":lookup[("2024","delay_review_unacceptable_risk_factors","saudi_construction_delay_literature")],"source_url":PAPER}}

def scenario(budget,weights,changes):
    if not math.isfinite(budget) or budget<0: raise ValueError("Invalid budget")
    if len(weights)!=4 or len(changes)!=4 or any(not math.isfinite(x) or x<0 for x in weights) or abs(sum(weights)-100)>1e-6:
        raise ValueError("Four nonnegative weights must total 100")
    if any(not math.isfinite(x) or x< -100 for x in changes): raise ValueError("Invalid change")
    contributions=[budget*w/100*c/100 for w,c in zip(weights,changes)]
    return {"weighted_change_pct":sum(w*c/100 for w,c in zip(weights,changes)),
            "increment_sar":sum(contributions),"component_increment_sar":contributions,"revised_budget_sar":budget+sum(contributions)}

def main():
    result=calculate(load())
    (HERE/"research.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with (HERE/"source_audit.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(result["records"][0]),lineterminator="\n");w.writeheader();w.writerows(result["records"])
    template=(HERE/"dashboard.template.html").read_text(encoding="utf-8")
    encoded=json.dumps(result,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")
    (HERE/"index.html").write_text(template.replace("__RESEARCH_JSON__",encoded),encoding="utf-8")
    print(json.dumps({"rows":len(result["records"]),"audit":result["source_audit_counts"],"sectors":result["sectors"]},indent=2))
if __name__=="__main__": main()
