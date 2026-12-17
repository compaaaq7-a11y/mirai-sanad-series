// A usage panel fills toward its limit while the camera rides the bar's tip, then the overflow pours into a second plan's bar below.
import React from 'react';
import {AbsoluteFill, Easing, useCurrentFrame} from 'remotion';
import {Stage, LayoutKey} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {DEMO, Logo} from '../kit/assets';
import {TITLE, SH, bigSeamMask} from '../kit/text';
import type {ShotEntry} from '../kit/shot';
import {camPath, CamKey, frosted, lerp, Mark, pr, ui, W, Words, World} from '../kit/apps';

export type UsageBarAProps = {
  /** mark of the first plan (top panel) */
  logoA: Logo;
  /** mark of the second plan (lower panel) */
  logoB: Logo;
  /** name of the second plan */
  planB: string;
  /** heading and small line of the first panel */
  label: string;
  resets: string;
  /** first plan fills from fromPct to toPct (whole percent, e.g. 25 to 97); the second plan fills to planBPct */
  fromPct: number;
  toPct: number;
  planBPct: number;
  /** CSS gradient of the second plan's bar */
  gradient: string;
  /** caption, the white block lands on word index 2 */
  words: string[];
  background?: BackgroundLook;
  presenter?: string;
};

const LEN = 168;
const C = {fill0: 10, fill1: 56, rowIn: 86, pour0: 104, pour1: 150, pieces: 10, say: {at: 133, hl: 2, hlAt: 151}};
const U = {panel: '#1a1a19', label: '#f0efec', sub: '#c3c2b7', fill: '#2a78d6', track: '#032042', trackEdge: '#102b4c'};

/* world layout (px) */
const PW = 960, PAD = 52, BAR = PW - PAD * 2, BH = 20;
const PX = 540 - PW / 2, PY = 330, PH = 280;
const BY = PY + 214;                                   // first bar top
const GY = PY + PH + 40, GH = 190, GBY = GY + 46;      // second panel and its bar

type Fills = {from: number; to: number; secondTo: number};
const fillAt = (f: number, c: Fills) => lerp(c.from, c.to, pr(f, C.fill0, C.fill1, Easing.bezier(0.33, 0, 0.12, 1)));
const tipX = (f: number, c: Fills) => PX + PAD + BAR * fillAt(f, c);
const secondFill = (f: number, c: Fills) => lerp(0, c.secondTo, pr(f, C.pour0 + 10, C.pour1 + 8, Easing.bezier(0.3, 0, 0.3, 1)));

const PanelA: React.FC<{f: number; c: Fills; logo: Logo; label: string; resets: string}> = ({f, c, logo, label, resets}) => {
  const fill = fillAt(f, c);
  return <div style={{position: 'absolute', left: PX, top: PY, width: PW, height: PH, borderRadius: 32, background: U.panel, boxShadow: `inset 0 0 0 1.5px ${W(0.08)}, 0 40px 100px rgba(0,0,0,0.55)`}}>
    <div style={{position: 'absolute', left: PAD, top: 42, display: 'flex', alignItems: 'center', gap: 18}}>
      <Mark logo={logo} s={54} /><span style={ui(54, 500, U.label)}>{label}</span>
    </div>
    <div style={{position: 'absolute', right: PAD, top: 52, ...ui(44, 400, U.sub)}}>{Math.round(fill * 100)}% used</div>
    <div style={{position: 'absolute', left: PAD, top: 124, ...ui(40, 400, U.sub)}}>{resets}</div>
    <div style={{position: 'absolute', left: PAD, top: BY - PY, width: BAR, height: BH, borderRadius: BH, background: U.track, boxShadow: `inset 0 0 0 1.5px ${U.trackEdge}`}}>
      <div style={{position: 'absolute', left: 0, top: 0, height: BH, width: Math.max(BH, BAR * fill), borderRadius: BH, background: U.fill}} />
    </div>
  </div>;
};

const PanelB: React.FC<{f: number; c: Fills; logo: Logo; name: string; gradient: string}> = ({f, c, logo, name, gradient}) => {
  if (f < C.rowIn) return null;
  const a = pr(f, C.rowIn, C.rowIn + 18);
  const g = secondFill(f, c);
  return <div style={{position: 'absolute', left: PX, top: GY, width: PW, height: GH, ...frosted(0, 32), opacity: Math.min(1, a * 1.5),
    transform: `translateY(${((1 - a) * 120).toFixed(2)}px)`}}>
    <div style={{position: 'absolute', left: PAD, top: 98, display: 'flex', alignItems: 'center', gap: 18}}>
      <Mark logo={logo} s={60} />
      <span style={{...TITLE, fontSize: 54, color: '#fff', textShadow: SH, paddingTop: 4}}>{name}</span>
    </div>
    <div style={{position: 'absolute', right: PAD, top: 106, ...TITLE, fontSize: 44, color: '#fff', textShadow: SH, opacity: g > 0.005 ? 1 : 0}}>{Math.round(g * 100)}%</div>
    <div style={{position: 'absolute', left: PAD, top: GBY - GY, width: BAR, height: BH, borderRadius: BH, background: W(0.1), boxShadow: `inset 0 0 0 1.5px ${W(0.12)}`}}>
      {g > 0.005 && <div style={{position: 'absolute', left: 0, top: 0, height: BH, width: Math.max(BH, BAR * g), borderRadius: BH,
        background: gradient, backgroundSize: `${BAR}px ${BH}px`}} />}
    </div>
  </div>;
};

/** the overflow: pieces of bar peel off the first tip one after another and arc down into the second bar's growing tip */
const Pour: React.FC<{f: number; c: Fills; gradient: string}> = ({f, c, gradient}) => {
  const out: React.ReactNode[] = [];
  const span = C.pour1 - C.pour0, dur = 18;
  for (let k = 0; k < C.pieces; k++) {
    const t0 = C.pour0 + (span - dur) * (k / (C.pieces - 1));
    const t = pr(f, t0, t0 + dur, Easing.bezier(0.45, 0, 0.55, 1));
    if (t <= 0 || t >= 1) continue;
    const x0 = PX + PAD + BAR * c.to - 26, y0 = BY;
    const x1 = PX + PAD + BAR * secondFill(t0 + dur, c) - 26, y1 = GBY;
    const yv = t * t * (3 - 2 * t);
    const x = lerp(x0, x1, t), y = lerp(y0, y1, yv) - Math.sin(t * Math.PI) * 24;
    out.push(<div key={k} style={{position: 'absolute', left: x, top: y, width: 64, height: BH, borderRadius: BH,
      background: t < 0.5 ? U.fill : gradient, backgroundSize: `${BAR}px ${BH}px`, backgroundPosition: `${-(x1 - PX - PAD)}px 0`,
      transform: `rotate(${(Math.sin(t * Math.PI) * 10).toFixed(2)}deg)`}} />);
  }
  return <>{out}</>;
};

/* camera: whole panel turned hard, then riding the tip (tip on screen centre, close), pull back, then frame both */
const rideKey = (f: number, c: Fills, s: number, ry: number, rx: number): CamKey => ({f, vy: 600, p: {cx: (tipX(f, c) + 870) / 2, cy: BY - 70, s, ry, rx}});
const keys = (c: Fills): CamKey[] => [
  {f: 0, vy: 600, p: {cx: 540, cy: 470, s: 0.78, ry: 12, rx: 12}},
  rideKey(20, c, 1.2, 22, 9),
  rideKey(38, c, 1.26, 23, 8),
  rideKey(58, c, 1.28, 22, 8),
  {f: 80, vy: 600, p: {cx: 590, cy: 560, s: 0.92, ry: 9, rx: 12}},
  {f: 104, vy: 610, p: {cx: 560, cy: 620, s: 0.9, ry: 7, rx: 12}},
  {f: 130, vy: 620, p: {cx: 545, cy: 640, s: 0.92, ry: 4, rx: 10}},
  {f: 168, vy: 620, p: {cx: 540, cy: 640, s: 0.93, ry: 1, rx: 8}},
];

const Scene: React.FC<UsageBarAProps> = (props) => {
  const f = useCurrentFrame();
  const c: Fills = {from: props.fromPct / 100, to: props.toPct / 100, secondTo: props.planBPct / 100};
  const a = pr(f, 0, 14);
  const {p, vy} = camPath(keys(c), f);
  return <AbsoluteFill style={{maskImage: bigSeamMask, WebkitMaskImage: bigSeamMask}}>
    <World p={p} vy={vy}>
      <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1000, opacity: Math.min(1, a * 1.5), transform: `translateY(${((1 - a) * 40).toFixed(2)}px)`}}>
        <PanelA f={f} c={c} logo={props.logoA} label={props.label} resets={props.resets} />
        <PanelB f={f} c={c} logo={props.logoB} name={props.planB} gradient={props.gradient} />
        <Pour f={f} c={c} gradient={props.gradient} />
      </div>
    </World>
    <Words f={f} at={C.say.at} top={256} size={84} words={props.words} hl={C.say.hl} hlAt={C.say.hlAt} />
  </AbsoluteFill>;
};

const KEYS_LAYOUT: LayoutKey[] = [{at: 0, mode: 'big'}];

export const UsageBarA: React.FC<UsageBarAProps> = (props) => (
  <Stage keys={KEYS_LAYOUT} background={props.background} presenter={props.presenter} behind={<Scene {...props} />} />
);

export const UsageBarAShot: ShotEntry<UsageBarAProps> = {
  id: 'UsageBarA', component: UsageBarA, durationInFrames: LEN,
  defaultProps: {
    logoA: {...DEMO.logos[0], name: 'Plan A'}, logoB: {...DEMO.logos[1], name: 'Plan B'}, planB: 'Plan B',
    label: 'Current session', resets: 'Resets at 1:40 PM', fromPct: 25, toPct: 97, planBPct: 56,
    gradient: 'linear-gradient(90deg, #4893FC 0%, #4893FC 27%, #969DFF 78%, #BD99FE 100%)',
    words: ['Never', 'hit', 'limits'], background: 'shimmer',
  },
};
