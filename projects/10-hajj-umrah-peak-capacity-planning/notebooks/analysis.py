"""Project 10 analysis — published GASTAT/SPA Hajj-Umrah aggregates only. No simulated operations layer."""
import json
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
df=pd.read_csv(ROOT/"data/published_aggregates.csv",dtype={"period":str})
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

def val(metric,period):
    d=df[(df.metric==metric)&(df.period==str(period))]
    return float(d.value.iloc[0]) if len(d) else None
hajj={y:val("Hajj pilgrims total",y) for y in ["2023","2024","2025","2026"]}
ext25=val("Hajj pilgrims external",2025); air25=val("Hajj pilgrims arriving by air",2025)
um_abroad={y:val("Umrah performers from abroad",y) for y in ["2023","2024"]}
um_total24=val("Umrah performers total incl domestic",2024); target=val("Umrah performers from abroad target",2030)
trains=val("Haramain trains",2026); seats=val("Haramain seats per train",2026); season_seats=val("Haramain Hajj-season seats offered 1-20 Dhu Al-Qidah",2026)
# arithmetic on published values only, labelled derived
gap_to_target=target-um_abroad["2024"]; required_cagr=(target/um_abroad["2024"])**(1/6)-1
res={"project":"10-hajj-umrah-peak-capacity-planning",
 "scope":"Published aggregates only: GASTAT Hajj counts, Umrah counts and Vision 2030 target, Haramain published capacity. No hourly/queue simulation — no published hourly demand series exists in the sources.",
 "audit":audit(df),"hajj_pilgrims_total":hajj,
 "hajj_change_2024_2025_pct":round(100*(hajj["2025"]/hajj["2024"]-1),2),
 "hajj_2025_external_share_pct":round(100*ext25/hajj["2025"],2),
 "hajj_2025_air_share_of_external_pct":round(100*air25/ext25,2),
 "umrah_from_abroad":um_abroad,"umrah_total_incl_domestic_2024":um_total24,
 "umrah_domestic_implied_2024_derived":um_total24-um_abroad["2024"],
 "vision2030_umrah_from_abroad_target":target,"gap_2024_to_target":gap_to_target,
 "required_cagr_2024_2030_pct_derived":round(100*required_cagr,2),
 "haramain":{"trains":trains,"seats_per_train":seats,"fleet_seats_one_departure_wave_derived":trains*seats,
 "hajj_season_seats_offered_1_20_dhu_al_qidah_2026":season_seats,
 "season_seats_per_hajj_pilgrim_2026_derived":round(season_seats/hajj["2026"],3)},
 "forecast":"No single forecast headline: the 30M figure is a policy target, not a forecast; required CAGR is arithmetic, labelled derived.",
 "limitations":["Only 13 published aggregate rows; Hajj 2023/2024 and Umrah rows are secondary/press-only transcriptions (flagged), GASTAT 2025 and SPA rows are primary.",
 "Hajj is a fixed-date peak (~1.7-1.8M) while Umrah is year-round and an order of magnitude larger; the two must not be added into one capacity number without a calendar model, which published aggregates do not support.",
 "No published hourly arrival, queue or wait-time series was sourced, so peak-hour capacity and waiting times are not estimated.",
 "Derived figures (domestic Umrah residual, required CAGR, seats per pilgrim) are arithmetic on published values, not published statistics.",
 "2026 Hajj total is secondary-flagged; re-verify against the GASTAT primary release before operational use."]}
# --- statistics block: published Hajj/Umrah aggregates only (tiny n, stated plainly) ---
_hy=[2023,2024,2025,2026]; _hv=[hajj[str(y)] for y in _hy]
_yoy=[100*(_hv[i]/_hv[i-1]-1) for i in range(1,4)]
_path={str(y):round(um_abroad["2024"]*(1+required_cagr)**(y-2024)) for y in range(2025,2031)}
res["statistics"]={
 "note":"Only 13 published aggregate rows. Hajj n=4, Umrah-from-abroad n=2: trend/correlation tests are descriptive at best and several are not estimable — that is reported, not papered over. The 30M figure is a policy target; the required path is derived arithmetic, not a forecast.",
 "descriptive":{"hajj_pilgrims_total":describe(_hv),"hajj_yoy_change_pct":describe(_yoy),
   "umrah_from_abroad":describe(list(um_abroad.values()))},
 "trend_hajj_total":trend_block(_hy,_hv),
 "trend_umrah_from_abroad":trend_block([2023,2024],[um_abroad["2023"],um_abroad["2024"]]),
 "correlation_hajj_vs_umrah_from_abroad_2023_2024":corr_pair([hajj["2023"],hajj["2024"]],[um_abroad["2023"],um_abroad["2024"]]),
 "shares_wilson":{"hajj_2025_external":wilson_pct(ext25,hajj["2025"]),
   "hajj_2025_air_of_external":wilson_pct(air25,ext25),
   "umrah_2024_from_abroad_of_total":wilson_pct(um_abroad["2024"],um_total24),
   "haramain_season_seats_per_2026_pilgrim":res["haramain"]["season_seats_per_hajj_pilgrim_2026_derived"]},
 "group_test_composition_hajj2025_vs_umrah2024":{**chi2([[ext25,hajj["2025"]-ext25],[um_abroad["2024"],um_total24-um_abroad["2024"]]]),
   "table":"rows: Hajj 2025 [external, domestic implied], Umrah 2024 [from abroad, domestic residual derived]",
   "external_share_gap_pp":round(100*ext25/hajj["2025"]-100*um_abroad["2024"]/um_total24,2),
   "odds_ratio_external":round((ext25/(hajj["2025"]-ext25))/(um_abroad["2024"]/(um_total24-um_abroad["2024"])),3)},
 "bootstrap_median_hajj_total":bootstrap_ci(_hv),
 "bootstrap_mean_hajj_total":bootstrap_ci(_hv,stat="mean"),
 "cagr_pct":{"umrah_from_abroad_2023_2024_observed_one_year":cagr_pct(um_abroad["2023"],um_abroad["2024"],1),
   "umrah_required_2024_2030_to_target_derived":res["required_cagr_2024_2030_pct_derived"],
   "hajj_2023_2026":cagr_pct(_hv[0],_hv[3],3),"hajj_2023_2025":cagr_pct(_hv[0],_hv[2],2)},
 "decomposition":{"umrah_2024_total":um_total24,"umrah_2024_from_abroad":um_abroad["2024"],
   "umrah_2024_domestic_residual_derived":um_total24-um_abroad["2024"],
   "gap_2024_to_2030_target":gap_to_target,
   "gap_as_pct_of_2024_from_abroad":round(100*gap_to_target/um_abroad["2024"],1),
   "required_path_from_abroad_derived_not_forecast":_path},
 "mann_whitney_note":"Mann-Whitney/Kruskal are not run between Hajj and Umrah totals: they are unlike quantities (fixed-date peak vs year-round programme), so a rank test would answer no decision question. Composition is compared by chi-square effect size instead."}
res["method_stages"]=[
 ("1 · Frame the decision","Two different capacity problems — a fixed-date Hajj peak and a year-round Umrah growth programme — must not be merged into one number."),
 ("2 · Collect published aggregates only","13 rows (GASTAT/SPA primary, flagged secondary transcriptions), one source URL per row; no hourly layer is invented."),
 ("3 · Reconcile and derive transparently","Domestic residuals, shares, seats-per-pilgrim and required CAGR are arithmetic on published values, labelled derived."),
 ("4 · Describe","Levels, year-on-year changes, composition shares with Wilson intervals."),
 ("5 · Test what the tiny sample allows","OLS/Spearman/Mann-Kendall on 4 Hajj points (descriptive), chi-square composition effect, bootstrap intervals (seed 42); n=2 Umrah trend/correlation declared not estimable."),
 ("6 · Decompose the target gap","Gap to 30M, required compound path by year, and observed one-year growth vs the required rate."),
 ("7 · Decide with limits stated","Air-arrival focus for Hajj, annual path-tracking for Umrah; sources and limitations close the report.")]
_S=res["statistics"]; _d=_S["descriptive"]["hajj_pilgrims_total"]; _th=_S["trend_hajj_total"]
_sh=_S["shares_wilson"]; _chi=_S["group_test_composition_hajj2025_vs_umrah2024"]; _bs=_S["bootstrap_median_hajj_total"]
STAT_ROWS=[
 ["Hajj total — descriptive (n=4 years)",f"Median {_d['median']:,.0f}, range {_d['min']:,.0f}–{_d['max']:,.0f}, CV {_d['cv_pct']}%","Hajj is a stable ~1.7–1.8M peak: plan for the level and its date, not for growth."],
 ["Hajj trend — OLS / Spearman / Mann-Kendall",f"Slope {_th['ols']['slope_per_x_unit']:,.0f}/yr, 95% CI [{_th['ols']['slope_ci95'][0]:,.0f}, {_th['ols']['slope_ci95'][1]:,.0f}], {_p(_th['ols']['p_value'])}, R²={_th['ols']['r_squared']}; rho={_th['spearman_vs_time']['rho']}; MK tau={_th['mann_kendall']['tau']} ({_p(_th['mann_kendall']['p_value'])})","Four points cannot establish a Hajj trend: the interval includes growth and decline. The 2025 dip is a level shift to monitor, not a proven trajectory."],
 ["Umrah from abroad — trend/correlation",f"2023→2024 {_S['cagr_pct']['umrah_from_abroad_2023_2024_observed_one_year']:+.1f}% in one year; n=2 so OLS CI, Spearman and Fisher CI are not estimable","One growth observation is not a trend. Judge progress against the required path each year instead."],
 ["Composition shares — Wilson 95% CI",f"Hajj 2025 external {_sh['hajj_2025_external']['share_pct']}% [{_sh['hajj_2025_external']['wilson_ci95_pct'][0]}–{_sh['hajj_2025_external']['wilson_ci95_pct'][1]}]; air share of external {_sh['hajj_2025_air_of_external']['share_pct']}%; Umrah 2024 from abroad {_sh['umrah_2024_from_abroad_of_total']['share_pct']}% of total","Hajj is externally dominated and air-fed; Umrah is majority-domestic. The binding constraints are different systems. Wilson intervals are razor-thin because counts are huge — they do not capture transcription/measurement error."],
 ["Group test — composition Hajj vs Umrah (chi-square)",f"Cramer's V={_chi['cramers_v']}, external-share gap {_chi['external_share_gap_pp']} pp, odds ratio {_chi['odds_ratio_external']}","A large composition effect: external share differs by ~43 points. The chi-square p-value is not sampling inference on population counts — the effect size is the result."],
 ["Bootstrap — median Hajj total (seed 42)",f"Median {_bs['estimate']:,.0f}, 95% CI [{_bs['ci95_percentile'][0]:,.0f}, {_bs['ci95_percentile'][1]:,.0f}] (n=4)","Resampling 4 annual totals shows how fragile any 'typical Hajj' figure is — use the published range for planning."],
 ["Target-gap decomposition + CAGR",f"Gap {gap_to_target/1e6:.2f}M = {_S['decomposition']['gap_as_pct_of_2024_from_abroad']}% of 2024 from-abroad volume; required CAGR {res['required_cagr_2024_2030_pct_derived']}%/yr (derived)","Closing the gap needs ~10%/yr every year to 2030 — slower than the single observed 2023→24 jump, but it must be sustained for six years."]]
STATS_NOTE="Small-sample honesty: 13 published rows; Hajj n=4 and Umrah n=2, so several tests are not estimable and are declared as such. No hourly/queue estimate, no causal claim, and the 2030 target path is derived arithmetic — not a forecast."
FINDINGS=[
 f"Hajj is a fixed-date peak of about 1.7–1.8M pilgrims: {hajj['2025']:,.0f} in 2025 ({res['hajj_change_2024_2025_pct']}% vs 2024), {res['hajj_2025_external_share_pct']}% external and {res['hajj_2025_air_share_of_external_pct']}% of those arriving by air.",
 f"Umrah from abroad reached {um_abroad['2024']/1e6:.2f}M in 2024 against the 30M Vision 2030 target — a gap of {gap_to_target/1e6:.2f}M requiring ~{res['required_cagr_2024_2030_pct_derived']}%/yr compound growth (derived, not a forecast).",
 "The two systems have opposite composition: Hajj is ~90% external, while Umrah's published 2024 total is majority-domestic (18.88M implied residual of 35.80M).",
 f"Haramain published capacity — {trains:.0f} trains × {seats:.0f} seats, {season_seats/1e6:.2f}M season seats offered — equals {res['haramain']['season_seats_per_hajj_pilgrim_2026_derived']} seats per 2026 Hajj pilgrim (derived; not all pilgrims use the train).",
 "Four Hajj points show no statistically established trend; the 2025 dip needs the next primary release before it is called a direction."]
RECOMMENDATIONS=[
 "Treat air-arrival and airport-to-Makkah transfer capacity as the Hajj peak constraint to verify first with operators.",
 "Judge Umrah programme progress annually against the ~10%/yr required path (2025: ~18.6M, 2027: ~22.5M on derived arithmetic), not against the 2030 target alone.",
 "Before any hourly/queue planning, obtain measured arrival profiles — published aggregates cannot support peak-hour or wait-time numbers.",
 "Re-verify the secondary-flagged 2026 Hajj total against the GASTAT primary release before operational use."]

fig=ROOT/"reports/figures"; fig.mkdir(parents=True,exist_ok=True); charts=[]
s1=bar_svg("Hajj pilgrims (published totals)",list(hajj),[("Pilgrims (millions)",[v/1e6 for v in hajj.values()])],"millions; 2026 secondary-flagged")
(fig/"hajj_pilgrims.svg").write_text(s1); charts.append(("Hajj pilgrims",s1,f"2025 total fell {abs(res['hajj_change_2024_2025_pct'])}% vs 2024; external pilgrims were {res['hajj_2025_external_share_pct']}% of the 2025 total."))
s2=bar_svg("Umrah performers from abroad vs 2030 target",["2023","2024","2030 target"],[("Millions",[um_abroad["2023"]/1e6,um_abroad["2024"]/1e6,target/1e6])],"millions/year; target is policy, not forecast")
(fig/"umrah_vs_target.svg").write_text(s2); charts.append(("Umrah vs Vision target",s2,f"Closing the 2024 gap needs ~{res['required_cagr_2024_2030_pct_derived']}%/yr compound growth (derived arithmetic)."))
s3=bar_svg("Umrah 2024: from abroad vs domestic (derived residual)",["2024"],[("From abroad (M)",[um_abroad["2024"]/1e6]),("Domestic residual (M)",[(um_total24-um_abroad["2024"])/1e6])],"millions; domestic = published total minus published abroad")
(fig/"umrah_mix_2024.svg").write_text(s3); charts.append(("Umrah mix 2024",s3,"Domestic performers are the larger share of the published 2024 total."))
s4=bar_svg("Haramain published capacity",["Fleet seats (35x417)","Season seats offered"],[("Seats (thousands)",[trains*seats/1e3,season_seats/1e3])],"thousand seats; season = 1-20 Dhu Al-Qidah 2026 (SPA)")
(fig/"haramain_capacity.svg").write_text(s4); charts.append(("Haramain capacity",s4,f"Season seats offered equal {res['haramain']['season_seats_per_hajj_pilgrim_2026_derived']} per 2026 Hajj pilgrim (derived; not all pilgrims use the train)."))
# new chart: required path to target (derived arithmetic, labelled not a forecast)
_yrs=["2023","2024","2025","2026","2027","2028","2029","2030"]
_actual=[um_abroad["2023"]/1e6,um_abroad["2024"]/1e6]+[None]*6
_req=[None,um_abroad["2024"]/1e6]+[_path[str(y)]/1e6 for y in range(2025,2031)]
s5=line_svg("Umrah from abroad: actual vs required path to 30M",_yrs,
 [("Published actual (M)",_actual),("Required path, derived (M)",_req)],
 "millions/year; required path = 10.0%/yr compound arithmetic, not a forecast")
(fig/"umrah_required_path.svg").write_text(s5)
charts.append(("Required path to the 2030 target",s5,"Each year on the derived path is a checkpoint: falling below it raises the growth rate still needed afterwards."))
# new chart: composition contrast
s6=bar_svg("Who comes from abroad? Hajj 2025 vs Umrah 2024",["Hajj 2025","Umrah 2024"],
 [("External / from abroad %",[res["hajj_2025_external_share_pct"],round(100*um_abroad["2024"]/um_total24,1)]),
  ("Domestic %",[round(100-res["hajj_2025_external_share_pct"],1),round(100-100*um_abroad["2024"]/um_total24,1)])],
 "% of published total; Umrah domestic is the derived residual")
(fig/"external_share_contrast.svg").write_text(s6)
charts.append(("Composition contrast",s6,"Hajj capacity is an international-arrivals problem; Umrah capacity is majority-domestic and year-round."))
(ROOT/"reports/results.json").write_text(json.dumps(res,indent=2))
rows=[[m,p,f"{float(v):,.0f}",u,t] for m,p,v,u,t in zip(df.metric,df.period,df.value,df.unit,df.source_type)]
write_dashboard(ROOT/"dashboard/index.html","Hajj & Umrah: Two Peaks, Two Different Capacity Problems",
 "Project 10 · Hajj & Umrah peak capacity planning",
 "Hajj is a fixed-date peak of about 1.7–1.8M pilgrims, 90% external and 95% of those arriving by air. Umrah from abroad reached 16.92M in 2024 against a 30M Vision 2030 target — closing that gap needs about 10.0% compound growth every year. One is an arrivals problem; the other is a growth programme.",
 "Plan Hajj as a short, externally-dominated peak where air-arrival capacity binds first, and Umrah as a year-round programme judged against the required ~10%/yr path — never merge them into one capacity number.",
 [("Hajj 2025",f"{hajj['2025']/1e6:.2f}M",f"{res['hajj_change_2024_2025_pct']}% vs 2024"),("Umrah from abroad 2024",f"{um_abroad['2024']/1e6:.1f}M","vs 30M 2030 target"),
  ("Required CAGR to target",f"{res['required_cagr_2024_2030_pct_derived']}%/yr","derived arithmetic, not a forecast"),("Haramain season seats",f"{season_seats/1e6:.2f}M","1-20 Dhu Al-Qidah 2026 (SPA)")],
 FINDINGS,charts,res["method_stages"],STAT_ROWS,STATS_NOTE,RECOMMENDATIONS,
 source_list(df),res["limitations"],"ORMITA Analytics Lab · Project 10 · Sources retrieved 2026-12-20 · Target is policy, not a forecast")
print(json.dumps(res["audit"]),res["required_cagr_2024_2030_pct_derived"])
