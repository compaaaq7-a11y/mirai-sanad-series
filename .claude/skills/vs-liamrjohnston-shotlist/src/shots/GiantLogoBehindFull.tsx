// The room darkens, a giant logo snaps up behind the presenter and its name rises letter by letter above it, then a slow drift.
import React from 'react';
import {Easing, Img, OffthreadVideo, useCurrentFrame} from 'remotion';
import {Stage, LayoutKey, FACE} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {LIN} from '../kit/easing';
import {resolveSrc, DEMO, Logo} from '../kit/assets';
import {TITLE} from '../kit/text';
import {EOUT, prOut} from '../kit/logos';
import type {ShotEntry} from '../kit/shot';

export type GiantLogoBehindFullProps = {
  logo: Logo;
  /** the word shown above the mark (defaults to the logo name) */
  word?: string;
  background?: BackgroundLook;
  /** optional full-frame presenter video (the room) */
  presenter?: string;
  /** optional transparent cutout of the presenter, drawn over the logo; also gives the soft shadow on the mark */
  presenterMatte?: string;
};

const ON = 28;
const SNAP = Easing.bezier(0.2, 1.18, 0.32, 1);
const MW = 1020, MH = MW * 28 / 52;  // mark box
const MX = 565;                      // its centre x, slightly right of centre
const MTOP = 268;                    // the mark's lower half runs behind the head
const WY = 121, WS = 134;            // the word above it, kept clear of the mark through the drift
const CY = MTOP + MH / 2;
const LEN = 137;

/** the presenter cutout as a soft dark shadow cut to the logo's shape; same framing as the full layout's slow zoom */
const HeadShadow: React.FC<{src: string; matte: string; f: number; rect: {x: number; y: number; w: number; h: number}; op: number}> = ({src, matte, f, rect, op}) => {
  const s = Math.min(1.06, 1 + 0.03 * (f + 1) / 30);
  const mask = `url("${resolveSrc(src)}")`;
  return <div style={{position: 'absolute', inset: 0, opacity: op, maskImage: mask, WebkitMaskImage: mask, maskRepeat: 'no-repeat', WebkitMaskRepeat: 'no-repeat',
    maskSize: `${rect.w}px ${rect.h}px`, WebkitMaskSize: `${rect.w}px ${rect.h}px`, maskPosition: `${rect.x}px ${rect.y}px`, WebkitMaskPosition: `${rect.x}px ${rect.y}px`}}>
    <div style={{position: 'absolute', inset: 0, filter: 'brightness(0) blur(10px)'}}>
      <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, transformOrigin: '0 0', transform: `translate(${540 - 540 * s}px, ${FACE - FACE * s + 4}px) scale(${s})`}}>
        <OffthreadVideo src={resolveSrc(matte)} transparent muted style={{width: 1080, height: 1920}} />
      </div>
    </div>
  </div>;
};

const Behind: React.FC<{logo: Logo; word: string; matte?: string}> = ({logo, word, matte}) => {
  const f = useCurrentFrame();
  const dark = prOut(f, ON - 2, ON + 10, Easing.bezier(0.45, 0, 0.3, 1));
  const up = prOut(f, ON, ON + 15, SNAP);
  const drift = prOut(f, ON, LEN, LIN);
  const y = MTOP + (1 - up) * 520;
  const rx = 16 * (1 - prOut(f, ON, ON + 15, EOUT));
  const op = prOut(f, ON, ON + 5, LIN);
  const sc = 1 + 0.03 * drift, dy = -10 * drift;
  const rect = {x: 540 + (MX - MW / 2 - 540) * sc, y: CY + (y - CY) * sc + dy, w: MW * sc, h: MH * sc};
  return <div style={{position: 'absolute', inset: 0}}>
    {/* the room, darker: a flat wash, nothing blurred */}
    <div style={{position: 'absolute', inset: 0, background: `rgba(4,4,5,${0.64 * dark})`}} />
    {f >= ON - 1 && <div style={{position: 'absolute', inset: 0, transformOrigin: `540px ${CY}px`, transform: `translateY(${dy}px) scale(${sc})`}}>
      <div style={{position: 'absolute', inset: 0, perspective: 1400, perspectiveOrigin: `540px ${MTOP}px`}}>
        <Img src={resolveSrc(logo.src)} style={{position: 'absolute', left: MX - MW / 2, top: y, width: MW, height: MH, objectFit: 'contain', display: 'block', opacity: op,
          transformOrigin: '50% 100%', transform: `rotateX(${rx}deg)`}} />
      </div>
      <div style={{...TITLE, position: 'absolute', left: 0, width: 1080, top: WY, textAlign: 'center', fontSize: WS, color: '#fff', whiteSpace: 'nowrap', letterSpacing: '0.01em'}}>
        {word.toUpperCase().split('').map((ch, i) => { const t = prOut(f, ON + 6 + i * 1.6, ON + 18 + i * 1.6, EOUT);
          return <span key={i} style={{display: 'inline-block', clipPath: 'inset(-20px -20px 0px -20px)'}}>
            <span style={{display: 'inline-block', transform: `translateY(${(1 - t) * 105}%)`}}>{ch === ' ' ? ' ' : ch}</span></span>; })}
      </div>
    </div>}
    {matte && f >= ON - 1 && <HeadShadow src={logo.src} matte={matte} f={f} rect={rect} op={0.8 * prOut(f, ON + 3, ON + 12, LIN)} />}
  </div>;
};

const KEYS: LayoutKey[] = [{at: 0, mode: 'full'}];

export const GiantLogoBehindFull: React.FC<GiantLogoBehindFullProps> = ({logo, word, background, presenter, presenterMatte}) => (
  <Stage keys={KEYS} background={background} presenter={presenter} presenterMatte={presenterMatte}
    mid={<Behind logo={logo} word={word ?? logo.name} matte={presenterMatte} />} />
);

export const GiantLogoBehindFullShot: ShotEntry<GiantLogoBehindFullProps> = {
  id: 'GiantLogoBehindFull', component: GiantLogoBehindFull, durationInFrames: LEN,
  defaultProps: {logo: DEMO.logos[0], background: 'shimmer'},
};
