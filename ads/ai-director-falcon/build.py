#!/usr/bin/env python3
"""يبني falcon.html من القالب بتضمين قطعة الشخصيات الرسمية v2 (الشكل يبقى مصدراً واحداً)."""
import os
here = os.path.dirname(os.path.abspath(__file__))
part = open(os.path.join(here, '../characters/chars-v2.part.svg'), encoding='utf-8').read()
defs, chars = part.split('<!-- CHARS -->')
src = open(os.path.join(here, 'falcon.src.html'), encoding='utf-8').read()
out = src.replace('<!--DEFS-->', defs.replace('<!-- DEFS -->', '')).replace('<!--CHARS-->', chars)
open(os.path.join(here, 'falcon.html'), 'w', encoding='utf-8').write(out)
print('falcon.html', len(out))
