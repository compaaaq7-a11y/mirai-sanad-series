// A centre tool tile on a low row, three connected tools above it: dotted lines draw out, white pulses run out, coloured pulses return.
import React from 'react';
import {AbsoluteFill, Easing, useCurrentFrame} from 'remotion';
import {Stage, LayoutKey} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {DEMO, Logo} from '../kit/assets';
import {TITLE, SH} from '../kit/text';
import type {ShotEntry} from '../kit/shot';
import {At, bump, camPath, CamKey, Dotted, GLIDE, Mark, pathOf, pointAt, pr, Slab, squiggle, W, Words, World} from '../kit/apps';

export type ConnectionMapProps = {
  /** the tool in the centre (tile at the bottom of the map) */
  centre: Logo;
  /** the three connected tools; each name is drawn over its tile */
  tools: Logo[];
  /** the colour of the pulse that returns from each tool */
  colors: string[];
  /** first caption (the block lands on word index 3) */
  wordsOut: string[];
  /** second caption (the block lands on word index 2) */
  wordsBack: string[];
  background?: BackgroundLook;
  /** optional presenter video drawn in the framed panel under the graphic */
  presenter?: string;
};

const LEN = 158;
const POS = [{x: 248, y: 480}, {x: 540, y: 480}, {x: 832, y: 480}];
const CENTRE_AT = {x: 540, y: 1000};
const APPEAR = 0, DRAW = [58, 64, 70], PULSE_OUT = 90, PULSE_BACK = 128;
const SAY1 = {at: 58, hl: 3, hlAt: 90, out: 124};
const SAY2 = {at: 134, hl: 2, hlAt: 145};
const TILE = 190, CTILE = 260;

const Node: React.FC<{f: number; i: number; logo: Logo}> = ({f, i, logo}) => {
  const n = POS[i];
  const a = pr(f, APPEAR + 3 + i * 3, APPEAR + 20 + i * 3);
  const hit = bump(f, PULSE_OUT + 18 + i * 3, 12);
  const s = (0.86 + 0.14 * a) * (1 + 0.07 * hit);
  return <>
    <At x={n.x} y={n.y} w={TILE} h={TILE} style={{opacity: Math.min(1, a * 1.4), transform: `translateY(${((1 - a) * 50).toFixed(2)}px) scale(${s.toFixed(4)})`}}>
      <Slab r={40} lift={0.05 * hit}><Mark logo={logo} s={132 * 0.95} /></Slab>
    </At>
    <At x={n.x} y={n.y - TILE / 2 - 50} w={380} h={52} style={{opacity: a, display: 'flex', justifyContent: 'center', alignItems: 'center'}}>
      <span style={{...TITLE, fontSize: 40, color: '#fff', textShadow: SH, whiteSpace: 'nowrap'}}>{logo.name}</span>
    </At>
  </>;
};

const pathFor = (i: number) => {
  const c = CENTRE_AT, n = POS[i];
  const a = {x: c.x + (n.x - c.x) * 0.22, y: c.y - CTILE / 2 - 18};
  const b = {x: n.x, y: n.y + TILE / 2 + 18};
  const L = Math.hypot(b.x - a.x, b.y - a.y);
  return squiggle(a, b, 18, Math.max(1, L / 120));
};

const Lines: React.FC<{f: number; colors: string[]}> = ({f, colors}) =>
  <svg width={1080} height={1300} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
    {POS.map((_, i) => {
      const pts = pathFor(i);
      const u = pr(f, DRAW[i], DRAW[i] + 20, Easing.bezier(0.33, 0, 0.2, 1));
      const out = pr(f, PULSE_OUT + i * 3, PULSE_OUT + i * 3 + 20, GLIDE);
      const back = pr(f, PULSE_BACK + i * 3, PULSE_BACK + i * 3 + 18, GLIDE);
      // a pulse with a short tail of smaller dots behind it
      const pulse = (u0: number, col: string, dir: 1 | -1) => [0, 1, 2].map((k) => {
        const uu = u0 - dir * k * 0.045;
        if (u0 <= 0 || u0 >= 1 || uu <= 0 || uu >= 1) return null;
        const p = pointAt(pts, uu);
        return <circle key={k} cx={p.x} cy={p.y} r={[19, 12, 8][k]} fill={col} opacity={[1, 0.7, 0.45][k]} />;
      });
      return <g key={i}>
        <Dotted d={pathOf(pts, u)} dot={11} gap={23} color={W(0.72)} />
        {pulse(out, '#fff', 1)}
        {pulse(1 - back, colors[i % colors.length], -1)}
      </g>;
    })}
  </svg>;

const Centre: React.FC<{f: number; logo: Logo}> = ({f, logo}) => {
  const c = CENTRE_AT;
  const a = pr(f, APPEAR, APPEAR + 18);
  const land = bump(f, PULSE_BACK + 20, 12);
  return <At x={c.x} y={c.y} w={CTILE} h={CTILE} style={{opacity: Math.min(1, a * 1.4), transform: `translateY(${((1 - a) * 60).toFixed(2)}px) scale(${((0.88 + 0.12 * a) * (1 + 0.07 * land)).toFixed(4)})`}}>
    <Slab r={50} lift={0.05 * land}><Mark logo={logo} s={166} /></Slab>
  </At>;
};

/* camera keys (world px): low and turned on the whole map, in on the centre, up as lines draw, up with pulses, down with the results */
const KEYS: CamKey[] = [
  {f: 0, vy: 700, p: {cx: 540, cy: 750, s: 0.88, ry: -9, rx: 15}},
  {f: 34, vy: 700, p: {cx: 540, cy: 770, s: 0.92, ry: -5, rx: 11}},
  {f: 70, vy: 700, p: {cx: 540, cy: 735, s: 0.91, ry: 3, rx: 16}},
  {f: 110, vy: 700, p: {cx: 540, cy: 720, s: 0.92, ry: 5, rx: 10}},
  {f: 140, vy: 700, p: {cx: 540, cy: 745, s: 0.92, ry: 1, rx: 7}},
  {f: 158, vy: 700, p: {cx: 540, cy: 740, s: 0.9, ry: -4, rx: 9}},
];

const Scene: React.FC<ConnectionMapProps> = ({centre, tools, colors, wordsOut, wordsBack}) => {
  const f = useCurrentFrame();
  const {p, vy} = camPath(KEYS, f);
  const mask = 'linear-gradient(180deg, #000 0px, #000 1180px, transparent 1200px)';
  return <AbsoluteFill>
    <World p={p} vy={vy} mask={mask}>
      <Lines f={f} colors={colors} />
      {POS.map((_, i) => <Node key={i} f={f} i={i} logo={tools[i % tools.length]} />)}
      <Centre f={f} logo={centre} />
    </World>
    <Words f={f} at={SAY1.at} out={SAY1.out} top={200} size={62} words={wordsOut} hl={SAY1.hl} hlAt={SAY1.hlAt} />
    <Words f={f} at={SAY2.at} top={200} size={62} words={wordsBack} hl={SAY2.hl} hlAt={SAY2.hlAt} />
  </AbsoluteFill>;
};

const KEYS_LAYOUT: LayoutKey[] = [{at: 0, mode: 'small'}];

export const ConnectionMap: React.FC<ConnectionMapProps> = (props) => (
  <Stage keys={KEYS_LAYOUT} background={props.background} presenter={props.presenter} behind={<Scene {...props} />} />
);

export const ConnectionMapShot: ShotEntry<ConnectionMapProps> = {
  id: 'ConnectionMap', component: ConnectionMap, durationInFrames: LEN,
  defaultProps: {
    centre: DEMO.logos[0], tools: [DEMO.logos[1], DEMO.logos[2], DEMO.logos[3]], colors: ['#3186FF', '#8E6FE8', '#34A853'],
    wordsOut: ['Hands', 'off', 'the', 'job'], wordsBack: ['Result', 'comes', 'back'], background: 'shimmer',
  },
};
