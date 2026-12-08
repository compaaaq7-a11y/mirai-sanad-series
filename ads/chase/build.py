#!/usr/bin/env python3
"""يبني chase.html من القالب بتضمين قطعة الشخصيات الرسمية v2 (مصدر واحد للشكل)، مع فصل سند وميراي في غلافين."""
import os
here = os.path.dirname(os.path.abspath(__file__))
part = open(os.path.join(here, '../characters/chars-v2.part.svg'), encoding='utf-8').read()
defs, chars = part.split('<!-- CHARS -->')
cut = chars.index('<!-- ================= ميراي')
src = open(os.path.join(here, 'chase.src.html'), encoding='utf-8').read()
out = src.replace('<!--DEFS-->', defs.replace('<!-- DEFS -->', '')).replace('<!--S-->', chars[:cut]).replace('<!--M-->', chars[cut:])
open(os.path.join(here, 'chase.html'), 'w', encoding='utf-8').write(out)
print('chase.html', len(out))
