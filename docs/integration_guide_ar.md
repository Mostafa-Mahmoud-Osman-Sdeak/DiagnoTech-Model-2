# دليل ربط المشروع للفريق — DiagnoTech Model 2

الدليل ده معمول عشان أي حد في الفريق يقدر يخش يعدل ويربط أجزاء المشروع ببعضها
(صفحات جديدة زي Login وRegister، أو ربط الفرونت بالباك إند والشات بوت)
من غير ما يبوظ شغل غيره.

## خريطة المشروع

```
DiagnoTech_Model_2/
  checkpoints/        الموديل المدرب (best_model.pth) — محدش يعدل فيه
  config/             إعدادات الموديل والـ thresholds وأسماء الأمراض (JSON)
  deployment/         كود البايثون والـ AI
    inference.py      كود التنبؤ (تحميل الموديل + تجهيز الصورة + النتيجة)
    api.py            الـ API (FastAPI) — نقطة الربط الوحيدة مع الفرونت
    app.py            واجهة Streamlit للتجربة السريعة
    requirements.txt  المكتبات المطلوبة
  frontend/           الواجهة (HTML/CSS/JS بس — من غير بايثون)
  results/            نتائج التقييم والرسومات وGrad-CAM
  summary/            ملخص النتائج النهائي
```

القاعدة الأساسية: الفرونت ما يعرفش حاجة عن البايثون، والبايثون ما يعرفش حاجة عن الشكل.
الربط كله بيحصل عن طريق الـ API.

## الـ API — نقطة الربط

الـ API شغال على Microsoft Azure: `https://diagnotech-model-2.azurewebsites.net`
(لو اسم الـ Web App اتغير وقت الإنشاء، بدّل اللينك ده باللينك الفعلي.)
الصفحة اللي Azure بيقدمها بتكلم الـ API من نفس العنوان تلقائيًا.
لو هتربط صفحة خارجية، خزّن عنوان Azure في متغير واحد اسمه `API_BASE` في أول ملف الـ HTML،
ولو العنوان اتغير بعدين، غيّر قيمة `API_BASE` بس وكل حاجة هتشتغل.

### GET /health
بيرجع حالة السيرفر والموديل:
```json
{ "status": "ok", "model_loaded": true, "device": "cpu", "num_findings": 14 }
```
الفرونت بيستخدمه عشان يوري علامة "السيرفر شغال / مش شغال".

### GET /labels
بيرجع أسماء الـ 14 مرض. لو الموديل مش محمل بيرجع خطأ 503.

### POST /predict
بيبعت صورة أشعة ويرجع النتيجة:
- نوع الطلب: `multipart/form-data`
- اسم الحقل: `file`
- أنواع الصور المقبولة: PNG / JPEG / BMP / TIFF
- أقصى حجم: 15MB
- اختيار `include_scores=true` بيظهر الدرجات الرقمية (الواجهة الحالية مش بتستخدمه)

شكل الرد (مثال حقيقي من المشروع):
```json
{
  "success": true,
  "filename": "x.png",
  "detected_findings": [
    { "finding": "Hernia", "detected": true,
      "explanation_ar": "بروز محتوى بطني إلى تجويف الصدر، غالبا فتق حجابي." },
    { "finding": "Nodule", "detected": true,
      "explanation_ar": "عتامة صغيرة مستديرة حتى 3 سم." }
  ],
  "top_findings": [ "..." ],
  "all_findings": [ "... الـ 14 مرض كلهم ..." ],
  "message_ar": "...",
  "guidance_ar": "...",
  "disclaimer_ar": "..."
}
```

أخطاء ممكن ترجع:
- 415: نوع الملف مش صورة مقبولة
- 400: الملف فاضي أو الصورة مش صالحة
- 413: الملف أكبر من 15MB
- 503: الموديل مش محمل
- 500: خطأ داخلي

### مثال ربط من الفرونت (JavaScript)
```js
const API_BASE = "https://diagnotech-model-2.azurewebsites.net";

const form = new FormData();
form.append("file", imageFile);

const res = await fetch(`${API_BASE}/predict`, {
  method: "POST",
  body: form,
});
const data = await res.json();
// data.detected_findings فيها الأمراض المكتشفة
```

## إزاي تضيف صفحة جديدة وتربطها (Login / Register مثال)

الـ API الحالي مفيهوش تسجيل دخول. اللي هيعمل الباك إند يضيف endpoints جديدة
في ملف `deployment/api.py` بنفس النمط، والفرونت يكلمها بنفس `API_BASE`.

1. في الباك إند (api.py) ضيف endpoint جديد، مثال:
```python
@app.post("/auth/register")
def register(payload: RegisterIn):
    # احفظ المستخدم في قاعدة البيانات
    return {"success": True}
```

2. في الفرونت اعمل صفحة HTML جديدة (register.html) بنفس شكل الصفحات،
   وابعت البيانات بـ fetch لنفس العنوان:
```js
const res = await fetch(`${API_BASE}/auth/register`, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ name, email, password }),
});
```

3. اربط الصفحات ببعضها بروابط عادية (`<a href="register.html">`)،
   وخلي صفحة التحليل هي اللي بتكلم `/predict` زي ما هي.

كده أي صفحة جديدة بتتضاف من غير ما حد يلمس كود الموديل أو صفحة التحليل.

## قواعد التعديل عشان الشغل ما يبوظش

- تعديل الشكل والألوان والنصوص: من منطقة **UI/UX EDIT ZONE** في أول ملف الـ HTML بس.
  متغيرات الألوان والخطوط في بلوك CSS واحد، وكل النصوص في كائن `TEXT`.
- تعديل الـ API: من `deployment/api.py` بس، وحافظ على شكل الرد الحالي
  (نفس أسماء الحقول) عشان الفرونت ما يتكسرش. لو لازم تغيّر شكل الرد، عدّل الفرونت معاه في نفس الوقت.
- كود الموديل (`inference.py` و`checkpoints` و`config`) مش محتاج تعديل للربط.
- الـ API مفتوح CORS لأي مصدر (`allow_origins=["*"]`) عشان الفرونت يقدر يكلمه من أي مكان أثناء التطوير.

## النشر والتجربة على Azure

المشروع شغال على Microsoft Azure وبيتنشر من ريبو GitHub ده مباشرة:
أي تعديل يترفع على GitHub (فرونت أو API أو إعدادات) بيتنشر على Azure تلقائيًا،
من غير ما حد يشغّل أي حاجة على جهازه.

- لينك المشروع: `https://diagnotech-model-2.azurewebsites.net`
- فحص الحالة: افتح `/health` على نفس اللينك — لازم يرجع `"model_loaded": true`.
- توثيق الـ API تفاعليًا: افتح `/docs` على نفس اللينك وجرب `/predict` بصورة أشعة.
- خطوات إعداد النشر أول مرة (ربط Azure بالريبو وأمر بدء التشغيل) في `docs/cloud_deploy_ar.md`.

قاعدة الشغل للفريق: عدّل في مكانك في الريبو وارفع على GitHub، والنشر بيحصل لوحده.
