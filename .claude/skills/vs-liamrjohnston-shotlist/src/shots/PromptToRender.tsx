// A prompt box types one line while the camera slides across it, the button is pressed, and the result rises above and pushes to fill the frame.
import React from 'react';
import {AbsoluteFill, Easing, OffthreadVideo, Sequence, interpolate, useCurrentFrame} from 'remotion';
import {Stage, LayoutKey} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {resolveSrc, DEMO} from '../kit/assets';
import {UI_FAMILY} from '../kit/fonts';
import type {ShotEntry} from '../kit/shot';

export type PromptToRenderProps = {
  /** the line typed into the box */
  prompt: string;
  /** hint shown while the box is empty */
  placeholder: string;
  /** four chips under the prompt (option, length, aspect, sound) */
  chips: string[];
  /** label on the main button */
  generateLabel: string;
  /** 9:16 result clip (path in the public folder or URL) */
  result: string;
  background?: BackgroundLook;
  /** optional presenter video drawn in the framed panel under the graphic */
  presenter?: string;
};

const LEN = 190;
const CFG = {
  type0: 18, type1: 52,
  curIn: 50, press: 64,
  rise0: 66, develop0: 70, develop1: 92, push0: 90, push1: 110,
  outAt: 92,
};

// the box (1x px)
const BW = 678, BH = 116, BR = 16;
const TX = 66, TY = 21;                          // prompt text left / top
const CH = 7.92;                                  // average advance per prompt character at 16 px; retune if the font changes
const GEN = {x: 547, y: 25, w: 118, h: 78};       // main button
const K = 2.5;                                    // close-up: 1x box px to world px
const CARD = {w: 260, h: 462, gap: 26};           // the result, 9:16, centred above the box
const INK = '#131517', MUTED = '#898A8B';
const ui = (size: number, w: number, color: string): React.CSSProperties => ({fontFamily: UI_FAMILY, fontSize: size, fontWeight: w, color, letterSpacing: '-0.01em', whiteSpace: 'pre', lineHeight: 1});

const ICON: Record<string, React.ReactNode> = {
  clock: <svg width={16} height={16} viewBox="0 0 24 24" fill="none"><path d="M12 7.75V12L14.75 14.75M21.25 12C21.25 17.1086 17.1086 21.25 12 21.25C6.89137 21.25 2.75 17.1086 2.75 12C2.75 6.89137 6.89137 2.75 12 2.75C17.1086 2.75 21.25 6.89137 21.25 12Z" stroke="#fff" strokeWidth={1.5} strokeLinecap="round" strokeLinejoin="round" /></svg>,
  aspect: <svg width={16} height={16} viewBox="0 0 16 16" fill="none"><rect x={4.6} y={1.8} width={6.8} height={12.4} rx={1.6} stroke="#fff" strokeWidth={1.2} /></svg>,
  sound: <svg width={16} height={16} viewBox="0 0 24 24" fill="none"><path d="M4 9.5h3.2L12 5.5v13l-4.8-4H4z" fill="#9a9b9c" /><path d="M15.5 9a4.2 4.2 0 0 1 0 6M18 6.8a7.4 7.4 0 0 1 0 10.4" stroke="#9a9b9c" strokeWidth={1.5} strokeLinecap="round" /></svg>,
  plus: <svg width={16} height={16} viewBox="0 0 24 24" fill="none"><path d="M12 3.75V12M12 12V20.25M12 12H3.75M12 12H20.25" stroke="#fff" strokeWidth={1.5} strokeLinecap="round" strokeLinejoin="round" /></svg>,
  mark: <svg width={14} height={14} viewBox="0 0 24 24"><rect x={3} y={3} width={18} height={18} rx={6} fill="#fff" /></svg>,
};
const chipIcon = (i: number) => (i === 0 ? ICON.mark : i === 1 ? ICON.clock : i === 2 ? ICON.aspect : i === 3 ? ICON.sound : null);

const Box: React.FC<{text: string; placeholder: string; chips: string[]; label: string; caret: boolean; press: number}> = ({text, placeholder, chips, label, caret, press}) => (
  <div style={{position: 'absolute', left: 0, top: 0, width: BW, height: BH, borderRadius: BR, overflow: 'visible',
    background: 'linear-gradient(164.5deg, rgba(120,126,134,.12), rgba(200,204,208,.06)), #17191b',
    boxShadow: 'inset 0 0 0 1px rgba(255,255,255,.055), 0 18px 50px rgba(0,0,0,.55)'}}>
    {/* upload button */}
    <div style={{position: 'absolute', left: 20, top: 16, width: 32, height: 32, borderRadius: 10, background: 'rgba(255,255,255,.05)', boxShadow: 'inset 0 0 0 1px rgba(217,217,217,.04)',
      display: 'flex', alignItems: 'center', justifyContent: 'center'}}>{ICON.plus}</div>
    {/* the prompt line */}
    <div style={{position: 'absolute', left: TX, top: TY, ...ui(16, 400, text ? '#fff' : MUTED)}}>
      {text || placeholder}
      {caret && <span style={{display: 'inline-block', width: 1.4, height: 19, marginLeft: 1, verticalAlign: -4, background: '#fff'}} />}
    </div>
    {/* chips */}
    <div style={{position: 'absolute', left: 20, top: 72, display: 'flex', gap: 6}}>
      {chips.map((c, i) => <div key={i} style={{height: 32, borderRadius: 8, background: 'rgba(255,255,255,.05)', padding: '0 10px', display: 'flex', alignItems: 'center', gap: 6}}>
        {chipIcon(i)}<span style={ui(12, 700, '#fff')}>{c}</span></div>)}
    </div>
    {/* main button */}
    <div style={{position: 'absolute', left: GEN.x, top: GEN.y, width: GEN.w, height: GEN.h, borderRadius: 12, background: '#D1FE17', overflow: 'hidden',
      transform: `scale(${1 - 0.05 * press})`, boxShadow: '0 10px 34px rgba(0,0,0,.15), 0 4px 12px rgba(0,0,0,.3), 0 1px 2px rgba(0,0,0,.49), inset 0 0 0 1px rgba(217,217,217,.04)'}}>
      <div style={{position: 'absolute', inset: 2.5, borderRadius: 10.5, background: 'radial-gradient(120% 80% at 18% 120%, rgba(255,195,28,.55), rgba(255,195,28,0) 62%), linear-gradient(180deg, rgba(255,255,255,.32), rgba(255,255,255,0) 52%)'}} />
      <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: UI_FAMILY, fontSize: 12, fontWeight: 700,
        letterSpacing: '-0.48px', color: INK, textTransform: 'uppercase'}}>{label}</div>
    </div>
  </div>
);

const Cursor: React.FC<{x: number; y: number; press: number; op: number}> = ({x, y, press, op}) => op <= 0 ? null :
  <svg width={26} height={26} viewBox="0 0 28 28" style={{position: 'absolute', left: x - 9 * 26 / 28, top: y - 5 * 26 / 28, opacity: op, transform: `scale(${1 - press * 0.14})`,
    transformOrigin: '8px 5px', filter: 'drop-shadow(0 3px 6px rgba(0,0,0,0.55))'}}>
    <path d="M9 5 L9 23 L13.2 19 L16 25.5 L19 24.2 L16.2 17.8 L22 17.8 Z" fill="#fff" stroke="#000" strokeWidth={1.3} strokeLinejoin="round" /></svg>;

// camera (box 1x coords; the screen point vy shows (cx, cy) at scale s*K)
type Pose = {cx: number; cy: number; s: number; vy: number; ry: number; rx: number};
const SMOOTH = Easing.bezier(0.45, 0, 0.25, 1), EIO = Easing.bezier(0.6, 0, 0.2, 1), EOUT = Easing.bezier(0.16, 1, 0.3, 1);
const CL = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const mix = (a: Pose, b: Pose, k: number): Pose => ({cx: a.cx + (b.cx - a.cx) * k, cy: a.cy + (b.cy - a.cy) * k, s: a.s + (b.s - a.s) * k, vy: a.vy + (b.vy - a.vy) * k, ry: a.ry + (b.ry - a.ry) * k, rx: a.rx + (b.rx - a.rx) * k});
const caretX = (n: number) => TX + CH * n;
const WHOLE: Pose = {cx: BW / 2, cy: BH / 2, s: 0.47, vy: 640, ry: 7, rx: 5};
const NEAR: Pose = {cx: 430 / K, cy: BH / 2, s: 1, vy: 640, ry: 2.5, rx: 2};          // box left edge at screen x 110
const TYPED: Pose = {...NEAR, cx: TX + 400 / K};                                     // whole prompt on screen
const ATGEN: Pose = {...NEAR, cx: GEN.x + GEN.w / 2 - 230 / K, ry: 1.5};               // button centre at screen x about 770
const CARDC = {x: BW / 2, y: -CARD.gap - CARD.h / 2};
const ATCARD: Pose = {cx: CARDC.x, cy: CARDC.y + 40, s: 0.5, vy: 610, ry: 0, rx: 0};
const FILL: Pose = {cx: CARDC.x, cy: CARDC.y, s: 1920 / (CARD.h * K), vy: 960, ry: 0, rx: 0};   // the card exactly fills 1080 x 1920
const cam = (f: number): Pose => {
  const C = CFG;
  if (f <= C.type0) return mix(WHOLE, NEAR, SMOOTH(Math.max(0, (f - 4) / (C.type0 - 4))));
  if (f <= C.type1) return mix(NEAR, TYPED, Easing.bezier(0.3, 0, 0.7, 1)((f - C.type0) / (C.type1 - C.type0)));   // slides with the caret, one line, never cut
  if (f <= C.type1 + 2) return TYPED;
  const end = TYPED;
  if (f <= C.press) return mix(end, ATGEN, SMOOTH((f - C.type1 - 2) / (C.press - C.type1 - 4)));                     // slide on to the button, same zoom
  if (f <= C.push0) return mix(ATGEN, ATCARD, EIO(Math.min(1, (f - C.rise0) / (C.push0 - 2 - C.rise0))));
  if (f <= C.push1) return mix(ATCARD, FILL, EIO((f - C.push0) / (C.push1 - C.push0)));
  return FILL;
};

const Scene: React.FC<{prompt: string; placeholder: string; chips: string[]; label: string; result: string}> = ({prompt, placeholder, chips, label, result}) => {
  const f = useCurrentFrame();
  const C = CFG; const c = cam(f);
  const n = Math.round(interpolate(f, [C.type0, C.type1], [0, prompt.length], CL));
  const text = f < C.type0 ? '' : prompt.slice(0, n);
  const press = interpolate(f, [C.press - 2, C.press, C.press + 4], [0, 1, 0], CL);
  const enter = EOUT(Math.min(1, f / 12));
  // cursor: comes in under the end of the prompt, glides to the button, presses, leaves
  const g = SMOOTH(Math.max(0, Math.min(1, (f - C.curIn) / (C.press - 2 - C.curIn))));
  const cx0 = caretX(prompt.length) + 30, cy0 = 92, cx1 = GEN.x + GEN.w * 0.55, cy1 = GEN.y + GEN.h * 0.58;
  const curOp = interpolate(f, [C.curIn, C.curIn + 3, C.press + 6, C.press + 10], [0, 1, 1, 0], CL);
  // result card: rises in, develops left to right behind a progress line; corners square off as it fills the frame
  const rise = EOUT(Math.max(0, Math.min(1, (f - C.rise0) / 12)));
  const dev = interpolate(f, [C.develop0, C.develop1], [0, 1], {...CL, easing: Easing.bezier(0.3, 0, 0.3, 1)});
  const fill = EIO(Math.max(0, Math.min(1, (f - C.push0) / (C.push1 - C.push0))));
  const boxOp = 1 - interpolate(f, [C.rise0 + 1, C.rise0 + 8], [0, 1], CL);   // the box leaves as the camera rises
  // the graphic stays above the panel until the push (mask bottom follows the panel moving out)
  const bot = interpolate(f, [C.outAt, C.outAt + 14], [990, 2100], {...CL, easing: EIO});
  const mask = `linear-gradient(180deg, #000 0px, #000 ${bot - 14}px, transparent ${bot + 10}px)`;
  const sc = c.s * K * (f > C.push1 ? 1 + 0.03 * (f - C.push1) / (LEN - C.push1) : 1);
  return <AbsoluteFill style={{maskImage: mask, WebkitMaskImage: mask}}>
    <AbsoluteFill style={{perspective: 1700, perspectiveOrigin: `540px ${c.vy}px`}}>
      <div style={{position: 'absolute', left: 0, top: 0, transformOrigin: '0 0', opacity: interpolate(f, [0, 5], [0, 1], CL),
        transform: `translate(540px, ${c.vy + 60 * (1 - enter)}px) rotateX(${c.rx + 8 * (1 - enter)}deg) rotateY(${c.ry}deg) scale(${sc}) translate(${-c.cx}px, ${-c.cy}px)`}}>
        <div style={{opacity: boxOp}}>
          <Box text={text} placeholder={placeholder} chips={chips} label={label} caret={f >= C.type0 && f < C.press + 2} press={press} />
          <Cursor x={cx0 + (cx1 - cx0) * g} y={cy0 + (cy1 - cy0) * g} press={press} op={curOp} />
        </div>
        {f >= C.rise0 && <div style={{position: 'absolute', left: CARDC.x - CARD.w / 2, top: CARDC.y - CARD.h / 2 + 18 * (1 - rise), width: CARD.w, height: CARD.h,
          borderRadius: 12 * (1 - fill), overflow: 'hidden', background: '#17191b', opacity: rise, boxShadow: `0 18px 50px rgba(0,0,0,${0.55 * (1 - fill)})`}}>
          <div style={{position: 'absolute', inset: 0, clipPath: `inset(0px ${(1 - dev) * 100}% 0px 0px)`}}>
            <Sequence from={C.develop0} layout="none">
              <OffthreadVideo src={resolveSrc(result)} muted style={{width: '100%', height: '100%', objectFit: 'cover'}} />
            </Sequence>
          </div>
          {dev < 1 && <div style={{position: 'absolute', left: `${dev * 100}%`, top: 0, bottom: 0, width: 1.2, background: '#fff', opacity: dev > 0 ? 1 : 0}} />}
          <div style={{position: 'absolute', left: 0, bottom: 0, height: 2.4, width: `${dev * 100}%`, background: '#fff', opacity: 1 - interpolate(f, [C.develop1, C.develop1 + 6], [0, 1], CL)}} />
          <div style={{position: 'absolute', inset: 0, borderRadius: 12 * (1 - fill), boxShadow: `inset 0 0 0 1px rgba(255,255,255,${0.07 * (1 - fill)})`}} />
        </div>}
      </div>
    </AbsoluteFill>
  </AbsoluteFill>;
};

const KEYS: LayoutKey[] = [{at: 0, mode: 'big'}, {at: CFG.outAt, mode: 'out', dur: 14}];

export const PromptToRender: React.FC<PromptToRenderProps> = ({prompt, placeholder, chips, generateLabel, result, background, presenter}) => (
  <Stage keys={KEYS} background={background} presenter={presenter}
    behind={<Scene prompt={prompt} placeholder={placeholder} chips={chips} label={generateLabel} result={result} />} />
);

export const PromptToRenderShot: ShotEntry<PromptToRenderProps> = {
  id: 'PromptToRender', component: PromptToRender, durationInFrames: LEN,
  defaultProps: {prompt: 'Make a short ad for a sneaker', placeholder: 'Describe any visual idea. We will generate a video.', chips: ['Model A', '4s', '9:16', 'On'],
    generateLabel: 'Generate', result: DEMO.clips[0], background: 'shimmer'},
};
