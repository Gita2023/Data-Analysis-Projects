# التنبؤ بطلب التجزئة في رمضان

[English README](README.md) · [لوحة المعلومات](https://gita2023.github.io/Data-Analysis-Projects/projects/03-ramadan-retail-demand-forecasting/dashboard/)

## الملخص

بلغت زيادة الطلب في رمضان +84.6% للتمور والأغذية الرمضانية، وخفض النموذج المراعي للتقويم الهجري خطأ التنبؤ إلى 13.5% مقابل نحو 29–33% للطرق الأساسية. التوصية: الطلب حسب مرحلة رمضان لكل فئة لا حسب الشهر الميلادي. البيانات محاكاة.

## حدود الاستنتاج

Uplift percentages are generator assumptions; the transferable result is that Hijri-aware features beat Gregorian seasonality on held-out data. Refit on real POS history before ordering.

> ملاحظة منهجية: الأرقام التفصيلية والرسوم والبيانات موجودة في [README الإنجليزي](README.md) و[تقارير النتائج](reports/results.json). أي طبقة بيانات محاكاة موسومة بوضوح ولا تمثل شركة حقيقية.
