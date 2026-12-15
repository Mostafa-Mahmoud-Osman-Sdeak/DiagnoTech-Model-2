# تسليم Model 2 — اللي اتعمل وإزاي تكمل عليه

## اللي اتعمل وخلص
- تدريب Ensemble من EfficientNet-B0 وEfficientNet-B3 على NIH ChestX-ray14 (112,120 صورة، 14 مرض) على Kaggle GPU T4.
  15 Epoch، أفضل Epoch رقم 11.
- نتائج الاختبار الرسمية: Macro AUC 0.8223 (Ensemble)، Macro F1@0.5 0.3068.
  التفاصيل في `summary/` و`results/` (Metrics + Confusion Matrices + Grad-CAM).
- API بـ FastAPI في `deployment/api.py` — التعريف الكامل في `docs/API_CONTRACT.md`.
- واجهة منفصلة في `frontend/` (HTML/CSS/JS بس) بتكلم الـ API.
- اختبارات النشر: 9 من 9 نجحت.

## إزاي الأجزاء متركبة
- `checkpoints/` + `config/` + `deployment/inference.py` = الموديل وكود التنبؤ.
- `deployment/api.py` = الـ API، نقطة الربط الوحيدة.
- `frontend/` = الواجهة. بتكلم الـ API بس، ومش عارفة أي حاجة عن البايثون.

## إزاي تعدل أو تربط
- تغيير شكل الواجهة: من منطقة **UI/UX EDIT ZONE** في أول `frontend/index.html`
  (الألوان والخطوط في بلوك CSS واحد، والنصوص في كائن `TEXT`).
  ولو الشكل مش عاجبكم، استبدلوا الـ HTML كله بواجهة جديدة تكلم نفس الـ API.
- تغيير الـ API أو إضافة endpoints (Login/Register مثلًا): عدّلوا في `deployment/api.py`
  وامشوا على `docs/API_CONTRACT.md`. دليل الربط الكامل في `docs/integration_guide_ar.md`.
- ربط الشات بوت أو الباك إند: كله بيتم عن طريق الـ API، وعنوان السيرفر بيتغير من `API_BASE` في الفرونت.

## التشغيل على الـ Cloud (Microsoft Azure)
- المشروع بيتنشر على **Azure App Service** من ريبو GitHub ده مباشرة:
  أي تعديل يترفع على GitHub بيتنشر على Azure تلقائيًا.
- نقطة التشغيل على السيرفر: `deployment/main.py` — بتقدم الـ API
  وصفحة الواجهة من نفس اللينك.
- أمر بدء التشغيل في Azure (Configuration ← General settings ← Startup Command):
  `python -m uvicorn main:app --app-dir deployment --host 0.0.0.0 --port 8000`
- المكتبات بتتثبت تلقائيًا وقت النشر من `requirements.txt` اللي في جذر الريبو
  (لازم إعداد `SCM_DO_BUILD_DURING_DEPLOYMENT=1` يكون مفعّل في App Settings).
- لينك المشروع العام: https://diagnotech-model-2-b7cxe5hbgcd8c3e4.italynorth-01.azurewebsites.net
- الـ API اللي في `deployment/` هو نقطة الربط الرسمية للفريق (front/back/
  chatbot/cloud)، وخطوات النشر في `docs/cloud_deploy_ar.md`.
- ملحوظة: ملف `checkpoints/last_checkpoint.pth` (بتاع استكمال التدريب)
  مش موجود في نسخة التسليم دي لأنه مش مطلوب للتشغيل أو الربط؛ ملف الموديل
  المستخدم فعليًا هو `checkpoints/best_model.pth` (Epoch 11).

ملحوظة: المشروع بحثي تعليمي، مش أداة طبية للاستخدام الحقيقي.
