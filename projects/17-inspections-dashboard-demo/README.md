# Inspections Dashboard — Interactive Demo (Project 17, additional)

## At a glance

![Inspections Dashboard preview (demo data)](reports/figures/dashboard_preview.svg)

![KPI structure](reports/figures/kpi_structure.svg)

**Demo data only — بيانات تجريبية للعرض.** This is an additional interactive demo listed after the sixteen real-data projects (01–16). It is **not** real published data and not a real project; it demonstrates dashboard structure, audience levels and fixed KPI definitions, to be replaced with client data in production. Unlike projects 01–16, it does not claim "fully real" data.

- Live demo on ORMITA: https://ormita.netlify.app/inspections-dashboard.html
- Live dashboard in this repo: https://gita2023.github.io/Data-Analysis-Projects/projects/17-inspections-dashboard-demo/dashboard/
- Arabic summary: [README_AR.md](README_AR.md)

## Business problem

Inspection data usually lives in registers that answer one audience badly: the Quality Team needs today's overdue NCRs, the Quality Manager needs First-Pass Rate, NCR Ageing and rejection Pareto by discipline and contractor, and Management needs risk signals — all from one source with one KPI definition.

## What the demo shows

- Three audience levels: Quality Team, Quality Manager, Management
- Live filters (project, discipline, status, month, search) recalculating KPIs
- Build Your Report: choose sections, export text/CSV, copy summary
- Fixed KPI Definitions and a visible Data As-Of date

## Data honesty

All figures are illustrative demo data, labelled in the dashboard itself. No client, project or result is claimed. In production the same structure connects to the client's inspection register (Excel, SQL or Power BI) with Row-Level Security per audience.

## Sources

No external sources: demo data only, illustrative and clearly labelled. Live demo: https://ormita.netlify.app/inspections-dashboard.html
