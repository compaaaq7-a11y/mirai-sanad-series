// A tilted wall of stills fills in tile by tile, the camera pushes into one still, it turns into its moving clip and opens to full screen.
import React from 'react';
import {AbsoluteFill, Easing, Img, OffthreadVideo, Sequence, interpolate, useCurrentFrame} from 'remotion';
import {Stage, LayoutKey} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {resolveSrc, DEMO} from '../kit/assets';
import {TITLE, SH} from '../kit/text';
import type {ShotEntry} from '../kit/shot';

export type StillsToMotionProps = {
  /** stills for the wall (the wall shows 28 tiles, cycling through these) */
  stills: string[];
  /** the still the camera dives into, first frame of `clip` */
  targetStill: string;
  /** clip the target still turns into */
  clip: string;
  /** title: plain words, then the highlighted words */
  title: {plain: string; hl: string};
  background?: BackgroundLook;
  /** optional presenter video drawn in the framed panel under the graphic */
  presenter?: string;
};

const LEN = 159;
const CFG = {
  grid: {cols: 4, rows: 7},                        // the wall shows 28 tiles
  target: 13,                                      // the dive tile, in the middle of the wall (row 3, col 1)
  fillIn: [2, 40],
  push: [70, 112],
  swap: 88,                                        // the still becomes the moving clip
  outKey: 98,
  open: [112, 130],                                // the frame opens from 16:9 to full screen
  title: {at: 112, hlAt: 121, size: 76, top: 224},
};

type E = (t: number) => number;
const EOUT = Easing.bezier(0.16, 1, 0.3, 1);
const EIO = Easing.bezier(0.55, 0, 0.2, 1);
const CL = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const prog = (f: number, a: number, d: number, e: E = EOUT) => e(Math.max(0, Math.min(1, (f - a) / d)));

const Title: React.FC<{f: number; plain: string; hl: string}> = ({f, plain, hl: hlText}) => {
  const T = CFG.title; if (f < T.at) return null;
  const k = prog(f, T.at, 12); const hl = prog(f, T.hlAt, 7, Easing.out(Easing.cubic));
  return <div style={{position: 'absolute', left: 0, width: 1080, top: T.top, display: 'flex', justifyContent: 'center', clipPath: 'inset(-20px -40px -8px -40px)'}}>
    <div style={{...TITLE, fontSize: T.size, color: '#fff', textShadow: SH, whiteSpace: 'nowrap', transform: `translateY(${(1 - k) * 115}%)`}}>
      {plain}{' '}
      <span style={{position: 'relative', display: 'inline-block', padding: '0 .14em'}}>
        <span style={{position: 'absolute', inset: 0, background: '#fff', borderRadius: 8, transformOrigin: '0 50%', transform: `scaleX(${hl})`}} />
        <span style={{position: 'relative', color: hl > 0.5 ? '#111214' : '#fff', textShadow: hl > 0.5 ? 'none' : SH}}>{hlText}</span>
      </span>
    </div>
  </div>;
};

// world: tiles are TW x TH (16:9) so the target lands exactly full width (1080) at camera scale 1
const TW = 1080, TH = 608, G = 44;
const GR = CFG.grid, NT = GR.cols * GR.rows;
const tilePos = (i: number) => ({x: (i % GR.cols) * (TW + G), y: Math.floor(i / GR.cols) * (TH + G)});
const WALLW = GR.cols * (TW + G) - G, WALLH = GR.rows * (TH + G) - G;

const Wall: React.FC<{stills: string[]; targetStill: string; clip: string}> = ({stills, targetStill, clip}) => {
  const f = useCurrentFrame();
  const tg = tilePos(CFG.target); const tcx = tg.x + TW / 2, tcy = tg.y + TH / 2;
  // camera: whole wall (centred above the panel), a slow glide, then a log-space push into the target (centre y 960)
  const s0 = 880 / WALLW;
  const push = prog(f, CFG.push[0], CFG.push[1] - CFG.push[0], EIO);
  const sWhole = s0 * (1 + 0.06 * Math.min(f, CFG.push[0]) / CFG.push[0]);
  const s = Math.exp(Math.log(sWhole) + (Math.log(1) - Math.log(sWhole)) * push);
  // where the target sits on screen: from its place in the whole wall to the frame centre
  const wallCx = WALLW / 2 + 0.08 * WALLW * (Math.min(f, CFG.push[0]) / CFG.push[0] - 0.5), wallCy = WALLH / 2;
  const tx0 = 540 + (tcx - wallCx) * sWhole, ty0 = 690 + (tcy - wallCy) * sWhole;
  const px = tx0 + (540 - tx0) * push, py = ty0 + (960 - ty0) * push;
  const camx = tcx - (px - 540) / s, camy = tcy - (py - 960) / s;   // world point at screen (540, 960)
  // tilt: angled while the wall is whole, square to the camera by the end of the push
  const flat = 1 - push;
  const ry = (-13 + 5 * Math.min(f, CFG.push[0]) / CFG.push[0]) * flat, rx = 9 * flat;
  // the frame opens from 16:9 to full screen
  const open = prog(f, CFG.open[0], CFG.open[1] - CFG.open[0], EIO);
  const swap = interpolate(f, [CFG.swap, CFG.swap + 4], [0, 1], CL);
  const endPush = 1 + 0.035 * Math.max(0, f - CFG.open[1]) / (LEN - CFG.open[1]);
  // the wall fades out under the target once it covers the stage
  const wallOp = 1 - interpolate(f, [CFG.push[1] - 8, CFG.push[1]], [0, 1], CL);
  // wall stills, never the target's own still
  const pool = stills.filter((x) => x !== targetStill);
  const still = (i: number) => (i === CFG.target ? targetStill : pool[i % Math.max(1, pool.length)] ?? targetStill);
  return <AbsoluteFill style={{perspective: 1500, perspectiveOrigin: `${px}px ${py}px`, opacity: interpolate(f, [0, 5], [0, 1], CL)}}>
    <AbsoluteFill style={{transformOrigin: `${px}px ${py}px`, transform: `rotateX(${rx}deg) rotateY(${ry}deg)`}}>
      <div style={{position: 'absolute', left: 0, top: 0, transformOrigin: '0 0', transform: `translate(540px, 960px) scale(${s}) translate(${-camx}px, ${-camy}px)`}}>
        {Array.from({length: NT}, (_, i) => {
          const p = tilePos(i); const gc = i % GR.cols, gr = Math.floor(i / GR.cols);
          const d = CFG.fillIn[0] + (gc + gr) * (CFG.fillIn[1] - CFG.fillIn[0] - 8) / (GR.cols + GR.rows - 2);
          const k = prog(f, d, 9);
          if (k <= 0) return null;
          const isT = i === CFG.target;
          if (!isT && wallOp <= 0) return null;
          const dim = isT ? 0 : 0.18 + 0.5 * push;
          return <div key={i} style={{position: 'absolute', left: p.x, top: p.y, width: TW, height: TH, borderRadius: 40 * (1 - (isT ? push : 0)), overflow: 'hidden',
            background: '#0b0b0d', opacity: isT ? k : k * wallOp, transform: `scale(${0.86 + 0.14 * k})`}}>
            <Img src={resolveSrc(still(i))} style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover'}} />
            {isT && f >= CFG.swap && <div style={{position: 'absolute', inset: 0, opacity: swap}}>
              <Sequence from={CFG.swap} layout="none">
                <OffthreadVideo src={resolveSrc(clip)} muted style={{width: '100%', height: '100%', objectFit: 'cover'}} />
              </Sequence></div>}
            {dim > 0.01 && <div style={{position: 'absolute', inset: 0, background: `rgba(4,4,5,${dim})`}} />}
            {!isT && <div style={{position: 'absolute', inset: 0, borderRadius: 40, border: '10px solid rgba(255,255,255,.14)', boxSizing: 'border-box'}} />}
          </div>;
        })}
      </div>
    </AbsoluteFill>
    {/* the moving clip: once the camera is square and the target fills the width, a screen-space copy takes over and opens to full screen */}
    {f >= CFG.open[0] && (() => {
      const w = TW * s, h = TH * s; const H = h + (1920 - h) * open;
      const cover = Math.max(1, H / h);
      return <div style={{position: 'absolute', left: px - w / 2, top: py - H / 2, width: w, height: H, overflow: 'hidden'}}>
        <div style={{position: 'absolute', left: (w - w * cover * endPush) / 2, top: (H - h * cover * endPush) / 2, width: w * cover * endPush, height: h * cover * endPush}}>
          <Sequence from={CFG.swap} layout="none">
            <OffthreadVideo src={resolveSrc(clip)} muted style={{width: '100%', height: '100%', objectFit: 'cover'}} />
          </Sequence>
        </div>
      </div>;
    })()}
  </AbsoluteFill>;
};

const Scene: React.FC<{stills: string[]; targetStill: string; clip: string; title: {plain: string; hl: string}}> = ({stills, targetStill, clip, title}) => {
  const f = useCurrentFrame();
  return <AbsoluteFill><Wall stills={stills} targetStill={targetStill} clip={clip} /><Title f={f} plain={title.plain} hl={title.hl} /></AbsoluteFill>;
};

const KEYS: LayoutKey[] = [{at: 0, mode: 'small'}, {at: CFG.outKey, mode: 'out', dur: 14}];

export const StillsToMotion: React.FC<StillsToMotionProps> = ({stills, targetStill, clip, title, background, presenter}) => (
  <Stage keys={KEYS} background={background} presenter={presenter} behind={<Scene stills={stills} targetStill={targetStill} clip={clip} title={title} />} />
);

export const StillsToMotionShot: ShotEntry<StillsToMotionProps> = {
  id: 'StillsToMotion', component: StillsToMotion, durationInFrames: LEN,
  defaultProps: {stills: DEMO.stills, targetStill: 'demo/ai/clip-01-first.png', clip: DEMO.clips[0], title: {plain: 'STAYS', hl: 'THE SAME'}, background: 'shimmer'},
};
