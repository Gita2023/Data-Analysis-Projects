# المشروع 7 — فقد وهدر الغذاء ونشاط المطاعم في السعودية — مجمعات منشورة

## الخلاصة

**النتيجة الرئيسية:** تضع المجمعات الوطنية المنشورة فقد وهدر الغذاء مجتمعين عند 27.9% في 2025 مقابل 33.1% في 2019 (GASTAT عبر واس)، بينما أخذت المطاعم والمقاهي 12.4% من قيمة نقاط البيع الأسبوعية بالبطاقات في الأسبوع المنتهي 5 ديسمبر 2026 — مشكلة الهدر تُقاس وطنياً وفرصة المطاعم أسبوعياً، ولا يعطي أيٌّ منهما معدل هدر منشأة بعينها.

المشكلة: يعرف مشغّل المطعم أن الغذاء يُهدر، لكنه لا يعرف حجم المال المهدور ولا أين يتسرب (فقد قبل المطبخ أم هدر بعده) ولا ما إذا كان التحسن الوطني سريعاً بما يكفي.

القرار: استخدم المعدلات الوطنية لتقدير حجم الفرصة ووضع خط أساس، ثم قِس داخل المنشأة: الهدر حسب السبب والصنف، وتكلفة الغذاء لكل زبون، وهامش القناة من نقاط البيع الخاصة بك.

| KPI | Value | Note |
|---|---|---|
| Combined food loss + waste, 2025 | **27.9%** | Down from 33.1% in 2019 |
| Improvement 2019 → 2025 | **-5.2 pp** | Waste contributed ~60% of the fall, loss ~40% |
| Per person per year (study estimate) | **184 kg** | Targeted commodities; cost ≈ SAR 40.4bn/year |
| Restaurants & cafes share of weekly POS value | **12.4%** | Week ended 5 Dec 2026, card payments |

**لوحة المتابعة:** [https://gita2023.github.io/Data-Analysis-Projects/projects/07-restaurant-food-waste-menu-engineering/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/07-restaurant-food-waste-menu-engineering/dashboard/) · **مذكرة القرار:** [DECISION_MEMO.md](DECISION_MEMO.md)

![الشكل الرئيسي](reports/figures/figure_1_food_loss_waste_rate.svg)

## ما وجده التحليل

- انخفض فقد وهدر الغذاء مجتمعين من 33.1% (2019) إلى 27.9% (2025): -5.2 نقطة مئوية، بميل نقطتين -0.87 نقطة/سنة. عند n=2 لا يمكن تقدير فترة ثقة أو قيمة p، ويُذكر ذلك صراحة.
- الهدر (18.9% إلى 15.8%) حقق نحو 60% من التحسن، والفقد نحو 40%، وما زال الهدر 56.6% من المعدل المجمع في 2025.
- خفض معدل 2025 إلى النصف بحلول 2030 يتطلب نحو -2.79 نقطة/سنة، أي نحو 3.2 ضعف وتيرة 2019–2025.

## كيف تم التحليل

1. **المشكلة** — تقدير حجم فرصة الهدر وتحديد التسرب (فقد أم هدر) دون ادعاء أن المجمعات الوطنية ترتب أصناف القائمة.
2. **البيانات** — 25 مجمعاً منشوراً: معدلات فقد وهدر الغذاء وتقديرات نصيب الفرد وهدف البرنامج ونشاط مطاعم نقاط البيع. كلها ثانوية أو صحفية وموسومة لكل صف.
3. **التنظيف** — إبقاء التعريفات منفصلة وعدم متوسطها، ومحاذاة السنوات حيث يتكرر التعريف نفسه.
4. **التحليل الاستكشافي** — تقسيم المعدل المجمع، وتفكيك تغير 2019 إلى 2025، وفحوص نصيب الفرد وسياق الطلب.
5. **الإحصاء** — انتشار وصفي، وميل نقطتين OLS مع حارس صريح، واتجاه رتب، وحارس ارتباط، وMann-Whitney، وBootstrap، وCAGR وتفكيك التغير.
6. **النمذجة والتقييم** — لا توقع من نقطتين: سيناريو الوتيرة المطلوبة لخفض المعدل إلى النصف بحلول 2030 مقارنة بالوتيرة المرصودة.
7. **لوحة المتابعة** — نتيجة رئيسية وبطاقات مؤشرات ورسم مجمع للفقد مقابل الهدر وجدول إحصاء يظهر الحراس صراحة.
8. **التوصية** — خط أساس وطني ثم نظام قياس داخل المنشأة: هدر حسب السبب والصنف وتكلفة غذاء لكل زبون.

## الإحصاء في لغة بسيطة

الجدول التالي بالأرقام نفسها في `reports/results.json` تحت `statistics`،
وأسماء الاختبارات بالإنجليزية كما هي مصطلحات تقنية.

| Test | Statistic | p-value | Effect size | Plain interpretation |
|---|---|---|---|---|
| OLS trend — combined rate, 2019→2025 (n=2) | slope -0.87 pp/year; CAGR -2.8%/year | — (guarded) | -5.2 pp total | Two published points give exact slope arithmetic; CI, p and R² are not estimable (0 residual df) and are reported as null, not invented. |
| Spearman / Mann-Kendall direction — combined rate (n=2) | rho=-1, tau=-1 | — (guarded) | direction: down | Direction only at n=2; no significance is claimed. |
| Correlation — loss vs waste rate (n=2 years) | r=1 (trivial at n=2) | — (guarded) | not estimable | Both components fell together, but two points always correlate perfectly; Fisher CI is not estimable. |
| Mann-Whitney — loss vs waste rates (n=2 vs 2) | U=0, medians 13.2% vs 17.4% | 0.333 | rank-biserial -1.0 | Waste exceeds loss in both years (maximal effect), but n=2 per group cannot reach significance — measure at outlet level. |
| Bootstrap 95% CI — mean component rate (n=4, seed 42) | mean 15.2%, CI [13.0, 17.7] | — | mean 15.2% | Spread of the four published component aggregates; not a sampling interval for any single outlet. |
| Decomposition — who delivered the -5.2 pp? | waste 60%, loss 40%; waste is 56.6% of the 2025 combined rate | — | waste ≈ 60% of improvement | Waste-side fixes delivered most progress and remain the bigger target. |

### الإحصاء الوصفي

| Series | n | Mean | Median | SD | IQR | CV | Range | Unit |
|---|---:|---:|---:|---:|---:|---:|---|---|
| Combined food loss + waste rate | 2 | 30.50 | 30.50 | 3.68 | 2.60 | 0.12 | 27.90 to 33.10 | percent |
| Component rates (loss and waste, 2019 & 2025) | 4 | 15.25 | 15.00 | 2.87 | 2.90 | 0.19 | 12.10 to 18.90 | percent |
| Restaurants & cafes POS share | 2 | 12.15 | 12.15 | 0.35 | 0.25 | 0.03 | 11.90 to 12.40 | percent_of_pos_value |

## التوصيات

1. ابدأ بالهدر لأنه الجزء الأكبر، وتابع الفقد منفصلاً لأن لكل منهما مسؤولاً وحلاً مختلفاً.
2. خطط على الوتيرة المطلوبة لا التاريخية، واعرض تكلفة الغذاء لكل زبون بجانب كيلوغرامات الهدر.
3. لا تقارن منشأة واحدة مباشرة بـ184 كغ/شخص؛ ابنِ خط أساس المنشأة أولاً.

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

البيانات حقيقية بالكامل (fully real): مجمعات سعودية عامة منشورة فقط، ولا توجد طبقة محاكاة (no simulated layer). عدد الصفوف الموثقة 25 صفاً (0 أولية، 25 ثانوية، 15 من الصحافة فقط)، ولكل صف رابط مصدره في `data/published_aggregates.csv`.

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
