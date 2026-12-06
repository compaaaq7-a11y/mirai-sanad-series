#!/usr/bin/env python3
"""تفريغ صوت إلى نص عبر Azure Fast Transcription (REST) — نسخة مستقلة بلا OpenMontage.

  python3 azure_stt.py audio.mp3 -o transcript.json --lang ar-SA [--diarize 2] --region eastus --yes

يُخرج نفس شكل faster-whisper: segments[] + word_timestamps[] (بالثواني).
- بلا --yes: يطبع المدة والتكلفة التقريبية ولا يتصل.
- المفتاح AZURE_SPEECH_KEY عبر نموذج الاعتمادات الآمن لمضيف <region>.api.cognitive.microsoft.com (ترويسة Ocp-Apim-Subscription-Key).
"""
import argparse, json, os, ssl, subprocess, sys, uuid, urllib.request

ap = argparse.ArgumentParser()
ap.add_argument('audio'); ap.add_argument('-o', default='transcript.json'); ap.add_argument('--lang', default='ar-SA')
ap.add_argument('--diarize', type=int, default=0, help='أقصى عدد متحدثين (0 = بلا)')
ap.add_argument('--region', default=os.environ.get('AZURE_SPEECH_REGION', 'eastus')); ap.add_argument('--yes', action='store_true')
a = ap.parse_args()
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a.audio], capture_output=True, text=True).stdout or 0)
print(f'المدة {dur:.1f} ث ≈ {dur / 3600:.3f} ساعة (الخطة المجانية F0 تشمل ساعات تفريغ شهرية؛ راجع صفحة الأسعار الحالية)')
if not a.yes: sys.exit('لم يُرسل شيء. أعد التشغيل بـ --yes بعد موافقة المستخدم — أو استعمل faster-whisper محلياً مجاناً.')
defn = {'locales': [a.lang]}
if a.diarize: defn['diarization'] = {'maxSpeakers': a.diarize, 'enabled': True}
b = uuid.uuid4().hex; audio = open(a.audio, 'rb').read()
body = (f'--{b}\r\nContent-Disposition: form-data; name="definition"\r\nContent-Type: application/json\r\n\r\n{json.dumps(defn)}\r\n'
        f'--{b}\r\nContent-Disposition: form-data; name="audio"; filename="{os.path.basename(a.audio)}"\r\nContent-Type: application/octet-stream\r\n\r\n').encode() + audio + f'\r\n--{b}--\r\n'.encode()
ca = '/root/.ccr/ca-bundle.crt'; ctx = ssl.create_default_context(cafile=ca if os.path.exists(ca) else None)
req = urllib.request.Request(f'https://{a.region}.api.cognitive.microsoft.com/speechtotext/transcriptions:transcribe?api-version=2024-11-15',
    data=body, method='POST', headers={'Ocp-Apim-Subscription-Key': os.environ.get('AZURE_SPEECH_KEY', 'proxy-injected'),
    'Content-Type': f'multipart/form-data; boundary={b}'})
with urllib.request.urlopen(req, timeout=600, context=ctx) as r: raw = json.load(r)
segs, words = [], []
for i, p in enumerate(raw.get('phrases', [])):
    ws = [{'word': w['text'], 'start': w['offsetMilliseconds'] / 1000, 'end': (w['offsetMilliseconds'] + w['durationMilliseconds']) / 1000,
           'probability': p.get('confidence')} for w in p.get('words', [])]
    segs.append({'id': i, 'start': p['offsetMilliseconds'] / 1000, 'end': (p['offsetMilliseconds'] + p['durationMilliseconds']) / 1000,
                 'text': p['text'], 'speaker': p.get('speaker'), 'words': ws}); words += ws
json.dump({'segments': segs, 'word_timestamps': words, 'language': a.lang, 'duration_seconds': raw.get('durationMilliseconds', 0) / 1000,
           'provider': 'azure'}, open(a.o, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('تمّ:', a.o, len(segs), 'جملة', len(words), 'كلمة')
