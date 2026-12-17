// Grows from a button: the email box grows out of it, then the whole page unfolds out of the box while the camera pulls back and lands flat.
import React from 'react';
import {Easing, useCurrentFrame} from 'remotion';
import {Stage, LayoutKey} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import type {ShotEntry} from '../kit/shot';
import {BTN, CKey, DEMO_PAGE, FIELD, Obj, TOP_W, Win, World, camSpline, pr} from '../kit/page';

export type FragmentSnapProps = {
  /** page capture, 1290 x 2796 (path under the public folder or URL) */
  page: string;
  background?: BackgroundLook;
  /** optional presenter video drawn in the framed panel under the graphic */
  presenter?: string;
};

const SC = 0.62;
const PH = 2520;                                                    // the whole first screen of the capture
const OX = TOP_W / 2, OY = PH / 2;                                  // world origin = the middle of that screen
const wx = (sx: number) => (sx - OX) * SC, wy = (sy: number) => (sy - OY) * SC;

const T_FIELD = 26, G0 = 48, G1 = 114;
const bc = {x: wx(BTN.x + BTN.w / 2), y: wy(BTN.y + BTN.h / 2)}, fc = {x: wx(FIELD.x + FIELD.w / 2), y: wy(FIELD.y + FIELD.h / 2)};
const K: CKey[] = [
  {f: 0, cx: bc.x - 4, cy: bc.y, d: 700, ry: -5, rx: 2},
  {f: 20, cx: bc.x - 30, cy: bc.y, d: 630, ry: -4.6, rx: 2},
  {f: 40, cx: 55, cy: fc.y + 4, d: 340, ry: -4, rx: 2.2},     // the camera leads the growing box
  {f: 104, cx: 0, cy: 39, d: -815, ry: 0, rx: 0},              // lands flat on the whole first screen
  {f: 160, cx: 0, cy: 39, d: -800, ry: 0, rx: 0},
];

const Scene: React.FC<{page: string}> = ({page}) => {
  const f = useCurrentFrame();
  const c = camSpline(K, f);
  // the field grows out of the button to the left
  const grow = pr(f, T_FIELD, T_FIELD + 26, Easing.bezier(0.4, 0, 0.2, 1));
  const insL = (BTN.x - FIELD.x - 10) * SC * (1 - grow);
  // then the page unfolds out of the box with a crisp edge: every side travels so all four land together
  const t = pr(f, G0, G1, Easing.bezier(0.45, 0, 0.25, 1));
  const ins = {t: FIELD.y * (1 - t), b: (PH - FIELD.y - FIELD.h) * (1 - t), l: FIELD.x * (1 - t), r: (TOP_W - FIELD.x - FIELD.w) * (1 - t)};
  const rad = (FIELD.h / 2 + (40 - FIELD.h / 2) * t) * SC;
  const covered = pr(f, G0, G0 + 22, (v) => v);
  const px = (v: number) => (v * SC).toFixed(1);
  return (
    <World c={c}>
      {f > G0 && <Obj x={0} y={0} z={0}>
        <div style={{clipPath: `inset(${px(ins.t)}px ${px(ins.r)}px ${px(ins.b)}px ${px(ins.l)}px round ${rad.toFixed(1)}px)`}}>
          <Win src={page} r={{x: 0, y: 0, w: TOP_W, h: PH}} s={SC} />
        </div>
      </Obj>}
      {f >= T_FIELD && <Obj x={fc.x} y={fc.y} z={0.4} style={{opacity: Math.min(1, (f - T_FIELD) / 5)}}>
        <div style={{clipPath: `inset(0px 0px 0px ${insL.toFixed(1)}px round ${(FIELD.h * SC / 2).toFixed(1)}px)`}}>
          <Win src={page} r={FIELD} s={SC} radius={FIELD.h * SC / 2} />
        </div>
      </Obj>}
      {/* the button: first thing on screen, identical to the page's own */}
      <Obj x={bc.x} y={bc.y} z={0.8} s={0.94 + 0.06 * pr(f, 0, 14, Easing.bezier(0.25, 0.1, 0.15, 1))} style={{opacity: Math.min(1, f / 4)}}>
        <Win src={page} r={BTN} s={SC} radius={BTN.h * SC / 2} style={{boxShadow: `0 ${10 * (1 - covered) + 2}px ${28 * (1 - covered) + 6}px rgba(8,12,20,${0.35 * (1 - covered) + 0.1})`}} />
      </Obj>
    </World>
  );
};

const KEYS: LayoutKey[] = [{at: 0, mode: 'small'}];

export const FragmentSnap: React.FC<FragmentSnapProps> = ({page, background, presenter}) => (
  <Stage keys={KEYS} background={background} presenter={presenter} behind={<Scene page={page} />} />
);

export const FragmentSnapShot: ShotEntry<FragmentSnapProps> = {
  id: 'FragmentSnap', component: FragmentSnap, durationInFrames: 160,
  defaultProps: {page: DEMO_PAGE.top, background: 'shimmer'},
};
