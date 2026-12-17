// =====================================================================
//  sets/places.js: the STORY PLACES of the whiteboard kit (load after sets/sets.js). Each one is a whole place drawn in marker
//  before frame 0 (no pen), sized for the story cast (characters/actors.js at s 0.72) and for a 9:16 camera that sees about
//  700-1100 board px wide: dense within cx ± 700, painted up to 2600 px above the floor so a tilt or a wide never finds empty board.
//  Every place has THREE+ depth layers: 'far' (sky / back wall / skyline, parallax 0.55), 'mid' (floor + furniture, the actors'
//  layer), 'near' (a soft foreground piece in front of the actors that bleeds off the bottom, parallax 1.45), and ONE light.
//
//    PLACES[name](cx, floor, { time })   name: home · street · park · school · night · shop · bus
//    time: 'morning' (gold, low sun) · 'day' · 'dusk' (warm, lamps lit) · 'night' (moon, lamps; night is always night)
//    TIME_MOOD[time] = the grade engine/story.js uses for that time (a shot's own mood wins: 'cold' for a sad beat).
//  Put the actors within cx ± 450, feet on the floor line. Props are generic; story objects are yours (draw them in the shot).
// =====================================================================
const TIME_MOOD = { morning: 'gold', day: 'day', dusk: 'warm', evening: 'warm', night: 'night' };
const PU = 1.3;   // prop size that matches the story cast (prop() sizes are for Max at s 0.55)
const _o = (o, layer, extra) => ({ ...o, layer, ...extra });
function _sky(cx, F, o, top = 2800) {
  const C = _sc(o); _F(rectW(cx - 2200, F - top, 4400, top + 40), C[4], o, { layer: 'far', grad: C[5] });
  if (o.mood === 'night') { const R = mulberry32(cx | 0); for (let i = 0; i < 46; i++) { const x = cx - 1500 + R() * 3000, y = F - top + 80 + R() * (top - 900), r = 6 + R() * 8; _D([[x - r, y, x + r, y], [x, y - r, x, y + r]], o, { layer: 'far', w: 4, col: '#f4f1d8' }); } }
  else for (const [dx, dy, s] of [[-520, 1700, 1], [380, 2050, 0.8], [900, 1500, 0.7], [-1100, 2200, 0.9]]) {   // clouds
    const x = cx + dx, y = F - dy, p = curve([x - 200 * s, y, x - 170 * s, y - 70 * s, x - 70 * s, y - 110 * s, x + 30 * s, y - 90 * s, x + 120 * s, y - 130 * s, x + 210 * s, y - 60 * s, x + 220 * s, y, x - 200 * s, y], 6)[0];
    _F(p, '#fbfaf5', o, { layer: 'far', a: 0.85 }); _D([p], o, { layer: 'far', w: 8, col: '#9fb2c8' });
  }
}
function _celestial(x, y, o) {   // the sun or the moon (far layer); returns the light kind
  const night = o.mood === 'night';
  _F(ellW(x, y, 110), night ? '#eef3ff' : o.mood === 'gold' || o.mood === 'warm' ? '#ffc35a' : '#ffd96a', o, { layer: 'far' }); _D(circle(x, y, 110), o, { layer: 'far', w: 10 });
  if (night) { _F(ellW(x + 40, y - 20, 86), _sc(o)[4], o, { layer: 'far', a: 0.95 }); }
  else for (let i = 0; i < 8; i++) { const a = i * TAU / 8 + 0.2; _D([[x + Math.cos(a) * 140, y + Math.sin(a) * 140, x + Math.cos(a) * 190, y + Math.sin(a) * 190]], o, { layer: 'far', w: 9, col: '#e0a020' }); }
  return night ? 'moon' : 'sun';
}
function armchair(x, F, u, o) {   // a soft armchair (mid), seat top at F - 150u
  const C = _sc(o), col = o.chair || '#5b6e8a';
  _F([x - 150 * u, F - 420 * u, x + 150 * u, F - 420 * u, x + 160 * u, F - 120 * u, x - 160 * u, F - 120 * u], col, o, {});
  _F(rectW(x - 200 * u, F - 230 * u, 400 * u, 110 * u), col, o, {}); _F(rectW(x - 150 * u, F - 190 * u, 300 * u, 60 * u), '#7b8eaa', o, {});
  _D([[x - 150 * u, F - 230 * u, x - 150 * u, F - 420 * u, x + 150 * u, F - 420 * u, x + 150 * u, F - 230 * u], ...box(x - 200 * u, F - 240 * u, 70 * u, 140 * u, 20), ...box(x + 130 * u, F - 240 * u, 70 * u, 140 * u, 20),
    [x - 150 * u, F - 150 * u, x + 150 * u, F - 150 * u], [x - 170 * u, F - 100 * u, x - 175 * u, F], [x + 170 * u, F - 100 * u, x + 175 * u, F], [x - 200 * u, F - 100 * u, x + 200 * u, F - 100 * u]], o, { w: 10 });
  _D([[x - 175 * u, F - 2, x - 150 * u, F - 2]], o, { w: 14, col: C[8] });
}
function bench2(x, F, u, o, layer) {   // a park / porch bench, seat top at F - 140u (the cast sits on it with seat: 140)
  const C = _sc(o), L = { layer };
  _F(rectW(x - 230 * u, F - 150 * u, 460 * u, 26 * u), C[8], o, L); _F(rectW(x - 230 * u, F - 300 * u, 460 * u, 34 * u), C[8], o, L); _F(rectW(x - 230 * u, F - 240 * u, 460 * u, 30 * u), C[8], o, L);
  _D([[x - 230 * u, F - 140 * u, x + 230 * u, F - 140 * u], [x - 190 * u, F - 124 * u, x - 190 * u, F], [x + 190 * u, F - 124 * u, x + 190 * u, F], [x - 200 * u, F - 140 * u, x - 205 * u, F - 300 * u], [x + 200 * u, F - 140 * u, x + 205 * u, F - 300 * u],
    ...box(x - 230 * u, F - 300 * u, 460 * u, 34 * u, 6), ...box(x - 230 * u, F - 240 * u, 460 * u, 30 * u, 6)], o, { layer, w: 10 });
}
function counter(x, F, w, h, o) {   // a shop counter / desk front (mid)
  const C = _sc(o); _F(rectW(x - w / 2, F - h, w, h), C[8], o, {}); _F(rectW(x - w / 2 - 20, F - h - 30, w + 40, 34), '#d8c3a0', o, {});
  _D([...box(x - w / 2, F - h, w, h, 6), ...box(x - w / 2 - 20, F - h - 30, w + 40, 34, 6), [x - w / 2 + 30, F - h + 60, x + w / 2 - 30, F - h + 60]], o, { w: 10 });
}
function _bush(x, y, s, o, layer) { const C = _sc(o); for (const [dx, dy, r] of [[-120, -40, 120], [0, -90, 140], [130, -30, 120], [-40, 20, 120], [90, 40, 110]]) _F(ellW(x + dx * s, y + dy * s, r * s, r * 0.85 * s), C[9], o, { layer }); _D(curve([x - 240 * s, y + 60 * s, x - 230 * s, y - 100 * s, x - 80 * s, y - 220 * s, x + 80 * s, y - 210 * s, x + 240 * s, y - 80 * s, x + 230 * s, y + 70 * s], 6), o, { layer, w: 10 }); }
const PLACES = {
  home(cx, F, o = {}) {   // a living room: wallpaper, window + curtains, shelf, pictures, clock, ceiling lamp, armchair, table, rug; near: a plant
    const C = _sc(o), lamp = o.mood !== 'day' && o.mood !== 'gold'; anchor(cx, F - 300);
    _F(rectW(cx - 1900, F - 2700, 3800, 2760), C[0], o, { layer: 'far', grad: C[1] });
    for (let x = cx - 1800; x < cx + 1800; x += 130) _D([[x, F - 2600, x, F - 270]], o, { layer: 'far', w: 5, col: C[1] });   // wallpaper stripes
    _F(rectW(cx - 1900, F - 270, 3800, 330), C[1], o, { layer: 'far' }); _D([[cx - 1900, F - 270, cx + 1900, F - 270], [cx - 1900, F - 240, cx + 1900, F - 240]], o, { layer: 'far', w: 8 });
    prop('window', cx + 380, F - 620, 1.25, _o(o, 'far'));
    prop('curtain', cx + 150, F - 450, 0.62, _o(o, 'far', { col: '#a34a3a' })); prop('curtain', cx + 610, F - 450, 0.62, _o(o, 'far', { col: '#a34a3a' }));
    prop('shelf', cx - 380, F - 720, 1.2, _o(o, 'far')); prop('picture', cx - 380, F - 1000, 1.4, _o(o, 'far')); prop('picture', cx - 40, F - 1180, 0.95, _o(o, 'far'));
    _F(ellW(cx + 380, F - 1350, 78), '#fbf7ef', o, { layer: 'far' }); _D([...circle(cx + 380, F - 1350, 78), [cx + 380, F - 1350, cx + 380, F - 1400], [cx + 380, F - 1350, cx + 420, F - 1330]], o, { layer: 'far', w: 9 });   // clock
    _D([[cx - 60, F - 2700, cx - 60, F - 1560]], o, { layer: 'far', w: 8 });   // ceiling lamp
    _F([cx - 150, F - 1440, cx + 30, F - 1440, cx - 10, F - 1560, cx - 110, F - 1560], '#f6d27c', o, { layer: 'far' }); _D([[cx - 150, F - 1440, cx + 30, F - 1440, cx - 10, F - 1560, cx - 110, F - 1560, cx - 150, F - 1440]], o, { layer: 'far', w: 9 });
    if (lamp) _F(ellW(cx - 60, F - 1300, 360, 300), '#fff0b8', o, { layer: 'far', a: 0.28 });
    _ground(cx, F, o, 1900);
    _F(ellW(cx, F + 130, 560, 80), '#b55a74', o, { a: 0.6 }); _D([...circle(cx, F + 130, 560, 80), ...circle(cx, F + 130, 470, 60)], o, { w: 7, col: '#8a3e55' });   // rug
    armchair(cx + 330, F, 1.15, o);
    prop('table', cx - 560, F, PU, o); prop('lamp', cx - 600, F - 273, 0.55, o); prop('plant', cx + 700, F, 1.2, o);
    prop('plant', cx - 520, F + 420, 1.9, _o(o, 'near'));
    light({ x: lamp ? cx - 60 : cx + 380, y: lamp ? F - 1400 : F - 800, col: lamp ? LIGHTC.lamp : LIGHTC.window, r: 700, kind: lamp ? 'lamp' : 'window', layer: 'far' });
    air('dust', { x: cx - 900, y: F - 1600, w: 1800, h: 1500, n: 36 });
  },
  street(cx, F, o = {}) {   // a town street: sky, skyline, house fronts, pavement + road, street lamp, bench, bin, sign; near: a hedge
    const C = _sc(o), lit = o.mood === 'night' || o.mood === 'warm'; anchor(cx, F - 300);
    _sky(cx, F, o);
    [[-1500, 1500], [-1180, 1150], [-860, 1750], [-540, 1300], [-220, 1900], [100, 1250], [420, 1650], [740, 1200], [1060, 1800], [1380, 1400]].forEach(([dx, h]) => prop('building', cx + dx, F - 240, 1.05, _o(o, 'far', { h })));
    _F(rectW(cx - 2200, F - 260, 4400, 320), C[1], o, { layer: 'far' });
    _ground(cx, F, { ...o, ground: o.mood === 'night' ? '#59627a' : '#b3b1ad', groundLow: o.mood === 'night' ? '#3a4052' : '#8f8d89' }, 1900);
    _F(rectW(cx - 1900, F + 170, 3800, 700), o.mood === 'night' ? '#2f3546' : '#6e7078', o, {}); _D([[cx - 1900, F + 170, cx + 1900, F + 170]], o, { w: 12 });
    _D(dashed(cx - 1900, F + 330, cx + 1900, F + 330, 90, 70), o, { w: 12, col: '#f2e9c9' });
    prop('streetlamp', cx + 430, F, PU, o); bench2(cx - 430, F, 0.95, o); prop('bin', cx - 760, F, PU, o); prop('post', cx + 760, F, PU, o); prop('tree', cx - 980, F, 1.2, o);
    if (lit) _F(ellW(cx + 430, F - 930, 170), '#ffe39a', o, { a: 0.55 });
    _bush(cx + 520, F + 380, 1.3, o, 'near');
    light({ x: lit ? cx + 430 : cx + 300, y: lit ? F - 930 : F - 2000, col: lit ? LIGHTC.lamp : LIGHTC.sun, r: lit ? 760 : 1000, kind: lit ? 'lamp' : 'sun', layer: lit ? 'mid' : 'far' });
    air(o.mood === 'night' ? 'dust' : 'leaves', { x: cx - 900, y: F - 1500, w: 1800, h: 1400, n: 22 });
  },
  park(cx, F, o = {}) {   // a park: sky + clouds, sun / moon, hills, far trees, a big tree, bench, path, flowers; near: tall grass
    const C = _sc(o); anchor(cx, F - 300);
    _sky(cx, F, o);
    const sk = _celestial(cx + 420, F - (o.mood === 'gold' ? 1250 : 1850), o);
    prop('hill', cx - 800, F - 80, 0.9, _o(o, 'far', { lw: 7 })); prop('hill', cx + 900, F - 80, 0.75, _o(o, 'far', { lw: 7 }));
    for (const dx of [-1300, -700, 300, 1000, 1500]) prop('tree', cx + dx, F - 80, 0.55, _o(o, 'far'));
    _F(rectW(cx - 2200, F - 100, 4400, 160), C[7], o, { layer: 'far' });
    _ground(cx, F, { ...o, ground: C[7], groundLow: C[9] }, 1900);
    _F([cx - 120, F + 900, cx + 380, F + 900, cx + 160, F + 10, cx + 60, F + 10], '#e3d3a8', o, { a: 0.85 });   // path
    prop('tree', cx - 560, F, 1.75, o); prop('bench', cx + 620, F, PU, o); prop('rock', cx + 980, F, 1.1, o);
    for (const [dx, dy, col] of [[-260, 60, PAL.hot], [340, 120, PAL.hi], [-760, 150, '#b55a74'], [700, 60, PAL.hot]]) { _F(ellW(cx + dx, F + dy, 18), col, o, {}); _D(circle(cx + dx, F + dy, 18), o, { w: 6 }); }
    prop('grass', cx + 560, F + 430, 1.9, _o(o, 'near')); prop('grass', cx - 640, F + 470, 1.6, _o(o, 'near'));
    light({ x: cx + 420, y: F - (o.mood === 'gold' ? 1250 : 1850), col: LIGHTC[sk], r: 1000, kind: sk, layer: 'far' });
    air(o.mood === 'night' ? 'embers' : 'leaves', { x: cx - 900, y: F - 1700, w: 1800, h: 1600, n: 26, col: o.mood === 'night' ? '#fff3a0' : undefined });
  },
  school(cx, F, o = {}) {   // a classroom: a board on the wall with a lesson, bunting, clock, window, pupils' desks, teacher's desk; near: a desk corner
    const C = _sc(o); anchor(cx, F - 300);
    _F(rectW(cx - 1900, F - 2700, 3800, 2760), C[0], o, { layer: 'far', grad: C[1] });
    _F(rectW(cx - 1900, F - 260, 3800, 320), C[1], o, { layer: 'far' }); _D([[cx - 1900, F - 260, cx + 1900, F - 260]], o, { layer: 'far', w: 8 });
    _F(rectW(cx - 640, F - 1380, 900, 560), '#f4f6f2', o, { layer: 'far' }); _D([...box(cx - 640, F - 1380, 900, 560, 8), [cx - 660, F - 812, cx + 280, F - 812]], o, { layer: 'far', w: 14, col: '#6b4a2e' });
    write('2 + 2 = 4', cx - 560, F - 1220, { size: 90, t0: -1, dur: 0.2, nopen: true, layer: 'far', col: 'sig' }); write('A b C', cx - 560, F - 960, { size: 110, t0: -1, dur: 0.2, nopen: true, layer: 'far', col: 'hot' });
    for (let i = 0; i < 14; i++) { const x = cx - 1100 + i * 170; _F([x, F - 1640, x + 150, F - 1640, x + 75, F - 1530], [PAL.hot, PAL.hi, PAL.sig][i % 3], o, { layer: 'far' }); }
    _D([[cx - 1150, F - 1650, cx + 1300, F - 1630]], o, { layer: 'far', w: 6 });
    _F(ellW(cx + 520, F - 1300, 74), '#fbf7ef', o, { layer: 'far' }); _D([...circle(cx + 520, F - 1300, 74), [cx + 520, F - 1300, cx + 520, F - 1350], [cx + 520, F - 1300, cx + 556, F - 1290]], o, { layer: 'far', w: 9 });
    prop('window', cx + 560, F - 560, 1.2, _o(o, 'far'));
    _ground(cx, F, o, 1900);
    for (const dx of [-420, 330]) { counter(cx + dx, F, 300, 190, o); prop('chair', cx + dx + 40, F + 60, 0.9, o); }
    prop('table', cx + 820, F, PU, o); _F(ellW(cx + 820, F - 360, 70), '#6aa7c8', o, {}); _D([...circle(cx + 820, F - 360, 70), [cx + 820, F - 290, cx + 820, F - 273]], o, { w: 8 });   // globe
    counter(cx - 700, F + 430, 520, 200, { ...o, layer: 'near' });
    _F(rectW(cx - 980, F + 200, 560, 230), _sc(o)[8], o, { layer: 'near' }); _D(box(cx - 980, F + 200, 560, 230, 6), o, { layer: 'near', w: 10 });
    light({ x: cx + 560, y: F - 760, col: LIGHTC.window, r: 800, kind: 'window', layer: 'far' });
    air('dust', { x: cx - 900, y: F - 1600, w: 1800, h: 1500, n: 30 });
  },
  night(cx, F, o = {}) {   // a back porch at night: the house wall behind the cast (siding, eave, door, a lit window, porch lantern), stars + moon
    // over the roof, a garden with low neighbour houses on the right, a wooden deck; near: a picket fence. No tall buildings.
    o = { ...o, mood: 'night' }; const C = _sc(o); anchor(cx, F - 300);
    _sky(cx, F, o); _celestial(cx + 760, F - 2000, o);
    [[1150, 360], [1520, 440], [-2100, 420]].forEach(([dx, h]) => prop('building', cx + dx, F - 120, 0.9, _o(o, 'far', { h })));
    prop('tree', cx + 1000, F - 60, 1.5, _o(o, 'far'));
    _F(rectW(cx - 1750, F - 1500, 2500, 1560), '#5d4c5c', o, { grad: '#47394a' }); for (let y = F - 1440; y < F; y += 90) _D([[cx - 1750, y, cx + 750, y]], o, { w: 5, col: '#3a2f3c' });   // house wall + siding (mid)
    _D([[cx + 750, F - 1500, cx + 750, F]], o, { w: 12 }); _F([cx - 1850, F - 1500, cx + 850, F - 1500, cx + 790, F - 1640, cx - 1850, F - 1640], '#2f2632', o, {}); _D([[cx - 1850, F - 1500, cx + 850, F - 1500, cx + 790, F - 1640]], o, { w: 11 });   // eave
    prop('door', cx - 620, F, PU, o);
    _F(rectW(cx + 120, F - 1080, 400, 360), '#ffd87a', o, {}); _F(rectW(cx + 140, F - 1060, 160, 150), '#ffeab0', o, { a: 0.8 });
    _D([...box(cx + 120, F - 1080, 400, 360, 6), [cx + 320, F - 1080, cx + 320, F - 720], [cx + 120, F - 900, cx + 520, F - 900], [cx + 100, F - 712, cx + 540, F - 712]], o, { w: 11 });   // lit window + sill
    _F(rectW(cx - 285, F - 1020, 70, 100), '#ffe39a', o, {}); _D([...box(cx - 285, F - 1020, 70, 100, 10), [cx - 250, F - 1070, cx - 250, F - 1020], [cx - 300, F - 1070, cx - 200, F - 1070]], o, { w: 9 });   // lantern
    _F(ellW(cx - 250, F - 960, 340, 300), '#ffe39a', o, { a: 0.28 }); _F(ellW(cx + 320, F - 900, 380, 300), '#ffe39a', o, { a: 0.16 });
    _ground(cx, F, { ...o, ground: '#7a5f4a', groundLow: '#54412f' }, 1900); for (let i = 0; i < 6; i++) _D([[cx - 1900, F + 60 + i * 80, cx + 1900, F + 60 + i * 80]], o, { w: 6, col: '#4a3a30' });   // deck boards
    _F(ellW(cx + 20, F + 30, 520, 60), '#ffe39a', o, { a: 0.18 });   // lamp light pooled on the deck
    bench2(cx + 40, F, 0.95, o); prop('plant', cx + 620, F, 1.1, o); prop('plant', cx - 1000, F, 1.0, o);
    prop('fence', cx + 380, F + 470, 2.2, _o(o, 'near'));
    light({ x: cx - 250, y: F - 960, col: LIGHTC.lamp, r: 900, kind: 'lamp', layer: 'mid' });
    air('embers', { x: cx - 900, y: F - 1500, w: 1800, h: 1300, n: 18, col: '#fff3a0' });   // fireflies
  },
  shop(cx, F, o = {}) {   // a corner shop: walls of shelves with goods, a SHOP sign, pendant lamps, a counter with a till, an apple crate; near: a basket
    const C = _sc(o); anchor(cx, F - 300);
    _F(rectW(cx - 1900, F - 2700, 3800, 2760), C[0], o, { layer: 'far', grad: C[1] });
    for (const y of [F - 560, F - 860, F - 1160]) for (const dx of [-1150, -700, -250, 200, 650, 1100]) prop('shelf', cx + dx, y, 1.15, _o(o, 'far'));
    for (const dx of [-900, -450, 0, 450, 900]) { const x = cx + dx; for (let i = 0; i < 3; i++) { _F(ellW(x - 60 + i * 60, F - 400, 24, 34), [PAL.hot, PAL.hi, '#8a9a5b'][i], o, { layer: 'far' }); _D(circle(x - 60 + i * 60, F - 400, 24, 34), o, { layer: 'far', w: 6 }); } }
    _D([[cx - 1900, F - 360, cx + 1900, F - 360]], o, { layer: 'far', w: 10 });
    for (const dx of [-420, 300]) { _D([[cx + dx, F - 2700, cx + dx, F - 1680]], o, { layer: 'far', w: 7 }); _F([cx + dx - 80, F - 1600, cx + dx + 80, F - 1600, cx + dx + 40, F - 1680, cx + dx - 40, F - 1680], '#e0a020', o, { layer: 'far' }); _F(ellW(cx + dx, F - 1480, 220, 160), '#fff0b8', o, { layer: 'far', a: 0.3 }); }
    _ground(cx, F, { ...o, ground: '#d8d2c4', groundLow: '#b8b0a0' }, 1900); for (let i = -8; i < 9; i++) _D([[cx + i * 220, F, cx + i * 300, F + 800]], o, { w: 5, col: '#a8a090' });
    counter(cx + 470, F, 420, 300, o);
    sign('SHOP', cx + 470, F - 95, { size: 92, plate: '#fbf7ef', t0: -1, nopen: true, col: 'hot' });   // on the counter front: never in the caption band, never at an edge
    _F(rectW(cx + 400, F - 460, 150, 120), '#4f6b5a', o, {}); _F(rectW(cx + 420, F - 440, 110, 50), '#cfe8d0', o, {}); _D(box(cx + 400, F - 460, 150, 120, 8), o, { w: 9 });   // till
    prop('crate', cx - 620, F, PU, o); for (let i = 0; i < 5; i++) { const x = cx - 700 + i * 40, y = F - 220 - (i % 2) * 26; _F(ellW(x, y, 26), PAL.hot, o, {}); _D(circle(x, y, 26), o, { w: 6 }); }
    _F([cx - 900, F + 240, cx - 380, F + 240, cx - 430, F + 560, cx - 850, F + 560], '#b07a4a', o, { layer: 'near' }); _D([[cx - 900, F + 240, cx - 380, F + 240, cx - 430, F + 560, cx - 850, F + 560, cx - 900, F + 240], ...curve([cx - 860, F + 240, cx - 640, F + 40, cx - 420, F + 240], 6)], o, { layer: 'near', w: 12 });
    light({ x: cx - 420, y: F - 1560, col: LIGHTC.lamp, r: 800, kind: 'lamp', layer: 'far' });
    air('dust', { x: cx - 900, y: F - 1600, w: 1800, h: 1500, n: 26 });
  },
  bus(cx, F, o = {}) {   // inside a city bus: a row of windows with the town outside, a handrail with straps, blue seats, a yellow pole; near: a seat back
    const C = _sc(o), night = o.mood === 'night'; anchor(cx, F - 300);
    _F(rectW(cx - 1900, F - 2700, 3800, 2760), '#e7e2d4', o, { layer: 'far', grad: '#cfc8b6' });
    for (let i = -3; i <= 3; i++) {
      const x = cx + i * 560 - 230, y = F - 1300;
      _F(rectW(x, y, 460, 620), night ? '#27304a' : C[4], o, { layer: 'far', grad: night ? '#3e4a6a' : C[5] });
      for (let k = 0; k < 4; k++) _F(rectW(x + 20 + k * 110, y + 620 - (200 + ((i * 7 + k * 3) % 5) * 70), 90, 200 + ((i * 7 + k * 3) % 5) * 70), night ? '#1f2638' : C[6], o, { layer: 'far' });
      _D(box(x, y, 460, 620, 18), o, { layer: 'far', w: 12 });
    }
    _D([[cx - 1900, F - 1520, cx + 1900, F - 1520]], o, { layer: 'far', w: 14, col: '#8a8f98' });
    for (let i = -6; i <= 6; i++) _D([[cx + i * 280, F - 1520, cx + i * 280, F - 1440], ...circle(cx + i * 280, F - 1405, 34, 40)], o, { layer: 'far', w: 8, col: '#5b6e8a' });
    _ground(cx, F, { ...o, ground: '#5f646e', groundLow: '#454952' }, 1900); for (let i = 0; i < 8; i++) _D([[cx - 1900, F + 40 + i * 60, cx + 1900, F + 40 + i * 60]], o, { w: 5, col: '#3f434b' });
    for (const dx of [-600, 600]) { _F(rectW(cx + dx - 230, F - 470, 460, 300), '#2f6f8a', o, {}); _F(rectW(cx + dx - 250, F - 190, 500, 80), '#2f6f8a', o, {}); _D([...box(cx + dx - 230, F - 470, 460, 300, 30), ...box(cx + dx - 250, F - 190, 500, 80, 20), [cx + dx - 200, F - 110, cx + dx - 200, F], [cx + dx + 200, F - 110, cx + dx + 200, F]], o, { w: 10 }); }
    _D([[cx + 260, F - 2600, cx + 260, F]], o, { w: 26, col: '#e0a020' }); _D([[cx + 248, F - 2600, cx + 248, F]], o, { w: 6, col: '#fff3c0' });
    _F(rectW(cx + 260, F + 220, 560, 400), '#2f6f8a', o, { layer: 'near' }); _D(box(cx + 260, F + 220, 560, 400, 40), o, { layer: 'near', w: 12 });
    light({ x: cx - 230, y: F - 1000, col: night ? LIGHTC.lamp : LIGHTC.window, r: 900, kind: 'window', layer: 'far' });
    air('dust', { x: cx - 900, y: F - 1600, w: 1800, h: 1500, n: 26 });
  },
};
