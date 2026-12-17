// Two logos fly in from far back in depth and land big and centred in joined glass squares, names underneath.
import React from 'react';
import {Easing, interpolate, useCurrentFrame} from 'remotion';
import {Stage, LayoutKey} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {CL, LIN, pr} from '../kit/easing';
import {resolveSrc, DEMO, Logo} from '../kit/assets';
import {TITLE, W} from '../kit/text';
import type {ShotEntry} from '../kit/shot';

export type LogoOrbitProps = {
  /** the two logos, left and right */
  logos: [Logo, Logo];
  background?: BackgroundLook;
  /** optional presenter video drawn in the framed panel under the graphic */
  presenter?: string;
};

const SQ = 400, R = 64;
const TOP = 425;
const V = {x: 540, y: 640};
const P = 1600;
const SMOOTH = Easing.bezier(0.22, 0.61, 0.24, 1);
const GO = 6, LAND = 40;
const LIGHT0 = 50, LIGHT1 = 80;
const LEN = 182;

const kOf = (z: number) => P / (P - z);
const depthAt = (f: number, a: number, b: number, z0: number) => z0 * (1 - interpolate(f, [a, b], [0, 1], {...CL, easing: SMOOTH}));
const around = (k: number) => `translate(${V.x}px, ${V.y}px) scale(${k}) translate(${-V.x}px, ${-V.y}px)`;

const Scene: React.FC<{logos: [Logo, Logo]}> = ({logos}) => {
  const f = useCurrentFrame();
  const kSq = kOf(depthAt(f, GO, LAND, -5200));
  const kMk = kOf(depthAt(f, GO + 3, LAND + 4, -7600));
  const appear = pr(f, GO, GO + 10, LIN);
  const push = pr(f, LAND, 182, Easing.bezier(0.3, 0, 0.6, 1));
  const cam = around(1 + 0.03 * push);
  const names = interpolate(f, [LAND + 2, LAND + 16], [0, 1], {...CL, easing: SMOOTH});
  const lightX = interpolate(f, [LIGHT0, LIGHT1], [-260, SQ * 2 + 260], {...CL, easing: Easing.bezier(0.45, 0, 0.55, 1)});
  const L = 540 - SQ;
  const marks = logos.map((l, i) => ({...l, w: 260, h: 220, cx: 540 + (i === 0 ? -SQ / 2 : SQ / 2)}));
  return <div style={{position: 'absolute', inset: 0, transformOrigin: '0 0', transform: cam}}>
    <div style={{position: 'absolute', inset: 0, transformOrigin: '0 0', transform: around(kSq), opacity: appear}}>
      {[0, 1].map((i) => <div key={i} style={{position: 'absolute', left: L + i * SQ, top: TOP, width: SQ, height: SQ, boxSizing: 'border-box', overflow: 'hidden',
        borderRadius: i === 0 ? `${R}px 0 0 ${R}px` : `0 ${R}px ${R}px 0`,
        background: `linear-gradient(155deg, ${W(0.11)} 0%, ${W(0.03)} 50%, ${W(0.06)} 100%), rgba(16,16,18,0.8)`,
        backdropFilter: 'blur(16px)', WebkitBackdropFilter: 'blur(16px)',
        border: `1.5px solid ${W(0.2)}`, borderRight: i === 0 ? 'none' : undefined, borderLeft: i === 1 ? `1px solid ${W(0.12)}` : undefined,
        boxShadow: `inset 0 1.5px 0 ${W(0.24)}, 0 40px 90px rgba(0,0,0,.55)`}}>
        {f >= LIGHT0 && f <= LIGHT1 + 1 && <div style={{position: 'absolute', top: -120, left: lightX - i * SQ - 120, width: 240, height: SQ + 240,
          transform: 'skewX(-18deg)', background: `linear-gradient(90deg, ${W(0)}, ${W(0.12)} 50%, ${W(0)})`}} />}
      </div>)}
    </div>
    <div style={{position: 'absolute', inset: 0, transformOrigin: '0 0', transform: around(kMk), opacity: pr(f, GO + 3, GO + 13, LIN)}}>
      {marks.map((m, i) => <img key={i} src={resolveSrc(m.src)} style={{position: 'absolute', left: m.cx - m.w / 2, top: TOP + SQ / 2 - m.h / 2, width: m.w, height: m.h,
        objectFit: 'contain', filter: 'drop-shadow(0 10px 22px rgba(0,0,0,.45))'}} />)}
    </div>
    {marks.map((m, i) => <div key={i} style={{position: 'absolute', left: m.cx - 220, width: 440, top: TOP + SQ + 34, textAlign: 'center', opacity: names,
      transform: `translateY(${(1 - names) * 16}px)`, ...TITLE, fontSize: 64, color: '#fff', letterSpacing: '0.01em', textShadow: '0 4px 18px rgba(0,0,0,.5)'}}>
      {m.name}</div>)}
  </div>;
};

const KEYS: LayoutKey[] = [{at: 0, mode: 'small'}];

export const LogoOrbit: React.FC<LogoOrbitProps> = ({logos, background, presenter}) => (
  <Stage keys={KEYS} background={background} presenter={presenter} behind={<Scene logos={logos} />} />
);

export const LogoOrbitShot: ShotEntry<LogoOrbitProps> = {
  id: 'LogoOrbit', component: LogoOrbit, durationInFrames: LEN,
  defaultProps: {logos: [DEMO.logos[0], DEMO.logos[1]], background: 'shimmer'},
};
