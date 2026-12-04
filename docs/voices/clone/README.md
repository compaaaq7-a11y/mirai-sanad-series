# استنساخ الصوت مجاناً (Chatterbox Multilingual)

> **بإذن صاحب الصوت فقط.** لا نستنسخ صوت أي شخص بلا موافقته الصريحة، ونسجّل الموافقة هنا.
> **الآيات والأحاديث لا تُولَّد بصوت مستنسَخ**: تبقى بتسجيل حقيقي أو بصوت مكنة المُراجَع، لأن خطأ حركة واحدة فيها لا يُقبل. الاستنساخ للعناوين والخواتيم والمحتوى العام.

## الأصوات المأذونة
| الصوت | العيّنة | الإذن | ملاحظات |
|---|---|---|---|
| الأخت (أخت المستخدم) | `ref-الأخت.wav` (13 ث من `library/الأخت/screen-psychology-full/`) | ✅ بإذنها عبر المستخدم (4 ديسمبر 2026) | العيّنة بالعراقية؛ عيّنة فصحى (30–60 ث) ستحسّن النطق. تجربة: `test-الأخت.mp3` — أعجبت المستخدم |
| إخوة المستخدم وأبناء أخيه (تمثيلية «أيوب وجاره ميمون»، 12 د، فصحى) | تُقتطع بعد تسمية كل صوت — `library/العائلة/ayyub-drama-full/` | ✅ بإذنهم، وإذن الأخ لأبنائه (4 ديسمبر 2026) | فُصلت الأصوات آلياً ببصمة Chatterbox إلى 9 مجموعات |
| صمد (أخو المستخدم) | `ref-صمد.wav` (15 ث من تمثيلية العائلة) | ✅ (4 ديسمبر 2026) | نطق واضح؛ تجربة `test-صمد.mp3` |
| نور (ابنة أخي المستخدم) | `ref-نور.wav` (14 ث) | ✅ بإذن أبيها (4 ديسمبر 2026) | صوت طفلة؛ تجربة `test-نور.mp3` |
| محمد (أخو المستخدم) | `ref-محمد.wav` (15.6 ث) | ✅ (4 ديسمبر 2026) | **الأوضح** في الفحص؛ تجربة `test-محمد.mp3` |
| ضياء | — | ✅ | لم يُفصل صوته آلياً (يتداخل مع صمد)؛ يحتاج توقيتاً من المستخدم أو تسجيلاً منفرداً |

## النموذج
- [Chatterbox](https://github.com/resemble-ai/chatterbox) من Resemble AI، الإصدار 0.1.7، **رخصة MIT**، فالاستعمال التجاري مسموح.
- يعمل محلياً على المعالج، وتأخذ الجملة نحو 25 ث. التسجيل لا يُرفع لأي خدمة.
- رُوجع الكود قبل التثبيت (4 ديسمبر 2026)، ولم يوجد فيه أي تنزيل وتشغيل أو إرسال بيانات. الإنترنت يُستعمل فقط لتنزيل الأوزان من huggingface.co.
- يضيف إلى الناتج علامة مائية خفية (Perth) تبيّن أنه صوت مولَّد. ننشر أصلاً بـ `is_aigc: true`.

## الإعداد (مرة في كل جلسة سحابية جديدة)
```bash
V=/tmp/cbenv; python3 -m venv --system-site-packages $V
pip download --no-deps chatterbox-tts==0.1.7 -d /tmp/cb && $V/bin/pip install --no-deps /tmp/cb/chatterbox_tts-0.1.7-py3-none-any.whl
$V/bin/pip install "torchaudio==2.11.*" s3tokenizer resemble-perth conformer==0.3.2 pyloudnorm omegaconf "transformers==5.2.0" diffusers spacy-pkuseg "setuptools<81"
HF_HUB_DISABLE_XET=1 $V/bin/python -c "from chatterbox.mtl_tts import ChatterboxMultilingualTTS as M; M.from_pretrained(device='cpu')"
```
- torch مثبّت مسبقاً في النظام، لذلك نستعمل `--system-site-packages`، لأن download.pytorch.org محجوب.
- مستودع Xet محجوب، لذلك نضبط `HF_HUB_DISABLE_XET=1`.

## الاستعمال
```bash
$V/bin/python -I docs/voices/clone/clone.py docs/voices/clone/ref-الأخت.wav /tmp/out "ابتسامةٌ لا تكلّفُك شيئاً، وأجرُها صدقة."
```
بعد التوليد:
1. افحص النطق بـ Whisper.
2. أسمِع المستخدم النتيجة قبل استعمالها.
3. احفظ المقبول في `library/الأخت/` بـ `add_voice.py`.
