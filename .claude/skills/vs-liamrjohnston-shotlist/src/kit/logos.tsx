// Shared helpers for the logo shots: out-easing progress and a smoked-glass face.
import React from 'react';
import {Easing, interpolate} from 'remotion';
import {CL} from './easing';
import {W} from './text';

export const EOUT = Easing.bezier(0.16, 1, 0.3, 1);
export const EIO = Easing.bezier(0.45, 0, 0.2, 1);
/** progress 0..1 of frame f between a and b, ease-out by default */
export const prOut = (f: number, a: number, b: number, e: (t: number) => number = EOUT) => interpolate(f, [a, b], [0, 1], {...CL, easing: e});

/** smoked glass face: dark tint, thin white edge, top highlight, soft shadow; `on` 0..1 brightens it */
export const glassFace = (on = 0, shadow = true): React.CSSProperties => ({
  boxSizing: 'border-box',
  background: `linear-gradient(155deg, ${W(0.11 + on * 0.06)} 0%, ${W(0.035 + on * 0.03)} 55%, ${W(0.065 + on * 0.03)} 100%), rgba(15,16,18,0.84)`,
  border: `1.5px solid ${W(0.19 + on * 0.36)}`,
  boxShadow: `inset 0 1.5px 0 ${W(0.26 + on * 0.24)}, inset 0 -1px 0 ${W(0.04)}` + (shadow ? ', 0 10px 20px rgba(0,0,0,.25), 0 34px 70px rgba(0,0,0,.4)' : ''),
});
