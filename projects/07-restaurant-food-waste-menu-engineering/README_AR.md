# المشروع 7 — فقد وهدر الغذاء ونشاط المطاعم في السعودية — مجمعات منشورة

## الخلاصة

**النتيجة الرئيسية:** تضع المجمعات الوطنية المنشورة فقد وهدر الغذاء مجتمعين عند 27.9% في 2025 مقابل 33.1% في 2019 (GASTAT عبر واس)، بينما أخذت المطاعم والمقاهي 12.4% من قيمة نقاط البيع الأسبوعية بالبطاقات في الأسبوع المنتهي 5 ديسمبر 2026 — مشكلة الهدر تُقاس وطنياً وفرصة المطاعم أسبوعياً، ولا يعطي أيٌّ منهما معدل هدر منشأة بعينها.

**البيانات:** حقيقية بالكامل. مجمعات سعودية عامة منشورة فقط؛ لا توجد طبقة محاكاة
(no simulated layer). عدد الصفوف الموثقة 25 صفاً في
`data/published_aggregates.csv` (0 أولية primary، 25 ثانوية secondary،
15 من الصحافة فقط press-only)، ولكل صف رابط مصدره، بتاريخ استرجاع 2026-12-22.

**النطاق:** Published Saudi food loss/waste facts (GASTAT/GFSA/SAGO/UNEP aggregates, each with its own definition) plus restaurant-sector activity aggregates (SAMA POS shares via press, GASTAT structural business statistics). No menu-item, branch or waste-log analysis: that requires an operator's own POS and waste records.

**القرار:** Use the national rates to size the prize and set a measurement baseline, then measure inside the outlet: waste by reason and item, food cost per cover, and channel margin from the operator's own POS — public aggregates cannot rank menu items or branches.

**لوحة المتابعة:** [https://gita2023.github.io/Data-Analysis-Projects/projects/07-restaurant-food-waste-menu-engineering/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/07-restaurant-food-waste-menu-engineering/dashboard/) · **مذكرة القرار:** [DECISION_MEMO.md](DECISION_MEMO.md)

![الشكل الرئيسي](reports/figures/figure_1_food_loss_waste_rate.svg)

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

- [GASTAT Food Security Statistics 2025, via SPA release](https://www.spa.gov.sa/en/N2751913)
- [GASTAT Structural Business Statistics 2025, via secondary summary](https://www.qoyod.com/en/reports/saudi-structural-business-statistics/)
- [GFSA field study cited in peer-reviewed article](https://link.springer.com/article/10.1007/s43621-025-02040-9)
- [GFSA field study cited in peer-reviewed article (105+78=183; published total 184, rounding)](https://link.springer.com/article/10.1007/s43621-025-02040-9)
- [National Program to Reduce Food Loss and Waste, cited in study](https://www.thefreelibrary.com/Quantifying+Food+Loss+and+Waste+in+Saudi+Arabia.-a0811449331)
- [Quantifying Food Loss and Waste in Saudi Arabia (MEWA/SAGO-funded study)](https://www.thefreelibrary.com/Quantifying+Food+Loss+and+Waste+in+Saudi+Arabia.-a0811449331)
- [SAGO field study as reported in press](https://gulfnews.com/world/gulf/saudi/saudi-arabia-accounts-for-50-of-global-food-waste-united-nations-data-shows-1.100413238)
- [SAMA weekly POS data as reported in press (card payments only)](https://www.argaam.com/en/article/articledetail/id/1903249)
- [SAMA weekly POS data as reported in press (card payments only)](https://www.argaam.com/en/article/articledetail/id/1959834)
- [UNEP Food Waste Index Report 2024, via secondary table](https://arccjournals.com/blogs/guest-post/food-waste-in-the-gcc)
