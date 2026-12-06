# يبني karb.html من رأس dua.html (الخط المضمَّن والتدرّجات) + مشهد «الكرب» الخاص به.
# python3 build.py  →  karb.html
from pathlib import Path
here = Path(__file__).parent
src = (here / '../dua-desert/dua.html').read_text(encoding='utf-8').split('\n')
font_css = src[0]                                   # @font-face Sch (الخط 18) مضمَّن
defs = '\n'.join(src[6:17])                          # تدرّجات الشمس والهالة والمرشّحات
css2 = ('.dua{font-family:Sch,serif;font-size:58px;fill:#fff4dc;text-anchor:middle;direction:rtl;paint-order:stroke;stroke:#2a1608;stroke-opacity:.4;stroke-width:6px}'
        '.ya{font-family:Sch,serif;font-size:96px;fill:#fff1d6;text-anchor:middle;direction:rtl;paint-order:stroke;stroke:#2a1608;stroke-opacity:.45;stroke-width:8px}')
css3 = 'html,body{margin:0;background:#2a1a12;overflow:hidden}svg{display:block;width:1080px;height:1920px}</style></head><body>'
svg = f'''<!-- «يا الله… في الكرب» (تجريبي) — رجل الصحراء يشقّ عاصفة رملية، يتعثّر وينادي «يا الله»، ثم يسقط على ركبتيه ويدعو بدعاء الكرب
     بصوت صاحب القناة، فتهدأ الريح وينجلي الغبار ويطلع الفجر عليه. لقطة واحدة واسعة ثابتة (اهتزاز خفيف في العصفة فقط). -->
<svg id="v" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg">
<defs>
{defs}
  <linearGradient id="ray" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff2c8" stop-opacity=".55"/><stop offset="1" stop-color="#ffd890" stop-opacity="0"/></linearGradient>
  <radialGradient id="dustB" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#b07a4e" stop-opacity=".75"/><stop offset=".6" stop-color="#9a6844" stop-opacity=".35"/><stop offset="1" stop-color="#8a5a3c" stop-opacity="0"/></radialGradient>
  <linearGradient id="wallG" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8a5a3c" stop-opacity="0"/><stop offset=".06" stop-color="#8a5a3c" stop-opacity=".7"/><stop offset=".14" stop-color="#7a4e34" stop-opacity=".95"/><stop offset="1" stop-color="#7a4e34" stop-opacity=".95"/></linearGradient>
  <filter id="blur12" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="12"/></filter>
</defs>
<g id="cam">
  <rect x="-200" y="-900" width="1480" height="3200" fill="url(#skyG)"/>
  <g id="sun"><circle id="halo" r="560" fill="url(#sunHalo)"/><circle id="disc" r="120" fill="url(#sunDisc)"/></g>
  <g id="rays"></g>
  <g id="shamsa" fill="none" stroke="#ffe7aa" stroke-linecap="round"></g>
  <g id="wallBack"></g>
  <g id="dustBack"></g>
  <g id="dunes"></g>
  <g id="prints"></g>
  <g id="sand"></g>
  <g id="flaskW"></g>
  <g id="man"></g>
  <g id="motes"></g>
  <g id="fore"></g>
  <g id="dustFront"></g>
  <rect id="dustVeil" x="-200" y="-900" width="1480" height="3200" fill="#9a6a46" opacity=".3"/>
</g>
<image id="tex" x="0" y="0" width="1080" height="1920" opacity=".1" style="mix-blend-mode:overlay" preserveAspectRatio="none"/>
<rect width="1080" height="1920" fill="url(#vig)"/>
<g id="orn" fill="none" stroke="#f3d48a" stroke-linecap="round" stroke-linejoin="round" filter="url(#txtGlow)"></g>
<g id="txt" filter="url(#txtGlow)">
  <text id="ya0" class="ya" x="540" y="640" opacity="0">يَا اللّٰه</text><text id="ya1" class="ya" x="540" y="640" opacity="0">يَا اللّٰه</text><text id="ya2" class="ya" x="540" y="640" opacity="0">يَا اللّٰه</text>
  <g id="dl0" opacity="0"><text class="dua" x="540" y="600">لَا إِلَٰهَ إِلَّا اللَّهُ</text><text class="dua" x="540" y="686">الْعَظِيمُ الْحَلِيمُ</text></g>
  <g id="dl1" opacity="0"><text class="dua" x="540" y="600">لَا إِلَٰهَ إِلَّا اللَّهُ</text><text class="dua" x="540" y="686">رَبُّ الْعَرْشِ الْعَظِيمِ</text></g>
  <g id="dl2" opacity="0"><text class="dua" x="540" y="560">لَا إِلَٰهَ إِلَّا اللَّهُ</text><text class="dua" x="540" y="646">رَبُّ السَّمَاوَاتِ وَالْأَرْضِ</text><text class="dua" x="540" y="732">وَرَبُّ الْعَرْشِ الْكَرِيمِ</text></g>
  <g id="dl3" opacity="0"><text class="dua" x="540" y="640">اللَّهُمَّ آمِين</text></g>
</g>
</svg>'''
js = (here / 'karb.js').read_text(encoding='utf-8')
(here / 'karb.html').write_text('\n'.join([font_css, css2, css3, svg, '<script>', js, '</script>', '</body></html>']), encoding='utf-8')
print('karb.html')
