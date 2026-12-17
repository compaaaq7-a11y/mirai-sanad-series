// =====================================================================
//  sets/places.js: the STORY PLACES of the doodle film (12-11). Load after sets/scenes.js. Each place is one call that draws a
//  whole lit set around a world x in 3+ depth layers, tall enough for 9:16 (sky or wall filled to the top: clouds, towers,
//  shelves, garlands, never an empty band), and returns the near foreground to draw OVER the cast.
//    PLACES[name](cx, o) → { fg(), light }      o = { grade, hero (x to keep the foreground off) }
//    home   living room: window, shelves, lamp, sofa, rug, garland, ceiling lamp           (light: the floor lamp / window)
//    street houses, far towers, lamp post, wires, bunting, kerb, post box                    (light: the sun or the lamp post)
//    park   hills, big trees, bench, pond with ripples, flower beds, birds                   (light: the sun / moon)
//    school classroom: blackboard, desks, noticeboard, clock, paper chain                    (light: the tall windows)
//    night  night street: moon, stars, lit windows, lamp post pool of light, cat-flap door   (light: the lamp post)
//    shop   bakery: awning, counter, bread shelves, the bread basket, till, hanging sign     (light: the pendant lamps)
//    bus    inside a city bus: seats, poles, windows with the city sliding past             (light: the windows)
//  Time of day = the grade (engine/look.js GRADES): TIME_GRADE maps morning · day · dusk · night, moods cold · warm · gold · tense.
//  Layers: far 0.35-0.6 (sky, towers, back wall) · mid 0.8 (houses, furniture against the wall) · 1 (floor, props) · near 1.4 (fg()).
// =====================================================================
const TIME_GRADE = { morning: 'dawn', day: 'day', dusk: 'dusk', night: 'night', cold: 'rain', warm: 'cosy', gold: 'golden', tense: 'dusk' };
const PL = (fn) => unmeasured(fn);   // a place is backdrop: it may bleed past every edge; only the cast and story props are measured

// ---- extra props for the places (same pen, same markers)
function birds(x, y, n = 3, k = 0) { for (let i = 0; i < n; i++) { const bx = x + i * 70 + Math.sin(TT * 1.5 + i) * 20 + TT * 30, by = y + (i % 2) * 40 + Math.sin(TT * 3 + i) * 8, f = Math.sin(TT * 9 + i) * 10;
  ink(splineP([[bx - 26, by - f], [bx - 10, by - 4], [bx, by + 4], [bx + 10, by - 4], [bx + 26, by - f]]), { w: 5, seed: k + i, dbl: false }); } }
function bunting(x0, x1, y, k = 0) { const n = Math.round((x1 - x0) / 80), sag = (i) => Math.sin(i / n * Math.PI) * 60;
  ink(splineP([[x0, y], [(x0 + x1) / 2, y + 60], [x1, y]]), { w: 4, seed: k + 1, dbl: false });
  for (let i = 1; i < n; i++) { const x = x0 + i * 80, yy = y + sag(i), sw = Math.sin(TT * 2.5 + i) * 6; shape([[x - 26, yy], [x + 26, yy], [x + sw, yy + 56], [x - 26, yy]], { c: [PAL.coral, PAL.mustard, PAL.teal, PAL.lilac][i % 4], seed: k + i, hatch: false, w: 4 }); } }
function tower(x, y, w, h, c, k = 0, lit = false) { fillLoose(rectP(x - w / 2, y - h, w, h), { c, seed: k, hatch: false, a: 1, mult: false, off: [0, 0] });
  for (let r = 0; r < Math.floor(h / 90) - 1; r++) for (let q = 0; q < Math.floor(w / 60); q++) fillLoose(rectP(x - w / 2 + 18 + q * 60, y - h + 30 + r * 90, 28, 40), { c: lit && hash(r * 7 + q + k) > 0.4 ? PAL.glow : PAL.white, hatch: false, seed: r * 3 + q, off: [1, 1], a: lit ? 0.95 : 0.6, mult: false }); }
function ceilingLamp(x, y, len = 260, on = true) { ink([[x, y - len - 600], [x, y - 40]], { w: 5, seed: 201, dbl: false }); if (on) glow(x, y, 220, '255,214,140', 0.6);
  shape([[x - 70, y], [x - 30, y - 60], [x + 30, y - 60], [x + 70, y], [x - 70, y]], { c: PAL.mustard, seed: 202, hc: PAL.coral, w: 6 }); }
function sofa(x, y, c = PAL.coral) { shape(rectP(x - 220, y - 230, 440, 120), { c, seed: 211, hc: PAL.mustard, w: 6 }); shape(rectP(x - 250, y - 130, 500, 110), { c, seed: 212, hc: PAL.mustard, w: 6 });
  [-1, 1].forEach((d, i) => shape(rectP(x + d * 250 - 30, y - 170, 60, 150), { c, seed: 213 + i, hatch: false, w: 6 })); [-1, 1].forEach((d, i) => ink([[x + d * 200, y - 20], [x + d * 200, y]], { w: 8, seed: 215 + i, dbl: false })); }
function garland(x0, x1, y, k = 0) { ink(splineP([[x0, y], [(x0 + x1) / 2, y + 70], [x1, y]]), { w: 4, seed: k, dbl: false }); for (let i = 1; i < 9; i++) { const x = lerp(x0, x1, i / 9), yy = y + Math.sin(i / 9 * Math.PI) * 70 + 14; if (LOOK && /night|cosy|dusk/.test(LOOK.grade)) glow(x, yy, 40, '255,224,138', 0.6); fillLoose(ellP(x, yy, 11, 14, 10), { c: [PAL.glow, PAL.coral, PAL.mint][i % 3], hatch: false, seed: i, off: [1, 1], a: 1 }); ink(ellP(x, yy, 11, 14, 10), { w: 3, seed: k + i, dbl: false }); } }
function bench(x, y) { [-1, 1].forEach((d, i) => ink([[x + d * 150, y], [x + d * 150, y - 100]], { w: 10, seed: 221 + i, dbl: false })); shape(rectP(x - 190, y - 110, 380, 24), { c: '#C98F5E', seed: 223, hatch: false, w: 5 }); shape(rectP(x - 190, y - 220, 380, 22), { c: '#C98F5E', seed: 224, hatch: false, w: 5 }); shape(rectP(x - 190, y - 170, 380, 22), { c: '#C98F5E', seed: 225, hatch: false, w: 5 }); }
function pond(x, y, w = 420) { const p = ellP(x, y + 40, w / 2, 46, 30); fillLoose(p, { c: gradeOf().sky, seed: 231, hc: PAL.teal, a: 0.95 }); ink(p, { w: 6, seed: 232 });
  for (let i = 0; i < 3; i++) { const r = ((TT * 0.6 + i / 3) % 1); ink(ellP(x - 60 + i * 50, y + 40, 20 + r * 70, 5 + r * 14, 20), { c: PAL.white, w: 4, seed: 233 + i, dbl: false, a: 1 - r }); } }
function blackboard(x, y, w = 620, h = 330, txt = 'a b c') { shape(rectP(x - w / 2 - 18, y - h - 18, w + 36, h + 36), { c: '#C98F5E', seed: 241, hatch: false, w: 6 }); fillLoose(rectP(x - w / 2, y - h, w, h), { c: '#2F5A4E', seed: 242, hatch: false, a: 1, mult: false, off: [0, 0] }); ink(rectP(x - w / 2, y - h, w, h), { w: 5, seed: 243 });
  ctx.save(); ctx.font = `700 74px ${HAND}`; ctx.fillStyle = 'rgba(255,252,244,0.9)'; ctx.textAlign = 'center'; ctx.fillText(txt, x, y - h * 0.55); ctx.restore();
  ink(splineP([[x - w * 0.35, y - h * 0.3], [x - w * 0.1, y - h * 0.22], [x + w * 0.2, y - h * 0.33]]), { c: PAL.white, w: 5, seed: 244, dbl: false, a: 0.8 }); sparkle(x + w * 0.32, y - h * 0.25, 22, { c: PAL.white, w: 5, seed: 245 }); }
function desk(x, y, c = PAL.mustard) { [-1, 1].forEach((d, i) => ink([[x + d * 90, y], [x + d * 90, y - 150]], { w: 9, seed: 251 + i, dbl: false })); shape(rectP(x - 120, y - 170, 240, 26), { c, seed: 253, hatch: false, w: 5 }); shape(rectP(x - 40, y - 200, 70, 30), { c: PAL.white, seed: 254, hatch: false, w: 4 }); }
function noticeboard(x, y) { shape(rectP(x - 160, y - 220, 320, 220), { c: '#D9A473', seed: 261, hc: '#9C6A44', w: 6 }); [[x - 90, y - 150, PAL.white], [x + 40, y - 170, PAL.mint], [x - 20, y - 80, PAL.glow], [x + 100, y - 70, PAL.blush]].forEach(([px, py, c], i) => { shape(rectP(px - 44, py - 40, 88, 80), { c, seed: 262 + i, hatch: false, w: 4 }); fillLoose(ellP(px, py - 36, 8, 8, 8), { c: PAL.coral, hatch: false, seed: i }); }); }
function wallClock(x, y) { shape(ellP(x, y, 60, 60, 26), { c: PAL.white, seed: 271, hatch: false, w: 7 }); const a = TT * 0.8; ink([[x, y], [x + Math.sin(a) * 44, y - Math.cos(a) * 44]], { w: 5, seed: 272, dbl: false }); ink([[x, y], [x + Math.sin(a / 12 + 1) * 28, y - Math.cos(a / 12 + 1) * 28]], { w: 7, seed: 273, dbl: false }); }
function awning(x, y, w = 760) { const n = 8, sw = w / n; for (let i = 0; i < n; i++) shape([[x - w / 2 + i * sw, y], [x - w / 2 + (i + 1) * sw, y], [x - w / 2 + (i + 1) * sw, y + 90], [x - w / 2 + (i + 0.5) * sw, y + 120], [x - w / 2 + i * sw, y + 90], [x - w / 2 + i * sw, y]], { c: i % 2 ? PAL.white : PAL.coral, seed: 281 + i, hatch: false, w: 5 }); }
function breadShelf(x, y, w = 520) { for (let r = 0; r < 3; r++) { const yy = y - r * 150; shape(rectP(x - w / 2, yy, w, 18), { c: '#C98F5E', seed: 291 + r, hatch: false, w: 5 });
  for (let i = 0; i < 4; i++) { const bx = x - w / 2 + 70 + i * 125; shape(ellP(bx, yy - 34, 52, 32, 18), { c: '#E2A35E', seed: 295 + r * 4 + i, hc: '#9C6A44', w: 5 }); for (let j = 0; j < 3; j++) ink([[bx - 26 + j * 22, yy - 52], [bx - 14 + j * 22, yy - 20]], { w: 4, seed: 300 + j, dbl: false, a: 0.7 }); } } }
function counter(x, y, w = 560) { shape(rectP(x - w / 2, y - 200, w, 200), { c: PAL.teal, seed: 311, hc: PAL.night, w: 6, gap: 40 }); shape(rectP(x - w / 2 - 20, y - 220, w + 40, 26), { c: '#C98F5E', seed: 312, hatch: false, w: 6 });
  shape(rectP(x + w / 2 - 150, y - 300, 110, 80), { c: PAL.lilac, seed: 313, hatch: false, w: 5 }); shape(ellP(x - w / 2 + 120, y - 262, 80, 40, 18), { c: '#D9A473', seed: 314, hc: '#9C6A44', w: 5 }); }
function hangSign(x, y, txt) { ink([[x - 70, y - 80], [x - 70, y]], { w: 4, seed: 321, dbl: false }); ink([[x + 70, y - 80], [x + 70, y]], { w: 4, seed: 322, dbl: false }); shape(rectP(x - 130, y, 260, 90), { c: PAL.white, seed: 323, hatch: false, w: 6 });
  ctx.save(); ctx.font = `700 60px ${HAND}`; ctx.fillStyle = PAL.coral; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(txt, x, y + 47); ctx.restore(); }
function postBox(x, y) { shape(splineP([[x - 50, y], [x - 50, y - 160], [x, y - 200], [x + 50, y - 160], [x + 50, y], [x - 50, y]], 4), { c: PAL.coral, seed: 331, hc: PAL.ink, w: 6 }); shape(rectP(x - 30, y - 140, 60, 14), { c: PAL.ink, seed: 332, hatch: false, w: 3 }); }
function stars(x0, x1, y0, y1, n = 14) { for (let i = 0; i < n; i++) twinkle(lerp(x0, x1, hash(i * 3.3)), lerp(y0, y1, hash(i * 5.1)), 18 + hash(i) * 10, i); }
function skyFill(cx, grade, y0 = -900, y1 = 600) {   // the sky to the top of any 9:16 frame: wash, clouds in 3 tiers, birds or stars
  const G = GRADES[grade] || GRADES.day, night = grade === 'night';
  wash(cx - 1800, y0 - 400, 3600, y1 - y0 + 900, G.sky, 3, 0.9, true);
  [[-700, -380, 1.0], [-150, -480, 0.8], [520, -330, 0.9], [-420, -120, 0.7], [300, -40, 0.75], [900, -220, 0.8], [-900, 60, 0.7]].forEach(([dx, y, s]) => cloud(cx + dx, y, s, { c: night ? PAL.lilac : grade === 'golden' || grade === 'dawn' ? '#FFE3C2' : PAL.white }));
  if (night) stars(cx - 1000, cx + 1000, -500, 300, 22); else birds(cx - 300, -200, 3, 11);
}

const PLACES = {
  home(cx, o = {}) {
    const grade = o.grade || 'cosy', F = FLOOR; look({ grade }); let L = [cx + 520, F - 400];
    layer(0.6, () => PL(() => {
      wash(cx - 1600, -1200, 3200, F + 1200, '#F7DEB4', 2, 0.8, true);
      for (let x = cx - 1600; x < cx + 1600; x += 110) ink([[x, -1100], [x + 8, F - 10]], { c: PAL.paperD, w: 6, seed: x * 0.01, dbl: false, a: 0.8 });
      windowP(cx - 330, F - 330, 320, 380); picture(cx + 120, F - 560, 200, 150); picture(cx - 700, F - 520, 150, 190); shelf(cx + 400, F - 430, 300); shelf(cx + 380, F - 700, 260); shelf(cx - 780, F - 760, 280);
      garland(cx - 900, cx + 900, -260, 401); picture(cx - 260, -80, 160, 120); wallClock(cx + 700, -40); shelf(cx + 160, -220, 300);
      ink([[cx - 1600, F - 60], [cx + 1600, F - 60]], { w: 7, seed: 130, dbl: false });
    }));
    layer(0.85, () => PL(() => { sofa(cx - 620, F - 30); plant(cx - 980, F - 10, 1.1); }));
    PL(() => {
      fillLoose([[cx - 1700, F - 60], [cx + 1700, F - 60], [cx + 1700, F + 1200], [cx - 1700, F + 1200]], { c: '#D9A473', seed: 131, hc: '#9C6A44', gap: 38, a: 0.9 });
      for (let k = 0; k < 7; k++) ink([[cx - 1700, F - 20 + k * 60], [cx + 1700, F - 20 + k * 60]], { c: '#9C6A44', w: 4, seed: 132 + k, dbl: false, a: 0.6 });
      rug(o.hero ?? cx, F); L = lampFloor(cx + 620, F + 10); ceilingLamp(cx - 60, -300, 0, /cosy|night|dusk/.test(grade));
    });
    look({ grade, light: L, beams: 0.5 });
    return { light: L, fg: () => nearFG(o.hero ?? cx, 'leaf') };
  },
  street(cx, o = {}) {
    const grade = o.grade || 'day', F = FLOOR, lit = /dusk|night|rain/.test(grade); look({ grade }); let L = [cx + 600, -300];
    layer(0.35, () => PL(() => { skyFill(cx, grade); if (/day|golden|dawn/.test(grade)) sun(cx + 380, -560, 80);
      [[-900, 260, 1050], [-600, 200, 1300], [-300, 240, 900], [80, 220, 1250], [420, 260, 1000], [760, 200, 1350], [1050, 240, 950]].forEach(([dx, w, h], i) => tower(cx + dx, F - 60, w, h, lit ? '#B7B4D4' : '#CFE0EA', i, lit)); }));
    layer(0.75, () => PL(() => { [[-820, PAL.coral], [-430, PAL.mustard], [-40, PAL.sky], [350, PAL.blush], [740, PAL.mint]].forEach(([dx, c], i) => house(cx + dx, F - 70, 330, 300 + (i % 2) * 70, c, i));
      bunting(cx - 900, cx + 900, -60, 501); ink(splineP([[cx - 1200, -160], [cx, -90], [cx + 1200, -170]]), { w: 4, seed: 502, dbl: false }); }));
    PL(() => {
      fillLoose([[cx - 1700, F - 70], [cx + 1700, F - 70], [cx + 1700, F + 1200], [cx - 1700, F + 1200]], { c: PAL.paperD, seed: 140, hatch: false, a: 0.95 });
      ink([[cx - 1700, F - 70], [cx + 1700, F - 70]], { w: 7, seed: 141, dbl: false });
      for (let x = cx - 1700; x < cx + 1700; x += 150) ink([[x, F - 70], [x - 60, F + 300]], { c: PAL.pencil, w: 3, seed: x * 0.1, dbl: false, a: 0.5 });
      fillLoose([[cx - 1700, F + 210], [cx + 1700, F + 210], [cx + 1700, F + 1200], [cx - 1700, F + 1200]], { c: '#9FA6B8', seed: 143, hc: PAL.pencil, a: 0.8 }); ink([[cx - 1700, F + 210], [cx + 1700, F + 210]], { w: 7, seed: 144, dbl: false });   // kerb + road
      for (let x = cx - 1600; x < cx + 1600; x += 260) ink([[x, F + 330], [x + 120, F + 330]], { c: PAL.white, w: 12, seed: x, dbl: false });
      L = lampPost(cx + 470, F - 60); postBox(cx - 520, F - 60); bush(cx - 860, F - 60);
    });
    look({ grade, light: lit ? L : [cx + 380, -560], beams: 0.5 });
    return { light: L, fg: () => nearFG(o.hero ?? cx, 'bush') };
  },
  park(cx, o = {}) {
    const grade = o.grade || 'day', F = FLOOR, nightish = /night|dusk/.test(grade); look({ grade }); const L = [cx + 420, -520];
    layer(0.35, () => PL(() => { skyFill(cx, grade); if (nightish) moon(L[0], L[1], 70); else sun(L[0], L[1], 80); }));
    layer(0.55, () => PL(() => { hill(cx - 700, F - 40, 1500, 420, '#B9DFC4', 0); hill(cx + 500, F - 30, 1700, 520, '#A8D6BB', 1); hill(cx + 1300, F - 40, 1400, 380, '#B9DFC4', 2); [[-900, 1.1], [-450, 0.9], [860, 1.0]].forEach(([dx, s]) => tree(cx + dx, F - 120, s, { c: PAL.mint })); }));
    layer(0.8, () => PL(() => { tree(cx - 620, F - 40, 1.9, { c: PAL.teal }); tree(cx + 640, F - 40, 2.1, { c: '#3F9A86' }); fence(cx - 1100, cx - 760, F - 40); fence(cx + 900, cx + 1300, F - 40); }));
    PL(() => {
      fillLoose([[cx - 1700, F - 50], [cx + 1700, F - 50], [cx + 1700, F + 1200], [cx - 1700, F + 1200]], { c: (GRADES[grade] || GRADES.day).ground, seed: 151, hc: PAL.teal, gap: 32, a: 0.9 }); ink([[cx - 1700, F - 50], [cx + 1700, F - 50]], { w: 7, seed: 152, dbl: false });
      for (let x = cx - 1500; x < cx + 1500; x += 90) if (Math.abs(x - (o.hero ?? cx)) > 140) tuft(x + hash(x) * 40, F + 20 + hash(x * 2) * 220, 1 + hash(x * 3) * 0.6);
      [[-380, 0], [300, 1], [-760, 2], [780, 3]].forEach(([dx, k]) => flower(cx + dx, F + 80 + (k % 2) * 120, 1.7, [PAL.coral, PAL.lilac, PAL.mustard, PAL.coral][k]));
      bench(cx + 380, F - 30); pond(cx - 420, F + 120, 380); if (nightish) [[-200, 'f'], [200, 'g']].forEach(() => {});
    });
    look({ grade, light: L, beams: 0.6 });
    if (nightish) air('fireflies', { n: 26 });
    return { light: L, fg: () => nearFG(o.hero ?? cx, 'grass') };
  },
  school(cx, o = {}) {
    const grade = o.grade || 'day', F = FLOOR; look({ grade }); const L = [cx - 620, F - 600];
    layer(0.6, () => PL(() => {
      wash(cx - 1600, -1200, 3200, F + 1200, '#E3EDD9', 2, 0.85, true);
      for (let x = cx - 1600; x < cx + 1600; x += 220) ink([[x, -1100], [x, F - 60]], { c: PAL.paperD, w: 5, seed: x * 0.02, dbl: false, a: 0.7 });
      windowP(cx - 640, F - 300, 260, 520); windowP(cx + 760, F - 300, 260, 520);
      blackboard(cx, F - 330, 640, 330, '1 + 1 = 2'); noticeboard(cx + 420, F - 520); wallClock(cx - 270, F - 820);
      garland(cx - 900, cx + 900, -320, 411); bunting(cx - 700, cx + 700, -40, 412);
      ink([[cx - 1600, F - 60], [cx + 1600, F - 60]], { w: 7, seed: 160, dbl: false });
    }));
    PL(() => {
      fillLoose([[cx - 1700, F - 60], [cx + 1700, F - 60], [cx + 1700, F + 1200], [cx - 1700, F + 1200]], { c: '#B9C7D6', seed: 161, hc: PAL.pencil, gap: 46, a: 0.9 });
      for (let x = cx - 1700; x < cx + 1700; x += 140) ink([[x, F - 60], [x - 90, F + 600]], { c: PAL.pencil, w: 3, seed: x * 0.1, dbl: false, a: 0.45 });
      desk(cx - 560, F - 10, PAL.mustard); desk(cx + 560, F - 10, PAL.coral); plant(cx + 980, F + 10, 1.1);
    });
    look({ grade, light: L, beams: 0.8 });
    return { light: L, fg: () => nearFG(o.hero ?? cx, 'leaf') };
  },
  night(cx, o = {}) {
    const grade = o.grade || 'night', F = FLOOR; look({ grade }); let L = [cx + 300, F - 560];
    layer(0.35, () => PL(() => { skyFill(cx, 'night'); moon(cx - 360, -520, 80); [[-900, 260, 1150], [-560, 220, 1350], [-200, 260, 950], [200, 220, 1300], [560, 260, 1050], [920, 220, 1250]].forEach(([dx, w, h], i) => tower(cx + dx, F - 60, w, h, '#4C5488', i + 20, true)); }));
    layer(0.75, () => PL(() => { [[-760, PAL.lilac], [-360, PAL.teal], [420, PAL.coral], [820, PAL.mustard]].forEach(([dx, c], i) => house(cx + dx, F - 70, 330, 320 + (i % 2) * 60, c, i + 4)); garland(cx - 600, cx + 600, -120, 421); }));
    PL(() => {
      fillLoose([[cx - 1700, F - 70], [cx + 1700, F - 70], [cx + 1700, F + 1200], [cx - 1700, F + 1200]], { c: '#7E86A8', seed: 170, hatch: false, a: 0.95 });
      ink([[cx - 1700, F - 70], [cx + 1700, F - 70]], { w: 7, seed: 171, dbl: false });
      for (let x = cx - 1700; x < cx + 1700; x += 150) ink([[x, F - 70], [x - 60, F + 300]], { c: PAL.night, w: 3, seed: x * 0.1, dbl: false, a: 0.5 });
      L = lampPost(cx + 210, F - 60); glow(cx + 300, F + 40, 380, '255,224,138', 0.45);   // the pool of light on the pavement
      postBox(cx - 620, F - 60); bush(cx + 820, F - 60);
    });
    look({ grade, light: L, beams: 0.6 });
    air('fireflies', { n: 18 });
    return { light: L, fg: () => nearFG(o.hero ?? cx, 'bush') };
  },
  shop(cx, o = {}) {
    const grade = o.grade || 'cosy', F = FLOOR; look({ grade }); const L = [cx + 100, F - 640];
    layer(0.6, () => PL(() => {
      wash(cx - 1600, -1200, 3200, F + 1200, '#F6D9C8', 2, 0.85, true);
      for (let x = cx - 1600; x < cx + 1600; x += 90) ink([[x, -1100], [x, F - 60]], { c: '#EBC3AE', w: 10, seed: x * 0.02, dbl: false, a: 0.6 });
      breadShelf(cx - 420, F - 330, 520); breadShelf(cx + 470, F - 330, 520); awning(cx, -180, 1400); hangSign(cx, 60, 'BAKERY');   // 12-13: hung low, below the caption band (was half under it)
      [[-560, F - 860], [520, F - 860]].forEach(([dx, y]) => ceilingLamp(cx + dx, y, 0, true));
      ink([[cx - 1600, F - 60], [cx + 1600, F - 60]], { w: 7, seed: 180, dbl: false });
    }));
    PL(() => {
      fillLoose([[cx - 1700, F - 60], [cx + 1700, F - 60], [cx + 1700, F + 1200], [cx - 1700, F + 1200]], { c: PAL.white, seed: 181, hatch: false, a: 0.95 });
      for (let x = cx - 1700, i = 0; x < cx + 1700; x += 110, i++) for (let r = 0; r < 6; r++) if ((i + r) % 2) fillLoose(rectP(x - r * 30, F - 50 + r * 90, 110, 90), { c: PAL.coral, hatch: false, a: 0.35, seed: i * 7 + r, off: [0, 0] });   // tiled floor
      counter(cx + 560, F + 10, 520);
    });
    look({ grade, light: L, beams: 0.5 });
    air('motes', { n: 30 });
    return { light: L, fg: () => nearFG(o.hero ?? cx, 'leaf') };
  },
  bus(cx, o = {}) {
    const grade = o.grade || 'day', F = FLOOR; look({ grade }); const L = [cx, F - 700];
    layer(0.3, () => PL(() => { skyFill(cx, grade); const off = (TT * 500) % 600; for (let i = -4; i < 6; i++) tower(cx + i * 300 - off, F - 280, 220, 500 + (i * 137 % 300), '#CFE0EA', i + 40, /night|dusk/.test(grade)); }));
    layer(0.9, () => PL(() => {
      fillLoose([[cx - 1700, -1200], [cx + 1700, -1200], [cx + 1700, F - 640], [cx - 1700, F - 640]], { c: PAL.mustard, seed: 190, hc: PAL.coral, a: 0.95 });
      fillLoose([[cx - 1700, F - 290], [cx + 1700, F - 290], [cx + 1700, F], [cx - 1700, F]], { c: PAL.mustard, seed: 191, hc: PAL.coral, a: 0.95 });
      for (let x = cx - 1500; x < cx + 1500; x += 420) { ink(rectP(x, F - 640, 360, 350), { w: 9, seed: x * 0.01 }); ink([[x + 180, F - 640], [x + 180, F - 290]], { w: 6, seed: 192, dbl: false }); }
      for (let x = cx - 1350; x < cx + 1500; x += 840) ink([[x, -1100], [x, F]], { c: PAL.faint, w: 14, seed: 193, dbl: false });
      for (let x = cx - 1500; x < cx + 1500; x += 140) ink([[x, F - 760], [x, F - 690], [x + 20, F - 690]], { w: 4, seed: 194, dbl: false });   // hand straps
    }));
    PL(() => {
      fillLoose([[cx - 1700, F - 40], [cx + 1700, F - 40], [cx + 1700, F + 1200], [cx - 1700, F + 1200]], { c: '#8E95A8', seed: 195, hc: PAL.pencil, a: 0.9 });
      [-620, 620].forEach((dx, i) => { shape(rectP(cx + dx - 160, F - 230, 320, 60), { c: PAL.teal, seed: 196 + i, hatch: false, w: 6 }); shape(rectP(cx + dx - 160, F - 420, 50, 230), { c: PAL.teal, seed: 198 + i, hatch: false, w: 6 }); ink([[cx + dx, F - 170], [cx + dx, F - 40]], { w: 10, seed: 199, dbl: false }); });
    });
    look({ grade, light: L, beams: 0.4 });
    return { light: L, fg: () => {} };
  },
};
