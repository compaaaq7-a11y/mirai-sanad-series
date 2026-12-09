// سند وميراي v3 — تصميم مطوّر (رأس أكبر، وقفة حيّة، تعابير أوضح) بنفس الملابس والهوية الرسمية،
// يُرسم بستة أساليب من نفس الأشكال: ورقٌ ونور المطوّر، ثلاثي الأبعاد الناعم، ألوان مائية، أنمي، متّجهي تحريري، لبّاد.
// الاستعمال: render(styleName) يملأ <svg id="v">. كل شيء كود، مجاني، بلا صور حقيقية.
(() => {
  const NS = 'http://www.w3.org/2000/svg';
  const hx = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  const mix = (a, b, k) => '#' + hx(a).map((v, i) => Math.round(v + (hx(b)[i] - v) * k).toString(16).padStart(2, '0')).join('');
  let UID = 0;

  // ===== لوحة الألوان الرسمية =====
  const PAL = { skinS: '#efbf98', skinM: '#f8d8c3', hairS: '#6a4128', hairM: '#7b5033', plaid: '#f6f1e8', vest: '#dcc49c', rib: '#c9ad80',
    pants: '#7b4b2b', shoe: '#f8f5ef', card: '#f1e6d0', cardRib: '#ddcdaf', hood: '#e8dbc1', btn: '#4a2c1a', legs: '#4b4b55',
    bead: '#ffd23f', gold: '#e8b23a', teddy: '#a87442', teddyL: '#dcae74', iris: '#6b3a1c', brow: '#5a3520', mouth: '#8e2b33', tongue: '#ff7d8c', pink: '#ff8fb0', blush: '#ff9aa2' };

  // ===== الأشكال (الأصل عند منتصف القدمين، الأعلى سالب) =====
  const plaidDeco = (x0, y0, x1, y1) => { let d1 = '', d2 = ''; for (let x = x0; x < x1; x += 26) { d1 += `M${x} ${y0} V${y1} `; d2 += `M${x + 13} ${y0} V${y1} `; } for (let y = y0; y < y1; y += 26) { d1 += `M${x0} ${y} H${x1} `; d2 += `M${x0} ${y + 13} H${x1} `; }
    return [{ d: d1, c: '#6b5a4c', w: 3, op: .7 }, { d: d2, c: '#b9ab9c', w: 1.5, op: .7 }]; };
  const vLines = (x0, x1, y0, y1, step, c, w, op) => { let d = ''; for (let x = x0; x <= x1; x += step) d += `M${x} ${y0} V${y1} `; return { d, c, w, op }; };

  const SANAD = [
    { k: 'plaid', d: 'M106 -612 Q150 -520 154 -448', w: 60, deco: plaidDeco(60, -660, 220, -400) },
    { k: 'skinS', circ: [[156, -420, 33], [132, -408, 13]] },
    { k: 'plaid', d: 'M-106 -612 Q-190 -650 -212 -752', w: 60, deco: plaidDeco(-260, -800, -80, -580) },
    { k: 'skinS', circ: [[-218, -792, 36], [-186, -778, 14], [-238, -828, 11], [-216, -834, 11], [-196, -826, 10]] },
    { k: 'shoe', d: 'M-118 -4 Q-122 -50 -70 -54 L-26 -54 Q-12 -24 -18 0 Q-70 6 -118 -4 Z', deco: [{ d: 'M-120 -14 Q-70 -6 -18 -12', c: '#c9bfb2', w: 7, op: 1 }] },
    { k: 'shoe', d: 'M118 -4 Q122 -50 70 -54 L26 -54 Q12 -24 18 0 Q70 6 118 -4 Z', deco: [{ d: 'M120 -14 Q70 -6 18 -12', c: '#c9bfb2', w: 7, op: 1 }] },
    { k: 'pants', d: 'M-104 -372 Q0 -388 104 -372 L98 -48 L26 -48 L6 -252 L-6 -252 L-26 -48 L-98 -48 Z', deco: [vLines(-100, 100, -380, -40, 13, '#5c381f', 3, .55), { d: 'M-98 -80 H-26 M26 -80 H98', c: '#4a2c18', w: 6, op: .7 }] },
    { k: 'plaid', d: 'M-114 -642 Q0 -676 114 -642 L122 -362 Q0 -346 -122 -362 Z', deco: plaidDeco(-130, -690, 130, -340) },
    { k: 'vest', d: 'M-118 -632 Q-70 -664 -34 -660 L0 -548 L34 -660 Q70 -664 118 -632 L122 -398 Q0 -376 -122 -398 Z', deco: [vLines(-120, 120, -660, -390, 16, '#b89a6c', 3, .45), { d: 'M-122 -424 Q0 -402 122 -424', c: '#a98a5c', w: 5, op: .7 }, { d: 'M-34 -660 L0 -548 L34 -660', c: '#a98a5c', w: 9, op: .6 }] },
    { k: 'plaid', d: 'M-52 -672 L-4 -606 L-8 -680 Z', deco: plaidDeco(-60, -690, 0, -600) },
    { k: 'plaid', d: 'M52 -672 L4 -606 L8 -680 Z', deco: plaidDeco(0, -690, 60, -600) },
    { k: 'teddy', circ: [[58, -500, 30], [36, -526, 12], [80, -526, 12]], flat: 1 },
    { k: 'teddyL', circ: [[58, -490, 13]], flat: 1 },
    { k: 'skinS', d: 'M-28 -708 L28 -708 L26 -650 L-26 -650 Z' },
    { k: 'skinS', circ: [[-162, -852, 36], [162, -852, 36]] },
    { k: 'skinS', d: 'M-166 -860 Q-170 -1010 0 -1018 Q170 -1010 166 -860 Q160 -730 0 -702 Q-160 -730 -166 -860 Z' },
    { k: 'hairS', d: 'M-178 -840 Q-196 -930 -160 -980 Q-150 -1032 -100 -1042 Q-60 -1082 -10 -1062 Q40 -1086 84 -1054 Q142 -1048 158 -1000 Q198 -958 178 -840 Q160 -890 132 -900 Q110 -948 60 -930 Q14 -968 -28 -936 Q-58 -958 -86 -944 Q-108 -948 -128 -900 Q-160 -892 -178 -840 Z',
      deco: [{ d: 'M-120 -980 Q-90 -1004 -60 -990 M-20 -1020 Q10 -1036 40 -1016 M70 -996 Q104 -1010 126 -984 M-150 -930 Q-140 -960 -112 -966', c: '#4a2a16', w: 6, op: .6 }], shine: 'M-110 -1000 Q-40 -1046 40 -1036' },
    { k: 'hairS', d: 'M-34 -942 Q-74 -896 -38 -868 Q-28 -902 -4 -918 Z' },
  ];
  const SANAD_FACE = { eyes: [[-62, -846], [62, -846]], ew: 35, eh: 41, ir: 25, brow: 'M-96 -904 Q-64 -924 -32 -908 M32 -908 Q64 -924 96 -904', nose: 'M-6 -800 Q4 -790 -8 -782', mouth: [0, -760, 36, 34], blush: [[-108, -786], [108, -786]], lashes: false };

  const MIRAI = [
    { k: 'hairM', circ: [[-208, -950, 62], [-196, -968, 44], [-232, -930, 40], [-214, -880, 38], [-176, -906, 40], [-246, -980, 34], [-200, -1018, 34]], curls: 1 },
    { k: 'hairM', circ: [[208, -950, 62], [196, -968, 44], [232, -930, 40], [214, -880, 38], [176, -906, 40], [246, -980, 34], [200, -1018, 34]], curls: 1 },
    { k: 'shoe', d: 'M-100 -4 Q-104 -46 -60 -50 L-22 -50 Q-10 -24 -15 0 Q-60 6 -100 -4 Z', deco: [{ d: 'M-102 -14 Q-60 -6 -15 -12', c: PAL.pink, w: 7, op: 1 }] },
    { k: 'shoe', d: 'M100 -4 Q104 -46 60 -50 L22 -50 Q10 -24 15 0 Q60 6 100 -4 Z', deco: [{ d: 'M102 -14 Q60 -6 15 -12', c: PAL.pink, w: 7, op: 1 }] },
    { k: 'legs', d: 'M-80 -360 Q0 -372 80 -360 L72 -46 L20 -46 L4 -252 L-4 -252 L-20 -46 L-72 -46 Z' },
    { k: 'card', d: 'M-102 -640 Q0 -672 102 -640 L136 -322 Q0 -296 -136 -322 Z', deco: [vLines(-134, 134, -660, -300, 14, '#d2c09c', 3, .5), { d: 'M-136 -352 Q0 -326 136 -352', c: '#c4ae86', w: 6, op: .8 }, { d: 'M0 -640 V-300', c: '#b9a27a', w: 4, op: .7 }] },
    { k: 'card', d: 'M-102 -612 Q-150 -520 -40 -478', w: 54, deco: [vLines(-170, -20, -640, -440, 14, '#d2c09c', 3, .5)] },
    { k: 'card', d: 'M102 -612 Q150 -520 40 -478', w: 54, deco: [vLines(20, 170, -640, -440, 14, '#d2c09c', 3, .5)] },
    { k: 'btn', circ: [[0, -590, 10], [0, -400, 10]], flat: 1 },
    { k: 'skinM', circ: [[-16, -476, 28], [16, -470, 28]] },
    { k: 'hood', d: 'M-108 -646 Q0 -592 108 -646 Q96 -714 0 -716 Q-96 -714 -108 -646 Z', deco: [{ d: 'M-90 -660 Q0 -618 90 -660', c: '#c9b48e', w: 5, op: .7 }] },
    { k: 'skinM', d: 'M-26 -712 L26 -712 L24 -660 L-24 -660 Z' },
    { k: 'skinM', d: 'M-156 -852 Q-160 -1000 0 -1008 Q160 -1000 156 -852 Q150 -730 0 -704 Q-150 -730 -156 -852 Z' },
    { k: 'gold', circ: [[-150, -786, 10], [150, -786, 10]], flat: 1 },
    { k: 'hairM', d: 'M-168 -846 Q-180 -996 -60 -1020 Q0 -1030 60 -1020 Q180 -996 168 -846 Q150 -930 92 -952 Q44 -940 6 -990 Q-36 -940 -92 -952 Q-150 -930 -168 -846 Z',
      deco: [{ d: 'M-130 -960 q10 -18 26 -8 M-60 -996 q10 -18 26 -8 M40 -996 q10 -18 26 -8 M104 -962 q10 -18 26 -8 M-150 -900 q10 -16 24 -6 M128 -900 q10 -16 24 -6', c: '#4f3020', w: 5, op: .7 }], shine: 'M-100 -990 Q-40 -1024 30 -1014' },
    { k: 'hairM', circ: [[-166, -840, 30], [-170, -790, 26], [166, -840, 30], [170, -790, 26]], curls: 1 },
    { k: 'bead', circ: [[-150, -1000, 14], [-134, -1020, 14], [150, -1000, 14], [134, -1020, 14]], flat: 1 },
  ];
  const MIRAI_FACE = { eyes: [[-58, -838], [58, -838]], ew: 37, eh: 43, ir: 27, brow: 'M-90 -900 Q-60 -916 -30 -904 M30 -904 Q60 -916 90 -900', nose: 'M-4 -792 Q4 -784 -6 -778', mouth: [0, -758, 17, 14], blush: [[-102, -780], [102, -780]], lashes: true };

  // ===== الأساليب =====
  const STYLES = {
    paper: { name: 'ورقٌ ونور المطوّر', shade: 'cel', shadeK: .22, light: [-14, -12], line: { c: '#2b1d14', w: 5, op: .85 }, partFilter: 'fxDrop', charFilter: 'fxSticker', grain: 1 },
    soft3d: { name: 'ثلاثي الأبعاد الناعم', shade: 'soft', shadeK: .34, light: [-18, -16], line: null, charFilter: 'fxRim', gloss: 1, sat: 1.08 },
    water: { name: 'ألوان مائية', shade: 'wet', shadeK: .2, light: [-16, -14], line: { c: '#5a3d2a', w: 3, op: .7, rough: 1 }, partFilter: 'fxWater', charFilter: 'fxBleed' },
    anime: { name: 'أنمي', shade: 'cel', shadeK: .26, light: [-18, -14], line: { c: '#3a2416', w: 4.5, op: 1 }, shineHair: 1, bigShine: 1 },
    vector: { name: 'متّجهي تحريري', shade: 'cel', shadeK: .16, light: [-20, -16], line: null, sat: 1.12, flatEyes: 1 },
    felt: { name: 'لبّاد', shade: 'puff', shadeK: .28, light: [-14, -12], line: null, stitch: 1, charFilter: 'fxFelt' },
  };
  const satur = (c, k) => { if (!k || k === 1) return c; const [r, g, b] = hx(c), m = (r + g + b) / 3; return '#' + [r, g, b].map(v => Math.max(0, Math.min(255, Math.round(m + (v - m) * k))).toString(16).padStart(2, '0')).join(''); };

  function shapeEl(p, fill, extra = '') {
    if (p.circ) return `<g fill="${fill}" ${extra}>${p.circ.map(([x, y, r]) => `<circle cx="${x}" cy="${y}" r="${r}"/>`).join('')}</g>`;
    if (p.w) return `<path d="${p.d}" fill="none" stroke="${fill}" stroke-width="${p.w}" stroke-linecap="round" ${extra}/>`;
    return `<path d="${p.d}" fill="${fill}" ${extra}/>`;
  }
  function part(p, S, defs) {
    const base = satur(PAL[p.k], S.sat), dark = mix(base, '#3a1f2a', S.shadeK), hi = mix(base, '#ffffff', .5), id = 'm' + (UID++), [lx, ly] = S.light;
    defs.push(`<mask id="${id}" maskUnits="userSpaceOnUse" x="-2000" y="-3000" width="4000" height="4000">${shapeEl(p, '#fff')}</mask>`);
    let inner = '';
    if (p.flat && S.shade !== 'soft') inner = shapeEl(p, base) + shapeEl(p, dark, `transform="translate(${-lx * .4} ${-ly * .4})" opacity=".5"`);
    else if (S.shade === 'cel') inner = shapeEl(p, dark) + shapeEl(p, base, `transform="translate(${lx} ${ly})"`);
    else if (S.shade === 'soft') inner = shapeEl(p, dark) + shapeEl(p, base, `transform="translate(${lx} ${ly})" filter="url(#blur14)"`) + shapeEl(p, hi, `transform="translate(${lx * 2.4} ${ly * 2.4})" filter="url(#blur24)" opacity=".55"`) + shapeEl(p, mix(base, '#ffb070', .35), `transform="translate(${-lx * 1.6} ${-ly * .6})" filter="url(#blur10)" opacity=".0"`);
    else if (S.shade === 'wet') inner = shapeEl(p, mix(base, '#ffffff', .12)) + shapeEl(p, dark, `transform="translate(${-lx} ${-ly})" filter="url(#blur10)" opacity=".55"`) + shapeEl(p, hi, `transform="translate(${lx * 1.6} ${ly * 1.6})" filter="url(#blur14)" opacity=".5"`);
    else if (S.shade === 'puff') inner = shapeEl(p, dark) + shapeEl(p, base, `transform="translate(${lx * .7} ${ly * .7})" filter="url(#blur10)"`) + shapeEl(p, hi, `transform="translate(${lx * 2} ${ly * 2})" filter="url(#blur24)" opacity=".35"`);
    for (const dc of p.deco || []) inner += `<path d="${dc.d}" fill="none" stroke="${S.shade === 'soft' || S.shade === 'puff' ? mix(dc.c, base, .35) : dc.c}" stroke-width="${dc.w}" opacity="${dc.op}" stroke-linecap="round"/>`;
    if (p.curls && S.line) inner += `<g fill="none" stroke="${mix(base, '#000', .3)}" stroke-width="4" opacity=".6">${p.circ.map(([x, y, r]) => `<path d="M${x - r * .4} ${y} a ${r * .35} ${r * .35} 0 1 1 ${r * .5} ${r * .2}"/>`).join('')}</g>`;
    if (p.shine && (S.shineHair || S.gloss)) inner += `<path d="${p.shine}" fill="none" stroke="${S.shineHair ? '#ffffff' : hi}" stroke-width="${S.shineHair ? 16 : 26}" opacity="${S.shineHair ? .55 : .45}" stroke-linecap="round" ${S.gloss ? 'filter="url(#blur10)"' : ''}/>`;
    let g = `<g mask="url(#${id})">${inner}</g>`;
    if (S.stitch && !p.flat) g += `<g class="stitch">${shapeEl(p, 'none', '')}</g>`;
    if (S.line) { const L = S.line; g += p.circ ? `<g fill="none" stroke="${L.c}" stroke-width="${L.w}" opacity="${L.op}" ${L.rough ? 'filter="url(#fxRough)"' : ''}>${p.circ.map(([x, y, r]) => `<circle cx="${x}" cy="${y}" r="${r}"/>`).join('')}</g>`
      : p.w ? '' : `<path d="${p.d}" fill="none" stroke="${L.c}" stroke-width="${L.w}" opacity="${L.op}" stroke-linejoin="round" ${L.rough ? 'filter="url(#fxRough)"' : ''}/>`; }
    if (p.w && S.line) { const L = S.line; g = `<path d="${p.d}" fill="none" stroke="${L.c}" stroke-width="${p.w + L.w * 2}" stroke-linecap="round" opacity="${L.op}" ${L.rough ? 'filter="url(#fxRough)"' : ''}/>` + g; }
    return S.partFilter ? `<g filter="url(#${S.partFilter})">${g}</g>` : g;
  }
  function face(F, S, skin) {
    const L = S.line ? S.line.c : '#3a2416';
    let s = '';
    for (const [x, y] of F.blush) s += `<ellipse cx="${x}" cy="${y}" rx="34" ry="20" fill="${PAL.blush}" opacity="${S.shade === 'soft' ? .45 : .55}" filter="url(#blur10)"/>`;
    for (const [x, y] of F.eyes) {
      if (S.flatEyes) { s += `<ellipse cx="${x}" cy="${y + 6}" rx="${F.ir * .7}" ry="${F.ir * .85}" fill="#2b1a10"/><circle cx="${x + 8}" cy="${y - 4}" r="7" fill="#fff"/>`; continue; }
      s += `<ellipse cx="${x}" cy="${y}" rx="${F.ew}" ry="${F.eh}" fill="#fff" stroke="${L}" stroke-width="${S.line ? S.line.w + 1 : 4}"/>`;
      s += `<circle cx="${x + 3}" cy="${y + 7}" r="${F.ir}" fill="${S.shade === 'soft' ? '#7a4422' : PAL.iris}"/>`;
      if (S.bigShine || S.gloss) s += `<circle cx="${x + 3}" cy="${y + 7}" r="${F.ir}" fill="url(#irisG)"/>`;
      s += `<circle cx="${x + 4}" cy="${y + 9}" r="${F.ir * .52}" fill="#140a04"/><circle cx="${x + 14}" cy="${y - 5}" r="${S.bigShine ? 11 : 8}" fill="#fff"/><circle cx="${x - 6}" cy="${y + 18}" r="4" fill="#fff"/>`;
      if (S.bigShine) s += `<path d="M${x - F.ew + 4} ${y - 8} Q ${x} ${y - F.eh - 14} ${x + F.ew - 4} ${y - 8}" fill="none" stroke="${L}" stroke-width="9" stroke-linecap="round"/>`;
      if (F.lashes) { const o = x < 0 ? -1 : 1; s += `<path d="M${x + o * (F.ew - 6)} ${y - 22} l${o * 16} -12 M${x + o * (F.ew - 2)} ${y - 8} l${o * 18} -6" stroke="${L}" stroke-width="5" stroke-linecap="round"/>`; }
    }
    s += `<path d="${F.brow}" fill="none" stroke="${PAL.brow}" stroke-width="8" stroke-linecap="round"/>`;
    s += `<path d="${F.nose}" fill="none" stroke="${mix(skin, '#5a2a1a', .5)}" stroke-width="5" stroke-linecap="round"/>`;
    const [mx, my, w, d] = F.mouth;
    s += `<path d="M${mx - w} ${my} Q ${mx} ${my + 6} ${mx + w} ${my} Q ${mx + w * .7} ${my + d} ${mx} ${my + d} Q ${mx - w * .7} ${my + d} ${mx - w} ${my} Z" fill="${PAL.mouth}" stroke="${L}" stroke-width="${S.line ? 3.5 : 0}" stroke-linejoin="round"/>`;
    s += `<path d="M${mx - w * .45} ${my + d * .8} Q ${mx} ${my + d * .45} ${mx + w * .45} ${my + d * .8} Q ${mx} ${my + d * 1.02} ${mx - w * .45} ${my + d * .8} Z" fill="${PAL.tongue}"/>`;
    return s;
  }
  function character(parts, F, skinKey, S, defs, tf, headTilt, headPivot) {
    // أجزاء الرأس تبدأ من أول جزء جلد للرأس (الأذنين/الرأس) — تُدار معاً لإمالة حيّة
    const headStart = parts.findIndex(p => p.k === skinKey && p.d && p.d.startsWith('M-1'));
    const earIdx = parts.findIndex((p, i) => p.k === skinKey && p.circ && i >= headStart - 1 && p.circ[0][1] < -800);
    const hs = Math.min(...[headStart, earIdx].filter(i => i >= 0));
    let body = '', head = '';
    parts.forEach((p, i) => { const g = part(p, S, defs); if (i >= hs || (p.k.startsWith('hair') && p.circ && p.circ[0][1] < -850)) head += g; else body += g; });
    head += face(F, S, PAL[skinKey]);
    return `<g transform="${tf}" ${S.charFilter ? `filter="url(#${S.charFilter})"` : ''}>${body}<g transform="translate(0 26) rotate(${headTilt} ${headPivot[0]} ${headPivot[1]})">${head}</g></g>`;
  }

  const DEFS = `
    <filter id="blur10" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="10"/></filter>
    <filter id="blur14" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>
    <filter id="blur24" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="24"/></filter>
    <radialGradient id="irisG" cx=".5" cy=".75" r=".6"><stop offset="0" stop-color="#e0a060" stop-opacity=".8"/><stop offset="1" stop-color="#e0a060" stop-opacity="0"/></radialGradient>
    <filter id="fxSticker" x="-15%" y="-10%" width="130%" height="120%"><feMorphology in="SourceAlpha" operator="dilate" radius="12" result="d"/><feFlood flood-color="#fffaf0"/><feComposite in2="d" operator="in" result="white"/><feGaussianBlur in="d" stdDeviation="12" result="sb"/><feOffset in="sb" dx="10" dy="16" result="so"/><feFlood flood-color="#3a2410" flood-opacity=".35"/><feComposite in2="so" operator="in" result="shadow"/><feMerge><feMergeNode in="shadow"/><feMergeNode in="white"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <filter id="fxDrop" x="-20%" y="-20%" width="140%" height="150%"><feGaussianBlur in="SourceAlpha" stdDeviation="4"/><feOffset dx="3" dy="6" result="o"/><feFlood flood-color="#2b1d14" flood-opacity=".28"/><feComposite in2="o" operator="in" result="sh"/><feMerge><feMergeNode in="sh"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <filter id="fxRim" x="-20%" y="-10%" width="140%" height="120%"><feOffset in="SourceAlpha" dx="-10" dy="4" result="sh"/><feComposite in="SourceAlpha" in2="sh" operator="out" result="edge"/><feGaussianBlur in="edge" stdDeviation="4" result="eb"/><feFlood flood-color="#fff2d0" flood-opacity=".95"/><feComposite in2="eb" operator="in" result="rim"/><feComposite in="rim" in2="SourceAlpha" operator="in" result="rim2"/>
      <feGaussianBlur in="SourceAlpha" stdDeviation="16" result="ab"/><feOffset in="ab" dx="14" dy="22" result="ao"/><feFlood flood-color="#3a2a40" flood-opacity=".35"/><feComposite in2="ao" operator="in" result="ash"/><feMerge><feMergeNode in="ash"/><feMergeNode in="SourceGraphic"/><feMergeNode in="rim2"/></feMerge></filter>
    <filter id="fxWater" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="3" seed="3" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="7" result="dsp"/><feTurbulence type="fractalNoise" baseFrequency=".7" numOctaves="2" seed="8" result="g"/><feColorMatrix in="g" type="matrix" values="0 0 0 0 .3  0 0 0 0 .2  0 0 0 0 .15  0 0 0 .5 0" result="gc"/><feComposite in="gc" in2="dsp" operator="in" result="gran"/><feMerge><feMergeNode in="dsp"/><feMergeNode in="gran"/></feMerge></filter>
    <filter id="fxBleed" x="-10%" y="-10%" width="120%" height="120%"><feMorphology in="SourceAlpha" operator="erode" radius="3" result="er"/><feComposite in="SourceAlpha" in2="er" operator="out" result="edge"/><feGaussianBlur in="edge" stdDeviation="1.5" result="eb"/><feFlood flood-color="#5a3420" flood-opacity=".35"/><feComposite in2="eb" operator="in" result="ed"/><feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="ed"/></feMerge></filter>
    <filter id="fxRough" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".09" numOctaves="2" seed="5" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="4"/></filter>
    <filter id="fxFelt" x="-15%" y="-10%" width="130%" height="125%"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="3" seed="11" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="5" result="fz"/><feDiffuseLighting in="n" surfaceScale="2.2" lighting-color="#ffffff" result="lit"><feDistantLight azimuth="225" elevation="55"/></feDiffuseLighting><feComposite in="fz" in2="lit" operator="arithmetic" k1="1.15" k2="0" k3="0" k4="0" result="tex"/><feComposite in="tex" in2="fz" operator="in" result="tx"/>
      <feGaussianBlur in="SourceAlpha" stdDeviation="10" result="ab"/><feOffset in="ab" dx="8" dy="14" result="ao"/><feFlood flood-color="#2a1a2a" flood-opacity=".4"/><feComposite in2="ao" operator="in" result="ash"/><feMerge><feMergeNode in="ash"/><feMergeNode in="tx"/></feMerge></filter>
    <filter id="fxPaper" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="3" seed="2"/><feColorMatrix values="0 0 0 0 .35  0 0 0 0 .25  0 0 0 0 .15  0 0 0 .16 0"/></filter>
    <filter id="fxPaperW" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".04" numOctaves="4" seed="6"/><feColorMatrix values="0 0 0 0 .45  0 0 0 0 .38  0 0 0 0 .3  0 0 0 .22 0"/></filter>
    <filter id="fxFeltBg" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="3" seed="21" result="n"/><feDiffuseLighting in="n" surfaceScale="1.6" lighting-color="#fff" result="l"><feDistantLight azimuth="225" elevation="60"/></feDiffuseLighting><feComposite in="SourceGraphic" in2="l" operator="arithmetic" k1="1.1" k2="0" k3="0" k4="0"/></filter>
    <pattern id="dotsP" width="16" height="16" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><circle cx="8" cy="8" r="3" fill="#2b1d14" opacity=".16"/></pattern>`;

  // ===== الخلفيات =====
  const BG = {
    paper: () => `<rect width="1080" height="1350" fill="#f6ecd8"/>
      <g filter="url(#fxDrop)"><g transform="translate(820 250)">${[...Array(14)].map((_, i) => `<path transform="rotate(${i * 360 / 14})" d="M-16 -128 L16 -128 L0 -${185 + (i % 2) * 22} Z" fill="${i % 2 ? '#ffcf7a' : '#ffb85a'}"/>`).join('')}<circle r="104" fill="#ffc94a"/><path d="M0 -104 A104 104 0 0 1 0 104 Z" fill="#e8892a" opacity=".3"/><circle r="104" fill="url(#dotsP)" opacity=".7"/></g></g>
      ${[[180, 300, 1], [470, 200, .8]].map(([x, y, s]) => `<g filter="url(#fxDrop)" transform="translate(${x} ${y}) scale(${s})"><path d="M-120 40 Q -120 -2 -70 4 Q -50 -42 6 -24 Q 50 -60 94 -12 Q 136 -6 130 40 Z" fill="#fffaf0" stroke="#2b1d14" stroke-opacity=".3" stroke-width="3"/></g>`).join('')}
      <g filter="url(#fxDrop)"><path d="M-20 900 Q 200 720 460 840 Q 720 700 1100 860 V1350 H-20Z" fill="#c4b3e0"/><path d="M-20 1010 Q 300 900 600 960 Q 850 900 1100 990 V1350 H-20Z" fill="#7cc79a"/><path d="M-20 1120 Q 540 1060 1100 1120 V1350 H-20Z" fill="#a9da8a"/></g>
      <rect y="1200" width="1080" height="150" fill="url(#dotsP)"/>
      <g fill="#ffd27a" filter="url(#blur10)" opacity=".9">${[[150, 520], [260, 450], [380, 500], [930, 560], [1000, 470]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="9"/>`).join('')}</g>
      <path d="M150 520 L260 450 L380 500 M930 560 L1000 470" stroke="#ffd27a" stroke-width="4" opacity=".8"/>
      <ellipse cx="540" cy="1250" rx="430" ry="40" fill="#5a8a4a" opacity=".25"/>`,
    paperTop: () => `<rect width="1080" height="1350" filter="url(#fxPaper)"/>`,
    soft3d: () => `<defs><radialGradient id="st" cx=".5" cy=".35" r=".8"><stop offset="0" stop-color="#fff4e2"/><stop offset=".55" stop-color="#ffd9b8"/><stop offset="1" stop-color="#e79c86"/></radialGradient><radialGradient id="fl" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#5a3040" stop-opacity=".45"/><stop offset="1" stop-color="#5a3040" stop-opacity="0"/></radialGradient></defs>
      <rect width="1080" height="1350" fill="url(#st)"/>
      <g filter="url(#blur24)" opacity=".55">${[[130, 260, 70, '#ffe7a8'], [950, 200, 90, '#ffffff'], [880, 520, 50, '#ffc0a0'], [200, 640, 40, '#fff0c8'], [700, 140, 36, '#ffd6e0']].map(([x, y, r, c]) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${c}"/>`).join('')}</g>
      <path d="M0 1080 Q 540 1010 1080 1080 V1350 H0 Z" fill="#f3b89c"/><path d="M0 1080 Q 540 1010 1080 1080" stroke="#fff" stroke-opacity=".5" stroke-width="6" fill="none" filter="url(#blur10)"/>
      <ellipse cx="540" cy="1252" rx="420" ry="46" fill="url(#fl)"/>`,
    water: () => `<rect width="1080" height="1350" fill="#fbf7ee"/>
      <g filter="url(#fxWater)" opacity=".75">
        <path d="M-40 160 Q 300 60 640 150 Q 900 210 1120 120 V 620 Q 700 700 300 600 Q 80 560 -40 640 Z" fill="#cfe6f2"/>
        <circle cx="860" cy="250" r="110" fill="#ffe3a0" opacity=".85"/>
        <path d="M-40 980 Q 300 880 620 950 Q 880 1000 1120 930 V1350 H-40Z" fill="#cde8b8"/>
        <path d="M-40 1100 Q 540 1040 1120 1110 V1350 H-40Z" fill="#b5dca0" opacity=".9"/>
        ${[[120, 1150, '#ffb3c4'], [200, 1190, '#ffd48a'], [880, 1160, '#c9b3ff'], [960, 1200, '#ffb3c4'], [70, 1230, '#a8d8ff'], [1010, 1120, '#ffd48a']].map(([x, y, c]) => `<circle cx="${x}" cy="${y}" r="22" fill="${c}"/>`).join('')}
      </g><rect width="1080" height="1350" filter="url(#fxPaperW)"/>`,
    anime: () => `<defs><linearGradient id="as" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2f7fe0"/><stop offset=".6" stop-color="#76b8f5"/><stop offset="1" stop-color="#c8e6ff"/></linearGradient></defs>
      <rect width="1080" height="1350" fill="url(#as)"/>
      ${[[260, 420, 1.4], [820, 330, 1.1], [600, 640, .8]].map(([x, y, s]) => `<g transform="translate(${x} ${y}) scale(${s})"><path d="M-200 60 Q -210 -20 -130 -20 Q -120 -110 -30 -100 Q 20 -170 100 -110 Q 190 -120 190 -30 Q 250 -10 230 60 Z" fill="#ffffff"/><path d="M-200 60 Q -100 20 0 40 Q 120 10 230 60 Z" fill="#c9d9f0"/><path d="M-130 -20 Q -60 -40 -30 -100" stroke="#c9d9f0" stroke-width="10" fill="none"/></g>`).join('')}
      <path d="M-20 1040 Q 540 940 1100 1050 V1350 H-20Z" fill="#5cbf5a"/><path d="M-20 1040 Q 540 940 1100 1050 V1080 Q 540 980 -20 1080Z" fill="#8ee07a"/><path d="M-20 1150 Q 540 1100 1100 1160 V1350 H-20Z" fill="#43a148"/>
      <g stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".8"><path d="M80 760 H260 M140 800 H300 M820 780 H1000 M760 820 H900"/></g>`,
    vector: () => `<rect width="1080" height="1350" fill="#f4ecff"/>
      <circle cx="820" cy="300" r="210" fill="#ffd36e"/><circle cx="820" cy="300" r="150" fill="#ffc23e"/>
      <path d="M90 1100 V560 A 210 210 0 0 1 510 560 V1100 Z" fill="#ffd6e7"/><path d="M630 1100 V700 A 170 170 0 0 1 970 700 V1100 Z" fill="#c9f0e4"/>
      <rect y="1100" width="1080" height="250" fill="#7d6bd6"/><rect y="1100" width="1080" height="18" fill="#6a58c4"/>
      <path d="M150 1252 L 720 1252 L 900 1350 L 330 1350 Z" fill="#5b4ab8" opacity=".45"/>
      ${[[160, 300, '#7d6bd6', 0], [300, 180, '#ff8fb0', 30], [980, 620, '#3ec7a8', 15], [80, 880, '#ffc23e', 45], [1000, 900, '#ff8fb0', 60]].map(([x, y, c, a]) => `<rect x="${x}" y="${y}" width="26" height="26" rx="5" fill="${c}" transform="rotate(${a} ${x + 13} ${y + 13})"/>`).join('')}`,
    felt: () => `<g filter="url(#fxFeltBg)"><rect width="1080" height="1350" fill="#9fd3e8"/><circle cx="830" cy="260" r="120" fill="#ffcf4a"/>
      ${[[230, 320], [560, 220]].map(([x, y]) => `<path transform="translate(${x} ${y})" d="M-120 40 Q -120 -2 -70 4 Q -50 -42 6 -24 Q 50 -60 94 -12 Q 136 -6 130 40 Z" fill="#fff8f0"/>`).join('')}
      <path d="M-20 960 Q 260 820 560 920 Q 820 840 1100 940 V1350 H-20Z" fill="#7ac36a"/><path d="M-20 1110 Q 540 1040 1100 1110 V1350 H-20Z" fill="#5aa851"/></g>
      <g fill="none" stroke="#fffaf0" stroke-width="4" stroke-dasharray="12 9" opacity=".85"><circle cx="830" cy="260" r="104"/><path d="M-20 980 Q 260 840 560 940 Q 820 860 1100 960"/><path d="M-20 1130 Q 540 1060 1100 1130"/></g>
      ${[[110, 1180, '#ff8fb0'], [230, 1230, '#ffd23f'], [880, 1190, '#c08aff'], [990, 1240, '#ff8fb0']].map(([x, y, c]) => `<g filter="url(#fxFeltBg)"><circle cx="${x}" cy="${y}" r="26" fill="${c}"/></g><g fill="#4a2c1a"><circle cx="${x - 6}" cy="${y}" r="4"/><circle cx="${x + 6}" cy="${y}" r="4"/></g>`).join('')}`,
  };

  // بطاقة الرقم واسم الأسلوب (أعلى اليمين) لتحديد الأسلوب بسهولة
  function label(name, title) { const n = Object.keys(STYLES).indexOf(name) + 1;
    return `<g filter="url(#fxDrop)"><rect x="560" y="40" width="480" height="104" rx="52" fill="#fffaf0" opacity=".94"/><circle cx="988" cy="92" r="40" fill="#2b1d14"/></g>
      <text x="988" y="108" text-anchor="middle" font-family="Sch, DejaVu Sans" font-weight="700" font-size="46" fill="#fffaf0">${n}</text>
      <text x="930" y="108" text-anchor="start" direction="rtl" font-family="Sch, DejaVu Sans" font-weight="700" font-size="48" fill="#2b1d14">${title}</text>`; }
  window.render = name => {
    const S = STYLES[name], defs = [];
    const sanad = character(SANAD, SANAD_FACE, 'skinS', S, defs, 'translate(330 1250) scale(.98)', -5, [0, -700]);
    const mirai = character(MIRAI, MIRAI_FACE, 'skinM', S, defs, 'translate(745 1250) scale(.95)', 7, [0, -704]);
    const svg = document.getElementById('v');
    svg.innerHTML = `<defs>${DEFS}${defs.join('')}</defs>${BG[name]()}${sanad}${mirai}${name === 'paper' ? BG.paperTop() : ''}${label(name, S.name)}`;
    // غرز اللبّاد: خط متقطع داخل كل قطعة (يُقلَّص حول مركزها)
    svg.querySelectorAll('.stitch').forEach(g => { const el = g.firstElementChild, b = el.getBBox(), cx = b.x + b.width / 2, cy = b.y + b.height / 2, k = el.getAttribute('stroke-width') ? 1 : .9;
      if (b.width < 30) { g.remove(); return; }
      if (el.tagName === 'path' && el.getAttribute('fill') === 'none') { g.remove(); return; }
      el.setAttribute('fill', 'none'); el.setAttribute('stroke', '#fffaf0'); el.setAttribute('stroke-width', '3.5'); el.setAttribute('stroke-dasharray', '11 8'); el.setAttribute('opacity', '.75');
      el.querySelectorAll && el.querySelectorAll('circle').forEach(c => c.setAttribute('r', +c.getAttribute('r') * .82));
      el.setAttribute('transform', `translate(${cx} ${cy}) scale(${k}) translate(${-cx} ${-cy})`); });
    return S.name;
  };
  window.STYLE_NAMES = Object.keys(STYLES);
})();
