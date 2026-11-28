from es_template import page
ACC='#C9FF2F'
css=f'''#stage{{background:#000}}
#title{{position:absolute;top:300px;left:90px;right:90px;text-align:center;font:800 96px Head;line-height:1.25}}
#title span{{display:inline-block;margin:0 10px;opacity:0}} #title .ac{{color:{ACC}}}
svg{{position:absolute;inset:0;width:1080px;height:1920px}}'''
grains=''.join(f'<circle class="gr" r="7" fill="{ACC}"/>' for _ in range(42))
svg=f'''<svg viewBox="0 0 1080 1920" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
<line id="base" x1="90" y1="1440" x2="990" y2="1440"/>
<g id="hg"><path d="M410 760 H670 M410 1240 H670 M425 760 C425 900 530 960 540 1000 C550 960 655 900 655 760 M425 1240 C425 1100 530 1040 540 1000 C550 1040 655 1100 655 1240"/></g>
<line id="stream" x1="540" y1="1000" x2="540" y2="1000" stroke="{ACC}" stroke-width="5"/>
<g id="sand" stroke="none">{grains}</g>
<g id="key" stroke="{ACC}" stroke-width="6"><circle cx="0" cy="0" r="42"/><circle cx="0" cy="0" r="16"/><path d="M42 0 H230 M190 0 V34 M220 0 V26"/></g>
<g id="lock"><path id="shackle" d="M780 1000 V930 A70 70 0 0 1 920 930 V1000"/><rect x="750" y="1000" width="200" height="170" rx="22"/><circle cx="850" cy="1070" r="16"/><path d="M850 1086 V1120"/></g>
<g id="rip" stroke="{ACC}" stroke-width="3"><ellipse id="r1" cx="850" cy="1085" rx="10" ry="10" opacity="0"/><ellipse id="r2" cx="850" cy="1085" rx="10" ry="10" opacity="0"/></g>
</svg>'''
body=svg+'<div id="title"><span id="w1">الصبر</span><span id="w2">مفتاح</span><span id="w3" class="ac">الفرج</span></div>'
js=r'''
const G=[...document.querySelectorAll('.gr')]; const N=G.length;
// مواضع الحبات: كومة في الأعلى (مثلث مقلوب) ثم كومة في الأسفل
const RC=i=>{let r=0;while((r+1)*(r+2)/2<=i)r++;return [r,i-r*(r+1)/2];};   // صفوف مثلثية: 1،2،3…
const top=G.map((g,i)=>{const [r,c]=RC(i), w=8-r; return [540+(c-r/2)*0+(c-(r)/2)*18, 960-r*22+0];}).map(([x,y],i)=>{const [r,c]=RC(i);return [540+(c-r/2)*20,790+(8-r)*20];});
const bot=G.map((g,i)=>{const [r,c]=RC(i);return [540+(c-r/2)*20,1222-(8-r)*18];});
function frame(t,T){
  $('base').style.strokeDasharray=900; $('base').style.strokeDashoffset=900*(1-p3(seg(t,0,0.4)));
  const hgIn=p3(seg(t,0,0.35)), hgOut=p3(seg(t,1.45,1.7)); $('hg').style.opacity=hgIn*(1-hgOut);
  $('hg').setAttribute('transform',`translate(540 1000) scale(${0.9+0.1*hgIn-0.2*hgOut}) translate(-540 -1000)`);
  // الرمل: كل حبة تسقط في دورها (0.3 → 1.4)
  G.forEach((g,i)=>{const k=N-1-i, st=0.3+k*(1.05/N), q=seg(t,st,st+0.22), [ax,ay]=top[i],[bx,by]=bot[k];
    let x,y; if(q<=0){x=ax;y=ay;} else if(q<0.5){const u=q/0.5;x=ax+(540-ax)*io(u);y=ay+(1000-ay)*io(u);} else {const u=(q-0.5)/0.5;x=540+(bx-540)*p3(u);y=1000+(by-1000)*(u*u);}
    // بعد امتلاء الأسفل تتجمع الحبات لتصير المفتاح
    const m=io(seg(t,1.45,1.75)); x=x+(390-x)*m; y=y+(1000-y)*m;
    g.setAttribute('cx',x);g.setAttribute('cy',y); g.setAttribute('opacity',1-seg(t,1.6,1.75));});
  const fl=t>0.3&&t<1.4; $('stream').setAttribute('y2',fl?1000+200*clamp(seg(t,0.3,0.4)):1000); $('stream').style.opacity=fl?1:0;
  // المفتاح يُرسم ثم يدخل القفل ويلفّ
  const kIn=p3(seg(t,1.6,1.8)), kMove=io(seg(t,1.75,2.05)), kTurn=back(seg(t,2.05,2.3));
  const kx=390+(530-390)*kMove; $('key').style.opacity=kIn*(1-seg(t,2.3,2.5)*0.0);
  $('key').setAttribute('transform',`translate(${kx} 1085) rotate(0) scale(${0.6+0.4*kIn}, ${(0.6+0.4*kIn)*Math.cos(kTurn*Math.PI/2*0.78)})`);
  $('lock').style.opacity=p3(seg(t,0.1,0.5));
  const open=back(seg(t,2.25,2.6)); $('shackle').setAttribute('transform',`translate(0 ${-60*open+Math.sin(T*2.2)*4*seg(t,2.6,3)})`);
  [1,2].forEach(j=>{const ph=((T-2.25-j*0.5)%1.6)/1.6, on=t>2.25+j*0.25; const e=$('r'+j); e.setAttribute('opacity',on?(1-ph)*0.8:0); e.setAttribute('rx',20+ph*170); e.setAttribute('ry',20+ph*170);});
  [['w1',0.45],['w2',1.0],['w3',2.3]].forEach(([id,a])=>{const k=back(seg(t,a,a+0.35)),e=$(id);e.style.opacity=clamp(seg(t,a,a+0.15));e.style.transform=`translateY(${(1-k)*40}px) scale(${0.8+0.2*k})`;});
}'''
open('minimal-patience.html','w',encoding='utf-8').write(page('الصبر مفتاح الفرج — مينيمال',css,body,js,anim=4.5))
