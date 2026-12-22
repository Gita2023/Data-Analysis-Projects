# ذروة الشبكة السعودية وأسطول المحولات وحرارة الصيف

## المشكلة والقرار

**المشكلة والقرار.** يُحسم الحمل الزائد عند كل محول على حدة، بينما تُظهر البيانات العامة حجم النظام والأسطول والطقس فقط. بلغت الذروة 74.8 GW في 2024 (أساسي) و77.1 GW في 2025 (صحفي فقط)، ونما الأسطول نحو 8% إلى 697,068 محولاً. القرار: استخدام المشروع لفرز التعرض للحرارة وسياق السعة فقط؛ قرارات الأصول تحتاج بيانات تحميل المشغّل.

![الشكل الرئيسي](reports/figures/extreme_heat_days.svg)

## النتائج

- أيام ≥45°C في 2023–2025: الرياض 92، الدمام 18، جدة 11 (NASA POWER).
- وسيط حرارة الصيف اليومية القصوى: الرياض 43.9°C، الدمام 42.2°C، جدة 41.8°C.
- نمو السعة من عدد الوحدات لا حجمها (545 إلى 543 kVA مشتق).
- القطاع السكني 47.4% من استهلاك 2024.

## كيف أُجري التحليل

سبع مراحل: تأطير القرار، تدقيق كل صف (رابط مصدر وعلم أساسي/ثانوي وعلم صحفي فقط)، التحقق والمطابقة، الوصف قبل النمذجة، الاتجاه والارتباط، اختبار المجموعات وBootstrap، ثم القرار وحدود الاستنتاج أخيراً. التفاصيل في [README الإنجليزي](README.md) و[reports/results.json](reports/results.json).

## الإحصاءات

لا اتجاه مكتشف في شذوذ حرارة الرياض الشهري عبر 36 شهراً (OLS ‎-0.002°C/شهر، p = 0.918). ارتباط الحرارة بالرطوبة شهرياً r = -0.92 بفترة Fisher [-0.96, -0.84]. اختلاف المدن صيفاً Kruskal–Wallis ‏H = 200.1، ‏p < 0.001، epsilon² = 0.18. Bootstrap ببذرة 42 لمتوسط صيف الرياض الشهري: 43.62°C بفترة [42.83, 44.32].

## التوصيات

1. الفرز بالحرارة والحسم ببيانات التحميل. 2. التحقق من ادعاءات المراقبة الصحفية بمصدر أساسي. 3. التخطيط لصيف بدرجة الرياض.

## حدود الاستنتاج

بيانات حقيقية منشورة بالكامل، **لا توجد أي طبقة بيانات محاكاة**. كل صف يحمل رابط مصدر واحداً وعلم مصدر أساسي/ثانوي وعلم نشر صحفي فقط؛ والأرقام المشتقة حساب على قيم منشورة وموسومة بذلك.

## المصادر

- Saudi Electricity Company FY2024 earnings release, 6 Mar 2025 — https://www.se.com.sa/-/media/sec/Investors/Earning-Reports/earnings-release-updated-fy-2024.ashx (primary, 16 rows)
- GASTAT Electrical Energy Statistics 2024 — https://stats.gov.sa/documents/20117/2435281/Electrical+Energy+Statistics+2024+EN.pdf/fe9d3d6f-809b-cdb9-7559-3f2a21f4e415?t=1765087585713 (primary, 11 rows)
- GASTAT Household Energy Statistics 2024 — https://stats.gov.sa/documents/20117/2435281/Household_Energy_Statistics_2024_EN.pdf_fixed_9761053/e75adba8-4b9c-ed71-7683-6468baf2744b?t=1764136506880 (primary, 1 row)
- Saudi Energy FY2025 results via Saudi Press Agency reporting — https://saudiarabiatribune.com/saudi-energy-reports-highest-ever-operating-revenues-of-sar102-2-billion/ (secondary, press-only, 8 rows)
- Arab News reporting Saudi Energy VP Smart Grid, Saudi Smart Grid Conference 15 Dec 2026 — https://www.arabnews.pk/saudi-arabia/saudi-energy-taps-smart-meter-data-to-forecast-grid-overloads-3010046 (secondary, press-only, 6 rows)
- NASA POWER Daily API (MERRA2/SYN1DEG reanalysis), per-city API URLs on every row of `data/nasa_power_daily_real.csv` (3,288 rows)

لا بيانات تحميل على مستوى الوحدة؛ أرقام 2025 والعدادات الذكية صحفية فقط؛ NASA POWER إعادة تحليل شبكية لا قياس محطات؛ لا توقع واحد من سنتين أساسيتين وثلاثة فصول صيف.
