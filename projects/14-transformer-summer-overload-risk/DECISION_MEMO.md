# Decision memo — Transformer Summer Overload Risk

**Problem.** See the framing in [README.md](README.md).

**Finding.** Simulated units overloaded at least once in summer rose from 4.6% (2023) to 16.2% (2025); the hottest decile caused 92.0% of thermal ageing.

**Data basis.** Mixed: published aggregates + real NASA POWER temperature + simulated fleet. Simulated layers are labelled simulated and are never presented as a real company's data; published aggregates are sourced per row in `data/`.

**Recommendation.** Rank units before June on last-summer loading, ageing and customers affected; uprate the chronic tail, transfer load where topology allows, inspect for failure risk.

**Sensitivity.** Read the scenario table carefully: targeted inspection 'avoids' 1.02 expected failures for SAR 325k only because the generator assumes inspection cuts failure risk by 30% — that effect is assumed, not measured. The combined programme (SAR 3.31M/year plus SAR 2.66M capex) avoids a similar 1.01 expected failures but also cuts overloaded units from 100 to 27, which inspection does not. Overload-reduction measures barely move expected failures in this generator because failures are driven mainly by age/inspection hazard, not loading alone. Treat inspection as a reliability lever whose value depends entirely on the assumed risk reduction, and capacity measures as the overload lever.

**Evidence.** [Live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/14-transformer-summer-overload-risk/dashboard/) · [Full README](README.md) · [Arabic summary](README_AR.md) · [results.json](reports/results.json) · headline figure: `reports/figures/thermal_ageing.svg`

**Before acting on real operations:** replace simulated layers with the organisation's own data, refit, and re-check the sensitivity note above. Scenario riyal figures are arithmetic under stated assumptions, not guaranteed savings.
