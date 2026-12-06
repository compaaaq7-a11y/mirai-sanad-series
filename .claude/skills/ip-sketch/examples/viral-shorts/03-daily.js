// الفكرة: رفع واحد كل يوم يتراكم طبقات؛ «حِبر» يقف على سلّم ويقطّر قطرة واحدة في وعاء طويل.
// البنية: استعارة مفهومية (تراكم).
const { ip, label, arrow, line, stroke, fill, el } = SK;
const jx = 1040, jy = 980, jw = 250, jh = 520;
line([[jx - jw / 2, jy - jh], [jx - jw / 2 + 6, jy], [jx + jw / 2 - 6, jy], [jx + jw / 2, jy - jh]], { straight: true, w: 3.4 });
line([[jx - jw / 2 - 14, jy - jh], [jx - jw / 2 + 10, jy - jh]], { w: 3 }); line([[jx + jw / 2 - 10, jy - jh], [jx + jw / 2 + 14, jy - jh]], { w: 3 });
for (let i = 0; i < 7; i++) { const y = jy - 22 - i * 34; const P = []; for (let x = jx - jw / 2 + 12; x <= jx + jw / 2 - 12; x += 20) P.push([x, y + Math.sin(x / 23 + i) * 3]); line(P, { w: i === 6 ? 3 : 2.2, amp: .9, passes: 1 }); }
fill(`M${jx - jw / 2 + 8} ${jy - 2} L${jx + jw / 2 - 8} ${jy - 2} L${jx + jw / 2 - 6} ${jy - 28} L${jx - jw / 2 + 6} ${jy - 28} Z`, { c: '#151515', op: .9 });
// قطرة تسقط وقطرة على طرف القطّارة
const drop = (x, y, r) => fill(`M${x} ${y - r * 1.7} Q ${x + r * 1.1} ${y - r * .2} ${x} ${y + r} Q ${x - r * 1.1} ${y - r * .2} ${x} ${y - r * 1.7} Z`, { c: '#151515' });
drop(jx, 600, 11); line([[jx, 640], [jx, 680]], { c: 'o', w: 2.4, passes: 1 }); arrow([[jx + 40, 560], [jx + 40, 660]], { c: 'o', head: 14, w: 3 });
// السلّم
line([[1330, 980], [1280, 420]], { w: 3.4 }); line([[1430, 980], [1380, 420]], { w: 3.4 });
for (let k = 0; k < 7; k++) { const t = (k + .5) / 7; line([[1330 - 50 * t, 980 - 560 * t], [1430 - 50 * t, 980 - 560 * t]], { w: 2.8, amp: .6, passes: 1 }); }
// القطّارة بيد «حِبر» الواقف على أعلى درجة
line([[jx - 6, 560], [jx - 6, 500], [jx + 6, 500], [jx + 6, 560], [jx, 576], [jx - 6, 560]], { straight: true, w: 3 });
fill(`M${jx - 12} 500 Q ${jx} 462 ${jx + 12} 500 Z`, { c: 'r' });
ip({ x: 1360, y: 460, s: .95, legs: 'stand', look: [-1, .6], hands: [[jx + 14, 492], [1290, 430]] });
line([[640, 982], [1500, 984]], { w: 3 });
label(880, 430, 'قطرة واحدة كل يوم', { c: 'o', size: 46 });
line([[jx - jw / 2 - 40, jy - 30], [jx - jw / 2 - 52, jy - 140], [jx - jw / 2 - 40, jy - 250]], { c: 'r', w: 3, passes: 1 });
label(jx - jw / 2 - 120, jy - 125, 'تتراكم', { c: 'r', size: 48 });
