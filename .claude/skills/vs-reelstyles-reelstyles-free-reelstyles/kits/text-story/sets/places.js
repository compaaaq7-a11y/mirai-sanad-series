// =====================================================================
//  sets/places.js: STORY PACK places (STORY.md) for people-size stories, in the kit's look: one key light with glow, pool
//  and rim, the grade per mood (LOOK.GRADES), dust in the light, grain and vignette from LOOK.post. Load after sets/scenes.js.
//  World: the floor/ground line is y = 0, a grown-up is about 700 px tall; x -1500..1500 is dressed.
//  Every place = { far (parallax 0.3), back (0.65), mid (1.0: floor and furniture behind the cast), front (1.0, in front),
//  near (1.45, blurred foreground), light: [x, y], spots: { name: x } } and takes o = { flip, lamp: 'on'|'off' }.
//    PLACES.living   home inside: window to the city, sofa (spots.sofa), floor lamp, shelf, frames, rug
//    PLACES.street   houses with lit windows, pavement, kerb, road, street lamp; day or night by the grade
//    PLACES.park     trees, pond with ripples, path, bench (spots.bench), lamp post
//    PLACES.school   class room: board with o.board text, desks (spots.desk), window, ceiling lights, clock
//    PLACES.porch    night exterior: a house front, front door (o.open 0-1), porch lamp, steps, fence, moon and stars
//    PLACES.bus      vehicle: seats (spots.seat), poles, windows with the city sliding past, light strip, sway
//    PLACES.kitchen  a home kitchen: tiles, pendant lamp, table + chair (spots.chair), cupboards, window at dawn
// =====================================================================
const PLACES = {};
const _r = (c, a = 1) => LOOK.rgb(c, a), _t = (col, g, k = 0.35) => LOOK.tone(col, g, k);
function _fill(c, col) { c.fillStyle = col; c.fill(); }
// a sky band with a skyline and lit windows (far layer), reused by windows and exteriors
function _sky(c, g, t, x0, x1, y0, y1, o = {}) {
  const sk = c.createLinearGradient(0, y0, 0, y1); sk.addColorStop(0, _r(g.out[0])); sk.addColorStop(1, _r(g.out[1])); c.fillStyle = sk; c.fillRect(x0, y0, x1 - x0, y1 - y0 + 800);
  if (o.stars) for (let i = 0; i < 60; i++) { c.fillStyle = `rgba(255,255,255,${0.3 + 0.5 * Math.abs(Math.sin(t * 1.1 + i))})`; c.fillRect(x0 + hash(i, 1, 3) * (x1 - x0), y0 + hash(i, 2, 3) * (y1 - y0) * 0.6, 4, 4); }
  if (o.moon) { LOOK.glow(c, ...LOOK.toScreen(PLACES._cam, o.moon[0], o.moon[1], 0.3), 300, g.light, 0.5); c.fillStyle = _r(LOOK.mixc(g.light, [255, 255, 255], 0.7)); c.beginPath(); c.arc(o.moon[0], o.moon[1], 60, 0, TAU); c.fill(); }
  if (o.clouds) for (let i = 0; i < 6; i++) { const x = x0 + ((hash(i, 4) * (x1 - x0) + t * 14) % (x1 - x0)), y = y0 + 120 + hash(i, 5) * (y1 - y0) * 0.35;
    c.fillStyle = _r(LOOK.mixc(g.out[1], [255, 255, 255], 0.5), 0.55); c.beginPath(); c.ellipse(x, y, 170, 46, 0, 0, TAU); c.ellipse(x + 90, y - 26, 110, 50, 0, 0, TAU); c.fill(); }
  if (o.skyline !== false) for (let i = 0; i < 26; i++) {
    const bw = 120 + 90 * hash(i, 3), bx = x0 + i * (x1 - x0) / 24, bh = (y1 - y0) * (0.25 + 0.4 * hash(i, 4)) * (i % 2 ? 0.75 : 1);
    c.fillStyle = _r(LOOK.mixc(g.out[1], g.shade, i % 2 ? 0.45 : 0.7)); c.fillRect(bx, y1 - bh, bw, bh + 900);
    for (let k = 0; k < 14; k++) for (let j = 0; j < 4; j++) if (hash(i * 40 + k, j, 11) < 0.4) { c.fillStyle = _r(g.light, 0.3 + 0.45 * (0.5 + 0.5 * Math.sin(t * 0.7 + i * 3 + k + j))); c.fillRect(bx + 12 + j * bw / 4.4, y1 - bh + 18 + k * 34, bw / 8, 16); }
  }
}
// a lamp head with a hot core (screen-space glow is added by the engine at place.light)
function _lampHead(c, g, x, y, w) { c.fillStyle = _r(_t('#2a2a38', g, 0.2)); c.beginPath(); c.moveTo(x - w, y); c.lineTo(x - w * 0.45, y - w * 0.9); c.lineTo(x + w * 0.45, y - w * 0.9); c.lineTo(x + w, y); c.closePath(); c.fill();
  c.fillStyle = _r(g.light); c.beginPath(); c.ellipse(x, y, w * 0.95, w * 0.16, 0, 0, TAU); c.fill(); }
function _floor(c, g, col, y0 = 0, kind = 'boards') {
  const fg = c.createLinearGradient(0, y0, 0, y0 + 900); fg.addColorStop(0, _r(_t(col, g, 0.25))); fg.addColorStop(1, _r(_t(col, g, 0.75))); c.fillStyle = fg; c.fillRect(-4000, y0, 8000, 2600);
  c.strokeStyle = _r(g.shade, 0.25); c.lineWidth = 4;
  if (kind === 'boards') for (let i = 1; i < 14; i++) { const y = y0 + i * i * 9; c.beginPath(); c.moveTo(-4000, y); c.lineTo(4000, y); c.stroke(); }
  if (kind === 'tiles') { for (let i = 1; i < 12; i++) { const y = y0 + i * i * 10; c.beginPath(); c.moveTo(-4000, y); c.lineTo(4000, y); c.stroke(); } for (let x = -3000; x <= 3000; x += 220) { c.beginPath(); c.moveTo(x, y0); c.lineTo(x * 1.9, y0 + 1500); c.stroke(); } }
}
function _wall(c, g, y1, kind = 'stripes', col) {
  const wg = c.createLinearGradient(0, -2400, 0, y1); wg.addColorStop(0, _r(col ? _t(col, g, 0.45) : g.wall[0])); wg.addColorStop(1, _r(col ? _t(col, g, 0.2) : g.wall[1])); c.fillStyle = wg; c.fillRect(-4000, -2600, 8000, y1 + 2600);
  if (kind === 'stripes') { c.fillStyle = _r(g.shade, 0.07); for (let x = -4000; x < 4000; x += 80) c.fillRect(x, -2600, 30, y1 + 2600); }
  if (kind === 'tiles') { c.strokeStyle = _r(g.shade, 0.16); c.lineWidth = 3; for (let y = y1 - 700; y < y1; y += 70) { c.beginPath(); c.moveTo(-4000, y); c.lineTo(4000, y); c.stroke(); } }
  c.fillStyle = _r(LOOK.mixc(g.wall[1], [250, 246, 236], 0.4)); c.fillRect(-4000, y1 - 36, 8000, 36);                                               // skirting
}
function _window(c, g, t, cam, P, x, y, w, h, kind = 'city') {
  const a = LOOK.toScreen(cam, x - w / 2, y, P), b = LOOK.toScreen(cam, x + w / 2, y + h, P), m = c.getTransform();
  c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.beginPath(); c.rect(a[0], a[1], b[0] - a[0], b[1] - a[1]); c.clip();
  LOOK.view(c, cam, 0.3); _sky(c, g, t, x - w * 2, x + w * 2, y - 300, y + h * 1.05, { stars: kind === 'night', moon: kind === 'night' ? [x + w * 0.25, y + 100] : null, clouds: kind !== 'night', skyline: kind !== 'trees' });
  if (kind === 'trees') for (let i = 0; i < 10; i++) { const tx = x - w + i * w * 0.25; c.fillStyle = _r(LOOK.mixc(g.out[1], g.shade, 0.55)); c.beginPath(); c.arc(tx + Math.sin(t * 0.6 + i) * 5, y + h * 0.7, 90, 0, TAU); c.fill(); }
  c.restore(); c.setTransform(m);
  const fr = _r(LOOK.mixc(g.wall[1], [250, 246, 236], 0.55)); c.fillStyle = fr;
  c.fillRect(x - w / 2 - 24, y - 24, w + 48, 24); c.fillRect(x - w / 2 - 24, y, 24, h); c.fillRect(x + w / 2, y, 24, h); c.fillRect(x - 10, y, 20, h); c.fillRect(x - w / 2 - 50, y + h, w + 100, 32);
}
function _frameArt(c, g, x, y, w, h, hue) { c.fillStyle = _r(_t('#2a2433', g, 0.2)); c.fillRect(x - w / 2 - 14, y - h / 2 - 14, w + 28, h + 28);
  const a = c.createLinearGradient(0, y - h / 2, 0, y + h / 2); a.addColorStop(0, _r(_t(hue, g, 0.2))); a.addColorStop(1, _r(_t('#FFC857', g, 0.3))); c.fillStyle = a; c.fillRect(x - w / 2, y - h / 2, w, h);
  c.fillStyle = _r(_t('#323C66', g, 0.3)); c.beginPath(); c.moveTo(x - w / 2, y + h / 2); c.lineTo(x - w / 6, y); c.lineTo(x + w / 8, y + h / 4); c.lineTo(x + w / 3, y - h / 8); c.lineTo(x + w / 2, y + h / 2); c.fill(); }
function _plant(c, g, x, y, s) { c.fillStyle = _r(_t('#c9784f', g, 0.3)); c.beginPath(); c.moveTo(x - 60 * s, y - 120 * s); c.lineTo(x + 60 * s, y - 120 * s); c.lineTo(x + 45 * s, y); c.lineTo(x - 45 * s, y); c.fill();
  c.fillStyle = _r(_t('#3f8a5a', g, 0.4)); for (let i = 0; i < 7; i++) { c.save(); c.translate(x, y - 120 * s); c.rotate(-1.2 + i * 0.4); c.beginPath(); c.ellipse(0, -110 * s, 30 * s, 110 * s, 0, 0, TAU); c.fill(); c.restore(); } }
function _tree(c, g, t, x, y, s, k = 0.5) { c.fillStyle = _r(_t('#4a3a2e', g, k)); c.fillRect(x - 22 * s, y - 420 * s, 44 * s, 420 * s);
  for (let i = 0; i < 5; i++) { c.fillStyle = _r(_t(i % 2 ? '#3f8a5a' : '#4f9a62', g, k)); c.beginPath(); c.arc(x + (hash(i, 7) - 0.5) * 220 * s + Math.sin(t * 0.8 + i) * 4 * s, y - 470 * s - hash(i, 8) * 220 * s, (130 + 60 * hash(i, 9)) * s, 0, TAU); c.fill(); } }
function _lampPost(c, g, x, y, h = 1250) { c.fillStyle = _r(_t('#22252e', g, 0.15)); c.fillRect(x - 14, y - h, 28, h); c.fillRect(x - 40, y - 30, 80, 30); c.beginPath(); c.roundRect(x - 14, y - h - 10, 150, 22, 10); c.fill(); _lampHead(c, g, x + 130, y - h + 40, 54); }
function _bench(c, g, x, y) { const w = _r(_t('#9a6a42', g, 0.3)); c.fillStyle = _r(_t('#2a2a30', g, 0.2)); c.fillRect(x - 220, y - 130, 22, 130); c.fillRect(x + 198, y - 130, 22, 130);
  c.fillStyle = w; c.beginPath(); c.roundRect(x - 260, y - 160, 520, 34, 10); c.fill(); for (let i = 0; i < 3; i++) { c.beginPath(); c.roundRect(x - 260, y - 330 + i * 52, 520, 34, 10); c.fill(); } c.fillStyle = _r(_t('#2a2a30', g, 0.2)); c.fillRect(x - 230, y - 340, 18, 200); c.fillRect(x + 212, y - 340, 18, 200); }
function _house(c, g, t, x, y, w, h, col, door = true) {
  c.fillStyle = _r(_t(col, g, 0.4)); c.fillRect(x - w / 2, y - h, w, h);
  c.fillStyle = _r(_t('#5a3a3a', g, 0.5)); c.beginPath(); c.moveTo(x - w / 2 - 40, y - h); c.lineTo(x, y - h - w * 0.35); c.lineTo(x + w / 2 + 40, y - h); c.fill();
  for (let r = 0; r < 2; r++) for (let k = 0; k < 2; k++) { const wx = x - w / 4 + k * w / 2, wy = y - h + 90 + r * (h * 0.42), lit = hash(x | 0, r, k) < 0.7;
    c.fillStyle = lit ? _r(g.light, 0.55 + 0.25 * Math.sin(t + k + r)) : _r(g.shade, 0.6); c.fillRect(wx - 55, wy, 110, 130); c.fillStyle = _r(_t('#f0e8dc', g, 0.4)); c.fillRect(wx - 62, wy + 130, 124, 14); }
  if (door) { c.fillStyle = _r(_t('#6a3a2e', g, 0.4)); c.fillRect(x - 50, y - 220, 100, 220); }
}
function _seat(c, g, x, y, col = '#3f5a9a', back = 330) { c.fillStyle = _r(_t(col, g, 0.3)); c.beginPath(); c.roundRect(x - 120, y - 190, 240, 60, 18); c.fill(); c.beginPath(); c.roundRect(x - 150, y - 190 - back, 50, back + 60, 18); c.fill();   // seat top y -190
  c.fillStyle = _r(_t('#2a2a30', g, 0.2)); c.fillRect(x - 10, y - 130, 20, 130); }
const _M = (o) => (o.flip ? -1 : 1);

PLACES.living = (o = {}) => { const m = _M(o), X = (v) => v * m; return {
  name: 'living', light: [X(-620), -880], spots: { sofa: X(250), lamp: X(-620), door: X(-900) },
  far: () => {}, back: (c, g, t, cam) => { _wall(c, g, 0, 'stripes'); _window(c, g, t, cam, 0.65, X(260), -1500, 760, 700, o.view || 'city');
    _frameArt(c, g, X(-420), -1180, 260, 200, '#7BE0C3'); _frameArt(c, g, X(-760), -1300, 180, 240, '#FF7A59');
    c.fillStyle = _r(_t('#6a4a3a', g, 0.35)); c.fillRect(X(-1100) - 200, -620, 400, 26); for (let i = 0; i < 6; i++) { c.fillStyle = _r(_t(['#3f6db0', '#d9a441', '#8a3f5a'][i % 3], g, 0.4)); c.fillRect(X(-1100) - 180 + i * 56, -760 + (i % 2) * 20, 44, 140 - (i % 2) * 20); } },
  mid: (c, g, t) => { _floor(c, g, '#7a5a4a', 0); c.fillStyle = _r(_t('#c0566a', g, 0.45)); c.beginPath(); c.ellipse(X(100), 60, 760, 70, 0, 0, TAU); c.fill();
    const sx = X(250); c.fillStyle = _r(_t('#4f6aa0', g, 0.3)); c.beginPath(); c.roundRect(sx - 380, -470, 760, 320, 50); c.fill(); c.beginPath(); c.roundRect(sx - 440, -200, 880, 120, 36); c.fill();   // seat top y -200
    c.beginPath(); c.roundRect(sx - 470, -300, 90, 220, 36); c.roundRect(sx + 380, -300, 90, 220, 36); c.fill();
    c.fillStyle = _r(_t('#5f7ab0', g, 0.22)); c.beginPath(); c.roundRect(sx - 360, -440, 340, 230, 40); c.roundRect(sx + 20, -440, 340, 230, 40); c.fill();
    c.fillStyle = _r(_t('#2a2433', g, 0.2)); c.fillRect(sx - 400, -90, 30, 90); c.fillRect(sx + 370, -90, 30, 90);
    const lx = X(-620); c.fillStyle = _r(_t('#2a2a38', g, 0.2)); c.fillRect(lx - 10, -880, 20, 880); c.fillRect(lx - 80, -16, 160, 16); _lampHead(c, g, lx, -870, 110); _plant(c, g, X(-1000), 0, 1.4); },
  front: () => {}, near: (c, g) => { c.fillStyle = _r(_t('#2f6a46', g, 0.55)); for (let i = 0; i < 7; i++) { c.save(); c.translate(X(-760), 520); c.rotate(-1.1 * m + i * 0.22 * m); c.beginPath(); c.ellipse(0, -300, 80, 300, 0, 0, TAU); c.fill(); c.restore(); } } }; };

PLACES.street = (o = {}) => { const m = _M(o), X = (v) => v * m; return {
  name: 'street', light: [X(-430), -1220], spots: { lamp: X(-560), door: X(380) }, outdoor: true,
  far: (c, g, t) => _sky(c, g, t, -3000, 3000, -2600, -700, { stars: o.night, moon: o.night ? [X(700), -2000] : null, clouds: !o.night }),
  back: (c, g, t) => { const cols = ['#c97a5a', '#7a8ac0', '#d9b46a', '#8aa07a', '#b0677a', '#6a8aa0'];
    for (let i = -4; i <= 4; i++) _house(c, g, t, i * 560, -40, 500, 760 + (i & 1) * 160, cols[(i + 8) % 6], true);
    c.fillStyle = _r(_t('#8a8a90', g, 0.4)); c.fillRect(-4000, -40, 8000, 60); },
  mid: (c, g, t) => { _floor(c, g, '#9a9aa2', 0, 'tiles'); c.fillStyle = _r(_t('#4a4a52', g, 0.4)); c.fillRect(-4000, 260, 8000, 2000); c.fillStyle = _r(_t('#d8d4c8', g, 0.3)); c.fillRect(-4000, 250, 8000, 22);
    for (let x = -3600; x < 3600; x += 420) { c.fillStyle = _r(_t('#e8e0c0', g, 0.3)); c.fillRect(x + ((t * 0) % 420), 420, 200, 18); }
    _lampPost(c, g, X(-560), 0); _plant(c, g, X(820), 0, 1.0); },
  front: () => {}, near: (c, g) => { c.fillStyle = _r(_t('#2f5a3a', g, 0.55)); c.beginPath(); c.ellipse(X(820), 480, 420, 260, 0, 0, TAU); c.fill(); } }; };

PLACES.park = (o = {}) => { const m = _M(o), X = (v) => v * m; return {
  name: 'park', light: o.night ? [X(-480), -1220] : [X(700), -2100], spots: { bench: X(200), pond: X(-500) }, outdoor: true,
  far: (c, g, t) => { _sky(c, g, t, -3000, 3000, -2600, -500, { clouds: !o.night, stars: o.night, skyline: true }); for (let i = -6; i <= 6; i++) _tree(c, g, t, i * 300, -480, 0.9, 0.65); },
  back: (c, g, t) => { c.fillStyle = _r(_t('#5a9a5a', g, 0.4)); c.fillRect(-4000, -300, 8000, 400); for (let i = -4; i <= 4; i++) _tree(c, g, t, i * 600 + 120, -80, 1.35, 0.45);
    c.fillStyle = _r(_t('#5a8ac0', g, 0.3)); c.beginPath(); c.ellipse(X(-500), -110, 520, 70, 0, 0, TAU); c.fill();
    for (let i = 0; i < 3; i++) { const r = ((t * 0.5 + i / 3) % 1); c.strokeStyle = _r([255, 255, 255], 0.5 * (1 - r)); c.lineWidth = 4; c.beginPath(); c.ellipse(X(-500), -110, 80 + r * 380, 10 + r * 50, 0, 0, TAU); c.stroke(); } },
  mid: (c, g, t) => { _floor(c, g, '#6aa05a', 0, 'none'); c.fillStyle = _r(_t('#d9c49a', g, 0.35)); c.beginPath(); c.moveTo(-4000, 30); c.lineTo(4000, 30); c.lineTo(4000, 260); c.lineTo(-4000, 300); c.fill();
    for (let i = 0; i < 60; i++) { c.fillStyle = _r(_t('#3f7a3f', g, 0.4)); const x = -2400 + hash(i, 3) * 4800, y = 320 + hash(i, 4) * 500; c.beginPath(); c.moveTo(x, y); c.lineTo(x + 10, y - 40); c.lineTo(x + 20, y); c.fill(); }
    _bench(c, g, X(200), 0); _lampPost(c, g, X(-480), 0); },
  front: () => {}, near: (c, g) => { c.fillStyle = _r(_t('#2f6a3a', g, 0.5)); for (let i = 0; i < 6; i++) { c.save(); c.translate(X(900), 600); c.rotate(m * (0.9 - i * 0.24)); c.beginPath(); c.ellipse(0, -300, 80, 300, 0, 0, TAU); c.fill(); c.restore(); } } }; };

PLACES.school = (o = {}) => { const m = _M(o), X = (v) => v * m; return {
  name: 'school', light: [X(300), -1500], spots: { desk: X(-300), board: X(200) },
  far: () => {}, back: (c, g, t, cam) => { _wall(c, g, 0, 'plain', '#a8b8a0'); _window(c, g, t, cam, 0.65, X(-1000), -1300, 420, 560, 'trees'); _window(c, g, t, cam, 0.65, X(1000), -1300, 420, 560, 'trees');
    const bx = X(60); c.fillStyle = _r(_t('#6a4a32', g, 0.3)); c.fillRect(bx - 420, -1000, 840, 560); c.fillStyle = _r(_t('#2f4a3a', g, 0.35)); c.fillRect(bx - 395, -975, 790, 510);   // the board sits under the caption band; its words in the lower half so subtitles never land on them (12-11)
    c.fillStyle = 'rgba(240,240,230,0.92)'; c.font = '900 92px "Inter"'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(o.board || 'PHONE CLASS', bx, -700);
    c.font = '800 64px "Inter"'; c.fillText(o.board2 || 'send a text :)', bx, -590); c.strokeStyle = 'rgba(240,240,230,0.7)'; c.lineWidth = 8; c.beginPath(); c.moveTo(bx - 260, -530); c.lineTo(bx + 260, -530); c.stroke();
    for (let i = 0; i < 5; i++) { c.fillStyle = _r(_t(['#FF7A59', '#FFC857', '#7BE0C3', '#3f6db0', '#c0566a'][i], g, 0.3)); c.fillRect(X(-1000) - 160 + i * 70, -1560 + (i % 2) * 14, 56, 150 - (i % 2) * 14); }
    c.fillStyle = _r(_t('#6a4a32', g, 0.3)); c.fillRect(X(-1000) - 200, -1410, 400, 22);
    c.fillStyle = _r(_t('#f0f0f0', g, 0.2)); c.beginPath(); c.arc(X(900), -1300, 90, 0, TAU); c.fill(); c.strokeStyle = CAST.INK; c.lineWidth = 8; c.stroke();
    c.beginPath(); c.moveTo(X(900), -1300); c.lineTo(X(900) + 50 * Math.sin(t * 0.3), -1300 - 50 * Math.cos(t * 0.3)); c.moveTo(X(900), -1300); c.lineTo(X(900), -1370); c.stroke();
    for (let i = -2; i <= 2; i++) { c.fillStyle = _r(_t('#c9a878', g, 0.35)); c.fillRect(i * 520 - 200, -330, 400, 30); c.fillStyle = _r(_t('#3a3a44', g, 0.3)); c.fillRect(i * 520 - 180, -300, 16, 300); c.fillRect(i * 520 + 164, -300, 16, 300); } },
  mid: (c, g, t) => { _floor(c, g, '#b0a890', 0, 'tiles'); const dx = X(-300);
    c.fillStyle = _r(_t('#c9a878', g, 0.25)); c.beginPath(); c.roundRect(dx - 330, -420, 660, 46, 10); c.fill(); c.fillStyle = _r(_t('#3a3a44', g, 0.2)); c.fillRect(dx - 300, -380, 24, 380); c.fillRect(dx + 276, -380, 24, 380);
    c.fillStyle = _r(_t('#FF7A59', g, 0.3)); c.fillRect(dx - 220, -470, 140, 50); c.fillStyle = _r(_t('#3f6db0', g, 0.3)); c.fillRect(dx - 70, -462, 120, 42); },
  front: () => {}, near: (c, g) => { c.fillStyle = _r(_t('#c9a878', g, 0.5)); c.beginPath(); c.roundRect(X(-1200), 300, 900, 60, 14); c.fill(); c.fillRect(X(-1100), 360, 30, 600); } }; };

PLACES.porch = (o = {}) => { const m = _M(o), X = (v) => v * m; return {
  name: 'porch', light: [X(-320), -900], spots: { door: X(-60), steps: X(-60) }, outdoor: true,
  far: (c, g, t) => _sky(c, g, t, -3000, 3000, -2600, -500, { stars: true, moon: [X(800), -2050], skyline: false }),
  back: (c, g, t) => { for (let i = -6; i <= 6; i++) _tree(c, g, t, i * 340 + 100, -200, 1.1, 0.8);
    c.fillStyle = _r(_t('#8a6a5a', g, 0.4)); c.fillRect(X(-60) - 760, -1450, 1520, 1450); c.strokeStyle = _r(g.shade, 0.2); c.lineWidth = 5; for (let y = -1400; y < 0; y += 60) { c.beginPath(); c.moveTo(X(-60) - 760, y); c.lineTo(X(-60) + 760, y); c.stroke(); }
    c.fillStyle = _r(_t('#4a2a2a', g, 0.5)); c.beginPath(); c.moveTo(X(-60) - 860, -1450); c.lineTo(X(-60), -1900); c.lineTo(X(-60) + 860, -1450); c.fill();
    const wl = X(-60) + 470 * m; c.fillStyle = o.dark ? _r(g.shade, 0.8) : _r(g.light, 0.8); c.fillRect(wl - 140, -1100, 280, 300); c.fillStyle = _r(_t('#f0e8dc', g, 0.3)); c.fillRect(wl - 150, -800, 300, 20);
    const dx = X(-60), op = o.open || 0; c.fillStyle = _r(g.light, 0.9); c.fillRect(dx - 130, -620, 260, 620); c.fillStyle = _r(_t('#5a2f2a', g, 0.35)); c.fillRect(dx - 130, -620, 260 * (1 - op), 620);
    c.fillStyle = _r(_t('#d9b44a', g, 0.1)); c.beginPath(); c.arc(dx - 130 + 260 * (1 - op) - 30, -300, 12, 0, TAU); c.fill(); _lampHead(c, g, X(-320), -880, 50); c.fillStyle = _r(_t('#2a2a30', g, 0.2)); c.fillRect(X(-320) - 6, -980, 12, 60); },
  mid: (c, g, t) => { _floor(c, g, '#6a6a5a', 0, 'none'); c.fillStyle = _r(_t('#8a7a6a', g, 0.4)); c.fillRect(X(-60) - 400, -30, 800, 50); c.fillStyle = _r(_t('#9a8a7a', g, 0.35)); c.fillRect(X(-60) - 460, 20, 920, 60);
    c.fillStyle = _r(_t('#e8e0d0', g, 0.45)); for (let x = -2200; x < 2200; x += 90) if (Math.abs(x - X(-60)) > 520) { c.fillRect(x, -260, 30, 300); } c.fillRect(-2200, -200, 4400, 20); c.fillRect(-2200, -80, 4400, 20); },
  front: () => {}, near: (c, g) => { c.fillStyle = _r(_t('#1f3a2a', g, 0.5)); c.beginPath(); c.ellipse(X(900), 520, 460, 320, 0, 0, TAU); c.fill(); } }; };

PLACES.bus = (o = {}) => { const m = _M(o), X = (v) => v * m; return {
  name: 'bus', light: [X(0), -1460], spots: { seat: X(-200), pole: X(300) }, sway: true,
  far: (c, g, t) => { c.save(); c.translate(-((t * 900) % 3000), 0); _sky(c, g, t, -3000, 6000, -2200, -650, { skyline: true, clouds: false }); for (let i = 0; i < 30; i++) _tree(c, g, t, -3000 + i * 320, -600, 0.6, 0.7); c.restore(); },
  back: (c, g, t, cam) => { c.fillStyle = _r(_t('#d8d8d0', g, 0.4)); c.beginPath(); c.rect(-4000, -2600, 8000, 2660);
    for (let i = -4; i <= 4; i++) c.roundRect(i * 560 - 230, -1320, 460, 560, 40); c.fill('evenodd');                  // the bus wall with window holes onto the far layer
    for (let i = -4; i <= 4; i++) { const wx = i * 560; c.strokeStyle = _r(_t('#3a3a44', g, 0.3)); c.lineWidth = 22; c.beginPath(); c.roundRect(wx - 230, -1320, 460, 560, 40); c.stroke(); }
    c.fillStyle = _r(_t('#FFC857', g, 0.25)); c.fillRect(-4000, -680, 8000, 30); c.fillStyle = _r(g.light, 0.9); c.fillRect(-4000, -1560, 8000, 34);
    c.fillStyle = _r(_t('#2a2a30', g, 0.2)); c.fillRect(-4000, -1450, 8000, 14); for (let i = -6; i <= 6; i++) { const sw = Math.sin(t * 2.2 + i) * 0.12; c.save(); c.translate(i * 300, -1440); c.rotate(sw); c.fillRect(-4, 0, 8, 110); c.beginPath(); c.arc(0, 130, 24, 0, TAU); c.lineWidth = 9; c.strokeStyle = _r(_t('#2a2a30', g, 0.2)); c.stroke(); c.restore(); } },
  mid: (c, g, t) => { _floor(c, g, '#5a5a62', 0, 'none'); c.fillStyle = _r(_t('#FFC857', g, 0.2)); c.fillRect(-4000, 120, 8000, 14);
    for (let i = -5; i <= 5; i++) _seat(c, g, i * 520 + X(-200) % 520, 0, '#3f5a9a', 300);
    c.fillStyle = _r(_t('#d9b44a', g, 0.15)); c.fillRect(X(300) - 12, -1560, 24, 1560); },
  front: () => {}, near: (c, g) => { c.fillStyle = _r(_t('#3f5a9a', g, 0.5)); c.beginPath(); c.roundRect(X(-1150), -200, 260, 900, 50); c.fill(); } }; };

PLACES.kitchen = (o = {}) => { const m = _M(o), X = (v) => v * m; return {
  name: 'kitchen', light: [X(-200), -1050], spots: { chair: X(-260), table: X(60) },
  far: () => {}, back: (c, g, t, cam) => { _wall(c, g, 0, 'tiles'); _window(c, g, t, cam, 0.65, X(600), -1450, 620, 560, o.view || 'dawn');
    c.fillStyle = _r(_t('#d8c8a8', g, 0.35)); c.fillRect(X(-700) - 520, -1600, 1040, 420); c.strokeStyle = _r(g.shade, 0.35); c.lineWidth = 6; for (let i = 0; i < 4; i++) c.strokeRect(X(-700) - 520 + i * 260, -1600, 260, 420);
    c.fillStyle = _r(_t('#c8b898', g, 0.35)); c.fillRect(-4000, -480, 8000, 480); c.fillStyle = _r(_t('#e8e0d0', g, 0.25)); c.fillRect(-4000, -500, 8000, 40);
    c.fillStyle = _r(_t('#d8d4cc', g, 0.3)); c.beginPath(); c.roundRect(X(-1000), -640, 150, 140, 30); c.fill(); c.fillStyle = _r(_t('#e05d4a', g, 0.3)); c.beginPath(); c.roundRect(X(-760), -600, 90, 100, 14); c.fill();
    c.fillStyle = _r(_t('#2e3a3a', g, 0.2)); c.fillRect(X(-200) - 4, -1800, 8, 700); _lampHead(c, g, X(-200), -1050, 110); },
  mid: (c, g, t) => { _floor(c, g, '#a08a70', 0, 'tiles'); const tx = X(60); c.fillStyle = _r(_t('#9a6a42', g, 0.25)); c.beginPath(); c.roundRect(tx - 380, -330, 760, 40, 10); c.fill();
    c.fillStyle = _r(_t('#5a3a2a', g, 0.3)); c.fillRect(tx - 340, -290, 26, 290); c.fillRect(tx + 314, -290, 26, 290);
    c.fillStyle = _r(_t('#f0e8dc', g, 0.25)); c.beginPath(); c.ellipse(tx + 120, -340, 90, 18, 0, 0, TAU); c.fill(); c.fillStyle = _r(_t('#3f7fb0', g, 0.25)); c.beginPath(); c.roundRect(tx - 200, -430, 80, 96, 12); c.fill();
    _seat(c, g, X(-260), 0, '#9a6a42', 260); },
  front: () => {}, near: (c, g) => { c.fillStyle = _r(_t('#2f5a3a', g, 0.45)); c.beginPath(); c.roundRect(X(-1150), 100, 200, 800, 60); c.roundRect(X(-1100), -100, 80, 240, 20); c.fill(); } }; };
