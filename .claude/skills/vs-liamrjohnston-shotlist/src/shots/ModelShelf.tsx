// An app composer shown whole, the camera slides to its model chip, a model list grows out of it, then a second set turns in from the side.
import React from 'react';
import {AbsoluteFill, Easing, useCurrentFrame} from 'remotion';
import {Stage, LayoutKey} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {DEMO, Logo} from '../kit/assets';
import {TITLE, SH} from '../kit/text';
import type {ShotEntry} from '../kit/shot';
import {APP, bump, frosted, Icon, ICONS, lerp, Mark, mixPose, Pose, pr, SMOOTH, ui, Words, World} from '../kit/apps';

export type ModelShelfProps = {
  /** folder name and the chip text on the composer's control row */
  folder: string;
  model: string;
  effort: string;
  /** placeholder text in the composer */
  placeholder: string;
  /** first set of models (rise out of the chip) and second set (turn in from the side) */
  first: Logo[];
  second: Logo[];
  /** caption, the white block lands on word index 3 */
  words: string[];
  background?: BackgroundLook;
  presenter?: string;
};

const LEN = 155;
const C = {slide0: 14, press: 56, open: 60, secondAt: 90, secondGap: 6, say: {at: 101, hl: 3, hlAt: 119}};

const K = 1.9;                                  // world px per app point
const pt = (v: number) => v * K;
const PANEL = {w: 440, h: 118};                 // the app surface behind the composer (points)
const CHIP = {x: 304, y: 90};                   // centre of the model chip (points)

const Composer: React.FC<{f: number} & Pick<ModelShelfProps, 'folder' | 'model' | 'effort' | 'placeholder'>> = ({f, folder, model, effort, placeholder}) => {
  const press = bump(f, C.press, 8);
  const hov = pr(f, C.press - 6, C.press - 2) * (1 - pr(f, C.open + 14, C.open + 22));
  return <div style={{position: 'absolute', left: 0, top: 0, width: PANEL.w, height: PANEL.h, transform: `scale(${K})`, transformOrigin: '0 0',
    background: APP.bg, borderRadius: 18, boxShadow: '0 0 0 0.5px rgba(0,0,0,0.2), 0 18px 44px rgba(0,0,0,0.45)'}}>
    <div style={{position: 'absolute', left: 16, top: 16, width: PANEL.w - 32, height: 50, borderRadius: 14, background: '#fff',
      boxShadow: `0 0 0 1px ${APP.edge}, 0 0 0 4px #f8f8f8`, display: 'flex', alignItems: 'center', gap: 10, padding: '0 14px', boxSizing: 'border-box'}}>
      <Icon d={ICONS.plus} s={16} stroke={APP.text} /><span style={ui(15, 400, APP.ph)}>{placeholder}</span>
      <div style={{flex: 1}} /><Icon d={ICONS.mic} s={17} stroke={APP.text} />
    </div>
    <div style={{position: 'absolute', left: 20, top: 80, width: PANEL.w - 40, height: 22, display: 'flex', alignItems: 'center', gap: 5}}>
      <Icon d={ICONS.pc} s={14} stroke={APP.text} /><span style={ui(13, 400)}>This computer</span><Icon d={ICONS.down} s={12} stroke={APP.muted} />
      <div style={{width: 10}} /><Icon d={ICONS.folder} s={14} stroke={APP.text} /><span style={ui(13, 400)}>{folder}</span><Icon d={ICONS.down} s={12} stroke={APP.muted} />
      <div style={{flex: 1}} />
      <div style={{display: 'flex', alignItems: 'center', gap: 5, padding: '2px 6px', borderRadius: 6, background: `rgba(228,227,227,${hov.toFixed(3)})`,
        transform: `scale(${1 - 0.05 * press})`}}>
        <span style={ui(13, 450)}>{model}</span><span style={ui(13, 400, APP.muted)}>{effort}</span>
      </div>
      <div style={{width: 4}} /><span style={ui(13, 400)}>Auto</span>
    </div>
  </div>;
};

/* camera (world px). WHOLE: the composer whole, turned. CHIPP: in close on the model chip. LOW: the composer settled near the bottom of the
   stage (vy moves) so the list has the room above it. */
const WHOLE: Pose = {cx: pt(PANEL.w / 2), cy: pt(PANEL.h / 2), s: 0.93, ry: 10, rx: 6};
const CHIPP: Pose = {cx: pt(CHIP.x), cy: pt(CHIP.y), s: 1.55, ry: 2, rx: 2};
const LOW: Pose = {cx: pt(PANEL.w / 2), cy: pt(PANEL.h / 2), s: 1.0, ry: 0, rx: 3};
const camOf = (f: number): {p: Pose; vy: number} => {
  if (f < C.slide0) return {p: WHOLE, vy: 690};
  if (f < C.open) return {p: mixPose(WHOLE, CHIPP, SMOOTH((f - C.slide0) / (C.open - C.slide0))), vy: 690};
  const t = SMOOTH(Math.min(1, (f - C.open) / 26));
  return {p: mixPose(CHIPP, LOW, t), vy: lerp(690, 1062, t)};
};

/* the list (screen px): rows rise out of the chip to their slots above the composer */
const ROW_H = 96, ROW_W = 760, TOP = 318, GAP = 14;
const Row: React.FC<{f: number; i: number; gap: number; at: number; logo: Logo; side: boolean; chip: {x: number; y: number}}> = ({f, i, gap, at, logo, side, chip}) => {
  if (f < at) return null;
  const slotY = TOP + i * (ROW_H + GAP) + (i >= gap ? 18 : 0);
  const t = pr(f, at, at + 16, Easing.bezier(0.2, 0.7, 0.2, 1));
  const y = side ? slotY : lerp(chip.y - ROW_H / 2, slotY, t), x = side ? lerp(220, 0, t) : lerp(chip.x - 540, 0, t);
  const s = side ? 1 : lerp(0.42, 1, t);
  return <div style={{position: 'absolute', left: 540 - ROW_W / 2, top: y, width: ROW_W, height: ROW_H, ...frosted(0, 26), opacity: Math.min(1, t * 2),
    transform: `translateX(${x.toFixed(2)}px) scale(${s.toFixed(4)})${side ? ` perspective(1400px) rotateY(${(-34 * (1 - t)).toFixed(2)}deg)` : ''}`, transformOrigin: side ? '0% 50%' : '50% 50%',
    display: 'flex', alignItems: 'center', gap: 26, padding: '0 38px', boxSizing: 'border-box'}}>
    <Mark logo={logo} s={58} />
    <span style={{...TITLE, fontSize: 50, color: '#fff', textShadow: SH, whiteSpace: 'nowrap', paddingTop: 5}}>{logo.name}</span>
  </div>;
};

const Scene: React.FC<ModelShelfProps> = ({folder, model, effort, placeholder, first, second, words}) => {
  const f = useCurrentFrame();
  const a = pr(f, 0, 12);
  const {p, vy} = camOf(f);
  const mask = 'linear-gradient(180deg, #000 0px, #000 1176px, transparent 1198px)';
  const drift = pr(f, C.open + 26, LEN, (t) => t);
  const chip = {x: 540 + (pt(CHIP.x) - p.cx) * p.s, y: vy + (pt(CHIP.y) - p.cy) * p.s};     // the chip on screen right now
  return <AbsoluteFill style={{maskImage: mask, WebkitMaskImage: mask}}>
    <AbsoluteFill style={{opacity: Math.min(1, a * 1.5), transform: `translateY(${((1 - a) * 40).toFixed(2)}px)`}}>
      <World p={p} vy={vy}><Composer f={f} folder={folder} model={model} effort={effort} placeholder={placeholder} /></World>
    </AbsoluteFill>
    <AbsoluteFill style={{transform: `translateY(${(-10 * drift).toFixed(2)}px)`}}>
      {first.map((r, i) => <Row key={`a${i}`} f={f} i={i} gap={first.length} at={C.open + 8 + i * 4} logo={r} side={false} chip={chip} />)}
      {second.map((r, j) => <Row key={`b${j}`} f={f} i={first.length + j} gap={first.length} at={C.secondAt + j * C.secondGap} logo={r} side chip={chip} />)}
    </AbsoluteFill>
    <Words f={f} at={C.say.at} top={214} size={64} words={words} hl={C.say.hl} hlAt={C.say.hlAt} />
  </AbsoluteFill>;
};

const KEYS_LAYOUT: LayoutKey[] = [{at: 0, mode: 'small'}];

export const ModelShelf: React.FC<ModelShelfProps> = (props) => (
  <Stage keys={KEYS_LAYOUT} background={props.background} presenter={props.presenter} behind={<Scene {...props} />} />
);

const L = DEMO.logos;
export const ModelShelfShot: ShotEntry<ModelShelfProps> = {
  id: 'ModelShelf', component: ModelShelf, durationInFrames: LEN,
  defaultProps: {
    folder: 'demo-project', model: 'Atlas Pro', effort: 'Medium', placeholder: 'Describe a task or ask a question',
    first: [{...L[0], name: 'Atlas Pro'}, {...L[0], name: 'Atlas Lite'}],
    second: [{...L[1], name: 'Vega 2'}, {...L[1], name: 'Vega 3'}, {...L[1], name: 'Vega Mini'}],
    words: ['2nd', 'set', 'of', 'models'], background: 'shimmer',
  },
};
