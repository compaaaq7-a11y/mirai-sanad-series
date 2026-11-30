// styles.js — مكتبة أساليبنا الخمسة (SVG 1080×1920، حتمية: كل شيء دالة في الزمن t).
// الاستعمال: <script>window.STYLE='pixel'; window.TITLE='…'; window.WORD='…'; window.WORD_AT=2.0</script><script src="styles.js"></script>
// الأساليب: pixel · chalk · glow · ps2 · comic. لكلٍّ «حركة توقيع» واحدة تظهر عند الكلمة WORD_AT (ث).
const W = 1080, H = 1920, FPS = 30;
const C = (a, b, k) => a + (b - a) * k, cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const eob = p => { p = cl(p); const c = 1.7; return 1 + (c + 1) * Math.pow(p - 1, 3) + c * Math.pow(p - 1, 2); };
const rnd = s => () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
const hexLerp = (a, b, k) => '#' + [1, 3, 5].map(i => Math.round(C(parseInt(a.substr(i, 2), 16), parseInt(b.substr(i, 2), 16), k)).toString(16).padStart(2, '0')).join('');
const FONTS = { tajawal: 'Tajawal-800-arabic', tajawal5: 'Tajawal-500-arabic', ruqaa: 'ArefRuqaa-700-arabic', lalezar: 'Lalezar-400-arabic', marhey: 'Marhey-700-arabic', schez: 'ScheherazadeNew-700-arabic' };

/* ---------- 1. Pixel Art ---------- */
const PLANE_BMP = ['......w.....', '.....ww.....', 'rrrrrwwrrrr.', '.rrwwwwwwwwy', 'rrrrrwwrrrr.', '.....ww.....', '....www.....'];
function pixel(t) {
  const G = 12, sn = v => Math.round(v / G) * G, f = Math.floor(t * FPS);
  const bands = 7; let s = '';
  for (let i = 0; i < bands; i++) s += `<rect x="0" y="${i * 180}" width="${W}" height="181" fill="${hexLerp('#3E8EF0', '#ADD9FB', i / (bands - 1))}"/>`;
  s += `<rect x="0" y="1260" width="${W}" height="660" fill="#ADD9FB"/>`;
  // غيوم بطيئة
  for (let k = 0; k < 4; k++) { const x = sn(((k * 330 + f * 0.6) % (W + 300)) - 200), y = 220 + k * 150;
    s += `<g fill="#fff">${[[0, 24, 120, 36], [24, 0, 72, 24], [96, 12, 48, 24]].map(([a, b, w, h]) => `<rect x="${x + a}" y="${y + b}" width="${w}" height="${h}"/>`).join('')}</g>`; }
  // صفّا مبانٍ: 1.6 و3.2 بكسل/إطار
  const CAND = ['#F25C8F', '#FFD23F', '#2EC4B6', '#5E60CE'], R = rnd(4);
  [[1.6, 1260, 0.75], [3.2, 1440, 1]].forEach(([sp, base, sc], row) => { const off = (f * sp) % 1440;
    for (let i = -1; i < 14; i++) { const w = sn((96 + (i * 53 % 4) * 24) * sc), h = sn((240 + (i * 97 % 5) * 72) * sc), x = sn(i * 132 - off), y = base + 480 - h;
      const col = CAND[(i + row * 2 + 40) % 4]; s += `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${col}"/>`;
      for (let wy = y + 24; wy < y + h - 24; wy += 36) for (let wx = x + 12; wx < x + w - 12; wx += 36) if (((wx + wy + i) / 12) % 3 > 0.6) s += `<rect x="${wx}" y="${wy}" width="12" height="12" fill="#FFF6C2"/>`; } });
  // الطائرة: نقش بكسلي يقفز على الشبكة (لا تلطيخ)
  const px = sn(C(-150, 1100, (t % 6) / 6)), py = sn(700 + Math.sin(t * 2) * 40);
  const PG = G * 2; PLANE_BMP.forEach((r, j) => [...r].forEach((ch, i) => { if (ch === '.') return; s += `<rect x="${px + i * PG}" y="${py + j * PG}" width="${PG}" height="${PG}" fill="${{ w: '#ffffff', r: '#F25C8F', y: '#FFD23F' }[ch]}"/>`; }));
  return `<g shape-rendering="crispEdges">${s}</g>` + title(window.TITLE, 'tajawal', 92, '#FFD23F', 'navy6');
}
/* ---------- 2. Chalkboard ---------- */
function chalk(t) {
  let s = `<defs><radialGradient id="bd" cx=".5" cy=".45" r=".75"><stop offset="0" stop-color="#3D6150"/><stop offset="1" stop-color="#1F3A2E"/></radialGradient>
    <filter id="rough"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="2" seed="3"/><feDisplacementMap in="SourceGraphic" scale="6"/></filter>
    <filter id="dust"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="5"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .06 0"/></filter></defs>
    <rect width="${W}" height="${H}" fill="url(#bd)"/><rect width="${W}" height="${H}" filter="url(#dust)"/>`;
  const draw = (d, col, st, i, w = 7) => { const k = cl((t * FPS - st - i * 4) / 18); return `<path d="${d}" pathLength="1" stroke-dasharray="1" stroke-dashoffset="${1 - k}" fill="none" stroke="${col}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`; };
  let g = '';
  [[60, 1500, 160, 260], [250, 1500, 140, 380], [420, 1500, 180, 300], [630, 1500, 150, 420], [810, 1500, 200, 280]].forEach(([x, y, w, h], i) => {
    g += draw(`M${x} ${y} V${y - h} H${x + w} V${y}`, '#F4F1E8', 6, i);
    for (let r = 0; r < 3; r++) g += draw(`M${x + 25} ${y - h + 50 + r * 70} h${w - 50}`, '#F4F1E8', 30, i, 4); });
  g += draw('M40 1500 H1040', '#F4F1E8', 0, 0, 6);
  // الطائرة (خطوط فقط)
  const pl = 'M330 820 L700 820 Q760 820 780 790 L700 780 L560 780 L470 650 L420 650 L470 780 L360 780 L320 740 L290 740 L310 800 Z';
  g += draw(pl, '#F4F1E8', 40, 0, 7);
  // حركة التوقيع: القوى الأربع على الطائرة عند الكلمة
  const sig = window.WORD_AT * FPS;
  const arrow = (x1, y1, x2, y2, col, i, lab, lx, ly) => draw(`M${x1} ${y1} L${x2} ${y2} M${x2} ${y2} l${(x1 - x2) * .12 + (y2 - y1) * .08} ${(y1 - y2) * .12 + (x1 - x2) * .08} M${x2} ${y2} l${(x1 - x2) * .12 - (y2 - y1) * .08} ${(y1 - y2) * .12 - (x1 - x2) * .08}`, col, sig, i, 8)
    + `<text x="${lx}" y="${ly}" font-family="ruqaa" font-size="58" fill="${col}" text-anchor="middle" opacity="${cl((t * FPS - sig - i * 4 - 12) / 8)}">${lab}</text>`;
  g += arrow(540, 760, 540, 480, '#F7E27A', 0, 'رفع', 540, 440) + arrow(540, 830, 540, 1110, '#F59AB0', 1, 'وزن', 540, 1180)
    + arrow(790, 800, 1000, 800, '#F7B267', 2, 'دفع', 960, 760) + arrow(290, 790, 90, 790, '#F4F1E8', 3, 'سحب', 140, 750);
  return s + `<g filter="url(#rough)">${g}</g>` + title(window.TITLE, 'ruqaa', 96, '#F4F1E8', 'none');
}
/* ---------- 3. Glow Sketch ---------- */
function glow(t) {
  let s = `<defs><radialGradient id="wc" cx=".5" cy=".5" r=".6"><stop offset="0" stop-color="#2a1d0c"/><stop offset="1" stop-color="#050403"/></radialGradient>
    <filter id="gl" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="9" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <linearGradient id="rf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".35"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><mask id="rm"><rect y="1300" width="${W}" height="620" fill="url(#rf)"/></mask></defs>
    <rect width="${W}" height="${H}" fill="url(#wc)"/>`;
  const dots = (pts, r = 3, col = '#F2C14E', op = 1) => pts.map(([x, y]) => `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r}" fill="${col}" opacity="${op}"/>`).join('');
  const line = (x1, y1, x2, y2, step = 18) => { const n = Math.max(2, Math.hypot(x2 - x1, y2 - y1) / step | 0); return [...Array(n + 1)].map((_, i) => [C(x1, x2, i / n), C(y1, y2, i / n)]); };
  // حركة التوقيع: جسر معلّق من نقاط يمرّ متوهّجاً بعد الكلمة
  const bx = C(1200, -900, cl((t - window.WORD_AT) / 6)), deck = 1300; let br = [];
  if (t > window.WORD_AT - 0.2) { br = br.concat(line(bx, deck, bx + 1800, deck, 16));
    [bx + 450, bx + 1350].forEach(px => { br = br.concat(line(px, deck, px, 760, 16)); });
    const cab = []; for (let i = 0; i <= 90; i++) { const x = bx + i * 20, u = (x - bx) / 900 % 1, y = 760 + Math.sin(Math.PI * u) * 360 * (x < bx + 1800 ? 1 : 0); cab.push([x, Math.min(deck, y)]); }
    br = br.concat(cab.filter(([x]) => x < bx + 1800)); for (let x = bx + 60; x < bx + 1800; x += 60) { const u = (x - bx) / 900 % 1, y = 760 + Math.sin(Math.PI * u) * 360; br = br.concat(line(x, y, x, deck, 22)); } }
  let g = dots(br, 3);
  // البطل (طائرة من نقاط) وأثر نقاط يتلاشى
  const hx = 540 + Math.sin(t * .6) * 120, hy = 780 + Math.sin(t * 1.1) * 40;
  const plane = [[-150, 0], [150, 0], [-40, -90], [-20, 0], [-40, 90], [-20, 0], [-150, -40], [-130, 0], [-150, 40]];
  let hp = []; for (let i = 0; i < plane.length; i += 1) { const [a, b] = plane[i], [c2, d2] = plane[(i + 1) % plane.length]; if (i % 2 === 0) hp = hp.concat(line(hx + a, hy + b, hx + c2, hy + d2, 14)); }
  hp = hp.concat(line(hx - 150, hy, hx + 150, hy, 12));
  for (let k = 1; k <= 14; k++) g += dots([[hx - 160 - k * 26 + Math.sin(t * 3 + k) * 3, hy + Math.sin((t - k * .05) * 1.1) * 40 * 0]], 4 - k * .2, '#FFD27A', 1 - k / 15);
  g += dots(hp, 4, '#FFD27A');
  return s + `<g filter="url(#gl)">${g}</g><g mask="url(#rm)" transform="translate(0 2600) scale(1 -1)" opacity=".5"><g filter="url(#gl)">${g}</g></g>` + title(window.TITLE, 'tajawal5', 84, '#F2C14E', 'glow');
}
/* ---------- 4. PS2 Low-Poly ---------- */
function ps2(t) {
  let s = `<defs><linearGradient id="dk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2B2F7A"/><stop offset="1" stop-color="#9C93D0"/></linearGradient>
    <linearGradient id="fog" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b9b0e6" stop-opacity="0"/><stop offset="1" stop-color="#c9c0ef" stop-opacity=".85"/></linearGradient>
    <linearGradient id="chr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".48" stop-color="#cfd3ff"/><stop offset=".52" stop-color="#7d7fc7"/><stop offset="1" stop-color="#e8e6ff"/></linearGradient></defs>
    <rect width="${W}" height="${H}" fill="url(#dk)"/>`;
  // شمس سداسية (حركة التوقيع مع الطائرة)
  const sk = eob((t - window.WORD_AT) / .6), hexR = 170 * cl(sk);
  if (hexR > 1) s += `<polygon points="${[...Array(6)].map((_, i) => { const a = Math.PI / 3 * i + t * .2; return `${540 + Math.cos(a) * hexR},${560 + Math.sin(a) * hexR}`; }).join(' ')}" fill="#ffb3d1" opacity=".9"/>`;
  // جبال مثلثات مسطّحة بلونين، 3 أعماق
  [[.3, 1150, 260, '#5c4f9a', '#4a3f85'], [.6, 1250, 340, '#4b4088', '#3a3172'], [1.2, 1380, 300, '#3b3270', '#2c255a']].forEach(([par, base, h, c1, c2], d) => {
    const off = (t * 40 * par) % 360; for (let i = -1; i < 5; i++) { const x = i * 360 - off + d * 90; s += `<polygon points="${x},${base} ${x + 180},${base - h} ${x + 180},${base}" fill="${c1}"/><polygon points="${x + 180},${base - h} ${x + 360},${base} ${x + 180},${base}" fill="${c2}"/>`; } });
  // أبراج صناديق: قمة مضيئة وجانب داكن ونوافذ منخفضة الدقة
  for (let i = 0; i < 5; i++) { const x = ((i * 250 - t * 60) % 1350 + 1350) % 1350 - 150, h = 300 + (i * 131 % 4) * 90, y = 1450 - h;
    s += `<polygon points="${x},${y} ${x + 120},${y} ${x + 160},${y - 30} ${x + 40},${y - 30}" fill="#bdb6f0"/><rect x="${x}" y="${y}" width="120" height="${h}" fill="#6a63a8"/><polygon points="${x + 120},${y} ${x + 160},${y - 30} ${x + 160},${y + h - 30} ${x + 120},${y + h}" fill="#443d7e"/>`;
    for (let r = 0; r < h / 40 - 1; r++) s += `<rect x="${x + 16}" y="${y + 20 + r * 40}" width="88" height="14" fill="${(r + i) % 3 ? '#8f88cc' : '#fff3b0'}"/>`; }
  // أرضية شطرنج بمنظور
  for (let r = 0; r < 12; r++) { const y0 = 1450 + r * r * 4.2 + r * 10, y1 = 1450 + (r + 1) * (r + 1) * 4.2 + (r + 1) * 10;
    for (let c2 = -8; c2 < 8; c2++) { const sc0 = 1 + r * .35, sc1 = 1 + (r + 1) * .35, ox = (t * 80) % 160;
      s += `<polygon points="${540 + (c2 * 80 - ox) * sc0},${y0} ${540 + ((c2 + 1) * 80 - ox) * sc0},${y0} ${540 + ((c2 + 1) * 80 - ox) * sc1},${y1} ${540 + (c2 * 80 - ox) * sc1},${y1}" fill="${(r + c2) % 2 ? '#5D5980' : '#6B6790'}"/>`; } }
  s += `<rect y="960" width="${W}" height="960" fill="url(#fog)"/>`;
  // طائرة منخفضة المضلّعات: ثلاثة أوجه مسطّحة
  const px = 540 + Math.sin(t * .7) * 140, py = 860 + Math.sin(t * 1.3) * 30;
  s += `<g transform="translate(${px} ${py}) rotate(${Math.sin(t * .7) * 6})"><polygon points="-190,0 190,-10 150,20" fill="#e9e6ff"/><polygon points="-40,0 40,-4 -110,-120" fill="#b8b0ef"/><polygon points="-40,4 40,0 -120,110" fill="#7d74c4"/></g>`;
  return s + title(window.TITLE, 'lalezar', 112, 'url(#chr)', 'ps2');
}
/* ---------- 5. Comic Art ---------- */
function comic(t) {
  let s = `<defs><pattern id="ht" width="22" height="22" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><circle cx="11" cy="11" r="4.2" fill="#5aa9dc"/></pattern>
    <pattern id="ht2" width="16" height="16" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><circle cx="8" cy="8" r="3" fill="#000" opacity=".22"/></pattern></defs>
    <rect width="${W}" height="${H}" fill="#7CC6F2"/><rect width="${W}" height="${H}" fill="url(#ht)" opacity=".55"/>`;
  const PR = ['#E63946', '#1D6FD8', '#F6C90E'], off = (t * FPS * 3) % 1500;
  for (let i = -1; i < 9; i++) { const x = i * 190 - off % 190 - Math.floor(off / 190) * 0, w = 170, h = 360 + ((i + Math.floor(off / 190)) * 97 % 5) * 90, y = 1700 - h, col = PR[((i + Math.floor(off / 190)) % 3 + 3) % 3];
    s += `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${col}" stroke="#111" stroke-width="7"/><rect x="${x}" y="${y}" width="${w}" height="${h}" fill="url(#ht2)"/>`;
    for (let r = 0; r < 4; r++) s += `<rect x="${x + 30}" y="${y + 40 + r * 80}" width="40" height="44" fill="#fff8dc" stroke="#111" stroke-width="5"/><rect x="${x + 100}" y="${y + 40 + r * 80}" width="40" height="44" fill="#fff8dc" stroke="#111" stroke-width="5"/>`; }
  s += `<rect x="0" y="1700" width="${W}" height="220" fill="#444" stroke="#111" stroke-width="7"/>`;
  // خطوط سرعة خلف البطل
  const hx = 600, hy = 820 + Math.sin(t * 5) * 14;
  for (let i = 0; i < 9; i++) { const y = hy - 160 + i * 40, L = 180 + (i * 53 % 4) * 90, x0 = hx - 260 - ((t * 900 + i * 70) % 220); s += `<path d="M${x0} ${y} h${-L}" stroke="#111" stroke-width="${6 + i % 3 * 2}" stroke-linecap="round"/>`; }
  s += `<g transform="translate(${hx} ${hy})" stroke="#111" stroke-width="7" stroke-linejoin="round"><path d="M-220 0 Q-200 -40 -120 -40 L180 -30 Q230 -20 240 0 Q230 20 180 30 L-120 40 Q-200 40 -220 0Z" fill="#fff"/><path d="M-60 -36 L-150 -170 L-90 -170 L40 -34Z" fill="${PR[0]}"/><path d="M-60 36 L-150 170 L-90 170 L40 34Z" fill="${PR[0]}"/><path d="M-200 -10 L-240 -110 L-190 -110 L-150 -30Z" fill="${PR[1]}"/><circle cx="150" cy="-6" r="14" fill="${PR[1]}"/></g>`;
  // حركة التوقيع: انفجار نجمي «ووووش!» يقفز عند الكلمة
  const k = eob((t - window.WORD_AT) / .35); if (t > window.WORD_AT - .02 && t < window.WORD_AT + 2.2) {
    const pts = [...Array(28)].map((_, i) => { const a = i / 28 * Math.PI * 2, r = (i % 2 ? 170 : 290) * cl(k); return `${Math.cos(a) * r * 1.25},${Math.sin(a) * r}`; }).join(' ');
    s += `<g transform="translate(560 1260) rotate(-6)"><polygon points="${pts}" fill="#F6C90E" stroke="#111" stroke-width="9"/>
      <text x="8" y="40" font-family="lalezar" font-size="${120 * cl(k)}" text-anchor="middle" fill="#E63946" stroke="#111" stroke-width="5" paint-order="stroke">${window.WORD}</text></g>`; }
  return s + title(window.TITLE, 'lalezar', 120, '#F6C90E', 'comic');
}
/* ---------- العنوان العربي بأسلوب كل نمط ---------- */
function title(txt, fam, size, fill, fx) {
  if (!txt) return ''; const x = 540, y = 300;
  if (fx === 'navy6') return `<text x="${x + 6}" y="${y + 6}" font-family="${fam}" font-size="${size}" text-anchor="middle" fill="#1b2a5e">${txt}</text><text x="${x}" y="${y}" font-family="${fam}" font-size="${size}" text-anchor="middle" fill="${fill}">${txt}</text>`;
  if (fx === 'glow') return `<text x="${x}" y="${y}" font-family="${fam}" font-size="${size}" text-anchor="middle" fill="${fill}" style="filter:drop-shadow(0 0 10px #F2C14E) drop-shadow(0 0 28px #b8862a)">${txt}</text>`;
  if (fx === 'ps2') return `<g transform="translate(${x} ${y}) skewX(-12)"><text x="10" y="10" font-family="${fam}" font-size="${size}" text-anchor="middle" fill="#3d1f6e">${txt}</text><text font-family="${fam}" font-size="${size}" text-anchor="middle" fill="${fill}" stroke="#4b2a8a" stroke-width="2">${txt}</text></g>`;
  if (fx === 'comic') return `<g transform="translate(${x} ${y}) rotate(-3)"><text x="9" y="9" font-family="${fam}" font-size="${size}" text-anchor="middle" fill="#E63946" stroke="#111" stroke-width="5" paint-order="stroke">${txt}</text><text font-family="${fam}" font-size="${size}" text-anchor="middle" fill="${fill}" stroke="#111" stroke-width="5" paint-order="stroke">${txt}</text></g>`;
  return `<text x="${x}" y="${y}" font-family="${fam}" font-size="${size}" text-anchor="middle" fill="${fill}" opacity=".95">${txt}</text>`;
}
const STY = { pixel, chalk, glow, ps2, comic };
document.body.style.margin = 0;
document.body.insertAdjacentHTML('beforeend', `<svg id="v" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" direction="rtl"></svg>`);
window.seek = t => { document.getElementById('v').innerHTML = STY[window.STYLE](t); return true; };
window.DURATION = window.DURATION || 7;
window.engineReady = (async () => { const base = window.FONT_BASE || '../../salam-skill/engine/fonts/';
  await Promise.all(Object.entries(FONTS).map(async ([n, f]) => { try { const ff = new FontFace(n, `url(${base}${f}.woff2)`); await ff.load(); document.fonts.add(ff); } catch (e) { console.error(n, e.message); } }));
  window.seek(0); return true; })();
