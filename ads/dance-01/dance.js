// رقصة سند وميراي — حفلة أطفال على مسرح بأضواء ديسكو. بلا كلام ولا كتابة، كل الحركات على نبض 118.
const $ = id => document.getElementById(id), NS = 'http://www.w3.org/2000/svg';
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sm = p => { p = clamp(p); return p * p * (3 - 2 * p); }, lerp = (a, b, p) => a + (b - a) * p;
const seg = (t, a, b) => clamp((t - a) / (b - a)), eob = p => { p = clamp(p); const c = 1.7; return 1 + (c + 1) * Math.pow(p - 1, 3) + c * Math.pow(p - 1, 2); };
function rnd(s) { s >>>= 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
const R = rnd(9), BEAT = 60 / 118, BAR = BEAT * 4, DUR = 33.0;
const B = n => n * BAR;   // بداية المازورة n
const COLS = ['#ff3b6b', '#ffd23f', '#33d1ff', '#7cff6b', '#c77dff', '#ff8c42'];
const mk = (tag, attrs, parent) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); $(parent).appendChild(e); return e; };
// عناصر المسرح
const BEAMS = [...Array(6)].map((_, i) => mk('path', { d: 'M-40 0 L40 0 L260 1500 L-260 1500 Z', fill: 'url(#beam)', opacity: .22 }, 'beams'));
const TILES = []; for (let r = 0; r < 4; r++) for (let c = -1; c < 7; c++) { const y0 = 1340 + r * r * 28 + r * 60, y1 = 1340 + (r + 1) * (r + 1) * 28 + (r + 1) * 60, s0 = 1 + r * .25, s1 = 1 + (r + 1) * .25;
  TILES.push([mk('polygon', { points: `${540 + (c * 180 - 540) * s0},${y0} ${540 + ((c + 1) * 180 - 540) * s0},${y0} ${540 + ((c + 1) * 180 - 540) * s1},${y1} ${540 + (c * 180 - 540) * s1},${y1}`, stroke: '#1d0b3d', 'stroke-width': 6 }, 'floor'), r, c]); }
const DOTS = [...Array(40)].map(() => [mk('circle', { r: 2 + R() * 4, fill: '#fff' }, 'dots'), 200 + R() * 680, 120 + R() * 1100, R() * 6]);
for (let i = 0; i < 28; i++) { const a = i / 28 * Math.PI * 2; mk('rect', { x: 540 + Math.cos(a) * 55 - 9, y: 220 + Math.sin(a) * 55 - 9, width: 18, height: 18, fill: '#fff', class: 'bt' }, 'ballTiles'); }
const BAL = [...Array(7)].map((_, i) => { const g = mk('g', {}, 'balloons'); g.innerHTML = `<path d="M0 60 q10 60 -6 130" stroke="#fff" stroke-width="3" fill="none" opacity=".7"/><ellipse cx="0" cy="0" rx="46" ry="58" fill="${COLS[i % 6]}"/><ellipse cx="-14" cy="-20" rx="10" ry="16" fill="#fff" opacity=".45"/>`; return [g, i < 4 ? 200 + i * 70 : 700 + (i - 4) * 80, 560 + (i % 3) * 120, R() * 6]; });
const CF = []; for (let i = 0; i < 110; i++) CF.push([mk('rect', { width: 16 + R() * 10, height: 26 + R() * 12, rx: 4, fill: COLS[i % 6], opacity: 0 }, 'confetti'), R(), R(), R(), R()]);
const HT = []; for (let i = 0; i < 8; i++) { const h = mk('path', { d: 'M0 30 C-60 -10 -30 -60 0 -30 C30 -60 60 -10 0 30Z', fill: '#ff4d8d', opacity: 0 }, 'hearts'); HT.push([h, R(), R()]); }

const beatPhase = t => ((t % BEAT) / BEAT), onBeat = t => Math.pow(1 - beatPhase(t), 5);
const bounce = (t, a = 18) => Math.abs(Math.sin(t * Math.PI / BEAT)) * a;
const hit = (t, times, d = 0.16) => times.reduce((m, h) => Math.max(m, 1 - clamp(Math.abs(t - h) / d)), 0);
const UP = 150, CLAP = 42, OUT = 80;
function pose(who, t) {
  const S = who === 'S', mir = S ? 1 : -1;   // ميراي تعكس اتجاه سند
  let p = { x: 0, j: bounce(t, 10), aL: 12, aR: -12, sp: 0, tilt: 0, sq: 0, mo: 0.15, eyes: 1 };
  if (t < B(2)) {   // مقدمة: تلويح ترحيب (سند ثم ميراي)
    const me = S ? 0.2 : B(1); const k = seg(t, me, me + 1.8); p.j = bounce(t, 6);
    if (k > 0 && k < 1) { const w = Math.sin(t * 12) * 18; if (S) { p.aL = 150 + w; } else { p.aR = -150 - w; } p.tilt = 6 * mir; p.mo = .5; }
  } else if (t < B(6)) {   // A: نطّ على النبض + خطوة يمين/يسار مع تأرجح الذراعين
    const l = (t - B(2)) / (BAR * 2), side = Math.sin(l * Math.PI * 2) ;
    p.x = side * 70; p.j = bounce(t, 26); const sw = Math.sin(t * Math.PI / BEAT);
    p.aL = 30 + sw * 35; p.aR = -30 + sw * 35; p.tilt = side * 6; p.mo = .35;
  } else if (t < B(10)) {   // B: أذرع قوس قزح + تصفيق + إشارة ديسكو
    const l = t - B(6);
    if (l < BAR) { const sw = Math.sin(l * Math.PI / BAR * 2); p.aL = UP - 10 + sw * 25; p.aR = -UP + 10 + sw * 25; p.tilt = sw * 8; p.j = bounce(t, 12); }
    else if (l < BAR * 2) { const c = hit(t, [B(6) + BAR + .97, B(6) + BAR + 1.47, B(6) + BAR + 1.97 - .5], 0.2); p.aL = lerp(70, -CLAP, c); p.aR = lerp(-70, CLAP, c); p.j = bounce(t, 16); p.mo = .5; }
    else if (l < BAR * 3) { const up = Math.floor((l - BAR * 2) / BEAT) % 2 === 0; p.aR = up ? -165 : -40; p.aL = up ? 20 : 60; if (!S) { p.aL = up ? 165 : 40; p.aR = up ? -20 : -60; } p.x = (up ? 20 : -20) * mir; p.tilt = (up ? -6 : 6) * mir; p.j = bounce(t, 14); }
    else { const c = hit(t, [B(9) + .97, B(9) + 1.47], 0.2); p.aL = lerp(-28, -CLAP, c); p.aR = lerp(28, CLAP, c); p.x = Math.sin(t * Math.PI / BEAT) * 30; p.j = bounce(t, 10); if (c < .05 && t > B(9) + 1.6) { p.aL = -20; p.aR = 20; } }
  } else if (t < B(11)) {   // استراحة: انحناء استعداد ونظرات متبادلة على قرع الطبل
    const k = seg(t, B(10), B(11)); p.sq = k * .12; p.j = 0; p.aL = 40 * (1 - k) - 20 * k; p.aR = -40 * (1 - k) + 20 * k; p.x = Math.sin(t * 60) * 2 * k; p.look = mir * -1; p.mo = .25;
  } else if (t < B(16)) {   // C: الانفجار — قفزة، لفّات، طاحونة ذراعين، قفزات
    const l = t - B(11);
    const jump = (a, h) => { const k = seg(t, a, a + .62); return k > 0 && k < 1 ? h * Math.sin(k * Math.PI) : 0; };
    p.j = bounce(t, 22) + jump(B(11), 260) + jump(26.4, 160) + jump(30.5, 200);
    p.sp = sm(seg(t, 24.4, 25.3)) * Math.PI * 2 + sm(seg(t, 28.5, 29.4)) * Math.PI * 2 * mir;
    if (l < .7) { p.aL = UP; p.aR = -UP; p.mo = .9; }
    else { const wm = t * Math.PI * 2 / (BEAT * 2); p.aL = 90 + Math.sin(wm) * 70; p.aR = -90 + Math.sin(wm + Math.PI) * 70; p.mo = .55; p.tilt = Math.sin(wm) * 5; }
    if (t > 31.4) { const k = eob(seg(t, 31.4, 31.8)); if (S) { p.aL = lerp(90, 165, k); p.aR = lerp(-90, -50, k); } else { p.aR = lerp(-90, -165, k); p.aL = lerp(90, 50, k); } p.j = 0; p.tilt = 6 * mir * k; p.sp = 0; p.mo = .7; }
  } else { const k = 1; if (S) { p.aL = 165; p.aR = -50; } else { p.aR = -165; p.aL = 50; } p.j = 0; p.tilt = 6 * mir; p.mo = .7; }
  return p;
}
const CX = { S: 370, M: 720 }, FOOT = 1712, NECK = { S: [370, 1150], M: [720, 1150] };
const SHO = { S: { L: [282, 1205], R: [462, 1205] }, M: { L: [642, 1212], R: [798, 1212] } };
function mouth(who, open) {
  const [x0, x1, y] = who === 'S' ? [318, 424, 995] : [676, 764, 1002], cx = (x0 + x1) / 2, w = (x1 - x0) / 2, lo = y + 28 + open * 50;
  $(who + 'M').setAttribute('d', `M${x0} ${y} Q ${cx} ${lo + 10} ${x1} ${y} Q ${cx} ${y + 14 - open * 6} ${x0} ${y} Z`);
  $(who + 'T').setAttribute('d', open > 0.2 ? `M${cx - w * 0.5} ${lo - 8} Q ${cx} ${lo - 22 - open * 8} ${cx + w * 0.5} ${lo - 8} Q ${cx} ${lo + 2} ${cx - w * 0.5} ${lo - 8} Z` : '');
}
function seek(t) {
  const ob = t < B(10) || t > B(11) ? onBeat(t) : 0, drop = t > B(11) ? Math.max(0, 1 - (t - B(11)) / .5) : 0;
  const z = 1 + ob * 0.012 + drop * 0.04;
  $('cam').setAttribute('transform', `translate(540 1100) scale(${z}) translate(-540 -1100)`);
  // أضواء: أشعة تدور، بلاط يضيء على النبض، كرة ديسكو، نجوم
  BEAMS.forEach((b, i) => { const a = Math.sin(t * (0.7 + i * .13) + i) * 28 + (i - 2.5) * 12; b.setAttribute('transform', `translate(${180 + i * 144} -20) rotate(${a})`); b.setAttribute('fill', COLS[i]); b.setAttribute('opacity', (.12 + .18 * ob + .3 * drop).toFixed(3)); });
  const bi = Math.floor(t / BEAT);
  TILES.forEach(([e, r, c], k) => { const on = ((c + r + bi) % 3 === 0); e.setAttribute('fill', on ? COLS[(c + r * 2 + bi) % 6] : '#2b1456'); e.setAttribute('opacity', on ? (.65 + .35 * ob).toFixed(2) : '1'); });
  $('ballTiles').setAttribute('transform', `rotate(${t * 40} 540 220)`);
  document.querySelectorAll('.bt').forEach((e, i) => e.setAttribute('opacity', (0.35 + 0.65 * Math.max(0, Math.sin(t * 6 + i))).toFixed(2)));
  DOTS.forEach(([d, x, y, ph]) => { d.setAttribute('cx', x); d.setAttribute('cy', y); d.setAttribute('opacity', (Math.max(0, Math.sin(t * 3 + ph)) * .8).toFixed(2)); });
  BAL.forEach(([g, x, y, ph]) => g.setAttribute('transform', `translate(${x + Math.sin(t * .8 + ph) * 18} ${y + Math.sin(t * 1.3 + ph) * 22})`));
  for (const who of ['S', 'M']) {
    const p = pose(who, t), cx = CX[who], c = Math.cos(p.sp), sx = (Math.abs(c) < 0.08 ? 0.08 * Math.sign(c || 1) : c) * (1 + p.sq * .6), sy = 1 - p.sq;
    $(who).setAttribute('transform', `translate(${p.x} ${-p.j}) translate(${cx} ${FOOT}) scale(${sx} ${sy}) translate(${-cx} ${-FOOT})`);
    $('sh' + who).setAttribute('rx', ((who === 'S' ? 170 : 160) * (1 - Math.min(.5, p.j / 400))).toFixed(1)); $('sh' + who).setAttribute('cx', cx + p.x);
    $(who + 'aL').setAttribute('transform', `rotate(${p.aL} ${SHO[who].L[0]} ${SHO[who].L[1]})`);
    $(who + 'aR').setAttribute('transform', `rotate(${p.aR} ${SHO[who].R[0]} ${SHO[who].R[1]})`);
    $(who + 'H').setAttribute('transform', `rotate(${p.tilt + Math.sin(t * Math.PI / BEAT) * 3} ${NECK[who][0]} ${NECK[who][1]})`);
    const bl = ((t + (who === 'S' ? 0 : 1.1)) % 3.0) < 0.12 ? 0.1 : 1, ey = who === 'S' ? 900 : 910;
    $(who + 'E').setAttribute('transform', `translate(0 ${ey}) scale(1 ${bl}) translate(0 ${-ey})`);
    $(who + 'P').setAttribute('transform', `translate(${(p.look || 0) * 14} 0)`);
    mouth(who, p.mo);
  }
  // قصاصات عند الانفجار، وقلوب في الختام
  CF.forEach(([r, a, b, c2, d]) => { const st = B(11) + a * .3, k = (t - st) / 4; if (k < 0 || k > 1) { r.setAttribute('opacity', 0); return; }
    const x = 540 + (b - .5) * 1300 * Math.min(1, k * 3), y = 700 - Math.sin(Math.min(1, k * 3) * Math.PI / 2) * (400 + c2 * 300) + k * k * 1600;
    r.setAttribute('opacity', (1 - Math.max(0, k - .8) * 5).toFixed(2)); r.setAttribute('transform', `translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${(k * 720 * (d - .5)).toFixed(1)}) scale(${Math.cos(k * 20 + d * 6).toFixed(2)} 1)`); });
  HT.forEach(([h, a, b], i) => { const st = 31.5 + i * .12, k = (t - st) / 1.6; if (k < 0 || k > 1) { h.setAttribute('opacity', 0); return; }
    h.setAttribute('opacity', (1 - k).toFixed(2)); h.setAttribute('transform', `translate(${(380 + a * 320).toFixed(1)} ${(820 - k * 420).toFixed(1)}) scale(${(eob(k * 3) * (.8 + b * .6)).toFixed(2)})`); });
  return true;
}
window.seek = seek; window.DURATION = DUR; window.engineReady = Promise.resolve(true); seek(0);
