// A clip plays inside a second framed window with double outlines; the camera then pushes through it until the clip fills the frame.
import React from 'react';
import {Easing, Freeze, OffthreadVideo, interpolate, useCurrentFrame} from 'remotion';
import {Stage, LayoutKey} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {CL} from '../kit/easing';
import {DEMO, resolveSrc} from '../kit/assets';
import {kf} from '../kit/footage';
import type {ShotEntry} from '../kit/shot';

export type PanelPortalProps = {
  /** the clip shown in the window */
  clip: string;
  background?: BackgroundLook;
  /** optional presenter video drawn in the framed panel */
  presenter?: string;
};

const EOUT = Easing.bezier(0.16, 1, 0.3, 1);
const PUSH = Easing.bezier(0.62, 0, 0.2, 1);

const HW = 444, HH = 520, CY0 = 670, RT = 26, OUT1 = 14, OUT2 = 26; // window: x96-984, y150-1190
const P0 = 74, P1 = 100;                                              // the push starts and lands
const C0 = (2 * HW) / 1080;                                           // the clip covers the window width at rest

const Portal: React.FC<{clip: string}> = ({clip}) => {
  const t = useCurrentFrame();
  const enter = EOUT(Math.max(0, Math.min(1, t / 22)));
  const push = PUSH(Math.max(0, Math.min(1, (t - P0) / (P1 - P0))));
  // window scale: rises in, drifts slowly, then grows past the frame (the camera goes through it)
  const s = (0.94 + 0.06 * enter) * kf(t, [[0, 1], [P0, 1.022]]) * (1 + 1.45 * push) + kf(t, [[P1, 0], [140, 0.15]]);
  const cy = CY0 + 60 * (1 - enter) + (960 - CY0) * push;
  // the clip behind the window: slow push inside it, then it always covers the window across the screen, and lands at exactly full frame
  const hold = kf(t, [[0, 1], [P0, 1.06]]);
  const cover = Math.min(1, (2 * HW * s) / 1080);
  const c = Math.max(C0 * hold + (1 - C0 * hold) * push, Math.min(cover, 1)) * kf(t, [[P1, 1], [140, 1.04]]);
  const ccy = CY0 + (960 - CY0) * push;
  // a slight turn while it rests, square to camera for the push
  const ry = kf(t, [[0, 5], [P0, -2.5]]) * (1 - push), rx = kf(t, [[0, 4], [P0, 1.5]]) * (1 - push);
  const op = interpolate(t, [0, 8], [0, 1], CL);
  const draw = EOUT(Math.max(0, Math.min(1, (t - 4) / 24)));
  const hw = HW * s, hh = HH * s, r = RT * s;
  const rect = (g: number) => ({x: 540 - hw - g * s, y: cy - hh - g * s, w: 2 * (hw + g * s), h: 2 * (hh + g * s), r: r + g * s});
  const o1 = rect(OUT1), o2 = rect(OUT2);
  const vf = Math.max(0, Math.min(149, t + 4));
  return <div style={{position: 'absolute', inset: 0, opacity: op, perspective: 1600, perspectiveOrigin: `540px ${cy}px`}}>
    <div style={{position: 'absolute', inset: 0, transformOrigin: `540px ${cy}px`, transform: `rotateY(${ry}deg) rotateX(${rx}deg)`}}>
      {/* the window: the clip, cut to the window's rounded shape */}
      <div style={{position: 'absolute', left: 540 - hw, top: cy - hh, width: 2 * hw, height: 2 * hh, borderRadius: r, overflow: 'hidden', background: '#0b0b0d',
        boxShadow: `0 40px 100px rgba(0,0,0,${0.45 * (1 - push)})`}}>
        <div style={{position: 'absolute', left: 540 - 540 * c - (540 - hw), top: ccy - 960 * c - (cy - hh), width: 1080, height: 1920, transform: `scale(${c})`, transformOrigin: '0 0'}}>
          <Freeze frame={Math.round(vf)}>
            <OffthreadVideo src={resolveSrc(clip)} muted style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920}} />
          </Freeze>
        </div>
      </div>
      {/* the double outline */}
      <svg width={1080} height={1920} style={{position: 'absolute', inset: 0, overflow: 'visible'}}>
        <rect x={o1.x} y={o1.y} width={o1.w} height={o1.h} rx={o1.r} fill="none" stroke="rgba(255,255,255,0.2)" strokeWidth={1.3}
          pathLength={1000} strokeDasharray={`${1000 * draw} 1000`} />
        <rect x={o2.x} y={o2.y} width={o2.w} height={o2.h} rx={o2.r} fill="none" stroke="rgba(255,255,255,0.11)" strokeWidth={1.2}
          pathLength={1000} strokeDasharray={`${1000 * draw} 1000`} />
      </svg>
    </div>
  </div>;
};

const KEYS: LayoutKey[] = [{at: 0, mode: 'small'}, {at: 76, mode: 'out', dur: 14}];

export const PanelPortal: React.FC<PanelPortalProps> = ({clip, background, presenter}) => (
  <Stage keys={KEYS} background={background} presenter={presenter} behind={<Portal clip={clip} />} />
);

export const PanelPortalShot: ShotEntry<PanelPortalProps> = {
  id: 'PanelPortal', component: PanelPortal, durationInFrames: 140,
  defaultProps: {clip: DEMO.clips[5], background: 'shimmer'},
};
