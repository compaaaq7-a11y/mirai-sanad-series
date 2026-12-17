// A tilted timeline of three clips: the playhead travels along it, each clip lifts into a big preview with its name above, then the camera pulls back over the track.
import React from 'react';
import {AbsoluteFill, Easing, Freeze, OffthreadVideo, Sequence, interpolate, useCurrentFrame} from 'remotion';
import {Stage, LayoutKey} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {resolveSrc, DEMO} from '../kit/assets';
import {TITLE, SH} from '../kit/text';
import type {ShotEntry} from '../kit/shot';

export type TimelineScrubProps = {
  /** three clips: the name shown above the preview (highlighted word, optional word after) and whether the preview is 9:16 */
  clips: {src: string; hl: string; post?: string; tall?: boolean}[];
  background?: BackgroundLook;
  /** optional presenter video drawn in the framed panel under the graphic */
  presenter?: string;
};

const LEN = 158;
type E = (t: number) => number;
const LIN: E = (t) => t;
const SCRUB = Easing.bezier(0.6, 0, 0.3, 1);
// per clip: frame shown on the track block, frame the clip lifts into the preview, playback speed
const THUMB = [40, 30, 16], LIFT = [4, 42, 84], RATE = [1, 1, 0.6];
// playhead along the track in clip units (0..3)
const HEAD: [number, number, E?][] = [[0, -0.12], [6, 0.03, SCRUB], [38, 0.84], [46, 1.04, SCRUB], [82, 1.84], [90, 2.04, SCRUB], [158, 2.92]];
const PULL = [114, 150];             // the camera pulls back along the track

const EOUT = Easing.bezier(0.16, 1, 0.3, 1);
const EIO = Easing.bezier(0.45, 0, 0.25, 1);
const CL = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const prog = (f: number, a: number, d: number, e: E = EOUT) => e(Math.max(0, Math.min(1, (f - a) / d)));
const kf = (f: number, ks: [number, number, E?][]) => {
  if (f <= ks[0][0]) return ks[0][1];
  for (let i = 1; i < ks.length; i++) { const [f1, v1, e] = ks[i]; const [f0, v0] = ks[i - 1]; if (f <= f1) return v0 + (v1 - v0) * (e ?? LIN)((f - f0) / (f1 - f0)); }
  return ks[ks.length - 1][1];
};
// layout (screen px)
const PC = {x: 540, y: 680};                       // preview centre
const WIDE = {w: 980, h: 551}, TALL = {w: 405, h: 720};
const NS = 68, NLH = Math.round(NS * 1.04), NGAP = 28; // the name title: size, line box, gap above the preview

/** the clip's name in the title style, standing above the preview card */
const Name: React.FC<{f: number; at: number; out: number; top: number; N: {hl: string; post?: string}}> = ({f, at, out, top, N}) => {
  if (f < at) return null;
  const k = prog(f, at, 12); const hl = prog(f, at + 5, 7, Easing.out(Easing.cubic)); const o = 1 - prog(f, out, 6, LIN);
  if (o <= 0) return null;
  return <div style={{position: 'absolute', left: 0, width: 1080, top, height: NLH, display: 'flex', justifyContent: 'center', clipPath: 'inset(-20px -40px 0px -40px)', opacity: o}}>
    <div style={{...TITLE, fontSize: NS, lineHeight: `${NLH}px`, height: NLH, color: '#fff', textShadow: SH, whiteSpace: 'nowrap', transform: `translateY(${(1 - k) * 115}%)`}}>
      <span style={{position: 'relative', display: 'inline-block', height: NLH, padding: '0 .14em', verticalAlign: 'top'}}>
        <span style={{position: 'absolute', inset: 0, background: '#fff', borderRadius: 8, transformOrigin: '0 50%', transform: `scaleX(${hl})`}} />
        <span style={{position: 'relative', color: hl > 0.5 ? '#111214' : '#fff', textShadow: hl > 0.5 ? 'none' : SH}}>{N.hl}</span>
      </span>
      {N.post ? ' ' + N.post : ''}
    </div>
  </div>;
};
const TY = 1290;                                   // track centre on screen
const BW = 740, BH = 390, BG = 18;                 // track blocks (world px)
const SRC = {x: 540 - 190, y: 1160, w: 380, h: 214}; // where a lifted clip leaves the track (on screen, under the playhead)

const Thumb: React.FC<{src: string; vf: number}> = ({src, vf}) => (
  <Freeze frame={Math.max(0, Math.round(vf))}>
    <OffthreadVideo src={resolveSrc(src)} muted style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover'}} />
  </Freeze>
);

const Scene: React.FC<TimelineScrubProps> = ({clips}) => {
  const f = useCurrentFrame();
  const n = clips.length;
  const ph = kf(f, HEAD);
  const cur = Math.max(0, Math.min(n - 1, Math.floor(ph)));
  const pull = prog(f, PULL[0], PULL[1] - PULL[0], EIO);
  const enter = prog(f, 0, 16);
  // track: laid back, slides under the playhead; pulls back (smaller) at the end so all three show
  const ts = (1 - 0.42 * pull) * (0.96 + 0.04 * enter);
  const phX = ph * (BW + BG);
  const trackRx = 58 - 6 * pull, trackRz = kf(f, [[0, -5], [LEN, -2]]);
  // the preview card camera: a slow turn and push
  const pry = kf(f, [[0, 8], [LEN, -5]]), ps = 0.97 + 0.05 * f / LEN;
  return <AbsoluteFill style={{opacity: interpolate(f, [0, 5], [0, 1], CL)}}>
    {/* the track in 3D */}
    <AbsoluteFill style={{perspective: 1100, perspectiveOrigin: `540px ${TY - 260}px`}}>
      <div style={{position: 'absolute', left: 540, top: TY + 40 * (1 - enter), width: 0, height: 0, transformStyle: 'preserve-3d',
        transform: `rotateX(${trackRx}deg) rotateZ(${trackRz}deg) scale(${ts}) translateX(${-phX}px)`}}>
        {/* ruler */}
        <svg width={n * (BW + BG) + 400} height={70} style={{position: 'absolute', left: -200, top: -BH / 2 - 90, overflow: 'visible'}}>
          {Array.from({length: Math.round((n * (BW + BG) + 400) / 40) + 1}, (_, i) => { const x = i * 40; const big = i % 8 === 0, mid = i % 4 === 0;
            return <line key={i} x1={x} x2={x} y1={big ? 4 : mid ? 26 : 40} y2={64} stroke={`rgba(255,255,255,${big ? 0.55 : 0.28})`} strokeWidth={big ? 5 : 3} />; })}
        </svg>
        {/* the clips */}
        {clips.map((c, i) => {
          const sel = cur === i; const x = i * (BW + BG);
          return <div key={i} style={{position: 'absolute', left: x, top: -BH / 2, width: BW, height: BH, borderRadius: 22, overflow: 'hidden', background: '#16161a',
            boxShadow: '0 30px 60px rgba(0,0,0,.6)'}}>
            <Thumb src={c.src} vf={THUMB[i]} />
            <div style={{position: 'absolute', inset: 0, background: `rgba(4,4,5,${sel ? 0.1 : 0.5})`}} />
            <div style={{position: 'absolute', inset: 0, borderRadius: 22, border: `${sel ? 7 : 3}px solid rgba(255,255,255,${sel ? 0.95 : 0.2})`, boxSizing: 'border-box'}} />
          </div>;
        })}
        {/* the playhead, standing on the track at the camera's centre */}
        <div style={{position: 'absolute', left: phX - 4, top: -BH / 2 - 110, width: 8, height: BH + 140, background: '#fff', borderRadius: 4, boxShadow: '0 0 0 2px rgba(0,0,0,.3)'}} />
        <svg width={64} height={56} style={{position: 'absolute', left: phX - 32, top: -BH / 2 - 150}}>
          <path d="M4 4 H60 V28 L32 52 L4 28 Z" fill="#fff" stroke="rgba(0,0,0,.35)" strokeWidth={2} strokeLinejoin="round" /></svg>
      </div>
    </AbsoluteFill>
    {/* the preview: each clip lifts off the track and flies up into it */}
    <AbsoluteFill style={{perspective: 1700, perspectiveOrigin: `${PC.x}px ${PC.y}px`}}>
      {clips.map((c, i) => {
        const lift = LIFT[i], nextLift = LIFT[i + 1];
        if (f < lift) return null;
        const k = prog(f, lift, 16, EOUT);
        const gone = nextLift !== undefined && i + 1 < n ? prog(f, nextLift + 4, 12, EIO) : 0;
        if (gone >= 1) return null;
        const Dm = c.tall ? TALL : WIDE;
        const x = SRC.x + (PC.x - Dm.w / 2 - SRC.x) * k, y = SRC.y + (PC.y - Dm.h / 2 - SRC.y) * k;
        const w = SRC.w + (Dm.w - SRC.w) * k, h = SRC.h + (Dm.h - SRC.h) * k;
        const lrx = 52 * (1 - k);
        const back = 1 - 0.08 * gone;
        return <div key={i} style={{position: 'absolute', left: x, top: y, width: w, height: h, opacity: 1 - gone,
          transformOrigin: '50% 50%', transform: `rotateX(${lrx}deg) rotateY(${pry * k}deg) scale(${ps * back})`}}>
          <div style={{position: 'absolute', inset: 0, borderRadius: 28, overflow: 'hidden', background: '#0b0b0d', boxShadow: `0 40px 110px rgba(0,0,0,${0.65 * k})`}}>
            <Sequence from={lift} layout="none">
              <OffthreadVideo src={resolveSrc(c.src)} muted playbackRate={RATE[i] ?? 1}
                style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover'}} />
            </Sequence>
            <div style={{position: 'absolute', inset: 0, borderRadius: 28, border: '4px solid rgba(255,255,255,.3)', boxSizing: 'border-box'}} />
          </div>
        </div>;
      })}
    </AbsoluteFill>
    {/* each clip's name, above the preview: in once the card lands, out as the next clip lifts */}
    <AbsoluteFill>
      {clips.map((c, i) => {
        const Dm = c.tall ? TALL : WIDE;
        return <Name key={i} f={f} at={LIFT[i] + 9} out={i + 1 < n ? LIFT[i + 1] : LEN + 10} top={PC.y - Dm.h / 2 - NGAP - NLH} N={c} />;
      })}
    </AbsoluteFill>
  </AbsoluteFill>;
};

const KEYS: LayoutKey[] = [{at: 0, mode: 'out'}];

export const TimelineScrub: React.FC<TimelineScrubProps> = (p) => (
  <Stage keys={KEYS} background={p.background} presenter={p.presenter} behind={<Scene {...p} />} />
);

export const TimelineScrubShot: ShotEntry<TimelineScrubProps> = {
  id: 'TimelineScrub', component: TimelineScrub, durationInFrames: LEN,
  defaultProps: {
    clips: [{src: DEMO.clips[5], hl: 'CINEMATIC'}, {src: DEMO.clips[6], hl: 'UGC', post: 'DEMO', tall: true}, {src: DEMO.clips[7], hl: 'PRODUCT', post: 'AD'}],
    background: 'shimmer',
  },
};
