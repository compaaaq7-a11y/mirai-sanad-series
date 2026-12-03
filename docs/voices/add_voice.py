#!/usr/bin/env python3
"""إضافة تسجيل صوتي طبيعي إلى مكتبتنا بخطوة واحدة (مجاني، محلي).

  python3 docs/voices/add_voice.py <ملف صوت أو فيديو> --name ندى [--text voice.txt] [--slug khamsat-cta]
          [--cut 28.5 32.0]   ← لقصّ جملة واحدة من تسجيل أطول (بنك العبارات)

ماذا يفعل:
  1) يحوّل أي صيغة (mp3/m4a/ogg/opus من واتساب/mp4 من الجوال) إلى mp3 نظيف.
  2) يقصّ الصمت من البداية والنهاية، ويوحّد الارتفاع (loudnorm -16)، ويزيل الضجيج الخفيف.
  3) يفرّغه بـ Whisper ويحفظ توقيت كل كلمة (words.json) — جاهز لمحرّك «أمرٌ وأثر» مباشرة.
  4) يحفظه في docs/voices/library/<الاسم>/<slug>/ ويضيف سطراً في library/INDEX.md.
"""
import argparse, json, os, re, subprocess, wave, datetime
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('--name', required=True); ap.add_argument('--slug'); ap.add_argument('--text')
ap.add_argument('--cut', nargs=2, type=float); ap.add_argument('--source', default='تسجيل')
a = ap.parse_args()
slug = a.slug or datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
out = os.path.join(HERE, 'library', a.name, slug); os.makedirs(out, exist_ok=True)
mp3, wav = os.path.join(out, 'voice.mp3'), os.path.join(out, '_16k.wav')
cut = ['-ss', str(a.cut[0]), '-to', str(a.cut[1])] if a.cut else []
clean = ('highpass=f=70,afftdn=nf=-30,'
         'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,'
         'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.15,areverse,'
         'loudnorm=I=-16:TP=-1.5,apad=pad_dur=0.15')
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', *cut, '-i', a.src, '-vn', '-ac', '1', '-ar', '44100', '-af', clean, '-b:a', '160k', mp3], check=True)
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', mp3, '-ar', '16000', '-ac', '1', wav], check=True)

from faster_whisper import WhisperModel   # بلا initial_prompt: التلميح يفسد المحاذاة
w = wave.open(wav); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; dur = len(x) / 16000
ww = [t for s in WhisperModel('small', device='cpu', compute_type='int8').transcribe(x, language='ar', word_timestamps=True)[0] for t in s.words]
os.remove(wav)
ref = [r.strip('.،:؟!') for r in open(a.text, encoding='utf-8').read().split()] if a.text else None
use_ref = ref and len(ref) == len(ww)   # نص المستخدم المشكول إن تطابق عدد الكلمات، وإلا تفريغ Whisper
words = [{'w': (ref[i] if use_ref else t.word.strip()), 'start': round(t.start, 3),
          'end': round(min(t.end, ww[i + 1].start) if i + 1 < len(ww) else t.end, 3)} for i, t in enumerate(ww)]
json.dump(words, open(os.path.join(out, 'words.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
text = ' '.join(w['w'] for w in words); open(os.path.join(out, 'text.txt'), 'w', encoding='utf-8').write(text + '\n')
if ref and not use_ref: print(f'⚠ عدد الكلمات مختلف (نصّك {len(ref)} / المسموع {len(ww)}): حُفظ تفريغ Whisper — راجعه في text.txt')

idx = os.path.join(HERE, 'library', 'INDEX.md')
if not os.path.exists(idx): open(idx, 'w', encoding='utf-8').write('# مكتبة التسجيلات الطبيعية\n\n| الصوت | المجلد | المدة | المصدر | النص |\n|---|---|---|---|---|\n')
open(idx, 'a', encoding='utf-8').write(f'| {a.name} | `{a.name}/{slug}` | {dur:.1f} ث | {a.source} | {text[:70]}{"…" if len(text) > 70 else ""} |\n')
print(f'✔ حُفظ: docs/voices/library/{a.name}/{slug}/  ({dur:.1f} ث، {len(words)} كلمة)')
