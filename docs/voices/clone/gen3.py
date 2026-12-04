"""توليد صارم: كل سطر يُقسم إلى عنوان + نص، وكل مقطع يُولَّد حتى N مرات حتى يسمعه Whisper كلمةً كلمة."""
import sys, os, json, re, warnings, difflib
os.environ.setdefault('HF_HUB_DISABLE_XET', '1'); warnings.filterwarnings('ignore')
import soundfile as sf, torch, librosa
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
from faster_whisper import WhisperModel
from rapidfuzz import fuzz
jobs = json.load(open(sys.argv[1])); OUT = sys.argv[2]; N = int(os.environ.get('N', 6))
only = set(os.environ.get('ONLY', '').split(',')) - {''}
EX, CFG = float(os.environ.get('EXAG', .3)), float(os.environ.get('CFG', .35))
def norm(s):
    s = re.sub(r'[ً-ٰٟۖ-ۭـ]', '', s)
    s = re.sub(r'[إأآٱءؤئ]', 'ا', s).replace('ى', 'ي').replace('ة', 'ه')
    return ' '.join(re.sub(r'[^ء-ي ]', ' ', s).split())
def score(ref, hyp):
    a, b = norm(ref).split(), norm(hyp).split()
    return difflib.SequenceMatcher(None, a, b).ratio(), fuzz.ratio(norm(ref), norm(hyp))
def segs(line):
    if os.environ.get('SPLIT_ALL'):   # كل آية/جملة وحدها
        return [p.strip() for p in re.split(r'(?<=[.:])\s+', line) if p.strip()]
    m = re.match(r'^(\S+(?: \S+){0,2})\. (.+)$', line)   # «العنوان. النص»
    return [m.group(1) + '.', m.group(2)] if m else [line]
tts = ChatterboxMultilingualTTS.from_pretrained(device='cpu')
asr = WhisperModel('medium', device='cpu', compute_type='int8')
for job in jobs:
    if only and job['name'] not in only: continue
    d = os.path.join(OUT, job['name']); os.makedirs(d, exist_ok=True); rp = os.path.join(d, 'report.json')
    rep = json.load(open(rp)) if os.path.exists(rp) else []
    done = {r['line'] for r in rep}
    for i, line in enumerate(job['lines'], 1):
        if i in done: continue
        out = []
        for j, txt in enumerate(segs(line)):
            best = None
            for k in range(N):
                torch.manual_seed(1000 * i + 100 * j + k)
                wav = tts.generate(txt, language_id='ar', audio_prompt_path=job['ref'], exaggeration=EX, cfg_weight=CFG)
                p = os.path.join(d, f'l{i:02d}s{j}_{k}.wav'); sf.write(p, wav.squeeze(0).numpy(), tts.sr)
                a16 = librosa.resample(wav.squeeze(0).numpy(), orig_sr=tts.sr, target_sr=16000)
                sg = list(asr.transcribe(a16, language='ar', beam_size=5, word_timestamps=True)[0])
                hyp = ' '.join(s.text for s in sg); ww = [(w.word.strip(), w.start, w.end) for s in sg for w in (s.words or [])]
                sc = score(txt, hyp)
                print(job['name'], f'{i}.{j}', k, f'{sc[0]:.2f}/{sc[1]:.0f}', hyp, flush=True)
                if not best or sc > best[0]: best = (sc, p, hyp, ww)
                if sc[0] == 1.0: break
            out.append({'text': txt, 'file': os.path.basename(best[1]), 'word_ratio': round(best[0][0], 2), 'heard': best[2], 'words': best[3]})
        rep.append({'line': i, 'text': line, 'segs': out, 'ok': all(s['word_ratio'] == 1.0 for s in out)})
        rep.sort(key=lambda r: r['line']); json.dump(rep, open(rp, 'w'), ensure_ascii=False, indent=1)
