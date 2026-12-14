"""دليل مصوّر (رسوم توضيحية مبسّطة) لربط قناة «الرسم الخيالي» — كل خطوة صورة مستقلة."""
import json, subprocess, os
OUT = os.path.dirname(os.path.abspath(__file__))
CSS = """
*{box-sizing:border-box} body{margin:0;font-family:'Noto Naskh Arabic','Noto Sans Arabic','DejaVu Sans',sans-serif;background:#F4ECD8;color:#1A1625}
.card{width:900px;padding:34px 40px 40px;direction:rtl}
.num{display:inline-block;background:#FF4D6D;color:#fff;border-radius:50%;width:58px;height:58px;text-align:center;line-height:58px;font-size:32px;font-weight:bold;margin-left:14px;vertical-align:middle}
h1{display:inline;font-size:34px;vertical-align:middle}
.say{font-size:25px;line-height:1.75;margin:18px 0 22px}
.say b{background:#B8F230;padding:0 6px;border-radius:6px}
.win{border:4px solid #1A1625;border-radius:14px;background:#fff;overflow:hidden;box-shadow:8px 8px 0 #1A1625}
.bar{background:#e8e8ee;border-bottom:3px solid #1A1625;padding:10px 16px;font-size:19px;direction:ltr;text-align:left;font-family:monospace}
.body{padding:24px;position:relative;min-height:230px;font-size:21px}
.ltr{direction:ltr;text-align:left}
.btn{display:inline-block;border:3px solid #1A1625;border-radius:10px;padding:8px 18px;background:#3FA9F5;color:#fff;font-weight:bold}
.hl{outline:6px solid #FF4D6D;outline-offset:6px;border-radius:10px}
.arrow{color:#FF4D6D;font-size:30px;font-weight:bold;direction:rtl}
.field{border:2px solid #888;border-radius:8px;padding:8px 12px;margin:8px 0;background:#fafafa;font-family:monospace;font-size:18px}
.chk{display:inline-block;width:24px;height:24px;border:3px solid #1A1625;border-radius:5px;background:#B8F230;text-align:center;line-height:18px;font-weight:bold;margin-right:8px}
.warn{background:#FFE3E8;border:3px dashed #FF4D6D;border-radius:12px;padding:12px 16px;font-size:21px;margin-top:22px;line-height:1.7}
.note{font-size:17px;color:#555;margin-top:14px}
.row{display:flex;gap:14px;align-items:center}
.acct{border:2px solid #ccc;border-radius:10px;padding:12px 16px;margin:8px 0;display:flex;align-items:center;gap:12px}
.dot{width:38px;height:38px;border-radius:50%;display:inline-block;border:2px solid #1A1625}
"""
NOTE = '<div class="note">الصورة رسم توضيحي مبسّط للشاشة؛ قد يختلف شكلها قليلاً عندك، لكن أسماء الأزرار نفسها.</div>'
steps = []

steps.append(("0", "قبل أن تبدأ: ما الذي سنفعله؟", """
<div class="say">سنحصل على <b>مفتاح</b> يسمح لنا بالنشر على قناة «الرسم الخيالي» فقط، ثم نحفظه في GitHub.<br>
تحتاج: جهاز كمبيوتر، وحساب جوجل الذي يملك القناتين، و<b>10 دقائق</b>.</div>
<div class="win"><div class="body">
<div style="font-size:24px;line-height:2.1">
① ننشئ <b style="background:#B8F230">تطبيقاً جديداً مستقلاً</b> في «جوجل كلاود» (لا نلمس تطبيق سند)<br>
② نعطي رقمه وكلمة سره لصفحة «الملعب»<br>
③ نطلب المفتاح من «الملعب» ونختار قناة <b style="background:#B8F230">الرسم الخيالي</b><br>
④ نحفظ <b>3 أسرار جديدة</b> في GitHub تنتهي كلها بـ <span class="ltr" style="font-family:monospace">_KHAYALI</span>
</div></div></div>
<div class="warn">⚠️ لا ترسل المفتاح ولا كلمة السر لي في المحادثة أبداً. تُكتب في GitHub فقط.<br>
🛡️ <b>لحماية قناة سند وميراي:</b> لا تفتح التطبيق القديم ولا تعدّله، ولا تحذف شيئاً، ولا تغيّر الأسرار القديمة في GitHub.</div>"""))

steps.append(("1", "أنشئ تطبيقاً جديداً (لا تلمس القديم)", """
<div class="say">افتح هذا الرابط، وسجّل الدخول بنفس حساب جوجل:<br>
<span class="ltr" style="font-family:monospace;font-size:22px">console.cloud.google.com/apis/credentials</span><br>
تأكد في الأعلى أن المشروع المختار هو نفس مشروع قناة سند وميراي.<br>
ثم اضغط <b>+ CREATE CREDENTIALS</b> في الأعلى، واختر <b>OAuth client ID</b>.</div>
<div class="win"><div class="bar">console.cloud.google.com/apis/credentials</div><div class="body ltr">
<div class="row"><b>Credentials</b><span class="btn hl" style="background:#fff;color:#1a73e8">+ CREATE CREDENTIALS</span></div>
<div style="border:2px solid #ccc;border-radius:8px;width:300px;margin:8px 0 0 150px;padding:8px 12px;line-height:2">API key<br><span class="hl" style="padding:2px 6px">OAuth client ID</span> <span class="arrow">←</span><br>Service account</div>
<div style="color:#666;margin-top:16px">OAuth 2.0 Client IDs</div>
<div class="row"><span style="color:#999;text-decoration:line-through">تطبيق سند الحالي</span><span style="color:#FF4D6D;font-weight:bold;direction:rtl">✗ لا تضغط عليه</span></div>
</div></div>""" + NOTE))

steps.append(("2", "اضبط التطبيق الجديد وانسخ بياناته", """
<div class="say">في صفحة الإنشاء:<br>
أ) <b>Application type</b>: اختر <b>Web application</b><br>
ب) <b>Name</b>: اكتب <span class="ltr" style="font-family:monospace">khayali publisher</span><br>
ج) تحت <b>Authorized redirect URIs</b> اضغط <b>+ ADD URI</b> والصق حرفياً:<br>
<span class="ltr" style="font-family:monospace;font-size:21px">https://developers.google.com/oauthplayground</span><br>
د) اضغط <b>CREATE</b>، فتظهر نافذة فيها <b>Client ID</b> و<b>Client secret</b>. انسخهما في ملاحظة مؤقتة على جهازك.</div>
<div class="win"><div class="bar">Create OAuth client ID</div><div class="body ltr">
<div>Application type *</div><div class="field hl">Web application</div>
<div>Name *</div><div class="field">khayali publisher</div>
<div style="margin-top:8px">Authorized redirect URIs</div>
<div class="field hl">https://developers.google.com/oauthplayground</div>
<div class="row"><span class="btn" style="background:#fff;color:#1a73e8">+ ADD URI</span><span class="btn hl">CREATE</span></div>
</div></div>
<div class="warn">إن طلب منك جوجل إعداد «شاشة الموافقة» أو ظهر أي خطأ، فتوقّف وأخبرني برقم الخطوة.</div>"""))

steps.append(("3", "افتح الملعب وأدخل الرقم وكلمة السر", """
<div class="say">افتح: <span class="ltr" style="font-family:monospace">developers.google.com/oauthplayground</span><br>
اضغط <b>رمز الترس ⚙️</b> في أعلى اليمين، ثم:<br>
أ) ضع علامة ✓ أمام <b>Use your own OAuth credentials</b><br>
ب) الصق <b>Client ID</b> في الخانة الأولى، و<b>Client secret</b> في الثانية<br>
ج) اضغط <b>Close</b></div>
<div class="win"><div class="bar">OAuth 2.0 Playground</div><div class="body ltr">
<div style="text-align:right"><span class="hl" style="font-size:30px;padding:2px 8px">⚙️</span></div>
<div style="border:2px solid #1A1625;border-radius:10px;padding:14px;margin-top:8px;width:520px;margin-left:auto">
<div style="font-weight:bold">OAuth 2.0 configuration</div>
<div style="margin:10px 0" class="hl"><span class="chk">✓</span>Use your own OAuth credentials</div>
<div>OAuth Client ID:</div><div class="field">123456-abc.apps.googleusercontent.com</div>
<div>OAuth Client secret:</div><div class="field">GOCSPX-••••••••</div>
<span class="btn">Close</span></div>
</div></div>""" + NOTE))

steps.append(("4", "اطلب صلاحية يوتيوب", """
<div class="say">في العمود الأيسر (<b>Step 1</b>)، انزل إلى أسفله حتى تجد خانة الكتابة، والصق فيها هذا السطر حرفياً:<br>
<span class="ltr" style="font-family:monospace;font-size:20px">https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/youtube.upload</span><br>
ثم اضغط الزر الأزرق <b>Authorize APIs</b>.</div>
<div class="win"><div class="bar">Step 1 — Select &amp; authorize APIs</div><div class="body ltr">
<div style="color:#666">▸ Abusive Experience Report API v1<br>▸ AdSense …<br>▸ …</div>
<div class="field hl" style="margin-top:16px">https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/youtube.upload</div>
<span class="btn hl">Authorize APIs</span>
</div></div>"""))

steps.append(("5", "الأهم: اختر قناة «الرسم الخيالي»", """
<div class="say">ستفتح صفحة جوجل:<br>
أ) اختر حساب جوجل نفسه.<br>
ب) إن سألتك <b>اختر حساباً أو قناة</b>، فاختر <b>قناة «الرسم الخيالي»</b>، <b>وليس</b> قناة سند وميراي.<br>
ج) إن ظهرت رسالة <b>Google hasn't verified this app</b>، فاضغط <b>Advanced</b> ثم <b>Go to … (unsafe)</b>. هذا طبيعي، فالتطبيق تطبيقك.<br>
د) اضغط <b>Allow</b> (السماح).</div>
<div class="win"><div class="bar">Choose an account or brand account</div><div class="body">
<div class="acct"><span class="dot" style="background:#FFD166"></span>قناة سند وميراي <span style="color:#FF4D6D;font-weight:bold">✗ لا تخترها</span></div>
<div class="acct hl"><span class="dot" style="background:#B8F230"></span><b>قناة الرسم الخيالي</b> <span class="arrow">→ اخترها</span></div>
</div></div>"""))

steps.append(("6", "حوّل الرمز إلى مفتاح وانسخه", """
<div class="say">ستعود إلى الملعب تلقائياً، وفي العمود الأيسر <b>Step 2</b>:<br>
أ) اضغط <b>Exchange authorization code for tokens</b><br>
ب) ستظهر خانة اسمها <b>Refresh token</b> فيها نص طويل يبدأ عادةً بـ <span class="ltr" style="font-family:monospace">1//</span><br>
ج) انسخ هذا النص كاملاً. هذا هو <b>المفتاح</b>.</div>
<div class="win"><div class="bar">Step 2 — Exchange authorization code for tokens</div><div class="body ltr">
<div>Authorization code:</div><div class="field">4/0Ab…</div>
<span class="btn hl">Exchange authorization code for tokens</span>
<div style="margin-top:16px">Refresh token:</div><div class="field hl">1//0g••••••••••••••••••••••••</div>
<div>Access token:</div><div class="field" style="color:#999">ya29.… (لا نحتاجه)</div>
</div></div>
<div class="warn">انسخ <b>Refresh token</b> فقط، لا <b>Access token</b>.</div>"""))

steps.append(("7", "احفظ 3 أسرار جديدة في GitHub", """
<div class="say">افتح: <span class="ltr" style="font-family:monospace">github.com/compaaaq7-a11y/mirai-sanad-series</span><br>
اضغط <b>Settings</b>، ثم <b>Secrets and variables</b>، ثم <b>Actions</b>.<br>
كرّر هذا <b>3 مرات</b>: اضغط <b>New repository secret</b>، واكتب الاسم، والصق القيمة، ثم <b>Add secret</b>:</div>
<div class="win"><div class="bar">Settings › Secrets and variables › Actions</div><div class="body">
<table style="width:100%;border-collapse:collapse;font-size:20px">
<tr style="background:#eee"><th style="padding:8px;text-align:right">Name (الاسم)</th><th style="padding:8px;text-align:right">Secret (القيمة)</th></tr>
<tr><td class="ltr" style="padding:8px;font-family:monospace;background:#B8F230">YT_CLIENT_ID_KHAYALI</td><td style="padding:8px">رقم التطبيق الجديد (الخطوة 2)</td></tr>
<tr><td class="ltr" style="padding:8px;font-family:monospace;background:#B8F230">YT_CLIENT_SECRET_KHAYALI</td><td style="padding:8px">كلمة سر التطبيق الجديد (الخطوة 2)</td></tr>
<tr><td class="ltr" style="padding:8px;font-family:monospace;background:#B8F230">YT_REFRESH_TOKEN_KHAYALI</td><td style="padding:8px">المفتاح (الخطوة 6)</td></tr>
</table></div></div>
<div class="warn">🛡️ ستجد في القائمة أسراراً قديمة مثل <span class="ltr" style="font-family:monospace">YT_REFRESH_TOKEN</span>. <b>لا تفتحها ولا تعدّلها</b>؛ هي لقناة سند وميراي.<br>
✅ بعدها اكتب لي «تم»، واحذف الملاحظة المؤقتة من جهازك.</div>"""))

man = []
for n, title, body in steps:
    html = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="card" id="c"><span class="num">{n}</span><h1>{title}</h1>{body}</div></body></html>'
    p = f"{OUT}/step{n}.html"
    open(p, "w").write(html)
    man.append((p, f"{OUT}/step{n}.png"))
json.dump(man, open("/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/guide.json", "w"))
