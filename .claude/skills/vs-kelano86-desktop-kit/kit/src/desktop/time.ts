// Timing helpers for the desktop kit. Every component takes absolute frames ("at") so a scene reads
// as one timeline; nothing here depends on Sequence offsets.
import { cubicInOut, clamp, lerp, type Ease } from '../lib/ease';

export type Key<T> = { f: number; v: T; ease?: Ease };

/** Value of a keyed track at frame f. Each key's ease shapes the segment that arrives at it. */
export function track(f: number, keys: Key<number>[], fallbackEase: Ease = cubicInOut): number {
  if (!keys.length) return 0;
  if (f <= keys[0].f) return keys[0].v;
  for (let i = 1; i < keys.length; i++) {
    const a = keys[i - 1];
    const b = keys[i];
    if (f <= b.f) {
      const t = b.f === a.f ? 1 : clamp((f - a.f) / (b.f - a.f));
      return lerp(a.v, b.v, (b.ease ?? fallbackEase)(t));
    }
  }
  return keys[keys.length - 1].v;
}

/** 0..1 between frames a and b, eased. */
export const prog = (f: number, a: number, b: number, ease: Ease = (t) => t) => ease(clamp((f - a) / Math.max(1e-6, b - a)));

/** A well-damped spring step, 0 -> 1, settling by about `dur` frames, overshooting about 4%. */
export const settle = (f: number, at: number, dur = 18) => {
  const t = (f - at) / dur;
  if (t <= 0) return 0;
  if (t >= 1.6) return 1;
  const w = 7.2;
  const z = 0.72;
  const wd = w * Math.sqrt(1 - z * z);
  return 1 - Math.exp(-z * w * t) * (Math.cos(wd * t) + ((z * w) / wd) * Math.sin(wd * t));
};

/** Seeded random in [0, 1). Same seed, same sequence, so renders are stable. */
export function rng(seed: number) {
  let s = seed >>> 0 || 1;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export const hash = (s: string) => {
  let h = 2166136261;
  for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619);
  return h >>> 0;
};
