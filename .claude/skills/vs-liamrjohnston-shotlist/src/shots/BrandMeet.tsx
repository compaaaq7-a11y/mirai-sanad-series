// Two big glass tiles fly in from depth, snap together into one joined lockup, and the names land underneath as one line.
import React from 'react';
import {Easing, Img, interpolate, useCurrentFrame} from 'remotion';
import {Stage, LayoutKey} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {CL, LIN} from '../kit/easing';
import {resolveSrc, DEMO, Logo} from '../kit/assets';
import {TITLE, W, bigSeamMask} from '../kit/text';
import {prOut} from '../kit/logos';
import type {ShotEntry} from '../kit/shot';

export type BrandMeetProps = {
  /** the two logos, left and right */
  logos: [Logo, Logo];
  background?: BackgroundLook;
  /** optional presenter video drawn in the framed panel under the graphic */
  presenter?: string;
};

const SNAP = Easing.bezier(0.2, 1.16, 0.35, 1);
const FAST = Easing.bezier(0.16, 1, 0.3, 1);
const S = 356, R = 64, VY = 450;      // tile size, corner radius, lockup centre line
const MEET = 15;                       // the tiles touch here
const LIGHT0 = 71, LIGHT1 = 100;       // light sweep
const LEN = 150;

const Tile: React.FC<{side: -1 | 1; f: number; logo: Logo; lightX: number}> = ({side, f, logo, lightX}) => {
  const a = side < 0 ? 0 : 3;
  const tx = interpolate(f, [a, MEET], [0, 1], {...CL, easing: FAST});     // sideways: lands exactly on the seam
  const tz = interpolate(f, [a, MEET + 4], [0, 1], {...CL, easing: SNAP}); // depth: a hint of overshoot as they lock
  const x = side * (S / 2) + side * (1 - tx) * 620;
  const z = -(1 - tz) * 1500, ry = -side * 50 * (1 - tx);
  const fuse = prOut(f, MEET - 2, MEET + 6);                               // inner corners square off: one piece
  const inner = R * (1 - fuse);
  const br = side < 0 ? `${R}px ${inner}px ${inner}px ${R}px` : `${inner}px ${R}px ${R}px ${inner}px`;
  const lx = lightX - (x - S / 2);
  return <div style={{position: 'absolute', left: -S / 2, top: -S / 2, width: S, height: S, opacity: prOut(f, a, a + 5, LIN), boxSizing: 'border-box',
    transform: `translate3d(${x}px, 0px, ${z}px) rotateY(${ry}deg)`, borderRadius: br, overflow: 'hidden',
    background: `linear-gradient(155deg, ${W(0.13)} 0%, ${W(0.04)} 55%, ${W(0.075)} 100%), rgba(15,16,18,0.82)`,
    border: `1.5px solid ${W(0.22)}`, ...(side < 0 ? {borderRight: `1px solid ${W(0.1 + 0.12 * (1 - fuse))}`} : {borderLeft: `1px solid ${W(0.1 + 0.12 * (1 - fuse))}`}),
    boxShadow: `inset 0 1.5px 0 ${W(0.26)}, 0 30px 70px rgba(0,0,0,.45)`, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
    <Img src={resolveSrc(logo.src)} style={{width: 232, height: 232, objectFit: 'contain', display: 'block'}} />
    {f >= LIGHT0 && f <= LIGHT1 + 2 && <div style={{position: 'absolute', top: -100, left: lx - 140, width: 280, height: S + 200, transform: 'skewX(-18deg)',
      background: `linear-gradient(90deg, ${W(0)}, ${W(0.15)} 50%, ${W(0)})`}} />}
  </div>;
};

const Lockup: React.FC<{logos: [Logo, Logo]}> = ({logos}) => {
  const f = useCurrentFrame();
  const hold = prOut(f, MEET, 150, Easing.bezier(0.25, 0, 0.5, 1));
  const d = -60 + 120 * hold, ry = -7 + 10 * hold, rx = 6 - 3 * hold;     // one slow push and turn, one direction only
  const lightX = interpolate(f, [LIGHT0, LIGHT1], [-S - 300, S + 300], {...CL, easing: Easing.bezier(0.45, 0, 0.55, 1)});
  const lab = interpolate(f, [MEET + 6, MEET + 18], [0, 1], {...CL, easing: SNAP});
  return <div style={{position: 'absolute', inset: 0, maskImage: bigSeamMask, WebkitMaskImage: bigSeamMask}}>
    <div style={{position: 'absolute', inset: 0, perspective: 1400, perspectiveOrigin: `540px ${VY}px`}}>
      <div style={{position: 'absolute', left: 540, top: VY, transformStyle: 'preserve-3d', transform: `translateZ(${d}px) rotateX(${rx}deg) rotateY(${ry}deg)`}}>
        <Tile side={-1} f={f} logo={logos[0]} lightX={lightX} />
        <Tile side={1} f={f} logo={logos[1]} lightX={lightX} />
        <div style={{position: 'absolute', left: -400, width: 800, top: S / 2 + 40, textAlign: 'center', opacity: lab, transform: `translateY(${(1 - lab) * 18}px)`,
          ...TITLE, fontSize: 56, color: '#fff', letterSpacing: '0.01em', whiteSpace: 'nowrap', textShadow: '0 4px 18px rgba(0,0,0,.5)'}}>
          {logos[0].name}<svg width="26" height="26" viewBox="0 0 26 26" style={{margin: '0 22px', verticalAlign: '6px', opacity: 0.75}}><path d="M3 3 L23 23 M23 3 L3 23" stroke="#fff" strokeWidth="3" strokeLinecap="round" /></svg>{logos[1].name}</div>
      </div>
    </div>
  </div>;
};

const KEYS: LayoutKey[] = [{at: 0, mode: 'big'}];

export const BrandMeet: React.FC<BrandMeetProps> = ({logos, background, presenter}) => (
  <Stage keys={KEYS} background={background} presenter={presenter} behind={<Lockup logos={logos} />} />
);

export const BrandMeetShot: ShotEntry<BrandMeetProps> = {
  id: 'BrandMeet', component: BrandMeet, durationInFrames: LEN,
  defaultProps: {logos: [DEMO.logos[0], DEMO.logos[1]], background: 'shimmer'},
};
