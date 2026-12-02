# نشر DiagnoTech Model 2 على Microsoft Azure — من GitHub مباشرة

المشروع شغال على **Azure App Service** وبيتنشر من ريبو GitHub ده:
أي تعديل يترفع على GitHub (فرونت أو API أو إعدادات) بيتنشر على Azure تلقائيًا.
مفيش تشغيل على جهاز حد — اللينك بيفتح من أي جهاز.

## إعدادات الـ Web App

- **Resource group:** `diagnotech-rg`
- **Name:** `diagnotech-model-2` (لو الاسم متاخد، زوّد أرقام وبدّل اللينك في كل الملفات)
- **Publish:** Code
- **Runtime stack:** Python 3.11
- **Operating System:** Linux
- **Region:** West Europe (أو الأقرب)
- **Pricing plan:** Basic B1

لينك المشروع بعد النشر: `https://diagnotech-model-2.azurewebsites.net`

## خطوات الربط والنشر (أول مرة بس)

1. اعمل الـ Web App بالإعدادات اللي فوق من `portal.azure.com`
   (Create a resource ← Web App ← Review + create ← Create).
2. من صفحة الـ Web App ادخل **Deployment Center** واختار **GitHub** كمصدر،
   واربط حسابك واختار ريبو `DiagnoTech-Model-2` وفرع `main`، ودوس Save.
   كده كل رفع على GitHub هينشر على Azure لوحده.
3. من **Settings ← Configuration ← General settings** حط أمر بدء التشغيل ده
   في خانة **Startup Command** ودوس Save:
   `python -m uvicorn main:app --app-dir deployment --host 0.0.0.0 --port 8000`
4. من **Settings ← Configuration ← Application settings** اتأكد إن فيه إعداد
   اسمه `SCM_DO_BUILD_DURING_DEPLOYMENT` وقيمته `1` — ده اللي بيخلي Azure
   يثبّت المكتبات من `requirements.txt` اللي في جذر الريبو وقت النشر.
   (ربط GitHub من Deployment Center بيظبطه غالبًا لوحده، بس اتأكد.)
5. من **Settings ← Configuration ← General settings** فعّل **Always On**
   عشان السيرفر ما ينامش بعد الخمول (متاح في خطة B1).
6. استنى النشر يخلص (أول نشر بياخد وقت أطول عشان تثبيت PyTorch)، وبعدين جرّب:
   - افتح اللينك: لازم تظهر صفحة الواجهة.
   - افتح `/health` على نفس اللينك: لازم يرجع `"model_loaded": true`.
   - افتح `/docs` وجرّب `/predict` بصورة أشعة تجريبية.

## إزاي الفريق يعدّل بعد كده

- **الفرونت/UI-UX:** عدّلوا في `frontend/index.html` من منطقة UI/UX EDIT ZONE
  وارفعوا على GitHub — النشر بيحصل تلقائيًا.
- **الباك إند:** ضيفوا endpoints (Login/Register مثلًا) في `deployment/api.py`
  وارفعوا على GitHub.
- **حساسية الكشف:** عدّلوا الأرقام في `config/thresholds.json` — من غير إعادة تدريب.
- **موديل أحسن:** بدّلوا `checkpoints/best_model.pth` وارفعوا على GitHub.
  ملحوظة: الملف 28MB، فرفعه لازم يكون بـ git أو API — رفع الويب في GitHub
  حدّه 25MB للملف الواحد.

## لو النشر وقف أو اللينك ما فتحش

1. افتح **Log stream** في الـ Web App وشوف آخر سطور الخطأ.
2. أكتر أسباب شائعة: أمر بدء التشغيل مش محطوط، أو `SCM_DO_BUILD_DURING_DEPLOYMENT`
   مش مفعّل، أو ملف `checkpoints/best_model.pth` مش موجود في الريبو
   (ساعتها `/health` هيرجع `model_loaded: false` مع سبب الخطأ).
3. قبل أي عرض قدام الدكتور: افتح اللينك قبلها بدقيقة وجرّب صورة واحدة.

ملحوظة: المشروع بحثي تعليمي للعرض، مش أداة طبية للاستخدام الحقيقي.
