# Data — Project 7

`published_aggregates.csv` is the only dataset: 25 published Saudi
public aggregate rows (0 primary, 25 secondary, 15 press-only),
retrieved 2026-12-22. Fully real data; no simulated layer.

Schema: `period,metric,segment,value,unit,source,source_url,source_type,press_only,retrieved`

- One source URL per row; `source_type` is `primary` (publisher's own release)
  or `secondary` (reproduction/summary of an official figure).
- `press_only=true` means the figure was found only in press reporting of an
  official release; verify against the primary release before operational use.
- Values are transcribed as published, including lower-bound/approximate
  wording encoded in the metric or unit name (e.g. `_at_least`, `_approx`).
- Different metrics/segments may use different definitions and denominators;
  the segment and source name state the universe. Never average across
  definitions.

Validate (generates nothing):

```bash
python data/generate_data.py
```

## Sources

- [GASTAT Food Security Statistics 2025, via SPA release](https://www.spa.gov.sa/en/N2751913)
- [GASTAT Structural Business Statistics 2025, via secondary summary](https://www.qoyod.com/en/reports/saudi-structural-business-statistics/)
- [GFSA field study cited in peer-reviewed article](https://link.springer.com/article/10.1007/s43621-025-02040-9)
- [GFSA field study cited in peer-reviewed article (105+78=183; published total 184, rounding)](https://link.springer.com/article/10.1007/s43621-025-02040-9)
- [National Program to Reduce Food Loss and Waste, cited in study](https://www.thefreelibrary.com/Quantifying+Food+Loss+and+Waste+in+Saudi+Arabia.-a0811449331)
- [Quantifying Food Loss and Waste in Saudi Arabia (MEWA/SAGO-funded study)](https://www.thefreelibrary.com/Quantifying+Food+Loss+and+Waste+in+Saudi+Arabia.-a0811449331)
- [SAGO field study as reported in press](https://gulfnews.com/world/gulf/saudi/saudi-arabia-accounts-for-50-of-global-food-waste-united-nations-data-shows-1.100413238)
- [SAMA weekly POS data as reported in press (card payments only)](https://www.argaam.com/en/article/articledetail/id/1903249)
- [SAMA weekly POS data as reported in press (card payments only)](https://www.argaam.com/en/article/articledetail/id/1959834)
- [UNEP Food Waste Index Report 2024, via secondary table](https://arccjournals.com/blogs/guest-post/food-waste-in-the-gcc)
