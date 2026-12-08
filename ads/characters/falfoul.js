// فلفول — الثعلب الفضولي (مرجعه: .claude/skills/falfoul-motion/assets/falfoul.png) — الرسم v2 (نِسَب «تشيبي»: رأس كبير، جسم كمثري، قوائم قصيرة)
// ريغ متجهي (SVG) بلا فواصل (seamless-rigging): الكتل المتصلة تُرسم مرتين — تمريرة حبر ثم تمريرة تعبئة — فيتّحد الجسم والقوائم والعنق والذيل.
// وضعان: 'side' على الأربع من الجانب (IK للقوائم: مشي/ركض/قفز) و'front' جالس من الأمام (غناء، تلويح بالكفّ، رقص).
// الاستعمال: Falfoul.draw(P) يعيد <g>.  P = { x, y, s, face(1 يمين/-1 يسار), mode, rot, sq,
//   head:{tilt, lx, ly, lid, mo(0..1 فتح الفم), brow, earL, earR, x, y},
//   side:{by(إزاحة الجذع، الافتراضي 0), feet:{fb,nb,ff,nf:[dx,dy]}},  front:{pawL, pawR (رفع الكفّ بالدرجات), bounce},
//   tail:[a1,a2,a3] (درجات؛ 0 = أفقي للخلف، الموجب للأعلى), knot }
(function () {
  const C = { fur: '#D56B34', furL: '#E2834A', furD: '#B9572A', cream: '#FFF0D9', dark: '#42302D', ink: '#3A2622', scarf: '#337C78', scarfD: '#28625F', eye: '#C07A1E', eyeD: '#7A4410', nose: '#2E201D' };
  const SW = 4.5, f = n => Math.round(n * 10) / 10, D = Math.PI / 180, P2 = p => `${f(p[0])},${f(p[1])}`;
  const DEFS = '';
  function uni(parts) {
    const o = parts.map(q => q.w ? `<path d="${q.d}" fill="none" stroke="${C.ink}" stroke-width="${f(q.w + SW * 2)}" stroke-linecap="round" stroke-linejoin="round"/>`
      : `<path d="${q.d}" fill="${C.ink}" stroke="${C.ink}" stroke-width="${SW * 2}" stroke-linejoin="round"/>`).join('');
    const fl = parts.map(q => q.w ? `<path d="${q.d}" fill="none" stroke="${q.c || C.fur}" stroke-width="${f(q.w)}" stroke-linecap="round" stroke-linejoin="round"/>`
      : `<path d="${q.d}" fill="${q.c || C.fur}"/>`).join('');
    return o + fl;
  }
  function ik(h, t, a, b, bend) {
    let dx = t[0] - h[0], dy = t[1] - h[1], d = Math.hypot(dx, dy); const dm = Math.min(d, a + b - .5); if (d > dm) { dx *= dm / d; dy *= dm / d; d = dm; }
    const ang = Math.atan2(dy, dx), k = Math.acos(Math.max(-1, Math.min(1, (a * a + d * d - b * b) / (2 * a * d))));
    return [[h[0] + a * Math.cos(ang + bend * k), h[1] + a * Math.sin(ang + bend * k)], [h[0] + dx, h[1] + dy]];
  }
  // ذيل كثيف: سلسلة ثلاث قطع، مضلّع ناعم + طرف عاجي بحافّة مسنّنة كالرسم المرجعي
  function tailShape(root, A, dir, L, W) {
    const pts = [root]; let a = 0;
    A.forEach((d, i) => { a += d * D; const p = pts[pts.length - 1]; pts.push([p[0] - dir * L[i] * Math.cos(a), p[1] - L[i] * Math.sin(a)]); });
    const sm = []; for (let i = 0; i < 3; i++) for (let k = 0; k < 5; k++) { const u = k / 5; sm.push([pts[i][0] + (pts[i + 1][0] - pts[i][0]) * u, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * u, i + u]); }
    sm.push([...pts[3], 3]);
    const wAt = s => { const i = Math.min(2, Math.floor(s)), u = s - i, w = W[i] + (W[i + 1] - W[i]) * u; return s > 2.6 ? w * Math.sqrt(Math.max(0, 1 - (s - 2.6) / .4)) : w; };
    const Lp = [], Rp = [];
    sm.forEach((p, i) => { const q = sm[Math.min(sm.length - 1, i + 1)], r = sm[Math.max(0, i - 1)], tx = q[0] - r[0], ty = q[1] - r[1], n = Math.hypot(tx, ty) || 1, w = wAt(p[2]);
      Lp.push([p[0] - ty / n * w, p[1] + tx / n * w]); Rp.push([p[0] + ty / n * w, p[1] - tx / n * w]); });
    const curve = ps => { let o = ''; for (let i = 1; i < ps.length - 1; i++) o += `Q${P2(ps[i])} ${P2([(ps[i][0] + ps[i + 1][0]) / 2, (ps[i][1] + ps[i + 1][1]) / 2])}`; return o + 'L' + P2(ps[ps.length - 1]); };
    const d = 'M' + P2(Lp[0]) + curve(Lp) + curve(Rp.slice().reverse()) + 'Z';
    const i0 = sm.findIndex(p => p[2] >= 2.0), Lc = Lp.slice(i0), Rc = Rp.slice(i0);
    // حافّة مسنّنة بين Lc[0] و Rc[0]
    const zz = []; for (let k = 0; k <= 4; k++) { const u = k / 4, b = [Lc[0][0] + (Rc[0][0] - Lc[0][0]) * u, Lc[0][1] + (Rc[0][1] - Lc[0][1]) * u];
      const tg = [sm[i0 + 2][0] - sm[i0][0], sm[i0 + 2][1] - sm[i0][1]], tn = Math.hypot(...tg); zz.push(k % 2 ? [b[0] - tg[0] / tn * 26, b[1] - tg[1] / tn * 26] : b); }
    const dTip = 'M' + P2(Lc[0]) + curve(Lc) + curve(Rc.slice().reverse()) + zz.slice().reverse().map(p => 'L' + P2(p)).join('') + 'Z';
    return { d, dTip };
  }
  // عين كبيرة: بياض بيضاوي، قزحية عسلية بتدرّج، بؤبؤ، لمعتان؛ جفن بلون الفراء
  function eye(x, y, rx, ry, lx, ly, lid, fur) {
    const px = x + lx * rx * .3, py = y + ly * ry * .22;
    let o = `<ellipse cx="${f(x)}" cy="${f(y)}" rx="${f(rx)}" ry="${f(ry)}" fill="#fff" stroke="${C.ink}" stroke-width="4"/>`
      + `<ellipse cx="${f(px)}" cy="${f(py + ry * .08)}" rx="${f(rx * .74)}" ry="${f(ry * .76)}" fill="${C.eye}"/><ellipse cx="${f(px)}" cy="${f(py + ry * .28)}" rx="${f(rx * .6)}" ry="${f(ry * .38)}" fill="#e0a040" opacity=".7"/>`
      + `<ellipse cx="${f(px)}" cy="${f(py + ry * .05)}" rx="${f(rx * .38)}" ry="${f(ry * .44)}" fill="${C.nose}"/>`
      + `<circle cx="${f(px - rx * .28)}" cy="${f(py - ry * .3)}" r="${f(rx * .24)}" fill="#fff"/><circle cx="${f(px + rx * .25)}" cy="${f(py + ry * .3)}" r="${f(rx * .11)}" fill="#fff"/>`;
    if (lid > .02) { const top = y - ry - 3, bot = top + (2 * ry + 6) * lid;
      o += `<path d="M${f(x - rx - 3)},${f(top)} H${f(x + rx + 3)} V${f(bot)} Q${f(x)},${f(bot + ry * .3)} ${f(x - rx - 3)},${f(bot)}Z" fill="${fur}" stroke="${C.ink}" stroke-width="4"/>`; }
    return o;
  }
  const fluff = (x, y, s, dir) => `<path d="M${x},${y} l${-dir * 22 * s},${-10 * s} l${dir * 8 * s},${-10 * s} l${-dir * 20 * s},${-14 * s} l${dir * 14 * s},${-4 * s} l${-dir * 10 * s},${-16 * s} l${dir * 26 * s},${14 * s}" fill="${C.cream}" stroke="${C.ink}" stroke-width="4" stroke-linejoin="round"/>`;

  // ===== جانبي (يتجه لليمين محلياً) =====
  function side(P) {
    const H = P.head || {}, S = P.side || {}, by = S.by || 0, ft = S.feet || {};
    const hipB = [-78, -138 + by], hipF = [72, -138 + by];
    const leg = (hip, foot, bend, w, col) => { const [j, e] = ik(hip, foot, 68, 68, bend); return { j, e, d: `M${P2(hip)} L${P2(j)} L${P2(e)}`, w, c: col }; };
    const foot = (k, dx) => { const v = ft[k] || [0, 0]; return [dx + v[0], -10 + v[1]]; };
    const LB = { far: leg([hipB[0] + 16, hipB[1]], foot('fb', -64), -1, 34, C.furD), near: leg(hipB, foot('nb', -84), -1, 40, C.fur) };
    const LF = { far: leg([hipF[0] - 14, hipF[1]], foot('ff', 82), 1, 32, C.furD), near: leg(hipF, foot('nf', 66), 1, 38, C.fur) };
    const sock = (L, w) => { const m = [L.j[0] + (L.e[0] - L.j[0]) * .2, L.j[1] + (L.e[1] - L.j[1]) * .2]; return `<path d="M${P2(m)} L${P2(L.e)}" stroke="${C.dark}" stroke-width="${w}" stroke-linecap="round"/><ellipse cx="${f(L.e[0] + 8)}" cy="${f(L.e[1] + 4)}" rx="${f(w * .7)}" ry="${f(w * .38)}" fill="${C.dark}" stroke="${C.ink}" stroke-width="3.5"/>`; };
    const farLegs = [LB.far, LF.far].map(L => uni([L]) + sock(L, L.w)).join('');
    const b = by, torso = `M-128,${-168 + b} C-134,${-232 + b} -60,${-250 + b} 10,${-244 + b} C78,${-240 + b} 116,${-214 + b} 118,${-168 + b} C120,${-122 + b} 90,${-106 + b} 40,${-108 + b} L-70,${-108 + b} C-116,${-108 + b} -126,${-132 + b} -128,${-168 + b}Z`;
    const haunch = `M-140,${-160 + b} C-140,${-215 + b} -60,${-222 + b} -42,${-160 + b} C-36,${-118 + b} -70,${-100 + b} -100,${-104 + b} C-128,${-110 + b} -140,${-130 + b} -140,${-160 + b}Z`;
    const hx = 150 + (H.x || 0), hy = -292 + b + (H.y || 0);
    const chest = `M60,${-150 + b} C50,${-220 + b} 90,${-262 + b} ${hx - 20},${hy + 20} L${hx + 20},${hy + 50} C140,${-200 + b} 130,${-150 + b} 100,${-120 + b}Z`;
    const T = tailShape([-122, -186 + b], P.tail || [-48, 34, 42], 1, [66, 78, 74], [22, 58, 70, 52]);
    const body = uni([{ d: T.d }, { d: torso }, { d: haunch }, LB.near, LF.near, { d: chest }]);
    const details = `<path d="${T.dTip}" fill="${C.cream}"/>`
      + `<path d="M-60,${-110 + b} Q0,${-138 + b} 60,${-112 + b} Q20,${-104 + b} -50,${-106 + b}Z" fill="${C.cream}"/>`
      + `<path d="M92,${-238 + b} C130,${-246 + b} 140,${-190 + b} 122,${-140 + b} C110,${-128 + b} 96,${-150 + b} 92,${-180 + b} C88,${-205 + b} 86,${-228 + b} 92,${-238 + b}Z" fill="${C.cream}"/>`
      + `<path d="M-120,${-200 + b} C-90,${-225 + b} -40,${-232 + b} 20,${-228 + b}" stroke="${C.furL}" stroke-width="14" fill="none" stroke-linecap="round" opacity=".7"/>`
      + sock(LB.near, 40) + sock(LF.near, 38);
    // الرأس
    const mo = H.mo || 0;
    const ear = (bx, rot, front) => `<g transform="rotate(${f(rot)} ${f(bx + 10)} ${f(hy - 60)})"><path d="M${f(bx - 30)},${f(hy - 50)} Q${f(bx - 40)},${f(hy - 140)} ${f(bx - 10)},${f(hy - 190)} Q${f(bx + 30)},${f(hy - 140)} ${f(bx + 40)},${f(hy - 66)}Z" fill="${C.fur}" stroke="${C.ink}" stroke-width="${SW * 2}" stroke-linejoin="round"/>`
      + `<path d="M${f(bx - 28)},${f(hy - 140)} Q${f(bx - 22)},${f(hy - 168)} ${f(bx - 10)},${f(hy - 190)} Q${f(bx + 10)},${f(hy - 166)} ${f(bx + 20)},${f(hy - 140)} Q${f(bx - 4)},${f(hy - 130)} ${f(bx - 28)},${f(hy - 140)}Z" fill="${C.dark}"/>`
      + (front ? `<path d="M${f(bx - 16)},${f(hy - 62)} Q${f(bx - 22)},${f(hy - 118)} ${f(bx - 8)},${f(hy - 150)} Q${f(bx + 14)},${f(hy - 116)} ${f(bx + 24)},${f(hy - 70)}Z" fill="${C.cream}"/>` : '') + `</g>`;
    const skull = `M${hx - 86},${hy + 8} C${hx - 92},${hy - 70} ${hx - 20},${hy - 98} ${hx + 28},${hy - 86} C${hx + 62},${hy - 78} ${hx + 80},${hy - 50} ${hx + 92},${hy - 30} C${hx + 104},${hy - 18} ${hx + 118},${hy - 8} ${hx + 120},${hy + 8} Q${hx + 120},${hy + 22} ${hx + 100},${hy + 28} C${hx + 70},${hy + 44} ${hx + 20},${hy + 60} ${hx - 26},${hy + 56} C${hx - 62},${hy + 52} ${hx - 84},${hy + 34} ${hx - 86},${hy + 8}Z`;
    const cheek = `M${hx - 80},${hy + 24} C${hx - 40},${hy + 2} ${hx + 10},${hy + 2} ${hx + 50},${hy + 10} C${hx + 80},${hy + 14} ${hx + 100},${hy + 16} ${hx + 112},${hy + 20} C${hx + 80},${hy + 42} ${hx + 30},${hy + 58} ${hx - 20},${hy + 56} C${hx - 54},${hy + 52} ${hx - 74},${hy + 40} ${hx - 80},${hy + 24}Z`;
    const mouth = mo > .05 ? `<path d="M${hx + 52},${hy + 30} Q${hx + 76},${hy + 36 + 30 * mo} ${hx + 98},${hy + 28} Q${hx + 76},${hy + 34} ${hx + 52},${hy + 30}Z" fill="#7a2a24" stroke="${C.ink}" stroke-width="3.5" stroke-linejoin="round"/><ellipse cx="${hx + 76}" cy="${f(hy + 32 + 18 * mo)}" rx="12" ry="${f(5 * mo + 1)}" fill="#ef8a8a"/>`
      : `<path d="M${hx + 100},${hy + 26} Q${hx + 78},${hy + 44} ${hx + 54},${hy + 30}" stroke="${C.ink}" stroke-width="4.5" fill="none" stroke-linecap="round"/>`;
    const head = `<g transform="rotate(${f(H.tilt || 0)} ${f(hx)} ${f(hy + 40)})">${ear(hx - 66, -18 + (H.earR || 0), false)}`
      + `<path d="${skull}" fill="${C.fur}" stroke="${C.ink}" stroke-width="${SW * 2}" stroke-linejoin="round"/>`
      + `<path d="M${hx - 84},${hy - 6} l-26,-6 l16,-14 l-22,-12 l26,-4 l-10,-20 l26,12" fill="${C.fur}" stroke="${C.ink}" stroke-width="4" stroke-linejoin="round"/>`
      + `<path d="${cheek}" fill="${C.cream}"/>` + fluff(hx - 70, hy + 40, .9, 1) + ear(hx - 22, -4 + (H.earL || 0), true)
      + eye(hx + 34, hy - 18, 21, 27, H.lx ?? 1, H.ly || 0, H.lid || 0, C.fur)
      + `<path d="M${hx + 14},${hy - 56 - (H.brow || 0) * 8} Q${hx + 34},${hy - 66 - (H.brow || 0) * 10} ${hx + 54},${hy - 54}" stroke="${C.ink}" stroke-width="5" fill="none" stroke-linecap="round"/>`
      + `<ellipse cx="${hx + 118}" cy="${hy + 8}" rx="15" ry="12" fill="${C.nose}"/><ellipse cx="${hx + 113}" cy="${hy + 3}" rx="5" ry="3" fill="#fff" opacity=".65"/>` + mouth + `</g>`;
    const kn = P.knot || 0, nx = 112, ny = -232 + b;
    const scarf = `<path d="M${nx - 44},${ny - 8} Q${nx + 6},${ny + 14} ${nx + 50},${ny - 16} L${nx + 14},${ny + 64} Q${nx - 22},${ny + 34} ${nx - 44},${ny - 8}Z" fill="${C.scarf}" stroke="${C.ink}" stroke-width="5" stroke-linejoin="round"/>`
      + `<g transform="rotate(${f(kn)} ${nx - 40} ${ny - 6})"><path d="M${nx - 40},${ny - 6} q-36,-22 -48,4 q22,10 48,-4z M${nx - 40},${ny - 6} q-24,28 -8,44 q12,-20 8,-44z" fill="${C.scarf}" stroke="${C.ink}" stroke-width="4.5" stroke-linejoin="round"/><circle cx="${nx - 40}" cy="${ny - 6}" r="11" fill="${C.scarfD}" stroke="${C.ink}" stroke-width="4"/></g>`;
    return farLegs + body + details + scarf + head;
  }

  // ===== أمامي جالس =====
  function front(P) {
    const H = P.head || {}, F = P.front || {}, bo = F.bounce || 0;
    const T = tailShape([54, -46], P.tail || [14, 44, 52], -1, [70, 78, 70], [24, 56, 66, 48]);
    const torso = `M0,${-300 + bo} C-64,${-300 + bo} -92,${-210 + bo} -92,${-130} C-92,-56 -60,-14 0,-14 C60,-14 92,-56 92,-130 C92,${-210 + bo} 64,${-300 + bo} 0,${-300 + bo}Z`;
    const haunch = s => `M${s * 30},-20 C${s * 60},-8 ${s * 140},-10 ${s * 142},-70 C${s * 144},-130 ${s * 100},-150 ${s * 66},-140 C${s * 40},-130 ${s * 26},-70 ${s * 30},-20Z`;
    const body = uni([{ d: T.d }, { d: haunch(-1) }, { d: haunch(1) }, { d: torso }]);
    const bib = `<path d="M0,${-292 + bo} C-50,${-280 + bo} -62,${-200 + bo} -46,-130 C-34,-80 -12,-58 0,-46 C12,-58 34,-80 46,-130 C62,${-200 + bo} 50,${-280 + bo} 0,${-292 + bo}Z" fill="${C.cream}"/>`
      + `<path d="M-30,-150 l8,14 l6,-12 M10,-118 l8,14 l6,-12" stroke="#e8d4b8" stroke-width="4" fill="none" stroke-linecap="round"/>`;
    const tipT = `<path d="${T.dTip}" fill="${C.cream}"/>`;
    const hfeet = [-1, 1].map(s => `<ellipse cx="${s * 106}" cy="-12" rx="38" ry="17" fill="${C.dark}" stroke="${C.ink}" stroke-width="4"/>`).join('');
    const paw = (s, up) => { const sh = [s * 36, -190 + bo], a = (up || 0) * D, L1 = 92, L2 = 88;
      const e1 = [sh[0] + s * Math.sin(a) * L1, sh[1] + Math.cos(a) * L1], a2 = a * 1.15, e2 = [e1[0] + s * Math.sin(a2) * L2, Math.min(-16, e1[1] + Math.cos(a2) * L2)];
      const m = [e1[0] + (e2[0] - e1[0]) * .15, e1[1] + (e2[1] - e1[1]) * .15];
      return uni([{ d: `M${P2(sh)} L${P2(e1)} L${P2(e2)}`, w: 40 }]) + `<path d="M${P2(m)} L${P2(e2)}" stroke="${C.dark}" stroke-width="40" stroke-linecap="round"/>`
        + `<ellipse cx="${f(e2[0])}" cy="${f(e2[1] + 4)}" rx="25" ry="15" fill="${C.dark}" stroke="${C.ink}" stroke-width="3.5"/><path d="M${f(e2[0] - 8)},${f(e2[1] + 6)} v8 M${f(e2[0] + 8)},${f(e2[1] + 6)} v8" stroke="${C.ink}" stroke-width="3" stroke-linecap="round"/>`; };
    const hx = H.x || 0, hy = -392 + bo + (H.y || 0), mo = H.mo || 0;
    const ear = (s, rot) => `<g transform="rotate(${f(s * 6 + rot)} ${hx + s * 70} ${hy - 50})"><path d="M${hx + s * 104},${hy - 26} Q${hx + s * 118},${hy - 130} ${hx + s * 92},${hy - 188} Q${hx + s * 50},${hy - 140} ${hx + s * 28},${hy - 88}Z" fill="${C.fur}" stroke="${C.ink}" stroke-width="${SW * 2}" stroke-linejoin="round"/>`
      + `<path d="M${hx + s * 110},${hy - 136} Q${hx + s * 106},${hy - 166} ${hx + s * 92},${hy - 188} Q${hx + s * 70},${hy - 164} ${hx + s * 58},${hy - 146} Q${hx + s * 86},${hy - 130} ${hx + s * 110},${hy - 136}Z" fill="${C.dark}"/>`
      + `<path d="M${hx + s * 92},${hy - 50} Q${hx + s * 100},${hy - 116} ${hx + s * 88},${hy - 152} Q${hx + s * 62},${hy - 118} ${hx + s * 46},${hy - 84}Z" fill="${C.cream}"/></g>`;
    const face = `M${hx},${hy - 100} C${hx + 62},${hy - 100} ${hx + 108},${hy - 62} ${hx + 112},${hy - 6} L${hx + 142},${hy + 34} L${hx + 106},${hy + 38} L${hx + 120},${hy + 64} L${hx + 72},${hy + 66} C${hx + 50},${hy + 94} ${hx + 22},${hy + 104} ${hx},${hy + 104} C${hx - 22},${hy + 104} ${hx - 50},${hy + 94} ${hx - 72},${hy + 66} L${hx - 120},${hy + 64} L${hx - 106},${hy + 38} L${hx - 142},${hy + 34} L${hx - 112},${hy - 6} C${hx - 108},${hy - 62} ${hx - 62},${hy - 100} ${hx},${hy - 100}Z`;
    const muzzle = `M${hx - 136},${hy + 34} C${hx - 96},${hy + 14} ${hx - 50},${hy + 10} ${hx - 20},${hy + 24} C${hx - 8},${hy + 18} ${hx + 8},${hy + 18} ${hx + 20},${hy + 24} C${hx + 50},${hy + 10} ${hx + 96},${hy + 14} ${hx + 136},${hy + 34} L${hx + 104},${hy + 40} L${hx + 116},${hy + 62} L${hx + 70},${hy + 64} C${hx + 48},${hy + 92} ${hx + 22},${hy + 100} ${hx},${hy + 100} C${hx - 22},${hy + 100} ${hx - 48},${hy + 92} ${hx - 70},${hy + 64} L${hx - 116},${hy + 62} L${hx - 104},${hy + 40}Z`;
    const mouth = mo > .05 ? `<path d="M${hx - 24},${hy + 56} Q${hx},${hy + 60 + 40 * mo} ${hx + 24},${hy + 56} Q${hx},${hy + 64} ${hx - 24},${hy + 56}Z" fill="#7a2a24" stroke="${C.ink}" stroke-width="4" stroke-linejoin="round"/><ellipse cx="${hx}" cy="${f(hy + 62 + 22 * mo)}" rx="12" ry="${f(6 * mo + 1)}" fill="#ef8a8a"/>`
      : `<path d="M${hx},${hy + 46} v8 M${hx - 26},${hy + 52} Q${hx - 13},${hy + 66} ${hx},${hy + 54} Q${hx + 13},${hy + 66} ${hx + 26},${hy + 52}" stroke="${C.ink}" stroke-width="4.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`;
    const head = `<g transform="rotate(${f(H.tilt || 0)} ${hx} ${hy + 90})">${ear(-1, -(H.earL || 0))}${ear(1, H.earR || 0)}`
      + `<path d="${face}" fill="${C.fur}" stroke="${C.ink}" stroke-width="${SW * 2}" stroke-linejoin="round"/>`
      + `<path d="M${hx - 16},${hy - 98} l8,-16 l8,12 l10,-14 l6,18" fill="${C.fur}" stroke="${C.ink}" stroke-width="4" stroke-linejoin="round"/>`
      + `<path d="${muzzle}" fill="${C.cream}"/>`
      + eye(hx - 44, hy - 8, 24, 30, H.lx || 0, H.ly || 0, H.lid || 0, C.fur) + eye(hx + 44, hy - 8, 24, 30, H.lx || 0, H.ly || 0, H.lid || 0, C.fur)
      + [-1, 1].map(s => `<path d="M${hx + s * 24},${hy - 52 - (H.brow || 0) * 8} Q${hx + s * 44},${hy - 64 - (H.brow || 0) * 10} ${hx + s * 66},${hy - 50}" stroke="${C.ink}" stroke-width="5" fill="none" stroke-linecap="round"/>`).join('')
      + `<path d="M${hx - 17},${hy + 32} Q${hx},${hy + 26} ${hx + 17},${hy + 32} Q${hx + 14},${hy + 46} ${hx},${hy + 48} Q${hx - 14},${hy + 46} ${hx - 17},${hy + 32}Z" fill="${C.nose}"/><ellipse cx="${hx - 5}" cy="${hy + 33}" rx="6" ry="3" fill="#fff" opacity=".65"/>`
      + [-1, 1].map(s => `<ellipse cx="${hx + s * 76}" cy="${hy + 34}" rx="14" ry="8" fill="#ff9a8a" opacity=".45"/>`).join('') + mouth + `</g>`;
    const kn = P.knot || 0, ny = -300 + bo;
    const scarf = `<path d="M-74,${ny} Q0,${ny + 28} 74,${ny} L0,${ny + 92}Z" fill="${C.scarf}" stroke="${C.ink}" stroke-width="5" stroke-linejoin="round"/>`
      + `<g transform="rotate(${f(kn)} 64 ${ny + 2})"><path d="M64,${ny + 2} q38,-28 56,0 q-26,12 -56,0z M64,${ny + 2} q32,20 28,50 q-22,-20 -28,-50z" fill="${C.scarf}" stroke="${C.ink}" stroke-width="4.5" stroke-linejoin="round"/><circle cx="64" cy="${ny + 2}" r="13" fill="${C.scarfD}" stroke="${C.ink}" stroke-width="4"/></g>`;
    return body + tipT + bib + hfeet + paw(-1, F.pawL) + paw(1, F.pawR) + scarf + head;
  }
  function draw(P) {
    const s = P.s || 1, face = P.face || 1, sq = P.sq || 1;
    const inner = P.mode === 'front' ? front(P) : side(P);
    return `<g transform="translate(${f(P.x)},${f(P.y)}) rotate(${f(P.rot || 0)}) scale(${f(s * face * (2 - sq) * 1000) / 1000},${f(s * sq * 1000) / 1000})">${inner}</g>`;
  }
  window.Falfoul = { draw, DEFS, C };
})();
