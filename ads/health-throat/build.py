# يدمج شخصية سند الرسمية (chars-v2.part.svg) في الصفحة: index.src.html ← index.html
src=open('index.src.html').read(); part=open('../characters/chars-v2.part.svg').read()
defs,chars=part.split('<!-- CHARS -->'); defs=defs.replace('<!-- DEFS -->','')
open('index.html','w').write(src.replace('<!--SDEFS-->',defs).replace('<!--SANAD-->',chars))
print('ok')
