#!/usr/bin/env python3
"""بنّاء أسلوب «أمرٌ وأثر»: spec.json + words.json  ->  index.html + score.json (+ الموسيقى والمزج والفيديو بـ --render).

spec.json:
{ "theme": "كهرمان", "bpm": 100, "key": "A", "duration": 34.9, "voice": "voice.mp3",
  "checklist": ["الفكرة", ...],
  "blocks": [ {"cmd": "شعارٌ متحرك", "cmd_words": [0,1], "cap": [2,7], "key": 5, "demo": "spot"}, ... ] }
demo: spot | orbit | timeline | stats | check | recap | loop   (ticks: فهارس كلمات علامات الصح في check)
"""
import json, os, sys, subprocess, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.abspath(os.path.join(HERE, '../../salam-skill/scripts'))
FONTS = os.path.abspath(os.path.join(HERE, '../../salam-skill/engine/fonts'))

ap = argparse.ArgumentParser(); ap.add_argument('dir'); ap.add_argument('--render', action='store_true'); ap.add_argument('--parts', default='4')
a = ap.parse_args(); D = os.path.abspath(a.dir)
S = json.load(open(os.path.join(D, 'spec.json'), encoding='utf-8'))
W = json.load(open(os.path.join(D, 'words.json'), encoding='utf-8'))
dur = float(S['duration'])

# قوالب الموضوع: السمة (الخلفية والألوان) + الموسيقى + النبض + المقام + الصوت المقترح. أي مفتاح في spec.json يغلب القالب.
# لا تكرّر: غيّر المقام/النبض أو الأسلوب إن كان مسجّلاً في ads/music-log.md لإعلان سابق.
TOPICS = {
    'خدمات':  dict(theme='ليمون', music='inkbeat',    bpm=100, key='A',  voice='حماسي'),
    'تقنية':  dict(theme='بحر',   music='pulse',      bpm=112, key='F#', voice='حماسي'),
    'تعليم':  dict(theme='سماء',  music='glock',      bpm=96,  key='F',  voice='هادئ'),
    'صحة':    dict(theme='نعناع', music='dreampad',   bpm=84,  key='E',  voice='دافئة'),
    'طبخ':    dict(theme='غابة',  music='oud',        bpm=96,  key='D',  voice='دافئة'),
    'تراث':   dict(theme='ورق',   music='oud',        bpm=88,  key='G',  voice='هادئ'),
    'أطفال':  dict(theme='حلوى',  music='kidspop',    bpm=118, key='C',  voice='مرحة'),
    'هدايا':  dict(theme='توت',   music='musicbox',   bpm=92,  key='A#', voice='دافئة'),
    'تجميل':  dict(theme='غروب',  music='lofi',       bpm=82,  key='C#', voice='دافئة'),
    'أعمال':  dict(theme='كهرمان', music='papercraft', bpm=104, key='G',  voice='هادئ'),
    'رياضة':  dict(theme='غروب',  music='chase',      bpm=128, key='E',  voice='حماسي'),
    'سفر':    dict(theme='سماء',  music='calypso',    bpm=104, key='D',  voice='مرحة'),
}
# مكتبة الأصوات (docs/voices/README.md): اسم القالب -> (الصوت، السرعة، الطبقة)
VOICES = {
    'حماسي': ('ar-BH-AliNeural', '+16%', '+45Hz'),     # الأقرب لطاقة ونبرة المقطع المرجعي (حادّ متحمّس)
    'هادئ':  ('ar-SA-HamedNeural', '+0%', '-4Hz'),
    'دافئة': ('ar-SA-ZariyahNeural', '+8%', '+0Hz'),
    'مرحة':  ('ar-IQ-RanaNeural', '+10%', '+40Hz'),
}
for k, v in TOPICS.get(S.get('topic'), {}).items(): S.setdefault(k, v)

blocks = []
for i, b in enumerate(S['blocks']):
    c0, c1 = b['cmd_words']
    t0 = 0.0 if i == 0 else max(0.0, min(W[c0]['start'], W[b['cap'][0]]['start']) - 0.3)
    blocks.append({'cmd': b['cmd'], 'cmdFrom': c0, 'cmdTo': c1, 'capFrom': b['cap'][0], 'capTo': b['cap'][1],
                   'key': b.get('key'), 'demo': b['demo'], 'ticks': b.get('ticks'), 't0': round(t0, 3)})
for i, b in enumerate(blocks): b['t1'] = blocks[i + 1]['t0'] if i + 1 < len(blocks) else dur

spec = {'theme': S.get('theme', 'كهرمان'), 'bg': S.get('bg'), 'bgImage': S.get('bgImage'), 'colors': S.get('colors'), 'bpm': S.get('bpm', 100), 'duration': dur, 'words': W, 'blocks': blocks, 'checklist': S.get('checklist')}
html = open(os.path.join(HERE, 'amr-wa-athar.html'), encoding='utf-8').read()
html = html.replace('{{FONTS}}', 'file://' + FONTS).replace('/*SPEC*/', 'window.SPEC = ' + json.dumps(spec, ensure_ascii=False) + ';')
open(os.path.join(D, 'index.html'), 'w', encoding='utf-8').write(html)

# الموسيقى والمؤثرات المرتبطة بالحركة: نقرة لكل حرف يُكتب، ووش عند كل أمر جديد، بوب للعناصر، دينغ على الكلمة المفتاح الأخيرة
ev = []
for i, b in enumerate(blocks):
    c0, c1 = W[b['cmdFrom']]['start'] - .05, W[b['cmdTo']]['end']; n = len(b['cmd'].replace(' ', ''))
    if i: ev.append(['whoosh', b['t0'], 0.35])
    for k in range(0, n, 2): ev.append(['tick', round(c0 + (c1 - c0) * k / n, 3)])
    if b['key'] is not None: ev.append(['pop', W[b['key']]['start']])
    if b['demo'] == 'stats': ev += [['pop', b['t0'] + .25 + j * .35] for j in range(3)]
    if b['demo'] == 'check': ev += [['tap', W[j]['start']] for j in (b['ticks'] or [])] + [['ding', W[b['key']]['start']]]
    if b['demo'] == 'recap': ev += [['pop', b['t0'] + .3 + j * .45] for j in range(5)]
score = {'duration': dur, 'bpm': spec['bpm'], 'key': S.get('key', 'A'), 'music_gain': 1.0,
         'sections': [{'from': 0, 'to': dur, 'style': S.get('music', 'inkbeat')}], 'events': ev}
json.dump(score, open(os.path.join(D, 'score.json'), 'w'), ensure_ascii=False, indent=1)
print('كُتب index.html و score.json —', len(blocks), 'كتل')

if a.render:
    run = lambda *c: subprocess.run(list(c), check=True)
    vt = os.path.join(D, 'voice.txt')
    if not os.path.exists(os.path.join(D, S.get('voice_file', 'voice.mp3'))) and os.path.exists(vt):
        v, r, p = VOICES.get(S.get('voice'), (S.get('voice'), '+12%', '+0Hz'))
        run('python3', os.path.join(SCRIPTS, 'tts.py'), vt, '-o', os.path.join(D, 'voice.mp3'), '--words', os.path.join(D, 'words.json'), '--voice', v, '--rate=' + r, '--pitch=' + p)
        print('صُنع الصوت — راجع فهارس الكلمات في spec.json ثم أعد التشغيل'); sys.exit(0)
    run('python3', os.path.join(SCRIPTS, 'score.py'), os.path.join(D, 'score.json'), '-o', os.path.join(D, 'soundtrack.wav'))
    mix = os.path.join(D, 'mix.m4a')
    run('ffmpeg', '-v', 'error', '-y', '-i', os.path.join(D, S.get('voice_file', 'voice.mp3')), '-i', os.path.join(D, 'soundtrack.wav'), '-filter_complex',
        '[1:a]volume=0.32[m];[0:a]volume=1.0,apad[v];[v][m]amix=inputs=2:duration=longest:normalize=0,atrim=0:%s,loudnorm=I=-14:TP=-1.5' % dur,
        '-c:a', 'aac', '-b:a', '192k', mix)
    run('node', os.path.join(SCRIPTS, 'rec_html_par.mjs'), os.path.join(D, 'index.html'), os.path.join(D, S.get('out', 'video.mp4')), str(dur), a.parts, mix)
