# Decision Memo — 11 Solar Cleaning Risk

**Decision supported:** how to set and time a cleaning regime for Saudi solar plants, and what to measure first.

**Headline:** NASA POWER GHI >2,100 kWh/m²/yr at all four sites; dry days 92–99%, longest dry spell 137–616 days by site; published Sakaka soiling losses 5–20% with optimal mechanised intervals 15d dry / 30d wet / 18d yearly; installed solar PV reached 11,882 MW in 2025 (IRENA via secondary).

**Evidence:** Kruskal-Wallis site GHI effect is tiny (epsilon²=0.006) while dry-spell length differs materially (epsilon²=0.069, p=0.011); 71.0% of NEOM-area dry days sit in spells ≥90 days vs 13.6% at Jeddah. Pooled GHI–temperature r=0.64 and GHI–humidity r=−0.60 partly reflect the shared annual cycle. Seasonality-adjusted trend over 3 years establishes no resource trend. Block-bootstrap mean GHI is precise (e.g. NEOM area 6.27 [6.21, 6.32]). Fully real data, no simulated layer: 4,384 NASA daily rows + 28 published aggregate rows.

**Recommendation:** (1) Adopt the published Sakaka interval range as the prior, then instrument a soiling station and re-derive the interval from measured soiling ratio, actual cleaning cost, water limit and tariff. (2) Prioritise cleans ahead of the summer GHI peak and after long dry/windy spells. (3) Set cadence by site dry-spell regime, and budget cleaning capacity against the growing published fleet.

**Risks & limits:** no plant SCADA, cost or tariff data is published here, so no SAR saving or single optimum is claimed; soiling study values are site/period-specific; capacity rows are secondary transcriptions; weather proxies are not dust measurements and no causal claim is made. Sources are listed last in README.md.
