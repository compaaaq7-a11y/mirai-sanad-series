// A tilted leaderboard: a hidden entry climbs to first place, its score appears, and its row opens into a playing video while its name is retyped.
import React from 'react';
import {AbsoluteFill, Easing, Img, OffthreadVideo, Sequence, interpolate, useCurrentFrame} from 'remotion';
import {Stage, LayoutKey} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {resolveSrc, DEMO, Logo} from '../kit/assets';
import {TITLE, SH} from '../kit/text';
import {UI_FAMILY} from '../kit/fonts';
import type {ShotEntry} from '../kit/shot';

export type ArenaRow = {name: string; score: number; /** hue 0..360 of the neutral mark */ hue: number};
export type ArenaClimbProps = {
  /** tool mark and board heading */
  logo: Logo;
  board: string;
  /** the three rows already on the board, top to bottom (scores descending) */
  rows: ArenaRow[];
  /** the climber: hidden name and sub line, final score, then the revealed name and sub line */
  climber: {name: string; sub: string; score: number; newName: string; newSub: string};
  /** white-bar title shown once the climber is first */
  title: {plain: string; hl: string};
  /** clip the winning row opens into */
  video: string;
  background?: BackgroundLook;
  /** optional presenter video drawn in the framed panel under the graphic */
  presenter?: string;
};

const LEN = 240;
const CFG = {
  enterAt: 4,
  passes: [[48, 58], [60, 69], [69, 80]],       // climber passes slot 3->2, 2->1, 1->0
  scoreAt: 82,
  title: {at: 84, hlAt: 90, out: 138, size: 64, top: 218},
  push: [100, 138],
  open: [142, 172],
  outKey: 146,
  videoAt: 144,
  retype: {del: 180, type: 188, sub: 200},
};

type E = (t: number) => number;
const LIN: E = (t) => t;
const EOUT = Easing.bezier(0.16, 1, 0.3, 1);
const EIO = Easing.bezier(0.45, 0, 0.2, 1);
const CL = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const prog = (f: number, a: number, d: number, e: E = EOUT) => e(Math.max(0, Math.min(1, (f - a) / d)));
const kf = (f: number, ks: [number, number, E?][]) => {
  if (f <= ks[0][0]) return ks[0][1];
  for (let i = 1; i < ks.length; i++) { const [f1, v1, e] = ks[i]; const [f0, v0] = ks[i - 1]; if (f <= f1) return v0 + (v1 - v0) * (e ?? LIN)((f - f0) / (f1 - f0)); }
  return ks[ks.length - 1][1];
};
const ui = (size: number, c = '#f4f4f5', w = 500): React.CSSProperties => ({fontFamily: UI_FAMILY, fontSize: size, color: c, fontWeight: w, letterSpacing: '-0.01em', whiteSpace: 'nowrap', lineHeight: 1.1});

// the board (board px; the board is BW wide, drawn at screen x BX at rest)
const BW = 840, BX = 120, BY = 372, ROWH = 128, GAP = 10, HEAD = 196, VIDH = 600;
const BADGE: Record<number, [string, string, string]> = {1: ['#c9a227', 'rgba(201,162,39,.22)', '#f4d774'], 2: ['#9a9a9a', 'rgba(170,170,170,.22)', '#ececec'], 3: ['#b0613f', 'rgba(176,97,63,.25)', '#f2a882']};
const Badge: React.FC<{n: number; size: number; op?: number}> = ({n, size, op = 1}) => { const b = BADGE[n];
  return <div style={{width: size, height: size, borderRadius: size * 0.18, border: `${size * 0.07}px solid ${b[0]}`, background: b[1], boxSizing: 'border-box',
    display: 'flex', alignItems: 'center', justifyContent: 'center', ...ui(size * 0.52, b[2], 600), opacity: op}}>{n}</div>; };
const Lock: React.FC<{size: number}> = ({size}) => <svg width={size} height={size} viewBox="0 0 24 24" style={{flex: 'none'}}>
  <rect x="5" y="10.5" width="14" height="10" rx="2.2" fill="#a3a3a3" /><path d="M8.2 10.5V8a3.8 3.8 0 0 1 7.6 0v2.5" fill="none" stroke="#a3a3a3" strokeWidth={2.2} /></svg>;
/** neutral round mark in a given hue */
const Mark: React.FC<{hue: number; size: number}> = ({hue, size}) => <svg width={size} height={size} viewBox="0 0 24 24" style={{flex: 'none'}}>
  <circle cx="12" cy="12" r="10.5" fill={`hsl(${hue} 70% 58%)`} /><circle cx="12" cy="12" r="4.4" fill="#0b0b0c" fillOpacity={0.55} /></svg>;
const Icon: React.FC<{hue?: number; size: number}> = ({hue, size}) => hue === undefined ? <Lock size={size} /> : <Mark hue={hue} size={size} />;

/** one model row: [badge gap] icon, name (+ sub), score on the right */
const RowView: React.FC<{hue?: number; name: React.ReactNode; sub?: React.ReactNode; score?: number; scoreOp?: number; hi: number}> = ({hue, name, sub, score, scoreOp = 1, hi}) => (
  <div style={{position: 'absolute', inset: 0, borderRadius: 20, background: `rgba(255,255,255,${0.035 + 0.06 * hi})`, border: `2px solid rgba(255,255,255,${0.07 + 0.3 * hi})`, boxSizing: 'border-box',
    display: 'flex', alignItems: 'center', gap: 22, paddingLeft: 166, paddingRight: 80}}>
    <Icon hue={hue} size={50} />
    <div style={{display: 'flex', flexDirection: 'column', justifyContent: 'center'}}>
      <div style={ui(46)}>{name}</div>{sub !== undefined && <div style={{...ui(30, '#8b8b8b', 400), marginTop: 4}}>{sub || ' '}</div>}</div>
    {score !== undefined && <div style={{marginLeft: 'auto', ...ui(46), opacity: scoreOp}}>{score}</div>}
  </div>);

const typed = (s: string, f: number, a: number, cps: number) => s.slice(0, Math.max(0, Math.min(s.length, Math.floor(((f - a) / 30) * cps))));

const Title: React.FC<{f: number; plain: string; hl: string}> = ({f, plain, hl: hlText}) => {
  const T = CFG.title; if (f < T.at || f >= T.out + 8) return null;
  const k = prog(f, T.at, 12); const hl = prog(f, T.hlAt, 7, Easing.out(Easing.cubic)); const o = 1 - prog(f, T.out, 8, LIN);
  return <div style={{position: 'absolute', left: 0, width: 1080, top: T.top, display: 'flex', justifyContent: 'center', clipPath: 'inset(-20px -40px -8px -40px)', opacity: o}}>
    <div style={{...TITLE, fontSize: T.size, color: '#fff', textShadow: SH, whiteSpace: 'nowrap', transform: `translateY(${(1 - k) * 115}%)`}}>
      {plain}{' '}
      <span style={{position: 'relative', display: 'inline-block', padding: '0 .14em'}}>
        <span style={{position: 'absolute', inset: 0, background: '#fff', borderRadius: 8, transformOrigin: '0 50%', transform: `scaleX(${hl})`}} />
        <span style={{position: 'relative', color: hl > 0.5 ? '#111214' : '#fff', textShadow: hl > 0.5 ? 'none' : SH}}>{hlText}</span>
      </span>
    </div>
  </div>;
};

const Scene: React.FC<ArenaClimbProps> = ({logo, board, rows, climber: C, title, video}) => {
  const f = useCurrentFrame();
  // climber slot (3 = bottom, 0 = top) and the others' slots
  const pass = CFG.passes.map(([a, b]) => prog(f, a, b - a, EIO));
  const cSlot = 3 - pass[0] - pass[1] - pass[2];
  const oSlot = (i: number) => i + pass[2 - i];   // row i (0 top) moves down one when the climber passes it
  const enter = prog(f, CFG.enterAt, 16);
  const won = prog(f, CFG.scoreAt, 10);
  const push = prog(f, CFG.push[0], CFG.push[1] - CFG.push[0], EIO);
  const open = prog(f, CFG.open[0], CFG.open[1] - CFG.open[0], EIO);
  const boardIn = prog(f, 0, 14);
  // camera on the board: tilted, slow drift; push onto row 0; then square to camera with row 0 as a full-width card
  const rx = kf(f, [[0, 13], [100, 8]]) * (1 - push * 0.6) * (1 - open);
  const ry = kf(f, [[0, -14], [100, -6]]) * (1 - push * 0.5) * (1 - open);
  const rowY0 = BY + HEAD;                                   // row 0 top at rest (screen y, untransformed)
  const sRest = 0.97 + 0.03 * boardIn + 0.02 * f / 100;
  const sPush = 1.08, sOpen = 1000 / BW;
  const s = sRest + (sPush - sRest) * push + (sOpen - (sRest + (sPush - sRest) * push)) * open;
  const ax = BX + BW / 2, ay = rowY0 + ROWH / 2;              // anchor: centre of row 0
  const tx = 0, ty = kf(f, [[0, 30], [14, 0, EOUT]]) + (60 * push) * (1 - open) + (470 + ROWH * sOpen / 2 - ay) * open;
  const others = 1 - prog(f, CFG.open[0] - 2, 14, LIN);
  const vh = VIDH * open;
  const vOn = f >= CFG.videoAt;
  // retype
  const R = CFG.retype; const del = Math.max(0, C.name.length - Math.floor(Math.max(0, f - R.del) * 1.6));
  const name = f >= R.type ? typed(C.newName, f, R.type, 22) : C.name.slice(0, f < R.del ? C.name.length : del);
  const sub = f < R.sub ? (f >= R.del ? '' : C.sub) : typed(C.newSub, f, R.sub, 26);
  const caretOn = f >= R.del - 4 && f < R.sub + 30;
  const caret = caretOn ? <span style={{display: 'inline-block', width: 4, height: 48, background: '#fff', marginLeft: 3, verticalAlign: -8, opacity: Math.floor(f / 14) % 2 === 0 ? 1 : 0.2}} /> : null;
  const slotTop = (slot: number) => slot * (ROWH + GAP);
  return <AbsoluteFill>
    <Title f={f} plain={title.plain} hl={title.hl} />
    <AbsoluteFill style={{perspective: 1800, perspectiveOrigin: `${ax}px ${ay}px`, opacity: interpolate(f, [0, 5], [0, 1], CL)}}>
      <AbsoluteFill style={{transformOrigin: `${ax}px ${ay}px`,
        transform: `translate(${tx}px, ${ty}px) rotateX(${rx}deg) rotateY(${ry}deg) scale(${s})`}}>
        {/* the board card, header and column labels */}
        <div style={{position: 'absolute', left: BX - 28, top: BY, width: BW + 56, height: HEAD + 4 * (ROWH + GAP) + 24, borderRadius: 30, background: '#0b0b0c',
          border: '2px solid rgba(255,255,255,.12)', boxSizing: 'border-box', boxShadow: '0 40px 100px rgba(0,0,0,.6)', opacity: others}}>
          <div style={{position: 'absolute', left: 52, top: 34, display: 'flex', alignItems: 'center', gap: 20}}>
            <div style={{width: 72, height: 72, borderRadius: 72 * 0.24, background: 'rgba(255,255,255,.1)', border: '2px solid rgba(255,255,255,.16)', boxSizing: 'border-box', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
              <Img src={resolveSrc(logo.src)} style={{width: 72 * 0.62, height: 72 * 0.62, objectFit: 'contain'}} /></div>
            <span style={ui(50, '#fff', 600)}>{board}</span>
          </div>
          <div style={{position: 'absolute', left: 104, right: 100, top: 140, display: 'flex', ...ui(30, '#7a7a7a', 400)}}>
            <span style={{width: 166}}>#</span><span>Model</span><span style={{marginLeft: 'auto'}}>Score</span></div>
        </div>
        {/* the other rows (slide down as the climber passes) */}
        {rows.map((r, i) => <div key={r.name} style={{position: 'absolute', left: BX, top: rowY0 + slotTop(oSlot(i)), width: BW, height: ROWH, opacity: others}}>
          <RowView hue={r.hue} name={r.name} score={r.score} hi={0} /></div>)}
        {/* rank badges belong to the slots, 1 to 3 */}
        {[1, 2, 3].map((n) => <div key={n} style={{position: 'absolute', left: BX + 78, top: rowY0 + slotTop(n - 1) + (ROWH - 58) / 2, opacity: n === 1 ? 1 : others}}><Badge n={n} size={58} /></div>)}
        {/* the climber: in front while it passes, then row 0, which opens into its video */}
        <div style={{position: 'absolute', left: BX, top: rowY0 + slotTop(cSlot) + 90 * (1 - enter), width: BW, height: ROWH + vh, opacity: enter,
          transform: `translateX(${36 * Math.sin(Math.PI * (cSlot % 1))}px) scale(${1 + 0.035 * Math.sin(Math.PI * (cSlot % 1))})`, boxShadow: `0 24px 60px rgba(0,0,0,${0.5 * enter})`, borderRadius: 20}}>
          <div style={{position: 'absolute', left: 0, top: 0, width: BW, height: ROWH + vh, borderRadius: 20, overflow: 'hidden', background: '#0b0b0c'}}>
            {vOn && <div style={{position: 'absolute', left: 0, top: ROWH, width: BW, height: VIDH, overflow: 'hidden'}}>
              <Sequence from={CFG.videoAt} layout="none">
                <OffthreadVideo src={resolveSrc(video)} muted
                  style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover', transformOrigin: '50% 100%', transform: 'scale(1.12)'}} />
              </Sequence>
            </div>}
            <div style={{position: 'absolute', left: 0, top: 0, width: BW, height: ROWH}}>
              <RowView name={<>{name}{caret}</>} sub={sub} score={C.score} scoreOp={won} hi={won} />
            </div>
            {/* badge 1 sits in the row once it has won (the slot badge underneath is covered) */}
            <div style={{position: 'absolute', left: 78, top: (ROWH - 58) / 2, opacity: won}}><Badge n={1} size={58} /></div>
          </div>
          <div style={{position: 'absolute', inset: 0, borderRadius: 20, border: `2px solid rgba(255,255,255,${0.3 * won})`, boxSizing: 'border-box', pointerEvents: 'none'}} />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  </AbsoluteFill>;
};

const KEYS: LayoutKey[] = [{at: 0, mode: 'small'}, {at: CFG.outKey, mode: 'out', dur: 14}];

export const ArenaClimb: React.FC<ArenaClimbProps> = (p) => (
  <Stage keys={KEYS} background={p.background} presenter={p.presenter} behind={<Scene {...p} />} />
);

export const ArenaClimbShot: ShotEntry<ArenaClimbProps> = {
  id: 'ArenaClimb', component: ArenaClimb, durationInFrames: LEN,
  defaultProps: {
    logo: DEMO.logos[0], board: 'Arena',
    rows: [{name: 'Model B', score: 1141, hue: 210}, {name: 'Model C', score: 1068, hue: 150}, {name: 'Model D', score: 987, hue: 30}],
    climber: {name: 'Model F', sub: 'Anonymous', score: 1204, newName: 'Model A', newSub: 'by Acme'},
    title: {plain: '#1 IN A', hl: 'BLIND TEST'}, video: DEMO.clips[1], background: 'shimmer',
  },
};
