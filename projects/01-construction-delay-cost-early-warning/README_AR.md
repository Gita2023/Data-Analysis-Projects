# الإنذار المبكر لتأخير المشاريع الإنشائية وتجاوز التكلفة

[English README](README.md) · [لوحة المعلومات](https://gita2023.github.io/Data-Analysis-Projects/projects/01-construction-delay-cost-early-warning/dashboard/)

## الملخص

في البيانات المحاكاة أنهى 65% من المشاريع أعمالها متأخرة وتجاوز 56.9% منها الميزانية. كان التقدم عند منتصف المشروع أقوى إشارة إنذار مبكر. التوصية: مراجعة المشاريع عند المنتصف بناءً على التقدم وأوامر التغيير وتأخير المواد، لا انتظار تقارير نهاية الشهر. البيانات محاكاة وليست بيانات شركة حقيقية.

## حدود الاستنتاج

The AUC 0.97 early-warning score is an upper bound: midpoint progress in the generator is partly derived from final delay, so a real deployment must re-estimate it on completed-project history. Driver rankings are more robust than the headline AUC.

> ملاحظة منهجية: الأرقام التفصيلية والرسوم والبيانات موجودة في [README الإنجليزي](README.md) و[تقارير النتائج](reports/results.json). أي طبقة بيانات محاكاة موسومة بوضوح ولا تمثل شركة حقيقية.
