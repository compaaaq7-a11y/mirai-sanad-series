// Timing and easing helpers shared by every shot.
import {Easing, interpolate} from 'remotion';

export const FPS = 30;
export const F = (seconds: number) => Math.round(seconds * FPS);
/** clamp both ends of an interpolation */
export const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
export const CL = cl;
export const LIN = Easing.linear;
export const SMOOTH = Easing.bezier(0.22, 0.61, 0.24, 1);
export const EASE_IO = Easing.bezier(0.7, 0, 0.2, 1);
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
/** progress 0..1 of frame f between a and b with an easing */
export const pr = (f: number, a: number, b: number, easing: (t: number) => number = (t) => t) =>
  interpolate(f, [a, b], [0, 1], {...cl, easing});
