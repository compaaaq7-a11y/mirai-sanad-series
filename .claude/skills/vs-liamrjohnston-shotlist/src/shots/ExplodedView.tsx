// A whole page lifts into twelve parts at different depths while the camera arcs round, then everything settles back onto the page.
import React from 'react';
import {Img, useCurrentFrame} from 'remotion';
import {Stage, LayoutKey} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {resolveSrc} from '../kit/assets';
import type {ShotEntry} from '../kit/shot';
import {BTN, CKey, DEMO_PAGE, ESMOOTH, FIELD, Field, FullPage, Obj, PAD, R, TOP_H, TOP_W, Win, World, camSpline, pr} from '../kit/page';

export type ExplodedViewProps = {
  /** page capture, 1290 x 2796 (path under the public folder or URL) */
  page: string;
  /** the eight separate text parts, as transparent images: wordmark, eyebrow, headline line 1, line 2, subline, small print, byline, follower line */
  parts: string[];
  /** a soft shadow image for each text part (same order, 64 px margin, half size) */
  shadows: string[];
  /** placeholder text of the email box */
  emailLabel: string;
  background?: BackgroundLook;
  /** optional presenter video drawn in the framed panel under the graphic */
  presenter?: string;
};

const S3 = 0.6;
const CY0 = 900;                                   // source row at the world origin (the middle of the hero)
const wx3 = (sx: number) => (sx - TOP_W / 2) * S3, wy3 = (sy: number) => (sy - CY0) * S3;
const pageCentre = {x: wx3(TOP_W / 2 + (PAD.r - PAD.l) / 2), y: wy3((TOP_H + PAD.b - PAD.t) / 2)};
// text parts carry an index into parts / shadows; the others are windows onto the page capture
type Part = {r: R; z: number; kind?: 'pill' | 'btn' | 'field' | 'photo'; t?: number};
const pad = (r: R, p = 6): R => ({x: r.x - p, y: r.y - p, w: r.w + 2 * p, h: r.h + 2 * p});
const PARTS: Part[] = [
  {r: pad({x: 74, y: 93, w: 354, h: 28}), z: 300, t: 0},
  {r: {x: 930, y: 54, w: 287, h: 107}, kind: 'pill', z: 380},
  {r: pad({x: 373, y: 373, w: 543, h: 21}), z: 240, t: 1},
  {r: pad({x: 240, y: 499, w: 810, h: 112}, 10), z: 460, t: 2},
  {r: pad({x: 251, y: 655, w: 796, h: 112}, 10), z: 400, t: 3},
  {r: pad({x: 96, y: 880, w: 1098, h: 130}, 8), z: 280, t: 4},
  {r: FIELD, kind: 'field', z: 360},
  {r: BTN, kind: 'btn', z: 420},
  {r: pad({x: 315, y: 1312, w: 660, h: 30}), z: 230, t: 5},
  {r: {x: 579, y: 1431, w: 132, h: 132}, kind: 'photo', z: 400},
  {r: pad({x: 495, y: 1605, w: 301, h: 35}), z: 320, t: 6},
  {r: pad({x: 416, y: 1666, w: 457, h: 30}), z: 250, t: 7},
];
const HOLES: R[] = [...PARTS.filter((p) => p.kind !== 'btn').map((p) => p.r), pad({x: 64, y: 1095, w: 1162, h: 186}, 0)];
const UP0 = 8, STAG = 2.5, UPLEN = 24;           // lift: a smooth top-to-bottom stagger
const DN0 = 90, DNLEN = 26;                      // every part floats about 1 s, then glides back in the same order
const SPREAD = 0.06;                             // and drifts a little out from the middle, so it clearly leaves its slot
const K: CKey[] = [
  {f: 0, cx: 0, cy: 10, d: -190, ry: -2, rx: 2},          // the whole hero, flat
  {f: 30, cx: 50, cy: -10, d: -370, ry: 14, rx: 3},      // pulls back and glides round as the parts lift
  {f: 70, cx: 110, cy: -12, d: -475, ry: 27, rx: 2.5},    // the full arc while they float
  {f: 100, cx: 80, cy: 10, d: -450, ry: 16, rx: 2.5},
  {f: 135, cx: 0, cy: 30, d: -240, ry: 3, rx: 2.5},       // back round as they settle
  {f: 168, cx: 0, cy: 10, d: -195, ry: -1, rx: 2},        // the whole page again, as it opened
];

type SceneProps = Pick<ExplodedViewProps, 'page' | 'parts' | 'shadows' | 'emailLabel'>;

const PartEl: React.FC<{p: Part; l: number} & SceneProps> = ({p, l, page, parts, emailLabel}) => {
  if (p.kind === 'pill' || p.kind === 'btn') return <Win src={page} r={p.r} s={S3} radius={p.r.h * S3 / 2} />;
  if (p.kind === 'photo') return <Win src={page} r={p.r} s={S3} radius={999} />;
  if (p.kind === 'field') return <div style={{transform: `scale(${S3 / 0.62})`, transformOrigin: '0 0', width: p.r.w * S3, height: p.r.h * S3}}><Field glass={Math.min(1, l * 4)} hole label={emailLabel} /></div>;
  return <Img src={resolveSrc(parts[p.t as number])} style={{display: 'block', width: p.r.w * S3, height: p.r.h * S3}} />;
};

const Scene: React.FC<SceneProps> = (props) => {
  const {page, shadows} = props;
  const f = useCurrentFrame();
  const c = camSpline(K, f);
  const lift = PARTS.map((_, i) => pr(f, UP0 + i * STAG, UP0 + i * STAG + UPLEN, ESMOOTH) * (1 - pr(f, DN0 + i * STAG, DN0 + i * STAG + DNLEN, ESMOOTH)));
  const any = lift.some((l) => l > 0.001);
  return (
    <World c={c}>
      <Obj x={pageCentre.x} y={pageCentre.y} z={-60 * Math.max(...lift)}>
        <FullPage src={page} s={S3} holes={any ? HOLES : []}>
          {/* the empty slots: a faint recess where each part sat */}
          {any && PARTS.map((p, i) => lift[i] < 0.01 || p.kind === 'btn' ? null : <div key={`s${i}`} style={{position: 'absolute', left: p.r.x * S3, top: p.r.y * S3,
            width: p.r.w * S3, height: p.r.h * S3, borderRadius: p.kind ? p.r.h * S3 / 2 : 8, opacity: lift[i], background: 'rgba(20,28,40,0.035)',
            boxShadow: 'inset 0 1.5px 5px rgba(20,28,40,0.16), inset 0 0 0 1px rgba(20,28,40,0.07)'}} />)}
          {/* soft shadows of the lifted parts on the page */}
          {any && PARTS.map((p, i) => { const o = (p.z + 60) * lift[i]; if (o < 2) return null;
            const b = 4 + o * 0.05, op = Math.min(p.kind ? 0.14 : 0.2, o * 0.0008);
            if (p.kind) return <div key={i} style={{position: 'absolute', left: p.r.x * S3 + o * 0.1 + b, top: p.r.y * S3 + o * 0.2 + b, width: p.r.w * S3 - 2 * b, height: p.r.h * S3 - 2 * b,
              borderRadius: p.r.h * S3 / 2, background: `rgba(20,24,32,${op})`, boxShadow: `0 0 ${2 * b}px ${b}px rgba(20,24,32,${op})`}} />;
            const M = 64 * S3;   // each shadow image carries a 64 source px margin
            return <Img key={i} src={resolveSrc(shadows[p.t as number])} style={{position: 'absolute', left: p.r.x * S3 - M + o * 0.1, top: p.r.y * S3 - M + o * 0.2, width: p.r.w * S3 + 2 * M, height: p.r.h * S3 + 2 * M, opacity: op}} />; })}
        </FullPage>
      </Obj>
      {any && PARTS.map((p, i) => p.kind === 'btn' ? null :
        <Obj key={i} x={wx3(p.r.x + p.r.w / 2) * (1 + SPREAD * lift[i])} y={wy3(p.r.y + p.r.h / 2) * (1 + SPREAD * lift[i])} z={p.z * lift[i] + 0.5 * (i + 1)}><PartEl p={p} l={lift[i]} {...props} /></Obj>)}
      {/* the button stays its own layer the whole time (identical to the page underneath when flat) */}
      <Obj x={wx3(BTN.x + BTN.w / 2) * (1 + SPREAD * lift[7])} y={wy3(BTN.y + BTN.h / 2) * (1 + SPREAD * lift[7])} z={PARTS[7].z * lift[7] + 8}>
        <Win src={page} r={BTN} s={S3} radius={BTN.h * S3 / 2} style={{boxShadow: `0 ${4 + 16 * lift[7]}px ${10 + 26 * lift[7]}px rgba(20,37,64,${0.12 + 0.14 * lift[7]})`}} />
      </Obj>
    </World>
  );
};

const KEYS: LayoutKey[] = [{at: 0, mode: 'small'}];

export const ExplodedView: React.FC<ExplodedViewProps> = ({page, parts, shadows, emailLabel, background, presenter}) => (
  <Stage keys={KEYS} background={background} presenter={presenter} behind={<Scene page={page} parts={parts} shadows={shadows} emailLabel={emailLabel} />} />
);

export const ExplodedViewShot: ShotEntry<ExplodedViewProps> = {
  id: 'ExplodedView', component: ExplodedView, durationInFrames: 168,
  defaultProps: {page: DEMO_PAGE.top, parts: DEMO_PAGE.parts, shadows: DEMO_PAGE.shadows, emailLabel: 'Your email address', background: 'shimmer'},
};
