# Data — Project 6

`published_aggregates.csv` is the only dataset: 41 published Saudi
public aggregate rows (5 primary, 36 secondary, 5 press-only),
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

- [GASTAT Register-based Labour Market Statistics (GOSI records), tabulated by GLMM](https://gulfmigration.grc.net/saudi-arabia-population-employed-in-the-private-sector-by-nationality-saudi-non-saudi-and-sex-q1-2021-q1-2025/?print=print)
- [GASTAT Register-based Labour Market Statistics (GOSI records), tabulated by GLMM](https://gulfmigration.grc.net/saudi-arabia-population-employed-in-the-private-sector-by-nationality-saudi-non-saudi-q2-2018-q2-2025/?print=print)
- [GASTAT Register-based Labour Market Statistics, tabulated by GLMM (all-employment universe, not private sector only)](https://gulfmigration.grc.net/saudi-arabia-saudi-employed-population-by-occupation-category-q1-2021-q3-2025/?print=print)
- [HRSD Minister statement at 2026 Budget Forum, as reported in press](https://www.argaam.com/en/article/articledetail/id/1863413)
- [HRSD Minister statement, as reported in press](https://www.argaam.com/en/article/articledetail/id/1863413)
- [HRSD Minister statement, as reported in press (four years before Dec 2025)](https://www.argaam.com/en/article/articledetail/id/1863413)
- [HRSD key achievements for 2025 (ministry news release)](https://www.hrsd.gov.sa/en/media-center/news/%D8%A3%D8%A8%D8%B1%D8%B2-%D8%AC%D9%87%D9%88%D8%AF%D8%A7%D9%84%D9%88%D8%B2%D8%A7%D8%B1%D8%A9-%D8%B9%D8%A7%D9%85-2025)
- [Jadwa Saudi Labor Market Update June 2026](https://www.jadwa.com/sites/default/files/2026-06/Saudi%20labor%20market%20update%202025%20-%20Jun%202026%20-%20EN.pdf)
- [Jadwa Saudi Labor Market Update June 2026 (citing official data)](https://www.jadwa.com/sites/default/files/2026-06/Saudi%20labor%20market%20update%202025%20-%20Jun%202026%20-%20EN.pdf)
