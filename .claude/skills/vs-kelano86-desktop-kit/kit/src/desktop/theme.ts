// The desktop kit's look: a dark-mode Mac, rebuilt in code. Everything is drawn on a virtual
// screen of SCREEN.w x SCREEN.h units; the Camera frames that screen into any output size, so text
// stays sharp however far it zooms (it's DOM, re-rasterised every frame).
import { loadFont } from '@remotion/fonts';
import { staticFile } from 'remotion';

export const SCREEN = { w: 1920, h: 1080 } as const;

// The apps' own type: inside a window the app's look rules. Apple's SF fonts can't be shipped, so
// Inter stands in for SF Pro and Cascadia Mono for SF Mono / Menlo. Both are OFL and vendored.
loadFont({ family: 'DeskSans', url: staticFile('desktop/fonts/Inter-400.woff2'), weight: '400' });
loadFont({ family: 'DeskSans', url: staticFile('desktop/fonts/Inter-500.woff2'), weight: '500' });
loadFont({ family: 'DeskSans', url: staticFile('desktop/fonts/Inter-600.woff2'), weight: '600' });
loadFont({ family: 'DeskSans', url: staticFile('desktop/fonts/Inter-700.woff2'), weight: '700' });
loadFont({ family: 'DeskMono', url: staticFile('desktop/fonts/CascadiaMono.ttf'), weight: '200 700' });

export const SANS = `'DeskSans', -apple-system, 'Segoe UI', sans-serif`;
export const MONO = `'DeskMono', 'Cascadia Mono', Menlo, monospace`;
/** Advance width of one DeskMono character, as a fraction of the font size (Cascadia Mono: 1200/2048). */
export const MONO_ADVANCE = 1200 / 2048;

export const asset = (p: string) => staticFile(`desktop/${p}`);

/** macOS dark mode. */
export const MAC = {
  windowBg: '#1E1E1E',
  titlebar: '#2A2A2A',
  titlebarInactive: '#242424',
  sidebar: '#262626',
  line: 'rgba(255,255,255,0.09)',
  edge: 'rgba(255,255,255,0.14)',
  text: '#ECECEC',
  textDim: '#A1A1A1',
  textFaint: '#6E6E6E',
  accent: '#0A84FF',
  red: '#FF5F57',
  yellow: '#FEBC2E',
  green: '#28C840',
  lightOff: '#4B4B4B',
  shadow: '0 38px 90px rgba(0,0,0,0.55), 0 12px 30px rgba(0,0,0,0.38), 0 0 0 0.5px rgba(0,0,0,0.9)',
} as const;

export type Rect = { x: number; y: number; w: number; h: number };
