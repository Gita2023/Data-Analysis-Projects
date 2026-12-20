# P2 — Adventure Works data preparation (Power BI)

> Archive: earlier course work on Microsoft's Adventure Works tutorial data. Not real company data.
> Current portfolio work is in [`../../projects/`](../../projects/README.md).

Three Power Query exercises, built into `Project 1.pbix`.

| Case | Challenge | What was done |
|------|-----------|---------------|
| 1. Cleansing | Raw sales file had missing values, wrong data types and inconsistent formats | Fixed missing values, corrected data types, standardised formats in Power Query |
| 2. Merging | New business's sales (`OtherSales`) had to join existing sales (`AdventureWorksSales`) | Renamed matching columns, removed unneeded columns, appended the two queries |
| 3. Joins | Sales and Product data sat in separate tables | Merged `Sales` and `Product` on `ProductKey`, keeping order date, product name, quantity and unit price |

## Files

The `.pbix` loads these workbooks, so they keep their original names. **Do not rename them** unless you re-point the data source in Power Query (Transform data → Data source settings).

| File | Role |
|------|------|
| `Project 1.pbix` | The Power BI report |
| `SalesFiles.xlsx` | Sales source for case 1 |
| `…AdventureWorksSales.xlsx`, `…OtherSales.xlsx` | The two sales sources merged in case 2 |
| `…Sales (1).xlsx`, `…Product (1).xlsx` | Sales and Product tables joined in case 3 |

The long prefixes on some names are download identifiers from the course platform.
