// A long angled strip of landscape clip frames runs top to bottom; the frame nearest the centre grows, comes forward and plays.
import React from 'react';
import {Easing, interpolate, useCurrentFrame} from 'remotion';
import {Stage, LayoutKey} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {CL} from '../kit/easing';
import {W} from '../kit/text';
import {FrozenClip, WIDE_CLIPS, kf, sstep} from '../kit/footage';
import type {ShotEntry} from '../kit/shot';

export type FilmStripProps = {
  /** landscape (16:9) clips; frames pick from these in turn */
  clips: string[];
  background?: BackgroundLook;
  /** optional presenter video drawn in the framed panel */
  presenter?: string;
};

const EOUT = Easing.bezier(0.16, 1, 0.3, 1);
const MOVE = Easing.bezier(0.45, 0, 0.2, 1);

// world: the strip runs top to bottom; frames come up from below, near, and leave upward, deep
const P = 1500, VY = 800;
const FW = 1600, FH = 900, SP = 1130; // frame size and spacing in world px
type Fr = {i: number; n: number; still: number; play?: {from: number; at: number}};
const FRAMES: Fr[] = [
  {i: -3, n: 1, still: 146},
  {i: -2, n: 3, still: 128},
  {i: -1, n: 4, still: 135},
  {i: 0, n: 4, still: 0, play: {from: 0, at: 0}},
  {i: 1, n: 1, still: 40, play: {from: 50, at: 40}},
  {i: 2, n: 3, still: 0, play: {from: 98, at: 0}},
  {i: 3, n: 4, still: 100},
  {i: 4, n: 1, still: 120},
  {i: 5, n: 3, still: 140},
];
// strip position in frame units (which frame sits at the centre)
const scrollAt = (t: number) => kf(t, [[0, -1.3], [28, 0, EOUT], [52, 0.06], [76, 1, MOVE], [100, 1.06], [124, 2, MOVE], [170, 2.09]]);

const Strip: React.FC<{clips: string[]}> = ({clips}) => {
  const t = useCurrentFrame();
  const s = scrollAt(t);
  // camera: slow push and a slow turn the whole time
  const d = kf(t, [[0, -2350], [170, -2180]]);
  const ry = kf(t, [[0, 24], [170, 17]]), rx = kf(t, [[0, 6], [170, 3]]), rz = kf(t, [[0, -6], [170, -4]]);
  const op = interpolate(t, [0, 5], [0, 1], CL);
  return <div style={{position: 'absolute', inset: 0, perspective: P, perspectiveOrigin: `540px ${VY}px`, opacity: op}}>
    <div style={{position: 'absolute', left: 0, top: 0, transformStyle: 'preserve-3d', transformOrigin: '0 0',
      transform: `translate3d(540px, ${VY}px, ${d}px) rotateZ(${rz}deg) rotateX(${rx}deg) rotateY(${ry}deg) translate3d(0px, ${-s * SP}px, 0px)`}}>
      {/* the strip itself: one thin clear band the frames sit on */}
      <div style={{position: 'absolute', left: -FW / 2 - 70, top: -4 * SP, width: FW + 140, height: 10 * SP, transform: 'translateZ(-40px)',
        background: W(0.028), borderLeft: `3px solid ${W(0.1)}`, borderRight: `3px solid ${W(0.1)}`, boxSizing: 'border-box'}} />
      {FRAMES.map((fr) => {
        const dist = fr.i - s; const b = sstep(1 - Math.abs(dist) / 0.85);
        const sc = 1 + 0.18 * b, z = 260 * b;
        const vf = fr.play ? (t < fr.play.from ? fr.play.at : fr.play.at + (t - fr.play.from)) : fr.still;
        // frames below the centre sit nearer the lower text area: keep them darker
        const dim = (1 - b) * (dist > 0 ? 0.74 : 0.6);
        return <div key={fr.i} style={{position: 'absolute', left: -FW / 2, top: fr.i * SP - FH / 2, width: FW, height: FH,
          transform: `translateZ(${z}px) scale(${sc})`, borderRadius: 34, overflow: 'hidden', background: '#0b0b0d',
          boxShadow: `0 60px 120px rgba(0,0,0,${0.35 + 0.25 * b})`}}>
          <FrozenClip src={clips[(fr.n - 1) % clips.length]} vf={vf} />
          <div style={{position: 'absolute', inset: 0, background: `rgba(4,4,5,${dim})`}} />
          <div style={{position: 'absolute', inset: 0, borderRadius: 34, border: `${3 + 1.5 * b}px solid ${W(0.16 + 0.3 * b)}`, boxSizing: 'border-box'}} />
        </div>;
      })}
    </div>
  </div>;
};

const KEYS: LayoutKey[] = [{at: 0, mode: 'out'}];

export const FilmStrip: React.FC<FilmStripProps> = ({clips, background, presenter}) => (
  <Stage keys={KEYS} background={background} presenter={presenter} behind={<Strip clips={clips} />} />
);

export const FilmStripShot: ShotEntry<FilmStripProps> = {
  id: 'FilmStrip', component: FilmStrip, durationInFrames: 170,
  defaultProps: {clips: WIDE_CLIPS.slice(0, 4), background: 'shimmer'},
};
