# المشروع 8 — فاقد المياه وإمدادها في السعودية — رصد من المجمعات المنشورة

## الخلاصة

**النتيجة الرئيسية:** تضع الأرقام المنشورة المياه غير المُدرّة للدخل لدى شركة المياه الوطنية عند 35% في فبراير 2026 مقابل مستهدف 27% للشركة، والفاقد الوطني عند 36% في 2024 مقابل مستهدف برنامجي 15% — أي نحو ثلث المياه الموزعة لا يُفوتر، في نظام شكّلت فيه المياه المحلاة 50% من المياه الموزعة في 2023.

**البيانات:** حقيقية بالكامل. مجمعات سعودية عامة منشورة فقط؛ لا توجد طبقة محاكاة
(no simulated layer). عدد الصفوف الموثقة 27 صفاً في
`data/published_aggregates.csv` (0 أولية primary، 27 ثانوية secondary،
0 من الصحافة فقط press-only)، ولكل صف رابط مصدره، بتاريخ استرجاع 2026-12-22.

**النطاق:** Published national/utility aggregates only: NRW and loss targets (NWC/MEWA via secondary reports), GASTAT Water Accounts supply mix, coverage, reuse and network scale. No DMA, city or network hotspot ranking is possible from public data — that needs the utility's district-metered flow and billing records.

**القرار:** Sequence by published gap, not invented hotspots: close the 35%-to-27% NRW gap first where the utility's own DMA data shows physical vs apparent losses, and judge new supply against loss reduction — every point of NRW recovered is desalinated water already produced.

**لوحة المتابعة:** [https://gita2023.github.io/Data-Analysis-Projects/projects/08-water-nrw-hotspots/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/08-water-nrw-hotspots/dashboard/) · **مذكرة القرار:** [DECISION_MEMO.md](DECISION_MEMO.md)

![الشكل الرئيسي](reports/figures/figure_1_non_revenue_water.svg)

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

- [ANB Capital Saudi Utilities Sector report](https://anbcapital.com.sa/documents/182269/0/Saudi+Utilities+Sector+-+Initiation+of+Coverage+Report.pdf/ef6f37f2-1335-93aa-5ee9-fead713bc67d?t=1795013567210)
- [ANB Capital estimate in Saudi Utilities Sector report](https://anbcapital.com.sa/documents/182269/0/Saudi+Utilities+Sector+-+Initiation+of+Coverage+Report.pdf/ef6f37f2-1335-93aa-5ee9-fead713bc67d?t=1795013567210)
- [GASTAT Water Accounts 2023, via secondary summary](https://menawaterreview.com/countries/saudi-arabia)
- [KAPSARC estimate via OFW Intelligence summary](https://ourfuturewaterintelligence.com/reports/water-security-and-supply-outlook-in-saudi-arabia)
- [MEWA Statistical Book via secondary summary](https://ourfuturewaterintelligence.com/news/national-water-company-network-building-slows)
- [MEWA figure cited in ANB Capital report](https://anbcapital.com.sa/documents/182269/0/Saudi+Utilities+Sector+-+Initiation+of+Coverage+Report.pdf/ef6f37f2-1335-93aa-5ee9-fead713bc67d?t=1795013567210)
- [MEWA tables via secondary summary](https://ourfuturewaterintelligence.com/news/national-water-company-desalinated-share-urban-supply)
- [MEWA/NWC statistics via secondary summary](https://ourfuturewaterintelligence.com/news/national-water-company-desalinated-share-urban-supply)
- [NWC 2030 target cited in ANB Capital report](https://anbcapital.com.sa/documents/182269/0/Saudi+Utilities+Sector+-+Initiation+of+Coverage+Report.pdf/ef6f37f2-1335-93aa-5ee9-fead713bc67d?t=1795013567210)
- [NWC figure cited in ANB Capital Saudi Utilities Sector report (Nov 2026)](https://anbcapital.com.sa/documents/182269/0/Saudi+Utilities+Sector+-+Initiation+of+Coverage+Report.pdf/ef6f37f2-1335-93aa-5ee9-fead713bc67d?t=1795013567210)
- [NWC figure cited in ANB Capital report](https://anbcapital.com.sa/documents/182269/0/Saudi+Utilities+Sector+-+Initiation+of+Coverage+Report.pdf/ef6f37f2-1335-93aa-5ee9-fead713bc67d?t=1795013567210)
- [NWC figure via secondary summary](https://ourfuturewaterintelligence.com/reports/national-water-company-utility-intelligence-profile-executive-summary)
- [OFW Intelligence summary of official figures](https://ourfuturewaterintelligence.com/reports/water-security-and-supply-outlook-in-saudi-arabia)
- [OFW Intelligence summary of programme target](https://ourfuturewaterintelligence.com/reports/water-security-and-supply-outlook-in-saudi-arabia)
- [Saudi Water Authority figure cited in ANB Capital report](https://anbcapital.com.sa/documents/182269/0/Saudi+Utilities+Sector+-+Initiation+of+Coverage+Report.pdf/ef6f37f2-1335-93aa-5ee9-fead713bc67d?t=1795013567210)
- [Strategy& Middle East estimate](https://www.strategyand.pwc.com/m1/en/industries/telecommunications/the-cognitive-water-ecosystem.html)
- [Strategy& Middle East, citing national target](https://www.strategyand.pwc.com/m1/en/industries/telecommunications/the-cognitive-water-ecosystem.html)
- [UN SDG indicator 6.4.2 via OFW Intelligence summary](https://ourfuturewaterintelligence.com/reports/water-security-and-supply-outlook-in-saudi-arabia)
