// لوزة — قطة رملية فضولية (مرجعها: .claude/skills/motion-characters/assets/lawza.png)
// ريغ متجهي (SVG) بوضعين: 'stand' واقفة من الأمام (تلتفت بـ turn) و'quad' على الأربع من الجانب (IK للقوائم).
// الاستعمال: Lawza.draw(P) يعيد نص <g> للإطار الحالي؛ أضِف Lawza.DEFS داخل <defs> مرة واحدة.
// P = { x, y, s, face(1 يمين/-1 يسار), mode, sq, rot,
//       head:{tilt, turn, lx, ly, lid, earL, earR, x, y}, arms:{l, r}, tail:[a1,a2,a3], knot,
//       quad:{by, rot, feet:{fb,ff,nb,nf: [x,y]}}, clip }
(function () {
  const C = { fur: '#D9A36C', furD: '#C38B55', cream: '#FFF0D7', ink: '#8A543D', line: '#6E4330', eye: '#7C8E50',
    scarf: '#7560A8', scarfD: '#5A4890', pink: '#EF9F9B', nose: '#E98A8A' };
  const SW = 4; // سُمك خط الحبر
  const f = n => Math.round(n * 10) / 10;
  const DEFS = `<filter id="lzStk" x="-20%" y="-20%" width="140%" height="140%">
    <feMorphology in="SourceAlpha" operator="dilate" radius="8" result="d"/><feFlood flood-color="#fffaf0"/><feComposite in2="d" operator="in" result="w"/>
    <feGaussianBlur in="d" stdDeviation="6" result="b"/><feOffset in="b" dx="0" dy="10" result="o"/><feFlood flood-color="#5a3a1a" flood-opacity=".28"/><feComposite in2="o" operator="in" result="sh"/>
    <feMerge><feMergeNode in="sh"/><feMergeNode in="w"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <radialGradient id="lzFade"><stop offset=".72" stop-color="#000"/><stop offset=".97" stop-color="#fff"/></radialGradient>`;

  // ذيل بثلاث قطع: زوايا (درجات، 0 = أفقي نحو +x، الموجب للأعلى)

  // ===== مفاصل بلا فواصل (seamless-rigging) =====
  // uni(): كل أجزاء الطرف تُرسم مرتين — تمريرة حدود ثم تمريرة تعبئة — فيظهر خط الحبر حول الكتلة المتّحدة فقط، لا عند الالتقاء.
  // limb: مسار مخطوط بسُمك w (يتصل بالجذع)، shape: شكل مملوء.
  function uni(parts, col, mask) {
    const o = parts.map(q => q.w ? `<path d="${q.d}" fill="none" stroke="${C.line}" stroke-width="${q.w + SW * 2}" stroke-linecap="round" stroke-linejoin="round"/>`
      : `<path d="${q.d}" fill="${C.line}" stroke="${C.line}" stroke-width="${SW * 2}" stroke-linejoin="round"/>`).join('');
    const fl = parts.map(q => q.w ? `<path d="${q.d}" fill="none" stroke="${q.c || col}" stroke-width="${q.w}" stroke-linecap="round" stroke-linejoin="round"/>`
      : `<path d="${q.d}" fill="${q.c || col}"/>`).join('');
    return `<g${mask ? ` mask="url(#${mask})"` : ''}>${o}</g>${fl}`;
  }
  // قناع يذيب خط الحبر تدريجياً عند منبت الطرف (كتف/ورك) فيخرج الطرف من الجذع كقطعة واحدة
  function fade(id, cx, cy, r) {
    return `<mask id="${id}" maskUnits="userSpaceOnUse" x="-3000" y="-3000" width="6000" height="6000"><rect x="-3000" y="-3000" width="6000" height="6000" fill="#fff"/><circle cx="${f(cx)}" cy="${f(cy)}" r="${f(r)}" fill="url(#lzFade)"/></mask>`;
  }
  // منحنى بيزييه يمرّ بالمفصل نفسه (لا زاوية حادة): نقطة التحكم = 2·المفصل − منتصف الطرفين
  const thru = (a, k, b) => `M${f(a[0])},${f(a[1])}Q${f(2 * k[0] - (a[0] + b[0]) / 2)},${f(2 * k[1] - (a[1] + b[1]) / 2)} ${f(b[0])},${f(b[1])}`;
  const ell = (cx, cy, rx, ry) => `M${f(cx - rx)},${f(cy)}a${f(rx)},${f(ry)} 0 1,0 ${f(2 * rx)},0a${f(rx)},${f(ry)} 0 1,0 ${f(-2 * rx)},0Z`;

  function tail(bx, by, A, seg = 30) {
    let x = bx, y = by, a = 0; const P = [[x, y]];
    for (const d of A) { a += d * Math.PI / 180; x += seg * Math.cos(a); y -= seg * Math.sin(a); P.push([x, y]); }
    const g = i => P[Math.max(0, Math.min(3, i))];
    let d = `M${f(P[0][0])},${f(P[0][1])}`;
    for (let i = 0; i < 3; i++) { const p0 = g(i - 1), p1 = g(i), p2 = g(i + 1), p3 = g(i + 2);
      d += `C${f(p1[0] + (p2[0] - p0[0]) / 6)},${f(p1[1] + (p2[1] - p0[1]) / 6)} ${f(p2[0] - (p3[0] - p1[0]) / 6)},${f(p2[1] - (p3[1] - p1[1]) / 6)} ${f(p2[0])},${f(p2[1])}`; }
    return `<path d="${d}" fill="none" stroke="${C.line}" stroke-width="${17 + SW * 2}" stroke-linecap="round"/>
      <path d="${d}" fill="none" stroke="${C.fur}" stroke-width="17" stroke-linecap="round"/>
      <path d="${d}" pathLength="100" fill="none" stroke="${C.ink}" stroke-width="17" stroke-linecap="round" stroke-dasharray="0 68 40"/>
      <path d="${d}" pathLength="100" fill="none" stroke="${C.ink}" stroke-width="17" stroke-dasharray="0 50 8 100"/>`;
  }

  function ear(side, rot) { // side -1 يسار، 1 يمين — محور الدوران عند القاعدة
    const s = side, bx = 58 * s, by = -140;
    return `<g transform="rotate(${f(rot * s)} ${bx} ${by})">
      <path d="M${36 * s},-150 Q${70 * s},-228 ${88 * s},-222 Q${100 * s},-180 ${92 * s},-118 Z" fill="${C.fur}" stroke="${C.line}" stroke-width="${SW}" stroke-linejoin="round"/>
      <path d="M${50 * s},-150 Q${72 * s},-204 ${82 * s},-200 Q${88 * s},-172 ${84 * s},-132 Z" fill="${C.pink}"/></g>`;
  }

  function eye(cx, cy, k, lx, ly, lid, id) { // k: عامل ضغط العين البعيدة عند الالتفات
    const er = LOOK.eyeShape === 'almond' ? .78 : LOOK.eyeShape === 'big' ? 1.15 : 1, rx = 27 * k * (LOOK.eyeShape === 'big' ? 1.12 : 1), ry = 29 * er, ix = cx + lx * 7 * k, iy = cy + ly * 6;
    const lidH = lid * 62;
    return `<clipPath id="${id}"><ellipse cx="${f(cx)}" cy="${cy}" rx="${f(rx)}" ry="${ry}"/></clipPath>
      <ellipse cx="${f(cx)}" cy="${cy}" rx="${f(rx)}" ry="${ry}" fill="${C.cream}"/>
      <g clip-path="url(#${id})">
        <ellipse cx="${f(ix)}" cy="${f(iy + 2)}" rx="${f(22 * k)}" ry="25" fill="${C.eye}"/>
        <ellipse cx="${f(ix)}" cy="${f(iy + 4)}" rx="${f(10 * k)}" ry="13" fill="#2b2a14"/>
        <circle cx="${f(ix + 7 * k)}" cy="${f(iy - 7)}" r="7" fill="#fff"/><circle cx="${f(ix - 8 * k)}" cy="${f(iy + 10)}" r="3.2" fill="#fff"/>
        ${lid > 0.01 ? `<rect x="${f(cx - rx - 2)}" y="${cy - ry - 2}" width="${f(rx * 2 + 4)}" height="${f(lidH)}" fill="${C.fur}"/>
        <path d="M${f(cx - rx)},${f(cy - ry + lidH)}L${f(cx + rx)},${f(cy - ry + lidH)}" stroke="${C.line}" stroke-width="${SW}" stroke-linecap="round"/>` : ''}
      </g>
      <ellipse cx="${f(cx)}" cy="${cy}" rx="${f(rx)}" ry="${ry}" fill="none" stroke="${C.line}" stroke-width="2.5" opacity=".55"/>`;
  }

  // الرأس: الأصل عند الرقبة (0,0)
  function head(H, uid) {
    H = Object.assign({}, H);
    const tu = H.turn || 0, at = Math.abs(tu), sh = tu * 30;
    const kL = tu > 0 ? 1 - .45 * at : 1, kR = tu < 0 ? 1 - .45 * at : 1;
    const eL = -40 + sh - (tu > 0 ? 8 * at : 0), eR = 40 + sh + (tu < 0 ? -8 * at : 0);
    const ex = H.expr || LOOK.expr || 'calm', mx = sh * 1.1, tk = H.talk || 0;
    if (ex === 'happy' && H.lid == null) H = Object.assign({}, H, { lid: .28 });
    if (ex === 'sleepy') H = Object.assign({}, H, { lid: Math.max(H.lid || 0, .58) });
    const mouth = tk > .04
      ? `<path d="M${f(mx - 13)},-46 Q${f(mx)},${f(-46 + 26 * tk)} ${f(mx + 13)},-46 Q${f(mx)},-50 ${f(mx - 13)},-46Z" fill="#7a3a33" stroke="${C.line}" stroke-width="3" stroke-linejoin="round"/>`
      : ex === 'happy' ? `<path d="M${f(mx - 18)},-46 Q${f(mx)},-24 ${f(mx + 18)},-46 Z" fill="#7a3a33" stroke="${C.line}" stroke-width="3" stroke-linejoin="round"/>`
      : ex === 'angry' ? `<path d="M${f(mx - 13)},-36 Q${f(mx)},-46 ${f(mx + 13)},-36" fill="none" stroke="${C.line}" stroke-width="3.5" stroke-linecap="round"/>`
      : (H.mouth === 'o' || ex === 'surprised')
      ? `<ellipse cx="${f(sh * 1.1)}" cy="-38" rx="7" ry="9" fill="#7a3a33" stroke="${C.line}" stroke-width="3"/>`
      : `<path d="M${f(sh * 1.1 - 15)},-44 Q${f(sh * 1.1 - 7)},-34 ${f(sh * 1.1)},-45 Q${f(sh * 1.1 + 7)},-34 ${f(sh * 1.1 + 15)},-44" fill="none" stroke="${C.line}" stroke-width="3.5" stroke-linecap="round"/>`;
    const wh = (s) => [0, 1, 2].map(i => { const x0 = sh * 1.1 + s * 30, y0 = -52 + i * 9;
      return `<path d="M${f(x0)},${y0}Q${f(x0 + s * 30)},${y0 - 4 + i * 3} ${f(x0 + s * 62)},${y0 - 6 + i * 7}" fill="none" stroke="${C.line}" stroke-width="2.2" stroke-linecap="round"/>`; }).join('');
    const by = ex === 'surprised' ? -10 : 0, bq = (H.brow || 0) * -6 + by;
    const brow = (x, k, side) => ex === 'angry'
      ? `<path d="M${f(x - 14 * k)},${side < 0 ? -128 : -114} L${f(x + 14 * k)},${side < 0 ? -114 : -128}" fill="none" stroke="${C.line}" stroke-width="4.5" stroke-linecap="round"/>`
      : `<path d="M${f(x - 12 * k)},${-120 + bq} Q${f(x)},${-128 + bq} ${f(x + 12 * k)},${-121 + bq}" fill="none" stroke="${C.line}" stroke-width="3.5" stroke-linecap="round"/>`;
    return `<g transform="translate(${f(H.x || 0)},${f(H.y || 0)}) rotate(${f(H.tilt || 0)} 0 -40)">
      ${ear(-1, H.earL || 0)}${ear(1, H.earR || 0)}
      <path d="M-100,-78 C-104,-150 -50,-176 0,-176 C50,-176 104,-150 100,-78 C97,-22 52,2 0,2 C-52,2 -97,-22 -100,-78 Z" fill="${C.fur}" stroke="${C.line}" stroke-width="${SW}"/>
      <g transform="translate(${f(sh * .55)},0)">
        <path d="M-20,-168 Q-24,-150 -18,-134 M0,-172 Q0,-152 2,-130 M20,-168 Q24,-150 20,-136" fill="none" stroke="${C.ink}" stroke-width="10" stroke-linecap="round"/></g>
      ${brow(eL, kL, -1)}${brow(eR, kR, 1)}
      ${eye(eL, -80, kL, H.lx || 0, H.ly || 0, H.lid || 0, uid + 'eL')}${eye(eR, -80, kR, H.lx || 0, H.ly || 0, H.lid || 0, uid + 'eR')}
      ${wh(-1)}${wh(1)}
      <path d="M${f(sh * 1.1 - 9)},-60 L${f(sh * 1.1 + 9)},-60 L${f(sh * 1.1)},-50 Z" fill="${C.nose}" stroke="${C.line}" stroke-width="2.5" stroke-linejoin="round"/>
      ${mouth}${acc(eL, eR, kL, kR, sh)}</g>`;
  }

  // إكسسوارات: قبعة، نظارة، فيونكة (LOOK.acc)
  function acc(eL, eR, kL, kR, sh) {
    const A = LOOK.acc || {}; let o = '';
    if (A.glasses) o += `<g fill="none" stroke="${A.glasses}" stroke-width="5"><ellipse cx="${f(eL)}" cy="-80" rx="${f(34 * kL)}" ry="34"/><ellipse cx="${f(eR)}" cy="-80" rx="${f(34 * kR)}" ry="34"/>
      <path d="M${f(eL + 34 * kL)},-84 Q${f((eL + eR) / 2)},-92 ${f(eR - 34 * kR)},-84"/></g>`;
    if (A.hat === 'beret') o += `<g transform="translate(${f(sh * .5)},0)"><path d="M-86,-150 Q-60,-214 20,-206 Q96,-198 88,-150 Q0,-170 -86,-150Z" fill="${A.hatColor || '#d64545'}" stroke="${C.line}" stroke-width="${SW}" stroke-linejoin="round"/><circle cx="10" cy="-210" r="9" fill="${A.hatColor || '#d64545'}" stroke="${C.line}" stroke-width="3"/></g>`;
    if (A.hat === 'party') o += `<g transform="translate(${f(sh * .5 + 30)},-168) rotate(14)"><path d="M-36,0 L0,-96 L36,0 Q0,10 -36,0Z" fill="${A.hatColor || '#ffcf3a'}" stroke="${C.line}" stroke-width="${SW}" stroke-linejoin="round"/><path d="M-24,-30 L24,-30 M-12,-62 L12,-62" stroke="#ff6fa0" stroke-width="7"/><circle cy="-98" r="11" fill="#ff6fa0" stroke="${C.line}" stroke-width="3"/></g>`;
    if (A.hat === 'beanie') o += `<g transform="translate(${f(sh * .5)},0)"><path d="M-92,-128 Q-96,-206 0,-208 Q96,-206 92,-128 Z" fill="${A.hatColor || '#2f6fd6'}" stroke="${C.line}" stroke-width="${SW}"/><rect x="-96" y="-142" width="192" height="26" rx="12" fill="#fffaf0" stroke="${C.line}" stroke-width="3"/><circle cy="-212" r="18" fill="#fffaf0" stroke="${C.line}" stroke-width="3"/></g>`;
    if (A.bow) o += `<g transform="translate(-62,-150) rotate(-20)"><path d="M0,0 L-30,-18 L-30,18Z M0,0 L30,-18 L30,18Z" fill="${A.bow}" stroke="${C.line}" stroke-width="3" stroke-linejoin="round"/><circle r="8" fill="${A.bow}" stroke="${C.line}" stroke-width="3"/></g>`;
    return o;
  }

  function scarf(x, y, rot, knot) {
    return `<g transform="translate(${f(x)},${f(y)}) rotate(${f(rot)})">
      <path d="M-58,-4 Q0,10 58,-4 L4,44 Z" fill="${C.scarf}" stroke="${C.scarfD}" stroke-width="${SW}" stroke-linejoin="round"/>
      <g transform="rotate(${f(knot || 0)} 48 -2)">
        <path d="M48,-2 Q74,-22 84,6 Q66,4 48,-2 Z M48,-2 Q72,18 62,40 Q50,24 48,-2 Z" fill="${C.scarf}" stroke="${C.scarfD}" stroke-width="3.5" stroke-linejoin="round"/>
        <circle cx="48" cy="-2" r="9" fill="${C.scarf}" stroke="${C.scarfD}" stroke-width="3.5"/></g></g>`;
  }

  function arm(side, rot, uid) {
    const s = side, px = 40 * s, py = -124, id = uid + 'arm' + (s > 0 ? 'R' : 'L');
    const d = thru([px, py], [px + 3 * s, py + 22], [px + 1 * s, py + 44]);
    return `<g transform="rotate(${f(rot * s)} ${px} ${py})">${fade(id, px, py, 26)}
      ${uni([{ d, w: 24 }], C.fur, id)}
      <path d="M${px - 4},${py + 46} l0,7 M${px + 4},${py + 46} l0,7" stroke="${C.line}" stroke-width="2.5" stroke-linecap="round" opacity=".8"/></g>`;
  }

  function outfit(where) {
    const o = LOOK.outfit || 'scarf';
    if (o !== 'shirt') return '';
    const c = LOOK.shirt || '#ff8f5a';
    return where === 'stand'
      ? `<path d="M-48,-150 C-62,-118 -62,-86 -56,-70 L56,-70 C62,-86 62,-118 48,-150 Z" fill="${c}" stroke="${C.line}" stroke-width="${SW}" stroke-linejoin="round"/><path d="M-56,-90 L56,-90" stroke="#fffaf0" stroke-width="8" opacity=".8"/>`
      : `<path d="M10,-48 Q60,-56 92,-20 Q96,20 70,38 Q40,46 10,46 Z" fill="${c}" stroke="${C.line}" stroke-width="${SW}" stroke-linejoin="round"/><path d="M40,-46 L40,46" stroke="#fffaf0" stroke-width="8" opacity=".8"/>`;
  }

  function stand(P, uid) {
    const H = P.head || {}, A = P.arms || {}, sit = P.sit || 0;
    if (sit > .01) return sitting(P, uid, sit);
    const body = 'M-46,-150 C-66,-110 -66,-50 -38,-30 Q0,-14 38,-30 C66,-50 66,-110 46,-150 Z';
    const parts = [{ d: body }, ...[-1, 1].flatMap(s => [{ d: thru([22 * s, -48], [26 * s, -32], [29 * s, -16]), w: 30 }, { d: ell(31 * s, -12, 27, 14) }])];
    const toes = [-30, 30].map(x => `<path d="M${x - 8},-6 l0,-7 M${x + 8},-6 l0,-7" stroke="${C.line}" stroke-width="2.5" stroke-linecap="round" opacity=".8"/>`).join('');
    return `${tail(42, -40, P.tail || [10, 60, 70])}
      ${uni(parts, C.fur)}${toes}
      <path d="M-26,-128 C-42,-96 -38,-52 -18,-38 Q0,-32 18,-38 C38,-52 42,-96 26,-128 Z" fill="${C.cream}"/>
      ${outfit('stand')}
      ${arm(-1, A.l || 0, uid)}${arm(1, A.r || 0, uid)}
      ${(LOOK.outfit || 'scarf') === 'scarf' ? scarf(0, -150, 0, P.knot) : ''}
      <g transform="translate(0,-148)">${head(H, uid)}</g>`;
  }

  // جلوس: الجذع والفخذان والقدمان كتلة واحدة؛ القائمتان الأماميتان تخرجان من الصدر بلا خط فاصل
  function sitting(P, uid, k) {
    const H = P.head || {}, dy = 46 * k;
    const body = `M-46,${f(-150 + dy)} C-70,${f(-110 + dy)} -74,${f(-60 + dy)} -52,${f(-46 + dy)} Q0,${f(-30 + dy)} 52,${f(-46 + dy)} C74,${f(-60 + dy)} 70,${f(-110 + dy)} 46,${f(-150 + dy)} Z`;
    const parts = [{ d: body }, ...[-1, 1].flatMap(s => [{ d: ell(46 * s, -30, 26 + 10 * k, 30) }, { d: ell(58 * s, -10, 24, 13) }])];
    const fl = [-1, 1].map(s => { const id = uid + 'fl' + s, top = [16 * s, -112 + dy];
      return `${fade(id, top[0], top[1], 30)}${uni([{ d: thru(top, [17 * s, (top[1] - 18) / 2 - 4], [16 * s, -18]), w: 24 }], C.fur, id)}
        <path d="M${16 * s - 4},-12 l0,-7 M${16 * s + 4},-12 l0,-7" stroke="${C.line}" stroke-width="2.5" stroke-linecap="round" opacity=".8"/>`; }).join('');
    return `${tail(36, -16, P.tail || [-10, 30, 70])}
      ${uni(parts, C.fur)}
      <g transform="translate(0,${f(dy)})"><path d="M-26,-128 C-42,-96 -38,-62 -18,-52 Q0,-48 18,-52 C38,-62 42,-96 26,-128 Z" fill="${C.cream}"/>
      ${outfit('stand')}</g>
      ${fl}
      <g transform="translate(0,${f(dy)})">${(LOOK.outfit || 'scarf') === 'scarf' ? scarf(0, -150, 0, P.knot) : ''}
      <g transform="translate(0,-148)">${head(H, uid)}</g></g>`;
  }

  // IK بعظمتين — knee: 1 الركبة للأمام، -1 للخلف
  function ik(h, ft, L1, L2, knee) {
    let dx = ft[0] - h[0], dy = ft[1] - h[1], d = Math.hypot(dx, dy); const m = L1 + L2 - .5;
    if (d > m) { dx *= m / d; dy *= m / d; d = m; }
    const a = Math.atan2(dx, dy), b = Math.acos(Math.min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))) * knee;
    const k = [h[0] + L1 * Math.sin(a + b), h[1] + L1 * Math.cos(a + b)];
    return [k, [h[0] + dx, h[1] + dy]];
  }
  function leg(h, ft, knee, far, id) {
    const [k, e] = ik(h, ft, 36, 38, knee), col = far ? C.furD : C.fur;
    const d = thru(h, k, e) + `L${f(e[0] + 14)},${f(e[1] - 1)}`;
    return `${id ? fade(id, h[0], h[1], 30) : ''}${uni([{ d, w: 26 }], col, id)}`;
  }

  function quad(P, uid) {
    const Q = P.quad || {}, by = Q.by ?? -82, r = (Q.rot || 0) * Math.PI / 180;
    const R = (x, y) => [x * Math.cos(r) - y * Math.sin(r), by + x * Math.sin(r) + y * Math.cos(r)];
    const Fd = Q.feet || {}, hb = R(-58, 12), hf = R(56, 12), gy = 0;
    const F = (k, d) => Fd[k] || d;
    const H = Object.assign({ turn: .85 }, P.head || {});
    const hp = R(84, -40), sc = R(74, -36);
    return `${leg(hb, F('fb', [hb[0] + 12, gy]), -1, 1)}${leg(hf, F('ff', [hf[0] + 12, gy]), 1, 1)}
      ${tail(R(-86, -14)[0], R(-86, -14)[1], P.tail || [150, -60, -50])}
      <g transform="translate(0,${f(by)}) rotate(${f(Q.rot || 0)})">
        <ellipse cx="0" cy="0" rx="96" ry="50" fill="${C.fur}" stroke="${C.line}" stroke-width="${SW}"/>
        <path d="M-40,34 Q10,54 70,24 Q40,40 -40,34 Z" fill="${C.cream}"/>
        <path d="M-30,-48 q6,18 2,30 M-6,-50 q6,18 2,30 M18,-48 q6,16 2,26" fill="none" stroke="${C.ink}" stroke-width="9" stroke-linecap="round"/></g>
      <g transform="translate(0,${f(by)}) rotate(${f(Q.rot || 0)})">${outfit('quad')}</g>
      ${leg(hb, F('nb', [hb[0] - 6, gy]), -1, 0, uid + 'nb')}${leg(hf, F('nf', [hf[0] - 6, gy]), 1, 0, uid + 'nf')}
      ${(LOOK.outfit || 'scarf') === 'scarf' ? scarf(sc[0], sc[1], (Q.rot || 0) - 8, P.knot) : ''}
      <g transform="translate(${f(hp[0])},${f(hp[1])}) scale(.92)">${head(H, uid)}</g>`;
  }

  const BASE = Object.assign({}, C);
  const shade = (hex, k) => '#' + [1, 3, 5].map(i => Math.round(parseInt(hex.slice(i, i + 2), 16) * k).toString(16).padStart(2, '0')).join('');
  let LOOK = {};
  // look = { fur, cream, eye, scarf, shirt, outfit:'scarf'|'shirt'|'none', w, h, expr, eyeShape:'round'|'almond'|'big', acc:{hat:'beret'|'party'|'beanie', hatColor, glasses, bow} }
  let n = 0;
  function draw(P) {
    const uid = 'lz' + (n++ % 1000) + '_';
    LOOK = P.look || {};
    Object.assign(C, BASE);
    if (LOOK.fur) { C.fur = LOOK.fur; C.furD = shade(LOOK.fur, .88); }
    if (LOOK.cream) C.cream = LOOK.cream;
    if (LOOK.eye) C.eye = LOOK.eye;
    if (LOOK.scarf) { C.scarf = LOOK.scarf; C.scarfD = shade(LOOK.scarf, .75); }
    const s = P.s || 1, fx = (P.face || 1) * s * (LOOK.w || 1), sq = P.sq || 1, sy = s * (LOOK.h || 1);
    const body = P.mode === 'quad' ? quad(P, uid) : stand(P, uid);
    return `<g transform="translate(${f(P.x)},${f(P.y)}) rotate(${f(P.rot || 0)}) scale(${f(fx / Math.sqrt(sq) * 1000) / 1000},${f(sy * sq * 1000) / 1000})" ${P.sticker === false ? '' : 'filter="url(#lzStk)"'}${P.clip ? ` clip-path="url(#${P.clip})"` : ''}>${body}</g>`;
  }
  window.Lawza = { draw, DEFS, C };
})();
