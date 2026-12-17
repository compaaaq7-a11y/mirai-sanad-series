// Shared helpers for the app-style shots: 3D camera world, marks, words, clip cards, squiggle lines and a light app palette.
import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, OffthreadVideo, Sequence} from 'remotion';
import {CL, lerp} from './easing';
import {resolveSrc, Logo} from './assets';
import {SH, TITLE, W} from './text';
import {UI_FAMILY} from './fonts';

export {CL, lerp, W};
export const EOUT = Easing.bezier(0.16, 1, 0.3, 1);       // fast arrive, soft land
export const SMOOTH = Easing.bezier(0.45, 0, 0.25, 1);    // camera: smooth in and out
export const GLIDE = Easing.bezier(0.45, 0, 0.3, 1);
export const LIN = (t: number) => t;
/** progress 0..1 of frame f between a and b (default easing: fast arrive, soft land) */
export const pr = (f: number, a: number, b: number, e: (t: number) => number = EOUT) => interpolate(f, [a, b], [0, 1], {...CL, easing: e});

/** light app palette (neutral) */
export const APP = {bg: '#ffffff', side: '#fafafa', text: '#191919', muted: '#656565', ph: '#767676', edge: '#d9d9d9', sel: '#e4e3e3',
  line: '#e4e3e3', blue: '#2b56a6', add: '#2e8b3e', brand: '#5b6ee1'};
/** interface text; weights map onto the three loaded weights (400, 500, 700) */
export const ui = (size: number, w = 400, color = APP.text): React.CSSProperties => ({fontFamily: UI_FAMILY, fontSize: size,
  fontWeight: w >= 560 ? 700 : w >= 430 ? 500 : 400, color, letterSpacing: '-0.006em', whiteSpace: 'nowrap', lineHeight: 1.25});

/** a logo image of a given size, optionally turning */
export const Mark: React.FC<{logo: Logo; s: number; spin?: number; style?: React.CSSProperties}> = ({logo, s, spin = 0, style}) =>
  <Img src={resolveSrc(logo.src)} style={{width: s, height: s, display: 'block', flex: 'none', objectFit: 'contain', transform: spin ? `rotate(${spin}deg)` : undefined, ...style}} />;

/** a neutral drawn mark (eight-armed asterisk) for the demo assistant */
export const Asterisk: React.FC<{s: number; color?: string; spin?: number; style?: React.CSSProperties}> = ({s, color = APP.brand, spin = 0, style}) =>
  <svg width={s} height={s} viewBox="0 0 24 24" style={{display: 'block', flex: 'none', transform: spin ? `rotate(${spin}deg)` : undefined, ...style}}>
    {[0, 45, 90, 135].map((a) => <line key={a} x1="12" y1="3" x2="12" y2="21" stroke={color} strokeWidth="2.8" strokeLinecap="round" transform={`rotate(${a} 12 12)`} />)}
  </svg>;

/** frosted glass with body: smoked fill, fine white edge, top highlight */
export const frosted = (lift = 0, r = 36): React.CSSProperties => ({boxSizing: 'border-box', borderRadius: r,
  background: `linear-gradient(160deg, ${W(0.085 + lift)} 0%, ${W(0.03)} 55%, ${W(0.05)} 100%), rgba(16,16,18,0.82)`,
  boxShadow: `inset 0 0 0 1.5px ${W(0.17 + lift)}, inset 0 2px 0 ${W(0.2)}, 0 30px 80px rgba(0,0,0,0.45)`});

/* ---- 3D camera: a pose = the point (cx, cy) the camera looks at, screen scale s of the z=0 plane, tilt ---- */
export type Pose = {cx: number; cy: number; s: number; ry: number; rx: number};
export const PERSP = 1400;
export const dOf = (s: number) => PERSP * (1 - 1 / s);
export const mixPose = (a: Pose, b: Pose, t: number): Pose => ({cx: lerp(a.cx, b.cx, t), cy: lerp(a.cy, b.cy, t), s: lerp(a.s, b.s, t), ry: lerp(a.ry, b.ry, t), rx: lerp(a.rx, b.rx, t)});
/** children in world px; the pose's (cx, cy) lands on screen (540, vy). Optional mask (screen space). */
export const World: React.FC<{p: Pose; vy: number; mask?: string; children: React.ReactNode}> = ({p, vy, mask, children}) =>
  <AbsoluteFill style={{maskImage: mask, WebkitMaskImage: mask, perspective: PERSP, perspectiveOrigin: `540px ${vy}px`}}>
    <div style={{position: 'absolute', left: 0, top: 0, transformStyle: 'preserve-3d', transformOrigin: '0 0',
      transform: `translate3d(540px, ${vy}px, ${dOf(p.s).toFixed(2)}px) rotateX(${p.rx.toFixed(3)}deg) rotateY(${p.ry.toFixed(3)}deg) translate3d(${(-p.cx).toFixed(2)}px, ${(-p.cy).toFixed(2)}px, 0px)`}}>
      {children}
    </div>
  </AbsoluteFill>;
/** a box placed at world (x, y) by its centre */
export const At: React.FC<{x: number; y: number; w: number; h: number; z?: number; style?: React.CSSProperties; children?: React.ReactNode}> = ({x, y, w, h, z = 0, style, children}) =>
  <div style={{position: 'absolute', left: x - w / 2, top: y - h / 2, width: w, height: h, transform: z ? `translateZ(${z}px)` : undefined, transformStyle: 'preserve-3d', ...style}}>{children}</div>;

/** smooth camera through keyframes: continuous speed through every key, eases only at the ends, no overshoot */
export type CamKey = {f: number; p: Pose; vy: number};
const CH = ['cx', 'cy', 's', 'ry', 'rx'] as const;
export const camPath = (keys: CamKey[], f: number): {p: Pose; vy: number} => {
  const n = keys.length;
  if (f <= keys[0].f) return keys[0];
  if (f >= keys[n - 1].f) return keys[n - 1];
  let i = 0; while (keys[i + 1].f <= f) i++;
  const val = (k: number, c: string) => c === 'vy' ? keys[k].vy : keys[k].p[c as keyof Pose];
  const tang = (k: number, c: string) => {
    if (k === 0 || k === n - 1) return 0;
    const a = val(k, c) - val(k - 1, c), b = val(k + 1, c) - val(k, c);
    if (a * b <= 0) return 0;
    return (val(k + 1, c) - val(k - 1, c)) / (keys[k + 1].f - keys[k - 1].f);
  };
  const f0 = keys[i].f, f1 = keys[i + 1].f, h = f1 - f0, t = (f - f0) / h;
  const t2 = t * t, t3 = t2 * t;
  const herm = (c: string) => (2 * t3 - 3 * t2 + 1) * val(i, c) + (t3 - 2 * t2 + t) * h * tang(i, c) + (-2 * t3 + 3 * t2) * val(i + 1, c) + (t3 - t2) * h * tang(i + 1, c);
  const p = Object.fromEntries(CH.map((c) => [c, herm(c)])) as Pose;
  return {p, vy: herm('vy')};
};

/* ---- words: title face caps, white, one white block (dark text) ---- */
export const Block: React.FC<{p: number; children: React.ReactNode}> = ({p, children}) => (
  <span style={{position: 'relative', display: 'inline-block', padding: '0 .14em', textShadow: 'none'}}>
    <span style={{position: 'absolute', left: 0, right: 0, top: '0.02em', bottom: '0.06em', background: '#fff', borderRadius: 8, transformOrigin: '0 50%', transform: `scaleX(${p})`}} />
    <span style={{position: 'relative', color: p > 0.5 ? '#111214' : '#fff', textShadow: p > 0.5 ? 'none' : SH}}>{children}</span>
  </span>
);
export const rise = (f: number, at: number, out = 1e9, dist = 26): React.CSSProperties => {
  const a = pr(f, at, at + 10), o = pr(f, out, out + 7, Easing.bezier(0.7, 0, 0.84, 0));
  return {opacity: Math.min(1, a * 1.6) * (1 - o), transform: `translateY(${((1 - a) * dist - o * 14).toFixed(2)}px)`};
};
/** one line of words centred on x540 at `top`; `hl` = index of the word that takes the white block at frame `hlAt` */
export const Words: React.FC<{f: number; at: number; out?: number; top: number; size: number; words: string[]; hl?: number; hlAt?: number}> = ({f, at, out = 1e9, top, size, words, hl = -1, hlAt = 0}) => {
  if (f < at || f > out + 8) return null;
  const p = pr(f, hlAt, hlAt + 7, Easing.bezier(0.4, 0, 0.2, 1));
  return <div style={{position: 'absolute', left: 0, width: 1080, top, display: 'flex', justifyContent: 'center', ...rise(f, at, out)}}>
    <div style={{...TITLE, fontSize: size, color: '#fff', textShadow: SH, whiteSpace: 'nowrap', display: 'flex', gap: size * 0.24, alignItems: 'center'}}>
      {words.map((w, i) => i === hl ? <Block key={i} p={f >= hlAt ? p : 0}>{w}</Block> : <span key={i}>{w}</span>)}
    </div>
  </div>;
};

/** a clip in a rounded card; plays from local frame `at` (trimmed `from` frames in); cover-fit then zoomed about (fx, fy) */
export const Clip: React.FC<{src: string; w: number; h: number; at: number; from?: number; zoom?: number; fx?: number; fy?: number; r?: number; ar?: number; style?: React.CSSProperties}> =
  ({src, w, h, at, from = 0, zoom = 1, fx = 0.5, fy = 0.5, r = 28, ar = 16 / 9, style}) => {
  const cw = Math.max(w, h * ar) * zoom, chh = cw / ar;
  return <div style={{position: 'relative', width: w, height: h, borderRadius: r, overflow: 'hidden', background: '#000', ...style}}>
    <Sequence from={at - from} layout="none">
      <OffthreadVideo src={resolveSrc(src)} muted style={{position: 'absolute', left: (w - cw) * fx, top: (h - chh) * fy, width: cw, height: chh, maxWidth: 'none'}} />
    </Sequence>
  </div>;
};

/* ---- squiggle: a wavy line from a to b (n waves, amplitude amp), sampled; partial draw and point-at-fraction ---- */
export type Pt = {x: number; y: number};
export const squiggle = (a: Pt, b: Pt, amp: number, n: number, steps = 90): Pt[] => {
  const dx = b.x - a.x, dy = b.y - a.y, L = Math.hypot(dx, dy), nx = -dy / L, ny = dx / L;
  return Array.from({length: steps + 1}, (_, i) => {
    const t = i / steps, w = Math.sin(t * Math.PI * 2 * n) * amp * Math.sin(t * Math.PI);
    return {x: a.x + dx * t + nx * w, y: a.y + dy * t + ny * w};
  });
};
const segLen = (pts: Pt[]) => { const c = [0]; for (let i = 1; i < pts.length; i++) c.push(c[i - 1] + Math.hypot(pts[i].x - pts[i - 1].x, pts[i].y - pts[i - 1].y)); return c; };
export const pointAt = (pts: Pt[], u: number): Pt => {
  const c = segLen(pts), L = c[c.length - 1], d = Math.max(0, Math.min(1, u)) * L;
  let i = 1; while (i < c.length - 1 && c[i] < d) i++;
  const t = (d - c[i - 1]) / Math.max(1e-6, c[i] - c[i - 1]);
  return {x: lerp(pts[i - 1].x, pts[i].x, t), y: lerp(pts[i - 1].y, pts[i].y, t)};
};
export const pathOf = (pts: Pt[], u = 1) => {
  if (u <= 0) return '';
  const c = segLen(pts), L = c[c.length - 1], d = u * L; let s = `M${pts[0].x.toFixed(1)} ${pts[0].y.toFixed(1)}`;
  for (let i = 1; i < pts.length; i++) {
    if (c[i] <= d) s += ` L${pts[i].x.toFixed(1)} ${pts[i].y.toFixed(1)}`;
    else { const p = pointAt(pts, u); s += ` L${p.x.toFixed(1)} ${p.y.toFixed(1)}`; break; }
  }
  return s;
};
/** dotted line: round dots every `gap` px */
export const Dotted: React.FC<{d: string; color?: string; dot?: number; gap?: number}> = ({d, color = W(0.62), dot = 7, gap = 17}) =>
  <path d={d} fill="none" stroke={color} strokeWidth={dot} strokeLinecap="round" strokeDasharray={`0 ${gap}`} />;
/** a 0 -> 1 -> 0 bump over `len` frames from `at` */
export const bump = (f: number, at: number, len = 12) => f < at || f > at + len ? 0 : Math.sin(((f - at) / len) * Math.PI);

/* ---- small drawn app pieces ---- */
export const Icon: React.FC<{d: string; s: number; stroke?: string; w?: number}> = ({d, s, stroke = APP.muted, w = 1.6}) =>
  <svg width={s} height={s} viewBox="0 0 20 20" style={{display: 'block', flex: 'none'}}><path d={d} fill="none" stroke={stroke} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" /></svg>;
export const ICONS = {
  side: 'M3 4.5h14v11H3zM8 4.5v11', back: 'M12 5l-5 5 5 5', fwd: 'M8 5l5 5-5 5', chev: 'M8 5.5l4.5 4.5L8 14.5', down: 'M6 8l4 4 4-4',
  plus: 'M10 4v12M4 10h12', folder: 'M3 6.5h5l1.5 1.5H17v7.5H3z', pc: 'M4 5.5h12v7H4zM2.5 15h15', chat: 'M4 5h12v8H9l-3 3v-3H4z', code: 'M7.5 6L4 10l3.5 4M12.5 6L16 10l-3.5 4',
  mic: 'M10 3.5a2.2 2.2 0 0 1 2.2 2.2v4a2.2 2.2 0 0 1-4.4 0v-4A2.2 2.2 0 0 1 10 3.5zM5.5 9.5a4.5 4.5 0 0 0 9 0M10 14v2.5',
  search: 'M8.7 3.6a5.1 5.1 0 1 0 0 10.2 5.1 5.1 0 0 0 0-10.2zM12.4 12.4L16.4 16.4', projects: 'M5.5 4h9M4.2 6.8h11.6M3.5 9.6h13v6.4h-13z',
  artifacts: 'M7.5 3.5h8v9h-8zM4.5 6.5v10h8', plugins: 'M7.5 3.5v3.5M12.5 3.5v3.5M5.5 7h9v2.5a4.5 4.5 0 0 1-9 0zM10 14v3', more: 'M4.5 10h.01M10 10h.01M15.5 10h.01',
  x: 'M5.5 5.5l9 9M14.5 5.5l-9 9', panel: 'M3 4.5h14v11H3zM12 4.5v11',
};
/** text that shimmers while a tool runs (a lighter band sweeps across) */
export const shimmer = (f: number, on: boolean): React.CSSProperties => !on ? {} : {
  backgroundImage: `linear-gradient(90deg, ${APP.text} 0%, ${APP.text} 38%, #b9b8b4 50%, ${APP.text} 62%, ${APP.text} 100%)`,
  backgroundSize: '300% 100%', backgroundPosition: `${(100 - ((f * 3.2) % 100)).toFixed(1)}% 0`, WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent'};

/** thick glass slab: frosted face over darker layers stepping back in z, so it shows its edge when the camera turns */
export const Slab: React.FC<{r: number; lift?: number; children: React.ReactNode}> = ({r, lift = 0, children}) => {
  const DEPTH = 9, STEPZ = 4.5;
  return <div style={{position: 'absolute', inset: 0, transformStyle: 'preserve-3d'}}>
    {Array.from({length: DEPTH}, (_, k) => DEPTH - k).map((k) =>
      <div key={k} style={{position: 'absolute', inset: 0, borderRadius: r, transform: `translateZ(${(-k * STEPZ).toFixed(1)}px)`,
        background: `rgb(${22 + k},${22 + k},${26 + k})`, boxShadow: `inset 0 0 0 1.5px ${W(0.07 + 0.006 * (DEPTH - k))}`}} />)}
    <div style={{position: 'absolute', inset: 0, borderRadius: r, transform: 'translateZ(1px)', boxSizing: 'border-box',
      background: `linear-gradient(160deg, ${W(0.12 + lift)} 0%, ${W(0.045)} 55%, ${W(0.07)} 100%), rgb(24,24,28)`,
      boxShadow: `inset 0 0 0 1.5px ${W(0.22 + lift)}, inset 0 2px 0 ${W(0.26)}, 0 40px 90px rgba(0,0,0,0.5)`,
      display: 'flex', alignItems: 'center', justifyContent: 'center', transformStyle: 'preserve-3d'}}>
      {children}
    </div>
  </div>;
};
