// أطفال المدرسة — علي، عمر، مريم، نور (مرجعهم: .claude/skills/school-kids-motion/assets/*.png)
// ريغ أمامي بارامتري بمفاصل بلا فواصل (seamless-rigging): كل طرف مسار بيزييه واحد يمرّ بالمفصل،
// تمريرة حدود ثم تمريرة تعبئة، وقناع يذيب الخط عند الكتف. بلا إطار ملصق أبيض.
// الاستعمال: Kids.DEFS داخل <defs> مرة، ثم Kids.draw(name, P)
// P = { x, y, s, face, lean, crouch, bob,
//       head:{tilt, lx, ly, lid, talk, smile, brow, mouth:'o'},
//       arms:{L:[a1,a2], R:[a1,a2]}   // a1: زاوية العضد من الأسفل للخارج، a2: ثني الكوع للداخل (درجات)
//       legs:{L:[dx,dy], R:[dx,dy]}   // إزاحة القدم عن موضعها
//       props:{R:'ball'|'magnifier'|'pencil'|'plane'|'can', L:'notebook'|'paper'|'pot'} , look:{...} }
(function () {
  const f = n => Math.round(n * 10) / 10, D = Math.PI / 180, SW = 4;
  const LOOKS = {
    ali: { skin: '#b7774c', skinD: '#9a603a', hair: '#2e1d14', hairStyle: 'curly', top: 'hoodie', topC: '#D9584C', topD: '#b8443a', pants: '#233B58', shoes: '#F5EBDD', line: '#3b2418', brow: 7, eye: '#3a2316' },
    omar: { skin: '#e0b48a', skinD: '#c99a70', hair: '#16161c', hairStyle: 'side', top: 'overshirt', topC: '#6A916B', topD: '#557a56', tee: '#FAF0DB', pants: '#8A6049', shoes: '#305C91', glasses: '#305C91', line: '#2e2a22', brow: 5, eye: '#2e2016', rolled: true },
    maryam: { skin: '#d6a074', skinD: '#bb8558', hair: '#2a1a12', hairStyle: 'braids', ties: '#E6B648', top: 'overall', topC: '#7E5AA6', topD: '#66468c', tee: '#F8EDD8', pants: '#7E5AA6', shoes: '#E6B648', line: '#33231a', brow: 5, eye: '#3a2316' },
    noor: { skin: '#8a5a3c', skinD: '#74482d', hair: '#337C78', hairStyle: 'hijab', hijabD: '#296663', top: 'tunic', topC: '#E99671', topD: '#cf7d5a', pants: '#384457', shoes: '#F6EDDF', line: '#2c1f18', brow: 5, eye: '#24160e' },
  };
  const DEFS = `<radialGradient id="kdFade"><stop offset=".7" stop-color="#000"/><stop offset=".97" stop-color="#fff"/></radialGradient>`;
  let L = {}, n = 0;

  // ===== أدوات الاتصال بلا فواصل =====
  function uni(parts, mask) {
    const o = parts.map(q => q.w ? `<path d="${q.d}" fill="none" stroke="${L.line}" stroke-width="${f(q.w + SW * 2)}" stroke-linecap="round" stroke-linejoin="round"/>`
      : `<path d="${q.d}" fill="${L.line}" stroke="${L.line}" stroke-width="${SW * 2}" stroke-linejoin="round"/>`).join('');
    const fl = parts.map(q => q.w ? `<path d="${q.d}" fill="none" stroke="${q.c}" stroke-width="${f(q.w)}" stroke-linecap="${q.cap || 'round'}" stroke-linejoin="round"/>`
      : `<path d="${q.d}" fill="${q.c}"/>`).join('');
    return `<g${mask ? ` mask="url(#${mask})"` : ''}>${o}</g>${fl}`;
  }
  const fade = (id, cx, cy, r) => `<mask id="${id}" maskUnits="userSpaceOnUse" x="-3000" y="-3000" width="6000" height="6000"><rect x="-3000" y="-3000" width="6000" height="6000" fill="#fff"/><circle cx="${f(cx)}" cy="${f(cy)}" r="${f(r)}" fill="#000"/></mask>`;
  const thru = (a, k, b) => `M${f(a[0])},${f(a[1])}Q${f(2 * k[0] - (a[0] + b[0]) / 2)},${f(2 * k[1] - (a[1] + b[1]) / 2)} ${f(b[0])},${f(b[1])}`;
  const seg = (a, b) => `M${f(a[0])},${f(a[1])}L${f(b[0])},${f(b[1])}`;
  const ell = (cx, cy, rx, ry) => `M${f(cx - rx)},${f(cy)}a${f(rx)},${f(ry)} 0 1,0 ${f(2 * rx)},0a${f(rx)},${f(ry)} 0 1,0 ${f(-2 * rx)},0Z`;
  const rot = (p, c, a) => { const s = Math.sin(a * D), co = Math.cos(a * D), x = p[0] - c[0], y = p[1] - c[1]; return [c[0] + x * co - y * s, c[1] + x * s + y * co]; };
  function ik(h, ft, L1, L2, knee) {
    let dx = ft[0] - h[0], dy = ft[1] - h[1], d = Math.hypot(dx, dy); const m = L1 + L2 - .5;
    if (d > m) { dx *= m / d; dy *= m / d; d = m; }
    const a = Math.atan2(dx, dy), b = Math.acos(Math.min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))) * knee;
    return [[h[0] + L1 * Math.sin(a + b), h[1] + L1 * Math.cos(a + b)], [h[0] + dx, h[1] + dy]];
  }

  // ===== الأطراف =====
  function legs(P, hipY) {
    const G = P.legs || {}, o = [];
    for (const s of [-1, 1]) {
      const g = G[s < 0 ? 'L' : 'R'] || [0, 0], h = [26 * s, hipY], ft = [30 * s + g[0], -24 + g[1]];
      const [k0, a] = ik(h, ft, 104, 104, s > 0 ? 1 : -1);
      // منظر أمامي: الركبة تتقدّم نحو الكاميرا فلا يظهر من انثنائها جانبياً إلا القليل
      const mid = [(h[0] + a[0]) / 2, (h[1] + a[1]) / 2], k = [mid[0] + (k0[0] - mid[0]) * .3, mid[1] + (k0[1] - mid[1]) * .3];
      const toe = [a[0] + 10 * s, a[1] + 12];
      o.push(uni([{ d: thru(h, k, a), w: 46, c: L.pants }, { d: ell(toe[0], toe[1], 32, 19), c: L.shoes }]));
      o.push(`<path d="M${f(toe[0] - 26)},${f(toe[1] + 8)} Q${f(toe[0])},${f(toe[1] + 14)} ${f(toe[0] + 26)},${f(toe[1] + 8)}" fill="none" stroke="${L.line}" stroke-width="3" opacity=".35"/>`);
    }
    return o.join('');
  }
  // ذراع: كتف → كوع → رسغ، بمسار واحد؛ الكمّ والجلد قطع من الكتلة نفسها
  function arm(s, sh, A, uid) {
    const a1 = A[0] * s, a2 = A[1] * s, L1 = 82, L2 = 76;
    const el = [sh[0] + L1 * Math.sin(a1 * D), sh[1] + L1 * Math.cos(a1 * D)];
    const ang2 = a1 - a2, wr = [el[0] + L2 * Math.sin(ang2 * D), el[1] + L2 * Math.cos(ang2 * D)];
    const hand = [wr[0] + 14 * Math.sin(ang2 * D), wr[1] + 14 * Math.cos(ang2 * D)];
    const id = uid + 'arm' + s, parts = [];
    if (L.rolled) {
      const cuff = [el[0] + 22 * Math.sin(ang2 * D), el[1] + 22 * Math.cos(ang2 * D)];
      parts.push({ d: seg(el, wr), w: 24, c: L.skin }, { d: ell(hand[0], hand[1], 15, 17), c: L.skin }, { d: thru(sh, el, cuff), w: 34, c: L.topC });
    } else {
      parts.push({ d: ell(hand[0], hand[1], 15, 17), c: L.skin }, { d: thru(sh, el, wr), w: L.top === 'tunic' ? 34 : 32, c: L.sleeve || L.topC });
    }
    return { svg: `${fade(id, sh[0], sh[1], 22)}${uni(parts, id)}`, hand, wr, el, ang: ang2 };
  }

  // ===== الجذع حسب اللباس =====
  function torso() {
    const t = L.top, c = L.topC, l = L.line;
    if (t === 'hoodie') return `<path d="M-46,-398 Q-66,-396 -70,-372 L-68,-246 Q-66,-226 -46,-224 L46,-224 Q66,-226 68,-246 L70,-372 Q66,-396 46,-398 Z" fill="${c}" stroke="${l}" stroke-width="${SW}" stroke-linejoin="round"/>
      <path d="M-34,-300 L34,-300 L44,-250 L-44,-250 Z" fill="${L.topD}" stroke="${l}" stroke-width="3" stroke-linejoin="round"/>
      <path d="M-66,-238 L66,-238" stroke="${L.topD}" stroke-width="14"/>
      <path d="M-28,-398 Q0,-372 28,-398" fill="#f5ebdd" stroke="${l}" stroke-width="3"/>
      <path d="M-12,-384 L-14,-340 M12,-384 L14,-340" stroke="#f5ebdd" stroke-width="4" stroke-linecap="round"/>`;
    if (t === 'overshirt') return `<path d="M-30,-398 L30,-398 L32,-232 L-32,-232 Z" fill="${L.tee}" stroke="${l}" stroke-width="3"/>
      <path d="M-46,-398 Q-66,-396 -70,-372 L-68,-236 Q-66,-226 -54,-226 L-26,-226 L-20,-390 Z" fill="${c}" stroke="${l}" stroke-width="${SW}" stroke-linejoin="round"/>
      <path d="M46,-398 Q66,-396 70,-372 L68,-236 Q66,-226 54,-226 L26,-226 L20,-390 Z" fill="${c}" stroke="${l}" stroke-width="${SW}" stroke-linejoin="round"/>
      <path d="M30,-350 h22 v22 h-22 z" fill="${L.topD}" stroke="${l}" stroke-width="2.5"/>
      <path d="M-20,-390 L-34,-404 L-6,-398 Z M20,-390 L34,-404 L6,-398 Z" fill="${L.topD}" stroke="${l}" stroke-width="2.5" stroke-linejoin="round"/>
      ${[-350, -310, -270].map(y => `<circle cx="-23" cy="${y}" r="3.2" fill="${l}"/>`).join('')}`;
    if (t === 'overall') return `<path d="M-44,-398 Q-66,-396 -68,-372 L-66,-236 L66,-236 L68,-372 Q66,-396 44,-398 Z" fill="${L.tee}" stroke="${l}" stroke-width="${SW}" stroke-linejoin="round"/>
      <path d="M-38,-338 L38,-338 L42,-226 L-42,-226 Z" fill="${c}" stroke="${l}" stroke-width="${SW}" stroke-linejoin="round"/>
      <path d="M-34,-338 L-40,-396 M34,-338 L40,-396" stroke="${c}" stroke-width="12" stroke-linecap="round"/>
      <circle cx="-32" cy="-338" r="5" fill="${L.ties}" stroke="${l}" stroke-width="2"/><circle cx="32" cy="-338" r="5" fill="${L.ties}" stroke="${l}" stroke-width="2"/>
      <path d="M-18,-326 h36 v28 h-36 z" fill="${L.topD}" stroke="${l}" stroke-width="2.5"/>`;
    // tunic: قميص طويل حتى الركبة
    return `<path d="M-44,-398 Q-66,-396 -68,-372 L-80,-150 Q-78,-136 -64,-136 L64,-136 Q78,-136 80,-150 L68,-372 Q66,-396 44,-398 Z" fill="${c}" stroke="${l}" stroke-width="${SW}" stroke-linejoin="round"/>
      <path d="M-74,-160 L74,-160" stroke="${L.topD}" stroke-width="6" opacity=".7"/>`;
  }

  // ===== الرأس =====
  function hairBack() {
    const h = L.hair;
    if (L.hairStyle === 'hijab') return `<path d="M-78,-470 C-82,-560 82,-560 78,-470 C80,-430 96,-410 104,-372 Q60,-330 0,-334 Q-60,-330 -104,-372 C-96,-410 -80,-430 -78,-470 Z" fill="${h}" stroke="${L.line}" stroke-width="${SW}" stroke-linejoin="round"/>`;
    if (L.hairStyle === 'braids') return `<path d="M-66,-470 C-72,-552 72,-552 66,-470 L64,-430 L-64,-430 Z" fill="${h}" stroke="${L.line}" stroke-width="${SW}"/>`;
    return '';
  }
  function hairFront(P) {
    const h = L.hair, l = L.line;
    if (L.hairStyle === 'curly') {
      const C = [[-54, -506, 20], [-36, -530, 23], [-10, -544, 25], [18, -542, 24], [42, -526, 22], [58, -502, 17], [-62, -486, 12], [-22, -520, 19], [8, -522, 20], [32, -512, 16], [-42, -510, 16], [62, -484, 11]];
      return uni(C.map(([x, y, r]) => ({ d: ell(x, y, r, r), c: h })));
    }
    if (L.hairStyle === 'side') return `<path d="M-62,-460 C-72,-528 -30,-552 4,-548 C46,-546 70,-520 64,-464 C58,-488 46,-500 30,-506 C6,-494 -24,-492 -46,-500 C-56,-486 -60,-474 -62,-460 Z" fill="${h}" stroke="${l}" stroke-width="${SW}" stroke-linejoin="round"/>
      <path d="M30,-506 C10,-520 -14,-522 -40,-514" fill="none" stroke="#3a3a46" stroke-width="3" stroke-linecap="round"/>`;
    if (L.hairStyle === 'braids') {
      const sw = (P.braid || 0);
      const br = [-1, 1].map(s => { const top = [74 * s, -456], mid = [82 * s + sw * 10, -404], end = [76 * s + sw * 18, -354];
        const B = [0, .25, .5, .75].map(k => { const x = (1 - k) * (1 - k) * top[0] + 2 * (1 - k) * k * mid[0] + k * k * end[0], y = (1 - k) * (1 - k) * top[1] + 2 * (1 - k) * k * mid[1] + k * k * end[1]; return { d: ell(x, y, 13, 16), c: h }; });
        return uni(B) + `<circle cx="${f(end[0])}" cy="${f(end[1] + 2)}" r="7" fill="${L.ties}" stroke="${l}" stroke-width="2.5"/><circle cx="${f(end[0] + 9 * s)}" cy="${f(end[1] + 4)}" r="6" fill="${L.ties}" stroke="${l}" stroke-width="2.5"/>
          <path d="M${f(end[0] - 6)},${f(end[1] + 8)} Q${f(end[0])},${f(end[1] + 26)} ${f(end[0] + 4 * s)},${f(end[1] + 30)}" stroke="${h}" stroke-width="10" stroke-linecap="round" fill="none"/>`; }).join('');
      return `<path d="M-74,-452 C-78,-532 -32,-550 0,-548 C32,-550 78,-532 74,-452 C66,-488 34,-512 0,-506 C-34,-512 -66,-488 -74,-452 Z" fill="${h}" stroke="${l}" stroke-width="${SW}" stroke-linejoin="round"/>
        <path d="M0,-546 L0,-506" stroke="#4a3528" stroke-width="3"/>${br}`;
    }
    // hijab: إطار حول الوجه
    return `<path d="M-60,-476 C-62,-540 62,-540 60,-476 C60,-440 46,-412 0,-404 C-46,-412 -60,-440 -60,-476 Z M-72,-476 C-74,-552 74,-552 72,-476 C72,-430 54,-396 0,-390 C-54,-396 -72,-430 -72,-476 Z" fill="${h}" fill-rule="evenodd" stroke="${L.line}" stroke-width="3"/>
      <path d="M-66,-500 C-50,-540 50,-540 66,-500" fill="none" stroke="${L.hijabD}" stroke-width="5" opacity=".6"/>`;
  }
  function face(H, uid) {
    const l = L.line, lx = (H.lx || 0) * 5, ly = (H.ly || 0) * 4, lid = H.lid || 0, sm = H.smile ?? .5, tk = H.talk || 0;
    const eye = (x) => { const h = 15 * (1 - lid);
      return lid > .92 ? `<path d="M${x - 11},-474 Q${x},-468 ${x + 11},-474" fill="none" stroke="${l}" stroke-width="3.5" stroke-linecap="round"/>`
        : `<ellipse cx="${x}" cy="${f(-476 + 17 * lid / 2)}" rx="14" ry="${f(17 * (1 - lid))}" fill="#fffaf2"/>
          <ellipse cx="${f(x + lx)}" cy="${f(-474 + ly + 7 * lid)}" rx="10.5" ry="${f(Math.max(1, 13 * (1 - lid)))}" fill="${L.eye}"/>
          ${lid < .5 ? `<circle cx="${f(x + lx + 3)}" cy="${f(-478 + ly)}" r="3.4" fill="#fff"/>` : ''}
          <path d="M${x - 13},${f(-484 + 15 * lid)} Q${x},${f(-494 + 18 * lid)} ${x + 13},${f(-484 + 15 * lid)}" fill="none" stroke="${l}" stroke-width="3.5" stroke-linecap="round"/>`; };
    const by = -508 - (H.brow || 0) * 7;
    const brows = [-1, 1].map(s => `<path d="M${22 * s},${f(by + 2)} Q${34 * s},${f(by - 4)} ${46 * s},${f(by + 1)}" fill="none" stroke="${L.hairStyle === 'hijab' ? '#2a1a12' : L.hair}" stroke-width="${L.brow}" stroke-linecap="round"/>`).join('');
    const mouth = tk > .05 ? `<path d="M-12,-430 Q0,${f(-430 + 22 * tk)} 12,-430 Q0,-433 -12,-430Z" fill="#7a2e2a" stroke="${l}" stroke-width="2.5" stroke-linejoin="round"/>`
      : H.mouth === 'o' ? `<ellipse cx="0" cy="-428" rx="7" ry="9" fill="#7a2e2a" stroke="${l}" stroke-width="2.5"/>`
      : `<path d="M-14,-433 Q0,${f(-433 + 14 * sm)} 14,-433" fill="none" stroke="${l}" stroke-width="3.5" stroke-linecap="round"/>`;
    const gl = L.glasses ? `<g fill="none" stroke="${L.glasses}" stroke-width="5"><circle cx="-34" cy="-474" r="22"/><circle cx="34" cy="-474" r="22"/><path d="M-12,-478 Q0,-484 12,-478 M-56,-476 L-64,-480 M56,-476 L64,-480"/></g>` : '';
    return `${eye(-34)}${eye(34)}${brows}
      <path d="M2,-462 Q8,-448 -2,-444" fill="none" stroke="${L.skinD}" stroke-width="3.5" stroke-linecap="round"/>
      <ellipse cx="-48" cy="-446" rx="11" ry="6" fill="#e8806a" opacity=".28"/><ellipse cx="48" cy="-446" rx="11" ry="6" fill="#e8806a" opacity=".28"/>
      ${mouth}${gl}`;
  }
  function head(P, uid) {
    const H = P.head || {};
    const ears = L.hairStyle === 'hijab' ? '' : [-1, 1].map(s => `<ellipse cx="${62 * s}" cy="-468" rx="12" ry="17" fill="${L.skin}" stroke="${L.line}" stroke-width="${SW}"/>`).join('');
    return `<g transform="rotate(${f(H.tilt || 0)} 0 -410)">${ears}
      <path d="M-60,-480 C-62,-540 62,-540 60,-480 C60,-440 44,-414 0,-410 C-44,-414 -60,-440 -60,-480 Z" fill="${L.skin}" stroke="${L.line}" stroke-width="${SW}"/>
      ${face(H, uid)}${hairFront(P)}</g>`;
  }

  // ===== الأغراض =====
  function prop(name, a) {
    const [x, y] = a.hand, l = L.line;
    if (name === 'ball') return `<g transform="translate(${f(x)},${f(y + (a.dy || 0))})"><circle r="30" fill="#ff8a3d" stroke="${l}" stroke-width="${SW}"/><path d="M-30,0 H30 M0,-30 V30 M-21,-21 Q0,0 -21,21 M21,-21 Q0,0 21,21" fill="none" stroke="${l}" stroke-width="2.5"/></g>`;
    if (name === 'magnifier') return `<g transform="translate(${f(x)},${f(y)}) rotate(${f(-a.ang + 180)})"><path d="M0,0 L0,-40" stroke="#6b4a2f" stroke-width="10" stroke-linecap="round"/><circle cy="-64" r="26" fill="#cfefff" fill-opacity=".55" stroke="#305C91" stroke-width="7"/><path d="M-10,-76 Q-4,-82 4,-80" stroke="#fff" stroke-width="4" fill="none" stroke-linecap="round"/></g>`;
    if (name === 'plane') return `<g transform="translate(${f(x)},${f(y - 10)})"><path d="M-40,0 L40,-14 L-10,14 Z" fill="#fffaf0" stroke="${l}" stroke-width="3" stroke-linejoin="round"/><path d="M-10,14 L-4,2 L40,-14" fill="#e9e1cf" stroke="${l}" stroke-width="3" stroke-linejoin="round"/></g>`;
    if (name === 'can') return `<g transform="translate(${f(x)},${f(y)}) rotate(${f(a.tip || 0)})"><path d="M-30,-10 h50 v46 h-50 z" fill="#E99671" stroke="${l}" stroke-width="${SW}" stroke-linejoin="round"/><path d="M20,0 L62,-24" stroke="${l}" stroke-width="12" stroke-linecap="round"/><path d="M20,0 L62,-24" stroke="#E99671" stroke-width="6" stroke-linecap="round"/><path d="M-24,-10 Q-6,-36 14,-10" fill="none" stroke="${l}" stroke-width="5"/></g>`;
    if (name === 'paper') return `<g transform="translate(${f(x)},${f(y)})"><rect x="-56" y="-44" width="112" height="80" rx="4" fill="#fffaf0" stroke="${l}" stroke-width="3"/><path d="M0,-30 L9,-8 L32,-8 L13,6 L20,28 L0,15 L-20,28 L-13,6 L-32,-8 L-9,-8 Z" fill="#ffcf3a" stroke="${l}" stroke-width="2.5" stroke-linejoin="round"/></g>`;
    return '';
  }

  function draw(name, P) {
    L = Object.assign({}, LOOKS[name], P.look || {});
    const uid = 'kd' + (n++ % 2000) + '_', s = P.s || 1, cr = P.crouch || 0, hipY = -232 + cr;
    const lean = P.lean || 0, A = P.arms || {}, pivot = [0, hipY];
    const sh = [-1, 1].map(k => rot([54 * k, -380 + cr + (P.bob || 0)], pivot, lean));
    const aL = arm(-1, sh[0], A.L || [6, 4], uid), aR = arm(1, sh[1], A.R || [6, 4], uid);
    const Pr = P.props || {};
    if (Pr.R) { aR.dy = P.propDy || 0; aR.tip = P.propTip || 0; }
    const upper = `<g transform="rotate(${f(lean)} ${pivot[0]} ${pivot[1]}) translate(0,${f(cr + (P.bob || 0))})">
      ${hairBack()}
      <path d="M0,-428 L0,-392" stroke="${L.line}" stroke-width="${34 + SW * 2}"/><path d="M0,-432 L0,-390" stroke="${L.skinD}" stroke-width="34"/>
      ${torso()}
</g>`;
    const top = `<g transform="rotate(${f(lean)} ${pivot[0]} ${pivot[1]}) translate(0,${f(cr + (P.bob || 0))})">
      ${L.hairStyle === 'hijab' ? `<path d="M-76,-432 Q-88,-380 -62,-342 Q0,-318 62,-342 Q88,-380 76,-432 Q0,-404 -76,-432Z" fill="${L.hair}" stroke="${L.line}" stroke-width="${SW}" stroke-linejoin="round"/>
        <path d="M-50,-372 Q0,-350 50,-372" fill="none" stroke="${L.hijabD}" stroke-width="5" opacity=".6"/>` : ''}
      <g transform="translate(0,${f(-(P.bob || 0) * .3)})">${head(P, uid)}</g></g>`;
    const shadow = `<ellipse cx="0" cy="4" rx="${f(90 - cr * .2)}" ry="14" fill="#3a2410" opacity="${f(.18 / (1 + (P.air || 0) / 120) * 100) / 100}"/>`;
    return `<g transform="translate(${f(P.x)},${f(P.y)}) scale(${f((P.face || 1) * s * 1000) / 1000},${f(s * 1000) / 1000})">${shadow}<g transform="translate(0,${f(-(P.air || 0))})">
      ${legs(P, hipY)}${upper}${P.armFront === 'L' ? '' : aL.svg}${P.armFront === 'R' ? '' : aR.svg}${top}
      ${P.armFront === 'L' ? aL.svg : ''}${P.armFront === 'R' ? aR.svg : ''}
      ${Pr.L ? prop(Pr.L, aL) : ''}${Pr.R ? prop(Pr.R, aR) : ''}${P.extra || ''}</g></g>`;
  }
  window.Kids = { draw, DEFS, LOOKS };
})();
