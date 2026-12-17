// A deep, angled stack of tall clip cards: the top card plays and flicks away on each beat, the last one squares up and a title rises above it.
import React from 'react';
import {AbsoluteFill, Easing, Freeze, OffthreadVideo, interpolate, useCurrentFrame} from 'remotion';
import {Stage, LayoutKey} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {CL} from '../kit/easing';
import {DEMO, resolveSrc} from '../kit/assets';
import {TITLE, SH} from '../kit/text';
import {kf, prog} from '../kit/footage';
import type {ShotEntry} from '../kit/shot';

export type CardStackFlickProps = {
  /** seven portrait (9:16) clips; the first is on top, the last is kept */
  clips: string[];
  /** end title: plain part, then the part in the white bar */
  titlePlain: string;
  titleHighlight: string;
  background?: BackgroundLook;
  /** optional presenter video drawn in the framed panel */
  presenter?: string;
};

const LEN = 171;
// frames each card plays before it loops
const FRAMES = [42, 42, 42, 60, 42, 60, 90];
const CFG = {
  flicks: [32, 59, 79, 100, 112, 124],
  keep: 136,
  title: {at: 136, hlAt: 150, size: 58, top: 214},
  card: {w: 500, h: 889, cx: 540, cy: 724, r: 32},
};

const EOUT = Easing.bezier(0.16, 1, 0.3, 1);
const EIN = Easing.bezier(0.5, 0, 0.75, 0.4);
const EIO = Easing.bezier(0.45, 0, 0.2, 1);

const Title: React.FC<{f: number; plain: string; hlText: string}> = ({f, plain, hlText}) => {
  const T = CFG.title; if (f < T.at) return null;
  const k = prog(f, T.at, 12, EOUT); const hl = prog(f, T.hlAt, 7, Easing.out(Easing.cubic));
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

const FLICK = 11, ADV = 12;   // a flick takes 11 frames; the next card comes forward over 12
const Stack: React.FC<{clips: string[]}> = ({clips}) => {
  const f = useCurrentFrame();
  const K = CFG.card, n = FRAMES.length;
  // how far the stack has advanced (0 = card 0 on top); each flick moves it on by one, smoothly
  const adv = CFG.flicks.reduce((a, at) => a + prog(f, at + 2, ADV, EOUT), 0);
  const keep = prog(f, CFG.keep, 18, EIO);
  // stack camera: angled, slow drift, squares up on keep
  const ry = kf(f, [[0, -16], [CFG.keep, -9]]) * (1 - keep), rx = kf(f, [[0, 9], [CFG.keep, 6]]) * (1 - keep);
  const enter = prog(f, 0, 14, EOUT);
  const lift = 40 * keep;                                // settles a little lower so the end title has clear space above it
  return <AbsoluteFill style={{perspective: 1700, perspectiveOrigin: `${K.cx}px ${K.cy}px`, opacity: interpolate(f, [0, 5], [0, 1], CL)}}>
    <AbsoluteFill style={{transformOrigin: `${K.cx}px ${K.cy}px`, transform: `translateY(${40 * (1 - enter) + lift}px) rotateX(${rx}deg) rotateY(${ry}deg) scale(${0.96 + 0.04 * enter})`}}>
      {Array.from({length: n}, (_, i) => i).reverse().map((i) => {
        const flickAt = CFG.flicks[i];                         // undefined for the last card
        const fl = flickAt !== undefined ? prog(f, flickAt, FLICK, EIN) : 0;
        if (fl >= 1) return null;
        const d = Math.max(0, i - adv);                         // depth in the stack (0 = top)
        if (d > 3.2) return null;
        const dir = i % 2 === 0 ? 1 : -1;
        const x = dir * 1250 * fl, y = -160 * fl + 40 * Math.sin(Math.PI * fl);
        const rz = dir * 26 * fl, fry = dir * 22 * fl;
        const sc = 1 - 0.07 * d, ty = -73 * d;                  // deeper cards are smaller and peek out above
        const dim = Math.min(0.75, 0.24 * d);
        const topAt = i === 0 ? 0 : CFG.flicks[i - 1] + 2;     // when it became the top card
        const vf = f < topAt ? 0 : (f - topAt) % FRAMES[i];
        return <div key={i} style={{position: 'absolute', left: K.cx - K.w / 2, top: K.cy - K.h / 2, width: K.w, height: K.h,
          transform: `translate(${x}px, ${ty + y}px) rotateZ(${rz}deg) rotateY(${fry}deg) scale(${sc})`, transformOrigin: '50% 50%',
          borderRadius: K.r, overflow: 'hidden', background: '#0b0b0d', boxShadow: `0 30px 80px rgba(0,0,0,${0.55 - 0.1 * Math.min(3, d)})`}}>
          <Freeze frame={Math.round(vf)}>
            <OffthreadVideo src={resolveSrc(clips[i % clips.length])} muted style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover'}} />
          </Freeze>
          {dim > 0.01 && <div style={{position: 'absolute', inset: 0, background: `rgba(4,4,5,${dim})`}} />}
          <div style={{position: 'absolute', inset: 0, borderRadius: K.r, border: `3px solid rgba(255,255,255,${0.3 - 0.05 * Math.min(3, d)})`, boxSizing: 'border-box'}} />
        </div>;
      })}
    </AbsoluteFill>
  </AbsoluteFill>;
};

const Scene: React.FC<CardStackFlickProps> = ({clips, titlePlain, titleHighlight}) => {
  const f = useCurrentFrame();
  return <AbsoluteFill><Stack clips={clips} /><Title f={f} plain={titlePlain} hlText={titleHighlight} /></AbsoluteFill>;
};

const KEYS: LayoutKey[] = [{at: 0, mode: 'small'}];

export const CardStackFlick: React.FC<CardStackFlickProps> = (p) => (
  <Stage keys={KEYS} background={p.background} presenter={p.presenter} behind={<Scene {...p} />} />
);

export const CardStackFlickShot: ShotEntry<CardStackFlickProps> = {
  id: 'CardStackFlick', component: CardStackFlick, durationInFrames: LEN,
  defaultProps: {clips: DEMO.clips.slice(0, 7), titlePlain: 'PICK THE ONE', titleHighlight: 'THAT WINS', background: 'shimmer'},
};
