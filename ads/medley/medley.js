// «ميدلي الأساليب»: نفس الأغنية ونفس الرقصة (pose من dance2.js)، والأسلوب الفني يتبدّل كل 10–13 ث على نبضة، بومضة.
// الأساليب: كرتون · حبر على ورق · بكسل · سبورة · كوميكس · نيون ذهبي · PS2 · ستيك مان · ظلال الغروب · كرتون ليلي (الختام).
(() => {
  const base = window.seek, NB = t => BEATS.reduce((a, b) => Math.abs(b - t) < Math.abs(a - t) ? b : a, BEATS[0]);
  const SEGS = [[0, 'cartoon'], [NB(13.4), 'doodle'], [NB(25.6), 'pixel'], [NB(37.8), 'chalk'], [NB(50.0), 'comic'], [NB(62.2), 'neon'],
    [NB(72.4), 'ps2'], [NB(82.0), 'stick'], [NB(94.2), 'sil'], [NB(106.4), 'cartoon']];
  const styleAt = t => { let s = SEGS[0]; for (const g of SEGS) if (t >= g[0]) s = g; return s; };
  const BEACH = ['clouds', 'waves', 'palms', 'shells', 'lanterns', 'stars', 'sunG', 'moonG', 'fireworks', 'night'];
  const G = 14, snap = v => Math.round(v / G) * G;
  // خلفيات الأساليب (تُبنى مرة وتتحرك بالزمن)
  function bg(st, t) {
    if (st === 'doodle') { let s = `<rect x="-200" y="-200" width="1480" height="2320" fill="#fbf7ec"/>`;
      for (let y = 100; y < 1920; y += 64) s += `<path d="M-200 ${y} H1280" stroke="#9cc3e6" stroke-width="3"/>`;
      s += `<path d="M150 -200 V2120" stroke="#e88" stroke-width="4"/>`;
      s += `<g filter="url(#fxInk)" fill="none" stroke="#1d3f9e" stroke-width="6" stroke-linecap="round"><circle cx="860" cy="320" r="80"/>${[...Array(10)].map((_, i) => { const a = i / 10 * Math.PI * 2 + t * .3; return `<path d="M${860 + Math.cos(a) * 105} ${320 + Math.sin(a) * 105} L${860 + Math.cos(a) * 150} ${320 + Math.sin(a) * 150}"/>`; }).join('')}
        <path d="M-50 1330 Q 300 1270 600 1320 T 1150 1300"/><path d="M80 1330 Q 100 1100 60 900 M60 900 q 80 -40 160 10 M60 900 q -60 -30 -120 20 M60 900 q 40 -90 120 -100"/>
        <path d="M200 520 q 30 -40 70 -10 q 30 -30 60 0 q 30 0 30 30 h -170 z"/><path d="M560 620 q 30 -40 70 -10 q 30 -30 60 0 q 30 0 30 30 h -170 z"/></g>`; return s; }
    if (st === 'pixel') { let s = ''; for (let i = 0; i < 7; i++) s += `<rect x="-200" y="${i * 190 - 200}" width="1480" height="191" fill="${hexL('#3E8EF0', '#ADD9FB', i / 6)}"/>`;
      s += `<rect x="-200" y="1130" width="1480" height="990" fill="#ADD9FB"/>`; const f = Math.floor(t * 30), CAND = ['#F25C8F', '#FFD23F', '#2EC4B6', '#5E60CE'];
      for (let k = 0; k < 3; k++) { const x = snap(((k * 380 + f * .8) % 1400) - 200), y = 220 + k * 170; s += `<g fill="#fff"><rect x="${x}" y="${y + 28}" width="${G * 10}" height="${G * 3}"/><rect x="${x + 28}" y="${y}" width="${G * 6}" height="${G * 2}"/></g>`; }
      for (let i = -1; i < 10; i++) { const off = (f * 2.4) % 1400, x = snap(i * 154 - off), w = snap(112 + (i * 37 % 3) * 28), h = snap(280 + ((i + 20) * 97 % 5) * 70), y = 1330 - h;
        s += `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${CAND[(i + 40) % 4]}"/>`; for (let wy = y + 28; wy < 1310; wy += 42) for (let wx = x + 14; wx < x + w - 14; wx += 42) s += `<rect x="${wx}" y="${wy}" width="${G}" height="${G}" fill="#FFF6C2"/>`; }
      s += `<rect x="-200" y="1330" width="1480" height="800" fill="#38b764"/><rect x="-200" y="1330" width="1480" height="${G}" fill="#a7f070"/>`;
      return `<g shape-rendering="crispEdges">${s}</g>`; }
    if (st === 'chalk') { const draw = (d, col, i, w = 7) => { const k = clamp(((t - SEGS[3][0]) * 30 - i * 4) / 20); return `<path d="${d}" pathLength="1" stroke-dasharray="1" stroke-dashoffset="${1 - k}" fill="none" stroke="${col}" stroke-width="${w}" stroke-linecap="round"/>`; };
      return `<rect x="-200" y="-200" width="1480" height="2320" fill="url(#board)"/><g filter="url(#fxChalk)">${draw('M-100 1330 Q 300 1270 700 1310 T 1180 1290', '#F4F1E8', 0)}${draw('M-100 1100 q 60 -30 120 0 t 120 0 t 120 0 t 120 0 t 120 0 t 120 0 t 120 0 t 120 0 t 120 0 t 120 0', '#9fd3ff', 2, 5)}
        ${draw('M860 320 m -80 0 a 80 80 0 1 0 160 0 a 80 80 0 1 0 -160 0', '#F7E27A', 4)}${draw('M70 1360 Q 100 1100 60 860 M60 860 q 90 -40 170 20 M60 860 q -60 -40 -130 20 M60 860 q 40 -100 130 -110', '#7cff9b', 6)}
        ${draw('M200 520 q 30 -40 70 -10 q 30 -30 60 0 q 30 0 30 30 h -170 z', '#F4F1E8', 8, 5)}${draw('M600 460 q 30 -40 70 -10 q 30 -30 60 0 q 30 0 30 30 h -170 z', '#F59AB0', 10, 5)}</g>`; }
    if (st === 'comic') { let s = `<rect x="-200" y="-200" width="1480" height="2320" fill="#7CC6F2"/><rect x="-200" y="-200" width="1480" height="2320" fill="url(#halftone)" opacity=".55"/>`;
      const PR = ['#E63946', '#1D6FD8', '#F6C90E'], off = (t * 90) % 190;
      for (let i = -1; i < 8; i++) { const k = i + Math.floor(t * 90 / 190), x = i * 190 - off, h = 380 + (k * 97 % 5) * 80, y = 1330 - h;
        s += `<rect x="${x}" y="${y}" width="170" height="${h}" fill="${PR[((k % 3) + 3) % 3]}" stroke="#111" stroke-width="7"/><rect x="${x}" y="${y}" width="170" height="${h}" fill="url(#halfDark)"/>`;
        for (let r = 0; r < 3; r++) s += `<rect x="${x + 30}" y="${y + 40 + r * 90}" width="40" height="44" fill="#fff8dc" stroke="#111" stroke-width="5"/><rect x="${x + 100}" y="${y + 40 + r * 90}" width="40" height="44" fill="#fff8dc" stroke="#111" stroke-width="5"/>`; }
      s += `<rect x="-200" y="1330" width="1480" height="800" fill="#ffd166" stroke="#111" stroke-width="7"/><rect x="-200" y="1330" width="1480" height="800" fill="url(#halfDark)"/>`;
      const { b, p } = beatAt(t); if (b % 4 === 0) { const k = eob(p * 2.5), pts = [...Array(24)].map((_, i) => { const a = i / 24 * Math.PI * 2, r = (i % 2 ? 90 : 160) * clamp(k); return `${Math.cos(a) * r},${Math.sin(a) * r}`; }).join(' ');
        s += `<polygon transform="translate(${b % 8 === 0 ? 220 : 860} 620) rotate(${b * 7})" points="${pts}" fill="#F6C90E" stroke="#111" stroke-width="8" opacity="${1 - clamp(p)}"/>`; }
      return s; }
    if (st === 'neon') { const dots = (pts, r = 3.5) => pts.map(([x, y]) => `<circle cx="${x.toFixed(0)}" cy="${y.toFixed(0)}" r="${r}" fill="#F2C14E"/>`).join(''), ln = (x1, y1, x2, y2, st2 = 22) => { const n = Math.max(2, Math.hypot(x2 - x1, y2 - y1) / st2 | 0); return [...Array(n + 1)].map((_, i) => [lerp(x1, x2, i / n), lerp(y1, y2, i / n)]); };
      let P = []; for (let x = -100; x < 1200; x += 24) P.push([x, 1330 + Math.sin(x * .01 + t) * 8]);
      for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; P = P.concat(ln(860 + Math.cos(a) * 60, 320 + Math.sin(a) * 60, 860 + Math.cos(a) * 140, 320 + Math.sin(a) * 140, 20)); }
      const bx = 1300 - ((t - SEGS[5][0]) * 120) % 2400; P = P.concat(ln(bx, 1180, bx + 900, 1180, 18)); [bx + 200, bx + 700].forEach(px => { P = P.concat(ln(px, 1180, px, 900, 18)); });
      for (let x = bx; x < bx + 900; x += 30) { const u = (x - bx) / 450 % 1; P.push([x, 900 + Math.sin(Math.PI * u) * 200]); }
      return `<rect x="-200" y="-200" width="1480" height="2320" fill="url(#neonBg)"/><g filter="url(#fxGlow)">${dots(P)}</g>`; }
    if (st === 'ps2') { let s = `<rect x="-200" y="-200" width="1480" height="2320" fill="url(#dusk)"/>`;
      s += `<polygon points="${[...Array(6)].map((_, i) => { const a = Math.PI / 3 * i + t * .2; return `${540 + Math.cos(a) * 150},${480 + Math.sin(a) * 150}`; }).join(' ')}" fill="#ffb3d1"/>`;
      [[.3, 1050, 260, '#5c4f9a', '#4a3f85'], [.7, 1200, 330, '#4b4088', '#3a3172']].forEach(([par, b0, h, c1, c2], d) => { const off = (t * 40 * par) % 360; for (let i = -1; i < 5; i++) { const x = i * 360 - off + d * 90; s += `<polygon points="${x},${b0} ${x + 180},${b0 - h} ${x + 180},${b0}" fill="${c1}"/><polygon points="${x + 180},${b0 - h} ${x + 360},${b0} ${x + 180},${b0}" fill="${c2}"/>`; } });
      for (let r = 0; r < 12; r++) { const y0 = 1330 + r * r * 4.5 + r * 12, y1 = 1330 + (r + 1) * (r + 1) * 4.5 + (r + 1) * 12; for (let c2 = -9; c2 < 9; c2++) { const s0 = 1 + r * .35, s1 = 1 + (r + 1) * .35, ox = (t * 80) % 160;
        s += `<polygon points="${540 + (c2 * 80 - ox) * s0},${y0} ${540 + ((c2 + 1) * 80 - ox) * s0},${y0} ${540 + ((c2 + 1) * 80 - ox) * s1},${y1} ${540 + (c2 * 80 - ox) * s1},${y1}" fill="${(r + c2) % 2 ? '#5D5980' : '#6B6790'}"/>`; } }
      return s; }
    if (st === 'stick') { // عالم ستيك مان المرسوم: غرفة حفلة دافئة بضوء مصباح
      let s = `<rect x="-200" y="-200" width="1480" height="2320" fill="#3a2a20"/>`; for (let i = 0; i < 14; i++) s += `<path d="M${-200 + i * 110} 200 q30 40 0 90" stroke="#4a3828" stroke-width="7" fill="none"/>`;
      s += `<rect x="-200" y="1330" width="1480" height="800" fill="#6b4a2e"/>`; for (let i = 0; i < 14; i++) s += `<path d="M${-200 + i * 120} 1330 L${-300 + i * 140} 2120" stroke="#4e341f" stroke-width="6"/>`;
      s += `<path d="M-200 1330 H1280" stroke="#151312" stroke-width="8"/><rect x="380" y="380" width="320" height="380" rx="10" fill="#1b2a4a" stroke="#151312" stroke-width="8"/><circle cx="600" cy="480" r="34" fill="#f5f3dc"/>`;
      s += [...Array(7)].map((_, i) => `<circle cx="${80 + i * 150}" cy="${170 + (i % 2) * 30}" r="18" fill="${COLS[i % 6]}"/>`).join('') + `<path d="M0 160 Q 540 240 1080 160" stroke="#151312" stroke-width="3" fill="none"/>`;
      return s + SK.paintTex() + SK.light(540, 300, 1300, '#ffcc7a', .55, .45, 'stl'); }
    if (st === 'sil') { const sunY = 1010 + (t - SEGS[8][0]) * 6;
      return `<rect x="-200" y="-200" width="1480" height="2320" fill="url(#sunset)"/><circle cx="540" cy="${sunY}" r="300" fill="#ffe0a0" opacity=".95"/>
        <rect x="-200" y="1250" width="1480" height="120" fill="#ff7a5c" opacity=".55"/><path d="M-200 1330 Q 300 1290 700 1320 T 1280 1300 V2120 H-200 Z" fill="#1a0b20"/>
        <g fill="#1a0b20">${palmSil(60, 1340, 1.2, 1)}${palmSil(1030, 1330, 1.05, -1)}</g>
        ${[...Array(5)].map((_, i) => { const x = ((i * 260 + t * 50) % 1400) - 160, y = 420 + (i % 3) * 90 + Math.sin(t * 2 + i) * 10; return `<path d="M${x} ${y} q 18 -16 36 0 q 18 -16 36 0" stroke="#1a0b20" stroke-width="7" fill="none" stroke-linecap="round"/>`; }).join('')}`; }
    return '';
  }
  function palmSil(x, y, s, f) { return `<g transform="translate(${x} ${y}) scale(${f * s} ${s})"><path d="M0 0 Q 30 -200 10 -420 L 40 -420 Q 60 -200 34 0 Z"/>${[-70, -30, 10, 50, 90].map((a, i) => `<path d="M24 -420 q ${Math.cos(a * Math.PI / 180) * 160} ${-60 + i * 25} ${Math.cos(a * Math.PI / 180) * 300} ${60 + Math.abs(a)}" stroke="#1a0b20" stroke-width="40" fill="none" stroke-linecap="round"/>`).join('')}</g>`; }
  // ستيك مان بنفس وضعيات الرقصة
  function sticks(t) {
    let s = SK.defs(Math.floor(t * 30) % 97);
    for (const who of ['S', 'M']) { const P = pose(who, t), cx = (who === "S" ? 370 : 720) + P.x + P.enter, sc = 1.9;
      const g = SK.stick({ x: cx, y: 1712 - 180 * sc - P.j, s: sc, dir: 0, lean: P.tilt * .6, head: 0, aR: [-P.aL, -10], aL: [-P.aR, 10], lL: [10, 0], lR: [-10, 0],
        face: { eyes: P.mo > .8 ? 'happy' : 'open', mouth: P.mo > .45 ? 'grin' : 'smile' }, acc: who === 'S' ? { cap: '#ff7a1a' } : { hair: '#3f2d5c', blush: 1 } });
      const c = Math.cos(P.sp), sx = Math.abs(c) < .08 ? .08 : c;
      s += `<g transform="translate(${cx} 0) scale(${sx.toFixed(3)} 1) translate(${-cx} 0)">${g}</g>`; }
    return s;
  }
  let lastSt = null;
  window.seek = t => {
    const [st0, st] = styleAt(t), root = document.getElementById('v');
    if (st !== lastSt) { root.setAttribute('class', 'sk-' + st); lastSt = st;
      const showBeach = st === 'cartoon'; BEACH.forEach(id => { const e = document.getElementById(id); if (e) e.style.display = showBeach ? '' : 'none'; });
      ['S', 'M'].forEach(w => { const e = document.getElementById(w); e.removeAttribute('filter');
        const f = { pixel: 'fxPix', chalk: 'fxChalk', doodle: 'fxInk', neon: 'fxGlow', ps2: 'fxPoster', comic: 'fxComic' }[st]; if (f) e.setAttribute('filter', `url(#${f})`); }); }
    base(t);
    document.getElementById('alt').innerHTML = st === 'cartoon' ? '' : bg(st, t);
    document.getElementById('stickL').innerHTML = st === 'stick' ? sticks(t) : '';
    // الشاطئ (السماء والبحر والرمل) يُخفى تحت الخلفيات الأخرى لأنها تغطي الإطار كاملاً
    const fl = Math.max(0, 1 - Math.abs(t - st0) / .18); document.getElementById('flash').setAttribute('opacity', (st0 > 0 ? fl * .85 : 0).toFixed(2));
    return true;
  };
  window.engineReady = Promise.resolve(true); window.seek(0);
})();
