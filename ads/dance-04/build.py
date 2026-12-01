#!/usr/bin/env python3
"""يبني dance4.html من القالب بتضمين قطعة الشخصيات الرسمية v2 (الشكل يبقى مصدراً واحداً)."""
import os
here = os.path.dirname(os.path.abspath(__file__))
part = open(os.path.join(here, '../characters/chars-v2.part.svg'), encoding='utf-8').read()
defs, chars = part.split('<!-- CHARS -->')
src = open(os.path.join(here, 'dance4.src.html'), encoding='utf-8').read()
out = src.replace('<!--DEFS-->', defs.replace('<!-- DEFS -->', '')).replace('<!--CHARS-->', chars)
open(os.path.join(here, 'dance4.html'), 'w', encoding='utf-8').write(out)
print('dance4.html', len(out))
