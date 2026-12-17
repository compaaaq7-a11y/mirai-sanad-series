// Stage: the vertical frame every shot sits in. Moving background, a graphic layer behind the presenter panel,
// an optional framed presenter panel, an optional cutout on top, and a front layer.
// Without a `presenter` video the panel area shows only the background; the graphic stays where it is.
import React from 'react';
import {AbsoluteFill, Easing, interpolate, OffthreadVideo, Sequence, useCurrentFrame} from 'remotion';
import {BackgroundLook, ReelBackground} from './background';
import {resolveSrc} from './assets';
import {cl} from './easing';

export type Mode = 'full' | 'pop' | 'big' | 'small' | 'out';
export type LayoutKey = {at: number; mode: Mode; dur?: number};
type P = {s: number; x: number; y: number; matte: number; edge: number};

const S_SMALL = 938 / 1080;
/** row of the presenter's hair top and eye line in the presenter video (1080x1920) */
export const HEAD_TOP = 486;
export const FACE = 750;
const BIG_TOP = 1060;
const ease = Easing.bezier(0.7, 0, 0.2, 1);

const params = (mode: Mode, t: number): P => {
  if (mode === 'full') { const s = Math.min(1.06, 1 + 0.03 * t / 30); return {s, x: 540 - 540 * s, y: FACE - FACE * s, matte: 1, edge: 0}; }
  if (mode === 'pop') {
    const s = t < 20 ? interpolate(t, [0, 20], [1.0, 1.14], {...cl, easing: Easing.out(Easing.cubic)}) : Math.min(1.18, 1.14 + 0.012 * (t - 20) / 30);
    return {s, x: 540 - 540 * s, y: 860 - 860 * s, matte: 1, edge: 0};
  }
  if (mode === 'big') { const s = Math.min(1.08, 1 + 0.013 * t / 30); return {s, x: 540 - 540 * s, y: BIG_TOP + (FACE - HEAD_TOP) - FACE * s, matte: 0, edge: 1}; }
  if (mode === 'small') return {s: S_SMALL, x: 71, y: 1310 - HEAD_TOP * S_SMALL, matte: 1, edge: 1};
  return {s: S_SMALL, x: 71, y: 1310 - HEAD_TOP * S_SMALL + 700, matte: 0, edge: 1};
};
const mix = (a: P, b: P, p: number): P => {
  const o = {} as P; (Object.keys(a) as (keyof P)[]).forEach((k) => { o[k] = a[k] + (b[k] - a[k]) * p; }); return o;
};
export const camAt = (keys: LayoutKey[], f: number): P & {mode: Mode; p: number} => {
  let k = 0; for (let i = 0; i < keys.length; i++) if (f >= keys[i].at) k = i;
  const cur = keys[k]; const prev = keys[k - 1];
  const t = Math.max(0, f - cur.at);
  const to = params(cur.mode, t);
  if (!prev) return {...to, mode: cur.mode, p: 1};
  const dur = cur.dur ?? 9; const p = interpolate(f, [cur.at, cur.at + dur], [0, 1], {...cl, easing: ease});
  const from = params(prev.mode, Math.max(0, cur.at - prev.at));
  return {...mix(from, to, p), mode: p < 0.5 ? prev.mode : cur.mode, p};
};
const useCam = (keys: LayoutKey[]) => {
  const f = useCurrentFrame();
  const c = camAt(keys, f); const a = camAt(keys, f - 0.5); const b = camAt(keys, f + 0.5);
  const speed = Math.hypot(b.x - a.x, b.y - a.y) + Math.abs(b.s - a.s) * 1500;
  return {...c, blur: Math.min(12, speed * 0.07)};
};
const camStyle = (c: ReturnType<typeof useCam>): React.CSSProperties => ({transformOrigin: '0 0', transform: `translate(${c.x}px, ${c.y}px) scale(${c.s})`,
  filter: c.blur > 0.2 ? `blur(${c.blur.toFixed(2)}px)` : undefined});

/* ---- panel geometry: a rounded panel with two thin outlines outside it ---- */
type G = {x0: number; x1: number; top: number; bottom: number; rt: number; out: number};
const SMALL: G = {x0: 96, x1: 984, top: 1410, bottom: 1940, rt: 26, out: 14};
const BIG: G = {x0: 56, x1: 1024, top: 1024, bottom: 1940, rt: 26, out: 14};
const geomOf = (m: Mode): G => m === 'big' ? BIG : m === 'small' ? SMALL : m === 'out' ? {...SMALL, top: 2100, bottom: 2700} : {...SMALL, x0: 0, x1: 1080, top: 0, rt: 0};
const mixG = (a: G, b: G, p: number): G => { const o = {} as G; (Object.keys(a) as (keyof G)[]).forEach((k) => { o[k] = a[k] + (b[k] - a[k]) * p; }); return o; };
/** Where the presenter panel is at frame f (moves with the layout keys): {x0, x1, top, bottom, rt, out}. */
export const panelAt = (keys: LayoutKey[], f: number): G => {
  let k = 0; for (let i = 0; i < keys.length; i++) if (f >= keys[i].at) k = i;
  const cur = keys[k], prev = keys[k - 1]; const to = geomOf(cur.mode);
  if (!prev) return to;
  const p = interpolate(f, [cur.at, cur.at + (cur.dur ?? 9)], [0, 1], {...cl, easing: ease});
  return mixG(geomOf(prev.mode), to, p);
};
const shapePath = (q: G, grow = 0): string => {
  const x0 = q.x0 - grow, x1 = q.x1 + grow, top = q.top - grow, bottom = q.bottom + grow, rt = q.rt > 0 ? q.rt + grow : 0;
  return `M${x0} ${top + rt} A${rt} ${rt} 0 0 1 ${x0 + rt} ${top} H${x1 - rt} A${rt} ${rt} 0 0 1 ${x1} ${top + rt} V${bottom} H${x0} Z`;
};
const PanelOutlines: React.FC<{q: G}> = ({q}) => (
  <svg width={1080} height={1920} style={{position: 'absolute', inset: 0}}>
    <path d={shapePath(q, q.out)} fill="none" stroke="rgba(255,255,255,0.2)" strokeWidth={1.3} />
    <path d={shapePath(q, q.out + 12)} fill="none" stroke="rgba(255,255,255,0.11)" strokeWidth={1.2} />
  </svg>
);

export type StageProps = {
  /** layout keys in local frames; first key at 0 */
  keys?: LayoutKey[];
  background?: BackgroundLook;
  /** presenter video (path in the public folder or URL); without it the panel area shows only the background */
  presenter?: string;
  /** frames to skip at the start of the presenter video */
  presenterFrom?: number;
  /** optional transparent cutout of the presenter (alpha video), drawn above the middle layer */
  presenterMatte?: string;
  /** graphic drawn under the panel */
  behind?: React.ReactNode;
  /** graphic drawn between the panel and the cutout */
  mid?: React.ReactNode;
  /** graphic drawn over everything */
  front?: React.ReactNode;
  /** opacity of the panel room, 0 to 1, over local time */
  roomOp?: (t: number) => number;
};

export const Stage: React.FC<StageProps> = ({keys = [{at: 0, mode: 'small'}], background = 'shimmer', presenter, presenterFrom = 0, presenterMatte, behind, mid, front, roomOp}) => {
  const f = useCurrentFrame();
  const c = useCam(keys);
  const q = panelAt(keys, f);
  const room = `path('${shapePath(q)}')`;
  const bx0 = q.x0, bx1 = q.x1;
  const cutClip = `polygon(${bx0}px 0px, ${bx1}px 0px, ${bx1}px 1920px, ${bx0}px 1920px)`;
  return (
    <AbsoluteFill style={{backgroundColor: '#040405'}}>
      <ReelBackground look={background} clock={f} />
      {behind}
      {presenter && <AbsoluteFill style={{clipPath: room, WebkitClipPath: room, opacity: roomOp ? roomOp(f) : 1}}>
        <AbsoluteFill style={camStyle(c)}>
          <OffthreadVideo src={resolveSrc(presenter)} muted trimBefore={presenterFrom > 0 ? presenterFrom : undefined} style={{width: 1080, height: 1920, objectFit: 'cover'}} />
        </AbsoluteFill>
      </AbsoluteFill>}
      {presenter && c.edge > 0.001 && <AbsoluteFill style={{opacity: c.edge}}><PanelOutlines q={q} /></AbsoluteFill>}
      {mid}
      {presenterMatte && c.matte > 0.01 && <AbsoluteFill style={{clipPath: cutClip, WebkitClipPath: cutClip}}>
        <AbsoluteFill style={{...camStyle(c), opacity: c.matte}}>
          <OffthreadVideo src={resolveSrc(presenterMatte)} transparent muted trimBefore={presenterFrom > 0 ? presenterFrom : undefined} style={{width: 1080, height: 1920, objectFit: 'cover'}} />
        </AbsoluteFill>
      </AbsoluteFill>}
      {front}
    </AbsoluteFill>
  );
};
