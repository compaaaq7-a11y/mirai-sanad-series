// =====================================================================
//  sets/places.js: six STORY PLACES for kinetic-type (load after sets/recipes.js and characters/people.js). Each place is
//  4 depth layers in the kit's look: far (sky or back wall, p 0.12), mid (skyline, shelves, trees, p 0.45), the subject plane
//  (floor, furniture, the cast, p 1) and a blurred near layer (p 1.6), lit by one light, with air, grade and grain on top.
//  Type stays the material: towers with letter windows, trees grown from a giant Y, shop signs, an alphabet strip, chest initials.
//
//    PLACES      home (inside, hearth) · street (dusk) · park (day) · school (classroom, day) · nightext (house at night) · shop (bakery)
//    place(name, t, cam, o, subject)   paints the whole set for camera cam ({x, y, z, r, blur, nearBlur}) and calls subject(S)
//                in the subject plane. o.mood swaps the time of day (GRADES: day · dawn · dusk · night · hearth · gold · cold · neon ·
//                storm), o.light {kind, x, y} overrides the light, o.props [[kind, x, z, arg]] adds furniture, o.air one air kind.
//                S = { base(z): floor y at depth z (0 back, 1 front), sc(z): figure scale at z, G: grade, hy: horizon y }
//    ktFurniture(kind, x, base, s, t, G, arg)   table · counter · bench · desk · sofa · door · oven · plant · tree · cake ·
//                squashed (a ruined cake) · lamp · sign · board · block · plinth (the last five from sets/recipes.js)
//  Depth: a person at z 0.75 stands on y ~1665 at scale ~1 (an adult 800 px = 42% of a 9:16 frame, a child 28%).
// =====================================================================
const XE = 1700;   // sets reach XE px past both frame edges: room for camera trucks, follows and pull-outs
const _P = { base: (hy, z) => lerp(H * hy + 40, H - 70, z), sc: (z) => lerp(0.62, 1.12, z) };

// ---------- small painters (world px)
function _glyph(ch, x, base, size, col, o = {}) {   // one letter standing on base with a rim toward the light
  ctx.save(); ctx.font = `${Math.round(size)}px ${DISPLAY}`; ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic';
  if (o.rim !== false) { const sd = Math.sign(LIGHT.x - x) || 1; ctx.fillStyle = _rgba(LIGHT.col, o.rimA ?? 0.8); ctx.fillText(ch, x + sd * size * 0.02, base - size * 0.015); }
  ctx.fillStyle = col; ctx.fillText(ch, x, base); ctx.restore();
}
function _box(x, y, w, h, col, r = 8, lw = 6) { ctx.fillStyle = col; ctx.strokeStyle = PAL.ink; ctx.lineWidth = lw; ctx.beginPath(); ctx.roundRect(x, y, w, h, r); ctx.stroke(); ctx.fill(); }
function _contact(x, base, w, a = 0.5) { const g = ctx.createRadialGradient(x, base, 0, x, base, w); g.addColorStop(0, `rgba(0,0,0,${a})`); g.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.save(); ctx.translate(x, base); ctx.scale(1, 0.12); ctx.translate(-x, -base); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, base, w, 0, TAU); ctx.fill(); ctx.restore(); }
function _sky(G, t, hy, stars) {
  const y0 = H * hy, g = ctx.createLinearGradient(0, -300, 0, y0); g.addColorStop(0, G.sky[0]); g.addColorStop(1, G.sky[1]);
  ctx.fillStyle = g; ctx.fillRect(-XE, -900, W + 2 * XE, y0 + 900);
  const x = W * 0.3 + _sin(t * 0.5) * 120, y = H * 0.2, b = ctx.createRadialGradient(x, y, 0, x, y, 900);
  b.addColorStop(0, _rgba(G.blob, 0.26)); b.addColorStop(1, _rgba(G.blob, 0)); ctx.fillStyle = b; ctx.fillRect(-XE, -900, W + 2 * XE, y0 + 900);
  if (stars) { const r = mulberry32(12); for (let i = 0; i < 90; i++) { const sx = r() * (W + 1200) - 600, sy = r() * y0 * 0.7 - 300, tw = 0.5 + 0.5 * _sin(t * 3 + i);
    ctx.fillStyle = _rgba(PAL.cream, 0.35 + 0.5 * tw); ctx.fillRect(sx, sy, 5, 5); } }
}
function _wall(G, t, hy, o = {}) {
  const y0 = H * hy; ctx.fillStyle = o.col ?? G.wall; ctx.fillRect(-XE, -900, W + 2 * XE, y0 + 900);
  ctx.fillStyle = 'rgba(0,0,0,0.16)'; for (let x = -XE; x < W + XE; x += o.stripe ?? 120) ctx.fillRect(x, -900, (o.stripe ?? 120) / 2, y0 + 900);
  ctx.fillStyle = _rgba(PAL.cream, 0.08); for (let y = -840; y < y0; y += 60) for (let x = -XE; x < W + XE; x += 60) ctx.fillRect(x + 28, y + 28, 5, 5);   // the kit's dot grid
  const lit = ctx.createRadialGradient(LIGHT.x, LIGHT.y, 0, LIGHT.x, LIGHT.y, 1200); lit.addColorStop(0, _rgba(LIGHT.col, 0.24)); lit.addColorStop(1, _rgba(LIGHT.col, 0));
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = lit; ctx.fillRect(-XE, -900, W + 2 * XE, y0 + 900); ctx.restore();
  const b = ctx.createLinearGradient(0, y0 - 60, 0, y0); b.addColorStop(0, 'rgba(0,0,0,0)'); b.addColorStop(1, 'rgba(0,0,0,0.4)'); ctx.fillStyle = b; ctx.fillRect(-XE, y0 - 60, W + 2 * XE, 60);
  ctx.fillStyle = _mixHex(G.wall, '#000000', 0.4); ctx.fillRect(-XE, y0 - 26, W + 2 * XE, 26);   // skirting board
}
function _floor(G, t, hy, c, mat) {
  const y0 = H * hy, g = ctx.createLinearGradient(0, y0, 0, H + 200);
  g.addColorStop(0, mat === 'grass' ? _mixHex(G.floor[0], '#2E9A6A', 0.55) : G.floor[0]); g.addColorStop(1, mat === 'grass' ? _mixHex(G.floor[1], '#14503A', 0.5) : G.floor[1]);
  ctx.fillStyle = g; ctx.fillRect(-XE, y0, W + 2 * XE, H - y0 + 900);
  const vx = W / 2; ctx.strokeStyle = G.line; ctx.lineWidth = 3;
  const rails = (n, step, spread) => { for (let i = -n; i <= n; i++) { ctx.beginPath(); ctx.moveTo(vx + i * step, y0); ctx.lineTo(vx + i * spread, H + 900); ctx.stroke(); } };
  const rows = (n, pw) => { for (let k = 0; k < n; k++) { const y = y0 + (H + 300 - y0) * ((k + 1) / n) ** pw; ctx.lineWidth = 2 + k * 0.5; ctx.beginPath(); ctx.moveTo(-XE, y); ctx.lineTo(W + XE, y); ctx.stroke(); } };
  if (mat === 'boards') { ctx.globalAlpha = 0.55; rails(36, 60, 520); ctx.globalAlpha = 1; }
  else if (mat === 'tile') { ctx.globalAlpha = 0.6; rails(16, 110, 900); rows(7, 1.6); ctx.globalAlpha = 1; }
  else if (mat === 'checker') { const r = 8; for (let k = 0; k < r; k++) { const ya = y0 + (H + 200 - y0) * (k / r) ** 1.5, yb = y0 + (H + 200 - y0) * ((k + 1) / r) ** 1.5;
      for (let i = -24; i < 24; i++) if ((i + k) % 2 === 0) { const xa = (y) => vx + i * lerp(70, 760, (y - y0) / (H + 200 - y0)); ctx.fillStyle = 'rgba(255,255,255,0.07)';
        ctx.beginPath(); ctx.moveTo(xa(ya), ya); ctx.lineTo(vx + (i + 1) * lerp(70, 760, (ya - y0) / (H + 200 - y0)), ya); ctx.lineTo(vx + (i + 1) * lerp(70, 760, (yb - y0) / (H + 200 - y0)), yb); ctx.lineTo(xa(yb), yb); ctx.fill(); } } }
  else if (mat === 'grass') { const r = mulberry32(9); ctx.fillStyle = 'rgba(255,255,255,0.05)'; for (let k = 0; k < 5; k++) { const ya = y0 + (H - y0) * (k / 5) ** 1.4; ctx.fillRect(-XE, ya, W + 2 * XE, (H - y0) * 0.06 * (k + 1)); }
    for (let i = 0; i < 70; i++) { const fx = r() * (W + 1600) - 800, fy = y0 + 30 + r() * (H - y0 - 60), s = 6 + (fy - y0) / 60; ctx.fillStyle = [PAL.pink, PAL.amber, PAL.cream][i % 3]; ctx.beginPath(); ctx.arc(fx, fy, s, 0, TAU); ctx.fill(); } }
  else {   // 'wet' street: sheen streaks + the light's reflection
    const r = mulberry32(5); for (let k = 0; k < 30; k++) { const y = y0 + 10 + (H - y0) * r() ** 1.4, x = r() * (W + 1800) - 900, w = 120 + r() * 420; ctx.fillStyle = _rgba(G.hz, 0.05 + r() * 0.08); ctx.fillRect(x, y, w, 3 + r() * 5); }
    ctx.fillStyle = _rgba(PAL.cream, 0.18); for (let x = -XE; x < W + XE; x += 260) ctx.fillRect(x, lerp(y0, H, 0.55), 140, 12);   // lane dashes
    const rf = ctx.createLinearGradient(0, y0, 0, H); rf.addColorStop(0, _rgba(LIGHT.col, 0.35)); rf.addColorStop(1, _rgba(LIGHT.col, 0));
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = rf; ctx.fillRect(LIGHT.x - 60, y0, 120, H - y0); ctx.restore();
  }
  // ONE light pool where the cast stands (an ellipse on the floor under the light), the floor falls off to dark around it
  const py = lerp(y0, H, 0.62), pcx = clamp(LIGHT.x, 200, W - 200);
  ctx.save(); ctx.translate(pcx, py); ctx.scale(1, 0.32);
  const p = ctx.createRadialGradient(0, 0, 0, 0, 0, 760); p.addColorStop(0, _rgba(LIGHT.col, 0.42)); p.addColorStop(0.55, _rgba(LIGHT.col, 0.16)); p.addColorStop(1, _rgba(LIGHT.col, 0));
  ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = p; ctx.fillRect(-2600, -3000, 5200, 6000); ctx.restore();
  ctx.save(); ctx.translate(pcx, py); ctx.scale(1, 0.45);
  const d = ctx.createRadialGradient(0, 0, 500, 0, 0, 1500); d.addColorStop(0, 'rgba(8,6,18,0)'); d.addColorStop(1, 'rgba(8,6,18,0.5)');
  ctx.fillStyle = d; ctx.fillRect(-XE - 1000, (y0 - py) / 0.45, W + 2 * XE + 2000, (H + 900 - y0) / 0.45); ctx.restore();
  ctx.fillStyle = _rgba(G.hz, 0.45); ctx.fillRect(-XE, y0 - 2, W + 2 * XE, 5);
}
function _window(x, y, w, h, G, t, inside) {   // a window in a wall: the outside (sky + towers) behind 4 panes
  _box(x, y, w, h, _mixHex(G.wall, '#000000', 0.45), 10, 10);
  ctx.save(); ctx.beginPath(); ctx.rect(x + 12, y + 12, w - 24, h - 24); ctx.clip();
  const g = ctx.createLinearGradient(0, y, 0, y + h); g.addColorStop(0, inside[0]); g.addColorStop(1, inside[1]); ctx.fillStyle = g; ctx.fillRect(x, y, w, h);
  const r = mulberry32(x | 0); for (let i = 0; i < 6; i++) { const bw = 40 + r() * 50, bh = h * (0.3 + r() * 0.4), bx = x + 12 + i * (w / 5); ctx.fillStyle = 'rgba(12,11,22,0.55)'; ctx.fillRect(bx, y + h - bh, bw, bh);
    ctx.fillStyle = _rgba(PAL.amber, 0.7); for (let k = 0; k < 4; k++) if (_sin(i * 3 + k * 1.7 + t * 0.6) > -0.2) ctx.fillRect(bx + 12, y + h - bh + 18 + k * 34, 14, 16); }
  ctx.restore(); ctx.fillStyle = _mixHex(G.wall, '#000000', 0.45); ctx.fillRect(x + w / 2 - 6, y, 12, h); ctx.fillRect(x, y + h / 2 - 6, w, 12);
}
function _shelf(x, y, w, n, G, t, kind) {   // a shelf of book spines (letters) or bakery goods
  ctx.fillStyle = _mixHex(G.wall, '#000000', 0.5); ctx.fillRect(x, y, w, 18);
  const r = mulberry32((x * 7 + y) | 0); let bx = x + 10;
  for (let i = 0; i < n && bx < x + w - 30; i++) {
    if (kind === 'books') { const bw = 34 + r() * 26, bh = 110 + r() * 70, col = [PAL.coral, PAL.mint, PAL.violet, PAL.amber, PAL.blue, PAL.cream][i % 6], tilt = i % 7 === 3 ? 0.18 : 0;
      ctx.save(); ctx.translate(bx + bw / 2, y); ctx.rotate(tilt); _box(-bw / 2, -bh, bw, bh, col, 4, 4);
      ctx.font = `${Math.round(bw * 0.8)}px ${DISPLAY}`; ctx.textAlign = 'center'; ctx.fillStyle = PAL.ink; ctx.fillText('ABCDEFGHKMNPRSTW'[i % 16], 0, -bh * 0.35); ctx.restore(); bx += bw + 6; }
    else { const bw = 90 + r() * 30, bh = 60 + r() * 30, col = [PAL.amber, PAL.cream, PAL.pink][i % 3]; ctx.fillStyle = PAL.ink; ctx.beginPath(); ctx.ellipse(bx + bw / 2, y - bh / 2 + 4, bw / 2 + 5, bh / 2 + 5, 0, PI, 0); ctx.fill();
      ctx.fillStyle = col; ctx.beginPath(); ctx.ellipse(bx + bw / 2, y - bh / 2 + 4, bw / 2, bh / 2, 0, PI, 0); ctx.fill(); ctx.fillStyle = 'rgba(12,11,22,0.25)'; for (let k = 1; k < 3; k++) ctx.fillRect(bx + (bw * k) / 3, y - bh + 14, 6, bh - 18); bx += bw + 22; }
  }
}
function _ytree(x, base, s, G, t, col) {   // a tree that IS a giant Y: the glyph is trunk, branches and crown (type is the material)
  _contact(x, base, 240 * s, 0.55);
  const sway = _sin(t * 1.1 + x * 0.01) * 0.025, fs = 900 * s, leaf = col ?? _mixHex(PAL.mint, G.floor[1], 0.3), sd = Math.sign(LIGHT.x - x) || 1;
  ctx.save(); ctx.translate(x, base + 10 * s); ctx.rotate(sway); ctx.font = `${Math.round(fs)}px ${DISPLAY}`; ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic';
  ctx.lineJoin = 'round'; ctx.strokeStyle = PAL.ink; ctx.lineWidth = 16 * s; ctx.strokeText('Y', 0, 0);
  ctx.fillStyle = _rgba(LIGHT.col, 0.75); ctx.fillText('Y', sd * 9 * s, -6 * s);   // rim toward the light
  ctx.fillStyle = leaf; ctx.fillText('Y', 0, 0);
  ctx.save(); ctx.beginPath(); ctx.rect(-fs, -fs, fs * 2, fs * 0.5); ctx.clip(); ctx.fillStyle = _mixHex(leaf, '#FFFFFF', 0.2); ctx.fillText('Y', 0, 0); ctx.restore();   // lit crown
  ctx.fillStyle = _mixHex(leaf, '#0C0B16', 0.35); ctx.fillRect(-fs * 0.1, -fs * 0.06, fs * 0.2, fs * 0.06);   // dark root band = the trunk foot
  ctx.restore();
}

// ---------- furniture in the subject plane, standing on base, scale s (1 = next to an adult at z 0.75)
function ktFurniture(kind, x, base, s, t, G, arg) {
  const dk = (c, k = 0.35) => _mixHex(c, '#0C0B16', k), lw = 7 * s;
  if (['lamp', 'sign', 'board', 'block', 'plinth'].includes(kind)) return ktProp(kind, x, base, s, t, arg, null, G);
  if (kind === 'cake') return ktCake(x, base, 200 * s, t, { lw: 4 * s });
  if (kind === 'squashed') return ktCake(x, base, 200 * s, t, { squashed: arg ?? 1, lw: 4 * s });
  if (kind === 'tree') return _ytree(x, base, s, G, t, arg);
  _contact(x, base, 260 * s, 0.5);
  if (kind === 'table' || kind === 'desk') { const w = (kind === 'desk' ? 300 : 420) * s, h = (kind === 'desk' ? 330 : 360) * s, c = kind === 'desk' ? PAL.amber : dk(PAL.coral, 0.45);
    _box(x - w / 2 + 20 * s, base - h, 22 * s, h, dk(c), 4, lw); _box(x + w / 2 - 42 * s, base - h, 22 * s, h, dk(c), 4, lw);
    _box(x - w / 2, base - h - 30 * s, w, 34 * s, c, 8 * s, lw);
    if (arg === 'bowl') { _box(x - 70 * s, base - h - 120 * s, 140 * s, 90 * s, PAL.cream, 40 * s, lw); ctx.fillStyle = PAL.cream; for (let i = 0; i < 4; i++) { ctx.beginPath(); ctx.arc(x - 60 * s + i * 40 * s, base - h - 120 * s - ((t * 60 + i * 30) % 60) * s, 8 * s, 0, TAU); ctx.fill(); } }
    if (arg === 'book') { _box(x - 60 * s, base - h - 54 * s, 120 * s, 24 * s, PAL.mint, 4, lw * 0.7); }
    return; }
  if (kind === 'counter') { const w = 760 * s, h = 420 * s; _box(x - w / 2, base - h, w, h, dk(PAL.amber, 0.25), 10 * s, lw);
    ctx.fillStyle = _rgba(PAL.cream, 0.18); ctx.fillRect(x - w / 2 + 30 * s, base - h + 40 * s, w - 60 * s, h * 0.45);   // glass case
    for (let i = 0; i < 3; i++) ktCake(x - w / 3 + i * w / 3, base - h + 40 * s + h * 0.42, 140 * s, t, { lw: 3 * s, candle: false });
    _box(x - w / 2 - 10 * s, base - h - 24 * s, w + 20 * s, 30 * s, PAL.cream, 6 * s, lw);
    const tx = arg || 'FRESH'; ctx.font = `${Math.round(82 * s)}px ${DISPLAY}`; const tw = ctx.measureText(tx).width + 60 * s;   // the sign on a post above the counter
    ctx.fillStyle = PAL.ink; ctx.fillRect(x - 6 * s, base - h - 150 * s, 12 * s, 130 * s); _box(x - tw / 2, base - h - 260 * s, tw, 120 * s, PAL.amber, 12 * s, lw);
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = PAL.ink; ctx.fillText(tx, x, base - h - 196 * s); return; }
  if (kind === 'bench') { const w = 520 * s, sh = arg ?? 160 * s; _box(x - w / 2 + 30 * s, base - sh, 26 * s, sh, PAL.ink, 4, lw * 0.5); _box(x + w / 2 - 56 * s, base - sh, 26 * s, sh, PAL.ink, 4, lw * 0.5);
    _box(x - w / 2, base - sh - 26 * s, w, 30 * s, PAL.amber, 8 * s, lw); _box(x - w / 2 + 10 * s, base - sh - 190 * s, w - 20 * s, 34 * s, PAL.amber, 8 * s, lw); _box(x - w / 2 + 10 * s, base - sh - 130 * s, w - 20 * s, 34 * s, PAL.amber, 8 * s, lw); return; }
  if (kind === 'sofa') { const w = 620 * s; _box(x - w / 2, base - 300 * s, w, 220 * s, PAL.violet, 40 * s, lw); _box(x - w / 2 - 30 * s, base - 200 * s, w + 60 * s, 170 * s, dk(PAL.violet, 0.15), 40 * s, lw);
    _box(x - w / 2 + 40 * s, base - 160 * s, w / 2 - 50 * s, 70 * s, PAL.pink, 24 * s, lw * 0.7); return; }
  if (kind === 'oven') { _box(x - 170 * s, base - 380 * s, 340 * s, 380 * s, PAL.cream, 14 * s, lw); _box(x - 130 * s, base - 300 * s, 260 * s, 190 * s, PAL.ink, 16 * s, lw);
    const gl = 0.5 + 0.3 * _sin(t * 4); ctx.fillStyle = _rgba(PAL.amber, gl); ctx.beginPath(); ctx.roundRect(x - 110 * s, base - 280 * s, 220 * s, 150 * s, 10 * s); ctx.fill();
    for (let i = 0; i < 3; i++) { ctx.fillStyle = PAL.ink; ctx.beginPath(); ctx.arc(x - 90 * s + i * 90 * s, base - 345 * s, 14 * s, 0, TAU); ctx.fill(); } return; }
  if (kind === 'plant') { _box(x - 70 * s, base - 140 * s, 140 * s, 140 * s, PAL.coral, 14 * s, lw);
    for (let i = 0; i < 5; i++) { const a = -PI / 2 + (i - 2) * 0.42 + _sin(t * 1.5 + i) * 0.05; ctx.save(); ctx.translate(x, base - 140 * s); ctx.rotate(a + PI / 2);
      ctx.fillStyle = PAL.ink; ctx.beginPath(); ctx.ellipse(0, -130 * s, 42 * s, 125 * s, 0, 0, TAU); ctx.fill(); ctx.fillStyle = _mixHex(PAL.mint, '#0C0B16', 0.2); ctx.beginPath(); ctx.ellipse(0, -130 * s, 34 * s, 117 * s, 0, 0, TAU); ctx.fill(); ctx.restore(); } return; }
  if (kind === 'door') { const w = 300 * s, h = 560 * s, open = arg ?? 0;
    _box(x - w / 2 - 26 * s, base - h - 26 * s, w + 52 * s, h + 26 * s, dk(G.wall, 0.5), 8 * s, lw);
    ctx.fillStyle = _rgba(LIGHTS.window.col, 0.95); ctx.fillRect(x - w / 2, base - h, w, h);   // warm light from inside
    const dw = w * (1 - 0.82 * open); _box(x - w / 2, base - h, dw, h, PAL.coral, 6 * s, lw);
    ctx.fillStyle = PAL.amber; ctx.beginPath(); ctx.arc(x - w / 2 + dw - 36 * s, base - h * 0.48, 14 * s, 0, TAU); ctx.fill();
    if (open > 0.05) lightCone(x, base - h, base, w, w * 2.2, LIGHTS.window.col, 0.16 * open); return; }
}

// ---------- the six places
const PLACES = {
  home: { mood: 'hearth', hy: 0.6, floor: 'boards', light: { kind: 'lamp', x: 540, y: 380, hang: true },
    far: (G, t, hy) => { _wall(G, t, hy, { stripe: 140 }); _window(640, 430, 330, 380, G, t, ['#1E1238', '#5A2A50']);
      _box(-300, 380, 250, 300, PAL.ink2, 6, 8); ctx.save(); ctx.globalAlpha = 0.9; _glyph('HOME', -175, 580, 90, PAL.amber, { rim: false }); ctx.restore(); },
    mid: (G, t, hy) => { for (const y of [700, 880]) _shelf(-120, y, 520, 12, G, t, 'books'); for (const y of [760, 950]) _shelf(980, y, 560, 12, G, t, 'books'); },
    near: (G, t) => ktFurniture('plant', -150, H + 120, 1.5, t, G) },
  street: { mood: 'dusk', hy: 0.56, floor: 'wet', light: { kind: 'sun', x: 760, y: 820 },
    far: (G, t, hy) => { _sky(G, t, hy); lightDraw(LIGHT, t); },
    mid: (G, t, hy) => { _ktSkyline(G, t, hy, ['INN', 'TEA', 'BUS', 'JAM']);
      const y0 = H * hy; for (let i = -3; i < 6; i++) { const x = i * 360 - 40; _box(x, y0 - 330, 330, 330, _mixHex(G.wall, PAL.coral, 0.25 + (i % 2) * 0.15), 6, 8);
        ctx.fillStyle = _rgba(LIGHTS.window.col, 0.8); ctx.fillRect(x + 40, y0 - 200, 250, 150);
        ctx.fillStyle = [PAL.pink, PAL.mint, PAL.amber][(i + 3) % 3]; for (let k = 0; k < 6; k++) ctx.fillRect(x + k * 55, y0 - 300, 55, 50 + (k % 2) * 10);
        ctx.save(); ctx.font = `150px ${DISPLAY}`; ctx.textAlign = 'center'; ctx.lineJoin = 'round'; ctx.lineWidth = 10; ctx.strokeStyle = PAL.ink;   // one giant letter in each shop window (a single glyph is never a cut word)
        const ch = 'BCTFJ'[(i + 3) % 5]; ctx.strokeText(ch, x + 165, y0 - 62); ctx.fillStyle = [PAL.coral, PAL.violet, PAL.blue][(i + 3) % 3]; ctx.fillText(ch, x + 165, y0 - 62); ctx.restore();
        } },
    props: [['lamp', 140, 0.15], ['lamp', 960, 0.15]],
    near: (G, t) => { _glyph('S', -80, H + 160, 700, _mixHex(G.fog, G.floor[1], 0.55), { rim: false }); } },
  park: { mood: 'day', hy: 0.57, floor: 'grass', light: { kind: 'sun', x: 820, y: 300 },
    far: (G, t, hy) => { _sky(G, t, hy); lightDraw(LIGHT, t);
      for (let i = 0; i < 5; i++) { const x = ((i * 430 + t * 18) % 2400) - 700, y = 220 + (i % 3) * 140; ctx.fillStyle = _rgba(PAL.cream, 0.85); for (const [dx, r] of [[0, 70], [70, 90], [150, 64]]) { ctx.beginPath(); ctx.arc(x + dx, y, r, 0, TAU); ctx.fill(); } }
      const y0 = H * hy; for (const [x, r, k] of [[-200, 700, 0.55], [700, 820, 0.45], [1400, 650, 0.6]]) { ctx.fillStyle = _mixHex(PAL.mint, G.fog, k); ctx.beginPath(); ctx.ellipse(x, y0 + 40, r, r * 0.42, 0, PI, 0); ctx.fill(); } },
    mid: (G, t, hy) => { const y0 = H * hy; for (const [x, s] of [[-120, 0.85], [260, 0.7], [820, 0.8], [1200, 0.75]]) _ytree(x, y0 + 20, s, G, t, _mixHex(PAL.mint, '#0C3A2C', 0.35));
      ctx.fillStyle = _mixHex(PAL.mint, '#0C3A2C', 0.5); for (let x = -XE; x < W + XE; x += 140) { ctx.beginPath(); ctx.arc(x, y0 + 10, 80, PI, 0); ctx.fill(); } },
    near: (G, t) => { ctx.fillStyle = _mixHex(PAL.mint, '#0C3A2C', 0.6); for (const [x, y, r] of [[-60, H - 40, 220], [80, H + 40, 200], [W + 40, H - 20, 230]]) { ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill(); } } },
  school: { mood: 'day', hy: 0.6, floor: 'tile', light: { kind: 'window', x: 880, y: 520 },
    far: (G, t, hy) => { _wall(G, t, hy, { col: _mixHex(G.wall, PAL.mint, 0.2), stripe: 200 }); _window(760, 360, 300, 420, G, t, ['#4C7DFF', '#BFD3FF']);
      _box(-60, 430, 760, 400, '#123A30', 10, 14);   // chalkboard
      ctx.save(); ctx.font = `90px ${DISPLAY}`; ctx.fillStyle = _rgba(PAL.cream, 0.85); ctx.textAlign = 'left'; ctx.fillText('2 + 2 = 4', 20, 560); ctx.font = `70px ${DISPLAY}`; ctx.fillText('A  B  C', 40, 700); ctx.restore();
      ctx.save(); ctx.font = `64px ${DISPLAY}`; ctx.textAlign = 'center'; [...'ABCDEFGHIJKLMNOPQRS'].forEach((ch, i) => { const x = -500 + i * 120; _box(x - 50, 220, 100, 100, [PAL.coral, PAL.amber, PAL.mint, PAL.violet, PAL.blue][i % 5], 8, 5); ctx.fillStyle = PAL.ink; ctx.fillText(ch, x, 293); }); ctx.restore(); },
    mid: (G, t, hy) => { const cx = 1000, cy = 180; _box(cx - 80, cy - 80, 160, 160, PAL.cream, 80, 8);   // a wall clock that ticks
      ctx.strokeStyle = PAL.ink; ctx.lineWidth = 10; ctx.lineCap = 'round'; for (const [a, l] of [[t * 0.5, 50], [t * 6, 66]]) { ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx + _sin(a) * l, cy - _cos(a) * l); ctx.stroke(); } },
    props: [['desk', 160, 0.2], ['desk', 900, 0.2]],
    near: (G, t) => { _box(W - 220, H - 300, 600, 500, _mixHex(PAL.amber, '#0C0B16', 0.4), 20, 10); } },
  nightext: { mood: 'night', hy: 0.6, floor: 'wet', light: { kind: 'lamp', x: 300, y: 780 },
    far: (G, t, hy) => { _sky(G, t, hy, true); lightDraw({ kind: 'moon', x: 860, y: 260 }, t); _ktSkyline(G, t, hy * 0.86, ['SKY', 'OWL', 'INN']); },
    mid: (G, t, hy) => { const y0 = H * hy; for (const x of [-500, 1350]) _ytree(x, y0 + 10, 0.9, G, t, _mixHex(PAL.blue, '#0C0B16', 0.55)); },
    back: (G, t, hy, door) => { const y0 = H * hy + 40, hx = 600;   // the house: facade, roof, lit windows, the door (props: ['door', x, z, open])
      _box(hx - 560, y0 - 760, 1120, 760, _mixHex(G.wall, PAL.coral, 0.3), 6, 10);
      ctx.fillStyle = PAL.ink2; ctx.strokeStyle = PAL.ink; ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(hx - 640, y0 - 750); ctx.lineTo(hx, y0 - 1080); ctx.lineTo(hx + 640, y0 - 750); ctx.closePath(); ctx.stroke(); ctx.fill();
      for (const wx of [hx - 420, hx + 220]) { _box(wx, y0 - 600, 200, 220, _rgba(LIGHTS.window.col, 0.92), 8, 10); ctx.fillStyle = PAL.ink2; ctx.fillRect(wx + 94, y0 - 600, 12, 220); }
      ktFurniture('lamp', hx - 260, y0, 0.9, t, G); },
    near: (G, t) => { ctx.fillStyle = _mixHex(PAL.blue, '#0C0B16', 0.7); for (const [x, y, r] of [[-40, H - 20, 230], [W + 60, H, 240]]) { ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill(); } } },
  shop: { mood: 'neon', hy: 0.6, floor: 'checker', light: { kind: 'neon', x: 540, y: 300 },
    far: (G, t, hy) => { _wall(G, t, hy, { col: _mixHex(G.wall, PAL.pink, 0.15), stripe: 90 });
      ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.shadowColor = PAL.pink; ctx.shadowBlur = 40; ctx.font = `120px ${DISPLAY}`; ctx.textAlign = 'center';
      ctx.fillStyle = _rgba(PAL.pink, 0.85 + 0.15 * _sin(t * 9)); ctx.fillText('BAKERY', 540, 590); ctx.restore(); },   // under the caption band (y 300-470)
    mid: (G, t, hy) => { for (const y of [740, 920, 1080]) { _shelf(-260, y, 600, 6, G, t, 'bread'); _shelf(760, y, 600, 6, G, t, 'bread'); }
      for (const x of [220, 860]) lightDraw({ kind: 'lamp', x, y: 470, r: 22, hang: true, level: 0.7 }, t); },
    near: (G, t) => { _box(-200, H - 260, 420, 600, _rgba(PAL.cream, 0.5), 30, 10); } },
};

// ---------- camera layers: world (subject plane) point (c.x, c.y) sits at the frame centre; layer p moves p times as much
function layerAt(c, p, fn) {
  const z = 1 + (c.z - 1) * p; ctx.save(); ctx.translate(W / 2 + (c.sx || 0), H / 2 + (c.sy || 0)); if (c.r) ctx.rotate(c.r * _min(1, p)); ctx.scale(z, z);
  ctx.translate(-W / 2 - (c.x - W / 2) * p - (c.bgx || 0) * (1 - _min(1, p)), -H / 2 - (c.y - H / 2) * p); fn(); ctx.restore();
}
// cheap blur: paint into a small canvas, scale it up (focus pulls and the near layer; no ctx.filter, which is slow)
const _BLUR = {};
function blurred(amount, fn) {
  if (amount < 0.04) return fn();
  const k = lerp(1, 0.16, clamp(amount)), w = Math.max(8, Math.round(W * k)), h = Math.max(8, Math.round(H * k)), key = w + 'x' + h;
  const c = _BLUR[key] || (_BLUR[key] = Object.assign(document.createElement('canvas'), { width: w, height: h })), g = c.getContext('2d');
  g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, w, h); g.setTransform(w / W, 0, 0, h / H, 0, 0);
  const keep = ctx; ctx = g; try { fn(); } finally { ctx = keep; }
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = 'high'; ctx.drawImage(c, 0, 0, w, h, 0, 0, W, H); ctx.restore();
}
const TOD = { day: { kind: 'sun', x: 820, y: 300 }, dawn: { kind: 'sun', x: 300, y: 900 }, dusk: { kind: 'sun', x: 760, y: 820 }, gold: { kind: 'sun', x: 800, y: 700 },
  night: { kind: 'moon', x: 820, y: 280 }, cold: { kind: 'moon', x: 300, y: 300 }, storm: { kind: 'moon', x: 700, y: 240 } };
function place(name, t, c, o = {}, subject = null) {
  const P = PLACES[name] || PLACES.street, mood = o.mood || P.mood, G = gradeOf(mood), hy = P.hy;
  const outdoor = P.floor === 'wet' || P.floor === 'grass', L0 = o.light || (o.mood && outdoor && name !== 'nightext' && TOD[o.mood]) || P.light;
  LIGHT = { ...L0, col: (LIGHTS[L0.kind] || LIGHTS.lamp).col, level: L0.level ?? 1 };
  const S = { base: (z) => _P.base(hy, z), sc: (z) => _P.sc(z), G, hy: H * hy, mood };
  blurred(c.blur || 0, () => {
    layerAt(c, 0.12, () => P.far(G, t, hy));
    layerAt(c, 0.45, () => P.mid && P.mid(G, t, hy));
  });
  layerAt(c, 1, () => {
    _floor(G, t, hy, c, P.floor);
    if (P.light.hang && !o.light) lightDraw(LIGHT, t);
    if (P.back) P.back(G, t, hy);
    const props = [...(o.props ?? P.props ?? [])].sort((a, b) => a[2] - b[2]);
    props.filter((p) => p[2] < (o.frontZ ?? 0.8)).forEach(([k, x, z, arg]) => ktFurniture(k, x, S.base(z), S.sc(z), t, G, typeof arg === 'function' ? arg(t) : arg));
    if (subject) subject(S);
    props.filter((p) => p[2] >= (o.frontZ ?? 0.8)).forEach(([k, x, z, arg]) => ktFurniture(k, x, S.base(z), S.sc(z), t, G, typeof arg === 'function' ? arg(t) : arg));
  });
  if (o.near !== false && P.near) blurred(0.75, () => layerAt(c, 1.6, () => P.near(G, t)));
  air(o.air ?? (mood === 'night' ? 'dust' : mood === 'hearth' ? 'embers' : null), t);
  return S;
}
