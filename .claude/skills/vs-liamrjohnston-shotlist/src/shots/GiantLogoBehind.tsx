// A word and a giant logo rise together from behind the presenter panel and settle centred in the band above it, then a slow push.
import React from 'react';
import {Easing, Img, OffthreadVideo, useCurrentFrame} from 'remotion';
import {Stage, LayoutKey, HEAD_TOP} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {LIN} from '../kit/easing';
import {resolveSrc, DEMO, Logo} from '../kit/assets';
import {TITLE} from '../kit/text';
import {EOUT, prOut} from '../kit/logos';
import type {ShotEntry} from '../kit/shot';

export type GiantLogoBehindProps = {
  logo: Logo;
  /** the word shown above the mark (defaults to the logo name) */
  word?: string;
  background?: BackgroundLook;
  /** optional presenter video drawn in the framed panel */
  presenter?: string;
  /** optional transparent cutout of the presenter, drawn over the logo; also gives the soft shadow on the mark */
  presenterMatte?: string;
};

const ON = 28;
const RISE = Easing.bezier(0.3, 0.72, 0.25, 1.05); // smooth ease-out with a gentle settle
const RISE_LEN = 26;
const BAND0 = 140, BAND1 = 1384, BC = (BAND0 + BAND1) / 2;     // the band and its centre
const MW = 900, MH = MW * 28 / 52;                            // mark box
const WS = 150, WGLYPH0 = 0.1 * WS, WGLYPH = 0.67 * WS;       // caps: glyph top sits ~0.1 em under the box top, ~0.67 em tall
const GAP = 58;
const TOTAL = WGLYPH + GAP + MH;                              // word glyphs + gap + mark
const GTOP = BC - TOTAL / 2;                                  // top of the word's glyphs at rest
const WY = GTOP - WGLYPH0, MTOP = GTOP + WGLYPH + GAP;
const FROM = 1420 - GTOP;                                     // start: the whole group hidden below the panel line
const S_SMALL = 938 / 1080;
const LEN = 137;

/** the presenter cutout as a soft dark shadow cut to the logo's shape */
const HeadShadow: React.FC<{src: string; matte: string; rect: {x: number; y: number; w: number; h: number}; op: number}> = ({src, matte, rect, op}) => {
  if (op <= 0.01) return null;
  const mask = `url("${resolveSrc(src)}")`;
  return <div style={{position: 'absolute', inset: 0, opacity: op, maskImage: mask, WebkitMaskImage: mask, maskRepeat: 'no-repeat', WebkitMaskRepeat: 'no-repeat',
    maskSize: `${rect.w}px ${rect.h}px`, WebkitMaskSize: `${rect.w}px ${rect.h}px`, maskPosition: `${rect.x}px ${rect.y}px`, WebkitMaskPosition: `${rect.x}px ${rect.y}px`}}>
    <div style={{position: 'absolute', inset: 0, filter: 'brightness(0) blur(10px)'}}>
      <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, transformOrigin: '0 0', transform: `translate(71px, ${1310 - HEAD_TOP * S_SMALL + 4}px) scale(${S_SMALL})`}}>
        <OffthreadVideo src={resolveSrc(matte)} transparent muted style={{width: 1080, height: 1920}} />
      </div>
    </div>
  </div>;
};

const Rise: React.FC<{logo: Logo; word: string; matte?: string}> = ({logo, word, matte}) => {
  const f = useCurrentFrame();
  const up = prOut(f, ON, ON + RISE_LEN, RISE);
  const tilt = 12 * (1 - prOut(f, ON, ON + RISE_LEN, EOUT));
  const push = prOut(f, ON + RISE_LEN, LEN, LIN);
  const sc = 1 + 0.028 * push;                 // slow camera push about the band centre
  const off = (1 - up) * FROM;                 // the whole group rises as one
  const mY = MTOP + off;
  const rect = {x: 540 + (540 - MW / 2 - 540) * sc, y: BC + (mY - BC) * sc, w: MW * sc, h: MH * sc};
  const clip = 'inset(0px 0px 542px 0px)';    // nothing shows below the panel outline
  if (f < ON - 1) return null;
  return <div style={{position: 'absolute', inset: 0, clipPath: clip, WebkitClipPath: clip}}>
    <div style={{position: 'absolute', inset: 0, transformOrigin: `540px ${BC}px`, transform: `scale(${sc})`}}>
      <div style={{position: 'absolute', inset: 0, perspective: 1500, perspectiveOrigin: `540px ${BC}px`}}>
        <div style={{position: 'absolute', inset: 0, transformOrigin: `540px ${MTOP + MH + off}px`, transform: `translateY(${off}px) rotateX(${tilt}deg)`}}>
          <div style={{...TITLE, position: 'absolute', left: 0, width: 1080, top: WY, textAlign: 'center', fontSize: WS, color: '#fff', whiteSpace: 'nowrap', letterSpacing: '0.01em'}}>{word}</div>
          <Img src={resolveSrc(logo.src)} style={{position: 'absolute', left: 540 - MW / 2, top: MTOP, width: MW, height: MH, objectFit: 'contain', display: 'block'}} />
        </div>
      </div>
    </div>
    {/* soft shadow on the mark, only while it passes behind the presenter's head */}
    {matte && <HeadShadow src={logo.src} matte={matte} rect={rect} op={0.8 * Math.max(0, Math.min(1, (mY + MH - 1280) / 40)) * Math.max(0, Math.min(1, (1400 - mY) / 40))} />}
  </div>;
};

const KEYS: LayoutKey[] = [{at: 0, mode: 'small'}];

export const GiantLogoBehind: React.FC<GiantLogoBehindProps> = ({logo, word, background, presenter, presenterMatte}) => (
  <Stage keys={KEYS} background={background} presenter={presenter} presenterMatte={presenterMatte}
    mid={<Rise logo={logo} word={word ?? logo.name} matte={presenterMatte} />} />
);

export const GiantLogoBehindShot: ShotEntry<GiantLogoBehindProps> = {
  id: 'GiantLogoBehind', component: GiantLogoBehind, durationInFrames: LEN,
  defaultProps: {logo: DEMO.logos[0], background: 'shimmer'},
};
