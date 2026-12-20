# P3 — Adventure Works data models (Power BI)

> Archive: earlier course work on Microsoft's Adventure Works tutorial data. Not real company data.
> Current portfolio work is in [`../../projects/`](../../projects/README.md).

![Data model](Data%20model.png)

**Question:** how can the company increase sales?

Three data models were built in `Data model.pbix` to compare designs:

1. **Flat schema:** everything in one table.
2. **Star schema:** one fact table linked to dimension tables, for fast queries and simple visuals.
3. **Snowflake schema:** normalised dimensions to reduce redundancy.

Topics explored: top products and regions, customer purchasing patterns, and sales trends.

**Files:** `Data model.pbix`, `Data model.png` (model diagram), and the two Adventure Works workbooks it loads. As in P2, keep the file names unless you re-point the data source in Power Query.

**Limits:** tutorial data; the earlier write-up listed generic recommendations (target top regions, loyalty programmes, seasonal inventory) without quantified findings, so none are repeated here.
