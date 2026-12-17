// Two clips slide in one above the other and play in sync, each named; a hook sits in the band between them and swaps to a second line.
import React from 'react';
import {AbsoluteFill, Easing, OffthreadVideo, Sequence, useCurrentFrame} from 'remotion';
import {Stage, LayoutKey} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {DEMO, resolveSrc} from '../kit/assets';
import {TITLE, SH} from '../kit/text';
import {prog} from '../kit/footage';
import type {ShotEntry} from '../kit/shot';

export type VersusSplitProps = {
  /** clip in the top half */
  topClip: string;
  /** clip in the bottom half */
  bottomClip: string;
  topName: string;
  bottomName: string;
  /** line in the band between the halves */
  hook: string;
  /** line the band swaps to (on the white bar), the top half dims then */
  swapText: string;
  background?: BackgroundLook;
  /** optional presenter video drawn in the framed panel */
  presenter?: string;
};

const LEN = 160;
const CFG = {
  topFrom: 135, topPos: '50% 55%', bottomFrom: 0, bottomPos: '50% 50%',
  hookAt: 12, hookSize: 50,
  swapAt: 60, swapSize: 84,
  dimTopAt: 76,
  enter: 6,
};
// geometry: halves x40-1040, top y160-770, band 770-890 (centre 830), bottom y890-1500
const HX = 40, HW = 1000, TOP0 = 160, TOP1 = 770, BOT0 = 890, BOT1 = 1500, BAND = 830, R = 26;

const EOUT = Easing.bezier(0.16, 1, 0.3, 1);

const Half: React.FC<{src: string; from: number; pos: string; name: string; y0: number; y1: number; side: 1 | -1; f: number; dim: number}> = ({src, from, pos, name, y0, y1, side, f, dim}) => {
  const k = prog(f, CFG.enter, 16, EOUT);
  const push = 1.04 + 0.04 * (f / LEN);
  const lk = prog(f, CFG.enter + 10, 12, EOUT);
  return <div style={{position: 'absolute', left: HX, top: y0, width: HW, height: y1 - y0, borderRadius: R, overflow: 'hidden', background: '#0b0b0d',
    transform: `translateX(${side * 1120 * (1 - k)}px)`, boxShadow: '0 30px 70px rgba(0,0,0,.5)'}}>
    <AbsoluteFill style={{transform: `scale(${push})`}}>
      <Sequence from={CFG.enter} layout="none">
        <OffthreadVideo src={resolveSrc(src)} muted trimBefore={from > 0 ? from : undefined} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: pos}} />
      </Sequence>
    </AbsoluteFill>
    {dim > 0.001 && <AbsoluteFill style={{background: `rgba(4,4,5,${dim})`}} />}
    <div style={{position: 'absolute', inset: 0, borderRadius: R, border: '2.5px solid rgba(255,255,255,.3)', boxSizing: 'border-box'}} />
    <div style={{position: 'absolute', left: 150 - HX, top: 34, clipPath: 'inset(-10px -30px -8px -30px)'}}>
      <div style={{...TITLE, fontSize: 46, color: '#fff', textShadow: SH, whiteSpace: 'nowrap', transform: `translateY(${(1 - lk) * 120}%)`}}>{name}</div>
    </div>
  </div>;
};

const BandText: React.FC<{f: number; hook: string; swapText: string}> = ({f, hook, swapText}) => {
  const kIn = prog(f, CFG.hookAt, 12, EOUT), kOut = prog(f, CFG.swapAt - 4, 6, Easing.bezier(0.7, 0, 0.84, 0)), kS = prog(f, CFG.swapAt + 3, 10, EOUT);   // the old line clears the band before the new one rises
  const hl = prog(f, CFG.swapAt + 8, 7, Easing.out(Easing.cubic));
  const row = (child: React.ReactNode, y: number) => <div style={{position: 'absolute', left: 0, width: 1080, top: BAND - 60, height: 120, display: 'flex', alignItems: 'center',
    justifyContent: 'center', clipPath: 'inset(0px -20px 0px -20px)'}}><div style={{transform: `translateY(${y}%)`}}>{child}</div></div>;
  return <>
    {f < CFG.swapAt + 3 && f >= CFG.hookAt && row(<div style={{...TITLE, fontSize: CFG.hookSize, color: '#fff', textShadow: SH, whiteSpace: 'nowrap'}}>{hook}</div>, (1 - kIn) * 120 - kOut * 240)}
    {f >= CFG.swapAt + 3 && row(<div style={{...TITLE, fontSize: CFG.swapSize, whiteSpace: 'nowrap', position: 'relative', padding: '0 .16em'}}>
      <span style={{position: 'relative', color: '#fff', textShadow: SH}}>{swapText}</span>
      <span style={{position: 'absolute', inset: '0.02em 0 0.0em 0', background: '#fff', borderRadius: 8, transformOrigin: '0 50%', transform: `scaleX(${hl})`}} />
      <span style={{position: 'absolute', left: 0, top: 0, padding: '0 .16em', color: '#111214', clipPath: `inset(0 ${(1 - hl) * 100}% 0 0)`}}>{swapText}</span></div>, (1 - kS) * 120)}
  </>;
};

const Scene: React.FC<VersusSplitProps> = (p) => {
  const f = useCurrentFrame();
  const dim = 0.34 * prog(f, CFG.dimTopAt, 14, EOUT);
  return <AbsoluteFill>
    <Half src={p.topClip} from={CFG.topFrom} pos={CFG.topPos} name={p.topName} y0={TOP0} y1={TOP1} side={-1} f={f} dim={dim} />
    <Half src={p.bottomClip} from={CFG.bottomFrom} pos={CFG.bottomPos} name={p.bottomName} y0={BOT0} y1={BOT1} side={1} f={f} dim={0} />
    <BandText f={f} hook={p.hook} swapText={p.swapText} />
  </AbsoluteFill>;
};

const KEYS: LayoutKey[] = [{at: 0, mode: 'small'}, {at: CFG.enter, mode: 'out', dur: 12}];

export const VersusSplit: React.FC<VersusSplitProps> = (p) => (
  <Stage keys={KEYS} background={p.background} presenter={p.presenter} behind={<Scene {...p} />} />
);

export const VersusSplitShot: ShotEntry<VersusSplitProps> = {
  id: 'VersusSplit', component: VersusSplit, durationInFrames: LEN,
  defaultProps: {topClip: DEMO.clips[0], bottomClip: DEMO.clips[3], topName: 'OLD', bottomName: 'NEW', hook: 'NEW VS OLD', swapText: '2X FASTER', background: 'shimmer'},
};
