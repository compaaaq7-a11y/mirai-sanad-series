// «الغابة الورقية السحرية» — البرومبت 14 بشكل سند وميراي الرسمي، بأسلوب «ورقٌ ونور».
// كل شيء «على اثنين» (12 رسمة في الثانية) لإحساس الستوب موشن؛ seek(t) حتمي يُعيد نفس الإطار دائماً.
// القصة بلا كلام: قفزة فرح ← الغابة ترد بالزهور ← تبادل قفزات (أرجوحة) ← القفزة الكبرى والكوكبة الذهبية ← ضحك ← تعود للوضع الأول (حلقة).
(() => {
  const DUR = 14, FPS_DRAW = 12, INK = '#2b1d14';
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const lerp = (a, b, k) => a + (b - a) * k;
  const seg = (t, a, b) => clamp((t - a) / (b - a));
  const sm = k => k * k * (3 - 2 * k);
  const eob = k => { const c = 1.9; k = clamp(k); return 1 + (c + 1) * Math.pow(k - 1, 3) + c * Math.pow(k - 1, 2); };   // ease-out-back
  const rnd = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const $ = id => document.getElementById(id);
  const f1 = x => x.toFixed(1);

  // ===== الشخصيات: محاور الدوران من الرسم نفسه =====
  const firstM = id => { const d = $(id).querySelector('path').getAttribute('d').match(/M\s*([\d.]+)[ ,]([\d.]+)/); return [+d[1], +d[2]]; };
  const P = { SaL: firstM('SaL'), SaR: firstM('SaR'), MaL: firstM('MaL'), MaR: firstM('MaR') };
  const BB = {}; ['SE', 'SP', 'ME', 'MP'].forEach(id => { const b = $(id).getBBox(); BB[id] = [b.x + b.width / 2, b.y + b.height / 2]; });
  const NS = 'http://www.w3.org/2000/svg', HAPPY = {};
  for (const [w, e] of [['S', 'SE'], ['M', 'ME']]) { const h = document.createElementNS(NS, 'path'); h.setAttribute('fill', 'none'); h.setAttribute('stroke', '#3a2416'); h.setAttribute('stroke-width', '9'); h.setAttribute('stroke-linecap', 'round'); $(e).after(h); HAPPY[w] = h; }
  const EYES = { S: [[315, 905], [425, 905]], M: [[664, 918], [776, 918]] }, MOUTH = { S: [370, 1012, 'SM', 'ST'], M: [716, 1030, 'MM', 'MT'] };
  function face(w, eye, open) {
    const e = w === 'S' ? 'SE' : 'ME', happy = eye < .45;
    $(e).setAttribute('opacity', happy ? 0 : 1);
    HAPPY[w].setAttribute('d', happy ? EYES[w].map(([x, y]) => `M${x - 32} ${y + 12} Q ${x} ${y - 30} ${x + 32} ${y + 12}`).join(' ') : '');
    const [x, y, m, tg] = MOUTH[w], ww = w === 'M' ? 17 + 5 * open : 30 + 12 * open, dd = w === 'M' ? 5 + 20 * open : 10 + 46 * open;   // ميراي: ابتسامة صغيرة ناعمة (ملاحظة صاحب القناة)
    $(m).setAttribute('d', `M${x - ww} ${y} Q ${x} ${y + 8} ${x + ww} ${y} Q ${x + ww * .7} ${y + dd} ${x} ${y + dd} Q ${x - ww * .7} ${y + dd} ${x - ww} ${y} Z`);
    $(tg).setAttribute('d', open > (w === 'M' ? .6 : .3) ? `M${x - ww * .45} ${y + dd * .82} Q ${x} ${y + dd * .45} ${x + ww * .45} ${y + dd * .82} Q ${x} ${y + dd * 1.02} ${x - ww * .45} ${y + dd * .82} Z` : '');
  }
  const FEET = { S: [370, 1712], M: [721, 1712] }, NECK = { S: [370, 1175], M: [720, 1180] };
  // تحجيم المجموعة: الكاميرا أبعد (الشخصيتان ≈ ثلث الارتفاع) وسط الفسحة
  const K = 0.6, CX = 545, GROUND = 1600;
  $('chars').setAttribute('transform', `translate(${CX} ${GROUND}) scale(${K}) translate(${-CX} -1712)`);
  ['S', 'M'].forEach(w => $(w).setAttribute('filter', 'url(#fxSticker)'));

  // قفزة واحدة بمبادئ ديزني: تحضير (انضغاط) ← انطلاق (تمدد) ← قوس في الهواء ← هبوط (انضغاط) ← ارتداد
  function jump(t, t0, H = 260, ant = .22) {
    const l = t - t0, air = .5 + H / 1400;
    if (l < 0 || l > ant + air + .35) return null;
    const r = { y: 0, sx: 1, sy: 1, arm: 0, eye: 1, open: .5 };
    if (l < ant) { const k = sm(l / ant); r.sy = 1 - .14 * k; r.sx = 1 + .08 * k; r.arm = -.18 * k; r.y = 0; }
    else if (l < ant + air) { const u = (l - ant) / air; r.y = -H * 4 * u * (1 - u); const st = Math.max(0, 1 - u * 3.2) * .14 + Math.max(0, u * 3.2 - 2.2) * .06; r.sy = 1 + st; r.sx = 1 - st * .55; r.arm = sm(clamp(u * 2.4)); r.eye = .2; r.open = 1; }
    else { const v = (l - ant - air) / .35; r.sy = 1 - .16 * Math.exp(-v * 5) * Math.cos(v * 9); r.sx = 1 + .1 * Math.exp(-v * 5) * Math.cos(v * 9); r.arm = (1 - sm(v)) * .9; r.eye = lerp(.2, 1, sm(v)); r.open = lerp(1, .5, sm(v)); }
    return r;
  }
  const LAND = (t0, H = 260, ant = .22) => t0 + ant + .5 + H / 1400;
  // جدول القفزات (ميراي تتأخر قليلاً: تداخل الحركة) — القفزة الأولى في الثانية الأولى = خطّاف
  const JS = { S: [[.25, 230], [1.45, 230], [2.65, 240], [6.0, 200], [7.2, 200], [8.6, 430, .45]],
               M: [[.4, 220], [1.6, 230], [2.8, 240], [6.6, 200], [7.8, 200], [8.68, 420, .45]] };
  const landings = [];
  for (const w of ['S', 'M']) for (const [t0, H, a] of JS[w]) landings.push([LAND(t0, H, a || .22), w, H]);

  function pose(w, t) {
    let r = { y: 0, sx: 1, sy: 1, arm: 0, eye: 1, open: .3 };
    for (const [t0, H, a] of JS[w]) { const j = jump(t, t0, H, a || .22); if (j) { r = j; break; } }
    // تنفّس دائم (لا تجمّد أبداً)
    const br = Math.sin(t * 2.4 + (w === 'M' ? 1.3 : 0)) * .012;
    r.sy *= 1 + br; r.sx *= 1 - br * .5;
    // 3.9–5.6: الغابة تزهر — يلتفتان مندهشين ويشيران؛ 10.6–13: ضحك (اهتزاز الكتفين وعيون مغمضة فرحاً)
    const look = sm(seg(t, 3.9, 4.3)) * (1 - sm(seg(t, 5.3, 5.8)));
    r.tilt = (w === 'S' ? -1 : 1) * 7 * look;
    r.point = look;
    const gig = sm(seg(t, 10.7, 11.0)) * (1 - sm(seg(t, 12.6, 13.2)));
    if (gig > 0) { r.y += -Math.abs(Math.sin(t * 15 + (w === 'M' ? .8 : 0))) * 14 * gig; r.eye = Math.min(r.eye, lerp(1, .2, gig)); r.tilt = (w === 'S' ? 1 : -1) * 9 * gig + Math.sin(t * 7) * 3 * gig; r.arm = Math.max(r.arm, .12 * gig); r.open = lerp(r.open, .55 + .45 * Math.abs(Math.sin(t * 15)), gig); }
    if (look > 0) r.open = lerp(r.open, .75, look);
    // رمش
    const bl = [2.1, 5.0, 7.0, 13.5].some(b => Math.abs(t - b - (w === 'M' ? .1 : 0)) < .07); if (bl) r.eye = .1;
    return r;
  }
  function applyPose(w, r, t) {
    const [fx, fy] = FEET[w];
    $(w).setAttribute('transform', `translate(0 ${f1(r.y)}) translate(${fx} ${fy}) scale(${r.sx.toFixed(3)} ${r.sy.toFixed(3)}) translate(${-fx} ${-fy})`);
    const L = w === 'S' ? 'SaL' : 'MaL', R = w === 'S' ? 'SaR' : 'MaR';
    // تأخّر الأطراف: الذراعان تتبعان الجسم بفارق، وتتأرجحان قليلاً
    const sw = Math.sin(t * 3 + (w === 'M' ? 2 : 0)) * 3;
    let aL = 150 * r.arm + sw, aR = -150 * r.arm - sw;
    if (r.point) { if (w === 'S') aL = Math.max(aL, 95 * r.point); else aR = Math.min(aR, -95 * r.point); }
    $(L).setAttribute('transform', `rotate(${f1(aL)} ${P[L][0]} ${P[L][1]})`);
    $(R).setAttribute('transform', `rotate(${f1(aR)} ${P[R][0]} ${P[R][1]})`);
    const H = w === 'S' ? 'SH' : 'MH', [nx, ny] = NECK[w];
    $(H).setAttribute('transform', `rotate(${f1(r.tilt || 0)} ${nx} ${ny}) translate(0 ${f1(-r.arm * 6)})`);
    const ey = r.eye < .45 ? 1 : r.eye; for (const e of (w === 'S' ? ['SE'] : ['ME'])) { const [ex, ey0] = BB[e]; $(e).setAttribute('transform', `translate(${ex} ${ey0}) scale(1 ${ey.toFixed(2)}) translate(${-ex} ${-ey0})`); }
    face(w, r.eye, r.open);
  }

  // ===== عالم الورق =====
  const edge = (d, op = .5, w = 3) => `<path d="${d}" fill="none" stroke="${INK}" stroke-width="${w}" opacity="${op}" stroke-linejoin="round"/>`;
  function pine(x, b, h, w, lit, sh, tiers = 3) { let s = `<rect x="${x - 9}" y="${b - h * .22}" width="18" height="${h * .22}" fill="#8a5a34"/>`, o = '';
    for (let i = 0; i < tiers; i++) { const y0 = b - h * .18 - i * h * .24, top = y0 - h * .42, ww = w * (1 - i * .2);
      s += `<path d="M${x - ww / 2} ${y0} L${x} ${top} L${x} ${y0} Z" fill="${lit}"/><path d="M${x} ${top} L${x + ww / 2} ${y0} L${x} ${y0} Z" fill="${sh}"/>`;
      o += `M${x - ww / 2} ${y0} L${x} ${top} L${x + ww / 2} ${y0} Z `; }
    return s + edge(o); }
  function roundTree(x, b, h, rad, lit, sh) { const cy = b - h - rad * .5;
    return `<rect x="${x - 11}" y="${b - h}" width="22" height="${h}" fill="#946238"/><circle cx="${x}" cy="${cy}" r="${rad}" fill="${sh}"/><path d="M${x} ${cy - rad} A ${rad} ${rad} 0 0 0 ${x} ${cy + rad} Z" fill="${lit}"/><circle cx="${x}" cy="${cy}" r="${rad}" fill="url(#dotsP)"/><circle cx="${x}" cy="${cy}" r="${rad}" fill="none" stroke="${INK}" stroke-width="3" opacity=".5"/>`; }
  function bush(x, b, r0, lit, sh) { let s = '', o = ''; for (const [dx, dy, k] of [[-1, 0, .8], [0, -.45, 1], [1, 0, .85], [.5, .1, .7], [-.5, .1, .7]]) { const r = r0 * k, cx = x + dx * r0 * .9, cy = b - r * .6 + dy * r0;
      s += `<circle cx="${cx}" cy="${cy}" r="${r}" fill="${sh}"/><path d="M${cx - r} ${cy} A ${r} ${r} 0 0 1 ${cx + r * .7} ${cy - r * .7} L ${cx} ${cy} Z" fill="${lit}"/>`; o += `<circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="${INK}" stroke-width="3" opacity=".35"/>`; }
    return s + o; }
  function mushroom(x, b, s, cap = '#e2574c') { return `<g transform="translate(${x} ${b}) scale(${s})"><path d="M-14 0 Q -12 -46 -8 -58 H 8 Q 12 -46 14 0 Z" fill="#fbf1dc"/><path d="M-48 -52 Q -44 -100 0 -104 Q 44 -100 48 -52 Q 0 -40 -48 -52 Z" fill="${cap}"/><path d="M0 -104 Q 44 -100 48 -52 Q 20 -46 0 -48 Z" fill="#000" opacity=".12"/><circle cx="-20" cy="-76" r="8" fill="#fff8ea"/><circle cx="12" cy="-86" r="6" fill="#fff8ea"/><circle cx="26" cy="-66" r="7" fill="#fff8ea"/>${edge('M-48 -52 Q -44 -100 0 -104 Q 44 -100 48 -52 Q 0 -40 -48 -52 Z M-14 0 Q -12 -46 -8 -58 M14 0 Q 12 -46 8 -58', .55, 3 / s)}</g>`; }
  function flower(x, y, k, c, rot) { if (k <= 0) return ''; let s = `<path d="M${x} ${y + 70 * k} Q ${x - 6} ${y + 30 * k} ${x} ${y}" stroke="#4f9a5a" stroke-width="7" fill="none"/>`;
    s += `<g transform="translate(${x} ${y}) rotate(${rot}) scale(${k.toFixed(3)})">`;
    for (let i = 0; i < 6; i++) s += `<ellipse transform="rotate(${i * 60})" cx="0" cy="-24" rx="13" ry="24" fill="${c}" stroke="${INK}" stroke-width="2.5" stroke-opacity=".45"/>`;
    return s + `<circle r="12" fill="#ffd25a" stroke="${INK}" stroke-width="2.5" stroke-opacity=".45"/></g>`; }
  function fern(x, y, len, ang, c, c2, sway) { let s = `<g transform="translate(${x} ${y}) rotate(${f1(ang + sway)})"><path d="M0 0 Q ${len * .1} ${-len * .5} 0 ${-len}" stroke="${c2}" stroke-width="9" fill="none"/>`;
    for (let i = 1; i < 9; i++) { const yy = -len * i / 9, w = 70 * (1 - i / 10);
      s += `<path d="M0 ${yy} Q ${-w * .6} ${yy - 30} ${-w} ${yy - 10} Q ${-w * .5} ${yy + 6} 0 ${yy} Z" fill="${c}"/><path d="M0 ${yy} Q ${w * .6} ${yy - 30} ${w} ${yy - 10} Q ${w * .5} ${yy + 6} 0 ${yy} Z" fill="${c2}"/>`; }
    return s + '</g>'; }

  // زهور تنبت حول الشخصيتين عند كل هبوط (الغابة «ترد» على الفرح)
  const FLW = [];
  { const r = rnd(5), cols = ['#ff8fb0', '#ffb15a', '#b48cff', '#6fc6ff', '#ff7a6a', '#fff1a8'];
    landings.filter(l => l[0] > 3 && l[0] < 4.2 || l[0] > 9).forEach(() => {});
    const times = [3.95, 4.1, 4.25, 4.4, 4.55, 4.7, 4.85, 5.0, 5.15, 5.3];
    times.forEach((tb, i) => { const side = i % 2 ? 1 : -1; FLW.push({ t: tb, x: 545 + side * (300 + r() * 160), y: 1560 + r() * 90, c: cols[i % cols.length], rot: r() * 40 }); }); }

  function backWorld(t, boil) {
    const cam = Math.sin(t / DUR * Math.PI * 2) * 14;   // انزلاق كاميرا بطيء يعود لنقطته (حلقة)
    let s = '';
    // شمس ورقية بأشعة تدور خطوة خطوة
    const sx = 820, sy = 330;
    s += `<g filter="url(#fxLayer)"><g transform="translate(${sx} ${sy}) rotate(${f1(t * 6)})">${[...Array(14)].map((_, i) => `<path transform="rotate(${i * 360 / 14})" d="M-18 -150 L18 -150 L0 -${215 + (i % 2) * 25} Z" fill="${i % 2 ? '#ffcf7a' : '#ffb85a'}"/>`).join('')}</g>
      <circle cx="${sx}" cy="${sy}" r="118" fill="#ffc94a"/><path d="M${sx} ${sy - 118} A 118 118 0 0 1 ${sx} ${sy + 118} Z" fill="#e8892a" opacity=".35"/><circle cx="${sx}" cy="${sy}" r="118" fill="url(#dotsP)" opacity=".7"/><circle cx="${sx}" cy="${sy}" r="118" fill="none" stroke="${INK}" stroke-width="3" opacity=".5"/></g>`;
    // غيوم ورقية
    for (let k = 0; k < 3; k++) { const x = 160 + k * 330 + Math.sin(t * .4 + k) * 20 + boil(k), y = 520 + (k % 2) * 140;
      s += `<g transform="translate(${f1(x)} ${y}) scale(${.8 + (k % 2) * .25})" filter="url(#fxLayer)"><path d="M-120 40 Q -120 -2 -70 4 Q -50 -42 6 -24 Q 50 -60 94 -12 Q 136 -6 130 40 Z" fill="#fffaf0"/>${edge('M-120 40 Q -120 -2 -70 4 Q -50 -42 6 -24 Q 50 -60 94 -12 Q 136 -6 130 40 Z', .35)}</g>`; }
    // الطبقة البعيدة: تلال وصنوبر بنفسجي
    s += `<g transform="translate(${f1(cam * .2)} 0)" filter="url(#fxLayer)"><path d="M-100 1180 Q 120 980 340 1110 Q 560 960 800 1100 Q 980 1000 1200 1120 V 1700 H -100 Z" fill="#c4b3e0"/><path d="M340 1110 Q 560 960 800 1100 V1700 H340Z" fill="#b2a0d4" opacity=".6"/>`;
    const r1 = rnd(11); for (let i = 0; i < 11; i++) { const x = -60 + i * 115 + r1() * 40, h = 190 + r1() * 120; s += pine(x, 1150 + r1() * 40, h, 120 + r1() * 30, '#a996cf', '#8f7bbd', 3); }
    s += '</g>';
    // الطبقة الوسطى: أشجار خضراء مستديرة وصنوبر
    s += `<g transform="translate(${f1(cam * .45)} 0)" filter="url(#fxLayer)"><path d="M-100 1330 Q 200 1230 540 1290 Q 860 1220 1200 1320 V 1800 H -100 Z" fill="#7cc79a"/>`;
    const r2 = rnd(23); for (let i = 0; i < 8; i++) { const x = -40 + i * 165 + r2() * 50, b = 1320 + r2() * 30, sw = Math.sin(t * 1.6 + i) * 2;
      if (Math.abs(x - 545) < 150) continue;
      s += `<g transform="rotate(${f1(sw)} ${x} ${b})">` + (i % 2 ? pine(x, b, 260 + r2() * 90, 170, '#5fb07e', '#3f8a62', 4) : roundTree(x, b, 120 + r2() * 60, 80 + r2() * 25, '#6cc07a', '#469a5a')) + '</g>'; }
    s += '</g>';
    return s;
  }
  function midWorld(t, boil) {
    const cam = Math.sin(t / DUR * Math.PI * 2) * 14;
    let s = `<g transform="translate(${f1(cam * .8)} 0)">`;
    // أرض الفسحة
    s += `<g filter="url(#fxLayer)"><path d="M-100 1500 Q 540 1430 1180 1500 V 2000 H -100 Z" fill="#a9da8a"/><path d="M-100 1500 Q 540 1430 1180 1500 V 1530 Q 540 1470 -100 1530 Z" fill="#c2e8a2"/><rect x="-100" y="1700" width="1300" height="300" fill="url(#dotsP)" opacity=".7"/>${edge('M-100 1500 Q 540 1430 1180 1500')}</g>`;
    // شجيرات وفطر على الجانبين
    s += `<g filter="url(#fxLayer)">${bush(70, 1520, 95, '#5bb36a', '#3e8f50')}${bush(1010, 1515, 105, '#5bb36a', '#3e8f50')}${bush(250, 1500, 60, '#78c47c', '#559f5e')}${bush(860, 1498, 64, '#78c47c', '#559f5e')}</g>`;
    s += `<g filter="url(#fxDrop)">${mushroom(170 + boil(1), 1600, 1.15)}${mushroom(240 + boil(2), 1625, .7, '#ff8a5a')}${mushroom(920 + boil(3), 1610, 1.0, '#b06ae0')}${mushroom(980 + boil(4), 1640, .6)}</g>`;
    // زهور ورقية تنبت على الهبوط
    let fl = ''; for (const f of FLW) { const k = eob(seg(t, f.t, f.t + .35)) * (1 - sm(seg(t, 13.0, 13.6))); fl += flower(f.x, f.y - 70, k, f.c, f.rot + Math.sin(t * 2 + f.x) * 6); }
    s += `<g filter="url(#fxDrop)">${fl}</g>`;
    return s + '</g>';
  }
  function frontWorld(t, boil) {
    const cam = Math.sin(t / DUR * Math.PI * 2) * 14;
    let s = `<g transform="translate(${f1(cam * 1.4)} 0)" filter="url(#fxDrop)">`;
    // سرخس كبير يؤطّر الأسفل (أسرع طبقة)
    s += fern(-20, 1980, 520, 28, '#2f7a4c', '#24643d', Math.sin(t * 1.3) * 2);
    s += fern(90, 2000, 420, 12, '#3b8c58', '#2c7046', Math.sin(t * 1.5 + 1) * 2);
    s += fern(1100, 1990, 540, -30, '#2f7a4c', '#24643d', Math.sin(t * 1.2 + 2) * 2);
    s += fern(990, 2010, 400, -12, '#3b8c58', '#2c7046', Math.sin(t * 1.4 + 3) * 2);
    // أغصان معلّقة بأوراق ورقية في الزاويتين العلويتين
    for (const [x0, dir] of [[-30, 1], [1110, -1]]) { let d = `M${x0} -20 Q ${x0 + dir * 160} 120 ${x0 + dir * 120} 330`; s += `<path d="${d}" stroke="#5a3a22" stroke-width="12" fill="none"/>`;
      for (let i = 0; i < 6; i++) { const u = i / 6, x = x0 + dir * (60 + 120 * Math.sin(u * 2.6)), y = 20 + u * 300, a = dir * (40 + Math.sin(t * 2 + i) * 8);
        s += `<path transform="translate(${f1(x)} ${f1(y)}) rotate(${f1(a)})" d="M0 0 Q 26 -22 56 0 Q 26 22 0 0 Z" fill="${i % 2 ? '#4f9e63' : '#6dbb70'}" stroke="${INK}" stroke-width="2.5" stroke-opacity=".4"/>`; } }
    return s + '</g>';
  }

  // يراعات ورقية متوهّجة + أوراق تتساقط بعد القفزة الكبرى + شرارات الهبوط + الكوكبة
  function fx(t) {
    let s = '';
    const r = rnd(41);
    for (let i = 0; i < 16; i++) { const bx = r() * 1080, by = 700 + r() * 800, ph = r() * 6.28, x = bx + Math.sin(t * .7 + ph) * 40, y = by + Math.cos(t * .5 + ph) * 30, tw = .5 + .5 * Math.sin(t * 3 + ph);
      s += `<g filter="url(#fxGlow)" opacity="${(.45 + .55 * tw).toFixed(2)}"><path transform="translate(${f1(x)} ${f1(y)}) rotate(45)" d="M-7 -7 H7 V7 H-7 Z" fill="#ffe08a"/></g>`; }
    // شرارات مربّعة على كل هبوط
    for (const [tl, w, H] of landings) { const l = t - tl; if (l < 0 || l > .5) continue; const cx = (w === 'S' ? 370 : 721 - 0) * K + CX * (1 - K), rr = rnd(tl * 100 | 0), n = H > 400 ? 18 : 9;
      for (let i = 0; i < n; i++) { const a = Math.PI + rr() * Math.PI, d = 40 + l * (220 + rr() * 200), sz = Math.round((1 - l / .5) * (H > 400 ? 18 : 12));
        if (sz > 1) s += `<rect x="${Math.round((cx + Math.cos(a) * d) / 4) * 4}" y="${Math.round((GROUND + Math.sin(a) * d * .6) / 4) * 4}" width="${sz}" height="${sz}" fill="${['#ffd27a', '#ff8fb0', '#7ad0ff', '#fffaf0'][i % 4]}" stroke="${INK}" stroke-width="1.5" stroke-opacity=".4"/>`; } }
    // أوراق ورقية تتساقط بعد الهبوط الكبير
    const big = LAND(8.6, 430, .45), lk = t - big;
    if (lk > 0 && lk < 4.5) { const rr = rnd(77); for (let i = 0; i < 14; i++) { const x0 = rr() * 1080, sp = 260 + rr() * 140, y = -60 + lk * sp - rr() * 200, x = x0 + Math.sin(lk * 2.2 + i) * 60;
      if (y > -60 && y < 1900) s += `<path filter="url(#fxDrop)" transform="translate(${f1(x)} ${f1(y)}) rotate(${f1(lk * 160 * (i % 2 ? 1 : -1) + i * 40)})" d="M0 0 Q 18 -16 40 0 Q 18 16 0 0 Z" fill="${['#ffb15a', '#ff7a6a', '#7cc79a', '#ffd25a'][i % 4]}" stroke="${INK}" stroke-width="2" stroke-opacity=".45"/>`; } }
    // حركة التوقيع «الكوكبة»: نقاط ذهبية تنطلق من أيدي الشخصيتين في ذروة القفزة الكبرى وترسم نجمة
    const t0 = 8.6 + .45 + .25, l = t - t0;
    if (l > 0 && l < 4.2) { const n = 10, fade = 1 - seg(l, 3.3, 4.2), cx = 545, cy = 640;
      const pts = [...Array(n)].map((_, i) => { const a = -Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? 95 : 230; return [cx + Math.cos(a) * rr, cy + Math.sin(a) * rr]; });
      const hands = [[330, 1080], [760, 1080]];
      const pos = pts.map(([x, y], i) => { const k = eob(seg(l, i * .04, .6 + i * .04)), [hx, hy] = hands[i % 2]; return [lerp(hx, x, k), lerp(hy, y, k)]; });
      const dk = seg(l, .7, 1.6), segs = Math.floor(dk * n), part = dk * n - segs; let d = '';
      for (let i = 0; i < segs; i++) { const a = pos[i], b = pos[(i + 1) % n]; d += `M${f1(a[0])} ${f1(a[1])} L${f1(b[0])} ${f1(b[1])} `; }
      if (segs < n) { const a = pos[segs], b = pos[(segs + 1) % n]; d += `M${f1(a[0])} ${f1(a[1])} L${f1(lerp(a[0], b[0], part))} ${f1(lerp(a[1], b[1], part))}`; }
      s += `<g filter="url(#fxGold)" opacity="${fade.toFixed(2)}"><path d="${d}" stroke="#ffd27a" stroke-width="9" fill="none" stroke-linecap="round"/>${pos.map(([x, y]) => `<circle cx="${f1(x)}" cy="${f1(y)}" r="14" fill="#fff1c2"/>`).join('')}</g>`;
      if (l > 3.1) { const rr = rnd(9), k = seg(l, 3.1, 4.2); for (let i = 0; i < 34; i++) { const [x, y] = pos[i % n]; s += `<rect x="${f1(x + (rr() - .5) * 240 * k)}" y="${f1(y + rr() * 300 * k)}" width="9" height="9" fill="#ffd27a" opacity="${(1 - k).toFixed(2)}"/>`; } } }
    return s;
  }

  window.seek = tIn => {
    const t = Math.floor(tIn * FPS_DRAW + 1e-6) / FPS_DRAW;   // على اثنين: إحساس الستوب موشن
    const fr = Math.round(t * FPS_DRAW), boil = k => (rnd(fr * 13 + k * 7)() - .5) * 3;   // «غليان» خفيف للورق
    $('back').innerHTML = backWorld(t, boil);
    $('mid').innerHTML = midWorld(t, boil);
    $('front').innerHTML = frontWorld(t, boil);
    $('fx').innerHTML = fx(t);
    for (const w of ['S', 'M']) applyPose(w, pose(w, t), t);
    // نبضة زوم 1% على الهبوط + هزّة أكبر للقفزة الكبرى
    let z = 0; for (const [tl, , H] of landings) { const l = t - tl; if (l >= 0 && l < .4) z = Math.max(z, (H > 400 ? .025 : .01) * (1 - l / .4)); }
    $('cam').setAttribute('transform', `translate(540 1500) scale(${(1 + z).toFixed(4)}) translate(-540 -1500)`);
    $('grainSeed').setAttribute('seed', fr % 40 + 1);
    return true;
  };
  window.DUR = DUR; window.LANDINGS = landings; window.engineReady = Promise.resolve(true); window.seek(0);
})();
