---
name: lahn
description: «لحن» — موسيقى وأغانٍ أصلية جديدة لكل عمل، محلياً ومجاناً بلا مفتاح ولا بطاقة رسوميات، بنموذج ACE-Step 1.5 (رخصة MIT). يغنّي بالعربية بوضوح مقبول، ويولّد عدة نسخ ثم يرتّبها بفحص آلي (وضوح الكلمات بـ whisper، الصمت الزائد، ارتفاع يوتيوب −14). استعملها عند طلب موسيقى خلفية لحلقة أو إعلان، أو أغنية أطفال بكلمات عربية، أو تنويع الموسيقى بدل التأليف البرمجي.
---

# لحن — موسيقى أصلية لكل عمل

بُنيت بعد دراسة حزمة claude-music (MIT، 11 ديسمبر 2026). لم نثبّت الحزمة نفسها: هي غلاف لـ ACE-Step يفترض بطاقة رسوميات
ونموذج لغة 1.7B. أخذنا منها الفكرة الأهم (ولّد عدة نسخ واختر بمقياس) ووصفة كتابة الوصف، وكتبنا مشغّلاً يعمل هنا على المعالج.

| | |
|---|---|
| المحرّك | ACE-Step 1.5 turbo، 8 خطوات، بلا نموذج لغة، نصف الدقة (bf16) |
| السرعة هنا (4 أنوية، 15 غ.ب) | ≈ 1 دقيقة لكل 30 ث موسيقى، + 6 ث تحميل مرة واحدة |
| الصوت | 48 كيلوهرتز ستيريو، مطبّع إلى −14 LUFS وذروة ≤ −1 |
| العربية | تُفهم: في التجربة التقط whisper معظم الكلمات من أفضل نسخة (72%) |
| الرخصة | الكود والنماذج MIT؛ الناتج ملكنا. اذكر «ACE-Step» في `ads/music-log.md` |

## ⛔ قواعد القناة (فوق كل شيء)
- **حلقات سند وميراي ثلاثية الأبعاد**: موسيقى فقط (`بلا --lyrics`) — لا غناء ولا كلام.
- **الأعمال الدينية**: بلا موسيقى إطلاقاً. لا تُستعمل «لحن» معها.
- **أغاني القناة الأساسية** يرسلها صاحب القناة؛ الأغنية المولّدة هنا نموذج يُعرض عليه، ولا تُنشر إلا بموافقته على المقطع النهائي.
- **لكل عمل موسيقى مختلفة**: وصف وطابع وبذرة جديدة؛ راجع `ads/music-log.md` قبل البدء وسجّل الوصف والبذرة بعده.
- لا مفاتيح، لا خدمات مدفوعة، لا رفع للصوت إلى أي خدمة.

## التجهيز (مرة لكل جلسة، ≈ 10 دقائق، ≈ 11 غ.ب)
```bash
W=$SCRATCH                                         # مجلد الجلسة المؤقت
bash .claude/skills/lahn/scripts/setup.sh $W       # ACE-Step + بيئة بايثون 3.12 + النماذج (بلا نموذج اللغة)
```
ملاحظات التجهيز (اكتُشفت بالتجربة): torch من PyPI بالزوج 2.10.0 تحديداً (غيره لا يتوافق مع torchaudio)؛ النماذج بروابط
huggingface العادية لأن خادم xet غير مسموح؛ المشغّل يتجاوز فحص نموذج اللغة ويحوّل لنصف الدقة وإلا نفدت الذاكرة.

## التوليد
```bash
L=.claude/skills/lahn/scripts/lahn.py
# موسيقى حلقة (بلا غناء)، 3 نسخ
$W/ace-venv/bin/python -I -W ignore $L gen --ace $W/ace --out build/music --name ep12 --seconds 90 --n 3 \
  --caption "playful children's cartoon music, marimba, ukulele, glockenspiel, light hand claps, cheerful, bouncy, clean studio production" \
  --bpm 116 --key "C major"
# أغنية بكلمات عربية
$W/ace-venv/bin/python -I -W ignore $L gen --ace $W/ace --out build/song --name park --seconds 60 --n 3 \
  --caption "children's song, cheerful female vocal, kids choir, marimba, ukulele, hand claps, bright, clean studio production" \
  --lyrics lyrics.txt --lang ar --bpm 112 --key "G major"
# ترتيب النسخ (بيئة فيها faster-whisper، مثل synctoon-venv)
HF_HUB_OFFLINE=1 $V/bin/python -I -W ignore $L check --lyrics lyrics.txt build/song/*.wav
```
يخرج `<الاسم>_s<البذرة>.wav` و`manifest.json` (الوصف، الكلمات، البذور، الارتفاع). لإعادة نسخة أعجبت المستخدم: `--seeds 77`.

## كتابة الوصف (caption) — بالإنجليزية
**الصيغة:** نوع + مزاج + آلات + صوت (أو instrumental) + إنتاج. 3–5 صفات تكفي، وكرّر المهم مرتين.
لا تكتب السرعة أو المقام في الوصف (استعمل `--bpm` و`--key`)، ولا تجمع أنواعاً متناقضة.

| طابع للقناة | وصف مقترح | bpm / مقام |
|---|---|---|
| مرح كرتوني | playful children's cartoon music, marimba, ukulele, glockenspiel, hand claps, bouncy | 112–120 / C أو G كبير |
| مغامرة | adventurous orchestral, pizzicato strings, flute, light percussion, curious, cinematic | 100–110 / D كبير |
| تهويدة/نوم | gentle lullaby, music box, soft harp, warm pads, dreamy, slow | 60–72 / F كبير |
| حزن رقيق | tender sad piano, soft strings, slow, emotional, intimate | 70–80 / A صغير |
| احتفال | festive kids party, brass, drums, claps, cheerful, energetic | 120–128 / Bb كبير |
| ألعاب | chiptune, 8-bit, square wave lead, bouncy, retro game | 128–140 / C كبير |
| شرقي للأطفال | arabic children's music, oud, qanun, darbuka, cheerful, bright | 100–112 / D كبير |

## الكلمات (لأغاني الأطفال)
- وسوم الأقسام: `[Verse]` `[Chorus]` `[Bridge]` `[Outro]`؛ سطر لكل جملة، 4–8 كلمات.
- **شكّل الكلمات** (التشكيل يحسّن النطق). كثافة الغناء ≈ 2–3 كلمات في الثانية؛ أقلّ أسلم.
- إن نطق كلمة خطأ: غيّر البذرة أو اكتبها كما تُلفظ.

## قبل التسليم
1. `check` على كل النسخ واختر الأعلى، ثم أرسلها للمستخدم ليستمع ويحكم (لا يكفي المقياس وحده).
2. سجّل في `ads/music-log.md`: «مولّدة: لحن/ACE-Step — الوصف، البذرة، bpm، المقام».
3. لا نشر قبل موافقة المستخدم على الفيديو النهائي.
