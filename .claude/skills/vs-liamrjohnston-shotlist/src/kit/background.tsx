import React from 'react';
import {AbsoluteFill} from 'remotion';

export type BackgroundLook = 'shimmer' | 'pulse' | 'halftone';
export const REEL_BG_BASE = '#040405';
const W = 1080, H = 1920;
const hash = (i: number, j: number, k = 0) => { const x = Math.sin(i * 127.1 + j * 311.7 + k * 74.7) * 43758.5453; return x - Math.floor(x); };
const hex2 = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
const col = (v: number, lift = 0, accent?: string) => {
  if (!accent || lift <= 0) { const c = Math.round(v); return `rgb(${c},${c},${c + 1})`; }
  const [r, g, b] = hex2(accent); const k = Math.min(1, lift) * (v / 255);
  return `rgb(${Math.round(v * (1 - lift) + r * k * lift * 1.5)},${Math.round(v * (1 - lift) + g * k * lift * 1.5)},${Math.round(v * (1 - lift) + b * k * lift * 1.5)})`;
};
const band = (u: number, sharp = 6) => Math.pow(0.5 + 0.5 * Math.cos(u * Math.PI * 2), sharp);

// Dot grid with a slow faint light wave.
const Shimmer3: React.FC<{f: number; accent?: string}> = ({f, accent}) => {
  const S = 44, t = f / 30; const ox = 540 % S, oy = 960 % S; const out: React.ReactNode[] = [];
  for (let y = oy; y <= H + S; y += S) for (let x = ox; x <= W + S; x += S) {
    const a = band((x * 0.6 + y) / 1000 - t * 0.1, 5);
    const lead = band((x * 0.6 + y) / 1000 - t * 0.1 - 0.035, 40);
    const b = band((-x * 0.8 + y) / 1400 + t * 0.05, 4);
    const lift = Math.min(1, 0.75 * a + 0.6 * lead + 0.3 * b);
    out.push(<circle key={`${x}-${y}`} cx={x} cy={y} r={1.7 + 0.6 * a + 0.3 * lead} fill={col(26 + 34 * lift, accent ? lift : 0, accent)} />);
  }
  return <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>{out}</svg>;
};

// Dim head colour of the moving streaks.
const dimHead = (accent?: string) => { if (!accent) return '#46464C'; const [r, g, b] = hex2(accent); const k = 0.36; return `rgb(${Math.round(r * k)},${Math.round(g * k)},${Math.round(b * k)})`; };

// Faint grid with a few dim streaks travelling along it.
const Pulse3: React.FC<{f: number; accent?: string}> = ({f, accent}) => {
  const m = 36, M = m * 4, ox = 540 % M, oy = 960 % M, t = f / 30; const els: React.ReactNode[] = [];
  for (let x = 540 % m; x <= W; x += m) els.push(<line key={`vx${x}`} x1={x} x2={x} y1={0} y2={H} stroke="#0B0B0D" strokeWidth={1} />);
  for (let y = 960 % m; y <= H; y += m) els.push(<line key={`hy${y}`} x1={0} x2={W} y1={y} y2={y} stroke="#0B0B0D" strokeWidth={1} />);
  for (let x = ox; x <= W; x += M) els.push(<line key={`VX${x}`} x1={x} x2={x} y1={0} y2={H} stroke="#141417" strokeWidth={1.2} />);
  for (let y = oy; y <= H; y += M) els.push(<line key={`HY${y}`} x1={0} x2={W} y1={y} y2={y} stroke="#141417" strokeWidth={1.2} />);
  const head = dimHead(accent);
  for (let k = 0; k < 6; k++) {
    const horiz = k % 2 === 0; const span = horiz ? W : H; const len = 220; const speed = 85 + 45 * hash(k, 9);
    const travel = span + len; const cycle = travel / speed; const tt = t + cycle * ((k + 0.5) / 6 + 0.1 * hash(k, 4)); const n = Math.floor(tt / cycle); const p = (tt % cycle) / cycle;
    const lanes = horiz ? Math.floor((H - oy) / M) + 1 : Math.floor((W - ox) / M) + 1;
    const lane = (horiz ? oy : ox) + M * Math.floor(hash(k, n, 2) * lanes); const fwd = hash(k, n, 5) > 0.5;
    const tip = -len + travel * p; const a = fwd ? tip : span - tip; const tail = fwd ? a - len : a + len;
    const id = `p3g${k}`;
    els.push(<linearGradient key={`lg${k}`} id={id} gradientUnits="userSpaceOnUse" x1={horiz ? tail : lane} y1={horiz ? lane : tail} x2={horiz ? a : lane} y2={horiz ? lane : a}>
      <stop offset="0" stopColor={head} stopOpacity={0} /><stop offset="0.8" stopColor={head} stopOpacity={0.6} /><stop offset="1" stopColor={head} stopOpacity={1} /></linearGradient>);
    els.push(horiz ? <line key={`s${k}`} x1={tail} x2={a} y1={lane} y2={lane} stroke={`url(#${id})`} strokeWidth={1.4} strokeLinecap="round" />
                   : <line key={`s${k}`} y1={tail} y2={a} x1={lane} x2={lane} stroke={`url(#${id})`} strokeWidth={1.4} strokeLinecap="round" />);
  }
  return <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>{els}</svg>;
};

// Even dot screen with soft patches drifting and the dots under each gently growing.
const Halftone3: React.FC<{f: number}> = ({f}) => {
  const S = 26, t = f / 30; const out: React.ReactNode[] = [];
  const blobs = [0, 1, 2].map((i) => ({
    x: 540 + 380 * Math.sin(t * 0.16 + i * 2.1), y: 960 + 700 * Math.sin(t * 0.11 + i * 1.7 + 0.6), r: 360 + 60 * i,
  }));
  for (let y = 960 % S; y <= H; y += S) for (let x = 540 % S; x <= W; x += S) {
    let n = 0; for (const b of blobs) { const d = Math.hypot(x - b.x, y - b.y) / b.r; n = Math.max(n, d < 1 ? Math.pow(0.5 + 0.5 * Math.cos(d * Math.PI), 1.6) : 0); }
    out.push(<circle key={`${x}-${y}`} cx={x} cy={y} r={0.9 + 1.9 * n} fill={col(20 + 26 * n)} />);
  }
  return <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>{out}</svg>;
};

// The whole moving background: first child of the root.
export const ReelBackground: React.FC<{look: BackgroundLook; clock: number; accent?: string}> = ({look, clock, accent}) =>
  <AbsoluteFill style={{background: REEL_BG_BASE}}>
    {look === 'shimmer' && <Shimmer3 f={clock} accent={accent} />}
    {look === 'pulse' && <Pulse3 f={clock} accent={accent} />}
    {look === 'halftone' && <Halftone3 f={clock} />}
  </AbsoluteFill>;
