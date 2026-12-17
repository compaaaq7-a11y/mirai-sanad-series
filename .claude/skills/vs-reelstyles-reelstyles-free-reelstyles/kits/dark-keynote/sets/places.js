/* sets/places.js: scene recipes. Each builds a FULL set for any story in three parallax layers: far (back wall or horizon),
   mid (floor with a light pool, 3+ props on the sides, the centre x 300-780 free for the subject) and near (soft foreground),
   plus one visible light source (P.light, used by the grade lift and DKL.rim). Frame 0 of a shot is already the whole lit set.
     PLACE.stage({hz, name})            keynote stage: giant screen (P.screen, put the story's picture in it), spot from above,
                                        plinths, truss towers, stage edge; for launches, reveals, numbers, any "show" beat
     PLACE.room({hz, name, flip, monitor})  room at night (monitor = its scale, 0.85; up to 1.2 when the screen is the key): window with a skyline, shelf, desk + monitor (P.monitor._screen) and
                                        lamp (the light), plant; for anyone at work or at home
     PLACE.hall({hz, name, kind})       kind 'racks' (server hall, P.racks) or 'city' (street, skyline, moon, lamp posts);
                                        for big spaces, outages, cities, crowds
   Hero feet go on y hz + 300 to hz + 420 (in front of the props), x 380-700. */
(function () {
  var PL = (window.PLACE = {});
  var px = function (v) { return Math.round(v) + 'px'; };
  function wall(P, hz, top, bot) {
    DK.el(P.far, '', null, { position: 'absolute', left: '-700px', top: '-900px', width: '2480px', height: px(hz + 1200), background: 'linear-gradient(180deg,' + (top || '#0A0E17') + ',' + (bot || '#121A2A') + ')' });
    for (var x = -600; x < 1700; x += 240) DK.el(P.far, '', null, { position: 'absolute', left: px(x), top: '-900px', width: '2px', height: px(hz + 1200), background: 'rgba(255,255,255,.06)' });
  }
  function floor(P, hz, poolX, tone) {
    var f = DK.el(P.mid, 'dkl-floor', null, { left: '-1000px', top: px(hz), width: '3080px', height: '1900px' });
    if (tone) f.style.background = 'linear-gradient(180deg,' + tone[0] + ' 0%,' + tone[1] + ' 45%,#0A0E14 100%)';
    var g = '';   // the perspective grid, flat SVG (a CSS 3D plane paints over the hero and the props in Chrome)
    for (var k = -16; k <= 16; k++) g += '<line x1="' + (1540 + k * 60) + '" y1="0" x2="' + (1540 + k * 330) + '" y2="1900"/>';
    for (var j = 1; j < 14; j++) { var yy = Math.round(1900 * Math.pow(j / 13, 1.8)); g += '<line x1="0" y1="' + yy + '" x2="3080" y2="' + yy + '"/>'; }
    f.insertAdjacentHTML('beforeend', '<svg width="3080" height="1900" style="position:absolute;left:0;top:0" stroke="rgba(255,255,255,.15)" stroke-width="3">' + g + '</svg>');
    P.pool = DK.el(f, 'pool', null, { left: px(poolX + 1000 - 520), top: '160px', width: '1040px', height: '420px' });
    DK.el(P.mid, 'dkl-edge', null, { left: '-600px', top: px(hz - 2), width: '2280px', opacity: '.5' });
    return f;
  }
  function light(P, x, y, size, layer) {
    DK.el(layer || P.far, 'dkl-halo', null, { left: px(x - size), top: px(y - size), width: px(size * 2), height: px(size * 2) });
    DK.el(layer || P.far, 'dkl-src', null, { left: px(x - 60), top: px(y - 60), width: '120px', height: '120px' });
    P.light = { x: x, y: y };
  }
  function soft(P, x, y, w, h, r) {   // near layer: out-of-focus lights at a bottom corner (never over the subject)
    var b = DK.el(P.near, 'dkl-bokeh', null, { left: px(x + w / 2 - 70), top: px(y + 40), width: '140px', height: '140px' });
    DK.el(P.near, 'dkl-bokeh', null, { left: px(x + w / 2 + (x < 540 ? 70 : -150)), top: px(y + 200), width: '90px', height: '90px', opacity: '.7' }); return b;
  }

  PL.stage = function (o) {
    o = o || {}; var hz = o.hz || 1250, P = DKL.place(o.name || 'stage');
    wall(P, hz, '#06080D', '#101727');
    DK.el(P.far, 'dkl-beam', null, { left: '240px', top: '-260px', width: '600px', height: px(hz + 700), clipPath: 'polygon(44% 0,56% 0,100% 100%,0 100%)' });
    P.screen = DKP.box(P.far, 70, 120, 940, 620, { borderRadius: '28px', overflow: 'hidden', background: 'radial-gradient(90% 90% at 50% 40%,rgba(var(--light-rgb),.42),rgba(var(--light-rgb),0) 80%),#121A2C', border: '4px solid rgba(var(--light-rgb),.45)', boxShadow: '0 0 120px rgba(var(--light-rgb),.25),0 40px 90px rgba(0,0,0,.6)' });
    for (var i = 1; i < 4; i++) DK.el(P.screen, '', null, { position: 'absolute', left: px(i * 235), top: '0', width: '2px', height: '100%', background: 'rgba(0,0,0,.35)' });
    DKP.truss(P.far, { x: -60, y: hz + 120, h: 1200 }); DKP.truss(P.far, { x: 1140, y: hz + 120, h: 1200 });
    floor(P, hz, 540);
    DKP.plinth(P.mid, { x: 90, y: hz + 260, w: 260, h: 300 }); DKP.plinth(P.mid, { x: 990, y: hz + 260, w: 260, h: 300 });
    DKP.box(P.mid, 150, hz + 520, 200, 70, { borderRadius: '14px', transform: 'skewX(-14deg)' });   // floor wedge monitors
    DKP.box(P.mid, 730, hz + 520, 200, 70, { borderRadius: '14px', transform: 'skewX(14deg)' });
    light(P, 540, -150, 520, P.far);
    soft(P, -160, 1700, 360, 520); soft(P, 880, 1720, 360, 520);
    return P;
  };

  PL.room = function (o) {
    o = o || {}; var hz = o.hz || 1250, P = DKL.place(o.name || 'room'), fl = o.flip ? -1 : 1, X = function (x) { return fl > 0 ? x : 1080 - x; };
    wall(P, hz, '#0B0F19', '#151C2C');
    var win = DKP.box(P.far, X(o.flip ? 760 : 80), 160, 640, 760, { borderRadius: '22px', overflow: 'hidden', background: 'linear-gradient(180deg,#0B1530,#1B2C55 70%,#2A3C66)' });
    DK.el(win, 'dkl-halo', null, { left: '360px', top: '40px', width: '260px', height: '260px' });
    DK.el(win, '', null, { position: 'absolute', left: '440px', top: '110px', width: '100px', height: '100px', borderRadius: '50%', background: '#E8EEFF', boxShadow: '0 0 60px rgba(200,220,255,.8)' });
    [[60, 260, 1], [170, 380, 2], [300, 300, 4], [420, 420, 5], [550, 330, 6]].forEach(function (b) { DKP.tower(win, { x: b[0], y: 760, w: 120, h: b[1], seed: b[2] }); });
    DK.el(win, '', null, { position: 'absolute', left: '316px', top: '0', width: '8px', height: '100%', background: '#151A26' });
    DKP.shelf(P.far, { x: X(900), y: 600, w: 330 });
    DKP.box(P.far, -700, hz - 40, 2480, 40, { borderRadius: '0' });   // baseboard
    floor(P, hz, X(760));
    P.desk = DKP.desk(P.mid, { x: X(800), y: hz + 230, w: 440 });
    P.monitor = DKP.monitor(P.mid, { x: X(760), y: hz - 60, s: o.monitor || 0.85 });
    P.lamp = DKP.lamp(P.mid, { x: X(955), y: hz - 60, s: 0.6, dir: -fl });
    DKP.plant(P.mid, { x: X(90), y: hz + 280, s: 1.1 });
    light(P, P.lamp._bulb[0], P.lamp._bulb[1], 380, P.mid);
    soft(P, X(o.flip ? 960 : -140), 1640, 300, 600, 40);
    return P;
  };

  PL.hall = function (o) {
    o = o || {}; var hz = o.hz || 1250, P = DKL.place(o.name || 'hall'), city = o.kind === 'city';
    if (city) {
      DK.el(P.far, '', null, { position: 'absolute', left: '-700px', top: '-900px', width: '2480px', height: px(hz + 1200), background: 'linear-gradient(180deg,#060A16,#13224A 75%,#22345E)' });
      [[-300, 760], [-80, 980], [140, 640], [360, 860], [580, 700], [800, 1040], [1020, 760], [1240, 900], [1440, 680]].forEach(function (b, i) { DKP.tower(P.far, { x: b[0], y: hz + 40, w: 200, h: b[1], seed: i + 2 }); });
      light(P, 780, 60, 420);
      floor(P, hz, 540);
      DKP.post(P.mid, { x: 60, y: hz + 300, h: 1000 }); DKP.post(P.mid, { x: 1020, y: hz + 300, h: 1000 });
      DKP.box(P.mid, 150, hz + 120, 240, 90, { borderRadius: '16px' }); DKP.box(P.mid, 700, hz + 140, 240, 90, { borderRadius: '16px' });   // benches
    } else {
      wall(P, hz, '#070A12', '#111827');
      P.racks = [];
      [[-60, 0.62], [110, 0.56], [270, 0.5], [810, 0.5], [970, 0.56], [1140, 0.62]].forEach(function (r) { P.racks.push(DKP.rack(P.far, { x: r[0], y: hz + 40, s: r[1] })); });
      for (var i = 0; i < 4; i++) DK.el(P.far, '', null, { position: 'absolute', left: px(-200 + i * 420), top: '-40px', width: '300px', height: '24px', borderRadius: '12px', background: 'rgba(var(--light-rgb),.85)', boxShadow: '0 0 60px rgba(var(--light-rgb),.8)' });
      floor(P, hz, 540);
      [[150, 0.72], [930, 0.72]].forEach(function (r) { P.racks.push(DKP.rack(P.mid, { x: r[0], y: hz + 330, s: r[1] })); });
      DKP.box(P.mid, -400, -120, 1880, 60, { borderRadius: '12px' });   // cable tray
      light(P, 540, 120, 460, P.mid);
      DK.el(P.mid, 'dkl-beam', null, { left: '290px', top: '160px', width: '500px', height: px(hz + 200), clipPath: 'polygon(40% 0,60% 0,100% 100%,0 100%)' });
    }
    soft(P, -200, 1660, 340, 640); soft(P, 940, 1700, 340, 600);
    return P;
  };

  /* ---- STORY SETS (STORY.md): six more places for any story, each with o.tod 'day' | 'dusk' | 'night' (sky, sun or moon,
     lit windows; PLACE.GRADE[tod] is the matching grade), 3 parallax layers, one visible light (P.light), P.feet = the floor
     line for the cast (y), P.seat = {x, y} a seat top for act 'sit' where the place has one, P.front = a layer in front of the
     cast (seat rows, counters), P.tick(t) for moving set pieces.
       PLACE.home({tod})                  living room: window + sky, sofa (P.seat), floor lamp, pictures, rug, plant
       PLACE.street({tod, signs})         shopfronts + awnings, skyline, lamp posts, bench (P.seat), kerb. signs = up to 5 words for the
                                          shop signs, from the story's own place and era (default: blank signs; 12-14 the old fixed
                                          'CAFE BOOKS 24/7 FIX' neon read as random sci-fi in a 1968 story to the blind judge, twice)
       PLACE.park({tod})                  hills, trees, bench (P.seat), lamp post, bushes, path
       PLACE.school({tod, kind, board})   kind 'class' (board with o.board text, desks), 'office' (glass wall, desks + monitors),
                                          'audience' (seat rows in front of the cast, a crowd: P.crowdK = 0 calm .. 1 cheering)
       PLACE.house({tod})                 night exterior: house with lit windows, porch lamp, door, fence, moon, trees
       PLACE.shop({tod, kind, sign})      kind 'shop' (shelves, counter in front, pendant lamps, sign), 'bus' (windows with the
                                          city sliding past, poles, seats: a vehicle) */
  PL.GRADE = { day: 'focus', dusk: 'gold', night: 'night' };
  var SKY = { day: ['#2A5590', '#4F85C4', '#8DB4DE'], dusk: ['#16132F', '#4E2F58', '#B46C50'], night: ['#050914', '#0E1A3A', '#1C2C55'] };
  function sky(layer, x, y, w, h, tod, seed, sun) {
    var S = SKY[tod] || SKY.night, b = DK.el(layer, '', null, { position: 'absolute', left: px(x), top: px(y), width: px(w), height: px(h), overflow: 'hidden', background: 'linear-gradient(180deg,' + S[0] + ',' + S[1] + ' 62%,' + S[2] + ')' });
    var R = DK.rng(seed || 5), sx = sun ? sun[0] - x : w * 0.7, sy = sun ? sun[1] - y : h * 0.2;
    if (tod === 'night') {
      for (var i = 0; i < 40; i++) DK.el(b, '', null, { position: 'absolute', left: px(R() * w), top: px(R() * h * 0.7), width: '6px', height: '6px', borderRadius: '50%', background: '#DCE6FF', opacity: (0.3 + R() * 0.6).toFixed(2), boxShadow: '0 0 8px #DCE6FF' });
      DK.el(b, '', null, { position: 'absolute', left: px(sx - 70), top: px(sy - 70), width: '140px', height: '140px', borderRadius: '50%', background: 'radial-gradient(circle at 40% 40%,#F2F5FA,#BFCBE6)', boxShadow: '0 0 90px rgba(200,220,255,.7)' });
    } else {
      var c = tod === 'dusk' ? '#FFB454' : '#FFF1D6', r = tod === 'dusk' ? 120 : 80;
      DK.el(b, '', null, { position: 'absolute', left: px(sx - r * 2.5), top: px(sy - r * 2.5), width: px(r * 5), height: px(r * 5), borderRadius: '50%', background: 'radial-gradient(closest-side,' + c + '66,' + c + '00)' });
      DK.el(b, '', null, { position: 'absolute', left: px(sx - r), top: px(sy - r), width: px(r * 2), height: px(r * 2), borderRadius: '50%', background: c, boxShadow: '0 0 80px ' + c });
      for (var j = 0; j < 4; j++) DK.el(b, '', null, { position: 'absolute', left: px(R() * w - 100), top: px(60 + R() * h * 0.4), width: px(240 + R() * 200), height: '60px', borderRadius: '30px', background: 'rgba(255,255,255,.1)' });
    }
    return b;
  }
  function towers(layer, y, list, seed) { list.forEach(function (b, i) { DKP.tower(layer, { x: b[0], y: y, w: b[2] || 200, h: b[1], seed: (seed || 2) + i }); }); }
  var lit = function (tod) { return tod === 'night' ? 'linear-gradient(180deg,#FFD28A,#E09A3A)' : tod === 'dusk' ? 'linear-gradient(180deg,#FFC46B,#B8743A)' : 'linear-gradient(180deg,#9CC2FF,#4A6FA8)'; };
  function canopy(layer, x, y, r) {   // a tree crown in the plant-leaf hue, three raised discs
    [[-0.55, 0.1, 0.75], [0.5, 0.15, 0.7], [0, -0.35, 0.9]].forEach(function (c) {
      DK.el(layer, '', null, { position: 'absolute', left: px(x + c[0] * r - c[2] * r), top: px(y + c[1] * r - c[2] * r), width: px(c[2] * r * 2), height: px(c[2] * r * 2), borderRadius: '50%', background: 'linear-gradient(180deg,rgba(255,255,255,.16),rgba(255,255,255,0) 40%),linear-gradient(180deg,#3E8C72,#1D4A3E)', border: '2px solid rgba(94,214,168,.45)', boxShadow: '0 20px 50px rgba(0,0,0,.4)' });
    });
  }
  function front(P) { P.front = DKV.set(P.name + '-front'); P.front.style.zIndex = 300; return P.front; }
  function bench(layer, x, y, w) {   // seat top at y
    DKP.box(layer, x - w / 2 + 20, y - 130, w - 40, 80, { borderRadius: '16px' });
    DKP.box(layer, x - w / 2, y - 10, w, 46, { borderRadius: '14px', borderTop: '4px solid rgba(var(--light-rgb),.5)' });
    DKP.box(layer, x - w / 2 + 30, y + 30, 30, 140, { borderRadius: '8px' }); DKP.box(layer, x + w / 2 - 60, y + 30, 30, 140, { borderRadius: '8px' });
    DK.el(layer, 'dkp-shadow', null, { left: px(x - w * 0.6), top: px(y + 150), width: px(w * 1.2), height: '50px' });
  }

  PL.home = function (o) {
    o = o || {}; var hz = o.hz || 1250, tod = o.tod || 'night', P = DKL.place(o.name || 'home'); P.tod = tod; P.feet = hz + 330;
    wall(P, hz, '#0D111C', '#171F31');
    var win = sky(P.far, 110, 250, 500, 700, tod, 3, [520, 380]);
    towers(win, 700, [[40, 260, 120], [160, 380, 130], [300, 300, 120], [430, 420, 130]], 4);
    DK.el(win, '', null, { position: 'absolute', left: '244px', top: '0', width: '12px', height: '100%', background: '#151A26' });
    DK.el(win, '', null, { position: 'absolute', left: '0', top: '330px', width: '100%', height: '12px', background: '#151A26' });
    DKP.box(P.far, 60, 220, 80, 800, { borderRadius: '18px', borderTop: '6px solid #B58CFF' }); DKP.box(P.far, 580, 220, 80, 800, { borderRadius: '18px', borderTop: '6px solid #B58CFF' });
    [[720, 330, 160, 210, '#FFB454'], [910, 400, 120, 120, '#7CA8FF']].forEach(function (f) {
      var fr = DKP.box(P.far, f[0], f[1], f[2], f[3], { borderRadius: '12px' });
      DK.el(fr, '', null, { position: 'absolute', left: '18px', top: '18px', right: '18px', bottom: '18px', borderRadius: '6px', background: 'linear-gradient(180deg,' + f[4] + '55,#0B111C)' });
    });
    DKP.box(P.far, -700, hz - 40, 2480, 40, { borderRadius: '0' });
    floor(P, hz, 540, ['#1E2436', '#131827']);
    DK.el(P.mid, '', null, { position: 'absolute', left: '120px', top: px(hz + 190), width: '840px', height: '220px', borderRadius: '50%', border: '3px solid rgba(181,140,255,.4)', background: 'radial-gradient(closest-side,rgba(181,140,255,.18),rgba(181,140,255,.04))' });
    DKP.box(P.mid, 480, hz - 80, 520, 250, { borderRadius: '40px 40px 16px 16px', borderTop: '5px solid rgba(181,140,255,.6)' });
    DKP.box(P.mid, 440, hz + 90, 90, 250, { borderRadius: '24px' }); DKP.box(P.mid, 950, hz + 90, 90, 250, { borderRadius: '24px' });
    DKP.box(P.mid, 470, hz + 150, 540, 110, { borderRadius: '26px', borderTop: '4px solid rgba(var(--light-rgb),.45)' });
    DK.el(P.mid, 'dkp-shadow', null, { left: '380px', top: px(hz + 310), width: '720px', height: '60px' });
    P.seat = { x: 740, y: hz + 160 };
    DKP.box(P.mid, 1010, hz - 470, 22, 780, { borderRadius: '8px' });
    var shade = DKP.box(P.mid, 950, hz - 560, 140, 110, { borderRadius: '70px 70px 14px 14px' });
    DK.el(shade, 'dkl-src', null, { left: '25px', top: '70px', width: '90px', height: '70px' });
    light(P, 1020, hz - 440, 420, P.mid);
    DKP.plant(P.mid, { x: 120, y: hz + 300, s: 1.0 });
    DKP.box(P.mid, 250, hz + 110, 150, 200, { borderRadius: '14px' }); DKP.box(P.mid, 290, hz + 60, 60, 56, { borderRadius: '10px 10px 18px 18px', borderTop: '5px solid #FFB454' });
    soft(P, -160, 1680, 340, 520); soft(P, 900, 1700, 340, 520);
    return P;
  };

  PL.street = function (o) {
    o = o || {}; var hz = o.hz || 1250, tod = o.tod || 'day', P = DKL.place(o.name || 'street'); P.tod = tod; P.feet = hz + 330;
    sky(P.far, -700, -900, 2480, hz + 960, tod, 7, [800, 160]);
    towers(P.far, hz - 380, [[-250, 700], [-20, 900], [240, 620], [520, 980], [780, 700], [1040, 860], [1300, 640]], 6);
    var SH = ['#FFB454', '#B58CFF', '#7CF5C8', '#7CA8FF', '#5ED6A8'].map(function (c, i) { return [(o.signs || [])[i] || '', c]; });
    SH.forEach(function (sh, i) {
      var x = -300 + i * 340, f = DKP.box(P.far, x, hz - 640, 320, 660, { borderRadius: '18px 18px 0 0' });
      DK.el(f, '', null, { position: 'absolute', left: '30px', top: '250px', width: '260px', height: '300px', borderRadius: '12px', background: lit(tod), opacity: tod === 'day' ? '.55' : '.85', boxShadow: '0 0 60px ' + sh[1] + '55' });
      DK.el(f, '', null, { position: 'absolute', left: '10px', top: '170px', width: '300px', height: '60px', borderRadius: '10px', background: 'repeating-linear-gradient(90deg,' + sh[1] + ' 0 40px,#1C2334 40px 80px)', opacity: '.85' });
      if (sh[0]) DK.el(f, '', sh[0], { position: 'absolute', left: '0', top: '50px', width: '320px', textAlign: 'center', font: '500 56px/1 "JetBrains Mono",monospace', letterSpacing: '.14em', color: sh[1], textShadow: '0 0 18px ' + sh[1] });
    });
    floor(P, hz, 540, ['#222839', '#151A28']);
    DK.el(P.mid, 'dkl-edge', null, { left: '-600px', top: px(hz + 40), width: '2280px', opacity: '.35' });
    DKP.post(P.mid, { x: 60, y: hz + 300, h: 1050 }); DKP.post(P.mid, { x: 1020, y: hz + 300, h: 1050 });
    bench(P.mid, 830, hz + 150, 300); P.seat = { x: 830, y: hz + 150 };
    DKP.box(P.mid, 200, hz + 150, 60, 150, { borderRadius: '24px 24px 8px 8px', borderTop: '6px solid #FF8A3D' });   // bollard
    if (tod === 'day') light(P, 800, 160, 460, P.far); else light(P, 1020, hz + 300 - 1050 + 35, 380, P.mid);
    soft(P, -200, 1680, 340, 600); soft(P, 940, 1700, 340, 600);
    return P;
  };

  PL.park = function (o) {
    o = o || {}; var hz = o.hz || 1250, tod = o.tod || 'dusk', P = DKL.place(o.name || 'park'); P.tod = tod; P.feet = hz + 330;
    sky(P.far, -700, -900, 2480, hz + 960, tod, 9, [300, 260]);
    [[-500, 1300, 700], [400, 1500, 560], [-100, 1100, 420]].forEach(function (h) { DK.el(P.far, '', null, { position: 'absolute', left: px(h[0]), top: px(hz - h[2] * 0.55), width: px(h[1]), height: px(h[2] * 1.6), borderRadius: '50%', background: 'linear-gradient(180deg,#22504A,#0E2420 40%)', borderTop: '3px solid rgba(94,214,168,.35)' }); });
    [80, 260, 820, 1000].forEach(function (x, i) { canopy(P.far, x, hz - 180 - (i % 2) * 40, 70); });
    floor(P, hz, 540, ['#18382F', '#0F221D']);
    DKP.box(P.mid, 70, hz - 300, 56, 600, { borderRadius: '14px', background: 'linear-gradient(90deg,#4A3A2A,#2A2018)' }); canopy(P.mid, 98, hz - 380, 150);
    DKP.box(P.mid, 975, hz - 260, 50, 560, { borderRadius: '14px', background: 'linear-gradient(90deg,#4A3A2A,#2A2018)' }); canopy(P.mid, 1000, hz - 340, 130);
    bench(P.mid, 760, hz + 150, 380); P.seat = { x: 760, y: hz + 150 };
    DKP.post(P.mid, { x: 330, y: hz + 120, h: 980 });
    [[180, hz + 230], [900, hz + 250]].forEach(function (b) { DKP.box(P.mid, b[0] - 90, b[1] - 80, 180, 90, { borderRadius: '60px 60px 20px 20px', background: 'linear-gradient(180deg,#3E8C72,#1D4A3E)', border: '2px solid rgba(94,214,168,.4)' }); });
    light(P, 330, hz + 120 - 980 + 35, 400, P.mid);
    soft(P, -200, 1680, 340, 600); soft(P, 940, 1700, 340, 600);
    return P;
  };

  PL.school = function (o) {
    o = o || {}; var hz = o.hz || 1250, tod = o.tod || 'day', kind = o.kind || 'class', P = DKL.place(o.name || kind); P.tod = tod; P.feet = hz + 330;
    wall(P, hz, '#0B0F19', '#151C2C');
    if (kind !== 'audience') floor(P, hz, 540, ['#1E2436', '#131827']);
    if (kind === 'class') {
      var bd = DKP.box(P.far, 140, 300, 800, 470, { borderRadius: '20px', background: 'linear-gradient(180deg,#14352D,#0B1F1A)', border: '12px solid #2C3550' });
      DK.el(bd, '', o.board || 'A + B = ?', { position: 'absolute', left: '0', top: '150px', width: '776px', textAlign: 'center', font: '500 84px/1.1 "JetBrains Mono",monospace', color: '#E8F5EF', textShadow: '0 0 16px rgba(124,245,200,.5)' });
      var ck = DKP.box(P.far, 900, 120, 120, 120, { borderRadius: '50%' }); DK.el(ck, '', null, { position: 'absolute', left: '56px', top: '20px', width: '8px', height: '44px', background: '#F2F5FA', borderRadius: '4px' });
      DKP.desk(P.mid, { x: 150, y: hz + 280, w: 260 }); DKP.desk(P.mid, { x: 930, y: hz + 280, w: 260 });
      DKP.box(P.mid, 40, hz + 60, 120, 120, { borderRadius: '14px', borderTop: '6px solid #FFB454' });
      light(P, 540, 60, 460, P.far);
      DK.el(P.far, 'dkl-beam', null, { left: '290px', top: '100px', width: '500px', height: px(hz), clipPath: 'polygon(40% 0,60% 0,100% 100%,0 100%)' });
    } else if (kind === 'office') {
      var gl = sky(P.far, 40, 160, 1000, 900, tod, 11, [820, 300]);
      towers(gl, 900, [[80, 500, 150], [260, 700, 160], [460, 560, 150], [660, 760, 160], [880, 520, 150]], 9);
      for (var i = 1; i < 4; i++) DK.el(gl, '', null, { position: 'absolute', left: px(i * 250), top: '0', width: '10px', height: '100%', background: '#151A26' });
      DKP.desk(P.mid, { x: 170, y: hz + 260, w: 300 }); DKP.monitor(P.mid, { x: 170, y: hz - 30, s: 0.5 });
      DKP.desk(P.mid, { x: 910, y: hz + 260, w: 300 }); DKP.monitor(P.mid, { x: 910, y: hz - 30, s: 0.5 });
      for (var j = 0; j < 3; j++) DK.el(P.far, '', null, { position: 'absolute', left: px(120 + j * 320), top: '60px', width: '220px', height: '20px', borderRadius: '10px', background: 'rgba(var(--light-rgb),.85)', boxShadow: '0 0 50px rgba(var(--light-rgb),.8)' });
      light(P, 540, 70, 420, P.far);
    } else {   // audience: tiered seat rows, a crowd that reacts (P.crowdK 0..1), the front row in front of the cast
      DK.el(P.far, 'dkl-beam', null, { left: '160px', top: '-200px', width: '760px', height: px(hz + 600), clipPath: 'polygon(44% 0,56% 0,100% 100%,0 100%)' });
      light(P, 540, -120, 520, P.far);
      P.crowd = []; var R2 = DK.rng(21), HUES = ['#7CA8FF', '#FFB454', '#B58CFF', '#5ED6A8'];
      [[hz - 330, 0.55, 7], [hz - 120, 0.75, 6]].forEach(function (row, ri) {
        var y = row[0], s = row[1], n = row[2];
        for (var k = 0; k < n; k++) {
          var x = 120 + (840 / (n - 1)) * k + (R2() - 0.5) * 30, c = DK.el(P.far, '', null, { position: 'absolute', left: px(x), top: px(y), width: '0', height: '0', transform: 'scale(' + s + ')' });
          var arms = [-1, 1].map(function (sd) { return DK.el(c, '', null, { position: 'absolute', left: px(sd * 60 - 16), top: '-150px', width: '32px', height: '150px', borderRadius: '16px', background: '#2A3349', border: '2px solid rgba(255,255,255,.2)', transformOrigin: '50% 100%', boxSizing: 'border-box' }); });
          DK.el(c, '', null, { position: 'absolute', left: '-90px', top: '-110px', width: '180px', height: '170px', borderRadius: '70px 70px 20px 20px', background: 'linear-gradient(180deg,#2C3550,#151B29)', border: '2px solid rgba(255,255,255,.2)', borderTop: '6px solid ' + HUES[(k + ri) % 4], boxSizing: 'border-box' });
          var hd = DK.el(c, '', null, { position: 'absolute', left: '-56px', top: '-230px', width: '112px', height: '120px', borderRadius: '46%', background: 'linear-gradient(180deg,#C4CCDB,#8C96AC)', boxSizing: 'border-box' });
          DK.el(hd, '', null, { position: 'absolute', left: '18px', top: '36px', width: '82px', height: '62px', borderRadius: '30%', background: '#090D15' });
          [36, 66].forEach(function (ex) { DK.el(hd, '', null, { position: 'absolute', left: px(ex), top: '52px', width: '12px', height: '24px', borderRadius: '6px', background: 'var(--accent)', boxShadow: '0 0 10px var(--accent)' }); });
          P.crowd.push({ el: c, arms: arms, s: s, x: x, y: y, ph: R2() * 6 });
        }
        DKP.box(P.far, -300, y + 40, 1680, 120, { borderRadius: '20px', borderTop: '4px solid rgba(var(--light-rgb),.4)' });   // the seat backs of this row
      });
      floor(P, hz, 540, ['#1A2030', '#10141F']);
      var F = front(P);
      DKP.box(F, -200, hz + 470, 1480, 200, { borderRadius: '26px', borderTop: '5px solid rgba(var(--light-rgb),.5)' });   // front row seat backs, before the cast
      P.crowdK = 0;
      P.tick = function (t) {
        P.crowd.forEach(function (c) {
          var k = P.crowdK, j = k * Math.abs(Math.sin(t * 7 + c.ph)) * 30, a = k * (150 + 15 * Math.sin(t * 9 + c.ph));
          c.el.style.transform = 'translateY(' + (-j - 3 * Math.sin(t * 1.3 + c.ph)).toFixed(1) + 'px) scale(' + c.s + ')';
          c.arms[0].style.transform = 'rotate(' + (-a * 0.9) + 'deg)'; c.arms[1].style.transform = 'rotate(' + a * 0.9 + 'deg)';
          c.arms.forEach(function (m) { m.style.display = k > 0.05 ? 'block' : 'none'; });
        });
      };
    }
    soft(P, -200, 1680, 340, 600); soft(P, 940, 1700, 340, 600);
    return P;
  };

  PL.house = function (o) {
    o = o || {}; var hz = o.hz || 1250, tod = o.tod || 'night', P = DKL.place(o.name || 'house'); P.tod = tod; P.feet = hz + 330;
    sky(P.far, -700, -900, 2480, hz + 960, tod, 13, [880, 180]);
    [[-60, 0], [1120, 20]].forEach(function (t) { DKP.box(P.far, t[0] - 20, hz - 360, 40, 400, { borderRadius: '10px', background: 'linear-gradient(90deg,#3A2E22,#1E1812)' }); canopy(P.far, t[0], hz - 460, 140); });
    DK.el(P.far, 'dkp-s', null, { left: '150px', top: px(hz - 1000), width: '780px', height: '360px', borderRadius: '0', clipPath: 'polygon(50% 0,100% 100%,0 100%)', background: 'linear-gradient(180deg,#2C3550,#1A2131)' });
    var hs = DKP.box(P.far, 200, hz - 650, 680, 680, { borderRadius: '10px' });
    [[60, 120], [460, 120]].forEach(function (w) { var wi = DK.el(hs, '', null, { position: 'absolute', left: px(w[0]), top: px(w[1]), width: '160px', height: '190px', borderRadius: '12px', background: lit(tod), boxShadow: '0 0 70px rgba(255,196,107,.6)', border: '8px solid #2C3550' }); DK.el(wi, '', null, { position: 'absolute', left: '64px', top: '0', width: '8px', height: '100%', background: '#2C3550' }); });
    DK.el(hs, '', null, { position: 'absolute', left: '270px', top: '330px', width: '140px', height: '350px', borderRadius: '14px 14px 0 0', background: 'linear-gradient(180deg,#3E2C14,#24180A)', border: '4px solid rgba(255,196,107,.45)' });
    var lamp = DKP.box(hs, 430, 300, 50, 70, { borderRadius: '14px' }); DK.el(lamp, 'dkl-src', null, { left: '0', top: '10px', width: '50px', height: '50px' });
    floor(P, hz, 540, ['#1A2234', '#10151F']);
    for (var x = -40; x < 1140; x += 70) if (x < 330 || x > 750) DKP.box(P.mid, x, hz + 80, 34, 170, { borderRadius: '17px 17px 4px 4px' });
    DKP.box(P.mid, -60, hz + 130, 390, 26, { borderRadius: '8px' }); DKP.box(P.mid, 750, hz + 130, 400, 26, { borderRadius: '8px' });
    DKP.box(P.mid, 900, hz + 140, 70, 160, { borderRadius: '10px' }); DKP.box(P.mid, 870, hz + 60, 130, 90, { borderRadius: '45px 45px 10px 10px', borderTop: '6px solid #7CA8FF' });   // mailbox
    light(P, 655, hz - 300, 360, P.far);
    soft(P, -200, 1680, 340, 600); soft(P, 940, 1700, 340, 600);
    return P;
  };

  PL.shop = function (o) {
    o = o || {}; var hz = o.hz || 1250, tod = o.tod || 'day', kind = o.kind || 'shop', P = DKL.place(o.name || kind); P.tod = tod; P.feet = hz + 330;
    if (kind === 'bus') {
      wall(P, hz, '#0E131E', '#171F30');
      P.slide = DK.el(P.far, '', null, { position: 'absolute', left: '0', top: '0', width: '1080px', height: '1920px' });
      var band = sky(P.slide, -700, 260, 2480, 560, tod, 17, [700, 380]); P.city = DK.el(band, '', null, { position: 'absolute', left: '0', top: '0', width: '6000px', height: '560px' });
      for (var i = 0; i < 24; i++) DKP.tower(P.city, { x: 120 + i * 250, y: 560, w: 200, h: 220 + ((i * 97) % 260), seed: i + 3 });
      for (var k2 = 0; k2 < 4; k2++) DK.el(P.far, '', null, { position: 'absolute', left: px(-60 + k2 * 360), top: '240px', width: '40px', height: '600px', borderRadius: '14px', background: '#1D2332', border: '2px solid rgba(255,255,255,.14)' });
      DKP.box(P.far, -700, 820, 2480, 70, { borderRadius: '0' });
      floor(P, hz, 540, ['#1E2436', '#131827']);
      DKP.box(P.mid, 120, hz - 900, 30, 1200, { borderRadius: '15px', background: 'linear-gradient(90deg,#FFC46B,#B8743A)' }); DKP.box(P.mid, 930, hz - 900, 30, 1200, { borderRadius: '15px', background: 'linear-gradient(90deg,#FFC46B,#B8743A)' });
      DKP.box(P.mid, -60, hz - 920, 1200, 40, { borderRadius: '20px' });
      bench(P.mid, 760, hz + 150, 360); P.seat = { x: 760, y: hz + 150 };
      for (var j2 = 0; j2 < 3; j2++) DK.el(P.far, '', null, { position: 'absolute', left: px(140 + j2 * 320), top: '120px', width: '200px', height: '18px', borderRadius: '9px', background: 'rgba(var(--light-rgb),.85)', boxShadow: '0 0 50px rgba(var(--light-rgb),.8)' });
      light(P, 540, 120, 420, P.far);
      P.tick = function (t) { P.city.style.transform = 'translateX(' + (-((t * 520) % 3000)).toFixed(1) + 'px)'; P.slide.style.transform = 'translateY(' + (3 * Math.sin(t * 9)).toFixed(1) + 'px)'; };
    } else {
      wall(P, hz, '#0D111C', '#161D2E');
      DKP.shelf(P.far, { x: 260, y: 560, w: 420 }); DKP.shelf(P.far, { x: 260, y: 820, w: 420 }); DKP.shelf(P.far, { x: 820, y: 560, w: 420 }); DKP.shelf(P.far, { x: 820, y: 820, w: 420 });
      DK.el(P.far, '', o.sign || 'OPEN', { position: 'absolute', left: '390px', top: '180px', width: '300px', textAlign: 'center', font: '900 84px/1 Inter,sans-serif', color: 'var(--accent)', textShadow: '0 0 30px rgba(var(--accent-rgb),.8)', letterSpacing: '.06em' });
      [240, 540, 840].forEach(function (x) { DK.el(P.far, '', null, { position: 'absolute', left: px(x - 2), top: '-200px', width: '4px', height: '1000px', background: '#2C3550' }); var sh = DKP.box(P.far, x - 70, 780, 140, 80, { borderRadius: '70px 70px 12px 12px' }); DK.el(sh, 'dkl-src', null, { left: '30px', top: '50px', width: '80px', height: '60px' }); });
      floor(P, hz, 540, ['#1E2436', '#131827']);
      DKP.plant(P.mid, { x: 110, y: hz + 300, s: 0.9 });
      var F = front(P);
      var ct = DKP.box(F, 660, hz + 160, 480, 520, { borderRadius: '20px 20px 0 0', borderTop: '6px solid rgba(var(--accent-rgb),.7)' });
      DKP.monitor(ct, { x: 160, y: 0, s: 0.42 });
      light(P, 540, 820, 380, P.far);
    }
    soft(P, -200, 1680, 340, 600); soft(P, 940, 1700, 340, 600);
    return P;
  };
})();
