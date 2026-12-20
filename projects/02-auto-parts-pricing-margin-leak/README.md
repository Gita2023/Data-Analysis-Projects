# 02 — Auto Parts Pricing & Margin Leak

## At a glance

**Headline finding:** Only 33.5% of simulated SKUs were priced in-market; discount leakage was SAR 138,843 and lost-quote value SAR 1.73M.

**Data:** Simulated. Simulated layers are labelled simulated everywhere they appear and are never presented as a real company's data.

**Decision:** Reprice out-of-market SKUs first, gate flash offers on margin, and treat cash and credit as separate price lists.

**SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql) (run `python sql/run_sql.py`) · **Live dashboard:** [https://gita2023.github.io/Data-Analysis-Projects/projects/02-auto-parts-pricing-margin-leak/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/02-auto-parts-pricing-margin-leak/dashboard/) · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md)

![Auto Parts Pricing & Margin Leak — headline figure](reports/figures/price_index_distribution.svg)

> **Sensitivity — what is assumed vs robust:** Win-rate and leakage figures recover the generator's price-elasticity assumptions; the repricing workflow and market-index method transfer to real quote data, the riyal amounts do not.

**Are we priced right against the Saudi market — and where is margin leaking through discounts, cash-vs-credit pricing and lost quotes?**

> Status: ✅ Complete · Data: **clearly labelled simulated** catalogue, competitor observations and quote history (400 SKUs, 2,521 competitor observations, 3,600 quotes) · Stack: Python (pandas, SciPy, scikit-learn, matplotlib), standalone HTML dashboard
>
> **Dashboard:** [open the live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/02-auto-parts-pricing-margin-leak/dashboard/) or [`dashboard/index.html`](dashboard/index.html) locally — works offline, no server. Every number on it is injected by the analysis code from [`reports/results.json`](reports/results.json), so dashboard and code cannot drift apart.

## The problem

Spare-parts sellers in Saudi Arabia price against a fragmented market: agency/dealer, aftermarket chains, online marketplaces and used-parts (tashleeh) sellers price the same part number very differently, cash and credit prices diverge, and workshops/fleets negotiate hard on fast-moving parts. Prices set by habit drift away from the market in both directions — underpriced SKUs give margin away on every sale, overpriced SKUs lose quotes — while uncontrolled discounting quietly converts won orders into low-margin ones.

This project builds the analysis a category/pricing analyst actually needs: a market price index per SKU, ABC classification, win-rate statistics, a quote-level elasticity model, margin-leak accounting in SAR, repricing watchlists, and a flash-offer gate that stops bad discounts before they are quoted.

**Who this is for:** parts distributors, workshop groups, e-commerce sellers and category/pricing teams — and hiring managers assessing commercial judgement with data, not just chart-making.

## Questions and headline answers

1. **Where do our prices sit vs market?** Median list-price index is 1.04 vs the independent-channel cash median. Only 33.5% of SKUs sit inside the 0.95–1.05 market band: 20.3% are underpriced (<0.95) and 21.5% overpriced (>1.12). Both tails need action, in opposite directions. Channel context: agency/dealer medians run ~34% above the benchmark, tashleeh used ~42% below it — neither is like-for-like, so neither sets the benchmark.
2. **How much do we win, and at what margin?** Quote win rate 60.6% (95% CI 59.0–62.2%). Won revenue SAR 2.80M at 25.2% average gross margin (SAR 706,677 gross profit) over the simulated period.
3. **What moves win rate?** Quoted price vs market dominates: win rate falls from 74.2% in the <0.90 price-index band to 31.1% above 1.10 (Spearman ρ = −0.27, p ≈ 0). Credit terms lift win rate to 71.2% vs 50.9% cash; in-stock quotes win 67.7% vs 35.2% out of stock. In the logistic model, each +10% quoted price vs market multiplies win odds by 0.66; credit terms multiply odds by 2.19 and stock availability by 2.59 (held-out ROC-AUC 0.74, accuracy 71% vs 61% baseline).
4. **Where does margin leak?** Discount given beyond a 5% standard allowance on won quotes totals **SAR 138,843** — about a fifth of gross profit. 296 won quotes broke a 15% margin floor (shortfall SAR 28,008 to the floor). Leakage concentrates in A-class SKUs (SAR 99,373 of the total), workshops (SAR 78,827) and fleets (SAR 50,543) — exactly where discount habits are deepest. Suspension & Steering is the leakiest category (SAR 35,352).
5. **Why do we lose quotes?** Lost-quote value is SAR 1.73M. By value: competitor offer 32.6%, out of stock 31.6%, credit terms 14.6%, price too high 13.9%, delivery too slow 7.3%. Lost reason differs credibly by segment (χ² p ≈ 0, Cramér's V = 0.21) — one fix does not fit all segments.
6. **What should change first?** Reprice both tails (watchlists in the dashboard; top-10 raise scenario ≈ SAR 113,524/year at 85% demand retention — a scenario to test, not a promise), cap discount by ABC class, enforce the margin floor, price credit with its observed ~5.1% premium, and fix stock availability on quoted A-class parts before chasing demand.

## Data — simulated, honestly

Real pricing/quote data from Saudi parts sellers is commercially sensitive and not public, so [`data/generate_data.py`](data/generate_data.py) generates a **simulated** seller (fixed seed 42, identical CSVs every run). No real company, brand, supplier or customer is represented; IDs are synthetic (`SKU-0001`, `Q-00001`).

- **Catalogue (400 SKUs):** category, brand tier, vehicle segment, supplier, cost, list price, stock, lead time, annual demand.
- **Competitor observations (2,521 clean):** channel (agency / aftermarket chain / online / tashleeh), price, cash vs credit terms, date, in-stock flag.
- **Quotes (3,600 clean):** segment (workshop / fleet / retail / insurer), quoted price, discount, terms, quantity, stock at quote time, promised delivery, won/lost, lost reason, margin.
- **Causal structure:** a latent true market price per SKU (never shipped in the CSVs — the analysis estimates the market from observations, as a real analyst must); list prices carry pricing error and ~14% stale prices; competitor prices scatter by channel/terms; win probability responds to price-vs-market, credit, stock and delivery; discounts follow segment habits with extra leakage on fast movers sold B2B.
- **Messy-data realism, documented:** duplicate rows in all three files, 45 missing competitor prices, 11 competitor prices typed ~10× too high, 8 missing stock quantities. Cleaning decisions are logged in code and in `results.json`. Full dictionary: [`data/README.md`](data/README.md).

## A-to-Z process

Following [`docs/A_TO_Z_PROCESS.md`](../../docs/A_TO_Z_PROCESS.md):

1. **Framing** — decision: which prices change, which discounts stop, this month? KPIs defined first (win rate, margin, leakage SAR, price-index bands, lost value by reason).
2. **Sourcing** — documented simulation (above); data dictionary written.
3. **Cleaning & validation** — duplicates dropped by ID, missing competitor prices dropped, 10× price outliers fenced against each SKU's median, unknown stock treated as zero; assertions fail loudly (unique IDs, referential integrity, positive prices).
4. **Market index** — per-SKU median competitor price from independent channels (aftermarket chain + online), cash and credit separately; agency premium and tashleeh used prices reported, not benchmarked. 70 SKUs have thin evidence (<3 like-for-like observations) and are flagged.
5. **ABC classification** — by annual margin potential: A = 84 SKUs (21%) carrying 70% of margin potential; C = 206 SKUs (52%) carrying 10%.
6. **Statistics** — Spearman correlation; Mann-Whitney tests with rank-biserial effect sizes (won-quote margin cash vs credit: medians 26.8% vs 25.7%, p = 0.028, small effect r = −0.06 — credit wins more but earns slightly less per quote, so credit must be priced, not free; discount won vs lost: medians 7.6% vs 5.4%, p ≈ 0); chi-square lost reason × segment; Wilson CI for win rate.
7. **Modelling** — logistic regression for quote winning (price index, discount, credit, stock, delivery, segment) with stratified held-out evaluation; banded log-log elasticity ≈ −2.7 reported as an ecological cross-check with caveats, not the decision tool.
8. **Margin-leak accounting** — leakage defined transparently (discount beyond 5% allowance; below-floor shortfall kept separate to avoid double counting), cut by category, segment and ABC class.
9. **Dashboard & decisions** — standalone HTML: KPI cards, price-band/win-band/lost-reason/leakage charts, cash-vs-credit and stock comparisons, ABC table, raise/cut repricing watchlists with scenario SAR, flash-offer gate, methods and limitations.
10. **Reproducibility** — scripted pipeline, fixed seeds, `results.json` as the single source of numbers, SVG figures in [`reports/figures/`](reports/figures/).

## Key findings (pain → evidence → decision → impact)

**1. Both price tails bleed, differently.**
Pain: habit pricing drifts from market. Evidence: 20.3% of SKUs underpriced, 21.5% overpriced, only a third in-market. Decision: weekly price-index review for A-class, monthly for B, quarterly for C; reprice toward 0.98–1.03× market in small steps. Impact: margin recovered on underpriced volume, win rate recovered on overpriced quotes.

**2. Price vs market is the first sales lever.**
Pain: sales teams discount to win without knowing the market. Evidence: win rate 74.2% below 0.90× market vs 31.1% above 1.10×; odds multiply by 0.66 per +10% vs market. Decision: quote from the index — no quote above 1.10× market without a documented reason (fitment, warranty, availability). Impact: fewer unwinnable quotes, discount spent only where it changes outcomes.

**3. Discount leakage hides in A-class B2B.**
Pain: deepest discounts land on the parts that least need them. Evidence: SAR 138,843 leakage beyond allowance; 72% of it on A-class SKUs; workshops + fleets = 93% of leakage. Decision: discount caps by class (A ≤ 8%, B ≤ 12%, C ≤ 15% without approval) enforced in the quoting system. Impact: leakage becomes a managed exception, not a habit.

**4. Credit wins quotes but must be priced.**
Pain: credit given at cash prices. Evidence: credit win rate 71.2% vs 50.9% cash, but won-quote margin is slightly lower on credit; market observations carry a ~5.1% credit premium. Decision: credit quotes priced at cash price × (1 + premium), reviewed quarterly. Impact: win-rate benefit kept, financing cost recovered.

**5. Stock availability is a pricing problem too.**
Pain: quotes lost before price is discussed. Evidence: in-stock win rate 67.7% vs 35.2%; out-of-stock is 31.6% of lost value. Decision: protect A-class availability (reorder points from demand × lead time), and never flash-discount what cannot be delivered. Impact: the cheapest win-rate gain available — no margin spent.

## Flash-offer gate

No promotional discount passes unless all six hold (full table with evidence in the dashboard): margin after discount ≥ 15% floor · quoted index ≤ 1.10× market · discount within ABC-class cap · stock cover ≥ 2 months or lead time ≤ 7 days · credit priced with premium · expiry ≤ 14 days with quantity cap.

## How to run

```bash
# from the repository root
python -m venv .venv
# Windows: .venv\Scripts\activate   |   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

cd projects/02-auto-parts-pricing-margin-leak
python data/generate_data.py     # simulated CSVs, fixed seed
python notebooks/analysis.py     # cleaning -> index -> statistics -> model -> results.json + dashboard
# then open dashboard/index.html in any browser
```

Outputs: `reports/results.json` (every headline number), `reports/figures/*.svg` (price-index distribution, win rate by band, lost value by reason, leakage by category, terms/stock win rates), and the dashboard with exact results injected.

## Limitations — read before quoting any number

- **Simulated data.** Effect sizes reflect documented generation rules plus noise. This proves method and decision logic; it cannot prove how any real Saudi seller, channel or category performs. Channel premiums and segment behaviours here must not be quoted as market facts.
- **Market index is an estimate.** Competitor observations are sparse for some SKUs (70 flagged low-evidence) and fitment matching is assumed perfect; real part-number/fitment matching is where pricing projects succeed or fail.
- **Elasticity is observational.** Quotes were not randomised price experiments; the logistic model describes association under the simulation's rules. Real repricing should be A/B tested on a SKU subset before rollout.
- **Scenario gains are assumptions.** Raise/cut impacts assume demand retention and model-estimated win uplift; competitors react, customers negotiate, and stock constrains volume.
- **Missing real-world variables:** landed cost detail (freight, customs, VAT treatment), returns/fitment failures, warranty, salesman incentives, and customer lifetime value would all matter in deployment.

**What a real deployment needs:** ERP catalogue/cost/stock feeds, quote history with win/loss discipline, scheduled competitor price collection (field checks + marketplace scraping within terms), fitment-accurate matching, price-test design with the sales team, and a weekly pricing review with named owners per category.

## Skills demonstrated

Problem framing with a decision owner · simulation design with documented assumptions · data cleaning/validation with logged decisions · market price-index construction (cash vs credit, like-for-like discipline) · ABC/Pareto classification · descriptive statistics · Spearman correlation · Mann-Whitney and chi-square tests with effect sizes · Wilson confidence intervals · logistic-regression elasticity modelling with held-out evaluation and odds ratios · margin-leak accounting in SAR · scenario-based repricing with stated assumptions · standalone HTML dashboard design · pain → evidence → decision → impact recommendations · reproducible Python pipeline.
