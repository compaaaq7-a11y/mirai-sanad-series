// =====================================================================
//  engine/safe.js: vertical (9:16) layout guard, shared by every kit with a vertical template (same file in each kit).
//  Classic script, load it right after engine/runtime.js. Does nothing visible in 16:9 except the end card if you call it.
//
//  The vertical layout (1080x1920) every Short follows, in screen px:
//    LABEL band   y 270-500, x 108-918 (10%-85% of the width: the right edge holds the like/comment buttons)
//    head top     y >= 520 (under the label band), faces inside x 65-940, y 250-1470
//    FRAMING (owner 11-02 "too zoomed, like a crop of a large video"; 12-11 "the character can be smaller, the scene should show
//    more"): wide shots carry the film, the whole place readable: the hero WHOLE (head to feet, feet on visible ground with floor
//    below them, y <= 1780) at 15-45% of the frame height (290-865 px; of its panel in a stacked top/bottom film) on >= 70% of the
//    film, the set around him (winning animated Shorts keep the hero at 16-40%). Close-ups (> 60%) are short deliberate beats, at
//    most 20% of the film; never under 15%. The hero box stays clear of all four edges on most frames.
//    key object   >= 12% of the frame height (230 px) and >= 65 px inside every edge
//
//    figure(kind, fn, name)       draw a whole thing inside fn: the engine MEASURES every mark drawn in it and stores the real
//                                 screen box (kits whose marks report through measure(), MEASURES = true: doodle-film). In those
//                                 kits a hero/extra/prop/key box typed by hand with track() fails the frame: a typed box can miss
//                                 the body (11-09: a tail and back ran off the left edge while the typed box sat inside).
//    unmeasured(fn)               draw something that may bleed (ground, sky wash, rays, glows) without being measured. Any mark drawn
//                                 OUTSIDE a figure() that a frame edge cuts through also fails the frame (11-09: a bowl, an oven and the loaf ran off the edge).
//    track(kind, x0, y0, x1, y1)  call INSIDE your character's / prop's transform with its LOCAL box; it is stored in screen px.
//                                 kinds: 'hero' (main character, whole body), 'face' (its head), 'key' (the beat's key object),
//                                 'panel' (screen box of a stacked panel), 'extra' (other people, pip({extra:true}) does it), 'prop' (a big set piece that must fit whole: a tank, a house; track('prop', ..., name)). The kit characters already call it.
//  Edges are checked in 16:9 too (hero, extras, props, key objects whole inside the frame); the other rules are vertical only.
//    labelY(h)                    screen y (centre) for a label of height h: above the hero's head, inside the label band.
//                                 The kit label helpers use it when you give no y.
//    keys(t0, dt, list)           list[i] for TT in [t0 + i*dt, ...): one shot per <= 2 s (dt 2.0), so no picture sits on 3 neighbouring 1-s stills.
//    endCard(t0, t1, [l1, l2])    last 2 s: the shot under it keeps playing (extend your payoff shot to DUR: the result stays
//                                 behind and keeps moving), two lines on a soft plate placed clear of face/hero/extra (endSpot) (default "Made with" / "ReelStyles"),
//                                 complete from its first frame, breathing. Layout checks skip it.
//  QA: every frame the runtime calls qaFrame(); tools/layout-check.mjs reads window.__qa and fails the film on any rule above.
// =====================================================================
const LAYOUT = [], QAV = (window.__qa = window.__qa || {}), QAS = (window.__qs = window.__qs || {});   // __qs[t] = { h, edge } of the main subject; tools/layout-check.mjs sums it over the film
const VSAFE = { lx0: 108, lx1: 918, ly0: 270, ly1: 500, headTop: 520, fx0: 65, fx1: 940, fy0: 250, fy1: 1470, edge: 65, hero: 0.15, wide: 0.45, close: 0.6, key: 0.12 };
let END = null;

const WHOLE = ['hero', 'extra', 'prop', 'key'], FIGS = [];   // FIGS: figures being drawn right now (nested: a prop in a hand grows both)
const measuring = () => typeof MEASURES !== 'undefined' && MEASURES === true;
function track(kind, x0, y0, x1, y1, name = '') {
  const m = ctx.getTransform(), pts = [[x0, y0], [x1, y0], [x0, y1], [x1, y1]].map(([x, y]) => [m.a * x + m.c * y + m.e, m.b * x + m.d * y + m.f]);
  const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
  LAYOUT.push({ kind, name, x0: Math.min(...xs), y0: Math.min(...ys), x1: Math.max(...xs), y1: Math.max(...ys), typed: !FIGS.length });
}
// the kit's mark functions call measure(localPts, pad) for every mark; pad = half the stroke plus the wobble, in local px
// A mark drawn outside any figure() (a bowl, an oven, a loaf the builder never declared) is checked too: one that straddles the
// left/right/top edge is a cut-off object and fails the frame. A mark wholly off screen (the world strip) is fine.
function measure(pts, pad = 0) {
  if (UNM) return;
  const m = ctx.getTransform(), p = pad * Math.hypot(m.a, m.b), b = { x0: 1e9, y0: 1e9, x1: -1e9, y1: -1e9 };
  for (const [x, y] of pts) {
    const X = m.a * x + m.c * y + m.e, Y = m.b * x + m.d * y + m.f;
    if (X - p < b.x0) b.x0 = X - p; if (X + p > b.x1) b.x1 = X + p; if (Y - p < b.y0) b.y0 = Y - p; if (Y + p > b.y1) b.y1 = Y + p;
  }
  if (!FIGS.length) { if ((b.x0 < 0 && b.x1 > 0) || (b.x0 < W && b.x1 > W) || (b.y0 < 0 && b.y1 > 0)) LAYOUT.push({ kind: 'loose', ...b }); return; }
  for (const f of FIGS) { if (b.x0 < f.x0) f.x0 = b.x0; if (b.x1 > f.x1) f.x1 = b.x1; if (b.y0 < f.y0) f.y0 = b.y0; if (b.y1 > f.y1) f.y1 = b.y1; }
}
// things that may bleed past the frame or their figure on purpose (ground, sky wash, light rays, drifting motes): drawn, not measured
let UNM = 0;
function unmeasured(fn) { const open = FIGS.splice(0); UNM++; try { fn(); } finally { UNM--; FIGS.push(...open); } }
function figure(kind, fn, name = '') {
  const f = { kind, name, x0: 1e9, y0: 1e9, x1: -1e9, y1: -1e9 };
  const unm = UNM, n0 = LAYOUT.length; UNM = 0;   // a figure inside unmeasured() (a set that bleeds, with a prop in it) still measures its own marks
  FIGS.push(f);
  try { fn(); } finally { FIGS.splice(FIGS.lastIndexOf(f), 1); UNM = unm; }
  // a box the author typed with track() inside the figure names the thing itself (a soft shadow or glow around it is painted
  // too): in kits without MEASURES that typed box stands and the painted one is dropped (12-14 sweep: logo-reveal-light plinth)
  if (!measuring() && LAYOUT.slice(n0).some((b) => b.kind === kind)) return f;
  if (f.x1 > f.x0) { if ((kind !== 'prop' && kind !== 'extra') || (f.x1 > 0 && f.x0 < W && f.y1 > 0 && f.y0 < H)) LAYOUT.push(f); }   // a prop or extra wholly off the frame (flying in) is not on screen yet; a hero or key object off the frame still fails
  else if (measuring() || canvasKit()) QA_NOTES.push(`${kind} ${name || ''} drew no measured marks: draw it on the film's canvas inside the figure so the check can see it`);
  return f;
}
// 12-14: figure() measures in every canvas kit. A kit whose mark functions call measure() (MEASURES = true) does it itself; in the
// others the film's canvas is watched: a path (or Path2D) keeps the box of its points, and what is PAINTED inside an open figure
// (fill, stroke, fillRect, drawImage, text; never a clip) grows that figure's box. Before this, a figure in such a kit measured
// nothing and dropped out of every check without a word (blind judge 11-11: a helicopter wrapped in figure('prop') ran off the
// right edge and no check saw it).
const canvasKit = () => typeof CanvasRenderingContext2D !== 'undefined' && typeof ctx !== 'undefined' && ctx instanceof CanvasRenderingContext2D;   // asked at draw time: runtime.js may make ctx after this file loads
(function () {
  if (typeof CanvasRenderingContext2D === 'undefined') return;
  const P = CanvasRenderingContext2D.prototype, main = (c) => typeof ctx !== 'undefined' && c === ctx;
  const watch = (c) => FIGS.length && !UNM && !measuring() && main(c);
  const grow = (c, b, pad, local) => {   // b = [x0, y0, x1, y1]; local: in the context's current transform (else already screen px)
    if (!b || b[2] < b[0]) return;
    const m = local ? c.getTransform() : { a: 1, b: 0, c: 0, d: 1, e: 0, f: 0 }, p = pad * Math.hypot(m.a, m.b);
    for (const [x, y] of [[b[0], b[1]], [b[2], b[1]], [b[0], b[3]], [b[2], b[3]]]) {
      const X = m.a * x + m.c * y + m.e, Y = m.b * x + m.d * y + m.f;
      for (const f of FIGS) { if (X - p < f.x0) f.x0 = X - p; if (X + p > f.x1) f.x1 = X + p; if (Y - p < f.y0) f.y0 = Y - p; if (Y + p > f.y1) f.y1 = Y + p; }
    }
  };
  const box = (x, y, w, h) => [[x, y], [x + w, y + h]];
  const pts = {   // path method → the local points that bound what it adds
    moveTo: (a) => [[a[0], a[1]]], lineTo: (a) => [[a[0], a[1]]],
    quadraticCurveTo: (a) => [[a[0], a[1]], [a[2], a[3]]], bezierCurveTo: (a) => [[a[0], a[1]], [a[2], a[3]], [a[4], a[5]]],
    arcTo: (a) => [[a[0], a[1]], [a[2], a[3]]], arc: (a) => box(a[0] - a[2], a[1] - a[2], 2 * a[2], 2 * a[2]),
    ellipse: (a) => { const r = Math.max(a[2], a[3]); return box(a[0] - r, a[1] - r, 2 * r, 2 * r); },
    rect: (a) => box(a[0], a[1], a[2], a[3]), roundRect: (a) => box(a[0], a[1], a[2], a[3]),
  };
  // the open path's box is kept in SCREEN px (the transform can change between path calls): ctx.__pb, reset by beginPath
  const add = (bb, c, list, local) => { const m = local ? c.getTransform() : null; for (const [x, y] of list) { const X = m ? m.a * x + m.c * y + m.e : x, Y = m ? m.b * x + m.d * y + m.f : y;
    if (X < bb[0]) bb[0] = X; if (Y < bb[1]) bb[1] = Y; if (X > bb[2]) bb[2] = X; if (Y > bb[3]) bb[3] = Y; } };
  const nb = () => [1e9, 1e9, -1e9, -1e9];
  const bp = P.beginPath; P.beginPath = function (...a) { if (main(this)) this.__pb = nb(); return bp.apply(this, a); };
  for (const k of Object.keys(pts)) {
    const o = P[k]; if (typeof o !== 'function') continue;
    P[k] = function (...a) { if (main(this)) try { add(this.__pb || (this.__pb = nb()), this, pts[k](a), true); } catch (e) { /* never break drawing */ } return o.apply(this, a); };
  }
  if (typeof Path2D !== 'undefined') {   // a Path2D keeps its LOCAL box (it is painted under the transform current at fill time)
    const Q = Path2D.prototype;
    for (const k of Object.keys(pts)) {
      const o = Q[k]; if (typeof o !== 'function') continue;
      Q[k] = function (...a) { try { add(this.__bb || (this.__bb = nb()), null, pts[k](a), false); } catch (e) { /* never break drawing */ } return o.apply(this, a); };
    }
  }
  for (const k of ['fill', 'stroke']) {   // paint time: a Path2D argument or the open path
    const o = P[k];
    P[k] = function (...a) {
      if (watch(this)) try { const pad = k === 'stroke' ? this.lineWidth / 2 : 0, p2 = a[0] && typeof a[0] === 'object' ? a[0] : null;
        if (p2) grow(this, p2.__bb, pad, true); else grow(this, this.__pb, pad, false); } catch (e) { /* never break drawing */ }
      return o.apply(this, a);
    };
  }
  const rects = { fillRect: (a) => [a[0], a[1], a[0] + a[2], a[1] + a[3]], strokeRect: (a) => [a[0], a[1], a[0] + a[2], a[1] + a[3]],
    drawImage: (a) => a.length >= 9 ? [a[5], a[6], a[5] + a[7], a[6] + a[8]] : a.length >= 5 ? [a[1], a[2], a[1] + a[3], a[2] + a[4]] : [a[1], a[2], a[1] + (a[0].width || 0), a[2] + (a[0].height || 0)] };
  for (const k of Object.keys(rects)) {
    const o = P[k]; if (typeof o !== 'function') continue;
    P[k] = function (...a) { if (watch(this)) try { const r = rects[k](a); grow(this, [Math.min(r[0], r[2]), Math.min(r[1], r[3]), Math.max(r[0], r[2]), Math.max(r[1], r[3])], k === 'strokeRect' ? this.lineWidth / 2 : 0, true); } catch (e) { /* never break drawing */ } return o.apply(this, a); };
  }
  for (const k of ['fillText', 'strokeText']) {
    const o = P[k]; if (typeof o !== 'function') continue;
    P[k] = function (...a) {
      if (watch(this)) try {
        const mt = this.measureText(String(a[0])), w = a[3] != null ? Math.min(mt.width, a[3]) : mt.width;
        const l = mt.actualBoundingBoxLeft ?? 0, asc = mt.actualBoundingBoxAscent ?? 0, desc = mt.actualBoundingBoxDescent ?? 0;
        grow(this, [a[1] - l, a[2] - asc, a[1] - l + w, a[2] + desc], 0, true);
      } catch (e) { /* never break drawing */ }
      return o.apply(this, a);
    };
  }
})();
const QA_NOTES = [];
function qaNote(msg) { QA_NOTES.push(msg); }   // any engine/character code can fail the frame with a one-line fix (e.g. pip: feet float)
const vertical = () => H > W;
const firstOf = (k) => LAYOUT.find((b) => b.kind === k);

function labelY(h) {
  const hero = firstOf('hero'), face = firstOf('face'), top = Math.min(hero ? hero.y0 : 1e9, face ? face.y0 : 1e9);
  const lo = VSAFE.ly0 + h / 2;
  return top < 1e9 ? Math.max(lo, Math.min(top - 30 - h / 2, VSAFE.fy1 - h / 2)) : lo + 60;
}
function keys(t0, dt, list) { return list[clamp(Math.floor((TT - t0) / dt), 0, list.length - 1)]; }

function endCard(t0, t1, lines = ['Made with', 'ReelStyles']) { END = { t0, t1, lines }; }
// End card: a soft plate behind the two lines only (no full-frame dim), put where it covers no face/hero/extra of THIS frame.
// Stateless on purpose: the renderer may draw frames out of order or in separate pages, so the spot is a pure function of the
// frame's boxes. 9:16: the label band (above heads, by the framing rule) comes first; 16:9: top band, then bottom.
function endSpot(w, h) {
  const v = vertical(), pr = v ? [375, 1360, 1180] : [h / 2 + 24, H - h / 2 - 40];
  const cx = v ? (VSAFE.lx0 + VSAFE.lx1) / 2 : W / 2, wt = { face: 20, hero: 8, extra: 8, key: v ? 6 : 0 }   // 16:9: key objects fill the frame, weighing them made the spot jump between top and bottom;
  const cost = (y) => { const r = { x0: cx - w / 2 * 1.03, x1: cx + w / 2 * 1.03, y0: y - h / 2 * 1.03, y1: y + h / 2 * 1.03 }; let c = 0; for (const b of LAYOUT) if (wt[b.kind]) c += wt[b.kind] * ov(r, b); return c < 0.01 * w * h ? 0 : c; };   // a sliver of overlap is clear (no flicker between spots)
  const cand = [...pr];
  if (v) for (let y = h / 2 + VSAFE.fy0 + 10; y <= H - h / 2 - 450; y += 40) cand.push(y);   // 9:16 may scan on; 16:9 picks between top and bottom only (a scan made the spot jump)
  let best = cand[0], bc = 1e18;
  for (const y of cand) { const c = cost(y); if (c < bc - 1) { bc = c; best = y; } if (bc === 0) break; }   // first clear spot in the preference order wins
  return { cx, cy: best };
}
// endBox(): the plate box of THIS frame ({x0,y0,x1,y1,cx,cy,w,h}, screen px; null outside the end window). A pure function of END, the
// text and the frame's LAYOUT boxes (no state between frames). A kit that draws its own plate or dim for the end card calls it
// AFTER its characters are tracked and follows the box (or drops its plate: the shared one already holds the text).
function endMetrics() {
  const font = typeof HAND !== 'undefined' ? HAND : SERIF, v = vertical(), mx = v ? 730 : 1400, sz = [v ? 88 : 96, v ? 96 : 108], txt = [END.lines[0], END.lines[1] || ''], px = [];
  ctx.save();
  for (let i = 0; i < 2; i++) { ctx.font = `700 ${sz[i]}px ${font}`; const w = ctx.measureText(txt[i]).width; px[i] = w > mx ? Math.floor(sz[i] * mx / w) : sz[i]; }   // 10-25: wide fonts ran off the frame
  const two = !!txt[1], lh = [px[0] * 1.08, two ? px[1] * 1.08 : 0], pad = v ? 24 : 36;
  ctx.font = `700 ${px[0]}px ${font}`; let tw = ctx.measureText(txt[0]).width;
  if (two) { ctx.font = `700 ${px[1]}px ${font}`; tw = Math.max(tw, ctx.measureText(txt[1]).width); }
  ctx.restore();
  return { font, txt, px, two, lh, pad, pw: tw + 2 * pad + 28, ph: lh[0] + lh[1] + 2 * pad };
}
function endBox(pad = 0, minW = 0, minH = 0, own = false) {   // a kit with its own plate asks for the plate box: pad px around the text, at least minW x minH; own = the kit draws the text too (the shared card then draws nothing)
  if (!END || TT < END.t0 || TT > END.t1 + 0.1) return null;
  if (pad || minW || minH || own) END.req = { pad, minW, minH, own };   // set and consumed inside one frame (drawEnd clears it), never carried to the next
  const q = END.req || { pad: 0, minW: 0, minH: 0, own: false }, m = endMetrics(), w = Math.max(m.pw + 2 * q.pad, q.minW), h = Math.max(m.ph + 2 * q.pad, q.minH), { cx, cy } = endSpot(w, h);
  return { x0: cx - w / 2, y0: cy - h / 2, x1: cx + w / 2, y1: cy + h / 2, cx, cy, w, h, kit: !!(q.pad || q.minW || q.minH || q.own), own: q.own, m };
}
function drawEnd() {
  const eb = endBox();
  if (!eb) return;
  if (!eb.own) {
    const { font, txt, px, two, lh, pad } = eb.m, k = 1 + 0.015 * Math.sin((TT - END.t0) * 3), { cx, cy } = eb, pw = eb.m.pw, ph = eb.m.ph;
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1;
    ctx.translate(cx, cy); ctx.scale(k, k);
    if (!eb.kit) {
      ctx.shadowColor = 'rgba(0,0,0,0.45)'; ctx.shadowBlur = 36; ctx.fillStyle = 'rgba(12,9,7,0.7)';
      ctx.beginPath(); ctx.roundRect(-pw / 2, -ph / 2, pw, ph, 38); ctx.fill();
    }
    ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = 10; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = '#f7f1e3';
    let y = -ph / 2 + pad;
    for (let i = 0; i < (two ? 2 : 1); i++) { ctx.font = `700 ${px[i]}px ${font}`; ctx.fillText(txt[i], 0, y + lh[i] / 2); y += lh[i]; }
    ctx.restore();
  }
  LAYOUT.push({ kind: 'end', x0: eb.x0, y0: eb.y0, x1: eb.x1, y1: eb.y1 });
  END.req = null;
}

const ov = (a, b) => Math.max(0, Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0)) * Math.max(0, Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0));
function qaFrame() {
  const t = Math.round(TT * 100) / 100, out = QA_NOTES.splice(0);
  if (END && TT >= END.t0) { QAV[t] = out; return; }
  if (measuring()) for (const b of LAYOUT) if (b.typed && WHOLE.includes(b.kind))
    out.push(`${b.kind} ${b.name || ''} box typed by hand with track(): draw it inside figure('${b.kind}', () => { ... }) so the engine measures what is really drawn`);
  if (measuring()) for (const [side, hit] of [['left', (b) => b.x0 < 0 && b.x1 > 0], ['right', (b) => b.x0 < W && b.x1 > W], ['top', (b) => b.y0 < 0 && b.y1 > 0]]) {
    const c = LAYOUT.filter((b) => b.kind === 'loose' && hit(b));
    if (c.length) out.push(`${c.length} mark(s) of something not drawn inside figure() are cut by the ${side} edge (x ${Math.round(Math.min(...c.map((b) => b.x0)))}-${Math.round(Math.max(...c.map((b) => b.x1)))}, y ${Math.round(Math.min(...c.map((b) => b.y0)))}-${Math.round(Math.max(...c.map((b) => b.y1)))}): move the object inward or pull the camera back; wrap it in figure('prop', () => ...) to check it whole, or in unmeasured(() => ...) if it may bleed (ground, sky)`);
  }
  {   // 12-16 (from explainer-video readcheck): two labels on top of each other read as one smudge; both aspects. A box inside another
    // (a text in its own plate, a badge on its card) is one label. layout-check drops runs under 0.75 s (cross-fades, entrances).
    const ls = LAYOUT.filter((b) => b.kind === 'label'), area = (b) => Math.max(1, (b.x1 - b.x0) * (b.y1 - b.y0));
    const inside = (a, b) => a.x0 >= b.x0 - 2 && a.y0 >= b.y0 - 2 && a.x1 <= b.x1 + 2 && a.y1 <= b.y1 + 2;
    const box = (b) => `${b.name ? `"${b.name}" ` : ''}at x ${Math.round(b.x0)}-${Math.round(b.x1)} y ${Math.round(b.y0)}-${Math.round(b.y1)}`;
    for (let i = 0; i < ls.length; i++) for (let j = i + 1; j < ls.length; j++) {
      const a = ls[i], b = ls[j], r = ov(a, b) / Math.min(area(a), area(b));
      if (r > 0.32 && !inside(a, b) && !inside(b, a)) out.push(`label ${box(a)} overlaps label ${box(b)} (${Math.round(r * 100)}% of the smaller): move one, or show them one after the other`);
    }
  }
  if (!vertical()) {   // 16:9: whole things stay inside the frame (ground, sky and feet may bleed)
    for (const e of LAYOUT) if (WHOLE.includes(e.kind) && (e.x0 < 0 || e.x1 > W || e.y0 < 0))
      out.push(`${e.kind} ${e.name || ''} cut by the ${e.x0 < 0 ? 'left' : e.x1 > W ? 'right' : 'top'} edge (box x ${Math.round(e.x0)}-${Math.round(e.x1)}, top ${Math.round(e.y0)}): move it inward or pull the camera back`);
    QAV[t] = out; return;
  }
  const heroes = LAYOUT.filter((b) => b.kind === 'hero'), faces = LAYOUT.filter((b) => b.kind === 'face');
  const labels = LAYOUT.filter((b) => b.kind === 'label'), panels = LAYOUT.filter((b) => b.kind === 'panel');
  if (!heroes.length && !LAYOUT.some((b) => b.kind === 'key')) out.push(measuring() ? 'nothing tracked: draw the main character inside figure("hero", () => { ... }) (the kit characters do it), or the main object inside figure("key", ...)' : 'nothing tracked: call track("hero", ...) + track("face", ...) in your character, or track("key", ...) on the main object of the shot (engine/safe.js)');
  for (const h of heroes) {
    const pan = panels.find((p) => h.y0 >= p.y0 - 40 && h.y0 < p.y1), ref = pan ? pan.y1 - pan.y0 : H;
    const vis = Math.min(h.y1, pan ? pan.y1 : H) - Math.max(h.y0, pan ? pan.y0 : 0);
    if (vis < VSAFE.hero * ref) out.push(`hero ${Math.round(vis)} px tall = ${Math.round(100 * vis / ref)}% of the ${pan ? 'panel' : 'frame'} (need >= 15%): move the camera in a little`);
    if (h.x0 < 0 || h.x1 > W) out.push(`hero cut by the ${h.x0 < 0 ? 'left' : 'right'} edge (box x ${Math.round(h.x0)}-${Math.round(h.x1)}): centre him or pull the camera back`);
    if (h.y0 < 0) out.push(`hero cut by the top edge (box y ${Math.round(h.y0)}): pull the camera back or lower him`);
    if (h.y0 < VSAFE.fy0 - 135) out.push(`hero top at y ${Math.round(h.y0)} (head in the top UI band): lower him so the head top is at y >= ${VSAFE.headTop}`);
  }
  for (const e of LAYOUT.filter((b) => b.kind === 'extra' || b.kind === 'prop')) if (e.x0 < 0 || e.x1 > W || e.y0 < 0) out.push(`${e.kind} ${e.name || 'figure'} cut by the ${e.x0 < 0 ? 'left' : e.x1 > W ? 'right' : 'top'} edge (box x ${Math.round(e.x0)}-${Math.round(e.x1)}, top ${Math.round(e.y0)}): widen the shot or move it inward (only sky, ground and feet bleed)`);
  const main = heroes.length ? heroes : LAYOUT.filter((b) => b.kind === 'key');   // the main subject: biggest hero, else biggest key object
  if (main.length) {
    const m = main.reduce((a, b) => (b.y1 - b.y0 > a.y1 - a.y0 ? b : a)), pan = panels.find((p) => m.y0 >= p.y0 - 40 && m.y0 < p.y1);
    const y0 = pan ? pan.y0 : 0, y1 = pan ? pan.y1 : H;   // in a stacked panel the panel is the frame
    QAS[t] = { h: (Math.min(m.y1, y1) - Math.max(m.y0, y0)) / (y1 - y0), edge: m.x0 <= 2 ? 'left' : m.x1 >= W - 2 ? 'right' : m.y0 <= y0 + 2 ? 'top' : m.y1 >= y1 - 2 ? 'bottom' : '' };
  }
  for (const f of faces) {
    if (f.x0 < VSAFE.fx0 || f.x1 > VSAFE.fx1 || f.y0 < VSAFE.fy0 || f.y1 > VSAFE.fy1) out.push(`face box x ${Math.round(f.x0)}-${Math.round(f.x1)} y ${Math.round(f.y0)}-${Math.round(f.y1)} is outside x ${VSAFE.fx0}-${VSAFE.fx1}, y ${VSAFE.fy0}-${VSAFE.fy1}`);
  }
  for (const l of labels) {
    if (l.x0 < VSAFE.lx0 - 2 || l.x1 > VSAFE.lx1 + 2) out.push(`label "${l.name}" x ${Math.round(l.x0)}-${Math.round(l.x1)} outside x ${VSAFE.lx0}-${VSAFE.lx1}: shorten it or let it wrap`);
    if (l.y0 < VSAFE.fy0 - 2 || l.y1 > VSAFE.fy1 + 2) out.push(`label "${l.name}" y ${Math.round(l.y0)}-${Math.round(l.y1)} outside y ${VSAFE.fy0}-${VSAFE.fy1}`);
    for (const f of faces) if (ov(l, f) > 0) out.push(`label "${l.name}" covers the face: give no y (auto above the head) or lower the hero's head to y >= ${VSAFE.headTop}`);
    for (const h of heroes) { const a = ov(l, h) / ((l.x1 - l.x0) * (l.y1 - l.y0) || 1); if (a > 0.15) out.push(`label "${l.name}" covers the body (${Math.round(a * 100)}% of the label): move it into the band y ${VSAFE.ly0}-${VSAFE.ly1}, head top below y ${VSAFE.headTop}`); }
  }
  for (const k of LAYOUT.filter((b) => b.kind === 'key')) {
    if (k.y1 - k.y0 < VSAFE.key * H) out.push(`key object "${k.name}" ${Math.round(k.y1 - k.y0)} px tall (need >= ${VSAFE.key * H}): scale it up or cut in close`);
    if (k.x0 < VSAFE.edge || k.x1 > W - VSAFE.edge || k.y0 < VSAFE.edge) out.push(`key object "${k.name}" within ${VSAFE.edge} px of an edge (x ${Math.round(k.x0)}-${Math.round(k.x1)}, top ${Math.round(k.y0)})`);
  }
  QAV[t] = out;
}
