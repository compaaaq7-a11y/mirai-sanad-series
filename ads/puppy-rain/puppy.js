// «الجرو والمطر» — شورت سند وميراي بالأسلوب رقم 6 (لبّاد)، 48 ث، 1080×1920.
// seek(t) حتمي، يُرسم «على اثنين» (12 رسمة/ث) لإحساس دمى اللبّاد (ستوب موشن).
// الخلفيات الثابتة تُخبز مرة واحدة صوراً (BAKED) ثم يُرسم فوقها المتحرّك فقط.
(() => {
  const DUR = 48, FPS = 12, W = 1080, H = 1920;
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), lerp = (a, b, k) => a + (b - a) * k, seg = (t, a, b) => clamp((t - a) / (b - a));
  const sm = k => k * k * (3 - 2 * k), eob = k => { const c = 1.9; k = clamp(k); return 1 + (c + 1) * Math.pow(k - 1, 3) + c * Math.pow(k - 1, 2); };
  const rnd = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const f1 = x => (+x).toFixed(1), $ = id => document.getElementById(id);
  const hx = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  const mix = (a, b, k) => '#' + hx(a).map((v, i) => Math.round(v + (hx(b)[i] - v) * k).toString(16).padStart(2, '0')).join('');
  let UID = 0, DEFS = [];

  // ===== رسم لبّادي عام: تظليل منفوخ داخل قناع الشكل + غرز بيضاء متقطعة =====
  const shp = (p, fill, ex = '') => p.circ ? `<g fill="${fill}" ${ex}>${p.circ.map(([x, y, r]) => `<circle cx="${f1(x)}" cy="${f1(y)}" r="${r}"/>`).join('')}</g>`
    : p.ell ? `<g fill="${fill}" ${ex}>${p.ell.map(([x, y, rx, ry, a]) => `<ellipse cx="${f1(x)}" cy="${f1(y)}" rx="${rx}" ry="${ry}" transform="rotate(${a || 0} ${f1(x)} ${f1(y)})"/>`).join('')}</g>`
    : p.w ? `<path d="${p.d}" fill="none" stroke="${fill}" stroke-width="${p.w}" stroke-linecap="round" stroke-linejoin="round" ${ex}/>` : `<path d="${p.d}" fill="${fill}" ${ex}/>`;
  function felt(p) {
    const base = p.c, dark = mix(base, '#3a1f2a', .3), hi = mix(base, '#ffffff', .45), id = 'm' + (UID++);
    DEFS.push(`<mask id="${id}" maskUnits="userSpaceOnUse" x="-3000" y="-3000" width="6000" height="6000">${shp(p, '#fff')}</mask>`);
    let g = `<g mask="url(#${id})">${shp(p, dark)}${shp(p, base, 'transform="translate(-9 -8)" filter="url(#b8)"')}${shp(p, hi, 'transform="translate(-26 -24)" filter="url(#b18)" opacity=".35"')}`;
    for (const d of p.deco || []) g += `<path d="${d.d}" fill="none" stroke="${mix(d.c, base, .3)}" stroke-width="${d.w}" opacity="${d.op || .7}" stroke-linecap="round"/>`;
    g += '</g>';
    if (p.stitch !== false && !p.flat) g += p.w ? '' : `<g class="st">${shp(p, 'none')}</g>`;
    return g;
  }
  const stitchPass = root => root.querySelectorAll('.st').forEach(g => { const el = g.firstElementChild; let b; try { b = el.getBBox(); } catch (e) { g.remove(); return; }
    if (b.width < 40 || b.height < 30) { g.remove(); return; } const cx = b.x + b.width / 2, cy = b.y + b.height / 2, kx = (b.width - 18) / b.width, ky = (b.height - 18) / b.height;
    el.setAttribute('fill', 'none'); el.querySelectorAll('circle,ellipse').forEach(c => c.setAttribute('fill', 'none'));
    g.setAttribute('fill', 'none'); g.setAttribute('stroke', '#fffaf0'); g.setAttribute('stroke-width', '3.5'); g.setAttribute('stroke-dasharray', '11 8'); g.setAttribute('opacity', '.7');
    el.setAttribute('transform', `translate(${cx} ${cy}) scale(${kx} ${ky}) translate(${-cx} ${-cy})`); });

  // ===== الشخصيات (أشكال v3 الرسمية، بمفاصل) =====
  const PAL = { skinS: '#efbf98', skinM: '#f8d8c3', hairS: '#6a4128', hairM: '#7b5033', plaid: '#f6f1e8', vest: '#dcc49c', pants: '#7b4b2b', shoe: '#f8f5ef', card: '#f1e6d0', hood: '#e8dbc1', btn: '#4a2c1a', legs: '#4b4b55', bead: '#ffd23f', gold: '#e8b23a', teddy: '#a87442', teddyL: '#dcae74', iris: '#6b3a1c', brow: '#5a3520', mouth: '#8e2b33', tongue: '#ff7d8c', pink: '#ff8fb0', blush: '#ff9aa2', bagS: '#4f86c6', bagM: '#e8708e', umb: '#ffd23f' };
  const plaidDeco = (x0, y0, x1, y1) => { let a = '', b = ''; for (let x = x0; x < x1; x += 26) { a += `M${x} ${y0}V${y1}`; b += `M${x + 13} ${y0}V${y1}`; } for (let y = y0; y < y1; y += 26) { a += `M${x0} ${y}H${x1}`; b += `M${x0} ${y + 13}H${x1}`; } return [{ d: a, c: '#6b5a4c', w: 3 }, { d: b, c: '#b9ab9c', w: 1.5 }]; };
  const vl = (x0, x1, y0, y1, st, c, w) => ({ d: [...Array(Math.ceil((x1 - x0) / st) + 1)].map((_, i) => `M${x0 + i * st} ${y0}V${y1}`).join(''), c, w, op: .5 });
  const thru = (a, k, b) => [2 * k[0] - (a[0] + b[0]) / 2, 2 * k[1] - (a[1] + b[1]) / 2];   // نقطة تحكم تمرّ بالمفصل
  const limb = (a, k, b) => { const c = thru(a, k, b); return `M${f1(a[0])} ${f1(a[1])} Q ${f1(c[0])} ${f1(c[1])} ${f1(b[0])} ${f1(b[1])}`; };

  function face(who, P) {
    const S = who === 'S', ex = S ? 62 : 58, ey = S ? -846 : -838, ew = S ? 35 : 37, eh = S ? 41 : 43, ir = S ? 25 : 27, look = P.look || 0, e = P.eyes || 'open';
    let s = '';
    for (const sx of [-1, 1]) { const x = sx * ex, y = ey; s += `<ellipse cx="${x * 1.75}" cy="${y + 60}" rx="34" ry="20" fill="${PAL.blush}" opacity=".55" filter="url(#b8)"/>`;
      if (e === 'happy') { s += `<path d="M${x - 30} ${y + 10} Q ${x} ${y - 28} ${x + 30} ${y + 10}" fill="none" stroke="#3a2416" stroke-width="9" stroke-linecap="round"/>`; continue; }
      const k = e === 'surprised' ? 1.14 : 1, blink = P.blink ? .12 : 1;
      s += `<g transform="translate(${x} ${y}) scale(${k} ${k * blink}) translate(${-x} ${-y})"><ellipse cx="${x}" cy="${y}" rx="${ew}" ry="${eh}" fill="#fff" stroke="#3a2416" stroke-width="5"/>`;
      const pr = e === 'surprised' ? ir * .8 : ir, px = x + 3 + look * 12, py = y + 7 + (e === 'worried' ? 4 : 0);
      s += `<circle cx="${px}" cy="${py}" r="${pr}" fill="${PAL.iris}"/><circle cx="${px + 1}" cy="${py + 2}" r="${pr * .52}" fill="#140a04"/><circle cx="${px + 11}" cy="${py - 12}" r="8" fill="#fff"/><circle cx="${px - 8}" cy="${py + 10}" r="4" fill="#fff"/></g>`;
      if (!S) s += `<path d="M${x + sx * (ew - 6)} ${y - 22} l${sx * 16} -12 M${x + sx * (ew - 2)} ${y - 8} l${sx * 18} -6" stroke="#3a2416" stroke-width="5" stroke-linecap="round"/>`;
    }
    const by = e === 'surprised' ? -22 : 0, w = e === 'worried';
    s += `<path d="M${-ex - 34} ${ey - 58 + by + (w ? 10 : 0)} Q ${-ex} ${ey - 78 + by} ${-ex + 30} ${ey - 62 + by - (w ? 12 : 0)} M${ex - 30} ${ey - 62 + by - (w ? 12 : 0)} Q ${ex} ${ey - 78 + by} ${ex + 34} ${ey - 58 + by + (w ? 10 : 0)}" fill="none" stroke="${PAL.brow}" stroke-width="8" stroke-linecap="round"/>`;
    s += `<path d="M-6 ${ey + 46} Q 4 ${ey + 56} -8 ${ey + 64}" fill="none" stroke="#9a5a40" stroke-width="5" stroke-linecap="round"/>`;
    const my = ey + 86, m = P.mouth || 'smile', sc = S ? 1 : .5;
    if (m === 'o') s += `<ellipse cx="0" cy="${my + 8}" rx="${12 * (S ? 1 : .8)}" ry="${15 * (S ? 1 : .8)}" fill="${PAL.mouth}" stroke="#3a2416" stroke-width="3"/>`;
    else if (m === 'worried') s += `<path d="M-22 ${my + 10} Q -11 ${my} 0 ${my + 8} Q 11 ${my + 16} 22 ${my + 6}" fill="none" stroke="#3a2416" stroke-width="6" stroke-linecap="round"/>`;
    else { const ww = (m === 'big' ? 44 : 34) * (S ? 1 : .55), dd = (m === 'big' ? 46 : 32) * (S ? 1 : .5);
      s += `<path d="M${-ww} ${my} Q 0 ${my + 6} ${ww} ${my} Q ${ww * .7} ${my + dd} 0 ${my + dd} Q ${-ww * .7} ${my + dd} ${-ww} ${my} Z" fill="${PAL.mouth}" stroke="#3a2416" stroke-width="3"/>`;
      if (S || m === 'big') s += `<path d="M${-ww * .45} ${my + dd * .8} Q 0 ${my + dd * .45} ${ww * .45} ${my + dd * .8} Q 0 ${my + dd * 1.02} ${-ww * .45} ${my + dd * .8} Z" fill="${PAL.tongue}"/>`; }
    return s;
  }

  // P: {x,y,s, legs:[[knee,foot],[knee,foot]], arms:[[elbow,hand],[elbow,hand]], bob, tilt, eyes, mouth, look, blink, umb:{hand:0|1, ang, len}, flip}
  function kid(who, P) {
    const S = who === 'S', parts = [], sk = S ? PAL.skinS : PAL.skinM, bob = P.bob || 0;
    const hip = S ? 52 : 40, sh = [[-108, -612 + bob], [108, -612 + bob]], hipY = -330 + Math.max(0, bob);
    // الحقيبة خلف الجسم
    // الحقيبة: يظهر أعلاها المستدير ومقبضها بين الرقبة والكتفين، والباقي خلف الجسم
    const bagC = S ? PAL.bagS : PAL.bagM;
    parts.push({ c: mix(bagC, '#000', .2), d: `M-34 ${-742 + bob} Q0 ${-800 + bob} 34 ${-742 + bob}`, w: 14, stitch: false, flat: 1 });
    parts.push({ c: bagC, ell: [[-122, -520 + bob, 26, 92], [122, -520 + bob, 26, 92]], deco: [{ d: `M-140 ${-520 + bob} h30 M110 ${-520 + bob} h30`, c: '#000', w: 4, op: .2 }] });
    parts.push({ c: bagC, d: `M-104 ${-600 + bob} V${-686 + bob} Q-104 ${-748 + bob} -46 ${-752 + bob} H46 Q104 ${-748 + bob} 104 ${-686 + bob} V${-600 + bob} Z`, deco: [{ d: `M-96 ${-700 + bob} Q0 ${-724 + bob} 96 ${-700 + bob}`, c: '#000', w: 5, op: .22 }] });
    // الساقان
    const legC = S ? PAL.pants : PAL.legs, legW = S ? 92 : 64;
    P.legs.forEach(([k, f], i) => { const hp = [(i ? 1 : -1) * hip, hipY]; parts.push({ c: legC, d: limb(hp, k, [f[0], f[1] - 56]), w: legW, stitch: false, deco: S ? [vl(-200, 200, -400, 0, 13, '#5c381f', 3)] : [] });
      const a = Math.atan2(f[1] - k[1], f[0] - k[0]) * 180 / Math.PI - 90, sx = (i ? 1 : -1);
      const fx = f[0] + sx * 8, fy = f[1], hw = legW / 2;
      // حذاء رياضي يلفّ الكاحل: الساق تدخل من فتحته العلوية
      parts.push({ c: PAL.shoe, d: `M${fx - hw - 4} ${fy - 78} Q${fx - hw - 8} ${fy - 44} ${fx - hw - 22} ${fy - 30} Q${fx - hw - 34} ${fy - 4} ${fx - hw - 10} ${fy} H${fx + hw + 10} Q${fx + hw + 34} ${fy - 4} ${fx + hw + 22} ${fy - 30} Q${fx + hw + 8} ${fy - 44} ${fx + hw + 4} ${fy - 78} Q${fx} ${fy - 66} ${fx - hw - 4} ${fy - 78} Z`,
        deco: [{ d: `M${fx - hw - 30} ${fy - 6} H${fx + hw + 30}`, c: S ? '#bdb2a4' : PAL.pink, w: 12, op: 1 },
          { d: `M${fx - hw * .5} ${fy - 58} L${fx + hw * .5} ${fy - 46} M${fx + hw * .5} ${fy - 58} L${fx - hw * .5} ${fy - 46} M${fx - hw * .5} ${fy - 44} L${fx + hw * .5} ${fy - 32}`, c: '#a99f92', w: 4, op: .9 },
          { d: `M${fx - hw - 4} ${fy - 78} Q${fx} ${fy - 66} ${fx + hw + 4} ${fy - 78}`, c: S ? '#4f86c6' : PAL.pink, w: 8, op: 1 }] }); });
    // الذراعان (خلف الجذع عند الكتف)
    const armC = S ? PAL.plaid : PAL.card;
    const armParts = P.arms.map(([e, h], i) => ({ c: armC, d: limb(sh[i], e, h), w: S ? 60 : 54, stitch: false, deco: S ? plaidDeco(-500, -1100, 500, -100) : [vl(-500, 500, -1100, -100, 14, '#d2c09c', 3)] }));
    const hands = P.arms.map(([, h]) => ({ c: sk, circ: [[h[0], h[1], S ? 33 : 28]], stitch: false }));
    parts.push(...armParts);
    // الرقبة (تظهر بين الذقن والياقة)
    parts.push({ c: sk, d: `M-38 ${-700 + bob} L-40 ${-628 + bob} Q0 ${-616 + bob} 40 ${-628 + bob} L38 ${-700 + bob} Z`, stitch: false, deco: [{ d: `M-40 ${-676 + bob} Q0 ${-660 + bob} 40 ${-676 + bob}`, c: '#000', w: 10, op: .12 }] });
    // الجذع
    if (S) {
      parts.push({ c: PAL.pants, d: `M-104 ${-372 + bob * .5} Q0 ${-388 + bob * .5} 104 ${-372 + bob * .5} L100 ${-300 + Math.max(0, bob)} L-100 ${-300 + Math.max(0, bob)} Z` });
      parts.push({ c: PAL.plaid, d: `M-114 ${-642 + bob} Q0 ${-676 + bob} 114 ${-642 + bob} L122 ${-362 + bob} Q0 ${-346 + bob} -122 ${-362 + bob} Z`, deco: plaidDeco(-130, -700, 130, -330) });
      parts.push({ c: PAL.vest, d: `M-118 ${-632 + bob} Q-70 ${-664 + bob} -34 ${-660 + bob} L0 ${-548 + bob} L34 ${-660 + bob} Q70 ${-664 + bob} 118 ${-632 + bob} L122 ${-398 + bob} Q0 ${-376 + bob} -122 ${-398 + bob} Z`, deco: [vl(-120, 120, -680, -380, 16, '#b89a6c', 3), { d: `M-122 ${-424 + bob} Q0 ${-402 + bob} 122 ${-424 + bob}`, c: '#a98a5c', w: 5 }] });
      // ياقة القميص المربّع فوق فتحة الصدرية
      parts.push({ c: PAL.plaid, d: `M-6 ${-650 + bob} L-58 ${-668 + bob} L-50 ${-622 + bob} Z M6 ${-650 + bob} L58 ${-668 + bob} L50 ${-622 + bob} Z`, stitch: false, deco: plaidDeco(-70, -680, 70, -610) });
      parts.push({ c: PAL.teddy, circ: [[58, -500 + bob, 30], [36, -526 + bob, 12], [80, -526 + bob, 12]], flat: 1 }, { c: PAL.teddyL, circ: [[58, -490 + bob, 13]], flat: 1 });
    } else {
      parts.push({ c: PAL.card, d: `M-102 ${-640 + bob} Q0 ${-672 + bob} 102 ${-640 + bob} L136 ${-322 + bob} Q0 ${-296 + bob} -136 ${-322 + bob} Z`, deco: [vl(-134, 134, -680, -290, 14, '#d2c09c', 3), { d: `M0 ${-640 + bob} V${-300 + bob}`, c: '#b9a27a', w: 4 }] });
      parts.push({ c: PAL.btn, circ: [[0, -590 + bob, 10], [0, -500 + bob, 10], [0, -410 + bob, 10]], flat: 1 });
    }
    // أحزمة الحقيبة فوق الكتفين بإبزيم
    const strapC = S ? '#2f5f9a' : '#b8456a';
    parts.push({ c: strapC, d: `M-64 ${-668 + bob} Q-90 ${-600 + bob} -84 ${-430 + bob} M64 ${-668 + bob} Q90 ${-600 + bob} 84 ${-430 + bob}`, w: 24, stitch: false, flat: 1, deco: [{ d: `M-64 ${-668 + bob} Q-90 ${-600 + bob} -84 ${-430 + bob} M64 ${-668 + bob} Q90 ${-600 + bob} 84 ${-430 + bob}`, c: '#fffaf0', w: 3, op: .5 }] });
    parts.push({ c: '#d9d2c4', d: `M-100 ${-532 + bob} h30 v20 h-30 Z M70 ${-532 + bob} h30 v20 h-30 Z`, stitch: false, flat: 1 });
    if (!S) parts.push({ c: PAL.hood, d: `M-108 ${-646 + bob} Q0 ${-592 + bob} 108 ${-646 + bob} Q96 ${-714 + bob} 0 ${-716 + bob} Q-96 ${-714 + bob} -108 ${-646 + bob} Z` });
    parts.push(...hands);
    // الرأس
    const head = [];
    if (S) head.push({ c: sk, circ: [[-162, -852, 36], [162, -852, 36]] }, { c: sk, d: 'M-166 -860 Q-170 -1010 0 -1018 Q170 -1010 166 -860 Q160 -730 0 -702 Q-160 -730 -166 -860 Z' },
      { c: PAL.hairS, d: 'M-178 -840 Q-196 -930 -160 -980 Q-150 -1032 -100 -1042 Q-60 -1082 -10 -1062 Q40 -1086 84 -1054 Q142 -1048 158 -1000 Q198 -958 178 -840 Q160 -890 132 -900 Q110 -948 60 -930 Q14 -968 -28 -936 Q-58 -958 -86 -944 Q-108 -948 -128 -900 Q-160 -892 -178 -840 Z', deco: [{ d: 'M-120 -980 Q-90 -1004 -60 -990 M-20 -1020 Q10 -1036 40 -1016 M70 -996 Q104 -1010 126 -984', c: '#4a2a16', w: 6 }] },
      { c: PAL.hairS, d: 'M-34 -942 Q-74 -896 -38 -868 Q-28 -902 -4 -918 Z', stitch: false });
    else head.push({ c: PAL.hairM, circ: [[-208, -950, 62], [-196, -968, 44], [-232, -930, 40], [-214, -880, 38], [-176, -906, 40], [-246, -980, 34], [-200, -1018, 34]] },
      { c: PAL.hairM, circ: [[208, -950, 62], [196, -968, 44], [232, -930, 40], [214, -880, 38], [176, -906, 40], [246, -980, 34], [200, -1018, 34]] },
      { c: sk, d: 'M-156 -852 Q-160 -1000 0 -1008 Q160 -1000 156 -852 Q150 -730 0 -704 Q-150 -730 -156 -852 Z' }, { c: PAL.gold, circ: [[-150, -786, 10], [150, -786, 10]], flat: 1 },
      { c: PAL.hairM, d: 'M-168 -846 Q-180 -996 -60 -1020 Q0 -1030 60 -1020 Q180 -996 168 -846 Q150 -930 92 -952 Q44 -940 6 -990 Q-36 -940 -92 -952 Q-150 -930 -168 -846 Z' },
      { c: PAL.hairM, circ: [[-166, -840, 30], [-170, -790, 26], [166, -840, 30], [170, -790, 26]] }, { c: PAL.bead, circ: [[-150, -1000, 14], [-134, -1020, 14], [150, -1000, 14], [134, -1020, 14]], flat: 1 });
    let body = parts.map(felt).join('');
    const hd = head.map(felt).join('') + face(who, P);
    body += `<g transform="translate(0 ${10 + bob}) rotate(${f1(P.tilt || 0)} 0 -700)">${hd}</g>`;
    // المظلّة
    let umb = '';
    if (P.umb) { const h = P.arms[P.umb.hand][1], a = P.umb.ang || 0, L = P.umb.len || 520, rx = P.umb.rx || 430;
      umb = `<g transform="translate(${f1(h[0])} ${f1(h[1])}) rotate(${f1(a)})">${felt({ c: '#8a5a34', d: `M0 40 Q 0 70 -24 66 M0 40 V${-L}`, w: 14, stitch: false, flat: 1 })}
        ${felt({ c: PAL.umb, d: `M${-rx} ${-L + 40} Q ${-rx} ${-L - 200} 0 ${-L - 210} Q ${rx} ${-L - 200} ${rx} ${-L + 40} Q ${rx * .75} ${-L} ${rx * .5} ${-L + 40} Q ${rx * .25} ${-L} 0 ${-L + 40} Q ${-rx * .25} ${-L} ${-rx * .5} ${-L + 40} Q ${-rx * .75} ${-L} ${-rx} ${-L + 40} Z`, deco: [{ d: `M0 ${-L - 210} V${-L + 40} M0 ${-L - 210} Q ${-rx * .5} ${-L - 120} ${-rx * .5} ${-L + 40} M0 ${-L - 210} Q ${rx * .5} ${-L - 120} ${rx * .5} ${-L + 40}`, c: '#e0a800', w: 6 }] })}</g>`; }
    const tf = `translate(${f1(P.x)} ${f1(P.y)}) scale(${P.s * (P.flip ? -1 : 1)} ${P.s})`;
    return `<g transform="${tf}" filter="url(#fxFelt)">${body}</g>` + (umb ? `<g transform="${tf}" filter="url(#fxFelt)">${umb}</g>` : '');
  }
  // ===== أوضاع جاهزة =====
  const STAND = { legs: [[[-56, -170], [-56, -8]], [[56, -170], [56, -8]]], arms: [[[-136, -500], [-150, -400]], [[136, -500], [150, -400]]] };
  function walkPose(ph, amp = 1, run = 0) {
    const s = Math.sin(ph), c = Math.cos(ph), A = 46 * amp * (1 + run * .6), lift = 34 * amp * (1 + run);
    const leg = sg => { const sw = sg * s * A, up = Math.max(0, sg * c) * lift; return [[sg * 0 - 56 * (sg < 0 ? 1 : -1) * 0 + (sg < 0 ? -56 : 56) + sw * .5, -170 - up * .6], [(sg < 0 ? -56 : 56) + sw, -8 - up]]; };
    const arm = (sg, i) => { const sw = -sg * s * 60 * amp * (1 + run); return [[(i ? 136 : -136) + sw * .3, -500 - run * 30], [(i ? 150 : -150) + sw, -400 - run * 60 - Math.abs(sw) * .2]]; };
    return { legs: [leg(-1), leg(1)], arms: [arm(-1, 0), arm(1, 1)], bob: -Math.abs(c) * 12 * amp * (1 + run) };
  }
  const CROUCH = { legs: [[[-120, -150], [-70, -8]], [[120, -150], [70, -8]]], bob: 150 };

  // ===== الجرو (لبّاد) =====
  function puppy(P) {
    // P: {x,y,s, mode:'stuck'|'free', flip, tilt, eyes:'cry'|'open'|'happy', mouth:'cry'|'smile'|'tongue', tail, legs(run phase), jump, sit}
    const parts = [], cream = '#f2dfc0', brown = '#9a6a3c', wag = Math.sin(P.tail || 0) * 28;
    if (P.mode === 'free') {
      const ph = P.legs || 0, run = P.run ? 1 : 0;
      parts.push({ c: cream, d: `M95 -110 Q ${130 + wag * .3} -160 ${118 + wag} -${200 - Math.abs(wag) * .3}`, w: 26, stitch: false });   // الذيل
      for (const [x, o] of [[60, 0], [-40, Math.PI]]) for (const dx of [-14, 14]) { const sw = run ? Math.sin(ph + o + (dx > 0 ? Math.PI : 0)) * 26 : 0, up = run ? Math.max(0, Math.cos(ph + o + (dx > 0 ? Math.PI : 0))) * 18 : 0;
        parts.push({ c: cream, d: `M${x + dx} -60 L${x + dx + sw} ${-10 - up}`, w: 34, stitch: false }, { c: '#fff4e2', ell: [[x + dx + sw, -8 - up, 22, 13]], flat: 1 }); }
      parts.push({ c: cream, ell: [[10, -95, 105, P.sit ? 80 : 68]] }, { c: brown, ell: [[50, -128, 42, 26, -10]], flat: 1 });
    }
    const hx0 = P.mode === 'free' ? -78 : 0, hy0 = P.mode === 'free' ? -190 : -78, tl = P.tilt || 0;
    const head = [{ c: '#d63b3b', d: `M${hx0 - 58} ${hy0 + 62} Q ${hx0} ${hy0 + 84} ${hx0 + 58} ${hy0 + 62}`, w: 20, stitch: false, flat: 1 }, { c: PAL.gold, circ: [[hx0, hy0 + 86, 12]], flat: 1 },
      { c: brown, ell: [[hx0 - 80, hy0 + 10, 30, 62, 18 + Math.sin((P.tail || 0) * .5) * 4], [hx0 + 80, hy0 + 10, 30, 62, -18 - Math.sin((P.tail || 0) * .5) * 4]] },
      { c: cream, circ: [[hx0, hy0 - 6, 80]] }, { c: brown, ell: [[hx0 + 34, hy0 - 40, 30, 26, 20]], flat: 1 }, { c: '#fff4e2', ell: [[hx0, hy0 + 26, 46, 33]] }];
    let hs = head.map(felt).join('');
    // الوجه
    const e = P.eyes || 'open';
    for (const sx of [-1, 1]) { const x = hx0 + sx * 30, y = hy0 - 14;
      if (e === 'happy') hs += `<path d="M${x - 15} ${y + 5} Q ${x} ${y - 14} ${x + 15} ${y + 5}" fill="none" stroke="#2a1a10" stroke-width="7" stroke-linecap="round"/>`;
      else hs += `<circle cx="${x}" cy="${y}" r="16" fill="#1e140c"/><circle cx="${x + 6}" cy="${y - 6}" r="6" fill="#fff"/><circle cx="${x - 5}" cy="${y + 6}" r="3" fill="#fff"/>`;
      if (e === 'cry') { const k = ((P.tear || 0) + (sx > 0 ? .5 : 0)) % 1; hs += `<path d="M${x + sx * 8} ${y + 14 + k * 70} q -9 14 0 22 q 9 -8 0 -22 Z" fill="#7cc4f2" stroke="#fff" stroke-width="2" opacity="${1 - k}"/>`;
        hs += `<path d="M${x - 16} ${y - 24 + (sx < 0 ? 6 : -2)} L${x + 14} ${y - 24 + (sx < 0 ? -2 : 6)}" stroke="#5a3a20" stroke-width="5" stroke-linecap="round"/>`; } }
    hs += `<ellipse cx="${hx0}" cy="${hy0 + 12}" rx="15" ry="11" fill="#1e140c"/><circle cx="${hx0 + 5}" cy="${hy0 + 8}" r="4" fill="#fff" opacity=".7"/>`;
    const m = P.mouth || 'smile';
    if (m === 'cry') hs += `<ellipse cx="${hx0}" cy="${hy0 + 44}" rx="16" ry="${14 + Math.abs(Math.sin((P.tail || 0) * 2)) * 6}" fill="#7a2030"/><ellipse cx="${hx0}" cy="${hy0 + 52}" rx="9" ry="5" fill="${PAL.tongue}"/>`;
    else { hs += `<path d="M${hx0 - 20} ${hy0 + 30} Q ${hx0 - 10} ${hy0 + 42} ${hx0} ${hy0 + 30} Q ${hx0 + 10} ${hy0 + 42} ${hx0 + 20} ${hy0 + 30}" fill="none" stroke="#2a1a10" stroke-width="5" stroke-linecap="round"/>`;
      if (m === 'tongue') hs += `<path d="M${hx0 - 10} ${hy0 + 38} Q ${hx0} ${hy0 + 78} ${hx0 + 10} ${hy0 + 38} Z" fill="${PAL.tongue}" stroke="#c0405a" stroke-width="2"/>`; }
    hs += `<ellipse cx="${hx0 - 46}" cy="${hy0 + 16}" rx="14" ry="9" fill="${PAL.blush}" opacity=".6"/><ellipse cx="${hx0 + 46}" cy="${hy0 + 16}" rx="14" ry="9" fill="${PAL.blush}" opacity=".6"/>`;
    const body = parts.map(felt).join('');
    const jy = P.jump || 0;
    return `<g filter="url(#fxFelt)"><g transform="translate(${f1(P.x)} ${f1(P.y - jy)}) scale(${(P.flip ? -1 : 1) * P.s * (P.sx || 1)} ${P.s * (P.sy || 1)})">${body}<g transform="rotate(${f1(tl)} ${hx0} ${hy0 + 60})">${hs}</g></g></g>`;
  }

  // ===== الخلفيات (تُخبز) =====
  const FENCE = { top: 1110, bot: 1300, pw: 92, gap: 16, x0: -30 }, GAPX = 502, PLANK_K = 5;   // الفجوة بين اللوح 4 و5
  const plankX = i => FENCE.x0 + i * (FENCE.pw + FENCE.gap);
  function plankSVG(i, rot = 0) { const x = plankX(i), w = FENCE.pw, h = FENCE.bot - FENCE.top, c = i % 2 ? '#c08e5c' : '#b5844f';
    return `<g transform="rotate(${f1(rot)} ${x + w / 2} ${FENCE.top + 52})">${felt({ c, d: `M${x} ${FENCE.top + 30} L${x + w / 2} ${FENCE.top - 12} L${x + w} ${FENCE.top + 30} V${FENCE.bot} H${x} Z`, deco: [{ d: `M${x + 22} ${FENCE.top + 40} Q ${x + 30} ${FENCE.top + 100} ${x + 24} ${FENCE.bot - 20} M${x + 62} ${FENCE.top + 50} Q ${x + 56} ${FENCE.top + 110} ${x + 66} ${FENCE.bot - 30}`, c: '#8a5a30', w: 4, op: .5 }] })}<circle cx="${x + w / 2}" cy="${FENCE.top + 52}" r="7" fill="#5a5a60"/><circle cx="${x + w / 2}" cy="${FENCE.bot - 52}" r="7" fill="#5a5a60"/></g>`; }
  const cloud = (x, y, s, c) => felt({ c, d: `M${x - 160 * s} ${y + 40 * s} Q ${x - 170 * s} ${y - 20 * s} ${x - 90 * s} ${y - 10 * s} Q ${x - 70 * s} ${y - 80 * s} ${x} ${y - 60 * s} Q ${x + 60 * s} ${y - 110 * s} ${x + 120 * s} ${y - 30 * s} Q ${x + 180 * s} ${y - 20 * s} ${x + 170 * s} ${y + 40 * s} Z` });
  function house(x, y, w, h, wall, roof, win = '#ffe8a0') { return felt({ c: wall, d: `M${x} ${y} V${y - h} H${x + w} V${y} Z` }) + felt({ c: roof, d: `M${x - 24} ${y - h + 6} L${x + w / 2} ${y - h - w * .45} L${x + w + 24} ${y - h + 6} Z` }) +
      felt({ c: win, d: `M${x + w * .2} ${y - h * .72} h${w * .24} v${w * .24} h${-w * .24} Z M${x + w * .56} ${y - h * .72} h${w * .24} v${w * .24} h${-w * .24} Z`, stitch: false }) + felt({ c: '#7a4a2a', d: `M${x + w * .4} ${y} v${-h * .38} h${w * .2} v${h * .38} Z`, stitch: false }); }
  function tree(x, y, r, c) { return felt({ c: '#7a4e2c', d: `M${x - 18} ${y} V${y - r * 1.3} H${x + 18} V${y} Z` }) + felt({ c, circ: [[x, y - r * 1.6, r], [x - r * .7, y - r * 1.2, r * .7], [x + r * .7, y - r * 1.2, r * .7]] }); }
  function doghouse(x, y) { return felt({ c: '#c9894f', d: `M${x - 150} ${y} V${y - 190} L${x} ${y - 330} L${x + 150} ${y - 190} V${y} Z`, deco: [{ d: `M${x - 150} ${y - 120} H${x + 150} M${x - 150} ${y - 60} H${x + 150}`, c: '#8a5a30', w: 4 }] }) +
      felt({ c: '#d64545', d: `M${x - 190} ${y - 170} L${x} ${y - 360} L${x + 190} ${y - 170} L${x + 160} ${y - 150} L${x} ${y - 310} L${x - 160} ${y - 150} Z` }) + felt({ c: '#3a2418', d: `M${x - 70} ${y} V${y - 110} Q ${x} ${y - 190} ${x + 70} ${y - 110} V${y} Z`, stitch: false }) +
      felt({ c: '#f2dfc0', d: `M${x - 130} ${y - 20} Q ${x - 90} ${y - 60} ${x - 50} ${y - 20} Z`, flat: 1, stitch: false }); }
  function puddle(x, y, rx) { return felt({ c: '#7fb4d6', ell: [[x, y, rx, rx * .22]], stitch: false }); }
  function grassTufts(seed, y0, y1, n) { const r = rnd(seed); let s = ''; for (let i = 0; i < n; i++) { const x = r() * W, y = y0 + r() * (y1 - y0); s += `<path d="M${f1(x)} ${f1(y)} l-8 -26 M${f1(x)} ${f1(y)} l2 -32 M${f1(x)} ${f1(y)} l12 -24" stroke="#3f8a45" stroke-width="7" stroke-linecap="round"/>`; } return s; }
  const SKY = `<defs><linearGradient id="skyR" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7f96ab"/><stop offset="1" stop-color="#b8c6cc"/></linearGradient></defs><rect width="${W}" height="${H}" fill="url(#skyR)"/>`;
  const SCENES = {
    fence: () => {
      let s = SKY + cloud(220, 330, 1.3, '#9aa6b2') + cloud(760, 250, 1.1, '#a5b0ba') + cloud(560, 470, .9, '#b2bcc4');
      s += house(-40, 1000, 230, 170, '#d9c6a8', '#8f5a50') + house(250, 980, 200, 150, '#c9d3c0', '#6a7a8f') + tree(560, 1000, 90, '#5f9a62') + house(660, 1000, 240, 180, '#e0b8a0', '#7a5a7a') + tree(980, 1010, 80, '#6aa36a');
      s += felt({ c: '#7a9a6a', d: `M0 1010 Q 540 980 ${W} 1010 V1310 H0 Z`, stitch: false });   // الأرض خلف السياج
      const back = s; s = '';
      s += felt({ c: '#9a6e44', d: `M-20 ${FENCE.top + 38} H${W + 20} v26 H-20 Z M-20 ${FENCE.bot - 66} H${W + 20} v26 H-20 Z`, stitch: false });
      for (let i = 0; i < 11; i++) if (i !== PLANK_K) s += plankSVG(i);
      s += felt({ c: '#6fb35f', d: `M0 ${FENCE.bot - 10} Q 540 ${FENCE.bot + 20} ${W} ${FENCE.bot - 10} V${H} H0 Z` });   // ساحة البيت
      s += felt({ c: '#c9b99a', d: `M-40 1920 Q 300 1600 420 1420 Q 470 1360 520 1330 L640 1330 Q 600 1380 560 1440 Q 460 1640 380 1920 Z`, stitch: false, deco: [{ d: 'M200 1800 h60 M300 1640 h50 M400 1500 h40 M480 1400 h34', c: '#9a8a6a', w: 6 }] });
      s += tree(1000, 1330, 130, '#4f9a5a') + doghouse(860, 1520);
      s += puddle(180, 1500, 90) + puddle(760, 1760, 120) + puddle(980, 1640, 60) + puddle(120, 1820, 70);
      s += grassTufts(7, 1330, 1900, 26);
      return { back, front: s };
    },
    street: () => {
      let s = SKY + cloud(260, 300, 1.2, '#9aa6b2') + cloud(800, 380, 1.3, '#a5b0ba');
      // المدرسة في البعيد (برج وجرس، بلا كتابة)
      s += felt({ c: '#d8a878', d: 'M60 1080 V820 H420 V1080 Z', deco: [{ d: 'M60 900 H420', c: '#a07040', w: 6 }] }) + felt({ c: '#b85a4a', d: 'M40 830 L240 700 L440 830 Z' }) + felt({ c: '#d8a878', d: 'M190 720 V590 H290 V720 Z' }) + felt({ c: '#b85a4a', d: 'M175 600 L240 520 L305 600 Z' }) + felt({ c: '#ffd23f', circ: [[240, 650, 22]], flat: 1 });
      s += felt({ c: '#ffe8a0', d: 'M100 960 h60 v60 h-60 Z M190 960 h60 v60 h-60 Z M280 960 h60 v60 h-60 Z', stitch: false });
      s += tree(520, 1090, 100, '#5f9a62') + house(620, 1090, 210, 200, '#e6cfa8', '#5a7a9a') + house(870, 1090, 220, 170, '#cfd9c4', '#9a5a50');
      s += felt({ c: '#8a8f96', d: `M0 1080 H${W} V1240 H0 Z`, stitch: false, deco: [{ d: 'M40 1160 h120 M260 1160 h120 M480 1160 h120 M700 1160 h120 M920 1160 h120', c: '#f2f2e8', w: 10, op: .8 }] });   // الشارع
      s += felt({ c: '#cdbfa6', d: `M0 1240 H${W} V1800 H0 Z`, deco: [{ d: [...Array(9)].map((_, i) => `M${i * 135} 1240 V1800`).join('') + 'M0 1500 H1080', c: '#a89a80', w: 5 }] });   // الرصيف
      s += felt({ c: '#6fb35f', d: `M0 1800 H${W} V${H} H0 Z` }) + grassTufts(3, 1820, 1910, 14);
      s += felt({ c: '#4a4a52', d: 'M960 1600 V1060 H984 V1600 Z', stitch: false }) + felt({ c: '#ffe8a0', circ: [[972, 1040, 30]], flat: 1 });
      s += puddle(300, 1620, 110) + puddle(760, 1700, 90) + puddle(560, 1420, 70);
      return { back: s, front: '' };
    },
  };

  // ===== المطر والمؤثرات =====
  function rain(t, k, umbs) { if (k <= 0) return ''; const r = rnd(5); let s = '';
    for (let i = 0; i < 150 * k; i++) { const x0 = r() * (W + 300) - 150, sp = 1500 + r() * 500, y = ((r() * H + t * sp) % (H + 200)) - 100, x = x0 - (y / H) * 160, L = 34 + r() * 24;
      if (umbs.some(u => x > u[0] && x < u[1] && y > u[2] && y < u[3])) continue;
      s += `<path d="M${f1(x)} ${f1(y)} l-6 ${f1(L)}" stroke="#d8eefc" stroke-width="5" stroke-linecap="round" opacity=".75"/>`; }
    const rr = rnd(9); for (let i = 0; i < 18 * k; i++) { const x = rr() * W, y = 1320 + rr() * 580, ph = (t * 1.6 + rr()) % 1; s += `<ellipse cx="${f1(x)}" cy="${f1(y)}" rx="${f1(8 + ph * 40)}" ry="${f1(3 + ph * 10)}" fill="none" stroke="#e8f6ff" stroke-width="3" opacity="${f1(.7 * (1 - ph))}"/>`; }
    return s; }
  const sfxMark = (x, y, k, sc = 1) => k <= 0 || k >= 1 ? '' : `<g transform="translate(${x} ${y}) scale(${sc * eob(k)})" opacity="${f1(1 - sm(seg(k, .7, 1)))}">${felt({ c: '#ffd23f', d: 'M-14 -70 h28 l-6 70 h-16 Z', stitch: false, flat: 1 })}${felt({ c: '#ffd23f', circ: [[0, 24, 14]], stitch: false, flat: 1 })}</g>`;
  const heart = (x, y, k, c = '#ff6f91') => k <= 0 || k >= 1 ? '' : `<g transform="translate(${f1(x)} ${f1(y - k * 160)}) scale(${f1(eob(seg(k, 0, .3)) * .9)})" opacity="${f1(1 - seg(k, .6, 1))}">${felt({ c, d: 'M0 30 C -60 -10 -40 -60 0 -30 C 40 -60 60 -10 0 30 Z', flat: 1, stitch: false })}</g>`;
  const wail = (x, y, t) => [0, 1, 2].map(i => { const k = (t * 1.4 + i / 3) % 1; return `<path d="M${x - 60 - k * 50} ${y - 40 - k * 30} q -16 30 0 60 M${x + 60 + k * 50} ${y - 40 - k * 30} q 16 30 0 60" fill="none" stroke="#fffaf0" stroke-width="7" stroke-linecap="round" opacity="${f1(1 - k)}"/>`; }).join('');
  function rainbow(k) { if (k <= 0) return ''; const cs = ['#ff6f6f', '#ffb04a', '#ffe14a', '#7fd36a', '#6ab8ff', '#a98aff']; let s = '';
    cs.forEach((c, i) => { const r = 620 - i * 34; s += `<path d="M${540 - r} 1060 A ${r} ${r * .9} 0 0 1 ${540 + r} 1060" fill="none" stroke="${c}" stroke-width="34" stroke-dasharray="${f1(2000 * k)} 4000"/>`; });
    return `<g opacity=".9" filter="url(#fxFelt)">${s}</g>`; }

  // ===== المخطط الزمني =====
  const CUT = [[0, 'fence'], [13.5, 'street'], [22, 'fence']];
  const sceneAt = t => { let s = CUT[0][1]; for (const [t0, n] of CUT) if (t >= t0) s = n; return s; };
  window.SCENE_TIMES = { fence: 5, street: 15 };
  const blinkAt = (t, o) => [3.1, 7.4, 11.9, 16.2, 25.3, 30.8, 37.1, 44.2].some(b => Math.abs(t - b - o) < .07);

  function frame(t) {
    const scene = sceneAt(t); let behind = '', mid = '', front = '', umbs = [];
    if (scene === 'fence' && t < 13.5) {
      // ① الجرو يركض نحو السياج تحت المطر ← يدفع رأسه في الفجوة ← يعلق ويبكي
      const run = seg(t, 0, 3.2), px = lerp(-180, GAPX - 60, sm(run));
      if (t < 6.2) {   // خلف السياج (يُرى بين الألواح): ظلّ لبّادي يركض ثم يقف مرتجفاً وينظر لبيت الكلب
        const shiver = t > 3.2 ? Math.sin(t * 40) * 3 : 0;
        behind += puppy({ x: px + shiver, y: 1262, s: .85, mode: 'free', run: t < 3.2, legs: t * 14, tail: t * 6, eyes: t > 3.4 && t < 5 ? 'open' : 'open', mouth: 'smile', flip: true, tilt: t > 3.6 ? -10 : 0 });
      }
      const pushK = seg(t, 6.2, 8.2), stuck = t >= 8.2;
      if (t >= 6.2) { const wob = stuck ? Math.sin(t * 9) * 7 : 0, pop = stuck ? eob(seg(t, 8.2, 8.6)) : sm(pushK);
        front += puppy({ x: GAPX + wob, y: 1266 + (1 - pop) * 26, s: .85 * lerp(.7, 1, pop), mode: 'stuck', eyes: stuck && t > 9 ? 'cry' : 'open', mouth: stuck && t > 9 ? 'cry' : 'smile', tear: t * 1.2, tail: t * 3, tilt: wob });
        if (stuck && t > 9.2) front += wail(GAPX, 1190, t); }
      mid += plankSVG(PLANK_K);
      if (t >= 6.2) front = plankEdges() + front;
    }
    if (scene === 'street') {
      // ② سند وميراي عائدان من المدرسة تحت مظلّة صفراء، يقفزان في البرك ← يسمعان البكاء ← يركضان
      const walkE = 18.4, x0 = lerp(140, 470, sm(seg(t, 13.5, walkE))), stopK = seg(t, walkE, walkE + .4), runK = seg(t, 20.4, 22);
      const ph = (t - 13.5) * 6.2, hear = t > 18.7, runX = lerp(0, 900, runK * runK);
      const wp = walkPose(ph, (1 - stopK) * (1 - (t > 20.4 ? 0 : 0)), 0), rp = walkPose((t - 20.4) * 11, 1, 1);
      const P0 = t > 20.4 ? rp : t > walkE ? STAND : wp;
      const look = hear ? 1 : 0, surpr = t > 18.8 && t < 20.4;
      const sanad = { ...P0, x: x0 + runX, y: 1700, s: .5, eyes: surpr ? 'surprised' : 'open', mouth: surpr ? 'o' : 'smile', look, tilt: hear ? 6 : Math.sin(t * 3) * 2, blink: blinkAt(t, 0) };
      sanad.arms = [P0.arms[0], [[170, -640], [200, -760]]]; sanad.umb = { hand: 1, ang: -4 + Math.sin(t * 3) * 2, len: 460, rx: 540 };
      const mir = { ...walkPose(ph + Math.PI, (1 - stopK), 0), x: x0 + 210 + runX * 1.02, y: 1706, s: .48, eyes: surpr ? 'surprised' : 'open', mouth: surpr ? 'o' : 'smile', look, tilt: hear ? 8 : -Math.sin(t * 3) * 2, blink: blinkAt(t, .1) };
      if (t > walkE) Object.assign(mir, t > 20.4 ? walkPose((t - 20.4) * 11 + Math.PI, 1, 1) : STAND);
      if (t < walkE) { // قفزة في البركة: «سبلاش»
        const jp = seg(t, 16.0, 16.6); if (jp > 0 && jp < 1) { sanad.bob = -Math.sin(jp * Math.PI) * 90; mir.bob = -Math.sin(seg(t, 16.15, 16.75) * Math.PI) * 90; } }
      mid += kid('S', sanad) + kid('M', mir);
      umbs.push([sanad.x - 240, sanad.x + 260, 0, 1500]);
      front += sfxMark(x0 + 140, 1100, seg(t, 18.75, 19.9), 1.2);
      if (t > 15.95 && t < 16.9) { const k = seg(t, 16.55, 16.9); front += [0, 1, 2, 3, 4, 5].map(i => { const a = -Math.PI * (.15 + i * .14); return `<circle cx="${f1(x0 + 140 + Math.cos(a) * 120 * k)}" cy="${f1(1700 + Math.sin(a) * 90 * k)}" r="${f1(14 * (1 - k))}" fill="#bfe6ff"/>`; }).join(''); }
    }
    if (scene === 'fence' && t >= 22) {
      // ③ يصلان، ينحنيان، ميراي تظلّل الجرو، سند يزيح اللوح ← ④ يتحرّر ويشكرهما ← ⑤ يركض لبيته، يتوقف المطر، قوس قزح
      const arrive = seg(t, 22, 23.8), crouch = sm(seg(t, 23.8, 24.6)) * (1 - sm(seg(t, 38.5, 39.3)));
      const free = t >= 31.6, plankRot = -lerp(0, 24, eob(seg(t, 31.0, 31.6)));
      const sx = lerp(-200, 640, sm(arrive)), mx = lerp(-420, 260, sm(arrive)), wph = (t - 22) * 10;
      const pullK = t > 28.8 && t < 31.6 ? Math.sin((t - 28.8) * 9) * .5 + .5 : 0;
      const sP = arrive < 1 ? walkPose(wph, 1, .6) : { legs: STAND.legs.map(([k, f]) => [[k[0], k[1] + crouch * 36], f]), arms: STAND.arms, bob: crouch * 70 };
      const mP = arrive < 1 ? walkPose(wph + Math.PI, 1, .6) : { legs: STAND.legs.map(([k, f]) => [[k[0], k[1] + crouch * 36], f]), arms: STAND.arms, bob: crouch * 70 };
      const sanad = { ...sP, x: sx, y: 1640, s: .5, eyes: t < 31.6 ? (t > 25 ? 'worried' : 'open') : (t > 35.4 && t < 37.6 ? 'happy' : 'open'), mouth: t < 31.6 ? (t > 25 ? 'worried' : 'o') : 'big', look: -1, tilt: -8 * crouch, blink: blinkAt(t, 0) };
      const mir = { ...mP, x: mx, y: 1650, s: .48, eyes: t < 31.6 ? 'worried' : (t > 35.6 && t < 37.6 ? 'happy' : 'open'), mouth: t < 31.6 ? 'worried' : 'smile', look: 1, tilt: 9 * crouch, blink: blinkAt(t, .12) };
      // ميراي تمدّ المظلّة فوق الجرو
      const umbK = sm(seg(t, 25.6, 26.8)) * (1 - sm(seg(t, 41.5, 42.5)));
      mir.arms = [mP.arms[0], [[lerp(170, 260, umbK), lerp(-640, -660, umbK)], [lerp(200, 330, umbK), -760]]];
      mir.umb = { hand: 1, ang: lerp(0, 22, umbK), len: lerp(440, 600, umbK), rx: 380 };
      // سند: يربّت ثم يمسك اللوح ويشدّه
      if (arrive >= 1) { const reach = sm(seg(t, 27.6, 28.6)) * (1 - sm(seg(t, 31.8, 32.6)));
        sanad.arms = [[[lerp(-136, -170, reach), lerp(-500, -720, reach)], [lerp(-150, -100 + pullK * 40, reach), lerp(-400, -880, reach)]], STAND.arms[1]];
        const lick = seg(t, 35.0, 36.6); if (lick > 0 && lick < 1) sanad.arms[0] = [[-200, -470], [-290, -330]];
        if (t > 44.6) { const wv = Math.sin(t * 9) * 30; sanad.arms = [STAND.arms[0], [[190, -700], [220 + wv, -860]]]; mir.arms = [[[-190, -700], [-220 - wv, -860]], mir.arms[1]]; } }
      // اللوح
      const plankCreak = pullK * 2;
      mid += `<g transform="translate(${f1(plankCreak)} 0)">${plankSVG(PLANK_K, plankRot)}</g>`;
      // الجرو
      if (!free) {
        const wob = Math.sin(t * 9) * (t < 26.8 ? 7 : 3);
        front = plankEdges() + puppy({ x: GAPX + wob, y: 1266, s: .85, mode: 'stuck', eyes: t < 26.8 ? 'cry' : 'open', mouth: t < 26.8 ? 'cry' : 'smile', tear: t * 1.2, tail: t * 3, tilt: wob }) + (t < 26.8 ? wail(GAPX, 1190, t) : '');
      } else {
        const lt = t - 31.6, pop = seg(lt, 0, .7);
        let P = { x: lerp(GAPX, 470, pop), y: lerp(1300, 1460, sm(pop)), s: .85, mode: 'free', eyes: 'happy', mouth: 'tongue', tail: t * 18, jump: Math.sin(pop * Math.PI) * 160, flip: false };
        if (lt > .7 && t < 35) { const j = ((t - 32.3) * 1.6) % 1; P.jump = Math.sin(j * Math.PI) * 110; P.sy = 1 + Math.sin(j * Math.PI) * .08; P.eyes = j > .2 && j < .8 ? 'happy' : 'open'; }
        if (t >= 35 && t < 41) { P.x = lerp(470, 520, sm(seg(t, 35, 35.5))); P.sit = 1; P.tilt = Math.sin(t * 5) * 8; P.mouth = t < 37 ? 'tongue' : 'smile'; P.eyes = 'happy'; P.tail = t * 26; }
        if (t >= 41) { const rk = seg(t, 41, 43.4); P = { ...P, x: lerp(520, 860, sm(rk)), y: lerp(1460, 1505, rk), mode: 'free', run: rk < 1, legs: t * 16, flip: true, jump: Math.abs(Math.sin(t * 9)) * 26 * (rk < 1 ? 1 : 0), eyes: 'happy', s: .85 * lerp(1, .8, rk) };
          if (t > 43.2) { const peek = sm(seg(t, 44.0, 44.6)); P = { ...P, x: 860, y: 1505, s: .62, flip: false, jump: 0, run: false, sit: 1, eyes: t > 45 && t < 45.6 ? 'happy' : 'open', mouth: t > 45 ? 'tongue' : 'smile', opacity: peek }; } }
        if (!(t > 43.2 && t < 44.0)) front += puppy(P);
        if (t > 43.2 && t < 44.0) front += '';
        front += [[36.0, 470, 1260], [36.4, 560, 1200], [36.9, 400, 1220], [38.6, 520, 1180], [45.2, 860, 1240]].map(([t0, x, y]) => heart(x, y, seg(t, t0, t0 + 1.3))).join('');
      }
      const kidsSVG = kid('M', mir) + kid('S', sanad);
      front = front + kidsSVG;
      umbs.push([mx + 120 * umbK - 120, mx + 120 * umbK + 290, 0, 1250 - 200 * umbK]);
    }
    return { scene, behind, mid, front, umbs };
  }
  // حافتا اللوحين حول رقبة الجرو العالقة (تُرسم فوق الرأس لتُظهر «الانحشار»)
  function plankEdges() { const xl = plankX(PLANK_K - 1) + FENCE.pw, xr = plankX(PLANK_K);
    return `<g>${felt({ c: '#b5844f', d: `M${xl - 22} 1244 h22 v56 h-22 Z`, stitch: false, flat: 1 })}${felt({ c: '#c08e5c', d: `M${xr} 1244 h22 v56 h-22 Z`, stitch: false, flat: 1 })}</g>`; }
  function doghouseFront() { const x = 860, y = 1520; return felt({ c: '#c9894f', d: `M${x - 150} ${y} V${y - 120} H${x - 70} V${y - 110} Q ${x - 70} ${y} ${x - 70} ${y} Z M${x + 70} ${y} V${y - 110} H${x + 150} V${y} Z`, stitch: false, flat: 1 }); }

  window.seek = tIn => {
    const t = Math.floor(tIn * FPS + 1e-6) / FPS; UID = 0; DEFS = [];
    const F = frame(t);
    const bk = window.BAKED || {}, img = k => bk[k] ? `<image href="${bk[k]}" width="${W}" height="${H}"/>` : '';
    $('bg').innerHTML = img(F.scene + ':back'); $('behind').innerHTML = F.behind; $('bgf').innerHTML = img(F.scene + ':front');
    $('mid').innerHTML = F.mid; $('front').innerHTML = F.front;
    const rk = 1 - sm(seg(t, 41.5, 44.5));
    $('rain').innerHTML = rain(t, rk, F.umbs);
    // بعد المطر: سماء تصفو وشمس وقوس قزح
    const clear = sm(seg(t, 42, 45));
    $('after').innerHTML = clear > 0 ? `<rect width="${W}" height="1050" fill="#9fd3e8" opacity="${f1(clear * .55)}"/>${felt({ c: '#ffcf4a', circ: [[880, 260, 110 * eob(seg(t, 43, 44.2))]], stitch: false })}${rainbow(seg(t, 44, 46.5))}` : '';
    $('defsDyn').innerHTML = DEFS.join('');
    stitchPass($('behind')); stitchPass($('mid')); stitchPass($('front')); stitchPass($('after'));
    return true;
  };
  window.bake = (name, layer) => { UID = 0; DEFS = []; const s = SCENES[name]()[layer]; ['bg', 'behind', 'bgf', 'mid', 'front', 'rain', 'after'].forEach(i => $(i).innerHTML = ''); $('bg').innerHTML = s ? `<g filter="url(#fxFeltBg)">${s}</g>` : ''; $('defsDyn').innerHTML = DEFS.join(''); stitchPass($('bg')); return !!s; };
  window.DUR = DUR; window.SCENES_LIST = Object.keys(SCENES); window.engineReady = Promise.resolve(true);
})();
