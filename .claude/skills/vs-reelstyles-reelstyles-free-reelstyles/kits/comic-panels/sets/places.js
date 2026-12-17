// =====================================================================
//  sets/places.js: the STORY PLACES. Six 9:16 sets in the pop-comic look, each built from 3+ depth layers that slide at their
//  own speed when the camera moves (parallax), each lit for a time of day. Load after sets/sets.js; engine/story.js drives them.
//    PLACES[name] = { g (ground y), back(o) far + mid layers, front(o) near layer drawn OVER the cast }
//    o: { tod: 'day' | 'dusk' | 'night', t, ...set options }.  Sets draw in screen units 1080 x 1920 and bleed SB px past every edge.
//    home   living room: window with the sky of the hour, frames, clock, shelf, sofa, table (o.table x), floor lamp; near: plant + chair back
//    street shop row: skyline, BAKERY + BOOKS awnings, lamp post, bus stop sign, curb + road; near: hydrant + bollard
//    park   hills, round trees, bench (o.bench x), pond, kite sky; near: bushes and flowers
//    school classroom: chalkboard with chalk drawings, clock, windows, desks in rows; near: a desk corner
//    night  street at night: stars, moon, skyline, a house with lit windows, a street lamp with a halftone light pool; near: picket fence
//    bus    inside a city bus: windows with the city scrolling past, seats, poles, straps that swing; near: a seat back
//  layer(f, fn): draw fn at depth f (0.2 far ... 1 the cast ... 1.25 near): a camera pan moves it f times as far on screen.
// =====================================================================
const SB = 460;   // set bleed: wide shots (zoom 0.85) + parallax never show an edge
const CAM = { cx: 540, cy: 960, z: 1 };   // engine/story.js writes the camera here every frame
function layer(f, fn) { kPush(); kTr((CAM.cx - 540) * (1 - f), (CAM.cy - 960) * (1 - f) * 0.6); fn(); kPop(); }
const SKY = { day: [['c', 0.45]], dusk: [['m', 0.55], ['y', 0.9]], night: L.night };
const WALL = { day: [['y', 0.35], ['m', 0.12]], dusk: [['y', 0.5], ['m', 0.3]], night: [['c', 0.55], ['m', 0.45], ['k', 0.2]] };
const WOOD = [['m', 0.5], ['y', 0.9], ['k', 0.35]], WOODD = [['m', 0.6], ['y', 1], ['k', 0.6]];
const full = (layers, ink = 0) => shape(rect(-SB, -SB, W + 2 * SB, H + 2 * SB), layers, ink);
function stars(y1, seed) {
  const s = new Path2D(), f = Math.floor(K.t * 3);
  for (let i = 0; i < 46; i++) {
    if (hash(i * 3.1 + seed + f * 0.7) < 0.2) continue;
    const x = -SB + hash(i * 1.9 + seed) * (W + 2 * SB), y = -SB + hash(i * 2.7 + seed) * (y1 + SB), r = 5 + hash(i * 5.3) * 6;
    s.moveTo(x, y - r * 2); s.lineTo(x + r * 0.5, y - r * 0.5); s.lineTo(x + r * 2, y); s.lineTo(x + r * 0.5, y + r * 0.5); s.lineTo(x, y + r * 2); s.lineTo(x - r * 0.5, y + r * 0.5); s.lineTo(x - r * 2, y); s.lineTo(x - r * 0.5, y - r * 0.5); s.closePath();
  }
  shape((q) => q.addPath(s), L.white, 0);
}
function cloud(x, y, r) { shape(blob([[x - r, y], [x - r * 0.6, y - r * 0.6], [x, y - r * 0.8], [x + r * 0.7, y - r * 0.5], [x + r, y], [x + r * 0.5, y + r * 0.4], [x - r * 0.5, y + r * 0.4]]), L.white, 8); }
function skyOf(tod, horizon, seed = 1) {
  full(SKY[tod] || SKY.day);
  if (tod === 'night') { stars(horizon - 200, seed); shape(ell(820, horizon - 1000, 100), L.yellow, 8); shape(ell(790, horizon - 1020, 22), L.skinSh, 0); shape(ell(820, horizon - 1000, 170), [['y', 0.25]], 0, { fill: false }); }
  else if (tod === 'dusk') { sunburst(540, horizon - 200, 2200, 36, [['m', 0.35]], K.t * 0.04, false); shape(ell(300, horizon - 260, 190 + 4 * Math.sin(K.t * 2)), [['y', 1], ['m', 0.35]], 9); }
  else { sunburst(860, horizon - 1050, 2200, 40, [['y', 0.25]], -K.t * 0.04, false); shape(ell(860, horizon - 1050, 110), L.yellow, 8); const dx = (K.t * 30) % 1600; for (const [x, y, r] of [[200, horizon - 900, 110], [900, horizon - 640, 90], [1500, horizon - 1150, 130]]) cloud(((x - dx + 2400) % 1600) - 300, y, r); }
}
// a halftone pool of light on the ground + a ring round the lamp head (the kit's glow)
function lampLight(x, y, g) {
  shape(ell(x, y, 120 + 5 * Math.sin(K.t * 7), 90), [['y', 0.4]], 0, { fill: false });
  shape(poly([[x - 40, y + 20], [x + 40, y + 20], [x + 260, g + 40], [x - 260, g + 40]]), [['y', 0.22]], 0, { fill: false });
  shape(ell(x, g + 30, 280, 60), [['y', 0.45]], 0, { fill: false });
}
function streetLamp(x, g, lit) {
  shape(rect(x - 13, g - 900, 26, 900), L.black, 5); shape(poly([[x - 13, g - 900], [x + 80, g - 950], [x + 88, g - 924], [x + 13, g - 880]]), L.black, 5);
  shape(poly([[x + 50, g - 930], [x + 130, g - 930], [x + 110, g - 890], [x + 70, g - 890]]), L.black, 5);
  if (lit) { shape(ell(x + 90, g - 885, 24, 14), L.yellow, 5); lampLight(x + 90, g - 880, g); }
}
const PLACES = {};
// ---------- 1. home: living room
PLACES.home = {
  g: 1580,
  back(o) {
    const g = this.g, tod = o.tod || 'day';
    layer(0.35, () => {   // far: wall, window to the sky, frames, clock
      grp(101); full(WALL[tod]);
      for (let x = -SB; x < W + SB; x += 90) shape(rect(x, -SB, 30, g + SB), [['m', 0.18]], 0, { fill: false });
      kPush(); kTr(560, g - 1150); shape(rect(-210, -230, 420, 460), L.black, 10);
      G.save(); kPush(); shape(rect(-195, -215, 390, 430), SKY[tod] || SKY.day, 0);
      if (tod === 'night') { shape(ell(90, -110, 56), L.yellow, 7); for (let i = 0; i < 6; i++) shape(ell(-160 + hash(i) * 320, -190 + hash(i + 7) * 260, 6), L.white, 0); }
      else if (tod === 'day') cloud(-60 + Math.sin(K.t * 0.3) * 30, -80, 80); else shape(ell(-60, 60, 120), [['y', 1], ['m', 0.3]], 7);
      kPop(); G.restore();
      shape(rect(-10, -215, 20, 430), L.white, 6); shape(rect(-195, -10, 390, 20), L.white, 6);
      shape(poly([[-230, -250], [230, -250], [250, -210], [-250, -210]]), L.red, 8); kPop();
      shape(rrect(70, g - 1260, 170, 210, 8), L.yellow, 9); shape(blob([[110, g - 1100], [150, g - 1190], [200, g - 1100]]), L.green, 5);   // a framed picture
      const cx = 940, cy = g - 1260; shape(ell(cx, cy, 82), L.white, 9);
      shape(limb(cx, cy, cx + Math.sin(K.t * 0.5) * 52, cy - Math.cos(K.t * 0.5) * 52, 6), L.black, 0); shape(limb(cx, cy, cx + Math.sin(K.t * 6) * 66, cy - Math.cos(K.t * 6) * 66, 3.5), L.red, 0);
    });
    layer(0.7, () => {   // mid: shelf with books, sofa, floor lamp
      grp(102);
      shape(rect(-SB, g - 40, W + 2 * SB, 40), WOODD, 8);
      shape(rect(-120, g - 760, 260, 30), WOOD, 7);
      for (let i = 0; i < 6; i++) shape(rect(-100 + i * 38, g - 760 - 90 - (i % 2) * 20, 32, 90 + (i % 2) * 20), [L.red, L.blue, L.yellow, L.green, L.purple, L.cyan][i], 5);
      shape(rrect(760, g - 330, 460, 230, 40), L.pink, 9); shape(rrect(730, g - 210, 520, 170, 30), [['m', 0.75]], 9);
      shape(rect(780, g - 44, 30, 44), WOODD, 5); shape(rect(1160, g - 44, 30, 44), WOODD, 5);
      const lx = 120; shape(rect(lx - 9, g - 640, 18, 600), L.black, 5); shape(ell(lx, g - 40, 60, 14), L.black, 5);
      shape(poly([[lx - 80, g - 640], [lx + 80, g - 640], [lx + 50, g - 760], [lx - 50, g - 760]]), L.yellow, 8);
      if (tod !== 'day') shape(ell(lx, g - 640, 220, 140), [['y', 0.35]], 0, { fill: false });
    });
    layer(1, () => {   // floor (at the cast's depth) + rug + the table
      grp(103); shape(rect(-SB, g, W + 2 * SB, H - g + SB), WOOD, 9);
      for (let y = g + 60; y < H + SB; y += 90) shape(poly([[-SB, y], [W + SB, y]], false), [], 4, { fill: false });
      shape(ell(540, g + 120, 430, 70), [['c', 0.5], ['m', 0.2]], 8);
      if (o.table != null) { const x = o.table; shape(rect(x - 200, g - 200, 400, 34), WOOD, 8); shape(rect(x - 180, g - 166, 26, 166), WOODD, 6); shape(rect(x + 154, g - 166, 26, 166), WOODD, 6); }
    });
  },
  front(o) { layer(1.3, () => { grp(104); const g = this.g; shape(rrect(-SB + 300, g + 60, 190, 160, 20), [['m', 0.6], ['y', 0.8]], 9); shape(blob([[-SB + 290, g + 70], [-SB + 330, g - 160], [-SB + 400, g - 60], [-SB + 470, g - 190], [-SB + 500, g + 70]]), L.green, 8); }); },
};
// ---------- 2. street: shops by day (or dusk)
PLACES.street = {
  g: 1560,
  back(o) {
    const g = this.g, tod = o.tod || 'day';
    layer(0.2, () => { grp(111); skyOf(tod, g - 300, 3); });
    layer(0.45, () => { grp(112); bigSkyline(g - 520, 7, tod === 'night' ? L.deep : [['c', 0.6], ['m', 0.35]], 200, 620, tod !== 'day', 2.0, 7); });
    layer(0.75, () => {   // mid: shop row with awnings and signs
      grp(113);
      const shops = [[-380, L.orange, 'BAKERY'], [190, L.pink, 'BOOKS'], [760, L.green, '']];
      for (const [x, col, name] of shops) {
        shape(rect(x, g - 760, 560, 760), col, 9);
        shape(rect(x + 60, g - 420, 300, 330), SKY.day, 8); shape(rect(x + 400, g - 360, 110, 360), WOODD, 8);
        const st = new Path2D(); for (let i = 0; i < 7; i++) st.rect(x + 20 + i * 76, g - 540, 38, 90);
        shape(poly([[x + 10, g - 560], [x + 550, g - 560], [x + 580, g - 450], [x - 20, g - 450]]), L.white, 8); shape((q) => q.addPath(st), L.red, 0);
        if (name) { shape(rect(x + 70, g - 720, 420, 120), L.yellow, 8); txt(fitText(name, 380, 84, 1, 4), x + 280, g - 658, { fill: RED, stroke: INK.k, sw: 8 }); }
        if (tod !== 'day') shape(rect(x + 60, g - 420, 300, 330), [['y', 0.6]], 0, { fill: false });
      }
    });
    layer(1, () => {   // the cast's ground: sidewalk + road + lamp
      grp(114); shape(rect(-SB, g - 30, W + 2 * SB, 80), [['k', 0.25], ['y', 0.3]], 8);
      for (let x = -SB; x < W + SB; x += 150) shape(poly([[x, g - 30], [x - 20, g + 50]], false), [], 4, { fill: false });
      shape(rect(-SB, g + 50, W + 2 * SB, H - g + SB), L.steelD, 8);
      for (let i = -3; i < 8; i++) shape(rect(i * 260 + 40, g + 210, 150, 26), L.yellow, 5);
      streetLamp(o.lampX ?? 960, g - 10, tod !== 'day');
    });
  },
  front(o) { layer(1.3, () => { grp(115); const g = this.g, x = o.hydrantX ?? -60; shape(rrect(x - 40, g - 40, 80, 150, 16), L.red, 8); shape(rect(x - 56, g + 10, 112, 26), L.red, 7); shape(ell(x, g - 40, 40, 16), L.red, 7); }); },
};
// ---------- 3. park
PLACES.park = {
  g: 1580,
  back(o) {
    const g = this.g, tod = o.tod || 'day';
    layer(0.15, () => { grp(121); skyOf(tod, g - 300, 5); });
    layer(0.4, () => { grp(122); shape(blob([[-SB, g - 260], [100, g - 520], [500, g - 380], [900, g - 560], [W + SB, g - 330], [W + SB, g + 200], [-SB, g + 200]]), [['c', 0.6], ['y', 0.8], ['k', 0.15]], 8);
      if (tod === 'dusk') shape(rect(-SB, g - 560, W + 2 * SB, 800), [['m', 0.2]], 0, { fill: false }); });
    layer(0.7, () => {   // mid: trees + pond + lamp
      grp(123);
      for (const [x, r, k] of [[-240, 200, 1], [880, 230, 2], [1280, 180, 3]]) {
        shape(rect(x - 28, g - 520, 56, 500), WOODD, 8);
        const sw = Math.sin(K.t * 1.3 + k) * 6, pts = []; for (let i = 0; i < 12; i++) { const a = i * TAU / 12, rr = r * (i % 2 ? 0.86 : 1.02); pts.push([x + Math.cos(a) * rr + sw, g - 640 + Math.sin(a) * rr * 0.9]); }
        shape(blob(pts), L.green, 9); shape(ell(x - r * 0.3 + sw, g - 700, r * 0.35, r * 0.25), [['y', 0.5]], 0, { fill: false });
      }
      shape(ell(380, g - 20, 300, 44), [['c', 1], ['m', 0.25]], 8); shape(poly([[220, g - 26], [300, g - 30]], false), L.white, 4, { fill: false });
      if (tod !== 'day') streetLamp(o.lampX ?? 700, g - 40, true);
    });
    layer(1, () => {
      grp(124); shape(rect(-SB, g, W + 2 * SB, H - g + SB), [['c', 0.85], ['y', 1], ['k', 0.1]], 9);
      const gr = new Path2D(); for (let i = 0; i < 40; i++) { const x = -SB + hash(i * 3.3) * (W + 2 * SB), y = g + 40 + hash(i * 1.7) * 300; gr.moveTo(x, y); gr.lineTo(x + 8, y - 26); gr.lineTo(x + 14, y); gr.closePath(); }
      shape((q) => q.addPath(gr), L.black, 0);
      if (o.bench != null) { const x = o.bench; shape(rect(x - 170, g - 150, 340, 26), WOOD, 7); shape(rect(x - 170, g - 102, 340, 30), WOOD, 7); shape(rect(x - 150, g - 72, 20, 72), L.black, 5); shape(rect(x + 130, g - 72, 20, 72), L.black, 5); }
    });
  },
  front(o) { layer(1.3, () => { grp(125); const g = this.g; for (const [x, r] of [[-SB + 380, 120], [W + SB - 380, 140]]) { shape(blob([[x - r, g + 160], [x - r * 0.8, g + 40], [x - r * 0.2, g - 30], [x + r * 0.5, g + 20], [x + r, g + 160]]), [['c', 1], ['y', 1], ['k', 0.35]], 8); for (let i = 0; i < 3; i++) shape(ell(x - r * 0.5 + i * r * 0.5, g + 40 + (i % 2) * 30, 16), [L.pink, L.yellow, L.white][i], 5); } }); },
};
// ---------- 4. school: classroom
PLACES.school = {
  g: 1580,
  back(o) {
    const g = this.g, tod = o.tod || 'day';
    layer(0.35, () => {
      grp(131); full([['c', 0.35], ['y', 0.45]]);
      shape(rect(-SB, g - 380, W + 2 * SB, 380), [['c', 0.5], ['y', 0.6], ['k', 0.15]], 8);
      shape(rect(60, g - 1240, 760, 460), WOODD, 10); shape(rect(84, g - 1216, 712, 412), [['c', 0.7], ['y', 0.9], ['k', 0.55]], 6);
      txt(fitText('A B C', 600, 120, 1, 10), 440, g - 1080, { fill: '#f4efe0' }); txt(fitText('1 + 1 = 2', 600, 96, 1, 6), 440, g - 920, { fill: '#f4efe0' });
      for (const x of [-260, 1040]) { shape(rect(x - 140, g - 1250, 280, 400), L.black, 9); shape(rect(x - 126, g - 1236, 252, 372), SKY[tod] || SKY.day, 0); shape(rect(x - 6, g - 1236, 12, 372), L.white, 5); }
      const cx = 960, cy = g - 1500; shape(ell(cx, cy, 70), L.white, 8); shape(limb(cx, cy, cx + Math.sin(K.t * 5) * 54, cy - Math.cos(K.t * 5) * 54, 3), L.red, 0);
    });
    layer(0.75, () => { grp(132); for (const x of [-120, 360, 840, 1320]) { shape(rect(x - 150, g - 260, 300, 30), WOOD, 7); shape(rect(x - 130, g - 230, 22, 200), L.steelD, 5); shape(rect(x + 108, g - 230, 22, 200), L.steelD, 5); shape(rect(x - 40, g - 360, 140, 100), [L.red, L.blue, L.yellow, L.green][(x / 480 + 4) % 4 | 0], 6); } });
    layer(1, () => { grp(133); shape(rect(-SB, g, W + 2 * SB, H - g + SB), [['y', 0.5], ['m', 0.25], ['k', 0.2]], 9); for (let x = -SB; x < W + SB; x += 140) shape(poly([[x, g], [x - 80, H + SB]], false), [], 4, { fill: false }); });
  },
  front(o) { layer(1.3, () => { grp(134); const g = this.g; shape(rect(W - 160, g + 110, 640, 40), WOOD, 8); shape(rect(W - 120, g + 150, 26, 300), L.steelD, 6); }); },
};
// ---------- 5. night: a street of houses at night (lit windows, a lamp, a light pool)
PLACES.night = {
  g: 1560,
  back(o) {
    const g = this.g;
    layer(0.15, () => { grp(141); skyOf('night', g - 300, 9); });
    layer(0.4, () => { grp(142); bigSkyline(g - 500, 13, L.deep, 200, 640, true, 2.0, 7); });
    layer(0.7, () => {   // a house with a porch light and lit windows
      grp(143); const x = o.houseX ?? 640;
      shape(rect(x - 420, g - 820, 840, 820), [['c', 0.8], ['m', 0.7], ['k', 0.35]], 9);
      shape(poly([[x - 480, g - 800], [x, g - 1120], [x + 480, g - 800]]), [['m', 0.9], ['c', 0.5], ['k', 0.4]], 9);
      for (const wx of [x - 300, x + 160]) { shape(rect(wx, g - 640, 160, 190), L.yellow, 8); shape(rect(wx + 74, g - 640, 12, 190), L.black, 0); shape(ell(wx + 80, g - 545, 160, 130), [['y', 0.25]], 0, { fill: false }); }
      shape(rect(x - 70, g - 340, 140, 340), WOODD, 8); shape(ell(x + 40, g - 170, 8), L.yellow, 3);
      shape(ell(x + 110, g - 400, 22), L.yellow, 6); shape(ell(x + 110, g - 400, 90), [['y', 0.35]], 0, { fill: false });
    });
    layer(1, () => { grp(144); shape(rect(-SB, g - 20, W + 2 * SB, 70), [['k', 0.45], ['c', 0.3]], 8); shape(rect(-SB, g + 50, W + 2 * SB, H - g + SB), L.deep, 8); streetLamp(o.lampX ?? 180, g - 10, true); });
  },
  front(o) { layer(1.3, () => { grp(145); const g = this.g; const p = new Path2D(); for (let x = -SB; x < W + SB; x += 70) { p.rect(x, g + 140, 40, 220); p.moveTo(x, g + 140); p.lineTo(x + 20, g + 110); p.lineTo(x + 40, g + 140); } shape((q) => q.addPath(p), L.white, 7); shape(rect(-SB, g + 200, W + 2 * SB, 26), L.white, 6); }); },
};
// ---------- 6. bus: inside a moving city bus
PLACES.bus = {
  g: 1600,
  back(o) {
    const g = this.g, tod = o.tod || 'day', run = K.t * 420;
    layer(0.3, () => {   // outside, scrolling past (the bus moves)
      grp(151); skyOf(tod, g - 500, 11);
      kPush(); kTr(-((run * 0.6) % 900), 0); bigSkyline(g - 600, 17, [['c', 0.6], ['m', 0.4]], 260, 700, tod !== 'day', 2.0, 7); kPop();
    });
    layer(0.6, () => {   // the bus body with window frames
      grp(152); const wall = [['y', 0.7], ['m', 0.15]];
      shape(rect(-SB, -SB, W + 2 * SB, g - 1200 + SB), wall, 9);
      shape(rect(-SB, g - 600, W + 2 * SB, 600), [['c', 0.4], ['k', 0.2]], 9);
      for (let x = -SB; x < W + SB; x += 420) shape(rect(x, g - 1210, 50, 620), wall, 8);
      shape(rect(-SB, g - 640, W + 2 * SB, 40), L.steel, 7);
      for (let i = 0; i < 5; i++) { const x = -200 + i * 360, sw = Math.sin(K.t * 3 + i) * 10; shape(rect(-SB, g - 1260, W + 2 * SB, 18), L.steelD, 5); shape(limb(x, g - 1250, x + sw, g - 1120, 4), L.black, 0); shape(ell(x + sw, g - 1100, 24), L.yellow, 6); }
    });
    layer(0.85, () => { grp(153); for (const x of [-300, 300, 900, 1500]) { shape(rrect(x - 160, g - 330, 320, 120, 20), L.blue, 8); shape(rrect(x - 170, g - 220, 340, 100, 20), L.navy, 8); } });
    layer(1, () => { grp(154); shape(rect(-SB, g, W + 2 * SB, H - g + SB), [['k', 0.6], ['c', 0.2]], 9); for (let x = -SB; x < W + SB; x += 40) shape(ell(x, g + 80, 5), L.grey, 0); shape(rect(820, g - 1300, 24, 1300), L.yellow, 6); });
  },
  front(o) { layer(1.3, () => { grp(155); const g = this.g; shape(rrect(-SB + 220, g + 80, 520, 300, 40), L.blue, 10); shape(rect(-SB + 260, g + 120, 440, 30), L.navy, 0); }); },
};
