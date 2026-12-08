// سند وميراي — ريغ v3 بلا فواصل (seamless-rigging) فوق الرسم المعتمد v2.
// الرأس والجذع حرفياً من chars-v2.part.svg (عبر sanad-mirai.parts.js)، والأطراف مسارات بيزييه واحدة تمرّ بالمفصل:
// تمريرة حدود ثم تمريرة تعبئة (الكمّ والكف، البنطال والحذاء كتلة واحدة)، وقناع يذيب خط الحبر عند الكتف.
// الاستعمال: <script src="sanad-mirai.parts.js"> ثم هذا الملف؛ SM.DEFS داخل <defs> مرة، ثم SM.draw('S'|'M', P)
// P = { x, y, s, face, lean, crouch, air, sq, sit,
//       head:{tilt, lx, ly, eye(1 مفتوحة), mo(فتح الفم 0..1), mO(فم مستدير), mf(عبوس)},
//       arms:{L:[a1,a2], R:[a1,a2]}   // a1 زاوية العضد عن الأسفل للخارج، a2 ثني الكوع للداخل (درجات)
//       legs:{L:[dx,lift], R:[dx,lift]}, look:{ outfit, coat, tee, hat, hatC, glasses, scarf, scarfC } }
(function () {
  const PT = window.SM_PARTS, f = n => Math.round(n * 10) / 10, D = Math.PI / 180, INK = '#3a2416';
  const R = {
    S: { cx: 370, neck: [370, 1150], hipY: 1462, hip: { L: [316, 1462], R: [424, 1462] }, ank: { L: [316, 1655], R: [424, 1655] }, thigh: 99, shin: 99,
      sh: { L: [282, 1205], R: [462, 1205] }, up: 100, fore: 100, sleeve: 'url(#sm_plaid)', sw: 52, hand: 30, skin: 'url(#sm_skinS)', skinC: '#e8b088',
      legW: 66, legC: 'url(#sm_cord)', shoeStripe: '#8a6a50', eyeY: 905, mouth: [318, 424, 995], pelvis: 'M285 1380 H455 L458 1492 Q 370 1512 282 1492 Z', hatY: 770, eyeX: [315, 425] },
    M: { cx: 720, neck: [720, 1150], hipY: 1452, hip: { L: [680, 1452], R: [760, 1452] }, ank: { L: [677, 1668], R: [764, 1668] }, thigh: 110, shin: 110,
      sh: { L: [642, 1212], R: [798, 1212] }, up: 90, fore: 90, sleeve: 'url(#sm_knit)', sw: 46, hand: 26, skin: 'url(#sm_skinM)', skinC: '#f6d0b8',
      legW: 40, legC: '#4a4a52', shoeStripe: '#ff8fb0', eyeY: 918, mouth: [676, 764, 1002], pelvis: '', hatY: 790, eyeX: [664, 776] } };
  const DEFS = PT.defs + `<radialGradient id="smFadeX"><stop offset="0" stop-color="#000"/></radialGradient>`;
  let n = 0;

  // ===== أدوات الاتصال بلا فواصل =====
  function uni(parts, mask) {
    const o = parts.map(q => q.w ? `<path d="${q.d}" fill="none" stroke="${INK}" stroke-width="${f(q.w + 12)}" stroke-linecap="round" stroke-linejoin="round"/>`
      : `<path d="${q.d}" fill="${INK}" stroke="${INK}" stroke-width="12" stroke-linejoin="round"/>`).join('');
    const fl = parts.map(q => q.w ? `<path d="${q.d}" fill="none" stroke="${q.c}" stroke-width="${f(q.w)}" stroke-linecap="round" stroke-linejoin="round"/>`
      : `<path d="${q.d}" fill="${q.c}"/>`).join('');
    return `<g${mask ? ` mask="url(#${mask})"` : ''}>${o}</g>${fl}`;
  }
  const fade = (id, c, r) => `<mask id="${id}" maskUnits="userSpaceOnUse" x="-2000" y="-1000" width="5000" height="4000"><rect x="-2000" y="-1000" width="5000" height="4000" fill="#fff"/><circle cx="${f(c[0])}" cy="${f(c[1])}" r="${r}" fill="#000"/></mask>`;
  const thru = (a, k, b) => `M${f(a[0])},${f(a[1])}Q${f(2 * k[0] - (a[0] + b[0]) / 2)},${f(2 * k[1] - (a[1] + b[1]) / 2)} ${f(b[0])},${f(b[1])}`;
  const ell = (cx, cy, rx, ry) => `M${f(cx - rx)},${f(cy)}a${f(rx)},${f(ry)} 0 1,0 ${f(2 * rx)},0a${f(rx)},${f(ry)} 0 1,0 ${f(-2 * rx)},0Z`;
  function ik(h, ft, L1, L2, side) {
    let dx = ft[0] - h[0], dy = ft[1] - h[1], d = Math.hypot(dx, dy) || 1; const m = L1 + L2 - .5;
    if (d > m) { dx *= m / d; dy *= m / d; d = m; }
    const a = Math.atan2(dx, dy), b = Math.acos(Math.min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))) * side;
    return [[h[0] + L1 * Math.sin(a + b), h[1] + L1 * Math.cos(a + b)], [h[0] + dx, h[1] + dy]];
  }
  const tr = (p, c, a, dy) => { const s = Math.sin(a * D), co = Math.cos(a * D), x = p[0] - c[0], y = p[1] - c[1]; return [c[0] + x * co - y * s, c[1] + x * s + y * co + dy]; };

  // ===== الساقان: ورك → ركبة (منحنى يمرّ بها) → كاحل، والحذاء من الكتلة نفسها =====
  function shoe(a, s) { // s: -1 يسار (المقدّمة للخارج)، 1 يمين
    const x = a[0], y = a[1];
    return `M${f(x - 40 * s)},${f(y + 36)}Q${f(x - 44 * s)},${f(y - 2)} ${f(x - 8 * s)},${f(y - 2)}L${f(x + 22 * s)},${f(y - 2)}Q${f(x + 34 * s)},${f(y + 30)} ${f(x + 24 * s)},${f(y + 57)}L${f(x - 30 * s)},${f(y + 57)}Q${f(x - 46 * s)},${f(y + 54)} ${f(x - 40 * s)},${f(y + 36)}Z`;
  }
  function legs(w, P, hipT) {
    const r = R[w], G = P.legs || {}, sit = P.sit || 0; let o = '';
    for (const [L, s] of [['L', -1], ['R', 1]]) {
      const g = G[L] || [0, 0], h = hipT(r.hip[L]);
      const a = [r.ank[L][0] + g[0] + 34 * s * sit, r.ank[L][1] - g[1] - (P.air || 0) * 0];
      const [k0] = ik(h, a, r.thigh, r.shin, s);
      const mid = [(h[0] + a[0]) / 2, (h[1] + a[1]) / 2];
      let k = [mid[0] + (k0[0] - mid[0]) * .35, mid[1] + (k0[1] - mid[1]) * .35];
      if (sit) k = [lerp(k[0], h[0] + 46 * s, sit), lerp(k[1], h[1] - 34, sit)];  // جلوس: الركبتان ترتفعان أمام الجذع
      o += uni([{ d: thru(h, k, a), w: r.legW, c: r.legC }, { d: shoe(a, s), c: '#ffffff' }]);
      o += `<path d="M${f(a[0] - 34 * s)},${f(a[1] + 46)} L${f(a[0] + 26 * s)},${f(a[1] + 46)}" stroke="${r.shoeStripe}" stroke-width="6" stroke-linecap="round"/>`;
      if (w === 'S') { const ux = a[0] - k[0], uy = a[1] - k[1], ul = Math.hypot(ux, uy) || 1, c = [a[0] - ux / ul * 18, a[1] - uy / ul * 18], px = -uy / ul * 30, py = ux / ul * 30;
        o += `<path d="M${f(c[0] - px)},${f(c[1] - py)} L${f(c[0] + px)},${f(c[1] + py)}" stroke="#4a2e18" stroke-width="6" stroke-linecap="round"/>`; }
    }
    return o;
  }
  // ===== الذراعان: كتف → كوع → رسغ بمسار واحد، والكف من الكتلة نفسها =====
  function arm(w, L, A, uid, look) {
    const r = R[w], s = L === 'L' ? -1 : 1, sh = r.sh[L], a1 = A[0] * s, a2 = A[1] * s;
    const el = [sh[0] + r.up * Math.sin(a1 * D), sh[1] + r.up * Math.cos(a1 * D)], ang = a1 - a2;
    const wr = [el[0] + (r.fore - 14) * Math.sin(ang * D), el[1] + (r.fore - 14) * Math.cos(ang * D)];
    const hd = [el[0] + r.fore * Math.sin(ang * D), el[1] + r.fore * Math.cos(ang * D)];
    const id = uid + 'a' + L, sleeve = look.outfit === 'coat' ? look.coat : look.outfit === 'tee' ? look.tee : r.sleeve;
    let parts;
    if (look.outfit === 'tee') { const cuff = [sh[0] + (el[0] - sh[0]) * .55, sh[1] + (el[1] - sh[1]) * .55];
      parts = [{ d: thru(cuff, el, wr), w: r.sw - 14, c: r.skinC }, { d: ell(hd[0], hd[1], r.hand, r.hand), c: r.skin }, { d: `M${f(sh[0])},${f(sh[1])}L${f(cuff[0])},${f(cuff[1])}`, w: r.sw + 6, c: sleeve }]; }
    else parts = [{ d: ell(hd[0], hd[1], r.hand, r.hand), c: r.skin }, { d: thru(sh, el, wr), w: r.sw + (look.outfit === 'coat' ? 10 : 0), c: sleeve }];
    return { svg: `${fade(id, sh, r.sw / 2 + 6)}${uni(parts, id)}`, hd, ang };
  }
  const lerp = (a, b, k) => a + (b - a) * k;

  // ===== الفم (من محرّك الحلقات) =====
  function mouth(w, H) {
    const [x0, x1, y] = R[w].mouth, cx = (x0 + x1) / 2, hw = (x1 - x0) / 2, open = Math.max(0, Math.min(1, H.mo ?? .35));
    let d, tg = '';
    if (H.mO) { const rx = hw * (.32 + open * .12), ry = 14 + open * 26, cy = y + 16; d = `M${cx - rx} ${cy} a ${rx} ${ry} 0 1 0 ${2 * rx} 0 a ${rx} ${ry} 0 1 0 ${-2 * rx} 0 Z`; }
    else if (H.mf > .5) d = `M${x0 + 14} ${y + 26} Q ${cx} ${y - 6} ${x1 - 14} ${y + 26} Q ${cx} ${y + 6} ${x0 + 14} ${y + 26} Z`;
    else { const lo = y + 28 + open * 50; d = `M${x0} ${y} Q ${cx} ${lo + 10} ${x1} ${y} Q ${cx} ${y + 14 - open * 6} ${x0} ${y} Z`;
      tg = open > .2 ? `M${cx - hw * .5} ${lo - 8} Q ${cx} ${lo - 22 - open * 8} ${cx + hw * .5} ${lo - 8} Q ${cx} ${lo + 2} ${cx - hw * .5} ${lo - 8} Z` : ''; }
    return [d, tg];
  }
  // ===== ملابس وإكسسوارات (التخصيص) =====
  function coat(w, look) {
    const c = look.coat || '#2f6fd6', cx = R[w].cx, top = 1160, bot = w === 'S' ? 1420 : 1510;
    return `<path d="M${cx - 112},${top + 14} Q${cx},${top - 22} ${cx + 112},${top + 14} L${cx + 124},${bot} Q${cx},${bot + 26} ${cx - 124},${bot} Z" fill="${c}" stroke="${INK}" stroke-width="7" stroke-linejoin="round"/>
      ${[1, 2, 3].map(i => `<path d="M${cx - 118},${top + i * (bot - top) / 4} Q${cx},${top + i * (bot - top) / 4 + 16} ${cx + 118},${top + i * (bot - top) / 4}" fill="none" stroke="${INK}" stroke-width="3" opacity=".35"/>`).join('')}
      <path d="M${cx},${top} V${bot + 12}" stroke="#ffd60a" stroke-width="7"/>`;
  }
  function tee(w, look) {
    const c = look.tee || '#ff8f5a', cx = R[w].cx, bot = w === 'S' ? 1430 : 1480;
    return `<path d="M${cx - 104},1172 Q${cx},1140 ${cx + 104},1172 L${cx + 110},${bot} Q${cx},${bot + 18} ${cx - 110},${bot} Z" fill="${c}" stroke="${INK}" stroke-width="7" stroke-linejoin="round"/>
      <circle cx="${cx}" cy="${(1172 + bot) / 2}" r="36" fill="#fffaf0" stroke="${INK}" stroke-width="4"/><path d="M${cx - 14},${(1172 + bot) / 2} l10,10 l20,-22" fill="none" stroke="${INK}" stroke-width="6" stroke-linecap="round"/>`;
  }
  function headAcc(w, look) {
    const r = R[w], cx = r.cx, y = r.hatY + 78; let o = '';
    if (look.glasses) o += `<g fill="none" stroke="${look.glasses}" stroke-width="8">${r.eyeX.map(x => `<circle cx="${x}" cy="${r.eyeY + 78}" r="56"/>`).join('')}<path d="M${r.eyeX[0] + 56},${r.eyeY + 70} Q${cx},${r.eyeY + 56} ${r.eyeX[1] - 56},${r.eyeY + 70}"/></g>`;
    const hc = look.hatC || '#d64545';
    if (look.hat === 'beanie') o += `<path d="M${cx - 168},${y + 40} Q${cx - 170},${y - 120} ${cx},${y - 124} Q${cx + 170},${y - 120} ${cx + 168},${y + 40} Z" fill="${hc}" stroke="${INK}" stroke-width="7"/><rect x="${cx - 176}" y="${y + 18}" width="352" height="44" rx="22" fill="#fffaf0" stroke="${INK}" stroke-width="6"/><circle cx="${cx}" cy="${y - 128}" r="34" fill="#fffaf0" stroke="${INK}" stroke-width="6"/>`;
    if (look.hat === 'cap') o += `<path d="M${cx - 160},${y + 40} Q${cx - 160},${y - 110} ${cx},${y - 112} Q${cx + 160},${y - 110} ${cx + 160},${y + 40} Z" fill="${hc}" stroke="${INK}" stroke-width="7"/><path d="M${cx - 10},${y + 30} Q${cx + 160},${y + 6} ${cx + 250},${y + 50} Q${cx + 140},${y + 70} ${cx - 10},${y + 50} Z" fill="${hc}" stroke="${INK}" stroke-width="7" stroke-linejoin="round"/><circle cx="${cx}" cy="${y - 112}" r="12" fill="${hc}" stroke="${INK}" stroke-width="5"/>`;
    if (look.hat === 'party') o += `<g transform="translate(${cx + 40},${y - 60}) rotate(12)"><path d="M-64,0 L0,-170 L64,0 Q0,18 -64,0Z" fill="${hc}" stroke="${INK}" stroke-width="7" stroke-linejoin="round"/><path d="M-42,-54 L42,-54 M-22,-110 L22,-110" stroke="#fffaf0" stroke-width="12"/><circle cy="-176" r="20" fill="#ffd60a" stroke="${INK}" stroke-width="5"/></g>`;
    return o;
  }
  function scarf(w, look) {
    const c = look.scarfC || '#ff4fa0', cx = R[w].cx;
    return `<path d="M${cx - 92},1150 Q${cx},1196 ${cx + 92},1150 L${cx + 96},1196 Q${cx},1240 ${cx - 96},1196 Z" fill="${c}" stroke="${INK}" stroke-width="7" stroke-linejoin="round"/>
      <path d="M${cx + 40},1200 L${cx + 70},1320 L${cx + 22},1326 L${cx + 6},1210 Z" fill="${c}" stroke="${INK}" stroke-width="7" stroke-linejoin="round"/>
      ${[-60, -20, 20, 60].map(d => `<path d="M${cx + d},1168 l0,40" stroke="#fffaf0" stroke-width="8" opacity=".6"/>`).join('')}`;
  }

  function draw(w, P) {
    const r = R[w], uid = 'sm' + (n++ % 2000) + '_', look = P.look || {}, H = P.head || {}, A = P.arms || {};
    const sit = P.sit || 0, lean = P.lean || 0, drop = (P.crouch || 0) + 150 * sit, PV = [r.cx, r.hipY];
    const hipT = p => tr(p, PV, lean, drop);
    const sq = P.sq || 1;
    // ---- الجزء العلوي: جذع + رقبة + رأس + ذراعان (يتحرّك مع الورك) ----
    const [md, mt] = mouth(w, H), ey = r.eyeY, eo = H.eye ?? 1;
    const head = PT[w].head.replace('__E__', `translate(0 ${ey}) scale(1 ${Math.max(.08, eo).toFixed(2)}) translate(0 ${-ey})`)
      .replace('__P__', `translate(${f((H.lx || 0) * 13)} ${f((H.ly || 0) * 14)})`).replace('__M__', md).replace('__T__', mt);
    const aL = arm(w, 'L', A.L || [7, 6], uid, look), aR = arm(w, 'R', A.R || [7, 6], uid, look);
    const torso = look.outfit === 'coat' ? PT[w].torso.replace(/<g transform="translate\(410 1335\)"[\s\S]*?<\/g>/, '') + coat(w, look)
      : look.outfit === 'tee' ? tee(w, look) : PT[w].torso;
    const upper = `<g transform="translate(0 ${f(drop)}) rotate(${f(lean)} ${PV[0]} ${PV[1]})">
      ${r.pelvis ? `<path d="${r.pelvis}" fill="url(#sm_cord)" stroke="${INK}" stroke-width="7" stroke-linejoin="round"/>` : ''}
      <g stroke="${INK}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round">${torso}${look.scarf ? scarf(w, look) : ''}${PT[w].neck}
      <g transform="rotate(${f(H.tilt || 0)} ${r.neck[0]} ${r.neck[1]})"><g transform="translate(0 78)">${head}</g><g>${headAcc(w, look)}</g></g></g>
      ${aL.svg}${aR.svg}${P.handProps ? P.handProps(aL.hd, aR.hd, aL.ang, aR.ang) : ''}</g>`;
    const lg = legs(w, P, hipT);
    const air = P.air || 0, sh = `<ellipse cx="${r.cx}" cy="1714" rx="${f(115 * (1 - Math.min(.5, air / 300)))}" ry="20" fill="#3a2410" opacity="${f(.2 * (1 - Math.min(.6, air / 300)) * 100) / 100}"/>`;
    const s = P.s || .5, fx = (P.face || 1) * s;
    return `<g transform="translate(${f(P.x)},${f(P.y)}) scale(${f(fx * 1000) / 1000},${f(s * 1000) / 1000}) translate(${-r.cx},-1712)">${sh}
      <g transform="translate(0 ${f(1712 - air)}) scale(${f(1 / Math.sqrt(sq) * 1000) / 1000},${f(sq * 1000) / 1000}) translate(0 -1712)">${sit > .5 ? upper + lg : lg + upper}</g></g>`;
  }
  window.SM = { draw, DEFS, R };
})();
