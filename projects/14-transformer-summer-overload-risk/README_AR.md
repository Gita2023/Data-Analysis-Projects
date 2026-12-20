# مخاطر تحميل المحولات الزائد في الصيف

[English README](README.md) · [لوحة المعلومات](https://gita2023.github.io/Data-Analysis-Projects/projects/14-transformer-summer-overload-risk/dashboard/)

## الملخص

ارتفعت نسبة الوحدات المحاكاة التي تعرضت لتحميل زائد مرة على الأقل في الصيف من 4.6% (2023) إلى 16.2% (2025)، وتسببت العشرية الأشد حرارة في 92% من التقادم الحراري. تنبيه: فائدة الفحص المستهدف في جدول السيناريوهات تعتمد على افتراض خفض مخاطر الفشل بنسبة 30%، وهو افتراض لا قياس. التوصية: ترتيب الوحدات قبل يونيو ورفع قدرة الوحدات المزمنة التحميل أولاً.

## حدود الاستنتاج

Read the scenario table carefully: targeted inspection 'avoids' 1.02 expected failures for SAR 325k only because the generator assumes inspection cuts failure risk by 30% — that effect is assumed, not measured. The combined programme (SAR 3.31M/year plus SAR 2.66M capex) avoids a similar 1.01 expected failures but also cuts overloaded units from 100 to 27, which inspection does not. Overload-reduction measures barely move expected failures in this generator because failures are driven mainly by age/inspection hazard, not loading alone. Treat inspection as a reliability lever whose value depends entirely on the assumed risk reduction, and capacity measures as the overload lever.

> ملاحظة منهجية: الأرقام التفصيلية والرسوم والبيانات موجودة في [README الإنجليزي](README.md) و[تقارير النتائج](reports/results.json). أي طبقة بيانات محاكاة موسومة بوضوح ولا تمثل شركة حقيقية.
