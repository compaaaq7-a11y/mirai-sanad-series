// A bill counts up in whole digits, drops to zero, flies away, then a whole plan card drops in and the camera moves in on one section.
import React from 'react';
import {AbsoluteFill, Easing, Img, useCurrentFrame} from 'remotion';
import {Stage, LayoutKey} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {DEMO, Logo, resolveSrc} from '../kit/assets';
import {TITLE, SH} from '../kit/text';
import type {ShotEntry} from '../kit/shot';
import {frosted, lerp, Mark, mixPose, Pose, pr, rise, SMOOTH, World} from '../kit/apps';

export type CostDropProps = {
  /** mark and name shown at the top of the bill */
  model: Logo;
  /** price per million tokens, whole number; the bill tops out at price x tokensTo and must stay under 1000 */
  price: number;
  /** text after the price, e.g. "per 1M output tokens" */
  unit: string;
  /** the token run (millions): counts from tokensFrom to tokensTo */
  tokensFrom: number;
  tokensTo: number;
  /** label after the token count, e.g. "M output tokens" */
  tokensLabel: string;
  /** label that replaces the token count when the bill drops to zero */
  extraLabel: string;
  /** the plan card image (path under public/) with its pixel size, the box that is shown, and the focus point of the closing move */
  card: {src: string; w: number; h: number; box: {x: number; y: number; w: number; h: number}; r: number; focus: {x: number; y: number}};
  background?: BackgroundLook;
  presenter?: string;
};

const LEN = 240;
const T = {up0: 2, up1: 106, down0: 122, down1: 144, swap: 128, block: 150, out: 154, leave: 148, drop0: 156, drop1: 180, zoom0: 200, zoom1: 222};

/* ---------- the number: one whole digit per place on every frame (no mask, nothing ever clipped) ---------- */
const SIZE = 186, DH = SIZE * 1.04, DW = SIZE * 0.6;
const tokensAt = (f: number, a: number, b: number) => lerp(a, b, pr(f, T.up0, T.up1, Easing.bezier(0.42, 0, 0.3, 1)));
/** whole dollars shown at frame f: up with the tokens, then down to 0 (eased so it leaves and lands slowly) */
const dollarsAt = (f: number, price: number, a: number, b: number) => {
  const top = price * b;
  if (f < T.down0) return Math.round(price * tokensAt(f, a, b));
  return Math.round(top * (1 - pr(f, T.down0, T.down1, Easing.bezier(0.45, 0, 0.3, 1))));
};
type Cnt = {price: number; a: number; b: number};
const digitAt = (f: number, k: number, c: Cnt) => { const v = dollarsAt(f, c.price, c.a, c.b); return v < 10 ** k && k > 0 ? -1 : Math.floor(v / 10 ** k) % 10; };
/** how far a place's digit is through its settle: a fresh digit slides up 0.14 em and firms up over 3 frames, but only when the place had
 *  been holding still before (a slow count); when it changes every frame it just counts, so two digits never show at once */
const settle = (f: number, k: number, c: Cnt) => {
  for (let j = 0; j <= 2; j++) {
    if (digitAt(f - j, k, c) !== digitAt(f - j - 1, k, c)) {
      const held = [1, 2, 3].every((n) => digitAt(f - j - 1, k, c) === digitAt(f - j - 1 - n, k, c));
      return held && digitAt(f - j - 1, k, c) !== -1 ? j / 3 : 1;
    }
  }
  return 1;
};
const Digit: React.FC<{d: number; t: number; color: string}> = ({d, t, color}) => {
  const e = Easing.bezier(0.2, 0.8, 0.3, 1)(t);
  return <div style={{width: DW, height: DH, flex: 'none', textAlign: 'center', color, textShadow: color === '#fff' ? SH : 'none',
    transform: `translateY(${((1 - e) * SIZE * 0.14).toFixed(2)}px)`, opacity: 0.7 + 0.3 * e}}>{d}</div>;
};
/** the number; the white block wipes across it with the ink flipping exactly at the block's edge, so the number stays whole */
const Count: React.FC<{f: number; c: Cnt}> = ({f, c}) => {
  const b = pr(f, T.block, T.block + 7, Easing.bezier(0.4, 0, 0.2, 1));
  const places = [2, 1, 0].filter((k) => digitAt(f, k, c) !== -1);
  const row = (ink: string) => <div style={{position: 'relative', display: 'flex', padding: '0 0.1em'}}>
    <div style={{position: 'relative', color: ink, textShadow: ink === '#fff' ? SH : 'none', width: DW * 0.92, textAlign: 'center'}}>$</div>
    {places.map((k) => <Digit key={k} d={digitAt(f, k, c)} t={settle(f, k, c)} color={ink} />)}
  </div>;
  return <div style={{position: 'relative', display: 'flex', justifyContent: 'center', ...TITLE, fontSize: SIZE, lineHeight: `${DH}px`}}>
    <div style={{position: 'relative'}}>
      {row('#fff')}
      {b > 0 && <div style={{position: 'absolute', inset: 0, clipPath: `inset(0px ${((1 - b) * 100).toFixed(2)}% 0px 0px)`}}>
        <div style={{position: 'absolute', left: 0, right: 0, top: 8, bottom: 4, background: '#fff', borderRadius: 14}} />
        {row('#111214')}
      </div>}
    </div>
  </div>;
};

const Bill: React.FC<{f: number} & Pick<CostDropProps, 'model' | 'price' | 'unit' | 'tokensFrom' | 'tokensTo' | 'tokensLabel' | 'extraLabel'>> =
  ({f, model, price, unit, tokensFrom, tokensTo, tokensLabel, extraLabel}) => {
  const a = pr(f, 0, 14);
  const tok = tokensAt(f, tokensFrom, tokensTo);
  const sw = pr(f, T.swap, T.swap + 10);
  return <div style={{position: 'absolute', left: 150, top: 290, width: 780, height: 610, ...frosted(0, 40), opacity: Math.min(1, a * 1.5),
    transform: `translateY(${((1 - a) * 40).toFixed(2)}px)`, display: 'flex', flexDirection: 'column', alignItems: 'center', paddingTop: 52, boxSizing: 'border-box'}}>
    <div style={{display: 'flex', alignItems: 'center', gap: 18}}>
      <Mark logo={model} s={58} />
      <span style={{...TITLE, fontSize: 54, color: '#fff', textShadow: SH, paddingTop: 5}}>{model.name}</span>
    </div>
    <div style={{...TITLE, fontSize: 42, color: '#fff', textShadow: SH, marginTop: 16}}>${price} {unit}</div>
    <div style={{width: 640, height: 1.5, background: 'rgba(255,255,255,0.16)', marginTop: 34}} />
    <div style={{width: 720, marginTop: 34}}><Count f={f} c={{price, a: tokensFrom, b: tokensTo}} /></div>
    <div style={{position: 'relative', width: 720, height: 60, marginTop: 14}}>
      <div style={{position: 'absolute', left: 0, right: 0, top: 0, textAlign: 'center', ...TITLE, fontSize: 46, color: '#fff', textShadow: SH,
        opacity: 1 - sw, transform: `translateY(${(-sw * 20).toFixed(2)}px)`}}>{tok.toFixed(1)}{tokensLabel}</div>
      {f >= T.swap && <div style={{position: 'absolute', left: 0, right: 0, top: 0, textAlign: 'center', ...TITLE, fontSize: 46, color: '#fff', textShadow: SH,
        ...rise(f, T.swap + 2)}}>{extraLabel}</div>}
    </div>
  </div>;
};

/* ---------- the whole card: drops in from above where the bill was (world px, same plane) ---------- */
const CH = 1250;                                               // card height on screen at scale 1
const CARD = {x: 540, y: 600};                                 // card centre (world)
const geom = (card: CostDropProps['card']) => {
  const KS = CH / card.box.h, CW = card.box.w * KS;
  const focusWorld = {x: CARD.x - CW / 2 + (card.focus.x - card.box.x) * KS, y: CARD.y - CH / 2 + (card.focus.y - card.box.y) * KS};
  return {KS, CW, focusWorld, cardBottom: CARD.y + CH / 2};
};
const Card: React.FC<{f: number; card: CostDropProps['card']}> = ({f, card}) => {
  if (f < T.drop0) return null;
  const {box, src, w, h, r} = card;
  const {KS, CW} = geom(card);
  const c = pr(f, T.drop0, T.drop1, Easing.bezier(0.2, 0.8, 0.25, 1));
  return <div style={{position: 'absolute', left: CARD.x - CW / 2, top: CARD.y - CH / 2, width: CW, height: CH, borderRadius: r * KS, overflow: 'hidden',
    background: '#fff', boxShadow: '0 40px 100px rgba(0,0,0,0.55)', transformOrigin: '50% 100%',
    transform: `translateY(${((1 - c) * -1750).toFixed(1)}px) rotateX(${((1 - c) * 10).toFixed(2)}deg)`}}>
    <Img src={resolveSrc(src)} style={{position: 'absolute', left: -box.x * KS, top: -box.y * KS, width: w * KS, height: h * KS, maxWidth: 'none', display: 'block'}} />
  </div>;
};

/* camera: on the bill; the bill flies up and out, the whole card drops in and holds, then the camera moves in on the focus point,
   framed so the card's own rounded bottom edge sits just above the captions (never sliced) */
const BILL: Pose = {cx: 540, cy: 595, s: 1, ry: -8, rx: 6};
const BILL2: Pose = {cx: 532, cy: 600, s: 1.02, ry: 2, rx: 2};
const WHOLE: Pose = {cx: 540, cy: CARD.y, s: 1, ry: -5, rx: 2};
const WHOLE2: Pose = {cx: 540, cy: CARD.y, s: 1.025, ry: -2, rx: 1.5};
const IN_S = 2.3;
const cam = (f: number, card: CostDropProps['card']): {p: Pose; vy: number} => {
  const {focusWorld, cardBottom} = geom(card);
  const IN: Pose = {cx: CARD.x, cy: focusWorld.y, s: IN_S, ry: 2, rx: 1};
  const IN_VY = 1478 - (cardBottom - focusWorld.y) * IN_S;       // card bottom lands at y 1478
  const sw = pr(f, T.drop0, T.drop1, SMOOTH);
  const bill = mixPose(BILL, BILL2, SMOOTH(Math.min(1, f / T.drop0)));
  const whole = mixPose(WHOLE, WHOLE2, pr(f, T.drop1, T.zoom0, (t) => t));
  let p = mixPose(bill, whole, sw);
  const z = pr(f, T.zoom0, T.zoom1, SMOOTH);
  if (z > 0) p = mixPose(p, {...IN, s: IN.s + 0.05 * pr(f, T.zoom1, LEN, (t) => t)}, z);
  return {p, vy: lerp(lerp(600, 860, sw), IN_VY, z)};
};

const Scene: React.FC<CostDropProps> = ({card, ...bill}) => {
  const f = useCurrentFrame();
  const open = pr(f, T.out - 2, T.out + 10, SMOOTH);            // seam line moves down as the layout opens
  const edge = lerp(980, 1505, open);
  const mask = `linear-gradient(to bottom, black 0px, black ${edge}px, transparent ${edge + 22}px)`;
  const {p, vy} = cam(f, card);
  const gone = pr(f, T.leave, T.leave + 14, Easing.bezier(0.6, 0, 0.9, 0.5));   // the bill flies up and out of frame
  return <AbsoluteFill style={{maskImage: mask, WebkitMaskImage: mask}}>
    <World p={p} vy={vy}>
      <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1000}}>
        {gone < 1 && <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1000, transform: `translateY(${(-1300 * gone).toFixed(1)}px)`}}><Bill f={f} {...bill} /></div>}
        <Card f={f} card={card} />
      </div>
    </World>
  </AbsoluteFill>;
};

const KEYS: LayoutKey[] = [{at: 0, mode: 'big'}, {at: T.out, mode: 'out', dur: 12}];

export const CostDrop: React.FC<CostDropProps> = ({background, presenter, ...rest}) => (
  <Stage keys={KEYS} background={background} presenter={presenter} behind={<Scene {...(rest as CostDropProps)} />} />
);

export const CostDropShot: ShotEntry<CostDropProps> = {
  id: 'CostDrop', component: CostDrop, durationInFrames: LEN,
  defaultProps: {
    model: {...DEMO.logos[1], name: 'Nova API'}, price: 15, unit: 'per 1M output tokens', tokensFrom: 1, tokensTo: 12, tokensLabel: 'M output tokens',
    extraLabel: 'extra on your plan',
    card: {src: 'demo/apps/plan-card.png', w: 632, h: 2143, box: {x: 4, y: 5, w: 624, h: 2125}, r: 40, focus: {x: 285, y: 1505}},
    background: 'shimmer',
  },
};
