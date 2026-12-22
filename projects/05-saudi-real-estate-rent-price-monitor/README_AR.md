# المشروع 5 — أسعار العقار والإيجار في السعودية — رصد من المجمعات المنشورة

## الخلاصة

**النتيجة الرئيسية:** تأرجح مؤشر GASTAT لأسعار العقار من +4.3% سنوياً في الربع الأول 2025 إلى -0.7% في الربع الرابع 2025 ثم +1.2% في الربع الثالث 2026، بينما واصلت إيجارات السكن الفعلية في مؤشر أسعار المستهلك الارتفاع 3.3% سنوياً في نوفمبر 2026 — أسعار البيع والإيجار عالمان إحصائيان مختلفان.

المشكلة: يسمع المؤجّر أو المستأجر أو المقيّم رقماً واحداً عن «العقار» ويُسعّر عليه، بينما أسعار البيع والإيجارات المدفوعة وتركيبة العقود المسجلة تتحرك بشكل مختلف، ويوجد الآن تجميد لزيادات الإيجار في الرياض لخمس سنوات.

القرار: قبل التسعير أو التأجير أو التقييم، تحقق من وقوع العقار داخل النطاق العمراني للرياض، ومن وجود عقد Ejar سابق يحدد إيجاراً مرجعياً، واقرأ مؤشر الأسعار كاتجاه عام ثم اعتمد على مقارنات محلية موثقة.

| KPI | Value | Note |
|---|---|---|
| REPI general, Q3 2026 (YoY) | **+1.2%** | Back above zero after -1.6% in Q1 2026 |
| Peak-to-trough swing | **5.9 pp** | +4.3% (Q1 2025) to -1.6% (Q1 2026) |
| CPI actual housing rents, Nov 2026 | **+3.3%** | Rents paid still rising while sale prices swung |
| Ejar contracts that are residential | **82.3%** | Sep 2024; commercial is 17.6% |

**لوحة المتابعة:** [https://gita2023.github.io/Data-Analysis-Projects/projects/05-saudi-real-estate-rent-price-monitor/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/05-saudi-real-estate-rent-price-monitor/dashboard/) · **مذكرة القرار:** [DECISION_MEMO.md](DECISION_MEMO.md)

![الشكل الرئيسي](reports/figures/figure_1_repi_yoy_change.svg)

## ما وجده التحليل

- اتجاه مؤشر REPI العام عبر 8 أرباع ينخفض بنحو -0.57 نقطة مئوية كل ربع (فترة ثقة 95%: -1.19 إلى +0.04، p=0.062): تبريد في السوق مع عدم يقين، وآخر ربعين عادا للصعود.
- أسعار السكني تتحرك مع المؤشر العام بقوة (r=0.85، n=8)، بينما التجاري لا يرتبط به تقريباً (r≈0) وهو الأكثر تقلباً، فيجب تسعيره منفصلاً.
- الإيجارات الفعلية في مؤشر أسعار المستهلك ارتفعت 3.3% سنوياً في نوفمبر 2026، أي أعلى من التضخم العام بـ1.6 نقطة مئوية.

## كيف تم التحليل

1. **المشكلة** — فصل ثلاثة أسئلة: أسعار البيع، والإيجارات المدفوعة، وما يسمح به تجميد الرياض.
2. **البيانات** — 42 مجمعاً منشوراً: REPI ربع سنوي، ومكونات إيجارات CPI، وعقود Ejar وقاعدة التجميد.
3. **التنظيف** — محاذاة الأرباع، والإبقاء على قيم نشرة الربع نفسه، ووسم الأرباع المنقولة صحفياً.
4. **التحليل الاستكشافي** — مسارات القطاعات ربعاً بربع، والتأرجح من القمة إلى القاع، وتباعد السكني عن التجاري.
5. **الإحصاء** — انتشار وصفي، وانحدار OLS بفترة ثقة 95%، واتجاهات Spearman وMann-Kendall، وارتباط بفترة Fisher، ومقارنة Mann-Whitney، وBootstrap ببذرة ثابتة.
6. **النمذجة والتقييم** — تقييم نموذج الاتجاه بـR² وفترة ثقة الميل؛ لا توقع من 8 أرباع.
7. **لوحة المتابعة** — نتيجة رئيسية وبطاقات مؤشرات ورسم اتجاه بفترة ثقة وجدول إحصاء بلغة بسيطة.
8. **التوصية** — رقمان في كل تسعير، وفحص التجميد وEjar للرياض، وتسعير التجاري منفصلاً.

## الإحصاء في لغة بسيطة

الجدول التالي بالأرقام نفسها في `reports/results.json` تحت `statistics`،
وأسماء الاختبارات بالإنجليزية كما هي مصطلحات تقنية.

| Test | Statistic | p-value | Effect size | Plain interpretation |
|---|---|---|---|---|
| OLS trend — general REPI (n=8 quarters) | slope -0.57 pp/quarter, 95% CI [-1.19, 0.04], R²=0.47 | 0.062 | R²=0.47 | Cooling trend of about half a point per quarter; the CI just touches zero, so read it as direction with uncertainty, not a forecast. |
| Mann-Kendall + Spearman trend — general REPI (n=8) | tau=-0.61, rho=-0.75 | MK 0.046; Spearman 0.036 | tau=-0.61 | Rank tests confirm a fairly monotone fall before the 2026 rebound, without assuming a straight line. |
| Pearson + Spearman correlation — general vs residential (n=8) | r=0.85, Fisher 95% CI [0.35, 0.97]; rho=0.85 | 0.008 | r=0.85 (large) | Residential prices move with the headline index; the headline is mostly a residential story. |
| Correlation — general vs commercial (n=7 paired quarters) | r=-0.01; rho=-0.05 | 0.983 | r≈0 (none) | Commercial prices follow their own cycle — do not price commercial assets off the general index. |
| Mann-Whitney — residential vs commercial changes | U=21 (n=8 vs 7), medians 1.35% vs 3.40% | 0.463 | rank-biserial -0.25 | No level difference between segments over this window; they differ in volatility (SD 2.9 vs 5.5 pp), not average. |
| Bootstrap 95% CI — mean general REPI change (seed 42) | mean 1.57%, CI [0.24, 2.86] | — | mean 1.57% | The average quarter was still positive even as the trend fell — level and trend are different answers. |

### الإحصاء الوصفي

| Series | n | Mean | Median | SD | IQR | CV | Range | Unit |
|---|---:|---:|---:|---:|---:|---:|---|---|
| REPI general YoY change | 8 | 1.57 | 1.30 | 2.06 | 2.58 | 1.31 | -1.60 to 4.30 | percent |
| REPI residential YoY change | 8 | 0.85 | 1.35 | 2.94 | 3.95 | 3.46 | -3.60 to 5.10 | percent |
| REPI commercial YoY change | 7 | 2.60 | 3.40 | 5.46 | 7.25 | 2.10 | -3.20 to 11.70 | percent |

## التوصيات

1. اذكر رقمين دائماً: اتجاه أسعار البيع REPI وإيجارات CPI المدفوعة، ولا تستبدل أحدهما بالآخر.
2. لعقارات الرياض تحقق من أهلية التجميد والإيجار المرجعي في Ejar قبل التفاوض.
3. سعّر الأصول التجارية بمقارناتها الخاصة، وأعد تشغيل هذا الرصد كل ربع مع صدور نشرات جديدة.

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

البيانات حقيقية بالكامل (fully real): مجمعات سعودية عامة منشورة فقط، ولا توجد طبقة محاكاة (no simulated layer). عدد الصفوف الموثقة 42 صفاً (29 أولية، 13 ثانوية، 11 من الصحافة فقط)، ولكل صف رابط مصدره في `data/published_aggregates.csv`.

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
