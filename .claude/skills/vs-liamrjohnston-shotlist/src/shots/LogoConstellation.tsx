// The camera starts close on a logo tile, pulls back and orbits while clips fly out along dotted lines in two rings; one is kept, the rest dim.
import React from 'react';
import {AbsoluteFill, Easing, Img, OffthreadVideo, Sequence, interpolate, useCurrentFrame} from 'remotion';
import {Stage, LayoutKey} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {resolveSrc, DEMO, Logo} from '../kit/assets';
import {TITLE, SH} from '../kit/text';
import type {ShotEntry} from '../kit/shot';

export type LogoConstellationProps = {
  /** the centre mark */
  logo: Logo;
  /** twelve clips: the first six form the inner ring, the last six the outer ring */
  clips: string[];
  /** end words: highlighted words, then plain words */
  words: {hl: string; plain: string};
  background?: BackgroundLook;
  /** optional presenter video drawn in the framed panel under the graphic */
  presenter?: string;
};

const LEN = 246;
// Plane coords: logo at (0, 0), y down. h = height off the plane; rate = playback speed
type C = {src: string; rate?: number; x: number; y: number; h?: number; at: number; parent?: number};
type Layout = Omit<C, 'src'>;
const RING1: Layout[] = [
  {x: 0, y: -560, h: 90, at: 30},
  {x: 270, y: -290, h: 140, at: 38},
  {x: 270, y: 290, rate: 0.82, h: 60, at: 46},
  {x: 0, y: 560, rate: 0.76, h: 120, at: 54},
  {x: -270, y: 290, rate: 0.71, h: 40, at: 62},
  {x: -270, y: -290, h: 110, at: 70},
];
const RING2: Layout[] = [
  {x: 440, y: 0, at: 172, parent: -1},
  {x: -440, y: 0, at: 178, parent: -1},
  {x: 340, y: -800, at: 184, parent: 1},
  {x: -340, y: 800, at: 190, parent: 4},
  {x: -340, y: -800, at: 196, parent: 5},
  {x: 340, y: 800, at: 202, parent: 2},
];
const CFG = {
  logo: {size: 200, at: 0},
  keep: {i: 0, at: 92, end: 126},
  card: {w: 440, h: 248, r: 24}, ring2Scale: 0.8,
  words: {at: 176, hlAt: 182, size: 92, top: 1598},
};
const VY = 790;   // screen y of the logo

type E = (t: number) => number;
const EOUT = Easing.bezier(0.16, 1, 0.3, 1);
const GLIDE = Easing.bezier(0.45, 0, 0.25, 1);
const CL = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const prog = (f: number, a: number, d: number, e: E = EOUT) => e(Math.max(0, Math.min(1, (f - a) / d)));
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;

/** squiggly dotted line from a to b (a sine wiggle that is zero at both ends) */
const squiggle = (ax: number, ay: number, bx: number, by: number, seed: number) => {
  const dx = bx - ax, dy = by - ay, L = Math.hypot(dx, dy) || 1, nx = -dy / L, ny = dx / L;
  const waves = 1.4 + 0.35 * (seed % 3), amp = 18 + 6 * ((seed * 7) % 3), ph = seed * 1.3;
  const n = 56, pts: string[] = [];
  for (let i = 0; i <= n; i++) {
    const u = i / n; const w = Math.sin(Math.PI * 2 * waves * u + ph) * Math.sin(Math.PI * u) * amp;
    pts.push(`${(ax + dx * u + nx * w).toFixed(1)} ${(ay + dy * u + ny * w).toFixed(1)}`);
  }
  return `M${pts.join(' L')}`;
};

// camera: close on the logo, pulled back and tilted (ring 1), then orbit round and further back (ring 2), ending angled
type Cam = {s: number; rx: number; ry: number; rz: number; cx: number; cy: number};
const CLOSE: Cam = {s: 2.5, rx: 3, ry: -5, rz: 0, cx: 0, cy: 0};
const MID: Cam = {s: 0.86, rx: 16, ry: -16, rz: -2.5, cx: 0, cy: 10};
const END: Cam = {s: 0.74, rx: 10, ry: 13, rz: 2, cx: 0, cy: 0};
const mixCam = (a: Cam, b: Cam, k: number): Cam => ({s: lerp(a.s, b.s, k), rx: lerp(a.rx, b.rx, k), ry: lerp(a.ry, b.ry, k), rz: lerp(a.rz, b.rz, k), cx: lerp(a.cx, b.cx, k), cy: lerp(a.cy, b.cy, k)});
const camAt = (f: number): Cam => (f <= 96 ? mixCam(CLOSE, MID, prog(f, 4, 80, GLIDE)) : mixCam(MID, END, prog(f, 100, 140, GLIDE)));

const Card: React.FC<{c: C; w: number; h: number; r: number; dim: number}> = ({c, w, h, r, dim}) => (
  <div style={{width: w, height: h, borderRadius: r, overflow: 'hidden', background: '#0b0b0d', position: 'relative', boxShadow: '0 26px 60px rgba(0,0,0,.55)'}}>
    <Sequence from={c.at} layout="none">
      <OffthreadVideo src={resolveSrc(c.src)} muted playbackRate={c.rate ?? 1}
        style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover'}} />
    </Sequence>
    {dim > 0.001 && <div style={{position: 'absolute', inset: 0, background: `rgba(4,4,5,${dim})`}} />}
    <div style={{position: 'absolute', inset: 0, borderRadius: r, border: '2.5px solid rgba(255,255,255,.34)', boxSizing: 'border-box'}} />
  </div>
);

const Words: React.FC<{f: number; hl: string; plain: string}> = ({f, hl: hlText, plain}) => {
  const W = CFG.words; if (f < W.at) return null;
  const k = prog(f, W.at, 12); const hl = prog(f, W.hlAt, 7, Easing.out(Easing.cubic));
  return <div style={{position: 'absolute', left: 0, width: 1080, top: W.top, display: 'flex', justifyContent: 'center', clipPath: 'inset(-20px -20px -8px -20px)'}}>
    <div style={{...TITLE, fontSize: W.size, color: '#fff', whiteSpace: 'nowrap', transform: `translateY(${(1 - k) * 115}%)`}}>
      <span style={{position: 'relative', display: 'inline-block', padding: '0 .14em'}}>
        <span style={{position: 'relative', textShadow: SH}}>{hlText}</span>
        <span style={{position: 'absolute', inset: 0, background: '#fff', borderRadius: 8, transformOrigin: '0 50%', transform: `scaleX(${hl})`}} />
        <span style={{position: 'absolute', left: 0, top: 0, padding: '0 .14em', color: '#111214', clipPath: `inset(0 ${(1 - hl) * 100}% 0 0)`}}>{hlText}</span>
      </span>{' '}
      <span style={{textShadow: SH}}>{plain}</span>
    </div>
  </div>;
};

const Scene: React.FC<LogoConstellationProps> = ({logo, clips, words}) => {
  const f = useCurrentFrame();
  const cam = camAt(f); const K = CFG.card, LG = CFG.logo, KP = CFG.keep;
  const pick = (i: number) => clips[i % Math.max(1, clips.length)];
  const r1: C[] = RING1.map((l, i) => ({...l, src: pick(i)}));
  const r2: C[] = RING2.map((l, i) => ({...l, src: pick(6 + i)}));
  const keepK = prog(f, KP.at, 12) * (1 - prog(f, KP.end, 14, GLIDE));
  const pos1 = r1.map((c) => { const p = prog(f, c.at, 16); return {x: c.x * p, y: c.y * p, p}; });
  const par = (c: C) => (c.parent === undefined || c.parent < 0 ? {x: 0, y: 0} : r1[c.parent]);
  const pos2 = r2.map((c) => { const p = prog(f, c.at, 16); const o = par(c); return {x: lerp(o.x, c.x, p), y: lerp(o.y, c.y, p), p, o}; });
  const lk = prog(f, LG.at, 14);
  const O = 1600;   // svg offset so plane coords can go negative
  return <AbsoluteFill style={{perspective: 1500, perspectiveOrigin: `540px ${VY}px`}}>
    <div style={{position: 'absolute', left: 0, top: 0, transformStyle: 'preserve-3d', transformOrigin: '0 0',
      transform: `translate(540px, ${VY}px) rotateX(${cam.rx}deg) rotateY(${cam.ry}deg) rotateZ(${cam.rz}deg) scale(${cam.s}) translate(${-cam.cx}px, ${-cam.cy}px)`}}>
      {/* dotted squiggles, under everything */}
      <svg width={O * 2} height={O * 2} style={{position: 'absolute', left: -O, top: -O, overflow: 'visible'}}>
        {r1.map((c, i) => pos1[i].p > 0 && <path key={`a${i}`} d={squiggle(O, O, O + pos1[i].x, O + pos1[i].y, i + 1)} fill="none"
          stroke={`rgba(255,255,255,${0.8 - 0.4 * keepK * (i === KP.i ? 0 : 1)})`} strokeWidth={6.5} strokeLinecap="round" strokeDasharray="0 15" />)}
        {r2.map((c, i) => pos2[i].p > 0 && <path key={`b${i}`} d={squiggle(O + pos2[i].o.x, O + pos2[i].o.y, O + pos2[i].x, O + pos2[i].y, i + 4)} fill="none"
          stroke="rgba(255,255,255,.7)" strokeWidth={5.5} strokeLinecap="round" strokeDasharray="0 14" />)}
      </svg>
      {/* ring 2 (smaller, under ring 1) */}
      {r2.map((c, i) => { if (f < c.at) return null; const q = pos2[i]; const w = K.w * CFG.ring2Scale, h = K.h * CFG.ring2Scale;
        return <div key={`c${i}`} style={{position: 'absolute', left: q.x - w / 2, top: q.y - h / 2, width: w, height: h,
          opacity: interpolate(f, [c.at, c.at + 4], [0, 1], CL), transform: `scale(${0.3 + 0.7 * q.p})`}}>
          <Card c={c} w={w} h={h} r={K.r * CFG.ring2Scale} dim={0} /></div>; })}
      {/* ring 1 */}
      {r1.map((c, i) => { if (f < c.at) return null; const q = pos1[i]; const kept = i === KP.i;
        return <div key={`d${i}`} style={{position: 'absolute', left: q.x - K.w / 2, top: q.y - K.h / 2, width: K.w, height: K.h,
          opacity: interpolate(f, [c.at, c.at + 4], [0, 1], CL),
          transform: `translateZ(${(c.h ?? 0) * q.p + (kept ? 220 * keepK : 0)}px) scale(${(0.3 + 0.7 * q.p) * (kept ? 1 + 0.1 * keepK : 1)})`}}>
          <Card c={c} w={K.w} h={K.h} r={K.r} dim={kept ? 0 : 0.5 * keepK} /></div>; })}
      {/* the centre logo tile */}
      <div style={{position: 'absolute', left: -LG.size / 2, top: -LG.size / 2, width: LG.size, height: LG.size, borderRadius: LG.size * 0.24,
        background: 'linear-gradient(155deg, rgba(255,255,255,.2), rgba(255,255,255,.06)), #17191b', border: '2px solid rgba(255,255,255,.22)', boxSizing: 'border-box',
        display: 'flex', alignItems: 'center', justifyContent: 'center', opacity: interpolate(f, [LG.at, LG.at + 5], [0, 1], CL),
        transform: `translateZ(1px) scale(${0.6 + 0.4 * lk})`, boxShadow: '0 26px 60px rgba(0,0,0,.55)'}}>
        <Img src={resolveSrc(logo.src)} style={{width: LG.size * 0.68, height: LG.size * 0.68, objectFit: 'contain'}} />
      </div>
    </div>
    <Words f={f} hl={words.hl} plain={words.plain} />
  </AbsoluteFill>;
};

const KEYS: LayoutKey[] = [{at: 0, mode: 'big'}, {at: 4, mode: 'out', dur: 12}];

export const LogoConstellation: React.FC<LogoConstellationProps> = (p) => (
  <Stage keys={KEYS} background={p.background} presenter={p.presenter} behind={<Scene {...p} />} />
);

export const LogoConstellationShot: ShotEntry<LogoConstellationProps> = {
  id: 'LogoConstellation', component: LogoConstellation, durationInFrames: LEN,
  defaultProps: {logo: DEMO.logos[0], clips: DEMO.clips, words: {hl: '2.5X', plain: 'THE TESTS'}, background: 'shimmer'},
};
