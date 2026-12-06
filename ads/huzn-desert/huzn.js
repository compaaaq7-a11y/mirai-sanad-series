const $ = id => document.getElementById(id), NS = 'http://www.w3.org/2000/svg';
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sm = p => { p = clamp(p); return p * p * (3 - 2 * p); };
const lerp = (a, b, p) => a + (b - a) * p, seg = (t, a, b) => clamp((t - a) / (b - a)), TAU = Math.PI * 2, D2R = Math.PI / 180;
const wave = (t, per, ph = 0) => Math.sin((t / per + ph) * TAU), bump = (t, c, w) => Math.exp(-(((t - c) / w) ** 2));
const rnd = (i, k = 0) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
const mk = (tag, attrs, parent, html) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (html) e.innerHTML = html; $(parent).appendChild(e); return e; };
const hexL = (a, b, k) => { const pa = parseInt(a.slice(1), 16), pb = parseInt(b.slice(1), 16); const c = s => Math.round(lerp((pa >> s) & 255, (pb >> s) & 255, k)); return '#' + ((1 << 24) | (c(16) << 16) | (c(8) << 8) | c(0)).toString(16).slice(1); };
const f1 = v => v.toFixed(1), DUR = 52;
// مقدّمة 3 ث قبل القصة: شمس صافية ← جدار الغبار يبتلعها، والرجل يشرب من قربته فلا يجد ماءً فيسقطها
const INTRO = 3, VDUR = DUR + INTRO, DROP = -0.95;
const ARR = t => t >= 0 ? 1 : sm(seg(t, -2.2, -.2));   // وصول العاصفة

// ---------- التوقيت (مضبوط على صوت صاحب القناة: soundtrack.py) ----------
const YA = [];                                                                       // (لا نداءات: الحديث يُروى فوق المشهد)
// التوقيت من timing.json (صوت الحديث ثم الدعاء)
const HAD = [[-2.75, 11.0], [0.45, 5.7], [5.75, 11.0]];                                 // عنوان «قال النبي ﷺ» ثم سطرا الحديث
const DL = [[14.5, 20.0], [20.2, 26.6], [26.85, 31.4], [31.55, 36.7], [36.85, 40.6], [40.85, 49.0]];   // جمل الدعاء الست
const DL_N = [2, 2, 2, 2, 2, 3];
const FIN = [48.9, DUR - .2];                                                            // ۞ «فَرَحًا» — وعد الحديث
// العاصفة: هبّة عند التعثّر (3.25) وعند الانهيار (7.1)، ثم تهدأ مع الدعاء حتى تصير نسمة
const CALM = t => sm(seg(t, 12, 40));
const WIND = t => lerp(.12, 1, ARR(t)) * lerp(1, .13, CALM(t)) / 1 + .45 * bump(t, 3.25, .35) + .25 * bump(t, 7.1, .4) + .12 * Math.sin(t * 2.3) * Math.sin(t * .71) * (1 - CALM(t));
const CLEAR = t => t < 0 ? 1 - ARR(t) : sm(seg(t, 20, 41.5));                 // ينجلي الغبار تدريجياً مع الدعاء
const LIGHT = t => sm(seg(t, 40.6, 45.2));             // ينكسر الضوء عليه مع «أن تجعل القرآن ربيع قلبي»

// ---------- السماء: عاصفة بنّية ← فجر ----------
const SKY = [[-3, '#5a6c9c', '#e6a878', '#ffd49a'], [-2.3, '#5a6c9c', '#e6a878', '#ffd49a'], [-.3, '#3b2620', '#7a4a30', '#a8703f'], [0, '#3b2620', '#7a4a30', '#a8703f'], [14, '#3b2620', '#7a4a30', '#a8703f'], [30, '#4a3a48', '#a06a52', '#d09058'],
  [42, '#3e5f92', '#e8a27a', '#ffd79a'], [DUR, '#4a6ea0', '#f0b488', '#ffe2a8']];
function skyAt(t) { let i = 0; while (i < SKY.length - 2 && SKY[i + 1][0] <= t) i++; const a = SKY[i], b = SKY[i + 1], k = sm(seg(t, a[0], b[0])); return [1, 2, 3].map(j => hexL(a[j], b[j], k)); }

// ---------- الكثبان ----------
const CREST = [[-300, 1600], [-100, 1560], [150, 1500], [380, 1480], [560, 1500], [780, 1570], [1000, 1610]];
const LAYERS = [
  { d: 'M-300 1345 C 0 1300 200 1310 420 1330 C 700 1352 900 1300 1400 1335 V2400 H-300Z', storm: '#6a4434', dawn: '#d99a8c', tex: .25 },
  { d: 'M-300 1420 C -40 1370 160 1395 380 1410 C 640 1430 860 1360 1400 1405 V2400 H-300Z', storm: '#7a4e36', dawn: '#e3a472', tex: .35 },
  { d: 'M-300 1600 C -100 1560 150 1500 380 1480 C 560 1500 780 1570 1000 1610 C 1150 1630 1300 1640 1400 1650 V2400 H-300Z', storm: '#8a5a3a', dawn: '#efb46e', crest: 1, tex: .5 },
  { d: 'M-300 1790 C 0 1740 300 1760 600 1800 C 850 1835 1100 1780 1400 1800 V2400 H-300Z', storm: '#4e2e20', dawn: '#a8603c', tex: .6, front: 1 }];
LAYERS.forEach((L, i) => { const g = mk('g', {}, L.front ? 'fore' : 'dunes'); L.el = g;
  g.innerHTML = `<path class="b" d="${L.d}"/>` + (L.crest ? `<path class="sh" d="M-300 1600 C -100 1560 150 1500 380 1480 C 330 1560 200 1700 120 2400 H-300Z" opacity=".4"/>` : '') +
    `<path d="${L.d}" fill="url(#sandP)" opacity="${L.tex}" style="mix-blend-mode:multiply"/>` +
    [...Array(L.crest ? 16 : (L.front ? 9 : 4))].map((_, k) => { const y = (L.crest ? 1560 : L.front ? 1830 : 1380 + i * 70) + k * (L.crest ? 26 : 30), x0 = -260 + rnd(k, i) * 700, w = 120 + rnd(k, i + 3) * 160;
      return `<path d="M${f1(x0)} ${y} q ${f1(w * .5)} ${f1(-10 - rnd(k, 5) * 8)} ${f1(w)} 0 t ${f1(w)} 0 t ${f1(w)} 0" fill="none" stroke="#3a1e14" stroke-width="2.4" opacity="${L.front ? .35 : .18}"/>`; }).join(''); });
const bez = (p0, p1, p2, p3, u) => { const v = 1 - u; return [0, 1].map(j => v * v * v * p0[j] + 3 * v * v * u * p1[j] + 3 * v * u * u * p2[j] + u * u * u * p3[j]); };
const CRESTPTS = []; for (let s = 0; s < 2; s++) for (let i = 0; i <= 60; i++) CRESTPTS.push(bez(CREST[s * 3], CREST[s * 3 + 1], CREST[s * 3 + 2], CREST[s * 3 + 3], i / 60));
function duneY(x) { for (let i = 1; i < CRESTPTS.length; i++) if (CRESTPTS[i][0] >= x) { const a = CRESTPTS[i - 1], b = CRESTPTS[i]; return lerp(a[1], b[1], (x - a[0]) / (b[0] - a[0] || 1)); } return 1600; }

// ---------- الشمس والأشعة ----------
const SUNX = 830;
const RAYS = [...Array(13)].map((_, i) => { const a = 196 + i * 11 + (rnd(i, 3) - .5) * 6, w = 26 + rnd(i, 4) * 46;
  return [mk('path', { d: `M0 0 L1900 ${-w} L1900 ${w} Z`, fill: 'url(#ray)', opacity: 0 }, 'rays'), a, i]; });

// ---------- الغبار ----------
const DB = [...Array(10)].map((_, i) => [mk('ellipse', { rx: f1(420 + rnd(i, 1) * 320), ry: f1(110 + rnd(i, 2) * 90), fill: 'url(#dustB)', filter: 'url(#blur12)' }, 'dustBack'), i]);
const DF = [...Array(6)].map((_, i) => [mk('ellipse', { rx: f1(380 + rnd(i, 5) * 260), ry: f1(70 + rnd(i, 6) * 60), fill: 'url(#dustB)', filter: 'url(#blur12)' }, 'dustFront'), i]);
const GR = [...Array(170)].map((_, i) => mk('ellipse', { rx: 1, ry: 1, fill: '#e8c08a', opacity: 0 }, 'sand'));
const MOTE = [...Array(46)].map((_, i) => mk('circle', { r: f1(1.2 + rnd(i, 31) * 2.2), fill: '#fff0c8', opacity: 0, filter: 'url(#glow)' }, 'motes'));

// ---------- الرجل (نفس بناء رجل الصحراء — ads/characters/desert-man) ----------
const MS = 1.18, MANC = '#2b1a17';
const HAND = `<path d="M-1 -6.5 C 5 -8 11 -7.5 14.5 -4.5 C 17 -1.5 17 3 14 6 C 10 8.5 3 8 -1 6 Z"/><path d="M3 -6 C 4 -12.5 9 -13.5 11.5 -10 C 12 -8 10 -6 8.5 -5 Z"/>`;
const FLASK = `<path d="M-6 -30 L6 -30 L6 -22 C 14 -20 15 -14 15 -8 L 15 22 C 15 27 11 30 6 30 L -6 30 C -11 30 -15 27 -15 22 L -15 -8 C -15 -14 -14 -20 -6 -22 Z"/><rect x="-8" y="-35" width="16" height="6" rx="2"/><path d="M-15 -4 C -30 4 -30 24 -15 26" fill="none" stroke="#2b1a17" stroke-width="3"/>`;
const FOOT = 'M-10 -1 C -6 -7 8 -7 16 -3 C 20 0 16 3 6 3 L -10 3 Z';
$('man').innerHTML = `<use id="manRim" href="#manB" fill="#ffae62"/><g id="manB" fill="${MANC}">
  <path id="cloak"/><path id="lower"/><path id="footA" d="${FOOT}"/><path id="footB" d="${FOOT}"/>
  <g id="upper">
    <g id="armF"><path id="uaF" stroke="${MANC}" stroke-width="21" stroke-linecap="round" fill="none"/><path id="faF"/><g id="hF">${HAND}</g></g>
    <path d="M-8 -344 C -22 -338 -27 -326 -29 -306 C -31 -270 -30 -230 -28 -190 L 30 -190 C 33 -230 37 -262 37 -292 C 37 -316 30 -332 14 -342 Z"/>
    <g id="head">
      <path id="ghTail1"/><path id="ghTail2"/>
      <path d="M-4 -352 L 12 -352 L 14 -336 L -6 -334 Z"/>
      <path d="M-14 -374 C -16 -396 0 -408 16 -404 C 27 -400 31 -390 30 -381 L 36 -369 L 30 -366 C 31 -361 30 -358 27 -355 C 28 -350 26 -344 22 -340 C 16 -333 8 -331 0 -333 C -8 -336 -12 -346 -12 -358 Z"/>
      <path d="M-19 -366 C -27 -382 -24 -400 -14 -409 C -7 -417 4 -420 14 -418 C 24 -417 32 -410 34 -401 C 36 -394 34 -388 31 -384 C 24 -389 15 -391 6 -390 C -3 -389 -9 -384 -11 -376 C -12 -368 -12 -360 -10 -354 L -18 -350 Z"/>
      <path d="M-27 -389 C -33 -385 -33 -374 -27 -370 C -21 -368 -16 -374 -17 -381 C -18 -388 -22 -391 -27 -389 Z"/>
    </g>
    <g id="armN"><path id="uaN" stroke="${MANC}" stroke-width="22" stroke-linecap="round" fill="none"/><path id="faN"/><g id="hN">${HAND}<g id="flaskH" transform="translate(16 4) rotate(60)">${FLASK}</g></g></g>
  </g>
</g>`;
const STAND = [[30, -200], [33, -130], [38, -60], [44, -6], [22, 1], [-10, 1], [-46, -2], [-40, -70], [-32, -140], [-28, -200]];
const KNEEL = [[30, -88], [52, -64], [80, -42], [94, -14], [74, 1], [10, 1], [-50, 0], [-54, -28], [-44, -62], [-28, -88]];
function closedPath(P) { const n = P.length; let d = `M${f1(P[0][0])} ${f1(P[0][1])}`;
  for (let i = 0; i < n; i++) { const p0 = P[(i - 1 + n) % n], p1 = P[i], p2 = P[(i + 1) % n], p3 = P[(i + 2) % n];
    d += ` C${f1(p1[0] + (p2[0] - p0[0]) / 6)} ${f1(p1[1] + (p2[1] - p0[1]) / 6)} ${f1(p2[0] - (p3[0] - p1[0]) / 6)} ${f1(p2[1] - (p3[1] - p1[1]) / 6)} ${f1(p2[0])} ${f1(p2[1])}`; }
  return d + 'Z'; }
// px: موضعه على الكثيب، wk: سعة المشي، lean: انحناؤه للأمام ضد الريح، a1/a2 الذراع القريبة، b1/b2 البعيدة (0 = لأسفل، 90 = للأمام، 180 = للأعلى)
const KEYS = [
  [-3, { px: 150, wk: 0, lean: 4, a1: 112, a2: 212, b1: -4, b2: 8, head: -30, sh: 0, sit: 0 }],      // يشرب من قربته
  [-2.5, { head: -36, a2: 218 }], [-2.1, { a1: 86, a2: 200, head: 8 }],                                           // لا ماء… ينزلها وينظر فيها
  [-1.3, { a1: 72, a2: 150, head: 10 }], [DROP, { a1: 40, a2: 36, head: 14, sh: 3 }],                    // يهزّها ثم يسقطها
  [-.45, { head: -4, lean: 8, a1: 68, a2: 172, b1: -16, b2: -6, sh: 2 }],                                // يلتفت للريح ويحمي وجهه
  [0.05, { px: 150, wk: 1, lean: 12, a1: 68, a2: 172, b1: -16, b2: -6, head: 6, sh: 2, sit: 0 }],          // يشقّ العاصفة، ذراعه تحمي وجهه
  [2.9, { px: 262, wk: 1, lean: 13 }],
  [3.15, { px: 270, wk: .3, lean: -5, head: -6 }],                                                      // الهبّة تدفعه للخلف (تحضير)
  [3.55, { px: 276, wk: 0, lean: 26, sit: .58, a1: 44, a2: 18, b1: 32, b2: 12, head: 16 }],             // يتعثّر على ركبة، يده إلى الأرض
  [4.0, { sit: .52, lean: 22, head: 12 }],
  [4.35, { head: -24, lean: 6, a1: 64, a2: 150 }],                                                      // «يا الله»: يرفع رأسه
  [5.0, { head: -10 }],
  [5.55, { sit: 0, lean: 16, a1: 68, a2: 172, b1: -16, b2: -6, head: 4 }],                              // ينهض بصعوبة
  [5.85, { px: 284, wk: .85 }],
  [7.0, { px: 370, wk: .85, lean: 15 }],
  [7.3, { px: 376, wk: 0, lean: 3, head: -4, a1: 40, a2: 60 }],                                         // يقف مترنّحاً
  [7.6, { sit: .28, lean: 10 }],
  [8.05, { sit: 1.06, lean: 27, head: 28, a1: 18, a2: 42, b1: 18, b2: 42, sh: 7 }],                      // ينهار على ركبتيه
  [8.3, { sit: 1 }], [8.6, { head: 12 }], [9.3, { head: 30, lean: 26 }],                                // «يا الله» خافتة ثم يطرق
  [13.6, { head: 26, lean: 22, a1: 16, a2: 36, b1: 16, b2: 36, sh: 8 }],                                // تحضير: ينكمش قبل رفع اليدين
  [14.4, { head: -8, lean: 2, sh: 0, a1: 31, a2: 126, b1: 26, b2: 133 }],                                // يرفع يديه: «اللهم إني عبدك»
  [19.4, { head: -10 }], [20.4, { head: 6 }], [21.3, { head: 22, lean: 9, sh: 3 }],                      // «ناصيتي بيدك»: يحني رأسه خضوعاً
  [25.9, { head: 20, lean: 8, sh: 3 }], [26.9, { head: -14, lean: 2, sh: 0 }],                           // «أسألك بكل اسم»: يرفع وجهه
  [31.6, { head: -16 }], [36.9, { head: -22 }], [39.9, { head: -18 }],
  [41.5, { head: -24, sh: -1 }],                                                                         // ينكسر الضوء عليه
  [43.5, { a1: 31, a2: 126, b1: 26, b2: 133 }], [44.4, { a1: 9, a2: 168, b1: 4, b2: 166, head: -20 }],   // «ونور صدري»: يداه إلى صدره
  [48.6, { head: -26, sh: -2 }], [DUR, { head: -24, sh: -2 }]];
{ let prev = {}; KEYS.forEach(k => { k[1] = { ...prev, ...k[1] }; prev = k[1]; }); }
function keyed(t) { let i = 0; while (i < KEYS.length - 2 && KEYS[i + 1][0] <= t) i++; const a = KEYS[i], b = KEYS[i + 1], k = sm(seg(t, a[0], b[0])), o = {}; for (const key in a[1]) o[key] = lerp(a[1][key], b[1][key], k); return o; }
const dir = a => [Math.sin(a * D2R), Math.cos(a * D2R)];
const rot = (p, a, cx, cy) => { const c = Math.cos(a * D2R), s = Math.sin(a * D2R), x = p[0] - cx, y = p[1] - cy; return [cx + x * c - y * s, cy + x * s + y * c]; };
function arm(id, sx, sy, a1, a2, L1, L2) { const [d1x, d1y] = dir(a1), ex = sx + d1x * L1, ey = sy + d1y * L1, [d2x, d2y] = dir(a2), hx = ex + d2x * L2, hy = ey + d2y * L2;
  $('ua' + id).setAttribute('d', `M${f1(sx)} ${f1(sy)} L${f1(ex)} ${f1(ey)}`);
  const nx = -d2y, ny = d2x, w0 = 9, w1 = 14;
  $('fa' + id).setAttribute('d', `M${f1(ex + nx * w0)} ${f1(ey + ny * w0)} L${f1(hx + nx * w1)} ${f1(hy + ny * w1)} Q ${f1(hx + d2x * 4)} ${f1(hy + d2y * 4)} ${f1(hx - nx * w1)} ${f1(hy - ny * w1)} L${f1(ex - nx * w0)} ${f1(ey - ny * w0)} A ${w0} ${w0} 0 0 1 ${f1(ex + nx * w0)} ${f1(ey + ny * w0)}Z`);
  $('h' + id).setAttribute('transform', `translate(${f1(hx)} ${f1(hy)}) rotate(${f1(Math.atan2(d2y, d2x) / D2R)})`); }
// طور الخطوة: خطوتان في الثانية أولاً، ثم أبطأ بعد التعثّر (تعب)
const phase = t => TAU * (t < 5.6 ? t / 1.0 : 5.6 + (t - 5.6) / 1.25);
function placeMan(t) {
  const k = keyed(t), w = WIND(t), sitP = clamp(k.sit), sk = clamp(k.sit, -.1, 1.08);
  const heavy = sm(seg(t, 8.1, 8.6)) * (1 - sm(seg(t, 13.8, 15.5)));            // لهاث بعد الانهيار
  const br = lerp(1.5, 6, heavy) * wave(t, lerp(3.6, 1.15, heavy));
  const ph = phase(t), wk = k.wk, sA = Math.sin(ph) * wk;
  const bob = -3.5 * Math.cos(2 * ph) * wk, dy = 112 * sk + bob;
  const leanB = k.lean * .3, leanU = k.lean * .7 + (w - .5) * 2.5;              // الجسد كله يميل قليلاً والجذع أكثر
  $('manB').setAttribute('transform', `rotate(${f1(leanB)})`); $('manRim').setAttribute('transform', `translate(3 -1.5) rotate(${f1(leanB)})`);
  $('upper').setAttribute('transform', `translate(${f1(4 * sitP)} ${f1(dy + k.sh * .4)}) rotate(${f1(leanU)} 0 -200)`);
  const late = keyed(t - .12), lag = .35;
  k.a2 += 16 * Math.sin(t * TAU * 5.5) * sm(seg(t, -2.0, -1.85)) * (1 - sm(seg(t, -1.4, -1.25)));   // يهزّ القربة                                       // تأخّر الساعد (متابعة)
  arm('N', 6, -322 + k.sh + br * .3, k.a1, k.a2 + lag * (late.a2 - k.a2), 66, 56);
  arm('F', -4, -324 + k.sh + br * .3, k.b1 + 9 * Math.sin(ph + Math.PI) * wk, k.b2 + lag * (late.b2 - k.b2) + 6 * Math.sin(ph + Math.PI) * wk, 64, 54);
  $('head').setAttribute('transform', `rotate(${f1(k.head + 1.2 * wave(t, 4.1) + 2 * Math.sin(2 * ph) * wk)} 6 -344) translate(0 ${f1(k.sh * .6 + br * .25)})`);
  // الساقان تحت الثوب: قدم تتقدّم والأخرى ترجع، والمتقدّمة ترتفع قليلاً
  const xa = 15 * sA, xb = -15 * sA, la = Math.max(0, Math.cos(ph)) * 7 * wk, lb = Math.max(0, -Math.cos(ph)) * 7 * wk;
  const feetOp = f1(1 - sm(seg(sitP, .2, .6)));
  $('footA').setAttribute('transform', `translate(${f1(22 + xa)} ${f1(-la)})`); $('footB').setAttribute('transform', `translate(${f1(-8 + xb)} ${f1(-lb)})`);
  $('footA').setAttribute('opacity', feetOp); $('footB').setAttribute('opacity', feetOp);
  const spread = Math.abs(sA) * 12, press = 6 * w;                              // الريح تلصق الثوب بساقيه من الأمام
  const L = STAND.map((p, i) => { let x = lerp(p[0], KNEEL[i][0], sitP), y = lerp(p[1], KNEEL[i][1], sitP);
    if (i >= 2 && i <= 4) x += spread * (1 - sitP) - press * (1 - sitP) * (i === 2 ? 1 : .4);
    if (i >= 5 && i <= 7) x -= spread * (1 - sitP);
    if (i === 0 || i === 9) y += dy - 112 * sitP; return [x, y]; });
  $('lower').setAttribute('d', closedPath(L));
  // ذيلا العمامة والبشت يرفرفان مع الريح (تتبّع ثانوي)
  const fl = (p, a) => a * (.35 + w) * (Math.sin(t * 8 + p) * .6 + Math.sin(t * 13.7 + p * 2) * .4);
  const tail = (y0, len, p, id, wd) => { const Ln = len * (.55 + .45 * Math.min(w, 1.3)), x0 = -26, x1 = x0 - Ln * .5, x2 = x0 - Ln;
    $(id).setAttribute('d', `M${x0} ${y0 - wd} C ${f1(x1)} ${f1(y0 - wd - 2 + fl(p, 8))} ${f1(x2 + 18)} ${f1(y0 - 3 + fl(p + 1, 13))} ${f1(x2)} ${f1(y0 + 2 + fl(p + 2, 15))} C ${f1(x2 + 22)} ${f1(y0 + 3 + fl(p + 3, 9))} ${f1(x1)} ${f1(y0 + wd * .6 + fl(p, 6))} ${x0} ${y0 + wd} Z`); };
  tail(-382, 100, 0, 'ghTail1', 6); tail(-374, 78, 1.7, 'ghTail2', 5);
  const tot = -(k.head + 1.2 * wave(t, 4.1) + 2 * Math.sin(2 * ph) * wk + leanU + leanB) * .9;   // الذيلان يتبعان الريح لا الرأس
  $('ghTail1').setAttribute('transform', `rotate(${f1(tot)} -26 -382)`); $('ghTail2').setAttribute('transform', `rotate(${f1(tot)} -26 -374)`);
  const wc = Math.min(w, 1.4);
  const CS = [[-8, -334], [-34 - 10 * wc, -262], [-46 - 26 * wc + fl(4, 5), -150], [-56 - 40 * wc + fl(6, 10), -40], [-60 - 46 * wc + fl(7, 12), -1], [-38, 0], [-30, -150], [-14, -330]];
  const CK = [[-8, -222], [-34 - 8 * wc, -170], [-50 - 12 * wc + fl(4, 4), -100], [-74 - 18 * wc + fl(6, 6), -26], [-84 - 20 * wc + fl(7, 6), -1], [-40, 0], [-30, -80], [-14, -218]];
  const CP = CS.map((p, i) => { let q = [lerp(p[0], CK[i][0], sitP), lerp(p[1], CK[i][1], sitP)];
    if (i <= 2 || i >= 6) { q[1] += dy - 112 * sitP; q = rot(q, leanU * (i === 0 || i === 7 ? 1 : i === 1 || i === 6 ? .7 : .4), 0, -200 + 112 * sitP); } return q; });
  $('cloak').setAttribute('d', closedPath(CP));
  // حافة الضوء: باهتة في الغبار، ذهبية حين يطلع الفجر
  const rim = .18 + .82 * LIGHT(t);
  $('manRim').setAttribute('opacity', f1(rim)); $('manRim').setAttribute('fill', hexL('#c89060', '#ffc070', LIGHT(t)));
  $('man').setAttribute('transform', `translate(${f1(k.px)} ${f1(duneY(k.px) + 2)}) scale(${MS})`);
}

// ---------- آثار خطاه تمحوها الريح ----------
const PT = []; { let last = -1; for (let s = 0; s <= 7.3; s += .02) { const k = keyed(s); if (k.wk > .2) { const st = Math.floor(phase(s) / Math.PI); if (st !== last) { last = st; PT.push([k.px + (st % 2 ? 10 : -8), s, st % 2]); } } } }
const PR = PT.map(([x, s, o]) => [mk('ellipse', { cx: f1(x), cy: f1(duneY(x) + (o ? 3 : -1)), rx: 11, ry: 4, transform: `rotate(-12 ${f1(x)} ${f1(duneY(x))})`, opacity: 0 }, 'prints'), s]);


// ---------- الزخارف الإسلامية ----------
// 1) شمسة: نجمة ثُمانية + نجمة {16/6} ودوائر حول الشمس، تُرسم بخط ذهبي حين ينكسر الضوء
const SH = [];
{ const g = 'shamsa', poly = (n, step, R) => { let d = ''; for (let i = 0; i <= n; i++) { const a = (i * step % n) / n * TAU - Math.PI / 2; d += (i ? 'L' : 'M') + f1(Math.cos(a) * R) + ' ' + f1(Math.sin(a) * R); } return d + 'Z'; };
  const sq = (R, rot0) => { let d = ''; for (let i = 0; i <= 4; i++) { const a = rot0 + i * Math.PI / 2; d += (i ? 'L' : 'M') + f1(Math.cos(a) * R) + ' ' + f1(Math.sin(a) * R); } return d + 'Z'; };
  [[`M0 ${-200}A200 200 0 1 1 0 200A200 200 0 1 1 0 -200`, 1.6, 0], [sq(250, 0), 2.2, .3], [sq(250, Math.PI / 4), 2.2, .45], [poly(16, 6, 340), 1.8, .7],
   [`M0 ${-380}A380 380 0 1 1 0 380A380 380 0 1 1 0 -380`, 1.4, 1.0], [poly(16, 6, 470), 1.2, 1.3], [`M0 ${-500}A500 500 0 1 1 0 500A500 500 0 1 1 0 -500`, 1, 1.6]]
    .forEach(([d, w, dl]) => SH.push([mk('path', { d, 'stroke-width': w, pathLength: 1, 'stroke-dasharray': '1 1', opacity: 0 }, g), dl])); }
// 2) خرطوشة (إطار عنوان السورة) حول كل سطر دعاء تُرسم مع ظهوره
const cart = (cy, h, w = 720) => { const L = 540 - w / 2, R = 540 + w / 2, T = cy - h / 2, B = cy + h / 2, p = 46;
  return `M${L - p} ${cy} C ${L - p * .6} ${T + h * .1} ${L - 10} ${T} ${L + 18} ${T} L ${R - 18} ${T} C ${R + 10} ${T} ${R + p * .6} ${T + h * .1} ${R + p} ${cy} C ${R + p * .6} ${B - h * .1} ${R + 10} ${B} ${R - 18} ${B} L ${L + 18} ${B} C ${L - 10} ${B} ${L - p * .6} ${B - h * .1} ${L - p} ${cy} Z`; };
const diamond = (x, y, r) => `M${x - r} ${y}L${x} ${y - r}L${x + r} ${y}L${x} ${y + r}Z`;
const CART = DL_N.map(n => n === 3 ? [630, 286] : [630, 200]).map(([cy, h], i) => { const g = mk('g', { opacity: 0 }, 'orn');
  const a = mk('path', { d: cart(cy, h), 'stroke-width': 2.4, pathLength: 1, 'stroke-dasharray': '1 1' }, g.id = 'c' + i, null);
  g.appendChild(a); const b = mk('path', { d: cart(cy, h - 22, 700), 'stroke-width': 1.1, pathLength: 1, 'stroke-dasharray': '1 1', opacity: .7 }, 'orn'); g.appendChild(b);
  const dm = mk('path', { d: diamond(540 - 360 - 46 - 16, cy, 9) + diamond(540 + 360 + 46 + 16, cy, 9) + diamond(540, cy - h / 2, 7) + diamond(540, cy + h / 2, 7), fill: '#f3d48a', stroke: 'none', opacity: 0 }, 'orn'); g.appendChild(dm);
  return [g, a, b, dm]; });
// 3) ربع الحزب ۞ حول «اللهم آمين» في الختام
const RUB = mk('g', { opacity: 0, transform: 'translate(540 622)' }, 'orn');
const rubP = [`M-118 -118L118 -118L118 118L-118 118Z`, `M0 -167L167 0L0 167L-167 0Z`, `M0 -92A92 92 0 1 1 0 92A92 92 0 1 1 0 -92`, `M0 -186A186 186 0 1 1 0 186A186 186 0 1 1 0 -186`]
  .map((d, i) => mk('path', { d, 'stroke-width': i === 3 ? 1.2 : 2.4, pathLength: 1, 'stroke-dasharray': '1 1', opacity: i === 3 ? .6 : 1 }, 'orn'));
rubP.forEach(e => RUB.appendChild(e));
const drawOn = (e, p) => e.setAttribute('stroke-dashoffset', (1 - clamp(p)).toFixed(3));
function placeOrn(t, sy) {
  $('shamsa').setAttribute('transform', `translate(${SUNX} ${f1(sy)}) rotate(${f1(t * 1.2)})`);
  SH.forEach(([e, dl]) => { drawOn(e, seg(t, 40.8 + dl, 43.2 + dl)); e.setAttribute('opacity', f1(LIGHT(t) * .5)); });
  CART.forEach(([g, a, b, dm], i) => { const [s0, s1] = DL[i]; g.setAttribute('opacity', f1(1 - sm(seg(t, s1 - .7, s1))) * (t > s0 ? 1 : 0));
    drawOn(a, eoutB(seg(t, s0, s0 + 1.1)) * .999); drawOn(b, sm(seg(t, s0 + .25, s0 + 1.3))); dm.setAttribute('opacity', f1(sm(seg(t, s0 + .9, s0 + 1.3)))); });
  const [r0, r1] = FIN; RUB.setAttribute('opacity', f1((t > r0 ? 1 : 0) * (1 - sm(seg(t, r1 - .7, r1)))));
  RUB.setAttribute('transform', `translate(540 622) rotate(${f1(lerp(-22.5, 0, eoutB(seg(t, r0, r0 + 1.6))))})`);
  rubP.forEach((e, i) => drawOn(e, sm(seg(t, r0 + i * .25, r0 + 1.1 + i * .25))));
}

// جدار الغبار الزاحف (يبتلع الشمس) + القربة الساقطة تتدحرج على الكثيب
const WALLB = mk('rect', { x: 0, y: -900, width: 3000, height: 3200, fill: 'url(#wallG)' }, 'wallBack'), WALLF = mk('rect', { x: 0, y: 900, width: 3000, height: 1400, fill: 'url(#wallG)', opacity: .6 }, 'dustFront');
const FW = mk('g', { opacity: 0 }, 'flaskW'); FW.innerHTML = `<g fill="${MANC}">${FLASK}</g>`;
let F0 = null;
function placeWall(t) { const u = seg(t, -2.4, -.2), x = lerp(1250, -1300, u), fade = 1 - sm(seg(t, -.5, .6));
  WALLB.setAttribute('x', f1(x)); WALLB.setAttribute('opacity', f1(t < -2.4 ? 0 : fade)); WALLF.setAttribute('x', f1(x + 160)); WALLF.setAttribute('opacity', f1(t < -2.4 ? 0 : .6 * fade)); }
function placeFlask(t) {
  $('flaskH').setAttribute('opacity', t < DROP ? 1 : 0); $('flaskH').setAttribute('transform', `translate(16 4) rotate(${f1(lerp(60, 150, sm(seg(t, -2.35, -2.0))))})`);
  if (t < DROP || !F0) { FW.setAttribute('opacity', 0); return; }
  const fall = .42, tf = t - DROP; let x, y, a;
  if (tf < fall) { const u = tf / fall; x = F0[0] - 18 * u; const yg = duneY(x) - 16; y = lerp(F0[1], yg, u * u); a = F0[2] + 140 * u; }
  else { const u = eoutB(seg(tf, fall, fall + 1.9)) , d = 22 * clamp(u, 0, 1.02); x = F0[0] - 18 - d; y = duneY(x) - 16 - 9 * Math.abs(Math.sin(seg(tf, fall, fall + .5) * Math.PI)) * (1 - seg(tf, fall, fall + .5)); a = F0[2] + 140 - d / 16 / D2R; }
  FW.setAttribute('opacity', f1(1 - .75 * sm(seg(t, 2.5, 8))));   // الرمل يدفنها ببطء
  FW.setAttribute('transform', `translate(${f1(x)} ${f1(y)}) rotate(${f1(a)}) scale(${MS})`); }
const TXT = [...document.querySelectorAll('#txt text')];
let SHAKE = [0, 0];
function seek(T) {
  T = clamp(T, 0, VDUR); const t = T - INTRO;
  const w = WIND(t), cl = CLEAR(t), li = LIGHT(t), storm = 1 - cl;
  const g = (.45 * bump(t, 3.25, .35) + .3 * bump(t, 7.1, .4) + .25 * storm) * 3.2;   // اهتزاز خفيف مع الهبّات فقط
  $('cam').setAttribute('transform', `translate(${f1(g * Math.sin(t * 37.1))} ${f1(g * .6 * Math.sin(t * 29.3 + 1))})`);
  const [s0, s1, s2] = skyAt(t); $('sk0').setAttribute('stop-color', s0); $('sk1').setAttribute('stop-color', s1); $('sk2').setAttribute('stop-color', s2);
  const dk = t < 0 ? 1 - ARR(t) : sm(seg(t, 16, 42));
  LAYERS.forEach(L => { L.el.querySelector('.b').setAttribute('fill', hexL(L.storm, L.dawn, dk)); const sh = L.el.querySelector('.sh'); if (sh) sh.setAttribute('fill', hexL('#3a2018', '#8a4a40', dk)); });
  const sy = lerp(1340, 1250, sm(seg(t, 14, DUR)));
  $('sun').setAttribute('transform', `translate(${SUNX} ${f1(sy)})`);
  $('disc').setAttribute('opacity', f1(.16 + .84 * cl)); $('halo').setAttribute('opacity', f1((.08 + .92 * cl) * (.92 + .08 * wave(t, 3))));
  RAYS.forEach(([e, a, i]) => { e.setAttribute('transform', `translate(${SUNX} ${f1(sy)}) rotate(${f1(a + 2.2 * wave(t, 9 + i, rnd(i, 5)))})`);
    e.setAttribute('opacity', f1(li * (.45 + .3 * wave(t, 3.4 + rnd(i, 6) * 2, rnd(i, 7))))); });
  DB.forEach(([e, i]) => { const sp = 320 + rnd(i, 3) * 260, x = ((1500 - (t * sp * (.4 + .8 * w) + rnd(i, 4) * 2200)) % 2200 + 2200) % 2200 - 600;
    e.setAttribute('cx', f1(x)); e.setAttribute('cy', f1(700 + rnd(i, 7) * 1000)); e.setAttribute('opacity', f1(storm * .9)); });
  DF.forEach(([e, i]) => { const sp = 520 + rnd(i, 8) * 300, x = ((1500 - (t * sp * (.4 + .8 * w) + rnd(i, 9) * 2200)) % 2200 + 2200) % 2200 - 600;
    e.setAttribute('cx', f1(x)); e.setAttribute('cy', f1(1380 + rnd(i, 10) * 420)); e.setAttribute('opacity', f1(storm * .55)); });
  $('dustVeil').setAttribute('opacity', f1(.34 * storm));
  GR.forEach((e, i) => { const per = .9 + rnd(i, 1) * .9, p = ((t / per) + rnd(i, 2)) % 1, y0 = 900 + rnd(i, 3) * 1000;
    const len = 2 + 16 * w, x = 1180 - p * 1360 * (.8 + .5 * rnd(i, 4)), y = y0 + 30 * Math.sin(p * 6 + i) + 60 * p * (rnd(i, 5) - .3);
    e.setAttribute('cx', f1(x)); e.setAttribute('cy', f1(y)); e.setAttribute('rx', f1(len)); e.setAttribute('ry', f1(.9 + rnd(i, 6)));
    e.setAttribute('fill', hexL('#d8a870', '#ffe2b0', cl)); e.setAttribute('opacity', f1(clamp(w - .12) * .75 * Math.sin(p * Math.PI))); });
  MOTE.forEach((e, i) => { const per = 6 + rnd(i, 32) * 6, p = ((t / per) + rnd(i, 33)) % 1;
    const x = 200 + rnd(i, 34) * 620 - p * 80, y = 1200 + rnd(i, 35) * 300 - p * 160 + 12 * wave(t, 3 + rnd(i, 36) * 2, rnd(i, 37));
    e.setAttribute('cx', f1(x)); e.setAttribute('cy', f1(y)); e.setAttribute('opacity', f1(li * .8 * Math.sin(p * Math.PI) * (.6 + .4 * wave(t, 1.2 + rnd(i, 38), rnd(i, 39))))); });
  placeMan(t); placeOrn(t, sy); placeWall(t); placeFlask(t);
  PR.forEach(([e, s]) => { e.setAttribute('fill', '#4a2618'); e.setAttribute('opacity', f1(.7 * sm(seg(t, s, s + .1)) * (1 - sm(seg(t, s + 1.2, s + 3.2))))); });
  // «يا الله»: تظهر بنبضة عند النطق وتختفي
  YA.forEach(([a, b, o], i) => { const on = sm(seg(t, a, a + .22)), off = sm(seg(t, b - .5, b)), sc = lerp(.9, 1, eoutB(seg(t, a, a + .4)));
    $('ya' + i).setAttribute('opacity', f1(o * on * (1 - off))); $('ya' + i).setAttribute('transform', `translate(540 620) scale(${f1(sc * 100) / 100}) translate(-540 -620)`); });
  // لون الخط: جوزي قبل شروق الشمس (يلائم الغبار) ← كريمي حين ينكسر الضوء
  const kc = sm(seg(t, 40.1, 40.8)), fillC = hexL('#5b3a1e', '#fff4dc', kc), strokeC = hexL('#f6e4c0', '#2a1608', kc), so = f1(lerp(.7, .6, kc));
  TXT.forEach(e => { e.style.fill = e.classList.contains('hh') ? hexL('#6e4420', '#f3d48a', kc) : fillC; e.style.stroke = strokeC; e.style.strokeOpacity = so; });
  HAD.forEach(([a, b], i) => $('hd' + i).setAttribute('opacity', f1(sm(seg(t, a, a + .5)) * (1 - sm(seg(t, b - .6, b))))));
  $('fin').setAttribute('opacity', f1(sm(seg(t, FIN[0] + .5, FIN[0] + 1.2)) * (1 - sm(seg(t, FIN[1] - .4, FIN[1])))));
  DL.forEach(([a, b], i) => $('dl' + i).setAttribute('opacity', f1(sm(seg(t, a, a + .6)) * (1 - sm(seg(t, b - .7, b))))));
  return true;
}
function eoutB(p) { p = clamp(p); const c = 1.7; return 1 + (c + 1) * Math.pow(p - 1, 3) + c * Math.pow(p - 1, 2); }   // ارتداد صغير
(function tex() { const c = document.createElement('canvas'); c.width = 540; c.height = 960; const x = c.getContext('2d'), im = x.createImageData(540, 960);
  for (let i = 0; i < im.data.length; i += 4) { const v = 110 + rnd(i * .37) * 140; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; }
  x.putImageData(im, 0, 0); $('tex').setAttribute('href', c.toDataURL());
  const s = document.createElement('canvas'); s.width = s.height = 270; const y = s.getContext('2d'); y.fillStyle = '#fff'; y.fillRect(0, 0, 270, 270);
  for (let i = 0; i < 2600; i++) { const g = 120 + rnd(i, 21) * 120; y.fillStyle = `rgb(${g},${g * .92 | 0},${g * .82 | 0})`; y.fillRect(rnd(i, 22) * 270, rnd(i, 23) * 270, 1 + rnd(i, 24) * 2, 1 + rnd(i, 25) * 1.5); }
  $('sandImg').setAttribute('href', s.toDataURL()); })();
// موضع القربة لحظة السقوط (يُقاس مرة واحدة ليبقى العرض حتمياً)
{ placeMan(DROP - .001); placeFlask(DROP - .001); const m = $('cam').getCTM().inverse().multiply($('flaskH').getCTM()); F0 = [m.e, m.f, Math.atan2(m.b, m.a) / D2R]; }
window.seek = seek; window.DURATION = VDUR; window.engineReady = Promise.resolve(true); seek(0);
