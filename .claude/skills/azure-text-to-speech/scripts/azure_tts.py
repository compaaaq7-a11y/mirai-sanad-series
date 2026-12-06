#!/usr/bin/env python3
"""تعليق صوتي عبر Azure AI Speech الرسمي (REST) — نسخة مستقلة بلا OpenMontage.

  python3 azure_tts.py voice.txt -o voice.mp3 --voice ar-SA-HamedNeural --rate -4% [--style calm] --region eastus --yes

- بلا --yes: يطبع عدد الحروف والتكلفة التقديرية (≈16$ لكل مليون حرف في الخطة القياسية؛ الخطة المجانية F0 ≈ 0.5 مليون حرف شهرياً) ولا يتصل.
- المفتاح AZURE_SPEECH_KEY لا يُكتب في ملف: يُحقن عبر نموذج الاعتمادات الآمن لمضيف <region>.tts.speech.microsoft.com
  (ترويسة Ocp-Apim-Subscription-Key)، أو من متغيّر البيئة إن وُجد.
- يتصل فقط بـ https://<region>.tts.speech.microsoft.com/cognitiveservices/v1
"""
import argparse, os, ssl, sys, urllib.request
from xml.sax.saxutils import escape

ap = argparse.ArgumentParser()
ap.add_argument('text'); ap.add_argument('-o', default='voice.mp3')
ap.add_argument('--voice', default='ar-SA-HamedNeural'); ap.add_argument('--rate', default='-4%'); ap.add_argument('--pitch', default='0%')
ap.add_argument('--style'); ap.add_argument('--region', default=os.environ.get('AZURE_SPEECH_REGION', 'eastus'))
ap.add_argument('--wav', action='store_true', help='48kHz PCM للمزج'); ap.add_argument('--yes', action='store_true')
a = ap.parse_args()
text = open(a.text, encoding='utf-8').read().strip()
lang = '-'.join(a.voice.split('-')[:2])
body = escape(text)
if a.style: body = f'<mstts:express-as style="{a.style}">{body}</mstts:express-as>'
ssml = (f'<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xmlns:mstts="https://www.w3.org/2001/mstts" xml:lang="{lang}">'
        f'<voice name="{a.voice}"><prosody rate="{a.rate}" pitch="{a.pitch}">{body}</prosody></voice></speak>')
n = len(text)
print(f'{n} حرفاً ≈ {n / 1e6 * 16:.4f}$ بالخطة القياسية (أو ضمن 0.5M حرف مجانية شهرياً في F0)')
if not a.yes: sys.exit('لم يُرسل شيء. أعد التشغيل بـ --yes بعد موافقة المستخدم.')
ca = '/root/.ccr/ca-bundle.crt'; ctx = ssl.create_default_context(cafile=ca if os.path.exists(ca) else None)
fmt = 'riff-48khz-16bit-mono-pcm' if a.wav else 'audio-48khz-192kbitrate-mono-mp3'
req = urllib.request.Request(f'https://{a.region}.tts.speech.microsoft.com/cognitiveservices/v1', data=ssml.encode(), method='POST',
    headers={'Ocp-Apim-Subscription-Key': os.environ.get('AZURE_SPEECH_KEY', 'proxy-injected'), 'Content-Type': 'application/ssml+xml',
             'X-Microsoft-OutputFormat': fmt, 'User-Agent': 'narration-tool'})
with urllib.request.urlopen(req, timeout=120, context=ctx) as r: data = r.read()
open(a.o, 'wb').write(data); print('تمّ:', a.o, len(data), 'bytes')
