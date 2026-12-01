# ميراي سند 🎬

[![YouTube](https://img.shields.io/badge/YouTube-@sanad--meme-red?logo=youtube)](https://www.youtube.com/@sanad-meme?sub_confirmation=1)

📺 **شاهد الحلقات واشترك في القناة: [youtube.com/@sanad-meme](https://www.youtube.com/@sanad-meme?sub_confirmation=1)**

سلسلة فيديوهات عربية قصيرة. كل حلقة تتحول تلقائياً إلى فيديو كامل (صوت عربي، ترجمة نصية، لقطات، موسيقى)
باستخدام أداة [MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo).

## كيف تعمل

1. تكتب نصوص الحلقات في ملف `series.toml`.
2. يحوّل `mirai.py` كل حلقة إلى فيديو عبر MoneyPrinterTurbo.
3. تجد الفيديوهات في مجلد `output/` باسم كل حلقة.

## الطريقة الأسهل: على GitHub بدون أي تثبيت

عند كل تعديل على `series.toml` ورفعه، يعمل GitHub Actions تلقائياً ويولّد كل الحلقات.

- لتحميل الفيديوهات: تبويب **Actions** ← آخر تشغيل ← **Artifacts** ← `mirai-sanad-videos`،
  أو من فرع `videos` الذي يحوي دائماً آخر نسخة من الحلقات.
- لتوليد حلقة معيّنة يدوياً: **Actions** ← **توليد حلقات ميراي سند** ← **Run workflow**، واكتب اسم الحلقة (مثل `ep02-ai-tools`).
- للقطات فيديو حقيقية: سجّل مجاناً في [Pixabay](https://pixabay.com/accounts/register/) ثم انسخ مفتاحك من
  [صفحة الـ API](https://pixabay.com/api/docs/)، وأضفه في
  **Settings ← Secrets and variables ← Actions** باسم `PIXABAY_API_KEY`.
  (يُقبل أيضاً `PEXELS_API_KEY` أو `COVERR_API_KEY`؛ إصدار مفاتيح Pexels الجديدة متوقف حالياً.)
  بدون مفتاح تُستخدم الصور والمقاطع الموجودة في `assets/`، أو خلفية بلون واحد.

## على جهازك

المتطلبات: Python 3.11 أو أحدث، و`ffmpeg`، و`git`.

```bash
python3 mirai.py setup        # مرة واحدة: تنزيل الأداة وتثبيتها
python3 mirai.py list         # عرض الحلقات
python3 mirai.py generate     # توليد كل الحلقات
python3 mirai.py generate ep01-intro ep03-learning   # حلقات محددة
```

مع مفتاح Pixabay:

```bash
PIXABAY_API_KEY=مفتاحك python3 mirai.py generate
```

خيارات أخرى:

- `--source local` لاستخدام لقطاتك من مجلد `assets/`.
- `--voice ar-EG-SalmaNeural-Female` لتغيير الصوت لكل الحلقات.

## إضافة حلقة جديدة

أضف في آخر `series.toml`:

```toml
[[episodes]]
id = "ep06-new"
title = "عنوان الحلقة"
terms = "english, search, words"
script = """
نص الحلقة هنا.
"""
```

- `terms` كلمات إنجليزية للبحث عن اللقطات في Pixabay أو Pexels.
- أي إعداد من `[defaults]` يمكن تغييره لحلقة واحدة بكتابته داخلها، مثل `voice_name` أو `video_aspect`.

## الأصوات العربية المجانية

| الصوت | اللهجة |
| --- | --- |
| `ar-SA-HamedNeural-Male` | سعودي، رجل |
| `ar-SA-ZariyahNeural-Female` | سعودي، امرأة |
| `ar-EG-ShakirNeural-Male` | مصري، رجل |
| `ar-EG-SalmaNeural-Female` | مصري، امرأة |

## النشر على يوتيوب

النشر التلقائي على القناة **ملغى نهائياً** بطلب صاحب القناة (2026-11-29): مولّد الحلقات (`mirai.py` و`generate.yml`) لا يرفع أي فيديو.
الرفع يتم فقط بموافقة صريحة من صاحب القناة لكل مقطع، عبر ملف في `publish/shorts/` (التفاصيل والروابط في `publish/shorts/README.md`).

## مهارة salam-skill: مونتاج "ضربة"

في `.claude/skills/salam-skill/` مهارة محفوظة لـ Claude Code تصنع فيديو عمودياً بأسلوب الكلمات المتحركة:
نص ثلاثي الأبعاد يظهر مع كل كلمة منطوقة، وقطع سريع بين خلفيات حمراء وسوداء وكريمية، وتعليق سعودي حماسي.
اطلبها من Claude باسمها (`salam-skill`) مع فكرة الفيديو، أو شغّلها يدوياً:

```bash
python3 .claude/skills/salam-skill/scripts/salam.py tts board.txt -o voice.mp3
python3 .claude/skills/salam-skill/scripts/salam.py make board.txt voice.mp3 -o out.mp4
```

الدليل الكامل (الأسلوب، الإلقاء، وصفة النص، صيغة الستوري بورد) في `.claude/skills/salam-skill/SKILL.md`.
