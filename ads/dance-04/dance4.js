// «يا تفاحة يا حمرا» — رقصة سند وميراي #4 في «بستان الصلصال» (أغنية المستخدم، 112 نبضة، 74 ث).
// قصة: تفاحة حمراء تبحث عن أختيها؛ الكاميرا تنزلق بين البستان وحقل دوّار الشمس والبركة. كل حدث على كلمته (Whisper).
// المبادئ: disney-principles + rossark-motion (مزج 0.35 ث، خمول دائم، تأخّر الأطراف، قفزة بانحناء وارتطام، حفظ الحجم).
// التفاحات الصديقات الثلاث بوجوه — والتفاح الذي يُؤكل تفاح عادي بلا وجه. بلا كلام ولا كتابة.
const $ = id => document.getElementById(id), NS = 'http://www.w3.org/2000/svg', INK = '#3a2416';
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sm = p => { p = clamp(p); return p * p * (3 - 2 * p); };
const lerp = (a, b, p) => a + (b - a) * p, seg = (t, a, b) => clamp((t - a) / (b - a)), TAU = Math.PI * 2;
const eout = p => 1 - Math.pow(1 - clamp(p), 3), wave = (t, per, ph = 0) => Math.sin((t / per + ph) * TAU);
const seeded = (i, k = 0) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
const mk = (tag, attrs, parent, html) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (html) e.innerHTML = html; (typeof parent === 'string' ? $(parent) : parent).appendChild(e); return e; };
const B = AN.beats, PER = 60 / AN.tempo, DUR = 73.8;
function beatAt(t) { if (t < B[0]) return { b: Math.floor((t - B[0]) / PER), p: (((t - B[0]) / PER) % 1 + 1) % 1 };
  if (t >= B[B.length - 1]) { const k = (t - B[B.length - 1]) / PER; return { b: B.length - 1 + Math.floor(k), p: k % 1 }; }
  let lo = 0, hi = B.length - 1; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (B[m] <= t) lo = m; else hi = m - 1; }
  return { b: lo, p: (t - B[lo]) / (B[lo + 1] - B[lo]) }; }
const nb = x => { let best = B[0]; for (const b of B) if (Math.abs(b - x) < Math.abs(best - x)) best = b; return Math.abs(best - x) < .3 ? best : x; };
const beatsIn = (a, b) => B.filter(x => x >= a && x < b);

// ---------- الكاميرا والرحلة (الشاشة = العالم + camX) ----------
const P = 1400, CAMK = [[0, 0], [9.2, 0], [10.35, P], [11.3, P], [12.6, -P], [14.0, -P], [15.35, 0]];
function camX(t) { for (let i = 0; i < CAMK.length - 1; i++) { const [a, x0] = CAMK[i], [b, x1] = CAMK[i + 1]; if (t < b) return lerp(x0, x1, sm(seg(t, a, b))); } return 0; }
const walking = t => clamp(Math.abs(camX(t + .05) - camX(t - .05)) / 40);

// ---------- العالم ----------
const sun = mk('g', {}, 'skyL', `<circle r="150" fill="url(#glow)"/><circle r="92" fill="#ffd84d" stroke="${INK}" stroke-width="6"/><ellipse cx="-28" cy="-30" rx="26" ry="16" fill="#fff6c0" opacity=".8"/>`);
const CLOUDS = [[120, 230, 1], [700, 160, .8], [430, 420, .65], [980, 470, .75]].map(([x, y, s], i) => [mk('g', {}, 'skyL',
  `<path d="M-120 30 Q -140 -20 -80 -30 Q -60 -90 10 -70 Q 60 -110 110 -50 Q 160 -40 140 30 Z" fill="#fffdf8" stroke="${INK}" stroke-width="6"/><ellipse cx="-30" cy="-40" rx="40" ry="16" fill="#fff" opacity=".9"/>`), x, y, s, i]);
$('far').innerHTML = [-1, 0, 1, 2].map(k => `<path d="M${-900 + k * 1400} 1330 Q ${-500 + k * 1400} 1150 ${-100 + k * 1400} 1290 Q ${200 + k * 1400} 1180 ${500 + k * 1400} 1300 V 1700 H ${-900 + k * 1400} Z" fill="url(#hillA)" stroke="${INK}" stroke-width="6"/>`).join('');
const W = $('world');
// الأرض
mk('path', { d: 'M-2600 1560 Q -1800 1500 -1000 1560 Q -200 1610 540 1550 Q 1300 1500 2100 1560 Q 2900 1610 3700 1550 V 2500 H -2600 Z', fill: 'url(#ground)', stroke: INK, 'stroke-width': 6 }, W);
// شجرة البستان (مركزها 540) وتفاحها العادي
mk('g', {}, W, `<path d="M500 1660 Q 490 1300 470 1120 L 610 1120 Q 590 1300 580 1660 Z" fill="url(#clayTrunk)" stroke="${INK}" stroke-width="7"/>
  <path d="M520 1240 Q 440 1180 400 1110 M560 1200 Q 640 1150 690 1080" stroke="${INK}" stroke-width="30" fill="none" stroke-linecap="round"/>
  <path d="M520 1240 Q 440 1180 400 1110 M560 1200 Q 640 1150 690 1080" stroke="#a86a3a" stroke-width="20" fill="none" stroke-linecap="round"/>
  ${[[540, 880, 300], [330, 980, 180], [750, 980, 185], [430, 720, 170], [660, 710, 175]].map(([x, y, r]) => `<circle cx="${x}" cy="${y}" r="${r}" fill="url(#clayCrown)" stroke="${INK}" stroke-width="7"/>`).join('')}
  ${[[470, 760], [620, 820], [380, 960], [700, 990], [540, 1010], [300, 880], [800, 880], [560, 660]].map(([x, y]) => `<g transform="translate(${x} ${y})"><circle r="27" fill="url(#clayR)" stroke="${INK}" stroke-width="5"/><ellipse cx="-9" cy="-10" rx="8" ry="5" fill="#fff" opacity=".7"/><path d="M0 -26 Q 3 -36 8 -40" stroke="${INK}" stroke-width="4" fill="none"/></g>`).join('')}`);
// سياج خشبي
mk('g', {}, W, [...Array(9)].map((_, i) => { const x = -380 + i * 70; return `<rect x="${x}" y="1440" width="34" height="170" rx="12" fill="#e9b87a" stroke="${INK}" stroke-width="5"/>`; }).join('') + `<rect x="-400" y="1490" width="610" height="24" rx="10" fill="#d9a466" stroke="${INK}" stroke-width="5"/>`);
// حقل دوّار الشمس (مركزه -860)
const SUNF = [];
for (let r = 0; r < 3; r++) for (let i = 0; i < 7; i++) { const x = -1460 + i * 190 + (r % 2) * 90, y = 1450 + r * 110, s = .7 + r * .22;
  SUNF.push([mk('g', {}, W, `<path d="M0 0 V 230" stroke="#3f8a35" stroke-width="12"/><ellipse cx="22" cy="120" rx="34" ry="15" fill="url(#clayLeaf)" stroke="${INK}" stroke-width="4" transform="rotate(-25 22 120)"/>
    ${[...Array(12)].map((_, k) => `<ellipse cx="0" cy="-52" rx="17" ry="32" fill="#ffd23a" stroke="${INK}" stroke-width="4" transform="rotate(${k * 30})"/>`).join('')}<circle r="42" fill="#7a4a22" stroke="${INK}" stroke-width="5"/><circle cx="-12" cy="-12" r="10" fill="#a86a3a"/>`), x, y, s, r * 7 + i]); }
// البركة (مركزها 1940)
mk('g', {}, W, `<ellipse cx="1940" cy="1600" rx="430" ry="95" fill="url(#pondG)" stroke="${INK}" stroke-width="7"/><ellipse cx="1860" cy="1575" rx="140" ry="22" fill="#fff" opacity=".35"/>
  ${[[1700, 1590], [2180, 1580], [2000, 1640]].map(([x, y]) => `<path d="M${x - 56} ${y} A 56 24 0 1 1 ${x + 56} ${y} L ${x} ${y} Z" fill="#5fbf4a" stroke="${INK}" stroke-width="5"/>`).join('')}
  ${[1540, 1590, 2380, 2430, 2340].map((x, i) => `<path d="M${x} 1640 Q ${x + 10} 1460 ${x - 6 + i * 3} 1380" stroke="#4e8f3a" stroke-width="12" fill="none" stroke-linecap="round"/><ellipse cx="${x - 4 + i * 3}" cy="1360" rx="14" ry="44" fill="#8a5a2e" stroke="${INK}" stroke-width="4"/>`).join('')}`);
const SPLASH = [...Array(12)].map((_, i) => mk('circle', { r: 10 + seeded(i) * 8, fill: '#bfeaff', stroke: INK, 'stroke-width': 3, opacity: 0 }, W));

// ---------- الدعائم: بساط النزهة، السلال، طاولة الجدّة ----------
const blanket = mk('g', { opacity: 0 }, 'props', `<ellipse cx="0" cy="0" rx="480" ry="96" fill="url(#gingham)" stroke="${INK}" stroke-width="7"/><ellipse cx="0" cy="-6" rx="440" ry="78" fill="none" stroke="#fff" stroke-width="4" stroke-dasharray="12 10" opacity=".7"/>`);
const BASK = [['#e8343c', 540], ['#f6c93a', 300], ['#7cc441', 780]].map(([c, x]) => ({ x, c,
  back: mk('g', { opacity: 0 }, 'props', `<ellipse cx="0" cy="-60" rx="92" ry="26" fill="#6a3e1e" stroke="${INK}" stroke-width="5"/>`),
  front: mk('g', { opacity: 0 }, 'front', `<path d="M-96 -62 L -78 30 Q 0 52 78 30 L 96 -62 Q 0 -36 -96 -62 Z" fill="#d9a066" stroke="${INK}" stroke-width="6"/><path d="M-90 -30 Q 0 -8 90 -30 M-84 0 Q 0 22 84 0" stroke="#b07a42" stroke-width="5" fill="none"/><path d="M-96 -62 Q 0 -36 96 -62" stroke="${c}" stroke-width="12" fill="none" stroke-linecap="round"/>`) }));
const table = mk('g', { opacity: 0 }, 'props', `<rect x="-230" y="-250" width="460" height="40" rx="18" fill="#c98a50" stroke="${INK}" stroke-width="6"/><rect x="-200" y="-212" width="30" height="210" rx="10" fill="#a86a3a" stroke="${INK}" stroke-width="5"/><rect x="170" y="-212" width="30" height="210" rx="10" fill="#a86a3a" stroke="${INK}" stroke-width="5"/>
  <path d="M-130 -250 Q -130 -330 0 -336 Q 130 -330 130 -250 Z" fill="#eaf6ff" stroke="${INK}" stroke-width="6"/><ellipse cx="0" cy="-250" rx="130" ry="18" fill="#cfe9f7" stroke="${INK}" stroke-width="5"/><g id="bowlFill"></g>`);
const BOWLAP = [0, 1, 2].map(i => mk('g', { opacity: 0 }, 'props', `<circle r="30" fill="url(${['#clayR', '#clayY', '#clayG'][i]})" stroke="${INK}" stroke-width="5"/><ellipse cx="-10" cy="-11" rx="9" ry="5" fill="#fff" opacity=".7"/><path d="M0 -29 Q 3 -40 9 -44" stroke="${INK}" stroke-width="4" fill="none"/>`));

// ---------- التفاحات الصديقات (منشأ كلٍّ عند القاعدة) ----------
const FR = ['R', 'Y', 'G'].map((k, i) => { const g = mk('g', {}, 'apples', `<ellipse class="sh" cx="0" cy="4" rx="70" ry="14" fill="url(#shadowG)"/><g class="b">
  <path d="M0 -112 C 30 -134 72 -122 74 -72 C 76 -28 40 2 0 -6 C -40 2 -76 -28 -74 -72 C -72 -122 -30 -134 0 -112 Z" fill="url(#clay${k})" stroke="${INK}" stroke-width="6"/>
  <ellipse cx="-34" cy="-88" rx="16" ry="10" fill="#fff" opacity=".65" transform="rotate(-30 -34 -88)"/>
  <path d="M0 -112 Q 4 -136 14 -148" stroke="#6a3e1e" stroke-width="8" fill="none" stroke-linecap="round"/>
  <g class="leaf"><ellipse cx="30" cy="-140" rx="22" ry="10" fill="url(#clayLeaf)" stroke="${INK}" stroke-width="4" transform="rotate(-25 30 -140)"/></g>
  <circle cx="-38" cy="-50" r="10" fill="#ff7b9a" opacity=".5"/><circle cx="38" cy="-50" r="10" fill="#ff7b9a" opacity=".5"/>
  <g class="eyes"><g class="pup"><ellipse cx="-22" cy="-72" rx="9" ry="11" fill="${INK}"/><ellipse cx="22" cy="-72" rx="9" ry="11" fill="${INK}"/><circle cx="-19" cy="-76" r="3.5" fill="#fff"/><circle cx="25" cy="-76" r="3.5" fill="#fff"/></g></g>
  <path class="mouth" d="" fill="#7a1f2a" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/></g>`);
  return { g, k, i, b: g.querySelector('.b'), sh: g.querySelector('.sh'), leaf: g.querySelector('.leaf'), eyes: g.querySelector('.eyes'), pup: g.querySelector('.pup'), mouth: g.querySelector('.mouth') }; });
const SLOT = [540, 300, 780], FY = 1800, FS = 1.3;   // التفاحات أكبر وأمام ساقَي الطفلين   // أحمر في الوسط، أصفر يساراً، أخضر يميناً
// مسارات: [وقت، x، y، مرجع(w=عالم، s=شاشة)، ارتفاع القوس حتى هذه النقطة]
const PATH = [
  [[0, 640, 1010, 'w'], [7.6, 640, 1010, 'w'], [8.3, 540, FY, 's', 220]],
  [[10.55, -860, 1690, 'w'], [11.25, 300, FY, 's', 260]],
  [[12.7, 2000, 1640, 'w'], [13.45, 780, FY, 's', 300]],
];
const APPEAR = [-1, 10.5, 12.65];
// قفزات السلال (ذهاب ثم عودة) وطاولة الجدّة
const BJ = [[44.3, 44.95], [46.35, 47.0], [48.4, 49.05]], BACK = 50.1;
function pathPos(i, t) {
  const L = PATH[i]; let k = 0; while (k < L.length - 1 && L[k + 1][0] <= t) k++;
  const sc = n => [n[1] + (n[3] === 'w' ? camX(t) : 0), n[2]];
  if (k >= L.length - 1 || t < L[0][0]) { const [x, y] = sc(t < L[0][0] ? L[0] : L[L.length - 1]); return { x, y, arc: 0 }; }
  const a = L[k], b = L[k + 1], u = sm(seg(t, a[0], b[0])), [x0, y0] = sc(a), [x1, y1] = sc(b);
  return { x: lerp(x0, x1, u), y: lerp(y0, y1, u), arc: (b[4] || 0) * Math.sin(u * Math.PI) };
}
function friendPos(i, t) {
  let p = pathPos(i, t);
  const [j0, j1] = BJ[i], bx = BASK[i].x, by = 1880;
  if (t >= j0 && t < BACK + .7) {   // قفزة إلى السلّة ثم العودة
    if (t < j1) { const u = sm(seg(t, j0, j1)); p = { x: lerp(SLOT[i], bx, u), y: lerp(FY, by, u), arc: 230 * Math.sin(u * Math.PI) }; }
    else if (t < BACK) p = { x: bx, y: by, arc: 0 };
    else { const u = sm(seg(t, BACK + i * .12, BACK + i * .12 + .55)); p = { x: lerp(bx, SLOT[i], u), y: lerp(by, FY, u), arc: 200 * Math.sin(u * Math.PI) }; }
  }
  return p;
}

// ---------- القفزات ----------
const HOPS = { S: [], M: [], R: [], Y: [], G: [] };
const hop = (w, t0, h, air = .4) => HOPS[w].push([t0, h, air]);
const ALL3 = (t0, h, air) => ['R', 'Y', 'G'].forEach((k, i) => hop(k, t0 + i * .06, h, air));
hop('R', 2.3, 40, .3); hop('R', 4.96, 50, .32);   // التفاحة تستيقظ على الغصن
hop('S', 8.35, 70, .36); hop('M', 8.4, 66, .36);
for (const [a, b] of [[9.2, 10.35], [11.3, 12.6], [14.0, 15.35]]) for (const t0 of beatsIn(a, b)) { hop('R', t0, 55, .3); if (a > 11) hop('Y', t0 + .05, 50, .3); if (a > 13) hop('G', t0 + .1, 50, .3); }
hop('S', 12.85, 90, .4); hop('M', 12.9, 85, .4);   // فرحة إيجاد الخضراء
hop('R', 20.78, 110); hop('Y', 22.9, 110); hop('G', 24.98, 110);   // كل لون عند اسمه
hop('R', 29.68, 120); hop('Y', 31.68, 120); hop('G', 33.84, 120); ALL3(34.7, 80, .34); ALL3(35.14, 80, .34);
for (const t0 of beatsIn(37.7, 39.9)) { ALL3(t0, 60, .3); }   // «خطوة خطوة»
hop('R', 59.06, 120); hop('Y', 61.14, 120); hop('G', 63.24, 120);
hop('R', 66.18, 170, .45); hop('Y', 66.78, 170, .45); hop('G', 67.94, 170, .45); hop('S', 66.2, 70, .36); hop('M', 66.8, 70, .36);
ALL3(68.94, 150, .44); ALL3(70.36, 150, .44); hop('S', 68.96, 90); hop('M', 69.0, 90); hop('S', 70.38, 90); hop('M', 70.42, 90);
for (const t0 of [71.44, 71.86, 72.52, 72.9]) { hop('S', t0, 75, .34); hop('M', t0 + .04, 72, .34); ALL3(t0, 90, .34); }
for (const t0 of beatsIn(28.3, 34.5)) if (beatAt(t0).b % 2 === 0) { hop('S', t0, 30, .3); hop('M', t0 + .05, 28, .3); }
for (const t0 of beatsIn(57.8, 65.9)) if (beatAt(t0).b % 2 === 0) { hop('S', t0, 30, .3); hop('M', t0 + .05, 28, .3); }
function hopState(w, t) { let lift = 0, sq = 0, arm = 0;
  for (const [t0, h, air] of HOPS[w]) { const d = t - t0;
    if (d > -.15 && d < 0) { const k = (d + .15) / .15; sq += .09 * Math.sin(k * Math.PI / 2); arm -= 14 * k; }
    else if (d >= 0 && d < air) { const k = d / air; lift += h * 4 * k * (1 - k); sq -= .08 * (1 - Math.abs(2 * k - 1)); arm += 32 * Math.sin(k * Math.PI); }
    else if (d >= air && d < air + .26) { const k = (d - air) / .26; sq += .16 * Math.exp(-k * 4) * Math.cos(k * 5); } }
  return { lift, sq, arm }; }

// ---------- الطفلان ----------
const CX = { S: 370, M: 720 }, FOOT = 1712, BASE = { S: -170, M: 170 };
const SHO = { S: { L: [282, 1205], R: [462, 1205] }, M: { L: [642, 1212], R: [798, 1212] } }, NECK = { S: [370, 1150], M: [720, 1150] };
const HELD = { S: mk('g', { opacity: 0 }, $('SaR'), `<circle cx="492" cy="1428" r="30" fill="url(#clayR)" stroke="${INK}" stroke-width="5"/><ellipse cx="482" cy="1418" rx="8" ry="5" fill="#fff" opacity=".7"/>`),
               M: mk('g', { opacity: 0 }, $('MaL'), `<circle cx="610" cy="1412" r="28" fill="url(#clayG)" stroke="${INK}" stroke-width="5"/><ellipse cx="600" cy="1402" rx="8" ry="5" fill="#fff" opacity=".7"/>`) };
function mouth(who, open) { const [x0, x1, y] = who === 'S' ? [318, 424, 995] : [676, 764, 1002], cx = (x0 + x1) / 2, w = (x1 - x0) / 2, lo = y + 28 + open * 50;
  $(who + 'M').setAttribute('d', `M${x0} ${y} Q ${cx} ${lo + 10} ${x1} ${y} Q ${cx} ${y + 14 - open * 6} ${x0} ${y} Z`);
  $(who + 'T').setAttribute('d', open > .2 ? `M${cx - w * .5} ${lo - 8} Q ${cx} ${lo - 22 - open * 8} ${cx + w * .5} ${lo - 8} Q ${cx} ${lo + 2} ${cx - w * .5} ${lo - 8} Z` : ''); }
function blinkK(t, seed) { const per = 3.2 + seeded(seed) * .9, ph = ((t + seeded(seed, 2) * per) % per);
  if (ph < .11) return 1 - .92 * sm(ph / .11); if (ph < .15) return .08; if (ph < .34) return .08 + .92 * eout((ph - .15) / .19); return 1; }
const outerOf = w => w === 'S' ? 'L' : 'R', innerOf = w => w === 'S' ? 'R' : 'L', toC = w => w === 'S' ? 1 : -1;
function groove(who, t, kind) { const { b, p } = beatAt(t), q = ((b % 8) + 8) % 8, ph = b + p, d = toC(who), o = outerOf(who), n = innerOf(who), r = {};
  switch (kind) {
    case 'sway': { const s = Math.sin(ph * Math.PI / 2); r.x = s * 24; r.lean = s * 4; r[o] = 20 + s * 10; r[n] = 14 - s * 8; r.tilt = s * 4; r.lift = 9 * Math.abs(Math.sin(ph * Math.PI)); break; }
    case 'bounce': { const s = Math.sin(ph * Math.PI); r.lift = 20 * Math.abs(s); r.L = 32 + 28 * s; r.R = 28 - 26 * s; r.tilt = s * 3; r.mo = .5; break; }
    case 'clap': { const c = q % 2 === 1 ? Math.max(0, 1 - p * 3) : (p > .8 ? (p - .8) * 5 : 0); r.L = lerp(55, -44, c); r.R = lerp(50, -44, c); r.mo = .6; r.lift = 8 * c; break; }
    case 'side': { const s = Math.sin(ph / 8 * TAU); r.x = s * 64; r.L = 40 + s * 30; r.R = 40 - s * 30; r.lean = s * 6; r.tilt = s * 6; r.mo = .45; break; }
    case 'rainbow': { const s = Math.sin(ph / 4 * Math.PI); r.L = 112 + s * 14; r.R = 110 - s * 14; r.lean = s * 7; r.mo = .55; break; }
    case 'windmill': { const w = ph / 2 * TAU; r.L = 80 + Math.sin(w) * 60; r.R = 80 + Math.sin(w + Math.PI) * 60; r.tilt = Math.sin(w) * 5; r.mo = .6; break; }
    case 'disco': { const up = q % 2 === 0; r[o] = up ? 118 : 40; r[n] = up ? -10 : 30; r.x = (up ? 16 : -16) * d; r.lean = up ? -5 * d : 5 * d; r.mo = .5; break; }
  } return r; }
const PO = {
  groove: (w, t) => { const S = ['sway', 'bounce', 'sway', 'clap'], { b } = beatAt(t); return { ...groove(w, t, S[(Math.floor(b / 4) % 4 + 4) % 4]), look: Math.sin(t * .7 + (w === 'S' ? 0 : 2)) * .5 }; },
  lookTree: (w, t) => { const o = outerOf(w); return { [o]: 104 + 15 * Math.sin(t * TAU / .8), [innerOf(w)]: 8, look: toC(w) * .6, lookY: -1, tilt: -6 * toC(w), mo: .55 }; },
  watchDrop: (w, t) => ({ L: 40, R: 40, look: toC(w), lookY: lerp(-1, .6, sm(seg(t, 7.6, 8.3))), mo: .8, lean: -4 * toC(w) }),
  happy: (w, t) => ({ L: 70 + 8 * Math.sin(t * 9), R: 66 - 8 * Math.sin(t * 9), look: toC(w) * .8, lookY: .5, mo: .8 }),
  walk: (w, t) => { const ph = t / (PER * 2) * TAU; return { L: 22 + 22 * Math.sin(ph), R: 22 - 22 * Math.sin(ph), lift: 16 * Math.abs(Math.sin(ph)), tilt: 4 * Math.sin(ph), lean: 3, look: (camX(t + .1) > camX(t) ? -1 : 1) * .8, mo: .4 }; },
  point: (w, t) => ({ [innerOf(w)]: 72 + 4 * Math.sin(t * 8), [outerOf(w)]: 14, look: toC(w) * .6, lookY: .7, tilt: 6 * toC(w), mo: .9, lean: 4 * toC(w) }),
  cheer: (w, t) => ({ L: 116 + 8 * Math.sin(t * 10), R: 112 - 8 * Math.sin(t * 10), mo: .95, look: toC(w) * .5, lookY: .6 }),
  invite: (w, t) => { const { b, p } = beatAt(t), s = Math.sin((b + p) * Math.PI); return { L: 78 + 20 * s, R: 74 - 20 * s, lean: -4, tilt: 5 * s, look: 0, mo: .75 }; },
  eat: (w, t) => { const ch = Math.abs(Math.sin(t * TAU / .42)); return { [innerOf(w)]: 104 + 4 * ch, [outerOf(w)]: -18, tilt: 9 * toC(w), look: toC(w) * .4, mo: .1 + .75 * ch, held: 1 }; },
  belly: (w, t) => { const s = Math.sin(t * TAU / .9); return { L: -34 + 8 * s, R: -36 - 8 * s, lean: 3 * s, tilt: 7 * s, mo: .7, look: 0 }; },
  yummy: (w, t) => ({ L: 64 + 10 * Math.sin(t * 14), R: 60 - 10 * Math.sin(t * 14), tilt: 10 * Math.sin(t * 3), mo: .95, look: 0, lookY: -.6 }),
  chorus: (w, t) => { const S = ['bounce', 'clap', 'side', 'rainbow', 'bounce', 'windmill', 'disco', 'clap'], { b } = beatAt(t); return { ...groove(w, t, S[(Math.floor(b / 4) % 8 + 8) % 8]), look: toC(w) * .4, lookY: .4 }; },
  steps: (w, t) => { const { b, p } = beatAt(t), dir = Math.floor(b / 2) % 2 ? 1 : -1, k = sm(((b % 2) + p) / 2); return { x: dir * lerp(-50, 50, k), L: 46 + 18 * Math.sin((b + p) * Math.PI), R: 44 - 18 * Math.sin((b + p) * Math.PI), lean: dir * 6, tilt: dir * 5, mo: .6 }; },
  spin: (w, t) => ({ sp: sm(seg(t, 39.95, 41.45)) * TAU * toC(w), L: 80, R: 80, mo: .7 }),
  watch: (w, t) => { let c = 0; for (const [a] of BJ) c = Math.max(c, Math.max(0, 1 - Math.abs(t - a - .7) * 4)); return { L: lerp(50, -46, c), R: lerp(46, -46, c), look: toC(w) * .7, lookY: 1, mo: .6 + .3 * c, tilt: 6 * toC(w) }; },
  watchBowl: (w, t) => { let c = 0; for (const a of APTOS) c = Math.max(c, Math.max(0, 1 - Math.abs(t - a - .55) * 4)); return { L: lerp(36, -46, c), R: lerp(34, -46, c), look: toC(w) * .9, lookY: -.2, mo: .5 + .4 * c, tilt: 7 * toC(w) }; },
  colors: (w, t) => { const which = t < 66.7 ? 0 : t < 67.6 ? 1 : 2, s = (which % 2 ? 1 : -1) * toC(w); return { L: 118 + 10 * s, R: 112 - 10 * s, lean: 6 * s, tilt: 8 * s, mo: .95, look: 0 }; },
  finale: (w, t) => ({ L: 120 + 6 * Math.sin(t * 8), R: 116 - 6 * Math.sin(t * 8), mo: .95, look: 0, lookY: -.3 }),
};
const APTOS = [50.8, 51.65, 52.5];   // تفاح عادي يطير من الشجرة إلى الوعاء
const SEGS = [[0, 'groove'], [2.0, 'lookTree'], [7.35, 'watchDrop'], [8.3, 'happy'], [9.1, 'walk'], [10.4, 'point'], [11.2, 'walk'], [12.65, 'cheer'],
  [13.5, 'invite'], [14.0, 'walk'], [15.35, 'groove'], [21.4, 'eat'], [25.6, 'belly'], [27.0, 'yummy'], [28.3, 'chorus'], [34.6, 'point'], [35.6, 'belly'],
  [36.75, 'steps'], [39.9, 'spin'], [41.5, 'groove'], [43.8, 'watch'], [50.2, 'watchBowl'], [53.3, 'eat'], [57.7, 'chorus'], [66.0, 'colors'], [70.2, 'finale']];
const REST = { x: 0, lift: 0, lean: 0, tilt: 0, look: 0, lookY: 0, mo: .32, L: 10, R: 10, sp: 0, held: 0 };
const raw = (w, t, i) => ({ ...REST, ...PO[SEGS[i][1]](w, t) });
function blended(w, t) { let i = 0; while (i < SEGS.length - 1 && SEGS[i + 1][0] <= t) i++;
  const cur = raw(w, t, i), k = i > 0 ? sm(seg(t, SEGS[i][0], SEGS[i][0] + .35)) : 1; if (k >= 1) return cur;
  const prev = raw(w, t, i - 1), o = {}; for (const key in cur) o[key] = lerp(prev[key], cur[key], k); return o; }
function pose(w, t) { const s = w === 'S' ? 0 : 1, a = blended(w, t), h = hopState(w, t), late = blended(w, t - .11), la = blended(w, t - .09);
  a.breath = .011 * wave(t, 2.6, s * .37); a.x += 5 * wave(t, 4.6, s * .5); a.tilt += 2 * wave(t, 4.4, .2 + s * .3) - .45 * late.lean;
  a.L += 3.5 * wave(t, 3.0, s * .4) + 2 * wave(t, 1.8, .3) + .45 * (la.L - a.L) + h.arm * .6;
  a.R += 3 * wave(t, 2.7, .55 + s * .2) + 2 * wave(t, 2.1, .1) + .45 * (la.R - a.R) + h.arm * .5;
  a.lift += h.lift; a.sq = h.sq; return a; }
function placeChar(w, t) { const a = pose(w, t), cx = CX[w], c = Math.cos(a.sp), sy = 1 - a.sq + a.breath, sx = (Math.abs(c) < .08 ? .08 * Math.sign(c || 1) : c) / Math.pow(sy, .6), X = BASE[w] + a.x;
  $(w).setAttribute('transform', `translate(${X.toFixed(1)} ${(-a.lift).toFixed(1)}) translate(${cx} ${FOOT}) rotate(${a.lean.toFixed(2)}) scale(${sx.toFixed(3)} ${sy.toFixed(3)}) translate(${-cx} ${-FOOT})`);
  const sh = $('sh' + w), shk = Math.max(.35, 1 - a.lift / 260); sh.setAttribute('cx', (cx + X).toFixed(1)); sh.setAttribute('rx', ((w === 'S' ? 170 : 160) * shk).toFixed(1)); sh.setAttribute('opacity', shk.toFixed(2));
  $(w + 'aL').setAttribute('transform', `rotate(${(10 + a.L).toFixed(1)} ${SHO[w].L[0]} ${SHO[w].L[1]})`);
  $(w + 'aR').setAttribute('transform', `rotate(${(-(10 + a.R)).toFixed(1)} ${SHO[w].R[0]} ${SHO[w].R[1]})`);
  $(w + 'H').setAttribute('transform', `rotate(${a.tilt.toFixed(1)} ${NECK[w][0]} ${NECK[w][1]})`);
  const bl = blinkK(t, w === 'S' ? 3 : 8), ey = w === 'S' ? 900 : 910;
  $(w + 'E').setAttribute('transform', `translate(0 ${ey}) scale(1 ${bl.toFixed(3)}) translate(0 ${-ey})`);
  $(w + 'P').setAttribute('transform', `translate(${(a.look * 14).toFixed(1)} ${(a.lookY * 8).toFixed(1)})`);
  mouth(w, a.mo); HELD[w].setAttribute('opacity', clamp(a.held * 1.6 - .3).toFixed(2)); }

// ---------- رسم التفاحات الصديقات ----------
function placeFriend(f, t) {
  const i = f.i, vis = APPEAR[i] < 0 ? 1 : sm(seg(t, APPEAR[i], APPEAR[i] + .3));
  if (vis <= 0) { f.g.setAttribute('opacity', 0); return; }
  const p = friendPos(i, t), h = hopState(f.k, t), late = hopState(f.k, t - .1);
  const sy = 1 - h.sq + .02 * wave(t, 1.9, i * .3), sx = 1 / Math.pow(sy, .6), y = p.y - p.arc - h.lift;
  const onTree = i === 0 && t < 7.6, sc = (onTree ? .75 : FS) * (.9 + .1 * vis), swayA = 5 * wave(t, 2.2, i * .4) + (onTree ? 6 * wave(t, 1.4) : 0);
  f.g.setAttribute('opacity', vis.toFixed(2));
  f.g.setAttribute('transform', `translate(${p.x.toFixed(1)} ${y.toFixed(1)}) scale(${sc.toFixed(3)})`);
  f.b.setAttribute('transform', `rotate(${swayA.toFixed(1)} 0 -60) scale(${sx.toFixed(3)} ${sy.toFixed(3)})`);
  const shk = Math.max(.3, 1 - (p.arc + h.lift) / 260); f.sh.setAttribute('transform', `translate(0 ${(p.arc + h.lift).toFixed(1)}) scale(${shk.toFixed(2)} 1)`); f.sh.setAttribute('opacity', onTree || (t > BJ[i][1] && t < BACK) ? 0 : shk.toFixed(2));
  f.leaf.setAttribute('transform', `rotate(${(clamp((late.lift - h.lift) / 30, -1, 1) * 20 + 8 * wave(t, 1.3, i * .2)).toFixed(1)} 14 -146)`);
  const wake = i === 0 ? sm(seg(t, 2.2, 2.6)) : 1, bl = Math.min(wake < 1 ? .08 + .92 * wake : 1, blinkK(t, 20 + i));
  f.eyes.setAttribute('transform', `translate(0 -72) scale(1 ${bl.toFixed(3)}) translate(0 72)`);
  const lk = Math.sin(t * .9 + i * 2) * 5; f.pup.setAttribute('transform', `translate(${lk.toFixed(1)} 0)`);
  const open = clamp(h.lift / 80) * .8 + (t > 13.5 && t < 15.4 ? .5 : 0) + (t > 66 ? .6 : 0);
  f.mouth.setAttribute('d', open > .15 ? `M-17 -46 Q 0 ${-46 + 26 * Math.min(1, open)} 17 -46 Q 0 -40 -17 -46 Z` : 'M-17 -46 Q 0 -32 17 -46');
  f.mouth.setAttribute('fill', open > .15 ? '#7a1f2a' : 'none');
}

// ---------- مؤثرات: رشّ البركة، قصاصات الألوان، تفاح يتساقط ----------
const BURST = [['#e8343c', 66.18, 0], ['#f6c93a', 66.78, 1], ['#7cc441', 67.94, 2]].map(([c, t0, i]) => ({ c, t0, i, parts: [...Array(16)].map((_, k) => mk('circle', { r: 9 + seeded(k, i) * 9, fill: c, stroke: INK, 'stroke-width': 3, opacity: 0 }, 'fx')) }));
const CB = [44.3, 46.35, 48.4].map((t0, i) => ({ t0: t0 + .62, i, parts: [...Array(14)].map((_, k) => mk('circle', { r: 8 + seeded(k, i + 5) * 8, fill: BASK[i].c, stroke: INK, 'stroke-width': 3, opacity: 0 }, 'fx')) }));
const RAIN = [...Array(22)].map((_, k) => mk('g', { opacity: 0 }, 'fx', `<circle r="26" fill="url(${['#clayR', '#clayY', '#clayG'][k % 3]})" stroke="${INK}" stroke-width="4"/><ellipse cx="-8" cy="-9" rx="7" ry="4" fill="#fff" opacity=".7"/>`));
function burst(parts, x0, y0, t, t0, spread = 340) { parts.forEach((c, k) => { const u = (t - t0) / .9; if (u < 0 || u > 1) { c.setAttribute('opacity', 0); return; }
  const a = -Math.PI / 2 + (seeded(k, 9) - .5) * 2.6, v = spread * (.6 + seeded(k, 4) * .6); c.setAttribute('cx', (x0 + Math.cos(a) * v * eout(u)).toFixed(1)); c.setAttribute('cy', (y0 + Math.sin(a) * v * eout(u) + 380 * u * u).toFixed(1)); c.setAttribute('opacity', (u < .75 ? 1 : (1 - u) * 4).toFixed(2)); }); }

function seek(t) {
  const cx = camX(t), drift = 14 * Math.sin(t * TAU / 19);
  $('cam').setAttribute('transform', `translate(540 1560) scale(.8) translate(${(-540 + drift).toFixed(1)} -1560)`);
  $('world').setAttribute('transform', `translate(${cx.toFixed(1)} 0)`); $('far').setAttribute('transform', `translate(${(cx * .4).toFixed(1)} 0)`);
  const ss = sm(seg(t, 57.6, 60.5)); $('sunset').setAttribute('opacity', (ss * .32).toFixed(3));
  $('sk0').setAttribute('stop-color', ss > 0 ? `rgb(${Math.round(lerp(143, 255, ss))},${Math.round(lerp(208, 168, ss))},${Math.round(lerp(242, 120, ss))})` : '#8fd0f2');
  sun.setAttribute('transform', `translate(${(860 + cx * .1).toFixed(1)} ${(300 + 380 * ss + 6 * wave(t, 5)).toFixed(1)})`);
  CLOUDS.forEach(([g, x, y, s, i]) => { const xx = ((x + t * (8 + i * 3) + cx * .15 + 4000) % 1600) - 250; g.setAttribute('transform', `translate(${xx.toFixed(1)} ${(y + 6 * wave(t, 6, i * .3)).toFixed(1)}) scale(${s})`); });
  const { b, p } = beatAt(t), pulse = Math.exp(-p * 5);
  SUNF.forEach(([g, x, y, s, i]) => { const peek = Math.abs(x + 860 - 0) < 200 && t > 10.3 && t < 11.2 ? 8 * Math.sin((t - 10.3) * 14) : 0;
    g.setAttribute('transform', `translate(${x} ${y}) rotate(${(3 * wave(t, 3 + seeded(i) * 2, seeded(i, 1)) + peek).toFixed(2)}) scale(${(s * (1 + (b % 2 === i % 2 ? pulse : 0) * .03)).toFixed(3)})`); });
  SPLASH.forEach((c, k) => { const u = (t - 12.62) / .8; if (u < 0 || u > 1) { c.setAttribute('opacity', 0); return; } const a = -Math.PI / 2 + (seeded(k, 3) - .5) * 2.4, v = 220 + seeded(k) * 180;
    c.setAttribute('cx', (2000 + Math.cos(a) * v * u).toFixed(1)); c.setAttribute('cy', (1640 + Math.sin(a) * v * u + 500 * u * u).toFixed(1)); c.setAttribute('opacity', (1 - u).toFixed(2)); });
  // بساط النزهة يُفرد من اليسار
  const bk = eout(seg(t, 15.4, 16.2)) * (1 - sm(seg(t, 36.4, 36.9))); blanket.setAttribute('opacity', bk > .01 ? 1 : 0);
  blanket.setAttribute('transform', `translate(${(60 + 480 * bk).toFixed(1)} 1790) scale(${Math.max(.01, bk).toFixed(3)} 1)`);
  // السلال تنزلق من الأسفل
  BASK.forEach((k, i) => { const u = eout(seg(t, 43.6 + i * .1, 44.2 + i * .1)) * (1 - sm(seg(t, 50.9, 51.5))), y = 1945 + (1 - u) * 400, sq = BJ[i][1] <= t && t < BJ[i][1] + .3 ? .12 * Math.exp(-(t - BJ[i][1]) * 10) : 0;
    for (const g of [k.back, k.front]) { g.setAttribute('opacity', u > .01 ? 1 : 0); g.setAttribute('transform', `translate(${k.x} ${y.toFixed(1)}) scale(${(1 + sq).toFixed(3)} ${(1 - sq).toFixed(3)})`); } });
  // طاولة الجدّة تدخل من اليمين وتخرج يساراً، والتفاح يطير إليها
  const tin = eout(seg(t, 50.1, 50.8)), tout = sm(seg(t, 57.3, 58.1)), tx = lerp(1500, 540, tin) - 1100 * tout;
  table.setAttribute('opacity', t > 50.1 && t < 58.1 ? 1 : 0); table.setAttribute('transform', `translate(${tx.toFixed(1)} 1660)`);
  BOWLAP.forEach((g, i) => { const t0 = APTOS[i], u = seg(t, t0, t0 + .55); if (t < t0 || t > 58.1) { g.setAttribute('opacity', 0); return; }
    const [sx0, sy0] = [[470, 760], [620, 820], [380, 960]][i], x = lerp(sx0, tx - 50 + i * 50, u), y = lerp(sy0, 1660 - 300 - (i === 1 ? 26 : 0), u) - 260 * Math.sin(u * Math.PI);
    g.setAttribute('opacity', 1); g.setAttribute('transform', `translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${(u * 300).toFixed(1)})`); });
  placeChar('S', t); placeChar('M', t); FR.forEach(f => placeFriend(f, t));
  CB.forEach(c => burst(c.parts, BASK[c.i].x, 1840, t, c.t0, 260));
  BURST.forEach(c => { const p = friendPos(c.i, t); burst(c.parts, p.x, p.y - 110, t, c.t0, 380); });
  RAIN.forEach((g, k) => { const t0 = 70.3 + seeded(k, 2) * 2.6, u = (t - t0) / 2.2; if (u < 0) { g.setAttribute('opacity', 0); return; }
    g.setAttribute('opacity', 1); g.setAttribute('transform', `translate(${(seeded(k) * 1300 - 110).toFixed(1)} ${(-420 + u * 2500).toFixed(1)}) rotate(${(u * 360 * (seeded(k, 5) - .5)).toFixed(1)})`); });
  return true;
}
window.seek = seek; window.DURATION = DUR; window.engineReady = Promise.resolve(true); seek(0);
