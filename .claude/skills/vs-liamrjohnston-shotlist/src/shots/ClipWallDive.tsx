// A tilted wall of clips (middle row playing, rows above and below still); the camera glides across, picks one clip, then dives into it until it fills the frame.
import React from 'react';
import {Easing, interpolate, useCurrentFrame} from 'remotion';
import {Stage, LayoutKey} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {CL} from '../kit/easing';
import {DEMO} from '../kit/assets';
import {W} from '../kit/text';
import {FrozenClip, WIDE_CLIPS, kf} from '../kit/footage';
import type {ShotEntry} from '../kit/shot';

export type ClipWallDiveProps = {
  /** portrait (9:16) clips; the picked clip is the 7th (index 6) */
  clips: string[];
  /** landscape (16:9) clips for the wide tiles */
  wideClips: string[];
  background?: BackgroundLook;
  /** optional presenter video drawn in the framed panel */
  presenter?: string;
};

const GLIDE = Easing.bezier(0.25, 0.3, 0.25, 1);
const DIVE = Easing.bezier(0.6, 0, 0.18, 1);
const EOUT = Easing.bezier(0.16, 1, 0.3, 1);

// the wall (world px; the target clip is 1080x1920 centred on 0,0 so the dive ends exactly full frame)
const VW = 1080, VH = 1920, LW = 1653, LH = 930, G = 60;
type T = {x: number; y: number; w: number; h: number; n: number; at: number; rate: number; row: number; target?: boolean};
const V = (x: number, y: number, n: number, at: number, rate = 0, row = 0, target = false): T => ({x, y, w: VW, h: VH, n, at, rate, row, target});
const L2 = (x: number, y: number, a: [number, number, number], b: [number, number, number], row = 0): T[] => [
  {x, y, w: LW, h: LH, n: a[0], at: a[1], rate: a[2], row}, {x, y: y + LH + G, w: LW, h: LH, n: b[0], at: b[1], rate: b[2], row}];
const R0 = -VH / 2, RU = R0 - VH - G, RD = VH / 2 + G;
const TILES: T[] = [
  // middle row: playing
  V(-3393, R0, 5, 0, 1), ...L2(-2253, R0, [1, 30, 1], [4, 0, 1]), V(-540, R0, 7, 0, 1, 0, true), ...L2(600, R0, [3, 100, 0.38], [1, 95, 0.4]), V(2313, R0, 6, 15, 1),
  // above: stills
  ...L2(-2900, RU, [4, 140, 0], [1, 120, 0], -1), V(-1187, RU, 6, 145, 0, -1), ...L2(-47, RU, [4, 90, 0], [1, 100, 0], -1), V(1666, RU, 5, 140, 0, -1), ...L2(2806, RU, [1, 140, 0], [4, 60, 0], -1),
  // below: stills
  ...L2(-3613, RD, [4, 30, 0], [1, 90, 0], 1), V(-1900, RD, 7, 20, 0, 1), ...L2(-760, RD, [1, 60, 0], [4, 110, 0], 1), V(953, RD, 6, 40, 0, 1), ...L2(2093, RD, [4, 125, 0], [1, 75, 0], 1),
];

const P = 1400;
const PICK = 38, DIVE0 = 64, DIVE1 = 100;
const cam = (t: number) => ({
  cx: kf(t, [[0, -2500], [42, 0, GLIDE]]),
  cy: kf(t, [[0, 160], [42, 0, GLIDE]]),
  d: kf(t, [[0, -2700], [42, -2350, GLIDE], [DIVE0, -2250], [DIVE1, 0, DIVE], [130, 70]]),
  ry: kf(t, [[0, 22], [42, 13, GLIDE], [DIVE0, 10], [DIVE1, 0, DIVE]]),
  rx: kf(t, [[0, 9], [42, 6, GLIDE], [DIVE0, 5], [DIVE1, 0, DIVE]]),
  rz: kf(t, [[0, -4], [42, -2.5, GLIDE], [DIVE0, -2], [DIVE1, 0, DIVE]]),
  vy: kf(t, [[0, 650], [DIVE0, 650], [DIVE1, 960, DIVE]]),
});
const rad = (a: number) => a * Math.PI / 180;
// project a world point the same way the CSS below does (used only to skip tiles that are fully off screen)
const project = (c: ReturnType<typeof cam>, x: number, y: number, z: number) => {
  let X = x - c.cx, Y = y - c.cy, Z = z;
  [X, Z] = [X * Math.cos(rad(c.ry)) + Z * Math.sin(rad(c.ry)), -X * Math.sin(rad(c.ry)) + Z * Math.cos(rad(c.ry))];
  [Y, Z] = [Y * Math.cos(rad(c.rx)) - Z * Math.sin(rad(c.rx)), Y * Math.sin(rad(c.rx)) + Z * Math.cos(rad(c.rx))];
  [X, Y] = [X * Math.cos(rad(c.rz)) - Y * Math.sin(rad(c.rz)), X * Math.sin(rad(c.rz)) + Y * Math.cos(rad(c.rz))];
  Z += c.d; const k = P / (P - Z);
  return {x: 540 + X * k, y: c.vy + Y * k, z: Z};
};

const Wall: React.FC<{clips: string[]; wideClips: string[]}> = ({clips, wideClips}) => {
  const t = useCurrentFrame();
  const c = cam(t);
  const pick = interpolate(t, [PICK, PICK + 12], [0, 1], {...CL, easing: EOUT});
  const lift = 60 * pick * (1 - interpolate(t, [DIVE0, DIVE1], [0, 1], {...CL, easing: DIVE}));
  const flat = interpolate(t, [84, DIVE1], [0, 1], CL); // the target's corners and edge go as it fills the frame
  const bot = interpolate(t, [DIVE0 + 4, 92], [1190, 2100], {...CL, easing: Easing.bezier(0.5, 0, 0.3, 1)});
  const mask = `linear-gradient(180deg, #000 0px, #000 ${bot - 70}px, transparent ${bot}px)`;
  const op = interpolate(t, [0, 5], [0, 1], CL);
  return <div style={{position: 'absolute', inset: 0, opacity: op, maskImage: mask, WebkitMaskImage: mask}}>
    <div style={{position: 'absolute', inset: 0, perspective: P, perspectiveOrigin: `540px ${c.vy}px`}}>
      <div style={{position: 'absolute', left: 0, top: 0, transformStyle: 'preserve-3d', transformOrigin: '0 0',
        transform: `translate3d(540px, ${c.vy}px, ${c.d}px) rotateZ(${c.rz}deg) rotateX(${c.rx}deg) rotateY(${c.ry}deg) translate3d(${-c.cx}px, ${-c.cy}px, 0px)`}}>
        {TILES.map((s, k) => {
          const z = s.target ? lift : 0;
          const pts = [[s.x, s.y], [s.x + s.w, s.y], [s.x, s.y + s.h], [s.x + s.w, s.y + s.h]].map(([x, y]) => project(c, x, y, z));
          if (pts.some((q) => q.z > P - 50)) return null;
          const minX = Math.min(...pts.map((q) => q.x)), maxX = Math.max(...pts.map((q) => q.x)), minY = Math.min(...pts.map((q) => q.y)), maxY = Math.max(...pts.map((q) => q.y));
          if (maxX < -20 || minX > 1100 || maxY < -20 || minY > bot + 20) return null;
          const vf = s.rate > 0 ? s.at + t * s.rate : s.at;
          const dim = s.target ? 0 : (s.row === 0 ? 0.1 : 0.4) + 0.5 * pick;
          const r = s.target ? 44 * (1 - flat) : 40;
          const src = s.w === LW ? wideClips[(s.n - 1) % wideClips.length] : clips[(s.n - 1) % clips.length];
          return <div key={k} style={{position: 'absolute', left: s.x, top: s.y, width: s.w, height: s.h, transform: `translateZ(${z}px)`,
            borderRadius: r, overflow: 'hidden', background: '#0b0b0d'}}>
            <FrozenClip src={src} vf={vf} />
            {dim > 0.005 && <div style={{position: 'absolute', inset: 0, background: `rgba(4,4,5,${dim})`}} />}
            <div style={{position: 'absolute', inset: 0, borderRadius: r, boxSizing: 'border-box',
              border: `${s.target ? 5 + 2 * pick : 4}px solid ${W(s.target ? (0.2 + 0.4 * pick) * (1 - flat) : 0.14)}`}} />
          </div>;
        })}
      </div>
    </div>
  </div>;
};

const KEYS: LayoutKey[] = [{at: 0, mode: 'small'}, {at: 72, mode: 'out', dur: 14}];

export const ClipWallDive: React.FC<ClipWallDiveProps> = ({clips, wideClips, background, presenter}) => (
  <Stage keys={KEYS} background={background} presenter={presenter} behind={<Wall clips={clips} wideClips={wideClips} />} />
);

export const ClipWallDiveShot: ShotEntry<ClipWallDiveProps> = {
  id: 'ClipWallDive', component: ClipWallDive, durationInFrames: 130,
  defaultProps: {clips: DEMO.clips.slice(0, 8), wideClips: WIDE_CLIPS, background: 'shimmer'},
};
