#!/usr/bin/env python3
"""أغنية «سند وميراي… واحد، اثنين!» — يبني الصوت (هتاف إيقاعي + موسيقى + مؤثرات) والجدول الزمني للحركة.

  python song.py        ← voice.wav + music.wav + mix.wav + timeline.js
الإيقاع 120 نبضة/دقيقة (النبضة 0.5 ث، المازورة 2 ث). كل سطر يوضع على مازورته ويُضغط زمنياً ليناسبها.
"""
import asyncio, json, os, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SFX = HERE.parent / 'sfx-library'
WORK = HERE / 'work'; WORK.mkdir(exist_ok=True)
SCORE = HERE.parent.parent / '.claude/skills/salam-skill/scripts/score.py'

VOICE = {'S': ('ar-SA-HamedNeural', '+10%', '+45Hz'), 'M': ('ar-SA-ZariyahNeural', '+10%', '+35Hz')}
# (بداية، أقصى مدة، النص، من يغني: S سند / M ميراي / B معاً)
LINES = [
    (0.00, 0.9, 'سَنَد!', 'M'), (2.00, 0.9, 'ميراي!', 'S'),
    (4.00, 0.9, 'جاهِزين؟', 'B'), (5.00, 0.45, 'واحِد', 'B'), (5.50, 0.45, 'اثْنَيْن', 'B'), (6.00, 0.7, 'ثَلاثة', 'B'), (7.00, 0.8, 'يَلّا!', 'B'),
    # اللازمة
    (8.00, 1.9, 'يَلّا يا سَنَد، يَلّا يا ميراي', 'B'), (10.00, 1.9, 'صَفِّقْ صَفْقَتَيْن، وارْفَعْ إيدَيْك!', 'B'),
    (12.00, 1.9, 'خُطْوة يَمين، وخُطْوة يَسار', 'B'), (14.00, 1.9, 'لِفّوا لَفّة… هيه يا صِغار!', 'B'),
    # المقطع الأول
    (16.00, 1.8, 'سَنَد يَدُقّ الطَّبْلة', 'M'), (18.00, 1.4, 'دُم، دُم، دُم!', 'S'),
    (20.00, 1.8, 'ميراي تُصَفِّق', 'S'), (22.00, 1.4, 'تِك، تِك، تِك!', 'M'),
    (24.00, 1.9, 'نِنُطّ سَوا، ونِعِدّ لِثَلاثة', 'B'), (26.00, 0.45, 'واحِد', 'B'), (26.50, 0.45, 'اثْنَيْن', 'B'), (27.00, 1.3, 'وين الثّالْثة؟', 'M'),
    # الجسر
    (28.60, 0.8, 'تَجَمَّدوا!', 'B'), (30.00, 1.2, 'لا حَدّ يِتْحَرَّك…', 'M'), (31.40, 1.1, 'ثَلاااثة!', 'B'),
    # اللازمة الأخيرة
    (33.00, 1.9, 'يَلّا يا سَنَد، يَلّا يا ميراي', 'B'), (35.00, 1.9, 'صَفِّقْ صَفْقَتَيْن، وارْفَعْ إيدَيْك!', 'B'),
    (37.00, 1.9, 'خُطْوة يَمين، وخُطْوة يَسار', 'B'), (39.00, 1.9, 'لِفّوا لَفّة… هيه يا صِغار!', 'B'),
]
DUR = 43.0


async def tts(text, who, out):
    import edge_tts
    v, rate, pitch = VOICE[who]
    await edge_tts.Communicate(text, v, rate=rate, pitch=pitch).save(out)


def dur(f):
    return float(subprocess.run(['ffprobe', '-v', '0', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)


def main():
    ca = '/root/.ccr/ca-bundle.crt'
    if os.path.exists(ca):
        import certifi; certifi.where = lambda: ca
    sing, parts = [], []
    for k, (t, slot, text, who) in enumerate(LINES):
        segs = ['S', 'M'] if who == 'B' else [who]
        for w in segs:
            raw = WORK / f'l{k:02d}{w}.mp3'
            if not raw.exists(): asyncio.run(tts(text, w, str(raw)))
            # قصّ الصمت ثم ضغط زمني ليناسب المازورة
            trim = WORK / f'l{k:02d}{w}.wav'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(raw), '-af', 'silenceremove=start_periods=1:start_threshold=-40dB,areverse,silenceremove=start_periods=1:start_threshold=-40dB,areverse', str(trim)], check=True)
            d = dur(str(trim)); tempo = max(1.0, d / slot)
            fit = WORK / f'l{k:02d}{w}f.wav'
            chain = []
            while tempo > 2.0: chain.append('atempo=2.0'); tempo /= 2
            chain.append(f'atempo={tempo:.3f}')
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(trim), '-af', ','.join(chain), '-ar', '44100', '-ac', '1', str(fit)], check=True)
            parts.append((t, str(fit), 0.85 if who == 'B' else 1.0))
            sing.append({'who': w, 'a': t, 'b': round(t + dur(str(fit)), 3), 'text': text})
    # مزج الأصوات
    inputs, filt = [], []
    for i, (t, f, g) in enumerate(parts):
        inputs += ['-i', f]; filt.append(f'[{i}:a]adelay={int(t * 1000)}|{int(t * 1000)},volume={g}[a{i}]')
    filt.append(''.join(f'[a{i}]' for i in range(len(parts))) + f'amix=inputs={len(parts)}:normalize=0,apad=whole_dur={DUR}[v]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(filt), '-map', '[v]', '-t', str(DUR), str(HERE / 'voice.wav')], check=True)
    # الموسيقى والمؤثرات
    L = str(SFX)
    ev = []
    for t in (1.0, 3.0): ev.append(['sample', t, f'{L}/mixkit-2261.mp3', 0.55, 0.3, 0.9, 0.3])      # «هيه!» أطفال
    for base in (8.0, 33.0):
        ev += [['sample', base + 2.8, f'{L}/freesound-561089.mp3', 0.9], ['sample', base + 3.2, f'{L}/freesound-561089.mp3', 0.9],   # صفقتين
               ['whoosh_up', base + 3.4, 0.5, 0.4], ['boing', base + 4.5, 0.35], ['boing', base + 5.5, 0.35],                 # ارفع، خطوة يمين/يسار
               ['sample', base + 6.0, f'{L}/freesound-877983.mp3', 0.6, 0.2, 1.0, 0.3], ['sample', base + 7.4, f'{L}/mixkit-2261.mp3', 0.6, 0.3, 0.9, 0.3]]
    for t in (18.0, 18.45, 18.9): ev.append(['sample', t, f'{L}/freesound-167803.mp3', 1.0])           # دُم
    for t in (22.0, 22.45, 22.9): ev.append(['sample', t, f'{L}/freesound-561089.mp3', 0.9])           # تك
    ev += [['bounce', 24.5, 0.6], ['bounce', 25.5, 0.6], ['pop', 16.3, 0.5], ['wah', 27.6, 0.4],
           ['sample', 28.9, f'{L}/mixkit-2350.mp3', 0.35, 0, 1.4, 0.6],                                   # تجمّد (بريق)
           ['sample', 32.35, f'{L}/freesound-170583.mp3', 0.8], ['sample', 32.4, f'{L}/freesound-789793.mp3', 0.8],
           ['sample', 32.5, f'{L}/mixkit-2261.mp3', 0.6, 0.3, 2.0, 0.8], ['ding', 41.2, 0.5]]
    sc = {'duration': DUR, 'bpm': 120, 'key': 'E', 'music_gain': 0.6, 'events': ev, 'sections': [
        {'from': 0, 'to': 8.0, 'style': 'drumparty', 'gain': 0.7, 'melody': False},
        {'from': 8.0, 'to': 29.0, 'style': 'drumparty', 'gain': 0.85},
        {'from': 32.5, 'to': 42.5, 'style': 'drumparty', 'gain': 0.95}]}
    (WORK / 'score.json').write_text(json.dumps(sc, ensure_ascii=False))
    subprocess.run([sys.executable, str(SCORE), str(WORK / 'score.json'), '-o', str(HERE / 'music.wav')], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(HERE / 'voice.wav'), '-i', str(HERE / 'music.wav'), '-filter_complex',
                    '[0:a]volume=1.25[v];[1:a]volume=0.55[m];[v][m]amix=inputs=2:normalize=0[o]', '-map', '[o]', str(HERE / 'mix.wav')], check=True)
    (HERE / 'timeline.js').write_text('window.SING = ' + json.dumps(sing, ensure_ascii=False) + ';\n', encoding='utf-8')
    print('ok', len(sing), 'lines')


if __name__ == '__main__':
    main()
