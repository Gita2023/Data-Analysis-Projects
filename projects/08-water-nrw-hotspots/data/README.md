# Data — Project 8

`published_aggregates.csv` is the only dataset: 27 published Saudi
public aggregate rows (0 primary, 27 secondary, 0 press-only),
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

- [ANB Capital Saudi Utilities Sector report](https://anbcapital.com.sa/documents/182269/0/Saudi+Utilities+Sector+-+Initiation+of+Coverage+Report.pdf/ef6f37f2-1335-93aa-5ee9-fead713bc67d?t=1795013567210)
- [ANB Capital estimate in Saudi Utilities Sector report](https://anbcapital.com.sa/documents/182269/0/Saudi+Utilities+Sector+-+Initiation+of+Coverage+Report.pdf/ef6f37f2-1335-93aa-5ee9-fead713bc67d?t=1795013567210)
- [GASTAT Water Accounts 2023, via secondary summary](https://menawaterreview.com/countries/saudi-arabia)
- [KAPSARC estimate via OFW Intelligence summary](https://ourfuturewaterintelligence.com/reports/water-security-and-supply-outlook-in-saudi-arabia)
- [MEWA Statistical Book via secondary summary](https://ourfuturewaterintelligence.com/news/national-water-company-network-building-slows)
- [MEWA figure cited in ANB Capital report](https://anbcapital.com.sa/documents/182269/0/Saudi+Utilities+Sector+-+Initiation+of+Coverage+Report.pdf/ef6f37f2-1335-93aa-5ee9-fead713bc67d?t=1795013567210)
- [MEWA tables via secondary summary](https://ourfuturewaterintelligence.com/news/national-water-company-desalinated-share-urban-supply)
- [MEWA/NWC statistics via secondary summary](https://ourfuturewaterintelligence.com/news/national-water-company-desalinated-share-urban-supply)
- [NWC 2030 target cited in ANB Capital report](https://anbcapital.com.sa/documents/182269/0/Saudi+Utilities+Sector+-+Initiation+of+Coverage+Report.pdf/ef6f37f2-1335-93aa-5ee9-fead713bc67d?t=1795013567210)
- [NWC figure cited in ANB Capital Saudi Utilities Sector report (Nov 2026)](https://anbcapital.com.sa/documents/182269/0/Saudi+Utilities+Sector+-+Initiation+of+Coverage+Report.pdf/ef6f37f2-1335-93aa-5ee9-fead713bc67d?t=1795013567210)
- [NWC figure cited in ANB Capital report](https://anbcapital.com.sa/documents/182269/0/Saudi+Utilities+Sector+-+Initiation+of+Coverage+Report.pdf/ef6f37f2-1335-93aa-5ee9-fead713bc67d?t=1795013567210)
- [NWC figure via secondary summary](https://ourfuturewaterintelligence.com/reports/national-water-company-utility-intelligence-profile-executive-summary)
- [OFW Intelligence summary of official figures](https://ourfuturewaterintelligence.com/reports/water-security-and-supply-outlook-in-saudi-arabia)
- [OFW Intelligence summary of programme target](https://ourfuturewaterintelligence.com/reports/water-security-and-supply-outlook-in-saudi-arabia)
- [Saudi Water Authority figure cited in ANB Capital report](https://anbcapital.com.sa/documents/182269/0/Saudi+Utilities+Sector+-+Initiation+of+Coverage+Report.pdf/ef6f37f2-1335-93aa-5ee9-fead713bc67d?t=1795013567210)
- [Strategy& Middle East estimate](https://www.strategyand.pwc.com/m1/en/industries/telecommunications/the-cognitive-water-ecosystem.html)
- [Strategy& Middle East, citing national target](https://www.strategyand.pwc.com/m1/en/industries/telecommunications/the-cognitive-water-ecosystem.html)
- [UN SDG indicator 6.4.2 via OFW Intelligence summary](https://ourfuturewaterintelligence.com/reports/water-security-and-supply-outlook-in-saudi-arabia)
