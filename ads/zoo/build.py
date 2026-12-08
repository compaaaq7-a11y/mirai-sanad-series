#!/usr/bin/env python3
"""يبني zoo.html من القالب بتضمين قطعة الشخصيات الرسمية v2 (مصدر واحد للشكل)، مع فصل سند وميراي في غلافين."""
import os
here = os.path.dirname(os.path.abspath(__file__))
part = open(os.path.join(here, '../characters/chars-v2.part.svg'), encoding='utf-8').read()
defs, chars = part.split('<!-- CHARS -->')
cut = chars.index('<!-- ================= ميراي')
src = open(os.path.join(here, 'zoo.src.html'), encoding='utf-8').read()
out = src.replace('<!--DEFS-->', defs.replace('<!-- DEFS -->', '')).replace('<!--S-->', chars[:cut]).replace('<!--M-->', chars[cut:])
open(os.path.join(here, 'zoo.html'), 'w', encoding='utf-8').write(out)
print('zoo.html', len(out))
