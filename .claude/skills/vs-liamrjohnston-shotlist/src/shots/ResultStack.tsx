// A whole demo app window (sidebar, chat, composer) held, the camera glides over it as a tool runs; four results land in the chat and rise into a grid.
import React from 'react';
import {AbsoluteFill, Easing, useCurrentFrame} from 'remotion';
import {Stage, LayoutKey} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {DEMO, Logo} from '../kit/assets';
import type {ShotEntry} from '../kit/shot';
import {APP, Asterisk, CamKey, camPath, Clip, dOf, Icon, ICONS, lerp, Mark, PERSP, Pose, pr, shimmer, ui, Words, World} from '../kit/apps';

export type ResultStackProps = {
  /** folder and chat title in the breadcrumb and sidebar */
  folder: string;
  title: string;
  /** user message, the assistant's reply and the closing line above the results */
  prompt: string;
  reply: string;
  answer: string;
  /** the tool that gets the job (mark and name) and the model name shown after it */
  tool: Logo;
  model: string;
  /** line under the tool row and its small mark */
  signed: string;
  signedLogo: Logo;
  /** account row at the bottom of the sidebar */
  account: string;
  accountPlan: string;
  /** composer placeholder and the model chip text */
  placeholder: string;
  chipModel: string;
  chipEffort: string;
  /** the four results (clips under public/); zoom and from are optional per clip */
  results: {src: string; zoom?: number; from?: number}[];
  /** caption, the white block lands on word index 2 */
  words: string[];
  background?: BackgroundLook;
  presenter?: string;
};

const LEN = 240;
const T = {out: 14, rowAt: 50, signedAt: 84, doneAt: 116, answerAt: 117, thumbAt: 121, lift: 150, say: {at: 178, hl: 2, hlAt: 215}};

/* ---- the app window, in app points (1 world px = 1 pt) ---- */
const WIN = {w: 860, h: 680}, SIDE = 287;
const COL = {x: 344, w: 460};
const Y = {bubble: 70, reply: 168, row: 206, signed: 240, spin: 276, answer: 276, thumb: 314, composer: 560, controls: 628};
const TH = {w: 107, h: 60, gap: 10};
const thumbAt = (i: number) => ({x: COL.x + i * (TH.w + TH.gap), y: Y.thumb, w: TH.w, h: TH.h});
const liftAt = (i: number) => T.lift + i * 4;
const AR = 9 / 16;                                                            // the demo clips are portrait

const SideRow: React.FC<{y: number; icon: string; label: string; sel?: boolean; pill?: string; iw?: number}> = ({y, icon, label, sel, pill, iw}) =>
  <div style={{position: 'absolute', left: 8, top: y - 15, width: SIDE - 16, height: 30, borderRadius: 7, background: sel ? APP.sel : 'transparent',
    display: 'flex', alignItems: 'center', gap: 11, paddingLeft: 9, boxSizing: 'border-box'}}>
    <Icon d={icon} s={17} w={iw} stroke={APP.text} /><span style={ui(14.8, 430)}>{label}</span>
    {pill && <span style={{...ui(11.5, 450, APP.muted), background: '#eae9e9', borderRadius: 6, padding: '1px 7px', marginLeft: 2}}>{pill}</span>}
  </div>;

const AppWindow: React.FC<{f: number} & ResultStackProps> = ({f, folder, title, prompt, reply, answer, tool, model, signed, signedLogo, account, accountPlan, placeholder, chipModel, chipEffort, results}) => {
  const row = pr(f, T.rowAt, T.rowAt + 10);
  const sig = pr(f, T.signedAt, T.signedAt + 10);
  const ans = pr(f, T.answerAt, T.answerAt + 8);
  const running = f >= T.rowAt && f < T.doneAt;
  const up = (t: number): React.CSSProperties => ({opacity: t, transform: `translateY(${((1 - t) * 10).toFixed(2)}px)`});
  return <div style={{position: 'absolute', left: 0, top: 0, width: WIN.w, height: WIN.h, background: APP.bg, borderRadius: 14, overflow: 'hidden',
    boxShadow: '0 0 0 0.75px rgba(0,0,0,0.3), 0 30px 80px rgba(0,0,0,0.5)'}}>
    {/* sidebar */}
    <div style={{position: 'absolute', left: 0, top: 0, width: SIDE, height: WIN.h, background: APP.side, boxShadow: `inset -1px 0 0 ${APP.line}`}}>
      <div style={{position: 'absolute', left: 17, top: 13, display: 'flex', alignItems: 'center', gap: 9}}>
        {['#ff5f57', '#febc2e', '#28c840'].map((c) => <div key={c} style={{width: 13, height: 13, borderRadius: 7, background: c}} />)}
        <div style={{width: 12}} /><Icon d={ICONS.side} s={18} stroke={APP.muted} /><Icon d={ICONS.back} s={16} stroke={APP.muted} /><Icon d={ICONS.fwd} s={16} stroke="#bdbcba" />
        <div style={{display: 'flex', background: '#f1f0ef', borderRadius: 9, padding: 2, marginLeft: 22}}>
          <div style={{padding: '4px 8px'}}><Icon d={ICONS.chat} s={15} stroke={APP.muted} /></div>
          <div style={{padding: '4px 8px', background: '#fff', borderRadius: 7, boxShadow: '0 0 0 0.5px rgba(0,0,0,0.12)'}}><Icon d={ICONS.code} s={15} stroke={APP.text} /></div>
        </div>
      </div>
      <SideRow y={65} icon={ICONS.plus} label="New" />
      <SideRow y={98} icon={ICONS.search} label="Search" />
      <SideRow y={132} icon={ICONS.projects} label="Projects" pill="Beta" />
      <SideRow y={166} icon={ICONS.artifacts} label="Library" />
      <SideRow y={201} icon={ICONS.plugins} label="Plugins" />
      <SideRow y={235} icon={ICONS.more} label="More" iw={2.6} />
      <div style={{position: 'absolute', left: 8, top: 270, width: SIDE - 16, height: 32, borderRadius: 7, background: APP.sel, display: 'flex', alignItems: 'center', paddingLeft: 12, boxSizing: 'border-box'}}>
        <span style={ui(14.5, 430)}>{title}</span>
      </div>
      {/* mobile card + the account row */}
      <div style={{position: 'absolute', left: 8, top: WIN.h - 132, width: SIDE - 16, height: 78, borderRadius: 10, background: '#fff', boxShadow: `0 0 0 1px ${APP.line}`, boxSizing: 'border-box'}}>
        <div style={{position: 'absolute', left: 11, top: 11, width: 56, height: 56, borderRadius: 6, background: APP.brand, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
          <Asterisk s={34} color="#fff" />
        </div>
        <div style={{position: 'absolute', left: 80, top: 13, ...ui(14, 430)}}>Take it with you</div>
        <div style={{position: 'absolute', left: 80, top: 41, ...ui(13.5, 450), background: '#f1f0ef', borderRadius: 7, padding: '3px 9px'}}>Get app</div>
        <div style={{position: 'absolute', right: 12, top: 13}}><Icon d={ICONS.x} s={16} stroke={APP.text} /></div>
      </div>
      <div style={{position: 'absolute', left: 0, top: WIN.h - 46, width: SIDE, height: 1, background: APP.line}} />
      <div style={{position: 'absolute', left: 16, top: WIN.h - 34, width: SIDE - 32, display: 'flex', alignItems: 'center', gap: 9}}>
        <div style={{width: 19, height: 19, borderRadius: 10, background: '#3f6fd6', display: 'flex', alignItems: 'center', justifyContent: 'center', ...ui(10.5, 500, '#fff')}}>{account.charAt(0)}</div>
        <span style={ui(14.8, 430)}>{account}</span><span style={ui(13.5, 400, APP.muted)}>· {accountPlan}</span>
        <div style={{flex: 1}} /><Icon d={ICONS.down} s={14} stroke={APP.muted} />
      </div>
    </div>
    {/* main: header */}
    <div style={{position: 'absolute', left: SIDE + 17, top: 12, display: 'flex', alignItems: 'center', gap: 7}}>
      <Icon d={ICONS.folder} s={16} stroke={APP.muted} /><span style={ui(14.5, 400, APP.muted)}>{folder}</span>
      <span style={ui(14.5, 400, '#b3b2af')}>/</span><span style={ui(14.5, 450)}>{title}</span>
    </div>
    <div style={{position: 'absolute', right: 50, top: 12, ...ui(14.5, 430, APP.blue)}}>What's new</div>
    <div style={{position: 'absolute', right: 16, top: 12}}><Icon d={ICONS.panel} s={18} stroke={APP.text} /></div>
    {/* the session */}
    <div style={{position: 'absolute', right: WIN.w - COL.x - COL.w, top: Y.bubble, maxWidth: 330, padding: '12px 16px', borderRadius: 16, background: '#f1f0ef'}}>
      <div style={{...ui(17, 400), whiteSpace: 'normal', lineHeight: '24px'}}>{prompt}</div>
    </div>
    <div style={{position: 'absolute', left: COL.x, top: Y.reply, ...ui(17, 400)}}>{reply}</div>
    {f >= T.rowAt && <div style={{position: 'absolute', left: COL.x, top: Y.row, display: 'flex', alignItems: 'center', gap: 8, ...up(row)}}>
      <Mark logo={tool} s={21} />
      <span style={{...ui(17, 620), ...shimmer(f, running)}}>{tool.name}</span>
      <span style={{...ui(17, 400, APP.muted), ...shimmer(f, running)}}>{model}</span>
      <Icon d={ICONS.chev} s={14} stroke={APP.muted} />
    </div>}
    {f >= T.signedAt && <div style={{position: 'absolute', left: COL.x + 29, top: Y.signed, display: 'flex', alignItems: 'center', gap: 8, ...up(sig)}}>
      <Mark logo={signedLogo} s={16} /><span style={ui(16, 400, APP.muted)}>{signed}</span>
    </div>}
    {running && f >= T.rowAt + 4 && <div style={{position: 'absolute', left: COL.x, top: Y.spin}}><Asterisk s={21} spin={(f - T.rowAt) * 9} /></div>}
    {f >= T.answerAt && <div style={{position: 'absolute', left: COL.x, top: Y.answer, ...ui(17, 400), ...up(ans)}}>{answer}</div>}
    {results.map((c, i) => {
      if (f < T.thumbAt + i * 3 || f >= liftAt(i)) return null;
      const t = thumbAt(i), a = pr(f, T.thumbAt + i * 3, T.thumbAt + i * 3 + 8);
      return <div key={i} style={{position: 'absolute', left: t.x, top: t.y, ...up(a)}}>
        <Clip src={c.src} ar={AR} zoom={c.zoom ?? 1} from={c.from ?? 0} at={T.thumbAt + i * 3} w={t.w} h={t.h} r={8} />
      </div>;
    })}
    {/* composer + controls */}
    <div style={{position: 'absolute', left: COL.x - 6, top: Y.composer, width: COL.w + 12, height: 52, borderRadius: 15, background: '#fff',
      boxShadow: `0 0 0 1px ${APP.edge}, 0 0 0 4px #f8f8f8`, display: 'flex', alignItems: 'center', gap: 11, padding: '0 15px', boxSizing: 'border-box'}}>
      <Icon d={ICONS.plus} s={17} stroke={APP.text} /><span style={ui(15, 400, APP.ph)}>{placeholder}</span>
      <div style={{flex: 1}} /><Icon d={ICONS.mic} s={18} stroke={APP.text} />
    </div>
    <div style={{position: 'absolute', left: COL.x + 4, top: Y.controls, width: COL.w - 8, display: 'flex', alignItems: 'center', gap: 7}}>
      <Icon d={ICONS.pc} s={15} stroke={APP.text} /><span style={ui(13.5, 430)}>This computer</span><Icon d={ICONS.down} s={12} stroke={APP.muted} />
      <div style={{width: 10}} /><Icon d={ICONS.folder} s={15} stroke={APP.text} /><span style={ui(13.5, 430)}>{folder}</span><Icon d={ICONS.down} s={12} stroke={APP.muted} />
      <div style={{flex: 1}} /><span style={ui(13.5, 460)}>{chipModel}</span><span style={ui(13.5, 400, APP.muted)}>{chipEffort}</span>
      <div style={{width: 10}} /><span style={ui(13.5, 430)}>Auto</span>
    </div>
  </div>;
};

/* ---- camera keys (window points) ---- */
const C = WIN.w / 2;
const KEYS: CamKey[] = [
  {f: 0, vy: 690, p: {cx: C, cy: 340, s: 0.92, ry: 8, rx: 5}},              // the whole window
  {f: 30, vy: 840, p: {cx: C, cy: 340, s: 0.98, ry: 4, rx: 3}},             // still whole
  {f: 47, vy: 860, p: {cx: 330, cy: 336, s: 1.45, ry: 5, rx: 2.5}},         // across the sidebar
  {f: 66, vy: 860, p: {cx: 574, cy: 340, s: 1.75, ry: -1.5, rx: 2}},        // the whole conversation, full height
  {f: 108, vy: 860, p: {cx: 574, cy: 340, s: 1.78, ry: 1.5, rx: 1.5}},
  {f: 132, vy: 860, p: {cx: 574, cy: 342, s: 1.76, ry: 0, rx: 2}},
  {f: 148, vy: 880, p: {cx: 560, cy: 360, s: 1.45, ry: 0, rx: 5}},
  {f: 184, vy: 1440, p: {cx: C, cy: WIN.h, s: 0.78, ry: 0, rx: 32}},        // pulled back, laid back low in frame
  {f: 240, vy: 1440, p: {cx: C, cy: WIN.h, s: 0.8, ry: -5, rx: 34}},
];
const cam = (f: number) => camPath(KEYS, f);

/** where a window point lands on screen under the camera (same maths as World) */
const project = (x: number, y: number, p: Pose, vy: number) => {
  const X = x - p.cx, Y0 = y - p.cy, ry = p.ry * Math.PI / 180, rx = p.rx * Math.PI / 180;
  const x1 = X * Math.cos(ry), z1 = -X * Math.sin(ry);
  const y2 = Y0 * Math.cos(rx) - z1 * Math.sin(rx), z2 = Y0 * Math.sin(rx) + z1 * Math.cos(rx);
  const k = PERSP / (PERSP - (dOf(p.s) + z2));
  return {x: 540 + x1 * k, y: vy + y2 * k, k};
};

/* ---- the results rise out of the app into a grid (screen px) ---- */
const GW = 410, GH = Math.round(GW * 9 / 16), GG = 16;
const gridRect = (i: number) => ({x: 124 + (i % 2) * (GW + GG), y: 300 + Math.floor(i / 2) * (GH + GG)});
const Rise: React.FC<{f: number; i: number; c: {src: string; zoom?: number; from?: number}}> = ({f, i, c}) => {
  if (f < liftAt(i)) return null;
  const th = thumbAt(i);
  const t = pr(f, liftAt(i), liftAt(i) + 26, Easing.bezier(0.3, 0, 0.12, 1));
  const {p, vy} = cam(f);
  const pc = project(th.x + th.w / 2, th.y + th.h / 2, p, vy);
  const sw = th.w * pc.k;                                                      // its live width in the window
  const g = gridRect(i);
  const w = lerp(sw, GW, t), h = w * 9 / 16;
  const x = lerp(pc.x, g.x + GW / 2, t) - w / 2;
  const y = lerp(pc.y, g.y + GH / 2, t) - h / 2 - Math.sin(t * Math.PI) * 60;
  const drift = pr(f, liftAt(i) + 26, LEN, (u) => u);
  const r = lerp(8 * pc.k, 22, t);
  return <div style={{position: 'absolute', left: x, top: y, width: w, height: h, borderRadius: r,
    transform: `perspective(1400px) rotateX(${lerp(p.rx * 0.6, 0, t).toFixed(2)}deg) scale(${(1 + 0.025 * drift).toFixed(4)})`,
    boxShadow: `0 ${lerp(6, 36, t).toFixed(1)}px ${lerp(14, 80, t).toFixed(1)}px rgba(0,0,0,0.55)`}}>
    <Clip src={c.src} ar={AR} zoom={c.zoom ?? 1} from={c.from ?? 0} at={T.thumbAt + i * 3} w={w} h={h} r={r} />
  </div>;
};

const Scene: React.FC<ResultStackProps> = (props) => {
  const f = useCurrentFrame();
  const a = pr(f, 0, 12);
  const {p, vy} = cam(f);
  const open = pr(f, T.out - 2, T.out + 10, (u) => u);              // small stage -> OUT: the mask opens with the layout
  const edge = lerp(1180, 1505, open);
  const mask = `linear-gradient(180deg, #000 0px, #000 ${edge}px, transparent ${edge + 20}px)`;
  return <AbsoluteFill>
    <AbsoluteFill style={{opacity: Math.min(1, a * 1.5)}}>
      <World p={p} vy={vy} mask={mask}>
        <AppWindow f={f} {...props} />
      </World>
    </AbsoluteFill>
    {props.results.map((c, i) => <Rise key={i} f={f} i={i} c={c} />)}
    <Words f={f} at={T.say.at} top={830} size={66} words={props.words} hl={T.say.hl} hlAt={T.say.hlAt} />
  </AbsoluteFill>;
};

const KEYS_LAYOUT: LayoutKey[] = [{at: 0, mode: 'small'}, {at: T.out, mode: 'out', dur: 12}];

export const ResultStack: React.FC<ResultStackProps> = (props) => (
  <Stage keys={KEYS_LAYOUT} background={props.background} presenter={props.presenter} behind={<Scene {...props} />} />
);

export const ResultStackShot: ShotEntry<ResultStackProps> = {
  id: 'ResultStack', component: ResultStack, durationInFrames: LEN,
  defaultProps: {
    folder: 'demo-project', title: 'Build the demo game',
    prompt: 'Have Nova build a small isometric demo game', reply: "I'll hand this to Nova.", answer: "Done. Here's what came back:",
    tool: {...DEMO.logos[1], name: 'Nova'}, model: 'Vega 2', signed: 'Signed in with your Plan B', signedLogo: DEMO.logos[2],
    account: 'Demo User', accountPlan: 'Plan A', placeholder: 'Describe a task or ask a question', chipModel: 'Atlas Pro', chipEffort: 'Medium',
    results: [{src: DEMO.clips[0]}, {src: DEMO.clips[1]}, {src: DEMO.clips[2]}, {src: DEMO.clips[3]}],
    words: ['Back', 'in', 'Assistant'], background: 'shimmer',
  },
};
