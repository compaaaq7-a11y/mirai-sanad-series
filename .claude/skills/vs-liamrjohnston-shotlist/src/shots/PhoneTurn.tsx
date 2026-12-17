// A phone rises from low and deep while it turns to face the camera, then the camera pushes in and the page on its screen scrolls.
import React from 'react';
import {Easing, Img, interpolate, useCurrentFrame} from 'remotion';
import {Stage, LayoutKey} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {resolveSrc} from '../kit/assets';
import {UI_FAMILY} from '../kit/fonts';
import {CL, LIN} from '../kit/easing';
import type {ShotEntry} from '../kit/shot';
import {CKey, DEMO_PAGE, Obj, SITE_BG, TOP_W, World, camSpline, pr} from '../kit/page';

export type PhoneTurnProps = {
  /** full page capture, 1290 wide (path under the public folder or URL) */
  page: string;
  /** clock text in the status bar */
  time: string;
  background?: BackgroundLook;
  /** optional presenter video drawn in the framed panel under the graphic */
  presenter?: string;
};

// phone geometry (world px): large-phone proportions
const BW = 482, BH = 1012, BR = 76, RIM = 3.5, BEZ = 12, DEPTH = 50, SLABS = 26;
const SW = BW - 2 * (RIM + BEZ), SHH = BH - 2 * (RIM + BEZ), SR = BR - RIM - BEZ + 2;
const U = SW / TOP_W;          // screen px per capture px
const PAGE_TOP = 52;           // the page sits under the status bar
const FULL_H = 4200;           // rows of the full page capture

const T0 = 6, T1 = 32;          // the turn: 26 frames, gentle, settles without passing square
const SC0 = 97;                // the page scroll starts here

const K: CKey[] = [
  {f: 0, cx: 10, cy: 40, d: -60, ry: -3, rx: 2},
  {f: 34, cx: 0, cy: 0, d: 20, ry: 0, rx: 1},
  {f: 96, cx: 0, cy: -30, d: 85, ry: 2, rx: 0.5},        // slow push while it holds
  {f: 140, cx: -4, cy: -60, d: 190, ry: 3, rx: 0},       // and on into the page as it scrolls
];

const Status: React.FC<{time: string}> = ({time}) => (
  <div style={{position: 'absolute', left: 0, top: 0, width: SW, height: PAGE_TOP, background: SITE_BG, fontFamily: UI_FAMILY, color: '#111'}}>
    <div style={{position: 'absolute', left: 44, top: 15, fontSize: 18.5, fontWeight: 600, letterSpacing: '-0.01em'}}>{time}</div>
    {/* signal, wi-fi, battery */}
    <svg width={86} height={16} viewBox="0 0 86 16" style={{position: 'absolute', right: 30, top: 19}}>
      {[0, 1, 2, 3].map((i) => <rect key={i} x={i * 5.4} y={11 - i * 3} width={3.6} height={4 + i * 3} rx={1} fill="#111" />)}
      <path d="M33 5.2 a11 11 0 0 1 15 0 l-1.6 1.7 a8.6 8.6 0 0 0 -11.8 0 Z M35.6 8 a7 7 0 0 1 9.8 0 l-1.7 1.7 a4.6 4.6 0 0 0 -6.4 0 Z M38.3 10.8 a3.2 3.2 0 0 1 4.4 0 l-2.2 2.3 Z" fill="#111" />
      <rect x={55} y={2.5} width={25} height={12} rx={3.6} fill="none" stroke="#111" strokeOpacity={0.4} strokeWidth={1.1} />
      <rect x={57} y={4.5} width={19} height={8} rx={2} fill="#111" />
      <rect x={81.2} y={6.5} width={1.6} height={4} rx={0.8} fill="#111" fillOpacity={0.45} />
    </svg>
  </div>
);

const Phone: React.FC<{f: number; turn: number; sweep: number; page: string; time: string}> = ({f, turn, sweep, page, time}) => {
  const scroll = interpolate(f, [SC0, SC0 + 70], [0, 820], {...CL, easing: Easing.bezier(0.42, 0, 0.58, 1)});
  // off-axis the screen reads dimmer
  const dim = 0.55 * Math.pow(1 - turn, 0.8);
  // one soft diagonal reflection crosses the glass during the turn
  const sh = interpolate(sweep, [0, 1], [-0.7, 1.6], CL);
  return (
    <div style={{position: 'relative', width: BW, height: BH, transformStyle: 'preserve-3d'}}>
      {/* the titanium edge: thin slices give it real thickness when it is edge-on */}
      {Array.from({length: SLABS}, (_, i) => { const t = i / (SLABS - 1); const k = Math.sin(t * Math.PI);
        const g = Math.round(30 + 52 * k);
        return <div key={i} style={{position: 'absolute', inset: 0, borderRadius: BR, background: `rgb(${g},${g + 1},${g + 4})`,
          transform: `translateZ(${-1 - t * DEPTH}px)`, boxShadow: i === SLABS - 1 ? '0 50px 90px rgba(0,0,0,.55)' : undefined}} />; })}
      {/* front: rim, black glass bezel, screen */}
      <div style={{position: 'absolute', inset: 0, borderRadius: BR, background: 'linear-gradient(160deg, #6b6e73 0%, #3a3c40 40%, #2a2b2e 70%, #55575c 100%)'}}>
        <div style={{position: 'absolute', inset: RIM, borderRadius: BR - RIM, background: '#030303'}}>
          <div style={{position: 'absolute', left: BEZ, top: BEZ, width: SW, height: SHH, borderRadius: SR, overflow: 'hidden', background: SITE_BG}}>
            <div style={{position: 'absolute', left: 0, top: PAGE_TOP - scroll * U, width: SW}}>
              <Img src={resolveSrc(page)} style={{position: 'absolute', left: 0, top: 0, width: SW, height: FULL_H * U, maxWidth: 'none'}} />
            </div>
            <Status time={time} />
            {/* dynamic island */}
            <div style={{position: 'absolute', left: (SW - 132) / 2, top: 12, width: 132, height: 38, borderRadius: 19, background: '#000'}} />
            {/* home indicator */}
            <div style={{position: 'absolute', left: (SW - 146) / 2, bottom: 9, width: 146, height: 5.5, borderRadius: 3, background: '#111', opacity: 0.88}} />
            <div style={{position: 'absolute', inset: 0, background: '#000', opacity: dim}} />
          </div>
          {/* the reflection lies on the whole glass, bezel included */}
          <div style={{position: 'absolute', inset: 0, borderRadius: BR - RIM, overflow: 'hidden', pointerEvents: 'none'}}>
            <div style={{position: 'absolute', top: -BH * 0.25, height: BH * 1.5, width: BW * 0.7, left: sh * BW - BW * 0.35, transform: 'rotate(18deg)',
              background: 'linear-gradient(90deg, rgba(255,255,255,0) 0%, rgba(255,255,255,0.08) 32%, rgba(255,255,255,0.42) 50%, rgba(255,255,255,0.08) 68%, rgba(255,255,255,0) 100%)'}} />
          </div>
        </div>
      </div>
    </div>
  );
};

const Scene: React.FC<{page: string; time: string}> = ({page, time}) => {
  const f = useCurrentFrame();
  const e = Easing.bezier(0.38, 0, 0.22, 1);
  const turn0 = pr(f, T0, T1, e);
  const ry = 69 - 1 * Math.min(1, f / T0) - 64 * turn0;         // 69 -> 68 (a sliver of screen) -> 4, never past square
  const turn = Math.max(0, Math.min(1, 1 - Math.abs(ry) / 87));
  const rise = pr(f, T0 - 2, T1 + 2, e);
  const y = 260 - 260 * rise;
  const z = -240 + 240 * rise;
  const x = 30 - 30 * rise;
  const rx = 8 - 5 * rise;
  const c = camSpline(K, f);
  return (
    <World c={c}>
      <Obj x={x} y={y} z={z} ry={ry} rx={rx}><Phone f={f} turn={turn} sweep={pr(f, T0 + 2, T1 + 2, LIN)} page={page} time={time} /></Obj>
    </World>
  );
};


const KEYS: LayoutKey[] = [{at: 0, mode: 'small'}];

export const PhoneTurn: React.FC<PhoneTurnProps> = ({page, time, background, presenter}) => (
  <Stage keys={KEYS} background={background} presenter={presenter} behind={<Scene page={page} time={time} />} />
);

export const PhoneTurnShot: ShotEntry<PhoneTurnProps> = {
  id: 'PhoneTurn', component: PhoneTurn, durationInFrames: 140,
  defaultProps: {page: DEMO_PAGE.full, time: '9:41', background: 'shimmer'},
};
