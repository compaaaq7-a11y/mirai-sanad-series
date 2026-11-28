import math, base64
from es_template import page, font
ACC='#FF4D4D'
K=3.6; f=lambda x:(math.exp(K*x)-1)/(math.exp(K)-1); inv=lambda v:math.log(1+v*(math.exp(K)-1))/K
CX0,CX1,CY0,CY1=150,930,1380,820   # منطقة الرسم داخل البطاقة (من اليمين للشهر الأول؟ المنحنى من اليسار لليمين)
months=['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر']
pts=[(CX0+(CX1-CX0)*i/80, CY0-(CY0-CY1)*f(i/80)) for i in range(81)]
d='M'+' L'.join(f'{x:.1f} {y:.1f}' for x,y in pts)
area=d+f' L{CX1} {CY0} L{CX0} {CY0} Z'
ms=[(inv(0.1),'ألف'),(inv(0.5),'5 آلاف')]
extra=font('Num','Oswald-600-latin.woff2',600)
css=f'''
#stage{{background:radial-gradient(ellipse 55% 30% at 50% 50%,rgba(255,77,77,.22),transparent 70%),#0E0E10}}
#card{{position:absolute;left:90px;right:90px;top:330px;height:1260px;border-radius:48px;background:linear-gradient(180deg,rgba(255,255,255,.09),rgba(255,255,255,.04));
  border:1px solid rgba(255,255,255,.16);backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px);box-shadow:0 30px 80px rgba(0,0,0,.5),inset 0 1px 0 rgba(255,255,255,.35);overflow:hidden}}
#lab{{position:absolute;top:70px;right:70px;font:500 40px Body;color:#a3a29c}}
#num{{position:absolute;top:120px;right:64px;font:600 200px Num;letter-spacing:2px;font-variant-numeric:tabular-nums;direction:ltr;line-height:1.1;color:#F4F3EE}}
#num.done{{color:transparent;background:linear-gradient(100deg,{ACC} 42%,#ffe0e0 50%,{ACC} 58%);background-size:300% 100%;-webkit-background-clip:text;background-clip:text}}
#shim{{display:none}}
svg{{position:absolute;left:0;top:0;width:900px;height:1260px;overflow:visible}}
.mo{{font:500 26px Body;fill:#77766f}}
.ml{{font:700 30px Body;fill:#F4F3EE}}
#pill{{position:absolute;padding:14px 30px;border-radius:40px;background:{ACC};color:#0E0E10;font:800 40px Head;white-space:nowrap;transform-origin:100% 100%}}
'''
grid=''.join(f'<line x1="{CX0-90}" x2="{CX1-90}" y1="{CY0-330-(CY0-CY1)*k/4}" y2="{CY0-330-(CY0-CY1)*k/4}" stroke="rgba(255,255,255,.07)" stroke-width="2"/>' for k in range(5))
mon=''.join(f'<text class="mo" x="{CX0-90+(CX1-CX0)*i/8}" y="{CY0-330+60}" text-anchor="middle">{m}</text>' for i,m in enumerate(months))
# الإحداثيات داخل البطاقة: ننقل الرسم -90 أفقياً و -330 رأسياً
svg=f'''<svg viewBox="0 0 900 1260"><defs><linearGradient id="ar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{ACC}" stop-opacity=".45"/><stop offset="1" stop-color="{ACC}" stop-opacity="0"/></linearGradient>
<clipPath id="cl"><rect id="clr" x="0" y="0" width="0" height="2400"/></clipPath><filter id="g"><feGaussianBlur stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>
<g transform="translate(-90 -330)">{grid.replace(f'x1="{CX0-90}"',f'x1="{CX0}"').replace(f'x2="{CX1-90}"',f'x2="{CX1}"')}</g>
<g transform="translate(-90 -330)"><g clip-path="url(#cl)"><path d="{area}" fill="url(#ar)"/><path d="{d}" fill="none" stroke="{ACC}" stroke-width="9" stroke-linecap="round" filter="url(#g)"/></g>
{''.join(f'<g id="m{i}" opacity="0"><circle cx="{CX0+(CX1-CX0)*x:.1f}" cy="{CY0-(CY0-CY1)*f(x):.1f}" r="13" fill="#0E0E10" stroke="{ACC}" stroke-width="6"/><text class="ml" x="{CX0+(CX1-CX0)*x-22:.1f}" y="{CY0-(CY0-CY1)*f(x)-30:.1f}" text-anchor="middle">{l}</text></g>' for i,(x,l) in enumerate(ms))}
<circle id="ring" cx="{CX1}" cy="{CY1}" r="18" fill="none" stroke="{ACC}" stroke-width="5" opacity="0"/><circle id="endd" cx="{CX1}" cy="{CY1}" r="14" fill="{ACC}" opacity="0"/>
<circle id="hd" r="12" fill="#fff" filter="url(#g)"/></g></svg>'''
mon_svg=f'<svg viewBox="0 0 900 1260"><g transform="translate(-90 -330)">{"".join(f"<text class=\"mo\" x=\"{CX0+(CX1-CX0)*i/8:.0f}\" y=\"{CY0+62}\" text-anchor=\"middle\">{m}</text>" for i,m in enumerate(months))}</g></svg>'
body=f'<div id="card">{svg}{mon_svg}<div id="lab">المشتركين</div><div id="num">0</div><div id="shim"></div><div id="pill">10 آلاف مشترك</div></div>'
js=f'''
const K={K},f=x=>(Math.exp(K*x)-1)/(Math.exp(K)-1),CX0={CX0},CX1={CX1},CY0={CY0},CY1={CY1},MS={[m[0] for m in ms]};
const fmt=n=>n.toLocaleString('en-US');
function frame(t,T){{
  const r=p3(seg(t,0,0.35)); $('card').style.opacity=r; $('card').style.transform=`translateY(${{(1-r)*120}}px)`;
  const x=io(seg(t,0.3,1.8)); $('clr').setAttribute('width',CX0+(CX1-CX0)*x+12);
  const hx=CX0+(CX1-CX0)*x, hy=CY0-(CY0-CY1)*f(x); $('hd').setAttribute('cx',hx);$('hd').setAttribute('cy',hy); $('hd').style.opacity=t<1.85&&t>0.3?1:0;
  const v=Math.round(10000*f(x)); $('num').textContent=fmt(v); $('num').className=t>=1.8?'done':'';
  MS.forEach((m,i)=>{{const k=back(seg(t,0.3+1.5*m,0.3+1.5*m+0.3)); const g=$('m'+i); g.setAttribute('opacity',k>0?1:0); g.setAttribute('transform',`translate(${{(1-k)*0}} ${{(1-k)*20}})`);}});
  const e=seg(t,1.8,2.3); $('endd').setAttribute('opacity',e>0?1:0);
  const pr=((T-1.8)%1.2)/1.2; $('ring').setAttribute('opacity',e>0?(1-pr)*0.9:0); $('ring').setAttribute('r',16+pr*40);
  const pb=back(seg(t,1.85,2.25)); const pill=$('pill'); pill.style.left=(CX1-90-330)+'px'; pill.style.top=(CY1-330-120)+'px'; pill.style.transform=`scale(${{pb}})`; pill.style.opacity=pb>0?1:0;
  const sh=clamp(((T-2.2)%2.4)/0.8); $('num').style.backgroundPosition=t>2.2?`${{100-sh*100}}% 0`:'100% 0';
}}'''
open('graph-subscribers-10k.html','w',encoding='utf-8').write(page('من 0 إلى 10 آلاف مشترك',css,body,js,anim=4.5,extra_fonts=extra))
