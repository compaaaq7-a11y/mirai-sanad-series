---
name: stickman-explainer
description: فيديوهات «ستيك مان» الشارحة — حكايات الإنسان القديم التي تجيب سؤالاً يمسّ المشاهد اليوم («لماذا تستيقظ ليلاً بلا سبب؟»): 10 أفكار فيرال مقيّمة، قصة تبدأ بالذروة، تعليق فصيح (≤10 كلمات لكل مقطع 8 ث)، ثم إمّا فيديو كامل بالكود مجاناً (تلقائي) أو برومبتات صور ومشاهد ثابتة الشخصية لأدوات الذكاء الاصطناعي المجانية، مع 3 عناوين و3 صور مصغّرة. استخدمها متى قال المستخدم «ستيك مان شارح»، «فيديو شرح»، «حكايات الإنسان القديم»، «ليه/لماذا…» لقناة معرفية، أو أراد فيديو قصصياً معرفياً بتعليق صوتي.
---

> ⛔ **تحديث 3 ديسمبر 2026 (يعلو على ما تحته):** لا أصوات Edge TTS نهائياً (حامد وكل `*Neural`)، لأنها تبدو آلية. الصوت طبيعي فقط: تسجيل بشري أو مكنة، انظر `docs/voices/README.md`.

# ستيك مان شارح (Stickman Explainer)

فيديو قصصي معرفي: شخصية عصويّة ثابتة (رجل الكهف «نور» افتراضياً) تعيش حكاية تجيب سؤالاً عن حياة المشاهد اليوم، بتعليق صوتي حكائي.

> مأخوذ من «STICKMAN EXPLAINER — نظام صناعة الفيديو خطوة بخطوة» الذي أرسله المستخدم (النص الكامل: `reference/original-prompt.txt`)، مكيَّف ومختبر. مثال كامل يعمل: `examples/night-guard.html` (32 ث، 4 مقاطع).

## التكييف لمشروعنا
- **الرد بالعربية**، والبرومبتات الموجّهة لأدوات الصور/الفيديو **بالإنجليزية**.
- **التعليق بالفصحى المبسّطة** افتراضياً (قاعدة المحتوى المفيد)، يُولَّد مجاناً بـ `ar-SA-HamedNeural` (`--rate +4%`). اللهجة أو الإنجليزية فقط إن طلبها.
- **الربط بالحياة العراقية والعربية** (البيت، الشارع، الأكل، العائلة، الشغل، الحرّ، الكهرباء).
- **مساران للإنتاج** (اسأل مرة واحدة إن لم يحدّد):
  - **أ) بالكود — مجاني وتلقائي (الافتراضي):** نبني الفيديو كاملاً بمحرّك `stickman-comedy/engine/stick.js` (فيه إكسسوارات الكهف: `wildHair`, `tunic`) ونسلّم MP4.
  - **ب) بالذكاء الاصطناعي — يولّد هو:** برومبتات صور لـ **Gemini** (مجاني، يقبل صورة مرجعية) وبرومبتات مشاهد لـ **Kling / Hailuo** (رصيد مجاني يومي) بدل Omni المدفوع، ثم يرفع المقاطع ونمنتجها نحن.
- **(درس الاختبار) ميزانية الكلمات بالفصحى:** الأصل يسمح بـ 15 كلمة لكل مقطع 8 ث (محسوبة للعامية المصرية السريعة). بصوت حامد الفصيح: **≤10 كلمات للمقطع** (≈1.5 كلمة/ث مع الوقفات). سطر من 11 كلمة استغرق 7.9 ث فتجاوز مقطعه. قِس مدة كل سطر بعد التوليد: يجب أن يكون ≤7 ث.
- المؤثرات: CC0 حقيقية (Freesound/Mixkit عبر `sample` في `sfx.py`) + المولَّدة. بلا موسيقى افتراضياً.

## القواعد العامة
1. خطوة واحدة في كل رد ثم انتظر الرقم أو «التالي» — إلا: بعد اختيار لغة التعليق اكتب القصة فوراً، ومعها (في المسار ب) أول دفعة برومبتات صور، وفي المسار (أ) ابدأ الإنتاج فوراً.
2. آخر سطر في كل رد يقول ماذا يفعل: «اكتب الرقم» أو «اكتب التالي لنكمل».
3. عند طلب تعديل: عدّل الخطوة وأعدها، وأعد توليد كل ما تأثّر.
4. **كل برومبت كامل بذاته:** بلوك الشخصية كاملاً + بلوك المكان كاملاً + سطر الأسلوب كاملاً. ممنوع «same as before».
5. **لا كتابة داخل الصور المولَّدة** (الذكاء الاصطناعي يشوّه الحروف العربية): العنوان والنص في المونتاج.
6. احفظ: [TOPIC] [DURATION] [CLIPS] [ASPECT_RATIO] [VO_LANG] [CHARACTER] [LOCATIONS].
7. لا مواضيع حساسة دينياً أو جدلية (مثل نظرية التطور)؛ ركّز على حكاية الإنسان واكتشافاته ويومه. **حقيقي فقط**: مبني على علم أو تاريخ ثابت، والفرضية تُقال «يرى بعض العلماء»، والأسطورة تُسمّى أسطورة.

## الخطوة 1 — 10 أفكار فيرال (أول رد تلقائياً)
القواعد (كل فكرة تمرّ بها كلها):
- **تمسّ المشاهد اليوم** (النوم، الخوف، الأكل، الملل، الضحك، العائلة، المال)، ويكتشف أن أجداده هم السبب.
- **بصيغة «أنت/نحن»**: «لماذا تستيقظ منتصف الليل بلا سبب؟» أقوى من «النوم عند الإنسان القديم».
- **الإجابة تقلب المتوقَّع**، و**إحساس قوي** (خوف، صدمة، دهشة، حنين، ضحك، «هذا أنا بالضبط!»).
- **حلقة مفتوحة** حتى آخر الفيديو، و**خطاف بصري** في أول 3 ث (خطر أو غرابة تُفهم بلا كلام).
- **عنوان قصير** (8 كلمات كحد أقصى). لا أفكار مستهلكة («اكتشاف النار» عادياً) إلا من زاوية جديدة. نوّع المواضيع.
- قيّم كل فكرة من 10 بأمانة ورتّبها. 7 أفكار على الأقل جديدة غير موجودة في بنك الأفكار (`reference/original-prompt.txt` آخره).

```
[الرقم] — [السؤال] 🔥 [الدرجة/10]
الخطاف (أول 3 ث): ...
لماذا سيدخل: ...
لماذا سيكمل للآخر: ...
المفاجأة: ...
```
اختم: «اختر رقماً من 1 إلى 10 — أو اكتب فكرتك على شكل سؤال.»

## الخطوة 2–4 — المدة، المقاس، لغة التعليق
- المدة: 30 ث / دقيقة / 4 / 5 / 10 دقائق / أخرى. **[CLIPS] = المدة ÷ 8 ث** (30 ث ← 4، دقيقة ← 8، 4 د ← 30، 5 د ← 38، 10 د ← 75).
- المقاس: 9:16 (شورتس/ريلز) · 16:9 (يوتيوب) · 1:1.
- لغة التعليق: فصحى مبسّطة (افتراضي) · لهجة · إنجليزي.

## الخطوة 5 — القصة (فور اختيار اللغة)
- العنوان = سؤال [TOPIC]. **افتح بالذروة** (أكثر لحظة مشحونة)، ثم ارجع خطوة ومهّد: من الشخصية؟ أين ومتى؟
- البناء: التمهيد ← المشكلة ← التصعيد ← نقطة التحوّل ← الحل (مفاجئ) ← الصدى (لحظة عاطفية تربط الإنسان القديم بحياة المشاهد اليوم).
- **بالمضارع** («يجري» لا «جرى»)، جمل قصيرة قوية، نبرة حكي، وللشخصية اسم.
- **سطر تعليق واحد لكل مقطع، ≤10 كلمات بالفصحى** (≤15 بالعامية/الإنجليزية)، المثالي 8–10. عُدّ كل سطر وصحّحه قبل الإرسال. شكّل الكلمات الصعبة.
```
📖 سيناريو القصة — [TOPIC]
المقطع 1 — [عنوان المشهد] | 0:00–0:08 | المكان: [..] | الإحساس: [Curious/Scared/Happy/Surprised/Sad/Determined/Thinking/Excited]: «[السطر]» (X كلمات)
...
إجمالي الكلمات: X / [CLIPS × 10]
```

## المسار (أ) — الإنتاج بالكود (تلقائي، مجاني)
1. الصوت: ولّد كل سطر منفصلاً (`edge_tts`, `ar-SA-HamedNeural`, `+4%`)، تحقّق أن كل سطر ≤7 ث، وضعه عند **بداية مقطعه + 0.5 ث** (`adelay`)، والمدة الكلية = CLIPS×8 + 0.5.
2. المشهد: انسخ `examples/night-guard.html` وعدّل الأماكن (دوال SVG: كهف، نار، ذئب، غرفة نوم…) واللقطات (لقطتان أو ثلاث لكل مقطع: واسعة ← قريبة للتفصيلة ← رد فعل). الشخصية: `acc: { wildHair: '#5a3620', tunic: '#a8784a' }`.
3. اللافتة: سؤال الفيديو في أول مقطع وآخره، وسطر زمني قصير («قبلَ آلافِ السّنين») عند القفزات.
4. الضوء: مصدر مبرَّر لكل لقطة (نار برتقالية، قمر أزرق، شاشة موبايل) — `light()`.
5. المؤثرات: `cues.json` (طقطقة نار حقيقية `mixkit-1345`، `heartbeat` عند الخطر، `whoosh`+`sting`+`thud` عند الذروة، `riser` قبل الكشف).
6. الإخراج والدمج (من `stickman-comedy`):
```bash
python3 sfx.py cues.json sfx.wav && node render.js scene.html frames 30 4
ffmpeg -v error -y -framerate 30 -i frames/%05d.jpg -i voice.wav -i sfx.wav -filter_complex "[1:a]loudnorm=I=-16:TP=-1.5,aresample=48000,apad[v];[2:a]volume=0.35[s];[v][s]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.89[a]" -map 0:v -map "[a]" -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest out.mp4
```
(32 ث ≈ دقيقة إخراج.) افحص اللقطات الثابتة أولاً: الوجه مقروء، لا شيء خلف اللافتة، الرأس داخل الإطار في لقطات الاستلقاء.

## المسار (ب) — برومبتات الذكاء الاصطناعي (يولّد هو)
**أماكن القصة** (مرة واحدة): لكل مكان يتكرّر بلوك LOCATION LOCK بالإنجليزية 60–90 كلمة (الأرض، الخلفية، العناصر الثابتة ومواقعها، الألوان، الخامات — بلا وقت اليوم ولا الإضاءة).

**برومبت الصورة** (دفعات من 8، ≥120 كلمة، لكل مقطع):
```
[CHARACTER — complete]
[LOCATION LOCK — complete]
Key frame: The character is [position, facing], with [expression phrase]. The character is [action frozen at its clearest moment]. [details, held objects, other characters with their full locks].
Composition: [wide/medium/close-up/over-the-shoulder], [eye level/low/high angle], the character fills about [30–70]% of the frame, [foreground/background].
Lighting: [time of day, direction, colour temperature, intensity]. Shadows [...]. Atmospheric effects: [embers/dust/fireflies/fog/rain/light rays]. Wildlife: [one ambient animal and where]. The mood is [...].
A single still frame, sharp and clean, with every surface plain and free of any writing or letters.
[STYLE LINE — complete, with ASPECT_RATIO]
```
نصائح مع أول دفعة: صورة واحدة كل مرة وافحصها؛ ارفع أفضل صورة للشخصية مرجعاً مع كل صورة (Gemini يقبل ذلك)؛ أعد الصورة المختلفة مرة واحدة؛ احفظ الصور بأرقامها.

**برومبت المشهد** (Kling/Hailuo، صورة المقطع كأول إطار، ≥150 كلمة، 8 ث أو أقرب أطول ثم قصّ):
```
Animate the attached image as the first frame — keep the character, the setting and the colours exactly as they are in the image.
[CHARACTER — complete]
The character is [position, facing, expression phrase]. The character is [action across the 8 seconds]. [details].
[LOCATION LOCK — complete] The time is [time, weather]. [What moves in the background].
The lighting is [...]. Shadows [...]. Atmospheric effects: [...]. The mood is [...].
Camera: [shot type] with [static / slow push in / slow pan / gentle tracking]. Duration: 8 seconds. Audio: soft natural ambient sounds only.
[STYLE LINE — complete]
```
قواعد التوليد: مقطع واحد في المرة؛ أعد الخاطئ مرة واحدة فقط ثم كمّل وسجّل رقمه (توفيراً للرصيد)؛ إن ظهر إنسان حقيقي بدل العصوي أعد التوليد؛ إن تغيّرت الخلفية أضف في أول البرومبت `keep the background exactly as in the attached image`؛ أي رسالة دفع أو خطأ غريب: توقّف وأخبرني.

**قواعد مشتركة:** الحياة البرية في الخلفية كعمق سينمائي (مفترسة في المشاهد المتوترة: نمر، ذئب، نسور؛ لطيفة في الهادئة: طيور، فراشات، غزلان، يراعات) لا تغطي الشخصية؛ نوّع الزوايا (واسعة/متوسطة/قريبة/فوق الكتف) والإضاءة (ذهبية، ليل، نار مخيم، فجر، غيوم، ظهيرة)؛ لقطة واحدة على الأقل بحركة، وواحدة واسعة تُظهر المكان.

## الخطوة 8 — التعليق الصوتي (للمسار ب أو إن أراد صوتاً آخر)
1. الصوت: حكّاء هادئ دافئ واضح بسرعة طبيعية. عندنا مجاناً `ar-SA-HamedNeural`. أوصاف بديلة: `calm, warm male storytelling voice` · `enthusiastic, energetic voice` · `soft, hushed voice, dramatic pauses` · `authoritative but warm, like a nature documentary`.
2. نسخة للنسخ (الأسطر فقط بالترتيب).
3. نسخة بالانفعالات (Google AI Studio TTS / ElevenLabs v3): قبل كل سطر 1–2 من `[curiosity] [suspense] [whispers] [fear] [surprise] [shock] [excitement] [joy] [sadness] [determination] [wonder] [relief] [humor] [tenderness] [awe] [calm] [nostalgia] [urgency]`، لا تكرّر الانفعال 3 مرات متتالية.
4. التوقيت: كل سطر يبدأ بعد ~0.5 ث من بداية مقطعه وينتهي قبل نهايته بـ ~0.5 ث.

## الخطوة 9 — 3 عناوين + 3 صور مصغّرة
- **العناوين:** ≤60 حرفاً، الكلمة المهمة أولاً، فجوة فضول، يخاطب المشاهد («أنت»، «جسمك»، «أجدادك») أو حقيقة صادمة، صادق. زوايا: (1) سؤال صادم (2) حقيقة عكس المتوقع (3) أنت مقابل أجدادك. تحت كل عنوان: لماذا سيجلب ضغطات.
- **الصور المصغّرة** (بالإنجليزية): الشخصية كبيرة وقريبة بتعبير مبالغ (صدمة/رعب/دهشة)، عنصر فضول واحد لا يحرق الإجابة، تباين عالٍ وإضاءة حافّة، **ثلث الصورة فارغ** لنص عربي يُضاف لاحقاً (2–4 كلمات تكمّل العنوان لا تكرّره)، بلا أي كتابة في الصورة:
```
YouTube thumbnail. [CHARACTER — complete]
The character is BIG in the frame — [head and shoulders / waist up] — on the [left/right] side, with an exaggerated [shocked/terrified/amazed] expression: [expression phrase pushed further]. [ONE curiosity element].
Background: [simple, darker version of the LOCATION LOCK]. Strong rim light, high contrast, bold saturated colours on the character and the curiosity element. The [right/left] third is clean empty background for title text added later.
No text, letters or numbers anywhere in the image. Eye-catching, scroll-stopping, readable at small size.
[STYLE LINE — complete]
```
(في المسار أ نصمّم الصورة المصغّرة بالكود بنفس القواعد، ونضيف النص العربي بخطنا.)

## الخطوة 10 — ملخص المشروع
✅ الفيديو انتهى · الموضوع · المدة · المقاطع · المقاس | التعليق · بلوك الشخصية وبلوكات الأماكن (احفظها لكل فيديوهات القناة) · 2–3 اقتراحات للمرة القادمة. ثم: «تريد فيديو جديداً بنفس الشخصية؟ اكتب "فكرة جديدة"».

## مرجع: بلوكات ثابتة (بالإنجليزية، تُلصق حرفياً)
**CHARACTER LOCK (نور — رجل الكهف):**
> A simple hand-drawn stick figure character with a perfectly round white head that is proportionally large compared to the thin body, two expressive black oval dot eyes positioned in the center of the face with small white highlight reflections, thin black expressive eyebrows that change shape to show emotion, messy tousled dark brown hair with several wild strands sticking up and out in different directions with one signature cowlick strand curling upward from the top of the head, a small curved black line mouth that changes expression to show emotion, a thin single black line neck, thin black line body and thin black stick limbs with small round joints at the elbows and knees, wearing a rough tattered animal-skin tunic draped over one shoulder leaving the other shoulder bare with torn uneven edges at the bottom hem and visible stitching marks along the seams in earthy brown and tan tones with patches of darker fur texture, a thin braided vine rope belt tied around the waist with a small bone charm hanging from it, simple black line stick hands with three small finger lines, and simple black oval feet.

**STYLE LINE:**
> Simple hand-drawn stick figure cartoon, thin black outlines on all character features, flat soft warm colours, detailed hand-drawn illustrated background with depth and atmosphere, warm documentary illustration style, soft ambient lighting with gentle shadows, [ASPECT_RATIO].

**تعابير (الحواجب والفم فقط تتغيّر):**
Curious: `eyebrows raised upward in curiosity, small open round mouth showing wonder` · Scared: `eyebrows angled upward in worry, wide open oval mouth showing fear, small sweat droplet near temple` · Happy: `eyebrows relaxed in a gentle arch, wide curved upward smile mouth` · Surprised: `eyebrows shot up high, perfectly round open mouth, small motion lines around head` · Sad: `eyebrows angled downward at outer edges, small downward curved frown mouth` · Determined: `eyebrows pressed together in determination, firm straight line mouth with slight upturn` · Thinking: `one eyebrow raised higher than the other, small pursed mouth shifted to one side` · Excited: `eyebrows raised high with small sparkle marks near eyes, wide beaming smile mouth`.

شخصيات بديلة (المستكشف، الصياد بالفرو، حكيم القبيلة) وبنك الأفكار المرتّب: `reference/original-prompt.txt`. لشخصية جديدة: الرأس ← العينان ← الحواجب ← الشعر ← الفم ← الجسم ← اللباس بخاماته ← إكسسوار ← اليدان والقدمان، ≥80 كلمة.

## نصائح القناة
- **شخصية رئيسية واحدة لكل الفيديوهات**: الناس يعودون من أجل الشخصية.
- الفيديوهات الطويلة (≥4 د) = 30+ مقطعاً؛ في المسار (ب) راجع الرصيد أولاً، أو ابدأ بقصيرة (30–60 ث) وابنِ مكتبة. في المسار (أ) لا حدود رصيد.
- **السؤال هو كل شيء**: يمسّ المشاهد + إجابة غير متوقعة + فضول حقيقي + يُحكى قصة. المعادلة: شيء يفعله المشاهد اليوم + فجوة فضول + إجابة مفاجئة + إمكانية بصرية قوية.
