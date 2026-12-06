# تكييف المخرج الذكي لقناة «سند وميراي» — اقرأه قبل dramaturgy.md في أي عمل لنا

> إضافة خاصة بمشروعنا فوق مهارتي `ai-video-director` و`ai-image-prompts` (المصدر: Serge Shima، CC BY 4.0).
> حين يتعارض شيء في المهارة الأصلية مع هذا الملف أو مع `CLAUDE.md` — **هذا الملف يفوز**.

## 1. قواعد القناة التي تتقدّم على المهارة

| قاعدة المهارة الأصلية | عندنا |
|---|---|
| حوار وتزامن شفاه (Kling 3.0 / Veo) | **حلقات وشورتس سند وميراي بلا كلام إطلاقاً**: لا حوار ولا تعليق ولا همهمة. الحركة والتعابير تحكي. الصوت = موسيقى + مؤثرات مرتبطة بالحركة فقط. |
| macro insert / ECU / close-up لزيادة الضغط | **الكاميرا أبعد بـ35٪**: الافتراضي wide أو full-body، 24–28mm، الشخصيتان كاملتان بمساحة فوق الرأس. «لقطة التفصيلة» تصير medium-wide يبقى فيها جسد الشخصية ظاهراً بجانب الشيء. لقطة قريبة واحدة كحد أقصى في الحلقة كلها، وللذروة العاطفية فقط. |
| Banned on-screen text stays a prop | **لا كتابة على الشاشة إطلاقاً** في الحلقات: لا لافتات ولا حروف ولا أرقام. في كل برومبت: `no text, no letters, no signage, no captions, no logos`. |
| الصوت المدمج في المولّد | **نولّد صامتاً** (Audio off / بلا native audio) ونركّب موسيقانا ومؤثراتنا من `ads/sfx-library/` بعد مراجعة `ads/music-log.md`. نكتب سطر Sound في البرومبت فقط لضبط الإيقاع (المهارة تقول إن وصف الصوت يبني الإيقاع حتى لو لم يولَّد). |
| اللغة الإنجليزية للبرومبت | البرومبت بالإنجليزية (أفضل للمولّدات)، والشرح والسيناريو للمستخدم بالعربية. الإعلانات: التعليق بالفصحى عبر `scripts/tts.py` (`ar-SA-HamedNeural`) **لا** عبر صوت المولّد، والنص العربي على الشاشة يُضاف في المونتاج بخط Scheherazade New لأن المولّدات تشوّه الحروف العربية. |
| أي مدة وأي نسبة | 9:16 عمودي، 1080×1920. أول ثانية خطّاف (حركة/مفاجأة)، **والصورة الأخيرة تلتفّ على الأولى** (هذا «تكرار طلبه الموجز» بلغة `retention.md` — يبقى ولا يُحذف). |
| أي نبرة | محتوى أطفال: لا خطر حقيقي ولا عنف ولا خوف حادّ. «العقبة» مضحكة أو لطيفة (طائرة ورقية لا تطير، قطة تسرق الكرة). `madeForKids: true`. |

## 2. الهوية — كتلة الشخصيتين (انسخها حرفياً في بداية كل برومبت)

مصدر الحقيقة: `ads/characters/sanad-mirai-v2.svg`. ارفعه كصورة مرجعية (حوّله PNG) بدور صريح. **لا تُرفع صور الطفلين الحقيقيين لأي مولّد أبداً.**

```text
[Character A: Sanad — small cartoon boy, round face, big dark eyes, wavy brown hair with one curl falling on the forehead, beige knitted sweater vest with a V-neck and a small teddy-bear patch over a red-and-cream plaid shirt, brown corduroy trousers, white sneakers. Thick white sticker outline around his whole body.]
[Character B: Mirai — small cartoon girl, round face, big dark eyes, curly brown hair in two pigtails each tied with two small yellow beads, cream knitted hooded cardigan with dark-brown buttons, slim dark-gray leggings, tiny gold stud earrings. Thick white sticker outline around her whole body.]
Reference role: Character A corresponds to Image 1 left figure, Character B to Image 1 right figure — use only their appearance, hairstyle and clothing. Do not use the image background.
```

قواعد: اذكر الكتلة كاملة في **كل** توليد (المولّد بلا ذاكرة — U7). شخصية واحدة من كل نوع في الكادر. لا تغيّر الملابس بين اللقطات إلا إن طلب السيناريو ذلك صراحة.

## 3. الأسلوب — «ورقٌ ونور» كـ Style DNA (طريقة poster-illustration.md)

1. **Core look:** a living paper-cut diorama lit by warm lamplight — a handmade picture book you could touch.
2. **Material language:** layered cut paper (3–4 depth layers) with thin dark edges and soft drop shadows between layers, matte cream paper grain, halftone dots at the bottom of each layer, characters as die-cut stickers with a thick white border, a slightly wobbly ink line.
3. **Structural rule:** the paper layers ARE the world (hills, trees, sky are separate cut sheets at different depths); the camera glides slowly so layers parallax at different speeds. Paper is not a frame or filter on top of a normal 3D render.
4. **Color direction:** default daylight — cream sky `#f6ecd8`, hills `#7fc97f`/`#5aa95a`, sand `#f2c77a`, warm light `#ffcf7a`, ink `#2b1d14`. Alternative night — purple `#2a2457`/`#1d1940` with golden lanterns `#ffd27a`.

**Reject Checklist (الخاص بنا، إضافة لقائمة المهارة العامة):**
- صار الرسم ثلاثي الأبعاد لامعاً (Pixar-like) أو واقعياً بدل الورق المقصوص.
- اختفى الإطار الأبيض حول الشخصيتين أو صار توهّجاً.
- ظهرت أي كتابة أو حروف أو أرقام أو شعار.
- تغيّر لون شعر/ملابس أحدهما أو اختفت الضفيرتان والخرزات الصفراء أو صدرية سند.
- الكاميرا قريبة جداً (وجه يملأ الكادر) أو تقطع الأقدام في لقطة عرض.
- فم مفتوح يتكلم (يوحي بحوار) — نريد تعابير بلا كلام.
- المزاج صار مظلماً/مخيفاً (المولّدات تزيد التباين لأنها تراه «جودة»).

## 4. معادلة حلقتنا ← أدوات المهارة

حلقة سند (25–35 ث): **مشكلة ← محاولة مضحكة ← فكرة ← حل ← درس** = **Arc 1 (سلسلة سببية)** من `patterns-and-genres.md` §4.

| حلقتنا | خريطة الإيقاع (dramaturgy §10، مضغوطة لـ30 ث) | وظيفة اللقطة |
|---|---|---|
| خطّاف (0–2 ث) | Hook — المشكلة على الشاشة فوراً | Establish + Pressure |
| المحاولة المضحكة (2–12 ث) | Pressure | Pressure / Reaction |
| الفكرة (12–17 ث) | **Crack** — تفصيلة تكسر الموقف (لا تحذفها) | Detail (medium-wide) + Shift |
| الحل (17–24 ث) | Acceleration → **Impact** (وقفة قصيرة قبلها) | Impact |
| الدرس والالتفاف (24–30 ث) | Aftermath — الصورة الأخيرة تطابق الأولى | Exit |

**المراسي الخمس** (§13) تُكتب قبل أي برومبت: عاطفة واحدة، موتيف بصري واحد، شيء واحد (anchor object)، كسرة واحدة، صورة أخيرة واحدة.

**قانون التفاصيل الثلاث** عندنا: ضغط البيئة = ضوء/طقس ورقي (ريح تحرّك طبقة العشب، غيمة ورقية تحجب الشمس)؛ الفعل الجسدي = تعبير الكرتون بالجسد كله (كتفان يهبطان، قدم تدبّ، يدان على الخصر)؛ الموتيف = شيء يتكرر ونسمعه في مؤثراتنا (رنّة الجرس، شرارات «الكوكبة» الذهبية — حركة التوقيع في الذروة).

## 5. مولّدات مجانية (تفضيل المستخدم: المجاني أولاً)

- **فيديو:** Kling (رصيد يومي مجاني في klingai.com — تحقّق من الحصة الحالية قبل الوعد)؛ اقرأ `kling.md` §3 لصيغة الشخصيات المعنونة وتعدد اللقطات، و§10 للصورة←فيديو. أطفئ الصوت المدمج.
- **صور (إطارات مرجعية / Keyframes):** Nano Banana عبر تطبيق Gemini (مجاني بحدود يومية) → `ai-image-prompts` + `nano-banana.md`. الإطار المرجعي هو أول إطار مقفل، ثم نحرّكه في Kling (animatic-keyframes.md).
- **البديل المجاني تماماً دائماً:** محرّكنا (SVG + seek(t)) بأسلوب «ورقٌ ونور». المهارة هنا تبقى مفيدة لهذا أيضاً: لوحة القصة (Format C) وقانون التفاصيل وفحص الرواج تنطبق على أي محرّك.
- لا اشتراك مدفوع إلا كخيار أخير مع ذكر التكلفة.

## 6. المهارات الشقيقة
- `cinematic-director` (MIT): لوحة المخرج (Director's book) وجملة «الأطروحة البصرية» القابلة للتصوير، الحجب قبل الكادر، «كل فعل له حالة نهاية»، وبوابة الجودة قبل التوليد (≥ 80/100 في `assets/qc-checklist.md`). لحلقاتنا: نوع **Animation-styled** (تحضير ← فعل ← استقرار، الوضعية تُقرأ كظلّ أسود) مع عقد **Social vertical** البنيوي (خطّاف بالصورة لا بالنص).
- `references/intent-map.md` + `scripts/direct_prompt.py`: نيّة ← لقطة، ويرفض الكلمات الكسولة تلقائياً (مطوّر من cinema-director، MIT).

## 7. ترتيب العمل عندنا

1. هذا الملف ← 2. `dramaturgy.md` ← 3. `universal-rules.md` ← 4. `kling.md` (أو المحرّك المحلي) ← 5. `retention.md` (لأن حلقاتنا > 15 ث) ← 6. `disney-principles` و`rossark-motion` للحركة ← 7. فحص §15 + §11 + Reject Checklist أعلاه، ثم التسليم بلوحة Format C بالعربية وبرومبتات إنجليزية جاهزة للنسخ.

الأمثلة المطبَّقة تُحفظ في `ads/ai-director-*/`.
