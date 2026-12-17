// The camera over the virtual screen. Keys name the part of the screen to frame; between keys it
// travels on an ease in-out, zooming geometrically so a push feels even. A key can
// tilt the screen into 3D.
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { clamp, cubicInOut, lerp, type Ease } from '../lib/ease';
import { SCREEN } from './theme';

export type CamKey = {
  f: number;
  /** The screen area to frame (screen units). h defaults to the output's aspect. */
  x: number;
  y: number;
  w: number;
  h?: number;
  /** 'contain' keeps the whole area in frame; 'cover' fills the frame with it. */
  fit?: 'contain' | 'cover';
  /** Degrees. tiltX > 0 lays the top back; tiltY > 0 turns the right side away. */
  tiltX?: number;
  tiltY?: number;
  /** Ease of the move arriving at this key. */
  ease?: Ease;
};

type Pose = { cx: number; cy: number; s: number; tx: number; ty: number };

function pose(k: CamKey, W: number, H: number): Pose {
  const h = k.h ?? (k.w * H) / W;
  const sx = W / k.w;
  const sy = H / h;
  const s = (k.fit ?? 'contain') === 'cover' ? Math.max(sx, sy) : Math.min(sx, sy);
  return { cx: k.x + k.w / 2, cy: k.y + h / 2, s, tx: k.tiltX ?? 0, ty: k.tiltY ?? 0 };
}

export function cameraAt(f: number, keys: CamKey[], W: number, H: number): Pose {
  if (!keys.length) return { cx: SCREEN.w / 2, cy: SCREEN.h / 2, s: Math.min(W / SCREEN.w, H / SCREEN.h), tx: 0, ty: 0 };
  if (f <= keys[0].f) return pose(keys[0], W, H);
  for (let i = 1; i < keys.length; i++) {
    const b = keys[i];
    if (f <= b.f) {
      const a = keys[i - 1];
      const pa = pose(a, W, H);
      const pb = pose(b, W, H);
      const t = (b.ease ?? cubicInOut)(clamp((f - a.f) / Math.max(1, b.f - a.f)));
      return {
        cx: lerp(pa.cx, pb.cx, t),
        cy: lerp(pa.cy, pb.cy, t),
        s: Math.exp(lerp(Math.log(pa.s), Math.log(pb.s), t)),
        tx: lerp(pa.tx, pb.tx, t),
        ty: lerp(pa.ty, pb.ty, t),
      };
    }
  }
  return pose(keys[keys.length - 1], W, H);
}

/** A slow handheld-free drift: tiny, constant, so a held frame never goes dead (secondary action). */
const drift = (f: number) => ({ dx: Math.sin(f / 97) * 3, dy: Math.cos(f / 131) * 2 });

// No depth-of-field blur, on purpose: a rebuilt screen reads best sharp edge to edge.
export const Camera: React.FC<{
  keys: CamKey[];
  children: React.ReactNode;
  /** What shows past the screen's edge when the camera pulls wide or tilts. */
  bg?: string;
  drift?: boolean;
}> = ({ keys, children, bg = '#060606', drift: useDrift = true }) => {
  const f = useCurrentFrame();
  const { width: W, height: H } = useVideoConfig();
  const p = cameraAt(f, keys, W, H);
  const d = useDrift ? drift(f) : { dx: 0, dy: 0 };
  const transform = `translate(${W / 2}px, ${H / 2}px) rotateX(${p.tx}deg) rotateY(${p.ty}deg) scale(${p.s}) translate(${-p.cx + d.dx}px, ${-p.cy + d.dy}px)`;
  return (
    <AbsoluteFill style={{ background: bg, overflow: 'hidden' }}>
      <AbsoluteFill style={{ perspective: 2600 }}>
        <div style={{ position: 'absolute', left: 0, top: 0, width: SCREEN.w, height: SCREEN.h, transformOrigin: '0 0', transform }}>{children}</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
