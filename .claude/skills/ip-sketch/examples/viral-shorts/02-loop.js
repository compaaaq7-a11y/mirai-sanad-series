// الفكرة: نهاية المقطع تلتفّ على بدايته؛ «حِبر» يخيط آخر شريط الفيلم بأوّله بإبرة كبيرة.
// البنية: استعارة مفهومية (حلقة).
const { ip, label, arrow, line, stroke, el } = SK;
const cx = 900, cy = 470, Ro = 300, Ri = 236, gap0 = 30, gap1 = 58;   // فجوة صغيرة أسفل اليمين
const arc = (R, a0, a1) => { const P = []; for (let a = a0; a <= a1; a += 4) P.push([cx + R * Math.cos(a * Math.PI / 180), cy + R * Math.sin(a * Math.PI / 180)]); return P; };
line(arc(Ro, gap1, 360 + gap0), { amp: 1.8 }); line(arc(Ri, gap1, 360 + gap0), { amp: 1.8 });
for (let a = gap1 + 14; a < 360 + gap0 - 6; a += 22) { const r = a * Math.PI / 180; line([[cx + Ri * Math.cos(r), cy + Ri * Math.sin(r)], [cx + Ro * Math.cos(r), cy + Ro * Math.sin(r)]], { w: 2.4, amp: .6, passes: 1 }); }
for (const a of [gap0, gap1]) { const r = a * Math.PI / 180; line([[cx + Ri * Math.cos(r), cy + Ri * Math.sin(r)], [cx + Ro * Math.cos(r), cy + Ro * Math.sin(r)]], { w: 3.4 }); }
// الخيط يعبر الفجوة بغرز
const mid = a => { const r = a * Math.PI / 180, R = (Ro + Ri) / 2; return [cx + R * Math.cos(r), cy + R * Math.sin(r)]; };
for (const k of [-24, 0, 24]) { const a = mid(gap0), b = mid(gap1); line([[a[0] + k * .5, a[1] - k * .8], [b[0] + k * .5, b[1] - k * .8]], { c: 'r', w: 2.6, amp: .5, passes: 1 }); }
// السهم البرتقالي يدور داخل الحلقة
arrow(arc(150, 120, 400).reverse(), { c: 'o' });
// «حِبر» يقف خارج الفجوة ويمسك إبرة كبيرة
const nb = [1200, 690], nt = [1110, 590];
line([nb, nt], { w: 5, amp: .4 }); el('ellipse', { cx: nb[0] - 6, cy: nb[1] - 7, rx: 5, ry: 9, fill: '#fff', stroke: '#151515', 'stroke-width': 2, transform: `rotate(-48 ${nb[0] - 6} ${nb[1] - 7})` });
line([nb, [1230, 730], [1180, 760], [1105, 700], mid(gap1)], { c: 'r', w: 2.2, amp: 1, passes: 1 });
ip({ x: 1330, y: 920, s: 1.05, legs: 'stand', look: [-1, -1], hands: [[1196, 694], [1240, 720]] });
line([[1180, 922], [1500, 926]], { w: 3 });
label(1290, 400, 'النهاية', { c: 'b', size: 46 });
label(1080, 840, 'البداية', { c: 'b', size: 46 });
label(cx, cy + 16, 'شاهِده مرّة أخرى', { c: 'r', size: 44 });
