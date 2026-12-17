// A demo app window shown whole, the camera closes in on the chat where a tool row runs; the result lands in the chat, then bursts out big.
import React from 'react';
import {AbsoluteFill, Easing, useCurrentFrame} from 'remotion';
import {Stage, LayoutKey} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {DEMO, Logo} from '../kit/assets';
import type {ShotEntry} from '../kit/shot';
import {APP, Asterisk, Clip, Icon, ICONS, lerp, Mark, mixPose, Pose, pr, shimmer, SMOOTH, ui, Words, World} from '../kit/apps';

export type HandOffProps = {
  /** folder and chat title in the breadcrumb */
  folder: string;
  title: string;
  /** user message and the assistant's reply */
  prompt: string;
  reply: string;
  /** the tool that gets the job (mark and name) and the model name shown after it */
  tool: Logo;
  model: string;
  /** line under the tool row and its small mark */
  signed: string;
  signedLogo: Logo;
  /** composer placeholder and the model chip text */
  placeholder: string;
  chipModel: string;
  chipEffort: string;
  /** result clip (path under public/) and the frame it starts from */
  result: string;
  resultFrom: number;
  /** caption, the white block lands on word index 3 */
  words: string[];
  background?: BackgroundLook;
  presenter?: string;
};

const LEN = 172;
const T = {rowAt: 38, signedAt: 84, doneAt: 100, resultAt: 101, burst: 112, out: 112, say: {at: 124, hl: 3, hlAt: 136}};

/* window in app points; K = world px per point */
const K = 2.0;
const WIN = {w: 410, h: 478};
const COL = {x: 25, w: 360};
const pt = (v: number) => v * K;
const Y = {bubble: 72, reply: 152, row: 188, signed: 218, thumb: 252, composer: 392, controls: 452};

const AppWindow: React.FC<{f: number; thumbOn: boolean} & HandOffProps> = ({f, thumbOn, folder, title, prompt, reply, tool, model, signed, signedLogo, placeholder, chipModel, chipEffort}) => {
  const row = pr(f, T.rowAt, T.rowAt + 10);
  const sig = pr(f, T.signedAt, T.signedAt + 10);
  const running = f >= T.rowAt && f < T.doneAt;
  const up = (t: number): React.CSSProperties => ({opacity: t, transform: `translateY(${((1 - t) * 10).toFixed(2)}px)`});
  return <div style={{position: 'absolute', left: 0, top: 0, width: WIN.w, height: WIN.h, transform: `scale(${K})`, transformOrigin: '0 0',
    background: APP.bg, borderRadius: 12, overflow: 'hidden', boxShadow: '0 0 0 0.5px rgba(0,0,0,0.25), 0 20px 50px rgba(0,0,0,0.45)'}}>
    {/* title bar: traffic lights, sidebar toggle, back / forward, chat | code switch */}
    <div style={{position: 'absolute', left: 0, top: 0, width: WIN.w, height: 44, display: 'flex', alignItems: 'center', gap: 8, paddingLeft: 14}}>
      {['#ff5f57', '#febc2e', '#28c840'].map((c) => <div key={c} style={{width: 12, height: 12, borderRadius: 6, background: c}} />)}
      <div style={{width: 10}} /><Icon d={ICONS.side} s={17} /><Icon d={ICONS.back} s={15} /><Icon d={ICONS.fwd} s={15} stroke="#bdbcba" />
      <div style={{display: 'flex', background: '#f1f0ef', borderRadius: 8, padding: 2, marginLeft: 6}}>
        <div style={{padding: '3px 6px'}}><Icon d={ICONS.chat} s={14} /></div>
        <div style={{padding: '3px 6px', background: '#fff', borderRadius: 6, boxShadow: '0 0 0 0.5px rgba(0,0,0,0.12)'}}><Icon d={ICONS.code} s={14} stroke={APP.text} /></div>
      </div>
    </div>
    <div style={{position: 'absolute', left: COL.x, top: 46, display: 'flex', alignItems: 'center', gap: 6}}>
      <Icon d={ICONS.folder} s={14} /><span style={ui(13, 400, APP.muted)}>{folder}</span><span style={ui(13, 400, '#b3b2af')}>/</span>
      <span style={ui(13, 450)}>{title}</span>
    </div>
    {/* the conversation */}
    <div style={{position: 'absolute', right: WIN.w - COL.x - COL.w, top: Y.bubble, maxWidth: 270, padding: '10px 14px', borderRadius: 14, background: '#f1f0ef'}}>
      <div style={{...ui(15, 400), whiteSpace: 'normal', lineHeight: '21px'}}>{prompt}</div>
    </div>
    <div style={{position: 'absolute', left: COL.x, top: Y.reply, width: COL.w, ...ui(15, 400), whiteSpace: 'normal', lineHeight: '21px'}}>{reply}</div>
    {f >= T.rowAt && <div style={{position: 'absolute', left: COL.x, top: Y.row, display: 'flex', alignItems: 'center', gap: 7, ...up(row)}}>
      <Mark logo={tool} s={18} />
      <span style={{...ui(15, 620), ...shimmer(f, running)}}>{tool.name}</span>
      <span style={{...ui(15, 400, APP.muted), ...shimmer(f, running)}}>{model}</span>
      <Icon d={ICONS.chev} s={13} />
    </div>}
    {f >= T.signedAt && <div style={{position: 'absolute', left: COL.x + 25, top: Y.signed, display: 'flex', alignItems: 'center', gap: 7, ...up(sig)}}>
      <Mark logo={signedLogo} s={14} /><span style={ui(14, 400, APP.muted)}>{signed}</span>
    </div>}
    {running && f >= T.rowAt + 4 && <div style={{position: 'absolute', left: COL.x, top: Y.signed + (f >= T.signedAt ? 36 : 0)}}><Asterisk s={18} spin={(f - T.rowAt) * 9} /></div>}
    {thumbOn && <div style={{position: 'absolute', left: COL.x, top: Y.thumb, width: 220, height: 124, borderRadius: 10, background: '#f1f0ef'}} />}
    {/* composer + controls */}
    <div style={{position: 'absolute', left: COL.x - 6, top: Y.composer, width: COL.w + 12, height: 50, borderRadius: 14, background: '#fff',
      boxShadow: `0 0 0 1px ${APP.edge}, 0 0 0 4px #f8f8f8`, display: 'flex', alignItems: 'center', gap: 10, padding: '0 14px', boxSizing: 'border-box'}}>
      <Icon d={ICONS.plus} s={16} stroke={APP.text} /><span style={ui(15, 400, APP.ph)}>{placeholder}</span>
      <div style={{flex: 1}} /><Icon d={ICONS.mic} s={17} stroke={APP.text} />
    </div>
    <div style={{position: 'absolute', left: COL.x + 2, top: Y.controls, width: COL.w - 4, display: 'flex', alignItems: 'center', gap: 6}}>
      <Icon d={ICONS.pc} s={14} stroke={APP.text} /><span style={ui(13, 400)}>This computer</span>
      <div style={{width: 8}} /><Icon d={ICONS.folder} s={14} stroke={APP.text} /><span style={ui(13, 400)}>{folder}</span>
      <div style={{flex: 1}} /><span style={ui(13, 450)}>{chipModel}</span><span style={ui(13, 400, APP.muted)}>{chipEffort}</span>
      <div style={{width: 6}} /><span style={ui(13, 400)}>Auto</span>
    </div>
  </div>;
};

/* camera (world px): the whole window turned slightly, then in close on the conversation, then back a touch as the result bursts out */
const WHOLE: Pose = {cx: pt(WIN.w / 2), cy: pt(WIN.h / 2), s: 0.8, ry: 9, rx: 4};
const CLOSE: Pose = {cx: pt(WIN.w / 2), cy: pt(WIN.h / 2), s: 1, ry: 1.5, rx: 1};
const VY = 686;
const cam = (f: number): Pose => {
  if (f < 12) return WHOLE;
  const p = mixPose(WHOLE, CLOSE, SMOOTH(Math.min(1, (f - 12) / 28)));
  return {...p, s: p.s + 0.012 * pr(f, 40, T.burst, (t) => t)};
};

/* the result: sits in the chat (thumb spot), then flies forward to the front of frame, 840 wide, centred on y 700 */
const Result: React.FC<{f: number; src: string; from: number}> = ({f, src, from}) => {
  if (f < T.resultAt) return null;
  const a = pr(f, T.resultAt, T.resultAt + 8);
  const b = pr(f, T.burst, T.burst + 18, Easing.bezier(0.3, 0, 0.1, 1));
  // where the thumb sits on screen in the close-up (camera at its burst-time pose)
  const c = cam(T.burst); const s = c.s;
  const tx = 540 + (pt(COL.x) - c.cx) * s, ty = VY + (pt(Y.thumb) - c.cy) * s, tw = pt(220) * s;
  const w = lerp(tw, 840, b), h = w * 9 / 16, x = lerp(tx, 120, b), y = lerp(ty, 740 - 236, b) - Math.sin(b * Math.PI) * 30;
  const drift = pr(f, T.burst + 18, LEN, (t) => t);
  return <div style={{position: 'absolute', left: x, top: y, width: w, height: h, opacity: Math.min(1, a * 1.4), transform: `scale(${1 + 0.035 * drift})`, transformOrigin: '50% 50%',
    borderRadius: lerp(21, 30, b), boxShadow: `0 ${lerp(8, 40, b)}px ${lerp(20, 90, b)}px rgba(0,0,0,${lerp(0.25, 0.55, b)})`}}>
    <Clip src={src} from={from} at={T.resultAt} w={w} h={h} r={lerp(21, 30, b)} ar={9 / 16} />
  </div>;
};

const Scene: React.FC<HandOffProps> = (props) => {
  const f = useCurrentFrame();
  const a = pr(f, 0, 12);
  const leave = pr(f, T.burst, T.burst + 16, Easing.bezier(0.55, 0, 0.75, 0.4));     // slides away whole, no fade
  const mask = `linear-gradient(180deg, #000 0px, #000 ${lerp(1180, 1900, leave).toFixed(0)}px, transparent ${lerp(1205, 1920, leave).toFixed(0)}px)`;
  return <AbsoluteFill>
    <AbsoluteFill style={{opacity: Math.min(1, a * 1.5), transform: `translateY(${(leave * 1900).toFixed(1)}px)`}}>
      <World p={cam(f)} vy={VY} mask={mask}>
        <AppWindow f={f} thumbOn={f >= T.resultAt && f < T.burst} {...props} />
      </World>
    </AbsoluteFill>
    <Result f={f} src={props.result} from={props.resultFrom} />
    <Words f={f} at={T.say.at} top={1046} size={54} words={props.words} hl={T.say.hl} hlAt={T.say.hlAt} />
  </AbsoluteFill>;
};

const KEYS_LAYOUT: LayoutKey[] = [{at: 0, mode: 'small'}, {at: T.out, mode: 'out', dur: 12}];

export const HandOff: React.FC<HandOffProps> = (props) => (
  <Stage keys={KEYS_LAYOUT} background={props.background} presenter={props.presenter} behind={<Scene {...props} />} />
);

export const HandOffShot: ShotEntry<HandOffProps> = {
  id: 'HandOff', component: HandOff, durationInFrames: LEN,
  defaultProps: {
    folder: 'demo-project', title: 'Build the demo game',
    prompt: 'Have Nova build a small isometric demo game', reply: "I'll hand this to Nova.",
    tool: {...DEMO.logos[1], name: 'Nova'}, model: 'Vega 2', signed: 'Signed in with your Plan B', signedLogo: DEMO.logos[2],
    placeholder: 'Describe a task or ask a question', chipModel: 'Atlas Pro', chipEffort: 'Medium',
    result: DEMO.clips[0], resultFrom: 0, words: ['Built', 'by', 'Vega 2', 'Model'], background: 'shimmer',
  },
};
