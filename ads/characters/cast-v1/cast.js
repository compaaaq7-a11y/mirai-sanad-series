// شخصياتنا الأصلية (cast-v1): نبيل، يوسف، سلمى — رسم بالكود، أجزاء مسمّاة قابلة للتحريك.
// الأصل عند القدمين (0,0)، الرأس نصف قطره 50 تقريباً. view: front | side | back. expr: happy | surprised | sad | laugh
const NS='http://www.w3.org/2000/svg';
function el(tag,a,p){const e=document.createElementNS(NS,tag);for(const k in a)e.setAttribute(k,a[k]);if(p)p.appendChild(e);return e;}
const INK='#2b1d14';
const P=(p,d,fill,x={})=>el('path',Object.assign({d,fill,stroke:INK,'stroke-width':4,'stroke-linejoin':'round','stroke-linecap':'round'},x),p);
const E=(p,cx,cy,rx,ry,fill,x={})=>el('ellipse',Object.assign({cx,cy,rx,ry,fill,stroke:INK,'stroke-width':4},x),p);
const L=(p,d,col=INK,w=4,x={})=>el('path',Object.assign({d,fill:'none',stroke:col,'stroke-width':w,'stroke-linecap':'round','stroke-linejoin':'round'},x),p);
const G=(p,id,tr)=>el('g',Object.assign(id?{id}:{},tr?{transform:tr}:{}),p);

const CAST={
 nabil:{name:'نبيل',role:'رجلٌ ودود في الثلاثين: الأب، الطبيب، المعلّم في المحتوى المفيد',skin:'#e7b68a',skin2:'#d9996a',hair:'#1f1a17',
  pal:[['#c9b48a','60٪ صدرية كاكي'],['#5f80a6','30٪ قميص وجينز'],['#d2402e','10٪ قلم أحمر']],
  shape:'مربّعات للجسد (ثبات وثقة) ودوائر للرأس والأنف الكبير (دفء وطرافة)',story:'أكمام مطويّة (يعمل بيديه)، قلم أحمر في الجيب (يشرح ويدوّن)، ساعة في المعصم (منضبط)',heads:'5 رؤوس (رأس كبير للودّ)',H:500},
 yusuf:{name:'يوسف',role:'فتى في الرابعة عشرة، فضوليّ يسأل ويتعلّم',skin:'#c98d62',skin2:'#b47750',hair:'#17120f',
  pal:[['#4a4f58','60٪ هودي فحمي'],['#9aa0a8','30٪ بنطال رياضي'],['#f0883a','10٪ خطّ برتقالي في الحذاء']],
  shape:'مثلّثات في الشعر المنفوش (طاقة)، ومستطيلات نحيلة طويلة (مراهق يكبر)',story:'يدان في جيب الهودي (خجول أولاً)، حاجبان كثيفان معبّران، حذاء رياضي بخطّ برتقالي (يحبّ الكرة)',heads:'4.7 رؤوس',H:470},
 salma:{name:'سلمى',role:'معلّمة وممرّضة وأمّ في الثلاثين، هادئة وواثقة',skin:'#efc3a0',skin2:'#e2a882',hair:'#d98a8f',
  pal:[['#3f8f8a','60٪ معطف فيروزي'],['#d98a8f','30٪ حجاب وردي ترابي'],['#e6b441','10٪ دبّوس ذهبي ونظّارة']],
  shape:'دوائر ومنحنيات (رعاية وطمأنينة)، وقبّة الحجاب تميّز ظلّها',story:'نظّارة مستديرة (معرفة)، دفتر بين يديها (تشرح)، دبّوس ذهبي على الحجاب (لمسة أناقة)',heads:'5 رؤوس',H:500},
};

// ---------- الوجه ----------
function face(p,c,expr,side){
 const g=G(p,'face'); const y0=-c.H+50; // مركز الرأس
 const eyes=side?[[20]]:[[-18],[18]];
 eyes.forEach(([x],k)=>{
  if(expr==='laugh'){L(g,`M${x-11} ${y0-2} Q${x} ${y0-14} ${x+11} ${y0-2}`,INK,5);return;}
  const ry=expr==='surprised'?16:13, rx=expr==='surprised'?12:11;
  E(g,x,y0-4,side?9:rx,ry,'#fff',{'stroke-width':3.5});
  const px=x+(side?4:(expr==='sad'?0:1)), py=y0-2+(expr==='sad'?3:0);
  el('circle',{cx:px,cy:py,r:expr==='surprised'?5:6.5,fill:'#3a2416'},g);el('circle',{cx:px+2,cy:py-3,r:2.2,fill:'#fff'},g);
  if(expr==='happy'){L(g,`M${x-11} ${y0+8} Q${x} ${y0+3} ${x+11} ${y0+8}`,c.skin2,4);}
 });
 // الحواجب
 const bw=c===CAST.yusuf?7:4.5, by=y0-(expr==='surprised'?30:22);
 eyes.forEach(([x],k)=>{const s=side?1:(k?1:-1);
  const d=expr==='sad'?`M${x-12*s} ${by+2} L${x+12*s} ${by-6}`.replace(/M(\S+) (\S+) L(\S+) (\S+)/,(m,a,b,cc,dd)=>`M${a} ${(+b+4)} L${cc} ${(+dd-2)}`):
         expr==='laugh'?`M${x-12} ${by-2} Q${x} ${by-10} ${x+12} ${by-2}`:`M${x-12} ${by} Q${x} ${by-7} ${x+12} ${by}`;
  L(g,expr==='sad'?(s<0?`M${x-12} ${by+3} L${x+11} ${by-5}`:`M${x-11} ${by-5} L${x+12} ${by+3}`):d,c.hair===CAST.salma.hair?'#5a3a2a':'#1f1a17',bw);});
 // الأنف
 const nx=side?44:0;
 if(c===CAST.nabil) E(g,nx,y0+12,13,11,c.skin2,{'stroke-width':3.5});
 else if(c===CAST.yusuf) side?P(g,`M42 ${y0} Q56 ${y0+14} 44 ${y0+20}`,c.skin,{'stroke-width':3.5}):L(g,`M-2 ${y0+6} Q6 ${y0+16} -3 ${y0+19}`,INK,3.5);
 else side?P(g,`M38 ${y0+2} Q48 ${y0+14} 40 ${y0+18}`,c.skin,{'stroke-width':3.5}):L(g,`M-1 ${y0+8} Q5 ${y0+15} -2 ${y0+17}`,INK,3.5);
 // الخدّان
 if(!side)[-30,30].forEach(x=>el('ellipse',{cx:x,cy:y0+16,rx:10,ry:6,fill:'#ff8f9a',opacity:.45},g)); else el('ellipse',{cx:22,cy:y0+18,rx:9,ry:6,fill:'#ff8f9a',opacity:.45},g);
 // الشارب (نبيل)
 if(c===CAST.nabil) side?P(g,`M30 ${y0+24} Q42 ${y0+20} 50 ${y0+27} Q40 ${y0+30} 30 ${y0+24} Z`,'#1f1a17',{'stroke-width':2}):P(g,`M-18 ${y0+26} Q0 ${y0+18} 18 ${y0+26} Q0 ${y0+31} -18 ${y0+26} Z`,'#1f1a17',{'stroke-width':2});
 // الفم
 const my=y0+(c===CAST.nabil?34:30), mx=side?28:0, w=side?9:14;
 if(expr==='happy') side?L(g,`M${mx-4} ${my} Q${mx+4} ${my+7} ${mx+10} ${my-2}`):P(g,`M${-w} ${my} Q0 ${my+14} ${w} ${my} Q0 ${my+4} ${-w} ${my} Z`,'#8a2a2a',{'stroke-width':3});
 if(expr==='surprised') E(g,mx+(side?4:0),my+5,side?5:8,10,'#8a2a2a',{'stroke-width':3});
 if(expr==='sad') L(g,side?`M${mx-4} ${my+4} Q${mx+4} ${my-3} ${mx+10} ${my+5}`:`M${-w+3} ${my+6} Q0 ${my-4} ${w-3} ${my+6}`);
 if(expr==='laugh'){P(g,side?`M${mx-6} ${my-2} Q${mx+4} ${my+20} ${mx+14} ${my-4} Z`:`M${-w-4} ${my-2} Q0 ${my+26} ${w+4} ${my-2} Z`,'#8a2a2a',{'stroke-width':3});
  el('path',{d:side?`M${mx-2} ${my+8} Q${mx+4} ${my+4} ${mx+9} ${my+9} Q${mx+4} ${my+14} ${mx-2} ${my+8}Z`:`M-9 ${my+12} Q0 ${my+6} 9 ${my+12} Q0 ${my+19} -9 ${my+12} Z`,fill:'#ff7c8c'},g);}
 // نظّارة سلمى
 if(c===CAST.salma){eyes.forEach(([x])=>el('circle',{cx:x,cy:y0-4,r:16,fill:'none',stroke:'#b8862a','stroke-width':4},g)); if(!side)L(g,`M-3 ${y0-6} Q0 ${y0-9} 3 ${y0-6}`,'#b8862a',4); else L(g,`M4 ${y0-6} L-24 ${y0-10}`,'#b8862a',4);}
 return g;
}

// ---------- الرأس ----------
function head(p,c,view,expr){
 const g=G(p,'H'); const y0=-c.H+50, side=view==='side', back=view==='back';
 if(c===CAST.salma){ // حجاب: قبّة + طرف ينسدل
  if(!back) P(g,side?`M-48 ${y0+60} Q-70 ${y0+10} -50 ${y0-30} Q-10 ${y0-70} 30 ${y0-45} Q48 ${y0-25} 42 ${y0+30} Q20 ${y0+70} -48 ${y0+60} Z`:`M-60 ${y0+80} Q-72 ${y0} -50 ${y0-36} Q0 ${y0-78} 50 ${y0-36} Q72 ${y0} 60 ${y0+80} Q0 ${y0+100} -60 ${y0+80} Z`,c.hair);
  else P(g,`M-60 ${y0+95} Q-74 ${y0} -50 ${y0-36} Q0 ${y0-78} 50 ${y0-36} Q74 ${y0} 60 ${y0+95} Q0 ${y0+112} -60 ${y0+95} Z`,c.hair);
  if(!back){ E(g,side?14:0,y0+4,side?34:38,44,c.skin); face(g,c,expr,side);
   if(!side) el('circle',{cx:-44,cy:y0+52,r:8,fill:'#e6b441',stroke:INK,'stroke-width':3},g); else el('circle',{cx:-34,cy:y0+48,r:8,fill:'#e6b441',stroke:INK,'stroke-width':3},g);
   L(g,side?`M-20 ${y0-40} Q10 ${y0-52} 36 ${y0-30}`:`M-36 ${y0-36} Q0 ${y0-52} 36 ${y0-36}`,'#c4757a',4);}
  else L(g,`M-40 ${y0-20} Q0 ${y0-40} 40 ${y0-20} M-46 ${y0+40} Q0 ${y0+60} 46 ${y0+40}`,'#c4757a',4);
  return g;}
 // أذنان
 const er=c===CAST.yusuf?13:11;
 if(!side){[-46,46].forEach(x=>E(g,x,y0+4,er,er+3,c.skin));} else E(g,-6,y0+4,er,er+3,c.skin);
 E(g,side?6:0,y0,side?44:46,50,c.skin);
 if(side) E(g,40,y0+10,8,10,c.skin,{stroke:'none'});
 if(c===CAST.nabil){ // شعر أسود بخصلة أمامية كبيرة (بومبادور)
  if(back) P(g,`M-46 ${y0+6} Q-52 ${y0-46} -10 ${y0-62} Q40 ${y0-70} 50 ${y0-20} Q52 ${y0+10} 44 ${y0+22} Q0 ${y0+34} -46 ${y0+6} Z`,c.hair);
  else if(side) P(g,`M-40 ${y0+14} Q-50 ${y0-40} -10 ${y0-58} Q30 ${y0-80} 58 ${y0-56} Q40 ${y0-44} 44 ${y0-30} Q20 ${y0-36} 6 ${y0-28} Q-8 ${y0-14} -20 ${y0+10} Z`,c.hair);
  else P(g,`M-48 ${y0+4} Q-56 ${y0-44} -20 ${y0-62} Q-6 ${y0-84} 30 ${y0-76} Q60 ${y0-66} 50 ${y0-30} L48 ${y0-6} Q40 ${y0-28} 26 ${y0-32} Q4 ${y0-24} -12 ${y0-36} Q-30 ${y0-26} -40 ${y0-12} Z`,c.hair);
  if(!back) L(g,side?`M10 ${y0-60} Q30 ${y0-70} 46 ${y0-58}`:`M-6 ${y0-64} Q16 ${y0-76} 36 ${y0-64}`,'#4a3f3a',3);
 }
 if(c===CAST.yusuf){ // شعر منفوش بمثلّثات + جانبان قصيران
  const spikes=back?`M-46 ${y0+10} L-50 ${y0-30} L-40 ${y0-50} L-30 ${y0-70} L-16 ${y0-58} L-4 ${y0-82} L10 ${y0-60} L26 ${y0-78} L32 ${y0-54} L50 ${y0-60} L48 ${y0-30} L46 ${y0+10} Q0 ${y0+26} -46 ${y0+10} Z`:
   side?`M-40 ${y0+6} L-46 ${y0-30} L-36 ${y0-58} L-20 ${y0-56} L-12 ${y0-82} L4 ${y0-60} L22 ${y0-78} L28 ${y0-54} L50 ${y0-62} L46 ${y0-34} Q30 ${y0-40} 18 ${y0-34} Q2 ${y0-30} -10 ${y0-20} L-14 ${y0+8} Z`:
   `M-47 ${y0-2} L-50 ${y0-32} L-38 ${y0-56} L-26 ${y0-50} L-18 ${y0-80} L-4 ${y0-58} L8 ${y0-84} L18 ${y0-58} L34 ${y0-74} L36 ${y0-50} L52 ${y0-44} L47 ${y0-2} L42 ${y0-24} Q20 ${y0-34} 0 ${y0-28} Q-24 ${y0-34} -42 ${y0-24} Z`;
  P(g,spikes,c.hair);
 }
 if(!back) face(g,c,expr,side);
 return g;
}

// ---------- الجسد ----------
function body(p,c,view){
 const g=G(p,'B'); const side=view==='side', back=view==='back', H=c.H;
 const shY=-H+118, hipY=shY+Math.round((H-118)*0.5);
 if(c===CAST.nabil){
  // ساقان (جينز) وحذاء بنّي
  if(!side){[-1,1].forEach(s=>{P(g,`M${s*8} ${hipY-4} L${s*50} ${hipY-4} L${s*46} -30 L${s*10} -30 Z`,'#46628a');P(g,back?`M${s*6} -32 L${s*50} -32 Q${s*56} -2 ${s*46} 0 L${s*8} 0 Z`:`M${s*4} -32 L${s*48} -32 Q${s*62} -4 ${s*50} 0 L${s*4} 0 Z`,'#7a4e2d');});}
  else {P(g,`M-24 ${hipY-4} L22 ${hipY-4} L26 -30 L-16 -30 Z`,'#46628a');L(g,`M2 ${hipY+30} L4 -34`,'#2f4766',3);P(g,'M-20 -32 L30 -32 Q58 -26 56 0 L-22 0 Z','#7a4e2d');}
  // الجذع: قميص أزرق
  P(g,side?`M-34 ${shY} L34 ${shY} L30 ${hipY} L-30 ${hipY} Z`:`M-64 ${shY+6} Q-66 ${shY-6} -50 ${shY-8} L50 ${shY-8} Q66 ${shY-6} 64 ${shY+6} L54 ${hipY} L-54 ${hipY} Z`,'#5f80a6');
  // الصدرية الكاكي
  if(back) P(g,`M-60 ${shY+4} Q-60 ${shY-4} -46 ${shY-6} L46 ${shY-6} Q60 ${shY-4} 60 ${shY+4} L52 ${hipY-6} L-52 ${hipY-6} Z`,'#c9b48a');
  else if(side) P(g,`M-34 ${shY} L20 ${shY} L26 ${hipY-6} L-30 ${hipY-6} Z`,'#c9b48a');
  else [-1,1].forEach(s=>{P(g,`M${s*14} ${shY-6} L${s*50} ${shY-8} Q${s*64} ${shY-4} ${s*62} ${shY+8} L${s*54} ${hipY-6} L${s*10} ${hipY-6} L${s*6} ${shY+60} Z`,'#c9b48a');
    P(g,`M${s*20} ${hipY-70} h${s*26} v30 h${-s*26} Z`,'#bba57a',{'stroke-width':3});P(g,`M${s*20} ${shY+40} h${s*24} v24 h${-s*24} Z`,'#bba57a',{'stroke-width':3});});
  if(!back&&!side){P(g,`M24 ${shY+26} h6 v24 h-6 Z`,'#d2402e',{'stroke-width':2.5}); el('circle',{cx:-26,cy:hipY-100,r:3.5,fill:INK},g);}
  if(side) P(g,`M4 ${shY+30} h6 v24 h-6 Z`,'#d2402e',{'stroke-width':2.5});
  // حزام
  P(g,side?`M-30 ${hipY-8} h60 v12 h-60 Z`:`M-54 ${hipY-8} h108 v12 h-108 Z`,'#6b4a32',{'stroke-width':3});if(!side&&!back)P(g,`M-8 ${hipY-9} h16 v14 h-16 Z`,'#e6b441',{'stroke-width':2.5});
  // ذراعان: يدان على الخصر (وضعية الثقة)
  const arm=(s,ax)=>{const sx=s*58,ex=s*98,ey=shY+86,hx=s*52,hy=hipY-14;
   L(g,`M${sx} ${shY+8} Q${s*92} ${shY+30} ${ex} ${ey}`,INK,34);L(g,`M${sx} ${shY+8} Q${s*92} ${shY+30} ${ex} ${ey}`,'#5f80a6',26);
   L(g,`M${ex} ${ey} Q${s*84} ${ey+40} ${hx} ${hy}`,INK,26);L(g,`M${ex} ${ey} Q${s*84} ${ey+40} ${hx} ${hy}`,c.skin,18);
   L(g,`M${ex-s*6} ${ey-14} L${ex+s*8} ${ey+10}`,'#4a6a92',14);
   E(g,hx,hy,12,14,c.skin,{'stroke-width':3.5}); if(s<0&&!back) P(g,`M${hx+s*8} ${hy-26} l${-s*12} -6 l-3 12 l${s*12} 6 Z`,'#e6b441',{'stroke-width':2.5});};
  if(side){L(g,`M0 ${shY+10} Q14 ${shY+80} 10 ${hipY-16}`,INK,30);L(g,`M0 ${shY+10} Q14 ${shY+80} 10 ${hipY-16}`,'#5f80a6',22);E(g,12,hipY-8,12,14,c.skin,{'stroke-width':3.5});}
  else [-1,1].forEach(s=>arm(s));
  // رقبة
  P(g,`M-13 ${shY-30} h26 v28 h-26 Z`,c.skin);
  if(!back&&!side) P(g,`M-16 ${shY-10} L0 ${shY+16} L16 ${shY-10}`,'#7f9cc0',{'stroke-width':3});
 }
 if(c===CAST.yusuf){
  // بنطال رياضي بأساور، وحذاء أبيض بخطّ برتقالي
  if(!side){[-1,1].forEach(s=>{P(g,`M${s*6} ${hipY-8} L${s*44} ${hipY-8} L${s*40} -40 L${s*10} -40 Z`,'#9aa0a8');P(g,`M${s*10} -42 h${s*30} v12 h${-s*30} Z`,'#7d838b',{'stroke-width':3});
    P(g,back?`M${s*6} -30 L${s*46} -30 Q${s*52} -2 ${s*42} 0 L${s*6} 0 Z`:`M${s*2} -30 L${s*46} -30 Q${s*62} -6 ${s*50} 0 L${s*2} 0 Z`,'#fbfbf8');L(g,`M${s*10} -12 L${s*44} -16`,'#f0883a',5);});}
  else{P(g,`M-20 ${hipY-8} L20 ${hipY-8} L22 -40 L-14 -40 Z`,'#9aa0a8');P(g,'M-14 -42 h36 v12 h-36 Z','#7d838b',{'stroke-width':3});P(g,'M-18 -30 L30 -30 Q60 -22 56 0 L-20 0 Z','#fbfbf8');L(g,'M-10 -12 L40 -14','#f0883a',5);}
  P(g,`M-12 ${shY-30} h24 v28 h-24 Z`,c.skin);
  // طرف القميص الأبيض
  if(!side)P(g,`M-50 ${hipY-18} h100 v12 h-100 Z`,'#fbfbf8',{'stroke-width':3});
  // الهودي
  const body_=side?`M-36 ${shY} L32 ${shY} L36 ${hipY-18} L-36 ${hipY-18} Z`:`M-58 ${shY+8} Q-60 ${shY-6} -44 ${shY-8} L44 ${shY-8} Q60 ${shY-6} 58 ${shY+8} L60 ${hipY-18} L-60 ${hipY-18} Z`;
  P(g,body_,'#4a4f58');
  P(g,side?`M-36 ${hipY-30} h72 v12 h-72 Z`:`M-60 ${hipY-30} h120 v12 h-120 Z`,'#3f444c',{'stroke-width':3});
  // القلنسوة
  if(back) P(g,`M-40 ${shY-6} Q-46 ${shY+60} 0 ${shY+74} Q46 ${shY+60} 40 ${shY-6} Z`,'#40454d');
  else if(side) P(g,`M-44 ${shY+30} Q-60 ${shY-20} -30 ${shY-34} Q-10 ${shY-30} -10 ${shY+6} Z`,'#40454d');
  else {P(g,`M-40 ${shY-6} Q-44 ${shY-30} -22 ${shY-34} Q0 ${shY-14} 22 ${shY-34} Q44 ${shY-30} 40 ${shY-6} Q0 ${shY+16} -40 ${shY-6} Z`,'#40454d');
   L(g,`M-10 ${shY+6} L-12 ${shY+62} M10 ${shY+6} L12 ${shY+62}`,'#f4f4f0',4);el('circle',{cx:-12,cy:shY+64,r:4,fill:'#f4f4f0'},g);el('circle',{cx:12,cy:shY+64,r:4,fill:'#f4f4f0'},g);}
  // ذراعان: اليدان في جيب الكنغر
  if(side){L(g,`M2 ${shY+12} Q22 ${shY+80} 20 ${hipY-44}`,INK,34);L(g,`M2 ${shY+12} Q22 ${shY+80} 20 ${hipY-44}`,'#4a4f58',26);P(g,`M-10 ${hipY-80} h44 v36 h-44 Z`,'#43484f',{'stroke-width':3});}
  else if(back)[-1,1].forEach(s=>{L(g,`M${s*52} ${shY+10} Q${s*66} ${shY+90} ${s*40} ${hipY-50}`,INK,34);L(g,`M${s*52} ${shY+10} Q${s*66} ${shY+90} ${s*40} ${hipY-50}`,'#4a4f58',26);});
  else{[-1,1].forEach(s=>{L(g,`M${s*52} ${shY+10} Q${s*68} ${shY+90} ${s*30} ${hipY-50}`,INK,34);L(g,`M${s*52} ${shY+10} Q${s*68} ${shY+90} ${s*30} ${hipY-50}`,'#4a4f58',26);});
   P(g,`M-44 ${hipY-36} L-34 ${hipY-84} L34 ${hipY-84} L44 ${hipY-36} Z`,'#43484f',{'stroke-width':3});}
 }
 if(c===CAST.salma){
  // بنطال داكن وحذاء
  if(!side){[-1,1].forEach(s=>{P(g,`M${s*6} ${hipY+40} L${s*36} ${hipY+40} L${s*34} -24 L${s*10} -24 Z`,'#3b3540');P(g,back?`M${s*6} -26 L${s*40} -26 Q${s*44} -2 ${s*36} 0 L${s*6} 0 Z`:`M${s*4} -26 L${s*40} -26 Q${s*52} -4 ${s*42} 0 L${s*4} 0 Z`,'#8a5a3c');});}
  else{P(g,`M-18 ${hipY+40} L18 ${hipY+40} L20 -24 L-14 -24 Z`,'#3b3540');P(g,'M-16 -26 L26 -26 Q50 -20 46 0 L-18 0 Z','#8a5a3c');}
  // المعطف الطويل الفيروزي
  const coatB=-128;
  if(side) P(g,`M-30 ${shY+8} L26 ${shY+8} L40 ${coatB} L-40 ${coatB} Z`,'#3f8f8a');
  else{ P(g,`M-56 ${shY+20} Q-58 ${shY+4} -40 ${shY} L40 ${shY} Q58 ${shY+4} 56 ${shY+20} L76 ${coatB} L-76 ${coatB} Z`,'#3f8f8a');
   if(!back){P(g,`M-14 ${shY+40} L14 ${shY+40} L18 ${coatB} L-18 ${coatB} Z`,'#f3e6cf',{'stroke-width':3});L(g,`M-16 ${shY+40} L-20 ${coatB} M16 ${shY+40} L20 ${coatB}`,'#2e6e6a',4);}
   else L(g,`M0 ${shY+60} L0 ${coatB}`,'#2e6e6a',4);}
  // ذراعان تمسكان دفتراً
  if(side){L(g,`M0 ${shY+20} Q20 ${shY+80} 30 ${hipY-20}`,INK,30);L(g,`M0 ${shY+20} Q20 ${shY+80} 30 ${hipY-20}`,'#3f8f8a',22);P(g,`M28 ${hipY-64} h18 v62 h-18 Z`,'#f6e7c4',{'stroke-width':3});E(g,34,hipY-18,11,12,c.skin,{'stroke-width':3});}
  else if(back)[-1,1].forEach(s=>{L(g,`M${s*48} ${shY+20} Q${s*66} ${shY+100} ${s*30} ${hipY-14}`,INK,32);L(g,`M${s*48} ${shY+20} Q${s*66} ${shY+100} ${s*30} ${hipY-14}`,'#3f8f8a',24);});
  else{P(g,`M-34 ${hipY-66} h62 v76 h-62 Z`,'#f6e7c4',{'stroke-width':3.5});L(g,`M-26 ${hipY-48} h44 M-26 ${hipY-32} h36`,'#d9b77a',4);
   [-1,1].forEach(s=>{L(g,`M${s*48} ${shY+20} Q${s*66} ${shY+100} ${s*26} ${hipY-14}`,INK,32);L(g,`M${s*48} ${shY+20} Q${s*66} ${shY+100} ${s*26} ${hipY-14}`,'#3f8f8a',24);E(g,s*24,hipY-12,12,13,c.skin,{'stroke-width':3.5});});}
 }
 return g;
}

function figure(p,key,view='front',expr='happy',tr=''){
 const c=CAST[key]; const g=G(p,null,tr); g.dataset.char=key;
 const v=G(g,key); body(v,c,view); head(v,c,view,expr);
 if(view==='side'){} return g;}
function headOnly(p,key,expr,tr){const c=CAST[key];const g=G(p,null,tr);const v=G(g,null,`translate(0 ${c.H-50})`);
 if(key==='salma'){} head(v,c,'front',expr);return g;}
