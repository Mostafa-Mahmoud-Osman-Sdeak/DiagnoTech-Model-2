يا جماعة، ده شغل Model 2 اللي خلصته، وده اللي هتشتغلوا عليه:

الموديل اتدرب على NIH ChestX-ray14 (112,120 صورة، 14 finding) وخلص 30 Epoch، وأفضل موديل هو Epoch 7. نتائج الـ test الرسمية: Macro AUC 0.8223 (Ensemble) وMacro F1@0.5 0.3068، والتفاصيل كلها في `summary/` و`results/`.

ريبو المشروع على GitHub: https://github.com/Mostafa-Mahmoud-Osman-Sdeak/DiagnoTech-Model-2
ولينك العرض الحي على Azure: [حط لينك Azure هنا بعد النشر]
المشروع بيتنشر على Azure من الريبو مباشرة: أي تعديل ترفعوه على GitHub بيتنشر على اللينك تلقائيًا، من غير ما حد يشغّل حاجة على جهازه.

إزاي تربطوا أي صفحة بالموديل؟ الصفحة تبعت الصورة للـ API وتستلم النتيجة:

const form = new FormData();
form.append("file", imageFile);
const res = await fetch("https://diagnotech-model-2.azurewebsites.net/predict", { method: "POST", body: form });
const data = await res.json();
// data.detected_findings = النتائج المكتشفة
// data.message_ar = رسالة جاهزة بالعربي

إيه اللي تقدروا تغيروه براحتكم؟
1. تعملوا صفحة جديدة خالص وتربطوها بنفس الطلب اللي فوق.
2. تربطوه بصفحة موجودة عندكم (زرار رفع صورة + عرض النتيجة).
3. تعدّلوا شكل الصفحة الحالية في frontend/index.html من منطقة UI/UX EDIT ZONE.
4. تضيفوا صفحات Login/Register ونقط جديدة في deployment/api.py.
5. تعدّلوا حساسية الكشف من config/thresholds.json من غير إعادة تدريب.

نقطة الربط الرسمية بيننا هي الـ API اللي في deployment/api.py، وتعريفه الكامل في docs/API_CONTRACT.md، ودليل الربط خطوة بخطوة في docs/integration_guide_ar.md، وملف HANDOVER.md فيه ملخص اللي اتعمل وإزاي تكملوا عليه. النوت بوك اللي اترن فعلًا بمخرجاته موجود في notebook/، وملف ترقيم الأقسام في docs/notebook_sections_numbered_ar.md بيشرح كل قسم بيعمل إيه.

ملحوظة: المشروع بحثي تعليمي للعرض، مش أداة طبية للاستخدام الحقيقي.
