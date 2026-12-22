# Decision memo — Saudi Labour Market Monitor

**Problem.** Headline Saudi unemployment blends Saudi nationals, non-Saudi residents and the total population, and the unemployment rate alone can improve while fewer Saudis are working. See the framing in [README.md](README.md).

**Finding.** Saudi unemployment fell 7.1% (2024Q2) → 6.5% (2026Q2), but Saudi participation fell from a 51.5% peak (2024Q3) to 48.7%, and the Saudi employment-to-population ratio dropped 1.7 pp to 45.5%. Decomposition: participation effect −1.95 pp, unemployment effect +0.29 pp.

**Data basis.** Fully real published data, no simulated layer. GASTAT Labour Force Survey Table 1, 2024Q2–2026Q2, 243 rows with a source URL, primary/secondary flag and press_only flag (0 press-only) on every row. 2026Q2 (27 rows) is secondary-flagged: transcribed from a secondary reproduction of the GASTAT bulletin because the primary PDF was not retrievable from stats.gov.sa at retrieval.

**Recommendation.** Report Saudi labour-market progress as a trio — unemployment, participation, employment ratio — and treat a falling unemployment rate with falling participation as a warning to investigate, not a win to announce.

**Sensitivity.** No generator assumptions; the fragile parts are survey noise at one-decimal publication, bulletin revisions, the secondary-flagged 2026Q2 rows, and nine-quarter trend/seasonal estimates.

**Evidence.** [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/15-saudi-labour-market-monitor/dashboard/) · [Full README](README.md) · [Arabic summary](README_AR.md) · [results.json](reports/results.json) · headline figure: `reports/figures/unemployment_by_nationality.svg`

**Before acting on real operations:** re-verify the 2026Q2 secondary rows against the primary GASTAT bulletin, and extend the series backwards from earlier bulletins before drawing trend conclusions.
