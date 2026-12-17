// A curved wall of logo tiles: the camera starts tight on one tile, then pulls back to reveal the wall while the other tiles dim.
import React from 'react';
import {Easing, Img, useCurrentFrame} from 'remotion';
import {Stage, LayoutKey} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {LIN} from '../kit/easing';
import {resolveSrc, DEMO, Logo} from '../kit/assets';
import {EIO, glassFace, prOut} from '../kit/logos';
import type {ShotEntry} from '../kit/shot';

export type LogoWallProps = {
  /** logos filling the wall; the one at `focus` sits in the centre tile */
  logos: Logo[];
  /** index into logos of the centre tile */
  focus: number;
  background?: BackgroundLook;
  /** optional presenter video drawn in the framed panel under the graphic */
  presenter?: string;
};

const PW = 1400;            // perspective
const S = 300, PITCH = 352; // tile size, spacing
const COLS = 7, ROWS = 9, RAD = 6000;
const HERO = {c: 3, r: 4};
const LEN = 182;

type Tile = {x: number; y: number; z: number; a: number; logo: Logo; hero: boolean};
const buildTiles = (logos: Logo[], focus: number): Tile[] => {
  const hero = logos[Math.min(Math.max(0, focus), logos.length - 1)];
  const bank = logos.filter((l) => l !== hero);
  const pool = bank.length ? bank : [hero];
  const out: Tile[] = []; let k = 0;
  for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) {
    const isHero = c === HERO.c && r === HERO.r;
    const ang = (c - HERO.c) * PITCH / RAD;
    const logo = isHero ? hero : pool[(k++ * 11) % pool.length]; // stride 11 keeps repeats far apart
    out.push({x: RAD * Math.sin(ang), y: (r - HERO.r) * PITCH, z: RAD * (1 - Math.cos(ang)), a: ang * 180 / Math.PI, logo, hero: isHero});
  }
  return out;
};

type CK = {f: number; cx: number; cy: number; d: number; ry: number; rx: number; e?: (t: number) => number};
const WALL_KEYS: CK[] = [
  {f: 0, cx: 0, cy: 0, d: 800, ry: 0, rx: 0},
  {f: 4, cx: 0, cy: 0, d: 790, ry: 0, rx: 0, e: LIN},
  {f: 128, cx: 80, cy: 70, d: -190, ry: -16, rx: 6, e: Easing.bezier(0.5, 0, 0.18, 1)},
  {f: 182, cx: 96, cy: 78, d: -240, ry: -18, rx: 6.5, e: LIN},
];
const camOf = (keys: CK[], f: number) => {
  let i = keys.findIndex((k) => k.f > f); if (i < 0) i = keys.length - 1; if (i === 0) i = 1;
  const a = keys[i - 1], b = keys[i]; const t = (b.e ?? LIN)(Math.min(1, Math.max(0, (f - a.f) / (b.f - a.f))));
  const m = (k: 'cx' | 'cy' | 'd' | 'ry' | 'rx') => a[k] + (b[k] - a[k]) * t;
  return {cx: m('cx'), cy: m('cy'), d: m('d'), ry: m('ry'), rx: m('rx')};
};

const Wall: React.FC<{logos: Logo[]; focus: number}> = ({logos, focus}) => {
  const f = useCurrentFrame();
  const tiles = React.useMemo(() => buildTiles(logos, focus), [logos, focus]);
  const c = camOf(WALL_KEYS, f);
  const VY = 760;
  const dim = prOut(f, 72, 96, EIO);   // the other tiles dim
  const lit = prOut(f, 70, 88, EIO);   // the centre tile's edge brightens
  const sin = Math.sin(c.ry * Math.PI / 180), cos = Math.cos(c.ry * Math.PI / 180);
  return <div style={{position: 'absolute', inset: 0, perspective: PW, perspectiveOrigin: `540px ${VY}px`, overflow: 'hidden'}}>
    <div style={{position: 'absolute', left: 0, top: 0, transformStyle: 'preserve-3d', transformOrigin: '0 0',
      transform: `translate3d(540px, ${VY}px, ${c.d}px) rotateX(${c.rx}deg) rotateY(${c.ry}deg) translate3d(${-c.cx}px, ${-c.cy}px, 0px)`}}>
      {tiles.map((t, i) => {
        // tiles far from the focal plane go a little soft
        const zc = -(t.x - c.cx) * sin + t.z * cos;
        const blur = t.hero ? 0 : Math.min(3, Math.max(0, Math.abs(zc) - 200) / 300) * prOut(f, 10, 80, LIN);
        const op = t.hero ? 1 : 1 - 0.42 * dim;
        const size = t.hero ? 150 : 128;
        return <div key={i} style={{position: 'absolute', left: 0, top: 0, width: S, height: S, borderRadius: 54, ...glassFace(t.hero ? 0.25 + 0.75 * lit : 0),
          display: 'flex', alignItems: 'center', justifyContent: 'center', opacity: op, filter: blur > 0.3 ? `blur(${blur.toFixed(2)}px)` : undefined,
          transform: `translate3d(${t.x - S / 2}px, ${t.y - S / 2}px, ${t.z + (t.hero ? 110 * lit : 0)}px) rotateY(${-t.a}deg)`}}>
          <Img src={resolveSrc(t.logo.src)} style={{width: size, height: size, objectFit: 'contain', display: 'block'}} />
        </div>;
      })}
    </div>
  </div>;
};

const KEYS: LayoutKey[] = [{at: 0, mode: 'out'}];

export const LogoWall: React.FC<LogoWallProps> = ({logos, focus, background, presenter}) => (
  <Stage keys={KEYS} background={background} presenter={presenter} behind={<Wall logos={logos} focus={focus} />} />
);

export const LogoWallShot: ShotEntry<LogoWallProps> = {
  id: 'LogoWall', component: LogoWall, durationInFrames: LEN,
  defaultProps: {logos: DEMO.logos, focus: 0, background: 'shimmer'},
};
