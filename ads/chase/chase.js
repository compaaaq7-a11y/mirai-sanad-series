// «سند وميراي يطاردان عربة الآيس كريم» — 40 ث، أسلوب «حبر الريزو». بلا كلام ولا كتابة: الحركة والتعابير تحكي.
// لحن العربة ← مطاردة في الشارع (بركة، حمام يطير، لوح تزلّج) ← حجر يوقف اللوح فيطيران ← العربة تبتعد (حزن)
// ← اللحن من الخلف: العربة دارت حول الحيّ وعادت ← بوظة واحدة… ميراي تقاسمها سنداً ← لحن جديد يرنّ فيلتفتان (حلقة).
// ملابس شتوية جديدة (ديسمبر): سترة منفوخة وقبعة صوف ووشاح لسند، ومعطف وغطاء أذنين ووشاح وقفّازان لميراي.
const $ = id => document.getElementById(id);
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sm = p => { p = clamp(p); return p * p * (3 - 2 * p); }, lerp = (a, b, p) => a + (b - a) * p;
const seg = (t, a, b) => clamp((t - a) / (b - a)), eob = p => { p = clamp(p); const c = 1.7; return 1 + (c + 1) * Math.pow(p - 1, 3) + c * Math.pow(p - 1, 2); };
const eio = p => { p = clamp(p); return p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2; };
function rnd(s) { s >>>= 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
const DUR = 40, K = 0.42, GY = 1640, SX = 330, MX = 510;
const INK = { p: '#ff4fa0', b: '#2f6fd6', y: '#ffd60a', t: '#00a88f', n: '#23306b', paper: '#f4ecdc', cream: '#fff3d6' };
const f1 = n => (+n).toFixed(1);
// ---------- الكاميرا: سرعة متغيرة تُكامَل إلى إزاحة ----------
const VK = [[0, 0], [1.75, 0], [2.3, 760], [10.8, 760], [11.3, 540], [12.3, 540], [12.9, 820], [15.6, 820], [16.1, 560], [16.5, 600], [17.2, 1400], [22.6, 1400], [23.9, 0], [40, 0]];
function vAt(t) { for (let i = 0; i < VK.length - 1; i++) { const [a, x0] = VK[i], [b, x1] = VK[i + 1]; if (t >= a && t <= b) return lerp(x0, x1, sm(seg(t, a, b))); } return 0; }
const DT = 1 / 240, CT = [0]; for (let i = 1; i <= DUR / DT + 2; i++) CT.push(CT[i - 1] + vAt((i - .5) * DT) * DT);
const camRaw = t => { const i = clamp(t / DT, 0, CT.length - 2), a = Math.floor(i); return lerp(CT[a], CT[a + 1], i - a); };
const camAt = t => t >= 39.55 ? 0 : camRaw(t);
// مواضع أحداث العالم محسوبة من الكاميرا (لتلتقي بالطفلين في وقتها)
const PUD = camRaw(6.1) + MX, FLOCK = camRaw(11.15) + MX + 260, BOARD = camRaw(16.2) + 440, ROCK = camRaw(22.6) + 655;
const WORLD = camRaw(39.5) + 1600;
// ---------- رسم العالم (بلاطات بعرض 1200 لتُرسم المرئية فقط) ----------
const R = rnd(21), TW = 1200;
const PAR = { far: .2, mid: .55, ground: 1, near: 1.3 };
const tiles = { far: [], mid: [], ground: [], near: [] };
function cloud(x, y, s) { return `<g transform="translate(${x} ${y}) scale(${s})"><path d="M-130 30 Q -140 -10 -90 -14 Q -80 -70 -20 -60 Q 20 -100 70 -60 Q 130 -64 126 -10 Q 160 0 140 30 Z" fill="#dce7fb"/><path d="M-130 30 Q -140 -10 -90 -14 Q -80 -70 -20 -60 Q 20 -100 70 -60 Q 130 -64 126 -10 Q 160 0 140 30 Z" fill="url(#htBs)"/><path d="M-130 30 Q -140 -10 -90 -14 Q -80 -70 -20 -60 Q 20 -100 70 -60 Q 130 -64 126 -10 Q 160 0 140 30 Z" fill="none" stroke="${INK.b}" stroke-width="4" opacity=".5"/></g>`; }
const ICONS = [
  c => `<path d="M-26 8 Q 0 -30 26 8 Z" fill="${c}"/><path d="M-26 8 L0 34 L26 8" fill="${INK.y}"/>`,                                   // كب كيك
  c => `<ellipse rx="26" ry="14" fill="${c}"/><path d="M22 0 l16 -12 v24 z" fill="${c}"/><circle cx="-12" cy="-3" r="3" fill="${INK.n}"/>`, // سمكة
  c => `<rect x="-24" y="-18" width="48" height="36" rx="4" fill="${c}"/><path d="M0 -18 V18" stroke="${INK.paper}" stroke-width="4"/>`, // كتاب
  c => `${[0, 72, 144, 216, 288].map(a => `<circle cx="${f1(Math.cos(a * Math.PI / 180) * 14)}" cy="${f1(Math.sin(a * Math.PI / 180) * 14)}" r="11" fill="${c}"/>`).join('')}<circle r="8" fill="${INK.y}"/>`, // زهرة
  c => `<ellipse rx="30" ry="18" fill="${c}"/><path d="M-14 -10 q 6 10 0 20 M0 -12 q 6 12 0 24 M14 -10 q 6 10 0 20" stroke="${INK.paper}" stroke-width="4" fill="none"/>`, // خبز
  c => `<circle r="22" fill="${c}"/><path d="M0 -22 q 10 -14 22 -10" stroke="${INK.t}" stroke-width="6" fill="none"/>`]; // تفاحة
function shop(x, w, h, i) {
  const cols = [[INK.p, 'url(#htP)'], [INK.y, 'url(#htY)'], [INK.t, 'url(#htT)'], [INK.b, 'url(#htB)']], [c, ht] = cols[i % 4], [c2] = cols[(i + 1) % 4], top = 1400 - h;
  const st = [...Array(Math.ceil(w / 40))].map((_, k) => `<path d="M${x + k * 40} ${top + 70} h20 v46 q -10 12 -20 0 z" fill="${k % 2 ? INK.paper : c2}"/>`).join('');
  return `<rect x="${x}" y="${top}" width="${w}" height="${h}" fill="${INK.paper}"/><rect x="${x}" y="${top}" width="${w}" height="${h}" fill="${ht}" opacity=".55"/>
  <rect x="${x}" y="${top}" width="${w}" height="26" fill="${c}"/>${st}
  <rect x="${x + 24}" y="${top + 150}" width="${w * .4}" height="${h - 230}" rx="6" fill="${INK.b}" opacity=".25"/><rect x="${x + 24}" y="${top + 150}" width="${w * .4}" height="${h - 230}" rx="6" fill="url(#htBs)"/>
  <rect x="${x + w - 30 - 70}" y="1260" width="70" height="140" rx="8" fill="${INK.n}"/><circle cx="${x + w - 44}" cy="1330" r="5" fill="${INK.y}"/>
  <g transform="translate(${x + w * .5 + 40} ${top + 44})"><circle r="38" fill="${INK.paper}" stroke="${c}" stroke-width="6"/><g transform="scale(.9)">${ICONS[i % 6](c === INK.y ? INK.p : c)}</g></g>`;
}
function lamp(x) { return `<rect x="${x - 8}" y="1040" width="16" height="505" fill="${INK.n}"/><path d="M${x} 1050 q 0 -40 50 -40" stroke="${INK.n}" stroke-width="14" fill="none"/><path d="M${x + 30} 1010 h60 l-12 30 h-36 z" fill="${INK.n}"/><ellipse cx="${x + 60}" cy="1048" rx="20" ry="10" fill="${INK.y}"/>`; }
function tree(x) { return `<rect x="${x - 10}" y="1330" width="20" height="215" fill="${INK.n}"/><path d="M${x} 1340 l-40 -60 M${x} 1300 l46 -70 M${x} 1380 l30 -40" stroke="${INK.n}" stroke-width="9" stroke-linecap="round"/><circle cx="${x}" cy="1240" r="105" fill="url(#htT)"/><circle cx="${x - 40}" cy="1200" r="40" fill="${INK.paper}" opacity=".7"/><circle cx="${x + 30}" cy="1180" r="30" fill="${INK.paper}" opacity=".7"/>`; }
function buildWorld() {
  // السماء: شمس شتوية شبكية + غيوم
  let s = `<g id="sunG"><circle r="190" fill="url(#htY)"/><circle r="120" fill="${INK.y}"/></g><g id="clouds">`;
  for (let i = 0; i < 12; i++) s += cloud(i * 420 + R() * 160, 200 + R() * 520, .8 + R() * .5);
  $('sky').innerHTML = s + '</g>';
  const N = L => Math.ceil((WORLD * PAR[L] + 1400) / TW) + 1;
  // البعيد: أفق مدينة أزرق شبكي
  for (let k = 0; k < N('far'); k++) { let g = ''; for (let x = k * TW - 200; x < (k + 1) * TW; x += 90 + R() * 70) { const w = 90 + R() * 110, h = 420 + R() * 440; g += `<rect x="${f1(x)}" y="${f1(1240 - h)}" width="${f1(w)}" height="${f1(h + 160)}" fill="url(#htBs)"/>`; if (R() < .4) g += `<rect x="${f1(x + w / 2 - 6)}" y="${f1(1240 - h - 50)}" width="12" height="50" fill="url(#htBs)"/>`; } tiles.far.push(g); }
  // الوسط: صفّ دكاكين بمظلات وأيقونات (بلا كتابة)
  for (let k = 0; k < N('mid'); k++) { let g = '', x = k * TW; let i = k * 5; while (x < (k + 1) * TW) { const w = Math.min(260 + R() * 140, (k + 1) * TW - x); if (w < 140) break; g += shop(x, w - 12, 500 + R() * 320, i++); x += w; } tiles.mid.push(g); }
  // الأرض: شارع + رصيف + أعمدة إنارة وأشجار شتوية، وحجر، وبركة
  for (let k = 0; k < N('ground'); k++) { const x0 = k * TW; let g = `<rect x="${x0}" y="1398" width="${TW + 2}" height="130" fill="#c9d3ea"/><rect x="${x0}" y="1398" width="${TW + 2}" height="130" fill="url(#htBs)" opacity=".5"/>`;
    for (let x = x0; x < x0 + TW; x += 120) g += `<rect x="${x + 20}" y="1458" width="64" height="10" rx="4" fill="${INK.y}"/>`;
    g += `<rect x="${x0}" y="1526" width="${TW + 2}" height="22" fill="${INK.p}"/><rect x="${x0}" y="1548" width="${TW + 2}" height="230" fill="#f7dc94"/><rect x="${x0}" y="1548" width="${TW + 2}" height="230" fill="url(#htY)" opacity=".35"/>`;
    for (let x = x0; x < x0 + TW; x += 150) g += `<path d="M${x} 1548 l-30 230" stroke="${INK.b}" stroke-width="3" opacity=".45"/>`;
    g += `<path d="M${x0} 1650 H${x0 + TW}" stroke="${INK.b}" stroke-width="3" opacity=".3"/><rect x="${x0}" y="1778" width="${TW + 2}" height="160" fill="url(#htT)"/><rect x="${x0}" y="1778" width="${TW + 2}" height="160" fill="${INK.t}" opacity=".35"/>`;
    for (let x = x0 + 300; x < x0 + TW; x += 600) g += (Math.floor(x / 600) % 2 ? lamp(x) : tree(x));
    tiles.ground.push(g); }
  // القريب: شجيرات شبكية في المقدّمة
  for (let k = 0; k < N('near'); k++) { let g = ''; for (let x = k * TW; x < (k + 1) * TW; x += 170 + R() * 120) { const r = 60 + R() * 40; g += `<circle cx="${f1(x)}" cy="${f1(1905 + R() * 20)}" r="${f1(r)}" fill="${['url(#htT)', 'url(#htB)', 'url(#htP)'][Math.floor(R() * 3)]}"/><circle cx="${f1(x + r * .5)}" cy="${f1(1890)}" r="${f1(r * .55)}" fill="${INK.t}" opacity=".5"/>`; } tiles.near.push(g); }
  for (const L of ['far', 'mid', 'ground', 'near']) $(L).innerHTML = `<g id="${L}G">${tiles[L].map((g, k) => `<g id="${L}${k}" filter="url(#riso)">${g}</g>`).join('')}</g>`;
  // عناصر العالم الحية: بركة، حمام، لوح، حجر (في طبقة dyn، بإحداثيات العالم)
  $('dyn').innerHTML = `<g id="dynG" filter="url(#riso)"><g id="pud"><ellipse cx="${PUD}" cy="1690" rx="120" ry="26" fill="#9cc4f2"/><ellipse cx="${PUD}" cy="1690" rx="120" ry="26" fill="url(#htB)"/><path d="M${PUD - 60} 1684 q 30 -8 60 0" stroke="#fff" stroke-width="6" fill="none"/></g>
    <g id="rock"><path d="M${ROCK - 34} 1668 q 4 -40 36 -42 q 34 2 36 42 z" fill="${INK.n}"/><path d="M${ROCK - 34} 1668 q 4 -40 36 -42 q 34 2 36 42 z" fill="url(#htB)"/></g>
    <g id="flock"></g><g id="splash"></g></g>`;
}
// ---------- الحمام ----------
function pigeon(x, y, fly, flap, peck, flip) {
  const w = fly ? Math.sin(flap) * 40 : 0;
  return `<g transform="translate(${f1(x)} ${f1(y)}) scale(${flip ? -1 : 1} 1)"><ellipse cx="0" cy="-26" rx="34" ry="22" fill="#9db0dc"/><ellipse cx="0" cy="-26" rx="34" ry="22" fill="url(#htBs)"/>
  <path d="M-30 -30 l-24 -6 l6 14 z" fill="${INK.n}"/>
  <g transform="translate(${peck ? 30 : 26} ${peck ? -26 + peck * 18 : -44})"><circle r="15" fill="#8aa0d0"/><circle cx="5" cy="-3" r="3.5" fill="${INK.n}"/><path d="M13 0 l12 4 l-12 4 z" fill="${INK.y}"/></g>
  ${fly ? `<path d="M-8 -34 q 10 ${f1(-30 - w)} 36 ${f1(-40 - w)} q -6 26 -30 40 z" fill="#7d93c8"/>` : `<ellipse cx="-4" cy="-26" rx="20" ry="12" fill="#7d93c8"/><path d="M-4 -4 v8 M8 -4 v8" stroke="${INK.p}" stroke-width="4"/>`}</g>`;
}
function flock(t) {
  let s = '';
  for (let i = 0; i < 6; i++) { const r = rnd(70 + i), x0 = FLOCK + (i - 2.5) * 70 + r() * 30, tk = 10.72 + i * .05, l = t - tk;
    if (l < 0) { const pk = Math.max(0, Math.sin(t * 7 + i * 1.7)); s += pigeon(x0, 1600 + (i % 2) * 70, false, 0, pk > .6 ? (pk - .6) * 2.5 : 0, i % 3 === 0); continue; }
    const vx = (r() < .5 ? -1 : 1) * (200 + r() * 260) + 380, x = x0 + vx * l, y = 1600 + (i % 2) * 70 - (650 + r() * 300) * (1 - Math.exp(-l * 1.6)) - 40 * l;
    if (y < -100) continue; s += pigeon(x, y, true, t * 38 + i, 0, vx < 380); }
  return s;
}
// ---------- العربة (إحداثيات الشاشة) ----------
function trX(t) {
  if (t < .3) return -800; if (t < 1.6) return lerp(-800, 1500, seg(t, .3, 1.6));
  if (t < 2.4) return 1500; if (t < 3.2) return lerp(1500, 1150, sm(seg(t, 2.4, 3.2)));
  if (t < 10.6) return 1150 + Math.sin((t - 3.2) * 1.3) * 70; if (t < 12.2) return lerp(1150 + Math.sin(7.4 * 1.3) * 70, 1650, sm(seg(t, 10.6, 12.2)));
  if (t < 17.5) return 1650; if (t < 21.2) return lerp(1650, 930, sm(seg(t, 17.5, 21.2))); if (t < 22.7) return 930 + Math.sin((t - 21.2) * 4) * 10;
  if (t < 24.0) return lerp(930, 1750, eio(seg(t, 22.7, 24.0))); if (t < 28.4) return 1750;
  if (t < 29.8) return lerp(-800, 860, 1 - Math.pow(1 - seg(t, 28.4, 29.8), 2.4)); if (t < 34.4) return 860; if (t < 35.8) return lerp(860, 1750, Math.pow(seg(t, 34.4, 35.8), 2)); return 1750;
}
function truckSVG() {
  const spokes = id => `<g id="${id}"><circle r="50" fill="${INK.n}"/><circle r="24" fill="${INK.y}"/><path d="M-20 0 H20 M0 -20 V20" stroke="${INK.n}" stroke-width="6"/></g>`;
  return `<g id="truck"><g id="trBody">
    <g transform="translate(-60 -330)"><path d="M-46 0 L0 120 L46 0 Z" fill="${INK.y}"/><path d="M-46 0 L0 120 L46 0 Z" fill="url(#htP)" opacity=".35"/>
      <circle cx="0" cy="-26" r="46" fill="${INK.p}"/><circle cx="-26" cy="-70" r="34" fill="#9cc4f2"/><circle cx="26" cy="-70" r="34" fill="${INK.cream}"/><circle cx="6" cy="-108" r="14" fill="#e8243c"/></g>
    <rect x="-330" y="-330" width="560" height="290" rx="44" fill="${INK.p}"/><rect x="-330" y="-330" width="560" height="290" rx="44" fill="url(#htPs)" opacity=".6"/>
    <path d="M200 -40 V-230 Q 200 -262 236 -262 H290 Q 334 -250 336 -180 V-40 Z" fill="${INK.p}"/>
    <path d="M226 -238 H286 Q 312 -228 314 -170 H226 Z" fill="#cfe2ff"/><path d="M226 -238 H286 Q 312 -228 314 -170 H226 Z" fill="url(#htBs)"/>
    <rect x="-330" y="-118" width="666" height="56" fill="${INK.cream}"/><rect x="-330" y="-118" width="666" height="56" fill="url(#htY)" opacity=".7"/>
    <g id="trWin"><rect x="-230" y="-282" width="200" height="132" rx="12" fill="${INK.n}"/><rect x="-230" y="-282" width="200" height="132" rx="12" fill="url(#htB)" opacity=".6"/></g>
    <g id="trAwn">${[0, 1, 2, 3, 4].map(k => `<path d="M${-240 + k * 44} -300 h44 v34 q -22 14 -44 0 z" fill="${k % 2 ? INK.cream : INK.y}"/>`).join('')}</g>
    <circle cx="330" cy="-100" r="16" fill="${INK.y}"/><rect x="-342" y="-88" width="30" height="22" rx="8" fill="#e8243c"/>
    <path d="M-300 -150 q 30 -18 60 0 M150 -300 q 20 -14 40 0" stroke="${INK.cream}" stroke-width="8" fill="none" opacity=".6"/></g>
    <g transform="translate(-210 -40)">${spokes('trW1')}</g><g transform="translate(210 -40)">${spokes('trW2')}</g>
    <g id="trArm"></g><g id="trNote"></g></g>`;
}
// ---------- اللوح ----------
function boardSVG() { return `<g id="board"><rect x="-210" y="-20" width="420" height="22" rx="11" fill="${INK.y}"/><path d="M-170 -9 H170" stroke="${INK.p}" stroke-width="8" stroke-dasharray="40 24"/>
  <rect x="-160" y="2" width="40" height="10" fill="${INK.n}"/><rect x="120" y="2" width="40" height="10" fill="${INK.n}"/><circle id="bw1" cx="-140" cy="22" r="16" fill="${INK.b}"/><circle id="bw2" cx="140" cy="22" r="16" fill="${INK.b}"/></g>`; }
// ---------- أداء الطفلين بإطارات مفتاحية ----------
const N0 = { x: 0, lean: 0, sq: 0, aL: 8, aR: -8, tilt: 0, lx: 0, ly: 0, mo: .15, mf: 0, mO: 0, eye: 1, lg: 0, chew: 0, rL: 1, rR: 1 };
function keys(list) { const out = []; let cur = { ...N0 }; for (const [t, o] of list) { cur = o === 'N' ? { ...N0 } : { ...cur, ...o }; out.push([t, { ...cur }]); } return out; }
const SK = keys([[0, {}], [.3, { lx: -1, mo: .25 }], [.9, { lx: 0 }], [1.3, { lx: 1, mO: 1, mo: .5 }], [1.5, { sq: .14, lean: 6, mO: 0, mo: .6, aL: 40, aR: -40 }], [1.75, { sq: 0, lean: 0, mo: .45, aL: 8, aR: -8 }],
  [6.0, {}], [6.1, { aL: 120, aR: -120, mo: .8 }], [6.6, { aL: 8, aR: -8, mo: .45 }],
  [10.75, { ly: -1, mO: 1, mo: .6 }], [10.9, { aL: 150, aR: -150, sq: .06, eye: .35 }], [12.0, { aL: 8, aR: -8, sq: 0, eye: 1, mO: 0, ly: 0, mo: .45 }], [13.2, { mo: .7 }],
  [15.3, { lx: 1, ly: .5 }], [15.9, { mO: 1, mo: .5 }], [16.4, { mO: 0, mo: .8, lg: .5 }],
  [16.65, { sq: .12, aL: 70, aR: -70, lean: 6, lg: 0, mo: .9, ly: 0 }], [18.0, { aL: 110, aR: -50 }], [19.0, { aL: 60, aR: -100 }], [20.0, { aL: 90, aR: -70 }], [21.2, { lx: 1, mO: 1, mo: .6 }],
  [22.62, { mO: 1, mo: .9, eye: 1, sq: 0, lean: 16, aL: 150, aR: -150 }], [22.9, { aL: 60, aR: -170 }], [23.1, { aL: 170, aR: -60 }], [23.3, { aL: 100, aR: -120 }],
  [23.55, { sq: .3, lean: 0, aL: 30, aR: -30, mO: 0, mo: .3, eye: .35 }], [23.85, { sq: 0, eye: 1 }], [24.3, { lx: 1, mO: 1, mo: .5, aR: -70 }],
  [24.9, { sq: .07, aL: 3, aR: -3, ly: .6, eye: .7, mO: 0, mf: 1, mo: .2, tilt: -4 }], [27.8, {}],
  [28.05, { lx: -1, ly: 0, eye: 1, mf: 0, mO: 1, mo: .5, sq: 0, tilt: 0 }], [28.4, { aL: 120, aR: -120 }], [28.8, { aL: 8, aR: -8 }],
  [29.2, { lx: 1 }], [29.85, { aL: 150, aR: -150, mO: 0, mo: .9, eye: .35, lg: .4 }], [30.4, { aL: 8, aR: -8, lg: 0, eye: 1, mo: .5 }],
  [31.0, { lx: 1, ly: -.4, mO: 1, mo: .4 }], [31.45, { mO: 0, mf: .7, ly: .5, mo: .2, sq: .04 }],
  [31.95, { lx: 1, ly: 0, mf: 0, mo: .5, sq: 0 }], [32.2, { x: 28, lean: 12, sq: .06, mo: .8, mO: 1 }], [32.55, { mo: .3, mO: 0, chew: 1 }], [32.85, { x: 0, lean: 0, sq: 0, chew: 0, mo: .6, eye: .35, lg: .5 }],
  [33.6, { x: 28, lean: 12, sq: .06, mO: 1, mo: .8, eye: 1, lg: 0 }], [33.95, { mO: 0, chew: 1, mo: .3 }], [34.3, { x: 0, lean: 0, sq: 0, chew: 0, lg: .8, eye: .35, mo: .8 }],
  [35.0, { lx: 1, lg: 0, eye: 1, mo: .4 }], [35.6, { x: 28, lean: 12, mO: 1, mo: .8 }], [35.9, { mO: 0, chew: 1 }], [36.4, { x: 0, lean: 0, chew: 0 }],
  [36.9, { aL: -40, aR: 40, eye: .35, mo: .7, lg: .3, lx: 0 }], [37.8, { aL: 8, aR: -8, lg: 0, eye: 1, mo: .4 }],
  [38.1, { lx: 1, mO: 1, mo: .5, eye: 1 }], [38.6, { sq: .12, lean: 8, aL: 40, aR: -40, mO: 0, mo: .6 }], [39.2, {}], [39.55, 'N'], [40, 'N']]);
const MK = keys([[0, {}], [.3, { lx: -1, mo: .25 }], [.9, { lx: 0 }], [1.3, { lx: -1, mO: 1, mo: .5 }], [1.5, { sq: .14, lean: 6, mO: 0, mo: .7, aL: 40, aR: -40, lx: 1 }], [1.75, { sq: 0, lean: 0, mo: .45, aL: 8, aR: -8 }],
  [5.85, { aL: 120, aR: -120, mo: .8 }], [6.35, { aL: 8, aR: -8, mo: .45 }],
  [10.7, { ly: -1, mO: 1, mo: .6 }], [10.85, { aL: 150, aR: -150, sq: .06, eye: .35 }], [12.0, { aL: 8, aR: -8, sq: 0, eye: 1, mO: 0, ly: 0, mo: .45 }],
  [15.1, { aR: -100, lx: 1, ly: .5, mo: .8 }], [15.7, { aR: -8, ly: 0 }], [16.1, { mo: .9, lg: .5 }],
  [16.35, { sq: .12, aL: 70, aR: -70, lg: .6, mo: .9 }], [18.0, { aL: 40, aR: -110 }], [19.0, { aL: 90, aR: -60 }], [20.4, { aL: 60, aR: -80, lg: 0 }],
  [21.2, { lx: 1, mO: 1, mo: .6 }], [21.6, { aR: -95, rR: 1.1 }], [22.3, { aR: -110 }],
  [22.62, { mO: 1, mo: .9, eye: 1, sq: 0, lean: 16, aL: 150, aR: -150, rR: 1 }], [22.9, { aL: 170, aR: -60 }], [23.1, { aL: 60, aR: -170 }], [23.3, { aL: 120, aR: -100 }],
  [23.55, { sq: .3, lean: 0, aL: 30, aR: -30, mO: 0, mo: .3, eye: .35 }], [23.85, { sq: 0, eye: 1 }], [24.3, { lx: 1, mO: 1, mo: .5, aR: -90 }],
  [24.9, { sq: .07, aL: 3, aR: -3, ly: .6, eye: .7, mO: 0, mf: 1, mo: .2, tilt: 4 }], [26.0, { sq: .12 }], [26.5, { sq: .05 }], [27.8, {}],
  [28.05, { lx: -1, ly: 0, eye: 1, mf: 0, mO: 1, mo: .5, sq: 0, tilt: 0 }], [28.4, { aL: 120, aR: -120 }], [28.8, { aL: 8, aR: -8 }],
  [29.2, { lx: 1 }], [29.9, { aL: 150, aR: -150, mO: 0, mo: .9, eye: .35, lg: .4 }], [30.4, { aL: 8, aR: -8, lg: 0, eye: 1, mo: .6 }],
  [30.55, { aR: -100, rR: 1.05, lx: 1, ly: -.3 }], [30.9, {}], [31.15, { aR: 70, rR: .9, lx: 0, ly: .6, mO: 1, mo: .5 }],
  [31.65, { lx: -1, ly: 0, mO: 0, mo: .5 }], [31.8, { aL: -45, aR: 80 }], [32.0, {}],
  [32.15, { aL: 108, rL: .8, aR: -8, rR: 1, mo: .7, x: -6, lean: -2 }], [32.85, { aL: 132, rL: .7, lean: -12, tilt: -8, mO: 1, mo: .6 }], [33.2, { mO: 0, chew: 1, mo: .3 }],
  [33.5, { aL: 108, rL: .8, chew: 0, tilt: 0, lean: -2, mo: .7 }], [34.3, { lg: .8, eye: .35, mo: .8 }], [35.0, { aL: 132, rL: .7, lean: -12, tilt: -8, lg: 0, eye: 1, mO: 1, mo: .6 }], [35.3, { mO: 0, chew: 1 }],
  [35.55, { aL: 108, rL: .8, chew: 0, tilt: 0, lean: -2 }], [36.15, { aL: 132, rL: .7, lean: -12, tilt: -8, chew: 1, mo: .4 }], [36.8, { aL: 8, rL: 1, x: 0, lean: 0, tilt: 0, chew: 0 }],
  [36.9, { aL: -40, aR: 40, eye: .35, mo: .7, lg: .3 }], [37.8, { aL: 8, aR: -8, lg: 0, eye: 1, mo: .4 }],
  [38.1, { lx: 1, mO: 1, mo: .5 }], [38.6, { sq: .12, lean: 8, aL: 40, aR: -40, mO: 0, mo: .6 }], [39.2, {}], [39.55, 'N'], [40, 'N']]);
const SNAP = new Set(['mO', 'chew']);
function poseAt(KS, t) {
  let i = 0; while (i < KS.length - 2 && KS[i + 1][0] <= t) i++;
  const [a, A] = KS[i], [b, B] = KS[i + 1], k = sm(seg(t, a, b)), o = {};
  for (const f in A) o[f] = SNAP.has(f) ? (k < .5 ? A[f] : B[f]) : lerp(A[f], B[f], k);
  const fast = b - a < .45 && t > a && t < b + .25; if (fast) { const ov = Math.sin(seg(t, b, b + .25) * Math.PI) * .08; o.aL += (B.aL - A.aL) * ov; o.aR += (B.aR - A.aR) * ov; }
  return o;
}
// ركض، ركوب اللوح، قفزات
const RUN = { S: [1.75, 16.38], M: [1.75, 16.08] }, HOP = { S: [16.38, 16.6], M: [16.08, 16.3] }, RIDE = [22.62, 23.55];
const JUMPS = { S: [[6.09, 6.59, 110], [28.35, 28.7, 40], [29.85, 30.25, 70]], M: [[5.85, 6.35, 125], [28.4, 28.75, 45], [29.9, 30.3, 80]] };
const DECK = 34;
const CX = { S: 370, M: 720 }, NECK = { S: [370, 1150], M: [720, 1150] };
function mouth(who, P) {
  const [x0, x1, y] = who === 'S' ? [318, 424, 995] : [676, 764, 1002], cx = (x0 + x1) / 2, w = (x1 - x0) / 2, open = clamp(P.mo);
  let d, tg = '';
  if (P.mO) { const rx = w * (.32 + open * .12), ry = 14 + open * 26, cy = y + 16; d = `M${cx - rx} ${cy} a ${rx} ${ry} 0 1 0 ${2 * rx} 0 a ${rx} ${ry} 0 1 0 ${-2 * rx} 0 Z`; }
  else if (P.mf > .5) { d = `M${x0 + 14} ${y + 26} Q ${cx} ${y - 6} ${x1 - 14} ${y + 26} Q ${cx} ${y + 6} ${x0 + 14} ${y + 26} Z`; }
  else { const lo = y + 28 + open * 50; d = `M${x0} ${y} Q ${cx} ${lo + 10} ${x1} ${y} Q ${cx} ${y + 14 - open * 6} ${x0} ${y} Z`;
    tg = open > .2 ? `M${cx - w * .5} ${lo - 8} Q ${cx} ${lo - 22 - open * 8} ${cx + w * .5} ${lo - 8} Q ${cx} ${lo + 2} ${cx - w * .5} ${lo - 8} Z` : ''; }
  $(who + 'M').setAttribute('d', d); $(who + 'T').setAttribute('d', tg);
}
const HANDS = {};
function kid(who, t) {
  const P = poseAt(who === 'S' ? SK : MK, t), cx = CX[who], off = who === 'S' ? 0 : .37, RG = RIG[who];
  let x = P.x, j = 0, lean = P.lean, aL = P.aL, aR = P.aR, tilt = P.tilt, sq = P.sq, mo = P.mo, rL = P.rL, rR = P.rR;
  sq += Math.sin(t * 2.6 + off * 5) * .008; tilt += Math.sin(t * 1.3 + off * 4) * 1.6;
  let drop = 0, bx = 0, liftL = 0, liftR = 0, fxL = 0, fxR = 0, rotL = 0, rotR = 0, tuck = true;
  // الركض: دورة أسرع، قدم تكنس الأرض للخلف، ميل للأمام، أذرع تتأرجح
  const [r0, r1] = RUN[who];
  if (t > r0 && t < r1) { const ph = (t - r0) * 6.2 * Math.PI + off * Math.PI, ramp = sm(seg(t, r0, r0 + .3)) * sm(seg(t, r1, r1 - .15)), sn = Math.sin(ph), cs = Math.cos(ph);
    liftL = Math.max(0, sn) * 60 * ramp; liftR = Math.max(0, -sn) * 60 * ramp; fxL = -cs * 38 * ramp; fxR = cs * 38 * ramp; rotL = Math.max(0, sn) * -18 * ramp; rotR = Math.max(0, -sn) * 18 * ramp;
    j += Math.abs(sn) * 16 * ramp; drop += (1 - Math.abs(sn)) * 18 * ramp; bx += sn * 6 * ramp; lean += 10 * ramp + Math.sin(ph * 2) * 1.5 * ramp;
    aL += sn * 40 * ramp; aR += sn * 40 * ramp; mo = Math.max(mo, .35); }
  for (const [a, b, H] of JUMPS[who]) if (t > a && t < b) { const p = seg(t, a, b); j += 4 * H * p * (1 - p); }
  const [h0, h1] = HOP[who];
  if (t >= h0 && t < h1) { const p = seg(t, h0, h1); j += lerp(0, DECK, p) + 4 * 50 * p * (1 - p); }
  else if (t >= h1 && t < RIDE[0]) { j += DECK + Math.sin(t * 47 + off * 9) * 1.5; tuck = false; }
  else if (t >= RIDE[0] && t < RIDE[1]) { const p = seg(t, RIDE[0], RIDE[1]); j += lerp(DECK, 0, p) + 4 * 240 * p * (1 - p); }
  if (P.lg) { j += Math.abs(Math.sin(t * 16)) * 8 * P.lg; tilt += Math.sin(t * 16) * 3 * P.lg; drop += Math.abs(Math.sin(t * 16)) * 14 * P.lg; j -= Math.abs(Math.sin(t * 16)) * 8 * P.lg; }
  if (P.chew) mo = .08 + Math.abs(Math.sin(t * 12)) * .25;
  if (t > 23.55 && t < 24.25) { const k = seg(t, 23.55, 24.25); tilt += Math.sin(k * Math.PI * 6) * 12 * (1 - k); }   // دوخة بعد الهبوط
  const X = (who === 'S' ? SX : MX) + x, s = 1 / K;
  drop += Math.min(clamp(sq, 0, 1) * 650, 125); const sy = 1 - Math.max(0, sq - .2) * .6;
  if (tuck && j > 6 && !(t >= h0 && t < RIDE[0])) { const tk = clamp(j / 60) * 40; liftL += tk; liftR += tk; rotL -= tk * .3; rotR += tk * .3; }
  const jj = Math.max(0, j);
  $('w' + who).setAttribute('transform', `translate(${f1(X)} ${f1(GY - jj)}) scale(${K}) translate(${-cx} -1712)`);
  const onB = t >= h0 && t < RIDE[0] ? DECK : 0;
  $('sh' + who).setAttribute('cx', f1(X)); $('sh' + who).setAttribute('rx', f1((who === 'S' ? 78 : 80) * (1 - Math.min(.5, Math.max(0, jj - onB) / 220))));
  const PV = [cx, RG.hipY], bodyT = p => { const dx = p[0] - PV[0], dy = (p[1] - PV[1]) * sy, c = Math.cos(lean * Math.PI / 180), sn2 = Math.sin(lean * Math.PI / 180); return [PV[0] + dx * c - dy * sn2 + bx, PV[1] + dx * sn2 + dy * c + drop]; };
  $(who + 'body').setAttribute('transform', `translate(${f1(bx)} ${f1(drop)}) rotate(${f1(lean)} ${PV[0]} ${PV[1]}) translate(${PV[0]} ${PV[1]}) scale(1 ${sy.toFixed(3)}) translate(${-PV[0]} ${-PV[1]})`);
  for (const [L, lift, fx, rot, side] of [['L', liftL, fxL, rotL, -1], ['R', liftR, fxR, rotR, 1]]) {
    const hip = bodyT(RG['hip' + L]), an = [RG['ank' + L][0] + fx, RG['ank' + L][1] - lift], kn = ik(hip, an, RG.thigh, RG.shin, side, cx, .55);
    const d = `M${f1(hip[0])} ${f1(hip[1])} L${f1(kn[0])} ${f1(kn[1])} L${f1(an[0])} ${f1(an[1])}`;
    $(who + 'lg' + L + '0').setAttribute('d', d); $(who + 'lg' + L + '1').setAttribute('d', d);
    if (RG.cuff) { const ux = an[0] - kn[0], uy = an[1] - kn[1], ul = Math.hypot(ux, uy) || 1, c = [an[0] - ux / ul * 18, an[1] - uy / ul * 18], px = -uy / ul * 34, py = ux / ul * 34;
      $(who + 'cf' + L).setAttribute('d', `M${f1(c[0] - px)} ${f1(c[1] - py)} L${f1(c[0] + px)} ${f1(c[1] + py)}`); }
    $(who + 'ft' + L).setAttribute('transform', `translate(${f1(an[0] - RG['ank' + L][0])} ${f1(an[1] - RG['ank' + L][1])}) rotate(${f1(rot)} ${RG['ank' + L][0]} ${RG['ank' + L][1]})`); }
  for (const [L, ang, reach, side] of [['L', aL, rL, -1], ['R', aR, rR, 1]]) {
    const A = RG.arm[L], sh = A.sh, c = Math.cos(ang * Math.PI / 180), sn2 = Math.sin(ang * Math.PI / 180), v = [A.hand[0] - sh[0], A.hand[1] - sh[1]];
    const hand = [sh[0] + (v[0] * c - v[1] * sn2) * reach, sh[1] + (v[0] * sn2 + v[1] * c) * reach], el = ik(sh, hand, A.up, A.fore, side, cx, 1);
    const fl = Math.hypot(hand[0] - el[0], hand[1] - el[1]) || 1, wr = [hand[0] - (hand[0] - el[0]) / fl * 15, hand[1] - (hand[1] - el[1]) / fl * 15];
    const d = `M${sh[0]} ${sh[1]} L${f1(el[0])} ${f1(el[1])} L${f1(wr[0])} ${f1(wr[1])}`;
    A.p0.setAttribute('d', d); A.p1.setAttribute('d', d); A.hd.setAttribute('cx', f1(hand[0])); A.hd.setAttribute('cy', f1(hand[1]));
    const fa = A.upright ? -lean + Math.sin(t * 3) * 4 : Math.atan2(hand[1] - el[1], hand[0] - el[0]) * 180 / Math.PI - A.fa0;
    if (A.prop) A.prop.setAttribute('transform', `translate(${f1(hand[0])} ${f1(hand[1])}) rotate(${f1(fa)}) translate(${-A.hand[0]} ${-A.hand[1]})`);
    const hb = bodyT(hand); HANDS[who + L] = [X + (hb[0] - cx) * K, GY - jj + (hb[1] - 1712) * K]; }
  $(who + 'H').setAttribute('transform', `rotate(${f1(tilt)} ${NECK[who][0]} ${NECK[who][1]})`);
  const bl = ((t + 1.6 + off * 3) % 3.3) < .12 ? .1 : 1, ey = who === 'S' ? 905 : 918, e = Math.min(P.eye, bl);
  $(who + 'E').setAttribute('transform', `translate(0 ${ey}) scale(1 ${e.toFixed(2)}) translate(0 ${-ey})`);
  $(who + 'P').setAttribute('transform', `translate(${f1(P.lx * 13)} ${f1(P.ly * 14)})`);
  mouth(who, { ...P, mo });
}
// حركية عكسية بعظمتين: المفصل الأوسط (ركبة/كوع) على الجهة البعيدة عن مركز الجسم، و«عمق» يقصّر الانثناء الأمامي
function ik(a, b, u, f, side, cx, depth) {
  const dx = b[0] - a[0], dy = b[1] - a[1], D = Math.hypot(dx, dy) || 1, d = Math.min(D, u + f - .01), m = (u * u - f * f + d * d) / (2 * d), h = Math.sqrt(Math.max(0, u * u - m * m));
  const ux = dx / D, uy = dy / D, P = [a[0] + ux * m, a[1] + uy * m], k1 = [P[0] - uy * h, P[1] + ux * h], k2 = [P[0] + uy * h, P[1] - ux * h];
  const k = (k1[0] - cx) * side > (k2[0] - cx) * side ? k1 : k2; return [P[0] + (k[0] - P[0]) * depth, P[1] + (k[1] - P[1]) * depth];
}
const RIG = {
  S: { hipY: 1462, hipL: [316, 1462], hipR: [424, 1462], ankL: [316, 1655], ankR: [424, 1655], thigh: 99, shin: 99, cuff: true,
    arm: { L: { sh: [282, 1205], hand: [258, 1400], up: 100, fore: 100 }, R: { sh: [462, 1205], hand: [488, 1400], up: 100, fore: 100 } } },
  M: { hipY: 1452, hipL: [680, 1452], hipR: [760, 1452], ankL: [677, 1668], ankR: [764, 1668], thigh: 110, shin: 110, cuff: false,
    arm: { L: { sh: [642, 1212], hand: [614, 1385], up: 90, fore: 90 }, R: { sh: [798, 1212], hand: [826, 1385], up: 90, fore: 90 } } } };
function rigKid(who) {
  const NS = 'http://www.w3.org/2000/svg', g = $(who), kids = [...g.children], aL = $(who + 'aL'), cut = kids.indexOf(aL), pre = kids.slice(0, cut), RG = RIG[who];
  const mk = (tag, attrs, parent) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); parent.appendChild(e); return e; };
  const legs = document.createElementNS(NS, 'g'); legs.id = who + 'legs'; const body = document.createElementNS(NS, 'g'); body.id = who + 'body';
  const shoes = who === 'S' ? [pre[0], pre[1]] : [pre[2], pre[3]];
  pre.forEach(e => e.remove()); kids.slice(cut).forEach(e => body.appendChild(e)); g.appendChild(legs); g.appendChild(body);
  if (who === 'S') { const pv = mk('path', { d: 'M285 1380 H455 L458 1492 Q 370 1512 282 1492 Z', fill: 'url(#cord)' }, body); body.insertBefore(pv, body.firstChild); }
  for (const [L, i] of [['L', 0], ['R', 1]]) {
    if (who === 'S') { mk('path', { id: 'Slg' + L + '0', fill: 'none', stroke: '#3a2416', 'stroke-width': 80 }, legs); mk('path', { id: 'Slg' + L + '1', fill: 'none', stroke: 'url(#cord)', 'stroke-width': 66 }, legs); mk('path', { id: 'Scf' + L, stroke: '#4a2e18', 'stroke-width': 6 }, legs); }
    else { mk('path', { id: 'Mlg' + L + '0', fill: 'none', stroke: '#3a2416', 'stroke-width': 54 }, legs); mk('path', { id: 'Mlg' + L + '1', fill: 'none', stroke: '#4a4a52', 'stroke-width': 40 }, legs); }
    const ft = mk('g', { id: who + 'ft' + L }, legs); ft.appendChild(shoes[i]);
    mk('path', { d: who === 'S' ? ['M268 1702 H340', 'M408 1702 H480'][i] : ['M634 1700 H700', 'M748 1700 H812'][i], stroke: who === 'S' ? '#8a6a50' : '#ff8fb0', 'stroke-width': 6 }, ft); }
  body.appendChild($(who + 'aL')); body.appendChild($(who + 'aR'));   // الذراعان فوق الرأس لتصل اليد إلى الفم والشعر
  for (const L of ['L', 'R']) { const A = RG.arm[L], grp = $(who + 'a' + L), ch = [...grp.children]; A.p0 = ch[0]; A.p1 = ch[1]; A.hd = ch[2]; A.p0.setAttribute('stroke-linejoin', 'round'); A.p1.setAttribute('stroke-linejoin', 'round');
    const el = ik(A.sh, A.hand, A.up, A.fore, L === 'L' ? -1 : 1, who === 'S' ? 370 : 720, 1); A.fa0 = Math.atan2(A.hand[1] - el[1], A.hand[0] - el[0]) * 180 / Math.PI; }
}
// ---------- البوظة: كوز واحد بكرتين (وردية + نعناع) تصغران مع كل لحسة ----------
function coneSVG(hx, hy, t, s = 1) {
  const top = 1 - sm(seg(t, 32.5, 32.65)) * .35 - sm(seg(t, 33.15, 33.3)) * .35 - sm(seg(t, 33.9, 34.05)) * .3;
  const bot = 1 - sm(seg(t, 35.25, 35.4)) * .5 - sm(seg(t, 35.85, 36.0)) * .5, cone = 1 - sm(seg(t, 36.2, 36.8));
  if (cone <= .02) return '';
  const ch = 120 * cone, cw = 44;
  return `<g transform="translate(${hx} ${hy}) scale(${s})">
    <path d="M${-cw} ${-ch + 10} L0 30 L${cw} ${-ch + 10} Z" fill="#e8a94a"/><path d="M${-cw} ${-ch + 10} L0 30 L${cw} ${-ch + 10} Z" fill="url(#htY)"/><path d="M${-cw * .6} ${-ch * .5} l${cw * 1.1} ${ch * .3} M${cw * .6} ${-ch * .5} l${-cw * 1.1} ${ch * .3}" stroke="#b5702a" stroke-width="5"/>
    ${bot > .02 && cone > .9 ? `<circle cx="0" cy="${-ch - 10}" r="${f1(48 * bot)}" fill="#ff8cc2"/><circle cx="0" cy="${-ch - 10}" r="${f1(48 * bot)}" fill="url(#htPs)"/>` : ''}
    ${top > .02 ? `<circle cx="0" cy="${-ch - 70}" r="${f1(42 * top)}" fill="#9fe3d2"/><circle cx="0" cy="${-ch - 70}" r="${f1(42 * top)}" fill="url(#htT)"/><circle cx="8" cy="${f1(-ch - 70 - 46 * top)}" r="${f1(13 * top)}" fill="#e8243c"/>` : ''}</g>`;
}
function cones(t) {
  const holdR = t >= 30.9 && t < 31.95, holdL = t >= 31.95;
  $('coneR').innerHTML = holdR ? coneSVG(826, 1395, t) : ''; $('coneL').innerHTML = holdL ? coneSVG(614, 1395, t) : '';
}
// ---------- العربة: حركة، عجلات، ميلان الفرملة، ذراع البائع والنوتات ----------
function truck(t) {
  const x = trX(t), v = (trX(t + .02) - trX(t - .02)) / .04, acc = (trX(t + .04) - 2 * x + trX(t - .04)) / .0016;
  const tilt = clamp(-acc / 9000, -4, 4) + Math.sin(t * 9) * .4 * Math.min(1, Math.abs(v) / 300);
  $('truck').setAttribute('transform', `translate(${f1(x)} 1495) rotate(${f1(tilt)} 0 -40)`);
  const rot = (x / (2 * Math.PI * 50)) * 360; $('trW1').setAttribute('transform', `rotate(${f1(rot)})`); $('trW2').setAttribute('transform', `rotate(${f1(rot)})`);
  const open = eob(seg(t, 29.95, 30.2)) * (1 - sm(seg(t, 34.0, 34.3)));
  $('trAwn').setAttribute('transform', `translate(0 -300) scale(1 ${(1 + open * .6).toFixed(3)}) translate(0 300)`);
  // ذراع البائع تمدّ الكوز إلى يد ميراي
  let a = '';
  const ext = sm(seg(t, 30.15, 30.75)) * (1 - sm(seg(t, 31.0, 31.45)));
  if (ext > .01 && HANDS.MR) { const w0 = [-130, -215], tg = [HANDS.MR[0] - x + 18, HANDS.MR[1] - 1495 - 8], h = [lerp(w0[0], tg[0], ext), lerp(w0[1], tg[1], ext)], el = [(w0[0] + h[0]) / 2 - 10, Math.max(w0[1], h[1]) - 30 * ext];
    const d = `M${w0[0]} ${w0[1]} Q ${f1(el[0])} ${f1(el[1])} ${f1(h[0])} ${f1(h[1])}`;
    a = `<path d="${d}" stroke="${INK.n}" stroke-width="40" fill="none" stroke-linecap="round"/><path d="${d}" stroke="${INK.cream}" stroke-width="30" fill="none" stroke-linecap="round"/><circle cx="${f1(h[0])}" cy="${f1(h[1])}" r="16" fill="#f2c9a0" stroke="${INK.n}" stroke-width="4"/>`;
    if (t < 30.9) a += coneSVG(f1(h[0]), f1(h[1] + 4), t, K); }
  $('trArm').innerHTML = a;
  // نوتات اللحن تتطاير من العربة (رموز موسيقية مرسومة، لا كتابة)
  let n = ''; const playing = [[0, 1.7], [27.8, 30.2], [38.0, 39.3]];
  for (const [a0, a1] of playing) { if (t < a0 || t > a1 + 1.2) continue;
    for (let i = 0; i < 6; i++) { const st = a0 + i * .28, l = (t - st) / 1.2; if (l < 0 || l > 1 || st > a1) continue; const nx = (a0 === 38 ? 1080 - x - 40 : -60) + Math.sin(l * 6 + i) * 30 - l * 40, ny = -420 - l * 260;
      n += `<g transform="translate(${f1(nx)} ${f1(ny)}) scale(${(eob(l * 3) * 1.1).toFixed(2)}) rotate(${f1(Math.sin(t * 5 + i) * 15)})" opacity="${(1 - l).toFixed(2)}"><ellipse cx="0" cy="0" rx="13" ry="10" fill="${i % 2 ? INK.p : INK.b}" transform="rotate(-20)"/><path d="M11 -4 V-48 q 14 4 18 18" stroke="${i % 2 ? INK.p : INK.b}" stroke-width="6" fill="none" stroke-linecap="round"/></g>`; } }
  $('trNote').innerHTML = n;
}
// ---------- اللوح ----------
function board(t) {
  let x, rot = 0, y = 1626;
  if (t < 16.2) x = BOARD - camRaw(t);
  else if (t < RIDE[0]) x = 440 + Math.sin(t * 31) * 1.2;
  else { x = 440 - (camRaw(t) - camRaw(RIDE[0])); const p1 = seg(t, RIDE[0], 23.05), p2 = seg(t, 23.05, 23.5); rot = -55 * eob(p1) * (1 - p2 * p2) + (t > 23.5 ? Math.sin(seg(t, 23.5, 23.8) * Math.PI * 2) * 6 * (1 - seg(t, 23.5, 23.8)) : 0); y -= Math.sin(p1 * Math.PI) * 40; }
  $('board').setAttribute('transform', `translate(${f1(x)} ${f1(y)}) rotate(${f1(rot)} 180 22)`);
  const wr = (t < 16.2 ? 0 : camRaw(Math.min(t, RIDE[0]))) / (2 * Math.PI * 16) * 360; $('bw1').setAttribute('transform', `rotate(${f1(wr)} -140 22)`); $('bw2').setAttribute('transform', `rotate(${f1(wr)} 140 22)`);
  $('boardG').style.display = x < -400 || x > 1500 ? 'none' : '';
}
// ---------- حركة التوقيع «انزلاق الطبعة»: لوح الحبر الوردي ينزلق ثم يرتدّ + دفقة نقاط شبكية ----------
const SIG = [[1.75, 420, 1330, .7], [23.55, 420, 1380, 1.2], [30.9, 640, 1330, 1]];
function signature(t) {
  let dx = 6, dy = 4, s = '';
  for (const [t0, x, y, sc] of SIG) { const l = t - t0; if (l < 0 || l > 1.1) continue;
    const w = Math.exp(-l * 4.5) * Math.sin(l * 26) * 30 * sc; dx += w; dy += w * .55;
    const r = rnd(t0 * 100 | 0);
    for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2 + r() * .2, col = [INK.p, INK.y, INK.b][i % 3];
      for (let k = 0; k < 5; k++) { const d = (110 + k * 50) * eob(l * 2.2) * sc, rr = (16 - k * 2) * (1 - l) * sc; if (rr <= .5) continue;
        s += `<circle cx="${f1(x + Math.cos(a) * d)}" cy="${f1(y + Math.sin(a) * d)}" r="${f1(rr)}" fill="${col}" opacity=".7"/>`; } } }
  document.querySelectorAll('.misO').forEach(e => { e.setAttribute('dx', f1(dx)); e.setAttribute('dy', f1(dy)); });
  return s;
}
// خطوط السرعة، الريش، رذاذ البركة، الغبار، القلوب، والثلج
function effects(t) {
  let s = '';
  if (t > 16.6 && t < 22.7) { const r = rnd(8), fade = sm(seg(t, 16.6, 17.2)) * (1 - seg(t, 22.5, 22.7));
    for (let i = 0; i < 16; i++) { const y = 900 + r() * 800, L = 120 + r() * 200, sp = 2600 + r() * 900, x = 1300 - ((t * sp + r() * 3000) % 1900);
      s += `<path d="M${f1(x)} ${f1(y)} h${f1(L)}" stroke="${i % 2 ? INK.p : INK.b}" stroke-width="7" stroke-linecap="round" opacity="${(.7 * fade).toFixed(2)}"/>`; } }
  if (t > 10.9 && t < 13.0) { const r = rnd(12); for (let i = 0; i < 9; i++) { const st = 10.9 + r() * .6, l = (t - st) / 1.6; if (l < 0 || l > 1) continue; const x = 300 + r() * 380 + Math.sin(l * 9 + i) * 40, y = 950 + l * 520;
    s += `<ellipse cx="${f1(x)}" cy="${f1(y)}" rx="9" ry="22" fill="#c8d4f0" stroke="${INK.b}" stroke-width="3" transform="rotate(${f1(Math.sin(l * 8 + i) * 50)} ${f1(x)} ${f1(y)})" opacity="${(1 - l * .5).toFixed(2)}"/>`; } }
  if (t > 6.55 && t < 7.4) { const l = seg(t, 6.55, 7.4), px = PUD + 120 - camRaw(t); for (let i = 0; i < 8; i++) { const a = -Math.PI * (.15 + i * .1); s += `<circle cx="${f1(px + Math.cos(a) * l * 90)}" cy="${f1(1690 + Math.sin(a) * l * 110 + l * l * 120)}" r="${f1(9 * (1 - l))}" fill="#9cc4f2" stroke="${INK.b}" stroke-width="3"/>`; } }
  for (const [t0, x0, y0] of [[22.62, ROCK, 1650], [23.55, -1, 1650]]) { const l = seg(t, t0, t0 + .8); if (t < t0 || l >= 1) continue; const px = x0 < 0 ? 420 : x0 - camRaw(t);
    for (let i = 0; i < 7; i++) s += `<circle cx="${f1(px + (i - 3) * 30 * (1 + l * 2))}" cy="${f1(y0 - l * 40 - Math.abs(i - 3) * 6)}" r="${f1(22 * (1 - l) + 4)}" fill="url(#htN)" opacity="${(1 - l).toFixed(2)}"/>`; }
  for (let i = 0; i < 6; i++) { const st = 34.35 + i * .2, k = (t - st) / 1.4; if (k < 0 || k > 1) continue;
    s += `<path transform="translate(${f1(430 + (i - 2.5) * 46 + Math.sin(k * 6 + i) * 16)} ${f1(1080 - k * 260)}) scale(${(eob(k * 3) * 1.1).toFixed(2)})" d="M0 14 C-28 -4 -14 -28 0 -14 C14 -28 28 -4 0 14Z" fill="${i % 2 ? INK.p : 'url(#htP)'}" stroke="${INK.p}" stroke-width="3" opacity="${(1 - k).toFixed(2)}"/>`; }
  // ثلج شتوي خفيف
  const r = rnd(40); for (let i = 0; i < 34; i++) { const sp = 60 + r() * 70, x0 = r() * 1180, y = ((t * sp + r() * 2000) % 2000) - 60, x = (x0 + Math.sin(t * .9 + i) * 30 - camAt(t) * .3 * (r() < .5 ? .6 : 1)) % 1180;
    s += `<circle cx="${f1((x + 1180) % 1180 - 50)}" cy="${f1(y)}" r="${f1(5 + (i % 4) * 1.5)}" fill="#fff" stroke="${INK.b}" stroke-width="2" opacity=".9"/>`; }
  return s;
}
// ---------- مسح بالنقاط الشبكية يعيد الحلقة إلى بدايتها ----------
function wipe(t) {
  if (t < 39.15 || t > 39.95) return ''; const p = seg(t, 39.15, 39.95), R0 = Math.sin(p * Math.PI) * 48, sp = 60; if (R0 < .5) return '';
  let s = `<g fill="${INK.p}">`; for (let y = 0; y <= 1920 + sp; y += sp) for (let x = (y / sp % 2) * sp / 2; x <= 1080 + sp; x += sp) s += `<circle cx="${x}" cy="${y}" r="${f1(R0 * (0.75 + .25 * Math.sin(x * .01 + y * .007 + p * 6)))}"/>`;
  return s + '</g>';
}
// ---------- seek ----------
function seek(t) {
  t = clamp(t, 0, DUR - 1e-4);
  const cx = camAt(t);
  const shake = (l => l > 0 && l < .35 ? Math.sin(l * 70) * 10 * (1 - l / .35) : 0)(t - 23.55);
  $('camZ').setAttribute('transform', `translate(540 1300) scale(${(1.02 + Math.sin(t * .3) * .004).toFixed(4)}) translate(-540 -1300) translate(0 ${f1(shake)})`);
  $('sunG').setAttribute('transform', `translate(${f1(820 - cx * .01)} 330)`); $('clouds').setAttribute('transform', `translate(${f1(-cx * .05 - t * 8)} 0)`);
  for (const L of ['far', 'mid', 'ground', 'near']) { const ox = cx * PAR[L]; $(L + 'G').setAttribute('transform', `translate(${f1(-ox)} 0)`);
    tiles[L].forEach((_, k) => { const a = k * TW - ox; $(L + k).style.display = a > 1300 || a + TW < -250 ? 'none' : ''; }); }
  $('dynG').setAttribute('transform', `translate(${f1(-cx)} 0)`); $('pud').style.display = Math.abs(PUD - cx - 540) < 900 ? '' : 'none';
  $('flock').innerHTML = Math.abs(FLOCK - cx - 540) < 1400 && t < 14 ? flock(t) : '';
  kid('S', t); kid('M', t); cones(t); truck(t); board(t);
  $('fx').innerHTML = effects(t) + signature(t);
  $('wipe').innerHTML = wipe(t);
  $('grainSeed').setAttribute('seed', (Math.floor(t * 12) % 30) + 1);
  return true;
}
// ---------- ملابس الشتاء الجديدة + تجهيز الشخصيتين ----------
function setupKids() {
  const NS = 'http://www.w3.org/2000/svg', add = (parent, id, html, before) => { const g = document.createElementNS(NS, 'g'); if (id) g.id = id; g.innerHTML = html || ''; before ? parent.insertBefore(g, before) : parent.appendChild(g); return g; };
  const S = $('S'), M = $('M');
  // أحذية شتوية: جزمة كحلية لسند وصفراء لميراي
  S.children[0].setAttribute('fill', INK.n); S.children[1].setAttribute('fill', INK.n); M.children[2].setAttribute('fill', INK.y); M.children[3].setAttribute('fill', INK.y);
  // سند: سترة منفوخة زرقاء بخياطة أفقية وسحّاب أصفر وجيب وردي
  add(S, null, `<path d="M254 1156 Q 370 1118 486 1156 L496 1420 Q 370 1444 244 1420 Z" fill="${INK.b}"/>
    <path d="M252 1222 Q 370 1244 488 1222 M250 1290 Q 370 1312 490 1290 M248 1358 Q 370 1380 492 1358" fill="none" stroke="#86b0f0" stroke-width="8"/>
    <path d="M370 1150 V1432" stroke="${INK.y}" stroke-width="10"/><rect x="398" y="1300" width="62" height="54" rx="10" fill="${INK.p}"/>
    <path d="M296 1150 Q 370 1186 444 1150 L440 1112 Q 370 1142 300 1112 Z" fill="${INK.b}"/>`, $('SaR'));
  // وشاح وردي مخطّط
  const neckS = [...S.children].find(e => e.tagName === 'rect' && e.getAttribute('y') === '1110');
  add(S, null, `<path d="M314 1118 Q 370 1150 426 1118 L430 1164 Q 370 1196 310 1164 Z" fill="${INK.p}"/><path d="M322 1136 Q 370 1162 418 1136" stroke="${INK.y}" stroke-width="8" fill="none"/>
    <path d="M324 1156 L300 1282 L344 1290 L360 1164 Z" fill="${INK.p}"/><path d="M314 1210 l38 6 M308 1248 l38 6" stroke="${INK.y}" stroke-width="8"/><path d="M302 1284 l-4 18 M316 1286 l-2 18 M330 1288 l0 18" stroke="${INK.p}" stroke-width="6"/>`, neckS.nextSibling);
  // قبعة صوف صفراء ببكرة وردية
  add($('SH').firstElementChild, null, `<path d="M206 800 Q 196 600 370 584 Q 544 600 534 800 Z" fill="${INK.y}"/><path d="M206 800 Q 196 600 370 584 Q 544 600 534 800 Z" fill="url(#htP)" opacity=".25"/>
    <path d="M196 816 Q 370 768 544 816 L542 768 Q 370 722 198 768 Z" fill="${INK.p}"/><path d="M230 782 v30 M270 770 v32 M310 762 v32 M350 758 v32 M390 758 v32 M430 762 v32 M470 770 v32 M510 780 v30" stroke="#ffd0e6" stroke-width="6"/>
    <circle cx="370" cy="572" r="46" fill="${INK.p}"/><circle cx="370" cy="572" r="46" fill="url(#htY)" opacity=".5"/>`);
  // ميراي: معطف وردي بأزرار خشبية صفراء وحافة كريمية
  add(M, null, `<path d="M624 1158 Q 720 1126 816 1158 L850 1508 Q 720 1544 590 1508 Z" fill="${INK.p}"/><path d="M624 1158 Q 720 1126 816 1158 L850 1508 Q 720 1544 590 1508 Z" fill="url(#htPs)" opacity=".5"/>
    <path d="M594 1480 Q 720 1516 846 1480 L850 1508 Q 720 1544 590 1508 Z" fill="${INK.cream}"/><path d="M720 1190 V1520" stroke-width="5"/>
    ${[1250, 1325, 1400].map(y => `<rect x="738" y="${y - 9}" width="40" height="18" rx="9" fill="${INK.y}"/><path d="M718 ${y} h20" stroke="${INK.n}" stroke-width="5"/>`).join('')}`, $('MaR'));
  const neckM = [...M.children].find(e => e.tagName === 'rect' && e.getAttribute('y') === '1110');
  add(M, null, `<path d="M666 1120 Q 720 1152 774 1120 L778 1166 Q 720 1198 662 1166 Z" fill="${INK.t}"/><path d="M672 1140 Q 720 1166 768 1140" stroke="${INK.y}" stroke-width="8" fill="none"/>
    <path d="M748 1158 L770 1284 L812 1276 L780 1152 Z" fill="${INK.t}"/><path d="M758 1206 l36 -6 M764 1244 l36 -6" stroke="${INK.y}" stroke-width="8"/>`, neckM.nextSibling);
  // غطاء أذنين فرو كريمي بحزام كحلي
  add($('MH').firstElementChild, null, `<path d="M590 900 Q 594 700 720 692 Q 846 700 850 900" stroke="${INK.n}" stroke-width="16" fill="none"/>
    <circle cx="588" cy="914" r="52" fill="${INK.cream}"/><circle cx="588" cy="914" r="52" fill="url(#htPs)" opacity=".55"/><circle cx="852" cy="914" r="52" fill="${INK.cream}"/><circle cx="852" cy="914" r="52" fill="url(#htPs)" opacity=".55"/>`);
  // أكمام بلون الملابس الجديدة، وقفازات
  for (const [g, col, mit] of [['SaL', INK.b, INK.y], ['SaR', INK.b, INK.y], ['MaL', INK.p, INK.t], ['MaR', INK.p, INK.t]]) { const ch = $(g).children; ch[0].setAttribute('stroke-width', +ch[0].getAttribute('stroke-width') + 8); ch[1].setAttribute('stroke', col); ch[1].setAttribute('stroke-width', +ch[1].getAttribute('stroke-width') + 8); ch[2].setAttribute('fill', mit); }
  RIG.M.arm.R.prop = add($('MaR'), 'coneR'); RIG.M.arm.L.prop = add($('MaL'), 'coneL'); RIG.M.arm.R.upright = RIG.M.arm.L.upright = true;
  rigKid('S'); rigKid('M');
  $('truckL').innerHTML = truckSVG(); $('boardG').innerHTML = boardSVG();
}
buildWorld(); setupKids();
window.seek = seek; window.DURATION = DUR; window.engineReady = Promise.resolve(true); seek(0);
