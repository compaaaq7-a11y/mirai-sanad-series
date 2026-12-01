// «نَطّة الأرنب» — رقصة سند وميراي #3 على أغنية المستخدم (Gemini، 123 نبضة، ~106 ث).
// كل حركة على كلمتها (Whisper) أو نبضتها (librosa). مبادئ الحركة الحيّة: وضعيات تنساب (مزج 0.35 ث، لا توقّف)،
// طبقة خمول دائمة (تنفّس، تمايل، ميل رأس)، تأخّر الأطراف عن الجسم، قفزة = انحناء ← تمدّد ← قوس ← ارتطام مع حفظ الحجم،
// ظلّ يتنفّس مع الارتفاع، يسار ويمين غير متماثلين، رمش 110/40/190 مللي ثانية. بلا كلام ولا كتابة.
const $ = id => document.getElementById(id), NS = 'http://www.w3.org/2000/svg';
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sm = p => { p = clamp(p); return p * p * (3 - 2 * p); };
const lerp = (a, b, p) => a + (b - a) * p, seg = (t, a, b) => clamp((t - a) / (b - a)), TAU = Math.PI * 2;
const eout = p => 1 - Math.pow(1 - clamp(p), 3), wave = (t, per, ph = 0) => Math.sin((t / per + ph) * TAU);
const seeded = (i, k = 0) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
const mk = (tag, attrs, parent, html) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (html) e.innerHTML = html; (typeof parent === 'string' ? $(parent) : parent).appendChild(e); return e; };
const B = AN.beats, PER = 60 / AN.tempo, DUR = 106.0, INK = '#3a2416';
function beatAt(t) { if (t < B[0]) return { b: Math.floor((t - B[0]) / PER), p: (((t - B[0]) / PER) % 1 + 1) % 1 };
  if (t >= B[B.length - 1]) { const k = (t - B[B.length - 1]) / PER; return { b: B.length - 1 + Math.floor(k), p: k % 1 }; }
  let lo = 0, hi = B.length - 1; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (B[m] <= t) lo = m; else hi = m - 1; }
  return { b: lo, p: (t - B[lo]) / (B[lo + 1] - B[lo]) }; }
const beatTime = i => i < B.length ? B[i] : B[B.length - 1] + (i - B.length + 1) * PER;
const nb = x => { let best = B[0]; for (const b of B) if (Math.abs(b - x) < Math.abs(best - x)) best = b; return Math.abs(best - x) < .3 ? best : x; };

// ---------- توقيت الأغنية (من الكلمات) ----------
const W = { hey: 1.56, sL: [15.76, 19.4], mL: [19.42, 23.4], dum: [23.5, 24.2], who: [24.86, 26.5], emerge: 26.6, small: 28.36, came: 29.28,
  ch1: 30.52, ch2: 62.96, v2: 44.8, brk: [75.6, 89.5], fin: 89.58, end: 104.6 };
// اللازمة: [نطّة، نطّتان، صفقة، هيّا يا أطفال، نقفز مثل الأرنب، سند وميراي معاً]
const CH = [[30.52, 32.74, 33.48, 34.2, 37.22, 39.62, 44.6], [62.96, 64.36, 65.28, 65.92, 69.1, 71.36, 75.5]];
const TK = c => [nb(c[0] + .6), nb(c[1] + .6)];   // القفزة في الوقفة بعد الكلمة
// القفزات: [وقت الإقلاع، الارتفاع، مدة الطيران] — الأرنب أولاً ثم الطفلان بعد نصف نبضة
const HOPS = { R: [], S: [], M: [] };
function addHop(who, t0, h, air = .42) { HOPS[who].push([t0, h, air]); }
for (const c of CH) { for (const t0 of TK(c)) { addHop('R', t0, 170); addHop('S', t0 + PER / 2, 150); addHop('M', t0 + PER / 2 + .04, 140); }
  for (let i = 0; i < 4; i++) { const t0 = nb(c[4] + i * PER * 1.0 + .05); addHop('R', t0, 110, .36); addHop('S', t0 + .06, 95, .36); addHop('M', t0 + .1, 90, .36); } }
for (let i = 0; i < 4; i++) { const t0 = nb(56.95 + i * PER * 2); addHop('S', t0, 60, .32); addHop('M', t0 + .05, 55, .32); addHop('R', t0 - .04, 80, .34); }   // «مثل أرنبٍ صغير»
addHop('S', W.emerge + .25, 70, .36); addHop('M', W.emerge + .3, 65, .36);   // قفزة مفاجأة للخلف
addHop('R', 27.6, 150, .5);   // الأرنب يقفز من الجحر إلى الأمام
for (let i = 0; i < 3; i++) { const t0 = nb(98.3 + i * PER * 2); addHop('S', t0, 120); addHop('M', t0 + .05, 115); addHop('R', t0 - .05, 150); }   // قفزات الختام
for (let b = 0; b < B.length; b++) { const t = B[b]; if (t > W.brk[0] && t < W.brk[1] && b % 4 === 0) { addHop('R', t, 120, .38); } }   // الأرنب يقفز في الاستراحة
function hopState(who, t) {   // ارتفاع + انضغاط (+ = قصير عريض) + سرعة
  let lift = 0, sq = 0, arm = 0;
  for (const [t0, h, air] of HOPS[who]) {
    const d = t - t0;
    if (d > -.16 && d < 0) { const k = (d + .16) / .16; sq += .09 * Math.sin(k * Math.PI / 2); arm -= 15 * k; }        // انحناء التحضير
    else if (d >= 0 && d < air) { const k = d / air; lift += h * 4 * k * (1 - k); sq -= .08 * (1 - Math.abs(2 * k - 1)); arm += 35 * Math.sin(k * Math.PI); }   // طيران بتمدّد
    else if (d >= air && d < air + .26) { const k = (d - air) / .26; sq += .17 * Math.exp(-k * 4) * Math.cos(k * 5); }   // ارتطام وتجاوز واحد
  }
  return { lift, sq, arm };
}

// ---------- المشهد: حديقة اللبّاد ----------
const stitch = (c = '#fff', o = .7) => `stroke="${c}" stroke-opacity="${o}" stroke-width="4" stroke-dasharray="10 9" fill="none" stroke-linecap="round"`;
// شمس لبّاد بزرّين
$('skyL').innerHTML = `<g id="sunG" transform="translate(860 300)"><g id="rays">${[...Array(12)].map((_, i) => `<path d="M0 -150 L18 -205 L-18 -205Z" fill="#ffcf4a" transform="rotate(${i * 30})" stroke="${INK}" stroke-width="5" stroke-linejoin="round"/>`).join('')}</g>
  <circle r="120" fill="#ffd95a" stroke="${INK}" stroke-width="6"/><circle r="100" ${stitch('#c98a1a', .8)}/>
  <circle cx="-34" cy="-14" r="13" fill="${INK}"/><circle cx="34" cy="-14" r="13" fill="${INK}"/><path d="M-36 26 Q 0 56 36 26" stroke="${INK}" stroke-width="7" fill="none" stroke-linecap="round"/>
  <circle cx="-64" cy="18" r="16" fill="#ff9a7a" opacity=".6"/><circle cx="64" cy="18" r="16" fill="#ff9a7a" opacity=".6"/></g>`;
const CLOUDS = [[150, 260, 1.05], [520, 170, .8], [330, 520, .7], [980, 600, .85]].map(([x, y, s], i) =>
  [mk('g', {}, 'skyL', `<path d="M-130 30 Q -150 -30 -80 -40 Q -60 -100 10 -80 Q 60 -120 110 -60 Q 170 -50 150 30 Z" fill="#fffdf6" stroke="${INK}" stroke-width="6" stroke-linejoin="round"/><path d="M-112 18 Q -126 -22 -74 -28 Q -54 -82 8 -64 Q 56 -100 100 -48 Q 148 -40 132 18" ${stitch('#b9d3da', .9)}/>`), x, y, s, i]);
// تلال لبّاد بثلاث طبقات (غرز على الحافة) — تتحرك مع الكاميرا بعمق مختلف
const HILLS = [['#9fd37a', 1240, .25, 'M-300 1300 Q 0 1080 300 1230 Q 560 1100 820 1210 Q 1060 1080 1400 1260 V2000 H-300Z'],
  ['#7cc25e', 1400, .5, 'M-300 1440 Q 80 1260 460 1400 Q 760 1300 1100 1380 Q 1260 1340 1400 1400 V2000 H-300Z'],
  ['#5fae49', 1580, .8, 'M-300 1600 Q 200 1500 540 1580 Q 880 1500 1400 1600 V2200 H-300Z']].map(([c, y, d, p]) =>
  [mk('g', {}, 'hills', `<path d="${p}" fill="${c}" stroke="${INK}" stroke-width="6"/><path d="${p}" transform="translate(0 22)" ${stitch('#fff', .45)} clip-path="none"/>`), d]);
// جزر وزهور لبّاد (أزرار في المنتصف)
const FCOL = ['#ff7aa2', '#ffd23f', '#a98bff', '#ff9f5a', '#7fd0ff'];
function flower(i, x, y, s) { const c = FCOL[i % 5];
  return `<g transform="translate(${x} ${y}) scale(${s})"><path d="M0 0 Q 6 -50 0 -95" stroke="#3f8a35" stroke-width="9" fill="none"/><ellipse cx="14" cy="-40" rx="18" ry="8" fill="#5fae49" stroke="${INK}" stroke-width="3" transform="rotate(-30 14 -40)"/>
  <g transform="translate(0 -100)">${[0, 72, 144, 216, 288].map(a => `<ellipse cx="0" cy="-24" rx="15" ry="22" fill="${c}" stroke="${INK}" stroke-width="4" transform="rotate(${a})"/>`).join('')}<circle r="14" fill="#fff4c9" stroke="${INK}" stroke-width="4"/><circle cx="-4" cy="-3" r="2.6" fill="${INK}"/><circle cx="4" cy="3" r="2.6" fill="${INK}"/></g></g>`; }
const carrot = (x, y, s) => `<g transform="translate(${x} ${y}) scale(${s})"><path d="M-6 -40 Q -26 -80 -10 -90 M0 -40 Q 0 -95 10 -100 M6 -40 Q 28 -78 16 -90" stroke="#3f8a35" stroke-width="10" fill="none" stroke-linecap="round"/><ellipse cx="0" cy="-34" rx="26" ry="12" fill="#ff8a2a" stroke="${INK}" stroke-width="5"/></g>`;
const FL = [];
[[60, 1560, .9], [190, 1610, .7], [930, 1560, .85], [1030, 1620, .75], [300, 1650, .6], [800, 1640, .65]].forEach(([x, y, s], i) => FL.push([mk('g', {}, 'flowersBack', flower(i, 0, 0, s)), x, y, i]));
[[40, 1880, 1.25], [1040, 1870, 1.2], [170, 1960, 1.1], [910, 1960, 1.1]].forEach(([x, y, s], i) => FL.push([mk('g', {}, 'flowersFront', flower(i + 2, 0, 0, s)), x, y, i + 7]));
mk('g', {}, 'flowersBack', carrot(700, 1600, .8) + carrot(760, 1615, .7) + carrot(380, 1605, .75));
// تلّة الجحر
$('mound').innerHTML = `<g id="moundG"><ellipse cx="540" cy="1712" rx="150" ry="46" fill="#9a6a3e" stroke="${INK}" stroke-width="6"/><ellipse cx="540" cy="1712" rx="132" ry="34" ${stitch('#e8c79a', .7)}/>
  <ellipse cx="540" cy="1700" rx="90" ry="24" fill="#3b2617" stroke="${INK}" stroke-width="5"/></g>`;
const DIRT = [...Array(10)].map((_, i) => mk('circle', { r: 7 + seeded(i) * 6, fill: '#8a5a32', stroke: INK, 'stroke-width': 3, opacity: 0 }, 'mound'));
const THUMPS = [12.05, 14.0, nb(17.5), nb(21.56), nb(23.5), nb(24.2), nb(25.4), nb(26.0)];

// ---------- الأرنب (لبّاد أبيض، منشأه عند القدمين) ----------
function bunnySVG(id) {
  return `<g id="${id}">
  <ellipse cx="-36" cy="-8" rx="36" ry="16" fill="#fbf8f2" stroke="${INK}" stroke-width="6"/><ellipse cx="36" cy="-8" rx="36" ry="16" fill="#fbf8f2" stroke="${INK}" stroke-width="6"/>
  <ellipse cx="0" cy="-88" rx="72" ry="86" fill="#f4efe6" stroke="${INK}" stroke-width="6"/><ellipse cx="0" cy="-78" rx="44" ry="56" fill="#fffdf8"/><ellipse cx="0" cy="-88" rx="62" ry="76" ${stitch('#cbbfae', .9)}/>
  <g id="${id}pL"><ellipse cx="-58" cy="-92" rx="17" ry="28" fill="#fbf8f2" stroke="${INK}" stroke-width="5" transform="rotate(14 -58 -92)"/></g>
  <g id="${id}pR"><ellipse cx="58" cy="-92" rx="17" ry="28" fill="#fbf8f2" stroke="${INK}" stroke-width="5" transform="rotate(-14 58 -92)"/></g>
  <g id="${id}H">
    <g id="${id}eL"><ellipse cx="-30" cy="-326" rx="24" ry="80" fill="#f4efe6" stroke="${INK}" stroke-width="6" transform="rotate(-10 -30 -326)"/><ellipse cx="-31" cy="-318" rx="11" ry="58" fill="#ffb3c4" transform="rotate(-10 -31 -318)"/></g>
    <g id="${id}eR"><ellipse cx="30" cy="-326" rx="24" ry="80" fill="#f4efe6" stroke="${INK}" stroke-width="6" transform="rotate(10 30 -326)"/><ellipse cx="31" cy="-318" rx="11" ry="58" fill="#ffb3c4" transform="rotate(10 31 -318)"/></g>
    <ellipse cx="0" cy="-206" rx="74" ry="62" fill="#fbf8f2" stroke="${INK}" stroke-width="6"/><ellipse cx="0" cy="-206" rx="64" ry="52" ${stitch('#cbbfae', .8)}/>
    <circle cx="-44" cy="-186" r="13" fill="#ff9fb0" opacity=".7"/><circle cx="44" cy="-186" r="13" fill="#ff9fb0" opacity=".7"/>
    <g id="${id}E"><g id="${id}P"><circle cx="-25" cy="-214" r="11" fill="${INK}"/><circle cx="25" cy="-214" r="11" fill="${INK}"/><circle cx="-21" cy="-218" r="4" fill="#fff"/><circle cx="29" cy="-218" r="4" fill="#fff"/></g></g>
    <ellipse cx="0" cy="-192" rx="9" ry="6.5" fill="#ff7a96" stroke="${INK}" stroke-width="3"/>
    <path id="${id}M" d="M-13 -180 Q -6 -170 0 -182 Q 6 -170 13 -180" stroke="${INK}" stroke-width="4" fill="none" stroke-linecap="round"/>
    <path d="M-30 -190 L-70 -196 M-30 -184 L-68 -178 M30 -190 L70 -196 M30 -184 L68 -178" stroke="${INK}" stroke-width="2.5" opacity=".7"/>
  </g></g>`; }
$('R').innerHTML = bunnySVG('Rb');
const MINI = [0, 1].map(i => { const g = mk('g', { opacity: 0 }, i ? 'bunniesBack' : 'bunniesFront', bunnySVG('mb' + i)); return g; });

// ---------- قطع الشخصيات ----------
const CX = { S: 370, M: 720 }, FOOT = 1712, BASE = { S: -170, M: 170 };
const SHO = { S: { L: [282, 1205], R: [462, 1205] }, M: { L: [642, 1212], R: [798, 1212] } }, NECK = { S: [370, 1150], M: [720, 1150] };
const HAND = { S: { L: [258, 1400], R: [488, 1400] }, M: { L: [614, 1385], R: [826, 1385] } };
// آذان أرنب لبّاد فوق رأسيهما («أذنان فوق الرأس»)
const EARS = {};
for (const [who, x, y] of [['S', 370, 790], ['M', 720, 800]]) {
  EARS[who] = mk('g', { opacity: 0 }, $(who + 'H'), [-1, 1].map(s => `<g class="ear" data-s="${s}"><ellipse cx="${x + s * 46}" cy="${y - 70}" rx="26" ry="74" fill="#fbf8f2" stroke="${INK}" stroke-width="6" transform="rotate(${s * 14} ${x + s * 46} ${y})"/><ellipse cx="${x + s * 46}" cy="${y - 66}" rx="12" ry="54" fill="#ffb3c4" transform="rotate(${s * 14} ${x + s * 46} ${y})"/></g>`).join('') + `<path d="M${x - 70} ${y + 8} Q ${x} ${y - 30} ${x + 70} ${y + 8}" stroke="#ff7aa2" stroke-width="12" fill="none" stroke-linecap="round"/>`);
}
function mouth(who, open) {
  const [x0, x1, y] = who === 'S' ? [318, 424, 995] : [676, 764, 1002], cx = (x0 + x1) / 2, w = (x1 - x0) / 2, lo = y + 28 + open * 50;
  $(who + 'M').setAttribute('d', `M${x0} ${y} Q ${cx} ${lo + 10} ${x1} ${y} Q ${cx} ${y + 14 - open * 6} ${x0} ${y} Z`);
  $(who + 'T').setAttribute('d', open > .2 ? `M${cx - w * .5} ${lo - 8} Q ${cx} ${lo - 22 - open * 8} ${cx + w * .5} ${lo - 8} Q ${cx} ${lo + 2} ${cx - w * .5} ${lo - 8} Z` : '');
}
function blinkK(t, seed) {   // رمشة كل 3–4 ث: إغلاق 110، تثبيت 40، فتح 190 مللي ثانية
  const per = 3.3 + seeded(seed) * .8, ph = ((t + seeded(seed, 2) * per) % per);
  if (ph < .11) return 1 - .92 * sm(ph / .11); if (ph < .15) return .08; if (ph < .34) return .08 + .92 * eout((ph - .15) / .19); return 1;
}

// ---------- الوضعيات (up = رفع الذراع بالدرجات، 0 = متدلّية، سالب = نحو الأمام/الداخل) ----------
// كل دالة تعطي قنوات جزئية؛ والانتقال بين المقاطع مزج سلس 0.35 ث (لا قفز من وضعية لأخرى).
const outerOf = w => w === 'S' ? 'L' : 'R', innerOf = w => w === 'S' ? 'R' : 'L', toC = w => w === 'S' ? 1 : -1;
function groove(who, t, kind) {
  const { b, p } = beatAt(t), q = ((b % 8) + 8) % 8, ph = (b + p), d = toC(who), o = outerOf(who), n = innerOf(who), r = {};
  switch (kind) {
    case 'sway': { const s = Math.sin(ph * Math.PI / 2); r.x = s * 26; r.lean = s * 4; r[o] = 18 + s * 10; r[n] = 14 - s * 8; r.tilt = s * 4; r.lift = 10 * Math.abs(Math.sin(ph * Math.PI)); break; }
    case 'bounce': { const s = Math.sin(ph * Math.PI); r.lift = 22 * Math.abs(s); r.L = 30 + 30 * s; r.R = 26 - 28 * s; r.tilt = s * 3; r.mo = .45; break; }
    case 'clap': { const c = q % 2 === 1 ? Math.max(0, 1 - p * 3) : (p > .8 ? (p - .8) * 5 : 0); r.L = lerp(55, -44, c); r.R = lerp(50, -44, c); r.mo = .55; r.lift = 8 * c; break; }
    case 'side': { const s = Math.sin(ph / 8 * TAU); r.x = s * 70; r.L = 40 + s * 30; r.R = 40 - s * 30; r.lean = s * 6; r.tilt = s * 6; r.mo = .4; break; }
    case 'rainbow': { const s = Math.sin(ph / 4 * Math.PI); r.L = 118 + s * 16; r.R = 118 - s * 16; r.lean = s * 7; r.mo = .5; break; }
    case 'windmill': { const w = ph / 2 * TAU; r.L = 90 + Math.sin(w) * 70; r.R = 90 + Math.sin(w + Math.PI) * 70; r.tilt = Math.sin(w) * 5; r.mo = .6; break; }
    case 'disco': { const up = q % 2 === 0; r[o] = up ? 124 : 40; r[n] = up ? -10 : 30; r.x = (up ? 18 : -18) * d; r.lean = up ? -5 * d : 5 * d; r.mo = .45; break; }
    case 'spin': { r.sp = (q < 4 ? sm((q + p) / 4) : 1) * TAU * d; r.L = 80; r.R = 80; r.mo = .65; break; }
    case 'shoulders': { const s = Math.sin(ph * Math.PI); r.L = 20 + s * 14; r.R = 20 - s * 14; r.tilt = s * 8; r.x = s * 12; r.mo = .35; break; }
  }
  return r;
}
const WAVEHI = (who, t, amp = 1) => { const o = outerOf(who), r = {}; r[o] = 112 + 16 * Math.sin(t * TAU / .75) * amp; r[innerOf(who)] = 8; r.tilt = -5 * toC(who); r.mo = .6; return r; };
const P = {   // دوال المقاطع
  hello: (w, t) => ({ ...WAVEHI(w, t), look: 0 }),
  groove: (w, t) => { const seqI = ['sway', 'bounce', 'sway', 'clap', 'sway', 'shoulders', 'bounce', 'clap'], { b } = beatAt(t); return { ...groove(w, t, seqI[(Math.floor(b / 4) % 8 + 8) % 8]), look: Math.sin(t * .7 + (w === 'S' ? 0 : 2)) * .5 }; },
  listen: (w, t, me) => me ? { [outerOf(w)]: 0, [innerOf(w)]: 128, lean: 7 * toC(w), tilt: 12 * toC(w), look: toC(w), mo: .15 } : { ...groove(w, t, 'sway'), look: toC(w) * .7, mo: .3 },
  dum: (w, t) => ({ L: 25, R: 25, lean: 9 * toC(w), tilt: 6 * toC(w), look: toC(w), mo: .2 }),
  shrug: (w, t) => { const s = Math.sin((t - W.who[0]) * TAU / 1.1); return { L: 62 + 6 * s, R: 58 - 6 * s, tilt: 10 * s, look: toC(w) * .8, mo: .4, lean: 3 * toC(w) }; },
  surprise: (w, t) => { const k = seg(t, W.emerge, W.emerge + .35); return { L: 122 * eout(k), R: 118 * eout(k), lean: -9 * toC(w) * (1 - seg(t, W.small, W.small + .6)), look: toC(w), mo: lerp(.3, .95, eout(k)), x: -24 * toC(w) * eout(k) }; },
  smile: (w, t) => ({ L: 30 + 8 * Math.sin(t * 3), R: 26, look: toC(w), mo: .7, tilt: 7 * toC(w) }),
  clap: (w, t, t0) => { const c = Math.max(0, 1 - Math.abs(t - t0) * 5); return { L: lerp(60, -48, c), R: lerp(56, -48, c), mo: .7, lift: 0, look: 0 }; },
  invite: (w, t) => { const { b, p } = beatAt(t), s = Math.sin((b + p) * Math.PI), d = toC(w); return { L: 78 + 22 * s, R: 74 - 22 * s, lean: -4, tilt: 5 * s, look: 0, mo: .75, x: 10 * s * d }; },
  hopsP: (w, t) => ({ L: -20, R: -24, look: toC(w) * .5, mo: .8 }),
  together: (w, t) => { const s = Math.sin(t * TAU / (PER * 4)); return { x: 115 * toC(w), hold: 1, [outerOf(w)]: 52 + 26 * Math.sin(t * TAU / (PER * 2)), lean: s * 5, tilt: s * 6, look: -toC(w) * .4, mo: .7, sway: s }; },
  attention: (w, t) => ({ L: -2, R: -3, lean: 0, tilt: 0, look: 0, mo: .18, still: 1 }),
  armsUp: (w, t, t0) => { const k = sm(seg(t, t0, t0 + .9)), s = Math.sin(t * TAU / (PER * 4)) * k; return { L: 126 * k + 8 * s, R: 120 * k - 8 * s, lean: 4 * s, mo: lerp(.2, .65, k), look: 0 }; },
  ears: (w, t) => { const s = Math.sin(t * TAU / (PER * 2)); return { L: 116 + 8 * s, R: 112 - 8 * s, tilt: 7 * s, mo: .8, look: 0 }; },
  little: (w, t) => ({ L: -28, R: -30, mo: .8, look: toC(w) * .6 }),
  break: (w, t) => { const seqB = ['bounce', 'clap', 'side', 'rainbow', 'windmill', 'disco', 'spin', 'clap'], { b } = beatAt(t), i = Math.floor((b - beatAt(W.brk[0]).b) / 4); return { ...groove(w, t, seqB[((i % 8) + 8) % 8]), look: 0 }; },
  finale: (w, t) => { const k = seg(t, 103.1, 103.6); return { L: lerp(60, 128, eout(k)), R: lerp(60, 122, eout(k)), mo: .9, look: 0, lean: -3 }; },
};
// المقاطع: [بداية، دالة، معامل] — بالترتيب الزمني
const SEGS = [[0, 'groove'], [W.hey - .3, 'hello'], [3.6, 'groove'], [W.sL[0], 'listen', 'S'], [W.mL[0], 'listen', 'M'], [W.dum[0], 'dum'], [W.who[0], 'shrug'], [W.emerge, 'surprise'], [W.small + .1, 'smile']];
for (const c of CH) SEGS.push([c[0] - .2, 'hopsP'], [c[2] - .25, 'clap', c[2] + .05], [c[3] + .1, 'invite'], [c[4] - .15, 'hopsP'], [c[5], 'together'], [c[6] - .4, 'groove']);
SEGS.push([W.v2, 'attention'], [48.2, 'armsUp', 48.25], [52.85, 'ears'], [56.8, 'little'], [60.6, 'groove']);
SEGS.push([W.brk[0], 'break'], [W.fin, 'together'], [94.6, 'attention'], [98.0, 'hopsP'], [101.6, 'clap', 101.95], [102.3, 'finale']);
SEGS.sort((a, b) => a[0] - b[0]);
const REST = { x: 0, lift: 0, lean: 0, tilt: 0, look: 0, mo: .32, L: 10, R: 10, sp: 0, hold: 0, still: 0, sway: 0 };
function rawPose(who, t, i) { const [, fn, arg] = SEGS[i]; return { ...REST, ...P[fn](who, t, fn === 'listen' ? arg === who : arg) }; }
function blended(who, t) {
  let i = 0; while (i < SEGS.length - 1 && SEGS[i + 1][0] <= t) i++;
  const cur = rawPose(who, t, i), k = i > 0 ? sm(seg(t, SEGS[i][0], SEGS[i][0] + .35)) : 1;
  if (k >= 1) return cur; const prev = rawPose(who, t, i - 1), o = {};
  for (const key in cur) o[key] = lerp(prev[key], cur[key], k); return o;
}
// الوضعية النهائية = وضعية منسابة + خمول + تأخّر الأطراف + القفزات
function pose(who, t) {
  const s = who === 'S' ? 0 : 1, a = blended(who, t), h = hopState(who, t), idle = 1 - .7 * a.still;
  const late = blended(who, t - .11), lateArm = blended(who, t - .09);
  a.breath = .011 * wave(t, 2.6, s * .37) * idle;
  a.x += 5 * wave(t, 4.6, s * .5) * idle;
  a.tilt += 2 * wave(t, 4.4, .2 + s * .3) * idle - .45 * late.lean;          // الرأس يستقيم بعد ميل الجسم
  a.L += (3.5 * wave(t, 3.0, s * .4) + 2 * wave(t, 1.8, .3)) * idle + .45 * (lateArm.L - a.L) + h.arm * .6;
  a.R += (3 * wave(t, 2.7, .55 + s * .2) + 2 * wave(t, 2.1, .1)) * idle + .45 * (lateArm.R - a.R) + h.arm * .5;
  a.lift += h.lift; a.sq = h.sq; return a;
}
function placeChar(who, t) {
  const a = pose(who, t), cx = CX[who], c = Math.cos(a.sp), sy = 1 - a.sq + a.breath, sx = (Math.abs(c) < .08 ? .08 * Math.sign(c || 1) : c) / Math.pow(sy, .6), X = BASE[who] + a.x;
  $(who).setAttribute('transform', `translate(${X.toFixed(1)} ${(-a.lift).toFixed(1)}) translate(${cx} ${FOOT}) rotate(${a.lean.toFixed(2)}) scale(${sx.toFixed(3)} ${sy.toFixed(3)}) translate(${-cx} ${-FOOT})`);
  const sh = $('sh' + who), shk = Math.max(.35, 1 - a.lift / 260); sh.setAttribute('cx', (cx + X).toFixed(1)); sh.setAttribute('rx', ((who === 'S' ? 170 : 160) * shk).toFixed(1)); sh.setAttribute('opacity', shk.toFixed(2));
  let angL = 10 + a.L, angR = -(10 + a.R);
  if (a.hold > .01) {   // تشابك الأيدي: كل ذراع داخلية تتّجه إلى نقطة التقاء مشتركة (بإحداثيات الشخصية)
    const n = innerOf(who), [sx0, sy0] = SHO[who][n], [hx, hy] = HAND[who][n];
    const Sx = SHO.S.R[0] + BASE.S + pose('S', t).x, Mx = SHO.M.L[0] + BASE.M + pose('M', t).x;   // تقريب كافٍ
    const Px = (Sx + Mx) / 2 + 30 * a.sway, Py = 1300 + 10 * Math.sin(t * TAU / (PER * 2)), lx = Px - X, ly = Py + a.lift;
    const th = (Math.atan2(ly - sy0, lx - sx0) - Math.atan2(hy - sy0, hx - sx0)) * 180 / Math.PI;
    if (n === 'R') angR = lerp(angR, th, a.hold); else angL = lerp(angL, th, a.hold);
  }
  $(who + 'aL').setAttribute('transform', `rotate(${angL.toFixed(1)} ${SHO[who].L[0]} ${SHO[who].L[1]})`);
  $(who + 'aR').setAttribute('transform', `rotate(${angR.toFixed(1)} ${SHO[who].R[0]} ${SHO[who].R[1]})`);
  $(who + 'H').setAttribute('transform', `rotate(${a.tilt.toFixed(1)} ${NECK[who][0]} ${NECK[who][1]})`);
  const bl = blinkK(t, who === 'S' ? 3 : 8), ey = who === 'S' ? 900 : 910;
  $(who + 'E').setAttribute('transform', `translate(0 ${ey}) scale(1 ${bl.toFixed(3)}) translate(0 ${-ey})`);
  $(who + 'P').setAttribute('transform', `translate(${(a.look * 14).toFixed(1)} 0)`);
  mouth(who, a.mo);
  // آذان الأرنب على الرأس: تظهر على «أذنان فوق الرأس» وتتأرجح متأخرة عن القفز والرأس
  const ek = sm(seg(t, 52.92, 53.3)) * (1 - sm(seg(t, W.brk[0] - .3, W.brk[0]))) + sm(seg(t, 101.6, 102.0));
  const eg = EARS[who]; eg.setAttribute('opacity', clamp(ek).toFixed(2));
  const hl = hopState(who, t - .1), flop = clamp(hl.lift / 120) * 14 - a.tilt * .5;
  eg.querySelectorAll('.ear').forEach((e, i) => { const s = +e.dataset.s, [x, y] = who === 'S' ? [370 + s * 46, 790] : [720 + s * 46, 800];
    e.setAttribute('transform', `rotate(${(s * (flop + 4 * wave(t, 1.3, i * .3))).toFixed(1)} ${x} ${y}) translate(0 ${((1 - clamp(ek)) * 14).toFixed(1)})`); });
}

// ---------- الأرنب ----------
function bunnyPose(t) {
  const { b, p } = beatAt(t); let x = 540, y = 1800, up = 0, pawL = 0, pawR = 0, look = 0, tilt = 0, mo = 0, vis = 1, clip = false;
  if (t < W.emerge) { vis = 0; }
  else if (t < 27.6) { const k = seg(t, W.emerge, W.emerge + .45); y = 1700; up = -260 + 260 * eout(k) + 18 * Math.sin(seg(t, W.emerge + .45, 27.5) * Math.PI); clip = true; look = Math.sin(t * 6) * .8; tilt = 8 * Math.sin(t * 5); }
  else if (t < 28.1) { const k = seg(t, 27.6, 28.1); y = lerp(1700, 1800, sm(k)); }
  if (t > W.came && t < W.came + 1.2) { const k = seg(t, W.came, W.came + 1.2); pawR = 130 * Math.sin(k * Math.PI) + 18 * Math.sin(t * TAU / .5) * Math.sin(k * Math.PI); mo = .8; }
  for (const c of CH) {   // صفقة اللازمة وتمايل الدعوة
    if (Math.abs(t - c[2]) < .35) { const cc = Math.max(0, 1 - Math.abs(t - c[2] - .05) * 5); pawL = pawR = 40 * cc; mo = .8; }
    if (t > c[3] && t < c[4]) { const s = Math.sin((b + p) * Math.PI); pawL = 60 + 30 * s; pawR = 60 - 30 * s; tilt = 8 * s; mo = .7; }
    if (t > c[5] && t < c[6]) { tilt = 10 * Math.sin(t * TAU / (PER * 4)); pawL = pawR = 50 + 20 * Math.sin(t * TAU / PER); y = 1850; }
  }
  if ((t > 52.9 && t < 56.8) || (t > 101.6 && t < 103)) { tilt = 12 * Math.sin(t * TAU / (PER * 2)); }   // الأرنب يهزّ أذنيه
  if (t > W.brk[0] && t < W.brk[1]) { const s = Math.sin((b + p) * Math.PI); pawL = 70 + 40 * s; pawR = 70 - 40 * s; tilt = 9 * s; x = 540 + 150 * Math.sin((t - W.brk[0]) / (W.brk[1] - W.brk[0]) * TAU); y = 1830; mo = .8; }
  if (t > W.fin && t < 94.6) { y = 1850; tilt = 10 * Math.sin(t * TAU / (PER * 4)); }
  if (t > 103.1) { pawL = pawR = 150 * eout(seg(t, 103.1, 103.6)); mo = .9; }
  return { x, y, up, pawL, pawR, look, tilt, mo, vis, clip };
}
function placeBunny(t) {
  const r = bunnyPose(t), h = hopState('R', t), late = hopState('R', t - .12), sy = 1 - h.sq + .015 * wave(t, 2.2), sx = 1 / Math.pow(sy, .6);
  const g = $('R'); g.setAttribute('opacity', r.vis); $('rabbitClip').setAttribute('clip-path', r.clip ? 'url(#holeClip)' : 'none');
  g.setAttribute('transform', `translate(${r.x.toFixed(1)} ${(r.y - h.lift - r.up).toFixed(1)}) scale(${sx.toFixed(3)} ${sy.toFixed(3)})`);
  const shk = Math.max(.3, 1 - h.lift / 280); $('shR').setAttribute('cx', r.x.toFixed(1)); $('shR').setAttribute('cy', (r.y + 4).toFixed(1)); $('shR').setAttribute('rx', (90 * shk).toFixed(1)); $('shR').setAttribute('opacity', (r.vis && !r.clip ? shk : 0).toFixed(2));
  $('RbH').setAttribute('transform', `rotate(${(r.tilt + 2.5 * wave(t, 3.7)).toFixed(1)} 0 -160)`);
  const flop = clamp((late.lift - h.lift) / 40, -1, 1) * 18 + clamp(late.lift / 150) * 10;   // الأذنان تتأخران عن القفزة
  $('RbeL').setAttribute('transform', `rotate(${(-flop - 5 * wave(t, 1.6)).toFixed(1)} -26 -256)`);
  $('RbeR').setAttribute('transform', `rotate(${(flop + 5 * wave(t, 1.9, .3)).toFixed(1)} 26 -256)`);
  $('RbpL').setAttribute('transform', `rotate(${(r.pawL + h.arm * .8 + 4 * wave(t, 2.4)).toFixed(1)} -48 -116)`);
  $('RbpR').setAttribute('transform', `rotate(${(-r.pawR - h.arm * .8 - 4 * wave(t, 2.1, .4)).toFixed(1)} 48 -116)`);
  $('RbP').setAttribute('transform', `translate(${(r.look * 7).toFixed(1)} 0)`);
  const bl = blinkK(t, 5); $('RbE').setAttribute('transform', `translate(0 -214) scale(1 ${bl.toFixed(3)}) translate(0 214)`);
  $('RbM').setAttribute('d', r.mo > .3 ? `M-13 -180 Q 0 ${-180 + 22 * r.mo} 13 -180 Q 0 -174 -13 -180Z` : 'M-13 -180 Q -6 -170 0 -182 Q 6 -170 13 -180');
  $('RbM').setAttribute('fill', r.mo > .3 ? '#8a2a3a' : 'none');
}
// أرانب صغيرة تعبر في الاستراحة (تدخل من خارج الإطار وهي تتحرك)
function placeMini(t) {
  MINI.forEach((g, i) => { const t0 = W.brk[0] + 1 + i * 5.5, k = (t - t0) / 6.5; if (k < 0 || k > 1) { g.setAttribute('opacity', 0); return; }
    const dir = i ? -1 : 1, x = dir > 0 ? lerp(-200, 1280, k) : lerp(1280, -200, k), y = i ? 1650 : 1900, ph = (t - t0) / (PER * 2) % 1, lift = 90 * 4 * ph * (1 - ph);
    g.setAttribute('opacity', 1); g.setAttribute('transform', `translate(${x.toFixed(1)} ${(y - lift).toFixed(1)}) scale(${(.5 * dir).toFixed(2)} .5) rotate(${(-8 * dir * Math.sin(ph * Math.PI)).toFixed(1)})`); });
}
// قصاصات لبّاد (قلوب ونجوم وجزر) في الصفقة الأخيرة — نسقط بسرعة خطّية وكل قطعة بطورها
const CONF = [...Array(46)].map((_, i) => { const kind = i % 3, c = FCOL[i % 5];
  const d = kind === 0 ? 'M0 14 C-28 -4 -14 -28 0 -14 C14 -28 28 -4 0 14Z' : kind === 1 ? 'M0 -18 L5 -6 L18 -5 L8 4 L11 17 L0 10 L-11 17 L-8 4 L-18 -5 L-5 -6Z' : 'M-6 -14 L6 -14 L0 16Z';
  return [mk('path', { d, fill: kind === 2 ? '#ff8a2a' : c, stroke: INK, 'stroke-width': 3, opacity: 0 }, 'confetti'), i]; });

function seek(t) {
  // كاميرا بعيدة (+35٪) تنزلق بهدوء — بلا زوم
  const drift = 22 * Math.sin(t * TAU / 17), CS = .8;
  $('cam').setAttribute('transform', `translate(540 1560) scale(${CS}) translate(${(-540 + drift).toFixed(1)} -1560)`);
  HILLS.forEach(([g, d]) => g.setAttribute('transform', `translate(${(-drift * (1 - d)).toFixed(1)} 0)`));
  $('rays').setAttribute('transform', `rotate(${(t * 6).toFixed(1)})`);
  $('sunG').setAttribute('transform', `translate(860 ${(300 + 6 * wave(t, 5)).toFixed(1)})`);
  CLOUDS.forEach(([g, x, y, s, i]) => { const xx = ((x + t * (9 + i * 3) + 300) % 1700) - 300; g.setAttribute('transform', `translate(${xx.toFixed(1)} ${(y + 6 * wave(t, 6, i * .3)).toFixed(1)}) scale(${s})`); });
  const { b, p } = beatAt(t), pulse = Math.exp(-p * 5);
  FL.forEach(([g, x, y, i]) => { const sw = 3 * wave(t, 3.4 + seeded(i) * 2, seeded(i, 1)), bump = (b % 2 === i % 2 ? pulse : 0) * .045;
    g.setAttribute('transform', `translate(${x} ${y}) rotate(${sw.toFixed(2)}) scale(${(1 - bump * .6).toFixed(3)} ${(1 + bump).toFixed(3)})`); });
  // التلّة تدقّ: انتفاخ قصير + تراب يقفز
  let th = 0, thT = -9; for (const x of THUMPS) if (t >= x && t - x < .5) { th = Math.max(th, Math.exp(-(t - x) * 9)); thT = x; }
  $('moundG').setAttribute('transform', `translate(540 1712) scale(${(1 - .05 * th).toFixed(3)} ${(1 + .14 * th).toFixed(3)}) translate(-540 -1712)`);
  DIRT.forEach((c, i) => { const k = (t - thT) / .55; if (k < 0 || k > 1 || t > W.emerge + .6 && thT !== W.emerge) { c.setAttribute('opacity', 0); return; }
    const a = -Math.PI / 2 + (seeded(i) - .5) * 2.2, v = 260 + seeded(i, 3) * 200; c.setAttribute('cx', (540 + Math.cos(a) * v * k).toFixed(1)); c.setAttribute('cy', (1700 + Math.sin(a) * v * k + 600 * k * k).toFixed(1)); c.setAttribute('opacity', (k < .8 ? 1 : (1 - k) * 5).toFixed(2)); });
  if (t >= W.emerge && t < W.emerge + .55) { const k = (t - W.emerge) / .55; DIRT.forEach((c, i) => { const a = -Math.PI / 2 + (seeded(i) - .5) * 2.6, v = 380 + seeded(i, 3) * 260;
    c.setAttribute('cx', (540 + Math.cos(a) * v * k).toFixed(1)); c.setAttribute('cy', (1700 + Math.sin(a) * v * k + 900 * k * k).toFixed(1)); c.setAttribute('opacity', (k < .8 ? 1 : (1 - k) * 5).toFixed(2)); }); }
  placeChar('S', t); placeChar('M', t); placeBunny(t); placeMini(t);
  CONF.forEach(([e, i]) => { const t0 = 103.15 + seeded(i, 7) * .5, k = (t - t0) / 3.2; if (k < 0) { e.setAttribute('opacity', 0); return; }
    const x = seeded(i) * 1200 - 60 + 40 * Math.sin(k * 6 + i), y = -60 + k * (1500 + seeded(i, 2) * 500); e.setAttribute('opacity', 1);
    e.setAttribute('transform', `translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${(k * 360 * (seeded(i, 4) - .5) * 2).toFixed(1)}) scale(${(1.2 + seeded(i, 5)).toFixed(2)})`); });
  return true;
}
// نسيج اللبّاد: ضجيج ثابت يُولَّد مرة واحدة (أرخص من فلتر لكل إطار)
(function tex() { const c = document.createElement('canvas'); c.width = 540; c.height = 960; const x = c.getContext('2d'), im = x.createImageData(540, 960);
  for (let i = 0; i < im.data.length; i += 4) { const v = 150 + seeded(i * .37) * 105; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; }
  x.putImageData(im, 0, 0); $('tex').setAttribute('href', c.toDataURL()); })();
window.seek = seek; window.DURATION = DUR; window.engineReady = Promise.resolve(true); seek(0);
