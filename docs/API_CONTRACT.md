# تعريف الـ API بتاع المشروع — DiagnoTech Model 2

ده التعريف الرسمي للـ API. أي حد هيغيّر في الـ API أو يربطه بحاجة تانية
(باك إند، شات بوت، صفحات جديدة) يمشي على التعريف ده، أو يغيّره هو والفرونت مع بعض في نفس الوقت.

## العنوان
الـ API شغال على Microsoft Azure من نفس لينك المشروع:
`https://diagnotech-model-2.azurewebsites.net`
(لو اسم الـ Web App اتغير وقت الإنشاء، بدّل اللينك ده باللينك الفعلي.)
الصفحة اللي Azure بيقدمها بتكلم الـ API من نفس العنوان تلقائيًا (`API_BASE` فاضي).
لو هتربط صفحة خارجية، خزّن عنوان Azure في متغير واحد `API_BASE` في أول ملف الـ HTML.

## Endpoints

### GET /health
الحالة: هل السيرفر والموديل شغالين؟
```json
{ "status": "ok", "model_loaded": true, "device": "cpu", "num_findings": 14, "error": null }
```

### GET /labels
أسماء الـ 14 مرض اللي الموديل بيتنبأ بيها.
لو الموديل مش محمل: خطأ 503.

### POST /predict
التنبؤ من صورة أشعة.
- الطلب: `multipart/form-data`، الحقل اسمه `file`
- الصور المقبولة: PNG / JPEG / BMP / TIFF — أقصى حجم 15MB
- اختيار `include_scores=true` بيضيف الدرجات الرقمية في الرد

الرد:
```json
{
  "success": true,
  "filename": "x.png",
  "detected_findings": [
    { "finding": "Hernia", "display_name": "Hernia", "detected": true,
      "explanation_en": "Abdominal content protruding into the chest, often hiatal.",
      "explanation_ar": "بروز محتوى بطني إلى تجويف الصدر، غالبا فتق حجابي." }
  ],
  "top_findings": [ "أعلى 3 نتائج" ],
  "all_findings": [ "الـ 14 مرض كلهم بنفس الشكل" ],
  "message_en": "...", "message_ar": "...",
  "guidance_en": "...", "guidance_ar": "...",
  "disclaimer": "...", "disclaimer_ar": "..."
}
```

الأخطاء:
- 415 نوع ملف غير مقبول
- 400 ملف فاضي أو صورة غير صالحة
- 413 الحجم أكبر من 15MB
- 503 الموديل غير محمل
- 500 خطأ داخلي

## قواعد التغيير
- شكل الرد ده عقد بين الـ API والفرونت. تغيير أي اسم حقل لازم يقابله تعديل في الفرونت.
- إضافة endpoints جديدة (زي /auth/login و/auth/register) مسموحة ومش بتكسر أي حاجة.
- حذف أو استبدال الـ HTML كله مسموح: أي واجهة جديدة تكلم نفس الـ endpoints هتشتغل.
- حذف أو استبدال الـ API مسموح بشرط إن البديل ينفذ نفس التعريف ده.
- CORS مفتوح (`allow_origins=["*"]`) أثناء التطوير.

## النشر والتجربة
المشروع بيتنشر على Azure App Service من ريبو GitHub مباشرة — أي تعديل يترفع
على GitHub بيتنشر تلقائيًا. خطوات النشر في `docs/cloud_deploy_ar.md`.
التوثيق التفاعلي على اللينك الحي: `https://diagnotech-model-2.azurewebsites.net/docs`
وفحص الحالة: `https://diagnotech-model-2.azurewebsites.net/health`
