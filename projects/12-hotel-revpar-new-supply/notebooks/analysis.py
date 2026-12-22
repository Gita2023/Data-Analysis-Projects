"""Project 12 analysis — published tourism/hotel aggregates only. No simulated hotel panel."""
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

def val(metric,segment,period):
    d=df[(df.metric==metric)&(df.segment==segment)&(df.period==str(period))]
    return float(d.value.iloc[0]) if len(d) else None
occ_q4_25=val("Hotel room occupancy","Saudi Arabia","2025-Q4"); occ_q4_24=val("Hotel room occupancy","Saudi Arabia","2024-Q4")
adr_q4_25=val("Hotel average daily room rate","Saudi Arabia","2025-Q4"); adr_q4_24=val("Hotel average daily room rate","Saudi Arabia","2024-Q4")
# derived RevPAR identity on published GASTAT values, labelled derived
revpar_q4_25=round(occ_q4_25/100*adr_q4_25,1); revpar_q4_24=round(occ_q4_24/100*adr_q4_24,1)
regions={}
for reg in ["Makkah region","Madinah region","Riyadh region"]:
    regions[reg]={"rooms":val("Rooms, all licensed facilities",reg,2025),
     "occupancy_pct":val("Occupancy, all licensed facilities",reg,2025),
     "adr_sar":val("ADR, all licensed facilities",reg,2025),
     "revpar_sar_published":val("RevPAR, all licensed facilities",reg,2025)}
    o,a=regions[reg]["occupancy_pct"],regions[reg]["adr_sar"]
    regions[reg]["revpar_identity_check_sar"]=round(o/100*a,1) if o and a else None
stock=val("Quality hotel stock","Saudi Arabia","2025-09"); pipeline=val("Rooms under construction or advanced planning","Saudi Arabia","2026-02")
planned=val("Planned hotel rooms, all stages","Saudi Arabia","2026-02")
res={"project":"12-hotel-revpar-new-supply",
 "scope":"Published aggregates only: GASTAT tourism establishments, DataSaudi, Knight Frank supply/pipeline, and secondary JLL/Ministry/AJ&Co reporting (flagged). No simulated hotel panel; definitions differ by source and are never blended.",
 "audit":audit(df),
 "gastat_q4":{"occupancy_pct":{"2024-Q4":occ_q4_24,"2025-Q4":occ_q4_25},
  "adr_sar":{"2024-Q4":adr_q4_24,"2025-Q4":adr_q4_25},
  "revpar_sar_derived_identity":{"2024-Q4":revpar_q4_24,"2025-Q4":revpar_q4_25},
  "revpar_change_pct_derived":round(100*(revpar_q4_25/revpar_q4_24-1),2)},
 "regions_2025_secondary":regions,
 "supply":{"quality_stock_rooms_2025_09":stock,"under_construction_or_advanced_2026_02":pipeline,
  "planned_all_stages_2026_02":planned,"pipeline_vs_stock_pct_derived":round(100*pipeline/stock,1)},
 "tourists_2025_million":{"total":val("Tourists, inbound + domestic","Saudi Arabia",2025),
  "inbound":val("Inbound tourists","Saudi Arabia",2025),"domestic":val("Domestic tourists","Saudi Arabia",2025)},
 "forecast":"No single RevPAR forecast headline: published sources disagree on level by definition (GASTAT vs Knight Frank quality set vs licensed-facility set), so a blended forecast would be invented precision.",
 "limitations":["Occupancy/ADR/RevPAR levels are not comparable across sources: GASTAT licensed establishments, Knight Frank quality stock, and AJ&Co/Hotelier secondary sets cover different universes — compare within a source only.",
 "36 of 60 rows are secondary/press-only (flagged per row); re-verify against primary releases before investment use.",
 "Pipeline rooms are announced/planned supply, not openings; timing and completion are not published per project here.",
 "Derived RevPAR (occupancy x ADR) is an identity on published rounded inputs, so small differences vs published RevPAR are rounding.",
 "No causal claim that new supply caused ADR/RevPAR moves; both are reported as published co-movement only."]}
regs=list(regions)
# --- statistics block: published hotel aggregates only; definitions never blended ---
_ro=_np.array([regions[r]["occupancy_pct"] for r in regs],float)
_ra=_np.array([regions[r]["adr_sar"] for r in regs],float)
_rr=_np.array([regions[r]["revpar_sar_published"] for r in regs],float)
_rm=_np.array([regions[r]["rooms"] for r in regs],float)
_cities=["Makkah","Jeddah","Madinah"]
_co=_np.array([val("Hotel occupancy, city average",c,2025) for c in _cities],float)
_ca=_np.array([(val("Hotel ADR, city average",c,2025) or val("Hotel ADR, city average (Ministry of Tourism-based, indicative)",c,2025)) for c in _cities],float)
_log_occ=float(_np.log(occ_q4_25/occ_q4_24)); _log_adr=float(_np.log(adr_q4_25/adr_q4_24))
_fac24=val("Licensed tourism hospitality facilities","Saudi Arabia","2024-Q4")
_fac25=val("Licensed tourism hospitality facilities","Saudi Arabia","2025-Q4")
res["statistics"]={
 "note":"Cross-sections are tiny (3 regions, 3 cities) and GASTAT Q4 has 2 points; sources cover different universes and are never blended. Correlations/regressions on n=3 are descriptive only, Fisher CIs are undefined at n=3, and no causal supply->rate claim is made.",
 "descriptive":{"regions_occupancy_pct":describe(_ro),"regions_adr_sar":describe(_ra),
   "regions_revpar_sar":describe(_rr),"regions_rooms":describe(_rm),
   "cities_occupancy_pct":describe(_co),"cities_adr_sar":describe(_ca),
   "revpar_identity_residual_sar":{r:round(regions[r]["revpar_identity_check_sar"]-regions[r]["revpar_sar_published"],1) for r in regs}},
 "trend_gastat_q4_occupancy":trend_block([2024,2025],[occ_q4_24,occ_q4_25]),
 "trend_gastat_q4_adr":trend_block([2024,2025],[adr_q4_24,adr_q4_25]),
 "ols_regions_revpar_on_occupancy":ols(_ro,_rr),
 "ols_regions_revpar_on_adr":ols(_ra,_rr),
 "correlation_regions_occupancy_revpar":corr_pair(_ro,_rr),
 "correlation_regions_adr_revpar":corr_pair(_ra,_rr),
 "correlation_regions_rooms_revpar":corr_pair(_rm,_rr),
 "correlation_cities_occupancy_adr":corr_pair(_co,_ca),
 "group_test_occupied_room_composition_regions":{**chi2([[float(_rm[i]*_ro[i]/100),float(_rm[i]*(1-_ro[i]/100))] for i in range(3)]),
   "table":"rows: Makkah/Madinah/Riyadh region; columns: occupied vs unoccupied rooms implied by published rooms x occupancy (derived)",
   "occupancy_range_pp":round(float(_ro.max()-_ro.min()),1)},
 "bootstrap_median_regions_revpar":bootstrap_ci(_rr),
 "bootstrap_mean_cities_adr":bootstrap_ci(_ca,stat="mean"),
 "cagr_pct":{"licensed_facilities_q4_2024_q4_2025_one_year":cagr_pct(_fac24,_fac25,1),
   "note":"One-year change in licensed facility count (GASTAT primary); not a rooms CAGR and not a forecast."},
 "decomposition":{
   "revpar_log_change_q4":{"occupancy_log_points":round(100*_log_occ,2),"adr_log_points":round(100*_log_adr,2),
     "net_log_points":round(100*(_log_occ+_log_adr),2),
     "adr_share_of_gross_movement_pct":round(100*abs(_log_adr)/(abs(_log_occ)+abs(_log_adr)),1)},
   "pipeline":{"under_construction_or_advanced":pipeline,"planned_all_stages":planned,
     "planned_not_yet_advanced_derived":planned-pipeline,
     "advanced_share_of_planned_pct":round(100*pipeline/planned,1),
     "pipeline_vs_stock_pct_derived":res["supply"]["pipeline_vs_stock_pct_derived"],
     "holy_city_mega_share_of_planned_pct_derived":round(100*252000/planned,1)},
   "tourist_mix_2025_pct":{"inbound_share":round(100*res["tourists_2025_million"]["inbound"]/res["tourists_2025_million"]["total"],1),
     "domestic_share":round(100*res["tourists_2025_million"]["domestic"]/res["tourists_2025_million"]["total"],1)}},
 "mann_whitney_note":"Mann-Whitney/Kruskal across regions vs cities is not run: the sets use different definitions (all licensed facilities vs city averages), so a rank test would compare definitions, not markets. Composition effect is shown by chi-square Cramer's V with its caveat."}
res["method_stages"]=[
 ("1 · Frame the decision","Underwrite new supply on occupancy growth or on rate resilience? The published data must answer within each source's own definition."),
 ("2 · Collect published aggregates only","60 rows (GASTAT/DataSaudi/Knight Frank primary; flagged secondary JLL/Ministry/AJ&Co), one source URL per row; no simulated hotel panel."),
 ("3 · Reconcile identities","RevPAR = occupancy x ADR checked against published RevPAR per region; residuals are rounding, reported not hidden."),
 ("4 · Describe within definitions","Region and city distributions kept separate; levels are never compared across sources."),
 ("5 · Test what tiny cross-sections allow","OLS/correlation on n=3 declared descriptive, Fisher CI undefined at n=3, chi-square composition effect, bootstrap intervals (seed 42), Q4 trend declared not estimable from 2 points."),
 ("6 · Decompose RevPAR and pipeline","Log decomposition of the Q4 RevPAR fall into occupancy vs ADR; pipeline split into advanced vs earlier-stage and holy-city share."),
 ("7 · Decide with limits stated","Stress-test at flat-to-falling ADR; sources and limitations close the report.")]
_S=res["statistics"]; _dec=_S["decomposition"]["revpar_log_change_q4"]
_cor=_S["correlation_regions_occupancy_revpar"]; _crr=_S["correlation_regions_rooms_revpar"]
_chi=_S["group_test_occupied_room_composition_regions"]; _bs=_S["bootstrap_median_regions_revpar"]
STAT_ROWS=[
 ["Regions 2025 — descriptive (n=3, secondary)",f"Occupancy median {_S['descriptive']['regions_occupancy_pct']['median']:.0f}% (range {_ro.min():.0f}–{_ro.max():.0f}%); RevPAR median SAR {_S['descriptive']['regions_revpar_sar']['median']:.0f} (SAR {_rr.min():.0f}–{_rr.max():.0f})","Madinah leads RevPAR on occupancy; Makkah carries by far the most rooms at the lowest occupancy. Three regions describe, they do not infer."],
 ["GASTAT Q4 trend — occupancy & ADR (n=2)",f"Occupancy {occ_q4_24}% → {occ_q4_25}%; ADR SAR {adr_q4_24:,.0f} → {adr_q4_25:,.0f}; OLS CI/p/R² and Mann-Kendall not estimable from 2 points","Fuller hotels, lower rate — a two-point change to monitor next quarter, not an established trend."],
 ["RevPAR decomposition Q4 (log points)",f"Occupancy {_dec['occupancy_log_points']:+.1f}, ADR {_dec['adr_log_points']:+.1f}, net {_dec['net_log_points']:+.1f}; ADR = {_dec['adr_share_of_gross_movement_pct']}% of gross movement","The RevPAR fall is a rate story, not an occupancy story: ADR decline overwhelms the occupancy gain ~5-to-1."],
 ["Correlation — region occupancy vs RevPAR (n=3)",f"Pearson r={_cor['pearson_r']} ({_p(_cor['pearson_p_value'])}); Spearman rho={_cor['spearman_rho']} (exact {_p(_cor['spearman_p_value'])}); Fisher CI undefined at n=3","Directionally occupancy-led RevPAR, but n=3 cannot support inference — treat as a description of these three regions."],
 ["Correlation — region rooms vs RevPAR (n=3)",f"Pearson r={_crr['pearson_r']} ({_p(_crr['pearson_p_value'])}); Spearman rho={_crr['spearman_rho']}","The largest room base (Makkah) has the lowest RevPAR in this cross-section; no causal supply claim follows from 3 points."],
 ["Group test — occupied-room composition (chi-square)",f"Cramer's V={_chi['cramers_v']}; occupancy range {_chi['occupancy_range_pp']:.0f} pp across regions","Composition differs materially by region; the p-value is not sampling inference on room-stock counts — the occupancy gap is the effect."],
 ["Bootstrap — median region RevPAR (seed 42, n=3)",f"Median SAR {_bs['estimate']:.0f}, 95% CI [SAR {_bs['ci95_percentile'][0]:.0f}, SAR {_bs['ci95_percentile'][1]:.0f}]","With 3 regions the interval spans almost the whole range — a warning against quoting a single 'Saudi RevPAR'."],
 ["Supply decomposition + facilities CAGR",f"Advanced pipeline {pipeline:,.0f} rooms = {_S['decomposition']['pipeline']['advanced_share_of_planned_pct']}% of {planned:,.0f} planned; holy-city mega-projects ≈{_S['decomposition']['pipeline']['holy_city_mega_share_of_planned_pct_derived']}% of planned; licensed facilities +{_S['cagr_pct']['licensed_facilities_q4_2024_q4_2025_one_year']}% YoY (Q4)","Most planned supply is not yet advanced, and it concentrates in the holy cities — timing and location decide the pressure, not the headline pipeline."]]
STATS_NOTE="Small-sample honesty: 3 regions, 3 cities, 2 GASTAT Q4 points, and definitions that differ by source. Fisher CIs are undefined at n=3; Mann-Whitney across definitions is deliberately not run. No blended RevPAR forecast and no causal supply→rate claim."
FINDINGS=[
 f"In primary GASTAT data, occupancy rose to {occ_q4_25}% in 2025-Q4 (from {occ_q4_24}%) while ADR fell to SAR {adr_q4_25:,.0f} (from SAR {adr_q4_24:,.0f}), so derived RevPAR fell {abs(res['gastat_q4']['revpar_change_pct_derived'])}% to about SAR {revpar_q4_25:.0f} — fuller hotels, lower rate.",
 "Log decomposition shows the RevPAR fall is ~84% an ADR story: occupancy added +2.3 log points, ADR subtracted −12.3.",
 f"Knight Frank puts rooms under construction or advanced planning at {pipeline:,.0f}, equal to {res['supply']['pipeline_vs_stock_pct_derived']}% of the {stock:,.0f} quality-stock rooms (derived ratio), with {planned:,.0f} planned at all stages.",
 "Regionally (secondary, all licensed facilities): Madinah RevPAR SAR 310 on 73% occupancy, Riyadh SAR 295, Makkah SAR 196 on 52% occupancy with by far the largest room base (380,346).",
 "Tourists reached 123.0M in 2025 (DataSaudi primary) — 29.3M inbound, 93.3M domestic — demand volume is not the constraint the published data identify; rate is."]
RECOMMENDATIONS=[
 "Stress-test openings at flat-to-falling ADR even if occupancy holds; do not underwrite on occupancy growth alone.",
 "Differentiate by market: Madinah occupancy-led, Makkah volume-heavy with the largest room base and lowest occupancy, Riyadh rate-led.",
 "Phase exposure to the pipeline by stage and city: most planned rooms are not yet advanced and concentrate in holy-city mega-projects.",
 "Re-verify secondary city/region figures against primary Ministry/GASTAT releases before committing capital."]

fig=ROOT/"reports/figures"; fig.mkdir(parents=True,exist_ok=True); charts=[]
s1=bar_svg("GASTAT Q4 occupancy and ADR",["2024-Q4","2025-Q4"],[("Occupancy %",[occ_q4_24,occ_q4_25]),("ADR SAR/10",[adr_q4_24/10,adr_q4_25/10])],"primary GASTAT; ADR scaled /10 for display")
(fig/"gastat_q4_occupancy_adr.svg").write_text(s1); charts.append(("GASTAT Q4: occupancy up, ADR down",s1,f"Derived RevPAR fell {abs(res['gastat_q4']['revpar_change_pct_derived'])}% (SAR {revpar_q4_24} to {revpar_q4_25}) despite higher occupancy."))
regs=list(regions)
s2=bar_svg("2025 RevPAR by region (secondary, all licensed facilities)",regs,[("RevPAR SAR",[regions[r]["revpar_sar_published"] for r in regs]),
 ("Occupancy % x3",[regions[r]["occupancy_pct"]*3 for r in regs])],"AJ&Co analysis of Ministry data; occupancy scaled x3")
(fig/"revpar_by_region.svg").write_text(s2); charts.append(("RevPAR by region 2025",s2,"Madinah leads on occupancy; Makkah carries by far the most rooms at the lowest occupancy."))
s3=bar_svg("Quality stock vs pipeline (Knight Frank)",["Stock Sep 2025","Under constr./advanced","Planned all stages"],
 [("Rooms (thousands)",[stock/1e3,pipeline/1e3,planned/1e3])],"thousand rooms, published")
(fig/"supply_pipeline.svg").write_text(s3); charts.append(("Supply pipeline",s3,f"Rooms under construction/advanced planning equal {res['supply']['pipeline_vs_stock_pct_derived']}% of current quality stock (derived ratio)."))
cities=["Makkah","Jeddah","Madinah"]
s4=bar_svg("City ADR and occupancy 2025 (JLL via secondary)",cities,
 [("ADR SAR/10",[val("Hotel ADR, city average",c,2025)/10 if val("Hotel ADR, city average",c,2025) else val("Hotel ADR, city average (Ministry of Tourism-based, indicative)",c,2025)/10 for c in cities]),
  ("Occupancy %",[val("Hotel occupancy, city average",c,2025) for c in cities])],"secondary reporting; ADR scaled /10")
(fig/"city_adr_occupancy.svg").write_text(s4); charts.append(("City ADR vs occupancy",s4,"Madinah: highest occupancy, lowest ADR of the three western cities (secondary JLL figures)."))
# new chart: RevPAR log decomposition Q4
s5=bar_svg("Why RevPAR fell: log decomposition 2024-Q4 to 2025-Q4",
 ["Occupancy contribution","ADR contribution","Net RevPAR change"],
 [("Log points (x100)",[_dec["occupancy_log_points"],_dec["adr_log_points"],_dec["net_log_points"]])],
 "GASTAT primary inputs; derived identity, log points approx %")
(fig/"revpar_decomposition.svg").write_text(s5)
charts.append(("RevPAR decomposition",s5,"ADR decline overwhelms the occupancy gain about five-to-one — underwrite rate resilience, not occupancy."))
# new chart: occupancy vs ADR scatter, definitions kept as separate series
s6=scatter_svg("Occupancy vs ADR 2025: regions vs cities (different definitions)",
 [("Regions, all licensed (secondary)",[(float(_ro[i]),float(_ra[i]),regs[i].replace(" region","")) for i in range(3)]),
  ("Cities, JLL via secondary",[(float(_co[i]),float(_ca[i]),_cities[i]) for i in range(3)])],
 "Occupancy %","ADR SAR")
(fig/"occupancy_adr_scatter.svg").write_text(s6)
charts.append(("Occupancy vs ADR scatter",s6,"City averages sit above region averages because the universes differ — compare within a series only, never across."))
(ROOT/"reports/results.json").write_text(json.dumps(res,indent=2))
rows=[[r,f"{regions[r]['rooms']:,.0f}",f"{regions[r]['occupancy_pct']:.0f}%",f"{regions[r]['adr_sar']:,.0f}",f"{regions[r]['revpar_sar_published']:,.0f}"] for r in regs]
write_dashboard(ROOT/"dashboard/index.html","Hotel RevPAR & New Supply: Fuller Hotels, Lower Rate",
 "Project 12 · Hotel RevPAR and new supply",
 "Saudi hotels filled more rooms in 2025-Q4 — occupancy 57.3%, up from 56.0% — yet RevPAR fell 9.5% because ADR dropped from SAR 440 to SAR 389. Meanwhile 94,500 rooms are under construction or advanced planning, 55% of current quality stock. The risk to underwrite is rate, not demand volume.",
 "Underwrite new supply against rate pressure, not occupancy growth: stress-test openings at flat-to-falling ADR while the pipeline is still to open.",
 [("GASTAT occupancy 2025-Q4",f"{occ_q4_25}%",f"vs {occ_q4_24}% a year earlier"),("GASTAT ADR 2025-Q4",f"SAR {adr_q4_25:,.0f}",f"vs SAR {adr_q4_24:,.0f}"),
  ("Derived RevPAR change",f"{res['gastat_q4']['revpar_change_pct_derived']}%","occupancy x ADR identity"),("Pipeline vs quality stock",f"{res['supply']['pipeline_vs_stock_pct_derived']}%","94,500 advanced / 171,650 stock")],
 FINDINGS,charts,res["method_stages"],STAT_ROWS,STATS_NOTE,RECOMMENDATIONS,
 source_list(df),res["limitations"],"ORMITA Analytics Lab · Project 12 · Sources retrieved 2026-12-20 · No blended RevPAR forecast")
print(json.dumps(res["audit"]),res["gastat_q4"])
