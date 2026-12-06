# «من مُشاهِد عابر إلى عميل دائم»: مخطط متحرك (نموذج خمسات #7)

أول عمل بمهارة `animated-svg` (انظر `.claude/skills/animated-svg/CHANNEL-AR.md`).
فيديو 1080×1920، مدته 29.5 ث، بتعليق فصيح (ar-SA-HamedNeural) وموسيقى «kalimba» جديدة.

| الملف | ما هو |
|---|---|
| `script.txt` | النص بالفصحى (7 جمل = 7 ضربات) |
| `voice.mp3` + `words.json` + `cues.json` | الصوت وتوقيت الكلمات والجمل |
| `animated-svg-funnel/index.html` | المشهد وخط GSAP الزمني وجسر المُخرِج (`seek`/`DURATION`/`engineReady`) |
| `score.json` ← `soundtrack.wav` | الموسيقى والمؤثرات ممزوجة تحت الصوت |
| `diagram-funnel.mp4` | النتيجة (ونسخة في `docs/khamsat/samples-motion/07-…`) |

**الضربات:**
1. السؤال، ويظهر «مشاهد عابر».
2. الإعلان: مكبّر صوت تنبض موجاته.
3. الصفحة: تُرسم أسطرها.
4. المحادثة: فقاعة «؟» ثم ردّ يكتب.
5. الطلب والدفع: علامة تحقق مع صوت عملات.
6. القلب ينبض، فيصير الرمز وردياً ويعود بالحلقة إلى الإعلان.
7. الرحلة كلها تدور، مع تدفّق على الأسهم وتراجع خفيف للكاميرا.

**الإخراج:**
`node .claude/skills/salam-skill/scripts/rec_html_par.mjs $PWD/animated-svg-funnel/index.html $PWD/diagram-funnel.mp4 29.5 4 $PWD/soundtrack.wav`
