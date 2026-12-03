# مكتبة الأصوات (مجانية: Edge TTS، بلا مفاتيح)

**القاعدة:** الإعلانات والمحتوى المفيد بالفصحى دائماً، لكن **الصوت يتغيّر حسب الموضوع**، فلا نلتزم بحامد وحده. كل الأصوات العربية الـ32 تقرأ الفصحى إذا كُتب النص فصيحاً ومشكولاً في المواضع الحسّاسة.

## القوالب الجاهزة (`presets/`، مستعملة في `amr_build.py` → `VOICES`)
| القالب | الصوت | السرعة / الطبقة | متى |
|---|---|---|---|
| **حماسي** | `ar-BH-AliNeural` | `+16%` / `+45Hz` | إعلانات سريعة، خدمات، تقنية، رياضة. **الأقرب لطاقة ونبرة صوت المقطع المرجعي** (قيست: المرجع ~168Hz بتذبذب كبير، والقالب ~145Hz بتذبذب 42) |
| **هادئ** | `ar-SA-HamedNeural` | `+0%` / `-4Hz` | تعليم، أعمال، تراث، شرح |
| **دافئة** | `ar-SA-ZariyahNeural` | `+8%` / `+0Hz` | صحة، طبخ، هدايا، تجميل |
| **مرحة** | `ar-IQ-RanaNeural` | `+10%` / `+40Hz` | أطفال، سفر، ألعاب |

## كل الأصوات (`samples/<الصوت>.mp3` — الجملة نفسها لكل صوت للمقارنة)
- **رجال:** AE-Hamdan، BH-Ali، DZ-Ismael، EG-Shakir، IQ-Bassel، JO-Taim، KW-Fahed، LB-Rami، LY-Omar، MA-Jamal، OM-Abdullah، QA-Moaz، SA-Hamed، SY-Laith، TN-Hedi، YE-Saleh.
- **نساء:** AE-Fatima، BH-Laila، DZ-Amina، EG-Salma، IQ-Rana، JO-Sana، KW-Noura، LB-Layla، LY-Iman، MA-Mouna، OM-Aysha، QA-Amal، SA-Zariyah، SY-Amany، TN-Reem، YE-Maryam.
- الأحدّ بين الرجال: BH-Ali (123Hz) وLY-Omar (121) وYE-Saleh (118). والأعمق: KW-Fahed (90) وSA-Hamed (91) وAE-Hamdan (91).

## الاستعمال
```bash
python3 .claude/skills/salam-skill/scripts/tts.py voice.txt -o voice.mp3 --words words.json --voice ar-BH-AliNeural --rate=+16% --pitch=+45Hz
```
اكتب القيم السالبة بعلامة `=` (`--pitch=-4Hz`). في «أمرٌ وأثر» يكفي `"voice": "حماسي"` في `spec.json`.

## ممنوع
- **لا نستنسخ صوت شخص حقيقي** من فيديو لم يأذن صاحبه (كصوت المقطع المرجعي). نأخذ **طابعه** (الطاقة والسرعة والنبرة) بقالب من أصواتنا المرخّصة. وإن أراد عميل صوته هو، فيكون ذلك بتسجيله وموافقته.
- لا خدمات صوت مدفوعة بلا إذن صريح من المستخدم.
