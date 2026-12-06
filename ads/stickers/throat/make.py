# يولّد صفحات الملصقات الخمس (حلقة شفافة 512×512) — تُلتقط بـ character-animation/scripts/capture_frames.mjs
HEAD='''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:"Scheherazade New";src:url(fonts/ScheherazadeNew-700-arabic.woff2) format("woff2");font-weight:700}
html,body{margin:0;background:transparent}svg{display:block}text{font-family:"Scheherazade New";font-weight:700;text-anchor:middle}
.ink{stroke:#3a2416;stroke-width:6;stroke-linejoin:round;stroke-linecap:round}</style></head><body>
<svg id="root" xmlns="http://www.w3.org/2000/svg" viewBox="%s" width="512" height="512"><defs>
<filter id="stk" x="-20%%" y="-20%%" width="140%%" height="140%%"><feMorphology in="SourceAlpha" operator="dilate" radius="%s" result="d"/>
<feFlood flood-color="#fff"/><feComposite in2="d" operator="in" result="w"/><feGaussianBlur in="d" stdDeviation="%s" result="b"/><feOffset in="b" dy="%s" result="bo"/>
<feFlood flood-color="#3a2416" flood-opacity=".28"/><feComposite in2="bo" operator="in" result="sh"/>
<feMerge><feMergeNode in="sh"/><feMergeNode in="w"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<radialGradient id="hot"><stop offset="0" stop-color="#e0452f" stop-opacity=".85"/><stop offset=".5" stop-color="#e0452f" stop-opacity=".3"/><stop offset="1" stop-color="#e0452f" stop-opacity="0"/></radialGradient>
</defs><g filter="url(#stk)" id="art">%s</g></svg>
<script>
const NS='http://www.w3.org/2000/svg',TAU=Math.PI*2;function el(tag,a,p){const e=document.createElementNS(NS,tag);for(const k in a)e.setAttribute(k,a[k]);if(p)p.appendChild(e);return e;}
const $=id=>document.getElementById(id),art=$('art'),cl=x=>Math.max(0,Math.min(1,x)),sm=x=>x*x*(3-2*x);
function bubble(x,y,w,h,txt,size,tail){const g=el('g',{},art);el('path',{d:`M${x+40} ${y} H${x+w-40} Q${x+w} ${y} ${x+w} ${y+40} V${y+h-40} Q${x+w} ${y+h} ${x+w-40} ${y+h} H${tail[0]+40} L${tail[0]} ${tail[1]} L${tail[0]+5} ${y+h} H${x+40} Q${x} ${y+h} ${x} ${y+h-40} V${y+40} Q${x} ${y} ${x+40} ${y} Z`,fill:'#fff',class:'ink'},g);
 const t=el('text',{x:x+w/2,y:y+h/2+size*0.33,'font-size':size,fill:'#3a2416'},g);t.textContent=txt;return g;}
function heart(p){return el('path',{d:'M0 12 C-22 -6 -30 -20 -18 -30 C-8 -38 0 -30 0 -22 C0 -30 8 -38 18 -30 C30 -20 22 -6 0 12 Z',fill:'#e0566a',stroke:'#3a2416','stroke-width':4},p);}
%s
window.DURATION=T;window.engineReady=document.fonts.ready.then(()=>{step(0);return true;});window.seek=t=>{step(t);return true;};
</script></body></html>'''
SAN='<!--INCLUDE:../../characters/chars-v2.part.svg-->'
COMMON_S='''
$('M').style.display='none';
function smouth(open,pain){const [x0,x1,y]=[318,424,995],cx=(x0+x1)/2,w=(x1-x0)/2,lo=y+28+open*50;
 if(pain){$('SM').setAttribute('d','M334 1014 Q 371 990 408 1014 Q 371 1004 334 1014 Z');$('ST').setAttribute('d','');return;}
 $('SM').setAttribute('d',`M${x0} ${y} Q ${cx} ${lo+10} ${x1} ${y} Q ${cx} ${y+14-open*6} ${x0} ${y} Z`);
 $('ST').setAttribute('d',open>0.2?`M${cx-w*.5} ${lo-8} Q ${cx} ${lo-22-open*8} ${cx+w*.5} ${lo-8} Q ${cx} ${lo+2} ${cx-w*.5} ${lo-8} Z`:'');}
function blink(u,ph){const bt=(u+ph)%1;return bt<.02?1-bt/.02*.5:bt<.045?.08:bt<.075?.08+(bt-.045)/.03*.92:1;}
'''
SORE=COMMON_S+'''
const T=2.6;

const red=el('ellipse',{cx:370,cy:1178,rx:58,ry:30,fill:'url(#hot)'},$('S'));
const arm=el('g',{},$('S'));const D='M282 1205 Q 236 1290 258 1336 Q 298 1268 344 1190';
el('path',{d:D,fill:'none',stroke:'#3a2416','stroke-width':64,'stroke-linecap':'round','stroke-linejoin':'round'},arm);el('path',{d:D,fill:'none',stroke:'url(#plaid)','stroke-width':52,'stroke-linecap':'round','stroke-linejoin':'round'},arm);
el('circle',{cx:352,cy:1180,r:31,fill:'url(#skinS)',stroke:'#3a2416','stroke-width':6},arm);$('SaL').style.display='none';
const heat=[0,1,2].map(k=>el('path',{d:'M0 0 q12 -18 0 -36 q-12 -18 0 -36',fill:'none',stroke:'#e0452f','stroke-width':7,'stroke-linecap':'round'},art));
const bub=bubble(600,690,560,200,'حلقي يؤلمني',92,[600,880]);
function step(t){const u=(t/T)%1, w=Math.max(0,1-Math.abs(u-.35)/.2);
 $('S').setAttribute('transform',`translate(370 1712) scale(1 ${(1-.012*Math.cos(u*TAU)-w*.012).toFixed(4)}) translate(-370 -1712)`);
 $('SH').setAttribute('transform',`rotate(${(-6+1.5*Math.sin(u*TAU)-w*5).toFixed(2)} 370 1150)`);
 $('SaR').setAttribute('transform','rotate(-12 462 1205)');
 $('SE').setAttribute('transform',`translate(0 905) scale(1 ${Math.min(blink(u,.75),1-w*.75).toFixed(3)}) translate(0 -905)`);$('SP').setAttribute('transform','translate(0 6)');smouth(0,true);
 red.setAttribute('opacity',(.55+.4*w).toFixed(2));
 heat.forEach((h,k)=>{const q=(u+k/3)%1;h.setAttribute('transform',`translate(${470+k*40} ${1200-q*140})`);h.setAttribute('opacity',(Math.sin(q*Math.PI)*.85).toFixed(2));});
 bub.setAttribute('transform',`translate(880 790) scale(${(1+.04*w).toFixed(3)}) rotate(${(Math.sin(u*TAU)*1.5).toFixed(2)}) translate(-880 -790)`);}
'''
SALAM=COMMON_S+'''
const T=3;
function wave(k){if(k<.08)return -10*Math.sin(k/.08*Math.PI);if(k<.28){const u=(k-.08)/.2;return 100*sm(u)+14*Math.sin(u*Math.PI);}
 if(k<.72){const u=(k-.28)/.44;return 100+15*Math.sin(u*TAU*3);}if(k<.9){const u=(k-.72)/.18;return 100*(1-sm(u))-8*Math.sin(u*Math.PI);}return 0;}
const bub=bubble(620,690,500,200,'سلامتك',104,[620,880]);
const hs=[0,1,2].map(()=>heart(art));
function step(t){const u=(t/T)%1, a=wave(u), ex=cl(a/100), bob=Math.abs(Math.sin(u*TAU*2))*8;
 $('S').setAttribute('transform',`translate(0 ${(-bob).toFixed(1)}) translate(370 1712) scale(1 ${(1-.012*Math.cos(u*TAU*2)).toFixed(4)}) translate(-370 -1712)`);
 $('SaL').setAttribute('transform',`rotate(${(12+a).toFixed(1)} 282 1205)`);$('SaR').setAttribute('transform','rotate(-12 462 1205)');
 $('SH').setAttribute('transform',`rotate(${(-7*ex+2*Math.sin(u*TAU*2)).toFixed(2)} 370 1150)`);
 $('SE').setAttribute('transform',`translate(0 905) scale(1 ${blink(u,.85).toFixed(3)}) translate(0 -905)`);$('SP').setAttribute('transform',`translate(${(6*ex).toFixed(1)} 0)`);
 smouth(.35+.4*ex,false);
 bub.setAttribute('transform',`translate(870 790) scale(${(1+.03*Math.sin(u*TAU*2)).toFixed(3)}) translate(-870 -790)`);
 hs.forEach((h,k)=>{const q=(u+k/3)%1;h.setAttribute('transform',`translate(${(700+k*170+Math.sin(q*TAU)*20).toFixed(1)} ${(1120-q*260).toFixed(1)}) scale(${(1.4+0.4*Math.sin(q*Math.PI)).toFixed(2)})`);h.setAttribute('opacity',Math.sin(q*Math.PI).toFixed(2));});}
'''
BADGE_BASE='''
const g=el('g',{},art);el('circle',{cx:0,cy:-40,r:150,fill:'#fbf4e4',stroke:'#d9a441','stroke-width':8},g);
const ic=el('g',{transform:'translate(0 -40)'},g);const lab=el('text',{x:0,y:200,'font-size':%d,fill:'#3a2416'},art);lab.textContent='%s';
'''
WASH=BADGE_BASE%(66,'اغسلْ يديك')+'''
const T=2;el('path',{d:'M-90 -95 H10 V-75',fill:'none',stroke:'#8a8f96','stroke-width':12,'stroke-linecap':'round'},ic);
const hands=el('g',{},ic);el('path',{d:'M-75 70 C-90 10 -60 -30 -20 -20 L10 40 Z',fill:'#f0c9a0',class:'ink','stroke-width':5},hands);el('path',{d:'M75 70 C90 10 60 -30 20 -20 L-10 40 Z',fill:'#f0c9a0',class:'ink','stroke-width':5},hands);
const drops=[0,1,2].map(()=>el('path',{d:'M0 -10 Q8 2 0 10 Q-8 2 0 -10 Z',fill:'#6fa8c9'},ic));const foam=[0,1,2,3,4].map(k=>el('circle',{r:9+k%3*4,fill:'#fff',stroke:'#9cc5c9','stroke-width':3},ic));
function step(t){const u=(t/T)%1;hands.setAttribute('transform',`translate(${(Math.sin(u*TAU*4)*9).toFixed(1)} 0)`);
 drops.forEach((d,k)=>{const q=(u*2+k/3)%1;d.setAttribute('transform',`translate(${-2+k*6} ${-70+q*60})`);d.setAttribute('opacity',(1-q).toFixed(2));});
 foam.forEach((f,k)=>{const q=(u+k/5)%1;f.setAttribute('cx',(-60+k*30+Math.sin(u*TAU*2+k)*6).toFixed(1));f.setAttribute('cy',(20-q*90).toFixed(1));f.setAttribute('opacity',Math.sin(q*Math.PI).toFixed(2));});
 g.setAttribute('transform',`translate(0 ${(Math.sin(u*TAU)*4).toFixed(1)})`);}
'''
SNEEZE=BADGE_BASE%(56,'اعطِسْ في مرفقِك')+'''
const T=2.4;const fig=el('g',{},ic);el('path',{d:'M-90 70 L-10 0 L70 60',fill:'none',stroke:'#6b4a32','stroke-width':44,'stroke-linecap':'round','stroke-linejoin':'round'},fig);
const hd=el('circle',{cx:-25,cy:-55,r:42,fill:'#f0c9a0',class:'ink','stroke-width':5},fig);
const puff=[0,1,2,3,4,5].map(()=>el('circle',{r:7,fill:'#cfe3e6',stroke:'#8fb3b8','stroke-width':2},ic));
function step(t){const u=(t/T)%1, ach=u<.35?sm(u/.35):u<.45?1-sm((u-.35)/.1):0;   // تمهيد «آ…» ثم عطسة
 hd.setAttribute('transform',`translate(${(-6*ach).toFixed(1)} ${(-8*ach).toFixed(1)})`);fig.setAttribute('transform',`rotate(${(u>.35&&u<.5?6*Math.sin((u-.35)/.15*Math.PI):0).toFixed(2)} -10 0)`);
 puff.forEach((p,k)=>{const q=cl((u-.38)/.5);p.setAttribute('cx',(-10+Math.cos(k*1.1-0.6)*q*55).toFixed(1));p.setAttribute('cy',(-30+Math.sin(k*1.1-0.6)*q*40).toFixed(1));p.setAttribute('opacity',(u>.38?(1-q):0).toFixed(2));});
 g.setAttribute('transform',`translate(0 ${(Math.sin(u*TAU)*4).toFixed(1)})`);}
'''
CUP=BADGE_BASE%(66,'اشربْ دافئاً')+'''
const T=2;el('path',{d:'M-60 -30 L-50 70 Q0 85 50 70 L60 -30 Z',fill:'#c8553d',class:'ink'},ic);el('path',{d:'M58 -5 q45 0 40 35 q-5 30 -45 25',fill:'none',class:'ink'},ic);
const st=[0,1,2].map(()=>el('path',{d:'M0 0 q14 -16 0 -32 q-14 -16 0 -32',fill:'none',stroke:'#b49a7a','stroke-width':7,'stroke-linecap':'round'},ic));
function step(t){const u=(t/T)%1;st.forEach((s,k)=>{const q=(u+k/3)%1;s.setAttribute('transform',`translate(${-28+k*28} ${-40-q*55})`);s.setAttribute('opacity',(Math.sin(q*Math.PI)*.95).toFixed(2));});
 g.setAttribute('transform',`translate(0 ${(Math.sin(u*TAU)*4).toFixed(1)}) rotate(${(Math.sin(u*TAU)*1.5).toFixed(2)})`);}
'''
B='-270 -250 540 540'
pages={'sore-throat':('-40 590 1240 1240',14,8,8,SAN,SORE),'salamtak':('-40 590 1240 1240',14,8,8,SAN,SALAM),
 'wash-hands':(B,8,5,5,'',WASH),'sneeze-elbow':(B,8,5,5,'',SNEEZE),'warm-drink':(B,8,5,5,'',CUP)}
for n,(vb,r,bl,dy,body,js) in pages.items():
    open(n+'.html','w').write(HEAD%(vb,r,bl,dy,body,js))
print('ok')
