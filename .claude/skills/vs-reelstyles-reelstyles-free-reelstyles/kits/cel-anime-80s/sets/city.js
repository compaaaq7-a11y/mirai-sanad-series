// =====================================================================
//  sets/city.js: the painted world. Three plates are painted ONCE at load (seeded, so identical every run) and then only slid:
//    FAR   skyline under an airbrushed dusk-to-neon sky      (tile 3840 px, slow)
//    MID   shopfronts, awnings, lit windows                  (tile 2880 px, medium)
//    ROAD  wet asphalt with a blurred reflection of MID      (tile 2880 px, fast, smeared against strobing)
//  Signs, rain, ripples, lane dashes are live every frame (they flicker/move), all on ones (24+ fps).
//  Every sign is baked with fitText(): a plate is always wider than its text and text is never under 28 px.
// =====================================================================
const TF = 3840, TM_ = 2880;
let FAR, MID, ROAD;
const SIGNS = [   // x within MID tile, y centre, colour, text (generic words only, no brands)
  { t: 'PIZZA', x: 260, y: 168, c: PAL.magenta }, { t: 'VIDEO', x: 980, y: 196, c: PAL.cyan },
  { t: 'RADIO', x: 1560, y: 160, c: '#b58cff' }, { t: 'NOODLE', x: 2180, y: 190, c: PAL.gold },
  { t: 'OPEN', x: 640, y: 96, c: PAL.coral, v: true }, { t: 'ARCADE', x: 2620, y: 150, c: PAL.cyan },
];
function buildCity() {
  const mkc = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
  // ---- FAR
  FAR = mkc(TF, 1080); let x = FAR.getContext('2d'), r = RNG(11);
  let g = x.createLinearGradient(0, 0, 0, 800); [[0, '#0a0828'], [0.4, '#2a1170'], [0.72, '#a1278f'], [0.93, '#ff6fa6'], [1, '#ffb27a']].forEach(([o, col]) => g.addColorStop(o, col));
  x.fillStyle = g; x.fillRect(0, 0, TF, 1080);
  for (let i = 0; i < 9; i++) {   // airbrushed cloud banks with lit undersides
    const cx = r() * TF, cy = 180 + r() * 380, rw = 260 + r() * 360;
    const cg = x.createRadialGradient(cx, cy, 0, cx, cy, rw); cg.addColorStop(0, 'rgba(255,120,190,0.30)'); cg.addColorStop(1, 'rgba(255,120,190,0)');
    x.save(); x.translate(0, 0); x.scale(1, 0.28); x.translate(0, cy * (1 / 0.28 - 1)); x.fillStyle = cg; x.fillRect(cx - rw, cy - rw, rw * 2, rw * 2); x.restore();
  }
  for (let layer = 0; layer < 2; layer++) {
    let bx = -100; const base = layer ? 820 : 760, col = layer ? '#1b0f48' : '#2e1664';
    while (bx < TF + 100) {
      const w = 90 + r() * 170, h = (layer ? 180 : 260) + r() * (layer ? 300 : 340);
      x.fillStyle = col; x.fillRect(bx, base - h, w, h + 300);
      x.fillStyle = layer ? 'rgba(255,111,166,0.35)' : 'rgba(255,111,166,0.5)'; x.fillRect(bx, base - h, w, 3);   // rooftop rim of the sky glow
      for (let wy = base - h + 22; wy < base - 20; wy += 30) for (let wx = bx + 12; wx < bx + w - 18; wx += 24) if (r() < (layer ? 0.28 : 0.2)) {
        x.fillStyle = r() < 0.7 ? PAL.gold : r() < 0.5 ? PAL.cyan : PAL.pink; x.globalAlpha = layer ? 0.75 : 0.55; x.fillRect(wx, wy, 11, 15); x.globalAlpha = 1;
      }
      bx += w + 6 + r() * 16;
    }
  }
  // seamless: copy the left 240 px onto the right edge blended in (tile wrap)
  x.globalAlpha = 1;
  // ---- MID (painted in 3 wrapped copies so nothing is cut at the seam)
  const paintMid = (m, ox) => {
    m.save(); m.translate(ox, 0); const rr = RNG(23); let bx = 0;
    const ws = []; let sum = 0; while (sum < TM_ - 260) { const w = 260 + Math.floor(rr() * 200); ws.push(w); sum += w + 4; }
    const fixK = (TM_ - 4 * ws.length) / ws.reduce((a, b) => a + b, 0);   // scale so the buildings tile exactly
    for (const w0 of ws) {
      const w = Math.round(w0 * fixK), top = 110 + rr() * 120, tone = rr();
      const bg = m.createLinearGradient(0, top, 0, 780); bg.addColorStop(0, tone < 0.5 ? '#1c1148' : '#26145a'); bg.addColorStop(1, '#130c36');
      m.fillStyle = bg; m.fillRect(bx, top, w, 560);
      m.fillStyle = 'rgba(50,230,255,0.22)'; m.fillRect(bx, top, 4, 560); m.fillStyle = 'rgba(0,0,0,0.35)'; m.fillRect(bx + w - 5, top, 5, 560);
      for (let wy = top + 30; wy < 520; wy += 46) for (let wx = bx + 22; wx < bx + w - 40; wx += 42) {
        const on = rr() < 0.42; m.fillStyle = on ? (rr() < 0.7 ? '#ffd27a' : '#9fe9ff') : '#0f0a2a'; m.globalAlpha = on ? 0.85 : 0.9; m.fillRect(wx, wy, 26, 32); m.globalAlpha = 1;
      }
      // shop window: warm interior, shelf lines, silhouettes
      const sw = w - 44, wg = m.createLinearGradient(0, 590, 0, 780); wg.addColorStop(0, rr() < 0.5 ? '#d98a3e' : '#7fb4d8'); wg.addColorStop(1, rr() < 0.5 ? '#c24a78' : '#4a78c8');
      m.fillStyle = wg; m.fillRect(bx + 22, 588, sw, 190);
      m.fillStyle = 'rgba(60,20,90,0.55)'; for (let k = 0; k < 3; k++) { const px = bx + 40 + rr() * (sw - 100); m.beginPath(); m.ellipse(px, 700, 15, 18, 0, 0, TAU); m.fill(); m.fillRect(px - 20, 716, 40, 62); }
      m.fillStyle = 'rgba(40,10,70,0.45)'; m.fillRect(bx + 22, 650, sw, 4); m.fillRect(bx + 22 + sw / 2 - 3, 588, 6, 190);
      // awning stripes
      for (let sx = bx + 14; sx < bx + w - 14; sx += 30) { m.fillStyle = ((sx - bx) / 30 | 0) % 2 ? PAL.cream : (tone < 0.5 ? PAL.coral : PAL.teal); m.fillRect(sx, 548, 30, 36); }
      m.fillStyle = 'rgba(0,0,0,0.3)'; m.fillRect(bx + 14, 580, w - 28, 6);
      bx += w + 4;
    }
    m.restore();
  };
  MID = mkc(TM_, 800); const mc = mkc(TM_ * 3, 800); for (let k = 0; k < 3; k++) paintMid(mc.getContext('2d'), k * TM_);
  MID.getContext('2d').drawImage(mc, -TM_, 0);
  // ---- ROAD
  ROAD = mkc(TM_, 340); x = ROAD.getContext('2d'); r = RNG(31);
  g = x.createLinearGradient(0, 0, 0, 340); g.addColorStop(0, '#1a1040'); g.addColorStop(1, '#0d0824'); x.fillStyle = g; x.fillRect(0, 0, TM_, 340);
  const refl = mkc(TM_ * 3, 340), rx = refl.getContext('2d');
  rx.filter = 'blur(7px) saturate(1.3)'; rx.globalAlpha = 0.85; rx.translate(0, 0); rx.scale(1, -0.55); rx.drawImage(mc, 0, -800 + 0, TM_ * 3, 800); rx.filter = 'none';
  x.globalAlpha = 0.6; x.drawImage(refl, -TM_, 0); x.globalAlpha = 1;
  for (let i = 0; i < 60; i++) { const sx = r() * TM_, w = 4 + r() * 10; const sg = x.createLinearGradient(0, 0, 0, 340); sg.addColorStop(0, 'rgba(255,255,255,0.22)'); sg.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = sg; x.fillRect(sx, 0, w, 120 + r() * 220); }
  for (let y = 0; y < 340; y += 6) { x.fillStyle = 'rgba(10,6,30,' + (0.06 + 0.02 * ((y / 6) % 2)) + ')'; x.fillRect(0, y, TM_, 3); }
  x.fillStyle = 'rgba(255,200,230,0.25)'; x.fillRect(0, 0, TM_, 3);   // kerb highlight
}

// slide a tiled plate: x offset in px, covers the screen with wrap
function slide(img, off, y, sy = 1, smear = 0) {
  const T = img.width, o = mod(off, T), h = img.height * sy;
  for (let k = -1; k < 2; k++) { const px = -o + k * T; if (px > W + smear + 5 || px + T < -smear - 5) continue; ctx.drawImage(img, px, y, T, h); if (smear) { ctx.globalAlpha = 0.4; ctx.drawImage(img, px - smear, y, T, h); ctx.drawImage(img, px + smear, y, T, h); ctx.globalAlpha = 1; } }
}
function farPlate(scroll, y = 0) { slide(FAR, scroll, y); }
function midPlate(scroll, y = 0) { slide(MID, scroll, y); }
function roadPlate(scroll, y = 740) { slide(ROAD, scroll, y, 1, 14); }

// neon sign: tube outline + backlit letters, flicker on ones. wide enough for its text by construction.
function neonSign(s, sx, t, k = 1) {
  const c = ctx; c.save(); c.translate(sx, s.y);
  const fl = 0.86 + 0.14 * Math.sin(t * 7 + s.x) + ((Math.floor(t * 24) + (s.x | 0)) % 53 === 0 ? -0.5 : 0);
  if (s.v) {
    const letters = s.t.split(''), size = 44, h = letters.length * (size + 12) + 40, w = size + 46;
    c.fillStyle = 'rgba(14,8,40,0.85)'; c.fillRect(-w / 2, -h / 2, w, h);
    c.strokeStyle = s.c; c.lineWidth = 5; c.shadowColor = s.c; c.shadowBlur = 24 * fl; c.globalAlpha = fl; c.strokeRect(-w / 2, -h / 2, w, h);
    letters.forEach((l, i) => fitText(l, 0, -h / 2 + 38 + i * (size + 12), { size, fill: '#fff', stroke: s.c, sw: 4 }));
  } else {
    c.font = `64px ${FONT}`; const tw = c.measureText(s.t).width, w = tw + 80, h = 104;
    c.fillStyle = 'rgba(14,8,40,0.85)'; c.fillRect(-w / 2, -h / 2, w, h);
    c.strokeStyle = s.c; c.lineWidth = 6; c.shadowColor = s.c; c.shadowBlur = 26 * fl; c.globalAlpha = fl; c.strokeRect(-w / 2, -h / 2, w, h);
    c.shadowBlur = 18; fitText(s.t, 0, 4, { size: 64, fill: '#fff4fa', stroke: s.c, sw: 7, maxW: w - 60 });
  }
  c.restore();
}
function signs(scroll, t, ox = 0) {
  for (const s of SIGNS) for (let k = -1; k < 2; k++) { const sx = s.x - mod(scroll, TM_) + k * TM_ + ox; if (sx > -260 && sx < W + 260) neonSign(s, sx, t); }
}
// sign light spilled on the wet road
function signSpill(scroll, y) {
  const c = ctx; c.save(); c.globalCompositeOperation = 'lighter';
  for (const s of SIGNS) for (let k = -1; k < 2; k++) { const sx = s.x - mod(scroll, TM_) + k * TM_; if (sx < -200 || sx > W + 200) continue; const g = c.createLinearGradient(0, y, 0, y + 300); g.addColorStop(0, s.c); g.addColorStop(1, 'rgba(0,0,0,0)'); c.globalAlpha = 0.2; c.fillStyle = g; c.fillRect(sx - 70, y, 140, 300); }
  c.restore();
}
// rain on ones, slanted, two depths; ripples on the road
function rain(t, n = 170, alpha = 0.32, y0 = 0, y1 = H) {
  const c = ctx, r = RNG(77); c.save(); c.strokeStyle = '#d9d0ff'; c.lineWidth = 2; c.lineCap = 'round';
  for (let i = 0; i < n; i++) {
    const sp = 1500 + r() * 900, len = 40 + r() * 50, x0 = r() * (W + 600), ph = r() * 2000, big = i % 4 === 0;
    const y = mod(ph + t * sp, H + 200) - 100, x = mod(x0 - t * 280, W + 600) - 300 + y * 0.18;
    c.globalAlpha = alpha * (big ? 1 : 0.6); c.lineWidth = big ? 2.5 : 1.5;
    c.beginPath(); c.moveTo(x, y); c.lineTo(x - len * 0.18, y - len); c.stroke();
  }
  c.restore();
}
function ripples(t, y0, y1, n = 14, scroll = 900) {
  const c = ctx, r = RNG(91); c.save(); c.strokeStyle = 'rgba(210,200,255,0.55)'; c.lineWidth = 2;
  for (let i = 0; i < n; i++) {
    const ph = r() * 3, x = mod(r() * W - t * scroll * 0.5, W + 200) - 100, y = y0 + r() * (y1 - y0), u = mod(t * 1.4 + ph, 1);
    c.globalAlpha = (1 - u) * 0.6; c.beginPath(); c.ellipse(x, y, 8 + u * 46, 2.5 + u * 12, 0, 0, TAU); c.stroke();
  }
  c.restore();
}
