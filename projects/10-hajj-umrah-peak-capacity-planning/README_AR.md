# تخطيط الطاقة الاستيعابية لذروة الحج والعمرة

[English README](README.md) · [لوحة المعلومات](https://gita2023.github.io/Data-Analysis-Projects/projects/10-hajj-umrah-peak-capacity-planning/dashboard/)

## الملخص

بلغ الطلب المحاكى في ذروة الحج 12,182 ضيفاً يومياً مقابل 4,204 في الأيام العادية، وكانت مناوبة تسجيل الوصول الليلية هي عنق الزجاجة (يلزم 34 مكتباً عند الواحدة فجراً مقابل 18 مجدولة). التوصية: تعزيز مناوبة الليل أو نقل 40% من الضيوف إلى التسجيل الرقمي المسبق. العمليات محاكاة والمجاميع منشورة.

## حدود الاستنتاج

Capacity arithmetic (Erlang-C) is exact given arrival assumptions; arrival profiles are simulated for a fictional cluster. No pilgrim profiling or nationality modelling is used.

> ملاحظة منهجية: الأرقام التفصيلية والرسوم والبيانات موجودة في [README الإنجليزي](README.md) و[تقارير النتائج](reports/results.json). أي طبقة بيانات محاكاة موسومة بوضوح ولا تمثل شركة حقيقية.
