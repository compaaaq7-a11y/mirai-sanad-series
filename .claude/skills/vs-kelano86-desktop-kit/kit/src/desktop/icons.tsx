// App icons for the Dock and windows. The kit ships no logos: every app has a plain drawn stand-in,
// and your own icons take over when you drop them in public/desktop/icons/ (see the README there):
//   <id>.png       the app's whole icon as macOS draws it, shape and margin included
//   <id>-logo.png  a bare logo (or .svg), set on a light tile like a Mac icon
//   apple.svg      the mark at the left of the menu bar
// Terminal and Trash are drawn. Every icon fills its box as a macOS squircle.
import React from 'react';
import { getStaticFiles } from '@remotion/studio';
import { Img } from 'remotion';
import { asset } from './theme';

let FILES: Set<string> | null = null;
/** The files in public/, read once. */
const publicFiles = () => {
  if (!FILES) FILES = new Set(getStaticFiles().map((x) => x.name.replace(/\\/g, '/')));
  return FILES;
};

/** Your own icon file for `name` in public/desktop/icons/, if there is one. */
export function iconFile(name: string): string | null {
  for (const ext of ['png', 'svg', 'webp', 'jpg']) {
    if (publicFiles().has(`desktop/icons/${name}.${ext}`)) return asset(`icons/${name}.${ext}`);
  }
  return null;
}

/** A whole macOS icon has a margin round its shape (824 of 1024): this scale makes the shape fill the box. */
const MAC_ICON_SCALE = 1024 / 824;

/** A superellipse (n = 5), the macOS icon shape, as an SVG path in a size x size box. */
export const squircle = (size: number, inset = 0) => {
  const r = size / 2 - inset;
  const c = size / 2;
  const n = 5;
  const pts: string[] = [];
  for (let i = 0; i < 96; i++) {
    const t = (i / 96) * Math.PI * 2;
    const ct = Math.cos(t);
    const st = Math.sin(t);
    const x = c + r * Math.sign(ct) * Math.pow(Math.abs(ct), 2 / n);
    const y = c + r * Math.sign(st) * Math.pow(Math.abs(st), 2 / n);
    pts.push(`${x.toFixed(2)},${y.toFixed(2)}`);
  }
  return `M${pts.join(' L')} Z`;
};

const Tile: React.FC<{ size: number; bg: string; children?: React.ReactNode; edge?: string }> = ({ size, bg, children, edge = 'rgba(0,0,0,0.12)' }) => (
  <div style={{ position: 'relative', width: size, height: size }}>
    <div style={{ position: 'absolute', inset: 0, clipPath: `path('${squircle(size)}')`, background: bg }} />
    <svg width={size} height={size} style={{ position: 'absolute', inset: 0 }}>
      <path d={squircle(size, 0.5)} fill="none" stroke={edge} strokeWidth={1} />
    </svg>
    <div style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>{children}</div>
  </div>
);

const ImgTile: React.FC<{ size: number; bg: string; src: string; scale: number; dy?: number }> = ({ size, bg, src, scale, dy = 0 }) => (
  <Tile size={size} bg={bg}>
    <Img src={src} style={{ width: size * scale, height: size * scale, objectFit: 'contain', transform: `translateY(${dy * size}px)` }} />
  </Tile>
);

const Terminal: React.FC<{ size: number }> = ({ size }) => (
  <svg width={size} height={size} viewBox="0 0 100 100">
    <defs>
      <linearGradient id="tm-b" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor="#F1F1F1" />
        <stop offset="1" stopColor="#BDBDBD" />
      </linearGradient>
      <linearGradient id="tm-s" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor="#2E2E2E" />
        <stop offset="1" stopColor="#0E0E0E" />
      </linearGradient>
    </defs>
    <path d={squircle(100)} fill="url(#tm-b)" />
    <rect x="9" y="11" width="82" height="76" rx="9" fill="url(#tm-s)" />
    <text x="19" y="44" fill="#EDEDED" fontFamily="DeskMono, Menlo, monospace" fontSize="25" fontWeight="600">&gt;_</text>
    <path d={squircle(100, 0.4)} fill="none" stroke="rgba(0,0,0,0.18)" strokeWidth="0.8" />
  </svg>
);

const Trash: React.FC<{ size: number }> = ({ size }) => (
  <svg width={size} height={size} viewBox="0 0 100 100">
    <defs>
      <linearGradient id="tr-b" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0" stopColor="#C9CDD3" stopOpacity="0.85" />
        <stop offset="0.5" stopColor="#F3F5F8" stopOpacity="0.9" />
        <stop offset="1" stopColor="#B9BEC6" stopOpacity="0.85" />
      </linearGradient>
    </defs>
    <path d="M17,17 H83 L77,92 C76.6,95 74.5,97 71.5,97 H28.5 C25.5,97 23.4,95 23,92 Z" fill="url(#tr-b)" stroke="rgba(0,0,0,0.18)" strokeWidth="0.8" />
    {[30, 40, 50, 60, 70].map((x) => (
      <path key={x} d={`M${x},24 L${x + (x - 50) * -0.06},90`} stroke="rgba(60,66,76,0.35)" strokeWidth="2.4" strokeLinecap="round" />
    ))}
    <rect x="13" y="10" width="74" height="9" rx="4.5" fill="#E7EAEE" stroke="rgba(0,0,0,0.2)" strokeWidth="0.8" />
  </svg>
);

// ---- stand-ins: plain drawings in each app's colours, never its logo ----------------------
/** The bare marks, in a 100 x 100 box, for window headers and for the stand-in tiles. */
const MARKS: Record<string, React.FC> = {
  finder: () => (
    <path d="M20 33 A5 5 0 0 1 25 28 H41 L47.5 34.5 H75 A5 5 0 0 1 80 39.5 V69 A5 5 0 0 1 75 74 H25 A5 5 0 0 1 20 69 Z" fill="#FFFFFF" fillOpacity={0.95} />
  ),
  chrome: () => (
    <g fill="none" stroke="#3F6FC4" strokeWidth={5} strokeLinecap="round">
      <circle cx="50" cy="50" r="27" />
      <ellipse cx="50" cy="50" rx="11.5" ry="27" />
      <path d="M23 50 H77 M27.5 36.5 H72.5 M27.5 63.5 H72.5" />
    </g>
  ),
  notion: () => (
    <g fill="none" stroke="#1F1F1F" strokeWidth={4.5} strokeLinejoin="round" strokeLinecap="round">
      <path d="M31 22 H59 L71 34 V78 H31 Z" fill="#FFFFFF" />
      <path d="M59 22 V34 H71 M40 48 H62 M40 58 H62 M40 68 H54" />
    </g>
  ),
  blender: () => (
    <g fill="none" stroke="#F0892A" strokeWidth={4.5} strokeLinejoin="round">
      <path d="M50 22 L74 35.5 V64.5 L50 78 L26 64.5 V35.5 Z" />
      <path d="M26 35.5 L50 49 L74 35.5 M50 49 V78" />
    </g>
  ),
  resolve: () => (
    <g>
      <rect x="20" y="30" width="38" height="10" rx="5" fill="#53B6EA" />
      <rect x="38" y="45" width="42" height="10" rx="5" fill="#EAB653" />
      <rect x="24" y="60" width="32" height="10" rx="5" fill="#A27AEA" />
      <path d="M50 22 V78" stroke="#FF5F57" strokeWidth={3.5} strokeLinecap="round" />
    </g>
  ),
  claude: () => (
    <g stroke="#D97757" strokeWidth={6.5} strokeLinecap="round">
      {Array.from({ length: 12 }, (_, i) => {
        const a = (i / 12) * Math.PI * 2;
        return <path key={i} d={`M${50 + Math.cos(a) * 9} ${50 + Math.sin(a) * 9} L${50 + Math.cos(a) * 30} ${50 + Math.sin(a) * 30}`} />;
      })}
    </g>
  ),
};

const TILE_BG: Record<string, string> = {
  finder: 'linear-gradient(180deg,#6CC4FF,#1C7FE6)',
  chrome: 'linear-gradient(180deg,#FFFFFF,#ECECEC)',
  notion: 'linear-gradient(180deg,#FFFFFF,#EFEFEF)',
  blender: 'linear-gradient(180deg,#3E3E42,#232326)',
  resolve: 'linear-gradient(180deg,#2E2E33,#151518)',
  claude: 'linear-gradient(180deg,#F7F5EE,#EAE6DA)',
};
/** How much of the tile a bare logo fills. */
const LOGO_SCALE: Record<string, number> = { chrome: 0.72, notion: 0.6, blender: 0.74, resolve: 0.7, claude: 0.6, finder: 0.7 };

/**
 * An app's bare mark (no tile), for its own window header or a spinner: your logo or icon if you
 * added one, else the stand-in.
 */
export const AppMark: React.FC<{ id: string; size: number; style?: React.CSSProperties }> = ({ id, size, style }) => {
  const src = iconFile(`${id}-logo`) ?? iconFile(id);
  if (src) return <Img src={src} style={{ width: size, height: size, objectFit: 'contain', display: 'block', ...style }} />;
  const M = MARKS[id];
  return (
    <svg width={size} height={size} viewBox="0 0 100 100" style={{ display: 'block', ...style }}>
      {M ? <M /> : <circle cx="50" cy="50" r="28" fill="#888" />}
    </svg>
  );
};

/** An app's Dock icon: your whole icon, your logo on a tile, or the stand-in on a tile. */
const AppTile: React.FC<{ id: string; size: number }> = ({ id, size }) => {
  const whole = iconFile(id);
  if (whole) {
    const k = MAC_ICON_SCALE;
    return <Img src={whole} style={{ width: size * k, height: size * k, margin: (-size * (k - 1)) / 2, display: 'block' }} />;
  }
  const bg = TILE_BG[id] ?? '#555';
  const logo = iconFile(`${id}-logo`);
  if (logo) return <ImgTile size={size} bg={bg} src={logo} scale={LOGO_SCALE[id] ?? 0.62} />;
  return (
    <Tile size={size} bg={bg}>
      <AppMark id={id} size={size * 0.86} />
    </Tile>
  );
};

export type AppDef = { name: string; menuName?: string; Icon: React.FC<{ size: number }> };

/** The apps the kit knows. Add more here (name, icon) and they work in the Dock and in windows. */
export const APPS: Record<string, AppDef> = {
  finder: { name: 'Finder', Icon: ({ size }) => <AppTile id="finder" size={size} /> },
  chrome: { name: 'Google Chrome', menuName: 'Chrome', Icon: ({ size }) => <AppTile id="chrome" size={size} /> },
  notion: { name: 'Notion', Icon: ({ size }) => <AppTile id="notion" size={size} /> },
  blender: { name: 'Blender', Icon: ({ size }) => <AppTile id="blender" size={size} /> },
  resolve: { name: 'DaVinci Resolve', Icon: ({ size }) => <AppTile id="resolve" size={size} /> },
  claude: { name: 'Claude', Icon: ({ size }) => <AppTile id="claude" size={size} /> },
  terminal: { name: 'Terminal', Icon: ({ size }) => (iconFile('terminal') ? <AppTile id="terminal" size={size} /> : <Terminal size={size} />) },
  trash: { name: 'Trash', Icon: Trash },
};

export const AppIcon: React.FC<{ id: string; size: number }> = ({ id, size }) => {
  const app = APPS[id];
  if (!app) return <Tile size={size} bg="#555" />;
  return <app.Icon size={size} />;
};

// Small glyphs for toolbars and sidebars, drawn on a 16 x 16 grid in currentColor.
export const Glyph: React.FC<{ name: string; size?: number; color?: string; style?: React.CSSProperties }> = ({ name, size = 16, color = 'currentColor', style }) => {
  const s = { fill: 'none', stroke: color, strokeWidth: 1.4, strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const };
  const paths: Record<string, React.ReactNode> = {
    back: <path d="M10 3 L5 8 L10 13" {...s} />,
    forward: <path d="M6 3 L11 8 L6 13" {...s} />,
    reload: <path d="M12.5 6 A5 5 0 1 0 13 9 M12.8 2.8 V6.2 H9.4" {...s} />,
    plus: <path d="M8 3 V13 M3 8 H13" {...s} />,
    close: <path d="M4.5 4.5 L11.5 11.5 M11.5 4.5 L4.5 11.5" {...s} />,
    search: <><circle cx="7" cy="7" r="4.3" {...s} /><path d="M10.2 10.2 L13.5 13.5" {...s} /></>,
    lock: <><rect x="4" y="7" width="8" height="6.5" rx="1.4" {...s} /><path d="M5.8 7 V5.4 A2.2 2.2 0 0 1 10.2 5.4 V7" {...s} /></>,
    tune: <><path d="M3 5 H13 M3 11 H13" {...s} /><circle cx="6" cy="5" r="1.7" fill={color} stroke="none" /><circle cx="10" cy="11" r="1.7" fill={color} stroke="none" /></>,
    star: <path d="M8 2.5 L9.7 6 L13.5 6.4 L10.6 9 L11.5 12.8 L8 10.8 L4.5 12.8 L5.4 9 L2.5 6.4 L6.3 6 Z" {...s} />,
    puzzle: <path d="M4 5 H6.5 A1.5 1.5 0 1 1 9.5 5 H12 V7.5 A1.5 1.5 0 1 1 12 10.5 V13 H4 Z" {...s} />,
    dots: <><circle cx="8" cy="3.5" r="1.1" fill={color} /><circle cx="8" cy="8" r="1.1" fill={color} /><circle cx="8" cy="12.5" r="1.1" fill={color} /></>,
    chevronDown: <path d="M4.5 6.5 L8 10 L11.5 6.5" {...s} />,
    chevronRight: <path d="M6.5 4.5 L10 8 L6.5 11.5" {...s} />,
    sidebar: <><rect x="2.5" y="3" width="11" height="10" rx="2" {...s} /><path d="M6.5 3 V13" {...s} /></>,
    grid: <><rect x="3" y="3" width="4" height="4" rx="0.8" {...s} /><rect x="9" y="3" width="4" height="4" rx="0.8" {...s} /><rect x="3" y="9" width="4" height="4" rx="0.8" {...s} /><rect x="9" y="9" width="4" height="4" rx="0.8" {...s} /></>,
    list: <path d="M3 4.5 H13 M3 8 H13 M3 11.5 H13" {...s} />,
    share: <><path d="M8 2.5 V10 M5 5.5 L8 2.5 L11 5.5" {...s} /><path d="M4.5 8 V13 H11.5 V8" {...s} /></>,
    tag: <><path d="M2.8 8.5 V3 H8.3 L13.2 7.9 L7.9 13.2 Z" {...s} /><circle cx="5.6" cy="5.8" r="0.9" fill={color} stroke="none" /></>,
    folder: <path d="M2.5 4.5 A1 1 0 0 1 3.5 3.5 H6.3 L7.6 5 H12.5 A1 1 0 0 1 13.5 6 V12 A1 1 0 0 1 12.5 13 H3.5 A1 1 0 0 1 2.5 12 Z" {...s} />,
    clock: <><circle cx="8" cy="8" r="5.5" {...s} /><path d="M8 5 V8 L10 9.5" {...s} /></>,
    apps: <path d="M8 2.8 L3.2 13.2 M8 2.8 L12.8 13.2 M5 9.5 H11" {...s} />,
    desktop: <><rect x="2.5" y="3" width="11" height="7.5" rx="1.2" {...s} /><path d="M6 13 H10 M8 10.5 V13" {...s} /></>,
    doc: <><path d="M4 2.5 H9.5 L12 5 V13.5 H4 Z" {...s} /><path d="M9.5 2.5 V5 H12" {...s} /></>,
    download: <><circle cx="8" cy="8" r="5.5" {...s} /><path d="M8 5 V11 M5.5 8.6 L8 11 L10.5 8.6" {...s} /></>,
    cloud: <path d="M5 12.5 H11.5 A2.8 2.8 0 0 0 11.8 6.9 A3.8 3.8 0 0 0 4.5 7.6 A2.5 2.5 0 0 0 5 12.5 Z" {...s} />,
    disk: <><rect x="2.5" y="5" width="11" height="6" rx="1.5" {...s} /><circle cx="11" cy="8" r="0.8" fill={color} stroke="none" /></>,
    airdrop: <><circle cx="8" cy="8" r="1.4" {...s} /><path d="M5 11 A4.2 4.2 0 1 1 11 11 M3.2 12.8 A6.8 6.8 0 1 1 12.8 12.8" {...s} /></>,
    home: <path d="M2.8 7.5 L8 3 L13.2 7.5 M4.5 6.3 V13 H11.5 V6.3" {...s} />,
    inbox: <><path d="M2.8 9 L4.5 3.5 H11.5 L13.2 9 V12.5 H2.8 Z" {...s} /><path d="M2.8 9 H6 L6.8 10.5 H9.2 L10 9 H13.2" {...s} /></>,
    page: <><path d="M4 2.5 H9.5 L12 5 V13.5 H4 Z" {...s} /><path d="M6 7.5 H10 M6 10 H10" {...s} /></>,
    film: <><rect x="2.5" y="3" width="11" height="10" rx="1.4" {...s} /><path d="M5 3 V13 M11 3 V13 M2.5 6.5 H5 M2.5 9.5 H5 M11 6.5 H13.5 M11 9.5 H13.5" {...s} /></>,
    check: <path d="M3.5 8.5 L6.5 11.5 L12.5 4.5" {...s} />,
    arrowUp: <path d="M8 13 V3.5 M4 7.5 L8 3.5 L12 7.5" {...s} />,
    mic: <><rect x="6" y="2.5" width="4" height="7" rx="2" {...s} /><path d="M4 8 A4 4 0 0 0 12 8 M8 12 V13.8" {...s} /></>,
    pencil: <path d="M10.8 2.8 L13.2 5.2 L5.8 12.6 L3 13 L3.4 10.2 Z" {...s} />,
    chat: <path d="M3 4 H13 V10.5 H7 L4.5 13 V10.5 H3 Z" {...s} />,
    project: <><rect x="2.5" y="4.5" width="11" height="8.5" rx="1.2" {...s} /><path d="M5.5 4.5 V3 H10.5 V4.5" {...s} /></>,
    code: <path d="M5.5 4.5 L2.5 8 L5.5 11.5 M10.5 4.5 L13.5 8 L10.5 11.5" {...s} />,
    play: <path d="M5 3.5 L12 8 L5 12.5 Z" fill={color} stroke="none" />,
    wifi: <><path d="M2 6.2 A8.5 8.5 0 0 1 14 6.2" {...s} /><path d="M4.3 8.6 A5.3 5.3 0 0 1 11.7 8.6" {...s} /><circle cx="8" cy="11.6" r="1.3" fill={color} stroke="none" /></>,
    toggles: <><rect x="2.5" y="3.5" width="11" height="3.6" rx="1.8" {...s} /><rect x="2.5" y="9" width="11" height="3.6" rx="1.8" {...s} /><circle cx="11.6" cy="5.3" r="1.2" fill={color} stroke="none" /><circle cx="4.4" cy="10.8" r="1.2" fill={color} stroke="none" /></>,
  };
  return (
    <svg width={size} height={size} viewBox="0 0 16 16" style={{ display: 'block', flex: 'none', color, ...style }}>
      {paths[name] ?? null}
    </svg>
  );
};

/** The menu bar's system mark: your apple.svg (or .png) if you added one, else a plain dot. */
export const AppleLogo: React.FC<{ size?: number; color?: string }> = ({ size = 16, color = '#fff' }) => {
  const src = iconFile('apple');
  if (src) return <Img src={src} style={{ width: size, height: size * 1.18, objectFit: 'contain', display: 'block' }} />;
  return (
    <svg width={size} height={size * 1.18} viewBox="0 0 20 23.6" style={{ display: 'block' }}>
      <circle cx="10" cy="12.6" r="6.2" fill={color} />
    </svg>
  );
};
