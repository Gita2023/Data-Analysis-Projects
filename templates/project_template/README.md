# NN — Project Title

**One-sentence question this project answers, naming the decision it supports.**

> Status: 📋 Planned / 🚧 In progress / ✅ Complete · Data: open data (source + access date) OR clearly labelled simulated data · Stack: Python, HTML dashboard

## The problem

The business pain in the owner's words: who has it, what it costs, why current reporting doesn't solve it. Cite any published evidence.

## Who this is for

The team/role that would use this analysis and the decision they make with it.

## Questions this project answers

1. …
2. …
3. …

## Data plan

- Source (URL + access date) or simulation design (entities, fields, generation rules, seed).
- Data dictionary link or table.
- Known gaps and biases.
- Honesty label: simulated data is never presented as real company data.

## Methods

Following [docs/A_TO_Z_PROCESS.md](../../docs/A_TO_Z_PROCESS.md): framing/KPIs → cleaning & validation → EDA → statistics (tests, effect sizes, confidence intervals) → modelling → evaluation vs baseline → dashboard → recommendations.

## At a glance

Headline finding, data type (real / mixed / simulated), decision, live-dashboard link, Arabic summary, decision memo, headline figure, and a sensitivity note: what is assumed by the generator vs robust.

## Dashboard

What the HTML dashboard shows: KPI cards, charts with takeaways, filters, source/period footer. Link the live GitHub Pages dashboard and the local `dashboard/index.html`.

## Findings

3–5 insights, each structured **pain → evidence → decision → impact**. Numbers come only from code that ran.

## Limitations

What this analysis cannot prove, and which assumption would change the recommendation.

## How to run

```bash
pip install -r ../../requirements.txt
python notebooks/analysis.py   # plain Python script, no Jupyter needed
# then open dashboard/index.html in a browser
```
