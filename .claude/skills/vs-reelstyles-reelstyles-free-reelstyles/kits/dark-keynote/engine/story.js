/* engine/story.js: the STORY engine of dark-keynote (STORY.md). A story film is one SHOT LIST; this file turns every shot
   into a framed, moving, cut picture: places (sets/places.js), the cast (characters/people.js), camera sizes and moves,
   cuts, word-level subtitles and a time-jump card. Classic script after engine/look.js, sets/*, characters/*. Pure function of t.

     DKS.story({ shots, cast, places, words, accent, build(S), each(t, S, shot, u) })
       cast    { id: { kind: 'child'|'woman'|'man'|'elder', name } }          places  { id: () => PLACE.home({ tod: 'night' }) }
       words   [{ word, start, end }] (Whisper / ElevenLabs alignment; DKS.words('audio/words.json') loads a file)
       shots   [{ dur, set, cast: [ { who, x, to, y, s, dir, act, emo, talk, with, t0, t1 } ], focus, size, move, cut,
                  grade, card, ots, crowd, cx, follow }]       (the film is the sum of the durs: = data-duration)
     One shot, all fields: dur seconds (1.6-2.4: a new picture every <= 2 s) · set = a key of places · cast = who is in it:
       x (stage px, 300-780 keeps the set around them), to (walks / runs to x), y (default the place's floor line P.feet),
       dir 1 right / -1 left (default: the way they travel), act (people.js acts, 'walk>sit@1.2' sequences), emo (face),
       with: 'id' (act 'hug' stands chest to chest with id, act / hold 'hold' puts the hands together), hold: 'id' (walk hand in hand)
     focus = id of the main character (the guard measures it as the hero; default the first) · size (DKS.SIZES) · move (DKS.MOVES,
     join two with '+': 'push+shake') · cut = how this shot comes IN (DKS.CUTS) · grade = 'night' or ['alarm', 'win'] (a turn
     inside the shot; default from the place's time of day) · card = time-jump text ('NEXT MORNING', with cut 'time') ·
     ots = id seen from behind in the foreground (size 'ots') · crowd = 0..1 the audience set's crowd (cheering at 1).

   FRAMING (owner 12-11): wides carry the film. 'wide' puts the focus character whole at 34% of the frame height with the place
   around them, 'full' 40%, 'medium' 52%; 'close' 62% and 'xclose' (the face) are beats: keep them under 20% of the film.
   tools/layout-check.mjs fails a film with the subject over 60% on more than 20% of it, or at 45% or less on under 70%. */
(function () {
  var DKS = (window.DKS = {});
  var E = DKV.ease, lerp = DKV.lerp, cl = function (v, a, b) { return v < a ? a : v > b ? b : v; };
  // h = focus height / frame height standing; feet = screen y of the feet; head = screen y of the head top (face shots)
  DKS.SIZES = {
    wide: { h: 0.34, feet: 1600 }, full: { h: 0.4, feet: 1620 }, medium: { h: 0.52, feet: 1700 },
    close: { h: 0.62, feet: 1770 }, xclose: { h: 1.05, head: 610 }, ots: { h: 0.36, feet: 1520 },
  };
  DKS.MOVES = ['drift', 'push', 'pull', 'pan', 'panL', 'tilt', 'tiltUp', 'truck', 'truckL', 'crane', 'shake', 'focus', 'defocus', 'static'];
  DKS.CUTS = ['hard', 'match', 'whip', 'smash', 'flash', 'dip', 'time'];
  var WHIP = 0.14, DIP = 0.22;

  DKS.words = function (url, fallback) {   // [{word,start,end}] from a JSON file next to index.html (sync: the film is built once)
    try { var x = new XMLHttpRequest(); x.open('GET', url, false); x.send(); if (x.status === 200 || (x.status === 0 && x.responseText)) return JSON.parse(x.responseText); } catch (e) { }
    return fallback || [];
  };
  // subtitle phrases: up to 4 words, a new phrase after . , ! ? or a pause over 0.4 s
  function chunks(W) {
    var out = [], cur = [];
    W.forEach(function (w, i) {
      cur.push(w);
      var nx = W[i + 1], brk = !nx || cur.length >= 4 || /[.,!?;:]$/.test(w.word) || nx.start - w.end > 0.4;
      if (brk) { out.push({ words: cur, t0: cur[0].start - 0.05, t1: nx ? Math.min(nx.start - 0.02, w.end + 0.6) : w.end + 0.8 }); cur = []; }
    });
    return out;
  }
  var CSS = '.dks-sub{position:absolute;left:0;top:0;box-sizing:border-box;width:max-content;max-width:800px;padding:20px 36px 26px;border-radius:30px;background:rgba(12,16,25,.9);border:2px solid rgba(255,255,255,.18);box-shadow:0 24px 60px rgba(0,0,0,.6);font:800 68px/1.12 "Inter",sans-serif;letter-spacing:-.02em;color:#F2F5FA;text-align:center;text-wrap:balance;z-index:950;display:none}' +
    '.dks-sub span{display:inline-block;padding:0 8px;border-radius:14px;margin:0 1px}.dks-sub span.f{opacity:.5}.dks-sub span.on{color:#06080D;background:var(--accent);box-shadow:0 0 30px rgba(var(--accent-rgb),.6)}' +
    '.dks-card{position:absolute;left:0;top:0;box-sizing:border-box;padding:22px 44px;border-radius:24px;background:linear-gradient(180deg,#1D2332,#0E121B);border:2px solid rgba(var(--accent-rgb),.6);box-shadow:0 0 60px rgba(var(--accent-rgb),.3),0 24px 60px rgba(0,0,0,.6);font:500 64px/1 "JetBrains Mono",monospace;letter-spacing:.14em;text-transform:uppercase;color:var(--accent);white-space:nowrap;z-index:951;display:none;overflow:hidden}' +
    '.dks-card i{position:absolute;top:0;bottom:0;width:120px;background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.35),rgba(255,255,255,0));transform:skewX(-12deg)}' +
    '#dks-fx{position:absolute;inset:0;z-index:940;pointer-events:none;opacity:0}#dks-fg{position:absolute;inset:0;z-index:890;pointer-events:none}';

  DKS.story = function (o) {
    var SH = o.shots, T = [0], S = { o: o };
    SH.forEach(function (s, i) { T.push(T[i] + s.dur); });
    var DUR = o.dur || T[T.length - 1], RIG = {}, PL = {}, CH = chunks(o.words || []), sub, card, fx, fg, castL;

    function build() {
      document.head.insertAdjacentHTML('beforeend', '<style>' + CSS + '</style>');
      document.body.insertAdjacentHTML('beforeend', '<svg width="0" height="0" style="position:absolute"><filter id="dks-whip" x="-20%" y="0" width="140%" height="100%"><feGaussianBlur stdDeviation="26 0"/></filter></svg>');
      DKL.init();
      for (var k in o.places) PL[k] = o.places[k]();
      castL = DK.el(document.getElementById('dk-cam'), '', null, { position: 'absolute', left: '0', top: '0', zIndex: 200 });
      var st = document.getElementById('dk-stage'), hud = document.getElementById('dk-hud');
      fg = DK.el(st, ''); fg.id = 'dks-fg';
      Object.keys(o.cast).forEach(function (id, n) { var c = o.cast[id]; RIG[id] = DK.person(castL, { kind: c.kind, name: c.name || id, seed: n * 0.37 }); RIG[id].id = id; });
      fx = DK.el(st, ''); fx.id = 'dks-fx';
      sub = DK.el(hud, 'dks-sub'); card = DK.el(hud, 'dks-card');
      S.rig = RIG; S.place = PL;
      if (o.build) o.build(S);
    }
    var at = function (t) { var i = 0; while (i < SH.length - 1 && t >= T[i + 1]) i++; return i; };

    // where every cast member stands at u (travel, partners), in the shot's order (a partner comes after its anchor)
    function cast(sh, u, P) {
      var out = {};
      (sh.cast || []).forEach(function (c) {
        var r = RIG[c.who], s = c.s || 1, y = c.y != null ? c.y : P.feet || 1580, x = c.x != null ? c.x : 540, v = 0, dir = c.dir;
        if (c.to != null) {
          var t0 = c.t0 || 0, t1 = c.t1 || sh.dur, f = function (q) { var k = cl((q - t0) / (t1 - t0), 0, 1); return lerp(x, c.to, k < 0.12 ? k * k / 0.24 : k > 0.88 ? 1 - (1 - k) * (1 - k) / 0.24 : (k - 0.06) / 0.88); };
          x = f(u); v = (f(u + 0.03) - f(u - 0.03)) / 0.06; if (dir == null) dir = c.to >= c.x ? 1 : -1;
        }
        var m = { c: c, r: r, x: x, y: y, s: s, v: v, dir: dir == null ? 1 : dir };
        var mate = out[c.with || c.hold];
        if (mate) {
          m.v = mate.v;
          var side = c.side || (c.x != null ? Math.sign(c.x - mate.x) || 1 : 1), act0 = DK.parseAct(c.act)[0][0];
          if (/^hug/.test(act0)) { m.x = mate.x + side * (r.dims.tw + mate.r.dims.tw) * 0.42 * s; m.dir = -side; }
          else {   // hand in hand: the two hands meet at one height between the shoulders
            var arm = function (q, toward) { var f2 = toward === q.dir ? 1 : 0; return { j: f2, sx: q.dir * q.r.shoulder(f2)[0] * q.s, sy: q.y + q.r.shoulder(f2)[1] * q.s, L: q.r.armLen * q.s }; };
            var A = arm(mate, side), B = arm(m, -side), ym = Math.max(A.sy, B.sy) + 0.55 * Math.min(A.L, B.L);
            var th = function (q) { return Math.acos(cl((ym - q.sy) / q.L, 0.15, 1)); }, ta = th(A), tb = th(B);
            mate.hold = { arm: A.j, ang: (A.j ? 1 : -1) * ta * 57.3 }; m.hold = { arm: B.j, ang: (B.j ? 1 : -1) * tb * 57.3 };
            m.x = mate.x + A.sx + side * (A.L * Math.sin(ta) + B.L * Math.sin(tb)) - B.sx;
          }
        }
        out[c.who] = m;
      });
      return out;
    }
    var GR = function (P, sh) { return sh.grade || (PLACE.GRADE && PLACE.GRADE[P.tod]) || 'focus'; };
    // the camera of a shot at u: [x, y, s, rot], plus parallax and blur
    function camera(i, u) {
      var sh = SH[i], P = PL[sh.set], C = cast(sh, u, P), mid = cast(sh, sh.dur / 2, P), fid = sh.focus || (sh.cast[0] && sh.cast[0].who), F = C[fid];
      var Z = DKS.SIZES[sh.size || 'wide'], hS = F.r.H * F.s, s = Z.h * 1920 / hS, near = sh.size === 'close' || sh.size === 'xclose';
      var src = sh.follow ? C : mid, ids = Object.keys(src).filter(function (k) { return k !== sh.ots && (!near || k === fid); });
      var cx = sh.cx != null ? sh.cx : ids.reduce(function (a, k) { return a + src[k].x; }, 0) / ids.length;
      if (near) cx = F.x + (sh.cxo || 0);
      var cy = Z.head ? (F.y - hS) - (Z.head - 960) / s : F.y - (Z.feet - 960) / s;
      if (sh.cut === 'match' && i > 0) { var pc = camera(i - 1, SH[i - 1].dur), pf = pc.F; s = pc.cam[2] * (pf.r.H * pf.s) / hS; var scr = (pf.x - pc.cam[0]) * pc.cam[2] + 540; cx = F.x - (scr - 540) / s; cy = F.y - ((pf.y - pc.cam[1]) * pc.cam[2] + 960 - 960) / s; }
      var k = E.io(u / sh.dur), x = cx, y = cy, rot = 0, par = null, blur = 0, ay = F.y - hS * 0.5;
      var zoom = function (f) { var A = (ay - y) * s; s *= f; y = ay - A / s; };
      String(sh.move || 'drift').split('+').forEach(function (mv) {
        switch (mv) {
          case 'push': zoom(lerp(1, 1.1, k)); break;
          case 'pull': zoom(lerp(1.13, 1, k)); break;
          case 'pan': x += lerp(-90, 90, k) / s; rot = lerp(-0.4, 0.4, k); break;
          case 'panL': x += lerp(90, -90, k) / s; rot = lerp(0.4, -0.4, k); break;
          case 'tilt': y += lerp(-200, 0, k) / s; break;
          case 'tiltUp': y += lerp(60, -200, k) / s; break;
          case 'truck': x += lerp(-170, 170, k) / s; par = { far: 0.28, near: 1.9 }; break;
          case 'truckL': x += lerp(170, -170, k) / s; par = { far: 0.28, near: 1.9 }; break;
          case 'crane': y += lerp(140, -40, k) / s; zoom(lerp(1.05, 1, k)); break;
          case 'shake': { var tt = T[i] + u; x += (Math.sin(tt * 7.3) + 0.5 * Math.sin(tt * 13.1)) * 7 / s; y += (Math.sin(tt * 8.7 + 1) + 0.5 * Math.sin(tt * 15.3)) * 6 / s; rot += 0.4 * Math.sin(tt * 5.1); break; }
          case 'focus': blur = lerp(8, 0, E.o3(u / Math.min(1.2, sh.dur))); break;
          case 'defocus': blur = lerp(0, 8, E.o3(u / Math.min(1.2, sh.dur))); break;
          case 'static': break;
          default: x += lerp(-12, 12, k) / s; zoom(lerp(1, 1.03, k));
        }
      });
      // cuts: whip out of the end of a shot into the next, smash punch-in
      var nx = SH[i + 1];
      if (nx && nx.cut === 'whip' && u > sh.dur - WHIP) x += Math.pow((u - (sh.dur - WHIP)) / WHIP, 2) * 700 / s;
      if (sh.cut === 'whip' && u < WHIP) x -= Math.pow(1 - u / WHIP, 2) * 700 / s;
      if (sh.cut === 'smash' && u < 0.35) { var q = 1 - u / 0.35; zoom(1 + 0.08 * q * q); x += Math.sin(u * 70) * 14 * q / s; rot += Math.sin(u * 55) * 0.8 * q; }
      // keep everyone whole: slide the camera so the visible cast sits inside x 90-990 (pull the camera back if they cannot fit)
      var vis = Object.keys(C).filter(function (k2) { return k2 !== sh.ots && (!near || k2 === fid); }), lo = 1e9, hi = -1e9;
      vis.forEach(function (k2) {
        var m = C[k2], hw = m.r.H * m.s * 0.3, a0 = m.x - hw, a1 = m.x + hw;
        if (/fall|lie|getup/.test(String(m.c.act))) { if (m.dir > 0) a1 = m.x + m.r.H * m.s * 1.05; else a0 = m.x - m.r.H * m.s * 1.05; }   // a lying body reaches one height past the feet
        lo = Math.min(lo, a0); hi = Math.max(hi, a1);
      });
      var sx0 = (lo - x) * s + 540, sx1 = (hi - x) * s + 540;
      if (sx1 - sx0 > 900) { s *= 900 / (sx1 - sx0); x = (lo + hi) / 2; } else if (sx0 < 90) x -= (90 - sx0) / s; else if (sx1 > 990) x += (sx1 - 990) / s;
      return { cam: [x, y, s, rot], par: par, blur: blur, C: C, F: F, fid: fid };
    }

    function render(t) {
      var i = at(t), sh = SH[i], u = t - T[i], P = PL[sh.set], cm = camera(i, u), g = GR(P, sh), nx = SH[i + 1];
      if (P.crowd) P.crowdK = sh.crowd || 0;
      DKL.show(P);
      DKL.frame(t, { cam: cm.cam, grade: Array.isArray(g) ? DKL.grade(g[0], g[1], u / Math.min(1.4, sh.dur)) : g, place: P, par: cm.par, blur: cm.blur });
      // whip blur on the moving layers only (subtitles stay sharp)
      var whip = (nx && nx.cut === 'whip' && u > sh.dur - WHIP) || (sh.cut === 'whip' && u < WHIP);
      ['dk-cam', 'dkl-near'].forEach(function (id) { document.getElementById(id).style.filter = whip ? 'url(#dks-whip)' : 'none'; });
      if (whip) document.getElementById('dkl-far').style.filter = 'url(#dks-whip)';
      // the cast
      Object.keys(RIG).forEach(function (id) { if (!cm.C[id]) RIG[id].hide(); });
      var near = sh.size === 'close' || sh.size === 'xclose';
      Object.keys(cm.C).forEach(function (id) {
        var m = cm.C[id], r = m.r, c = m.c, isO = id === sh.ots;
        var par = isO ? fg : castL; if (r.el.parentNode !== par) par.appendChild(r.el);
        r.el.style.zIndex = c.z || 200;   // z: who stands in front (a child hugged in front of the adult: z 210)
        var seat = P.seat && /sit/.test(String(c.act)) ? m.y - P.seat.y : 0;
        var q = { x: m.x, y: m.y, s: m.s, dir: m.dir, act: c.act || 'idle', u: u + (c.du || 0), t: T[i], emo: c.emo || 'calm', talk: c.talk, v: m.v, seatH: seat, hold: m.hold,
          role: isO ? null : id === cm.fid ? 'hero' : 'extra' };
        if (isO) {   // over the shoulder: this one stands in front of the camera, big, soft and dark, cut only by the bottom edge
          var sF = 1900 / r.H; q.x = c.ox || 300; q.y = 1180 + r.H * sF; q.s = sF; q.dir = c.dir || 1;
          r.draw(q); r.el.style.filter = 'blur(5px) brightness(.5)'; return;
        }
        r.draw(q); DKL.rim(r.el, P, 0.8);
        if (near && id !== cm.fid) { var b = r.box(); if (b.x0 < 0 || b.x1 > 1080) r.hide(); }
      });
      Object.keys(cm.C).forEach(function (id) { if (id !== sh.ots) RIG[id].track(); });
      if (o.each) o.each(t, S, sh, u, i);
      // cuts drawn over the picture: flash, dip to colour
      var a = 0, col = 'rgba(var(--light-rgb),1)';
      if (sh.cut === 'flash' && u < 0.16) a = 0.7 * (1 - u / 0.16);
      if (sh.cut === 'dip' && u < DIP) { a = 0.8 * (1 - u / DIP); col = sh.dipColor || '#22345E'; }
      if (nx && nx.cut === 'dip' && u > sh.dur - DIP) { a = 0.8 * ((u - (sh.dur - DIP)) / DIP); col = nx.dipColor || '#22345E'; }
      fx.style.opacity = a.toFixed(3); fx.style.background = col;
      // time-jump card (cut 'time'): slides in on the new shot, a light sweep crosses it, gone at 1.4 s
      if (sh.card && u < 1.4) {
        card.style.display = 'block'; if (card._t !== sh.card) { card.innerHTML = sh.card + '<i></i>'; card._t = sh.card; }
        var w = card.offsetWidth, h = card.offsetHeight, e = E.back(cl(u / 0.3, 0, 1)), cx = 513 - w / 2, cy = 640;
        card.style.transform = 'translate(' + (cx - (1 - e) * 160).toFixed(1) + 'px,' + (cy - h / 2).toFixed(1) + 'px)';
        card.lastChild.style.left = (lerp(-160, w + 40, cl((u - 0.3) / 0.7, 0, 1))).toFixed(0) + 'px';
        if (typeof LAYOUT !== 'undefined') LAYOUT.push({ kind: 'label', name: sh.card, x0: cx, y0: cy - h / 2, x1: cx + w, y1: cy + h / 2 });
      } else card.style.display = 'none';
      // subtitles: the phrase being said, its active word lit in the accent
      var ch = null; for (var j = 0; j < CH.length; j++) if (t >= CH[j].t0 && t < CH[j].t1) { ch = CH[j]; break; }
      if (!ch) { sub.style.display = 'none'; return; }
      sub.style.display = 'block';
      if (sub._c !== ch) { sub.innerHTML = ch.words.map(function (w) { return '<span>' + w.word + '</span>'; }).join(' '); sub._c = ch; }
      var sp = sub.children, on = -1; for (var n = 0; n < ch.words.length; n++) if (t >= ch.words[n].start - 0.02) on = n;
      for (var n2 = 0; n2 < sp.length; n2++) sp[n2].className = n2 === on ? 'on' : n2 > on ? 'f' : '';
      var sw = sub.offsetWidth, shh = sub.offsetHeight, sx = 513 - sw / 2, sy = 390 - shh / 2, pop = u < 0 ? 1 : 1;
      sub.style.transform = 'translate(' + sx.toFixed(1) + 'px,' + sy.toFixed(1) + 'px) scale(' + pop + ')';
      if (typeof LAYOUT !== 'undefined') LAYOUT.push({ kind: 'label', name: sub.textContent.slice(0, 40), x0: sx, y0: sy, x1: sx + sw, y1: sy + shh });
    }
    S.T = T; S.DUR = DUR;
    DKV.film({ dur: DUR, accent: o.accent || '#7CF5C8' }, build, function (t) { render(t); });
    return S;
  };
})();
