"""Rebuild independent portfolio V2 pages from unchanged published CSV snapshots."""
import csv,json,math,html,hashlib,statistics
from collections import Counter,defaultdict
from pathlib import Path
from urllib.parse import urlsplit
from specs import S
ROOT=Path(__file__).resolve().parents[1]
def load(p):
    files=list((p/"data").glob("published*.csv"));assert len(files)==1,p
    file=files[0];rows=[];keys=set()
    with file.open(encoding="utf-8-sig",newline="") as f:
        for i,r in enumerate(csv.DictReader(f),2):
            v=float(r.get("value",r.get("value_pct")));period=r.get("period",r.get("quarter"));metric=r.get("metric",r.get("measure"));segment=r.get("segment",r.get("activity",r.get("population")));sex=r.get("sex","");unit=r.get("unit","percent")
            k=(period,metric,segment,sex,unit)
            if k in keys:raise ValueError(f"Duplicate {p.name}:{i}")
            keys.add(k)
            if not math.isfinite(v) or not all([period,metric,segment,unit,r["source"],r["retrieved"]]):raise ValueError(f"Invalid row {i}")
            if r["source_type"] not in ("primary","secondary") or r["press_only"] not in ("true","false") or (r["press_only"]=="true" and r["source_type"]!="secondary"):raise ValueError(f"Bad source flags {i}")
            if urlsplit(r["source_url"]).scheme not in ("http","https") or not urlsplit(r["source_url"]).hostname:raise ValueError(f"Bad URL {i}")
            rows.append(dict(period=period,metric=metric,segment=segment,sex=sex,value=v,unit=unit,source=r["source"],url=r["source_url"],type=r["source_type"],press=r["press_only"]=="true",retrieved=r["retrieved"],row=i))
    return rows,file
def analyse(pid,rows):
    spec=S[pid];series=[]
    for name,metric,segment,sex in spec[8]:
        selected=sorted([r for r in rows if (r["metric"],r["segment"],r["sex"])==(metric,segment,sex)],key=lambda r:r["period"])
        if pid=="13" and name.startswith("Annual"): selected=[r for r in selected if len(r["period"])==4]
        if not selected:raise ValueError((pid,name))
        if len({r["unit"] for r in selected})!=1:raise ValueError((pid,name,"inconsistent units"))
        series.append(dict(name=name,unit=selected[0]["unit"],points=[dict(period=r["period"],value=r["value"],row=r["row"]) for r in selected]))
    lookup={(r["period"],r["metric"],r["segment"],r["sex"]):r["value"] for r in rows}
    extra=[]
    def add(name,unit,points):series.append(dict(name=name,unit=unit,points=[dict(period=p,value=round(v,4),row=None) for p,v in points]))
    if pid=="06":
        m="private_sector_employed_register_based"
        add("Derived Saudi share","percent",[(p,100*lookup[p,m,"saudi",""]/lookup[p,m,"total",""]) for p in sorted({r["period"] for r in rows if r["metric"]==m})])
    if pid=="09":
        points=[]
        for p in sorted({r["period"] for r in rows if "monthly" in r["metric"]}):
            vals=[lookup.get((p,m,"Mawani-supervised ports","")) for m in ("container_throughput_total_monthly","container_exports_monthly","container_imports_monthly","container_transshipment_monthly")]
            if all(v is not None for v in vals): points.append((p,vals[0]-sum(vals[1:])))
        add("Monthly reconciliation residual (total minus components)","TEU",points)
        extra.append("Nonzero residuals require primary-source reconciliation; missing components are not treated as zero.")
    if pid=="12":
        points=[]
        for p in ("2024-Q4","2025-Q4"):
            points.append((p,lookup[p,"Hotel average daily room rate","Saudi Arabia",""]*lookup[p,"Hotel room occupancy","Saudi Arabia",""]/100))
        add("Derived Q4 RevPAR","SAR",points)
    if pid=="15":
        residual=[]
        for p in sorted({r["period"] for r in rows}):
            for pop in ("saudi","non_saudi","total"):
                for sex in ("female","male","total"):
                    e=lookup[p,"employment_ratio",pop,sex];a=lookup[p,"participation_rate",pop,sex];u=lookup[p,"unemployment_rate",pop,sex]
                    residual.append((f"{p} / {pop} / {sex}",e-a*(1-u/100)))
        add("Employment identity rounding residual","percentage points",residual)
        extra.append("Residual is published employment ratio minus participation × (1−unemployment/100); rounding or revisions may explain differences.")
    if pid=="16":
        points=[]
        for p in sorted({r["period"] for r in rows}):
            points.append((p,lookup[p,"ecommerce_sales_yoy","retail",""]-lookup[p,"operating_revenues_yoy","retail",""]))
        add("Retail e-commerce growth premium","percentage points",points)
    return series,extra
def scenario(kind,a):
    if not all(math.isfinite(x) for x in a):raise ValueError("Finite numbers required")
    if kind=="growth":
        if a[0]<0 or a[1]<-100:raise ValueError("Invalid inputs")
        return a[0]*(1+a[1]/100),"SAR"
    if any(x<0 for x in a):raise ValueError("Nonnegative inputs required")
    if kind=="margin":
        if a[2]>100:raise ValueError("Discount > 100")
        return a[0]*(1-a[2]/100)-a[1],"SAR/unit"
    if kind=="stock":return max(0,a[0]+a[1]-a[2]),"units"
    if kind in ("ratio","bounded_ratio","nrw"):
        if a[0]<=0 or (kind in ("nrw","bounded_ratio") and a[1]>a[0]):raise ValueError("Invalid denominator or water balance")
        return 100*(a[1]/a[0] if kind in ("ratio","bounded_ratio") else 1-a[1]/a[0]),"%"
    if kind=="yield":
        if a[0]<=0:raise ValueError("Invalid denominator")
        return 100*a[1]/a[0],"% gross"
    if kind=="menu":return a[0]-a[1]-a[2],"SAR/item"
    if kind=="capacity":return max(0,a[0]-a[1]),"unserved units"
    if kind=="solar":return a[0]*a[1]-a[2],"SAR net"
    if kind in ("revpar","employment"):
        if a[1]>100 or (kind=="employment" and a[0]>100):raise ValueError("Invalid percentage")
        return a[0]*(a[1]/100 if kind=="revpar" else 1-a[1]/100),("SAR" if kind=="revpar" else "%")
    raise ValueError(kind)
def build():
    template=(ROOT/"portfolio_v2/template.html").read_text()
    summary=[]
    for p in sorted((ROOT/"projects").glob("[0-9][0-9]-*")):
        pid=p.name[:2]
        if pid not in S:continue
        rows,file=load(p);spec=S[pid];series,extra=analyse(pid,rows);kind,en,ar,inputs=spec[9]
        source_counts=dict(Counter(r["type"] for r in rows))
        sources=[];source_map={}
        compact=[]
        for r in rows:
            k=(r["source"],r["url"],r["type"],r["press"],r["retrieved"])
            if k not in source_map:source_map[k]=len(sources);sources.append(k)
            compact.append([r["period"],r["metric"],r["segment"],r["sex"],r["value"],r["unit"],source_map[k],r["row"]])
        value,unit=scenario(kind,[i[2] for i in inputs])
        d={"id":pid,"slug":p.name,"title":spec[:2],"question":spec[2:4],"decision":spec[4:6],"limitations":spec[6:8],"series":series,"extra":extra,
            "scenario":{"kind":kind,"title":[en,ar],"inputs":inputs,"expected":[value,unit]},"sources":sources,"rows":compact,"counts":source_counts,
            "press":sum(r["press"] for r in rows),"sha256":hashlib.sha256(file.read_bytes()).hexdigest(),"file":file.name}
        out=p/"v2";out.mkdir(exist_ok=True)
        # Standalone case study data; no combined data across cases.
        encoded=json.dumps(d,ensure_ascii=False,separators=(",",":"),allow_nan=False).replace("<","\\u003c")
        (out/"index.html").write_text(template.replace("__TITLE__",html.escape(spec[0])).replace("__DATA__",encoded),encoding="utf-8")
        summary.append({"id":pid,"slug":p.name,"rows":len(rows),"primary":source_counts.get("primary",0),"secondary":source_counts.get("secondary",0),"series":len(series),"sha256":d["sha256"]})
    (ROOT/"portfolio_v2/coverage.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(f"Built {len(summary)} independent pages; {sum(x['rows'] for x in summary)} records")
if __name__=="__main__":build()
