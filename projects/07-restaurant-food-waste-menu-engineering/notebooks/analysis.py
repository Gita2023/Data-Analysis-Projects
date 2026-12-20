"""A-to-Z analysis: restaurant food waste & menu engineering (SIMULATED data).

Owner question: where is money leaking — waste, menu mix, or delivery
commissions — and what actions recover it? Every number is computed from
the simulated CSVs in ../data. Savings are labelled scenarios, not promises.
"""
import json, re
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams["svg.hashsalt"] = "ormita-analytics-lab"
from scipy import stats
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score, mean_absolute_error

ROOT = Path(__file__).resolve().parents[1]
plt.rcParams.update({'figure.facecolor':'white','axes.facecolor':'white','text.color':'#0f2a43',
 'axes.labelcolor':'#0f2a43','xtick.color':'#475569','ytick.color':'#475569','axes.edgecolor':'#274b6d',
 'savefig.facecolor':'white','font.size':10})
TEAL, BLUE, AMBER, RED = '#2dd4bf', '#38bdf8', '#fbbf24', '#f87171'
FIG = ROOT/'reports/figures'; FIG.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(7)

menu = pd.read_csv(ROOT/'data/menu_items_simulated.csv')
sales_raw = pd.read_csv(ROOT/'data/daily_item_sales_simulated.csv', parse_dates=['date'])
waste_raw = pd.read_csv(ROOT/'data/waste_log_simulated.csv', parse_dates=['date'])
log = [f'Raw sales rows {len(sales_raw)}, waste rows {len(waste_raw)}, menu items {len(menu)}']

# ---------- cleaning (logged) ----------
sales = sales_raw.drop_duplicates().copy(); log.append(f'Sales after de-duplication: {len(sales)}')
neg = sales.units <= 0; log.append(f'Dropped {neg.sum()} negative-unit rows'); sales = sales[~neg]
sales = sales.merge(menu[['item_id','item_name','category','price_sar']], on='item_id', suffixes=('','_menu'))
typo = sales.unit_price_sar > 3 * sales.price_sar
sales.loc[typo, 'unit_price_sar'] = sales.loc[typo, 'price_sar'] * (1 - sales.loc[typo, 'discount_pct']/100)
log.append(f'Fixed {typo.sum()} unit-price x10 typos against menu price')
miss = sales.revenue_sar.isna()
sales.loc[miss, 'revenue_sar'] = sales.loc[miss, 'units'] * sales.loc[miss, 'unit_price_sar']
log.append(f'Imputed {miss.sum()} missing revenue values as units x unit price')
waste = waste_raw.drop_duplicates().copy(); log.append(f'Waste after de-duplication: {len(waste)}')
miss_kg = waste.waste_kg.isna()
waste.loc[miss_kg, 'waste_kg'] = waste.loc[miss_kg, 'waste_cost_sar'] / 18.0
log.append(f'Imputed {miss_kg.sum()} missing waste_kg at SAR 18/kg')
print('\n'.join(log))

# ---------- KPIs ----------
revenue = sales.revenue_sar.sum(); food_sold = sales.food_cost_sar.sum()
commission = sales.commission_sar.sum(); waste_total = waste.waste_cost_sar.sum()
branch_day = waste.groupby(['date','branch']).agg(
    waste_cost=('waste_cost_sar','sum'), waste_kg=('waste_kg','sum'),
    covers=('covers_served','first'), covers_forecast=('covers_forecast','first'),
    forecast_error_pct=('forecast_error_pct','first'), purchases=('food_purchases_sar','first'),
    ramadan=('ramadan','first'), weekend=('weekend','first')).reset_index()
branch_day['waste_pct_purchases'] = 100 * branch_day.waste_cost / branch_day.purchases
purchases = branch_day.purchases.sum()
months = 12
kpis = dict(
    revenue_sar=float(revenue), food_cost_sold_sar=float(food_sold),
    food_cost_pct_revenue=float(100*food_sold/revenue),
    waste_total_sar=float(waste_total), waste_per_month_sar=float(waste_total/months),
    waste_pct_purchases=float(100*waste_total/purchases),
    waste_pct_revenue=float(100*waste_total/revenue),
    commission_sar=float(commission),
    gross_profit_after_food_waste_commission_sar=float(revenue-food_sold-waste_total-commission),
    gross_margin_pct=float(100*(revenue-food_sold-waste_total-commission)/revenue),
    covers=int(branch_day.covers.sum()),
    waste_per_cover_sar=float(waste_total/branch_day.covers.sum()),
    delivery_revenue_share_pct=float(100*sales.revenue_delivery_sar.sum()/revenue),
)
# channel margins (food cost allocated by units share)
del_units_share = sales.units_delivery.sum() / sales.units.sum()
chan = {}
for name, rev, units_share, comm in [
        ('delivery-app', sales.revenue_delivery_sar.sum(), del_units_share, commission),
        ('dine-in + takeaway', revenue - sales.revenue_delivery_sar.sum(), 1-del_units_share, 0.0)]:
    fc = food_sold * units_share
    chan[name] = dict(revenue_sar=float(rev), food_cost_sar=float(fc), commission_sar=float(comm),
                      margin_sar=float(rev-fc-comm), margin_pct=float(100*(rev-fc-comm)/rev))
branch_tbl = branch_day.groupby('branch').agg(waste_sar=('waste_cost','sum'),
    waste_pct=('waste_pct_purchases','mean'), covers=('covers','sum')).reset_index()
branch_rev = sales.groupby('branch').revenue_sar.sum()
branch_tbl['revenue_sar'] = branch_tbl.branch.map(branch_rev)
branch_tbl['waste_pct_revenue'] = 100*branch_tbl.waste_sar/branch_tbl.revenue_sar
reason_tbl = waste.groupby('waste_reason').agg(cost=('waste_cost_sar','sum'), kg=('waste_kg','sum')).reset_index()
reason_tbl['share_pct'] = 100*reason_tbl.cost/reason_tbl.cost.sum()
reason_tbl = reason_tbl.sort_values('cost', ascending=False)

# ---------- menu engineering ----------
item = sales.groupby(['item_id','item_name','category']).agg(
    units=('units','sum'), revenue=('revenue_sar','sum'), food_cost=('food_cost_sar','sum'),
    commission=('commission_sar','sum')).reset_index()
item['unit_margin_sar'] = (item.revenue - item.food_cost - item.commission) / item.units
item['contribution_sar'] = item.revenue - item.food_cost - item.commission
item['margin_pct'] = 100*item.contribution_sar/item.revenue
pop_threshold = 0.7 * item.units.mean()
margin_threshold = item.contribution_sar.sum() / item.units.sum()  # weighted avg unit margin
def quadrant(r):
    pop, mar = r.units >= pop_threshold, r.unit_margin_sar >= margin_threshold
    return 'Star' if pop and mar else 'Plowhorse' if pop else 'Puzzle' if mar else 'Dog'
item['quadrant'] = item.apply(quadrant, axis=1)
quad = item.groupby('quadrant').agg(items=('item_id','count'), units=('units','sum'),
    revenue=('revenue','sum'), contribution=('contribution_sar','sum')).reset_index()
quad['revenue_share_pct'] = 100*quad.revenue/quad.revenue.sum()
quad['contribution_share_pct'] = 100*quad.contribution/quad.contribution.sum()
actions = {'Star':'Protect: never stock out, feature first, test small price rises',
           'Plowhorse':'Re-engineer cost/portion or nudge price; volume is there, margin is not',
           'Puzzle':'Promote, bundle, rename/reposition; margin is there, demand is not',
           'Dog':'Remove or reinvent; frees prep complexity and waste'}
quad['action'] = quad.quadrant.map(actions)
top_items = item.nlargest(10, 'contribution_sar')
bottom_items = item.nsmallest(10, 'contribution_sar')

# ---------- statistics ----------
ram = branch_day[branch_day.ramadan==1].waste_pct_purchases
nor = branch_day[branch_day.ramadan==0].waste_pct_purchases
mw = stats.mannwhitneyu(ram, nor, alternative='two-sided')
r_rb = 1 - 2*mw.statistic/(len(ram)*len(nor))  # rank-biserial (sign: ramadan higher -> negative here, report abs)
kw = stats.kruskal(*[g.waste_pct_purchases.values for _, g in branch_day.groupby('branch')])
over = waste[waste.waste_reason=='overproduction']
sp_over = stats.spearmanr(over.forecast_error_pct, over.waste_cost_sar)
sp_covers = stats.spearmanr(branch_day.covers, branch_day.waste_cost)
boot = [branch_day.waste_pct_purchases.sample(len(branch_day), replace=True, random_state=int(i)).mean()
        for i in range(400)]
waste_ci = (float(np.percentile(boot,2.5)), float(np.percentile(boot,97.5)))
stats_out = dict(
    ramadan_waste_pct_median=float(ram.median()), normal_waste_pct_median=float(nor.median()),
    ramadan_mw_p=float(mw.pvalue), ramadan_effect_abs_r=float(abs(r_rb)),
    branch_kw_p=float(kw.pvalue),
    branch_waste_pct_median={k: float(v) for k, v in branch_day.groupby('branch').waste_pct_purchases.median().items()},
    spearman_forecast_error_overproduction=float(sp_over.statistic),
    spearman_covers_waste=float(sp_covers.statistic),
    waste_pct_mean=float(branch_day.waste_pct_purchases.mean()), waste_pct_ci95=waste_ci)

# ---------- waste driver regression (time split) ----------
promo = sales.assign(promo_rev=np.where(sales.discount_pct>0, sales.revenue_sar, 0)) \
             .groupby(['date','branch']).apply(lambda g: 100*g.promo_rev.sum()/g.revenue_sar.sum(),
                                                include_groups=False).rename('promo_share_pct').reset_index()
bd = branch_day.merge(promo, on=['date','branch'], how='left').fillna({'promo_share_pct':0})
bd = pd.get_dummies(bd, columns=['branch'], drop_first=True, dtype=float)
feats = ['covers','forecast_error_pct','ramadan','weekend','promo_share_pct'] + \
        [c for c in bd.columns if c.startswith('branch_')]
bd = bd.sort_values('date'); cut = bd.date.quantile(0.8)
tr, te = bd[bd.date<=cut], bd[bd.date>cut]
model = LinearRegression().fit(tr[feats], tr.waste_cost)
pred = model.predict(te[feats])
coef = {f: float(c) for f, c in zip(feats, model.coef_)}
reg = dict(features=feats, coefficients_sar=coef, intercept_sar=float(model.intercept_),
           test_r2=float(r2_score(te.waste_cost, pred)),
           test_mae_sar=float(mean_absolute_error(te.waste_cost, pred)),
           baseline_mae_sar=float(mean_absolute_error(te.waste_cost, np.repeat(tr.waste_cost.mean(), len(te)))))

# ---------- demand forecast for top items + prep quantities ----------
daily_item = sales.groupby(['date','item_id','item_name']).units.sum().reset_index()
top_ids = item.nlargest(10, 'units').item_id.tolist()
fc_rows, prep_rows = [], []
for iid in top_ids:
    s = daily_item[daily_item.item_id==iid].set_index('date').units.asfreq('D').fillna(0)
    name = item.loc[item.item_id==iid, 'item_name'].iloc[0]
    test = s.iloc[-28:]; hist = s.iloc[:-28]
    naive = np.repeat(hist.iloc[-7:].mean(), 28)
    weekday = np.array([hist[hist.index.day_of_week==d.day_of_week].iloc[-4:].mean() for d in test.index])
    es_level, alpha = hist.iloc[0], 0.3
    for v in hist: es_level = alpha*v + (1-alpha)*es_level
    es = np.repeat(es_level, 28)
    def mape(a, p): return float(100*np.mean(np.abs(a-p)/np.maximum(a,1)))
    fc_rows.append(dict(item_id=iid, item_name=name, mape_naive7=mape(test.values, naive),
                        mape_weekday=mape(test.values, weekday), mape_exp_smooth=mape(test.values, es)))
    # prep recommendation: weekday mean (last 8 weeks) + newsvendor buffer
    resid = []
    for d in s.index[-56:]:
        past = s[(s.index < d) & (s.index.day_of_week == d.day_of_week)].iloc[-4:]
        if len(past): resid.append(s[d] - past.mean())
    sd = float(np.std(resid)) if resid else float(s.std())
    row = item[item.item_id==iid].iloc[0]
    cu, co = max(row.unit_margin_sar, 0.1), max(row.food_cost/row.units, 0.1)
    crit = cu/(cu+co); z = stats.norm.ppf(crit)
    nxt = pd.date_range(s.index.max()+pd.Timedelta(days=1), periods=7)
    fc_next = [s[s.index.day_of_week==d.day_of_week].iloc[-8:].mean() for d in nxt]
    prep_rows.append(dict(item_id=iid, item_name=name,
        forecast_units_next7=float(np.sum(fc_next)), daily_forecast_avg=float(np.mean(fc_next)),
        residual_sd=sd, critical_fractile=float(crit),
        prep_units_per_day=float(np.mean(fc_next) + z*sd),
        buffer_units_per_day=float(z*sd)))
forecast_tbl = pd.DataFrame(fc_rows); prep_tbl = pd.DataFrame(prep_rows)
fc_summary = dict(mean_mape_naive7=float(forecast_tbl.mape_naive7.mean()),
                  mean_mape_weekday=float(forecast_tbl.mape_weekday.mean()),
                  mean_mape_exp_smooth=float(forecast_tbl.mape_exp_smooth.mean()))

# ---------- savings scenarios (labelled scenarios, not promises) ----------
scen = []
for pct in (10, 20, 30):
    scen.append(dict(scenario=f'Cut waste by {pct}%', monthly_sar=float(kpis['waste_per_month_sar']*pct/100),
                     annual_sar=float(waste_total*pct/100),
                     assumption='Waste log discipline + prep quantities + expiry rotation; revenue held constant'))
stars = item[item.quadrant=='Star']
star_rev = stars.revenue.sum()
scen.append(dict(scenario='+5% price on Stars, volume -2.5% (elasticity -0.5 assumed)',
                 monthly_sar=float(star_rev*0.05*0.975/12 - stars.contribution_sar.sum()*0.025/12),
                 annual_sar=float(star_rev*0.05*0.975 - stars.contribution_sar.sum()*0.025),
                 assumption='Illustrative elasticity; test on 2-3 items first, watch units weekly'))
scen.append(dict(scenario='Delivery commission 28% -> 25%',
                 monthly_sar=float(sales.revenue_delivery_sar.sum()*0.03/12),
                 annual_sar=float(sales.revenue_delivery_sar.sum()*0.03),
                 assumption='Renegotiation or own-channel shift; volume held constant'))
dogs = item[item.quadrant=='Dog']
scen.append(dict(scenario='Remove/reinvent Dogs (prep complexity + waste share, est. 15% of waste)',
                 monthly_sar=float(kpis['waste_per_month_sar']*0.15),
                 annual_sar=float(waste_total*0.15),
                 assumption=f'{len(dogs)} Dog items; scenario only — measure waste by item before cutting'))
payback = {f'fee_{fee}': float(fee/(kpis['waste_per_month_sar']*0.20)) for fee in (3000, 5000, 8000)}

results = dict(simulated=True, period='2025-01-01 to 2025-12-31', branches=['Riyadh','Jeddah','Dammam'],
    menu_items=int(len(menu)), sales_rows_clean=int(len(sales)), waste_rows_clean=int(len(waste)),
    cleaning_log=log, kpis=kpis, channels=chan,
    branch_table=branch_tbl.round(2).to_dict('records'),
    waste_by_reason=reason_tbl.round(2).to_dict('records'),
    menu_engineering=dict(popularity_threshold_units=float(pop_threshold),
        margin_threshold_sar=float(margin_threshold), quadrants=quad.round(2).to_dict('records'),
        items=item.sort_values('contribution_sar', ascending=False).round(2).to_dict('records')),
    statistics=stats_out, waste_regression=reg,
    forecast=dict(summary=fc_summary, by_item=forecast_tbl.round(2).to_dict('records'),
                  prep_recommendations=prep_tbl.round(2).to_dict('records')),
    savings_scenarios=scen, analytics_fee_payback_months_at_20pct_waste_cut=payback)
(ROOT/'reports/results.json').write_text(json.dumps(results, indent=1))

# ---------- figures (SVG) ----------
def save(fig, name): fig.tight_layout(); fig.savefig(FIG/name, format='svg', metadata={"Date": None}); plt.close(fig)
fig, ax = plt.subplots(figsize=(7,4))
ax.barh(reason_tbl.waste_reason[::-1], reason_tbl.cost[::-1]/1000, color=TEAL)
ax.set_xlabel('Waste cost, SAR thousands / year'); ax.set_title('Waste cost by reason (simulated)')
for i, v in enumerate(reason_tbl.cost[::-1]/1000): ax.text(v, i, f' {v:,.0f}k', va='center', color='#0f2a43')
save(fig, 'waste_by_reason.svg')

fig, ax = plt.subplots(figsize=(7,4.6))
colors = {'Star':TEAL,'Plowhorse':BLUE,'Puzzle':AMBER,'Dog':RED}
for q, g in item.groupby('quadrant'):
    ax.scatter(g.units, g.unit_margin_sar, s=70, label=q, color=colors[q], edgecolors='white', linewidths=.5)
ax.axvline(pop_threshold, color='#475569', ls='--'); ax.axhline(margin_threshold, color='#475569', ls='--')
ax.set_xlabel('Units sold / year (popularity)'); ax.set_ylabel('Contribution margin SAR / unit')
ax.set_title('Menu engineering matrix (simulated)'); ax.legend(frameon=False)
save(fig, 'menu_engineering_matrix.svg')

monthly = branch_day.assign(month=branch_day.date.dt.to_period('M').dt.to_timestamp()) \
                    .groupby(['month','branch']).waste_cost.sum().unstack()/1000
fig, ax = plt.subplots(figsize=(7,4))
for b in monthly.columns: ax.plot(monthly.index, monthly[b], marker='o', label=b)
ax.axvspan(pd.Timestamp('2025-03-01'), pd.Timestamp('2025-03-29'), color=AMBER, alpha=.18)
ax.text(pd.Timestamp('2025-03-03'), monthly.values.max()*.95, 'Ramadan', color=AMBER)
ax.set_ylabel('Waste SAR thousands / month'); ax.set_title('Monthly waste cost by branch (simulated)')
ax.legend(frameon=False); fig.autofmt_xdate(rotation=30)
save(fig, 'monthly_waste_by_branch.svg')

fig, ax = plt.subplots(figsize=(7,4))
names = list(chan); vals = [chan[n]['margin_pct'] for n in names]
ax.bar(names, vals, color=[RED, TEAL]); ax.set_ylabel('Margin % after food + commission')
ax.set_title('Channel margin: delivery apps vs dine-in/takeaway (simulated)')
for i, v in enumerate(vals): ax.text(i, v, f' {v:.1f}%', ha='center', va='bottom')
save(fig, 'channel_margin.svg')

fig, ax = plt.subplots(figsize=(7,4))
labels = [s['scenario'][:38]+'…' if len(s['scenario'])>38 else s['scenario'] for s in scen]
vals = [s['annual_sar']/1000 for s in scen]
ax.barh(labels[::-1], vals[::-1], color=BLUE); ax.set_xlabel('Scenario saving, SAR thousands / year')
ax.set_title('Savings scenarios — assumptions in README, not promises')
save(fig, 'savings_scenarios.svg')

# ---------- dashboard injection ----------
dash = ROOT/'dashboard/index.html'
if dash.exists():
    html = dash.read_text()
    payload = '/*DATA_START*/\nconst DATA = ' + json.dumps(results) + ';\n/*DATA_END*/'
    html = re.sub(r'/\*DATA_START\*/.*?/\*DATA_END\*/', lambda m: payload, html, flags=re.S)
    dash.write_text(html)

print(f"\nRevenue SAR {revenue:,.0f} | food cost {kpis['food_cost_pct_revenue']:.1f}% | "
      f"waste SAR {waste_total:,.0f}/yr ({kpis['waste_per_month_sar']:,.0f}/mo, "
      f"{kpis['waste_pct_purchases']:.1f}% of purchases)")
print(f"Gross margin after food+waste+commission: {kpis['gross_margin_pct']:.1f}%")
print('Quadrants:', {r.quadrant: int(r.items) for r in quad.itertuples()})
print(f"Ramadan waste% median {ram.median():.1f} vs normal {nor.median():.1f} (p={mw.pvalue:.2g})")
print(f"Waste regression test R2 {reg['test_r2']:.2f}, MAE SAR {reg['test_mae_sar']:,.0f} vs baseline {reg['baseline_mae_sar']:,.0f}")
print(f"Forecast MAPE weekday {fc_summary['mean_mape_weekday']:.1f}% vs naive {fc_summary['mean_mape_naive7']:.1f}%")
print('20% waste cut scenario SAR/yr:', f"{waste_total*0.2:,.0f}")
