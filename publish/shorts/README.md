# نشر شورتس على يوتيوب
- أضف ملف JSON هنا (approved=true، video=مسار الفيديو في المستودع، title، description، tags، privacy، madeForKids) ثم ادفعه:
  سير العمل `.github/workflows/publish-shorts.yml` يرفعه تلقائياً بأسرار YT_* ولا يكرر عنواناً منشوراً.
- حلقات سند موجّهة للأطفال ⇒ `madeForKids: true` (قانون COPPA)، لذلك التعليقات مغلقة: لا تطلب «اكتب في التعليقات» في الوصف.
- لا تتجاوز 15 هاشتاغاً في الوصف (يوتيوب يتجاهلها كلها حينها)، ويظهر أول 3 فوق العنوان.

| الحلقة | الرابط |
|---|---|
| #6 اضرب الكرة بقوة | https://youtu.be/yr4KK8Ni6UQ |
| #7 سند يصيد السمك | https://youtu.be/bFzqHVo_-P0 |
| #8 النوم داخل الصف | https://youtu.be/mBFVueu9toU |
| مكعبات #1 كنز تحت الشجرة (إنجليزي) | https://youtu.be/xC64wsYbhD4 |
| رقصة سند وميراي على الشاطئ | https://youtu.be/fqMMObXlCO8 |
| رقصة «ورقٌ ونور» تحت النجوم | https://youtu.be/lizbB_Hg5dg |
| رقصة «نَطّة الأرنب» في حديقة اللبّاد | https://youtu.be/wK8cOcFqM0w |
| وجع الأسنان — سند وميراي عند الدكتور | https://youtu.be/ShnHi12HUF4 |
| حديقة الحيوانات مع سند وميراي («صلصال ناعم»، نسخة المفاصل) | https://youtu.be/633m6b_jWyE |
| مطاردة عربة الآيس كريم («حبر الريزو»، ملابس شتوية) | https://youtu.be/WZUv-CCSu7k |
| الزرّ السحري جمّد سند! («كوميكس الطقس»، ريغ v3، مجدولة 2026-12-09 14:00 UTC) | https://youtu.be/3YorzbA4GKQ |
| ميراي خافت فوق الزلّاقة! («حلوى الملعب»، عدّ 1–5، مجدولة 2026-12-10 14:00 UTC) | https://youtu.be/BZ4mYKpLtg8 |
- اللغة: `"lang": "en", "audioLang": "en"` للعناوين الإنجليزية (يوتيوب يرفض `zxx`).
