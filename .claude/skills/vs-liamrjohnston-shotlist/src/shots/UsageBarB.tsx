// A giant usage bar and a huge percentage race to the limit; then a second plan's bar slides in and takes over the whole stage.
import React from 'react';
import {AbsoluteFill, Easing, useCurrentFrame} from 'remotion';
import {Stage, LayoutKey} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {DEMO, Logo} from '../kit/assets';
import {TITLE, SH, bigSeamMask} from '../kit/text';
import type {ShotEntry} from '../kit/shot';
import {lerp, Mark, pr, SMOOTH, ui, W, Words, World} from '../kit/apps';

export type UsageBarBProps = {
  /** mark of the first plan */
  logoA: Logo;
  /** mark of the second plan */
  logoB: Logo;
  /** name of the second plan */
  planB: string;
  /** heading and small line of the first plan */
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
const C = {fill0: 8, fill1: 52, slideIn: 86, take0: 104, take1: 128, second0: 110, second1: 160, say: {at: 133, hl: 2, hlAt: 151}};
const U = {label: '#f0efec', sub: '#c3c2b7', fill: '#2a78d6', track: '#032042', trackEdge: '#102b4c'};
const X0 = 124, X1 = 956, BW = X1 - X0;

type Fills = {from: number; to: number; secondTo: number};
const firstFill = (f: number, c: Fills) => lerp(c.from, c.to, pr(f, C.fill0, C.fill1, Easing.bezier(0.3, 0, 0.12, 1)));
const secondFill = (f: number, c: Fills) => lerp(0, c.secondTo, pr(f, C.second0, C.second1, Easing.bezier(0.35, 0, 0.2, 1)));

const Bar: React.FC<{y: number; h: number; fill: number; bg: string; track: string; edge: string}> = ({y, h, fill, bg, track, edge}) =>
  <div style={{position: 'absolute', left: X0, top: y, width: BW, height: h, borderRadius: h, background: track, boxShadow: `inset 0 0 0 1.5px ${edge}`, overflow: 'hidden'}}>
    <div style={{position: 'absolute', left: 0, top: 0, height: h, width: Math.max(h, BW * fill), borderRadius: h, background: bg, backgroundSize: `${BW}px ${h}px`}} />
  </div>;

/** a huge count: title-face numbers, the % a little smaller */
const Big: React.FC<{v: number; size: number; y: number; o?: number}> = ({v, size, y, o = 1}) =>
  <div style={{position: 'absolute', left: 0, width: 1080, top: y, display: 'flex', justifyContent: 'center', alignItems: 'baseline', opacity: o,
    ...TITLE, color: '#fff', textShadow: SH, lineHeight: 1}}>
    <span style={{fontSize: size, fontVariantNumeric: 'tabular-nums'}}>{Math.round(v * 100)}</span>
    <span style={{fontSize: size * 0.5, marginLeft: size * 0.04}}>%</span>
  </div>;

const Layout: React.FC<{f: number} & UsageBarBProps> = ({f, logoA, logoB, planB, label, resets, fromPct, toPct, planBPct, gradient}) => {
  const c: Fills = {from: fromPct / 100, to: toPct / 100, secondTo: planBPct / 100};
  const a = pr(f, 0, 14);
  const m = pr(f, C.take0, C.take1, SMOOTH);              // the take-over
  const cf = firstFill(f, c), gf = secondFill(f, c);
  const slide = pr(f, C.slideIn, C.slideIn + 18, Easing.bezier(0.16, 1, 0.3, 1));
  // first plan: big layout -> slim line at the top
  const labelY = lerp(268, 380, m), labelS = lerp(54, 44, m);
  const resetsO = 1 - pr(f, C.take0, C.take0 + 8);
  const barY = lerp(690, 452, m), barH = lerp(92, 22, m);
  // second plan: a slim row sliding in under the first bar -> the giant bar
  const gHeadY = lerp(814, 522, m), gBarY = lerp(878, 822, m), gBarH = lerp(22, 80, m);
  return <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1000, opacity: Math.min(1, a * 1.5), transform: `translateY(${((1 - a) * 40).toFixed(2)}px)`}}>
    <div style={{position: 'absolute', left: X0, top: labelY, display: 'flex', alignItems: 'center', gap: 16}}>
      <Mark logo={logoA} s={labelS * 1.05} /><span style={ui(labelS, 500, U.label)}>{label}</span>
    </div>
    <div style={{position: 'absolute', left: X0, top: 342, opacity: resetsO, ...ui(40, 400, U.sub)}}>{resets}</div>
    <div style={{position: 'absolute', right: 1080 - X1, top: labelY + 4, opacity: m, ...ui(44, 400, U.sub)}}>{Math.round(cf * 100)}% used</div>
    <Big v={cf} size={250} y={lerp(410, 330, m)} o={1 - pr(f, C.take0, C.take0 + 10)} />
    <Bar y={barY} h={barH} fill={cf} bg={U.fill} track={U.track} edge={U.trackEdge} />
    {f >= C.slideIn && <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1000, transform: `translateX(${((1 - slide) * 1000).toFixed(1)}px)`}}>
      <div style={{position: 'absolute', left: X0, top: gHeadY, display: 'flex', alignItems: 'center', gap: 16}}>
        <Mark logo={logoB} s={lerp(44, 60, m)} />
        <span style={{...TITLE, fontSize: lerp(42, 56, m), color: '#fff', textShadow: SH, paddingTop: 4}}>{planB}</span>
      </div>
      {m > 0 && <Big v={gf} size={210} y={gHeadY + 74} o={pr(f, C.take0 + 12, C.take0 + 22)} />}
      <Bar y={gBarY} h={gBarH} fill={Math.max(gf, 0.001)} bg={gradient} track={W(0.1)} edge={W(0.14)} />
    </div>}
  </div>;
};

const Scene: React.FC<UsageBarBProps> = (props) => {
  const f = useCurrentFrame();
  const t = SMOOTH(Math.min(1, f / LEN));
  const p = {cx: 540, cy: 600, s: lerp(0.97, 1.0, t), ry: lerp(-7, 3, t), rx: lerp(7, 2, t)};
  return <AbsoluteFill style={{maskImage: bigSeamMask, WebkitMaskImage: bigSeamMask}}>
    <World p={p} vy={600}>
      <Layout f={f} {...props} />
    </World>
    <Words f={f} at={C.say.at} top={256} size={84} words={props.words} hl={C.say.hl} hlAt={C.say.hlAt} />
  </AbsoluteFill>;
};

const KEYS_LAYOUT: LayoutKey[] = [{at: 0, mode: 'big'}];

export const UsageBarB: React.FC<UsageBarBProps> = (props) => (
  <Stage keys={KEYS_LAYOUT} background={props.background} presenter={props.presenter} behind={<Scene {...props} />} />
);

export const UsageBarBShot: ShotEntry<UsageBarBProps> = {
  id: 'UsageBarB', component: UsageBarB, durationInFrames: LEN,
  defaultProps: {
    logoA: {...DEMO.logos[0], name: 'Plan A'}, logoB: {...DEMO.logos[1], name: 'Plan B'}, planB: 'Plan B',
    label: 'Current session', resets: 'Resets at 1:40 PM', fromPct: 25, toPct: 97, planBPct: 56,
    gradient: 'linear-gradient(90deg, #4893FC 0%, #4893FC 27%, #969DFF 78%, #BD99FE 100%)',
    words: ['Never', 'hit', 'limits'], background: 'shimmer',
  },
};
