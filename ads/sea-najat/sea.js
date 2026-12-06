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
  $('glint').setAttribute('opacity', f1(m * .55 * (1 - sm(seg(t, 29.2, 29.9))))); }

// ---------- السفينة ----------
const SC = '#0c0a0e';
// سفينة شراعية كبيرة: هيكل بطابقين ونوافذ، قلعة مؤخرة، صاري مقدّمة مائل، ثلاثة صوارٍ بأشرعة مربعة تنتفخ مع الريح
const MASTS = [[-150, -470, 1], [20, -560, 1.15], [180, -440, .95]];
$('ship').innerHTML = `<g id="shipB" fill="${SC}">
  ${MASTS.map(([x, top]) => `<rect x="${x - 6}" y="${top}" width="12" height="${-top - 60}"/><path d="M${x - 70} ${top + 40}H${x + 70}M${x - 85} ${top + 190}H${x + 85}M${x - 95} ${top + 330}H${x + 95}" stroke="${SC}" stroke-width="7" fill="none"/>`).join('')}
  <g id="sails" fill="#211c24"></g><g id="seams" fill="none" stroke="#3a3240" stroke-width="2" opacity=".7"></g>
  ${MASTS.map(([x, top]) => `<path class="pen" fill="${SC}"/>`).join('')}
  <path d="M-320 -60 L -360 -560 M 20 -560 L -320 -70 M 20 -560 L 330 -80 M 180 -440 L 420 -150 M-150 -470 L 180 -440" stroke="${SC}" stroke-width="2.4" fill="none" opacity=".85"/>
  <path d="M 300 -110 L 460 -190 L 466 -182 L 316 -96 Z"/>
  <path d="M-340 -150 L -250 -150 L -250 -110 L 300 -110 Q 350 -112 380 -150 L 395 -146 Q 372 -40 300 40 Q 200 70 -230 62 Q -300 50 -322 -20 Z"/>
  <path d="M-350 -200 L -240 -200 L -240 -150 L -345 -150 Z"/>
  <g fill="#e8b860" opacity=".55" id="ports">${[...Array(10)].map((_, i) => `<rect x="${-250 + i * 52}" y="-62" width="16" height="13" rx="2"/>`).join('')}<rect x="-320" y="-185" width="14" height="18" rx="2"/><rect x="-290" y="-185" width="14" height="18" rx="2"/></g>
  <path d="M-330 -100 L 360 -100" stroke="#2c2630" stroke-width="3" fill="none"/>
  <path d="M-310 -28 Q 30 -6 370 -40" stroke="#2c2630" stroke-width="3" fill="none"/>
  <g id="crew"></g></g>`;
const SAILS = MASTS.flatMap(([x, top, k], mi) => [[top + 40, top + 180, 70, 82], [top + 190, top + 322, 85, 95]].map(([y0, y1, w0, w1], j) => ({ el: mk('path', {}, 'sails'), sm1: mk('path', {}, 'seams'), sm2: mk('path', {}, 'seams'), x, y0, y1, w0, w1, mi, j })));
const PENS = [...document.querySelectorAll('#ship .pen')];
// شراع حيّ: انتفاخ يتنفّس مع الهبّات + ارتخاء خاطف ثم امتلاء بارتداد + تموّج يسري في الحافة السفلى والجانبين
function sailAt(S, t, w) { const ph = S.mi * 1.7 + S.j * .9, x = S.x;
  const gust = 1 + .28 * Math.sin(t * 1.9 + ph) + .14 * Math.sin(t * 4.7 + ph * 2);
  const luff = Math.pow(Math.max(0, Math.sin(t * 1.05 + ph)), 8);                  // ارتخاء لحظي
  const b = (14 + 62 * w) * gust * (1 - .55 * luff) * (S.j ? 1 : .85);
  const fl = (2 + 7 * w) * (1 + 1.5 * luff), P = [];
  for (let k = 0; k <= 6; k++) { const u = k / 6; P.push([lerp(x + S.w0, x + S.w1, u) + b * .42 * Math.sin(Math.PI * u) + fl * u * Math.sin(u * 9 - t * 13 + ph), lerp(S.y0, S.y1, u)]); }
  for (let k = 1; k <= 8; k++) { const v = k / 8; P.push([lerp(x + S.w1, x - S.w1, v) + b * .3 * Math.sin(Math.PI * v), S.y1 + b * .32 * Math.sin(Math.PI * v) + fl * Math.sin(v * 12 + t * 11 + ph) * Math.sin(Math.PI * v)]); }
  for (let k = 1; k <= 5; k++) { const u = 1 - k / 6; P.push([lerp(x - S.w0, x - S.w1, u) + b * .15 * Math.sin(Math.PI * u) + fl * .6 * u * Math.sin(u * 9 - t * 12 + ph + 1), lerp(S.y0, S.y1, u)]); }
  S.el.setAttribute('d', `M${x - S.w0} ${S.y0} L${x + S.w0} ${S.y0} ` + P.map(p => `L${f1(p[0])} ${f1(p[1])}`).join(' ') + ' Z');
  [[S.sm1, -.33], [S.sm2, .33]].forEach(([e, o]) => { const sx = x + o * S.w0;
    e.setAttribute('d', `M${f1(sx)} ${S.y0 + 4} Q ${f1(sx + b * .45 + o * 10)} ${f1((S.y0 + S.y1) / 2)} ${f1(x + o * S.w1 + b * .3)} ${f1(S.y1 + b * .3 - 6)}`); }); }
function penAt(e, i, t, w) { const [x, top] = MASTS[i], L = 70 + 30 * w, A = 4 + 9 * w; let d = `M${x} ${top}`, back = '';
  for (let k = 1; k <= 8; k++) { const u = k / 8, y = top + 4 * u + A * u * Math.sin(u * 7 - t * 15 - i), xx = x + L * u; d += ` L${f1(xx)} ${f1(y)}`; back = ` L${f1(xx)} ${f1(y + 14 * (1 - u) + 1)}` + back; }
  e.setAttribute('d', d + back + ` L${x} ${top + 15} Z`); }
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
CREW.forEach(c => c.P.g.setAttribute('fill', SC));

function crewPose(c, t) { const i = c.i, s = STORM(t);
  const plead = sm(seg(t, 8.8 + i * .25, 9.8 + i * .25)), high = sm(seg(t, 15.7 + i * .2, 16.8 + i * .2));
  const p = { x: c.x, y: -110, s: 1.3, dir: i < 2 ? 1 : -1, wind: s, ph: i * 1.3 };
  p.kneel = plead * (i === 4 ? 1 : .85); p.up = Math.max(plead * .7, high); p.plead = plead * (1 - high * .5) * s;
  if (i === 2) { p.up = plead * .2 + high; p.chest = sm(seg(t, 11.4, 12.2)) * (1 - high); p.bow = sm(seg(t, 11.4, 12.2)) * (1 - high); }   // «وخُفية»: يدعو سرّاً
  p.look = high; p.dir = high > .5 ? 1 : p.dir;
  // يقفون مع الهدوء ويلتفتون نحو البرّ
  const calm = sm(seg(t, 25.5 + i * .2, 27 + i * .2)); p.kneel *= 1 - calm; p.up *= 1 - calm; p.dir = calm > .5 ? 1 : p.dir;
  pose(c.P, p, t);
  }
function placeShip(t) { const L = LAY[2], x = SHIPX(t), y = H(x, t, L) + 10, sl = (H(x + 200, t, L) - H(x - 200, t, L)) / 400, rot = Math.atan(sl) / D2R * .9 + 2.5 * STORM(t) * Math.sin(t * 1.7);
  $('ship').setAttribute('transform', `translate(${f1(x)} ${f1(y)}) rotate(${f1(rot)})`);
  const w = .3 + .7 * STORM(t) + .3 * WARN(t);
  SAILS.forEach(S => sailAt(S, t, w)); PENS.forEach((e, i) => penAt(e, i, t, w));
  $('ports').setAttribute('opacity', f1(.3 + .4 * (1 - STORM(t) * .5)));
  CREW.forEach(c => crewPose(c, t)); }

// ---------- البرّ: شاطئ ونخيل ----------
$('shore').innerHTML = `<path id="sand" d="M690 ${HZ + 140} C 760 ${HZ + 70} 860 ${HZ + 40} 1000 ${HZ + 20} L 1700 ${HZ - 10} L 1700 2100 L 640 2100 Z" fill="#14181f"/>
  <path d="M780 ${HZ + 40} C 880 ${HZ - 60} 1040 ${HZ - 80} 1300 ${HZ - 70} L 1300 ${HZ + 40} Z" fill="#0f1218"/>
  ${[[900, 0], [990, 1], [1180, 2]].map(([x, k]) => `<g transform="translate(${x} ${HZ + 20 - k * 10}) scale(${1 - k * .12})" fill="#0b0d12"><path d="M-4 0 Q 4 -90 14 -170 L 20 -170 Q 12 -90 6 0 Z"/>${[0, 1, 2, 3, 4, 5].map(j => `<path d="M17 -170 Q ${f1(17 + Math.cos(j * 1.05) * 50)} ${f1(-190 + Math.sin(j * 1.05) * 12 - 10)} ${f1(17 + Math.cos(j * 1.05) * 95)} ${f1(-160 + Math.abs(Math.sin(j * 1.05)) * 30)} Q ${f1(17 + Math.cos(j * 1.05) * 50)} ${f1(-176 + Math.sin(j * 1.05) * 10)} 17 -166 Z"/>`).join('')}</g>`).join('')}`;
function placeShore(t) { $('shore').setAttribute('transform', `translate(${f1(SHOREX(t))} 0)`); $('shore').setAttribute('opacity', f1(sm(seg(t, 22.9, 24.5))));
  $('sand').setAttribute('fill', hexL('#14181f', '#2a3a4a', MOON(t) * .7)); }


// ================= اللقطة المكمّلة: على البرّ (من 29.4) =================
// «ثم أنتم تشركون»: ينزلون ويسجدون لصنم حجري ← «من فوقكم»: صاعقة تشقّ الصنم ← «من تحت أرجلكم»: زلزلة تشقّ الأرض ويسقط الصنم
// ← «يلبسكم شيعاً… بأس بعض»: ينقسمون فريقين على جانبي الشقّ ويتدافعون ← «لعلهم يفقهون»: واحد يلتفت عن الجميع ويرفع يديه للسماء
const LANDX = t => sm(seg(t, 29.25, 29.8));
const GY = 1560, IX = 790, IY = 1500;
$('landScene').innerHTML = `<rect id="lSea" x="-200" y="${HZ}" width="1480" height="260" fill="#0e2030"/>
  <path id="lWaves" fill="none" stroke="#9fc0d6" stroke-width="2" opacity=".25"/>
  <use href="#shipB" id="farShip"/>
  <path d="M-200 ${HZ + 4} C 0 ${HZ - 40} 160 ${HZ - 30} 300 ${HZ + 2} Z" fill="#0c1018"/>
  <path id="lSand" d="M-200 1270 C 100 1230 420 1250 640 1238 C 820 1228 1000 1250 1280 1236 L 1280 2200 L -200 2200 Z"/>
  ${[[930, 1252, 1], [1030, 1262, .85], [140, 1268, .7]].map(([x, y, k]) => `<g transform="translate(${x} ${y}) scale(${k})" fill="#090b10"><path d="M-4 0 Q 4 -90 14 -170 L 20 -170 Q 12 -90 6 0 Z"/>${[0, 1, 2, 3, 4, 5].map(j => `<path d="M17 -170 Q ${f1(17 + Math.cos(j * 1.05) * 50)} ${f1(-200 + Math.sin(j * 1.05) * 12)} ${f1(17 + Math.cos(j * 1.05) * 95)} ${f1(-160 + Math.abs(Math.sin(j * 1.05)) * 30)} Q ${f1(17 + Math.cos(j * 1.05) * 50)} ${f1(-176 + Math.sin(j * 1.05) * 10)} 17 -166 Z"/>`).join('')}</g>`).join('')}
  <path d="M${IX - 90} ${IY + 6} Q ${IX - 70} ${IY - 46} ${IX} ${IY - 42} Q ${IX + 80} ${IY - 46} ${IX + 100} ${IY + 6} Z" fill="#14161c"/>
  <g id="idol"><path fill="#3b3631" d="M-34 0 L34 0 L30 -34 L-30 -34 Z M-22 -34 L-30 -150 Q -30 -166 -12 -168 L 12 -168 Q 30 -166 30 -150 L 22 -34 Z"/><circle cx="0" cy="-192" r="24" fill="#3b3631"/>
    <path id="idolCrack" d="M2 -216 L-6 -184 L8 -150 L-8 -112 L6 -70 L-4 -36" fill="none" stroke="#fff1c8" stroke-width="4" stroke-linejoin="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1"/></g>
  <path id="crack" d="M600 2000 L586 1900 L612 1820 L580 1740 L606 1660 L584 1590 L598 1520 L590 1470" fill="none" stroke="#040507" stroke-width="16" stroke-linejoin="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1"/>
  <path id="iBolt" d="M640 -40 L700 160 L660 340 L740 560 L700 760 L780 960 L760 1120 L${IX} ${IY - 200}" stroke="#f4f7ff" stroke-width="6" fill="none" filter="url(#glow)" opacity="0"/>
  <g id="sparks"></g>
  <g id="lPeople"></g>`;
const SPK = [...Array(14)].map((_, i) => mk('circle', { r: f1(2 + rnd(i, 61) * 3), fill: '#ffe6a8' }, 'sparks'));
const LP = [...Array(5)].map((_, i) => { const P = person('lPeople'); P.g.setAttribute('fill', SC); return { P, i }; });
const LWAVES = $('lWaves');
//               موضع السجود أمام الصنم          الفريقان على جانبي الشقّ
const BOWP = [[400, 1605], [490, 1590], [580, 1608], [665, 1592], [530, 1680]];
const GRPP = [[400, 1640], [470, 1610], [690, 1620], [760, 1655], [835, 1630]];
function idolAt(t) { const fall = eoutB(seg(t, 45.05, 46.0)), a = 84 * fall + 3 * QUAKE(t) * Math.sin(t * 50);
  $('idol').setAttribute('transform', `translate(${IX} ${IY}) rotate(${f1(a)} 34 0)`);
  const cr = $('idolCrack'); cr.setAttribute('stroke-dashoffset', f1(1 - sm(seg(t, 39.92, 40.15))));
  cr.setAttribute('stroke', hexL('#fff1c8', '#0c0c10', sm(seg(t, 40.3, 41.5)))); cr.setAttribute('filter', t < 41 ? 'url(#glow)' : '');
  $('iBolt').setAttribute('opacity', f1(clamp(bump(t, 39.9, .07) * 1.3 + .7 * bump(t, 40.06, .06))));
  SPK.forEach((e, i) => { const p = seg(t, 39.92, 41.2), a = -Math.PI * rnd(i, 62), v = 120 + rnd(i, 63) * 220;
    e.setAttribute('cx', f1(IX + Math.cos(a) * v * p)); e.setAttribute('cy', f1(IY - 200 + Math.sin(a) * v * p + 260 * p * p)); e.setAttribute('opacity', f1(p > 0 && p < 1 ? 1 - p : 0)); });
  $('crack').setAttribute('stroke-dashoffset', f1(1 - sm(seg(t, 44.9, 45.6)))); }
function lpose(c, t) { const i = c.i, d0 = i * .18;
  const enter = sm(seg(t, 29.5 + d0, 31.6 + d0)), bowDown = sm(seg(t, 31.3 + d0, 32.2 + d0));
  const nerv = sm(seg(t, 37.4 + d0 * .5, 38.4)), recoil = sm(seg(t, 39.92, 40.4)), settle = sm(seg(t, 41.5, 43));
  const quake = QUAKE(t), groups = sm(seg(t, 46.4 + d0 * .4, 48.6 + d0 * .4)), fight = sm(seg(t, 48.4, 49.2)) * (1 - sm(seg(t, 52.2, 53.6)));
  let x = lerp(-80 - i * 70, BOWP[i][0], enter), y = lerp(1700, BOWP[i][1], enter);
  x -= 70 * recoil * (1 - groups);
  x = lerp(x, GRPP[i][0], groups); y = lerp(y, GRPP[i][1], groups);
  const left = i < 2, face = groups > .5 ? (left ? 1 : -1) : 1;
  x += face * 10 * fight * Math.sin(t * 4.2 + i * 1.3);                                   // تدافع للأمام والخلف
  const p = { x, y: y - 6 * quake * Math.abs(Math.sin(t * 40 + i)), s: 2.4, dir: face, ph: i * 1.7,
    walk: (enter > 0 && enter < 1) || (groups > .02 && groups < .98) };
  p.kneel = bowDown * (1 - recoil) + .55 * quake; p.bow = bowDown * (1 - recoil) * (1 - .5 * nerv) + .2 * (1 - enter) * (enter > 0 ? 1 : 0);
  p.look = -.8 * bowDown * (1 - nerv) + 1.2 * nerv * (1 - recoil) - .6 * recoil * (1 - settle);
  p.up = .65 * recoil * (1 - settle);                                                      // يحمون رؤوسهم من الصاعقة
  p.point = fight * (i === 1 || i === 2 ? 1 : .6); p.plead = fight * .9;
  if (i === 4) { const turn = sm(seg(t, 54.6, 55.4)), pray = sm(seg(t, 55.4, 56.6));       // «لعلّهم يفقهون»
    p.x -= 40 * turn; p.y += 90 * turn; p.walk = p.walk || (turn > .02 && turn < .98); p.dir = turn > .5 ? 1 : p.dir;
    p.look = lerp(p.look, 1.8, pray); p.up = Math.max(p.up, pray); p.point *= 1 - turn; p.plead *= 1 - turn; }
  if (i === 3) { const q = sm(seg(t, 57, 58.2)); p.look = lerp(p.look, 1.2, q); p.dir = q > .5 ? 1 : p.dir; }   // يلتفت إليه آخر
  pose(c.P, p, t); c.P.g.setAttribute('opacity', enter > 0 ? 1 : 0); }
function placeLand(t) { const L = LANDX(t); $('landScene').setAttribute('opacity', f1(L));
  ['seaB', 'shore', 'ship', 'seaM', 'seaF'].forEach(id => $(id).setAttribute('opacity', f1(1 - L)));
  if (L <= 0) return;
  const m = MOON(t), fl = clamp(FLASH(t) + bump(t, 39.9, .07));
  $('lSand').setAttribute('fill', hexL(hexL('#1c2430', '#3a4c5e', m * .8 + .3 * sm(seg(t, 53, 57))), '#8a96b4', fl * .5));
  $('lSea').setAttribute('fill', hexL('#0b1824', '#1c3a52', m));
  let d = ''; for (let r = 0; r < 4; r++) { const y0 = HZ + 30 + r * 55; d += `M-40 ${y0}`; for (let x = 0; x <= 1120; x += 40) d += ` L${x} ${f1(y0 + (3 + r) * Math.sin(x * .02 - t * (1.2 + r * .3) + r))}`; }
  LWAVES.setAttribute('d', d);
  $('farShip').setAttribute('transform', `translate(190 ${f1(HZ + 150 + 3 * Math.sin(t * 1.1))}) rotate(${f1(1.5 * Math.sin(t * .9))}) scale(.3)`);
  idolAt(t); LP.forEach(c => lpose(c, t)); }

// ---------- المطر والرذاذ والبرق ----------
const RAIN = [...Array(220)].map((_, i) => mk('line', { stroke: '#a9bccc', 'stroke-width': f1(1 + rnd(i, 21)), opacity: 0 }, 'rain'));
function placeRain(t) { const r = STORM(t) * (1 - sm(seg(t, 23.5, 26)));
  RAIN.forEach((e, i) => { const per = .55 + rnd(i, 22) * .35, p = ((t / per) + rnd(i, 23)) % 1, x = rnd(i, 24) * 1300 - 300 + p * 260, y = -100 + p * 2100;
    e.setAttribute('x1', f1(x)); e.setAttribute('y1', f1(y)); e.setAttribute('x2', f1(x + 22)); e.setAttribute('y2', f1(y + 70)); e.setAttribute('opacity', f1(r * .35)); }); }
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
  placeSea(t); placeShip(t); placeShore(t); placeLand(t); placeRain(t); placeText(t);
  return true; }
window.seek = seek; window.DURATION = DUR; window.engineReady = Promise.resolve(true); seek(0);
