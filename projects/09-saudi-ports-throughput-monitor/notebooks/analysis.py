"""Project 09 analysis — published Mawani aggregates only. No simulated layer, no forecast headline."""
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

def get(metric,segment="Mawani-supervised ports"):
    d=df[(df.metric==metric)&(df.segment==segment)].sort_values("period")
    return d.period.tolist(),[float(v) for v in d.value]
years,total=get("container_throughput_total"); _,imp=get("container_imports"); _,exp=get("container_exports"); _,trans=get("container_transshipment")
gateway=[i+e for i,e in zip(imp,exp)]; share=[100*t/x for t,x in zip(trans,total)]
comp_err=[round(i+e+t-x) for i,e,t,x in zip(imp,exp,trans,total)]
months,mtotal=get("container_throughput_total_monthly"); _,mtrans=get("container_transshipment_monthly")
# align transshipment months
tm=df[df.metric=="container_transshipment_monthly"].set_index("period").value
mshare=[round(100*float(tm[m])/v,2) if m in tm.index else None for m,v in zip(months,mtotal)]
m2025=[(m,v) for m,v in zip(months,mtotal) if m.startswith("2025-")]
sum2025=sum(v for _,v in m2025); annual2025=total[years.index("2025")]
res={"project":"09-saudi-ports-throughput-monitor","scope":"Published Mawani national aggregates (annual 2022-2025, monthly 2024-02..2026-01 as published); per-port throughput not published by Mawani, so no port layer",
 "audit":audit(df),"annual":{"years":years,"total_teu":total,"imports_teu":imp,"exports_teu":exp,"transshipment_teu":trans,
 "gateway_teu":gateway,"transshipment_share_pct":[round(s,2) for s in share],"component_sum_minus_total_teu":comp_err,
 "yoy_total_pct":[None]+[round(100*(total[i]/total[i-1]-1),2) for i in range(1,len(total))],
 "gateway_change_2023_2025_pct":round(100*(gateway[3]/gateway[1]-1),2),
 "transshipment_change_2023_2025_pct":round(100*(trans[3]/trans[1]-1),2)},
 "monthly":{"months":months,"total_teu":mtotal,"transshipment_share_pct":mshare,
 "sum_2025_monthly_teu":sum2025,"annual_2025_teu":annual2025,
 "monthly_vs_annual_2025_gap_pct":round(100*(sum2025/annual2025-1),3),
 "peak_month_2025":max(m2025,key=lambda x:x[1]),"trough_month_2025":min(m2025,key=lambda x:x[1]),
 "peak_trough_ratio_2025":round(max(v for _,v in m2025)/min(v for _,v in m2025),3)},
 "forecast":"No single forecast headline: four annual points across a structural break cannot support one.",
 "limitations":["Most rows are secondary/press-only transcriptions of Mawani releases (flagged per row); SPA rows are primary.",
 "Mawani publishes national totals, not audited per-port TEU; no port split is estimated here.",
 "Two monthly splits as printed do not reconcile (Feb 2024 components exceed total by 40,000 TEU; Oct 2025 exports leave a 128,515 TEU residual) — kept as published, flagged in source text.",
 "2024 SPA-printed total (7,521,085) differs by 221 TEU from the component sum / later releases (7,521,306).",
 "Cargo tonnage scope differs between the 2024 and 2025 releases; tonnage is tabulated, not trended.",
 "Association only: no causal claim about why transshipment fell."]}
# --- statistics block: published Mawani aggregates only ---
_pairs=[(m,v,float(tm[m])) for m,v in zip(months,mtotal) if m in tm.index]
_mt=_np.array(mtotal,float); _mshare=_np.array([100*t/v for _,v,t in _pairs])
_mtrans=_np.array([t for _,_,t in _pairs]); _mtot_p=_np.array([v for _,v,_ in _pairs])
_tidx=[(int(m[:4])-2024)*12+int(m[5:7]) for m in months]
_tidx_p=[(int(m[:4])-2024)*12+int(m[5:7]) for m,_,_ in _pairs]
_pre=[s for (m,_,_),s in zip(_pairs,_mshare) if m<"2025"]
_post=[s for (m,_,_),s in zip(_pairs,_mshare) if m>="2025"]
_gross=abs(gateway[3]-gateway[1])+abs(trans[3]-trans[1])
res["statistics"]={
 "note":"Published months are irregular in 2024 (Feb/Apr/Dec only), so trend x is calendar months elapsed, not row order. Annual n=4 spans a structural break: annual tests are descriptive, not confirmatory. No causal claim.",
 "descriptive":{"monthly_total_teu":describe(_mt),"monthly_transshipment_share_pct":describe(_mshare),
   "annual_total_teu":describe(total),"annual_gateway_teu":describe(gateway),
   "annual_transshipment_teu":describe(trans),"annual_transshipment_share_pct":describe(share)},
 "trend_monthly_total_teu":trend_block(_tidx,_mt),
 "trend_monthly_transshipment_share_pct":trend_block(_tidx_p,_mshare),
 "trend_annual_gateway_teu":trend_block([2022,2023,2024,2025],gateway),
 "trend_annual_transshipment_teu":trend_block([2022,2023,2024,2025],trans),
 "trend_annual_transshipment_share_pct":trend_block([2022,2023,2024,2025],share),
 "correlation_monthly_total_vs_transshipment_teu":corr_pair(_mtot_p,_mtrans),
 "correlation_annual_gateway_vs_transshipment_teu":corr_pair(gateway,trans),
 "group_test_monthly_share_pre2025_vs_2025plus":{**mw(_pre,_post),
   "group_a":"published months before 2025 (2024-02, 2024-04, 2024-12)","group_b":"2025-01 to 2026-02 published months with a transshipment split"},
 "bootstrap_median_monthly_total_teu":bootstrap_ci(_mt),
 "bootstrap_median_monthly_share_pct":bootstrap_ci(_mshare),
 "bootstrap_mean_monthly_total_teu":bootstrap_ci(_mt,stat="mean"),
 "cagr_pct":{"total_2022_2025":cagr_pct(total[0],total[3],3),"gateway_2022_2025":cagr_pct(gateway[0],gateway[3],3),
   "transshipment_2022_2025":cagr_pct(trans[0],trans[3],3),
   "gateway_2023_2025_annualised":cagr_pct(gateway[1],gateway[3],2),
   "transshipment_2023_2025_annualised":cagr_pct(trans[1],trans[3],2)},
 "decomposition_2023_2025_teu":{"gateway_change":gateway[3]-gateway[1],
   "transshipment_change":trans[3]-trans[1],"net_total_change":total[3]-total[1],
   "gateway_share_of_gross_movement_pct":round(100*abs(gateway[3]-gateway[1])/_gross,1),
   "transshipment_share_of_gross_movement_pct":round(100*abs(trans[3]-trans[1])/_gross,1)},
 "chi_square_note":"Chi-square is deliberately not run on TEU counts: TEU are population totals, not independent sampled trials, so a chi-square p-value would be pseudo-replication. The mix shift is quantified by share, decomposition and the Mann-Whitney test instead."}
res["method_stages"]=[
 ("1 · Frame the decision","Capacity planning needs the mix (gateway vs transshipment), not headline TEU alone — so the analysis separates the two from the start."),
 ("2 · Collect published aggregates only","86 Mawani rows transcribed with one source URL, source_type and press_only flag per row; no simulated port layer, because Mawani publishes no audited per-port TEU."),
 ("3 · Reconcile before analysing","Component sums vs published totals, monthly sum vs annual total, and printed inconsistencies are checked and flagged, never silently fixed."),
 ("4 · Describe","Levels, shares, monthly swing (peak/trough), median/IQR/CV for the published months."),
 ("5 · Test trend, association and groups","OLS trend with 95% CI, Spearman and Mann-Kendall, Pearson/Spearman correlation with Fisher CI, Mann-Whitney on monthly share, bootstrap intervals (seed 42)."),
 ("6 · Decompose the change","2023→2025 change split into gateway vs transshipment contributions; CAGR by component."),
 ("7 · Decide with limits stated","Recommendations use the gateway/transshipment split; sources and limitations close the report.")]
_S=res["statistics"]; _d=_S["descriptive"]["monthly_total_teu"]; _ds=_S["descriptive"]["monthly_transshipment_share_pct"]
_tmt=_S["trend_monthly_total_teu"]; _tms=_S["trend_monthly_transshipment_share_pct"]
_cp=_S["correlation_monthly_total_vs_transshipment_teu"]; _mw=_S["group_test_monthly_share_pre2025_vs_2025plus"]
_bs=_S["bootstrap_median_monthly_total_teu"]; _dec=_S["decomposition_2023_2025_teu"]
STAT_ROWS=[
 ["Monthly total TEU — descriptive (n=17 published months)",f"Median {_d['median']:,.0f} TEU, IQR {_d['q1']:,.0f}–{_d['q3']:,.0f}, CV {_d['cv_pct']}%","A typical published month is ~0.70M TEU with about ±10% swing — plan staffing/equipment for the swing, not the average."],
 ["Monthly trend — OLS (x = calendar months)",f"Slope +{_tmt['ols']['slope_per_x_unit']:,.0f} TEU/month, 95% CI [{_tmt['ols']['slope_ci95'][0]:,.0f}, {_tmt['ols']['slope_ci95'][1]:,.0f}], {_p(_tmt['ols']['p_value'])}, R²={_tmt['ols']['r_squared']}","Published monthly totals drift upward over Feb 2024–Feb 2026, but R²≈0.39 means most month-to-month movement is not a straight trend. Not a forecast."],
 ["Monthly trend — Spearman / Mann-Kendall",f"rho={_tmt['spearman_vs_time']['rho']} ({_p(_tmt['spearman_vs_time']['p_value'])}); MK tau={_tmt['mann_kendall']['tau']} ({_p(_tmt['mann_kendall']['p_value'])})","Rank-based tests are weaker than OLS here: the upward drift is suggestive, not firmly established."],
 ["Transshipment share trend — OLS + MK",f"Slope {_tms['ols']['slope_per_x_unit']:+.3f} pp/month ({_p(_tms['ols']['p_value'])}); MK tau={_tms['mann_kendall']['tau']} ({_p(_tms['mann_kendall']['p_value'])})","No detectable trend in monthly share since 2024: it sits in a low-20s% band (median "+f"{_ds['median']:.1f}%), far below the 2022–23 annual level."],
 ["Correlation — monthly total vs transshipment TEU",f"Pearson r={_cp['pearson_r']} (Fisher 95% CI {_cp['pearson_fisher_ci95']}, {_p(_cp['pearson_p_value'])}); Spearman rho={_cp['spearman_rho']}","Bigger months carry more transshipment TEU in absolute terms even though its share is flat — association only, partly mechanical (part vs whole)."],
 ["Group test — monthly share, pre-2025 vs 2025+",f"Mann-Whitney U={_mw['U']:.0f}, {_p(_mw['p_value'])}, rank-biserial r={_mw['rank_biserial_r']} (medians {_mw['median_a']:.1f}% vs {_mw['median_b']:.1f}%)","Only 3 pre-2025 months are published, so this cannot confirm a further shift — the share already reset by 2024 and stayed there."],
 ["Bootstrap — median monthly total (seed 42)",f"Median {_bs['estimate']:,.0f} TEU, 95% CI [{_bs['ci95_percentile'][0]:,.0f}, {_bs['ci95_percentile'][1]:,.0f}]","Even the 'typical month' is uncertain within ~±40k TEU on published months alone."],
 ["Decomposition 2023→2025 + CAGR",f"Gateway {_dec['gateway_change']:+,.0f} TEU, transshipment {_dec['transshipment_change']:+,.0f} TEU, net {_dec['net_total_change']:+,.0f}; gateway CAGR 2022–25 {_S['cagr_pct']['gateway_2022_2025']}%/yr vs transshipment {_S['cagr_pct']['transshipment_2022_2025']}%/yr","Two large opposite movements nearly cancel in the headline total. The mix, not the total, is the story."]]
STATS_NOTE="Small-sample honesty: 17 published months (irregular in 2024) and only 4 annual points across a structural break. Chi-square is not run on TEU population counts (pseudo-replication). No single forecast and no causal claim about why transshipment fell."
FINDINGS=[
 f"Headline TEU recovered to {annual2025/1e6:.2f}M in 2025 (+10.6% YoY) but remained below the 2023 peak of {total[1]/1e6:.2f}M — the recovery is not a return to the old mix.",
 f"Gateway cargo (imports+exports) grew {res['annual']['gateway_change_2023_2025_pct']}% from 2023 to 2025 while transshipment fell {abs(res['annual']['transshipment_change_2023_2025_pct'])}%; transshipment share dropped from {share[1]:.1f}% to {share[3]:.1f}%.",
 f"Monthly transshipment share has stabilised in a {min(_mshare):.1f}–{max(_mshare):.1f}% band across published months, with no statistically detectable trend — no return to the 2022–23 level is visible.",
 f"2025 monthly totals swung {res['monthly']['peak_trough_ratio_2025']}× from trough (Feb) to peak (Dec): capacity planned on the annual average will miss both ends.",
 "Reconciliation holds: annual components sum exactly to published totals, and 2025 monthly totals land within 0.13% of the annual figure."]
RECOMMENDATIONS=[
 "Base fixed capacity and staffing on durable gateway volumes; treat transshipment as variable upside/downside in scenarios — do not capitalise a return to a ~38% share without carrier commitments.",
 "Staff and equip for the published monthly swing (peak/trough 1.45× in 2025), not the annual average month.",
 "Track each new Mawani monthly release against the low-20s% transshipment-share band and the median monthly total before revising plans.",
 "Before berth-level decisions, obtain operator per-port data: published national aggregates cannot support them."]

fig=ROOT/"reports/figures"; fig.mkdir(parents=True,exist_ok=True)
charts=[]
s1=bar_svg("Mawani TEU by type (annual)",years,[("Gateway (imports+exports)",[g/1e6 for g in gateway]),("Transshipment",[t/1e6 for t in trans])],"million TEU, published")
(fig/"annual_teu_mix.svg").write_text(s1); charts.append(("Annual TEU mix",s1,f"Gateway grew {res['annual']['gateway_change_2023_2025_pct']}% 2023-2025 while transshipment fell {abs(res['annual']['transshipment_change_2023_2025_pct'])}%."))
s2=line_svg("Transshipment share of Mawani TEU",years,[("Annual share %",share)],"% of total TEU")
(fig/"transshipment_share.svg").write_text(s2); charts.append(("Transshipment share",s2,f"Share fell from {share[1]:.1f}% (2023) to {share[3]:.1f}% (2025)."))
s3=bar_svg("Published monthly Mawani TEU",months,[("Total TEU",[v/1e3 for v in mtotal])],"thousand TEU; only months Mawani published in the compiled releases")
(fig/"monthly_teu.svg").write_text(s3); charts.append(("Monthly TEU (published months)",s3,f"2025 peak/trough ratio {res['monthly']['peak_trough_ratio_2025']}x (Dec vs Feb)."))
s4=line_svg("Monthly transshipment share",months,[("Share %",mshare)],"% of monthly TEU")
(fig/"monthly_transshipment_share.svg").write_text(s4); charts.append(("Monthly transshipment share",s4,"Monthly share stayed near the low-20s % through 2025."))
# new chart: monthly totals with OLS trend overlay (descriptive, not a forecast)
_ols=_S["trend_monthly_total_teu"]["ols"]; _fit=[(_ols["intercept"]+_ols["slope_per_x_unit"]*t)/1e3 for t in _tidx]
s5=line_svg("Published monthly TEU with OLS trend (descriptive)",months,
 [("Monthly total (000 TEU)",[v/1e3 for v in mtotal]),("OLS trend (000 TEU)",_fit)],
 "thousand TEU; trend over irregular published months — not a forecast")
(fig/"monthly_teu_trend_fit.svg").write_text(s5)
charts.append(("Monthly TEU + trend line",s5,"The OLS line rises ~6.6k TEU/month, but months scatter widely around it (R²≈0.39) — use it as drift context, never as a forecast."))
# new chart: decomposition of 2023-2025 change
s6=bar_svg("What changed 2023 to 2025? (TEU)",["Gateway change","Transshipment change","Net total change"],
 [("TEU (millions)",[_dec["gateway_change"]/1e6,_dec["transshipment_change"]/1e6,_dec["net_total_change"]/1e6])],
 "million TEU; components nearly cancel in the headline total")
(fig/"change_decomposition_2023_2025.svg").write_text(s6)
charts.append(("Decomposition 2023→2025",s6,"Gateway added ~1.18M TEU while transshipment lost ~1.31M — the flat headline hides a structural mix shift."))
(ROOT/"reports/results.json").write_text(json.dumps(res,indent=2))
rows=[[y,f"{t:,.0f}",f"{g:,.0f}",f"{tr:,.0f}",f"{s:.1f}%"] for y,t,g,tr,s in zip(years,total,gateway,trans,share)]
write_dashboard(ROOT/"dashboard/index.html","Saudi Ports: Gateway Strength, Transshipment Risk",
 "Project 09 · Saudi ports throughput monitor",
 "Headline TEU recovered — but the mix underneath it changed for good. Gateway cargo grew 22.7% from 2023 to 2025 while transshipment fell 40.5%, taking its share from 38.3% to 23.2%. Planning on the total alone would plan for a port system that no longer exists.",
 "Plan capacity and staffing on durable gateway growth and the published monthly swing, and stress-test transshipment both ways instead of extrapolating headline TEU.",
 [("2025 total TEU",f"{annual2025/1e6:.2f}M","+10.6% YoY, below 2023 peak"),("Transshipment share 2025",f"{share[3]:.1f}%",f"vs {share[1]:.1f}% in 2023"),
  ("Gateway growth 2023-25",f"+{res['annual']['gateway_change_2023_2025_pct']}%","imports + exports"),("2025 monthly swing",f"{res['monthly']['peak_trough_ratio_2025']}x","Dec peak vs Feb trough")],
 FINDINGS,charts,res["method_stages"],STAT_ROWS,STATS_NOTE,RECOMMENDATIONS,
 source_list(df),res["limitations"],"ORMITA Analytics Lab · Project 09 · Sources retrieved 2026-12-20 · No forecast headline (four annual points, structural break)")
print(json.dumps(res["audit"]),res["annual"]["transshipment_share_pct"],res["monthly"]["monthly_vs_annual_2025_gap_pct"])
