#!/usr/bin/env python3
"""يبني chili.html: يضمّن قطعة الشخصيات الرسمية v2 (مصدر واحد للشكل) + chili.js."""
import os
here = os.path.dirname(os.path.abspath(__file__))
part = open(os.path.join(here, '../characters/chars-v2.part.svg'), encoding='utf-8').read()
defs, chars = part.split('<!-- CHARS -->')
src = open(os.path.join(here, 'chili.src.html'), encoding='utf-8').read()
js = open(os.path.join(here, 'chili.js'), encoding='utf-8').read()
out = src.replace('<!--DEFS-->', defs.replace('<!-- DEFS -->', '')).replace('<!--CHARS-->', chars).replace('<!--JS-->', js)
open(os.path.join(here, 'chili.html'), 'w', encoding='utf-8').write(out)
print('chili.html', len(out))
