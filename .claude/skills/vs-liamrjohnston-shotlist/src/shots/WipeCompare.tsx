// One frame holds two clips either side of a vertical divider; the divider slides, a rank tag lands, a name retypes, then the right clip fills the frame.
import React from 'react';
import {AbsoluteFill, Easing, OffthreadVideo, interpolate, useCurrentFrame} from 'remotion';
import {Stage, LayoutKey} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {CL} from '../kit/easing';
import {DEMO, resolveSrc} from '../kit/assets';
import {TITLE, SH} from '../kit/text';
import {prog} from '../kit/footage';
import type {ShotEntry} from '../kit/shot';

export type WipeCompareProps = {
  leftClip: string;
  rightClip: string;
  leftName: string;
  /** name over the right clip at first; it is deleted and retyped as rightRename */
  rightName: string;
  rightRename: string;
  /** tag that lands beside the right name */
  rankText: string;
  background?: BackgroundLook;
  /** optional presenter video drawn in the framed panel */
  presenter?: string;
};

const LEN = 190;
const CFG = {
  leftFrom: 60, leftPos: '50% 55%', rightFrom: 100, rightPos: '50% 50%',
  renameAt: 82, rankAt: 38,
  // divider position (0 = left edge, 1 = right edge) keyframes
  divider: [[0, 0.6], [12, 0.6], [44, 0.36], [118, 0.36], [146, 0]] as [number, number][],
};
// geometry: names y212-262, frame x120-960, y292-1150
const FX = 120, FW = 840, FY = 292, FH = 858, R = 26;

const EOUT = Easing.bezier(0.16, 1, 0.3, 1);
const MOVE = Easing.bezier(0.6, 0, 0.2, 1);
const kfm = (f: number, ks: [number, number][]) => {
  if (f <= ks[0][0]) return ks[0][1];
  for (let i = 1; i < ks.length; i++) { const [f1, v1] = ks[i]; const [f0, v0] = ks[i - 1]; if (f <= f1) return v0 + (v1 - v0) * MOVE((f - f0) / (f1 - f0)); }
  return ks[ks.length - 1][1];
};

const Plate: React.FC<{src: string; from: number; pos: string; clip: string}> = ({src, from, pos, clip}) => (
  <AbsoluteFill style={{clipPath: clip, WebkitClipPath: clip}}>
    <OffthreadVideo src={resolveSrc(src)} muted trimBefore={from > 0 ? from : undefined} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: pos}} />
  </AbsoluteFill>
);

const Name: React.FC<{text: string; f: number; at: number; align: 'left' | 'right'; op?: number; children?: React.ReactNode}> = ({text, f, at, align, op = 1, children}) => {
  const k = prog(f, at, 12, EOUT);
  return <div style={{position: 'absolute', top: 206, [align]: FX + 22, width: FW / 2 + 98, display: 'flex',
    justifyContent: align === 'left' ? 'flex-start' : 'flex-end', alignItems: 'center', gap: 16, clipPath: 'inset(-12px -30px -8px -30px)', opacity: op}}>
    <div style={{display: 'flex', alignItems: 'center', gap: 16, transform: `translateY(${(1 - k) * 120}%)`}}>
      {align === 'right' && children}
      <span style={{...TITLE, fontSize: 40, color: '#fff', textShadow: SH, whiteSpace: 'pre'}}>{text}</span>
      {align === 'left' && children}
    </div>
  </div>;
};

const Scene: React.FC<WipeCompareProps> = ({leftClip, rightClip, leftName, rightName, rightRename, rankText}) => {
  const f = useCurrentFrame();
  const enter = prog(f, 0, 14, EOUT);
  const d = kfm(f, CFG.divider);
  const dx = FW * d;
  const push = 1.02 + 0.035 * (f / LEN);
  // the right name retypes: delete then type (2 frames a letter)
  const del0 = CFG.renameAt - 12;
  const nDel = Math.max(0, rightName.length - Math.max(0, Math.floor((f - del0) / 1)));
  const nTyp = Math.max(0, Math.min(rightRename.length, Math.floor((f - CFG.renameAt) / 2) + 1));
  const rightText = f < del0 ? rightName : f < CFG.renameAt ? rightName.slice(0, nDel) : rightRename.slice(0, nTyp);
  const rk = prog(f, CFG.rankAt, 9, EOUT);
  const leftOp = 1 - prog(f, 120, 16, EOUT);
  return <AbsoluteFill>
    <Name text={leftName} f={f} at={6} align="left" op={leftOp} />
    <Name text={rightText || ' '} f={f} at={10} align="right">
      {f >= CFG.rankAt && <span style={{...TITLE, fontSize: 40, position: 'relative', display: 'inline-block', padding: '0 .16em', transform: `scale(${0.7 + 0.3 * rk})`, opacity: rk}}>
        <span style={{position: 'absolute', inset: 0, background: '#fff', borderRadius: 8}} /><span style={{position: 'relative', color: '#111214'}}>{rankText}</span></span>}
    </Name>
    <div style={{position: 'absolute', left: FX, top: FY, width: FW, height: FH, borderRadius: R, overflow: 'hidden', background: '#0b0b0d',
      opacity: interpolate(f, [0, 5], [0, 1], CL), transform: `translateY(${50 * (1 - enter)}px) scale(${0.95 + 0.05 * enter})`, boxShadow: '0 34px 80px rgba(0,0,0,.55)'}}>
      <AbsoluteFill style={{transform: `scale(${push})`}}>
        <Plate src={leftClip} from={CFG.leftFrom} pos={CFG.leftPos} clip={`inset(0px ${FW - dx}px 0px 0px)`} />
        <Plate src={rightClip} from={CFG.rightFrom} pos={CFG.rightPos} clip={`inset(0px 0px 0px ${dx}px)`} />
      </AbsoluteFill>
      {/* the divider: a white line with its round handle */}
      {d > 0.002 && <div style={{position: 'absolute', left: dx - 2.5, top: 0, width: 5, height: FH, background: '#fff', boxShadow: '0 0 0 1px rgba(0,0,0,.25)'}} />}
      {d > 0.002 && <div style={{position: 'absolute', left: dx - 34, top: FH / 2 - 34, width: 68, height: 68, borderRadius: 34, background: '#fff', boxShadow: '0 8px 22px rgba(0,0,0,.45)',
        display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
        <svg width={38} height={22} viewBox="0 0 38 22"><path d="M12 3 L4 11 L12 19 M26 3 L34 11 L26 19" fill="none" stroke="#111214" strokeWidth={3.4} strokeLinecap="round" strokeLinejoin="round" /></svg>
      </div>}
      <div style={{position: 'absolute', inset: 0, borderRadius: R, border: '2.5px solid rgba(255,255,255,.3)', boxSizing: 'border-box'}} />
    </div>
  </AbsoluteFill>;
};

const KEYS: LayoutKey[] = [{at: 0, mode: 'small'}];

export const WipeCompare: React.FC<WipeCompareProps> = (p) => (
  <Stage keys={KEYS} background={p.background} presenter={p.presenter} behind={<Scene {...p} />} />
);

export const WipeCompareShot: ShotEntry<WipeCompareProps> = {
  id: 'WipeCompare', component: WipeCompare, durationInFrames: LEN,
  defaultProps: {leftClip: DEMO.clips[1], rightClip: DEMO.clips[4], leftName: 'CURRENT', rightName: 'EARLY ACCESS', rightRename: 'FINAL', rankText: '#1', background: 'shimmer'},
};
