// Unbranded AI chat kit: composer with send button, assistant mark, tool chip, answer reply, chat window and the tilted 3D camera world.
import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, useCurrentFrame} from 'remotion';
import {CL, FPS, SMOOTH as SOFT} from './easing';
import {resolveSrc} from './assets';
import {sans as baseSans, W} from './text';

/* ---- timing, easing and palette ---- */
export const SNAP = Easing.bezier(0.12, 0.9, 0.2, 1);
/** smooth ease in and out, no overshoot */
export const SMOOTH_IO = Easing.bezier(0.45, 0, 0.25, 1);
export const prog = (f: number, a: number, b: number, e: (t: number) => number) => interpolate(f, [a, b], [0, 1], {...CL, easing: e});
void SOFT;

export const CC = {primary: '#f0efec', secondary: '#c3c2b8', muted: '#898781', accent: '#d4693f', accentHover: '#e07a52', line: W(0.09)};
export const csans = (size: number, w = 400, color = CC.primary): React.CSSProperties => ({...baseSans(size, w, color), letterSpacing: '-0.005em'});
const bubbleGlass: React.CSSProperties = {background: 'rgba(0,0,0,0.26)', boxShadow: `inset 0 0 0 1.2px ${W(0.08)}`};

/** frosted glass with body: dark smoked fill, fine white edge, top highlight */
export const frosted = (lift = 0): React.CSSProperties => ({
  boxSizing: 'border-box',
  background: `linear-gradient(160deg, ${W(0.075 + lift)} 0%, ${W(0.025)} 55%, ${W(0.045)} 100%), rgba(16,16,18,0.8)`,
  backdropFilter: 'blur(24px)', WebkitBackdropFilter: 'blur(24px)',
  boxShadow: `inset 0 0 0 1.5px ${W(0.16 + lift)}, inset 0 2px 0 ${W(0.18)}, 0 30px 80px rgba(0,0,0,0.45)`,
});
/** the composer's own fill when it stands alone on the background */
export const BOX_FROST = `linear-gradient(160deg, ${W(0.09)} 0%, ${W(0.035)} 55%, ${W(0.06)} 100%), rgba(16,16,18,0.78)`;

/* ---- copy and props ---- */
export type ChatCopy = {
  /** the typed prompt */
  prompt: string;
  /** the highlighted number or phrase at the start of the answer */
  answerHighlight: string;
  /** the rest of the answer line */
  answerRest: string;
  /** short supporting line under the answer */
  support: string;
  /** assistant name, used in the reply placeholder */
  assistant: string;
  /** label on the tool chip above the answer */
  toolLabel: string;
  /** optional image for the tool chip (path in the public folder or URL); a neutral drawn mark when empty */
  toolLogo: string;
  /** title bar of the chat window (window shots) */
  windowTitle: string;
  /** placeholder before typing */
  placeholder: string;
  /** the two mode tabs in the composer */
  tabs: [string, string];
  modelName: string;
  modelSub: string;
};
export const DEFAULT_COPY: ChatCopy = {
  prompt: 'How many people who visited the site this week actually signed up?',
  answerHighlight: '120 people',
  answerRest: ' signed up this week.',
  support: 'Out of everyone who visited the site since Monday, that is how many joined the list.',
  assistant: 'Assistant',
  toolLabel: 'Queried analytics',
  toolLogo: '',
  windowTitle: 'Weekly signups',
  placeholder: 'Ask anything...',
  tabs: ['Chat', 'Tasks'],
  modelName: 'Model 1',
  modelSub: 'Standard',
};
export type ChatCopyProps = Partial<ChatCopy>;
export const withCopy = (p: ChatCopyProps): ChatCopy => ({...DEFAULT_COPY, ...Object.fromEntries(Object.entries(p).filter(([, v]) => v !== undefined))}) as ChatCopy;

/* ---- marks ---- */
/** neutral assistant mark: a rounded square with a ring, optional spin while thinking */
export const AssistantMark: React.FC<{s: number; spin?: number}> = ({s, spin = 0}) =>
  <svg width={s} height={s} viewBox="0 0 40 40" style={{display: 'block', transform: spin ? `rotate(${spin}deg)` : undefined}}>
    <rect x={2} y={2} width={36} height={36} rx={11} fill={CC.accent} />
    <circle cx={20} cy={20} r={8} fill="none" stroke="#fff" strokeWidth={3} />
  </svg>;
/** tool chip mark: the given image or a neutral small rounded square */
export const ToolMark: React.FC<{h: number; src?: string}> = ({h, src}) => src
  ? <Img src={resolveSrc(src)} style={{height: h, width: h, objectFit: 'contain', display: 'block'}} />
  : <svg width={h} height={h} viewBox="0 0 24 24" style={{display: 'block'}}>
    <rect x={2} y={2} width={20} height={20} rx={6} fill={W(0.16)} stroke={W(0.4)} strokeWidth={1.5} />
    <rect x={8} y={8} width={8} height={8} rx={2.5} fill={W(0.7)} />
  </svg>;

/* ---- composer (prompt box) ---- */
const PLUS = 'M470.111572265625 200.0Q470.111572265625 187.190673828125 478.644775390625 178.651123046875Q487.177978515625 170.111572265625 499.977783203125 170.111572265625Q512.777587890625 170.111572265625 521.3330078125 178.651123046875Q529.888427734375 187.190673828125 529.888427734375 200.0V800.0Q529.888427734375 812.809326171875 521.355224609375 821.348876953125Q512.822021484375 829.888427734375 500.022216796875 829.888427734375Q487.222412109375 829.888427734375 478.6669921875 821.348876953125Q470.111572265625 812.809326171875 470.111572265625 800.0ZM800.0 470.111572265625Q812.809326171875 470.111572265625 821.348876953125 478.644775390625Q829.888427734375 487.177978515625 829.888427734375 499.977783203125Q829.888427734375 512.777587890625 821.348876953125 521.3330078125Q812.809326171875 529.888427734375 800.0 529.888427734375H200.0Q187.190673828125 529.888427734375 178.651123046875 521.355224609375Q170.111572265625 512.822021484375 170.111572265625 500.022216796875Q170.111572265625 487.222412109375 178.651123046875 478.6669921875Q187.190673828125 470.111572265625 200.0 470.111572265625Z';
const ARROW_UP = 'M529.888427734375 775.0Q529.888427734375 787.809326171875 521.355224609375 796.348876953125Q512.822021484375 804.888427734375 500.022216796875 804.888427734375Q487.222412109375 804.888427734375 478.6669921875 796.348876953125Q470.111572265625 787.809326171875 470.111572265625 775.0V297.554443359375L271.3330078125 496.3330078125Q262.80535888671875 504.888427734375 250.01388549804688 504.888427734375Q237.222412109375 504.888427734375 228.6669921875 496.355224609375Q220.111572265625 487.822021484375 220.111572265625 475.022216796875Q220.111572265625 462.222412109375 228.6669921875 453.6669921875L478.6669921875 203.6669921875Q488.22935485839844 194.22265625 500.4479293823242 194.72265625Q512.66650390625 195.22265625 521.2774658203125 203.19873046875Q529.888427734375 211.1748046875 529.888427734375 225.0ZM771.3330078125 453.6669921875Q779.888427734375 462.19464111328125 779.888427734375 474.9861145019531Q779.888427734375 487.777587890625 771.355224609375 496.3330078125Q762.822021484375 504.888427734375 750.022216796875 504.888427734375Q737.222412109375 504.888427734375 728.6669921875 496.3330078125L478.6669921875 246.3330078125L521.3330078125 203.6669921875Z';
const MICROPHONE = 'M470.111572265625 725.0H529.888427734375V875.0Q529.888427734375 887.777587890625 521.355224609375 896.3330078125Q512.822021484375 904.888427734375 500.022216796875 904.888427734375Q487.222412109375 904.888427734375 478.6669921875 896.348876953125Q470.111572265625 887.809326171875 470.111572265625 875.0ZM654.888427734375 250.0V450.0Q654.888427734375 492.5183919270833 634.1315104166667 527.9503851996527Q613.3745930989584 563.3823784722222 577.9359537760417 584.1354031032986Q542.497314453125 604.888427734375 499.970947265625 604.888427734375Q457.444580078125 604.888427734375 422.02426229940875 584.1354031032986Q386.60394452069255 563.3823784722222 365.85775839315875 527.9503851996527Q345.111572265625 492.5183919270833 345.111572265625 450.0V250.0Q345.111572265625 207.48160807291663 365.86848958333337 172.04961480034723Q386.6254069010417 136.61762152777783 422.06404622395837 115.86459689670141Q457.502685546875 95.111572265625 500.029052734375 95.111572265625Q542.555419921875 95.111572265625 577.9757377005913 115.86459689670141Q613.3960554793074 136.61762152777783 634.1422416068413 172.04961480034723Q654.888427734375 207.48160807291663 654.888427734375 250.0ZM595.111572265625 250.0Q595.111572265625 223.52564483327967 582.3677821005545 201.95394803076675Q569.6239919354839 180.38225122825384 548.0575778099799 167.63533948131442Q526.4911636844759 154.888427734375 500.0232918031754 154.888427734375Q473.555419921875 154.888427734375 451.974365234375 167.63533948131442Q430.393310546875 180.38225122825384 417.640869140625 201.95394803076675Q404.888427734375 223.52564483327967 404.888427734375 250.0V450.0Q404.888427734375 476.47435516672033 417.63221789944555 498.04605196923325Q430.37600806451616 519.6177487717462 451.9424221900202 532.3646605186856Q473.5088363155242 545.111572265625 499.9767081968246 545.111572265625Q526.444580078125 545.111572265625 548.025634765625 532.3646605186856Q569.606689453125 519.6177487717462 582.359130859375 498.04605196923325Q595.111572265625 476.47435516672033 595.111572265625 450.0ZM195.111572265625 425.0Q195.111572265625 412.190673828125 203.644775390625 403.651123046875Q212.177978515625 395.111572265625 224.977783203125 395.111572265625Q237.777587890625 395.111572265625 246.3330078125 403.651123046875Q254.888427734375 412.190673828125 254.888427734375 425.0V449.82643127441406Q254.888427734375 500.47235107421875 273.74677701604446 545.1599273681641Q292.6051262977139 589.8475036621094 326.3516460649119 623.6114501953125Q360.0981658321099 657.3753967285156 404.7626772886955 676.2434844970703Q449.42718874528106 695.111572265625 500.046968396078 695.111572265625Q550.666748046875 695.111572265625 595.3096923828125 676.2434844970703Q639.95263671875 657.3753967285156 673.682861328125 623.6114501953125Q707.4130859375 589.8475036621094 726.2623291015625 545.1599273681641Q745.111572265625 500.47235107421875 745.111572265625 449.82643127441406V425.0Q745.111572265625 412.190673828125 753.644775390625 403.651123046875Q762.177978515625 395.111572265625 774.977783203125 395.111572265625Q787.777587890625 395.111572265625 796.3330078125 403.651123046875Q804.888427734375 412.190673828125 804.888427734375 425.0V450.14393504072984Q804.888427734375 513.506651343369 781.2457789019809 568.8233084329745Q757.6031300695868 624.13996552258 715.8512183017418 665.8788976901915Q674.0993065338969 707.6178298578029 618.7654475644638 731.253128796089Q563.4315885950307 754.888427734375 500.04916832095284 754.888427734375Q436.666748046875 754.888427734375 381.31035359700525 731.253128796089Q325.95395914713544 707.6178298578029 284.18504333496094 665.8788976901915Q242.41612752278647 624.13996552258 218.76384989420575 568.8233084329745Q195.111572265625 513.506651343369 195.111572265625 450.14393504072984Z';
const CARET_DOWN = 'M797.888916015625 322.888916015625Q808.7037200927734 311.92596435546875 824.9259262084961 311.92596435546875Q841.1481323242188 311.92596435546875 852.111083984375 322.7703979492187Q863.0740356445312 333.6148315429688 863.0740356445312 349.88148193359376Q863.0740356445312 366.14813232421875 852.111083984375 377.111083984375L527.111083984375 702.111083984375Q516.2962799072266 713.0740356445312 500.0740737915039 713.0740356445312Q483.85186767578125 713.0740356445312 472.888916015625 702.111083984375L147.888916015625 377.111083984375Q136.92596435546875 366.29627990722656 136.92596435546875 350.0740737915039Q136.92596435546875 333.85186767578125 147.77039794921876 322.888916015625Q158.61483154296874 311.92596435546875 174.88148193359376 311.92596435546875Q191.14813232421875 311.92596435546875 202.111083984375 322.888916015625L500.0 620.77783203125Z';
const WAVE = [[2.5, 8.5, 2.5, 11.5], [5.5, 6.5, 5.5, 13.5], [8.5, 3.5, 8.5, 16.5], [11.5, 6.5, 11.5, 13.5], [14.5, 4.5, 14.5, 15.5], [17.5, 8.5, 17.5, 11.5]];

export const S = 1.4;
const BOX_W = 640, BOX_H = 103;
export const COMPOSER_W = BOX_W * S, COMPOSER_H = BOX_H * S;
const Glyph: React.FC<{d: string; size: number; color: string}> = ({d, size, color}) =>
  <svg width={size} height={size} viewBox="0 0 1000 1000" style={{display: 'block'}}><path d={d} fill={color} /></svg>;
const Waveform: React.FC = () => <svg width={20} height={20} viewBox="0 0 20 20" fill="none" stroke={CC.primary} strokeWidth={1.2} strokeLinecap="round" style={{display: 'block'}}>
  {WAVE.map(([x1, y1, x2, y2], i) => <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} />)}</svg>;
const ROW_TOP = 79 - 16;
const bx = (left: number, top: number, w: number, h: number): React.CSSProperties => ({position: 'absolute', left, top, width: w, height: h, display: 'flex', alignItems: 'center', justifyContent: 'center'});
const txt = (size: number, lh: number, color: string): React.CSSProperties => ({...csans(size, 400, color), lineHeight: `${lh}px`, whiteSpace: 'nowrap'});
const outCubic = Easing.bezier(0.165, 0.84, 0.44, 1);
const CLUSTER_L = 549, SEND_L = 631.5 - 32, MODEL_RIGHT_EMPTY = CLUSTER_L - 8, MODEL_RIGHT_TYPED = SEND_L - 8;

export type ComposerProps = {frame: number; fps: number; text: string; typeStart: number; sendAt: number; ring?: string;
  placeholder?: string; spinner?: boolean; idleFrom?: number; contentO?: number; boxBg?: string; tabs?: [string, string]; modelName?: string; modelSub?: string};
export const Composer: React.FC<ComposerProps> =
  ({frame, fps, text: typed, typeStart, sendAt, ring = W(0.2), placeholder = DEFAULT_COPY.placeholder, spinner = true, idleFrom = 1e9, contentO = 1, boxBg,
    tabs = DEFAULT_COPY.tabs, modelName = DEFAULT_COPY.modelName, modelSub = DEFAULT_COPY.modelSub}) => {
  const f = (ms: number) => (ms / 1000) * fps;
  const has = typed.length > 0;
  // after idleFrom the reply has finished and the voice slot comes back
  const back = interpolate(frame, [idleFrom, idleFrom + f(120)], [0, 1], {easing: outCubic, ...CL});
  const idle = Math.max(back, interpolate(frame, [typeStart, typeStart + f(60)], [1, 0], CL));
  const send = Math.min(1 - back, interpolate(frame, [typeStart, typeStart + f(120)], [0, 1], {easing: outCubic, ...CL}));
  const modelRight = interpolate(frame, [typeStart + f(60), typeStart + f(180)], [MODEL_RIGHT_EMPTY, MODEL_RIGHT_TYPED], {easing: outCubic, ...CL})
    + (MODEL_RIGHT_EMPTY - MODEL_RIGHT_TYPED) * back;
  const hover = interpolate(frame, [sendAt - 6, sendAt - 3], [0, 1], CL);
  const press = interpolate(frame, [sendAt, sendAt + 2, sendAt + 5], [0, 1, 0], CL);
  const busy = spinner && frame >= sendAt + 2 && frame < idleFrom;
  const spin = ((frame - sendAt) / fps) * 360 * 1.25;
  const caretOn = frame >= sendAt ? false : frame >= typeStart ? true : Math.floor(frame / f(530)) % 2 === 0;
  // a typed newline wraps to a second line and the box grows by one 22 px line
  const extra = (typed.split('\n').length - 1) * 22;
  return <div style={{width: COMPOSER_W, height: COMPOSER_H + extra * S}}>
    <div style={{position: 'relative', width: BOX_W, height: BOX_H + extra, transform: `scale(${S})`, transformOrigin: '0 0', borderRadius: 14,
      background: boxBg ?? `linear-gradient(160deg, ${W(0.1)} 0%, ${W(0.05)} 55%, ${W(0.075)} 100%)`,
      boxShadow: `inset 0 0 0 1px ${ring}, inset 0 1px 0 ${W(0.18)}, 0 4px 20px rgb(0 0 0 / 12%)`}}>
      <div style={{position: 'absolute', inset: 0, opacity: contentO}}>
      <div style={{position: 'absolute', left: 16, top: 13, ...txt(16, 22, CC.primary), whiteSpace: 'pre'}}>
        {has ? typed : null}<span style={{display: 'inline-block', width: 1.5, height: 19, background: CC.primary, opacity: caretOn ? 1 : 0, marginLeft: has ? 1 : 0, verticalAlign: -4}} />
        {!has && <span style={{...txt(16, 22, CC.muted), position: 'absolute', left: 0, top: 0}}>{placeholder}</span>}
      </div>
      <div style={{position: 'absolute', left: 0, top: extra, width: BOX_W, height: BOX_H}}>
      <div style={bx(8, ROW_TOP, 32, 32)}><Glyph d={PLUS} size={20} color={CC.primary} /></div>
      <div style={{position: 'absolute', left: 48, top: 79 - 14, width: 118.5, height: 28, borderRadius: 7, background: W(0.05), boxShadow: `inset 0 0 0 1px ${W(0.07)}`}}>
        <div style={{position: 'absolute', left: 1, top: 1, width: 49.5, height: 26, borderRadius: 6, background: W(0.12), boxShadow: `inset 0 0 0 1px ${W(0.16)}`}} />
        <div style={{...bx(1, 0, 49.5, 28), ...txt(13, 17, CC.primary)}}>{tabs[0]}</div>
        <div style={{...bx(50.5, 0, 67, 28), ...txt(13, 17, CC.secondary)}}>{tabs[1]}</div>
      </div>
      <div style={{position: 'absolute', right: BOX_W - modelRight, top: ROW_TOP, height: 32, padding: '0 12px', display: 'flex', alignItems: 'center'}}>
        <span style={txt(14, 20, CC.secondary)}>{modelName}</span><span style={{...txt(14, 20, CC.muted), marginLeft: 8.5}}>{modelSub}</span>
      </div>
      <div style={{position: 'absolute', left: CLUSTER_L, top: ROW_TOP, opacity: idle, visibility: idle > 0 ? 'visible' : 'hidden'}}>
        <div style={bx(0, 0, 32, 32)}><Glyph d={MICROPHONE} size={20} color={CC.primary} /></div>
        <div style={{position: 'absolute', left: 36, top: 0, width: 46.5, height: 32}}>
          <div style={bx(6, 6, 20, 20)}><Waveform /></div>
          <div style={bx(31, 10, 12, 12)}><Glyph d={CARET_DOWN} size={12} color={CC.muted} /></div>
        </div>
      </div>
      </div>
      </div>
      <div style={{...bx(SEND_L, ROW_TOP + extra, 32, 32), borderRadius: 8, opacity: send, background: hover > 0 ? CC.accentHover : CC.accent, transform: `scale(${1 - 0.06 * press})`}}>
        {busy ? <svg width={16} height={16} viewBox="0 0 16 16" style={{transform: `rotate(${spin}deg)`}}>
          <circle cx={8} cy={8} r={6.5} fill="none" stroke="rgba(255,255,255,0.3)" strokeWidth={1.5} />
          <path d="M8 1.5 A6.5 6.5 0 0 1 14.5 8" fill="none" stroke="#fff" strokeWidth={1.5} strokeLinecap="round" /></svg>
          : <Glyph d={ARROW_UP} size={20} color="#fff" />}
      </div>
    </div>
  </div>;
};
/** where the send button's centre sits inside the composer, in composer px */
export const SEND_CENTRE = {x: (SEND_L + 16) * S, y: (ROW_TOP + 16) * S};

/* ---- 3D world and camera poses ---- */
export type CamState = {cx: number; cy: number; d: number; ry: number; rx: number; cz: number};
export const World: React.FC<{c: CamState; vy: number; mask?: string; children: React.ReactNode; p?: number}> = ({c, vy, mask, children, p = 1400}) =>
  <AbsoluteFill style={{maskImage: mask, WebkitMaskImage: mask, perspective: p, perspectiveOrigin: `540px ${vy}px`}}>
    <div style={{position: 'absolute', left: 0, top: 0, transformStyle: 'preserve-3d', transformOrigin: '0 0',
      transform: `translate3d(540px, ${vy}px, ${c.d}px) rotateX(${c.rx}deg) rotateY(${c.ry}deg) translate3d(${-c.cx}px, ${-c.cy}px, ${-c.cz}px)`}}>
      {children}
    </div>
  </AbsoluteFill>;
/** a camera pose: centre (cx, cy), screen scale s of the z=0 plane, tilt */
export type Pose = {cx: number; cy: number; s: number; ry: number; rx: number};
export const PERSP = 1400;
export const dOf = (s: number) => PERSP * (1 - 1 / s);
export const mix = (a: Pose, b: Pose, t: number): Pose => ({cx: a.cx + (b.cx - a.cx) * t, cy: a.cy + (b.cy - a.cy) * t, s: a.s + (b.s - a.s) * t, ry: a.ry + (b.ry - a.ry) * t, rx: a.rx + (b.rx - a.rx) * t});
export const toCam = (p: Pose, cz = 0): CamState => ({cx: p.cx, cy: p.cy, d: dOf(p.s), ry: p.ry, rx: p.rx, cz});

/* ---- close-up box geometry and slide-across typing camera ---- */
/** box px to world px in the close-up: the composer's 16 px text lands at about 34 px on screen at camera scale 1 */
export const K4 = 34 / 16;
export const BOXW4 = 640 * K4, BOXH4 = 103 * K4;
/** typed character width in box px; assumes the source typeface, retune if the font changes */
export const CHAR_W = 8.1;
/** caret x (world, from the box's left edge) after n typed characters */
export const caret4 = (n: number) => (16 + CHAR_W * n) * K4;
export const SEND4 = {x: (SEND_CENTRE.x / S) * K4, y: (SEND_CENTRE.y / S) * K4};
/** the composer drawn at close-up size, top-left at the origin */
export const BigBox: React.FC<ComposerProps & {k?: number}> = ({k = K4, ...p}) =>
  <div style={{position: 'absolute', left: 0, top: 0, transform: `scale(${k / S})`, transformOrigin: '0 0'}}><Composer {...p} /></div>;

export const WHOLE4: Pose = {cx: BOXW4 / 2, cy: BOXH4 / 2, s: 0.6, ry: 6, rx: 4};
/** whole box, then in close on its left end, then a slide across with the cursor at one zoom until the send button is on screen */
export const slideCam4 = (f: number, o: {type0: number; send: number}): Pose => {
  const near = {cx: 430, cy: BOXH4 / 2, s: 1, ry: 2.5, rx: 2};
  const endX = SEND4.x - 260;
  const a = o.type0 + 2;
  if (f <= a) {
    const t = SMOOTH_IO(Math.max(0, f) / a), m = mix(WHOLE4, near, t);
    const xL0 = 540 - (BOXW4 / 2) * WHOLE4.s, xL = xL0 + (110 - xL0) * t;
    return {...m, cx: (540 - xL) / m.s};
  }
  const t = SMOOTH_IO(Math.min(1, (f - a) / (o.send - a)));
  return {...near, cx: near.cx + (endX - near.cx) * t, ry: near.ry - 1 * t};
};
/** characters typed at frame f, evenly from type0 to type1 */
export const typed4 = (f: number, text: string, type0: number, type1: number) => text.slice(0, Math.round(interpolate(f, [type0, type1], [0, text.length], CL)));

/** the side angle: full at the start, easing to straight-on by the send */
export const ANG_Y = 30, ANG_X = 7;
export const angled5 = (p: Pose, f: number, type0: number, send: number): Pose => {
  const a = type0 + 2;
  const u = f <= a ? 0 : SMOOTH_IO(Math.min(1, (f - a) / (send - a)));
  return {...p, ry: ANG_Y * (1 - u), rx: ANG_X * (1 - u)};
};

const MASK = 'linear-gradient(180deg, transparent 100px, #000 150px, #000 1170px, transparent 1225px)';
const VY = 660;
const hlEase = Easing.bezier(0.4, 0, 0.2, 1);
const upStyle = (t: number, dy: number): React.CSSProperties => ({opacity: t, transform: `translateY(${(1 - t) * dy}px)`});

/** the highlighted number with the rest of the answer on one line */
const AnswerLine: React.FC<{c: ChatCopy; hl: number; size: number; lh: number; weight: number; style: React.CSSProperties}> = ({c, hl, size, lh, weight, style}) =>
  <div style={{whiteSpace: 'nowrap', ...csans(size, weight), lineHeight: `${lh}px`, letterSpacing: '-0.012em', ...style}}>
    <span style={{position: 'relative', display: 'inline-block'}}>
      <span style={{position: 'absolute', left: -10, right: -10, top: 4, bottom: 1, background: '#fff', borderRadius: 9, transformOrigin: '0 50%', transform: `scaleX(${hl})`}} />
      <span style={{position: 'relative', color: hl > 0.55 ? '#111214' : CC.primary}}>{c.answerHighlight}</span>
    </span>{c.answerRest}
  </div>;
const ToolRow: React.FC<{c: ChatCopy; mark: number; size: number; gap: number; chev: number; style: React.CSSProperties}> = ({c, mark, size, gap, chev, style}) =>
  <div style={{display: 'flex', alignItems: 'center', gap, ...style}}>
    <ToolMark h={mark} src={c.toolLogo || undefined} /><span style={csans(size, 450, CC.muted)}>{c.toolLabel}</span>
    <svg width={chev} height={chev} viewBox="0 0 14 14"><path d="M5 3l4 4-4 4" fill="none" stroke={CC.muted} strokeWidth={1.8} strokeLinecap="round" /></svg>
  </div>;

/* ---- bare reply above the box (box-only shots) ---- */
const REPLY = {THINK: 110, ANS: 121, HL0: 136};
const ANS_X = 16 * K4, ANS_BOTTOM = -60;
const Reply: React.FC<{f: number; c: ChatCopy}> = ({f, c}) => {
  const {THINK, ANS, HL0} = REPLY;
  if (f < THINK) return null;
  const a1 = prog(f, ANS, ANS + 7, SNAP), a2 = prog(f, ANS + 3, ANS + 10, SNAP), a3 = prog(f, ANS + 6, ANS + 13, SNAP);
  const hl = prog(f, HL0, HL0 + 7, hlEase);
  return <div style={{position: 'absolute', left: ANS_X, top: ANS_BOTTOM, width: 740, transform: 'translateY(-100%)', display: 'flex', flexDirection: 'column', gap: 22}}>
    {f < ANS + 2 ? <AssistantMark s={50} spin={(f - THINK) * 14} /> : <>
      <ToolRow c={c} mark={28} size={30} gap={14} chev={18} style={upStyle(a1, 18)} />
      <AnswerLine c={c} hl={hl} size={54} lh={66} weight={640} style={upStyle(a2, 18)} />
      <div style={{...csans(34, 400), lineHeight: 1.4, ...upStyle(a3, 18)}}>{c.support}</div>
      <div style={upStyle(a3, 18)}><AssistantMark s={40} /></div>
    </>}
  </div>;
};

/** Just the prompt box: types, slides across to send, then slides up to the reply. `angled` starts it turned in 3D and eases it straight. */
export const BoxReplyScene: React.FC<{copy: ChatCopy; angled?: boolean}> = ({copy, angled = false}) => {
  const f = useCurrentFrame();
  const TYPE0 = 16, TYPE1 = 100, SEND = 106, MOVE0 = 108, MOVE1 = 134, LEN = 174;
  const sent = f >= SEND;
  const base = (g: number) => {
    const p = slideCam4(g, {type0: TYPE0, send: SEND});
    return angled ? angled5(p, g, TYPE0, SEND) : p;
  };
  const FINAL: Pose = {cx: 405, cy: -97, s: 1, ry: -1, rx: 2};
  let pose: Pose;
  if (f <= MOVE0) pose = base(f);
  else if (f <= MOVE1) pose = mix(base(MOVE0), FINAL, SMOOTH_IO((f - MOVE0) / (MOVE1 - MOVE0)));
  else { const t = (f - MOVE1) / (LEN - MOVE1); pose = {...FINAL, s: 1 + 0.012 * t, cy: FINAL.cy - 6 * t}; }
  return <AbsoluteFill>
    <World c={toCam(pose)} vy={VY} mask={MASK}>
      <Reply f={f} c={copy} />
      <BigBox frame={f} fps={FPS} text={sent ? '' : typed4(f, copy.prompt, TYPE0, TYPE1)} typeStart={TYPE0} sendAt={SEND} idleFrom={REPLY.ANS + 16}
        placeholder={sent ? `Reply to ${copy.assistant}...` : copy.placeholder} boxBg={BOX_FROST}
        tabs={copy.tabs} modelName={copy.modelName} modelSub={copy.modelSub} />
    </World>
  </AbsoluteFill>;
};

/* ---- chat window (window shots) ---- */
export const WW = 960, WH = 820, COL = 820, COLX = (WW - COL) / 2;
export const CK = COL / COMPOSER_W, COMP_H = COMPOSER_H * CK;
export const COMP_DOCK = WH - 28 - COMP_H;

/** the user's message and the assistant's answer, laid out in the chat column (window coords) */
const Turn: React.FC<{f: number; send: number; think: number; ans: number; hl0: number; c: ChatCopy}> = ({f, send, think, ans, hl0, c}) => {
  const bub = prog(f, send, send + 8, SNAP);
  const a1 = prog(f, ans, ans + 6, SNAP), a2 = prog(f, ans + 2, ans + 8, SNAP), a3 = prog(f, ans + 5, ans + 11, SNAP);
  const hl = prog(f, hl0, hl0 + 7, hlEase);
  if (f < send) return null;
  return <div style={{position: 'absolute', left: COLX, width: COL, top: 92, display: 'flex', flexDirection: 'column', gap: 24}}>
    <div style={{display: 'flex', justifyContent: 'flex-end', ...upStyle(bub, 16)}}>
      <div style={{maxWidth: 640, ...bubbleGlass, borderRadius: 24, padding: '16px 24px', ...csans(31, 400), lineHeight: 1.36}}>{c.prompt}</div></div>
    {f >= think && f < ans + 2 && <AssistantMark s={46} spin={(f - think) * 14} />}
    {f >= ans && <>
      <ToolRow c={c} mark={24} size={26} gap={12} chev={16} style={upStyle(a1, 16)} />
      <AnswerLine c={c} hl={hl} size={56} lh={68} weight={640} style={upStyle(a2, 16)} />
      <div style={{...csans(32, 400), lineHeight: 1.42, ...upStyle(a3, 16)}}>{c.support}</div>
      <div style={upStyle(a3, 16)}><AssistantMark s={38} /></div>
    </>}
  </div>;
};

const WinChat: React.FC<{f: number; c: ChatCopy}> = ({f, c}) => {
  const TYPE0 = 16, TYPE1 = 100, SEND = 106, OPEN0 = 108, OPEN1 = 130, THINK = 118, ANS = 126, HL0 = 138;
  const KB = K4 / (CK * S);
  const sent = f >= SEND;
  const open = prog(f, OPEN0, OPEN1, SMOOTH_IO);
  const k = KB + (1 - KB) * open;
  const bw = COL * k, bh = COMP_H * k;
  const L = COLX * (1 - open), T = COMP_DOCK * (1 - open);
  const R = (COLX + bw) * (1 - open) + WW * open, B = (COMP_DOCK + bh) * (1 - open) + WH * open;
  const content = prog(f, OPEN0 + 8, OPEN1 + 2, SMOOTH_IO);
  return <div style={{position: 'relative', width: WW, height: WH}}>
    {open > 0 && <div style={{position: 'absolute', left: L, top: T, width: R - L, height: B - T, borderRadius: 20 + 8 * open, overflow: 'hidden', ...frosted()}}>
      <div style={{position: 'absolute', left: -L, top: -T, width: WW, height: WH, opacity: content}}>
        <div style={{position: 'absolute', left: 0, right: 0, top: 20, textAlign: 'center', ...csans(22, 500, CC.secondary)}}>{c.windowTitle}</div>
        <div style={{position: 'absolute', left: 0, right: 0, top: 66, height: 1, background: CC.line}} />
      </div>
    </div>}
    <Turn f={f} send={SEND + 14} think={THINK} ans={ANS} hl0={HL0} c={c} />
    <div style={{position: 'absolute', left: COLX, top: COMP_DOCK}}>
      <div style={{transform: `scale(${CK * k})`, transformOrigin: '0 0'}}>
        <Composer frame={f} fps={FPS} text={sent ? '' : typed4(f, c.prompt, TYPE0, TYPE1)} typeStart={TYPE0} sendAt={SEND} idleFrom={ANS + 14}
          placeholder={sent ? `Reply to ${c.assistant}...` : c.placeholder} tabs={c.tabs} modelName={c.modelName} modelSub={c.modelSub}
          boxBg={`linear-gradient(160deg, rgba(255,255,255,${0.09 + 0.01 * open}) 0%, rgba(255,255,255,${0.035 + 0.015 * open}) 55%, rgba(255,255,255,${0.06 + 0.015 * open}) 100%), rgba(16,16,18,${0.78 * (1 - open)})`} />
      </div>
    </div>
  </div>;
};

/** The prompt box types and sends, then the chat window opens out around it and the answer lands. `angled` starts the box turned in 3D. */
export const WindowScene: React.FC<{copy: ChatCopy; angled?: boolean}> = ({copy, angled = false}) => {
  const f = useCurrentFrame();
  const TYPE0 = 16, SEND = 106, OPEN0 = 108, OPEN1 = 130, LEN = 174;
  const BX = COLX - WW / 2, BY = COMP_DOCK - WH / 2;
  const FINAL: Pose = {cx: 0, cy: 0, s: 1.0, ry: -1.5, rx: 2};
  const box = (g: number) => {
    const p0 = slideCam4(g, {type0: TYPE0, send: SEND});
    const p = angled ? angled5(p0, g, TYPE0, SEND) : p0;
    return {...p, cx: p.cx + BX, cy: p.cy + BY};
  };
  let pose: Pose;
  if (f <= OPEN0) pose = box(f);
  else if (f <= OPEN1 + 2) pose = mix(box(OPEN0), FINAL, SMOOTH_IO((f - OPEN0) / (OPEN1 + 2 - OPEN0)));
  else { const t = (f - OPEN1 - 2) / (LEN - OPEN1 - 2); pose = {...FINAL, s: FINAL.s + 0.012 * t, ry: FINAL.ry - 0.4 * t}; }
  return <AbsoluteFill>
    <World c={toCam(pose)} vy={VY} mask={MASK}>
      <div style={{position: 'absolute', left: 0, top: 0, transform: `translate3d(${-WW / 2}px, ${-WH / 2}px, 0px)`}}><WinChat f={f} c={copy} /></div>
    </World>
  </AbsoluteFill>;
};
