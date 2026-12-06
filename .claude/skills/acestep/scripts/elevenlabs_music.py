#!/usr/bin/env python3
"""موسيقى خلفية عبر ElevenLabs Music API — نسخة مستقلة من music_gen.py (OpenMontage) بلا base_tool.

  python3 elevenlabs_music.py --prompt "warm kalimba, gentle kids explainer, instrumental" --duration 30 -o bg.mp3 --yes

- مدفوع (تقريباً 0.05$ لكل 30 ث بحسب الأصل؛ تحقّق من صفحة الأسعار). بلا --yes يطبع التقدير فقط ولا يتصل.
- المفتاح: لا يُكتب في ملف. يُحقن عبر نموذج الاعتمادات الآمن لمضيف api.elevenlabs.io (ترويسة xi-api-key)،
  أو من متغيّر البيئة ELEVENLABS_API_KEY إن وُجد؛ وإلا تُرسل قيمة وهمية ويستبدلها الوكيل.
- يتصل فقط بـ api.elevenlabs.io. صامت (instrumental) افتراضياً؛ --vocals للسماح بالغناء.
"""
import argparse, json, os, sys, urllib.request

ap = argparse.ArgumentParser()
ap.add_argument('--prompt', required=True); ap.add_argument('--duration', type=float, required=True)
ap.add_argument('-o', default='music.mp3'); ap.add_argument('--vocals', action='store_true'); ap.add_argument('--yes', action='store_true')
a = ap.parse_args()
if not 3 <= a.duration <= 600: sys.exit('المدة بين 3 و600 ثانية')
cost = round(a.duration / 30 * 0.05, 3)
print(f'تقدير التكلفة ≈ {cost}$ لـ {a.duration} ث (تقريبي؛ راجع أسعار ElevenLabs)')
if not a.yes: sys.exit('لم يُرسل شيء. أعد التشغيل بـ --yes بعد موافقة المستخدم.')
ca = '/root/.ccr/ca-bundle.crt'
import ssl; ctx = ssl.create_default_context(cafile=ca if os.path.exists(ca) else None)
req = urllib.request.Request('https://api.elevenlabs.io/v1/music', method='POST',
    data=json.dumps({'prompt': a.prompt, 'music_length_ms': int(a.duration * 1000), 'force_instrumental': not a.vocals}).encode(),
    headers={'xi-api-key': os.environ.get('ELEVENLABS_API_KEY', 'proxy-injected'), 'Content-Type': 'application/json'})
with urllib.request.urlopen(req, timeout=180, context=ctx) as r: data = r.read()
open(a.o, 'wb').write(data); print('تمّ:', a.o, len(data), 'bytes')
