# Decision memo — Saudi Motor Insurance: Premiums, Claims and the Settlement Clock

**Problem.** Public data cannot say how long Saudi motor claims actually take to settle. It can say how much pressure the line is under and what deadline rules apply. This memo keeps those two apart.

**Data basis.** Fully real published data, no simulated layer. 45 aggregate rows (39 primary Insurance Authority/SAMA, 6 secondary, 3 of those press-only), one source URL plus `source_type` and `press_only` flags on every row. The previous simulated claim lifecycle was deleted and none of its numbers should be quoted.

**Finding.** Net combined ratio 87.2% (2024) → 107.3% (2025) → 102.5% (2026-Q1). Claims chart value grew about 22.2% in 2025 (derived from rounded chart values), ahead of GWP (+12.2%) and insured vehicles (+6.8%). Motor complaint intensity was the highest of the three lines in 2025 (12.4 per 10,000 active insured; 76% of all complaints claims-related).

**Decision.** Fund the internal-data investigation before any operational claim: claim frequency/severity split, stage timestamps against the complete-file deadline rules, and complaint root causes. Public aggregates justify the investigation; they do not identify the bottleneck or prove a cause.

**Before acting externally:** re-verify the secondary Unified Policy deadline rows against the primary policy text and the press-only Najm figures against a primary Najm release. Do not quote a settlement duration, an SLA breach rate, or a single forecast from this project — none is supported by the published rows.
