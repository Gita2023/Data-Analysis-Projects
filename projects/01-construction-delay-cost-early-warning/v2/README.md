# ORMITA Project 01 — Saudi Construction Cost Intelligence V2

An independent upgrade of **Project 01**, not a merger of the 16 portfolio projects. Open [index.html](index.html) offline or serve this directory locally. V1 and its reproducibility workflow remain unchanged. The underlying 36 published rows are read from the original data file only. No invented market data.

## Research question
How can a Saudi contractor identify which components of a historical construction cost shock matter to its own remaining exposed cost base, without confusing a national input index with project delay or a forecast?

## Source verification (27 December 2026)
Each original observation has a status, link and note in [source_audit.csv](source_audit.csv). The Ministry's 2024 and 2025 announcements, GASTAT's headline GDP summary and original delay literature review were accessible. The linked detailed GDP and December CCI PDFs could not be retrieved through the research tool. Several CCI values were corroborated through secondary reporting; exact construction growth and two residential subcomponents remain pending. The original November bulletin reports 1.0% YoY; the previous project records 1.1% from the December-vintage release, and December reporting indicates no change; the revision has NOT been resolved. The original values are retained; the dashboard flags the discrepancy, and does not infer a time trend. The research audit does not imply ongoing monitoring or primary verification of every row.

## Improved methodology
Compare four mutually exclusive top-level categories (materials, labour, rental, energy) at the same period and unit in each sector. Cement/concrete, wood/carpentry and plastic/glass remain drill-down components, not additional independent cost buckets. Report spreads, matched sector differences and unweighted median as descriptive measures, not project inflation or a probability. No p-values, sampling CIs, unweighted composite project inflation or forecasts are asserted in V2; the historical data are selected aggregate categories, not random independent observations. The earlier literature review counts 7 of 140 listed factors, not seven events, a probability, a national overrun rate or a representative sample.

## Decision support
The editable scenario applies December 2025 year-on-year component changes to a hypothetical remaining exposed baseline cost: increment = sum(budget × cost share × component rate). Weights must sum to 100%. The comparison with a flat headline assumption is arithmetic, not a forecast, a bid, a certified estimate, or a recommended contingency. Default weights and SAR 1m are illustrative only; no client data is transmitted. Actual remaining costs, contract escalation clauses, taxes, procurement commitment status and supplier quotes must be evaluated separately; inputs are not forecasts. The next step is a verified actual project ledger (WBS, baseline, commitments, actuals, progress, approvals, procurement), and a longer consistent official time series.

## Reproduce
Run from this project folder:
```
python v2/build.py
python -m unittest discover -s v2/tests -v
```
Stdlib only. The build emits research.json, source_audit.csv and offline index.html; the template is maintained separately. The original project's reports are not overwritten.

## العربية
تطوير مستقل للمشروع الأول: مقارنة تكاليف البناء في القطاعين السكني وغير السكني، وتدقيق كل صف من البيانات، وحاسبة تفاعلية لتأثير تغيّر تكاليف المدخلات التاريخية على ميزانية افتراضية. لا يمثل تنبؤاً أو تقييماً فعلياً لتأخير المشاريع أو تقديراً معتمداً. لم تتغير بيانات الدراسة الأصلية.
