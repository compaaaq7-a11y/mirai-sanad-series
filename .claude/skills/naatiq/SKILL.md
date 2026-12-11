---
name: naatiq
description: «ناطق» — مهارتنا الخاصة لكرتون ثنائي الأبعاد (قصّ ولصق بطبقات PNG) يتكلّم أو يغنّي بمزامنة الشفاه من ملف صوتي، بالعربية (والإنجليزية)، محلياً ومجاناً بلا أي مفتاح. نسخة مطابقة لـ synctoon ومطوّرة عنه (ترسم شخصياته مطابقةً بكسلاً ببكسل). استعملها عند طلب كرتون ناطق أو أغنية بشخصيات ثنائية الأبعاد تحرّك أفواهها، أو شخصية جديدة من صور، أو تحليل فيديو مرجعي لنسخ أسلوبه.
---

# ناطق — كرتون ثنائي الأبعاد يتكلّم بالعربية

السكربتات في `scripts/` (Python + Pillow + ffmpeg؛ التوقيت بـ faster-whisper محلياً). بُنيت بعد دراسة synctoon
(`tools/synctoon`، GPL-3.0) وتطبيق التصميم الذي اقترحه هو نفسه في `docs/ASSET_FORMAT.md`، مع إضافات:

| synctoon | ناطق |
|---|---|
| صوت ElevenLabs مدفوع أو Gentle (إنجليزي فقط) | **faster-whisper محلي مجاني** يقرأ العربية واللهجات؛ ومع نص معروف (كلمات الأغنية) يطابقه كلمةً كلمة |
| g2p-en للإنجليزية فقط | **أفواه عربية** من الحروف والتشكيل (ب م=A، ف=G، ل=H، الألف=D، الضمة/الواو=F…) والإنجليزية كما هي |
| 8 طلبات لـ Claude/Gemini بمفتاح | قواعد مجانية ثابتة بالبذرة، أو `--llm` عبر أداة `claude` المحلية بلا مفتاح (طلب واحد) |
| CSV سطر لكل إطار، عشوائية وقت الرسم | `timeline.json` بمقاطع ترث ما قبلها + تعديلات (overrides) لأي إطار؛ لا عشوائية عند الرسم |
| شخصية واحدة لكل إطار | **عدة شخصيات معاً** (حوار أو جوقة) بمواضع ومسافة ظاهرة، والمستمع ينظر إلى المتكلّم |
| فيديو صامت ثم دمج الصوت يدوياً | الفيديو يخرج بالصوت مباشرة، مع تكبير كاميرا ناعم |

### ثلاث أفكار مأخوذة من pytoon (درسناه في 11 ديسمبر 2026؛ إنجليزي فقط فلم نعتمده)
1. **الإيماءة تتغيّر عند النَّفَس فقط**: بداية جملة جديدة = علامة ترقيم، أو صمت ≥ 0.35 ث، أو `"br": true` على آخر كلمة
   في الجملة. `align` يضعها تلقائياً في نهاية كل سطر من نص الكلمات (`--script`) وفي نهاية كل مقطع من whisper.
   ولا تتكرر إيماءة جملتين متتاليتين.
2. **ضبط الابن لكل وضعية**: نقطة التعليق في `anchors` تقبل `{"at":[x,y],"scale":1.1,"rot":-8,"mirror":false,"shift":[0,0]}`
   (التكبير رقم أو `[sx,sy]`، والدوران بالدرجات). يُطبّق حول مركز الجزء المرئي نفسه، فيبقى الفم مكانه على الوجه
   لرأس ملتفت أو مائل. مثال: `parts.head.assets.R.anchors.mouth`.
3. **بديلان لشكل الفم**: ملف `C_happy_2.png` بجانب `C_happy.png` يُعدّ بديلاً للشكل C؛ وحين يتكرر الشكل نفسه متتالياً
   يتناوب البديلان تلقائياً (`"mouth":"C:1"` في الخط الزمني للبديل الثاني) فلا يبدو الفم متجمّداً.

## ⛔ قواعد
- لسند وميراي: حلقاتهما ثلاثية الأبعاد بلا تعليق صوتي. لا تُستعمل «ناطق» معهما إلا بطلب صريح (مثل أغنية ثنائية الأبعاد)، وبشخصيات مبنية من رسم v2 الرسمي فقط، ومع **مسافة ظاهرة بين الشخصيات** (قاعدة 10 ديسمبر 2026).
- لا مفاتيح مدفوعة ولا رفع صوت لأي خدمة. لا نشر قبل موافقة المستخدم على المقطع النهائي.
- شخصيات synctoon الأربع وخلفياته (GPL-3.0) للتجربة والأعمال الأخرى؛ اذكر المصدر إن نُشرت.

## التجهيز (كل جلسة جديدة)
```bash
V=$SCRATCH/naatiq-venv; python3 -m venv $V
$V/bin/pip install -q pillow numpy faster-whisper g2p-en nltk
NLTK_ALLOW_PROXIED_URLOPEN=1 $V/bin/python -c "import nltk;[nltk.download(p,quiet=True) for p in ('averaged_perceptron_tagger','averaged_perceptron_tagger_eng','cmudict')]"
```
نموذج faster-whisper `medium` يكون عادةً في `~/.cache/huggingface` (من سكربت تجهيز البيئة)؛ شغّل بـ `HF_HUB_OFFLINE=1`.
إن لم يوجد: `--model small` (يحتاج تنزيلاً من huggingface)، أو `--no-asr` مع `--script` (توزيع زمني تقريبي).

## الاستعمال
```bash
N=.claude/skills/naatiq/scripts/naatiq.py
# خطوة واحدة: صوت (+ كلمات) ← words.json ← timeline.json ← video.mp4 بالصوت
HF_HUB_OFFLINE=1 $V/bin/python -W ignore $N make --audio song.mp3 [--script lyrics.txt] --language ar \
   --cast "شخصية1/character.json::at=150,160" --cast "شخصية2/character.json::at=1050,160::flip=0" \
   --backgrounds tools/synctoon/naatiq/backgrounds.json --background kitchen --out build/scene1
```
- `--cast مسار::speaks=0-12,30-41::at=x,y::flip=0` — من ينطق أي كلمات (فهارس في words.json)، وموضعه. بلا speaks تغنّي الشخصية كل الكلمات (جوقة).
- `--zoom 5-8:1.6` تكبير ناعم من الثانية 5 إلى 8. `--llm` تعابير وإيماءات يختارها Claude المحلي. `--seed` لتغيير الرمش والإيماءات.
- خطوات منفصلة: `align` ← راجع/صحّح `words.json` ← `plan` ← عدّل `timeline.json` ← `check` ← `render`.
- صور ثابتة للمراجعة: `render --timeline t.json --still 2,22.5 --frames-dir d`.

## الخط الزمني (المصدر الوحيد القابل للتعديل)
```json
{"fps":24,"frames":1345,"audio":"../song.mp3","backgrounds":"bgs.json",
 "scene":{"runs":[{"from":0,"to":1344,"layers":{"background":"kitchen"}}],"camera":[{"from":120,"to":192,"zoom":1.6,"ramp":12}]},
 "tracks":[{"character":"c1/character.json","stage":{"at":[150,160]},
   "runs":[{"from":0,"to":19,"layers":{"body":"standing/body33","head":"M","eyes":"happy_M","mouth":"X"}},
           {"from":20,"to":22,"layers":{"mouth":"A"}}],
   "overrides":[{"from":80,"to":82,"seq":{"eyes":["happy_blink_1","happy_blink_2","happy_blink_3"]}},
                {"from":41,"to":54,"layers":{"eyes":"worried_M"},"note":"تعديل يدوي"}]}]}
```
المقطع يذكر ما يتغيّر فقط ويرث الباقي. `mouth` شكل فم (A–H, X) يُختار بحسب `mouth_emotion`، و`C:1` للبديل الثاني، أو `@معرّف` لملف بعينه.

## الشخصية (character.json)
أجزاء متداخلة: جسم ← رأس ← عينان + فم. كل أصل PNG له `tags` (gesture / angle / emotion+gaze / blink / viseme+emotion)
ونقاط تعليق `anchors` لأبنائه، ومحور `pivot`، وصندوق `box` اختياري. مكان الابن = نقطة التعليق − المحور.
- **شخصية جديدة من صور**: رتّب PNG بالتسمية في `scripts/scaffold.py` ثم
  `python scaffold.py new مجلد --id اسم` ← اضبط `anchors` (رأس على الجسم، عينان وفم على الرأس) ←
  `python scaffold.py sheet مجلد/character.json لوحة.png` وراجع كل الأفواه والعيون والإيماءات بعينك.
  أقل ما يلزم: جسم واحد، رأس M، عينان happy_M مع رمش 1–3، أفواه A B C X.
- **شخصيات synctoon**: محوّلة في `tools/synctoon/naatiq/character_1..4` (+ 33 خلفية). أعد التحويل بـ
  `naatiq.py migrate-synctoon tools/synctoon/core/images tools/synctoon/naatiq`. وضع `"compose":"synctoon"` يرسمها
  مطابقةً لـ synctoon (فُحص: فرق صفر بكسل في 3 حالات).

## تحليل فيديو مرجعي لنسخ أسلوبه
استعمل مهارة `watch` (claude-video) لاستخراج صور ثابتة من الفيديو المرجعي، ثم استخرج منها: عدد أشكال الفم، وتكرار الرمش،
وتبدّل الإيماءات مع الجمل، وحركة الكاميرا؛ واضبطها في الشخصية (`blink`) والخط الزمني (`camera`، `overrides`).

## قبل التسليم
1. `check` بلا أخطاء. 2. صور ثابتة عند كلمات قوية (فم مفتوح، رمش، تبدّل شعور) ومسافة بين الشخصيات. 3. أرسل الفيديو للمراجعة، ولا تنشر قبل الموافقة.
