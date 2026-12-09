# برومبتات الفيديو بالذكاء الاصطناعي (محفوظة بطلب صاحب القناة)

تُستعمل في أدوات توليد الفيديو (OpenArt وغيرها)، أو مرجعاً لأسلوب الحركة في حلقاتنا ثلاثية الأبعاد.
تُنسخ كما هي بالإنجليزية لأن الأدوات تفهمها أفضل.

> **قرار صاحب القناة (9 ديسمبر):** اللقطات القريبة والواقعية مسموحة متى استدعت حاجة المشهد، حتى داخل حلقات سند وميراي. قاعدة «الكاميرا بعيدة» تبقى هي الأصل، وهذه استثناءات عند الحاجة.

## الفهرس

> عند إضافة برومبت جديد: أضفه هنا في الجدول وفي القوائم الثلاث تحته.

| # | الأسلوب | الحركة | المزاج | نصنعه بالكود مجاناً؟ |
|---|---|---|---|---|
| 1 | ثلاثي الأبعاد (بيكسار) | مشي | مبهج | لا |
| 2 | رسم مسطّح، ظلّ | قفز | فرح | نعم |
| 3 | ثلاثي الأبعاد (بيكسار) | مشي | مبهج | لا |
| 4 | ثلاثي الأبعاد | قفز | حماس | لا |
| 5 | واقعي سينمائي، ظلّ | قفز | فرح وحنين | لا |
| 6 | واقعي، ظلّ | مشي | هادئ | لا |
| 7 | رسم متّجهي مسطّح | قفز وضحك | مرح | نعم |
| 8 | ألوان مائية | ركض | حالم | جزئياً |
| 9 | واقعي (لقطة قريبة) | قفز في الماء | مرح | لا |
| 10 | واقعي (لقطة متوسطة) | ضحك | كوميدي | لا |
| 11 | ثلاثي الأبعاد سينمائي | استكشاف | سحري | لا |
| 12 | ثلاثي الأبعاد (جودة استوديو) | قفز | فرح | لا |
| 13 | موشن جرافيك 2.5D | صعود درج | ملهم | نعم |
| 14 | ورق مقصوص («ورقٌ ونور») | قفز | سحري ودافئ | نعم |
| 15 | أنمي مرسوم يدوياً | وقوف وتأمّل | حنين | جزئياً |
| 16 | موشن ديزاين متّجهي | ركض | حيوي | نعم |

**حسب الأسلوب:**
- ثلاثي الأبعاد: 1، 3، 4، 11، 12
- رسم مسطّح ومتّجهي وموشن: 2، 7، 13، 16
- واقعي: 5، 6، 9، 10
- فنّي (ورق، ألوان مائية، أنمي): 8، 14، 15

**حسب الحركة:**
- مشي: 1، 3، 6، 13
- قفز: 2، 4، 5، 7، 9، 12، 14
- ركض: 8، 16
- ضحك: 7، 10
- هادئ أو تأمّل: 11، 15

**حسب الاستعمال:**
- خطّاف أول ثانية: 3، 9، 12، 16
- فرحة نهاية حلقة الإنقاذ: 2، 4، 12، 14
- إعلانات خمسات: 7، 11، 13، 16
- هادئ قبل النوم أو اقتباس أو أنشودة: 6، 15
- الأقرب لشكل قناتنا: 14 (ورقٌ ونور)، ثم 1 و3 و12 (ثلاثي الأبعاد مثل حلقات الإنقاذ)

## 1) طفل يمشي في حديقة مشمسة (من الخلف، بلا وجه)

```
3D Pixar style animation of a happy child walking in a sunny park, seen from behind, no face visible, bright colors, smooth motion
```

- **الاستعمال:** لقطة افتتاحية أو انتقالية، ومرجع لحركة المشي في الحلقات.
- **لماذا من الخلف وبلا وجه:** يحفظ الخصوصية ويُبقي الشخصية عامة.
- **أضفه حسب الحاجة:** `vertical 9:16` للشورتس. لسند أو ميراي، أضف وصف الزيّ من `CLAUDE.md`.

## 2) طفل يقفز فرحاً، ظلٌّ على سماء الغروب (رسم مسطّح)

```
2D flat illustration animation of a child jumping with joy, silhouette against a sunset sky, joyful atmosphere
```

- **الاستعمال:** لحظة الفرح في نهاية الحلقة بعد نجاح الإنقاذ، أو خاتمة الشورت، أو ملصق متحرك لمنشور المجتمع.
- **لماذا ظلّ (silhouette):** لا وجه ولا تفاصيل، فيحفظ الخصوصية، والشكل وحده يقرأ الفرح بوضوح.
- **أضفه حسب الحاجة:** `vertical 9:16` و`seamless loop` للملصقات.

## 3) طفل بحقيبة ظهر صغيرة يمشي في ممرّ حديقة مشمس (الكاميرا تتبعه من الخلف)

```
3D Pixar style animation of a cute child with a small backpack walking happily down a sunny garden path, camera following from behind, no face visible, vibrant colors, cinematic lighting, smooth motion.
```

- **الاستعمال:** افتتاحية حلقة إنقاذ (الطفل في طريقه قبل أن يكتشف الحيوان العالق)، أو انتقال بين مشهدين، أو بداية حلقة عن المدرسة والرحلات.
- **ميزته عن البرومبت 1:** حقيبة الظهر تعطي قصة (ذاهب إلى مكان)، والكاميرا التي تتبعه تشدّ المشاهد من أول ثانية.
- **أضفه حسب الحاجة:** `vertical 9:16`، وتبقى الكاميرا بعيدة قليلاً حسب قاعدة «بلا زوم».

## 4) طفل يقفز بذراعين مرفوعتين في غرفة نوم ملوّنة (من الخلف تماماً)

```
3D animated scene of a cheerful kid jumping up and down with arms raised in excitement, viewed strictly from behind, colorful bedroom background, soft lighting, 60fps.
```

- **الاستعمال:** لحظة حماس داخل البيت (وصول هدية، خبر سعيد، بداية العطلة)، أو ردّ فعل الفرح بعد نجاح الإنقاذ في مشهد داخلي.
- **ميزته:** `strictly from behind` يضمن ألا يظهر الوجه أبداً، و`60fps` يجعل القفز ناعماً.
- **أضفه حسب الحاجة:** `vertical 9:16`. إن رفضت الأداة 60fps فاحذفها.

## 5) ظلّ طفل يقفز فرحاً في حقل مفتوح وقت الغروب الذهبي (سينمائي واقعي)

```
Cinematic silhouette video of a young child jumping joyfully in an open field during golden hour sunset, warm orange sky, lens flare, no facial features visible, realistic motion.
```

- **الاستعمال:** خاتمة عاطفية أو لقطة «لحظة الحرية» في مقطع ملهم، أو خلفية لإعلان أو اقتباس، أو نهاية حلقة طويلة.
- **الفرق عن البرومبت 2:** ذاك رسم مسطّح كرتوني، وهذا تصوير سينمائي واقعي بوهج العدسة (`lens flare`) وحركة طبيعية.
- **ملاحظة:** واقعيّ لا كرتوني، ويُستعمل مع أي عمل متى استدعت الحاجة. أضف `vertical 9:16` للشورتس.

## 6) ظلّ طفل يمشي على شاطئ البحر عند الغسق (لقطة واسعة هادئة)

```
Wide shot silhouette of a child walking along the beach shore at dusk, gentle waves, calm atmosphere, dark figure against a pastel sky, smooth camera movement.
```

- **الاستعمال:** مقطع هادئ قبل النوم، أو خلفية لدعاء أو اقتباس أو حكمة، أو لحظة تأمّل في نهاية حلقة.
- **ميزته:** لقطة واسعة (`Wide shot`) تناسب قاعدة «الكاميرا بعيدة بلا زوم». المزاج هادئ لا حماسي، عكس برومبتات القفز.
- **ملاحظة:** واقعيّ مثل البرومبت 5، ويُستعمل متى استدعت الحاجة. أضف `vertical 9:16` للشورتس.

## 7) طفل يقفز ويضحك فرحاً بزاوية جانبية خلفية (رسم متّجهي مسطّح، خلفية باستيل)

```
2D flat vector animation of a happy kid jumping and laughing with joy, viewed from a side-back angle so face is hidden, minimalist pastel background, playful and energetic movement.
```

- **الاستعمال:** ملصق متحرك لمنشور المجتمع أو واتساب، أو نهاية شورت مرحة، أو عنصر في إعلانات خمسات بخلفية نظيفة.
- **ميزته:** الزاوية الجانبية الخلفية (`side-back angle`) تُظهر حركة الجسم كلها مع إخفاء الوجه. والخلفية البسيطة يسهل قصّها بخلفية شفافة عبر `character-animation`.
- **الفرق عن البرومبت 2:** ذاك ظلّ على الغروب، وهذا شخصية ملوّنة على خلفية باستيل. أضف `vertical 9:16` أو `seamless loop` حسب الاستعمال.

## 8) طفل يركض خلف بالونات ملوّنة في مرج (ألوان مائية حالمة، من الخلف)

```
Watercolor 2D animation of a child running playfully chasing colorful balloons in a meadow, seen from behind, soft dreamy aesthetic, fluid animation.
```

- **الاستعمال:** مقطع عن عيد ميلاد أو فرحة العيد، أو افتتاحية حالمة لقصة، أو خلفية لأغنية أطفال هادئة.
- **ميزته:** أسلوب الألوان المائية (`Watercolor`) جديد على قناتنا، ويناسب قاعدة «لا تكرّر قالباً». والبالونات تعطي حركة وهدفاً يتبعه نظر المشاهد.
- **أضفه حسب الحاجة:** `vertical 9:16`. يمكن أن يصير بطاقة أسلوب جديدة في `style-library` إن نجح.

## 9) لقطة قريبة من الركبتين إلى الأسفل: طفل بجزمة مطر صفراء يقفز في بركة ماء (واقعي)

```
Close-up shot from the knees down of a child wearing yellow rain boots jumping playfully in a water puddle, water splashes, sunny day after rain, realistic style.
```

- **الاستعمال:** خطّاف أول ثانية (رذاذ الماء يشدّ النظر فوراً)، أو مقطع عن المطر والشتاء، أو إعلان لمنتجات أطفال.
- **ميزته:** يحفظ الخصوصية تماماً لأن الوجه خارج الإطار أصلاً، ورذاذ الماء مع المؤثر الصوتي (`splash` من Openverse) لحظة قوية.
- **ملاحظة:** لقطة قريبة وواقعية، وتُستعمل بالطول الذي يحتاجه المشهد، ومع أي عمل (حتى حلقات سند وميراي) متى استدعت الحاجة.

## 10) لقطة متوسطة من الكتفين إلى الأسفل: طفل يضحك من قلبه ويداه على بطنه (قميص أصفر)

```
Medium shot from the shoulders down of a child laughing heartily, hands on belly, shaking with laughter, wearing a bright yellow t-shirt, blurred colorful background, natural lighting.
```

- **الاستعمال:** ردّ فعل كوميدي بعد موقف مضحك، أو خاتمة مقطع نكتة أو ستيك مان، أو لقطة «الضحك معدٍ» تشجّع على المشاركة.
- **ميزته:** الضحك يُقرأ من الجسد وحده (اليدان على البطن واهتزاز الكتفين) بلا وجه، وهذا درس مفيد لتعابير سند وميراي أيضاً (مبدأ «المبالغة» في `disney-principles`).
- **تنبيه:** الإطار يبدأ من الكتفين، فتأكّد في النتيجة أن الذقن والفم لا يظهران. أضف `face not visible, cropped below the chin` إن ظهر الوجه. واقعيّ، ويُستعمل متى استدعت الحاجة.

## 11) طفل يستكشف مكتبة سحرية بكتب طائرة متوهّجة (ثلاثي الأبعاد بجودة الأفلام السينمائية، الكاميرا تتبعه من الخلف)

```
High-end 3D animation in the style of modern feature films, tracking shot from behind a young child exploring a whimsical library with floating glowing books, volumetric god rays, shallow depth of field, subsurface scattering, Octane render, 8k resolution, smooth cinematic camera movement, face completely hidden.
```

- **الاستعمال:** افتتاحية حلقة عن القراءة والمعرفة، أو مقطع «عودة إلى المدرسة»، أو مقدّمة قصة خيالية، أو خلفية فاخرة لإعلان مكتبة أو متجر كتب في خمسات.
- **ميزته:** أغنى برومبت في الملف، فيه أشعة ضوء حجمية (`volumetric god rays`) وعمق ميدان ضحل ومكان سحري، فيبهر من أول ثانية.
- **ملاحظة:** كلمات الجودة التقنية (`Octane render`، `8k`، `subsurface scattering`) ترفع الإتقان في أغلب الأدوات، لكن الأدوات المجانية لا تُخرج 8k فعلاً، وقد تزيد التكلفة في الأدوات المدفوعة. إن لم تُفِد فاحذفها. أضف `vertical 9:16` للشورتس.

## 12) طفل يقفز فرحاً بين أوراق الخريف الملوّنة (زاوية منخفضة من الخلف، جودة استوديو)

```
Studio-quality 3D character animation of a child leaping joyfully through colorful autumn leaves, viewed from a low-angle back perspective, dynamic motion blur, rich fabric textures, warm rim lighting, Unreal Engine 5 aesthetic, fluid 60fps animation, no facial features visible.
```

- **الاستعمال:** مقطع عن فصل الخريف، أو لحظة فرح بعد نجاح الإنقاذ في مشهد خارجي، أو خطّاف أول ثانية (الأوراق المتطايرة تشدّ النظر).
- **ميزته:** الزاوية المنخفضة (`low-angle`) تجعل القفزة تبدو أعلى وأقوى، والإضاءة الدافئة على حواف الجسم (`rim lighting`) تفصل الطفل عن الخلفية. ومع صوت خشخشة أوراق من Openverse تصبح اللحظة حيّة.
- **ملاحظة:** مثل البرومبت 11، كلمات الجودة (`Unreal Engine 5`، `60fps`) قد لا تتحقق فعلاً في الأدوات المجانية؛ احذفها إن لم تُفِد. أضف `vertical 9:16` للشورتس.

## 13) شخصية طفل مبسّطة تصعد درجاً هندسياً طائراً نحو أفق مضيء (موشن جرافيك 2.5D، حلقة متكررة)

```
Sophisticated 2.5D motion graphics animation, a stylized child figure walking up floating geometric stairs toward a bright horizon, minimalist architectural background, soft matte textures, pastel and vibrant corporate color palette, seamless loop, Cinema 4D and Redshift style, back view, faceless character design.
```

- **الاستعمال:** إعلانات خمسات (خدمات التعليم، التطوير الذاتي، الشركات)، أو خلفية لفيديو «خطوة خطوة نحو هدفك»، أو مقدمة قناة أو عرض تقديمي.
- **ميزته:** معنى واضح بلا كلام (الدرج = التقدّم، والأفق = الهدف)، وحلقة متكررة بلا قطع (`seamless loop`) تصلح خلفية لأي طول. الشخصية بلا وجه أصلاً (`faceless`).
- **ملاحظة:** هذا النوع أستطيع صنعه بالكود مجاناً أيضاً (قريب من `/minimal` و`shorts-pack`)، فجرّبه هناك قبل استهلاك رصيد. أضف `vertical 9:16` للشورتس.

## 14) طفل يقفز فرحاً في غابة ورقية سحرية (ورق مقصوص بطبقات، إحساس ستوب موشن)

```
Intricate layered paper-cutout motion graphics animation of a child jumping with joy in a magical paper forest, tactile paper grain textures, soft drop shadows between layers, warm stop-motion feel, frame-by-frame aesthetic, viewed from behind, artistic and clean composition.
```

- **الاستعمال:** حلقات وإعلانات بأسلوبنا الخاص «ورقٌ ونور»، أو قصة خيالية في الغابة، أو ملصق متحرك.
- **ميزته:** قريب جداً من هويتنا الافتراضية «ورقٌ ونور» (`style-library/styles/06-waraq-wa-noor.md`): طبقات ورق وظلال ناعمة وضوء دافئ. فهو أقرب برومبت في الملف لشكل قناتنا.
- **ملاحظة:** هذا الأسلوب نصنعه بالكود مجاناً وبشكل سند وميراي الرسمي. استعمل البرومبت لتوليد خلفيات أو لقطات إضافية تتناسق مع حلقاتنا الورقية. أضف `vertical 9:16` للشورتس.

## 15) طفل واقف على تلّ عشبي يتأمّل غيوماً ركامية عملاقة، والريح تحرّك شعره وثيابه (أنمي مرسوم يدوياً)

```
Masterpiece hand-drawn 2D anime style animation, a child standing on a grassy hill looking at giant cumulus clouds in a vibrant blue sky, wind blowing through hair and clothes, viewed strictly from behind, lush painted background, nostalgic lighting, fluid traditional animation, high emotional impact.
```

- **الاستعمال:** لحظة تأمّل أو حلم في قصة، أو خاتمة عاطفية، أو خلفية لاقتباس أو أنشودة هادئة، أو افتتاحية مقطع عن الصيف والعطلة.
- **ميزته:** حركة الريح في الشعر والثياب تجعل لقطة شبه ثابتة حيّة (مبدأ «الحركة الثانوية» في `disney-principles`)، والغيوم العملاقة تعطي إحساساً بالاتساع والحنين.
- **ملاحظة:** عندنا مهارات `html-anime-*` لصنع لقطات أنمي بالكود مجاناً (لون مسطّح وظل واحد)، لكن الخلفية المرسومة الغنية هنا أفضل بأداة توليد. أضف `vertical 9:16` للشورتس.

## 16) شخصية طفل متّجهية تركض وتترك خلفها أثراً من الأشكال والجزيئات المتوهّجة (موشن ديزاين تحريري راقٍ)

```
High-end editorial 2D motion design, sleek vector character of a child running playfully, leaving a trail of glowing abstract shapes and particles, subtle film grain texture, modern flat shading with dynamic lighting, side-back profile with zero facial details, smooth easing curves.
```

- **الاستعمال:** إعلانات خمسات العصرية، أو انتقال بين مشهدين (الطفل يركض ويمسح الشاشة)، أو مقدمة قناة، أو مقطع عن الطاقة والنشاط.
- **ميزته:** أثر الجزيئات المتوهّجة يقود عين المشاهد مع الحركة، و`smooth easing curves` تعطي انسياباً احترافياً (مبدأ «التسارع والتباطؤ» في `disney-principles`).
- **ملاحظة:** هذا من أقوى ما أصنعه بالكود مجاناً (رسم متّجهي + جزيئات + حبيبات فيلم، قريب من `/dots` و`motion-design`)، ويمكن بشكل سند أو ميراي. أضف `vertical 9:16` للشورتس.
