---
name: hyperframes
description: تحويل صفحة HTML (SVG + GSAP) إلى فيديو MP4/WebM/MOV شفاف/GIF بمحرّك HyperFrames من HeyGen (مفتوح المصدر Apache-2.0، مجاني، يعمل محلياً) — خط زمني GSAP متوقف يُصيَّر إطاراً إطاراً بلا تقطيع، مع lint وفحص قبل التصيير، وتصيير متوازٍ سريع. استخدمها متى أردنا حركة بالـ GSAP (توقيت ease/back/yoyo جاهز) لإعلان خمسات أو ملصق شفاف أو مقطع قصير، أو قال المستخدم «hyperframes»، أو مع مهارات html-anime-* (التي تكتب تركيبات HyperFrames).
---

# HyperFrames — HTML إلى فيديو (مثبّت ومُجرَّب)

**الإصدار:** `hyperframes@0.10.10` (npm، رخصة Apache-2.0، المستودع heygen-com/hyperframes). راجعتُ الحزمة قبل التثبيت: لا سكربتات تثبيت (postinstall)، والاتصال الخارجي الوحيد بالافتراض هو التتبّع (PostHog) — **نطفئه دائماً**.

## التشغيل (انسخ المتغيرات كما هي في كل أمر)
```bash
export DO_NOT_TRACK=1 HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_SKIP_SKILLS=1
export HYPERFRAMES_BROWSER_PATH=/opt/pw-browsers/chromium_headless_shell
export PUPPETEER_EXECUTABLE_PATH=/opt/pw-browsers/chromium_headless_shell
hyperframes init my-film --example blank --resolution portrait --non-interactive --skip-skills
hyperframes lint            # داخل مجلد المشروع: أخطاء التركيبة قبل التصيير
hyperframes render -o out.mp4 --quality delivery   # draft للمعاينة السريعة
```
- **استعمل `chromium_headless_shell` لا `chromium`:** نفس المقطع (6 ث) صُيِّر في **8.7 ث** بدل 49 ث (التقاط beginframe).
- إن لم يكن مثبّتاً (بيئة جديدة): `npm i -g hyperframes@0.10.10 --no-fund --no-audit` (مضاف لسكربت إعداد البيئة).
- صيغ أخرى: `--format webm|mov` (شفاف، للملصقات)، `--format gif`، `--fps 60`، `--start/--end` لمقطع جزئي.

## شكل التركيبة (الحد الأدنى)
```html
<div id="root" data-composition-id="main" data-start="0" data-duration="6" data-width="1080" data-height="1920">
  <svg id="scene" class="clip" data-start="0" data-duration="6" data-track-index="0" viewBox="…">…</svg>
</div>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<script>
  const tl = gsap.timeline({ paused: true });
  tl.to("#SaL", { rotation: 90, svgOrigin: "282 1205", duration: .45, ease: "back.out(1.6)" }, .3);
  window.__timelines["main"] = tl; tl.seek(0);
</script>
```
- كل عنصر على الخط الزمني: `class="clip"` + `data-start` + `data-duration` + `data-track-index` + **`id` ثابت** (وإلا تحذير lint).
- الخط الزمني **متوقف** (`paused:true`) ويُسجَّل في `window.__timelines[id]`؛ المحرّك يقفز لكل إطار بنفسه، فلا `setTimeout` ولا `requestAnimationFrame` ولا عشوائية بلا بذرة.
- لتدوير ذراع أو رأس حول مفصله في SVG: `svgOrigin:"x y"` بإحداثيات الرسم. الصوت: `<audio class="clip" data-start data-duration src>` داخل الجذر.

## مع سند وميراي (مثال مُجرَّب)
مولّد التركيبة: يقرأ `ads/characters/chars-v2.part.svg` (يُقسم عند `<!-- CHARS -->` إلى defs وشخصيات) ويضعهما في SVG واحد. المفاصل: أكتاف سند L(282,1205) R(462,1205)، ميراي L(642,1212) R(798,1212)؛ الرقبة S(370,1150) M(720,1150)؛ القدم y=1712. في GSAP: `rotation:90` على `#SaL` = الذراع أفقية للخارج (للرفع فوق الرأس زد حتى ~110 لا أكثر حتى لا تختفي اليد خلف الرأس).
- **قواعد القناة تبقى سارية:** بلا تعليق صوتي ولا كتابة في حلقات سند وميراي، الكاميرا أبعد ~35٪ (وسّع viewBox حتى لا تُقصّ الأيدي)، موسيقى خاصة مسجّلة في `ads/music-log.md`، ومبادئ `disney-principles` + `rossark-motion` (تحفّز، تأخّر الأطراف، خمول دائم).

## متى نختارها بدل محرّكنا (`rec_html_par.mjs`)؟
| HyperFrames | محرّكنا `seek(t)` |
|---|---|
| حركات GSAP جاهزة (ease، yoyo، stagger) بسرعة — إعلانات خمسات، شعارات، ملصقات WebM/MOV شفافة، GIF | الرقصات المبنية على تحليل librosa وخط الوضعيات (dance3/dance4) — تبقى عليه |
| lint يكشف الأخطاء قبل التصيير | تحكّم كامل بالرياضيات لكل إطار |

## ممنوع / مدفوع (لا نستعمله)
- `hyperframes templates` (Pro) و`billing` و`publish` وأي ميزة سحابية لـ HeyGen: **مدفوعة أو ترفع ملفاتنا لخوادمهم** — لا تُستعمل بلا إذن صريح.
- `init` بلا `--skip-skills` يثبّت مهارات خارجية تلقائياً: **ممنوع** (قاعدة الأمان)؛ مهاراتنا `html-anime-*` موجودة أصلاً.
- لا تستعمل `--skill` (يُرسل للتتبّع فقط).
- `init --audio/--video` يشغّل Whisper محلياً للتفريغ؛ نحن نستعمل faster-whisper عندنا، فمرّر `--skip-transcribe`.
