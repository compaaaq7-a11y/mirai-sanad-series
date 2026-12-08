// فلفول — الثعلب الفضولي (مرجعه: .claude/skills/falfoul-motion/assets/falfoul.png)
// ريغ متجهي (SVG) بلا فواصل (seamless-rigging): كل الكتل تُرسم مرتين — تمريرة حبر ثم تمريرة تعبئة — فيتّحد الجسم والقوائم والعنق والذيل.
// وضعان: 'side' على الأربع من الجانب (IK للقوائم: مشي/ركض/قفز) و'front' جالس من الأمام (غناء، تلويح بالكفّ، رقص).
// الاستعمال: Falfoul.draw(P) يعيد <g>.  P = { x, y, s, face(1 يمين/-1 يسار), mode, rot, sq,
//   head:{tilt, lx, ly, lid, mo(0..1 فتح الفم), brow, earL, earR, x, y},
//   side:{by, feet:{fb,nb,ff,nf:[dx,dy]}},  front:{pawL, pawR (زاوية رفع الكفّ بالدرجات), bounce},
//   tail:[a1,a2,a3] (درجات؛ 0 = أفقي للخلف، الموجب للأعلى), knot }
(function () {
  const C = { fur: '#D56B34', furD: '#B9572A', cream: '#FFF0D9', dark: '#42302D', ink: '#3A2622', scarf: '#337C78', scarfD: '#28625F', eye: '#B8741E', nose: '#2E201D' };
  const SW = 4, f = n => Math.round(n * 10) / 10, D = Math.PI / 180;
  const DEFS = '';
  // تمريرتان: حبر ثم تعبئة (q.w = مسار مخطوط بعرض w، وإلا شكل مملوء)
  function uni(parts) {
    const o = parts.map(q => q.w ? `<path d="${q.d}" fill="none" stroke="${C.ink}" stroke-width="${f(q.w + SW * 2)}" stroke-linecap="round" stroke-linejoin="round"/>`
      : `<path d="${q.d}" fill="${C.ink}" stroke="${C.ink}" stroke-width="${SW * 2}" stroke-linejoin="round"/>`).join('');
    const fl = parts.map(q => q.w ? `<path d="${q.d}" fill="none" stroke="${q.c || C.fur}" stroke-width="${f(q.w)}" stroke-linecap="round" stroke-linejoin="round"/>`
      : `<path d="${q.d}" fill="${q.c || C.fur}"/>`).join('');
    return o + fl;
  }
  const P2 = p => `${f(p[0])},${f(p[1])}`;
  // IK لطرف بقطعتين: الورك h، القدم t، طولان a,b، اتجاه انثناء bend (+1/-1)
  function ik(h, t, a, b, bend) {
    let dx = t[0] - h[0], dy = t[1] - h[1], d = Math.hypot(dx, dy); const dm = Math.min(d, a + b - .5); if (d > dm) { dx *= dm / d; dy *= dm / d; d = dm; }
    const ang = Math.atan2(dy, dx), k = Math.acos(Math.max(-1, Math.min(1, (a * a + d * d - b * b) / (2 * a * d))));
    const j = [h[0] + a * Math.cos(ang + bend * k), h[1] + a * Math.sin(ang + bend * k)];
    return [j, [h[0] + dx, h[1] + dy]];
  }
  // ذيل كثيف مستدق: سلسلة ثلاث قطع، يُعاد مضلّع ناعم + طرف عاجي متعرّج
  function tailShape(root, A, dir, L = [72, 80, 76], W = [26, 62, 74, 56]) {
    const pts = [root]; let a = 0;
    A.forEach((d, i) => { a += d * D; const p = pts[pts.length - 1]; pts.push([p[0] - dir * L[i] * Math.cos(a), p[1] - L[i] * Math.sin(a)]); });
    // نقاط وسيطة ناعمة
    const sm = []; for (let i = 0; i < pts.length - 1; i++) for (let k = 0; k < 4; k++) { const u = k / 4; sm.push([pts[i][0] + (pts[i + 1][0] - pts[i][0]) * u, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * u, i + u]); }
    sm.push([...pts[pts.length - 1], 3]);
    const wAt = s => { const i = Math.min(2, Math.floor(s)), u = s - i; return W[i] + (W[i + 1] - W[i]) * u; };
    const L1 = [], R1 = [];
    sm.forEach((p, i) => { const q = sm[Math.min(sm.length - 1, i + 1)], r = sm[Math.max(0, i - 1)], tx = q[0] - r[0], ty = q[1] - r[1], n = Math.hypot(tx, ty) || 1, w = p[2] >= 2.75 ? wAt(p[2]) * (1 - (p[2] - 2.75) * 3.2) : wAt(p[2]);
      L1.push([p[0] - ty / n * w, p[1] + tx / n * w]); R1.push([p[0] + ty / n * w, p[1] - tx / n * w]); });
    const tip = sm[sm.length - 1], tipX = [tip[0] + (tip[0] - sm[sm.length - 2][0]) * 1.2, tip[1] + (tip[1] - sm[sm.length - 2][1]) * 1.2];
    const poly = ps => { let o = 'M' + P2(ps[0]); for (let i = 1; i < ps.length - 1; i++) o += `Q${P2(ps[i])} ${P2([(ps[i][0] + ps[i + 1][0]) / 2, (ps[i][1] + ps[i + 1][1]) / 2])}`; return o + 'L' + P2(ps[ps.length - 1]); };
    const d = poly(L1) + `Q${P2(tipX)} ${P2(R1[R1.length - 1])}` + poly(R1.slice().reverse()).replace('M', 'L') + 'Z';
    // الطرف العاجي: من 2.05 فما بعد، حافّة متعرّجة
    const i0 = sm.findIndex(p => p[2] >= 2.05), Lc = L1.slice(i0), Rc = R1.slice(i0), m0 = [(Lc[0][0] + Rc[0][0]) / 2, (Lc[0][1] + Rc[0][1]) / 2];
    const zig = [Lc[0], [m0[0] * .6 + Lc[0][0] * .4 + (tip[0] - m0[0]) * .16, m0[1] * .6 + Lc[0][1] * .4 + (tip[1] - m0[1]) * .16], m0, [m0[0] * .6 + Rc[0][0] * .4 + (tip[0] - m0[0]) * .2, m0[1] * .6 + Rc[0][1] * .4 + (tip[1] - m0[1]) * .2], Rc[0]];
    const dTip = poly(Lc) + `Q${P2(tipX)} ${P2(Rc[Rc.length - 1])}` + poly(Rc.slice().reverse()).replace('M', 'L') + poly(zig.slice().reverse()).replace('M', 'L') + 'Z';
    return { d, dTip };
  }
  function eye(x, y, r, lx, ly, lid, dir) {
    const px = x + lx * r * .35 * dir, py = y + ly * r * .3;
    let o = `<ellipse cx="${f(x)}" cy="${f(y)}" rx="${f(r * .82)}" ry="${f(r)}" fill="#fff" stroke="${C.ink}" stroke-width="3.5"/>`
      + `<circle cx="${f(px)}" cy="${f(py)}" r="${f(r * .6)}" fill="${C.eye}"/><circle cx="${f(px)}" cy="${f(py)}" r="${f(r * .32)}" fill="${C.nose}"/><circle cx="${f(px - r * .18)}" cy="${f(py - r * .22)}" r="${f(r * .15)}" fill="#fff"/>`;
    if (lid > .02) o += `<path d="M${f(x - r * .9)},${f(y - r * 1.05)} H${f(x + r * .9)} V${f(y - r * 1.05 + 2.1 * r * lid)} Q${f(x)},${f(y - r * 1.05 + 2.1 * r * lid + r * .25)} ${f(x - r * .9)},${f(y - r * 1.05 + 2.1 * r * lid)}Z" fill="${C.fur}" stroke="${C.ink}" stroke-width="3.5"/>`;
    return o;
  }
  // ===== جانبي (يتجه لليمين محلياً) =====
  function side(P) {
    const H = P.head || {}, S = P.side || {}, by = S.by ?? -232, ft = S.feet || {};
    const hipB = [-100, by + 10], hipF = [92, by + 6], ground = 0;
    const leg = (hip, foot, bend, w, col) => { const [j, e] = ik(hip, foot, 112, 112, bend); return { j, e, d: `M${P2(hip)} L${P2(j)} L${P2(e)}`, w, c: col }; };
    const foot = (k, dx) => { const v = ft[k] || [0, 0]; return [dx + v[0], ground - 14 + v[1]]; };
    const LB = { far: leg([hipB[0] + 14, hipB[1]], foot('fb', -96), -1, 44, C.furD), near: leg(hipB, foot('nb', -116), -1, 50, C.fur) };
    const LF = { far: leg([hipF[0] - 12, hipF[1]], foot('ff', 104), 1, 42, C.furD), near: leg(hipF, foot('nf', 84), 1, 48, C.fur) };
    const sock = (L, w) => { const a = L.j, b = L.e, m = [a[0] + (b[0] - a[0]) * .3, a[1] + (b[1] - a[1]) * .3]; return `<path d="M${P2(m)} L${P2(b)}" stroke="${C.dark}" stroke-width="${w}" stroke-linecap="round"/><ellipse cx="${f(b[0] + 10)}" cy="${f(b[1] + 4)}" rx="${f(w * .62)}" ry="${f(w * .34)}" fill="${C.dark}" stroke="${C.ink}" stroke-width="3"/>`; };
    const farLegs = [LB.far, LF.far].map(L => uni([L]) + sock(L, L.w)).join('');
    // الجذع
    const tb = by;
    const torso = `M-148,${tb + 6} C-160,${tb - 78} -60,${tb - 104} 40,${tb - 96} C122,${tb - 90} 152,${tb - 60} 150,${tb - 6} C148,${tb + 52} 100,${tb + 62} 40,${tb + 58} L-92,${tb + 58} C-140,${tb + 56} -146,${tb + 34} -148,${tb + 6}Z`;
    const hx = 150 + (H.x || 0), hy = tb - 150 + (H.y || 0), tilt = H.tilt || 0;
    const neck = { d: `M100,${tb - 40} L${hx - 18},${hy + 40}`, w: 96, c: C.fur };
    const T = tailShape([-138, tb - 22], P.tail || [-58, 30, 32], 1);
    const body = uni([{ d: T.d }, { d: torso }, LB.near, LF.near, neck]);
    const details = `<path d="${T.dTip}" fill="${C.cream}"/>`
      + `<path d="M-70,${tb + 52} Q-10,${tb + 20} 70,${tb + 40} Q40,${tb + 58} -60,${tb + 58}Z" fill="${C.cream}" opacity=".95"/>`   // بطن
      + `<path d="M110,${tb - 30} Q150,${tb - 50} 162,${tb - 10} Q150,${tb + 46} 112,${tb + 52} Q96,${tb + 10} 110,${tb - 30}Z" fill="${C.cream}"/>`    // صدر
      + sock(LB.near, 50) + sock(LF.near, 48);
    // الرأس (مجموعة بميلان)
    const earB = H.earR || 0, earF = H.earL || 0, mo = H.mo || 0;
    const ear = (bx, rot, front) => `<g transform="rotate(${f(rot)} ${f(bx)} ${f(hy - 50)})"><path d="M${f(bx - 38)},${f(hy - 40)} L${f(bx - 8)},${f(hy - 160)} L${f(bx + 34)},${f(hy - 44)}Z" fill="${C.fur}" stroke="${C.ink}" stroke-width="${SW * 2 - 1}" stroke-linejoin="round"/>`
      + `<path d="M${f(bx - 22)},${f(hy - 110)} L${f(bx - 8)},${f(hy - 160)} L${f(bx + 14)},${f(hy - 104)} Q${f(bx - 4)},${f(hy - 94)} ${f(bx - 22)},${f(hy - 110)}Z" fill="${C.dark}"/>`
      + (front ? `<path d="M${f(bx - 20)},${f(hy - 52)} L${f(bx - 7)},${f(hy - 126)} L${f(bx + 18)},${f(hy - 54)}Z" fill="${C.cream}"/>` : '') + `</g>`;
    const skull = `M${hx - 78},${hy + 6} C${hx - 86},${hy - 70} ${hx + 6},${hy - 98} ${hx + 50},${hy - 58} C${hx + 72},${hy - 34} ${hx + 88},${hy - 4} ${hx + 116},${hy + 14} Q${hx + 130},${hy + 30} ${hx + 110},${hy + 40} C${hx + 84},${hy + 60} ${hx + 20},${hy + 74} ${hx - 30},${hy + 60} C${hx - 64},${hy + 50} ${hx - 76},${hy + 30} ${hx - 78},${hy + 6}Z`;
    const cheek = `M${hx - 70},${hy + 26} Q${hx - 20},${hy + 8} ${hx + 40},${hy + 18} Q${hx + 80},${hy + 22} ${hx + 112},${hy + 30} Q${hx + 90},${hy + 62} ${hx + 20},${hy + 72} Q${hx - 40},${hy + 66} ${hx - 70},${hy + 26}Z`;
    const mouth = mo > .05 ? `<path d="M${hx + 52},${hy + 40} Q${hx + 82},${hy + 44 + 34 * mo} ${hx + 104},${hy + 38} Z" fill="#7a2a24" stroke="${C.ink}" stroke-width="3.5" stroke-linejoin="round"/><path d="M${hx + 66},${hy + 46 + 14 * mo} Q${hx + 80},${hy + 40 + 16 * mo} ${hx + 94},${hy + 46 + 12 * mo}" stroke="#e98a8a" stroke-width="8" fill="none" stroke-linecap="round"/>`
      : `<path d="M${hx + 100},${hy + 40} Q${hx + 74},${hy + 58} ${hx + 48},${hy + 40}" stroke="${C.ink}" stroke-width="4" fill="none" stroke-linecap="round"/>`;
    const head = `<g transform="rotate(${f(tilt)} ${f(hx)} ${f(hy + 40)})">${ear(hx - 62, -14 + earB, false)}`
      + `<path d="${skull}" fill="${C.fur}" stroke="${C.ink}" stroke-width="${SW * 2}" stroke-linejoin="round"/>`
      + `<path d="M${hx - 70},${hy - 10} l-24,-14 l20,-2 l-14,-22 l26,10 l0,-24 l18,22" fill="${C.fur}" stroke="${C.ink}" stroke-width="3.5" stroke-linejoin="round"/>`   // خصلة الوجنة
      + `<path d="${cheek}" fill="${C.cream}"/>${ear(hx - 22, -4 + earF, true)}`
      + eye(hx + 34, hy - 14, 22, H.lx ?? 1, H.ly || 0, H.lid || 0, 1)
      + `<path d="M${hx + 18},${hy - 46 - (H.brow || 0) * 8} Q${hx + 36},${hy - 56 - (H.brow || 0) * 10} ${hx + 54},${hy - 44}" stroke="${C.ink}" stroke-width="4.5" fill="none" stroke-linecap="round"/>`
      + `<ellipse cx="${hx + 117}" cy="${hy + 20}" rx="15" ry="12" fill="${C.nose}"/><ellipse cx="${hx + 113}" cy="${hy + 15}" rx="5" ry="3" fill="#fff" opacity=".6"/>` + mouth + `</g>`;
    // المنديل
    const kn = P.knot || 0, nx = 104, ny = tb - 66;
    const scarf = `<path d="M${nx - 52},${ny - 6} Q${nx + 6},${ny + 14} ${nx + 58},${ny - 14} L${nx + 8},${ny + 76} Q${nx - 30},${ny + 40} ${nx - 52},${ny - 6}Z" fill="${C.scarf}" stroke="${C.ink}" stroke-width="5" stroke-linejoin="round"/>`
      + `<g transform="rotate(${f(kn)} ${nx - 46} ${ny - 4})"><path d="M${nx - 46},${ny - 4} q-40,-24 -52,4 q24,10 52,-4z M${nx - 46},${ny - 4} q-26,30 -10,48 q14,-22 10,-48z" fill="${C.scarf}" stroke="${C.ink}" stroke-width="4.5" stroke-linejoin="round"/><circle cx="${nx - 46}" cy="${ny - 4}" r="12" fill="${C.scarfD}" stroke="${C.ink}" stroke-width="4"/></g>`;
    return farLegs + body + details + scarf + head;
  }
  // ===== أمامي جالس =====
  function front(P) {
    const H = P.head || {}, F = P.front || {}, b = F.bounce || 0, cy = -250 - b;
    const T = tailShape([80, -40], P.tail || [24, 48, 52], -1, [76, 84, 74], [26, 56, 64, 46]);
    const torso = `M-78,${cy - 90} C-110,${cy - 10} -120,${cy + 120} -96,${cy + 200 + b} L96,${cy + 200 + b} C120,${cy + 120} 110,${cy - 10} 78,${cy - 90} Q0,${cy - 120} -78,${cy - 90}Z`;
    const haunch = s => `M${s * 60},${-30} C${s * 150},${-40} ${s * 160},${-170} ${s * 90},${-200} C${s * 50},${-210} ${s * 30},${-120} ${s * 40},${-30}Z`;
    const paw = (s, up) => { const sh = [s * 48, cy + 10], a = (up || 0) * D, L1 = 112, L2 = 112;
      const e1 = [sh[0] + s * Math.sin(a) * L1, sh[1] + Math.cos(a) * L1], a2 = a * 1.25, e2 = [e1[0] + s * Math.sin(a2) * L2, e1[1] + Math.cos(a2) * L2];
      return { L: { d: `M${P2(sh)} L${P2(e1)} L${P2(e2)}`, w: 46 }, e1, e2 }; };
    const pl = paw(-1, F.pawL), pr = paw(1, F.pawR);
    const body = uni([{ d: T.d }, { d: haunch(-1) }, { d: haunch(1) }, { d: torso }]);
    const sock = p => { const m = [p.e1[0] + (p.e2[0] - p.e1[0]) * .2, p.e1[1] + (p.e2[1] - p.e1[1]) * .2]; return `<path d="M${P2(m)} L${P2(p.e2)}" stroke="${C.dark}" stroke-width="46" stroke-linecap="round"/><ellipse cx="${f(p.e2[0])}" cy="${f(p.e2[1] + 8)}" rx="30" ry="18" fill="${C.dark}" stroke="${C.ink}" stroke-width="3"/>`; };
    const feet = [-1, 1].map(s => `<ellipse cx="${s * 108}" cy="-12" rx="32" ry="16" fill="${C.dark}" stroke="${C.ink}" stroke-width="3.5"/>`).join('');
    const chest = `<path d="M-52,${cy - 70} Q0,${cy - 40} 52,${cy - 70} Q60,${cy + 60} 0,${cy + 170} Q-60,${cy + 60} -52,${cy - 70}Z" fill="${C.cream}"/>`;
    const hx = H.x || 0, hy = cy - 170 + (H.y || 0), mo = H.mo || 0;
    const ear = (s, rot) => `<g transform="rotate(${f(s * 8 + rot)} ${hx + s * 60} ${hy - 50})"><path d="M${hx + s * 28},${hy - 60} L${hx + s * 82},${hy - 200} L${hx + s * 112},${hy - 40}Z" fill="${C.fur}" stroke="${C.ink}" stroke-width="7" stroke-linejoin="round"/><path d="M${hx + s * 64},${hy - 150} L${hx + s * 82},${hy - 200} L${hx + s * 96},${hy - 140}Z" fill="${C.dark}"/><path d="M${hx + s * 48},${hy - 66} L${hx + s * 80},${hy - 160} L${hx + s * 98},${hy - 60}Z" fill="${C.cream}"/></g>`;
    const face = `M${hx - 104},${hy + 10} C${hx - 110},${hy - 70} ${hx - 50},${hy - 100} ${hx},${hy - 100} C${hx + 50},${hy - 100} ${hx + 110},${hy - 70} ${hx + 104},${hy + 10} L${hx + 128},${hy + 34} L${hx + 70},${hy + 56} Q${hx},${hy + 100} ${hx - 70},${hy + 56} L${hx - 128},${hy + 34}Z`;
    const muzzle = `M${hx - 118},${hy + 32} Q${hx - 60},${hy + 6} ${hx - 26},${hy + 14} Q${hx},${hy + 4} ${hx + 26},${hy + 14} Q${hx + 60},${hy + 6} ${hx + 118},${hy + 32} L${hx + 66},${hy + 54} Q${hx},${hy + 96} ${hx - 66},${hy + 54}Z`;
    const mouth = mo > .05 ? `<path d="M${hx - 26},${hy + 46} Q${hx},${hy + 52 + 40 * mo} ${hx + 26},${hy + 46} Q${hx},${hy + 54} ${hx - 26},${hy + 46}Z" fill="#7a2a24" stroke="${C.ink}" stroke-width="3.5"/>`
      : `<path d="M${hx - 30},${hy + 44} Q${hx - 14},${hy + 58} ${hx},${hy + 44} Q${hx + 14},${hy + 58} ${hx + 30},${hy + 44}" stroke="${C.ink}" stroke-width="4" fill="none" stroke-linecap="round"/>`;
    const head = `<g transform="rotate(${f(H.tilt || 0)} ${hx} ${hy + 60})">${ear(-1, -(H.earL || 0))}${ear(1, H.earR || 0)}<path d="${face}" fill="${C.fur}" stroke="${C.ink}" stroke-width="8" stroke-linejoin="round"/><path d="${muzzle}" fill="${C.cream}"/>`
      + eye(hx - 40, hy - 18, 22, H.lx || 0, H.ly || 0, H.lid || 0, 1) + eye(hx + 40, hy - 18, 22, H.lx || 0, H.ly || 0, H.lid || 0, 1)
      + [-1, 1].map(s => `<path d="M${hx + s * 22},${hy - 50 - (H.brow || 0) * 8} Q${hx + s * 40},${hy - 60 - (H.brow || 0) * 10} ${hx + s * 60},${hy - 48}" stroke="${C.ink}" stroke-width="4.5" fill="none" stroke-linecap="round"/>`).join('')
      + `<ellipse cx="${hx}" cy="${hy + 26}" rx="17" ry="12" fill="${C.nose}"/><ellipse cx="${hx - 5}" cy="${hy + 21}" rx="5" ry="3" fill="#fff" opacity=".6"/>` + mouth + `</g>`;
    const kn = P.knot || 0, ny = cy - 92;
    const scarf = `<path d="M-74,${ny} Q0,${ny + 26} 74,${ny} L0,${ny + 96}Z" fill="${C.scarf}" stroke="${C.ink}" stroke-width="5" stroke-linejoin="round"/><g transform="rotate(${f(kn)} 66 ${ny})"><path d="M66,${ny} q40,-28 58,0 q-28,12 -58,0z M66,${ny} q34,22 30,52 q-24,-20 -30,-52z" fill="${C.scarf}" stroke="${C.ink}" stroke-width="4.5" stroke-linejoin="round"/><circle cx="66" cy="${ny}" r="13" fill="${C.scarfD}" stroke="${C.ink}" stroke-width="4"/></g>`;
    return body + chest + feet + uni([pl.L]) + sock(pl) + uni([pr.L]) + sock(pr) + scarf + head;
  }
  function draw(P) {
    const s = P.s || 1, face = P.face || 1, sq = P.sq || 1;
    const inner = P.mode === 'front' ? front(P) : side(P);
    return `<g transform="translate(${f(P.x)},${f(P.y)}) rotate(${f(P.rot || 0)}) scale(${f(s * face * (2 - sq) * 1000) / 1000},${f(s * sq * 1000) / 1000})">${inner}</g>`;
  }
  window.Falfoul = { draw, DEFS, C };
})();
