const $ = id => document.getElementById(id), NS = 'http://www.w3.org/2000/svg';
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sm = p => { p = clamp(p); return p * p * (3 - 2 * p); };
const lerp = (a, b, p) => a + (b - a) * p, seg = (t, a, b) => clamp((t - a) / (b - a)), TAU = Math.PI * 2, D2R = Math.PI / 180;
const wave = (t, per, ph = 0) => Math.sin((t / per + ph) * TAU), bump = (t, c, w) => Math.exp(-(((t - c) / w) ** 2));
const rnd = (i, k = 0) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
const mk = (tag, attrs, parent, html) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (html) e.innerHTML = html; (typeof parent === 'string' ? $(parent) : parent).appendChild(e); return e; };
const hexL = (a, b, k) => { const pa = parseInt(a.slice(1), 16), pb = parseInt(b.slice(1), 16); const c = s => Math.round(lerp((pa >> s) & 255, (pb >> s) & 255, k)); return '#' + ((1 << 24) | (c(16) << 16) | (c(8) << 8) | c(0)).toString(16).slice(1); };
const f1 = v => v.toFixed(1), DUR = 60;
const eoutB = p => { p = clamp(p); const c = 1.7; return 1 + (c + 1) * Math.pow(p - 1, 3) + c * Math.pow(p - 1, 2); };

// ---------- التوقيت (من words.json — تلاوة الأنعام 63–65) ----------
const PH = [[2.0, 8.75], [8.8, 15.6], [15.7, 22.6], [22.65, 29.5], [29.55, 33.2], [33.25, 39.2], [39.25, 46.1], [46.15, 52.3], [52.35, 59.6]];
const PH_N = [2, 1, 2, 2, 1, 2, 2, 2, 2];
const AYAH = [[2, 22.6, '٦٣'], [4, 33.2, '٦٤'], [8, 59.6, '٦٥']];              // علامة نهاية الآية تحت آخر سطر منها
// ---------- منحنيات القصة ----------
const STORM = t => 1 - sm(seg(t, 22.7, 27.8));                                    // العاصفة ← «قل الله ينجيكم منها»
const WARN = t => sm(seg(t, 33.2, 36.5)) * (1 - sm(seg(t, 52.3, 55.5)));           // «قل هو القادر…» تتجمّع الغيوم ثانية
const SEA = t => lerp(.16, 1, STORM(t)) + .22 * WARN(t) + .9 * bump(t, .9, .7);     // ارتفاع الموج (+ موجة الخطّاف)
const MOON = t => (1 - STORM(t)) * (1 - .8 * WARN(t)) * sm(seg(t, 23, 26));
const STARS = t => sm(seg(t, 53, 57.5)) + .35 * MOON(t);
const STRIKES = [.35, 4.3, 9.1, 13.6, 18.3, 39.9, 41.3];                         // البرق (40: «من فوقكم»)
const QUAKE = t => bump(t, 45.2, .5) + .5 * bump(t, 45.9, .35);                    // «أو من تحت أرجلكم»
const FLASH = t => STRIKES.reduce((s, x) => s + bump(t, x, .05) + .55 * bump(t, x + .16, .05), 0);
const SHIPX = t => lerp(390, 430, sm(seg(t, 23, 29.2)));
const SHOREX = t => lerp(820, 0, sm(seg(t, 22.9, 29.2)));                          // البرّ يقترب
const HZ = 1060;

// ---------- السماء والغيوم ----------
const skyAt = t => { const s = STORM(t), m = MOON(t), w = WARN(t), clr = sm(seg(t, 53, 57));
  const top = hexL(hexL('#05070f', '#0d1a33', m), '#0a1530', clr), mid = hexL(hexL('#141a2a', '#1d3556', m), '#1a3358', clr), low = hexL(hexL('#232b3c', '#3c5f82', m), '#2e5276', clr);
  return [hexL(top, '#05060c', w * .7), hexL(mid, '#10131c', w * .7), hexL(low, '#1a1d26', w * .6)]; };
const STAR = [...Array(160)].map((_, i) => mk('circle', { cx: f1(rnd(i) * 1080), cy: f1(rnd(i, 1) * 950), r: f1(.7 + rnd(i, 2) * 1.6), fill: '#fffbe8', opacity: 0 }, 'stars'));
const CLOUD = [...Array(16)].map((_, i) => ({ el: mk('ellipse', { rx: f1(260 + rnd(i, 3) * 260), ry: f1(70 + rnd(i, 4) * 70), filter: 'url(#blur30)' }, 'clouds'), x0: rnd(i, 5) * 1600 - 260, y: 120 + rnd(i, 6) * 780, sp: 30 + rnd(i, 7) * 50, i }));
// ---------- البحر ----------
const LAY = [{ base: HZ + 10, amp: .35, col: ['#0e1a26', '#1c3a52'], par: 'seaB' }, { base: HZ + 120, amp: .7, col: ['#0b1620', '#173248'], par: 'seaB' },
  { base: HZ + 300, amp: 1, col: ['#08121a', '#12283a'], par: 'seaM', ship: 1 }, { base: HZ + 560, amp: 1.25, col: ['#060d14', '#0e2030'], par: 'seaF' }, { base: HZ + 760, amp: 1.4, col: ['#04090e', '#0a1824'], par: 'seaF' }];
LAY.forEach((L, i) => { L.el = mk('path', {}, L.par); L.foam = mk('path', { fill: 'none', stroke: '#cfe2ee', 'stroke-width': 3, 'stroke-linecap': 'round' }, L.par); L.i = i; });
function H(x, t, L) { const s = SEA(t) * L.amp, i = L.i;
  return L.base + s * (38 * Math.sin(x * .0055 - t * 1.25 + i * 1.7) + 20 * Math.sin(x * .013 + t * 2.0 + i * 2.3) + 9 * Math.sin(x * .031 - t * 3.1 + i)) + 5 * Math.sin(x * .02 - t * .9 + i); }
function placeSea(t) { const m = MOON(t), s = STORM(t);
  LAY.forEach(L => { let d = `M-60 2100 L-60 ${f1(H(-60, t, L))}`, fo = '';
    for (let x = -40; x <= 1140; x += 20) { const y = H(x, t, L); d += ` L${x} ${f1(y)}`; }
    L.el.setAttribute('d', d + ' L1140 2100 Z'); L.el.setAttribute('fill', hexL(L.col[0], L.col[1], m * .8 + .25 * FLASH(t)));
    for (let x = -40; x <= 1140; x += 20) { const y = H(x, t, L), y2 = H(x + 20, t, L); if (y2 < y - 2.4 * SEA(t) * L.amp) fo += `M${x} ${f1(y + 1)} L${x + 20} ${f1(y2 + 1)} `; }
    L.foam.setAttribute('d', fo); L.foam.setAttribute('opacity', f1((.12 + .5 * s) * (L.i > 1 ? 1 : .5))); });
  // انعكاس القمر على الماء
  $('glint').setAttribute('opacity', f1(m * .55)); }

// ---------- السفينة ----------
const SC = '#0c0a0e';
// سفينة شراعية كبيرة: هيكل بطابقين ونوافذ، قلعة مؤخرة، صاري مقدّمة مائل، ثلاثة صوارٍ بأشرعة مربعة تنتفخ مع الريح
const MASTS = [[-150, -470, 1], [20, -560, 1.15], [180, -440, .95]];
$('ship').innerHTML = `<g id="shipB" fill="${SC}">
  ${MASTS.map(([x, top]) => `<rect x="${x - 6}" y="${top}" width="12" height="${-top - 60}"/><path d="M${x - 70} ${top + 40}H${x + 70}M${x - 85} ${top + 190}H${x + 85}M${x - 95} ${top + 330}H${x + 95}" stroke="${SC}" stroke-width="7" fill="none"/>`).join('')}
  <g id="sails" fill="#211c24"></g>
  <path d="M-320 -60 L -360 -560 M 20 -560 L -320 -70 M 20 -560 L 330 -80 M 180 -440 L 420 -150 M-150 -470 L 180 -440" stroke="${SC}" stroke-width="2.4" fill="none" opacity=".85"/>
  <path d="M 300 -110 L 460 -190 L 466 -182 L 316 -96 Z"/>
  <path d="M-340 -150 L -250 -150 L -250 -110 L 300 -110 Q 350 -112 380 -150 L 395 -146 Q 372 -40 300 40 Q 200 70 -230 62 Q -300 50 -322 -20 Z"/>
  <path d="M-350 -200 L -240 -200 L -240 -150 L -345 -150 Z"/>
  <g fill="#e8b860" opacity=".55" id="ports">${[...Array(10)].map((_, i) => `<rect x="${-250 + i * 52}" y="-62" width="16" height="13" rx="2"/>`).join('')}<rect x="-320" y="-185" width="14" height="18" rx="2"/><rect x="-290" y="-185" width="14" height="18" rx="2"/></g>
  <path d="M-330 -100 L 360 -100" stroke="#2c2630" stroke-width="3" fill="none"/>
  <path d="M-310 -28 Q 30 -6 370 -40" stroke="#2c2630" stroke-width="3" fill="none"/>
  <g id="crew"></g></g>`;
const SAILS = MASTS.flatMap(([x, top, k], mi) => [[top + 40, top + 180, 70, 82], [top + 190, top + 322, 85, 95]].map(([y0, y1, w0, w1], j) => ({ el: mk('path', {}, 'sails'), x, y0, y1, w0, w1, mi, j })));
// ---------- الناس: ظلال صغيرة (ثوب، عمامة، ذراعان) ----------
function person(par) { const g = mk('g', {}, par);
  g.innerHTML = `<path class="robe"/><circle class="hd" r="8.5"/><path class="tb"/><path class="aF" stroke="${SC}" stroke-width="5.5" stroke-linecap="round" fill="none"/><path class="aN" stroke="${SC}" stroke-width="5.5" stroke-linecap="round" fill="none"/>`;
  return { g, robe: g.querySelector('.robe'), hd: g.querySelector('.hd'), tb: g.querySelector('.tb'), aF: g.querySelector('.aF'), aN: g.querySelector('.aN') }; }
// p: {x, y, s, dir, kneel, up (0 ذراعان لأسفل ← 1 مرفوعتان للسماء), chest (يدان على الصدر), bow, walk, look, point}
function pose(P, p, t) { const k = clamp(p.kneel || 0), d = p.dir || 1, hgt = lerp(62, 40, k), bow = p.bow || 0;
  const ph = p.walk ? t * 7 + (p.ph || 0) : 0, stride = p.walk ? 6 * Math.sin(ph) : 0, bob = p.walk ? -1.5 * Math.abs(Math.cos(ph)) : 0;
  const sx = d * bow * 9, sy = -hgt + 10 + bow * 4 + bob, hx = sx + d * (bow * 6 + (p.look || 0) * 1.5), hy = -hgt - 2 + bow * 7 + bob - (p.look || 0) * 1.5;
  P.robe.setAttribute('d', `M${f1(sx - 8)} ${f1(sy)} L${f1(sx + 8)} ${f1(sy)} L${f1(12 + k * 10 + stride)} 0 L${f1(-12 - k * 6 + (p.walk ? -stride : 0))} 0 Z`);
  P.hd.setAttribute('cx', f1(hx)); P.hd.setAttribute('cy', f1(hy));
  P.tb.setAttribute('d', `M${f1(hx - 9)} ${f1(hy - 3)} Q ${f1(hx)} ${f1(hy - 13)} ${f1(hx + 9)} ${f1(hy - 3)} Z M${f1(hx - d * 8)} ${f1(hy - 2)} L${f1(hx - d * (17 + 4 * Math.sin(t * 9 + (p.ph || 0)) * (p.wind || 0)))} ${f1(hy + 5)} L${f1(hx - d * 7)} ${f1(hy + 3)} Z`);
  const arm = (el, off, side) => { const up = clamp(p.up || 0), ch = clamp(p.chest || 0), pt = clamp(p.point || 0);
    const s0 = [sx + off * d, sy + 2]; let a1 = lerp(lerp(8, 150, up), 40, ch), a2 = lerp(lerp(2, 172, up), 120, ch);
    a1 = lerp(a1, 95, pt * side); a2 = lerp(a2, 92, pt * side);
    const sway = (p.plead || 0) * 8 * Math.sin(t * 5 + off + (p.ph || 0));
    a1 += sway * .4; a2 += sway;
    const e = [s0[0] + d * Math.sin(a1 * D2R) * 15, s0[1] + Math.cos(a1 * D2R) * 15], h = [e[0] + d * Math.sin(a2 * D2R) * 15, e[1] + Math.cos(a2 * D2R) * 15];
    el.setAttribute('d', `M${f1(s0[0])} ${f1(s0[1])} L${f1(e[0])} ${f1(e[1])} L${f1(h[0])} ${f1(h[1])}`); };
  arm(P.aF, -3, 0); arm(P.aN, 4, 1);
  P.g.setAttribute('transform', `translate(${f1(p.x)} ${f1(p.y)}) scale(${f1((p.s || 1) * 100) / 100})`); }
// طاقم السفينة (5) — مواضع على السطح
const CREW = [-200, -110, -40, 90, 210].map((x, i) => ({ P: person('crew'), x, i }));
// على البرّ بعد النزول (5)
const LAND = [...Array(5)].map((_, i) => ({ P: person('landPeople'), i }));
CREW.forEach(c => c.P.g.setAttribute('fill', SC)); LAND.forEach(c => c.P.g.setAttribute('fill', SC));

function crewPose(c, t) { const i = c.i, s = STORM(t);
  const plead = sm(seg(t, 8.8 + i * .25, 9.8 + i * .25)), high = sm(seg(t, 15.7 + i * .2, 16.8 + i * .2));
  const p = { x: c.x, y: -110, s: 1.3, dir: i < 2 ? 1 : -1, wind: s, ph: i * 1.3 };
  p.kneel = plead * (i === 4 ? 1 : .85); p.up = Math.max(plead * .7, high); p.plead = plead * (1 - high * .5) * s;
  if (i === 2) { p.up = plead * .2 + high; p.chest = sm(seg(t, 11.4, 12.2)) * (1 - high); p.bow = sm(seg(t, 11.4, 12.2)) * (1 - high); }   // «وخُفية»: يدعو سرّاً
  p.look = high; p.dir = high > .5 ? 1 : p.dir;
  // يقفون مع الهدوء ويلتفتون نحو البرّ
  const calm = sm(seg(t, 25.5 + i * .2, 27 + i * .2)); p.kneel *= 1 - calm; p.up *= 1 - calm; p.dir = calm > .5 ? 1 : p.dir;
  pose(c.P, p, t);
  c.P.g.setAttribute('opacity', t < 29.6 + i * .15 ? 1 : 0); }
// على الشاطئ: ينزلون ويتفرّقون (ثم أنتم تشركون) ← يجتمعون فريقين متقابلين (شيعاً) ← واحد يرفع رأسه في الختام
const BEACH = t => SHOREX(t) + 690;
function landPose(c, t) { const i = c.i, t0 = 29.6 + i * .15;
  if (t < t0) { c.P.g.setAttribute('opacity', 0); return; }
  const by = HZ + 105, gx = BEACH(t) - 30;
  const spread = sm(seg(t, t0, t0 + 3.2)), target1 = [gx + 40 + [60, 140, 220, 300, 360][i], by + [8, -6, 14, 0, 10][i]];
  const groups = sm(seg(t, 46.4, 49.5)), target2 = i < 2 ? [gx + 70 + i * 34, by + 6 + i * 4] : [gx + 250 + (i - 2) * 36, by + 4 + (i - 2) * 5];
  const x = lerp(lerp(gx, target1[0], spread), target2[0], groups), y = lerp(lerp(by, target1[1], spread), target2[1], groups);
  const moving = (spread > 0 && spread < 1) || (groups > 0 && groups < 1);
  const p = { x, y, s: 1.05, dir: groups > .5 ? (i < 2 ? 1 : -1) : (i % 2 ? 1 : -1), walk: moving, ph: i * 1.7, look: -.6 * (1 - groups) };
  p.bow = .25 * (1 - groups);                                                        // لا ينظرون إلى السماء
  p.point = groups * sm(seg(t, 49.4, 50.2)) * (i === 1 || i === 2 ? 1 : .4) * (1 - sm(seg(t, 52.4, 53.4)));   // «بأس بعض»
  if (i === 4) { const hope = sm(seg(t, 55.5, 57.5)); p.look = lerp(p.look, 1.6, hope); p.up = hope * .55; p.dir = -1; p.bow = p.bow * (1 - hope); }   // «لعلهم يفقهون»
  p.y -= 2 * QUAKE(t) * Math.sin(t * 60 + i);
  pose(c.P, p, t); c.P.g.setAttribute('opacity', 1); }

function placeShip(t) { const L = LAY[2], x = SHIPX(t), y = H(x, t, L) + 10, sl = (H(x + 200, t, L) - H(x - 200, t, L)) / 400, rot = Math.atan(sl) / D2R * .9 + 2.5 * STORM(t) * Math.sin(t * 1.7);
  $('ship').setAttribute('transform', `translate(${f1(x)} ${f1(y)}) rotate(${f1(rot)})`);
  const w = .3 + .7 * STORM(t), bil = 60 * w + 14 * w * Math.sin(t * 6.3);
  SAILS.forEach(S => { const b = bil * (S.j ? 1 : .8) * (1 + .15 * Math.sin(t * 4 + S.mi)), x = S.x;
    S.el.setAttribute('d', `M${x - S.w0} ${S.y0} L${x + S.w0} ${S.y0} Q ${f1(x + S.w1 + b * .25)} ${f1((S.y0 + S.y1) / 2)} ${x + S.w1} ${S.y1} Q ${f1(x - b * .9)} ${f1(S.y1 + b * .35)} ${x - S.w1} ${S.y1} Q ${f1(x - S.w1 - b * .5)} ${f1((S.y0 + S.y1) / 2)} ${x - S.w0} ${S.y0} Z`); });
  $('ports').setAttribute('opacity', f1(.3 + .4 * (1 - STORM(t) * .5)));
  CREW.forEach(c => crewPose(c, t)); }

// ---------- البرّ: شاطئ ونخيل ----------
$('shore').innerHTML = `<path id="sand" d="M690 ${HZ + 140} C 760 ${HZ + 70} 860 ${HZ + 40} 1000 ${HZ + 20} L 1700 ${HZ - 10} L 1700 2100 L 640 2100 Z" fill="#14181f"/>
  <path d="M780 ${HZ + 40} C 880 ${HZ - 60} 1040 ${HZ - 80} 1300 ${HZ - 70} L 1300 ${HZ + 40} Z" fill="#0f1218"/>
  ${[[900, 0], [990, 1], [1180, 2]].map(([x, k]) => `<g transform="translate(${x} ${HZ + 20 - k * 10}) scale(${1 - k * .12})" fill="#0b0d12"><path d="M-4 0 Q 4 -90 14 -170 L 20 -170 Q 12 -90 6 0 Z"/>${[0, 1, 2, 3, 4, 5].map(j => `<path d="M17 -170 Q ${f1(17 + Math.cos(j * 1.05) * 50)} ${f1(-190 + Math.sin(j * 1.05) * 12 - 10)} ${f1(17 + Math.cos(j * 1.05) * 95)} ${f1(-160 + Math.abs(Math.sin(j * 1.05)) * 30)} Q ${f1(17 + Math.cos(j * 1.05) * 50)} ${f1(-176 + Math.sin(j * 1.05) * 10)} 17 -166 Z"/>`).join('')}</g>`).join('')}`;
function placeShore(t) { $('shore').setAttribute('transform', `translate(${f1(SHOREX(t))} 0)`); $('shore').setAttribute('opacity', f1(sm(seg(t, 22.9, 24.5))));
  $('sand').setAttribute('fill', hexL('#14181f', '#2a3a4a', MOON(t) * .7)); LAND.forEach(c => landPose(c, t)); }

// ---------- المطر والرذاذ والبرق ----------
const RAIN = [...Array(220)].map((_, i) => mk('line', { stroke: '#a9bccc', 'stroke-width': f1(1 + rnd(i, 21)), opacity: 0 }, 'rain'));
function placeRain(t) { const r = STORM(t) * (1 - sm(seg(t, 23.5, 26)));
  RAIN.forEach((e, i) => { const per = .55 + rnd(i, 22) * .35, p = ((t / per) + rnd(i, 23)) % 1, x = rnd(i, 24) * 1300 - 60 - p * 260, y = -100 + p * 2100;
    e.setAttribute('x1', f1(x)); e.setAttribute('y1', f1(y)); e.setAttribute('x2', f1(x - 22)); e.setAttribute('y2', f1(y + 70)); e.setAttribute('opacity', f1(r * .35)); }); }
const BOLT = STRIKES.map((s, i) => { let x = 200 + rnd(i, 41) * 700, y = 60, d = `M${f1(x)} ${y}`;
  while (y < (i >= 5 ? 980 : 700 + rnd(i, 42) * 300)) { x += (rnd(i * 31 + y, 43) - .5) * 90; y += 40 + rnd(i * 17 + y, 44) * 50; d += ` L${f1(x)} ${f1(y)}`; }
  return [mk('path', { d, stroke: '#f2f6ff', 'stroke-width': 4, fill: 'none', filter: 'url(#glow)', opacity: 0 }, 'bolts'), s]; });

// ---------- النص: خرطوشة لكل مقطع + علامة الآية ----------
const cart = (cy, h, w = 760) => { const L = 540 - w / 2, R = 540 + w / 2, T = cy - h / 2, B = cy + h / 2, p = 46;
  return `M${L - p} ${cy} C ${L - p * .6} ${T + h * .1} ${L - 10} ${T} ${L + 18} ${T} L ${R - 18} ${T} C ${R + 10} ${T} ${R + p * .6} ${T + h * .1} ${R + p} ${cy} C ${R + p * .6} ${B - h * .1} ${R + 10} ${B} ${R - 18} ${B} L ${L + 18} ${B} C ${L - 10} ${B} ${L - p * .6} ${B - h * .1} ${L - p} ${cy} Z`; };
const diamond = (x, y, r) => `M${x - r} ${y}L${x} ${y - r}L${x + r} ${y}L${x} ${y + r}Z`;
const CART = PH_N.map((n, i) => { const cy = 470, h = n === 2 ? 196 : 120, g = mk('g', { opacity: 0 }, 'orn');
  const a = mk('path', { d: cart(cy, h), 'stroke-width': 2.4, pathLength: 1, 'stroke-dasharray': '1 1' }, g), b = mk('path', { d: cart(cy, h - 20, 740), 'stroke-width': 1.1, pathLength: 1, 'stroke-dasharray': '1 1', opacity: .7 }, g);
  const dm = mk('path', { d: diamond(540 - 380 - 62, cy, 9) + diamond(540 + 380 + 62, cy, 9), fill: '#e9cf8e', stroke: 'none', opacity: 0 }, g); return [g, a, b, dm]; });
const AY = AYAH.map(([pi, end, num]) => { const g = mk('g', { opacity: 0, transform: `translate(540 ${PH_N[pi] === 2 ? 600 : 562})` }, 'orn');
  mk('path', { d: diamond(0, 0, 24) + `M-17 -17L17 17M17 -17L-17 17`, 'stroke-width': 1.6, opacity: .9 }, g); mk('circle', { r: 17, 'stroke-width': 1.8, fill: '#0c1424', 'fill-opacity': .4 }, g);
  mk('text', { class: 'num', y: 7 }, g).textContent = num; return [g, pi, end]; });
const drawOn = (e, p) => e.setAttribute('stroke-dashoffset', (1 - clamp(p)).toFixed(3));
function placeText(t) {
  PH.forEach(([a, b], i) => { const o = sm(seg(t, a, a + .5)) * (1 - sm(seg(t, b - .55, b))); $('p' + i).setAttribute('opacity', f1(o));
    const [g, c1, c2, dm] = CART[i]; g.setAttribute('opacity', f1(o)); drawOn(c1, eoutB(seg(t, a, a + 1)) * .999); drawOn(c2, sm(seg(t, a + .2, a + 1.2))); dm.setAttribute('opacity', f1(sm(seg(t, a + .8, a + 1.2)))); });
  AY.forEach(([g, pi, end]) => { const st = PH[pi][0] + 1.2; g.setAttribute('opacity', f1(sm(seg(t, st, st + .5)) * (1 - sm(seg(t, end - .55, end))))); g.setAttribute('transform', `translate(540 ${PH_N[pi] === 2 ? 600 : 562}) rotate(${f1(lerp(-45, 0, eoutB(seg(t, st, st + 1.2))))})`); });
}

function seek(T) {
  const t = clamp(T, 0, DUR), fl = clamp(FLASH(t)), s = STORM(t);
  const sh = 4 * s * (.5 + .5 * Math.sin(t * 1.3)) + 22 * QUAKE(t) + 8 * fl;
  $('cam').setAttribute('transform', `translate(${f1(sh * Math.sin(t * 41))} ${f1(sh * .6 * Math.sin(t * 33 + 1))})`);
  const [a, b, c] = skyAt(t); $('sk0').setAttribute('stop-color', a); $('sk1').setAttribute('stop-color', b); $('sk2').setAttribute('stop-color', c);
  STAR.forEach((e, i) => e.setAttribute('opacity', f1(clamp(STARS(t)) * (.4 + .5 * rnd(i, 9)) * (.75 + .25 * wave(t, 1.5 + rnd(i, 3) * 2, rnd(i, 4))))));
  const m = MOON(t); $('moon').setAttribute('opacity', f1(m + .15 * sm(seg(t, 53, 57)))); $('moonHalo').setAttribute('opacity', f1(m * .8));
  const w = WARN(t), cdark = Math.max(s, w), part = (1 - s) * (1 - w);
  CLOUD.forEach(C => { const x = ((C.x0 + t * C.sp * (.6 + .8 * s)) % 1900) - 300, nearMoon = Math.hypot(x - 830, C.y - 215) < 420;
    C.el.setAttribute('cx', f1(x)); C.el.setAttribute('cy', f1(C.y + 40 * w * (C.y < 500 ? 1 : 0)));
    C.el.setAttribute('fill', hexL(hexL('#1a2030', '#3a4a62', m), '#c8d4ff', fl * .6));
    C.el.setAttribute('opacity', f1(clamp(lerp(.25, .95, cdark) * (nearMoon ? 1 - .85 * part : 1 - .4 * part) + .3 * sm(seg(t, 33.5, 39)) * (C.y < 520 ? 1 : 0) * (1 - sm(seg(t, 52.3, 55))) - .5 * sm(seg(t, 53, 57))))); });
  BOLT.forEach(([e, s0], i) => e.setAttribute('opacity', f1(clamp(bump(t, s0, .07) * 1.2 + .7 * bump(t, s0 + .16, .06)))));
  $('flash').setAttribute('opacity', f1(fl * .55));
  placeSea(t); placeShip(t); placeShore(t); placeRain(t); placeText(t);
  return true; }
window.seek = seek; window.DURATION = DUR; window.engineReady = Promise.resolve(true); seek(0);
