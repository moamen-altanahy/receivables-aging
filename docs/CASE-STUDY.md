# Case study: Receivables Aging, a workbench over 54,011 real orders

**Live.** https://receivables-aging.vercel.app · **Status.** https://receivables-aging.vercel.app/status ·
**API docs.** https://receivables-aging.vercel.app/docs · **Code.** https://github.com/moamen-altanahy/receivables-aging

Numbers below are from `status.json`, written by CI run 50384591390 (18 December 2026); the live status
page shows the latest run.

## The problem

A small business knows it is owed money and does not know which invoice to chase first. A spreadsheet of
invoices sorted by date answers the wrong question: the oldest invoice is not always the one that costs
most to leave alone. What is needed is an aging of the book against payment terms, and an order that puts
the expensive and the old together.

## What was built

An aging workbench over 54,011 orders from the Olist marketplace dataset (2018, R$ 8,646,231.37 in total).
Choose payment terms (15/30/45/60 days) and an as-of date; the book is re-aged, bucketed into current,
1-30, 31-60, 61-90 and 90+ days, and ranked by amount × days overdue. Each invoice can carry follow-ups —
call, reminder, hold, collected, write-off — with a note, saved against the order and listed in their own
tab. At 2018-10-18 the register holds 1,233 open orders worth R$ 193,118.83, 889 of them more than 90 days
old.

## How it is put together

FastAPI on Vercel, Postgres (Neon) in production and SQLite in tests from one set of statements, the aging
rules in a module with no HTTP and no database, server-rendered Arabic RTL pages, and one middleware layer
for the request id, security headers, the error shape and the write budget. Detail in
`docs/ARCHITECTURE.md`; the reasoning in `docs/DECISIONS.md`.

## The hard parts, and what was done about them

**A dataset with no due dates.** Olist records when an order was placed and when it was delivered, not
when it was due or when it was paid. The model therefore ages from the purchase date against terms the
user picks, and treats delivery as settlement. That is a stated assumption on the page rather than a
number invented to look realistic.

**Ranking that keeps both kinds of bad news visible.** Sorting by amount hides a small line that overspent
its terms; sorting by days hides the large invoice a day late. `priority = amount × days overdue` puts
both near the top and can be recomputed by hand, which a weighted score could not.

**Re-aging the whole book on every read.** Terms and the as-of date are inputs, so buckets are computed
per request over 54,011 orders rather than stored. The measured p95 for the heaviest endpoint is 130.3 ms
over 300 requests in the CI load test, and that number is on the status page.

**Follow-ups as a record, not a note field.** Each attempt is its own row with an action and an audit row
carrying the actor and the request id, so "who chased this and what happened" survives a handover.

## Numbers, measured

| Measure | Number | Where it came from |
| --- | --- | --- |
| Tests | 40 (22 unit, 18 end-to-end), 0 failed | pytest results and the e2e log, run 50384591390 |
| Coverage | 74.3% statements, branches, functions and lines | the coverage summary of that run |
| Response time | p95 130.3 ms over 300 requests at concurrency 15, 0 errors | the load test in that run |
| Backup | dump 6,586,995 bytes, 4 tables compared, 4 matched | the restore drill in that run |
| Data loaded | 54,011 orders, R$ 8,646,231.37 | `data/SOURCE.md` and the seed |

## What is deliberately not there

No customer credit scoring and no predictive model: the priority is arithmetic a collector can check. No
stored buckets, because terms and the as-of date are inputs. No staging deployment with its own database,
and no managed backups on the free tier: the drill plus a `pg_dump` is the story.

---

# دراسة حالة: أعمار الفواتير — منصة على 54,011 طلب حقيقي

**النسخة الشغالة.** https://receivables-aging.vercel.app · **صفحة الحالة.** https://receivables-aging.vercel.app/status ·
**توثيق الـAPI.** https://receivables-aging.vercel.app/docs · **الكود.** https://github.com/moamen-altanahy/receivables-aging

الأرقام تحت من `status.json` اللي كتبه التشغيل 50384591390 (18 ديسمبر 2026)، وصفحة الحالة بتعرض آخر تشغيل.

## المشكلة

صاحب بيزنس صغير عارف إن ليه فلوس عند الناس ومش عارف يطارد أنهي فاتورة الأول. شيت إكسيل مرتب بالتاريخ بيجاوب
سؤال غلط: أقدم فاتورة مش دايمًا أغلى واحدة تسيبها. المطلوب ترتيب الدفتر على أعمار الفواتير حسب شروط سداد،
وترتيب بيحط الغالي والقديم مع بعض.

## إيه اللي اتبنى

منصة أعمار فواتير على 54,011 طلب من داتاسيت Olist (سنة 2018، بإجمالي R$ 8,646,231.37). تختار شروط السداد
(15/30/45/60 يوم) وتاريخ التقييم، فالدفتر بيتعمّر من جديد ويتقسم: جاري، 1-30، 31-60، 61-90، وأكتر من 90 يوم،
وبيترتب حسب المبلغ × أيام التأخير. وكل فاتورة تقدر تحمل متابعة — مكالمة، تذكير، تعليق، تحصيل، شطب — مع ملاحظة،
محفوظة على الطلب ومعروضة في تاب لوحدها. في 2018-10-18 الدفتر فيه 1,233 طلب مفتوح بقيمة R$ 193,118.83،
منهم 889 أكتر من 90 يوم.

## إزاي مبني

FastAPI على Vercel، وPostgres (Neon) في الإنتاج وSQLite في الاختبارات من نفس الجمل، وقواعد الأعمار في موديول
مفيهوش HTTP ولا داتابيز، وصفحات عربي RTL من السيرفر، وطبقة middleware واحدة للـrequest id وهيدرز الأمان
وشكل الخطأ وحد الكتابة. التفاصيل في `docs/ARCHITECTURE.md` والقرارات في `docs/DECISIONS.md`.

## أصعب الحاجات، وإيه اللي اتعمل فيها

**داتاسيت مفيهوش تواريخ استحقاق.** Olist بيسجل تاريخ الطلب وتاريخ التسليم، مش تاريخ الاستحقاق ولا تاريخ الدفع.
فالموديل بيعمّر من تاريخ الشراء على شروط المستخدم، وبيعتبار التسليم هو التسوية. وده افتراض مكتوب على الصفحة
مش رقم مخترع يبان واقعي.

**ترتيب بيخلي نوعي المشاكل ظاهرين.** الترتيب بالمبلغ بيخفي سطر صغير عدّى شروطه، والترتيب بالأيام بيخفي فاتورة
كبيرة متأخرة يوم. `الأولوية = المبلغ × أيام التأخير` بتحط الاتنين فوق ويمكن حسابها بالإيد، وده حاجة سكور
مرجّح مش هيقدر يعملها.

**إعادة تعمير الدفتر مع كل قراءة.** الشروط وتاريخ التقييم مدخلات، فالأقسام بتتحسب لكل طلب على 54,011 طلب مش
متخزنة. p95 لأتقل endpoint 130.3 مللي ثانية على 300 طلب في اختبار الضغط بتاع الـCI، والرقم ده على صفحة الحالة.

**المتابعات سجل مش خانة ملاحظات.** كل محاولة سطر لوحده بنوع إجراء وسطر تدقيق فيه الفاعل وrequest id، فسؤال
"مين طارد الفاتورة دي وإيه اللي حصل" بيفضل موجود بعد تسليم الشغل لحد تاني.

## الأرقام، مقاسة

| المقياس | الرقم | مصدره |
| --- | --- | --- |
| الاختبارات | 40 (22 unit و18 end-to-end)، صفر فاشل | نتائج pytest وسجل الـe2e، تشغيل 50384591390 |
| التغطية | 74.3% في statements وbranches وfunctions وlines | ملخص التغطية لنفس التشغيل |
| زمن الاستجابة | p95 = 130.3 مللي ثانية على 300 طلب بتزامن 15، صفر أخطاء | اختبار الضغط في نفس التشغيل |
| النسخ الاحتياطي | dump بحجم 6,586,995 بايت، 4 جداول اتقارنت و4 اتطابقوا | اختبار الاستعادة في نفس التشغيل |
| البيانات المحمّلة | 54,011 طلب، R$ 8,646,231.37 | `data/SOURCE.md` والـseed |

## اللي مش موجود بالقصد

مفيش سكور ائتماني ولا موديل تنبؤي: الأولوية حساب تقدر تحققه بإيدك. مفيش أقسام مخزنة، لأن الشروط وتاريخ
التقييم مدخلات. مفيش بيئة staging بقاعدة بيانات خاصة، ولا نسخ احتياطي مُدار على الاستضافة المجانية: الاختبار
مع `pg_dump` هو الحكاية.
