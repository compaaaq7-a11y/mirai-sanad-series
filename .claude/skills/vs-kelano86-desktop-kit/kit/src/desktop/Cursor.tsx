// The pointer. It waits where it is until it has to leave, travels on a slight arc, slows into its
// target, and hesitates a few frames before it clicks, the way a hand does. Anything crossing the
// frame travels on a curve, never a ruler line.
import React from 'react';
import { Easing, useCurrentFrame } from 'remotion';
import { clamp, lerp } from '../lib/ease';
import { hash } from './time';

export type CursorKey = {
  f: number;
  x: number;
  y: number;
  /** Click at this key (the press lands on f). */
  click?: boolean;
  kind?: 'arrow' | 'text';
};

const travelEase = Easing.bezier(0.32, 0, 0.14, 1);
const HESITATE = 5;

export function cursorAt(f: number, keys: CursorKey[]) {
  if (!keys.length) return { x: 0, y: 0, kind: 'arrow' as const, press: 0 };
  let x = keys[0].x;
  let y = keys[0].y;
  let kind: CursorKey['kind'] = keys[0].kind ?? 'arrow';
  for (let i = 1; i < keys.length; i++) {
    const a = keys[i - 1];
    const b = keys[i];
    const arrive = b.f - (b.click ? HESITATE : 0);
    const dist = Math.hypot(b.x - a.x, b.y - a.y);
    const dur = Math.min(Math.max(8, 8 + dist / 55), Math.max(1, arrive - a.f));
    const leave = arrive - dur;
    if (f < leave) break;
    if (f <= arrive) {
      const t = travelEase(clamp((f - leave) / dur));
      const side = hash(`${a.f}:${b.f}`) % 2 ? 1 : -1;
      const bow = Math.sin(Math.PI * t) * dist * 0.07 * side;
      const nx = dist ? -(b.y - a.y) / dist : 0;
      const ny = dist ? (b.x - a.x) / dist : 0;
      x = lerp(a.x, b.x, t) + nx * bow;
      y = lerp(a.y, b.y, t) + ny * bow;
      kind = t > 0.5 ? b.kind ?? 'arrow' : a.kind ?? 'arrow';
      break;
    }
    x = b.x;
    y = b.y;
    kind = b.kind ?? 'arrow';
  }
  let press = 0;
  for (const k of keys) {
    if (k.click && f >= k.f - 1 && f < k.f + 6) press = Math.max(press, 1 - Math.abs(f - k.f - 1.5) / 4.5);
  }
  return { x, y, kind, press: clamp(press) };
}

export const Cursor: React.FC<{ keys: CursorKey[]; scale?: number; from?: number; to?: number }> = ({ keys, scale = 1.3, from = -Infinity, to = Infinity }) => {
  const f = useCurrentFrame();
  if (f < from || f > to) return null;
  const c = cursorAt(f, keys);
  const s = scale * (1 - c.press * 0.14);
  return (
    <div style={{ position: 'absolute', left: c.x, top: c.y, transform: `scale(${s})`, transformOrigin: '0 0', pointerEvents: 'none', filter: 'drop-shadow(0 2px 3px rgba(0,0,0,0.45))' }}>
      {c.kind === 'text' ? (
        <svg width="12" height="22" viewBox="0 0 12 22" style={{ position: 'absolute', left: -6, top: -11 }}>
          <path d="M2 1.5 H5 C5.6 1.5 6 2 6 2.6 V19.4 C6 20 5.6 20.5 5 20.5 H2 M10 1.5 H7 C6.4 1.5 6 2 6 2.6 M10 20.5 H7 C6.4 20.5 6 20 6 19.4" fill="none" stroke="#fff" strokeWidth="3.2" strokeLinecap="round" />
          <path d="M2 1.5 H5 C5.6 1.5 6 2 6 2.6 V19.4 C6 20 5.6 20.5 5 20.5 H2 M10 1.5 H7 C6.4 1.5 6 2 6 2.6 M10 20.5 H7 C6.4 20.5 6 20 6 19.4" fill="none" stroke="#111" strokeWidth="1.4" strokeLinecap="round" />
        </svg>
      ) : (
        <svg width="22" height="26" viewBox="0 0 22 26" style={{ position: 'absolute', left: -2, top: -2 }}>
          <path d="M2 2 L2 20.6 L6.6 16.3 L9.6 23 L12.8 21.6 L9.9 15.1 L16.2 15.1 Z" fill="#111" stroke="#fff" strokeWidth="1.7" strokeLinejoin="round" />
        </svg>
      )}
    </div>
  );
};
