// An original wallpaper: layered silk bands rising from the lower left, lit from the upper right, drawn
// in SVG so it's sharp at any zoom. Not Apple's wallpapers, which can't be
// shipped. Pick a palette per video to carry its main colour; 'ember' is the default.
import React, { useMemo } from 'react';
import { SCREEN } from './theme';

type Palette = {
  base: [string, string];
  bands: [string, string][]; // back to front, each a left -> right gradient
  glow: string;
  sheen: string;
};

export const WALLPAPERS: Record<string, Palette> = {
  ember: {
    base: ['#120C0A', '#2A1710'],
    bands: [
      ['#3B1A10', '#6E2E16'],
      ['#7A3418', '#B4552A'],
      ['#C0602C', '#E58A4E'],
      ['#E9935A', '#F6C08E'],
      ['#F3C9A0', '#FBEBD7'],
    ],
    glow: 'rgba(255,196,140,0.38)',
    sheen: 'rgba(255,240,220,0.55)',
  },
  midnight: {
    base: ['#04060F', '#0B1033'],
    bands: [
      ['#0B1540', '#13246B'],
      ['#163291', '#2149C9'],
      ['#2D5BFF', '#4C86FF'],
      ['#3FA7FF', '#7FD3FF'],
      ['#BDE7FF', '#EEF8FF'],
    ],
    glow: 'rgba(140,200,255,0.34)',
    sheen: 'rgba(230,245,255,0.55)',
  },
  signal: {
    base: ['#060A05', '#0F1A0B'],
    bands: [
      ['#132510', '#1F3C17'],
      ['#2C5220', '#46782A'],
      ['#6E9E2C', '#9BC935'],
      ['#B7DE3C', '#D6F06A'],
      ['#EAF6C4', '#F8FCE8'],
    ],
    glow: 'rgba(214,240,120,0.30)',
    sheen: 'rgba(245,252,225,0.5)',
  },
  dune: {
    base: ['#1A1210', '#3A2620'],
    bands: [
      ['#5A3426', '#7E4A34'],
      ['#A2623E', '#C9845A'],
      ['#E3A576', '#F2C397'],
      ['#FFC7B0', '#FFD9C4'],
      ['#FFE9D6', '#FFF7EE'],
    ],
    glow: 'rgba(255,215,180,0.36)',
    sheen: 'rgba(255,248,238,0.55)',
  },
  graphite: {
    base: ['#0A0A0B', '#18181A'],
    bands: [
      ['#1C1C1F', '#26262A'],
      ['#2C2C30', '#3A3A3F'],
      ['#47474D', '#5C5C63'],
      ['#7A7A82', '#9A9AA2'],
      ['#C8C8CE', '#E6E6EA'],
    ],
    glow: 'rgba(220,220,230,0.22)',
    sheen: 'rgba(255,255,255,0.45)',
  },
};

export type WallpaperName = keyof typeof WALLPAPERS;

const bandEdge = (i: number, n: number, x: number) => {
  const { w, h } = SCREEN;
  const u = x / w;
  // each band starts lower on the left and rises to the right; front bands sit lower
  const start = h * (0.34 + (i / (n - 1)) * 0.5);
  const rise = h * (0.42 + 0.06 * Math.sin(i * 1.7));
  return (
    start -
    rise * u +
    h * 0.07 * Math.sin(u * Math.PI * (1.15 + i * 0.13) + i * 0.9) +
    h * 0.025 * Math.sin(u * Math.PI * (3.1 + i * 0.4) + i * 2.3)
  );
};

export const Wallpaper: React.FC<{ name?: WallpaperName | string; style?: React.CSSProperties }> = ({ name = 'ember', style }) => {
  const p = WALLPAPERS[name] ?? WALLPAPERS.ember;
  const { w, h } = SCREEN;
  const paths = useMemo(() => {
    const n = p.bands.length;
    return p.bands.map((_, i) => {
      const pts: string[] = [];
      for (let x = -40; x <= w + 40; x += 24) pts.push(`${x.toFixed(1)},${bandEdge(i, n, x).toFixed(1)}`);
      const top = pts.join(' L');
      return { fill: `M${top} L${w + 40},${h + 40} L-40,${h + 40} Z`, edge: `M${top}` };
    });
  }, [p, w, h]);
  return (
    <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`} style={{ position: 'absolute', left: 0, top: 0, ...style }}>
      <defs>
        <linearGradient id="wp-base" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor={p.base[0]} />
          <stop offset="1" stopColor={p.base[1]} />
        </linearGradient>
        {p.bands.map(([a, b], i) => (
          <linearGradient key={i} id={`wp-b${i}`} x1="0" y1="1" x2="1" y2="0">
            <stop offset="0" stopColor={a} />
            <stop offset="1" stopColor={b} />
          </linearGradient>
        ))}
        <radialGradient id="wp-glow" cx="0.82" cy="0.08" r="0.75">
          <stop offset="0" stopColor={p.glow} />
          <stop offset="1" stopColor="rgba(0,0,0,0)" />
        </radialGradient>
        <linearGradient id="wp-shade" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="rgba(0,0,0,0)" />
          <stop offset="1" stopColor="rgba(0,0,0,0.28)" />
        </linearGradient>
        <filter id="wp-soft" x="-5%" y="-5%" width="110%" height="110%">
          <feGaussianBlur stdDeviation="10" />
        </filter>
        <filter id="wp-sheen" x="-5%" y="-20%" width="110%" height="140%">
          <feGaussianBlur stdDeviation="3.5" />
        </filter>
        <filter id="wp-grain">
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="7" />
          <feColorMatrix values="0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 0.05 0" />
        </filter>
      </defs>
      <rect width={w} height={h} fill="url(#wp-base)" />
      {paths.map((d, i) => (
        <g key={i}>
          {/* a soft shadow under each band gives the layers depth */}
          <path d={d.fill} fill="rgba(0,0,0,0.35)" filter="url(#wp-soft)" transform="translate(0,-14)" />
          <path d={d.fill} fill={`url(#wp-b${i})`} />
          <path d={d.edge} fill="none" stroke={p.sheen} strokeWidth={2.2} strokeOpacity={0.28 + i * 0.08} filter="url(#wp-sheen)" />
        </g>
      ))}
      <rect width={w} height={h} fill="url(#wp-glow)" style={{ mixBlendMode: 'screen' }} />
      <rect width={w} height={h} fill="url(#wp-shade)" />
      <rect width={w} height={h} filter="url(#wp-grain)" opacity={0.9} />
    </svg>
  );
};
