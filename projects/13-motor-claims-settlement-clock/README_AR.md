# تأمين المركبات في السعودية: المطالبات تجاوزت الأقساط والنسبة المجمعة فوق نقطة التعادل

## المشكلة والقرار

**المشكلة والقرار.** لا تُظهر البيانات العامة مدة تسوية مطالبات المركبات فعلياً؛ تُظهر حجم الضغط المالي وعبء الشكاوى وقواعد المهل. ارتفعت النسبة المجمعة الصافية من 87.2% (2024) إلى **107.3%** (2025) وبقيت **102.5%** في الربع الأول 2026. القرار: التحقيق ببيانات المطالبات الداخلية (تكرار/شدة، طوابع زمنية لكل مرحلة، أسباب الشكاوى) قبل أي ادعاء تشغيلي.

![الشكل الرئيسي](reports/figures/combined_ratio.svg)

## النتائج

- نمت قيمة المطالبات المنشورة بنحو 22.2% مقابل نمو الأقساط 12.2% والمركبات المؤمّنة 6.8% (2025).
- لكل مركبة مؤمّنة: المطالبات +14.5% مقابل الأقساط +5.0% (مشتق من أرقام منشورة مقربة).
- كثافة شكاوى المركبات 12.4 لكل 10,000 مؤمّن نشط، الأعلى بين الفروع، و76% من الشكاوى متعلقة بالمطالبات.
- مهل التسوية قواعد لملف مكتمل (5/15/45 يوم عمل حسب النوع)، وليست مدداً مقاسة؛ لا يُقتبس أي زمن تسوية سوقي.

## كيف أُجري التحليل

سبع مراحل: تأطير القرار، تدقيق كل صف (رابط مصدر وعلم أساسي/ثانوي وعلم صحفي فقط)، التحقق والمطابقة، الوصف قبل النمذجة، الاتجاه والارتباط، اختبار المجموعات وBootstrap، ثم القرار وحدود الاستنتاج أخيراً. التفاصيل في [README الإنجليزي](README.md) و[reports/results.json](reports/results.json).

## الإحصاءات

الاتجاه عبر 3 فترات غير مؤسس إحصائياً (فترة ثقة OLS واسعة تشمل الصفر، p = 0.480، R² = 0.53)، وارتباط الأقساط بالمطالبات عند n=2 يساوي +1 ميكانيكياً وفترة Fisher غير معرّفة. ارتفعت النسب الثلاث المنشورة كلها في 2025 (Wilcoxon p = 0.250، Cohen dz = 1.93). Bootstrap ببذرة 42 لمتوسط النسبة المجمعة: 99.0% بفترة [87.20, 107.30].

## التوصيات

1. فصل التكرار عن الشدة ببيانات داخلية. 2. قياس كل مرحلة مقابل مهل الملف المكتمل. 3. ربط أسباب الشكاوى بالمرحلة المسببة.

## حدود الاستنتاج

بيانات حقيقية منشورة بالكامل، **لا توجد أي طبقة بيانات محاكاة**. كل صف يحمل رابط مصدر واحداً وعلم مصدر أساسي/ثانوي وعلم نشر صحفي فقط؛ والأرقام المشتقة حساب على قيم منشورة وموسومة بذلك.

## المصادر

- Insurance Authority, The Saudi Insurance Market Report 2025 — https://www.ia.gov.sa/SectorReports/The%20Saudi%20Insurance%20Market%20Report%202025.pdf (primary, 30 rows)
- Insurance Authority, Saudi Arabia Insurance Market Pulse Q1 2026 — https://www.ia.gov.sa/SectorReports/Quarterly%20Insurance%20Sector%20Report%20for%201st%20Quarter%202026.pdf (primary, 7 rows)
- SAMA announcement on procedures for settlement of compulsory motor insurance claims for individuals — https://www.sama.gov.sa/en-us/mediacenter/news/pages/news01122016.aspx (primary, 2 rows)
- Unified Compulsory Motor Insurance Policy Article 7 via legal summary — https://hindlaws.com/en/blog/saudi-insurance-claim-file-denial-notice-deadlines.html (secondary, 3 rows)
- Atlas Magazine reporting Najm Insurance Services CEO statement — https://www.atlas-mag.net/en/articles/traffic-accidents-surge-saudi-roads-2025 (secondary, press-only, 3 rows)

لا بيانات مطالبات فردية أو أزمنة مراحل منشورة؛ سنتان وربع واحد لا يحددان سبباً ولا توقعاً؛ قيم المطالبات من رسم بياني ومقربة؛ الصفوف الثانوية والصحفية تحتاج تحققاً من المصدر الأساسي قبل الاستخدام التشغيلي.
