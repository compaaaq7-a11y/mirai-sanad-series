# تثبيت Freefall على ويندوز (خطوة بخطوة)

> إصدار ويندوز ما زال **تجريبياً (preview)** وغير موقّع. المصدر الرسمي: https://github.com/walidboulanouar/freefall/releases/latest
> استخدم الوضع الآمن (`--fake` و`Demo`) قبل تشغيله على شاشتك الحقيقية.

## 1. التنزيل
- حمّل `Freefall-windows-x64.msi` و`SHA256SUMS` من صفحة الإصدارات الرسمية فقط إلى مجلد جديد، مثلاً `C:\Freefall-download`.
- تأكد أن رقم الإصدار في الصفحة هو نفسه في `SHA256SUMS` (الـREADME يذكر 0.3.0 و0.3.1 في مواضع مختلفة).

## 2. التحقق من الملف (PowerShell)
افتح PowerShell داخل المجلد ونفّذ:

```powershell
(Get-FileHash Freefall-windows-x64.msi -Algorithm SHA256).Hash
Select-String -Path SHA256SUMS -Pattern Freefall-windows-x64.msi -SimpleMatch
```

إذا تطابقت القيمة الأولى مع السطر الذي يظهر في الثانية (لا يهم الحروف الكبيرة أو الصغيرة) فالملف سليم. إذا لم تتطابق أو لم يظهر السطر، احذف الملف ولا تثبّته.

## 3. التثبيت
- شغّل `Freefall-windows-x64.msi`.
- إذا أوقفه Windows SmartScreen اضغط **More info** ثم **Run anyway**، ولا تفعل ذلك إلا بعد نجاح الخطوة 2.
- يثبّت في Program Files، ويضيف مجلد `bin` إلى PATH، ويضيف **Freefall** إلى قائمة ابدأ.

## 4. الاختبار الأول
افتح نافذة PowerShell جديدة (القديمة لا ترى PATH الجديد):
- **النافذة الأولى:** `freefall-brain.cmd --provider fake:demo --decider local` وانتظر ظهور `brain listening`.
- **النافذة الثانية:** `freefall-windows --fake --text hi` وابحث عن `ok=true` ورسالة تجريبية (dry-run). وضع `--fake` يحاكي الشاشة ولا يرسل شيئاً.
- شغّل `freefall doctor` للتحقق من المفاتيح والنماذج، ثم اضغط Ctrl+C في النافذة الأولى.

## 5. قبل النماذج الحقيقية
- أضف المفتاح من داخل التطبيق فقط، ولا تلصقه في أي محادثة أو ملف.
- عند أول تشغيل ستظهر شاشة موافقة تذكر الخدمات التي ستستقبل شاشتك وصوتك، ولا يُرسل شيء قبل موافقتك.
- للإيقاف الطارئ اضغط Esc مرتين بسرعة.
