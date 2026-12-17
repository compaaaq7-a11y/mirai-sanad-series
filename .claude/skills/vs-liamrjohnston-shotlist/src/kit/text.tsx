// Text styles and glass surfaces used across the shots.
import React from 'react';
import {interpolate, spring, Easing} from 'remotion';
import {cl, FPS} from './easing';
import {TITLE_FAMILY, UI_FAMILY} from './fonts';

export const SH = '0 2px 14px rgba(0,0,0,.55), 0 0 2px rgba(0,0,0,.6)';
export const TITLE: React.CSSProperties = {fontFamily: TITLE_FAMILY, fontWeight: 600, textTransform: 'uppercase', lineHeight: 1.04, letterSpacing: 0};
/** interface text style: size in px, weight 400 to 700 */
export const sans = (size: number, weight = 400, color = '#fff'): React.CSSProperties =>
  ({fontFamily: UI_FAMILY, fontSize: size, fontWeight: weight, color});

/** pop in: scale 1.25 to 1, blur 14 to 0 */
export const popStyle = (f: number, at: number, fps = FPS): React.CSSProperties => {
  const p = spring({frame: f - at, fps, config: {damping: 14, stiffness: 190, mass: 0.8}});
  const blur = interpolate(f - at, [0, 6], [14, 0], cl);
  return {opacity: interpolate(f - at, [0, 3], [0, 1], cl), transform: `scale(${1.25 - 0.25 * p})`, filter: blur > 0.1 ? `blur(${blur.toFixed(2)}px)` : undefined};
};
export const outOf = (f: number, at: number) => ({o: interpolate(f, [at, at + 6], [1, 0], cl), b: interpolate(f, [at, at + 6], [0, 14], cl)});
export const hlP = (f: number, at: number) => interpolate(f, [at, at + 6], [0, 1], {...cl, easing: Easing.out(Easing.cubic)});

/** white highlight block with near-black text, wipes in from the left (p = 0..1) */
export const HL: React.FC<{children: React.ReactNode; p: number}> = ({children, p}) => (
  <span style={{position: 'relative', display: 'inline-block', padding: '0 .16em', textShadow: 'none'}}>
    <span style={{position: 'absolute', inset: 0, background: '#fff', borderRadius: 6, transformOrigin: '0 50%', transform: `scaleX(${p})`}} />
    <span style={{position: 'relative', color: p > 0.5 ? '#111214' : '#fff', textShadow: p > 0.5 ? 'none' : SH}}>{children}</span>
  </span>
);

/** frosted glass surface */
export const GLASS: React.CSSProperties = {background: 'rgba(255,255,255,0.06)', backdropFilter: 'blur(26px)', WebkitBackdropFilter: 'blur(26px)',
  border: '1.5px solid rgba(255,255,255,0.22)', boxShadow: 'inset 0 1px 0 rgba(255,255,255,0.22), 0 24px 60px rgba(0,0,0,0.45)'};
/** white at alpha a */
export const W = (a: number) => `rgba(255,255,255,${a})`;
/** fade to transparent under the presenter panel for graphics placed above it */
export const bigSeamMask = 'linear-gradient(to bottom, black 0px, black 968px, transparent 992px)';
