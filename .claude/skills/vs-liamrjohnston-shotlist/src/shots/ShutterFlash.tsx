// Hard cuts between full-frame clips on a beat, with a one-frame black blink between them like a camera shutter; it lands on a held clip and a two-line title rises.
import React from 'react';
import {AbsoluteFill, Easing, OffthreadVideo, Sequence, interpolate, useCurrentFrame} from 'remotion';
import {Stage, LayoutKey} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {CL} from '../kit/easing';
import {DEMO, resolveSrc} from '../kit/assets';
import {TITLE, SH} from '../kit/text';
import type {ShotEntry} from '../kit/shot';

export type ShutterFlashProps = {
  /** eleven portrait (9:16) clips: ten flash clips in order, then the clip that holds to the end */
  clips: string[];
  /** two title lines; the second sits in the white bar */
  words: [string, string];
  background?: BackgroundLook;
  /** optional presenter video shown full frame until the first cut */
  presenter?: string;
};

const LEN = 180;
// black blink on these frames; clip i shows from cuts[i] + 1 (+2 on the first and landing cut)
const CUTS = [9, 17, 24, 30, 38, 46, 55, 64, 73, 82, 90];
const WORDS = {hlLine: 1, at: 102, hlAt: 116, size: 118, top: 250};

const isBlink = (f: number) => CUTS.some((c, i) => f === c || ((i === 0 || i === CUTS.length - 1) && f === c + 1));

const EOUT = Easing.bezier(0.16, 1, 0.3, 1);
const Clip: React.FC<{src: string; at: number; dur: number; f: number; hold?: boolean}> = ({src, at, dur, f, hold}) => {
  const t = f - at;
  const s = hold ? 1.06 - 0.06 * EOUT(Math.min(1, t / 8)) + 0.03 * Math.max(0, t - 8) / 90 : 1.08 - 0.08 * EOUT(Math.min(1, t / 5));
  return <Sequence from={at} durationInFrames={dur} layout="none">
    <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}>
      <AbsoluteFill style={{transform: `scale(${s})`}}>
        <OffthreadVideo src={resolveSrc(src)} muted style={{width: 1080, height: 1920, objectFit: 'cover'}} />
      </AbsoluteFill>
    </AbsoluteFill>
  </Sequence>;
};

const Words: React.FC<{f: number; lines: [string, string]}> = ({f, lines}) => {
  const w = WORDS; if (f < w.at) return null;
  return <div style={{position: 'absolute', left: 0, width: 1080, top: w.top, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 14}}>
    {lines.map((line, i) => {
      const k = EOUT(interpolate(f, [w.at + i * 4, w.at + i * 4 + 12], [0, 1], CL));
      const hl = i === w.hlLine ? interpolate(f, [w.hlAt, w.hlAt + 7], [0, 1], {...CL, easing: Easing.out(Easing.cubic)}) : 0;
      return <div key={i} style={{clipPath: 'inset(-20px -40px -6px -40px)'}}>
        <div style={{...TITLE, fontSize: w.size, color: '#fff', whiteSpace: 'nowrap', transform: `translateY(${(1 - k) * 115}%)`,
          position: 'relative', padding: '0 .14em'}}>
          <span style={{position: 'relative', textShadow: SH}}>{line}</span>
          {i === w.hlLine && <>
            <span style={{position: 'absolute', inset: '-0.02em 0 0.02em 0', background: '#fff', borderRadius: 8, transformOrigin: '0 50%', transform: `scaleX(${hl})`}} />
            <span style={{position: 'absolute', left: 0, top: 0, padding: '0 .14em', color: '#111214', clipPath: `inset(0 ${(1 - hl) * 100}% 0 0)`}}>{line}</span>
          </>}
        </div>
      </div>;
    })}
  </div>;
};

const Scene: React.FC<{clips: string[]; words: [string, string]}> = ({clips, words}) => {
  const f = useCurrentFrame();
  const last = CUTS[CUTS.length - 1];
  const hold = clips[(CUTS.length - 1) % clips.length];
  return <AbsoluteFill>
    {f >= CUTS[0] && <AbsoluteFill style={{background: '#070708'}} />}
    {CUTS.slice(0, -1).map((c, i) => <Clip key={i} src={clips[i % clips.length]} at={c + 1} dur={CUTS[i + 1] - c} f={f} />)}
    <Clip src={hold} at={last + 1} dur={LEN - last} f={f} hold />
    {isBlink(f) && <AbsoluteFill style={{background: '#000'}} />}
    <Words f={f} lines={words} />
  </AbsoluteFill>;
};

const KEYS: LayoutKey[] = [{at: 0, mode: 'full'}, {at: CUTS[0], mode: 'out', dur: 1}];

export const ShutterFlash: React.FC<ShutterFlashProps> = ({clips, words, background, presenter}) => (
  <Stage keys={KEYS} background={background} presenter={presenter} front={<Scene clips={clips} words={words} />} />
);

export const ShutterFlashShot: ShotEntry<ShutterFlashProps> = {
  id: 'ShutterFlash', component: ShutterFlash, durationInFrames: LEN,
  defaultProps: {clips: DEMO.clips.slice(0, 11), words: ['GET IN', 'FIRST'], background: 'shimmer'},
};
