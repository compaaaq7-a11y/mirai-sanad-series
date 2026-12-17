// A ring of eight tall clips turns in 3D behind the presenter; two beats of two-line titles sit above it, the ring's top edge on one line.
import React from 'react';
import {AbsoluteFill, Easing, OffthreadVideo, interpolate, useCurrentFrame} from 'remotion';
import {Stage, LayoutKey} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {CL, LIN} from '../kit/easing';
import {DEMO, resolveSrc} from '../kit/assets';
import {TITLE, SH} from '../kit/text';
import {prog} from '../kit/footage';
import type {ShotEntry} from '../kit/shot';

/** one title line: plain start, optional highlighted word (in the white bar), optional plain end */
export type RingLine = {pre?: string; hl?: string; post?: string};

export type ClipRingProps = {
  /** eight portrait (9:16) clips around the ring */
  clips: string[];
  /** first title beat, two lines (keep each short enough to fit x120-960) */
  titleOne: [RingLine, RingLine];
  /** second title beat, two lines */
  titleTwo: [RingLine, RingLine];
  background?: BackgroundLook;
  /** optional presenter video drawn in the framed panel */
  presenter?: string;
  /** optional transparent cutout of the presenter, drawn over the ring */
  presenterMatte?: string;
};

const LEN = 203;
const SIZE = 58, LH = Math.round(SIZE * 1.04), LGAP = 14;   // title lines
const T = 214;                                              // title block top
const BLOCK = LH * 2 + LGAP;                                // block height
const PANEL = 1395;                                         // top of the framed panel (the outline) in IN SMALL
const G = 50;                                               // the equal gap: block -> wall, and wall -> panel
const WALL_TOP = T + BLOCK + G, WALL_BOTTOM = PANEL - G;    // 398 .. 1345
// cylinder (world px): panel w x h, radius, axis offset towards camera, panel centre y, scale. The vanishing point sits on the wall's top line, no tilt.
const RING = {w: 600, h: 1050, r: 800, z: 250, cy: 1070, persp: 1500, s: 1.28};
const SPIN: [number, number] = [2, 44];
const TURN = -40;
// per beat: when it clears, and per line the frame it rises and the frame its highlight wipes in
const TIMES = [
  {out: 64, lines: [{at: 6, hlAt: 15}, {at: 11, hlAt: 15}]},
  {out: LEN + 10, lines: [{at: 112, hlAt: 124}, {at: 148, hlAt: 181}]},
];

const EOUT = Easing.bezier(0.16, 1, 0.3, 1);
const SPINE = Easing.bezier(0.1, 0.6, 0.25, 1);

const LineView: React.FC<{f: number; L: RingLine; at: number; hlAt: number}> = ({f, L, at, hlAt}) => {
  const k = prog(f, at, 12, EOUT); const hl = L.hl ? prog(f, hlAt, 7, Easing.out(Easing.cubic)) : 0;
  return <div style={{height: LH, display: 'flex', justifyContent: 'center', clipPath: 'inset(-20px -40px 0px -40px)', opacity: f < at ? 0 : 1}}>
    <div style={{...TITLE, fontSize: SIZE, lineHeight: `${LH}px`, height: LH, color: '#fff', textShadow: SH, whiteSpace: 'nowrap', transform: `translateY(${(1 - k) * 115}%)`}}>
      {L.pre}{L.pre && L.hl ? ' ' : ''}
      {L.hl && <span style={{position: 'relative', display: 'inline-block', height: LH, padding: '0 .14em', verticalAlign: 'top'}}>
        <span style={{position: 'absolute', inset: 0, background: '#fff', borderRadius: 8, transformOrigin: '0 50%', transform: `scaleX(${hl})`}} />
        <span style={{position: 'relative', color: hl > 0.5 ? '#111214' : '#fff', textShadow: hl > 0.5 ? 'none' : SH}}>{L.hl}</span>
      </span>}
      {L.post ? ' ' + L.post : ''}
    </div>
  </div>;
};

const Words: React.FC<{beats: [RingLine, RingLine][]}> = ({beats}) => {
  const f = useCurrentFrame();
  return <AbsoluteFill>{beats.map((B, i) => {
    const tm = TIMES[i];
    if (f < tm.lines[0].at || f >= tm.out + 8) return null;
    const o = 1 - prog(f, tm.out, 8, LIN);
    return <div key={i} style={{position: 'absolute', left: 0, width: 1080, top: T, display: 'flex', flexDirection: 'column', gap: LGAP, opacity: o}}>
      {B.map((L, j) => <LineView key={j} f={f} L={L} at={tm.lines[j].at} hlAt={tm.lines[j].hlAt} />)}
    </div>;
  })}</AbsoluteFill>;
};

/** the carousel: drawn between the panel and the cutout, so a head over it sits in front of the clips behind */
const Ring: React.FC<{clips: string[]}> = ({clips}) => {
  const f = useCurrentFrame();
  const R = RING, N = 8, step = 360 / N;
  const sp = prog(f, SPIN[0], SPIN[1] - SPIN[0], SPINE);
  const rot = -140 * (1 - sp) + TURN * Math.max(0, f - SPIN[0]) / (LEN - SPIN[0]);
  const op = interpolate(f, [SPIN[0], SPIN[0] + 8], [0, 1], CL);
  const rise = 60 * (1 - sp);
  const s = R.s * (0.93 + 0.07 * sp);
  return <AbsoluteFill style={{perspective: R.persp, perspectiveOrigin: `540px ${WALL_TOP}px`, opacity: op, clipPath: `inset(0px 0px ${1920 - WALL_BOTTOM}px 0px)`}}>
    <div style={{position: 'absolute', left: 540, top: R.cy + rise, width: 0, height: 0, transformStyle: 'preserve-3d',
      transform: `scale(${s}) translateZ(${R.z}px) rotateY(${rot}deg)`}}>
      {Array.from({length: N}, (_, i) => {
        const th = i * step + 180;
        const a = ((th + rot) % 360 + 360) % 360;
        const facing = -Math.cos(a * Math.PI / 180);
        if (facing < -0.05) return null;
        const dim = 0.3 * (1 - Math.min(1, facing * 1.25));
        return <div key={i} style={{position: 'absolute', left: -R.w / 2, top: -R.h / 2, width: R.w, height: R.h, borderRadius: 30, overflow: 'hidden', background: '#0b0b0d',
          transform: `rotateY(${th}deg) translateZ(${R.r}px) rotateY(180deg)`, backfaceVisibility: 'hidden', WebkitBackfaceVisibility: 'hidden'}}>
          <OffthreadVideo src={resolveSrc(clips[i % clips.length])} muted
            style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover'}} />
          {dim > 0.01 && <div style={{position: 'absolute', inset: 0, background: `rgba(4,4,5,${dim})`}} />}
          <div style={{position: 'absolute', inset: 0, borderRadius: 30, border: '4px solid rgba(255,255,255,.24)', boxSizing: 'border-box'}} />
        </div>;
      })}
    </div>
  </AbsoluteFill>;
};

const KEYS: LayoutKey[] = [{at: 0, mode: 'small'}];

export const ClipRing: React.FC<ClipRingProps> = ({clips, titleOne, titleTwo, background, presenter, presenterMatte}) => (
  <Stage keys={KEYS} background={background} presenter={presenter} presenterMatte={presenterMatte}
    behind={<Words beats={[titleOne, titleTwo]} />} mid={<Ring clips={clips} />} />
);

export const ClipRingShot: ShotEntry<ClipRingProps> = {
  id: 'ClipRing', component: ClipRing, durationInFrames: LEN,
  defaultProps: {
    clips: DEMO.clips.slice(0, 8),
    titleOne: [{pre: "IT'S CALLED"}, {hl: 'NEW VERSION'}],
    titleTwo: [{pre: 'MADE FOR', hl: 'SPEED'}, {pre: 'BUILT', hl: 'FOR', post: 'SCALE'}],
    background: 'shimmer',
  },
};
