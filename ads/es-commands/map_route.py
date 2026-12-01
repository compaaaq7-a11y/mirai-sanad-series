import random, json
from es_template import page
ACC='#C9FF2F'; random.seed(5)
P=260; B=200; N=6; SZ=N*P
route=[(230,1270),(230,750),(750,750),(750,490),(1270,490),(1270,230)]
park=(2,3)
blds=[]; trees=[]
for i in range(N):
    for j in range(N):
        x0,y0=i*P,j*P
        if (i,j)==park:
            for k in range(7): trees.append((x0+30+random.random()*140, y0+30+random.random()*140, 14+random.random()*10))
            continue
        n=random.choice([1,2,2,3])
        if n==1: blds.append((x0+20,y0+20,160,160,random.randint(50,150)))
        elif n==2: blds+= [(x0+15,y0+20,80,160,random.randint(35,140)),(x0+105,y0+20,80,160,random.randint(35,140))]
        else: blds+= [(x0+15,y0+15,170,75,random.randint(35,120)),(x0+15,y0+105,80,80,random.randint(40,160)),(x0+105,y0+105,80,80,random.randint(30,110))]
css=f'''
#stage{{background:#0E0E10}}
#cam{{position:absolute;left:540px;top:1080px;perspective:2600px;transform-style:preserve-3d}}
#plane{{position:absolute;left:0;top:0;width:{SZ}px;height:{SZ}px;transform-origin:0 0;transform-style:preserve-3d;background:#1E1E22}}
.blk{{position:absolute;width:{B}px;height:{B}px;background:#141417}}
.park{{background:#16301f}}
.b{{position:absolute;transform-style:preserve-3d}}
.b i{{position:absolute;display:block}}
.b .t{{inset:0;background:#2A2A31}}
.b .s{{left:0;bottom:0;transform-origin:bottom;background:#1C1C21}}
.b .e{{right:0;top:0;transform-origin:right;background:#232329}}
.tree{{position:absolute;border-radius:50%;background:radial-gradient(circle at 35% 35%,#3f8a4f,#1d4a29);transform-style:preserve-3d}}
#rt{{position:absolute;left:0;top:0;width:{SZ}px;height:{SZ}px;overflow:visible;transform:translateZ(2px)}}
.pin{{position:absolute;transform-style:preserve-3d;transform:translateZ(1px)}}
.pin .face{{position:absolute;left:0;bottom:0;transform-origin:50% 100%;transform:rotateZ(35deg) rotateX(-90deg) translate(-50%,0);white-space:nowrap}}
.pill{{display:flex;align-items:center;gap:14px;padding:16px 30px;border-radius:40px;background:#F4F3EE;color:#0E0E10;font:800 46px Head;box-shadow:0 14px 30px rgba(0,0,0,.5)}}
.pill .ic{{width:46px;height:46px;border-radius:50%;background:{ACC};display:flex;align-items:center;justify-content:center}}
.stem{{width:6px;height:300px;margin:0 auto;background:#F4F3EE;border-radius:3px}}
#card{{position:absolute;top:250px;left:90px;right:90px;padding:34px 44px;border-radius:28px;background:rgba(30,30,34,.72);border:1px solid rgba(255,255,255,.12);
  backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);display:flex;align-items:center;justify-content:space-between;box-shadow:0 20px 50px rgba(0,0,0,.45)}}
#card .big{{font:800 92px Head;line-height:1}} #card .big small{{font:700 46px Body;margin-right:10px}}
#card .sm{{font:500 36px Body;color:#a9a8a2;margin-top:10px}}
#chip{{min-width:150px;height:110px;padding:0 26px;border-radius:30px;background:#2c2c33;display:flex;align-items:center;justify-content:center;font:800 44px Head;color:#F4F3EE}}
#chip.ok{{background:{ACC};color:#0E0E10}}
'''
blocks=''.join(f'<div class="blk{" park" if (i,j)==park else ""}" style="left:{i*P}px;top:{j*P}px"></div>' for i in range(N) for j in range(N))
bh=''.join(f'<div class="b" style="left:{x}px;top:{y}px;width:{w}px;height:{d}px"><i class="s" style="width:{w}px;height:{h}px;transform:rotateX(-90deg)"></i><i class="e" style="width:{h}px;height:{d}px;transform:rotateY(-90deg)"></i><i class="t" style="transform:translateZ({h}px)"></i></div>' for x,y,w,d,h in blds)
th=''.join(f'<div class="tree" style="left:{x-r}px;top:{y-r}px;width:{2*r}px;height:{2*r}px;transform:translateZ({r}px)"></div>' for x,y,r in trees)
pts=' '.join(f'{x},{y}' for x,y in route)
icS='<svg width="28" height="28" viewBox="0 0 24 24"><path d="M5 3v8a3 3 0 0 0 3 3v7M8 3v6M11 3v8a3 3 0 0 1-3 3M17 3c-2 2-2 7 0 9v9" stroke="#0E0E10" stroke-width="2.4" fill="none" stroke-linecap="round"/></svg>'
icH='<svg width="28" height="28" viewBox="0 0 24 24"><path d="M3 11 12 3l9 8M6 10v10h12V10" stroke="#0E0E10" stroke-width="2.4" fill="none" stroke-linejoin="round" stroke-linecap="round"/></svg>'
svg=f'''<svg id="rt" viewBox="0 0 {SZ} {SZ}"><defs><filter id="gl" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="8" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>
<polyline points="{pts}" fill="none" stroke="#2f3a12" stroke-width="22" stroke-linejoin="round" stroke-linecap="round" opacity=".6"/>
<polyline id="line" points="{pts}" fill="none" stroke="{ACC}" stroke-width="16" stroke-linejoin="round" stroke-linecap="round" filter="url(#gl)"/>
<polyline id="pulse" points="{pts}" fill="none" stroke="#ffffff" stroke-width="8" stroke-linejoin="round" stroke-linecap="round" opacity="0"/>
<circle id="head" r="20" fill="{ACC}" filter="url(#gl)"/><circle id="head2" r="9" fill="#fff"/></svg>'''
pins=f'''<div class="pin" id="pinA" style="left:{route[0][0]}px;top:{route[0][1]}px"><div class="face"><div class="pill"><span class="ic">{icS}</span>المطعم</div><div class="stem"></div></div></div>
<div class="pin" id="pinB" style="left:{route[-1][0]}px;top:{route[-1][1]}px"><div class="face"><div class="pill"><span class="ic">{icH}</span>بيتك</div><div class="stem"></div></div></div>'''
body=f'<div id="cam"><div id="plane">{blocks}{svg}{bh}{th}{pins}</div></div><div id="card"><div><div class="big" id="min">14<small>دقيقة</small></div><div class="sm">5 كم · أسرع طريق</div></div><div id="chip">←</div></div>'
js=f'''
const RT={json.dumps(route)}; const segs=[];let LEN=0;for(let i=1;i<RT.length;i++){{const l=Math.hypot(RT[i][0]-RT[i-1][0],RT[i][1]-RT[i-1][1]);segs.push(l);LEN+=l;}}
function at(f){{let d=f*LEN;for(let i=0;i<segs.length;i++){{if(d<=segs[i]||i===segs.length-1){{const u=clamp(d/segs[i]);return [RT[i][0]+(RT[i+1][0]-RT[i][0])*u,RT[i][1]+(RT[i+1][1]-RT[i][1])*u];}}d-=segs[i];}}}}
const line=$('line'),pulse=$('pulse');line.style.strokeDasharray=LEN;pulse.style.strokeDasharray=`160 ${{LEN}}`;
function frame(t,T){{
  const fi=p3(seg(t,0,0.3)); $('cam').style.opacity=fi;
  const f=io(seg(t,0.3,1.7)); line.style.strokeDashoffset=LEN*(1-f);
  const [hx,hy]=at(f); $('head').setAttribute('cx',hx);$('head').setAttribute('cy',hy);$('head2').setAttribute('cx',hx);$('head2').setAttribute('cy',hy);
  $('head').setAttribute('r',20+4*Math.sin(T*8));
  // الكاميرا تتبع رأس المسار ثم تبتعد لتظهر المسار كله
  const out=p3(seg(t,1.7,2.3)); const cx=hx+(780-hx)*out, cy=hy+(760-hy)*out, z=1.25+(0.78-1.25)*out;
  $('plane').style.transform=`scale(${{z}}) rotateX(55deg) rotateZ(-35deg) translate(${{-cx}}px,${{-cy}}px)`;
  // العدّاد التنازلي (خطي) ثم «وصلت»
  const m=Math.max(0,Math.round(14*(1-seg(t,0.3,1.7)))); $('min').firstChild.nodeValue=String(m);
  const arrived=t>=1.75; $('chip').className=arrived?'ok':''; $('chip').textContent=arrived?'وصلت ✓':'←';
  $('chip').style.transform=`scale(${{arrived?back(seg(t,1.75,2.1)):1}})`;
  $('card').style.opacity=p3(seg(t,0.05,0.4)); $('card').style.transform=`translateY(${{(1-p3(seg(t,0.05,0.4)))*-30}}px)`;
  // الدبابيس
  $('pinA').style.opacity=p3(seg(t,0.1,0.35));
  const dB=seg(t,1.65,2.1); $('pinB').style.opacity=dB>0?1:0; $('pinB').querySelector('.face').style.transform=`rotateZ(35deg) rotateX(-90deg) translate(-50%,${{-(1-back(dB))*200}}px)`;
  // نبضة ضوء على المسار
  const pl=t>2.2; pulse.setAttribute('opacity',pl?0.9:0); pulse.style.strokeDashoffset=-(((T-2.2)*0.55)%1)*(LEN+160)+160;
  $('head').style.opacity=t<1.8?1:0.0; $('head2').style.opacity=t<1.8?1:0;
}}'''
open('map-route-restaurant-home.html','w',encoding='utf-8').write(page('من المطعم إلى بيتك — مسار',css,body,js,anim=4.6))
