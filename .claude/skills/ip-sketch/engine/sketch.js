// محرّك «رسم الحِبر»: خطوط يدوية مرتجفة على أبيض نقي، بلا مكتبات خارجية.
// كل رسمة ملف JS يستدعي هذه الدوال ثم ينتهي؛ render.mjs يصوّرها PNG بحجم 1920×1080 (أو W×H).
(function () {
  const NS = 'http://www.w3.org/2000/svg';
  const W = window.SK_W || 1920, H = window.SK_H || 1080;
  const svg = document.createElementNS(NS, 'svg');
  svg.setAttribute('width', W); svg.setAttribute('height', H); svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
  document.body.appendChild(svg);
  const bg = document.createElementNS(NS, 'rect'); bg.setAttribute('width', W); bg.setAttribute('height', H); bg.setAttribute('fill', '#ffffff'); svg.appendChild(bg);

  // الألوان الأربعة فقط: أسود للخط والشخصية، برتقالي للمسار، أحمر للتنبيه، أزرق للحالة.
  const C = { k: '#151515', o: '#ef7d22', r: '#d8342c', b: '#2f6fd6', w: '#ffffff' };
  const col = c => C[c] || c || C.k;

  // مولّد عشوائي ببذرة ثابتة (نفس الرسمة كل مرة)
  let seed = window.SK_SEED || 7;
  const rnd = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
  const smoothNoise = (n, amp, every = 9) => {           // ضجيج ناعم منخفض التردد على طول الخط
    const k = Math.max(2, Math.ceil(n / every) + 2), knots = Array.from({ length: k }, () => (rnd() * 2 - 1) * amp);
    return Array.from({ length: n }, (_, i) => { const u = i / every, a = Math.floor(u), f = u - a, s = f * f * (3 - 2 * f); return knots[a] * (1 - s) + knots[a + 1] * s; });
  };
  let el = (tag, attrs, parent = svg) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); parent.appendChild(e); return e; };

  // يحوّل نقاطاً إلى منحنى ناعم (Catmull-Rom)
  function smoothPath(P, closed = false) {
    if (P.length < 2) return '';
    const pts = closed ? [P[P.length - 1], ...P, P[0], P[1]] : [P[0], ...P, P[P.length - 1]];
    let d = `M${P[0][0].toFixed(1)} ${P[0][1].toFixed(1)}`;
    for (let i = 1; i < pts.length - 2; i++) {
      const [p0, p1, p2, p3] = [pts[i - 1], pts[i], pts[i + 1], pts[i + 2]];
      d += ` C${(p1[0] + (p2[0] - p0[0]) / 6).toFixed(1)} ${(p1[1] + (p2[1] - p0[1]) / 6).toFixed(1)} ${(p2[0] - (p3[0] - p1[0]) / 6).toFixed(1)} ${(p2[1] - (p3[1] - p1[1]) / 6).toFixed(1)} ${p2[0].toFixed(1)} ${p2[1].toFixed(1)}`;
    }
    return d + (closed ? ' Z' : '');
  }
  // يأخذ عيّنات من أي مسار SVG ويضيف ارتجاف اليد عمودياً على الخط
  function sample(d, step = 5) {
    const p = el('path', { d, fill: 'none' }); const L = p.getTotalLength(); const n = Math.max(2, Math.round(L / step));
    const out = []; for (let i = 0; i <= n; i++) { const q = p.getPointAtLength(L * i / n); out.push([q.x, q.y]); } p.remove(); return out;
  }
  function wobble(P, amp) {
    const n = P.length, nz = smoothNoise(n, amp), out = [];
    for (let i = 0; i < n; i++) {
      const a = P[Math.max(0, i - 1)], b = P[Math.min(n - 1, i + 1)]; let dx = b[0] - a[0], dy = b[1] - a[1]; const l = Math.hypot(dx, dy) || 1;
      out.push([P[i][0] - dy / l * nz[i], P[i][1] + dx / l * nz[i]]);
    }
    return out;
  }
  // الخط اليدوي: مرّتان، الثانية أخفّ وأرفع (كقلم مرّ مرتين)، وبداية/نهاية متجاوزة قليلاً
  function stroke(d, o = {}) {
    const c = col(o.c), w = o.w ?? 3.2, amp = o.amp ?? 1.6, passes = o.passes ?? 2;
    const base = sample(d, o.step ?? 5);
    for (let k = 0; k < passes; k++) {
      let P = wobble(base, amp * (k ? 1.3 : 1));
      if (!o.closed && P.length > 3) { const t0 = Math.floor(P.length * (k ? .03 : 0)); P = P.slice(t0, P.length - Math.floor(P.length * (k ? .05 : 0))); }
      el('path', { d: smoothPath(P, !!o.closed), fill: 'none', stroke: c, 'stroke-width': k ? w * .55 : w, 'stroke-linecap': 'round', 'stroke-linejoin': 'round', opacity: k ? .55 : 1 });
    }
  }
  const ptsD = (P, closed) => smoothPath(P, closed);
  const line = (P, o = {}) => stroke(o.straight ? 'M' + P.map(p => p.join(' ')).join(' L') : ptsD(P), o);
  const rect = (x, y, w, h, o = {}) => stroke(`M${x} ${y} H${x + w} V${y + h} H${x} Z`, { ...o, closed: false, amp: o.amp ?? 1.8 });
  const ellipse = (cx, cy, rx, ry, o = {}) => stroke(`M${cx - rx} ${cy} A${rx} ${ry} 0 1 0 ${cx + rx} ${cy} A${rx} ${ry} 0 1 0 ${cx - rx} ${cy}`, { ...o, closed: true });
  function fill(d, o = {}) {                                    // تعبئة مسطّحة بحافة مرتجفة
    const P = wobble(sample(d, 4), o.amp ?? 1.4);
    el('path', { d: smoothPath(P, true), fill: col(o.c), stroke: col(o.c), 'stroke-width': 1.5, opacity: o.op ?? 1 });
  }
  // سهم يدوي برأس من خطّين
  function arrow(P, o = {}) {
    const c = o.c || 'o'; line(P, { ...o, c, w: o.w ?? 3.6 });
    const S = sample(ptsD(P), 3), b = S[S.length - 1], a = S[Math.max(0, S.length - 9)], ang = Math.atan2(b[1] - a[1], b[0] - a[0]), L = o.head ?? 22;
    for (const s of [-1, 1]) { const t = ang + Math.PI - s * .45; stroke(`M${b[0]} ${b[1]} L${b[0] + L * Math.cos(t)} ${b[1] + L * Math.sin(t)}`, { c, w: o.w ?? 3.6, amp: .6, passes: 1 }); }
  }
  // تعليق بخط اليد (عربي): صغير، مائل قليلاً، بلون واحد
  function label(x, y, text, o = {}) {
    const t = el('text', { x, y, fill: col(o.c), 'font-family': o.font || 'Sch', 'font-size': o.size ?? 46, 'text-anchor': o.anchor || 'middle', direction: 'rtl',
      transform: `rotate(${o.rot ?? (rnd() * 4 - 2)} ${x} ${y})` }); t.textContent = text;
    if (o.under) { const bb = t.getBBox(); stroke(`M${bb.x + 4} ${bb.y + bb.height + 4} L${bb.x + bb.width - 4} ${bb.y + bb.height + 2}`, { c: o.c, w: 2.6, amp: 1.2, passes: 1 }); }
    return t;
  }

  // ===== IP: «حِبر» — قطرة حبر سوداء صلبة بذيل ملتفّ أعلاها، عينان بيضاوان بحدقتين صغيرتين، ساقان رفيعتان.
  // جادّ، هادئ، يقوم بالعمل الغريب الذي يشرح الفكرة؛ ليس تميمة لطيفة.
  // ip({x,y,s, look:[dx,dy], hands:[[x,y],[x,y]] أو null, legs:'stand'|'walk'|'brace'|'sit', squash, tilt})
  function ip(o) {
    const s = o.s ?? 1, x = o.x, y = o.y, sq = o.squash ?? 1, tilt = o.tilt ?? 0;
    const g = el('g', { transform: `rotate(${tilt} ${x} ${y})` });
    const R = 70 * s, cy = y - 34 * s - R * sq;                 // y = موضع القدمين
    // الساقان أولاً (خلف الجسم)
    const legs = o.legs || 'stand', hip = [[x - R * .35, cy + R * sq * .85], [x + R * .35, cy + R * sq * .85]];
    const feet = { stand: [[x - R * .42, y], [x + R * .42, y]], walk: [[x - R * .75, y], [x + R * .25, y - 4 * s]], brace: [[x - R * .95, y], [x + R * .85, y]], sit: [[x - R * .7, y - 6 * s], [x + R * .7, y - 6 * s]] }[legs];
    const svgSave = svgParent; svgParent = g;
    for (let i = 0; i < 2; i++) {
      const h = hip[i], f = feet[i], m = [(h[0] + f[0]) / 2 + (legs === 'sit' ? (i ? 18 : -18) * s : 0), (h[1] + f[1]) / 2];
      line([h, m, f], { w: 3.4 * s, amp: .8 });
      line([f, [f[0] + (i ? 16 : -16) * s, f[1] + 1]], { w: 3.4 * s, amp: .5, passes: 1 });
    }
    // الجسم: قطرة (أعرض أسفل) بحافة غير منتظمة + ذيل ملتفّ في القمة
    const P = [], n = 64, nz = smoothNoise(n + 2, .05, 6);
    for (let i = 0; i < n; i++) {
      const a = i / n * Math.PI * 2; let r = R * (1 + nz[i]);
      const up = Math.max(0, -Math.sin(a));                      // الجزء العلوي يضيق نحو رأس القطرة
      const px = x + Math.cos(a) * r * (1 - .32 * up * up), py = cy + Math.sin(a) * r * sq * (Math.sin(a) < 0 ? 1.18 : 1);
      P.push([px, py]);
    }
    const top = [x, cy - R * sq * 1.18];
    el('path', { d: smoothPath(P, true), fill: C.k, stroke: C.k, 'stroke-width': 2 }, g);
    fillIn(g, `M${top[0] - 12 * s} ${top[1] + 14 * s} Q ${top[0] - 2 * s} ${top[1] - 30 * s} ${top[0] + 22 * s} ${top[1] - 34 * s} Q ${top[0] + 34 * s} ${top[1] - 30 * s} ${top[0] + 28 * s} ${top[1] - 18 * s} Q ${top[0] + 18 * s} ${top[1] - 24 * s} ${top[0] + 10 * s} ${top[1] - 8 * s} Q ${top[0] + 8 * s} ${top[1] + 8 * s} ${top[0] + 12 * s} ${top[1] + 14 * s} Z`);
    // اليدان: ذراعان رفيعتان من جانبي الجسم إلى نقطتي المسك
    if (o.hands) o.hands.forEach((hnd, i) => {
      if (!hnd) return; const sh = [x + (i ? 1 : -1) * R * .82, cy + R * sq * .15];
      const mid = [(sh[0] + hnd[0]) / 2 + (i ? 1 : -1) * 10 * s, (sh[1] + hnd[1]) / 2 + 8 * s];
      line([sh, mid, hnd], { w: 3.4 * s, amp: .7 });
      el('circle', { cx: hnd[0], cy: hnd[1], r: 6.5 * s, fill: C.k }, g);
    });
    // العينان: بيضاوان صغيرتان بحدقة تنظر إلى look، بلا لمعة (هدوء جادّ)
    const lk = o.look || [0, 0], ll = Math.hypot(lk[0], lk[1]) || 1, ex = lk[0] / ll * 5 * s, ey = lk[1] / ll * 4 * s;
    for (const sx of [-1, 1]) {
      const exx = x + sx * R * .3 + (o.lookShift ?? lk[0] / ll * R * .12), eyy = cy - R * sq * .12;
      el('ellipse', { cx: exx, cy: eyy, rx: 11 * s, ry: (o.blink ? 2.2 : 13) * s, fill: C.w }, g);
      if (!o.blink) el('circle', { cx: exx + ex, cy: eyy + ey, r: 4.6 * s, fill: C.k }, g);
    }
    if (o.mouth) line([[x - 10 * s, cy + R * sq * .32], [x + 10 * s, cy + R * sq * .3]], { c: 'w', w: 2.4 * s, amp: .5, passes: 1 });
    svgParent = svgSave;
    return { top, head: [x, cy - R * sq * .2], body: [x, cy], R: R };
  }
  function fillIn(parent, d) { el('path', { d, fill: C.k, stroke: C.k, 'stroke-width': 1.5 }, parent); }

  // تحويل الرسم داخل مجموعات (لليد والساقين)
  let svgParent = null;
  const _el = el;
  window.SK = { W, H, C, rnd, stroke, line, rect, ellipse, fill, arrow, label, ip, el: (t, a) => _el(t, a, svgParent || svg), smoothPath, svg };
  // نجعل line/stroke ترسم داخل المجموعة الحالية إن وُجدت
  const origEl = el;
  el = function (tag, attrs, parent) { return origEl(tag, attrs, parent || svgParent || svg); };
})();
