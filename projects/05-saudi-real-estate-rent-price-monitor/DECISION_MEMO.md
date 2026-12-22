# Decision memo — Project 5: Saudi Real Estate Prices & Rents — Published Aggregates Monitor

**Data:** Fully real published Saudi public aggregates (42 rows:
29 primary, 13 secondary, 11 press-only; one source URL per row).
No simulated layer.

## Finding

GASTAT's Real Estate Price Index swung from +4.3% year-on-year in Q1 2025 to -0.7% in Q4 2025 and +1.2% in Q3 2026, while actual housing rents in the CPI were still rising 3.3% year-on-year in November 2026 — sale prices and rents are different statistical worlds and must not be read as one number.

## Scope — what public aggregates can and cannot answer

Quarterly GASTAT Real Estate Price Index (REPI) year-on-year changes by sector/region, GASTAT CPI rent components, and REGA/Ejar contract aggregates and the Riyadh rent-freeze rule. No unit-level listings, district medians, yields or hedonic models: those need contract microdata that is not public.

## Recommendation

Before pricing, renting or valuing: check whether the property is inside Riyadh's urban boundary (5-year freeze on rent increases from 25 Sep 2025), whether a prior Ejar contract sets a reference rent, and read REPI as a national/sector direction — then use documented local comparables, not a single asking price.

## What to measure next (inside the organisation)

The public aggregates set context and a baseline. The operational decision
needs the organisation's own records at the unit the public data cannot see
(contract, employee, outlet/item, or district-metered area), measured with
the same definitions as the published series where possible.

## Limitations

- REPI measures price change from registered transactions (base 2023), not price levels; it cannot value a specific unit.
- CPI actual rentals measure rents paid by sampled households nationally, not new-contract rents in a city or district.
- Q1-Q2 2026 REPI rows are press-reported (press_only=true) pending the primary bulletin; Q1 2025 commercial was revised in later bulletins — the own-quarter figure is kept and flagged in the source name.
- Ejar contract counts are cumulative registrations, not active leases; shares need not sum to 100% due to rounding/other categories.
- No causal claim is made about the Riyadh freeze and later index moves; timing alone does not prove effect.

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
