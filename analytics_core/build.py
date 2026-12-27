"""Read-only catalogue of published ORMITA aggregate data; Python 3.10+, stdlib only."""
import argparse
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
SECTORS = {
    "01": ("Construction", "البناء والهندسة"),
    "02": ("Retail & Commerce", "التجزئة والتجارة"),
    "03": ("Retail & Commerce", "التجزئة والتجارة"),
    "04": ("Logistics", "الخدمات اللوجستية"),
    "05": ("Property & Hospitality", "العقارات والضيافة"),
    "06": ("Workforce", "سوق العمل"),
    "07": ("Food & Hospitality", "المطاعم وخدمات الزوار"),
    "08": ("Energy & Utilities", "الطاقة والمرافق"),
    "09": ("Logistics", "الخدمات اللوجستية"),
    "10": ("Food & Hospitality", "المطاعم وخدمات الزوار"),
    "11": ("Energy & Utilities", "الطاقة والمرافق"),
    "12": ("Property & Hospitality", "العقارات والضيافة"),
    "13": ("Insurance", "التأمين"),
    "14": ("Energy & Utilities", "الطاقة والمرافق"),
    "15": ("Workforce", "سوق العمل"),
    "16": ("Retail & Commerce", "التجزئة والتجارة"),
}
FIELDS = ["project_id","project_slug","sector","period","metric","segment","population","sex","value","unit","source","source_url","source_type","press_only","retrieved","file","row","record_id"]
def normalize(raw, project, file, row):
    pid = project[:2]
    period = raw.get("period") or raw["quarter"]
    metric = raw.get("metric") or raw["measure"]
    seg = raw.get("segment") or raw.get("activity") or raw.get("population") or ""
    value = float(raw.get("value") or raw["value_pct"])
    unit = raw.get("unit") or "percent"
    if not math.isfinite(value):
        raise ValueError("Non-finite value")
    if raw["source_type"] not in {"primary","secondary"}:
        raise ValueError("Unrecognized source type")
    if raw["press_only"] not in {"true","false"}:
        raise ValueError("Invalid press-only flag")
    url = urlsplit(raw["source_url"])
    if url.scheme not in {"http","https"} or not url.hostname:
        raise ValueError("Invalid source URL")
    date.fromisoformat(raw["retrieved"])
    if not all([period, metric, seg, unit, raw["source"].strip()]):
        raise ValueError("Missing required text")
    return dict(project_id=pid, project_slug=project, sector=SECTORS[pid][0],
                period=period, metric=metric, segment=seg, population=raw.get("population",""),
                sex=raw.get("sex",""), value=value, unit=unit, source=raw["source"],
                source_url=raw["source_url"], source_type=raw["source_type"],
                press_only=raw["press_only"]=="true", retrieved=raw["retrieved"],
                file=file, row=row, record_id=f"{project}:{file}:{row}")

def build(root):
    root = Path(root)
    records, projects, errors = [], [], []
    by_key = defaultdict(list)
    project_dirs = sorted(p for p in (root/"projects").iterdir() if p.is_dir() and p.name[:2] in SECTORS)
    if Counter(p.name[:2] for p in project_dirs) != Counter(SECTORS.keys()):
        raise ValueError("Expected exactly one directory for each of projects 01–16")
    for p in project_dirs:
        pid = p.name[:2]
        files = sorted((p/"data").glob("published*.csv"))
        if not files:
            raise ValueError(f"No published aggregate CSV: {p.name}")
        start = len(records)
        inputs = []
        for f in files:
            relative = f.relative_to(root).as_posix()
            inputs.append({"file":relative,"sha256":hashlib.sha256(f.read_bytes()).hexdigest()})
            with f.open(encoding="utf-8-sig",newline="") as stream:
                for i, raw in enumerate(csv.DictReader(stream), 2):
                    try:
                        rec = normalize(raw,p.name,relative,i)
                    except (ValueError,KeyError,TypeError) as ex:
                        errors.append({"file":relative,"row":i,"error":str(ex)})
                        continue
                    records.append(rec)
                    key = tuple(rec[k] for k in ("project_id","period","metric","segment","population","sex","unit"))
                    by_key[key].append(rec)
        subset = records[start:]
        counts = Counter(r["source_type"] for r in subset)
        projects.append({"id":pid,"slug":p.name,"sector":SECTORS[pid][0],"sector_ar":SECTORS[pid][1],
            "rows":len(subset),"primary":counts["primary"],"secondary":counts["secondary"],
            "press_only":sum(r["press_only"] for r in subset),"inputs":inputs,
            "primary_share_pct":round(100*counts["primary"]/len(subset),1) if subset else None})
    review = []
    for key, rows in by_key.items():
        if len(rows)>1:
            review.append({"key":list(key),"record_ids":[r["record_id"] for r in rows],
                           "values":[r["value"] for r in rows],
                           "kind":"different_values" if len({r["value"] for r in rows})>1 else "repeated_value"})
    return {"schema_version":"1.0.0","scope":"Published aggregate CSVs only; excludes NASA daily series and project 17 demo.",
            "source_verification":"Repository labels only; source URLs and analytical validity not independently verified.",
            "projects":projects,"records":records,"quality":{"errors":errors,"repeated_keys_for_review":review,
            "total_rows":len(records),"primary":sum(p["primary"] for p in projects),
            "secondary":sum(p["secondary"] for p in projects),"press_only":sum(p["press_only"] for p in projects)}}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=ROOT)
    parser.add_argument("--out",type=Path,default=Path(__file__).parent/"output")
    args=parser.parse_args()
    data=build(args.root)
    if data["quality"]["errors"]:
        print(json.dumps(data["quality"]["errors"],ensure_ascii=False,indent=2))
        raise SystemExit("Validation errors; no outputs written")
    args.out.mkdir(parents=True,exist_ok=True)
    (args.out/"catalogue.json").write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    with (args.out/"observations.csv").open("w",encoding="utf-8",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=FIELDS); writer.writeheader(); writer.writerows(data["records"])
    (args.out/"quality.json").write_text(json.dumps({k:v for k,v in data.items() if k!="records"},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in data["quality"].items() if k not in ("errors","repeated_keys_for_review")},indent=2))
    print(f"Repeated keys flagged for review: {len(data['quality']['repeated_keys_for_review'])}")
if __name__=="__main__":
    main()
