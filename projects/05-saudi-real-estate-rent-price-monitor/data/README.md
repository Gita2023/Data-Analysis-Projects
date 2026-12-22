# Data — Project 5

`published_aggregates.csv` is the only dataset: 42 published Saudi
public aggregate rows (29 primary, 13 secondary, 11 press-only),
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

- [GASTAT CPI November 2026 as reported in press](https://www.arabnews.com/business/saudi-inflation-and-wpi-story-3016508)
- [GASTAT REPI Q1 2026 as reported in press](https://economymiddleeast.com/news/saudi-real-estate-prices-rise-1-3-percent-in-q2-as-may-business-revenues-climb-11-4-percent/)
- [GASTAT REPI Q2 2026 as reported in press](https://www.arabnews.pk/node/2651585/business-economy)
- [GASTAT Real Estate Price Index Q1 2025](https://www.stats.gov.sa/documents/20117/2435267/RPI+Q1+2025+EN.pdf/6385a45f-e30d-5744-0b2d-661512e15bec?t=1744621968371)
- [GASTAT Real Estate Price Index Q1 2025 (own-quarter bulletin; later bulletins revise this figure)](https://www.stats.gov.sa/documents/20117/2435267/RPI+Q1+2025+EN.pdf/6385a45f-e30d-5744-0b2d-661512e15bec?t=1744621968371)
- [GASTAT Real Estate Price Index Q2 2025](https://stats.gov.sa/documents/20117/2435267/RPI+Q2+2025+EN+(1).pdf/7f84a535-b9f7-9eb2-917d-a4c483096144?t=1754202887510)
- [GASTAT Real Estate Price Index Q3 2025](https://stats.gov.sa/documents/20117/2435267/RPI+Q3+2025+EN.pdf/8ce33fb9-b5ce-8a8d-8b50-4ffaddd7b277)
- [GASTAT Real Estate Price Index Q3 2026](https://stats.gov.sa/documents/20117/2435267/RPI+Q3+2026-EN.pdf/bb3d3d86-89c4-d57a-c6a0-c2f0995b6312?t=1792395027642)
- [GASTAT Real Estate Price Index Q4 2024](https://stats.gov.sa/documents/20117/2435267/RPI_Q4_2024_EN.pdf_fixed_2507357/42b2b3dd-309c-91de-0117-89060f413782?version=1.0&t=1737031308603&download=true)
- [GASTAT Real Estate Price Index Q4 2025 (GASTAT news release)](https://stats.gov.sa/en/w/news/157)
- [GASTAT Real Estate Price Index Q4 2025 via secondary reproduction of bulletin](https://ent.news/2026/1/836.pdf)
- [REGA regulatory provisions for landlord-tenant relationship in Riyadh](https://rega.gov.sa/en/media-center/news-announcements/in-line-with-hrh-crown-prince-s-directive-to-take-several-measures-to-achieve-balance-in-the-real-estate-sector-in-riyadh-approval-has-been-issued-for-regulatory-provisions-aimed-at-regulating-the-relationship-between-landlords-and-tenants)
- [REGA: Ejar registers over 10 million rental contracts since launch](https://rega.gov.sa/en/media-center/news-announcements/ejar-registers-over-10-million-rental-contracts-since-launch/)
