// Three angled 9:16 panels in a row: the camera travels along them, each swings flat with its label, then the three pull together into a fan under the end words.
import React from 'react';
import {AbsoluteFill, Easing, OffthreadVideo, interpolate, useCurrentFrame} from 'remotion';
import {Stage, LayoutKey} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {resolveSrc, DEMO} from '../kit/assets';
import {TITLE, SH} from '../kit/text';
import type {ShotEntry} from '../kit/shot';

export type FormatTriptychProps = {
  /** the three panels: clip and the label shown while the camera is on it (the middle one ends in front of the fan) */
  panels: {src: string; label: string}[];
  /** end words: first line, then the highlighted second line */
  end: {l1: string; l2: string};
  background?: BackgroundLook;
  /** optional presenter video drawn in the framed panel under the graphic */
  presenter?: string;
};

const LEN = 158;
const CFG = {
  // camera stops: [frame, panel index the camera is on (fractions travel), zoom (1 = the panel at 600 wide)]
  cam: [[0, 1, 0.36], [4, 1, 0.36], [14, 0, 1], [44, 0, 1], [54, 1, 1], [84, 1, 1], [94, 2, 1], [124, 2, 1]] as [number, number, number][],
  fan: {at: 122, dur: 16},
  end: {at: 126, at2: 131, hlAt: 139, size1: 92, size2: 112, top: 222},
  label: {size: 84, top: 196},
};
// world: panels 600 x 1067, one panel apart = D px at zoom 1; screen centre of the panels at VY
const PW = 600, PH = 1067, D = 1000, VY = 960, TURN = 40;

type E = (t: number) => number;
const EOUT = Easing.bezier(0.16, 1, 0.3, 1);
const GLIDE = Easing.bezier(0.55, 0, 0.25, 1);
const CL = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const prog = (f: number, a: number, d: number, e: E = EOUT) => e(Math.max(0, Math.min(1, (f - a) / d)));
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const clamp1 = (v: number) => Math.max(-1, Math.min(1, v));

const camAt = (f: number) => {
  const K = CFG.cam;
  if (f <= K[0][0]) return {c: K[0][1], z: K[0][2]};
  for (let i = 1; i < K.length; i++) {
    const [f0, c0, z0] = K[i - 1], [f1, c1, z1] = K[i];
    if (f <= f1) { const k = GLIDE((f - f0) / (f1 - f0)); const dip = c0 !== c1 && z0 === z1 ? 0.12 * Math.sin(Math.PI * k) : 0; return {c: lerp(c0, c1, k), z: lerp(z0, z1, k) - dip}; }
  }
  return {c: K[K.length - 1][1], z: K[K.length - 1][2]};
};

type Pose = {x: number; y: number; z: number; ry: number; s: number};
// the row: the panel the camera is on faces us at full size; the others turn away (concave) and step back
const rowPose = (i: number, c: number, zm: number): Pose => {
  const d = i - c, a = clamp1(d);
  return {x: d * D * zm, y: 0, z: -Math.abs(a) * 220 * zm, ry: -a * TURN, s: zm * (1 - 0.12 * Math.abs(a))};
};
// the end fan: the middle panel in front, the other two angled behind it
const FAN: Pose[] = [
  {x: -320, y: 70, z: -200, ry: 26, s: 0.74},
  {x: 0, y: 70, z: 0, ry: 0, s: 0.8},
  {x: 320, y: 70, z: -200, ry: -26, s: 0.74},
];
const mixPose = (a: Pose, b: Pose, k: number): Pose => ({x: lerp(a.x, b.x, k), y: lerp(a.y, b.y, k), z: lerp(a.z, b.z, k), ry: lerp(a.ry, b.ry, k), s: lerp(a.s, b.s, k)});

const Hl: React.FC<{text: string; hl: number}> = ({text, hl}) => (
  <span style={{position: 'relative', display: 'inline-block', padding: '0 .14em'}}>
    <span style={{position: 'relative', textShadow: SH}}>{text}</span>
    <span style={{position: 'absolute', inset: 0, background: '#fff', borderRadius: 10, transformOrigin: '0 50%', transform: `scaleX(${hl})`}} />
    <span style={{position: 'absolute', left: 0, top: 0, padding: '0 .14em', color: '#111214', clipPath: `inset(0 ${(1 - hl) * 100}% 0 0)`}}>{text}</span>
  </span>
);

const Scene: React.FC<FormatTriptychProps> = ({panels, end}) => {
  const f = useCurrentFrame();
  const {c, z: zm} = camAt(f);
  const fan = prog(f, CFG.fan.at, CFG.fan.dur, GLIDE);
  const E0 = CFG.end, L = CFG.label;
  return <AbsoluteFill>
    <AbsoluteFill style={{perspective: 1400, perspectiveOrigin: `540px ${VY}px`}}>
      {panels.map((p, i) => {
        const P = mixPose(rowPose(i, c, zm), FAN[i], fan);
        const near = 1 - Math.min(1, Math.abs(i - c));                     // 1 when the camera is on it
        const dim = (1 - fan) * 0.45 * (1 - near) * (zm > 0.6 ? 1 : 0.3);
        const zi = fan > 0.5 ? (i === 1 ? 10 : 5) : Math.round(near * 10);
        return <div key={i} style={{position: 'absolute', left: 540 - PW / 2, top: VY - PH / 2, width: PW, height: PH, zIndex: zi,
          transform: `translate3d(${P.x}px, ${P.y}px, ${P.z}px) rotateY(${P.ry}deg) scale(${P.s})`, opacity: interpolate(f, [0, 4], [0, 1], CL)}}>
          <div style={{position: 'absolute', inset: 0, borderRadius: 30, overflow: 'hidden', background: '#0b0b0d', boxShadow: '0 40px 100px rgba(0,0,0,.6)'}}>
            <OffthreadVideo src={resolveSrc(p.src)} muted style={{width: '100%', height: '100%', objectFit: 'cover'}} />
            {dim > 0.001 && <AbsoluteFill style={{background: `rgba(4,4,5,${dim})`}} />}
            <div style={{position: 'absolute', inset: 0, borderRadius: 30, border: '3px solid rgba(255,255,255,.3)', boxSizing: 'border-box'}} />
          </div>
        </div>;
      })}
    </AbsoluteFill>
    {/* the label of the panel the camera is on (row only) */}
    {panels.map((p, i) => {
      const on = Math.max(0, 1 - Math.abs(i - c) / 0.22) * Math.max(0, (zm - 0.8) / 0.2) * (1 - prog(f, E0.at - 6, 5));   // gone before the end words rise
      const l = EOUT(Math.min(1, on * 1.6));
      return l > 0.001 && <div key={i} style={{position: 'absolute', left: 0, width: 1080, top: L.top, display: 'flex', justifyContent: 'center', clipPath: 'inset(-10px -20px -8px -20px)'}}>
        <div style={{...TITLE, fontSize: L.size, color: '#fff', textShadow: SH, whiteSpace: 'nowrap', transform: `translateY(${(1 - l) * 120}%)`}}>{p.label}</div>
      </div>;
    })}
    {/* the end words, two lines */}
    {f >= E0.at && <div style={{position: 'absolute', left: 0, width: 1080, top: E0.top, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 10}}>
      <div style={{clipPath: 'inset(-20px -30px -6px -30px)'}}>
        <div style={{...TITLE, fontSize: E0.size1, color: '#fff', textShadow: SH, whiteSpace: 'nowrap', transform: `translateY(${(1 - prog(f, E0.at, 12)) * 115}%)`}}>{end.l1}</div>
      </div>
      <div style={{clipPath: 'inset(-20px -30px -6px -30px)'}}>
        <div style={{...TITLE, fontSize: E0.size2, color: '#fff', whiteSpace: 'nowrap', transform: `translateY(${(1 - prog(f, E0.at2, 12)) * 115}%)`}}>
          <Hl text={end.l2} hl={prog(f, E0.hlAt, 7, Easing.out(Easing.cubic))} />
        </div>
      </div>
    </div>}
  </AbsoluteFill>;
};

const KEYS: LayoutKey[] = [{at: 0, mode: 'small'}, {at: 2, mode: 'out', dur: 12}];

export const FormatTriptych: React.FC<FormatTriptychProps> = (p) => (
  <Stage keys={KEYS} background={p.background} presenter={p.presenter} behind={<Scene {...p} />} />
);

export const FormatTriptychShot: ShotEntry<FormatTriptychProps> = {
  id: 'FormatTriptych', component: FormatTriptych, durationInFrames: LEN,
  defaultProps: {
    panels: [{src: DEMO.clips[2], label: 'CINEMATIC'}, {src: DEMO.clips[3], label: 'UGC'}, {src: DEMO.clips[4], label: 'AD'}],
    end: {l1: 'MADE WITH', l2: 'MODEL A'}, background: 'shimmer',
  },
};
