# يبني sea.html: «سفينة في العاصفة» — آيات الأنعام 63–65 بصوت التلاوة من مقطع صاحب القناة، مكتوبة على وقتها.
# الخط المضمَّن والتدرّجات من رأس dua.html.   python3 build.py  →  sea.html
from pathlib import Path
here = Path(__file__).parent
src = (here / '../dua-desert/dua.html').read_text(encoding='utf-8').split('\n')
font_css, defs = src[0], '\n'.join(src[6:17])
css2 = ('.ay{font-family:Sch,serif;font-size:52px;fill:#fff4dc;text-anchor:middle;direction:rtl;paint-order:stroke;stroke:#0a1020;stroke-opacity:.55;stroke-width:7px}'
        '.num{font-family:Sch,serif;font-size:24px;fill:#f3d48a;stroke:none;text-anchor:middle}')
css3 = 'html,body{margin:0;background:#05070f;overflow:hidden}svg{display:block;width:1080px;height:1920px}</style></head><body>'
P = [['قُلْ مَنْ يُنَجِّيكُمْ', 'مِنْ ظُلُمَاتِ الْبَرِّ وَالْبَحْرِ'], ['تَدْعُونَهُ تَضَرُّعًا وَخُفْيَةً'],
     ['لَئِنْ أَنْجَانَا مِنْ هَٰذِهِ', 'لَنَكُونَنَّ مِنَ الشَّاكِرِينَ'], ['قُلِ اللَّهُ يُنَجِّيكُمْ مِنْهَا', 'وَمِنْ كُلِّ كَرْبٍ'],
     ['ثُمَّ أَنْتُمْ تُشْرِكُونَ'], ['قُلْ هُوَ الْقَادِرُ عَلَىٰ أَنْ يَبْعَثَ', 'عَلَيْكُمْ عَذَابًا'],
     ['مِنْ فَوْقِكُمْ', 'أَوْ مِنْ تَحْتِ أَرْجُلِكُمْ'], ['أَوْ يَلْبِسَكُمْ شِيَعًا', 'وَيُذِيقَ بَعْضَكُمْ بَأْسَ بَعْضٍ'],
     ['انْظُرْ كَيْفَ نُصَرِّفُ الْآيَاتِ', 'لَعَلَّهُمْ يَفْقَهُونَ']]
txt = ''
for i, ls in enumerate(P):
    ys = [448, 530] if len(ls) == 2 else [488]
    txt += f'  <g id="p{i}" opacity="0">' + ''.join(f'<text class="ay" x="540" y="{y}">{l}</text>' for l, y in zip(ls, ys)) + '</g>\n'
svg = f'''<!-- «قل من ينجيكم» — سفينة في بحر هائج وإعصار، الناس يرفعون أيديهم يستغيثون الله، فيسكن البحر ويصلون البرّ، ثم ينصرفون…
     ثم تعود الغيوم تذكيراً «قل هو القادر»، وتنتهي بسماء صافية. لقطة واحدة واسعة ثابتة؛ الاهتزاز مع البرق والزلزلة فقط. -->
<svg id="v" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg">
<defs>
{defs}
  <radialGradient id="moonG" cx=".42" cy=".4" r=".6"><stop offset="0" stop-color="#fffbea"/><stop offset=".8" stop-color="#f1e8c8"/><stop offset="1" stop-color="#d9cfa8"/></radialGradient>
  <radialGradient id="moonH" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#dfe8ff" stop-opacity=".45"/><stop offset="1" stop-color="#dfe8ff" stop-opacity="0"/></radialGradient>
  <linearGradient id="glintG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff6d8" stop-opacity=".7"/><stop offset="1" stop-color="#fff6d8" stop-opacity="0"/></linearGradient>
</defs>
<g id="cam">
  <rect x="-200" y="-900" width="1480" height="3200" fill="url(#skyG)"/>
  <g id="stars"></g>
  <circle id="moonHalo" cx="830" cy="215" r="260" fill="url(#moonH)" opacity="0"/>
  <circle id="moon" cx="830" cy="215" r="52" fill="url(#moonG)" opacity="0"/>
  <g id="clouds"></g>
  <g id="bolts"></g>
  <g id="seaB"></g>
  <ellipse id="glint" cx="830" cy="1180" rx="34" ry="150" fill="#fff6d8" filter="url(#blur30)" opacity="0"/>
  <g id="shore"></g>
  <g id="ship"></g>
  <g id="seaM"></g>
  <g id="seaF"></g>
  <g id="landScene" opacity="0"></g>
  <g id="rain"></g>
  <rect id="flash" x="-200" y="-900" width="1480" height="3200" fill="#dfe6ff" opacity="0"/>
</g>
<rect width="1080" height="1920" fill="url(#vig)"/>
<g id="orn" fill="none" stroke="#f3d48a" stroke-linecap="round" stroke-linejoin="round" filter="url(#txtGlow)"></g>
<g id="txt" filter="url(#txtGlow)">
{txt}</g>
</svg>'''
js = (here / 'sea.js').read_text(encoding='utf-8')
(here / 'sea.html').write_text('\n'.join([font_css, css2, css3, svg, '<script>', js, '</script>', '</body></html>']), encoding='utf-8')
print('sea.html')
