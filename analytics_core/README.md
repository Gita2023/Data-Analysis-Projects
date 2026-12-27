# ORMITA Analytics Core — v0.1
A read-only, reproducible catalogue and data-quality foundation for the 16 ORMITA Saudi market studies. It never rewrites raw files or original reports. Project 17 is a separate demo. The two NASA daily CSVs are explicitly outside this aggregate-only first release.

## Run
From repository root (Python 3.10+; no extra packages):
```sh
python analytics_core/build.py
python -m unittest discover -s analytics_core/tests -v
python -m http.server 8000
```
Open http://localhost:8000/analytics_core/ to browse, search, filter and export the normalized data. Alternatively select a generated catalogue.json with the file picker; no external service receives the file.

Output files: `output/catalogue.json` (UI input), `output/observations.csv` (Power BI / SQL import), `output/quality.json` (coverage and file hashes). The committed `baseline_quality.json` is a snapshot from the original main commit 48264e5a62c792258e90f54af3d2c8c7ec041c92. Rebuild after future source changes.
 
## Contract and guardrails
- Each row is one original published aggregate, including period (as supplied), metric, value, unit, segment, population and sex where present, source name and URL, source type and press-only flag, retrieval date, file and row locator.
- Keep original units, period strings and dimensions. No summing across measures or mixing frequencies. The catalogue is **not** a comparable cross-sector KPI table. No inference, forecasting, causal inference or source refresh is performed.
- Primary/secondary and press-only labels are copied from the original data; valid URL syntax is not independent verification or a check that a URL is accessible.
- Duplicate observation keys are flagged for human review, never automatically dropped; period text remains unparsed, so semantic duplicates may still exist.
- File SHA-256 fingerprints enable traceability; reports are not signed or certified. Error rows cause a failed build and no new output.
- Data quality is structural, not statistical, regulatory or factual validation.
- Integrate with Power BI using observations.csv. Create measures only after grouping by appropriate project, metric, unit and dimensions. Do not aggregate the value field across the catalogue.
- No customer data, credential or private system should be added to the public repository.

## العربية
هذه المرحلة توحّد بيانات المؤشرات المنشورة للمشاريع الستة عشر، وتتيح البحث والتصفية والتصدير دون تغيير التقارير السابقة. تصنيف المصادر من الملفات الأصلية وليس مصادقة على صحتها. لا تتضمن تنبؤات أو تحديثاً تلقائياً للمصادر أو تحليلاً تشغيلياً للعملاء. المرحلة التالية: مراجعة المصادر الأولية بحسب الأولوية في سجل التدقيق، ثم تصميم مقاييس متوافقة مع القطاعات ولوحات عملاء منفصلة.
