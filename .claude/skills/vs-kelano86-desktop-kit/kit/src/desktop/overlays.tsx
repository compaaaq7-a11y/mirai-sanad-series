// Marks laid over the screen, in screen units so they move with the camera. A highlight takes the
// exact rect of the words it marks, so it never misses them.
import React from 'react';
import { useCurrentFrame } from 'remotion';
import { cubicOut, quadOut } from '../lib/ease';
import { prog } from './time';
import type { Rect } from './theme';

/** A marker band that sweeps across the words left to right (a third of a second), then holds. */
export const Highlight: React.FC<{ rect: Rect; at: number; out?: number; color?: string; pad?: number }> = ({ rect, at, out, color = 'rgba(255,210,63,0.34)', pad = 4 }) => {
  const f = useCurrentFrame();
  if (f < at) return null;
  const p = prog(f, at, at + 10, cubicOut);
  const o = out !== undefined ? 1 - prog(f, out, out + 8) : 1;
  return (
    <div
      style={{
        position: 'absolute', left: rect.x - pad, top: rect.y - pad * 0.6, width: (rect.w + pad * 2) * p, height: rect.h + pad * 1.2,
        background: color, borderRadius: 4, opacity: o, mixBlendMode: 'screen', pointerEvents: 'none',
      }}
    />
  );
};

/** Dims everything outside one area, so the eye goes there. */
export const Spotlight: React.FC<{ rect: Rect; at: number; out?: number; amount?: number; radius?: number }> = ({ rect, at, out, amount = 0.55, radius = 12 }) => {
  const f = useCurrentFrame();
  const o = prog(f, at, at + 8, quadOut) * (out !== undefined ? 1 - prog(f, out, out + 8) : 1);
  if (o <= 0) return null;
  return (
    <div
      style={{
        position: 'absolute', left: rect.x, top: rect.y, width: rect.w, height: rect.h, borderRadius: radius,
        boxShadow: `0 0 0 4000px rgba(0,0,0,${amount * o})`, pointerEvents: 'none',
      }}
    />
  );
};

/** A soft ring where a click lands. */
export const ClickRing: React.FC<{ x: number; y: number; at: number; color?: string }> = ({ x, y, at, color = 'rgba(255,255,255,0.9)' }) => {
  const f = useCurrentFrame();
  const t = f - at;
  if (t < 0 || t > 14) return null;
  const p = cubicOut(t / 14);
  const r = 8 + p * 26;
  return <div style={{ position: 'absolute', left: x - r, top: y - r, width: r * 2, height: r * 2, borderRadius: r, border: `2px solid ${color}`, opacity: 1 - p, pointerEvents: 'none' }} />;
};
