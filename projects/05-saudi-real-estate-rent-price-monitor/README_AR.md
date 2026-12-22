# المشروع 5 — أسعار العقار والإيجار في السعودية — رصد من المجمعات المنشورة

## الخلاصة

**النتيجة الرئيسية:** تأرجح مؤشر GASTAT لأسعار العقار من +4.3% سنوياً في الربع الأول 2025 إلى -0.7% في الربع الرابع 2025 ثم +1.2% في الربع الثالث 2026، بينما واصلت إيجارات السكن الفعلية في مؤشر أسعار المستهلك الارتفاع 3.3% سنوياً في نوفمبر 2026 — أسعار البيع والإيجار عالمان إحصائيان مختلفان.

**البيانات:** حقيقية بالكامل. مجمعات سعودية عامة منشورة فقط؛ لا توجد طبقة محاكاة
(no simulated layer). عدد الصفوف الموثقة 42 صفاً في
`data/published_aggregates.csv` (29 أولية primary، 13 ثانوية secondary،
11 من الصحافة فقط press-only)، ولكل صف رابط مصدره، بتاريخ استرجاع 2026-12-22.

**النطاق:** Quarterly GASTAT Real Estate Price Index (REPI) year-on-year changes by sector/region, GASTAT CPI rent components, and REGA/Ejar contract aggregates and the Riyadh rent-freeze rule. No unit-level listings, district medians, yields or hedonic models: those need contract microdata that is not public.

**القرار:** Before pricing, renting or valuing: check whether the property is inside Riyadh's urban boundary (5-year freeze on rent increases from 25 Sep 2025), whether a prior Ejar contract sets a reference rent, and read REPI as a national/sector direction — then use documented local comparables, not a single asking price.

**لوحة المتابعة:** [https://gita2023.github.io/Data-Analysis-Projects/projects/05-saudi-real-estate-rent-price-monitor/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/05-saudi-real-estate-rent-price-monitor/dashboard/) · **مذكرة القرار:** [DECISION_MEMO.md](DECISION_MEMO.md)

![الشكل الرئيسي](reports/figures/figure_1_repi_yoy_change.svg)

## التشغيل

```bash
python data/generate_data.py
python notebooks/analysis.py
python sql/run_sql.py
```

## حدود الاستنتاج

هذه حدود الاستنتاج من البيانات العامة المنشورة: لا توجد بيانات دقيقة على مستوى الشركة أو المشروع أو الفرد في هذا التحليل، ولا يُقدَّم توقع واحد كعنوان، ولا ادعاء سببي، والأرقام المنشورة في الصحافة موسومة بذلك، ويجب التحقق من المصدر الأساسي قبل أي استخدام تشغيلي. التفاصيل الدقيقة لكل حد مذكورة أدناه وفي النسخة الإنجليزية.



## المصادر

لكل صف رابط مصدره وعلم primary/secondary وعلم press_only في ملف CSV. الصفوف
المنقولة صحفياً فقط يجب التحقق منها من الإصدار الأولي قبل أي استخدام تشغيلي.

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
