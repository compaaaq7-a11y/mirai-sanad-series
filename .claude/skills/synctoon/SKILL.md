---
name: synctoon
description: صناعة كرتون ثنائي الأبعاد (قصّ ولصق) يتكلّم بمزامنة الشفاه من نص قصة، ببرنامج synctoon المفتوح (GPL-3.0) المحفوظ في tools/synctoon. استعملها عند طلب فيديو كرتوني ناطق من نص أو من ملف صوتي، بشخصيات synctoon الأربع أو بشخصيات نرسمها بأسلوبه. ليست لحلقات سند وميراي (تلك بلا تعليق صوتي وبشخصيات v2 فقط).
---

# synctoon — كرتون ناطق من نص

البرنامج في `tools/synctoon` (نسخة رفعها المستخدم وفُحصت شيفرتها في 11 ديسمبر 2026: لا يتصل إلا بـ api.elevenlabs.io وgenerativelanguage.googleapis.com وlocalhost). الشرح الكامل في `tools/synctoon/README.md` و`DEVELOPER.md` و`docs/`.

## ⛔ قواعد قبل التشغيل
- **لا لسند وميراي**: حلقاتهما بلا تعليق صوتي وبشخصيات v2 فقط. synctoon لأعمال أخرى يطلبها المستخدم صراحةً.
- **المفاتيح**: لا تُكتب في ملف ولا في المحادثة. مفتاح ElevenLabs يُطلب بنافذة `request_credential` للمضيف `api.elevenlabs.io` بترويسة `xi-api-key`، ويوضع في البيئة قيمة وهمية (`ELEVENLABS_API_KEY=dummy`) يستبدلها الوكيل. رفض المستخدم إضافته في 11 ديسمبر 2026: لا تطلبه ثانية إلا إن طلبه هو.
- **لا دفع**: ElevenLabs يستهلك رصيد حروف المستخدم؛ قدّر عدد الحروف وأخبره قبل أي توليد.

## التجهيز (في كل جلسة جديدة)
```bash
python3 -m venv "$SCRATCH/synctoon-venv"
"$SCRATCH/synctoon-venv/bin/pip" install -q anthropic g2p-en nltk numpy opencv-python-headless pillow requests tqdm jsonschema marshmallow
NLTK_ALLOW_PROXIED_URLOPEN=1 "$SCRATCH/synctoon-venv/bin/python" -c "import nltk;[nltk.download(p,quiet=True) for p in ('averaged_perceptron_tagger','averaged_perceptron_tagger_eng','cmudict')]"
```
(ملف `requirements.txt` الأصلي يثبّت grpcio قديماً لا يُبنى على Python 3.13؛ المكتبات أعلاه تكفي.)

## الذكاء الاصطناعي بلا مفتاح
اختر `LLM_PROVIDER=claude-cli` و`LLM_MODEL=sonnet`: يستعمل أداة `claude` المثبّتة في الجلسة، فلا يحتاج مفتاحاً.

## الصوت: طريقان
1. **ElevenLabs** (افتراضي): `--script` وحده؛ يحتاج المفتاح أعلاه.
2. **صوت جاهز من المستخدم + Gentle**: `--audio ملف.mp3` مع `cd tools/synctoon/Docker && docker-compose up -d` (صورة `lowerquality/gentle`). يعمل للإنجليزية فقط.

## التشغيل
```bash
cd tools/synctoon/core      # كل المسارات نسبية إلى core/
LLM_PROVIDER=claude-cli LLM_MODEL=sonnet ELEVENLABS_API_KEY=dummy \
  "$SCRATCH/synctoon-venv/bin/python" create_animation.py --script ../example/story/story-short.txt -n test
ffmpeg -i videos/test.mp4 -i build/test/voice.mp3 -c:v copy -c:a aac -shortest test_final.mp4
```
- كل إطار سطر في `core/video_frames_info.csv`؛ عدّله ثم `--skip-core` لإعادة الرسم بلا ذكاء اصطناعي.
- الفيديو الناتج صامت؛ يُركّب الصوت بـ ffmpeg كما أعلاه.
- لا تنشر شيئاً قبل موافقة المستخدم على المقطع النهائي.
