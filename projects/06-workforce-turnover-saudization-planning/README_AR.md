# المشروع 6 — تركيبة قوى العمل في القطاع الخاص والسعودة — مجمعات منشورة

## الخلاصة

**النتيجة الرئيسية:** بلغت العمالة المسجلة في القطاع الخاص 12,256,541 في الربع الثاني 2025، منهم 2,461,907 سعوديون — أي حصة سعودية مشتقة تقارب 20.1% — بينما أعلنت وزارة الموارد البشرية 2.5 مليون سعودي في القطاع الخاص خلال 2025؛ نمو العدد والحصة سؤالان مختلفان لأن عمالة غير السعوديين نمت أيضاً.

**البيانات:** حقيقية بالكامل. مجمعات سعودية عامة منشورة فقط؛ لا توجد طبقة محاكاة
(no simulated layer). عدد الصفوف الموثقة 41 صفاً في
`data/published_aggregates.csv` (5 أولية primary، 36 ثانوية secondary،
5 من الصحافة فقط press-only)، ولكل صف رابط مصدره، بتاريخ استرجاع 2026-12-22.

**النطاق:** Workforce composition from GASTAT register-based (GOSI) aggregates by nationality and sex, Saudi employment by occupation, and HRSD Saudization programme aggregates. This differentiates it from Project 15 (labour-force survey unemployment/participation rates): here the unit is registered employment composition. No firm-level turnover, retention or Nitaqat band can be computed from public aggregates.

**القرار:** Plan Saudization on composition arithmetic, not headcount headlines: track Saudi and non-Saudi denominators together, by sex and occupation where published, and verify any firm's own ratio from its GOSI/Nitaqat records — public aggregates set context, not compliance.

**لوحة المتابعة:** [https://gita2023.github.io/Data-Analysis-Projects/projects/06-workforce-turnover-saudization-planning/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/06-workforce-turnover-saudization-planning/dashboard/) · **مذكرة القرار:** [DECISION_MEMO.md](DECISION_MEMO.md)

![الشكل الرئيسي](reports/figures/figure_1_private_sector_employed_register_based.svg)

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

- [GASTAT Register-based Labour Market Statistics (GOSI records), tabulated by GLMM](https://gulfmigration.grc.net/saudi-arabia-population-employed-in-the-private-sector-by-nationality-saudi-non-saudi-and-sex-q1-2021-q1-2025/?print=print)
- [GASTAT Register-based Labour Market Statistics (GOSI records), tabulated by GLMM](https://gulfmigration.grc.net/saudi-arabia-population-employed-in-the-private-sector-by-nationality-saudi-non-saudi-q2-2018-q2-2025/?print=print)
- [GASTAT Register-based Labour Market Statistics, tabulated by GLMM (all-employment universe, not private sector only)](https://gulfmigration.grc.net/saudi-arabia-saudi-employed-population-by-occupation-category-q1-2021-q3-2025/?print=print)
- [HRSD Minister statement at 2026 Budget Forum, as reported in press](https://www.argaam.com/en/article/articledetail/id/1863413)
- [HRSD Minister statement, as reported in press](https://www.argaam.com/en/article/articledetail/id/1863413)
- [HRSD Minister statement, as reported in press (four years before Dec 2025)](https://www.argaam.com/en/article/articledetail/id/1863413)
- [HRSD key achievements for 2025 (ministry news release)](https://www.hrsd.gov.sa/en/media-center/news/%D8%A3%D8%A8%D8%B1%D8%B2-%D8%AC%D9%87%D9%88%D8%AF%D8%A7%D9%84%D9%88%D8%B2%D8%A7%D8%B1%D8%A9-%D8%B9%D8%A7%D9%85-2025)
- [Jadwa Saudi Labor Market Update June 2026](https://www.jadwa.com/sites/default/files/2026-06/Saudi%20labor%20market%20update%202025%20-%20Jun%202026%20-%20EN.pdf)
- [Jadwa Saudi Labor Market Update June 2026 (citing official data)](https://www.jadwa.com/sites/default/files/2026-06/Saudi%20labor%20market%20update%202025%20-%20Jun%202026%20-%20EN.pdf)
