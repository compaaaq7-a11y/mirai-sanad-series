"""يجمع جُمل الصوت المستنسَخ في voice.mp3 (+ voice-outro.mp3) ويكتب words.json بتوقيت كل كلمة.
  python assemble.py <out/work> <ads/work> [gap]"""
import sys, os, json, re, subprocess
import numpy as np, soundfile as sf, librosa
src, dst = sys.argv[1], sys.argv[2]; GAP = float(sys.argv[3]) if len(sys.argv) > 3 else 0.9
TEMPO = float(os.environ.get('TEMPO', 1.15))   # الصوت المستنسَخ بطيء: تسريع خفيف يحفظ طبقة الصوت
rep = json.load(open(os.path.join(src, 'report.json'))); spec = json.load(open(os.path.join(dst, 'spec.json')))
lines = [l.strip() for l in open(os.path.join(dst, 'voice.txt')) if l.strip()]
has_outro = 'voice_file' in spec
assert len(rep) == len(lines) + (1 if has_outro else 0), (len(rep), len(lines))
SR = 24000; parts = []; words = []; t = 0.0
def letters(w): return max(1, len(re.sub(r'[^ء-ي]', '', w)))
def load(f):
    y, sr = sf.read(os.path.join(src, f))
    if y.ndim > 1: y = y.mean(1)
    if sr != SR: y = librosa.resample(y, orig_sr=sr, target_sr=SR)
    _, (a, b) = librosa.effects.trim(y, top_db=35)
    a = max(0, a - int(0.04 * SR)); b = min(len(y), b + int(0.08 * SR))
    return y[a:b], a / SR
SEG_GAP = 0.25
for i, r in enumerate(rep):
    segs = r.get('segs') or [{'text': r['text'], 'file': f"line{r['line']:02d}.wav", 'words': r.get('words', [])}]
    line_t = t
    for sgi, sg in enumerate(segs):
        y, off = load(sg['file']); dur = len(y) / SR
        if i < len(lines):
            toks = sg['text'].split(); ww = sg.get('words') or []
            if len(ww) == len(toks):
                st = [max(0, min(dur, w[1] - off)) for w in ww] + [dur]
                for k, tok in enumerate(toks):
                    words.append({'w': tok, 'start': round(t + st[k], 2), 'end': round(t + max(st[k] + .05, min(st[k + 1], ww[k][2] - off + .05)), 2)})
            else:
                L = [letters(x) for x in toks]; c = 0
                for tok, n in zip(toks, L):
                    s0 = dur * c / sum(L); c += n
                    words.append({'w': tok, 'start': round(t + s0, 2), 'end': round(t + dur * c / sum(L), 2)})
        parts.append((t, y)); t += dur + (SEG_GAP if sgi < len(segs) - 1 else 0)
    t += GAP
    if i == len(lines) - 1: main_end = t - GAP
total = t - GAP
def write(end, name):
    buf = np.zeros(int((end + 0.3) * SR))
    for st, y in parts:
        if st < end: i0 = int(st * SR); buf[i0:i0 + len(y)] += y[:len(buf) - i0]
    tmp = os.path.join(src, '_' + name + '.wav'); sf.write(tmp, buf, SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-nostdin', '-i', tmp, '-af', f'atempo={TEMPO},loudnorm=I=-16:TP=-1.5', '-ar', '44100', '-b:a', '160k', os.path.join(dst, name)], check=True)
write(main_end, 'voice.mp3')
if has_outro: write(total, spec['voice_file'])
orig = json.load(open(os.path.join(dst, 'words.json')))
assert len(orig) == len(words), (len(orig), len(words))
for o, w in zip(orig, words): w['w'] = o['w']; w['start'] = round(w['start'] / TEMPO, 2); w['end'] = round(w['end'] / TEMPO, 2)    # نحافظ على شكل الكلمة المعروض (﴿﴾ والتشكيل)
json.dump(words, open(os.path.join(dst, 'words.json'), 'w'), ensure_ascii=False, indent=0)
spec['duration'] = round((total if has_outro else main_end) / TEMPO + 0.6, 2)
json.dump(spec, open(os.path.join(dst, 'spec.json'), 'w'), ensure_ascii=False, indent=1)
print('duration', spec['duration'], 'words', len(words))
