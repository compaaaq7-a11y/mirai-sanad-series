// «الصقر والأرنب» — حلقة سند وميراي (28 ث، 9:16، لقطة واحدة واسعة، بلا كلام ولا كتابة).
// أول حلقة بمهارتي ai-video-director + cinematic-director: الفرضية، المراسي الخمس، قانون التفاصيل الثلاث،
// وقفة قبل الذروة، الصورة الأخيرة تطابق الأولى. الحركة: تحضير ← فعل ← استقرار (ديزني + rossark).
const $ = id => document.getElementById(id), NS = 'http://www.w3.org/2000/svg';
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sm = p => { p = clamp(p); return p * p * (3 - 2 * p); };
const lerp = (a, b, p) => a + (b - a) * p, seg = (t, a, b) => clamp((t - a) / (b - a)), TAU = Math.PI * 2, D2R = Math.PI / 180;
const eout = p => 1 - Math.pow(1 - clamp(p), 3), ein = p => Math.pow(clamp(p), 3), wave = (t, per, ph = 0) => Math.sin((t / per + ph) * TAU);
const seeded = (i, k = 0) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
const mk = (tag, attrs, parent, html) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (html) e.innerHTML = html; (typeof parent === 'string' ? $(parent) : parent).appendChild(e); return e; };
const hexL = (a, b, k) => { const pa = parseInt(a.slice(1), 16), pb = parseInt(b.slice(1), 16); const c = s => Math.round(lerp((pa >> s) & 255, (pb >> s) & 255, k)); return '#' + ((1 << 24) + (c(16) << 16) + (c(8) << 8) + c(0)).toString(16).slice(1); };
const f1 = v => v.toFixed(1);
const DUR = 28.0, INK = '#2b1d14';
// لحظات القصة (ث)
const T = { launch: .32, circ: 2.2, rabbit: 7.6, notice: 8.3, dive: 11.0, grab: 11.3, flare: 13.0, strike: 13.6, impact: 14.3,
  peek: 15.5, out: 16.3, call: 17.3, fly: 17.9, land: 20.2, dots: 21.8, heart: 23.2, fade: 26.2, raise: 24.6 };
const NIGHT = t => sm(seg(t, 15.5, 21.5));

// ---------- السماء ----------
const SKY = [[0, '#6a5a9c', '#e9897a', '#ffc477'], [10, '#4b3f85', '#d9687a', '#ff9a5a'], [16, '#2e2a66', '#8a4f8a', '#e0786a'], [21.5, '#141836', '#262a5c', '#3e3a6e'], [DUR, '#121530', '#232756', '#3a366a']];
function skyAt(t) { let i = 0; while (i < SKY.length - 2 && SKY[i + 1][0] <= t) i++; const a = SKY[i], b = SKY[i + 1], k = sm(seg(t, a[0], b[0])); return [1, 2, 3].map(j => hexL(a[j], b[j], k)); }
const STARS = [...Array(80)].map((_, i) => { const x = seeded(i) * 1500 - 210, y = -560 + seeded(i, 1) * 1600, r = 2 + seeded(i, 2) * 3.5;
  return [mk('path', { d: `M0 ${-r * 2} L${r * .5} ${-r * .5} L${r * 2} 0 L${r * .5} ${r * .5} L0 ${r * 2} L${-r * .5} ${r * .5} L${-r * 2} 0 L${-r * .5} ${-r * .5}Z`, fill: '#fff6d8', transform: `translate(${f1(x)} ${f1(y)})`, opacity: 0 }, 'stars'), i]; });

// الشمس (ورق مقصوص بأشعة) ثم القمر في نفس المكان — الصورة الأخيرة تطابق الأولى
const SUN0 = [540, 760], SUN1 = [610, 1400];
$('sunL').innerHTML = `<circle id="sunGl" r="420" fill="url(#sunGlow)"/><g id="sunRays">${[...Array(14)].map((_, i) => `<path transform="rotate(${i * 360 / 14})" d="M-20 -200 L20 -200 L0 -262 Z" fill="#ffd27a" opacity=".85"/>`).join('')}</g>
  <g filter="url(#fxLayer)"><circle r="168" fill="#ffcf6a"/><path d="M0 -168 A168 168 0 0 1 0 168 Z" fill="#ff9a4a" opacity=".45"/><circle r="168" fill="url(#dotsP)"/></g>
  <circle r="168" fill="none" stroke="${INK}" stroke-width="5" opacity=".45"/>`;
$('moonL').innerHTML = `<circle r="360" fill="url(#moonGlow)"/><g filter="url(#fxLayer)"><circle r="130" fill="#f3efe0"/><path d="M0 -130 A130 130 0 0 1 0 130 A100 130 0 0 0 0 -130Z" fill="#cfc8e8" opacity=".55"/>
  <circle cx="-40" cy="-30" r="20" fill="#ddd6c4"/><circle cx="30" cy="40" r="14" fill="#ddd6c4"/><circle cx="-10" cy="62" r="9" fill="#ddd6c4"/></g><circle r="130" fill="none" stroke="${INK}" stroke-width="5" opacity=".4"/>`;

// ---------- الكثبان (طبقات ورق بوجه مضيء ووجه مظلّل) ----------
function dunePath(base, amp, n, seed, w0 = -420, w1 = 1500) { const r = (i, k) => seeded(i + seed * 13, k); let d = `M${w0} ${base}`;
  const step = (w1 - w0) / n; for (let i = 0; i < n; i++) { const x0 = w0 + i * step, x1 = x0 + step, cx = x0 + step * (.35 + r(i, 1) * .3), h = amp * (.5 + r(i, 2) * .6);
    d += ` Q ${f1(cx)} ${f1(base - h * 1.6)} ${f1(x1)} ${f1(base + (r(i, 3) - .5) * amp * .3)}`; } return d; }
const LAYERS = [
  { g: 'duneFar', d: dunePath(1300, 70, 4, 1) + ' V2600 H-420Z', par: .12, day: ['#e9a088', '#d9846e'], night: ['#3e3d78', '#33326a'] },
  { g: 'duneFar', d: dunePath(1420, 90, 3, 5) + ' V2600 H-420Z', par: .25, day: ['#eab07a', '#d79260'], night: ['#36356e', '#2b2a5e'] },
  { g: 'duneCrest', d: 'M-420 1760 C -100 1700 120 1704 260 1712 C 420 1722 600 1730 800 1712 C 980 1696 1200 1716 1500 1750 V2600 H-420Z', par: 0, day: ['#f2c27a', '#dca05a'], night: ['#545090', '#403c7a'], crest: 1 },
  { g: 'duneFront', d: 'M-420 2010 C -100 1930 300 1930 600 1975 C 900 2020 1200 1950 1500 1985 V2700 H-420Z', par: -.18, day: ['#c98a4c', '#a96d3a'], night: ['#2e2b5c', '#24214c'] }];
LAYERS.forEach((L, i) => { const g = mk('g', {}, L.g); L.el = g;
  g.innerHTML = `<g filter="url(#fxLayer)"><path class="lit" d="${L.d}"/><path class="sh" d="${L.d}" transform="translate(${i % 2 ? 160 : -140} 26) scale(1 1.02)" opacity=".55"/><path d="${L.d}" fill="url(#dotsP)"/></g><path d="${L.d}" fill="none" stroke="${INK}" stroke-width="4.5" opacity=".5"/>` +
    [...Array(7)].map((_, k) => { const y = (L.crest ? 1760 : (i === 3 ? 2040 : 1460 + i * 60)) + k * 34, x0 = -300 + seeded(k, i) * 500; return `<path d="M${f1(x0)} ${y} q 140 -16 300 0 t 300 0 t 300 0" fill="none" stroke="${INK}" stroke-width="3" opacity=".16"/>`; }).join('');
  if (L.crest) g.innerHTML += `<g id="burrow"><ellipse cx="1050" cy="1806" rx="96" ry="30" fill="#c58a4a" stroke="${INK}" stroke-width="5"/><ellipse cx="1050" cy="1800" rx="62" ry="18" fill="#3a2414"/></g>`; });

// ---------- الشخصيات (القطعة الرسمية v2) ----------
['S', 'M'].forEach(w => $(w).setAttribute('filter', 'url(#fxSticker)'));
const CX = { S: 370, M: 720 }, FOOT = 1712, BASE = { S: -120, M: 80 };
const SHO = { S: { L: [282, 1205], R: [462, 1205] }, M: { L: [642, 1212], R: [798, 1212] } }, NECK = { S: [370, 1150], M: [720, 1150] };
const HAND = { S: { L: [258, 1400], R: [488, 1400] }, M: { L: [614, 1385], R: [826, 1385] } };
// قفاز الصقّار الجلدي على يد سند اليسرى (يتبع الذراع)
mk('g', {}, 'SaL', `<path d="M236 1352 L282 1350 L290 1388 Q 270 1440 240 1430 Q 222 1400 236 1352Z" fill="#8a5a32" stroke="${INK}" stroke-width="6"/><path d="M238 1366 L284 1364" stroke="#c99a5e" stroke-width="5"/>`);
function mouth(who, open) {
  const [x0, x1, y] = who === 'S' ? [318, 424, 995] : [676, 764, 1002], cx = (x0 + x1) / 2, w = (x1 - x0) / 2, lo = y + 28 + open * 50;
  $(who + 'M').setAttribute('d', `M${x0} ${y} Q ${cx} ${lo + 10} ${x1} ${y} Q ${cx} ${y + 14 - open * 6} ${x0} ${y} Z`);
  $(who + 'T').setAttribute('d', open > .2 ? `M${cx - w * .5} ${lo - 8} Q ${cx} ${lo - 22 - open * 8} ${cx + w * .5} ${lo - 8} Q ${cx} ${lo + 2} ${cx - w * .5} ${lo - 8} Z` : '');
}
function oMouth(who, k) {   // فم «أوه» دائري للدهشة (ليس كلاماً)
  if (k < .05) return false; const [cx, y] = who === 'S' ? [371, 1012] : [720, 1018], r = 14 + 12 * k;
  $(who + 'M').setAttribute('d', `M${cx - r * .8} ${y} A ${r * .8} ${r} 0 1 0 ${cx + r * .8} ${y} A ${r * .8} ${r} 0 1 0 ${cx - r * .8} ${y}Z`); $(who + 'T').setAttribute('d', ''); return true;
}
function blinkK(t, seed, closed = 0) {
  if (closed > 0) return lerp(1, .08, closed);
  const per = 3.2 + seeded(seed) * .9, ph = ((t + seeded(seed, 2) * per) % per);
  if (ph < .11) return 1 - .92 * sm(ph / .11); if (ph < .15) return .08; if (ph < .34) return .08 + .92 * eout((ph - .15) / .19); return 1;
}
// مفاتيح الوضعيات: [الوقت، القنوات] — مزج ناعم بين المفاتيح (تثبيت = تكرار المفتاح)
// L/R: رفع الذراع بالدرجات (موجب = للخارج/الأعلى، سالب = للداخل نحو الوجه)
const KS = {
  S: [[0, { L: 112, R: 12, tilt: -4, lookY: -1, look: -.6, mo: .5 }], [.14, { L: 102, R: 18, lean: 2, sq: .05 }], [.34, { L: 150, R: 10, lean: -3, sq: -.03, mo: .6 }], [.9, { L: 140, R: 12, lean: -1 }],
    [1.8, { L: 30, R: 14, lookY: -1, look: .1, mo: .45 }], [2.6, { L: 128, R: 20, lookY: -1, look: .4, mo: .6, lean: -2 }], [6.6, { L: 122, R: 22, lookY: -1, look: .6, mo: .55 }], [7.4, { L: 18, R: 16, lookY: -1, look: .4, mo: .4 }],
    [9.6, { L: 16, R: 14, lookY: -1, look: .8, mo: .35, tilt: 4 }], [11.0, { L: 20, R: 20, lookY: -.3, look: 1, mo: .3 }], [11.5, { L: 62, R: 70, lean: -3, look: 1, lookY: 0, O: 1 }], [14.1, { L: 68, R: 74, lean: -4, look: 1, O: 1 }],
    [14.5, { L: 92, R: 96, lean: -6, sq: -.02, look: .6, O: .8 }], [15.4, { L: 14, R: 16, lean: 0, look: .7, mo: .7, sq: .03 }], [17.0, { L: 12, R: 14, look: .4, mo: .6 }],
    [17.35, { L: 6, R: 14, sq: .05, look: .2 }], [17.9, { L: 116, R: 12, lean: -2, look: .5, lookY: -.4, mo: .55 }], [20.2, { L: 114, R: 12, look: .6, lookY: -.6, mo: .7 }], [20.6, { L: 120, R: 12, sq: .04 }],
    [21.6, { L: 96, R: 14, look: .7, lookY: -.2, mo: .7, tilt: 3 }], [22.1, { L: 94, R: 124, look: .3, lookY: -1, mo: .75 }], [24.2, { L: 96, R: 118, look: .3, lookY: -1, mo: .7 }],
    [24.8, { L: 84, R: 14, look: -.3, lookY: -.6, mo: .6, sq: .04 }], [25.6, { L: 112, R: 12, tilt: -4, lookY: -1, look: -.6, mo: .5 }], [DUR, { L: 112, R: 12, tilt: -4, lookY: -1, look: -.6, mo: .5 }]],
  M: [[0, { L: 14, R: 22, look: -.6, lookY: -1, mo: .55, tilt: 3 }], [1.9, { L: 16, R: 22, look: -.2, lookY: -1, mo: .6 }], [2.7, { L: -36, R: -34, mo: .8, lookY: -1 }], [3.6, { L: -30, R: -30, mo: .8 }],
    [4.2, { L: 24, R: 26, look: .1, lookY: -1, mo: .65, tilt: -4 }], [7.5, { L: 22, R: 24, look: .3, lookY: -1, mo: .6, tilt: -3 }], [8.4, { L: 12, R: 16, look: 1, lookY: .7, mo: .3, lean: 3, tilt: 6 }],
    [9.0, { L: -152, R: -152, look: 1, lookY: .6, O: 1, lean: 2, tilt: 4 }], [10.9, { L: -150, R: -150, look: 1, lookY: .6, O: 1 }], [11.25, { L: 20, R: 30, look: .2, lookY: -.5, sq: .08, lean: -2 }],
    [11.65, { L: 30, R: 158, look: -.3, lookY: -1, mo: .6, lean: -3, sq: -.02 }], [13.55, { L: 34, R: 160, look: .3, lookY: -.6, mo: .65 }], [13.8, { L: 20, R: 32, lean: 7, look: -1, lookY: .4, mo: .75 }],
    [14.3, { L: 70, R: 76, lean: -7, look: -1, lookY: .4, O: 1, sq: -.03 }], [15.2, { L: 30, R: 30, lean: 0, look: -.6, mo: .7 }], [15.8, { L: 20, R: 24, look: 1, lookY: .7, mo: .55, tilt: 5 }],
    [17.6, { L: 18, R: 26, look: 1, lookY: .8, mo: .7, lean: 4 }], [18.4, { L: 16, R: 42, look: 1, lookY: 1, mo: .85, lean: 11, sq: .1, tilt: 8 }], [19.9, { L: 16, R: 40, look: 1, lookY: 1, mo: .85, lean: 11, sq: .1 }],
    [20.6, { L: 18, R: 22, look: -.4, lookY: -.4, mo: .75, lean: 0, sq: 0 }], [21.6, { L: 18, R: 22, look: -.2, lookY: -.6, mo: .8 }], [22.1, { L: 126, R: 20, look: -.2, lookY: -1, mo: .85 }], [24.2, { L: 120, R: 22, look: -.2, lookY: -1, mo: .8 }],
    [24.9, { L: -96, R: -98, look: .8, lookY: .6, mo: .7, tilt: 7 }], [DUR, { L: -96, R: -98, look: .9, lookY: .7, mo: .7, tilt: 8 }]] };
const REST = { x: 0, lift: 0, lean: 0, tilt: 0, look: 0, lookY: 0, mo: .4, L: 10, R: 10, sq: 0, O: 0 };
Object.values(KS).forEach(list => { let prev = { ...REST }; list.forEach(k => { k[1] = { ...prev, O: 0, ...k[1] }; prev = k[1]; }); });
function keyed(who, t) { const K = KS[who]; let i = 0; while (i < K.length - 2 && K[i + 1][0] <= t) i++;
  const a = K[i], b = K[i + 1], k = sm(seg(t, a[0], b[0])), o = {}; for (const key in a[1]) o[key] = lerp(a[1][key], b[1][key], k); return o; }
// قفزات: [الإقلاع، الارتفاع، مدة الطيران] — انحناء ← تمدّد ← قوس ← ارتطام
const HOPS = { S: [], M: [[2.95, 70, .4]] };
function hopState(who, t) { let lift = 0, sq = 0, arm = 0;
  for (const [t0, h, air] of HOPS[who]) { const d = t - t0;
    if (d > -.16 && d < 0) { const k = (d + .16) / .16; sq += .09 * Math.sin(k * Math.PI / 2); }
    else if (d >= 0 && d < air) { const k = d / air; lift += h * 4 * k * (1 - k); sq -= .07 * (1 - Math.abs(2 * k - 1)); arm += 30 * Math.sin(k * Math.PI); }
    else if (d >= air && d < air + .26) { const k = (d - air) / .26; sq += .15 * Math.exp(-k * 4) * Math.cos(k * 5); } }
  return { lift, sq, arm }; }
function pose(who, t) {
  const s = who === 'S' ? 0 : 1, a = keyed(who, t), lateArm = keyed(who, t - .09), late = keyed(who, t - .12), h = hopState(who, t);
  a.breath = .011 * wave(t, 2.6, s * .37);
  a.x += 4 * wave(t, 4.6, s * .5);
  a.tilt += 2 * wave(t, 4.4, .2 + s * .3) - .4 * late.lean;
  a.L += 3 * wave(t, 3.0, s * .4) + .45 * (lateArm.L - a.L) + h.arm * .6;
  a.R += 3 * wave(t, 2.7, .55 + s * .2) + .45 * (lateArm.R - a.R) + h.arm * .5;
  if (who === 'M' && t > 2.7 && t < 3.6) { const c = Math.max(0, Math.sin((t - 2.7) / .45 * TAU)); a.L += 40 * (1 - c); a.R += 40 * (1 - c); }   // صفقتان
  if (who === 'M' && t > 11.65 && t < 13.55) a.R += 6 * wave(t, .5);   // يدها تدير الطُّعم
  if (who === 'M' && t > 18.7 && t < 19.8) a.R += 10 * wave(t, .45);   // تربيت
  a.lift += h.lift; a.sq += h.sq; return a; }
const CHARX = {};
function handW(who, side, ang, X, lift) { const [sx, sy] = SHO[who][side], [hx, hy] = HAND[who][side], c = Math.cos(ang * D2R), s = Math.sin(ang * D2R), dx = hx - sx, dy = hy - sy;
  return [sx + dx * c - dy * s + X, sy + dx * s + dy * c - lift]; }
const HANDS = {};
function placeChar(who, t) {
  const a = pose(who, t), cx = CX[who], sy = 1 - a.sq + a.breath, sx = 1 / Math.pow(sy, .6), X = BASE[who] + a.x;
  $(who).setAttribute('transform', `translate(${f1(X)} ${f1(-a.lift)}) translate(${cx} ${FOOT}) rotate(${a.lean.toFixed(2)}) scale(${sx.toFixed(3)} ${sy.toFixed(3)}) translate(${-cx} ${-FOOT})`);
  const sh = $('sh' + who), shk = Math.max(.35, 1 - a.lift / 260); sh.setAttribute('cx', f1(cx + X)); sh.setAttribute('opacity', shk.toFixed(2));
  const angL = 10 + a.L, angR = -(10 + a.R);
  $(who + 'aL').setAttribute('transform', `rotate(${f1(angL)} ${SHO[who].L[0]} ${SHO[who].L[1]})`);
  $(who + 'aR').setAttribute('transform', `rotate(${f1(angR)} ${SHO[who].R[0]} ${SHO[who].R[1]})`);
  $(who + 'H').setAttribute('transform', `rotate(${f1(a.tilt)} ${NECK[who][0]} ${NECK[who][1]})`);
  const happy = who === 'M' ? sm(seg(t, 18.7, 19.0)) * (1 - sm(seg(t, 19.7, 20))) : 0;
  const bl = blinkK(t, who === 'S' ? 3 : 8, happy * .85), ey = who === 'S' ? 900 : 910;
  $(who + 'E').setAttribute('transform', `translate(0 ${ey}) scale(1 ${bl.toFixed(3)}) translate(0 ${-ey})`);
  $(who + 'P').setAttribute('transform', `translate(${f1(a.look * 13)} ${f1(a.lookY * 7)})`);
  if (!oMouth(who, a.O)) mouth(who, a.mo);
  HANDS[who] = { L: handW(who, 'L', angL, X, a.lift), R: handW(who, 'R', angR, X, a.lift) };
}

// ---------- الأرنب الصحراوي (رملي، صغير) ----------
$('R').innerHTML = `<g id="Rb" transform="scale(.52)">
  <ellipse cx="-34" cy="-8" rx="34" ry="15" fill="#e8cfa4" stroke="${INK}" stroke-width="7"/><ellipse cx="34" cy="-8" rx="34" ry="15" fill="#e8cfa4" stroke="${INK}" stroke-width="7"/>
  <ellipse cx="0" cy="-88" rx="70" ry="84" fill="#d9b07a" stroke="${INK}" stroke-width="7"/><ellipse cx="0" cy="-76" rx="42" ry="54" fill="#f6e6c8"/>
  <ellipse cx="0" cy="-30" rx="26" ry="20" fill="#fff8ea" stroke="${INK}" stroke-width="5" transform="translate(-78 -10)"/>
  <ellipse cx="-56" cy="-92" rx="16" ry="27" fill="#e8cfa4" stroke="${INK}" stroke-width="6" transform="rotate(14 -56 -92)"/><ellipse cx="56" cy="-92" rx="16" ry="27" fill="#e8cfa4" stroke="${INK}" stroke-width="6" transform="rotate(-14 56 -92)"/>
  <g id="RbH">
    <g id="RbeL"><ellipse cx="-30" cy="-330" rx="25" ry="88" fill="#d9b07a" stroke="${INK}" stroke-width="7" transform="rotate(-10 -30 -330)"/><ellipse cx="-31" cy="-322" rx="11" ry="64" fill="#f3b6a4" transform="rotate(-10 -31 -322)"/><path d="M-44 -404 Q -36 -420 -24 -410" stroke="${INK}" stroke-width="10" fill="none"/></g>
    <g id="RbeR"><ellipse cx="30" cy="-330" rx="25" ry="88" fill="#d9b07a" stroke="${INK}" stroke-width="7" transform="rotate(10 30 -330)"/><ellipse cx="31" cy="-322" rx="11" ry="64" fill="#f3b6a4" transform="rotate(10 31 -322)"/><path d="M24 -410 Q 36 -420 44 -404" stroke="${INK}" stroke-width="10" fill="none"/></g>
    <ellipse cx="0" cy="-206" rx="74" ry="62" fill="#dcb47e" stroke="${INK}" stroke-width="7"/><ellipse cx="0" cy="-190" rx="44" ry="34" fill="#f6e6c8"/>
    <g id="RbE"><g id="RbP"><circle cx="-26" cy="-216" r="12" fill="${INK}"/><circle cx="26" cy="-216" r="12" fill="${INK}"/><circle cx="-22" cy="-220" r="4.5" fill="#fff"/><circle cx="30" cy="-220" r="4.5" fill="#fff"/></g></g>
    <ellipse cx="0" cy="-194" rx="9" ry="6.5" fill="#c46a72" stroke="${INK}" stroke-width="3"/>
    <path id="RbM" d="M-13 -182 Q -6 -172 0 -184 Q 6 -172 13 -182" stroke="${INK}" stroke-width="4" fill="none" stroke-linecap="round"/>
    <path d="M-30 -192 L-72 -198 M-30 -186 L-70 -180 M30 -192 L72 -198 M30 -186 L70 -180" stroke="${INK}" stroke-width="3" opacity=".7"/>
  </g></g>
  <path id="RbZ" d="" fill="none" stroke="#fff6d8" stroke-width="4" stroke-linecap="round" opacity="0"/>`;
const BURROW = [1050, 1802], RHOPS = [[16.25, 60, .42, 1050, 1035], [16.85, 70, .4, 1035, 1000], [17.4, 66, .4, 1000, 945]];
function rabbitState(t) {   // {x, y, up (من الجحر), lift, sq, ears, tremble, look, clip, sleep}
  let x = BURROW[0], y = BURROW[1], up = -200, lift = 0, sq = 0, ears = 0, tremble = 0, look = -.5, lookY = 0, clip = true, sleep = 0, happy = 0;
  if (t >= T.rabbit) up = lerp(-200, 0, eout(seg(t, T.rabbit, T.rabbit + .5))) + 6 * Math.sin(seg(t, T.rabbit + .5, 8.4) * Math.PI);
  if (t > 8.2 && t < 11.6) { look = Math.sin(t * 2.2) * .8; ears = 8 * wave(t, 1.1); }
  if (t >= 11.6) { ears = -1; tremble = 1 - seg(t, 14.4, 14.6); up = lerp(0, -20, sm(seg(t, 11.6, 11.8))); look = -1; lookY = -1; }
  if (t >= T.impact) { up = lerp(-20, -200, eout(seg(t, T.impact, T.impact + .3))); tremble = 0; }   // يختبئ لحظة الارتطام
  if (t >= T.peek) { up = lerp(-200, -110, eout(seg(t, T.peek, T.peek + .35))); ears = 10 * wave(t, .9); look = -1; }
  if (t >= T.out - .15) { up = lerp(-110, 20, eout(seg(t, T.out - .15, T.out + .1))); }
  if (t >= T.out + .1) { clip = false; up = 0; look = -1; ears = 0; }
  for (const [t0, h, air, x0, x1] of RHOPS) { const d = t - t0;
    if (t >= t0) x = lerp(x0, x1, sm(seg(t, t0, t0 + air)));
    if (d > -.14 && d < 0) sq += .1 * Math.sin((d + .14) / .14 * Math.PI / 2);
    else if (d >= 0 && d < air) { const k = d / air; lift += h * 4 * k * (1 - k); sq -= .08 * (1 - Math.abs(2 * k - 1)); }
    else if (d >= air && d < air + .24) { const k = (d - air) / .24; sq += .16 * Math.exp(-k * 4) * Math.cos(k * 5); } }
  if (t > 17.8) { x = 945; y = 1806; look = -1; lookY = -.6; }
  if (t > 18.7 && t < 19.9) { happy = 1; ears = -6 + 4 * wave(t, .45); }
  if (t > 24.6) { sleep = sm(seg(t, 24.6, 25.6)); ears = -sleep * 1; }
  return { x, y, up, lift, sq, ears, tremble, look, lookY, clip, sleep, happy };
}
function placeRabbit(t) {
  const r = rabbitState(t), late = rabbitState(t - .12), tr = r.tremble * 3 * Math.sin(t * 70), sy = 1 - r.sq + .015 * wave(t, 2.2) - r.sleep * .12, sx = 1 / Math.pow(Math.max(.5, sy), .6);
  $('rabbitClip').setAttribute('clip-path', r.clip ? 'url(#holeClip)' : 'none');
  $('R').setAttribute('transform', `translate(${f1(r.x + tr)} ${f1(r.y - r.lift - r.up)}) scale(${(-sx).toFixed(3)} ${sy.toFixed(3)})`);
  const flop = clamp((late.lift - r.lift) / 30, -1, 1) * 18, flat = r.ears < 0 ? -r.ears : 0;
  $('RbeL').setAttribute('transform', `rotate(${f1(-flop - 4 * wave(t, 1.6) - flat * 62 + (r.ears > 0 ? r.ears : 0))} -26 -256)`);
  $('RbeR').setAttribute('transform', `rotate(${f1(flop + 4 * wave(t, 1.9, .3) + flat * 62 - (r.ears > 0 ? r.ears : 0))} 26 -256)`);
  $('RbH').setAttribute('transform', `rotate(${f1(2.5 * wave(t, 3.7) + r.sleep * 14)} 0 -160)`);
  $('RbP').setAttribute('transform', `translate(${f1(r.look * 7)} ${f1(r.lookY * 4)})`);
  const bl = blinkK(t, 5, Math.max(r.happy * .85, r.sleep)); $('RbE').setAttribute('transform', `translate(0 -216) scale(1 ${bl.toFixed(3)}) translate(0 216)`);
  $('RbM').setAttribute('d', r.happy > .5 ? 'M-14 -184 Q 0 -166 14 -184' : 'M-13 -182 Q -6 -172 0 -184 Q 6 -172 13 -182');
  // «ززز» النوم: خط ورقي متموّج صغير يصعد (رمز لا كتابة)
  const z = $('RbZ'); z.setAttribute('opacity', (r.sleep * (.5 + .5 * wave(t, 1.4))).toFixed(2));
  const zy = -200 - 40 * ((t * .7) % 1); z.setAttribute('d', `M60 ${f1(zy)} q 10 -8 20 0 t 20 0`);
}

// ---------- الصقر (ورق مقصوص، جانبي، يتجه لليمين محلياً) ----------
$('falconFront').innerHTML = `<g id="F"><g id="Fs">
  <g id="FwF"><path d="M0 0 C -30 -70 -120 -130 -250 -150 C -190 -100 -170 -70 -160 -44 C -120 -34 -70 -14 0 18 Z" fill="#5a3a24" stroke="${INK}" stroke-width="5"/></g>
  <path d="M-52 6 L-150 30 L-140 52 L-48 26 Z" fill="#6a4630" stroke="${INK}" stroke-width="5"/><path d="M-140 30 L-148 50 M-118 34 L-124 50" stroke="#e9d6b0" stroke-width="4"/>
  <g id="FL"><path d="M10 34 L4 74 M30 30 L28 74" stroke="#e2b23a" stroke-width="9" stroke-linecap="round"/><path d="M-8 78 L4 74 L14 82 M18 80 L28 74 L40 80" stroke="${INK}" stroke-width="5" fill="none" stroke-linecap="round"/></g>
  <ellipse cx="0" cy="0" rx="66" ry="40" fill="#7a5236" stroke="${INK}" stroke-width="6" transform="rotate(-18)"/>
  <path d="M10 -24 Q 50 -6 36 30 Q 0 40 -26 24 Q 2 8 10 -24Z" fill="#f3e3c4"/><path d="M18 0 l4 6 M28 10 l4 6 M8 14 l4 6 M30 -6 l4 6" stroke="#7a5236" stroke-width="4" stroke-linecap="round"/>
  <g id="FH"><circle cx="50" cy="-42" r="30" fill="#6a4630" stroke="${INK}" stroke-width="6"/><path d="M40 -26 Q 58 -18 70 -34 Q 66 -14 44 -12Z" fill="#f3e3c4"/><path d="M48 -38 Q 44 -22 40 -14" stroke="#3a2416" stroke-width="7" stroke-linecap="round"/>
    <circle cx="58" cy="-48" r="9.5" fill="#f2c94a" stroke="${INK}" stroke-width="3"/><circle cx="60" cy="-48" r="5.5" fill="${INK}"/><circle cx="62" cy="-50" r="2" fill="#fff"/>
    <path d="M74 -50 Q 96 -48 92 -28 Q 86 -36 76 -36Z" fill="#3b2a20" stroke="${INK}" stroke-width="3"/><path d="M72 -52 Q 80 -54 82 -46" stroke="#e2b23a" stroke-width="5" fill="none"/></g>
  <g id="FwN"><path d="M0 0 C -30 -70 -120 -130 -250 -150 C -190 -100 -170 -70 -160 -44 C -120 -34 -70 -14 0 18 Z" fill="#8a5e3e" stroke="${INK}" stroke-width="6"/>
    <path d="M-160 -44 L-196 -66 M-130 -36 L-170 -58 M-100 -26 L-140 -48 M-205 -98 L-232 -128" stroke="${INK}" stroke-width="4" opacity=".7"/><path d="M-20 -6 C -60 -40 -110 -70 -170 -86" stroke="#c9a070" stroke-width="5" fill="none" opacity=".7"/></g>
</g></g>`;
$('F').setAttribute('filter', 'url(#fxSticker)');
// الطُّعم (وسادة جلدية بحبل) — مزروع في يد ميراي من الإطار الأول
$('lureL').innerHTML = `<path id="cord" d="" fill="none" stroke="#5a3a24" stroke-width="5" stroke-linecap="round"/><g id="lure" filter="url(#fxSticker)"><ellipse rx="30" ry="20" fill="#9a6236" stroke="${INK}" stroke-width="5"/><path d="M-22 -2 Q 0 -14 22 -2 M-18 8 Q 0 0 18 8" stroke="#e2c28a" stroke-width="4" fill="none"/><circle cx="0" cy="-20" r="5" fill="#d8b46a" stroke="${INK}" stroke-width="3"/></g>`;
const LAND = [560, 1838];
function lureState(t) {   // موضع الطُّعم ونقطة الحبل
  const hand = HANDS.M.R;
  if (t < T.grab + .35) { const sw = 10 * wave(t, 1.6); return { p: [hand[0] + sw * .6, hand[1] + 112], hand, rot: sw, cord: 1 }; }
  if (t < 13.7) { const w = (t - 11.65) * TAU / .5, R = 120 * sm(seg(t, 11.65, 12.0)); return { p: [hand[0] + R * Math.cos(w), hand[1] - 40 + R * .32 * Math.sin(w) + 112 * (1 - sm(seg(t, 11.65, 12.0)))], hand, rot: Math.cos(w) * 40, cord: 1 }; }
  const k = seg(t, 13.7, 14.25), p0 = [hand[0] - 40, hand[1] - 60];
  if (k < 1) { const x = lerp(p0[0], LAND[0], k), y = lerp(p0[1], LAND[1], k) - 260 * 4 * k * (1 - k); return { p: [x, y], hand, rot: k * 540, cord: 0, tail: 1 }; }
  return { p: LAND, hand, rot: 8, cord: 0 };
}
function placeLure(t) { const L = lureState(t);
  $('lure').setAttribute('transform', `translate(${f1(L.p[0])} ${f1(L.p[1])}) rotate(${f1(L.rot)})`);
  const c = $('cord'); if (L.cord) c.setAttribute('d', `M${f1(L.hand[0])} ${f1(L.hand[1])} Q ${f1((L.hand[0] + L.p[0]) / 2)} ${f1(Math.max(L.hand[1], L.p[1]) + 18)} ${f1(L.p[0])} ${f1(L.p[1])}`);
  else c.setAttribute('d', `M${f1(L.p[0])} ${f1(L.p[1])} q -40 22 -90 ${L.tail ? -10 : 18}`); return L; }

// مسار الصقر: الوضع = {x, y, dir, pitch, wing (0 مطويّ..1 مفرود), flap, legs, look}
const bez = (a, c, b, k) => [lerp(lerp(a[0], c[0], k), lerp(c[0], b[0], k), k), lerp(lerp(a[1], c[1], k), lerp(c[1], b[1], k), k)];
const glovePt = () => { const g = HANDS.S.L; return [g[0] + 10, g[1] - 52]; };
const CIRC0 = { c: [600, 120], rx: 360, ry: 95, th0: Math.PI * .92 };
function circAt(t) { const k = sm(seg(t, T.notice, T.dive)), c = [lerp(CIRC0.c[0], 860, k), lerp(CIRC0.c[1], 520, k)], rx = lerp(CIRC0.rx, 150, k), ry = lerp(CIRC0.ry, 55, k);
  const th = CIRC0.th0 + (t - T.circ) * TAU / 3.6 + Math.max(0, t - T.notice) * TAU / 6; return [c[0] + rx * Math.cos(th), c[1] + ry * Math.sin(th)]; }
let GL = null, GL0 = [150, 1000];   // نقطة القفاز تُحسب بعد وضع الشخصيات
function falconPos(t) {
  if (t < T.launch) return GL;
  if (t < T.circ) { const k = eout(seg(t, T.launch, T.circ)), a = GL0, c = [160, -150]; return bez(a, c, circAt(T.circ), k); }
  if (t < T.dive) return circAt(t);
  if (t < T.flare) { const k = ein(seg(t, T.dive, T.flare) * .92 + .08 * seg(t, T.dive, T.flare)); return bez(circAt(T.dive), [1120, 760], [1030, 1360], k); }
  if (t < T.strike) { const k = sm(seg(t, T.flare, T.strike)); return [lerp(1030, 1000, k), lerp(1360, 1300, k) - 20 * Math.sin(k * Math.PI)]; }
  if (t < T.impact) { const k = ein(seg(t, T.strike, T.impact)); return bez([1000, 1300], [820, 1260], [LAND[0] + 10, LAND[1] - 60], k); }
  if (t < T.fly) { return [LAND[0] + 10, LAND[1] - 62 + (t < 14.6 ? 10 * Math.sin(seg(t, T.impact, 14.6) * Math.PI) : 0)]; }
  if (t < T.land) { const k = sm(seg(t, T.fly, T.land)); return bez([LAND[0] + 10, LAND[1] - 62], [320, 980], GL, k); }
  return GL;
}
function falconState(t) {
  const p = falconPos(t), q = falconPos(Math.max(0, t - .04)), vx = p[0] - q[0], vy = p[1] - q[1];
  let dir = vx >= 0 ? 1 : -1, pitch = 0, wing = 1, flap = Math.sin(t * TAU / .34), legs = 0, look = 0;
  const along = Math.atan2(vy, Math.abs(vx) + 1e-3) / D2R;
  if (t < T.launch) { dir = 1; wing = sm(seg(t, .12, T.launch)); flap = .6; legs = 1; pitch = -6 * seg(t, .12, T.launch); }
  else if (t < T.circ) { pitch = clamp(along, -40, 30); flap = Math.sin(t * TAU / .26); legs = 1 - seg(t, T.launch, .8); }
  else if (t < T.dive) { const glide = .5 + .5 * Math.sin(t * TAU / 2.4); flap = lerp(Math.sin(t * TAU / .3), .55, sm(glide)); pitch = clamp(along * .5, -20, 20); if (t > T.notice) { look = 1; flap = Math.sin(t * TAU / .24); } }
  else if (t < T.flare) { wing = lerp(.8, .05, sm(seg(t, T.dive, T.dive + .4))); pitch = clamp(along, -80, 80); flap = .3; dir = 1; }
  else if (t < T.strike) { const k = seg(t, T.flare, T.strike); wing = eout(k * 3); dir = -1; pitch = -45 * (1 - k) - 10; flap = Math.sin(k * Math.PI * 2.2) * .9; legs = .4; }
  else if (t < T.impact) { dir = -1; wing = lerp(.9, .35, seg(t, T.strike, T.impact)); pitch = clamp(along, -70, 70); flap = .7; legs = seg(t, T.strike + .3, T.impact); }
  else if (t < T.fly) { dir = -1; legs = 1; const m = 1 - sm(seg(t, T.impact, 15.2)); wing = m * .95 + (t > 16 && t < 16.5 ? .5 * Math.sin(seg(t, 16, 16.5) * Math.PI) : 0); flap = .7 + .3 * Math.sin(t * 30) * (t > 16 && t < 16.5 ? 1 : 0); pitch = 4 * m; look = t > 16.8 ? -1 : 0; }
  else if (t < T.land) { const k = seg(t, T.fly, T.land); dir = vx >= 0 ? 1 : -1; wing = 1; flap = k > .85 ? .9 : Math.sin(t * TAU / .3); legs = k > .7 ? 1 : (k < .15 ? 1 : 0); pitch = k > .85 ? -30 : clamp(along * .6, -30, 30); }
  else { dir = 1; const k = seg(t, T.land, T.land + .5); wing = 1 - sm(k); flap = .8; legs = 1; pitch = -20 * (1 - k); if (t > 24.6 && t < 25.6) { wing = .35 * Math.sin(seg(t, 24.8, 25.6) * Math.PI); flap = .9; } }
  return { p, dir, pitch, wing, flap, legs, look };
}
function placeFalcon(t) {
  const f = falconState(t), sc = 1.15;
  $('F').setAttribute('transform', `translate(${f1(f.p[0])} ${f1(f.p[1])}) scale(${f.dir * sc} ${sc}) rotate(${f1(f.pitch)})`);
  const wingT = (fl, off) => { const sy = lerp(.42, fl, f.wing), rot = lerp(22, -4, f.wing), sx = lerp(.58, 1, f.wing); return `translate(${off} -12) rotate(${f1(rot)}) scale(${sx.toFixed(3)} ${sy.toFixed(3)})`; };
  $('FwN').setAttribute('transform', wingT(f.flap, 0)); $('FwF').setAttribute('transform', wingT(Math.sin(Math.asin(clamp(f.flap, -1, 1)) - .25) * .92, 12));
  $('FL').setAttribute('opacity', f.legs.toFixed(2)); $('FL').setAttribute('transform', `translate(0 ${f1((1 - f.legs) * -20)})`);
  $('FH').setAttribute('transform', `rotate(${f1(f.look * 18 + 3 * wave(t, 1.7))} 40 -30)`);
  return f;
}

// ---------- ريشة تسقط عند الانطلاق، رمل، غبار، شرارات ----------
const FEATHER = mk('path', { d: 'M0 -26 Q 12 0 0 26 Q -12 0 0 -26Z M0 -26 V26', fill: '#c9a070', stroke: INK, 'stroke-width': 3, opacity: 0 }, 'feather');
const GRAINS = [...Array(80)].map((_, i) => { const gold = i % 4 === 0; return [mk('rect', { width: gold ? 12 : 7 + seeded(i, 3) * 6, height: gold ? 12 : 7 + seeded(i, 3) * 6, fill: gold ? '#ffd86a' : (i % 3 ? '#e7b46a' : '#c98a4c'), stroke: gold ? 'none' : INK, 'stroke-width': 2, opacity: 0, filter: gold ? 'url(#fxGold)' : '' }, 'grains'), i, gold]; });
const DUST = [...Array(7)].map((_, i) => mk('ellipse', { fill: 'url(#dustG)', opacity: 0 }, 'dust'));
function placeFX(t) {
  // ريشة
  const fk = seg(t, .4, 3.4); FEATHER.setAttribute('opacity', (fk > 0 && fk < 1 ? 1 - sm(seg(fk, .75, 1)) : 0).toFixed(2));
  FEATHER.setAttribute('transform', `translate(${f1(215 + 60 * Math.sin(fk * 7) + fk * 80)} ${f1(930 + fk * 700)}) rotate(${f1(40 * Math.sin(fk * 7))})`);
  // انفجار الرمل عند الذروة
  const d = t - T.impact;
  GRAINS.forEach(([e, i, gold]) => { if (d < 0 || d > 2.2) { e.setAttribute('opacity', 0); return; }
    const ang = (-90 + (seeded(i) - .5) * 150) * D2R, v = (gold ? 900 : 600) + seeded(i, 1) * 1000, g = gold ? 600 : 2100;
    const x = LAND[0] + Math.cos(ang) * v * d, y = LAND[1] - 30 + Math.sin(ang) * v * d + .5 * g * d * d;
    e.setAttribute('opacity', (Math.max(0, 1 - d / (gold ? 2.2 : 1.4)) * (y > 2100 ? 0 : 1)).toFixed(2));
    e.setAttribute('transform', `translate(${f1(x)} ${f1(y)}) rotate(${f1(d * 400 * (seeded(i, 2) - .5))})`); });
  DUST.forEach((e, i) => { const k = seg(d, i * .05, 2.4 + i * .1); if (d < 0 || k >= 1) { e.setAttribute('opacity', 0); return; }
    const r = 60 + eout(k) * (260 + i * 40); e.setAttribute('cx', f1(LAND[0] + (i - 3) * 50 * eout(k))); e.setAttribute('cy', f1(LAND[1] - 20 - eout(k) * (40 + i * 18)));
    e.setAttribute('rx', f1(r * 1.3)); e.setAttribute('ry', f1(r * .7)); e.setAttribute('opacity', ((1 - k) * .8).toFixed(2)); });
}

// ---------- الكوكبة (حركة التوقيع): نقاط ذهبية من يدي الطفلين ترسم قلباً ----------
const HEART = [...Array(16)].map((_, i) => { const a = i / 16 * TAU, x = 16 * Math.pow(Math.sin(a), 3), y = -(13 * Math.cos(a) - 5 * Math.cos(2 * a) - 2 * Math.cos(3 * a) - Math.cos(4 * a)); return [540 + x * 13, 250 + y * 13]; });
const CONST = { lines: mk('path', { d: 'M' + HEART.map(p => p.map(f1).join(' ')).join(' L') + 'Z', fill: 'none', stroke: '#ffd27a', 'stroke-width': 5, 'pathLength': 1, 'stroke-dasharray': 1, 'stroke-dashoffset': 1, opacity: 0, filter: 'url(#fxGold)' }, 'sky2'),
  dots: HEART.map((_, i) => mk('circle', { r: 10, fill: '#fff1b0', opacity: 0, filter: 'url(#fxGold)' }, 'sky2')) };
function placeConst(t) {
  const fade = 1 - sm(seg(t, T.fade, T.fade + 1.2));
  CONST.dots.forEach((e, i) => { const t0 = T.dots + i * .07, k = seg(t, t0, t0 + .9), src = i % 2 ? HANDS.M.L : HANDS.S.R;
    if (t < t0) { e.setAttribute('opacity', 0); return; }
    const [hx, hy] = HEART[i], x = lerp(src[0], hx, eout(k)), y = lerp(src[1], hy, eout(k)) - 160 * Math.sin(k * Math.PI);
    e.setAttribute('cx', f1(x)); e.setAttribute('cy', f1(y)); e.setAttribute('r', f1(7 + 4 * (k >= 1 ? (.5 + .5 * wave(t, .9, i * .13)) : 1))); e.setAttribute('opacity', (fade * (k < 1 ? 1 : .9)).toFixed(2)); });
  const lk = eout(seg(t, T.heart, T.heart + 1.0)); CONST.lines.setAttribute('stroke-dashoffset', (1 - lk).toFixed(3)); CONST.lines.setAttribute('opacity', (lk > 0 ? fade * (.85 + .15 * wave(t, 1.1)) : 0).toFixed(2));
}

function seek(t) {
  t = clamp(t, 0, DUR);
  // كاميرا بعيدة (+35٪) — انزلاق بطيء، تنزل قليلاً نحو الجحر (معلومة جديدة)، واهتزاز واحد عند الارتطام. بلا زوم.
  const CS = .58, down = 46 * sm(seg(t, 7.7, 9.2)) * (1 - sm(seg(t, 15.5, 17.5))), d = t - T.impact, shake = d > 0 && d < .5 ? 12 * Math.exp(-d * 7) * Math.sin(d * 70) : 0;
  const dx = 14 * Math.sin(t * TAU / 19) + shake, camT = `translate(540 1700) scale(${CS}) translate(${f1(-540 + dx)} ${f1(-1700 - down + shake * .6)})`;
  $('cam').setAttribute('transform', camT); $('sky2').setAttribute('transform', camT);
  const nk = NIGHT(t), [s0, s1, s2] = skyAt(t); $('sk0').setAttribute('stop-color', s0); $('sk1').setAttribute('stop-color', s1); $('sk2').setAttribute('stop-color', s2);
  LAYERS.forEach(L => { L.el.querySelector('.lit').setAttribute('fill', hexL(L.day[0], L.night[0], nk)); L.el.querySelector('.sh').setAttribute('fill', hexL(L.day[1], L.night[1], nk));
    L.el.setAttribute('transform', `translate(${f1(-dx * L.par)} 0)`); });
  // الشمس تغرب، والقمر يصعد مكانها
  const sk = sm(seg(t, 0, 15.5)), sx = lerp(SUN0[0], SUN1[0], sk), sy = lerp(SUN0[1], SUN1[1], sk);
  $('sunL').setAttribute('transform', `translate(${f1(sx)} ${f1(sy)})`); $('sunL').setAttribute('opacity', (1 - sm(seg(t, 14.5, 16.5))).toFixed(2));
  $('sunRays').setAttribute('transform', `rotate(${f1(t * 5)}) scale(${(1 + .03 * wave(t, 2.4)).toFixed(3)})`);
  const mk2 = eout(seg(t, 20.0, 25.4)); $('moonL').setAttribute('transform', `translate(${SUN0[0]} ${f1(lerp(1460, SUN0[1], mk2))})`); $('moonL').setAttribute('opacity', seg(t, 20, 21).toFixed(2));
  STARS.forEach(([e, i]) => e.setAttribute('opacity', (sm(seg(t, 16.5 + seeded(i, 3) * 3, 18 + seeded(i, 3) * 3)) * (.55 + .45 * wave(t, 1.5 + seeded(i, 4) * 2, seeded(i, 5)))).toFixed(2)));
  $('nightTint').setAttribute('opacity', (nk * .42).toFixed(3)); $('kidLightE').setAttribute('opacity', (nk * .9).toFixed(2));
  placeChar('S', t); placeChar('M', t); GL = glovePt(); if (t < T.launch) GL0 = GL;
  placeRabbit(t); placeLure(t); placeFalcon(t); placeFX(t); placeConst(t);
  return true;
}
(function tex() { const c = document.createElement('canvas'); c.width = 540; c.height = 960; const x = c.getContext('2d'), im = x.createImageData(540, 960);
  for (let i = 0; i < im.data.length; i += 4) { const v = 150 + seeded(i * .37) * 105; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; }
  x.putImageData(im, 0, 0); $('tex').setAttribute('href', c.toDataURL()); })();
window.seek = seek; window.DURATION = DUR; window.engineReady = Promise.resolve(true); seek(0);
