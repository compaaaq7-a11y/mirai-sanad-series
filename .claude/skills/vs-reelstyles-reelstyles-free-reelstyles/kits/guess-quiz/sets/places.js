// =====================================================================
//  sets/places.js: the STORY PLACES of the guess-quiz kit (9:16 world 1080 x 1920, the floor line where feet stand = FLOOR 1600).
//  Classic script; needs engine/runtime.js and sets/look.js (lightSource, beam, contactShadow, dust, _mixC) first.
//  Every place = 3 depth layers for parallax: far (k 0.35: sky / back wall + big shapes), mid (k 1: floor, props, the cast),
//  near (k 1.5: foreground bushes, seat backs, rails at the bottom corners). Drawn wider than the frame (x -700..1780) so pans,
//  trucks and pull-outs never show an edge. Props carry the kit's thick plum outline (INK) and candy band colours.
//    PLACES[name] = { tod, far(t, T, S, L), mid(t, T, S, L, cast), near(t, T, S, L), seat }   T = TOD[...] light, S = the shot
//    names: home (living room, TV plays the quiz), street (candy shop row, lamp posts, bus stop), park (hills, trees, pond, bench),
//           school (classroom, chalkboard with silhouettes), porch (house front at night: porch lamp, moon, steps, bench),
//           bus (city bus inside, the city scrolls past the windows), studio (the quiz show: LED arch, ring screen, podium, crowd)
//    TOD: day | dusk | night | show (studio): sky colours, window light, lamps on/off, rim colour for the cast, grade for finish()
//    seat: y of the seat top in the place (person(..., { seat: FLOOR - y }) sits on it)
// =====================================================================
const FLOOR = 1600;
const TOD = {
  day:   { sky: ['#3FA9F5', '#FFE3B0'], hill: ['#46E39B', '#2BB57A'], win: '#BDF4FF', lamps: 0, rim: '#FFF0A8', amb: 0.06, tint: 'rgba(255,190,110,0.10)', vig: 0.5, haze: 'rgba(255,236,200,0.16)', key: '#FFE2A0', keyA: 0.42, shade: 'rgba(60,16,100,0.30)' },
  dusk:  { sky: ['#5A2A8C', '#FF9A5C'], hill: ['#7A3A8C', '#4A1F66'], win: '#FFC46B', lamps: 0.7, rim: '#FFB24A', amb: 0.18, tint: 'rgba(255,140,40,0.12)', vig: 0.52, haze: 'rgba(255,170,120,0.14)', key: '#FFA860', keyA: 0.4, shade: 'rgba(60,10,90,0.34)' },
  night: { sky: ['#070B2E', '#26206A'], hill: ['#18245A', '#0C1238'], win: '#FFD58A', lamps: 1, rim: '#86AEFF', amb: 0.42, tint: 'rgba(20,40,140,0.16)', vig: 0.58, haze: 'rgba(120,150,255,0.08)', key: '#FFD58A', keyA: 0.3, shade: 'rgba(10,5,40,0.3)' },
  show:  { sky: ['#2B1D66', '#100833'], hill: ['#22164E', '#07041A'], win: '#FFE14D', lamps: 1, rim: '#A8EEFF', amb: 0.2, tint: 'rgba(0,0,0,0)', vig: 0.45, haze: 'rgba(170,150,255,0.10)' },
};
// ---- outlined candy shapes (the kit's prop look): fill + plum outline
function _sh(fn, fill, ow = 7) { ctx.beginPath(); fn(); ctx.fillStyle = fill; ctx.fill(); if (ow) { ctx.lineWidth = ow; ctx.strokeStyle = INK; ctx.lineJoin = 'round'; ctx.stroke(); } }
const _rr = (x, y, w, h, r, fill, ow) => _sh(() => ctx.roundRect(x, y, w, h, r), fill, ow);
const _el = (x, y, rx, ry, fill, ow) => _sh(() => ctx.ellipse(x, y, rx, ry, 0, 0, TAU), fill, ow);
const _dark = (c, k) => _mixC(c, '#0A0420', k);
function _sky(T, y1 = 1300, stars = true, t = 0) {
  const g = ctx.createLinearGradient(0, -600, 0, y1); g.addColorStop(0, T.sky[0]); g.addColorStop(1, T.sky[1]);
  ctx.fillStyle = g; ctx.fillRect(-900, -900, 2900, y1 + 900);
  if (T.lamps > 0.5 && stars) { const r = rng(5); ctx.fillStyle = '#FFFFFF'; for (let i = 0; i < 70; i++) { ctx.globalAlpha = 0.4 + 0.5 * Math.abs(Math.sin(t * 1.5 + i)); ctx.beginPath(); ctx.arc(-700 + r() * 2500, -500 + r() * 1300, 2 + r() * 3, 0, TAU); ctx.fill(); } ctx.globalAlpha = 1; }
}
function _floor(y, c0, c1, plank = 0) {
  const g = ctx.createLinearGradient(0, y, 0, 2600); g.addColorStop(0, c0); g.addColorStop(1, c1); ctx.fillStyle = g; ctx.fillRect(-900, y, 2900, 2700 - y);
  if (plank) { ctx.strokeStyle = 'rgba(10,0,30,0.22)'; ctx.lineWidth = 4; for (let i = 0; i < 9; i++) { const yy = y + 30 + i * i * 14; ctx.beginPath(); ctx.moveTo(-900, yy); ctx.lineTo(2000, yy); ctx.stroke(); } }
}
function _tree(x, y, s, T, t) {
  _rr(x - 22 * s, y - 260 * s, 44 * s, 260 * s, 14, _dark('#8A4A2A', T.amb), 7);
  const sw = Math.sin(t * 1.3 + x) * 8 * s;
  for (const [dx, dy, r] of [[-70, -300, 120], [70, -310, 115], [0, -420, 140]]) _el(x + dx * s + sw, y + dy * s, r * s, r * s * 0.92, _dark(T.hill[0], 0.15 + T.amb), 7);
}
function _lamp(x, y, T, h = 520) {
  _rr(x - 12, y - h, 24, h, 10, '#2D1B7A', 6); _rr(x - 44, y - h - 60, 88, 70, 26, '#3A2A8C', 7);
  if (T.lamps) { lightSource(x, y - h - 22, 20, '#FFE7A8', T.lamps); beam(x, y - h, x, y, 30, 220, '#FFD58A', 0.22 * T.lamps); }
}
function _window(x, y, w, h, T, t, frame = '#FFF0D8') {
  _rr(x - 10, y - 10, w + 20, h + 20, 22, frame, 7);
  const g = ctx.createLinearGradient(0, y, 0, y + h); g.addColorStop(0, T.sky[0]); g.addColorStop(1, T.sky[1]); _rr(x, y, w, h, 14, g, 5);
  if (T.lamps > 0.5) { ctx.fillStyle = '#FFF6D8'; ctx.beginPath(); ctx.arc(x + w * 0.7, y + h * 0.3, w * 0.09, 0, TAU); ctx.fill(); } else { ctx.fillStyle = 'rgba(255,255,255,0.7)'; ctx.beginPath(); ctx.ellipse(x + w * 0.3 + (t * 12) % (w * 0.5), y + h * 0.3, w * 0.16, h * 0.06, 0, 0, TAU); ctx.fill(); }
  ctx.strokeStyle = frame; ctx.lineWidth = 12; ctx.beginPath(); ctx.moveTo(x + w / 2, y); ctx.lineTo(x + w / 2, y + h); ctx.moveTo(x, y + h / 2); ctx.lineTo(x + w, y + h / 2); ctx.stroke();
}
function _house(x, y, w, h, col, roof, T, t, door = true) {
  _sh(() => { ctx.moveTo(x - 20, y - h); ctx.lineTo(x + w / 2, y - h - w * 0.42); ctx.lineTo(x + w + 20, y - h); ctx.closePath(); }, _dark(roof, T.amb), 7);
  _rr(x, y - h, w, h, 8, _dark(col, T.amb), 7);
  const lit = T.lamps > 0.5;
  for (const [wx, wy] of [[0.14, 0.18], [0.58, 0.18]]) _rr(x + w * wx, y - h + h * wy, w * 0.28, h * 0.26, 10, lit ? '#FFD58A' : _dark('#BDF4FF', T.amb), 6);
  if (door) _rr(x + w * 0.36, y - h * 0.45, w * 0.28, h * 0.45, [w * 0.14, w * 0.14, 0, 0], _dark('#FF5FA2', T.amb), 6);
  if (lit) lightSource(x + w * 0.28, y - h * 0.55, 6, '#FFD58A', 0.5);
}
function _bush(x, y, s, c, ow = 7) { for (const [dx, dy, r] of [[-60, 0, 70], [50, 5, 64], [0, -40, 78]]) _el(x + dx * s, y + dy * s, r * s, r * s * 0.8, c, ow); }
function _crowdRow(t, y, n, x0, dx, seed, T, s = 1) {   // audience silhouettes: heads + shoulders bobbing
  const r = rng(seed); const cols = ['#5C9BFF', '#FF5FA2', '#46E39B', '#FFA63D', '#9457FF'];
  for (let i = 0; i < n; i++) { const x = x0 + i * dx + r() * 20, b = Math.abs(Math.sin(t * (3 + r() * 2) + i)) * 14 * s, c = _dark(cols[i % 5], 0.45 + T.amb * 0.5);
    _rr(x - 46 * s, y - 70 * s - b, 92 * s, 120 * s, 40 * s, c, 0); _el(x, y - 100 * s - b, 34 * s, 36 * s, _dark('#E8A27E', 0.4 + T.amb * 0.5), 0); }
}

// ---- LIGHT + FINISH for every place (art director 12-11: day places read as flat free-template vectors without it).
//   PLACES[name].light = { x, y } the key light in world px (sun, window, lamp); wall = y of the wall/floor seam (ambient occlusion).
//   lightBehind(P, T, t): in the mid layer before the cast: warm floor pool under the key, a soft occlusion band at the seam.
//   lightOver(P, T, t): screen space after the layers: light shafts from the key, bloom, a plum shade on the far side, haze
//   at the horizon. engine/story.js calls both on every shot; a new place only needs light + wall.
function lightBehind(P, T, t) {
  const L = P.light; if (!L) return;
  if (P.wall) { const g = ctx.createLinearGradient(0, P.wall - 10, 0, P.wall + 90); g.addColorStop(0, 'rgba(40,10,70,0.32)'); g.addColorStop(1, 'rgba(40,10,70,0)'); ctx.fillStyle = g; ctx.fillRect(-900, P.wall - 10, 2900, 100); }
  ctx.save(); ctx.globalCompositeOperation = 'screen'; const fx = lerp(L.x, 540, 0.65), g = ctx.createRadialGradient(fx, FLOOR, 20, fx, FLOOR, 640);
  g.addColorStop(0, _mixC(T.key, 'rgba(0,0,0,0)', 0.45)); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(fx, FLOOR, 700, 200, 0, 0, TAU); ctx.fill(); ctx.restore();
}
function lightOver(P, T, t) {
  const L = P.light; if (!L) return;
  const [sx, sy] = toScreen(L.x, L.y, L.k ?? 1), a = T.keyA ?? 0.3;
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalCompositeOperation = 'screen';
  for (let i = 0; i < 4; i++) {   // shafts: long soft wedges from the key toward the floor, drifting slowly
    const ang = Math.atan2(1500 - sy, 540 - sx) + (i - 1.5) * 0.16 + Math.sin(t * 0.4 + i) * 0.02, len = 2600, w = 70 + i * 26;
    const ex = sx + Math.cos(ang) * len, ey = sy + Math.sin(ang) * len, nx = -Math.sin(ang), ny = Math.cos(ang);
    const g = ctx.createLinearGradient(sx, sy, ex, ey); g.addColorStop(0, _mixC(T.key, 'rgba(0,0,0,0)', 0.2)); g.addColorStop(0.55, _mixC(T.key, 'rgba(0,0,0,0)', 0.8)); g.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.globalAlpha = a * (i % 2 ? 0.5 : 0.8); ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(sx + nx * 8, sy + ny * 8); ctx.lineTo(ex + nx * w * 4, ey + ny * w * 4); ctx.lineTo(ex - nx * w * 2, ey - ny * w * 2); ctx.lineTo(sx - nx * 8, sy - ny * 8); ctx.fill();
  }
  ctx.globalAlpha = 1; const b = ctx.createRadialGradient(sx, sy, 0, sx, sy, 760); b.addColorStop(0, _mixC(T.key, 'rgba(0,0,0,0)', 0.25)); b.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = b; ctx.globalAlpha = a * 1.3; ctx.fillRect(0, 0, W, H);
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  const side = sx < 540 ? 1 : -1, sh = ctx.createLinearGradient(side > 0 ? 0 : W, 0, side > 0 ? W : 0, 0); sh.addColorStop(0, 'rgba(0,0,0,0)'); sh.addColorStop(0.55, 'rgba(0,0,0,0)'); sh.addColorStop(1, T.shade || 'rgba(40,10,70,0.25)');
  ctx.fillStyle = sh; ctx.fillRect(0, 0, W, H);   // the far side falls into plum shade: modelling, never flat
  const hy = toScreen(0, (P.wall ?? 1250), 0.6)[1], hz = ctx.createLinearGradient(0, hy - 260, 0, hy + 160); hz.addColorStop(0, 'rgba(0,0,0,0)'); hz.addColorStop(0.6, T.haze); hz.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = hz; ctx.fillRect(0, hy - 260, W, 420);
  ctx.restore();
}

const PLACES = {
  // ---- living room: window (sky by time of day), shelf with photo + trophy spot, floor lamp, sofa, rug, TV showing the quiz
  home: { tod: 'day', seat: 1490, light: { x: -250, y: 700, k: 0.35 }, wall: 1220,
    far(t, T) {
      ctx.fillStyle = _dark('#FF9EC4', 0.15 + T.amb); ctx.fillRect(-900, -900, 2900, 2300);
      ctx.fillStyle = _dark('#FFB8D4', 0.12 + T.amb); for (let x = -880; x < 2000; x += 120) ctx.fillRect(x, -900, 50, 2300);   // stripes
      _rr(-900, 1180, 2900, 40, 0, _dark('#FFF0D8', T.amb), 0);
      _window(-430, 520, 360, 470, T, t); _window(1150, 520, 360, 470, T, t);
      ctx.strokeStyle = INK; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(-500, 230); ctx.quadraticCurveTo(540, 420, 1580, 230); ctx.stroke();
      for (let i = 0; i < 16; i++) { const x = -440 + i * 128, y = 230 + 190 * (1 - ((x - 540) / 1040) ** 2) * 0.95, sw = Math.sin(t * 2 + i) * 0.08;
        ctx.save(); ctx.translate(x, y); ctx.rotate(sw); _sh(() => { ctx.moveTo(-40, 0); ctx.lineTo(40, 0); ctx.lineTo(0, 74); ctx.closePath(); }, _dark(['#FFE14D', '#46E39B', '#5CE1FF', '#FF8A3D'][i % 4], T.amb), 5); ctx.restore(); }
      for (const [x, y, w, h, c] of [[110, 860, 150, 190, '#5C9BFF'], [300, 900, 120, 120, '#46E39B'], [460, 840, 110, 150, '#FF8A3D']]) { _rr(x, y, w, h, 10, '#FFF0D8', 6); _rr(x + 14, y + 14, w - 28, h - 28, 6, _dark(c, T.amb), 0); _el(x + w / 2, y + h * 0.42, w * 0.16, w * 0.16, '#FFE14D', 0); }
      _rr(150, 640, 300, 26, 8, _dark('#8A4A2A', T.amb), 6);   // shelf
      _rr(190, 520, 110, 120, 10, '#FFE14D', 6); _rr(208, 538, 74, 84, 6, '#5CE1FF', 0); _el(245, 590, 18, 22, '#FF8A3D', 0);   // photo
      _el(400, 600, 34, 40, _dark('#46E39B', T.amb), 6);   // plant
      _rr(640, 600, 330, 220, 22, '#1A0F3A', 7);   // TV playing the quiz (band gradient + spinning ring)
      ctx.save(); ctx.beginPath(); ctx.roundRect(655, 615, 300, 190, 14); ctx.clip(); const gg = ctx.createLinearGradient(655, 615, 955, 805); gg.addColorStop(0, '#5C9BFF'); gg.addColorStop(1, '#9457FF'); ctx.fillStyle = gg; ctx.fillRect(655, 615, 300, 190);
      ctx.strokeStyle = '#FFE14D'; ctx.lineWidth = 12; ctx.beginPath(); ctx.arc(805, 710, 60, -Math.PI / 2, -Math.PI / 2 + TAU * ((t * 0.4) % 1)); ctx.stroke(); ctx.restore();
      _rr(770, 820, 70, 40, 6, '#1A0F3A', 0);
    },
    mid(t, T, S, L, cast) {
      _floor(1220, _dark('#C9844F', T.amb), _dark('#7A4A2A', T.amb + 0.2), 1);
      _el(540, 1640, 520, 120, _dark('#46E39B', 0.1 + T.amb), 0); _el(540, 1640, 430, 90, _dark('#FFE14D', 0.15 + T.amb), 0);   // rug
      _rr(-330, 1040, 60, 560, 20, '#2D1B7A', 6); _rr(-400, 980, 200, 90, 40, '#FFF0A0', 7);   // floor lamp
      if (T.lamps) { lightSource(-300, 1030, 16, '#FFE7A8', 0.8); beam(-300, 1060, -260, 1600, 60, 340, '#FFD58A', 0.25); }
      // sofa (seat top y 1490)
      _rr(90, 1260, 900, 240, 70, _dark('#5C9BFF', T.amb), 8); _rr(60, 1400, 160, 210, 60, _dark('#3E7BE0', T.amb), 8); _rr(860, 1400, 160, 210, 60, _dark('#3E7BE0', T.amb), 8);
      _rr(180, 1470, 720, 70, 30, _dark('#7FB5FF', T.amb), 7); _rr(130, 1540, 820, 60, 20, _dark('#2D1B7A', T.amb), 6);
      cast();
      if (T.lamps) dust(t, -200, 900, 1500, 700, 'rgba(255,220,160,0.5)', 24, 9);
    },
    near(t, T) { _el(1350, 2040, 220, 300, _dark('#2BB57A', 0.35 + T.amb), 0); _rr(-500, 1880, 520, 260, 40, _dark('#8A4A2A', 0.35 + T.amb), 0); },
  },
  // ---- street: candy shop row, lamp posts, a bus stop, a tree, a cat on the wall (the item cast can act here)
  street: { tod: 'day', light: { x: 820, y: 200, k: 0.35 }, wall: 1390,
    far(t, T) {
      _sky(T, 1300, true, t);
      if (T.lamps < 0.5) { lightSource(820, 200, 38, '#FFF6C8', 0.7); for (let i = 0; i < 4; i++) { const x = ((t * 22 + i * 520) % 2400) - 800; _el(x, 300 + i * 110, 140, 46, 'rgba(255,255,255,0.9)', 0); _el(x + 60, 280 + i * 110, 80, 40, 'rgba(255,255,255,0.9)', 0); }
        ctx.strokeStyle = INK; ctx.lineWidth = 5; for (let i = 0; i < 5; i++) { const x = ((t * 60 + i * 140) % 1800) - 400, y = 560 + Math.sin(i * 2) * 60, f = Math.sin(t * 9 + i) * 12; ctx.beginPath(); ctx.moveTo(x - 22, y - f); ctx.quadraticCurveTo(x - 10, y - 10, x, y); ctx.quadraticCurveTo(x + 10, y - 10, x + 22, y - f); ctx.stroke(); } }
      for (let i = 0; i < 9; i++) { const x = -800 + i * 330, h = 520 + ((i * 137) % 260); _rr(x, 1250 - h, 260, h + 60, 10, _dark(['#5C9BFF', '#9457FF', '#17A6D6'][i % 3], 0.35 + T.amb), 0);
        for (let r = 0; r < 4; r++) for (let c = 0; c < 2; c++) _rr(x + 40 + c * 110, 1250 - h + 60 + r * 110, 60, 60, 6, T.lamps > 0.5 && (r + c + i) % 3 ? '#FFD58A' : _dark('#BDF4FF', 0.3 + T.amb), 0); }
    },
    mid(t, T, S, L, cast) {
      const cols = [['#FF8A3D', '#C0143F'], ['#46E39B', '#2D1B7A'], ['#FF5FA2', '#9457FF'], ['#FFE14D', '#FF3D86']];
      for (let i = 0; i < 6; i++) { const x = -700 + i * 420; _house(x, 1330, 360, 430, cols[i % 4][0], cols[i % 4][1], T, t); }
      _rr(-900, 1330, 2900, 60, 0, _dark('#D9D4E8', T.amb), 0);   // kerb
      _floor(1390, _dark('#FFE1C4', T.amb), _dark('#C99A7A', T.amb + 0.2)); ctx.fillStyle = 'rgba(10,0,30,0.12)'; for (let x = -900; x < 2000; x += 180) ctx.fillRect(x, 1390, 8, 1300);
      _lamp(-120, 1400, T); _lamp(1240, 1400, T);
      _rr(820, 1050, 16, 350, 6, '#2D1B7A', 5); _el(828, 1040, 60, 60, '#FFE14D', 7); if (typeof text === 'function') { ctx.fillStyle = INK; ctx.font = '900 44px Inter'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('BUS', 828, 1042); }
      _tree(1500, 1400, 1.1, T, t);
      _rr(-900, 1180, 700, 160, 14, _dark('#FFF0D8', T.amb), 6);   // low wall
      cast();
    },
    near(t, T) { _bush(-260, 1960, 1.6, _dark('#2BB57A', 0.3 + T.amb), 0); _bush(1340, 1980, 1.7, _dark('#2BB57A', 0.35 + T.amb), 0); },
  },
  // ---- park: hills, trees, a pond with ripples, a bench (seat top y 1490), flower bushes
  park: { tod: 'day', seat: 1490, light: { x: 880, y: 260, k: 0.35 }, wall: 1270,
    far(t, T) {
      _sky(T, 1200, true, t);
      if (T.lamps < 0.5) { lightSource(880, 260, 40, '#FFF6C8', 0.8); for (let i = 0; i < 3; i++) { const x = ((t * 18 + i * 600) % 2400) - 800; _el(x, 380 + i * 120, 130, 44, 'rgba(255,255,255,0.85)', 0); } }
      _sh(() => { ctx.moveTo(-900, 1250); ctx.quadraticCurveTo(-200, 800, 500, 1150); ctx.quadraticCurveTo(1100, 860, 2000, 1200); ctx.lineTo(2000, 1600); ctx.lineTo(-900, 1600); }, T.hill[1], 0);
      for (const x of [-500, 300, 1300]) _tree(x, 1180, 0.7, T, t);
    },
    mid(t, T, S, L, cast) {
      _sh(() => { ctx.moveTo(-900, 1260); ctx.quadraticCurveTo(300, 1150, 2000, 1280); ctx.lineTo(2000, 2700); ctx.lineTo(-900, 2700); }, T.hill[0], 0);
      _sh(() => { ctx.moveTo(380, 2700); ctx.quadraticCurveTo(520, 1600, 760, 1270); ctx.lineTo(860, 1270); ctx.quadraticCurveTo(760, 1650, 900, 2700); }, _dark('#FFE1C4', T.amb), 0);   // path
      _el(-180, 1380, 300, 70, _dark('#5CE1FF', T.amb), 7); for (let i = 0; i < 3; i++) { const k = (t * 0.6 + i / 3) % 1; ctx.strokeStyle = `rgba(255,255,255,${0.7 * (1 - k)})`; ctx.lineWidth = 4; ctx.beginPath(); ctx.ellipse(-180, 1380, 80 + k * 200, 18 + k * 44, 0, 0, TAU); ctx.stroke(); }
      _tree(-560, 1380, 1.3, T, t); _tree(1500, 1360, 1.4, T, t);
      for (const [x, c] of [[1100, '#FF5FA2'], [-80, '#FFE14D']]) { _bush(x, 1300, 0.8, _dark('#2BB57A', T.amb), 6); for (let i = 0; i < 5; i++) _el(x - 60 + i * 30, 1270 - (i % 2) * 30, 12, 12, c, 0); }
      // bench
      _rr(120, 1380, 860, 60, 20, _dark('#FF8A3D', T.amb), 7); _rr(120, 1290, 860, 60, 20, _dark('#FF8A3D', T.amb), 7);
      _rr(100, 1470, 900, 44, 16, _dark('#FFA63D', T.amb), 7); _rr(170, 1510, 34, 100, 8, '#2D1B7A', 5); _rr(900, 1510, 34, 100, 8, '#2D1B7A', 5);
      _lamp(1180, 1560, T, 600);
      cast();
      if (T.lamps < 0.5) dust(t, -200, 900, 1500, 900, 'rgba(255,255,200,0.6)', 18, 4);
    },
    near(t, T) { _bush(-300, 1990, 1.9, _dark('#17A675', 0.25 + T.amb), 0); _bush(1380, 1960, 1.8, _dark('#17A675', 0.3 + T.amb), 0); for (let i = 0; i < 6; i++) _el(1250 + i * 40, 1850 - (i % 2) * 40, 16, 16, '#FF5FA2', 0); },
  },
  // ---- classroom: windows, a chalkboard with quiz silhouettes, a clock, posters, desks
  school: { tod: 'day', seat: 1480, light: { x: -410, y: 640, k: 0.35 }, wall: 1150,
    far(t, T) {
      ctx.fillStyle = _dark('#FFE9A8', 0.1 + T.amb); ctx.fillRect(-900, -900, 2900, 2300);
      _rr(-900, 1120, 2900, 30, 0, _dark('#FFA63D', T.amb), 0);
      _window(-560, 520, 300, 420, T, t); _window(1340, 520, 300, 420, T, t);
      _rr(230, 540, 620, 380, 20, '#8A4A2A', 8); _rr(252, 562, 576, 336, 10, _dark('#17694A', T.amb), 0);   // chalkboard: whole inside x 230-850 (art director 12-11: it ran off the sides)
      ctx.save(); for (const [k, x, y, s] of [['elephant', 380, 740, 0.4], ['cat', 545, 750, 0.36], ['duck', 705, 750, 0.36]]) { const it = ITEMS[k], b = itemBox(it); ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.translate(-(b.x0 + b.x1) / 2, -(b.y0 + b.y1) / 2); drawItem(it, t, true, 'rgba(255,255,255,0.85)'); ctx.restore(); } ctx.restore();
      ctx.fillStyle = 'rgba(255,255,255,0.85)'; ctx.font = '900 56px Inter'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('? ? ?', 540, 620);
      _el(540, 420, 60, 60, '#FFFFFF', 7); ctx.strokeStyle = INK; ctx.lineWidth = 7; ctx.beginPath(); ctx.moveTo(540, 420); ctx.lineTo(540 + Math.sin(t * 2) * 40, 420 - Math.cos(t * 2) * 40); ctx.moveTo(540, 420); ctx.lineTo(565, 420); ctx.stroke();
      for (const [x, c] of [[-420, '#FF5FA2'], [1380, '#5C9BFF']]) { _rr(x, 560, 150, 200, 10, c, 6); _el(x + 75, 640, 40, 40, '#FFE14D', 0); }
    },
    mid(t, T, S, L, cast) {
      _floor(1150, _dark('#B9E0D0', T.amb), _dark('#5C8A7A', T.amb + 0.2), 1);
      _rr(180, 1020, 720, 90, 16, _dark('#FFE1C4', T.amb), 7);   // teacher's desk under the board
      _rr(220, 1110, 30, 90, 6, '#2D1B7A', 0); _rr(830, 1110, 30, 90, 6, '#2D1B7A', 0);
      for (const [x, y, s] of [[-420, 1500, 1], [1300, 1500, 1]]) { _rr(x - 170 * s, y - 120, 340 * s, 40, 12, _dark('#FFA63D', T.amb), 7); _rr(x - 150 * s, y - 80, 24, 190, 6, '#2D1B7A', 5); _rr(x + 126 * s, y - 80, 24, 190, 6, '#2D1B7A', 5); }
      for (let i = 0; i < 5; i++) _rr(270 + i * 115, 1040 - 60 - (i % 2) * 20, 80, 60, 8, ['#FF5FA2', '#5CE1FF', '#FFE14D', '#46E39B', '#FFA63D'][i], 5);   // cards on the desk
      cast();
      dust(t, -200, 700, 1500, 900, 'rgba(255,255,220,0.55)', 20, 6);
    },
    near(t, T) { _rr(-560, 1760, 600, 70, 20, _dark('#FFA63D', 0.3 + T.amb), 0); _rr(1040, 1780, 620, 70, 20, _dark('#FFA63D', 0.3 + T.amb), 0); },
  },
  // ---- night exterior: the house front, porch lamp (warm pool on the cast), steps, a bench (seat top 1490), moon + stars, fence
  porch: { tod: 'night', seat: 1490, light: { x: 540, y: 720 }, wall: 1440,
    far(t, T) {
      _sky(T, 1300, true, t); lightSource(860, 240, 54, '#FFF6D8', 0.55); _el(860, 240, 54, 54, '#FFF6D8', 0);
      for (let i = 0; i < 5; i++) _house(-800 + i * 560, 1260, 300, 300, '#5C9BFF', '#2D1B7A', T, t, false);
    },
    mid(t, T, S, L, cast) {
      _rr(-900, 600, 2900, 1000, 0, _dark('#FF8A3D', 0.55), 0); for (let x = -880; x < 2000; x += 70) { ctx.fillStyle = 'rgba(10,0,30,0.18)'; ctx.fillRect(x, 600, 10, 1000); }   // siding
      _sh(() => { ctx.moveTo(-900, 600); ctx.lineTo(2000, 600); ctx.lineTo(2000, 480); ctx.lineTo(-900, 480); }, _dark('#C0143F', 0.5), 7);   // porch roof
      _rr(-520, 820, 300, 640, [150, 150, 0, 0], _dark('#9457FF', 0.4), 8); _el(-260, 1150, 14, 14, '#FFE14D', 4);   // door
      _window(1180, 800, 300, 360, { ...T, sky: ['#FFD58A', '#FF9A5C'] }, t, '#FFF0D8');
      _floor(1440, _dark('#C9844F', 0.45), _dark('#5C2A14', 0.6), 1);
      lightSource(540, 720, 22, '#FFE7A8', 1); _rr(500, 640, 80, 70, 16, '#3A2A8C', 6); beam(540, 740, 540, 1600, 50, 520, '#FFD58A', 0.34);
      for (const x of [-120, 1200]) { _rr(x, 1080, 40, 520, 10, _dark('#FFF0D8', 0.35), 6); }
      _rr(140, 1380, 820, 60, 20, _dark('#46E39B', 0.35), 7); _rr(110, 1470, 880, 44, 16, _dark('#46E39B', 0.25), 7); _rr(170, 1510, 34, 100, 8, '#1A0F3A', 5); _rr(890, 1510, 34, 100, 8, '#1A0F3A', 5);   // bench
      cast();
      dust(t, 300, 800, 500, 700, 'rgba(255,220,150,0.7)', 18, 12);   // moths in the lamp light
    },
    near(t, T) { for (let i = 0; i < 9; i++) _rr(-640 + i * 80, 1780, 40, 300, [20, 20, 0, 0], _dark('#FFF0D8', 0.55), 0); for (let i = 0; i < 9; i++) _rr(1120 + i * 80, 1780, 40, 300, [20, 20, 0, 0], _dark('#FFF0D8', 0.55), 0); },
  },
  // ---- bus inside: seats (seat top 1480), poles, hand straps that sway, windows with the city scrolling past
  bus: { tod: 'dusk', seat: 1480, light: { x: 1150, y: 760 }, wall: 1500,
    far(t, T) {
      _sky(T, 1300, true, t);
      for (let i = 0; i < 14; i++) { const x = ((i * 260 - t * 420) % 3640 + 3640) % 3640 - 1300, h = 380 + ((i * 97) % 300); _rr(x, 1100 - h, 220, h + 200, 8, _dark(['#5C9BFF', '#9457FF', '#FF5FA2'][i % 3], 0.3 + T.amb), 0);
        for (let r = 0; r < 3; r++) _rr(x + 40, 1100 - h + 50 + r * 100, 140, 40, 6, T.lamps > 0.5 ? '#FFD58A' : '#BDF4FF', 0); }
    },
    mid(t, T, S, L, cast) {
      const sway = Math.sin(t * 2.1) * 6;
      ctx.fillStyle = _dark('#FFE14D', 0.25 + T.amb * 0.5); ctx.fillRect(-900, -900, 2900, 1500); ctx.fillRect(-900, 1100, 2900, 600);   // the body around the windows
      // windows: two whole ones inside the frame (x 160-490, 590-920; art director 12-11: no window cut by a side), solid body beyond
      ctx.save(); ctx.beginPath(); ctx.rect(-900, -900, 2900, 2700); for (const x of [160, 590]) ctx.roundRect(x, 640, 330, 420, 40); ctx.fillStyle = _dark('#FFE14D', 0.25 + T.amb * 0.5); ctx.fill('evenodd'); ctx.restore();
      for (const x of [160, 590]) { _rr(x, 640, 330, 420, 40, 'rgba(0,0,0,0)', 12); ctx.fillStyle = 'rgba(255,255,255,0.18)'; ctx.beginPath(); ctx.moveTo(x + 40, 1060); ctx.lineTo(x + 170, 640); ctx.lineTo(x + 230, 640); ctx.lineTo(x + 100, 1060); ctx.fill(); }
      for (const x of [-560, 1180]) { _rr(x, 700, 260, 300, 30, _dark('#FF5FA2', 0.2 + T.amb * 0.4), 7); }   // ad panels off to the sides
      _rr(-900, 420, 2900, 60, 0, '#2D1B7A', 0); for (let i = 0; i < 8; i++) { const x = -500 + i * 260, a = Math.sin(t * 2.1 + i * 0.3) * 0.12; ctx.save(); ctx.translate(x, 470); ctx.rotate(a); _rr(-6, 0, 12, 120, 4, '#3A2A8C', 0); _el(0, 150, 34, 34, 'rgba(0,0,0,0)', 9); ctx.restore(); }
      _floor(1500, _dark('#5C6A8C', T.amb * 0.5), _dark('#2D2A4A', 0.3), 0); ctx.fillStyle = '#FFE14D'; ctx.fillRect(-900, 1500, 2900, 12);
      for (const x of [-60, 1140]) _rr(x - 12, 480, 24, 1120, 12, '#D9D4E8', 6);
      // seats: back + cushion (seat top 1480)
      for (const x of [110, 580]) { _rr(x, 1160 + sway * 0.3, 390, 340, 50, _dark('#FF3D86', 0.1 + T.amb * 0.4), 8); _rr(x - 10, 1460, 410, 80, 30, _dark('#FF5FA2', 0.1 + T.amb * 0.4), 7); _rr(x + 170, 1540, 50, 70, 8, '#1A0F3A', 0); }
      cast();
      if (T.lamps) { lightSource(540, 380, 14, '#FFF0C8', 0.5); }
    },
    near(t, T) { _rr(-700, 1700, 560, 500, 60, _dark('#FF3D86', 0.45 + T.amb * 0.4), 0); _rr(1260, 1700, 560, 500, 60, _dark('#FF3D86', 0.45 + T.amb * 0.4), 0); },
  },
  // ---- the quiz show (vertical): LED arch in the band gradient, the ring screen with the round's item, marquee bulbs,
  //      a podium, spotlights, crowd rows. S.screen = { item, ring: [L0, L1], reveal: L, band } drives the screen per shot.
  studio: { tod: 'show',
    far(t, T, S, L) {
      _sky(T, 1300, false, t);
      for (let i = 0; i < 6; i++) { const x = -600 + i * 380, k = 0.5 + 0.5 * Math.sin(t * 3 - i); const cg = ctx.createLinearGradient(0, 100, 0, 1100); cg.addColorStop(0, `rgba(255,255,255,${0.05 + 0.12 * k})`); cg.addColorStop(1, 'rgba(255,255,255,0)'); ctx.fillStyle = cg; ctx.fillRect(x, 100, 60, 1000); }
      const sc = S.screen || {}, band = BANDS[sc.band || 'hard'], ax = 170, ay = 330, aw = 740, ah = 760;
      ctx.lineWidth = 26; ctx.strokeStyle = '#1A0F3A'; ctx.beginPath(); ctx.roundRect(ax - 16, ay - 16, aw + 32, ah + 32, [380, 380, 40, 40]); ctx.stroke();
      ctx.save(); ctx.beginPath(); ctx.roundRect(ax, ay, aw, ah, [370, 370, 26, 26]); ctx.clip();
      const a = t * 0.2, gg = ctx.createLinearGradient(540 - Math.cos(a) * 500, 700 - Math.sin(a) * 400, 540 + Math.cos(a) * 500, 700 + Math.sin(a) * 400); gg.addColorStop(0, band.g[0]); gg.addColorStop(1, band.g[1]); ctx.fillStyle = gg; ctx.fillRect(ax, ay, aw, ah);
      ctx.fillStyle = 'rgba(255,255,255,0.16)'; ctx.translate(540, 700); ctx.rotate(-0.5); for (let x = -1400 + (t * 60) % 240; x < 1400; x += 240) ctx.fillRect(x, -1400, 100, 2800); ctx.setTransform(ctx.getTransform()); ctx.rotate(0.5); ctx.translate(-540, -700);
      ctx.fillStyle = 'rgba(10,0,30,0.2)'; for (let y = ay + 6; y < ay + ah; y += 14) ctx.fillRect(ax, y, aw, 5);
      if (sc.item) {   // the round on the screen: ring draining, silhouette, colour wipe reveal
        const it = ITEMS[sc.item], b = itemBox(it), s = Math.min(380 / (b.y1 - b.y0), 520 / (b.x1 - b.x0)), cx = 540, cy = 720;
        const rv = sc.reveal != null ? seg(L, sc.reveal, sc.reveal + 0.5) : 0;
        ctx.save(); ctx.translate(cx, cy + Math.sin(t * 2.4) * 8); ctx.scale(s, s); ctx.translate(-(b.x0 + b.x1) / 2, -(b.y0 + b.y1) / 2);
        drawItem(it, t, true, band.dark);
        if (rv > 0) { ctx.save(); ctx.beginPath(); ctx.arc((b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2, (Math.hypot(b.x1 - b.x0, b.y1 - b.y0) / 2 + 30) * EZ.o3(rv), 0, TAU); ctx.clip(); drawItem(it, t, false); ctx.restore(); }
        ctx.restore();
        if (sc.ring) { const k = clamp(1 - seg(L, sc.ring[0], sc.ring[1])), danger = k < 0.34; ctx.lineCap = 'round'; ctx.lineWidth = 30; ctx.strokeStyle = 'rgba(10,0,30,0.4)'; ctx.beginPath(); ctx.arc(cx, cy, 300, 0, TAU); ctx.stroke();
          ctx.strokeStyle = danger ? '#FF4A5E' : band.accent; ctx.beginPath(); ctx.arc(cx, cy, 300, -Math.PI / 2, -Math.PI / 2 + TAU * k); ctx.stroke(); }
      }
      ctx.restore();
      const n = 26; for (let i = 0; i < n; i++) { const p = i / (n - 1), on = Math.floor(t * 10 + i) % 3 === 0; const x = p < 0.5 ? ax - 16 : ax + aw + 16, y = ay + 380 + (p < 0.5 ? p * 2 : (p - 0.5) * 2) * (ah - 380);
        ctx.fillStyle = on ? '#FFF3B0' : '#7A5A30'; ctx.beginPath(); ctx.arc(x, y, 11, 0, TAU); ctx.fill(); if (on) lightSource(x, y, 4, '#FFE14D', 0.35); }
    },
    mid(t, T, S, L, cast) {
      _floor(1180, '#3A2A8C', '#0E0628', 0);
      ctx.save(); ctx.globalAlpha = 0.25; const gg = ctx.createLinearGradient(0, 1180, 0, 1700); gg.addColorStop(0, '#9457FF'); gg.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = gg; ctx.fillRect(170, 1180, 740, 520); ctx.restore();   // LED reflection
      _el(540, 1520, 700, 110, '#4A2A8C', 8); _el(540, 1505, 640, 90, '#5C3AA8', 0);   // stage disc
      for (let i = 0; i < 18; i++) { const x = -100 + i * 75, on = Math.floor(t * 8 + i) % 2; ctx.fillStyle = on ? '#FFE14D' : '#7A5A30'; ctx.beginPath(); ctx.arc(x, 1640 + Math.sin(i * 0.4) * 12, 9, 0, TAU); ctx.fill(); }
      for (const [x, d] of [[-260, 1], [1340, -1]]) { beam(x, 80, x + d * 520, 1500, 30, 230, '#FFF4CF', 0.22); lightSource(x, 80, 14, '#FFF4CF', 0.7); }
      cast();
      dust(t, -200, 500, 1500, 1100, 'rgba(210,200,255,0.6)', 30, 3);
      if (S.confetti != null && L >= S.confetti) { const r = rng(21), dt = L - S.confetti, cols = ['#FFE14D', '#FFFFFF', '#FF5FA2', '#5CE1FF', '#8DFF7A'];
        for (let i = 0; i < 90; i++) { const x = 60 + r() * 960, v = 260 + r() * 340, y = 150 + dt * v + Math.sin(dt * 4 + i) * 30 - 300 * Math.exp(-dt * 3) * r(); if (y > 1650) continue;
          ctx.save(); ctx.translate(x + Math.sin(dt * 3 + i) * 40, y); ctx.rotate(dt * 6 * (r() - 0.5) * 4); ctx.fillStyle = cols[i % 5]; ctx.fillRect(-12, -7, 24, 14); ctx.restore(); } }
    },
    near(t, T, S) { if (S.crowd !== false) _crowdRow(t, 2000, 9, -540, 260, 7, { amb: 0.5 }, 1.6); },
  },
};
