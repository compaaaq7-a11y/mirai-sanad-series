from es_template import page
ACC='#F2B544'
parts=[("01","الرمانة","زينة نحاسية",-300,-6,(402,862)),("02","الغطاء","نحاس مخرّم",-200,5,(442,918)),
       ("03","المنقار","صبّ بلا تقطير",-95,-4,(436,1010)),("04","البطن","يحفظ الحرارة",0,3,(585,1180)),("05","القاعدة","ثبات على الجمر",95,0,(512,1352))]
css=f'''
#stage{{background:radial-gradient(ellipse 60% 34% at 38% 52%,#2a2118 0%,#141210 55%,#0E0E10 100%)}}
#title{{position:absolute;top:250px;left:90px;right:90px;text-align:center}}
#title h1{{margin:0;font:800 104px Head,sans-serif;letter-spacing:0}} #title p{{margin:8px 0 0;font:700 40px Body;color:{ACC}}}
.lab{{position:absolute;right:90px;width:330px;padding:16px 26px;border-radius:26px;background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.14);
  backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);box-shadow:0 10px 30px rgba(0,0,0,.35)}}
.lab b{{display:block;font:800 44px Head;color:#F4F3EE}} .lab b span{{color:{ACC};font:700 34px Body;margin-left:12px}}
.lab small{{display:block;font:500 30px Body;color:#a9a6a0;margin-top:2px}}
'''
G='''<defs>
<linearGradient id="brass" x1="0" x2="1"><stop offset="0" stop-color="#5a3a10"/><stop offset=".22" stop-color="#b9862f"/><stop offset=".45" stop-color="#ffe9a8"/><stop offset=".62" stop-color="#e2ad4c"/><stop offset="1" stop-color="#5a3a10"/></linearGradient>
<linearGradient id="brassD" x1="0" x2="1"><stop offset="0" stop-color="#3f280b"/><stop offset=".45" stop-color="#c99643"/><stop offset="1" stop-color="#3f280b"/></linearGradient>
<radialGradient id="ball" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#fff4c9"/><stop offset=".4" stop-color="#e2ad4c"/><stop offset="1" stop-color="#5a3a10"/></radialGradient>
<radialGradient id="shadow"><stop offset="0" stop-color="#000" stop-opacity=".7"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
<filter id="soft"><feGaussianBlur stdDeviation="6"/></filter></defs>'''
P={}
P['p1']='<path d="M380 905 L380 880" stroke="url(#brassD)" stroke-width="10"/><circle cx="380" cy="862" r="24" fill="url(#ball)"/><circle cx="372" cy="854" r="6" fill="#fff" opacity=".7"/>'
P['p2']='<path d="M318 952 C318 882 442 882 442 952 Z" fill="url(#brass)"/><ellipse cx="380" cy="952" rx="66" ry="12" fill="url(#brassD)"/>'+''.join(f'<circle cx="{345+i*14}" cy="{928-abs(i-2.5)*4}" r="3.5" fill="#3f280b"/>' for i in range(6))
P['p3']='<path d="M332 1068 L340 958 L420 958 L428 1068 Z" fill="url(#brass)"/><path d="M336 1050 C262 1040 222 1000 168 928 L186 918 C232 972 272 1008 340 1014 Z" fill="url(#brass)"/><path d="M168 928 L156 914 L190 916 Z" fill="#e2ad4c"/><ellipse cx="380" cy="958" rx="40" ry="8" fill="url(#brassD)"/>'
P['p4']='<path d="M292 1330 C218 1290 206 1150 300 1072 L460 1072 C554 1150 542 1290 468 1330 Z" fill="url(#brass)"/><path d="M462 1095 C560 1100 600 1160 586 1220 C574 1270 530 1300 496 1306" stroke="url(#brassD)" stroke-width="22" fill="none" stroke-linecap="round"/><path d="M300 1110 C262 1160 258 1250 296 1300" stroke="#fff3c4" stroke-width="10" fill="none" opacity=".5" stroke-linecap="round"/><ellipse cx="380" cy="1072" rx="80" ry="10" fill="url(#brassD)"/>'
P['p5']='<path d="M288 1330 L472 1330 L512 1376 L248 1376 Z" fill="url(#brassD)"/><ellipse cx="380" cy="1330" rx="92" ry="12" fill="url(#brass)"/><ellipse cx="380" cy="1376" rx="132" ry="14" fill="url(#brass)"/>'
svg=f'''<svg id="sv" viewBox="0 0 1080 1920" style="position:absolute;inset:0;width:1080px;height:1920px">{G}
<ellipse id="shd" cx="380" cy="1480" rx="190" ry="26" fill="url(#shadow)"/>
<g id="obj">{''.join(f'<g id="{k}">{v}</g>' for k,v in P.items())}
<g id="steam" fill="none" stroke="#f4efe6" stroke-width="8" stroke-linecap="round" opacity="0" filter="url(#soft)"><path id="s1" d="M160 900 C130 860 190 830 160 790 C130 750 180 720 160 680"/><path id="s2" d="M190 900 C220 860 165 820 195 780 C225 740 175 710 200 670"/><path id="s3" d="M140 905 C110 870 150 840 125 805"/></g></g>
<g id="lines" stroke="{ACC}" stroke-width="1.5" fill="none">{''.join(f'<path id="ln{i}" d=""/>' for i in range(5))}{''.join(f'<circle id="dt{i}" r="6" fill="{ACC}"/>' for i in range(5))}</g></svg>'''
labs=''.join(f'<div class="lab" id="lb{i}"><b><span>{n}</span>{a}</b><small>{d}</small></div>' for i,(n,a,d,*_) in enumerate(parts))
body=svg+'<div id="title"><h1>دلة القهوة</h1><p>منظر مفكّك · 5 قطع</p></div>'+labs
DY=[p[3] for p in parts]; ROT=[p[4] for p in parts]; ANC=[list(p[5]) for p in parts]
js=f'''
const DY={DY},ROT={ROT},ANC={ANC},LY=[560,722,900,1150,1440];
const Ls=[];for(let i=0;i<5;i++){{Ls.push(0);}}
function frame(t,T){{
  const r=p3(seg(t,0,0.45)); $('obj').setAttribute('transform',`translate(0 ${{(1-r)*140}})`); $('obj').style.opacity=r;
  $('title').style.opacity=r; $('title').style.transform=`translateY(${{(1-r)*-40}}px)`;
  let spread=0;
  for(let i=0;i<5;i++){{const k=expo(seg(t,0.4+i*0.07,1.25+i*0.07)), fl=Math.sin(T*1.7+i*1.3)*8*seg(t,1.3,1.8);
    const dy=DY[i]*k+fl, rot=ROT[i]*Math.sin(Math.PI*clamp(k*1.2))*0.9+ROT[i]*0.25*k;
    $('p'+(i+1)).setAttribute('transform',`translate(0 ${{dy}}) rotate(${{rot}} 380 ${{ANC[i][1]}})`);
    spread=Math.max(spread,k);
    // خط التعريف من القطعة إلى البطاقة
    const ax=ANC[i][0], ay=ANC[i][1]+dy, ly=LY[i]+fl*0.4, ex=650, d=p3(seg(t,0.8+i*0.2,1.15+i*0.2));
    const mx=ax+(ex-ax)*d, my=ay+(ly-ay)*d; $('ln'+i).setAttribute('d',`M${{ax}} ${{ay}} L${{(ax+ex)/2}} ${{ay+(ly-ay)*0}} L${{mx}} ${{my}}`);
    $('ln'+i).setAttribute('d',d>0?`M${{ax}} ${{ay}} L${{ax+(ex-ax)*Math.min(d*1.6,0.45)}} ${{ay}} L${{mx}} ${{d>0.28?my:ay}}`:'');
    $('dt'+i).setAttribute('cx',ax);$('dt'+i).setAttribute('cy',ay);$('dt'+i).setAttribute('opacity',d>0?1:0);
    const lb=$('lb'+i), q=back(seg(t,1.0+i*0.2,1.45+i*0.2)); lb.style.top=(ly-58)+'px'; lb.style.opacity=clamp(seg(t,1.0+i*0.2,1.25+i*0.2)); lb.style.transform=`translateX(${{(1-q)*60}}px)`;
  }}
  $('shd').setAttribute('rx',190+spread*40); $('shd').setAttribute('cy',1480+spread*30);
  const sm=seg(t,1.4,2.0); $('steam').style.opacity=0.55*sm;
  ['s1','s2','s3'].forEach((id,j)=>{{const e=$(id);e.setAttribute('transform',`translate(${{Math.sin(T*1.1+j)*8}} ${{-((T*40+j*60)%120)}})`);e.style.opacity=0.6+0.4*Math.sin(T*2+j);}});
  $('steam').setAttribute('transform',`translate(0 ${{DY[2]*expo(seg(t,0.54,1.39))}})`);
}}'''
open('breakdown-dallah.html','w',encoding='utf-8').write(page('دلة القهوة — منظر مفكّك',css,body,js))
