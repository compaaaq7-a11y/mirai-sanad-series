# النشر المباشر على إنستغرام وتيك توك (مجاني)

> **⚠️ الحسابان @p.spo للمحتوى الديني فقط** (أعمال `docs/deeni/`)، **لا لسند وميراي**. سند وميراي يبقى على يوتيوب وحده. لذلك يرفض السكربت أي ملف نشر لا يحوي `"deeni": true`.

يعمل بالطريقة نفسها التي ننشر بها على يوتيوب: ملف نشر يُضاف إلى `publish/social/` بموافقة صاحب الحساب (`"approved": true`)، فينشر سير العمل `publish-social.yml` الفيديو مباشرة على المنصتين.

```json
{
 "approved": true,
 "deeni": true,
 "video": "ads/birr-alwalidayn/birr-alwalidayn.mp4",
 "instagram": {"caption": "الوصف + الهاشتاقات (≤ 30 هاشتاق)"},
 "tiktok": {"caption": "الوصف + الهاشتاقات", "privacy": "PUBLIC_TO_EVERYONE", "is_aigc": true}
}
```
احذف قسم أي منصة لا تريد النشر عليها. الملف الجديد فقط يُنشر (تعديل ملف قديم لا يعيد النشر)، ويمكن الإعادة يدوياً من Actions ← «نشر مباشر…» ← Run workflow.

## الحسابات
| المنصة | الحساب | الحالة |
|---|---|---|
| إنستغرام | [@p.spo](https://www.instagram.com/p.spo/) | حسابنا مستقل غير مربوط بفيسبوك. ينتظر: تحويله لحساب احترافي + السرّان `IG_USER_ID` و`IG_ACCESS_TOKEN` |
| تيك توك | [@p.spo](https://www.tiktok.com/@p.spo) | ✅ مربوط (3 ديسمبر 2026) عبر تطبيق **Sandbox** «p.spo-test»: المنشورات «خاصة» حتى نقدّم مراجعة Production (تحتاج فيديو عرض للربط والنشر) |

## الإعداد مرة واحدة (من جهازك، نحو 40 دقيقة)
كل المفاتيح تُوضع في: GitHub ← المستودع ← **Settings ← Secrets and variables ← Actions ← New repository secret**. لا تُرسل أي مفتاح في المحادثة.

### أ) مفتاح تحديث الأسرار `GH_SECRETS_PAT` (للمنصتين)
تجديد دخول المنصتين يغيّر المفتاح، فيحتاج سير العمل صلاحية حفظه.
1. GitHub ← صورتك ← Settings ← Developer settings ← Personal access tokens ← **Fine-grained tokens** ← Generate new token.
2. Repository access: **Only select repositories** ← `mirai-sanad-series`.
3. Permissions ← Repository ← **Secrets: Read and write** (ولا شيء غيرها). المدة: سنة.
4. انسخه وأضفه سرّاً باسم `GH_SECRETS_PAT`.

### ب) إنستغرام (بلا صفحة فيسبوك)
1. في تطبيق إنستغرام: الإعدادات ← نوع الحساب ← **التبديل إلى حساب احترافي** (منشئ محتوى Creator). مجاني.
2. افتح developers.facebook.com وسجّل بحساب فيسبوك ← **My Apps ← Create App** ← اختر حالة الاستخدام **Instagram API** («إدارة الرسائل والمحتوى على إنستغرام»). اسم التطبيق: اسم حسابك الديني (لا «سند وميراي»).
3. في التطبيق: **API setup with Instagram login ← Generate access tokens ← Add account**، وسجّل بحساب إنستغرام ووافق.
4. سيظهر **رقم الحساب (Instagram user ID)** و**التوكن**. أضفهما سرّين: `IG_USER_ID` و`IG_ACCESS_TOKEN`.
5. يبقى التطبيق في وضع التطوير، وهذا يكفي لأنك صاحبه وتنشر على حسابك فقط. التوكن صالح 60 يوماً ويتجدّد تلقائياً بعد كل نشر.

### ج) تيك توك
1. افتح developers.tiktok.com وسجّل بحساب تيك توك ← **Manage apps ← Connect an app**.
2. البيانات:
   - الاسم: اسم حسابك الديني (لا «سند وميراي»)، والأيقونة شعار الحساب، والفئة Education، ووصف قصير: «أداة خاصة لنشر مقاطعي الدينية على حسابي».
   - **Terms of Service URL:** `https://compaaaq7-a11y.github.io/mirai-sanad-series/site/terms.html`
   - **Privacy Policy URL:** `https://compaaaq7-a11y.github.io/mirai-sanad-series/site/privacy.html`
   - المنصة: **Web**، والرابط `https://compaaaq7-a11y.github.io/mirai-sanad-series/site/privacy.html`
3. **Add products:** أضف **Login Kit** وفيه Redirect URI: `https://compaaaq7-a11y.github.io/mirai-sanad-series/site/tiktok-callback.html`، وأضف **Content Posting API** وفعّل **Direct Post**. الصلاحيات: `user.info.basic` و`video.publish`.
4. انسخ **Client key** و**Client secret** وأضفهما سرّين: `TIKTOK_CLIENT_KEY` و`TIKTOK_CLIENT_SECRET`.
5. **الربط:**
   1. افتح صفحة الربط `https://compaaaq7-a11y.github.io/mirai-sanad-series/site/tiktok-callback.html`، واكتب فيها Client key، واضغط «ابدأ الربط»، ووافق.
   2. انسخ الرمز الذي يظهر.
   3. في GitHub افتح: **Actions ← «ربط حساب تيك توك (مرة واحدة)» ← Run workflow**، والصق الرمز. يُحفظ `TIKTOK_REFRESH_TOKEN` تلقائياً، وهو صالح سنة ويتجدّد.
6. **المراجعة (Submit for review):**
   - قبل أن يوافق تيك توك على التطبيق، تُنشر الفيديوهات **خاصة** فقط (SELF_ONLY)، فتفتحها في التطبيق وتجعلها عامة بلمسة.
   - بعد الموافقة تُنشر عامة مباشرة.
   - تيك توك يشترط أحياناً واجهة يختار فيها الناشر الخصوصية بنفسه، فقد يرفض المراجعة لأداتنا. حينها نستمر بالنشر الخاص ثم التحويل إلى عام.

## ما يفعله السكربت بالضبط (للأمان)
- `instagram_publish.py`:
  - يتصل فقط بـ `graph.instagram.com`.
  - يرسل رابط الفيديو العام من هذا المستودع (raw.githubusercontent)، والوصف.
  - ثم ينشر، ويجدّد التوكن.
- `tiktok_publish.py`:
  - يتصل فقط بـ `open.tiktokapis.com`.
  - يجدّد الدخول، ويقرأ خيارات الخصوصية المسموحة.
  - يرفع ملف الفيديو، ويتابع حالة النشر.
- كل الأسرار مخفية في السجلات (`::add-mask::`)، ولا تُطبع أبداً.

## ملاحظات من الإعداد الفعلي (ديسمبر 2026)
- مفاتيح **Production** لا تعمل قبل موافقة تيك توك (خطأ client_key في صفحة الدخول)؛ نستعمل مفاتيح **Sandbox** (تبدأ بـ `sb`) وحساب @p.spo مضاف في Target users.
- التحقق من الروابط: URL prefix `…/site/` بملف `site/tiktok<رمز>.txt`.
- سير عمل الربط ليس على الفرع الافتراضي، فلا يظهر زر Run workflow؛ يشغّله Claude عبر API (`actions/workflows/<id>/dispatches` بـ `ref` فرع العمل) بالرمز الذي يرسله المستخدم (رمز لمرة واحدة يبطل خلال دقائق ولا يعمل بلا السرّ).
- **حساب الأعمال لا يصير خاصاً**، فالنشر المباشر يُرفض قبل المراجعة (`unaudited_client_can_only_post_to_private_accounts`). الحل الافتراضي: `"mode": "draft"` — يُرفع المقطع إلى صندوق حساب تيك توك (صلاحية `video.upload`) فيصل إشعار، ويلصق المستخدم الوصف ويضغط «نشر» فيُنشر عاماً. بعد موافقة المراجعة نستعمل `"mode": "direct"`.

## الرفع اليومي التلقائي (منذ 3 ديسمبر 2026)
مهمة مجدولة في Claude («رفع يومي لتيك توك @p.spo»، كل يوم 7:47 مساءً بتوقيت بغداد) تأخذ أول ملف من `publish/social/queue/` وترفعه إلى صندوق تيك توك، ثم تنقله إلى `publish/social/done/` وترسل إشعاراً بالوصف. التفاصيل: `publish/social/queue/README.md`.
