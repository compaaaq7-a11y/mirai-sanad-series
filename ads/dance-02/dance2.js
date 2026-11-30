// رقصة سند وميراي #2 على أغنية المستخدم (130 ث، ~117.5 نبضة). الحركات على نبضات الأغنية الفعلية (librosa)،
// والمشهد شاطئ يتغيّر وقته مع أقسام الأغنية: صباح ← ظهر ← غروب ← ليل بألعاب نارية. بلا كلام ولا كتابة.
const $ = id => document.getElementById(id), NS = 'http://www.w3.org/2000/svg';
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sm = p => { p = clamp(p); return p * p * (3 - 2 * p); }, lerp = (a, b, p) => a + (b - a) * p;
const seg = (t, a, b) => clamp((t - a) / (b - a)), eob = p => { p = clamp(p); const c = 1.7; return 1 + (c + 1) * Math.pow(p - 1, 3) + c * Math.pow(p - 1, 2); };
function rnd(s) { s >>>= 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
const R = rnd(21), BEATS = AN.beats, DUR = 130.6;
const COLS = ['#ff3b6b', '#ffd23f', '#33d1ff', '#7cff6b', '#c77dff', '#ff8c42'];
const mk = (tag, attrs, parent, html) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (html) e.innerHTML = html; $(parent).appendChild(e); return e; };
const hexL = (a, b, k) => '#' + [1, 3, 5].map(i => Math.round(lerp(parseInt(a.substr(i, 2), 16), parseInt(b.substr(i, 2), 16), clamp(k))).toString(16).padStart(2, '0')).join('');
// نبضة الأغنية الفعلية عند t
function beatAt(t) { let lo = 0, hi = BEATS.length - 1; if (t < BEATS[0]) return { b: -1, p: 0, per: .51 };
  while (lo < hi) { const m = (lo + hi + 1) >> 1; if (BEATS[m] <= t) lo = m; else hi = m - 1; }
  const per = (BEATS[lo + 1] || BEATS[lo] + .51) - BEATS[lo]; return { b: lo, p: (t - BEATS[lo]) / per, per }; }
const nearBeat = x => BEATS.reduce((a, b) => Math.abs(b - x) < Math.abs(a - x) ? b : a, BEATS[0]);
// أحداث الأغنية (من تحليل الطاقة): انخفاضان ثم عودة، والختام
const DIP1 = [nearBeat(47.9), nearBeat(50.0)], DIP2 = [nearBeat(79.9), nearBeat(82.0)], OUTRO = nearBeat(116.5), INTRO = nearBeat(13.4);
// ---------- المشهد ----------
const CL = [[100, 300, 1], [600, 420, .8], [300, 620, .6], [900, 250, .7]].map(([x, y, s]) => [mk('g', {}, 'clouds', '<ellipse cx="0" cy="30" rx="110" ry="42"/><circle cx="-40" cy="10" r="48"/><circle cx="30" cy="0" r="60"/><circle cx="80" cy="25" r="40"/>'), x, y, s]);
const ST = [...Array(70)].map(() => [mk('circle', { r: 1.5 + R() * 3, fill: '#fff' }, 'stars'), R() * 1080, R() * 950, R() * 6]);
const WV = [...Array(5)].map((_, i) => mk('path', { fill: 'none', stroke: '#e8f7ff', 'stroke-width': 6, 'stroke-linecap': 'round', opacity: .6 }, 'waves'));
function palm(x, y, s, flip) { return `<g transform="translate(${x} ${y}) scale(${flip * s} ${s})"><path d="M0 0 Q 30 -200 10 -420" stroke="#8a5a2b" stroke-width="34" fill="none" stroke-linecap="round"/>
  ${[-70, -30, 10, 50, 90].map((a, i) => `<path d="M10 -420 q ${Math.cos(a * Math.PI / 180) * 160} ${-60 + i * 25} ${Math.cos(a * Math.PI / 180) * 300} ${60 + Math.abs(a)}" stroke="${i % 2 ? '#2fa84f' : '#3cc463'}" stroke-width="40" fill="none" stroke-linecap="round"/>`).join('')}
  <circle cx="0" cy="-400" r="20" fill="#6b4423"/><circle cx="26" cy="-396" r="20" fill="#6b4423"/></g>`; }
$('palms').innerHTML = palm(40, 1400, 1.1, 1) + palm(1060, 1380, 1, -1);
$('shells').innerHTML = [[150, 1820, '#ff9aa2'], [930, 1790, '#ffd166'], [520, 1880, '#c77dff'], [800, 1890, '#ff8c42']].map(([x, y, c]) => `<path d="M${x - 26} ${y} Q ${x} ${y - 50} ${x + 26} ${y} Z" fill="${c}"/><path d="M${x} ${y - 30} V${y} M${x - 12} ${y - 22} L${x - 6} ${y} M${x + 12} ${y - 22} L${x + 6} ${y}" stroke="#fff" stroke-width="3"/>`).join('');
const LAN = [...Array(7)].map((_, i) => { const x = 60 + i * 160, y = 1210 + Math.sin(i) * 10; return mk('g', { opacity: 0 }, 'lanterns', `<path d="M${x} ${y - 30} V${y - 10}" stroke="#333" stroke-width="3"/><ellipse cx="${x}" cy="${y + 14}" rx="22" ry="28" fill="${COLS[i % 6]}"/><ellipse cx="${x}" cy="${y + 14}" rx="40" ry="46" fill="${COLS[i % 6]}" opacity=".3"/>`); });
$('lanterns').insertAdjacentHTML('afterbegin', `<path d="M-20 1180 Q 540 1260 1100 1180" stroke="#333" stroke-width="3" fill="none" id="lanLine" opacity="0"/>`);
const FW = [...Array(9)].map((_, i) => ({ g: mk('g', {}, 'fireworks'), parts: [...Array(26)].map(() => mk('circle', { r: 6, fill: COLS[i % 6] }, 'fireworks')) }));
const CF = []; for (let i = 0; i < 110; i++) CF.push([mk('rect', { width: 16 + R() * 10, height: 26 + R() * 12, rx: 4, fill: COLS[i % 6], opacity: 0 }, 'confetti'), R(), R(), R(), R()]);
const HT = []; for (let i = 0; i < 10; i++) HT.push([mk('path', { d: 'M0 30 C-60 -10 -30 -60 0 -30 C30 -60 60 -10 0 30Z', fill: '#ff4d8d', opacity: 0 }, 'hearts'), R(), R()]);
// وقت اليوم: [t, سماء أعلى، سماء أسفل، بحر أعلى، بحر أسفل، ليل]
const TOD = [[0, '#8fd3ff', '#dff4ff', '#2bb3e6', '#1878c0', 0], [INTRO, '#5ec2ff', '#c9ecff', '#22a6e0', '#136fb5', 0], [34, '#5ec2ff', '#d6f0ff', '#22a6e0', '#136fb5', 0], [44, '#ffb070', '#ffe6b0', '#3aa0d0', '#2a6aa8', 0], [DIP1[1], '#ff8a5c', '#ffd18c', '#e07a6a', '#7a4d9a', 0],
  [DIP2[0] - 4, '#7b4dbb', '#ff9a6b', '#8a5aa8', '#4a2d7a', .15], [DIP2[1], '#0d1b4a', '#3a2a7a', '#1a2a6a', '#0d1540', .35], [DUR, '#0d1b4a', '#2a2a6a', '#1a2a6a', '#0d1540', .35]];
function tod(t) { let i = 0; while (i < TOD.length - 2 && TOD[i + 1][0] <= t) i++; const a = TOD[i], b = TOD[i + 1], k = sm(seg(t, a[0], b[0]));
  return { s0: hexL(a[1], b[1], k), s1: hexL(a[2], b[2], k), e0: hexL(a[3], b[3], k), e1: hexL(a[4], b[4], k), night: lerp(a[5], b[5], k) }; }
// ---------- الحركات (كل نمط = 8 نبضات) ----------
const UP = 150, CLAP = 42, OUT = 80;
const MOVES = {
  bounce: (q, p, mir) => { const sw = Math.sin((q + p) * Math.PI); return { aL: 30 + sw * 35, aR: -30 + sw * 35, tilt: sw * 5, mo: .3 }; },
  side: (q, p, mir) => { const s = Math.sin((q + p) / 8 * Math.PI * 2); return { x: s * 75, aL: 40 + s * 30, aR: -40 + s * 30, tilt: s * 7, mo: .35 }; },
  clap: (q, p) => { const c = q % 2 === 1 ? Math.max(0, 1 - p * 3) : (p > .8 ? (p - .8) * 5 : 0); return { aL: lerp(70, -CLAP, c), aR: lerp(-70, CLAP, c), mo: .5 }; },
  rainbow: (q, p) => { const sw = Math.sin((q + p) / 4 * Math.PI); return { aL: UP - 10 + sw * 25, aR: -UP + 10 + sw * 25, tilt: sw * 8, mo: .45 }; },
  disco: (q, p, mir) => { const up = q % 2 === 0; return mir > 0 ? { aR: up ? -165 : -40, aL: up ? 20 : 60, x: up ? 20 : -20, tilt: up ? -6 : 6, mo: .4 } : { aL: up ? 165 : 40, aR: up ? -20 : -60, x: up ? -20 : 20, tilt: up ? 6 : -6, mo: .4 }; },
  windmill: (q, p) => { const w = (q + p) / 2 * Math.PI * 2; return { aL: 90 + Math.sin(w) * 70, aR: -90 + Math.sin(w + Math.PI) * 70, tilt: Math.sin(w) * 5, mo: .55 }; },
  jumps: (q, p) => { const jq = q % 4 === 0 ? Math.sin(clamp(p) * Math.PI) * 150 : 0; return { j: jq, aL: q % 4 === 0 ? UP : 40, aR: q % 4 === 0 ? -UP : -40, mo: q % 4 === 0 ? .9 : .4 }; },
  spin: (q, p, mir) => ({ sp: (q < 4 ? sm((q + p) / 4) : 1) * Math.PI * 2 * mir, aL: OUT, aR: -OUT, mo: .6 }),
  wave: (q, p, mir) => { const w = Math.sin((q + p) * Math.PI * 1.5) * 20; return mir > 0 ? { aL: 150 + w, aR: -20, mo: .4, tilt: 4 } : { aR: -150 - w, aL: 20, mo: .4, tilt: -4 }; },
  shoulders: (q, p) => { const s = Math.sin((q + p) * Math.PI); return { aL: 20 + s * 15, aR: -20 + s * 15, tilt: s * 9, x: s * 12, mo: .3 }; },
};
// تسلسل الأنماط لكل قسم (يتكرر بالترتيب)
const SEQ = {
  s1: ['bounce', 'clap', 'side', 'clap', 'rainbow', 'bounce', 'disco', 'jumps'],
  s2: ['rainbow', 'disco', 'side', 'spin', 'clap', 'shoulders', 'windmill', 'jumps'],
  s3: ['windmill', 'jumps', 'disco', 'spin', 'clap', 'rainbow', 'spin', 'jumps'],
};
function pose(who, t) {
  const S = who === 'S', mir = S ? 1 : -1, { b, p } = beatAt(t), q = ((b % 8) + 8) % 8;
  const bounceY = b >= 0 ? Math.abs(Math.sin(clamp(p) * Math.PI)) * 18 : 0;
  let o = { x: 0, j: bounceY, aL: 12, aR: -12, sp: 0, tilt: 0, sq: 0, mo: .15, look: 0, enter: 0 };
  if (t < INTRO) {   // مقدمة: دخول من الجانبين ثم تلويح وتمايل هادئ
    const k = sm(seg(t, 0, 3.5)); o.enter = (1 - k) * (S ? -650 : 650); o.j = bounceY * .5;
    if (t < 3.5) { const st = Math.sin(t * 9); o.aL = st * 25; o.aR = -st * 25; o.j = Math.abs(st) * 12; }
    else if (t < 9) { Object.assign(o, MOVES.wave(q, p, mir)); }
    else Object.assign(o, MOVES.shoulders(q, p, mir));
    return o; }
  for (const [a, bb] of [DIP1, DIP2]) {   // انخفاض: تجمّد مرح، انحناء، ثم قفزة عند العودة
    if (t >= a && t < bb) { const k = seg(t, a, bb); o.j = 0; o.sq = sm(seg(t, bb - .9, bb)) * .12; o.aL = lerp(60, -20, sm(k)); o.aR = lerp(-60, 20, sm(k)); o.look = Math.sin(t * 4) * mir; o.tilt = 8 * mir * (1 - k); o.mo = .2; return o; }
    if (t >= bb && t < bb + .7) { const k = seg(t, bb, bb + .7); o.j = Math.sin(k * Math.PI) * 280; o.aL = UP; o.aR = -UP; o.mo = .95; return o; } }
  if (t >= OUTRO) {   // ختام: تمايل بطيء ثم تلويح وداع
    const k = seg(t, OUTRO, OUTRO + 4); o.j = bounceY * (1 - seg(t, OUTRO, DUR - 4)) * .6;
    Object.assign(o, t < OUTRO + 4 ? MOVES.shoulders(q, p, mir) : MOVES.wave(q, p, mir)); if (t > DUR - 3) o.j = 0; return o; }
  const sec = t < DIP1[0] ? 's1' : t < DIP2[0] ? 's2' : 's3', start = sec === 's1' ? INTRO : sec === 's2' ? DIP1[1] + .7 : DIP2[1] + .7;
  const ph = Math.max(0, Math.floor((beatAt(t).b - beatAt(start).b) / 8)), mv = SEQ[sec][ph % 8];
  Object.assign(o, MOVES[mv](q, clamp(p), mir));
  if (sec === 's3') o.j += bounceY * .4;
  return o;
}
// ---------- الرسم ----------
const CX = { S: 370, M: 720 }, FOOT = 1712, NECK = { S: [370, 1150], M: [720, 1150] };
const SHO = { S: { L: [282, 1205], R: [462, 1205] }, M: { L: [642, 1212], R: [798, 1212] } };
function mouth(who, open) {
  const [x0, x1, y] = who === 'S' ? [318, 424, 995] : [676, 764, 1002], cx = (x0 + x1) / 2, w = (x1 - x0) / 2, lo = y + 28 + open * 50;
  $(who + 'M').setAttribute('d', `M${x0} ${y} Q ${cx} ${lo + 10} ${x1} ${y} Q ${cx} ${y + 14 - open * 6} ${x0} ${y} Z`);
  $(who + 'T').setAttribute('d', open > 0.2 ? `M${cx - w * 0.5} ${lo - 8} Q ${cx} ${lo - 22 - open * 8} ${cx + w * 0.5} ${lo - 8} Q ${cx} ${lo + 2} ${cx - w * 0.5} ${lo - 8} Z` : '');
}
function seek(t) {
  const { p } = beatAt(t), ob = t > INTRO && t < OUTRO ? Math.pow(1 - clamp(p), 5) : 0;
  $('cam').setAttribute('transform', `translate(540 1100) scale(${1 + ob * .01}) translate(-540 -1100)`);
  const T = tod(t); $('sk0').setAttribute('stop-color', T.s0); $('sk1').setAttribute('stop-color', T.s1); $('se0').setAttribute('stop-color', T.e0); $('se1').setAttribute('stop-color', T.e1);
  $('night').setAttribute('opacity', T.night.toFixed(3));
  // شمس تنزل مع الوقت، وقمر ونجوم في الليل
  const sunK = seg(t, 0, DIP2[1]); $('sunG').setAttribute('transform', `translate(${lerp(820, 560, sunK)} ${lerp(300, 1040, sm(sunK))})`); $('sun').setAttribute('fill', hexL('#ffd84a', '#ff7a3c', sunK));
  const nk = sm(seg(t, DIP2[0], DIP2[1] + 2)); $('moonG').setAttribute('transform', `translate(830 ${lerp(600, 300, nk)})`); $('moonG').setAttribute('opacity', nk); $('moonCut').setAttribute('fill', T.s0);
  ST.forEach(([s, x, y, ph]) => { s.setAttribute('cx', x); s.setAttribute('cy', y); s.setAttribute('opacity', (nk * (.4 + .6 * Math.max(0, Math.sin(t * 2 + ph)))).toFixed(2)); });
  CL.forEach(([g, x, y, s]) => { const xx = ((x + t * 14 + 260) % 1500) - 260; g.setAttribute('transform', `translate(${xx} ${y}) scale(${s})`); g.setAttribute('opacity', (1 - nk * .8).toFixed(2)); });
  WV.forEach((w, i) => { const y = 1020 + i * 60, off = (t * 40 * (1 + i * .3)) % 200; let d = `M${-200 - off} ${y}`; for (let x = -200 - off; x < 1300; x += 100) d += ` q 25 -14 50 0 t 50 0`; w.setAttribute('d', d); w.setAttribute('opacity', (.5 - nk * .3).toFixed(2)); });
  // فوانيس الغروب والليل
  const lk = sm(seg(t, DIP1[1] + 10, DIP2[0])); $('lanLine').setAttribute('opacity', lk); LAN.forEach((l, i) => l.setAttribute('opacity', (lk * (.75 + .25 * Math.sin(t * 3 + i))).toFixed(2)));
  // ألعاب نارية في القسم الأخير (على بدايات العبارات)
  FW.forEach((f, i) => { const st = DIP2[1] + .6 + i * 3.9, k = (t - st) / 1.6, cx = 200 + (i * 373) % 700, cy = 260 + (i * 211) % 420;
    f.parts.forEach((c, j) => { if (k < 0 || k > 1 || t > OUTRO + 6) { c.setAttribute('opacity', 0); return; } const a = j / f.parts.length * Math.PI * 2, r = eob(k) * 230;
      c.setAttribute('cx', (cx + Math.cos(a) * r).toFixed(1)); c.setAttribute('cy', (cy + Math.sin(a) * r + k * k * 80).toFixed(1)); c.setAttribute('opacity', (1 - k).toFixed(2)); c.setAttribute('r', (12 * (1 - k * .5)).toFixed(1)); }); });
  for (const who of ['S', 'M']) {
    const P = pose(who, t), cx = CX[who], c = Math.cos(P.sp), sx = (Math.abs(c) < 0.08 ? 0.08 * Math.sign(c || 1) : c) * (1 + P.sq * .6), sy = 1 - P.sq;
    $(who).setAttribute('transform', `translate(${(P.x + P.enter).toFixed(1)} ${(-P.j).toFixed(1)}) translate(${cx} ${FOOT}) scale(${sx.toFixed(3)} ${sy.toFixed(3)}) translate(${-cx} ${-FOOT})`);
    $('sh' + who).setAttribute('rx', ((who === 'S' ? 170 : 160) * (1 - Math.min(.5, P.j / 400))).toFixed(1)); $('sh' + who).setAttribute('cx', (cx + P.x + P.enter).toFixed(1));
    $(who + 'aL').setAttribute('transform', `rotate(${P.aL.toFixed(1)} ${SHO[who].L[0]} ${SHO[who].L[1]})`);
    $(who + 'aR').setAttribute('transform', `rotate(${P.aR.toFixed(1)} ${SHO[who].R[0]} ${SHO[who].R[1]})`);
    $(who + 'H').setAttribute('transform', `rotate(${(P.tilt + Math.sin(clamp(p) * Math.PI) * 3).toFixed(1)} ${NECK[who][0]} ${NECK[who][1]})`);
    const bl = ((t + (who === 'S' ? 0 : 1.1)) % 3.1) < 0.12 ? 0.1 : 1, ey = who === 'S' ? 900 : 910;
    $(who + 'E').setAttribute('transform', `translate(0 ${ey}) scale(1 ${bl}) translate(0 ${-ey})`);
    $(who + 'P').setAttribute('transform', `translate(${(P.look * 14).toFixed(1)} 0)`);
    mouth(who, P.mo);
  }
  // قصاصات عند العودة بعد كل انخفاض، وقلوب في الختام
  CF.forEach(([r, a, b, c2, d], i) => { const st = (i % 2 ? DIP2[1] : DIP1[1]) + a * .3, k = (t - st) / 4; if (k < 0 || k > 1) { r.setAttribute('opacity', 0); return; }
    const x = 540 + (b - .5) * 1300 * Math.min(1, k * 3), y = 700 - Math.sin(Math.min(1, k * 3) * Math.PI / 2) * (400 + c2 * 300) + k * k * 1600;
    r.setAttribute('opacity', (1 - Math.max(0, k - .8) * 5).toFixed(2)); r.setAttribute('transform', `translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${(k * 720 * (d - .5)).toFixed(1)}) scale(${Math.cos(k * 20 + d * 6).toFixed(2)} 1)`); });
  HT.forEach(([h, a, b], i) => { const st = DUR - 6 + i * .3, k = (t - st) / 2; if (k < 0 || k > 1) { h.setAttribute('opacity', 0); return; }
    h.setAttribute('opacity', (1 - k).toFixed(2)); h.setAttribute('transform', `translate(${(330 + a * 420).toFixed(1)} ${(860 - k * 480).toFixed(1)}) scale(${(eob(k * 3) * (.8 + b * .6)).toFixed(2)})`); });
  return true;
}
window.seek = seek; window.DURATION = DUR; window.engineReady = Promise.resolve(true); seek(0);
