#!/usr/bin/env python3
"""باقة الشورتس: نص عربي فصيح ← تعليق صوتي ← مونتاج ثلاثي الأبعاد بأحد الأساليب الأربعة.

  python pack.py script.txt out.mp4 --style sana|marsh|ufuq|wajiha [--brand "اسم"] [--list "أ,ب,ج"]
        [--props phone,orb,clock] [--per-shot 3] [--w 1080 --h 1920] [--score extra.json]

- الصوت: ar-SA-HamedNeural (فصحى) عبر salam-skill/scripts/tts.py مع توقيت كل كلمة.
- المؤثرات: نقرة خفيفة مع كل كلمة، «بوب» مع كل لقطة، «ووش» مع طيران الكاميرا (score.py).
- الموسيقى: اختيارية عبر --score (ملف sections بأسلوب جديد كل مرة، وسجّلها في ads/music-log.md).
"""
import argparse, json, os, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SALAM = HERE.parent / 'salam-skill'
BLOCKS = SALAM / 'blocks'


def shots_of(words, per):
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(i); nx = words[i + 1] if i + 1 < len(words) else None
        if len(cur) >= per or w.get('p') or re.search(r'[،,.!؟?:]$', w['w']) or (nx and nx['start'] - w['end'] > 0.35) or not nx:
            out.append(cur); cur = []
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('script'); ap.add_argument('out')
    ap.add_argument('--style', default='sana', choices=['sana', 'marsh', 'ufuq', 'wajiha'])
    ap.add_argument('--brand', help='اسم العلامة؛ | يفصل الأسطر (مثل "مصطفى محمد|عبدالعظيم ناظم")'); ap.add_argument('--logo', help='نص قرص الشعار'); ap.add_argument('--bug', help='توقيع صغير دائم أعلى الإطار'); ap.add_argument('--end-prop', help='مجسّم بطاقة الختام (logo افتراضياً)'); ap.add_argument('--list'); ap.add_argument('--props'); ap.add_argument('--per-shot', type=int, default=3)
    ap.add_argument('--voice', default='ar-SA-HamedNeural'); ap.add_argument('--rate', default='+4%')
    ap.add_argument('--w', type=int, default=1080); ap.add_argument('--h', type=int, default=1920); ap.add_argument('--score'); ap.add_argument('--sfx', help='ملف JSON لمؤثرات حقيقية (Freesound/Mixkit): whoosh/pop/tap/end/props')
    a = ap.parse_args()
    out = Path(a.out).resolve(); work = out.with_suffix(''); work.mkdir(parents=True, exist_ok=True)
    voice, wj = work / 'voice.mp3', work / 'words.json'
    subprocess.run([sys.executable, str(SALAM / 'scripts/tts.py'), a.script, '-o', str(voice), '--words', str(wj), '--voice', a.voice, '--rate', a.rate], check=True)
    words = json.load(open(wj, encoding='utf-8'))
    # الصوت يحذف علامات الترقيم: نعيدها من النص الأصلي لتقطيع اللقطات عند الفواصل
    toks = open(a.script, encoding='utf-8').read().split(); k = 0
    strip = lambda x: re.sub(r'[^\w]', '', x)
    for w in words:
        while k < len(toks) and strip(toks[k]) != strip(w['w']) and strip(w['w']) not in strip(toks[k]): k += 1
        if k < len(toks):
            if re.search(r'[،,.!؟?:؛]$', toks[k]): w['p'] = True
            k += 1
    # التشكيل في النص يضبط نطق الصوت فقط؛ الكتابة على الشاشة بلا تشكيل (أنظف)
    for w in words: w['w'] = re.sub(r'[\u064B-\u0652\u0670]', '', w['w'])
    json.dump(words, open(wj, 'w', encoding='utf-8'), ensure_ascii=False)
    dur = round(words[-1]['end'] + ((2.2 + 0.25 * len(a.brand.split())) if a.brand else 1.3), 2)
    spec = {'style': a.style, 'words': words, 'duration': dur, 'perShot': a.per_shot, 'seed': 11}
    if a.brand: spec['brand'] = a.brand
    if a.logo: spec['logo'] = a.logo
    if a.bug: spec['bug'] = a.bug
    if a.end_prop: spec['endProp'] = a.end_prop
    if a.list: spec['list'] = [x.strip() for x in a.list.split(',')]
    if a.props: spec['props'] = a.props.split(',')
    (BLOCKS / 'src/pack_spec.json').write_text(json.dumps(spec, ensure_ascii=False), encoding='utf-8')
    # مؤثرات مرتبطة بالحركة
    X = json.load(open(a.sfx, encoding='utf-8')) if a.sfx else {}
    base = Path(a.sfx).resolve().parent if a.sfx else Path('.')
    def S(kind, t, g_def, syn):   # مؤثر حقيقي إن وُجد في --sfx، وإلا المولَّد
        if kind in X:
            f, g, *rest = X[kind]; return ['sample', t, str((base / f).resolve()), g] + rest
        return [syn, t, g_def]
    ev = [S('tap', w['start'], 0.25, 'tap') for w in words]
    for k, sh in enumerate(shots_of(words, a.per_shot)):
        t0 = words[sh[0]]['start']; ev.append(S('pop', t0, 0.5, 'pop'))
        if k: ev.append(S('whoosh', t0 - 0.45, 0.45, 'whoosh') if 'whoosh' in X else ['whoosh', t0 - 0.55, 0.45, 0.5])
    # مؤثرات خاصة بحركة بعض المجسّمات (طقّة الكبس، إدخال الكوابل…)
    PROP_SFX = {'crimper': [(0.85, 'kick', 0.55)], 'switchbox': [(0.35 + i * 0.28, 'tap', 0.7) for i in range(5)], 'receiver': [(0.35, 'ding', 0.25)], 'router': [(0.3, 'tap', 0.5)]}
    if a.props:
        kinds = a.props.split(',')
        for k, sh in enumerate(shots_of(words, a.per_shot)):
            kd = kinds[k % len(kinds)]; t0 = words[sh[0]]['start'] - 0.04
            if kd in X.get('props', {}):
                for dt, f, g, *rest in X['props'][kd]: ev.append(['sample', t0 + dt, str((base / f).resolve()), g] + rest)
            else:
                for dt, nm, g in PROP_SFX.get(kd, []): ev.append([nm, t0 + dt, g])
    if a.brand: ev += [S('whoosh', words[-1]['end'] + 0.15, 0.4, 'whoosh') if 'whoosh' in X else ['whoosh', words[-1]['end'] + 0.1, 0.4, 0.4], S('end', words[-1]['end'] + 0.5, 0.6, 'ding')]
    sc = {'duration': dur, 'bpm': 100, 'key': 'C', 'music_gain': 0.5, 'sections': [], 'events': ev}
    if a.score:
        extra = json.load(open(a.score, encoding='utf-8')); sc.update({k: v for k, v in extra.items() if k != 'events'}); sc['events'] += extra.get('events', [])
    sj, sw = work / 'sfx.json', work / 'sfx.wav'
    sj.write_text(json.dumps(sc, ensure_ascii=False), encoding='utf-8')
    subprocess.run([sys.executable, str(SALAM / 'scripts/score.py'), str(sj), '-o', str(sw)], check=True)
    mix = work / 'mix.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(voice), '-i', str(sw), '-filter_complex',
                    '[0:a]volume=1.0[v];[1:a]volume=0.35[s];[v][s]amix=inputs=2:duration=longest:normalize=0', str(mix)], check=True)
    subprocess.run(['node', str(BLOCKS / 'render3d.mjs'), 'pack', str(out), '--w', str(a.w), '--h', str(a.h), '--audio', str(mix)], check=True)


if __name__ == '__main__':
    main()
