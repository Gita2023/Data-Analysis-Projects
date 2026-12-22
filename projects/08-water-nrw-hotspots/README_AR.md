# المشروع 8 — فاقد المياه وإمدادها في السعودية — رصد من المجمعات المنشورة

## الخلاصة

**النتيجة الرئيسية:** تضع الأرقام المنشورة المياه غير المُدرّة للدخل لدى شركة المياه الوطنية عند 35% في فبراير 2026 مقابل مستهدف 27% للشركة، والفاقد الوطني عند 36% في 2024 مقابل مستهدف برنامجي 15% — أي نحو ثلث المياه الموزعة لا يُفوتر، في نظام شكّلت فيه المياه المحلاة 50% من المياه الموزعة في 2023.

المشكلة: تُحلّي السعودية مياهاً مكلفة ثم لا تُفوتر نحو ثلث ما توزعه. القرار: بناء إمداد جديد أم استرداد المياه المنتجة أصلاً؟

القرار: رتّب الأولويات حسب الفجوة المنشورة لا بؤر ساخنة مخترعة: أغلق فجوة المياه غير المُدرّة للدخل من 35% إلى 27% أولاً حيث تُظهر بيانات المناطق المقاسة لدى الشركة الفاقد المادي مقابل الظاهري.

| KPI | Value | Note |
|---|---|---|
| NWC non-revenue water, Feb 2026 | **35%** | Roughly 1 in 3 m³ distributed is not billed |
| Gap to the 27% NWC target (2030) | **8 pp** | A 22.9% relative reduction in NRW |
| National losses 2024 vs programme target | **36% → 15%** | 21 pp gap; 58.3% relative reduction needed |
| Desalinated share of distributed water, 2023 | **50%** | Up from 44% in 2022; reuse is 26.3% |

**لوحة المتابعة:** [https://gita2023.github.io/Data-Analysis-Projects/projects/08-water-nrw-hotspots/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/08-water-nrw-hotspots/dashboard/) · **مذكرة القرار:** [DECISION_MEMO.md](DECISION_MEMO.md)

![الشكل الرئيسي](reports/figures/figure_1_non_revenue_water.svg)

## ما وجده التحليل

- ثلاثة تقديرات منشورة للفاقد تتقارب: 36% و33% و35% (المتوسط 34.7%، الانحراف 1.5 نقطة) رغم اختلاف التعريفات — لا رقم منشور يضع الفاقد دون الثلث.
- فجوة شركة المياه الوطنية 8 نقاط مئوية (خفض نسبي 22.9%)، والفجوة الوطنية 21 نقطة (58.3%). لكل 100 م³ موزعة، إغلاق فجوة الشركة يُفوتر 8 م³ إضافية دون إنتاج جديد.
- حصة المياه المحلاة من المياه الموزعة ارتفعت من 44% إلى 50% (n=2، اتجاه فقط دون ادعاء دلالة)، والمياه الجوفية غير المتجددة 62.0% من إمداد 2023.

## كيف تم التحليل

1. **المشكلة** — بناء إمداد أم استرداد فاقد؟ صياغة حول الفجوة بين الفاقد المنشور وأهدافه لكل 100 متر مكعب.
2. **البيانات** — 27 مجمعاً منشوراً: فاقد المياه وأهدافه ومزيج الإمداد والتغطية وإعادة الاستخدام وتقديرات استرداد التعرفة. كلها ثانوية وموسومة لكل صف.
3. **التنظيف** — فصل التعريفات والمقامات، وعدم دمج الأهداف في مسار واحد.
4. **التحليل الاستكشافي** — تقارب تقديرات الفاقد، وفجوات الحالي مقابل الهدف، وحصص مزيج إمداد 2023 وتركيزه.
5. **الإحصاء** — انتشار وصفي، وميل نقطتين OLS مع حارس صريح، وحارس اتجاه وارتباط، وMann-Whitney للحالي مقابل الهدف، وBootstrap، وتفكيك فجوة وحصص إمداد مع HHI.
6. **النمذجة والتقييم** — لا نموذج بؤر ساخنة من مجمعات وطنية: التقييم هو الفجوة للهدف ومنطق تكلفة المتر المسترد.
7. **لوحة المتابعة** — نتيجة رئيسية وبطاقات مؤشرات ورسم مجمع للحالي مقابل الهدف وجدول إحصاء بالحراس.
8. **التوصية** — استرداد الفاقد كإمداد، وتسلسل على مستوى المناطق المقاسة، ومراحل بالنقاط سنوياً.

## الإحصاء في لغة بسيطة

الجدول التالي بالأرقام نفسها في `reports/results.json` تحت `statistics`،
وأسماء الاختبارات بالإنجليزية كما هي مصطلحات تقنية.

| Test | Statistic | p-value | Effect size | Plain interpretation |
|---|---|---|---|---|
| Descriptive consistency — three loss estimates (n=3) | mean 34.7%, SD 1.5 pp, CV 0.04, range 33–36% | — | all ≥ 33% | Different definitions, same conclusion: at least a third of distributed water is not billed. |
| Mann-Whitney — current estimates vs targets (n=3 vs 3) | U=9, medians 35% vs 15% | 0.100 | rank-biserial 1.0 (maximal) | Complete separation between current estimates and targets; targets are goals, so the pp gaps — not p — drive the decision. |
| OLS trend — desalinated share 2022→2023 (n=2) | slope +6 pp/year (44% to 50%) | — (guarded) | +6 pp in one year | Two points give direction only; CI, p and R² are not estimable and are reported as null. |
| Spearman / Mann-Kendall — desalinated share (n=2) | rho=1, tau=1 | — (guarded) | direction: up | Rank direction at n=2; no significance claimed. Correlation across incompatible single-point rows is likewise not computed. |
| Bootstrap 95% CI — mean loss estimate (n=3, seed 42) | mean 34.7%, CI [33.0, 36.0] | — | mean 34.7% | Agreement among published estimates, not measurement error in any specific network. |
| Decomposition — gap to target and supply concentration | NWC gap 8 pp (22.9% relative); national gap 21 pp; supply HHI 0.46 | — | 8 m³ more billed per 100 m³ at NWC target | Recovered NRW is desalinated/groundwater already produced — compare its cost per m³ with new supply. |

### الإحصاء الوصفي

| Series | n | Mean | Median | SD | IQR | CV | Range | Unit |
|---|---:|---:|---:|---:|---:|---:|---|---|
| Published loss estimates (definitions differ) | 3 | 34.67 | 35.00 | 1.53 | 1.50 | 0.04 | 33.00 to 36.00 | percent |
| Published loss targets (different owners/years) | 3 | 19.00 | 15.00 | 6.93 | 6.00 | 0.36 | 15.00 to 27.00 | percent |
| Desalinated share of distributed water | 2 | 47.00 | 47.00 | 4.24 | 3.00 | 0.09 | 44.00 to 50.00 | percent |
| 2023 natural-resource supply by source | 4 | 4,373.25 | 3,304.50 | 4,600.80 | 3,424.25 | 1.05 | 35.00 to 10,849.00 | million_m3 |

## التوصيات

1. موّل خفض الفاقد كإمداد: قارن تكلفة المتر المسترد بتكلفة التحلية والنقل.
2. افصل الفاقد المادي عن الظاهري ببيانات المناطق المقاسة قبل ترتيب البؤر الساخنة.
3. ضع مراحل مرحلية لفجوة الـ8 نقاط واعرض الحصة المفوترة بجانب نسبة الفاقد.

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

البيانات حقيقية بالكامل (fully real): مجمعات سعودية عامة منشورة فقط، ولا توجد طبقة محاكاة (no simulated layer). عدد الصفوف الموثقة 27 صفاً (0 أولية، 27 ثانوية، 0 من الصحافة فقط)، ولكل صف رابط مصدره في `data/published_aggregates.csv`.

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
