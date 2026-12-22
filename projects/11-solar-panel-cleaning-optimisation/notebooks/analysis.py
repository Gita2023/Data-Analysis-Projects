"""Project 11 analysis — real NASA POWER daily weather + published capacity/soiling studies.
No simulated plant, no invented soiling/cost series: cleaning intervals are quoted from the
published Sakaka study; weather-risk stats are computed from the real daily series."""
import json
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
df=pd.read_csv(ROOT/"data/published_aggregates.csv",dtype={"period":str})
nasa=pd.read_csv(ROOT/"data/nasa_power_daily_real.csv",parse_dates=["date"])
# --- shared helpers: SVG figures + standalone dashboard (no simulated data) ---
import html as _html, json as _json
COLORS=["#2dd4bf","#38bdf8","#fbbf24","#f87171","#a78bfa","#34d399"]
def _esc(s): return _html.escape(str(s))
def bar_svg(title, labels, series, ylabel=""):
    """series: list of (name, [values])"""
    W,H,pl,pr,pt,pb=760,420,70,20,46,64
    vals=[v for _,vs in series for v in vs if v is not None]
    lo=min(0,min(vals)); hi=max(vals)*1.12 if max(vals)>0 else 1
    def Y(v): return pt+(hi-v)/(hi-lo)*(H-pt-pb)
    n=len(labels); gw=(W-pl-pr)/max(n,1); bw=gw/(len(series)+0.6)
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="system-ui,sans-serif">',
         f'<rect width="{W}" height="{H}" fill="#0b1c2c"/><text x="{pl}" y="26" fill="#f1f5f9" font-size="17" font-weight="700">{_esc(title)}</text>',
         f'<text x="{pl}" y="42" fill="#a8bdd1" font-size="11">{_esc(ylabel)}</text>']
    for i in range(5):
        v=lo+(hi-lo)*i/4; y=Y(v)
        out.append(f'<line x1="{pl}" y1="{y:.1f}" x2="{W-pr}" y2="{y:.1f}" stroke="#274b6d"/><text x="{pl-6}" y="{y+4:.1f}" fill="#a8bdd1" font-size="10" text-anchor="end">{v:,.3g}</text>')
    for i,lab in enumerate(labels):
        for j,(name,vs) in enumerate(series):
            v=vs[i]
            if v is None: continue
            x=pl+i*gw+0.3*bw+j*bw; y=Y(max(v,0)) if lo>=0 else Y(v); h=abs(Y(v)-Y(0))
            out.append(f'<rect x="{x:.1f}" y="{min(y,Y(0)):.1f}" width="{bw*0.88:.1f}" height="{h:.1f}" fill="{COLORS[j%len(COLORS)]}"><title>{_esc(name)} { _esc(lab)}: {v:,.4g}</title></rect>')
        out.append(f'<text x="{pl+i*gw+gw/2:.1f}" y="{H-pb+18}" fill="#a8bdd1" font-size="10" text-anchor="middle">{_esc(lab)}</text>')
    lx=pl
    for j,(name,_) in enumerate(series):
        out.append(f'<rect x="{lx}" y="{H-24}" width="12" height="12" fill="{COLORS[j%len(COLORS)]}"/><text x="{lx+16}" y="{H-14}" fill="#f1f5f9" font-size="11">{_esc(name)}</text>')
        lx+=16+len(name)*7+22
    out.append('</svg>'); return "\n".join(out)
def line_svg(title, labels, series, ylabel=""):
    W,H,pl,pr,pt,pb=760,420,70,20,46,64
    vals=[v for _,vs in series for v in vs if v is not None]
    lo=min(vals); hi=max(vals); pad=(hi-lo)*0.12 or 1; lo-=pad; hi+=pad
    def X(i): return pl+i*(W-pl-pr)/max(len(labels)-1,1)
    def Y(v): return pt+(hi-v)/(hi-lo)*(H-pt-pb)
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="system-ui,sans-serif">',
         f'<rect width="{W}" height="{H}" fill="#0b1c2c"/><text x="{pl}" y="26" fill="#f1f5f9" font-size="17" font-weight="700">{_esc(title)}</text>',
         f'<text x="{pl}" y="42" fill="#a8bdd1" font-size="11">{_esc(ylabel)}</text>']
    for i in range(5):
        v=lo+(hi-lo)*i/4; y=Y(v)
        out.append(f'<line x1="{pl}" y1="{y:.1f}" x2="{W-pr}" y2="{y:.1f}" stroke="#274b6d"/><text x="{pl-6}" y="{y+4:.1f}" fill="#a8bdd1" font-size="10" text-anchor="end">{v:,.3g}</text>')
    step=max(1,len(labels)//12)
    for i,lab in enumerate(labels):
        if i%step==0: out.append(f'<text x="{X(i):.1f}" y="{H-pb+18}" fill="#a8bdd1" font-size="10" text-anchor="middle">{_esc(lab)}</text>')
    for j,(name,vs) in enumerate(series):
        pts=" ".join(f"{X(i):.1f},{Y(v):.1f}" for i,v in enumerate(vs) if v is not None)
        out.append(f'<polyline points="{pts}" fill="none" stroke="{COLORS[j%len(COLORS)]}" stroke-width="2.5"/>')
        for i,v in enumerate(vs):
            if v is not None: out.append(f'<circle cx="{X(i):.1f}" cy="{Y(v):.1f}" r="3.5" fill="{COLORS[j%len(COLORS)]}"><title>{_esc(name)} {_esc(labels[i])}: {v:,.4g}</title></circle>')
    lx=pl
    for j,(name,_) in enumerate(series):
        out.append(f'<rect x="{lx}" y="{H-24}" width="12" height="12" fill="{COLORS[j%len(COLORS)]}"/><text x="{lx+16}" y="{H-14}" fill="#f1f5f9" font-size="11">{_esc(name)}</text>')
        lx+=16+len(name)*7+22
    out.append('</svg>'); return "\n".join(out)
def write_dashboard(path,title,eyebrow,headline,decision,kpis,findings,charts,stages,stats_rows,stats_note,recommendations,sources,limitations,footer):
    """Problem-first dashboard: hero finding -> KPIs -> findings -> charts -> method
    stages -> statistics -> recommendations -> ORMITA CTA -> sources & limitations LAST.
    No external scripts/fonts; standalone offline HTML with inline SVG."""
    k="".join(f'<div class="card kpi"><div class="kpi-label">{_esc(a)}</div><div class="kpi-value">{_esc(b)}</div><div class="kpi-note">{_esc(c)}</div></div>' for a,b,c in kpis)
    fd="".join(f'<li><span class="num">{i}</span><p>{_esc(x)}</p></li>' for i,x in enumerate(findings,1))
    ch="".join(f'<div class="card chart"><h3>{_esc(h)}</h3>{svg}<p class="takeaway">{_esc(t)}</p></div>' for h,svg,t in charts)
    st="".join(f'<li><span class="num">{i}</span><div><strong>{_esc(a)}</strong><p>{_esc(b)}</p></div></li>' for i,(a,b) in enumerate(stages,1))
    sr="".join("<tr>"+"".join(f"<td>{_esc(c)}</td>" for c in r)+"</tr>" for r in stats_rows)
    rec="".join(f"<li>{_esc(x)}</li>" for x in recommendations)
    src="".join(f'<li>{_esc(n)} ({_esc(t)}) — <a href="{_esc(u)}">{_esc(u)}</a></li>' for n,u,t in sources)
    lim="".join(f"<li>{_esc(x)}</li>" for x in limitations)
    doc=f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{_esc(title)}</title><style>
:root{{--bg:#081826;--surface:#10283f;--surface2:#0d2136;--text:#f4f8fc;--muted:#a9c0d6;--accent:#2dd4bf;--accent2:#38bdf8;--amber:#fbbf24;--border:#27506f;--radius:16px}}
*{{box-sizing:border-box;margin:0;padding:0}}body{{font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;background:radial-gradient(1100px 520px at 85% -10%,#164e63 0,var(--bg) 55%);color:var(--text);line-height:1.55;padding:28px 22px 36px}}
.wrap{{max-width:1180px;margin:0 auto}}.hero{{padding:34px 6px 8px}}.eyebrow{{color:var(--accent);font-weight:700;letter-spacing:.14em;text-transform:uppercase;font-size:.8rem}}
h1{{font-size:clamp(1.9rem,4.4vw,3.1rem);line-height:1.12;margin:12px 0 14px;max-width:22ch}}
.headline{{font-size:clamp(1.05rem,2vw,1.3rem);color:#dcebf7;max-width:78ch}}
.decision{{margin-top:20px;background:linear-gradient(120deg,rgba(45,212,191,.16),rgba(56,189,248,.10));border:1px solid var(--accent);border-radius:var(--radius);padding:18px 20px;max-width:92ch}}
.decision strong{{color:var(--accent);text-transform:uppercase;letter-spacing:.1em;font-size:.8rem}}.decision p{{margin-top:6px;font-size:1.05rem}}
.badge{{display:inline-block;background:#06281f;border:1px solid var(--accent);color:var(--accent);border-radius:999px;padding:3px 14px;font-size:.85rem;font-weight:600;margin-top:16px}}
h2{{font-size:1.45rem;margin:34px 0 6px}}h2+.sub{{color:var(--muted);margin-bottom:14px;max-width:88ch}}h3{{font-size:1.05rem;margin-bottom:10px}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px;margin:22px 0 6px}}
.card{{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:18px}}
.kpi{{border-top:3px solid var(--accent)}}.kpi:nth-child(2){{border-top-color:var(--accent2)}}.kpi:nth-child(3){{border-top-color:var(--amber)}}.kpi:nth-child(4){{border-top-color:#f87171}}
.kpi-label{{color:var(--muted);font-size:.85rem;text-transform:uppercase;letter-spacing:.06em}}.kpi-value{{font-size:1.7rem;font-weight:800;margin:4px 0}}.kpi-note{{font-size:.88rem;color:var(--muted)}}
.findings,.stages{{list-style:none;display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:14px}}
.findings li,.stages li{{display:flex;gap:14px;background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:16px}}
.num{{flex:0 0 auto;width:30px;height:30px;border-radius:50%;background:var(--accent);color:#04231d;font-weight:800;display:flex;align-items:center;justify-content:center}}
.stages p,.findings p{{color:#dcebf7}}.stages strong{{color:var(--accent2)}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(350px,1fr));gap:14px}}
.takeaway{{color:var(--accent);font-size:.94rem;margin-top:10px;border-left:3px solid var(--accent);padding-left:10px}}
.tablewrap{{overflow-x:auto;background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:8px 18px}}
table{{width:100%;border-collapse:collapse;font-size:.92rem;min-width:640px}}th,td{{text-align:left;padding:9px 8px;border-bottom:1px solid var(--border);vertical-align:top}}th{{color:var(--muted);text-transform:uppercase;font-size:.78rem;letter-spacing:.06em}}
.statsnote{{color:var(--amber);margin-top:12px;max-width:92ch}}
.recs{{margin-left:20px;display:grid;gap:8px;max-width:92ch;font-size:1.02rem}}
.cta{{margin-top:36px;background:linear-gradient(120deg,#0f766e,#0369a1);border-radius:20px;padding:30px;text-align:center}}
.cta h2{{margin:0 0 8px}}.cta p{{color:#e0f2fe;max-width:70ch;margin:0 auto 18px}}
.cta a.btn{{display:inline-block;background:#fff;color:#075985;font-weight:800;text-decoration:none;border-radius:999px;padding:13px 30px;font-size:1.05rem}}
.sources{{margin-top:36px;background:var(--surface2);border:1px solid var(--border);border-radius:var(--radius);padding:20px;font-size:.9rem;color:var(--muted)}}
.sources h2{{margin-top:0;font-size:1.15rem;color:var(--text)}}.sources h3{{margin-top:16px;color:var(--text)}}
.sources ul{{margin-left:18px;display:grid;gap:5px}}a{{color:var(--accent2);word-break:break-all}}
footer{{color:var(--muted);font-size:.85rem;margin-top:22px;border-top:1px solid var(--border);padding-top:14px}}
svg{{width:100%;height:auto;border-radius:10px}}@media(max-width:560px){{body{{padding:16px 12px}}h1{{font-size:1.75rem}}.cta{{padding:22px 16px}}}}</style></head>
<body><div class="wrap">
<header class="hero"><p class="eyebrow">{_esc(eyebrow)}</p><h1>{_esc(title)}</h1>
<p class="headline">{_esc(headline)}</p>
<div class="decision"><strong>The decision this supports</strong><p>{_esc(decision)}</p></div>
<span class="badge">Fully real published data · no simulated layer</span></header>
<section class="kpis">{k}</section>
<h2>Findings first</h2><p class="sub">What the published data actually show — before method, sources or caveats.</p>
<ol class="findings">{fd}</ol>
<h2>Evidence in charts</h2><p class="sub">Every chart is drawn only from the sourced rows in this project; each takeaway states what to conclude — and what not to.</p>
<section class="grid">{ch}</section>
<h2>How the analysis was done</h2><p class="sub">All stages, in order, so any reviewer can rerun and check every number.</p>
<ol class="stages">{st}</ol>
<h2>Statistics, in plain language</h2><p class="sub">Descriptive statistics, trend, correlation, group tests, bootstrap intervals and growth/decomposition — with honest small-sample limits. Association is never presented as causation.</p>
<div class="tablewrap"><table><tr><th>Test / measure</th><th>Result</th><th>What it means</th></tr>{sr}</table></div>
<p class="statsnote">{_esc(stats_note)}</p>
<h2>Recommendations</h2><ol class="recs">{rec}</ol>
<section class="cta"><h2>Want this analysis for your operation?</h2>
<p>ORMITA Analytics Solutions builds decision dashboards like this one from real, sourced Saudi data — Power BI, Excel and Python, with every figure traceable to its source.</p>
<a class="btn" href="https://ormita.netlify.app">Visit ORMITA Analytics Solutions →</a></section>
<section class="sources"><h2>Sources &amp; limitations</h2>
<p>Full provenance is deliberately last: the findings above stand on these sources, and these limits bound every claim.</p>
<h3>Sources (one URL per data row in the CSV)</h3><ul>{src}</ul>
<h3>Limitations</h3><ul>{lim}</ul></section>
<footer>{_esc(footer)} · <a href="https://ormita.netlify.app">ormita.netlify.app</a></footer>
</div></body></html>"""
    path.parent.mkdir(parents=True,exist_ok=True); path.write_text(doc,encoding="utf-8")

# --- statistics helpers: existing published/real data only, deterministic (seed 42) ---
import itertools as _it, math as _math
import numpy as _np
from scipy import stats as _st
def _r(x,d=4):
    return None if x is None or not _math.isfinite(float(x)) else round(float(x),d)
def _p(p):
    return "p not estimable" if p is None else ("p<0.001" if p<0.001 else f"p={p:.3f}")
def describe(vals):
    v=_np.asarray([x for x in vals if x is not None],dtype=float); n=len(v)
    return {"n":int(n),"mean":_r(v.mean()),"median":_r(_np.median(v)),
      "sd":_r(v.std(ddof=1)) if n>1 else None,"min":_r(v.min()),"max":_r(v.max()),
      "q1":_r(_np.percentile(v,25)),"q3":_r(_np.percentile(v,75)),
      "iqr":_r(_np.percentile(v,75)-_np.percentile(v,25)),
      "cv_pct":_r(100*v.std(ddof=1)/v.mean(),2) if n>1 and v.mean()>0 else None,
      "skewness":_r(_st.skew(v)) if n>2 else None}
def ols(x,y):
    x=_np.asarray(x,float); y=_np.asarray(y,float); n=len(x)
    if n<3: return {"n":int(n),"slope_per_x_unit":_r((y[-1]-y[0])/(x[-1]-x[0])) if n==2 and x[-1]!=x[0] else None,
                    "slope_ci95":None,"p_value":None,"r_squared":None,
                    "note":"Fewer than 3 points: slope is the observed change only; CI/p/R2 are not estimable (0 residual df)."}
    f=_st.linregress(x,y); crit=_st.t.ppf(0.975,n-2)
    return {"n":int(n),"slope_per_x_unit":_r(f.slope,6),"intercept":_r(f.intercept,4),
      "slope_ci95":[_r(f.slope-crit*f.stderr,6),_r(f.slope+crit*f.stderr,6)],
      "p_value":_r(f.pvalue,6),"r_squared":_r(f.rvalue**2)}
def mann_kendall(y):
    y=_np.asarray(y,float); n=len(y)
    if n<4: return {"n":int(n),"S":None,"tau":None,"p_value":None,
                    "note":"Mann-Kendall not reported for n<4: no meaningful significance resolution."}
    S=sum(_np.sign(y[j]-y[i]) for i in range(n) for j in range(i+1,n))
    ties=_np.unique(y,return_counts=True)[1]
    var=(n*(n-1)*(2*n+5)-sum(t*(t-1)*(2*t+5) for t in ties))/18
    z=(S-1)/_math.sqrt(var) if S>0 else ((S+1)/_math.sqrt(var) if S<0 else 0.0)
    return {"n":int(n),"S":int(S),"tau":_r(S/(n*(n-1)/2)),"z":_r(z),
            "p_value":_r(2*(1-_st.norm.cdf(abs(z))),6),
            "note":"Normal approximation with tie correction; small n = descriptive only." if n<10 else "Normal approximation with tie correction."}
def trend_block(x,y):
    x=list(x); y=list(y); n=len(y)
    if n>=3:
        sp=_st.spearmanr(x,y); spear={"rho":_r(sp.statistic),"p_value":_r(sp.pvalue,6)}
    else: spear={"rho":None,"p_value":None,"note":"n<3: rank correlation is degenerate."}
    return {"ols":ols(x,y),"spearman_vs_time":spear,"mann_kendall":mann_kendall(y)}
def _fisher(r,n):
    if n<=3 or r is None or abs(r)>=1: return None
    z=_math.atanh(r); se=1/_math.sqrt(n-3)
    return [_r(_math.tanh(z-1.96*se)),_r(_math.tanh(z+1.96*se))]
def corr_pair(x,y):
    x=_np.asarray(x,float); y=_np.asarray(y,float); n=len(x)
    if n<3: return {"n":int(n),"pearson_r":None,"spearman_rho":None,
                    "note":"Fewer than 3 paired points: correlation is degenerate and is not reported."}
    pr=_st.pearsonr(x,y); rho=float(_st.spearmanr(x,y).statistic)
    if n<=8:  # exact permutation p for Spearman (asymptotic p is wrong at tiny n)
        rx=_st.rankdata(x); cnt=tot=0
        for perm in _it.permutations(_st.rankdata(y)):
            tot+=1; cnt+=abs(_np.corrcoef(rx,perm)[0,1])>=abs(rho)-1e-12
        sp_p=cnt/tot; sp_note=f"Exact permutation p over {tot} permutations (tiny n)."
    else:
        sp_p=float(_st.spearmanr(x,y).pvalue); sp_note="Asymptotic p."
    return {"n":int(n),"pearson_r":_r(pr.statistic),"pearson_p_value":_r(pr.pvalue,6),
      "pearson_fisher_ci95":_fisher(float(pr.statistic),n),
      "spearman_rho":_r(rho),"spearman_p_value":_r(sp_p,6),
      "spearman_fisher_ci95_approx":_fisher(rho,n),
      "note":("Fisher CI undefined at n=3 (SE=1/sqrt(n-3)); r/rho are descriptive only. "+sp_note) if n==3 else sp_note}
def bootstrap_ci(vals,stat="median",seed=42,reps=10000):
    v=_np.asarray(vals,float); rng=_np.random.default_rng(seed)
    idx=rng.integers(0,len(v),size=(reps,len(v))); samp=v[idx]
    est=_np.median(samp,axis=1) if stat=="median" else samp.mean(axis=1)
    return {"statistic":stat,"estimate":_r(_np.median(v) if stat=="median" else v.mean()),
      "ci95_percentile":[_r(_np.percentile(est,2.5)),_r(_np.percentile(est,97.5))],
      "reps":reps,"seed":seed,"n":int(len(v)),
      "note":"Percentile bootstrap resampling the observed published values; with tiny n it shows fragility, not population precision." if len(v)<10 else "Percentile bootstrap, fixed seed."}
def mw(a,b):
    a=_np.asarray(a,float); b=_np.asarray(b,float); f=_st.mannwhitneyu(a,b,alternative="two-sided")
    return {"test":"Mann-Whitney U","n_a":int(len(a)),"n_b":int(len(b)),"U":_r(f.statistic,1),
      "p_value":_r(f.pvalue,6),"rank_biserial_r":_r(2*f.statistic/(len(a)*len(b))-1),
      "median_a":_r(_np.median(a)),"median_b":_r(_np.median(b)),
      "note":"Rank-biserial r: +1 means every a exceeds every b, -1 the reverse, 0 no separation."}
def kruskal(groups):
    gs=[_np.asarray(g,float) for g in groups]; f=_st.kruskal(*gs); N=sum(len(g) for g in gs); k=len(gs)
    return {"test":"Kruskal-Wallis","k_groups":k,"N":int(N),"H":_r(f.statistic),
      "p_value":_r(f.pvalue,8),"epsilon_squared":_r((f.statistic-k+1)/(N-k)),
      "note":"Epsilon-squared ~0.01 small, 0.06 medium, 0.14 large (rough guide)."}
def chi2(table):
    t=_np.asarray(table,float); f=_st.chi2_contingency(t); N=t.sum()
    return {"test":"Chi-square (composition)","chi2":_r(f.statistic,2),"dof":int(f.dof),
      "p_value":_r(f.pvalue,8),"cramers_v":_r(_math.sqrt(f.statistic/(N*(min(t.shape)-1)))),
      "note":"Counts are published population aggregates, not independent sampled trials: the p-value is not sampling inference; Cramer's V / share gap is the interpretable effect."}
def cagr_pct(start,end,years): return _r(100*((end/start)**(1/years)-1),2)
def wilson_pct(k,n):
    if not n: return None
    p=k/n; z=1.96; den=1+z*z/n; c=(p+z*z/(2*n))/den
    h=z*_math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return {"share_pct":_r(100*p,2),"wilson_ci95_pct":[_r(100*(c-h),2),_r(100*(c+h),2)],"k":_r(k,1),"n":_r(n,1)}
def scatter_svg(title,series,xlabel="",ylabel=""):
    """series: list of (name, [(x,y,label),...])"""
    W,H,pl,pr,pt,pb=760,420,70,20,46,64
    pts=[p for _,ps in series for p in ps]; xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    xlo,xhi=min(xs),max(xs); ylo,yhi=min(ys),max(ys)
    xpad=(xhi-xlo)*0.15 or 1; ypad=(yhi-ylo)*0.15 or 1; xlo-=xpad; xhi+=xpad; ylo-=ypad; yhi+=ypad
    def X(v): return pl+(v-xlo)/(xhi-xlo)*(W-pl-pr)
    def Y(v): return pt+(yhi-v)/(yhi-ylo)*(H-pt-pb)
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="system-ui,sans-serif">',
         f'<rect width="{W}" height="{H}" fill="#0b1c2c"/><text x="{pl}" y="26" fill="#f1f5f9" font-size="17" font-weight="700">{_esc(title)}</text>',
         f'<text x="{pl}" y="42" fill="#a8bdd1" font-size="11">{_esc(ylabel)} vs {_esc(xlabel)}</text>']
    for i in range(5):
        v=ylo+(yhi-ylo)*i/4; y=Y(v)
        out.append(f'<line x1="{pl}" y1="{y:.1f}" x2="{W-pr}" y2="{y:.1f}" stroke="#274b6d"/><text x="{pl-6}" y="{y+4:.1f}" fill="#a8bdd1" font-size="10" text-anchor="end">{v:,.3g}</text>')
        v=xlo+(xhi-xlo)*i/4
        out.append(f'<text x="{X(v):.1f}" y="{H-pb+18}" fill="#a8bdd1" font-size="10" text-anchor="middle">{v:,.3g}</text>')
    for j,(name,ps) in enumerate(series):
        for x,y,lab in ps:
            out.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="7" fill="{COLORS[j%len(COLORS)]}" fill-opacity="0.85"><title>{_esc(name)} {_esc(lab)}: {x:,.4g}, {y:,.4g}</title></circle>'
                       f'<text x="{X(x)+10:.1f}" y="{Y(y)+4:.1f}" fill="#f1f5f9" font-size="11">{_esc(lab)}</text>')
    lx=pl
    for j,(name,_) in enumerate(series):
        out.append(f'<rect x="{lx}" y="{H-24}" width="12" height="12" fill="{COLORS[j%len(COLORS)]}"/><text x="{lx+16}" y="{H-14}" fill="#f1f5f9" font-size="11">{_esc(name)}</text>')
        lx+=16+len(name)*7+22
    out.append('</svg>'); return "\n".join(out)

def source_list(df):
    s=df.drop_duplicates(["source","source_url","source_type"]).sort_values(["source_type","source"])
    return [(r.source,r.source_url,r.source_type) for r in s.itertuples()]
def audit(df):
    return {"rows":int(len(df)),"primary_rows":int((df.source_type=="primary").sum()),
            "secondary_rows":int((df.source_type=="secondary").sum()),
            "press_only_rows":int((df.press_only.astype(str).str.lower()=="true").sum()),
            "distinct_source_urls":int(df.source_url.nunique()),"simulated_layer":False}

def longest_dry(s):
    best=cur=0
    for v in s:
        cur=cur+1 if v<1.0 else 0; best=max(best,cur)
    return best
sites={}
for site,g in nasa.sort_values("date").groupby("site"):
    yrs=g.groupby(g.date.dt.year).ghi_kwh_m2_day.sum()
    sites[site]={"days":int(len(g)),"annual_ghi_kwh_m2":{str(k):round(float(v),1) for k,v in yrs.items()},
     "mean_annual_ghi_kwh_m2":round(float(yrs.mean()),1),"mean_temp_c":round(float(g.temperature_c.mean()),2),
     "mean_annual_rain_mm":round(float(g.groupby(g.date.dt.year).precipitation_mm_day.sum().mean()),1),
     "dry_days_lt1mm_share_pct":round(100*float((g.precipitation_mm_day<1).mean()),1),
     "longest_dry_spell_days":int(longest_dry(g.precipitation_mm_day)),
     "hot_days_tmax_ge45_per_year":round(float((g.temperature_max_c>=45).sum())/3,1),
     "windy_days_ws10m_ge6_per_year":round(float((g.wind_speed_10m_ms>=6).sum())/3,1),
     "low_ghi_days_lt3_per_year":round(float((g.ghi_kwh_m2_day<3).sum())/3,1),
     "monthly_mean_ghi":{str(k):round(float(v),2) for k,v in g.groupby(g.date.dt.month).ghi_kwh_m2_day.mean().items()}}
cap=df[df.metric=="installed_solar_pv_capacity_irena"].sort_values("period")
res={"project":"11-solar-panel-cleaning-optimisation",
 "scope":"Real NASA POWER daily weather (4 Saudi sites, 2023-2025) + published solar capacity (GASTAT/IRENA via secondary) + published soiling studies. No simulated plant operations; no cleaning-cost optimisation without plant data.",
 "audit":audit(df),"nasa_power":{"rows":int(len(nasa)),"sites":sorted(nasa.site.unique()),
  "date_min":str(nasa.date.min().date()),"date_max":str(nasa.date.max().date()),
  "source_type":"primary","distinct_api_urls":int(nasa.source_url.nunique())},
 "weather_risk_by_site":sites,
 "installed_solar_pv_mw_irena":{r.period:float(r.value) for r in cap.itertuples()},
 "published_soiling":{r.metric:float(r.value) for r in df.itertuples() if "soiling" in r.metric or "cleaning_interval" in r.metric or "sandstorm" in r.metric or "attenuation" in r.metric},
 "forecast":"No single forecast headline and no single optimal interval: published Sakaka intervals differ by method (15d dry / 30d wet / 18d yearly mechanised).",
 "limitations":["NASA POWER is gridded satellite/reanalysis, not ground pyranometer or plant SCADA data; site coordinates are point extracts.",
 "Capacity rows are secondary transcriptions of GASTAT/IRENA (flagged press-only); IRENA 2025 may be provisional.",
 "Soiling figures come from published studies at specific sites/periods (Sakaka 2020-2024; review ranges; 2016 Arabian Peninsula modelling) — they are not measurements at the four weather sites and must not be applied as site soiling rates.",
 "Dry-spell/wind/heat counts are weather-risk proxies computed from real daily data, not dust-event or soiling measurements; no causal claim that wind caused soiling.",
 "A cleaning schedule for a real plant needs measured soiling ratio, cleaning cost, water limits and tariff — none published here, so none invented."]}
# --- statistics block: real NASA POWER daily rows + published aggregates only ---
def _spells(precip):
    out=[]; cur=0
    for v in precip:
        if v<1.0: cur+=1
        elif cur: out.append(cur); cur=0
    if cur: out.append(cur)
    return out
def _harmonic_trend(g):
    g=g.sort_values("date"); t=(g.date-g.date.min()).dt.days.values/365.25
    doy=g.date.dt.dayofyear.values; y=g.ghi_kwh_m2_day.values.astype(float)
    X=_np.column_stack([_np.ones(len(g)),t,_np.sin(2*_np.pi*doy/365.25),_np.cos(2*_np.pi*doy/365.25)])
    beta,resid,_,_=_np.linalg.lstsq(X,y,rcond=None); yhat=X@beta
    dof=len(g)-4; s2=float(((y-yhat)**2).sum()/dof)
    cov=s2*_np.linalg.inv(X.T@X); se=float(_np.sqrt(cov[1,1])); crit=_st.t.ppf(0.975,dof)
    return {"model":"OLS daily GHI ~ years + sin/cos annual cycle","n_days":int(len(g)),
      "slope_kwh_m2_day_per_year":_r(beta[1],5),"slope_ci95":[_r(beta[1]-crit*se,5),_r(beta[1]+crit*se,5)],
      "p_value":_r(2*(1-_st.t.cdf(abs(beta[1]/se),dof)),6),
      "r_squared":_r(1-((y-yhat)**2).sum()/((y-y.mean())**2).sum()),
      "note":"Seasonality is modelled, but daily weather is autocorrelated, so the CI/p are optimistic; treat as descriptive drift over 3 years, not climate trend."}
def _block_bootstrap_mean(g,block=30,reps=2000,seed=42):
    # deseasonalise first: resampling raw days would break the annual cycle and
    # inflate the variance of the mean with seasonal imbalance, not uncertainty.
    g=g.sort_values("date"); v=g.ghi_kwh_m2_day.values.astype(float)
    anom=v-g.groupby(g.date.dt.month).ghi_kwh_m2_day.transform("mean").values
    rng=_np.random.default_rng(seed); n=len(v); nb=int(_np.ceil(n/block))
    starts=rng.integers(0,n,size=(reps,nb)); offs=_np.arange(block)
    idx=(starts[:,:,None]+offs)%n; samp=anom[idx].reshape(reps,-1)[:,:n]
    est=v.mean()+samp.mean(axis=1)
    return {"statistic":"mean daily GHI (30-day circular block bootstrap of deseasonalised anomalies)","estimate":_r(v.mean()),
      "ci95_percentile":[_r(_np.percentile(est,2.5)),_r(_np.percentile(est,97.5))],
      "reps":reps,"seed":seed,"n":int(n),
      "note":"Calendar-month means removed before resampling so seasonal imbalance does not masquerade as uncertainty; blocks preserve short-run weather autocorrelation."}
_site_stats={}; _ghi_groups=[]; _temp_groups=[]; _spell_groups=[]
for _site,_g in nasa.sort_values("date").groupby("site"):
    _sp=_spells(_g.precipitation_mm_day.values)
    _monthly=_g.groupby(_g.date.dt.to_period("M")).ghi_kwh_m2_day.mean()
    _anom=_monthly.groupby(_monthly.index.month).transform(lambda s:s-s.mean())
    _site_stats[_site]={
      "descriptive":{"ghi_kwh_m2_day":describe(_g.ghi_kwh_m2_day),"temperature_c":describe(_g.temperature_c),
        "precipitation_mm_day":describe(_g.precipitation_mm_day),"wind_speed_10m_ms":describe(_g.wind_speed_10m_ms),
        "relative_humidity_pct":describe(_g.relative_humidity_pct)},
      "harmonic_trend_ghi":_harmonic_trend(_g),
      "monthly_anomaly_trend":trend_block(list(range(len(_anom))),list(_anom.values)),
      "correlation_ghi_temperature":corr_pair(_g.ghi_kwh_m2_day,_g.temperature_c),
      "correlation_ghi_relative_humidity":corr_pair(_g.ghi_kwh_m2_day,_g.relative_humidity_pct),
      "correlation_wind_precipitation":corr_pair(_g.wind_speed_10m_ms,_g.precipitation_mm_day),
      "bootstrap_mean_ghi_block":_block_bootstrap_mean(_g),
      "dry_spells":{"count":len(_sp),"length_days":describe(_sp),
        "share_of_dry_days_in_spells_ge30d_pct":round(100*sum(s for s in _sp if s>=30)/max(sum(_sp),1),1),
        "share_of_dry_days_in_spells_ge90d_pct":round(100*sum(s for s in _sp if s>=90)/max(sum(_sp),1),1),
        "spells_ge30d":int(sum(1 for s in _sp if s>=30)),"spells_ge90d":int(sum(1 for s in _sp if s>=90))}}
    _ghi_groups.append(_g.ghi_kwh_m2_day.values); _temp_groups.append(_g.temperature_c.values); _spell_groups.append(_sp)
_site_names=sorted(_site_stats)
_pairwise={}
for _a,_b in _it.combinations(_site_names,2):
    _pairwise[f"{_a} vs {_b}"]=mw(nasa[nasa.site==_a].ghi_kwh_m2_day,nasa[nasa.site==_b].ghi_kwh_m2_day)
_cap=res["installed_solar_pv_mw_irena"]; _cap_y=sorted(_cap,key=int)
res["statistics"]={
 "note":"4,384 real NASA POWER daily rows (4 sites x 1,096 days, 2023-2025). Daily weather is seasonal and autocorrelated: correlations partly reflect the shared annual cycle, trend CIs are optimistic, and no causal wind/dust/soiling claim is made. Soiling itself is not measured in the daily data.",
 "by_site":_site_stats,
 "correlation_ghi_temperature_pooled":corr_pair(nasa.ghi_kwh_m2_day,nasa.temperature_c),
 "correlation_ghi_relative_humidity_pooled":corr_pair(nasa.ghi_kwh_m2_day,nasa.relative_humidity_pct),
 "kruskal_ghi_across_sites":kruskal(_ghi_groups),
 "kruskal_temperature_across_sites":kruskal(_temp_groups),
 "kruskal_dry_spell_length_across_sites":kruskal(_spell_groups),
 "pairwise_mann_whitney_ghi":_pairwise,
 "capacity":{"installed_solar_pv_mw":_cap,
   "cagr_2022_2025_pct":cagr_pct(_cap["2022"],_cap["2025"],3),
   "additions_mw_derived":{f"{_cap_y[i-1]}-{_cap_y[i]}":round(_cap[_cap_y[i]]-_cap[_cap_y[i-1]],1) for i in range(1,len(_cap_y))},
   "note":"Secondary IRENA transcription; CAGR over a near-zero base is arithmetically huge and is reported for scale, not as a growth forecast."},
 "published_soiling_ranges":{"sakaka_loss_pct":[5,20],"review_performance_reduction_pct":[2,50],
   "note":"Published study ranges at specific sites/periods; width itself is the finding — site measurement is required before scheduling."}}
res["method_stages"]=[
 ("1 · Frame the decision","When and how often to clean depends on solar resource, how rarely rain resets dust, and measured soiling — only the first two are in open data."),
 ("2 · Collect real daily weather + published evidence","4,384 NASA POWER daily rows with API URL per row, plus 28 published capacity/soiling rows with primary/secondary flags; no simulated plant."),
 ("3 · Validate coverage","4 sites x 1,096 days, 2023-01-01 to 2025-12-31, checked for completeness before any statistic."),
 ("4 · Describe distributions","Per-site GHI/temperature/rain/wind/humidity distributions (median, IQR, CV, skewness) and dry-spell length distributions."),
 ("5 · Test trend, association and site differences","Seasonality-adjusted OLS trend, monthly-anomaly Spearman/Mann-Kendall, Pearson/Spearman with Fisher CIs, Kruskal-Wallis + pairwise Mann-Whitney with effect sizes, 30-day block bootstrap (seed 42)."),
 ("6 · Decompose growth and risk","Capacity additions and CAGR from published figures; share of dry days locked in long spells (>=30/>=90 days)."),
 ("7 · Decide with limits stated","Published Sakaka intervals as prior, site soiling measurement next; sources and limitations close the report.")]
_S=res["statistics"]; _kg=_S["kruskal_ghi_across_sites"]; _ks=_S["kruskal_dry_spell_length_across_sites"]
_cp=_S["correlation_ghi_temperature_pooled"]; _ch=_S["correlation_ghi_relative_humidity_pooled"]
STAT_ROWS=[
 ["Daily GHI distribution by site (n=1,096 each)","; ".join(f"{s}: median {_S['by_site'][s]['descriptive']['ghi_kwh_m2_day']['median']}, IQR {_S['by_site'][s]['descriptive']['ghi_kwh_m2_day']['q1']}–{_S['by_site'][s]['descriptive']['ghi_kwh_m2_day']['q3']} kWh/m²/day" for s in _site_names),"All four sites are high-resource; the spread within a site (season + weather) dwarfs the difference between site medians."],
 ["Site differences — Kruskal-Wallis (GHI)",f"H={_kg['H']:.1f}, {_p(_kg['p_value'])}, epsilon²={_kg['epsilon_squared']}","Statistically detectable but tiny effect: site choice matters far less for GHI than season and soiling management."],
 ["Dry-spell length — Kruskal-Wallis + distribution",f"H={_ks['H']:.1f}, {_p(_ks['p_value'])}, epsilon²={_ks['epsilon_squared']}; longest spells: "+ ", ".join(f"{s} {sites[s]['longest_dry_spell_days']}d" for s in _site_names),"Rain-reset frequency differs much more by site than GHI does — cleaning cadence should be site-specific."],
 ["Correlation — GHI vs temperature (pooled daily)",f"Pearson r={_cp['pearson_r']} (Fisher 95% CI {_cp['pearson_fisher_ci95']}); Spearman rho={_cp['spearman_rho']}","Sunny days are hotter days, largely through the shared annual cycle — association, not a panel-efficiency estimate."],
 ["Correlation — GHI vs relative humidity (pooled)",f"Pearson r={_ch['pearson_r']} (Fisher 95% CI {_ch['pearson_fisher_ci95']}); Spearman rho={_ch['spearman_rho']}","Humid periods are cloudier periods in this series; humidity is not a dust measurement."],
 ["Trend — seasonality-adjusted OLS GHI by site","; ".join(f"{s}: {_S['by_site'][s]['harmonic_trend_ghi']['slope_kwh_m2_day_per_year']:+.3f}/yr ({_p(_S['by_site'][s]['harmonic_trend_ghi']['p_value'])})" for s in _site_names),"Three years cannot establish a solar-resource trend; slopes are descriptive drift with optimistic CIs (autocorrelation)."],
 ["Block bootstrap — mean daily GHI (30-day blocks, seed 42)","; ".join(f"{s}: {_S['by_site'][s]['bootstrap_mean_ghi_block']['estimate']} [{_S['by_site'][s]['bootstrap_mean_ghi_block']['ci95_percentile'][0]}–{_S['by_site'][s]['bootstrap_mean_ghi_block']['ci95_percentile'][1]}]" for s in _site_names),"Site mean GHI is precisely estimated from 3 years of daily data — uncertainty sits in soiling, not in the resource."],
 ["Capacity growth — CAGR + additions (published)",f"390 MW (2022) → 11,882 MW (2025); CAGR {_S['capacity']['cagr_2022_2025_pct']}%/yr off a near-zero base; 2025 addition ~{_S['capacity']['additions_mw_derived']['2024-2025']:,.0f} MW","Cleaning demand scales with a fleet that roughly doubled in each of the last two published years (secondary IRENA figures)."]]
STATS_NOTE="Honesty on rich data: 4,384 daily rows give precise weather statistics, but daily weather is seasonal/autocorrelated and soiling is not measured here. Published soiling ranges (Sakaka 5–20%) are site/period-specific — no single optimal interval or SAR saving is claimed without plant data."
FINDINGS=[
 "All four sites exceed 2,100 kWh/m²/yr in real NASA POWER daily data (2023–2025), and site medians differ little — the resource is not the differentiator.",
 "Rain rarely resets dust: dry days (<1 mm) are 92–99% of days, and the longest dry spell reaches 616 days at the NEOM-area point vs 137 days at Jeddah.",
 "Kruskal-Wallis confirms site GHI differences are statistically detectable but tiny in effect (epsilon²≈0.006), while dry-spell regimes differ materially — cleaning cadence should follow dry-spell risk, not GHI rank.",
 "Published evidence puts Sakaka soiling losses at 5–20% with optimal mechanised intervals of 15 days (dry), 30 days (wet) and 18 days (yearly) — quoted from the study, not re-optimised here.",
 "Installed solar PV grew from 390 MW (2022) to 11,882 MW (2025) on published IRENA figures, so cleaning capacity is a fleet-scale problem, not a single-plant chore."]
RECOMMENDATIONS=[
 "Adopt the published Sakaka interval range (15d dry / 30d wet / 18d yearly) as the prior, then instrument a soiling station and re-derive the interval from measured soiling ratio, cleaning cost, water limit and tariff.",
 "Prioritise cleans ahead of the summer GHI peak and after long dry/windy spells identified in the real weather series — losses cost most when GHI is highest.",
 "Set cadence by site dry-spell regime (NEOM-area/Riyadh/Sakaka long spells vs Jeddah shorter), not by small GHI differences.",
 "Budget cleaning crews, water and mechanisation against the rapidly growing published fleet, and re-verify secondary capacity figures before procurement."]

fig=ROOT/"reports/figures"; fig.mkdir(parents=True,exist_ok=True); charts=[]
names=list(sites)
s1=bar_svg("Mean annual GHI by site (NASA POWER 2023-2025)",names,[("kWh/m2/year",[sites[s]["mean_annual_ghi_kwh_m2"] for s in names])],"real daily data summed by year, averaged")
(fig/"site_ghi.svg").write_text(s1); charts.append(("Solar resource by site",s1,"All four sites exceed 2,000 kWh/m2/yr in the real NASA POWER series."))
months=[str(m) for m in range(1,13)]
s2=line_svg("Monthly mean daily GHI by site",months,[(s,[sites[s]["monthly_mean_ghi"][m] for m in months]) for s in names],"kWh/m2/day")
(fig/"monthly_ghi.svg").write_text(s2); charts.append(("Seasonality of GHI",s2,"Summer peak and winter trough drive when soiling losses cost most energy — a weather fact, not a soiling measurement."))
s3=bar_svg("Weather-risk proxies by site",names,[("Longest dry spell (days)",[sites[s]["longest_dry_spell_days"] for s in names]),
 ("Hot days Tmax>=45C /yr",[sites[s]["hot_days_tmax_ge45_per_year"] for s in names]),
 ("Windy days WS>=6m/s /yr",[sites[s]["windy_days_ws10m_ge6_per_year"] for s in names])],"computed from real daily NASA POWER data")
(fig/"weather_risk.svg").write_text(s3); charts.append(("Weather-risk proxies",s3,"Long dry spells mean rain rarely resets soiling; proxies only — dust itself is not measured here."))
s4=bar_svg("Installed solar PV capacity, Saudi Arabia (IRENA via secondary)",list(res["installed_solar_pv_mw_irena"]),
 [("MW",list(res["installed_solar_pv_mw_irena"].values()))],"MW; 2025 may be provisional")
(fig/"solar_capacity.svg").write_text(s4); charts.append(("Published solar capacity",s4,"Capacity roughly doubled in each of 2024 and 2025 on published figures — cleaning demand scales with fleet size."))
# new chart: daily GHI distribution histogram by site (real daily rows)
_bins=[0,2,3,4,5,6,7,8,10]; _blab=[f"{_bins[i]}-{_bins[i+1]}" for i in range(len(_bins)-1)]
_hist=[]
for _s in names:
    _v=nasa[nasa.site==_s].ghi_kwh_m2_day.values
    _hist.append((_s,[round(100*float(((_v>=_bins[i])&(_v<_bins[i+1])).mean()),1) for i in range(len(_bins)-1)]))
s5=bar_svg("Daily GHI distribution by site (% of days)",_blab,_hist,"kWh/m2/day bins; real NASA POWER daily rows 2023-2025")
(fig/"ghi_distribution.svg").write_text(s5)
charts.append(("GHI distribution",s5,"Most days cluster at 5–8 kWh/m²/day at every site; low-GHI days are the minority — soiling losses apply to a high baseline."))
# new chart: dry-spell exceedance (share of dry days in spells at least X days)
_thr=[7,14,30,60,90,180]; _exc=[]
for _s in names:
    _sp=_spells(nasa[nasa.site==_s].sort_values("date").precipitation_mm_day.values)
    _exc.append((_s,[round(100*sum(x for x in _sp if x>=t)/max(sum(_sp),1),1) for t in _thr]))
s6=line_svg("Dry days locked in long spells (% of dry days)",[f">={t}d" for t in _thr],_exc,
 "% of dry days belonging to spells at least this long; real daily data")
(fig/"dry_spell_exceedance.svg").write_text(s6)
charts.append(("Dry-spell exceedance",s6,"At the driest sites most dry days sit inside very long spells — rain cannot be the cleaning plan."))
(ROOT/"reports/results.json").write_text(json.dumps(res,indent=2))
rows=[[s,f"{sites[s]['mean_annual_ghi_kwh_m2']:,.0f}",sites[s]["mean_temp_c"],sites[s]["mean_annual_rain_mm"],
 sites[s]["longest_dry_spell_days"],sites[s]["hot_days_tmax_ge45_per_year"],sites[s]["windy_days_ws10m_ge6_per_year"]] for s in names]
write_dashboard(ROOT/"dashboard/index.html","Solar Cleaning Risk: Great Sun, Almost No Rain to Help",
 "Project 11 · Solar panel cleaning optimisation",
 "Four Saudi sites all receive over 2,100 kWh/m²/yr in real NASA POWER daily data — but dry days are 92–99% of the year and the longest dry spell reaches 616 days. Rain will not clean your panels. Published Sakaka evidence puts soiling losses at 5–20%, so cleaning cadence is a revenue decision, not housekeeping.",
 "Use the published Sakaka interval range as the starting hypothesis, measure site soiling ratio before fixing a schedule, and time cleans around the summer GHI peak and long dry spells.",
 [("NASA daily rows",f"{len(nasa):,}","4 sites x 1,096 days, real"),("Longest dry spell","616 days","NEOM-area point, 2023-2025"),
  ("Sakaka soiling loss (published)","5-20%","2020-2024 study range"),("Solar PV 2025 (IRENA)","11,882 MW","secondary, may be provisional")],
 FINDINGS,charts,res["method_stages"],STAT_ROWS,STATS_NOTE,RECOMMENDATIONS,
 source_list(df)+[("NASA POWER Daily API (per-site request URL on every daily row)","https://power.larc.nasa.gov/docs/services/api/","primary")],
 res["limitations"],"ORMITA Analytics Lab · Project 11 · NASA retrieved 2026-12-20, aggregates 2026-12-22 · No single optimal interval claimed")
print(json.dumps(res["audit"]),res["nasa_power"])
