# المشروع 6 — تركيبة قوى العمل في القطاع الخاص والسعودة — مجمعات منشورة

## الخلاصة

**النتيجة الرئيسية:** بلغت العمالة المسجلة في القطاع الخاص 12,256,541 في الربع الثاني 2025، منهم 2,461,907 سعوديون — أي حصة سعودية مشتقة تقارب 20.1% — بينما أعلنت وزارة الموارد البشرية 2.5 مليون سعودي في القطاع الخاص خلال 2025؛ نمو العدد والحصة سؤالان مختلفان لأن عمالة غير السعوديين نمت أيضاً.

المشكلة: يقرأ صاحب العمل «2.5 مليون سعودي في القطاع الخاص» فيظن أن السعودة أصبحت أسهل، بينما المقام ينمو أسرع: عمالة غير السعوديين المسجلة زادت بنحو 1.28 مليون خلال خمسة أرباع.

القرار: خطط للسعودة بحساب التركيبة لا بعناوين الأعداد: تابع البسط والمقام معاً، وتحقق من نسبة منشأتك من سجلات GOSI ونطاقات — المجمعات العامة تعطي السياق لا الامتثال.

| KPI | Value | Note |
|---|---|---|
| Registered private-sector workers, Q2 2025 | **12.26m** | Up from 10.83m in Q1 2024 |
| Derived Saudi share, Q2 2025 | **20.1%** | Down from 21.4% in Q1 2024 despite Saudi growth |
| Of net job growth was Saudi | **9.8%** | +139k Saudi vs +1,284k non-Saudi over 5 quarters |
| Female share: Saudi vs non-Saudi workers | **41.4% vs 4.6%** | Q2 2025 — two very different labour pools |

**لوحة المتابعة:** [https://gita2023.github.io/Data-Analysis-Projects/projects/06-workforce-turnover-saudization-planning/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/06-workforce-turnover-saudization-planning/dashboard/) · **مذكرة القرار:** [DECISION_MEMO.md](DECISION_MEMO.md)

![الشكل الرئيسي](reports/figures/figure_1_private_sector_employed_register_based.svg)

## ما وجده التحليل

- العمالة السعودية المسجلة نمت بنحو +30,343 كل ربع (p=0.001، n=6)، أي نحو +4.8% سنوياً، بينما نمت عمالة غير السعوديين +274,889 كل ربع (نحو +11.9% سنوياً).
- لذلك انخفضت الحصة السعودية المشتقة بنحو -0.28 نقطة مئوية كل ربع (p=0.005) من 21.4% إلى 20.1%، وكانت 9.8% فقط من صافي نمو الوظائف سعودية.
- تركيبة الجنس مختلفة تماماً: 41.4% من العمال السعوديين إناث مقابل 4.6% من غير السعوديين (Cramer's V=0.45).

## كيف تم التحليل

1. **المشكلة** — نمو العدد أم الحصة؟ صياغة التحليل حول حساب التركيبة: البسط والمقام والحصة معاً.
2. **البيانات** — 41 مجمعاً منشوراً: عمالة القطاع الخاص المسجلة حسب الجنسية والجنس، والسعوديون حسب المهنة، ومجمعات برامج السعودة.
3. **التنظيف** — فصل العوالم الإحصائية، واشتقاق الحصة السعودية فقط حيث يُنشر البسط والمقام للربع نفسه.
4. **التحليل الاستكشافي** — مسارات ستة أرباع حسب الجنسية، ومسار الحصة، والزيادات الربعية، وتركيبة الجنس والمهنة.
5. **الإحصاء** — انتشار وصفي، وانحدارات OLS بفترات ثقة، واتجاهات رتب، وارتباط Fisher، وMann-Whitney للزيادات، وChi-square مع Cramer's V، وBootstrap، وCAGR وتفكيك مساهمة النمو.
6. **النمذجة والتقييم** — فحص نماذج الاتجاه بـR² وفترات الثقة؛ الارتباط بين سلسلتين صاعدتين ليس آلية سببية.
7. **لوحة المتابعة** — نتيجة رئيسية وبطاقات مؤشرات ورسوم جنسية وجنس ومهنة ومخطط انتشار.
8. **التوصية** — أهداف كنسبة مع توقع للمقام، وتتبع نسبة المنشأة، وتوظيف واعٍ بالمهنة والجنس.

## الإحصاء في لغة بسيطة

الجدول التالي بالأرقام نفسها في `reports/results.json` تحت `statistics`،
وأسماء الاختبارات بالإنجليزية كما هي مصطلحات تقنية.

| Test | Statistic | p-value | Effect size | Plain interpretation |
|---|---|---|---|---|
| OLS trend — Saudi employment (n=6 quarters) | slope +30,343 persons/quarter, 95% CI [20,873, 39,812], R²=0.95 | <0.001 | R²=0.95 | Steady Saudi headcount growth — the numerator is genuinely rising. |
| OLS trend — non-Saudi employment (n=6) | slope +274,889 persons/quarter, 95% CI [211,724, 338,055], R²=0.97 | <0.001 | R²=0.97 | The denominator grows about nine times faster in absolute terms — this is why the share falls. |
| OLS trend — derived Saudi share (n=6) | slope -0.28 pp/quarter, 95% CI [-0.42, -0.14], R²=0.88 | 0.005 | R²=0.88 | Share erosion of roughly a quarter-point per quarter is the planning problem, not headcount. |
| Mann-Kendall + Spearman — Saudi share (n=6) | tau=-0.87, rho=-0.94 | MK 0.024; Spearman 0.017 | tau=-0.87 | Rank tests agree: the share decline is near-monotone, with one uptick in the last quarter. |
| Pearson + Spearman — Saudi vs non-Saudi headcount (n=6) | r=0.96, Fisher 95% CI [0.66, 1.00]; rho=0.94 | 0.003 | r=0.96 (large) | Both series trend up together; correlation here is not a mechanism — judge the share instead. |
| Mann-Whitney — quarterly increments by nationality (n=5 vs 5) | U=3, median increments 38,627 vs 310,483 persons | 0.056 | rank-biserial -0.76 (large) | The typical non-Saudi quarterly gain dwarfs the Saudi gain; small n keeps p just above 0.05 despite the huge effect. |
| Chi-square — nationality x sex, Q2 2025 (register counts) | chi2=2,523,729, df=1; female share 41.4% Saudi vs 4.6% non-Saudi | <0.001 | Cramer's V=0.45 (large) | Two different labour pools: Saudi hiring is gender-balanced, non-Saudi employment is overwhelmingly male. |
| Bootstrap 95% CI — mean Saudi share (seed 42) | mean 20.54%, CI [20.15, 20.97] | — | mean 20.54% | Level summary across six quarters; the negative trend is the number planning must beat. |

### الإحصاء الوصفي

| Series | n | Mean | Median | SD | IQR | CV | Range | Unit |
|---|---:|---:|---:|---:|---:|---:|---|---|
| Saudi registered employment | 6 | 2,382,273.33 | 2,384,121.50 | 58,182.61 | 87,667.25 | 0.02 | 2,317,794.00 to 2,461,907.00 | persons |
| Non-Saudi registered employment | 6 | 9,231,278.50 | 9,246,915.50 | 521,268.39 | 800,529.75 | 0.06 | 8,510,832.00 to 9,794,634.00 | persons |
| Derived Saudi share of private sector | 6 | 20.54 | 20.50 | 0.56 | 0.62 | 0.03 | 19.88 to 21.44 | percent |

## التوصيات

1. ضع أهداف السعودة كنسبة مع توقع صريح للمقام، لا كعدد فقط.
2. تابع نسبة منشأتك شهرياً حسب الجنس والمهنة من سجلاتك الخاصة.
3. استهدف المهن ذات العرض السعودي العميق مثل المهنيين، وصمم قنوات توظيف تناسب قاعدة متوازنة جنسياً.

## التشغيل

```bash
python data/generate_data.py
python notebooks/analysis.py
python sql/run_sql.py
```

## اعمل مع ORMITA

تحتاج هذا التحليل على أرقامك الخاصة؟ ORMITA Analytics Solutions تبني لوحات
قرار مثل هذه — المشكلة أولاً وإحصاء يمكن الدفاع عنه وتوصيات قابلة للتنفيذ:
[ormita.netlify.app](https://ormita.netlify.app)

## حدود الاستنتاج

هذه حدود الاستنتاج من البيانات العامة المنشورة: لا توجد بيانات دقيقة على مستوى الشركة أو المشروع أو الفرد في هذا التحليل، ولا يُقدَّم توقع واحد كعنوان، ولا ادعاء سببي، والأرقام المنشورة في الصحافة أو عبر مصادر ثانوية موسومة بذلك لكل صف، ويجب التحقق من المصدر الأساسي قبل أي استخدام تشغيلي. وحيث يكون عدد النقاط المنشورة صغيراً تُذكر الحراس صراحة بدل اختراع دلالة إحصائية. التفاصيل الدقيقة لكل حد مذكورة في النسخة الإنجليزية وفي ملف النتائج.

## المصادر

البيانات حقيقية بالكامل (fully real): مجمعات سعودية عامة منشورة فقط، ولا توجد طبقة محاكاة (no simulated layer). عدد الصفوف الموثقة 41 صفاً (5 أولية، 36 ثانوية، 5 من الصحافة فقط)، ولكل صف رابط مصدره في `data/published_aggregates.csv`.

- [GASTAT Register-based Labour Market Statistics (GOSI records), tabulated by GLMM](https://gulfmigration.grc.net/saudi-arabia-population-employed-in-the-private-sector-by-nationality-saudi-non-saudi-and-sex-q1-2021-q1-2025/?print=print)
- [GASTAT Register-based Labour Market Statistics (GOSI records), tabulated by GLMM](https://gulfmigration.grc.net/saudi-arabia-population-employed-in-the-private-sector-by-nationality-saudi-non-saudi-q2-2018-q2-2025/?print=print)
- [GASTAT Register-based Labour Market Statistics, tabulated by GLMM (all-employment universe, not private sector only)](https://gulfmigration.grc.net/saudi-arabia-saudi-employed-population-by-occupation-category-q1-2021-q3-2025/?print=print)
- [HRSD Minister statement at 2026 Budget Forum, as reported in press](https://www.argaam.com/en/article/articledetail/id/1863413)
- [HRSD Minister statement, as reported in press](https://www.argaam.com/en/article/articledetail/id/1863413)
- [HRSD Minister statement, as reported in press (four years before Dec 2025)](https://www.argaam.com/en/article/articledetail/id/1863413)
- [HRSD key achievements for 2025 (ministry news release)](https://www.hrsd.gov.sa/en/media-center/news/%D8%A3%D8%A8%D8%B1%D8%B2-%D8%AC%D9%87%D9%88%D8%AF%D8%A7%D9%84%D9%88%D8%B2%D8%A7%D8%B1%D8%A9-%D8%B9%D8%A7%D9%85-2025)
- [Jadwa Saudi Labor Market Update June 2026](https://www.jadwa.com/sites/default/files/2026-06/Saudi%20labor%20market%20update%202025%20-%20Jun%202026%20-%20EN.pdf)
- [Jadwa Saudi Labor Market Update June 2026 (citing official data)](https://www.jadwa.com/sites/default/files/2026-06/Saudi%20labor%20market%20update%202025%20-%20Jun%202026%20-%20EN.pdf)
