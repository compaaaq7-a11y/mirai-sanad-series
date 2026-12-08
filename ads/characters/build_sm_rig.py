"""يولّد sanad-mirai.parts.js من الرسم المعتمد chars-v2.part.svg:
الرأس والجذع كما هما حرفياً (لا يتغيّر الشكل)، أما الأطراف فيرسمها sanad-mirai.js بلا فواصل.
python3 ads/characters/build_sm_rig.py"""
import json, re, pathlib
here = pathlib.Path(__file__).parent
L = (here / 'chars-v2.part.svg').read_text().split('\n')
txt = '\n'.join(L)
defs = txt[txt.index('<!-- DEFS -->') + 13: txt.index('<!-- CHARS -->')]
ids = re.findall(r'id="([A-Za-z]+)"', defs)
def pre(s):
    for i in ids:
        s = s.replace(f'id="{i}"', f'id="sm_{i}"').replace(f'url(#{i})', f'url(#sm_{i})')
    return s
def mark(s, w):
    s = s.replace(f'<g id="{w}E" stroke="none">', '<g stroke="none" transform="__E__">')
    s = s.replace(f'<g id="{w}P">', '<g transform="__P__">')
    s = s.replace(f'<path id="{w}M" d=""', '<path d="__M__"').replace(f'<path id="{w}T" d=""', '<path d="__T__"')
    return re.sub(r' id="[A-Za-z]+"', '', s)
rng = lambda a, b: '\n'.join(L[a - 1:b])   # أسطر بترقيم يبدأ من 1
P = {'defs': pre(defs),
     'S': {'torso': pre(rng(29, 45)), 'neck': pre(rng(47, 47)), 'head': pre(mark(rng(50, 66), 'S'))},
     'M': {'torso': pre(rng(80, 87)), 'neck': pre(rng(89, 89)), 'head': pre(mark(rng(91, 118), 'M'))}}
(here / 'sanad-mirai.parts.js').write_text('// مولَّد آلياً من chars-v2.part.svg عبر build_sm_rig.py — لا تعدّله يدوياً\nwindow.SM_PARTS = ' + json.dumps(P, ensure_ascii=False) + ';\n')
print('ok', len(json.dumps(P)))
