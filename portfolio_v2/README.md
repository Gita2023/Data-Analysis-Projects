# ORMITA Portfolio V2 — sixteen independent case studies

This branch adds V2 dashboards without altering the original projects, data, reports, or live GitHub Pages. Project 01 has its own source audit and standalone dashboard. Projects 02–16 each contain an independent V2 HTML payload generated from their original published aggregates. Shared presentation and build utilities do not combine the data or analysis. Project 17 is a separate inspection demo and is intentionally out of scope.

## How to preview
Clone/download this branch (keep its directory structure) and open `portfolio_v2/index.html` in a browser; or serve the repository root with `python -m http.server 8000` and open http://localhost:8000/portfolio_v2/. All 16 case links are relative and no web APIs or credentials are needed. The original dashboards are not replaced. Use the original per-project analysis and SQL files for complete research artifacts; V2 provides a focused decision-support layer.

## Reproducibility
From repo root:
```
python portfolio_v2/build.py
python -m unittest discover -s portfolio_v2 -p test_portfolio.py -v
python projects/01-construction-delay-cost-early-warning/v2/build.py
python -m unittest discover -s projects/01-construction-delay-cost-early-warning/v2/tests -v
node --check portfolio_v2/app.js
```
The 15-file build validates schema, unique observation keys, finite values, unit consistency within selected series, provenance and source flags. All CSVs remain unchanged; coverage.json contains input fingerprints and counts. Each case retains separate data, questions, findings, limitations, scenarios and original dashboard link. Derived values are computed only from matched periods and definitions. Scenario default inputs are explicitly hypothetical. The source labels for cases 02–16 are inherited, not independent verification. NASA daily datasets for projects 11 and 14 remain in their V1 analyses; V2 covers only aggregate records. No new forecasts, regulatory compliance tools, device operating limits, pricing promises or claims of commercial readiness are made.

## Next research checkpoint
Verify all remaining external publication tables and definitions, especially 03, 06, 07, 08 and 09; reconcile port residuals, extend historical series and secure consented client data for operational KPIs. Implement forecasting only after sufficient comparable data and out-of-sample backtests. Do not publish private client data in this public repository. Visual browser testing and deployment are distinct from code tests.

## Source review supplement
See [representative source cross-check](source_review.md), including the 30-row primary SAMA comparison in project 03 and unresolved release differences.
