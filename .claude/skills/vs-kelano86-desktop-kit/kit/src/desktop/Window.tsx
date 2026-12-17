// A macOS window: rounded corners, the hairline edge dark mode draws, one big soft shadow, and the
// traffic lights. It opens out of its Dock icon (a heavy thing, so about 16 frames) and
// can close back into it.
import React from 'react';
import { useCurrentFrame } from 'remotion';
import { MAC, SANS, type Rect } from './theme';
import { prog, settle } from './time';
import { clamp, lerp } from '../lib/ease';

export const Lights: React.FC<{ active?: boolean; x?: number; y?: number; size?: number }> = ({ active = true, x = 20, y = 20, size = 14 }) => (
  <div style={{ position: 'absolute', left: x, top: y - size / 2, display: 'flex', gap: size * 0.62 }}>
    {[MAC.red, MAC.yellow, MAC.green].map((c) => (
      <div
        key={c}
        style={{
          width: size, height: size, borderRadius: size,
          background: active ? c : MAC.lightOff,
          boxShadow: active ? 'inset 0 0 0 0.6px rgba(0,0,0,0.22)' : 'inset 0 0 0 0.6px rgba(255,255,255,0.06)',
        }}
      />
    ))}
  </div>
);

export type WindowProps = {
  rect: Rect;
  title?: React.ReactNode;
  active?: boolean;
  /** 'standard' draws a title bar; 'none' leaves the top to the app (Chrome, Notion, Claude draw their own). */
  titlebar?: 'standard' | 'none';
  titleH?: number;
  /** Opens at frame `at`, growing out of `from` (a point on screen, usually the Dock icon). */
  open?: { at: number; from?: { x: number; y: number }; dur?: number };
  /** Closes at frame `at`, shrinking into `to`. */
  close?: { at: number; to?: { x: number; y: number }; dur?: number };
  bg?: string;
  radius?: number;
  children?: React.ReactNode;
  style?: React.CSSProperties;
};

export const Window: React.FC<WindowProps> = ({
  rect, title, active = true, titlebar = 'standard', titleH = 40, open, close, bg = MAC.windowBg, radius = 14, children, style,
}) => {
  const f = useCurrentFrame();
  let s = 1;
  let o = 1;
  let origin = { x: rect.w / 2, y: rect.h / 2 };
  if (open) {
    if (f < open.at) return null;
    const dur = open.dur ?? 16;
    const p = settle(f, open.at, dur);
    s = lerp(open.from ? 0.14 : 0.92, 1, p);
    o = prog(f, open.at, open.at + 5);
    if (open.from) origin = { x: open.from.x - rect.x, y: open.from.y - rect.y };
  }
  if (close && f >= close.at) {
    const dur = close.dur ?? 12;
    const p = prog(f, close.at, close.at + dur, (t) => t * t);
    if (p >= 1) return null;
    s *= lerp(1, close.to ? 0.12 : 0.94, p);
    o *= 1 - clamp((p - 0.55) / 0.45);
    if (close.to) origin = { x: close.to.x - rect.x, y: close.to.y - rect.y };
  }
  return (
    <div
      style={{
        position: 'absolute', left: rect.x, top: rect.y, width: rect.w, height: rect.h,
        transform: `scale(${s})`, transformOrigin: `${origin.x}px ${origin.y}px`, opacity: o,
        borderRadius: radius, background: bg, boxShadow: MAC.shadow, overflow: 'hidden', ...style,
      }}
    >
      {titlebar === 'standard' ? (
        <div
          style={{
            position: 'absolute', left: 0, top: 0, right: 0, height: titleH,
            background: active ? MAC.titlebar : MAC.titlebarInactive, borderBottom: `1px solid rgba(0,0,0,0.5)`,
            display: 'flex', alignItems: 'center', justifyContent: 'center',
          }}
        >
          <Lights active={active} y={titleH / 2} />
          <div style={{ font: `600 15px/1 ${SANS}`, color: active ? '#D6D6D6' : '#8A8A8A' }}>{title}</div>
        </div>
      ) : null}
      <div style={{ position: 'absolute', left: 0, right: 0, bottom: 0, top: titlebar === 'standard' ? titleH : 0, overflow: 'hidden' }}>{children}</div>
      {/* dark mode's light hairline round the edge, above the content */}
      <div style={{ position: 'absolute', inset: 0, borderRadius: radius, boxShadow: `inset 0 0 0 1px ${MAC.edge}`, pointerEvents: 'none' }} />
    </div>
  );
};
