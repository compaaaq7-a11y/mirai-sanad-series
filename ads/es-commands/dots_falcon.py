from es_template import page
ACC='#F2B544'; ACC2='#9a6a24'
css=f'''#stage{{background:#0B0B0C}}
#cv{{position:absolute;left:0;top:0;width:1080px;height:1920px}}
#title{{position:absolute;top:270px;left:90px;right:90px;text-align:center}}
#title h1{{margin:0;font:800 100px Head}} #title p{{margin:6px 0 0;font:700 42px Body;color:{ACC}}}'''
body='<canvas id="cv" width="1080" height="1920"></canvas><div id="title"><h1>صقر عربي</h1><p>من <span id="cnt">0</span> نقطة</p></div>'
js=f'''
// 1) المشهد الخفي: قرص شمس + صورة ظلية لصقر واقف على مجثمه + كثبان
const off=document.createElement('canvas');off.width=1080;off.height=1920;const o=off.getContext('2d');
o.fillStyle='#f00';o.beginPath();o.arc(540,1000,380,0,7);o.fill();
o.fillStyle='#000';
const W=[[505,925],[440,885],[350,850],[255,800],[205,800],[245,828],[200,845],[252,858],[212,882],[268,905],[236,935],[292,950],[372,1000],[445,1035],[505,1050]];
[1,-1].forEach(sg=>{{o.beginPath();W.forEach(([x,y],i)=>{{const X=sg>0?x:1080-x; i?o.lineTo(X,y):o.moveTo(X,y);}});o.closePath();o.fill();}});
o.beginPath();o.ellipse(540,990,52,128,0,0,7);o.fill();                                   // الجسم
o.beginPath();o.arc(540,850,44,0,7);o.fill();                                             // الرأس
o.beginPath();o.moveTo(522,872);o.quadraticCurveTo(540,920,560,872);o.closePath();o.fill();  // المنقار
o.beginPath();o.moveTo(510,1090);o.lineTo(462,1235);o.lineTo(500,1222);o.lineTo(520,1245);o.lineTo(540,1225);o.lineTo(560,1245);o.lineTo(580,1222);o.lineTo(618,1235);o.lineTo(570,1090);o.closePath();o.fill();   // الذيل المروحي
o.fillStyle='#0f0';[[1420,0],[1475,1],[1530,0],[1585,1]].forEach(([y,k])=>{{o.beginPath();o.moveTo(90,y+30);for(let x=90;x<=990;x+=30)o.lineTo(x,y+Math.sin(x/120+k*2)*18);o.lineTo(990,y+44);o.lineTo(90,y+44);o.closePath();o.fill();}});
const img=o.getImageData(0,0,1080,1920).data, D=[];
for(let y=560;y<=1620;y+=15)for(let x=92;x<=988;x+=15){{const i=(y*1080+x)*4, r=img[i],g=img[i+1];
  if(r>200&&g<50){{const dc=Math.hypot(x-540,y-1000)/380; D.push({{x,y,c:'{ACC}',r:4.2+1.6*(1-dc)}});}}
  else if(g>200&&r<50){{D.push({{x,y,c:'{ACC2}',r:3.6}});}}}}
D.forEach(d=>{{d.sx=-150+R()*1380;d.sy=-150+R()*2220;d.dl=Math.hypot(d.x-540,d.y-1000)/1100*0.55;d.ph=R()*6.28;}});
const N=D.length; const cx=$('cv').getContext('2d');
function frame(t,T){{
  cx.clearRect(0,0,1080,1920);
  const tt=p3(seg(t,0,0.4)); $('title').style.opacity=tt; $('title').style.transform=`translateY(${{(1-tt)*-30}}px)`;
  $('cnt').textContent=String(Math.round(N*seg(t,0.2,1.7)));
  for(const d of D){{const q=expo(seg(t,0.2+d.dl,0.2+d.dl+0.95)), x=d.sx+(d.x-d.sx)*q, y=d.sy+(d.y-d.sy)*q;
    const dist=Math.hypot(d.x-540,d.y-1000), wave=t>1.7?Math.max(0,1-Math.abs((t-1.7)*900-dist)/90):0, tw=t>2.2?0.12*Math.sin(T*3+d.ph):0;
    cx.globalAlpha=clamp(0.15+0.85*q+0.3*wave+tw); cx.fillStyle=wave>0.3?'#fff4d6':d.c;
    cx.beginPath();cx.arc(x,y,d.r*(1+0.5*wave),0,7);cx.fill();}}
  cx.globalAlpha=1;
}}'''
open('dots-falcon.html','w',encoding='utf-8').write(page('صقر عربي — من آلاف النقاط',css,body,js,anim=4.5))
