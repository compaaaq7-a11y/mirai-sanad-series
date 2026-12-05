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
    'خدمات':  dict(theme='ليمون', music='inkbeat',    bpm=100, key='A',  voice='عماد 1714'),
    'تقنية':  dict(theme='بحر',   music='pulse',      bpm=112, key='F#', voice='عماد 1714'),
    'تعليم':  dict(theme='سماء',  music='glock',      bpm=96,  key='F',  voice='فيصل 1716'),
    'صحة':    dict(theme='نعناع', music='dreampad',   bpm=84,  key='E',  voice='ندى 1722'),
    'طبخ':    dict(theme='غابة',  music='oud',        bpm=96,  key='D',  voice='ندى 1722'),
    'تراث':   dict(theme='ورق',   music='oud',        bpm=88,  key='G',  voice='فيصل 1716'),
    'أطفال':  dict(theme='حلوى',  music='kidspop',    bpm=118, key='C',  voice='ندى 1722'),
    'هدايا':  dict(theme='توت',   music='musicbox',   bpm=92,  key='A#', voice='ندى 1722'),
    'تجميل':  dict(theme='غروب',  music='lofi',       bpm=82,  key='C#', voice='ندى 1722'),
    'أعمال':  dict(theme='كهرمان', music='papercraft', bpm=104, key='G',  voice='فيصل 1716'),
    'رياضة':  dict(theme='غروب',  music='chase',      bpm=128, key='E',  voice='عماد 1714'),
    'سفر':    dict(theme='سماء',  music='calypso',    bpm=104, key='D',  voice='ندى 1722'),
}
# الصوت: طبيعي فقط (تسجيل بشري أو مكنة) — لا Edge TTS نهائياً. انظر docs/voices/README.md
for k, v in TOPICS.get(S.get('topic'), {}).items(): S.setdefault(k, v)

blocks = []
for i, b in enumerate(S['blocks']):
    c0, c1 = b['cmd_words']
    t0 = 0.0 if i == 0 else max(0.0, min(W[c0]['start'], W[b['cap'][0]]['start']) - 0.3 - S.get('cmdLead', 0))
    blocks.append({'cmd': b['cmd'], 'cmdFrom': c0, 'cmdTo': c1, 'capFrom': b['cap'][0], 'capTo': b['cap'][1],
                   'key': b.get('key'), 'demo': b['demo'], 'ticks': b.get('ticks'), 'ref': b.get('ref'), 'strike': b.get('strike'), 'from': b.get('from'), 'wingAt': b.get('wingAt'), 't0': round(t0, 3)})
for i, b in enumerate(blocks): b['t1'] = blocks[i + 1]['t0'] if i + 1 < len(blocks) else dur

# خلفية طبيعية من Mixkit (رخصة مجانية تجارية): "bgMixkit": "<الاسم-الرقم>" — تُنزَّل وتُقطَّع إطارات في _bg/ (لا تُحفظ في المستودع)
if S.get('bgMixkit'):
    import re, urllib.request, glob as _g
    bgd = os.path.join(D, '_bg'); os.makedirs(bgd, exist_ok=True)
    key = S['bgMixkit'] + ('|rev' if S.get('bgReverse') else '') + '|loop1'
    kf = os.path.join(bgd, 'clip.txt')
    if not os.path.exists(kf) or open(kf).read() != key:   # تغيّر المقطع: امسح الإطارات القديمة
        for f in _g.glob(os.path.join(bgd, '*')): os.remove(f)
    if not _g.glob(os.path.join(bgd, 'f*.jpg')):
        req = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read()
        page = req('https://mixkit.co/free-stock-video/%s/' % S['bgMixkit']).decode('utf-8', 'ignore')
        src = re.search(r'"contentUrl":"([^"]+)"', page).group(1)
        open(os.path.join(bgd, 'src.mp4'), 'wb').write(req(src))
        vf = 'scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,unsharp=5:5:0.5,fps=30'
        if S.get('bgReverse'): vf = 'reverse,' + vf
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(bgd, 'src.mp4'), '-vf', vf, '-q:v', '3', os.path.join(bgd, 'f%05d.jpg')], check=True)
        # حلقة أمامية ناعمة (لا ذهاب وإياب): آخر ثانية تذوب في أول ثانية، فيستمر المشهد للأمام بلا ارتداد للكاميرا
        from PIL import Image as _I
        fr = sorted(_g.glob(os.path.join(bgd, 'f*.jpg'))); N = len(fr); L = min(30, N // 4)
        head = [_I.open(f).convert('RGB') for f in fr[:L]]
        for i in range(N - L):            # الإطار الجديد i = القديم i+L (الكتابة تتقدّم ولا تدوس ما لم يُقرأ بعد)
            _im = _I.open(fr[i + L]).convert('RGB')
            if i >= N - 2 * L:
                u = (i - (N - 2 * L) + 1) / (L + 1); u = u * u * (3 - 2 * u)
                _im = _I.blend(_im, head[i - (N - 2 * L)], u)
            _im.save(os.path.join(bgd, 'n%05d.jpg' % (i + 1)), quality=90)
        for f in fr: os.remove(f)
        for f in sorted(_g.glob(os.path.join(bgd, 'n*.jpg'))): os.rename(f, os.path.join(bgd, 'f' + os.path.basename(f)[1:]))
        open(kf, 'w').write(key)
    S['bgFrames'], S['bgFps'], S['bgCount'] = '_bg/f%05d.jpg', 30, len(_g.glob(os.path.join(bgd, 'f*.jpg')))
spec = {'theme': S.get('theme', 'كهرمان'), 'bg': S.get('bg'), 'bgImage': S.get('bgImage'), 'colors': S.get('colors'), 'bpm': S.get('bpm', 100), 'duration': dur, 'words': W, 'blocks': blocks, 'checklist': S.get('checklist'), 'card': S.get('card'), 'cardGlyph': S.get('cardGlyph'), 'chipLabel': S.get('chipLabel'), 'veil': S.get('veil', True), 'bgFrames': S.get('bgFrames'), 'bgFps': S.get('bgFps'), 'bgCount': S.get('bgCount'), 'capStyle': S.get('capStyle'), 'cmdLead': S.get('cmdLead', 0)}
html = open(os.path.join(HERE, 'amr-wa-athar.html'), encoding='utf-8').read()
html = html.replace('{{FONTS}}', 'file://' + FONTS).replace('/*SPEC*/', 'window.SPEC = ' + json.dumps(spec, ensure_ascii=False) + ';')
open(os.path.join(D, 'index.html'), 'w', encoding='utf-8').write(html)

# الموسيقى والمؤثرات المرتبطة بالحركة: نقرة لكل حرف يُكتب، ووش عند كل أمر جديد، بوب للعناصر، دينغ على الكلمة المفتاح الأخيرة
ev = []
for i, b in enumerate(blocks):
    LD = S.get('cmdLead', 0); c0 = W[b['cmdFrom']]['start'] - .05 - LD; c1 = W[b['cmdFrom']]['start'] - .05 if LD else W[b['cmdTo']]['end']; n = len(b['cmd'].replace(' ', ''))
    if i: ev.append(['whoosh', b['t0'], 0.35])
    for k in range(0, n, 2): ev.append(['tick', round(c0 + (c1 - c0) * k / n, 3)])
    if b['key'] is not None and b['demo'] not in ('words', 'heart', 'break'): ev.append(['chime' if S.get('music') == 'none' else 'pop', W[b['key']]['start']])
    if b['demo'] == 'stats': ev += [['pop', b['t0'] + .25 + j * .35] for j in range(3)]
    if b['demo'] == 'check': ev += [['tap', W[j]['start']] for j in (b['ticks'] or [])] + [['ding', W[b['key']]['start']]]
    if b['demo'] == 'recap': ev += [['pop', b['t0'] + .3 + j * .45] for j in range(5)]
    if b['demo'] == 'words': ev += [['pop', W[b['from'] if b.get('from') is not None else b['capFrom']]['start']], ['swish', W[b['strike']]['start']], ['chime', W[b['key']]['start']]]
    if b['demo'] == 'wing': ev += [['whoosh', W[b['wingAt'] if b.get('wingAt') is not None else b['capFrom']]['start'], 1.4]]
    if b['demo'] == 'rise': ev += [['shimmer', b['t0'] + .3, b['t1'] - b['t0'] - .6]]
    if b['demo'] == 'heart': ev += [['shimmer', W[b['key']]['start'] - .5, 1.0], ['chime', W[b['key']]['start'] + .5]]
    # آثار صلة الرحم: عُقد وخيوط، هدية، وصل، انقطاع ثم التئام، ميزان
    if b['demo'] == 'threads': ev += [['tick', b['t0'] + .3 + j * .22] for j in range(8)] + [['shimmer', W[b['key']]['start'] - .2, 1.0]]
    if b['demo'] == 'gift': ev += [['whoosh', W[b['key']]['start'] - .9, 1.0], ['shimmer', W[b['key']]['start'] + .1, .6]]
    if b['demo'] == 'connect': ev += [['shimmer', b['t0'] + .4, max(.8, W[b['key']]['start'] - b['t0'] - .4)]]
    if b['demo'] == 'break': ev += [['swish', W[b['key']]['start']], ['chime', b['t1'] - .4]]
    if b['demo'] == 'balance': ev += [['tick', W[b['key']]['start'] - .3], ['tick', W[b['key']]['start'] + .1]]
if S.get('sfx') is False: ev = []   # المحتوى الديني: صوت التلاوة وحده، بلا مؤثرات فوق الآيات
score = {'duration': dur, 'bpm': spec['bpm'], 'key': S.get('key', 'A'), 'music_gain': 1.0,
         'sections': [] if S.get('music') == 'none' else [{'from': 0, 'to': dur, 'style': S.get('music', 'inkbeat')}], 'events': ev}
json.dump(score, open(os.path.join(D, 'score.json'), 'w'), ensure_ascii=False, indent=1)
print('كُتب index.html و score.json —', len(blocks), 'كتل')

if a.render:
    run = lambda *c: subprocess.run(list(c), check=True)
    if not os.path.exists(os.path.join(D, S.get('voice_file', 'voice.mp3'))): sys.exit('ضع voice.mp3 طبيعياً (تسجيل أو مكنة) و words.json (Whisper) أولاً — لا Edge TTS')
    run('python3', os.path.join(SCRIPTS, 'score.py'), os.path.join(D, 'score.json'), '-o', os.path.join(D, 'soundtrack.wav'))
    mix = os.path.join(D, 'mix.m4a')
    run('ffmpeg', '-v', 'error', '-y', '-i', os.path.join(D, S.get('voice_file', 'voice.mp3')), '-i', os.path.join(D, 'soundtrack.wav'), '-filter_complex',
        '[1:a]volume=' + str(S.get('bed_gain', 0.32)) + '[m];[0:a]volume=1.0,apad[v];[v][m]amix=inputs=2:duration=longest:normalize=0,atrim=0:%s,loudnorm=I=-14:TP=-1.5' % dur,
        '-c:a', 'aac', '-b:a', '192k', mix)
    run('node', os.path.join(SCRIPTS, 'rec_html_par.mjs'), os.path.join(D, 'index.html'), os.path.join(D, S.get('out', 'video.mp4')), str(dur), a.parts, mix)
