/* characters/people.js: the dark-keynote STORY CAST. Posable people in the kit's surface language: navy raised bodies with a
   2 px hairline and a top highlight, light heads and hands, a dark glass visor face whose eyes and mouth are drawn in light
   (the same screen face as the app hero in cast.js), one category hue per person on collar / scarf / buttons / hood.
   Classic script after engine/dk.js (+ engine/dk-v.js + engine/safe.js in 9:16). Pure function of t: call draw() every frame.
     var kid = DK.person(parent, { kind: 'child' | 'woman' | 'man' | 'elder', name, seed })
     kid.draw({ x, y, s, dir, act, u, emo, talk, role, v, seatH, hold })
       x, y   feet in stage px (y = the floor line)       s    scale (1: man 766 px tall, woman 724, elder 688, child 512)
       dir    1 faces right, -1 faces left                 u    seconds into the act (drives the motion)
       act    'idle' 'walk' 'run' 'sit' 'fall' 'lie' 'getup' 'talk' 'point' 'wave' 'hug' 'hugdown' 'hold' 'cheer' 'slump' 'reach' 'kneel'
              or a sequence 'walk>sit@1.2' / [['walk',0],['sit',1.2]]: each switch blends over 0.35 s (no pops)
       emo    'calm' 'happy' 'sad' (tears) 'angry' 'surprised' 'scared' 'laughing': face + body overlay
       talk   1 = mouth shapes run (also on by itself in act 'talk'); a number 0..1 = mouth open now (from word timings)
       role   'hero' | 'extra' | null: what the layout guard measures (engine/safe.js); hero also tracks its face
       v      travel speed in stage px/s (walk / run stride follows it, so feet never slide)
       seatH  seat top height above the floor in stage px (act 'sit'); default the shin length
       hold   { arm: 0 back | 1 front, ang: forward degrees } (act 'hold'; engine/story.js computes it from the partner)
     kid.H, kid.dims    standing height and body sizes (local px, s 1)       kid.el   root element (rim light goes here)
     DK.PEOPLE          the four designs (edit a colour here, never per shot: one fixed design in every shot)
   Motion: every act eases with anticipation, overshoot (a damped spring) and overlap (elbows, head, skirt and hair lag the
   bigger part), walk / run cycles bob and swing opposite arms; the body squashes on landings. */
(function () {
  var PEOPLE = (DK.PEOPLE = {
    man:   { leg: [178, 168], torso: 250, tw: 186, hw: 150, hh: 162, limb: 52, arm: [148, 136], tone: '#7CA8FF', hair: 'short', cloth: ['#2E3A58', '#1C2436'], pants: '#161C2B' },
    woman: { leg: [170, 160], torso: 230, tw: 160, hw: 142, hh: 156, limb: 44, arm: [138, 126], tone: '#B58CFF', hair: 'long', dress: true, cloth: ['#3A3460', '#211D3A'], pants: '#1A1830' },
    elder: { leg: [156, 148], torso: 222, tw: 176, hw: 142, hh: 154, limb: 46, arm: [132, 124], tone: '#FFB454', hair: 'white', stoop: 9, cane: true, glasses: true, cloth: ['#3D3A3F', '#24222A'], pants: '#1B1D26' },
    child: { leg: [104, 98], torso: 156, tw: 128, hw: 140, hh: 150, limb: 38, arm: [92, 84], tone: '#5ED6A8', hair: 'puffs', pack: true, cloth: ['#24504A', '#173430'], pants: '#162030' },
  });
  var R = Math.PI / 180, cl = function (v, a, b) { return v < a ? a : v > b ? b : v; };
  var io = function (k) { k = cl(k, 0, 1); return k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2; };
  var spr = function (x) { return x <= 0 ? 0 : 1 - Math.exp(-7 * x) * Math.cos(11 * x); };   // anticipation-free spring: overshoot, settle
  var lerp = function (a, b, k) { return a + (b - a) * k; };
  var px = function (v) { return v.toFixed(1) + 'px'; };
  var SURF = function (c) { return 'linear-gradient(180deg,rgba(255,255,255,.14),rgba(255,255,255,0) 40%),linear-gradient(180deg,' + c[0] + ',' + c[1] + ')'; };
  var EDGE = '2px solid rgba(255,255,255,.22)', SKIN = 'linear-gradient(180deg,#D5DCE8,#98A3B8)';
  var EYE = { calm: 'var(--accent)', happy: 'var(--accent)', laughing: 'var(--accent)', sad: '#8DB6FF', angry: '#FF5C6C', surprised: '#F2F5FA', scared: '#BFD3FF' };

  function base() { return { dx: 0, dy: 0, rot: 0, lean: 0, head: 0, sh: [4, -4], el: [10, 10], hip: [0, 0], kn: [0, 0], sq: 1, point: 0 }; }
  function idle(p, u) {
    p.lean += 1.2 * Math.sin(u * 0.9); p.head += 1.6 * Math.sin(u * 0.9 - 0.6);
    p.sh[0] += 2.2 * Math.sin(u * 1.3 - 0.5); p.sh[1] += 2.2 * Math.sin(u * 1.3 - 0.9);
    p.el[0] += 3 * Math.sin(u * 1.3 - 1.0); p.el[1] += 3 * Math.sin(u * 1.3 - 1.4); p.sq = 1 + 0.012 * Math.sin(u * 2 * Math.PI / 3.2);
    return p;
  }
  // one act -> pose (angles in degrees, + = forward for arms / legs / lean / head nod, rot = whole body around the feet)
  function act(name, u, D, o) {
    var p = base(), L = D.leg[0] + D.leg[1], ph, A, k;
    switch (name) {
      case 'walk': {
        var T = 1.05; ph = 2 * Math.PI * u / T; A = cl(Math.asin(cl((o.v || 0) * T / 4 / L, 0, 0.5)) / R, 8, 24);
        p.hip = [A * Math.sin(ph), -A * Math.sin(ph)]; p.kn = [6 + 34 * Math.max(0, Math.cos(ph)), 6 + 34 * Math.max(0, -Math.cos(ph))];
        p.sh = [-0.9 * A * Math.sin(ph - 0.25), 0.9 * A * Math.sin(ph - 0.25)]; p.el = [12 + 18 * Math.max(0, p.sh[0] / A), 12 + 18 * Math.max(0, p.sh[1] / A)];
        p.dy = 9 * Math.abs(Math.sin(ph)) - 3; p.lean = 4; p.head = -2 + 2 * Math.sin(2 * ph - 0.5); return p;
      }
      case 'run': {
        var T2 = 0.62; ph = 2 * Math.PI * u / T2; A = cl(Math.asin(cl((o.v || 0) * T2 / 4 / L, 0, 0.7)) / R, 26, 40);
        p.hip = [8 + A * Math.sin(ph), 8 - A * Math.sin(ph)]; p.kn = [20 + 75 * Math.max(0, Math.cos(ph)), 20 + 75 * Math.max(0, -Math.cos(ph))];
        p.sh = [-1.1 * A * Math.sin(ph - 0.3), 1.1 * A * Math.sin(ph - 0.3)]; p.el = [85 + 10 * Math.sin(ph), 85 - 10 * Math.sin(ph)];
        p.dy = 8 - 22 * Math.abs(Math.cos(ph)); p.lean = 14; p.head = -6 + 2 * Math.sin(2 * ph); return p;
      }
      case 'sit': {
        idle(p, u); var sH = o.seatH || D.leg[1] + 10, f = Math.acos(cl(sH / D.leg[1], 0.2, 1)) / R;
        p.hip = [84, 80]; p.kn = [84 - f, 80 - f]; p.dy = L - sH; p.lean += 2; p.sh = [22, 28]; p.el = [42, 48]; p.sit = 1; return p;
      }
      case 'kneel': { idle(p, u); p.hip = [80, -10]; p.kn = [80, 100]; p.dy = D.leg[1] * 0.98; p.lean += 6; p.sh = [20, 24]; p.el = [20, 24]; return p; }
      case 'fall': {
        if (u < 0.25) { k = io(u / 0.25); p.lean = 15 * k; p.sh = [120 * k, -60 * k]; p.el = [30, 30]; p.hip = [-10 * k, 20 * k]; p.dx = 16 * k; return p; }
        k = cl((u - 0.25) / 0.35, 0, 1); var g = k * k, land = u > 0.6 ? Math.exp(-9 * (u - 0.6)) * Math.sin((u - 0.6) * 30) : 0;
        p.rot = 84 * g + 4 * land; p.lean = 15 * (1 - g) + 6 * land; p.sh = [lerp(120, 165, k), lerp(-60, 150, k)]; p.el = [20, 20]; p.hip = [lerp(-10, 6, k), lerp(20, -8, k)];
        p.kn = [10, 18]; p.head = -18 * k; p.sq = 1 - 0.06 * Math.max(0, land); p.dx = 16; return p;
      }
      case 'lie': p.rot = 84; p.dx = 16; p.sh = [160 + 3 * Math.sin(u * 2), 150]; p.el = [20, 25]; p.hip = [6, -8]; p.kn = [10, 18]; p.head = -18 + 2 * Math.sin(u * 1.4); p.sq = 1 + 0.01 * Math.sin(u * 2.6); return p;
      case 'getup': {
        k = io(cl(u / 1.0, 0, 1)); var b = Math.sin(Math.PI * k);
        p.rot = 84 * (1 - k); p.dx = 16 * (1 - k); p.kn = [10 + 80 * b, 18 + 70 * b]; p.hip = [6 + 50 * b, -8 + 40 * b]; p.dy = 0.25 * L * b;
        p.sh = [lerp(160, 6, k), lerp(150, -6, k)]; p.el = [20 + 40 * b, 25 + 40 * b]; p.head = -18 * (1 - k); p.lean = 10 * b; return p;
      }
      case 'talk': idle(p, u); p.sh[1] = 20 + 14 * Math.sin(u * 3.1); p.el[1] = 55 + 25 * Math.sin(u * 3.1 - 0.5); p.head += 3 * Math.sin(u * 5.3); p.talk = 1; return p;
      case 'point':
        idle(p, u); k = u < 0.15 ? -15 * io(u / 0.15) : -15 + 103 * spr(u - 0.15);
        p.sh[1] = k; p.el[1] = 6 + 20 * (1 - spr(u - 0.15)); p.lean += 5 * spr(u - 0.15); p.head -= 4; p.point = 1; return p;
      case 'wave':
        idle(p, u); k = spr(u - 0.08) - 0.08 * io(u / 0.08);
        p.sh[1] = 150 * k; p.el[1] = 30 + (u > 0.3 ? 30 * Math.sin(2 * Math.PI * 2.1 * (u - 0.3)) : 0); p.lean -= 2; p.head -= 4; return p;
      case 'hug':
        idle(p, u); k = spr(u); p.sh = [lerp(60, 72, k), lerp(60, 78, k)]; p.el = [lerp(10, 78, k), lerp(10, 84, k)]; p.lean += 10 * k; p.head += 10 * k; p.dx = 6 * Math.sin(u * 2); return p;
      case 'hugdown': { var hq = act('hug', u, D, o); hq.hip = [80, -10]; hq.kn = [80, 100]; hq.dy = D.leg[1] * 0.98; return hq; }   // kneel to hug a child
      case 'hold': return idle(p, u);   // the arm comes from q.hold (engine/story.js puts the partner's hand in it)
      case 'cheer': {
        if (u < 0.18) { k = io(u / 0.18); p.kn = [30 * k, 30 * k]; p.hip = [15 * k, 15 * k]; p.dy = 22 * k; p.sq = 1 - 0.06 * k; p.sh = [-20 * k, -20 * k]; return p; }
        var c = (u - 0.18) / 0.6, j = Math.abs(Math.sin(Math.PI * c)), a = spr(u - 0.18);
        p.dy = -70 * j; p.sq = 1 - 0.08 * Math.pow(1 - j, 8) + 0.03 * j; p.sh = [150 * a, -150 * a]; p.el = [10 + 10 * Math.sin(u * 9), 10 - 10 * Math.sin(u * 9)];
        p.kn = [25 * j, 25 * j]; p.hip = [10 * j, 10 * j]; p.head = -8; return p;
      }
      case 'slump': p.lean = 16 + Math.sin(u * 1.4); p.head = 18 + 2 * Math.sin(u * 1.1 - 0.5); p.sh = [12, 12]; p.el = [5, 5]; p.dy = 4; p.kn = [8, 8]; p.sq = 0.97 + 0.008 * Math.sin(u * 3); return p;
      case 'reach': idle(p, u); p.sh[1] = 72 * spr(u); p.el[1] = 10; p.lean += 9 * spr(u); p.hip = [0, -6]; return p;
      default: return idle(p, u);
    }
  }
  // the face shows the feeling; the body adds it on top of the act (arms only when the act leaves them free)
  function emote(p, e, u, name) {
    var free = name === 'idle' || name === 'talk' || name === 'sit';
    switch (e) {
      case 'happy': p.head -= 3; if (name === 'idle') p.dy -= 4 * Math.abs(Math.sin(u * 4)); break;
      case 'sad': p.lean += 6; p.head += 14; p.dy += 3; p.sq *= 0.985; if (free) { p.sh = [8, 10]; p.el = [6, 8]; } break;
      case 'angry': p.lean += 7; p.head += 5; p.dx += 1.5 * Math.sin(u * 40); if (free) { p.sh = [12, 14]; p.el = [62, 66]; } break;
      case 'surprised': p.lean -= 6; p.head -= 7; p.dy -= 20 * Math.exp(-6 * u) * Math.abs(Math.sin(u * 9)); if (free) { p.sh = [36, 34]; p.el = [64, 60]; } break;
      case 'scared': p.lean -= 5; p.head += 4; p.dx += 2.5 * Math.sin(u * 47); if (free) { p.sh = [48, 44]; p.el = [112, 108]; } break;
      case 'laughing': { var b = Math.sin(u * 13); p.lean -= 9 - 4 * b; p.head -= 12 - 3 * b; p.dy -= 5 * Math.abs(b); if (free) { p.sh[1] = 16; p.el[1] = 96; } break; }
    }
    return p;
  }
  function mix(a, b, k) {
    var o = {};
    for (var key in b) o[key] = Array.isArray(b[key]) ? [lerp(a[key][0], b[key][0], k), lerp(a[key][1], b[key][1], k)] : typeof b[key] === 'number' ? lerp(a[key] || 0, b[key], k) : b[key];
    return o;
  }
  var parseAct = function (a) {
    if (Array.isArray(a)) return a;
    return String(a || 'idle').split('>').map(function (s) { var m = s.split('@'); return [m[0].trim(), m[1] ? +m[1] : 0]; });
  };
  DK.parseAct = parseAct;

  DK.person = function (parent, o) {
    o = o || {}; var D = PEOPLE[o.kind || 'man'], L = D.leg[0] + D.leg[1], lb = D.limb, seed = o.seed || 0;
    var H = L + D.torso + 8 + D.hh, PARTS = [], el = function (par, css, track) { var d = DK.el(par, '', null, Object.assign({ position: 'absolute', boxSizing: 'border-box' }, css)); if (track) PARTS.push(d); return d; };
    var root = el(parent, { left: '0', top: '0', width: '0', height: '0', transformOrigin: '0 0', zIndex: 200 });
    var shadow = el(root, { left: px(-D.tw * 0.85), top: '-22px', width: px(D.tw * 1.7), height: '44px', borderRadius: '50%', background: 'radial-gradient(closest-side,rgba(0,0,0,.75),rgba(0,0,0,0))', transformOrigin: '50% 50%' });
    var flip = el(root, { left: '0', top: '0', width: '0', height: '0', transformOrigin: '0 0' });
    var body = el(flip, { left: '0', top: '0', width: '0', height: '0', transformOrigin: '0 0' });
    var hip = el(body, { left: '0', top: px(-L), width: '0', height: '0' });
    function limb(par, x, len, len2, z, cloth, shoe) {   // two segments + an end (hand or shoe); joints at the top centre of each
      var a = el(par, { left: px(x - lb / 2), top: px(-lb / 2), width: px(lb), height: px(len + lb), borderRadius: px(lb / 2), background: cloth, border: EDGE, transformOrigin: '50% ' + px(lb / 2), zIndex: z }, true);
      var b = el(a, { left: '-2px', top: px(len - 2), width: px(lb), height: px(len2 + lb / 2), borderRadius: px(lb / 2), background: cloth, border: EDGE, transformOrigin: '50% ' + px(lb / 2) }, true);
      var end;
      if (shoe) end = el(b, { left: px(-lb * 0.15), top: px(len2 + lb / 2 - lb * 0.62), width: px(lb * 1.75), height: px(lb * 0.62), borderRadius: px(lb * 0.3) + ' ' + px(lb * 0.4) + ' ' + px(lb * 0.12) + ' ' + px(lb * 0.12), background: 'linear-gradient(180deg,#3A4566,#0E121B)', border: '2px solid rgba(255,255,255,.25)' }, true);
      else end = el(b, { left: px(lb * 0.5 - lb * 0.56 - 2), top: px(len2 - lb * 0.1), width: px(lb * 1.12), height: px(lb * 1.12), borderRadius: '50%', background: SKIN, border: '2px solid rgba(255,255,255,.4)' }, true);
      return { a: a, b: b, end: end };
    }
    var pants = SURF([D.pants, '#0E121B']), cloth = SURF(D.cloth);
    var legB = limb(hip, -D.tw * 0.1, D.leg[0], D.leg[1], 1, pants, true);
    var torso = el(hip, { left: '0', top: '0', width: '0', height: '0', transformOrigin: '0 0', zIndex: 2 });
    var legF = limb(hip, D.tw * 0.08, D.leg[0], D.leg[1], 3, pants, true);
    var skirt = D.dress ? el(hip, { left: px(-D.tw * 0.62), top: '-14px', width: px(D.tw * 1.24), height: px(D.leg[0] * 1.02), background: cloth, clipPath: 'polygon(22% 0,78% 0,100% 100%,0 100%)', transformOrigin: '50% 0', zIndex: 4, borderBottom: '6px solid ' + D.tone }, true) : null;
    var armB = limb(torso, D.tw * 0.26, D.arm[0], D.arm[1], 0, cloth);
    var sx = [D.tw * 0.26, -D.tw * 0.26], shY = -D.torso + lb * 0.7;
    armB.a.style.top = px(shY - lb / 2);
    if (D.pack) el(torso, { left: px(-D.tw * 0.86), top: px(-D.torso * 0.92), width: px(D.tw * 0.5), height: px(D.torso * 0.72), borderRadius: '26px', background: SURF(['#4A5A80', '#263049']), border: '2px solid rgba(255,255,255,.25)', borderTop: '6px solid ' + D.tone, zIndex: 0 }, true);
    var chest = el(torso, { left: px(-D.tw / 2), top: px(-D.torso), width: px(D.tw), height: px(D.torso + 22), borderRadius: px(D.tw * 0.34) + ' ' + px(D.tw * 0.34) + ' ' + px(D.tw * 0.2) + ' ' + px(D.tw * 0.2), background: cloth, border: EDGE, boxShadow: 'inset 0 3px 0 rgba(255,255,255,.14)', zIndex: 1 }, true);
    el(chest, { left: '24%', top: '8px', width: '52%', height: '16px', borderRadius: '8px', background: D.tone, boxShadow: '0 0 14px ' + D.tone });   // collar: the person's hue
    if (o.kind === 'elder') [0.32, 0.52, 0.72].forEach(function (y) { el(chest, { left: '58%', top: (y * 100) + '%', width: '16px', height: '16px', borderRadius: '50%', background: D.tone }); });
    if (o.kind === 'child') el(chest, { left: '0', top: '46%', width: '100%', height: '14px', background: D.tone, opacity: '.8' });
    if (o.kind === 'man') el(chest, { left: '47%', top: '20px', width: '8%', height: '62%', borderRadius: '6px', background: 'rgba(124,168,255,.55)' });
    var head = el(torso, { left: '0', top: px(-D.torso - 8), width: '0', height: '0', transformOrigin: '0 0', zIndex: 2 });
    var hairB = null;
    if (D.hair === 'long') hairB = el(head, { left: px(-D.hw * 0.62), top: px(-D.hh * 0.96), width: px(D.hw * 1.24), height: px(D.hh * 1.55), borderRadius: px(D.hw * 0.6) + ' ' + px(D.hw * 0.6) + ' 30px 30px', background: SURF(['#4A3D6E', '#2A2244']), border: '2px solid rgba(181,140,255,.45)', transformOrigin: '50% 10%' }, true);
    el(head, { left: px(-lb * 0.35), top: '-14px', width: px(lb * 0.7), height: '24px', background: '#7C879C' });   // neck
    var skull = el(head, { left: px(-D.hw / 2), top: px(-D.hh), width: px(D.hw), height: px(D.hh), borderRadius: '46% 46% 40% 40%', background: SKIN, border: '2px solid rgba(255,255,255,.45)', boxShadow: 'inset 0 -10px 0 rgba(0,0,0,.12)' }, true);
    var hair = { short: [['-4%', '-8%', '108%', '40%', '50% 50% 18% 18%', SURF(['#3A4566', '#1E2536'])]],
      long: [['-6%', '-8%', '112%', '36%', '50% 50% 30% 20%', SURF(['#4A3D6E', '#2A2244'])]],
      white: [['-8%', '6%', '24%', '34%', '50%', 'linear-gradient(#F2F5FA,#C9D1E0)'], ['84%', '6%', '24%', '34%', '50%', 'linear-gradient(#F2F5FA,#C9D1E0)'], ['26%', '-6%', '22%', '16%', '50%', 'linear-gradient(#F2F5FA,#C9D1E0)']],
      puffs: [['-14%', '-14%', '40%', '40%', '50%', SURF(['#3A4566', '#1E2536'])], ['74%', '-14%', '40%', '40%', '50%', SURF(['#3A4566', '#1E2536'])], ['4%', '-6%', '92%', '28%', '50% 50% 20% 20%', SURF(['#3A4566', '#1E2536'])]] }[D.hair];
    hair.forEach(function (h) { el(skull, { left: h[0], top: h[1], width: h[2], height: h[3], borderRadius: h[4], background: h[5], border: '2px solid rgba(255,255,255,.2)' }); });
    var vis = el(skull, { left: '19%', top: '30%', width: '74%', height: '56%', borderRadius: '34%', background: '#090D15', border: '2px solid rgba(255,255,255,.1)', overflow: 'hidden', boxShadow: 'inset 0 0 20px rgba(0,0,0,.9)' });
    var vw = D.hw * 0.74, vh = D.hh * 0.56;
    if (D.glasses) [0.34, 0.7].forEach(function (x) { el(skull, { left: px(D.hw * 0.19 + vw * x - vw * 0.15), top: px(D.hh * 0.3 + vh * 0.2), width: px(vw * 0.3), height: px(vh * 0.44), borderRadius: '30%', border: '4px solid rgba(255,196,107,.85)', zIndex: 3 }); });
    var eyes = [0, 1].map(function () { return el(vis, { transformOrigin: '50% 50%' }); }), brows = [0, 1].map(function () { return el(vis, { height: px(vh * 0.07), borderRadius: '6px', transformOrigin: '50% 50%' }); });
    var mouth = el(vis, { transformOrigin: '50% 50%' }), tears = [0, 1].map(function () { return el(vis, { width: px(vw * 0.08), height: px(vh * 0.16), borderRadius: '50% 50% 50% 50% / 60% 60% 40% 40%', background: '#9CC2FF', boxShadow: '0 0 10px #9CC2FF' }); });
    var sweat = el(skull, { right: '-6%', top: '10%', width: px(D.hw * 0.1), height: px(D.hh * 0.14), borderRadius: '50% 50% 50% 50% / 60% 60% 40% 40%', background: '#BFD3FF', boxShadow: '0 0 10px #BFD3FF', display: 'none' });
    var armF = limb(torso, -D.tw * 0.26, D.arm[0], D.arm[1], 3, cloth); armF.a.style.top = px(shY - lb / 2);
    var finger = el(armF.end, { left: px(lb * 0.36), top: px(lb * 0.7), width: px(lb * 0.36), height: px(lb * 0.9), borderRadius: px(lb * 0.2), background: SKIN, border: '2px solid rgba(255,255,255,.4)' });
    var stool = el(root, { left: px(-D.tw * 0.45), width: px(D.tw * 0.9), borderRadius: '16px', background: 'linear-gradient(180deg,rgba(255,255,255,.14),rgba(255,255,255,0) 30%),linear-gradient(180deg,#2C3550,#151B29)', border: '2px solid rgba(255,255,255,.22)', display: 'none', zIndex: 0 });   // a seat when the place has none
    root.insertBefore(stool, flip);
    var cane = D.cane ? el(root, { width: '16px', borderRadius: '8px', background: 'linear-gradient(90deg,#C9873A,#7A4E1E)', border: '2px solid rgba(255,196,107,.5)', zIndex: 5 }, true) : null;

    function face(e, t, talk) {
      var col = EYE[e] || EYE.calm, cx = [vw * 0.34, vw * 0.7], blink = ((t + seed * 1.7) % 2.7) < 0.12;
      eyes.forEach(function (E, j) {
        var S = E.style, w = vw * 0.14, h = vh * 0.36, y = vh * 0.24, r = '40px', rot = 0, shape = 'fill', bl = blink;
        if (e === 'happy' || e === 'laughing') { w = vw * 0.22; h = vh * 0.2; y = vh * 0.3; shape = 'arc'; bl = false; if (e === 'laughing') { h = vh * 0.16; y = vh * 0.26; } }
        else if (e === 'sad') { h = vh * 0.26; y = vh * 0.32; rot = j ? -14 : 14; }
        else if (e === 'angry') { w = vw * 0.18; h = vh * 0.14; y = vh * 0.34; r = '8px'; rot = j ? -14 : 14; }
        else if (e === 'surprised') { w = h = vh * 0.38; y = vh * 0.2; r = '50%'; }
        else if (e === 'scared') { w = h = vh * 0.2; y = vh * 0.3; r = '50%'; }
        S.width = px(w); S.height = px(h); S.left = px(cx[j] - w / 2); S.top = px(y);
        if (shape === 'arc') { S.background = 'none'; S.border = px(vh * 0.08) + ' solid ' + col; S.borderBottom = 'none'; S.borderRadius = px(w) + ' ' + px(w) + ' 0 0'; S.boxShadow = 'none'; }
        else { S.background = col; S.border = 'none'; S.borderRadius = r; S.boxShadow = '0 0 16px ' + col; }
        S.transform = 'rotate(' + rot + 'deg)' + (bl ? ' scaleY(0.12)' : '') + (e === 'scared' ? ' translateX(' + px(Math.sin(t * 40) * 1.5) + ')' : '');
      });
      var bA = { angry: [22, -22], sad: [-16, 16], scared: [-14, 14], surprised: [0, 0], happy: [-6, 6], laughing: [-8, 8] }[e] || [0, 0];
      var bY = e === 'surprised' ? vh * 0.03 : e === 'angry' ? vh * 0.2 : vh * 0.1;
      brows.forEach(function (B, j) { var S = B.style, w = vw * 0.22; S.width = px(w); S.left = px(cx[j] - w / 2); S.top = px(bY); S.background = col; S.opacity = e === 'calm' ? 0.55 : 1; S.transform = 'rotate(' + bA[j] + 'deg)'; });
      var M = mouth.style, mx = vw * 0.53, my = vh * 0.72; M.border = 'none'; M.background = 'none'; M.boxShadow = '0 0 14px ' + col; M.transform = 'none';
      var open = typeof talk === 'number' ? talk : talk ? Math.abs(Math.sin(t * 11)) * (0.4 + 0.6 * Math.abs(Math.sin(t * 3.3))) : -1;
      var set = function (w, h, y) { M.width = px(w); M.height = px(h); M.left = px(mx - w / 2); M.top = px(y - h / 2); };
      if (open >= 0 && e !== 'laughing') { set(vw * (e === 'happy' ? 0.3 : 0.22), vh * (0.06 + 0.24 * open), my); M.background = col; M.borderRadius = '50%'; }
      else if (e === 'happy') { set(vw * 0.36, vh * 0.2, my - vh * 0.06); M.border = px(vh * 0.07) + ' solid ' + col; M.borderTop = 'none'; M.borderRadius = '0 0 ' + px(vw) + ' ' + px(vw); }
      else if (e === 'laughing') { set(vw * 0.38, vh * (0.2 + 0.06 * Math.abs(Math.sin(t * 13))), my - vh * 0.02); M.background = col; M.borderRadius = '6px 6px ' + px(vw * 0.2) + ' ' + px(vw * 0.2); }
      else if (e === 'sad') { set(vw * 0.3, vh * 0.14, my + vh * 0.02); M.border = px(vh * 0.06) + ' solid ' + col; M.borderBottom = 'none'; M.borderRadius = px(vw) + ' ' + px(vw) + ' 0 0'; }
      else if (e === 'angry') { set(vw * 0.32, vh * 0.08, my); M.background = col; M.borderRadius = '4px'; }
      else if (e === 'surprised') { set(vh * 0.2, vh * 0.24, my); M.border = px(vh * 0.06) + ' solid ' + col; M.borderRadius = '50%'; }
      else if (e === 'scared') { set(vw * 0.3, vh * 0.07, my); M.background = col; M.borderRadius = '4px'; M.transform = 'skewY(' + (Math.sin(t * 30) * 8).toFixed(1) + 'deg)'; }
      else { set(vw * 0.2, vh * 0.06, my); M.background = col; M.borderRadius = '6px'; }
      tears.forEach(function (T, j) {
        var on = e === 'sad', f = ((t * 0.9 + j * 0.47 + seed) % 1);
        T.style.display = on ? 'block' : 'none'; if (!on) return;
        T.style.left = px(cx[j] - vw * 0.04 + (j ? 6 : -6)); T.style.top = px(vh * 0.44 + f * vh * 0.56); T.style.opacity = (f < 0.1 ? f * 10 : 1 - Math.max(0, f - 0.75) * 4).toFixed(2);
      });
      sweat.style.display = e === 'scared' ? 'block' : 'none'; if (e === 'scared') sweat.style.transform = 'translateY(' + px(((t * 0.8) % 1) * D.hh * 0.3) + ')';
    }
    var rot2 = function (x, y, d) { var c = Math.cos(d * R), s = Math.sin(d * R); return [x * c - y * s, x * s + y * c]; };
    function hand(p, j) {   // forward kinematics: hand centre in body px (feet at 0,0)
      var e = rot2(0, D.arm[1] + lb * 0.45, -p.el[j]), a = rot2(e[0], e[1] + D.arm[0], -p.sh[j]), t = rot2(sx[j] + a[0], shY + a[1], p.lean);
      return [t[0], -L + t[1]];
    }
    var me = { el: root, H: H, dims: D, kind: o.kind || 'man', name: o.name || o.kind, parts: PARTS, head: skull, hand: hand };
    me.shoulder = function (j) { return [sx[j], -(L + D.torso - lb * 0.7)]; };   // standing, body px
    me.armLen = D.arm[0] + D.arm[1] + lb * 0.45;
    me.hide = function () { root.style.display = 'none'; };
    me.draw = function (q) {
      root.style.display = 'block';
      var seq = parseAct(q.act), u = q.u || 0, k = 0, ex = { v: Math.abs(q.v || 0), seatH: q.seatH ? q.seatH / (q.s || 1) : 0, hold: q.hold };
      for (var i = 0; i < seq.length; i++) if (u >= seq[i][1]) k = i;
      var name = seq[k][0], e = q.emo || 'calm', p = emote(act(name, u - seq[k][1], D, ex), e, u, name);
      if (k > 0 && u - seq[k][1] < 0.35) { var pn = seq[k - 1][0]; p = mix(emote(act(pn, u - seq[k - 1][1], D, ex), e, u, pn), p, io((u - seq[k][1]) / 0.35)); }
      if (q.hold) { p.sh[q.hold.arm] = q.hold.ang; p.el[q.hold.arm] = 6; }   // hand in hand works with any act (walk, idle, talk)
      if (D.stoop && !p.rot) { p.lean += D.stoop; p.head -= D.stoop * 0.7; }
      var caneOn = D.cane && (name === 'idle' || name === 'walk' || name === 'talk' || name === 'slump') && (k === 0 || u - seq[k][1] > 0.2);
      if (caneOn) { p.sh[1] = 22 + (name === 'walk' ? 6 * Math.sin(u * 6) : 0); p.el[1] = 20; }
      var s = q.s || 1, dir = q.dir || 1;
      root.style.transform = 'translate(' + px(q.x) + ',' + px(q.y) + ') scale(' + s.toFixed(4) + ')';
      flip.style.transform = 'scaleX(' + dir + ')';
      body.style.transform = 'translate(' + px(p.dx) + ',' + px(p.dy) + ') rotate(' + p.rot.toFixed(2) + 'deg) scale(' + (1 + (1 - p.sq) * 0.5).toFixed(4) + ',' + p.sq.toFixed(4) + ')';
      torso.style.transform = 'rotate(' + p.lean.toFixed(2) + 'deg)';
      head.style.transform = 'rotate(' + p.head.toFixed(2) + 'deg)';
      [[legB, 0], [legF, 1]].forEach(function (g) { g[0].a.style.transform = 'rotate(' + (-p.hip[g[1]]).toFixed(2) + 'deg)'; g[0].b.style.transform = 'rotate(' + p.kn[g[1]].toFixed(2) + 'deg)'; });
      [[armB, 0], [armF, 1]].forEach(function (g) { g[0].a.style.transform = 'rotate(' + (-p.sh[g[1]]).toFixed(2) + 'deg)'; g[0].b.style.transform = 'rotate(' + (-p.el[g[1]]).toFixed(2) + 'deg)'; });
      finger.style.display = p.point ? 'block' : 'none';
      if (skirt) skirt.style.transform = 'rotate(' + (p.lean * 0.3 + 3 * Math.sin(u * 2.2 - 0.8) + (p.hip[0] - p.hip[1]) * 0.12).toFixed(2) + 'deg) scaleX(' + (1 + Math.abs(p.hip[0] - p.hip[1]) / 160).toFixed(3) + ')';
      if (hairB) hairB.style.transform = 'rotate(' + (-p.head * 0.35 - p.lean * 0.3 + 2 * Math.sin(u * 2.4 - 1.2)).toFixed(2) + 'deg)';
      var air = Math.max(0, -p.dy);
      shadow.style.transform = 'translateX(' + px((p.rot > 20 ? 0.45 * H * Math.sin(p.rot * R) : 0) * dir) + ') scale(' + ((p.rot > 20 ? 2.6 : 1) * (1 - air / 300)).toFixed(3) + ',' + (1 - air / 300).toFixed(3) + ')';
      shadow.style.opacity = (1 - air / 160).toFixed(2);
      var sitting = p.sit && !q.seatH, sh0 = (D.leg[1] + 10);
      stool.style.display = sitting ? 'block' : 'none';
      if (sitting) { stool.style.top = px(-sh0); stool.style.height = px(sh0); stool.style.transform = 'translateX(' + px(-D.leg[0] * 0.15 * dir) + ')'; }
      if (cane) {
        cane.style.display = caneOn ? 'block' : 'none';
        if (caneOn) { var hp = hand(p, 1), b2 = rot2(hp[0], hp[1], p.rot), hx = (b2[0] + p.dx) * dir, hy = b2[1] + p.dy;
          cane.style.left = px(hx - 8); cane.style.top = px(hy - 10); cane.style.height = px(Math.max(40, -hy + 10)); }
      }
      face(e, u + (q.t || 0), p.talk ? (q.talk == null ? 1 : q.talk) : q.talk);
      me.pose = p;
      me.role = q.role || null;
    };
    me.box = function () {   // screen box of everything drawn (the guard measures this, not a typed box)
      var b = { x0: 1e9, y0: 1e9, x1: -1e9, y1: -1e9 };
      PARTS.forEach(function (d) { if (d.style.display === 'none' || !d.isConnected) return; var r = d.getBoundingClientRect(); if (!r.width) return; b.x0 = Math.min(b.x0, r.left); b.y0 = Math.min(b.y0, r.top); b.x1 = Math.max(b.x1, r.right); b.y1 = Math.max(b.y1, r.bottom); });
      return b;
    };
    me.track = function () {
      if (!me.role || typeof track !== 'function' || root.style.display === 'none') return;
      var b = me.box(); if (b.x1 < b.x0) return;
      track(me.role, b.x0, b.y0, b.x1, b.y1, me.name);
      if (me.role === 'hero') { var r = skull.getBoundingClientRect(); track('face', r.left, r.top, r.right, r.bottom, me.name + ' face'); }
    };
    return me;
  };
})();
