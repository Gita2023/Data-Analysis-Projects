# The A-to-Z Data Analysis Process

> **2026-12-22 rebuild:** all 16 projects now use real Saudi public data only, no simulated layer. Where microdata is not public, scope is reframed to published aggregates. The simulated-data guidance below is retained as historical method notes and no longer describes the portfolio.


The method used in every project in this repository. Each step answers one question, produces one artefact, and has a quality check before moving on.

```
1 Problem framing → 2 Data sourcing → 3 Cleaning & validation → 4 EDA
→ 5 Statistics → 6 Modelling → 7 Evaluation & limitations
→ 8 HTML dashboard → 9 Recommendations & impact → 10 Reproducibility
```

---

## 1. Problem framing

**Question:** What decision will change because of this analysis?

- Write the business problem in one sentence, naming the owner (who decides) and the cost of doing nothing.
- Turn it into 3–5 answerable questions. Example: not "analyse delays" but "which project characteristics predict a schedule overrun above 20%, early enough to act?"
- Define the KPIs and how each is calculated *before* touching data (e.g. schedule overrun % = (actual − planned duration) / planned duration).
- Agree what "good" looks like: a threshold, a target, a decision rule.

**Common mistake:** starting with a dataset and hunting for a story. Start with the decision.

## 2. Data sourcing

**Question:** What data can honestly answer these questions?

- Prefer public/open data (e.g. GASTAT, REGA, Saudi open data portal) with a recorded source URL and access date.
- When company data is unavailable, generate **simulated data** that mirrors the real process: realistic entities, statuses, failure reasons and seasonality — and label it simulated everywhere it appears.
- Write a data dictionary: every column, type, unit, allowed values, and known gaps.
- Check licensing, privacy and personal-data rules (Saudi PDPL) before using any real data.

**Common mistake:** presenting simulated or scraped data as a real company's numbers.

## 3. Cleaning & validation

**Question:** Can I trust these rows?

- Profile first: row counts, missing values, duplicates, type errors, impossible values (negative durations, future dates).
- Standardise categories (Arabic/English variants, spelling, units, currency, time zones, Hijri/Gregorian dates where relevant).
- Decide and document each fix: drop, impute, cap, or flag. Never silently delete inconvenient rows.
- Add validation checks that fail loudly: row-count reconciliation, totals vs source, range checks, referential integrity between tables.
- Keep raw data untouched; cleaning happens in code, so it can be re-run and audited.

**Common mistake:** cleaning in a spreadsheet by hand — unrepeatable and unverifiable.

## 4. Exploratory data analysis (EDA)

**Question:** What does the data look like, and where is the signal?

- Distributions: histograms, box plots, quantiles — check skew and outliers before using means.
- Relationships: scatter plots, grouped summaries, pivot-style aggregations by segment, region and time.
- Time patterns: trend, seasonality (Ramadan, Eid, White Friday, school terms, summer heat), day-of-week and payday effects.
- Write down hypotheses that EDA suggests — then test them properly in step 5 instead of declaring victory from a chart.

**Common mistake:** cherry-picking the one chart that supports a pre-decided story.

## 5. Statistics

**Question:** Is the pattern real, how big is it, and how sure are we?

| Method | Use it when | Watch out for |
|--------|-------------|---------------|
| Descriptive stats (mean, median, IQR, percentiles) | Summarising level and spread | Mean misleads on skewed data — report median too |
| Distributions & normality checks | Choosing tests and models | Assuming normality without looking |
| Correlation (Pearson / Spearman) | Screening relationships | Correlation ≠ causation; outliers distort Pearson |
| Confidence intervals | Showing uncertainty around an estimate | Reporting a point estimate as exact truth |
| Hypothesis tests (t-test, Mann-Whitney, chi-square, ANOVA/Kruskal) | Comparing groups | Multiple testing inflates false positives; check assumptions |
| Effect size | Judging practical importance | A tiny effect can be "significant" with big n |
| A/B test design (power, sample size, MDE) | Testing a change before rollout | Peeking early; stopping when it looks good |

Rules: state the null and alternative hypothesis before testing, report the effect size with its confidence interval next to every p-value, and translate the result into business units (SAR, days, percentage points).

## 6. Modelling

**Question:** Can we predict, segment or explain well enough to act?

Choose the simplest model that answers the question:

- **Regression** (linear/logistic): explain drivers and predict a number or probability. Check residuals, multicollinearity and leakage.
- **Forecasting** (moving averages, exponential smoothing, SARIMA/Prophet-style decomposition): demand, sales, workload. Always compare against a naive baseline.
- **Segmentation/clustering** (RFM, k-means): group customers, parts, branches or projects into actionable segments. Validate that segments are stable and interpretable.
- **Anomaly detection** (IQR/z-score rules, isolation forest): flag unusual orders, costs, voids or delays for review — a flag is a prompt to investigate, not proof of wrongdoing.
- **Cohort analysis**: retention and behaviour over time since first purchase/hire.

**Common mistake:** jumping to machine learning when a grouped median and a clear chart would decide the issue.

## 7. Evaluation & limitations

**Question:** How wrong could this be, and where does it break?

- Hold out test data (or use time-based splits for forecasting) and report honest metrics: MAE/RMSE for forecasts, precision/recall for classification, calibration for probabilities.
- Compare against a baseline (last period, overall average, current rule). A model that doesn't beat the baseline adds cost, not value.
- List limitations plainly: simulated data, missing variables, selection bias, period covered, assumptions that would change the answer.
- Sensitivity check: which assumption, if wrong, flips the recommendation?

## 8. HTML dashboard

**Question:** Can a busy manager decide in two minutes?

- One dashboard = one decision. KPI cards first, then the 3–5 charts that support the decision, each with a one-sentence takeaway underneath.
- Filters for the dimensions managers actually slice by (city, branch, category, period).
- Standalone HTML/CSS/JavaScript: opens offline in any browser, no server, no login. Charts drawn with inline SVG/canvas or a CDN library with a fallback note.
- Label data source, period, refresh date and "simulated data" where applicable, on the dashboard itself.
- Design for Arabic/English readers: clear labels, SAR units, dates unambiguous.

**Common mistake:** a chart gallery with no headline number and no recommendation.

## 9. Recommendations & business impact

**Question:** What should we do Monday morning?

Structure every recommendation as **pain → evidence → decision → impact**:

- **Pain:** the operational problem in the owner's words.
- **Evidence:** the number from the analysis, with its uncertainty.
- **Decision:** the specific action, owner and timing.
- **Impact:** expected effect in SAR/days/percent, labelled as an estimate with its assumptions.

Rank recommendations by impact vs effort. Say what *not* to do, too.

## 10. Reproducibility

**Question:** Can someone else re-run this and get the same answer?

- Scripted pipeline: data generation/download → cleaning → analysis → dashboard data, in order, with fixed random seeds.
- `requirements.txt` with versions; README with exact run commands.
- No manual spreadsheet steps; no hard-coded results in the dashboard that the code didn't produce.
- Commit history that shows the work evolving, not one giant upload.

---

### Quality checklist before publishing a project

- [ ] Problem and decision stated in the first screen of the README
- [ ] Data source (or simulation design) documented and labelled
- [ ] Cleaning decisions documented with row counts
- [ ] Every chart has a takeaway sentence
- [ ] Statistics report effect size + uncertainty, not p-values alone
- [ ] Model compared with a baseline; limitations listed
- [ ] Dashboard opens offline and states source/period
- [ ] Recommendations ranked, with owners and estimated impact
- [ ] A stranger can clone, install and re-run it
