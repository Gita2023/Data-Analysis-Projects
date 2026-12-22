# 15 — Saudi Labour Market Monitor

## At a glance

**Headline finding:** Saudi unemployment fell from 7.1% (2024Q2) to 6.5% (2026Q2), but Saudi labour-force participation fell further — from a 51.5% peak (2024Q3) to 48.7% — so the Saudi employment-to-population ratio dropped 1.7 pp to 45.5%. The employment ratio fell because participation fell, so the lower unemployment rate does not mean more Saudis are working.

**Data:** Fully real published data, no simulated layer. GASTAT Labour Force Survey Table 1, 2024Q2–2026Q2: 243 rows (216 primary from GASTAT PDFs on stats.gov.sa, 27 secondary for 2026Q2 — see the plain statement below). Every row carries a source URL, a primary/secondary flag and a `press_only` flag (0 press-only rows: the secondary quarter reproduces the full bulletin).

**Decision:** Judge Saudi labour-market progress on the employment-to-population ratio and participation together, not the unemployment rate alone; a falling unemployment rate with falling participation is not the same win.

**SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql) (run `python sql/run_sql.py`) · **Live dashboard:** [https://gita2023.github.io/Data-Analysis-Projects/projects/15-saudi-labour-market-monitor/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/15-saudi-labour-market-monitor/dashboard/) · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md)

![Saudi Labour Market Monitor — headline figure](reports/figures/unemployment_by_nationality.svg)

> **Sensitivity — what is assumed vs robust:** Nothing here is simulated, so there are no generator assumptions to recover. The fragile parts are survey noise (rates published to one decimal from a ~96,000-dwelling quarterly sample (bulletin methodology section: "a sample size of about 96,000 dwellings per quarter")), bulletin revisions between releases, and the 2026Q2 rows, which are secondary-flagged. Trend slopes over nine quarters are descriptive, not causal.

**Problem.** Saudi unemployment headlines mix three different labour markets: Saudi nationals (6.5% in 2026Q2), non-Saudi residents (1.3%), and the blended total (3.0%). Policy and hiring decisions aimed at Saudization need the Saudi series — and need participation and the employment ratio beside it, because the unemployment rate can fall while fewer Saudis are actually working.

**Data honesty — plain statement on sources.** 2024Q2–2026Q1 rows are transcribed from the primary GASTAT Labor Market Statistics bulletin PDFs on stats.gov.sa. **2026Q2 figures are only available here from a secondary reproduction of the GASTAT bulletin** (the primary PDF was not retrievable from stats.gov.sa at retrieval on 2026-12-20); those 27 rows are flagged `source_type = secondary` in the CSV and should be re-verified against the primary release before operational use. Rechecked 2026-12-20: the secondary PDF URL opens live and reproduces the full bulletin including Table 1 and methodology; the primary release page exists at https://www.stats.gov.sa/en/w/labor-market-statistics-q2-of-2026 (released 30 September 2026) but its PDF was still not directly retrievable, and the 2026Q2 headline figures corroborate press reporting of the same release (e.g. https://www.argaam.com/en/article/articledetail/id/1940210). Each quarter is taken from the latest bulletin containing it, because bulletins occasionally revise earlier quarters.

## Findings (published data)

| Quarter | Saudi unemp. | Total unemp. | Saudi participation | Saudi employment ratio | Saudi female unemp. | Saudi male unemp. |
|---|---:|---:|---:|---:|---:|---:|
| 2024Q2 | 7.1% | 3.3% | 50.8% | 47.2% | 12.8% | 4.0% |
| 2024Q3 | 7.8% | 3.7% | 51.5% | 47.4% | 13.6% | 4.7% |
| 2024Q4 | 7.0% | 3.5% | 51.1% | 47.5% | 11.9% | 4.3% |
| 2025Q1 | 6.3% | 2.8% | 51.3% | 48.0% | 10.5% | 4.0% |
| 2025Q2 | 6.8% | 3.2% | 49.2% | 45.9% | 11.3% | 4.3% |
| 2025Q3 | 7.5% | 3.4% | 49.0% | 45.3% | 12.1% | 5.0% |
| 2025Q4 | 7.2% | 3.5% | 49.5% | 45.9% | 10.3% | 5.6% |
| 2026Q1 | 6.4% | 3.1% | 49.0% | 45.8% | 9.0% | 4.9% |
| 2026Q2 | 6.5% | 3.0% | 48.7% | 45.5% | 9.6% | 4.8% |

- **The denominator story.** Decomposing the Saudi employment ratio change 2024Q2 → 2026Q2 (−1.70 pp) via the identity employment = participation × (1 − unemployment): the participation fall contributed **−1.95 pp**, the unemployment fall offset **+0.29 pp** (residual is rounding in the published one-decimal rates; identity check across all 81 population/sex/quarter cells: mean abs error 0.036 pp, max 0.096 pp).
- **Participation trend is the statistically clear one.** Saudi participation trend −0.36 pp/quarter (p = 0.003, OLS on 9 quarters); Saudi unemployment trend −0.08 pp/quarter (p = 0.23) — indistinguishable from flat once the Q3 seasonal spikes are in the window.
- **Seasonality dominates the unemployment wiggle.** Mean Saudi unemployment by quarter-of-year: Q1 6.35%, Q2 6.80%, Q3 7.65%, Q4 7.10% (only 2–3 observations per quarter — indicative, not a seasonal adjustment). Both Q3s in the window are the local maxima (7.8%, 7.5%).
- **Gender gap narrowing from a high level.** Saudi female unemployment 12.8% → 9.6%; the gap to Saudi males narrowed to 4.8 pp. But Saudi female participation also eased (35.4% → 33.7%), and the participation gap remains 30.2 pp.
- **Forecast check, honestly weak.** Holding out 2026Q1–Q2: seasonal-naive MAE 0.20 pp beats trend (0.57 pp) and naive (0.75 pp) — with two holdout points that is a hint about seasonality, not a validated model. No single next-quarter forecast is quoted: two holdout points cannot support one, and the gap between methods is the honest uncertainty statement.
- **Correlation is not the story.** Participation vs unemployment correlation is +0.26 in levels and −0.12 in quarterly differences (n = 9 / 8) — neither supports a mechanical "participation down ⇒ unemployment down" reading at this frequency; the decomposition above is arithmetic, not causation.

![Saudi participation and employment ratio](reports/figures/saudi_participation_employment.svg)

![Saudi gender unemployment gap](reports/figures/saudi_gender_gap.svg)

![Employment-ratio decomposition](reports/figures/employment_decomposition.svg)

## Limitations

- Nine quarters is short: trend p-values and seasonal means are fragile, and no causal claim is made about why participation fell.
- Rates are published to one decimal; changes of 0.1 pp are within rounding plus survey error. GASTAT does not publish standard errors in the bulletin table used here.
- 2026Q2 rows are secondary-flagged (see data honesty above). If the primary bulletin revises them, rerun `data/generate_data.py` after updating the transcription.
- Labour Force Survey estimates (household survey, ILO definitions, age 15+) are not the same as register-based employment counts; GASTAT warns the two do not match in level.
- No wage, hours, region or sector breakdown in this project — Table 1 only, by design, so every row stays traceable to one published table.

## Skills demonstrated

Real published-data transcription with per-row source URLs and primary/secondary flags; identity/decomposition analysis; trend and correlation testing with honest significance; seasonal-naive vs trend forecast evaluation on a holdout; SQL KPI queries against the published CSV; standalone offline HTML dashboard; Arabic summary; reproducible pipeline with no simulated layer.

## Source list

- GASTAT Labor Market Statistics Q2 2025, Table 1 — https://www.stats.gov.sa/documents/20117/2435273/LMS+Q2_2025_EN.pdf/c596f7f3-bfce-007a-b0ed-83792da1654f (primary)
- GASTAT Labor Market Statistics Q3 2025, Table 1 — https://stats.gov.sa/documents/d/guest/lms-q3_2025-en-pdf (primary)
- GASTAT Labor Market Statistics Q4 2025, Table 1 — https://www.stats.gov.sa/documents/20117/2435273/LMS_Q4_2025_PR_EN_Press_Release.pdf_fixed_13014555/0864f377-d570-e8bd-a899-114b41ae572e?version=1.0&t=1774932615506&download=true (primary)
- GASTAT Labor Market Statistics Q1 2026, Table 1 — https://stats.gov.sa/documents/20117/2435273/Labor+Market+Statistics-+Q1+2026-EN+1.pdf/30ff8f67-d121-d9f8-4740-c68d394c38f9?t=1782815866165 (primary)
- GASTAT Labor Market Statistics Q2 2026, Table 1, via secondary reproduction of the bulletin — https://ent.news/2026/09/1325.pdf (secondary; primary PDF not retrievable from stats.gov.sa at retrieval)

## Run it

```bash
python data/generate_data.py     # writes the published CSV from transcribed GASTAT values
python notebooks/analysis.py     # trends, decomposition, forecast check, figures, results.json
python sql/run_sql.py            # SQL KPI queries against the published CSV
# live dashboard: https://gita2023.github.io/Data-Analysis-Projects/projects/15-saudi-labour-market-monitor/dashboard/
# or open dashboard/index.html locally (works offline)
```
