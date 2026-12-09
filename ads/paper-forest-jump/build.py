"""يركّب paper-forest.html من شكل سند وميراي الرسمي (chars-v2.part.svg) + محرّك paper-forest.js."""
from pathlib import Path
here = Path(__file__).parent
part = (here / '../characters/chars-v2.part.svg').read_text(encoding='utf-8')
defs, chars = part.split('<!-- CHARS -->')
defs = defs.replace('<!-- DEFS -->', '')
html = f'''<!doctype html><html><head><meta charset="utf-8"><style>html,body{{margin:0;background:#000;overflow:hidden}}svg{{display:block;width:1080px;height:1920px}}</style></head><body>
<svg id="v" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg">
<defs>{defs}
  <linearGradient id="skyP" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f7dfb8"/><stop offset=".55" stop-color="#f9ecd2"/><stop offset="1" stop-color="#ffd6a3"/></linearGradient>
  <filter id="fxSticker" x="-15%" y="-10%" width="130%" height="120%">
    <feMorphology in="SourceAlpha" operator="dilate" radius="11" result="d"/><feFlood flood-color="#fffaf0"/><feComposite in2="d" operator="in" result="white"/>
    <feGaussianBlur in="d" stdDeviation="10" result="sb"/><feOffset in="sb" dx="8" dy="14" result="so"/><feFlood flood-color="#3a2410" flood-opacity=".35"/><feComposite in2="so" operator="in" result="shadow"/>
    <feTurbulence type="fractalNoise" baseFrequency=".03" numOctaves="2" seed="4" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="3" result="ink"/>
    <feMerge><feMergeNode in="shadow"/><feMergeNode in="white"/><feMergeNode in="ink"/></feMerge></filter>
  <filter id="fxLayer" x="-10%" y="-20%" width="120%" height="140%"><feGaussianBlur in="SourceAlpha" stdDeviation="8"/><feOffset dx="3" dy="-9" result="o"/><feFlood flood-color="#2b1d14" flood-opacity=".3"/><feComposite in2="o" operator="in" result="sh"/><feMerge><feMergeNode in="sh"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <filter id="fxDrop" x="-20%" y="-20%" width="140%" height="150%"><feGaussianBlur in="SourceAlpha" stdDeviation="6"/><feOffset dx="5" dy="9" result="o"/><feFlood flood-color="#2b1d14" flood-opacity=".32"/><feComposite in2="o" operator="in" result="sh"/><feMerge><feMergeNode in="sh"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <filter id="fxPaper" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="3" seed="2"/><feColorMatrix values="0 0 0 0 .35  0 0 0 0 .25  0 0 0 0 .15  0 0 0 .16 0"/></filter>
  <filter id="fxFiber" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".012 .09" numOctaves="2" seed="9"/><feColorMatrix values="0 0 0 0 .4  0 0 0 0 .3  0 0 0 0 .2  0 0 0 .07 0"/></filter>
  <filter id="fxGrain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="1.4" numOctaves="1" seed="1" id="grainSeed"/><feColorMatrix type="saturate" values="0"/></filter>
  <filter id="fxGold" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="7" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <filter id="fxGlow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="9" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <pattern id="dotsP" width="16" height="16" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><circle cx="8" cy="8" r="3" fill="#2b1d14" opacity=".16"/></pattern>
  <radialGradient id="vig" cx=".5" cy=".5" r=".75"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#1a0f05" stop-opacity=".5"/></radialGradient>
  <radialGradient id="poolG" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffd98a" stop-opacity=".6"/><stop offset="1" stop-color="#ffd98a" stop-opacity="0"/></radialGradient>
</defs>
<g id="cam">
  <rect width="1080" height="1920" fill="url(#skyP)"/>
  <g id="back"></g>
  <ellipse cx="545" cy="1300" rx="520" ry="420" fill="url(#poolG)"/>
  <g id="mid"></g>
  <g id="chars">{chars}</g>
  <g id="fx"></g>
  <g id="front"></g>
</g>
<rect width="1080" height="1920" filter="url(#fxPaper)"/>
<rect width="1080" height="1920" filter="url(#fxFiber)"/>
<rect width="1080" height="1920" filter="url(#fxGrain)" opacity=".05"/>
<rect width="1080" height="1920" fill="url(#vig)"/>
</svg>
<script src="paper-forest.js"></script></body></html>'''
(here / 'paper-forest.html').write_text(html, encoding='utf-8')
print('ok')
