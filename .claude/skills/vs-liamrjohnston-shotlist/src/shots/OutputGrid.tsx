// A prompt box types one line, the button is pressed, the box glides up and clips land under it as a 2x2 that re-flows to 3x3, all angled in 3D.
import React from 'react';
import {AbsoluteFill, Easing, OffthreadVideo, Sequence, interpolate, useCurrentFrame} from 'remotion';
import {Stage, LayoutKey} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {resolveSrc, DEMO} from '../kit/assets';
import {TITLE, SH} from '../kit/text';
import {UI_FAMILY} from '../kit/fonts';
import type {ShotEntry} from '../kit/shot';

export type OutputGridProps = {
  /** the line typed into the box */
  prompt: string;
  /** label on the main button */
  generateLabel: string;
  /** nine clips in grid order: the first four land as a 2x2, the rest when it re-flows to 3x3 */
  clips: string[];
  /** title: plain words, then the highlighted words */
  title: {plain: string; hl: string};
  background?: BackgroundLook;
  /** optional presenter video drawn in the framed panel under the graphic */
  presenter?: string;
};

const LEN = 150;
const CFG = {
  type: [3, 24],                               // the prompt types on one line
  press: 29,
  rise: [34, 50],                              // the box glides from the middle up to the top as the outputs land
  at: [44, 49, 54, 59, 72, 76, 80, 84, 88],    // frame each tile lands
  reflow: [62, 74],
  title: {at: 99, hlAt: 108, size: 56, top: 1318},
};

type E = (t: number) => number;
const LIN: E = (t) => t;
const EOUT = Easing.bezier(0.16, 1, 0.3, 1);
const EIO = Easing.bezier(0.5, 0, 0.2, 1);
const CL = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const prog = (f: number, a: number, d: number, e: E = EOUT) => e(Math.max(0, Math.min(1, (f - a) / d)));
const kf = (f: number, ks: [number, number, E?][]) => {
  if (f <= ks[0][0]) return ks[0][1];
  for (let i = 1; i < ks.length; i++) { const [f1, v1, e] = ks[i]; const [f0, v0] = ks[i - 1]; if (f <= f1) return v0 + (v1 - v0) * (e ?? LIN)((f - f0) / (f1 - f0)); }
  return ks[ks.length - 1][1];
};
const ui = (size: number, w: number, color: string): React.CSSProperties => ({fontFamily: UI_FAMILY, fontSize: size, fontWeight: w, color, letterSpacing: '-0.01em', whiteSpace: 'pre', lineHeight: 1});

const Title: React.FC<{f: number; plain: string; hl: string}> = ({f, plain, hl: hlText}) => {
  const T = CFG.title; if (f < T.at) return null;
  const k = prog(f, T.at, 12); const hl = prog(f, T.hlAt, 7, Easing.out(Easing.cubic));
  return <div style={{position: 'absolute', left: 0, width: 1080, top: T.top, display: 'flex', justifyContent: 'center', clipPath: 'inset(-8px -40px -20px -40px)'}}>
    <div style={{...TITLE, fontSize: T.size, color: '#fff', textShadow: SH, whiteSpace: 'nowrap', transform: `translateY(${-(1 - k) * 115}%)`}}>
      {plain}{' '}
      <span style={{position: 'relative', display: 'inline-block', padding: '0 .14em'}}>
        <span style={{position: 'absolute', inset: 0, background: '#fff', borderRadius: 8, transformOrigin: '0 50%', transform: `scaleX(${hl})`}} />
        <span style={{position: 'relative', color: hl > 0.5 ? '#111214' : '#fff', textShadow: hl > 0.5 ? 'none' : SH}}>{hlText}</span>
      </span>
    </div>
  </div>;
};

// the prompt box (one row, screen px)
const BX = 120, BY = 262, BW = 840, BH = 124, BY0 = 760;
const Box: React.FC<{press: number; top: number; text: string; caret: boolean; label: string}> = ({press, top, text, caret, label}) => (
  <div style={{position: 'absolute', left: BX, top, width: BW, height: BH, borderRadius: 26,
    background: 'linear-gradient(164.5deg, rgba(120,126,134,.12), rgba(200,204,208,.06)), #17191b', boxShadow: 'inset 0 0 0 2px rgba(255,255,255,.07), 0 24px 60px rgba(0,0,0,.55)'}}>
    <div style={{position: 'absolute', left: 22, top: 34, width: 56, height: 56, borderRadius: 16, background: 'rgba(255,255,255,.05)', boxShadow: 'inset 0 0 0 1.5px rgba(217,217,217,.06)',
      display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
      <svg width={26} height={26} viewBox="0 0 24 24" fill="none"><path d="M12 3.75V20.25M3.75 12H20.25" stroke="#fff" strokeWidth={1.6} strokeLinecap="round" /></svg></div>
    <div style={{position: 'absolute', left: 96, top: 47, ...ui(30, 400, '#fff')}}>{text}{caret && <span style={{display: 'inline-block', width: 2.5, height: 36, marginLeft: 2, verticalAlign: -7, background: '#fff'}} />}</div>
    <div style={{position: 'absolute', right: 20, top: 20, width: 178, height: 84, borderRadius: 18, background: '#D1FE17', overflow: 'hidden', transform: `scale(${1 - 0.06 * press})`,
      boxShadow: '0 10px 34px rgba(0,0,0,.15), 0 4px 12px rgba(0,0,0,.3), 0 1px 2px rgba(0,0,0,.49)'}}>
      <div style={{position: 'absolute', inset: 3, borderRadius: 15, background: 'radial-gradient(120% 80% at 18% 120%, rgba(255,195,28,.55), rgba(255,195,28,0) 62%), linear-gradient(180deg, rgba(255,255,255,.32), rgba(255,255,255,0) 52%)'}} />
      <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: UI_FAMILY, fontSize: 27, fontWeight: 700,
        letterSpacing: '-0.6px', color: '#131517', textTransform: 'uppercase'}}>{label}</div>
    </div>
  </div>
);

// the grid (screen px): 840 x 840 square under the box
const GX = 120, GY = 430, GS = 840;
const slot = (n: number, i: number, gap: number) => { const w = (GS - (n - 1) * gap) / n; return {x: GX + (i % n) * (w + gap), y: GY + Math.floor(i / n) * (w + gap), w}; };
const SLOT3 = [0, 1, 3, 4, 2, 5, 6, 7, 8];     // where each tile sits in the 3x3 (the 2x2 keeps its corner)

const Scene: React.FC<OutputGridProps> = ({prompt, generateLabel, clips, title}) => {
  const f = useCurrentFrame();
  const press = interpolate(f, [CFG.press - 2, CFG.press, CFG.press + 5], [0, 1, 0], CL);
  const rf = prog(f, CFG.reflow[0], CFG.reflow[1] - CFG.reflow[0], EIO);
  const enter = prog(f, 0, 16);
  const rise = prog(f, CFG.rise[0], CFG.rise[1] - CFG.rise[0], EIO);
  const rx = kf(f, [[0, 9], [LEN, 4]]), ry = kf(f, [[0, -8], [LEN, 5]]);
  const s = (0.95 + 0.05 * enter) * (1 + 0.03 * f / LEN);
  const oy = 800;
  return <AbsoluteFill style={{opacity: interpolate(f, [0, 5], [0, 1], CL)}}>
    <AbsoluteFill style={{perspective: 1900, perspectiveOrigin: `540px ${oy}px`}}>
      <AbsoluteFill style={{transformOrigin: `540px ${oy}px`, transform: `translateY(${40 * (1 - enter)}px) rotateX(${rx}deg) rotateY(${ry}deg) scale(${s})`}}>
        <Box press={press} top={BY0 + (BY - BY0) * rise} label={generateLabel} text={prompt.slice(0, Math.round(interpolate(f, CFG.type, [0, prompt.length], CL)))}
          caret={f < CFG.press + 2 && Math.floor(f / 8) % 2 === 0 || (f >= CFG.type[0] && f <= CFG.type[1])} />
        {CFG.at.map((at, i) => {
          if (f < at) return null;
          const src = clips[i % Math.max(1, clips.length)];
          const k = prog(f, at, 10);
          const a = i < 4 ? slot(2, [0, 1, 2, 3][i], 20) : slot(3, SLOT3[i], 18);
          const b = slot(3, SLOT3[i], 18);
          const p = i < 4 ? rf : 1;
          const x = a.x + (b.x - a.x) * p, y = a.y + (b.y - a.y) * p, w = a.w + (b.w - a.w) * p;
          const from = Math.floor(i / Math.max(1, clips.length)) * 90;   // a repeated clip starts at a later moment
          return <div key={i} style={{position: 'absolute', left: x, top: y, width: w, height: w, borderRadius: 22, overflow: 'hidden', background: '#0b0b0d',
            opacity: interpolate(f, [at, at + 3], [0, 1], CL), transform: `translateY(${-60 * (1 - k)}px) scale(${1.12 - 0.12 * k})`, boxShadow: '0 22px 50px rgba(0,0,0,.5)'}}>
            <Sequence from={at} layout="none">
              <OffthreadVideo src={resolveSrc(src)} muted trimBefore={from > 0 ? from : undefined} style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover'}} />
            </Sequence>
            <div style={{position: 'absolute', inset: 0, borderRadius: 22, border: '3px solid rgba(255,255,255,.26)', boxSizing: 'border-box'}} />
          </div>;
        })}
      </AbsoluteFill>
    </AbsoluteFill>
    <Title f={f} plain={title.plain} hl={title.hl} />
  </AbsoluteFill>;
};

const KEYS: LayoutKey[] = [{at: 0, mode: 'out'}];

export const OutputGrid: React.FC<OutputGridProps> = (p) => (
  <Stage keys={KEYS} background={p.background} presenter={p.presenter} behind={<Scene {...p} />} />
);

export const OutputGridShot: ShotEntry<OutputGridProps> = {
  id: 'OutputGrid', component: OutputGrid, durationInFrames: LEN,
  defaultProps: {prompt: 'Make a short ad for a sneaker', generateLabel: 'Generate', clips: DEMO.clips.slice(0, 9),
    title: {plain: 'MORE TESTS,', hl: 'SAME BUDGET'}, background: 'shimmer'},
};
