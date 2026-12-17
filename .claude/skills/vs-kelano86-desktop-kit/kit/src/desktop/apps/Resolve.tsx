// DaVinci Resolve's Edit page: interface toolbar, media pool, the timeline viewer, inspector, the
// timeline with video and audio tracks, and the page bar. The playhead moves on keys (timeline
// seconds); the viewer shows whichever clip sits under it.
import React from 'react';
import { Img, useCurrentFrame } from 'remotion';
import { AppMark } from '../icons';
import { asset, SANS } from '../theme';
import { rng, track, type Key } from '../time';
import { Window, type WindowProps } from '../Window';

const R = {
  bg: '#1B1B1F',
  panel: '#26262B',
  header: '#2E2E34',
  text: '#D2D2D6',
  dim: '#8E8E96',
  faint: '#5E5E66',
  line: '#111114',
  video: '#2F5D8C',
  videoTop: '#3E77B0',
  audio: '#2E7A5B',
  audioTop: '#3C9670',
  head: '#E5484D',
  orange: '#F0A030',
};

export type ResolveClip = { track: 'V1' | 'V2' | 'A1' | 'A2'; start: number; len: number; name: string; src?: string };

export type ResolveProps = Omit<WindowProps, 'titlebar' | 'children' | 'title'> & {
  project?: string;
  clips?: ResolveClip[];
  /** Playhead in timeline seconds, by video frame. */
  playhead?: Key<number>[];
  /** Seconds the timeline shows across its width. */
  span?: number;
  pool?: { name: string; src: string }[];
};

const CLIP = (i: number) => asset(`media/clip${i}.jpg`);

export const DEFAULT_CLIPS: ResolveClip[] = [
  { track: 'V1', start: 0, len: 6.2, name: 'A-cam_intro.mov', src: CLIP(0) },
  { track: 'V1', start: 6.2, len: 4.6, name: 'screen_build.mov', src: CLIP(1) },
  { track: 'V1', start: 10.8, len: 7.4, name: 'A-cam_explain.mov', src: CLIP(2) },
  { track: 'V1', start: 18.2, len: 5.8, name: 'coupe_turntable.mov', src: CLIP(3) },
  { track: 'V2', start: 3.1, len: 2.6, name: 'Title', src: undefined },
  { track: 'V2', start: 12.4, len: 3.3, name: 'lower_third.mov', src: undefined },
  { track: 'A1', start: 0, len: 24, name: 'VO_master.wav' },
  { track: 'A2', start: 0.6, len: 22.4, name: 'music_bed.wav' },
];

const tc = (sec: number) => {
  const fr = Math.max(0, Math.round(sec * 30));
  const p = (n: number) => String(n).padStart(2, '0');
  return `01:${p(Math.floor(fr / 1800) % 60)}:${p(Math.floor(fr / 30) % 60)}:${p(fr % 30)}`;
};

const PAGES = ['Media', 'Cut', 'Edit', 'Fusion', 'Color', 'Fairlight', 'Deliver'];

const PageIcon: React.FC<{ i: number; on: boolean }> = ({ i, on }) => {
  const c = on ? '#F2F2F2' : '#7D7D86';
  const s = { fill: 'none', stroke: c, strokeWidth: 1.6, strokeLinejoin: 'round' as const };
  return (
    <svg width={22} height={22} viewBox="0 0 22 22">
      {i === 0 ? <><rect x={3} y={5} width={16} height={12} rx={1.5} {...s} /><path d="M3 9 H19" {...s} /></> : null}
      {i === 1 ? <><path d="M5 4 L17 18 M17 4 L5 18" {...s} /><circle cx={5} cy={4} r={2} {...s} /><circle cx={17} cy={4} r={2} {...s} /></> : null}
      {i === 2 ? <><rect x={3} y={6} width={7} height={4} rx={1} fill={c} /><rect x={11} y={6} width={8} height={4} rx={1} {...s} /><rect x={6} y={12} width={11} height={4} rx={1} fill={c} /></> : null}
      {i === 3 ? <><circle cx={7} cy={11} r={3} {...s} /><circle cx={15} cy={6} r={2.5} {...s} /><circle cx={15} cy={16} r={2.5} {...s} /><path d="M10 10 L13 7 M10 12 L13 15" {...s} /></> : null}
      {i === 4 ? <><circle cx={8} cy={9} r={4.5} {...s} /><circle cx={14} cy={9} r={4.5} {...s} /><circle cx={11} cy={14} r={4.5} {...s} /></> : null}
      {i === 5 ? <path d="M3 11 H5 L7 5 L9 17 L11 8 L13 14 L15 9 L17 12 H19" {...s} /> : null}
      {i === 6 ? <><path d="M11 3 V14 M6.5 9.5 L11 14 L15.5 9.5" {...s} /><path d="M4 18 H18" {...s} /></> : null}
    </svg>
  );
};

const Wave: React.FC<{ w: number; h: number; seed: number; color: string }> = ({ w, h, seed, color }) => {
  const r = rng(seed);
  const n = Math.max(8, Math.floor(w / 3));
  let d = '';
  let env = 0.5;
  for (let i = 0; i < n; i++) {
    env = Math.min(1, Math.max(0.12, env + (r() - 0.5) * 0.35));
    const a = env * (0.45 + r() * 0.55) * (h / 2 - 2);
    const x = (i / n) * w;
    d += `M${x.toFixed(1)} ${(h / 2 - a).toFixed(1)} V${(h / 2 + a).toFixed(1)} `;
  }
  return (
    <svg width={w} height={h} style={{ position: 'absolute', left: 0, top: 0 }}>
      <path d={d} stroke={color} strokeWidth={1.6} />
    </svg>
  );
};

export const Resolve: React.FC<ResolveProps> = ({
  project = 'Desktop kit', clips = DEFAULT_CLIPS, playhead = [{ f: 0, v: 0 }], span = 26,
  pool = [0, 1, 2, 3].map((i) => ({ name: ['A-cam_intro', 'screen_build', 'A-cam_explain', 'coupe_turn'][i], src: CLIP(i) })),
  active = true, ...win
}) => {
  const f = useCurrentFrame();
  const { w, h } = win.rect;
  const titleH = 34;
  const barH = 38;
  const pageH = 42;
  const upperH = Math.round((h - titleH - barH - pageH) * 0.54);
  const lowerH = h - titleH - barH - pageH - upperH;
  const poolW = Math.round(w * 0.22);
  const inspW = Math.round(w * 0.22);
  const t = track(f, playhead);
  const under = clips.filter((c) => c.track.startsWith('V') && c.src && t >= c.start && t < c.start + c.len).sort((a, b) => (a.track < b.track ? 1 : -1))[0];
  const headW = 150;
  const tlW = w - headW;
  const px = (s: number) => headW + (s / span) * tlW;
  const rows: { id: ResolveClip['track']; y: number; hh: number }[] = [];
  const rulerH = 30;
  const toolH = 34;
  let y = toolH + rulerH + 6;
  for (const [id, hh] of [['V2', 54], ['V1', 66], ['A1', 58], ['A2', 58]] as const) {
    rows.push({ id, y, hh });
    y += hh + 4;
  }
  return (
    <Window {...win} active={active} titlebar="standard" titleH={titleH} title={`DaVinci Resolve Studio - ${project}`} bg={R.bg}>
      <div style={{ position: 'absolute', inset: 0, font: `400 13px/1 ${SANS}`, color: R.text }}>
        {/* interface toolbar */}
        <div style={{ position: 'absolute', left: 0, right: 0, top: 0, height: barH, background: R.header, display: 'flex', alignItems: 'center', gap: 22, padding: '0 16px', borderBottom: `1px solid ${R.line}` }}>
          {['Media Pool', 'Effects', 'Edit Index', 'Sound Library'].map((s, i) => <span key={s} style={{ color: i === 0 ? R.text : R.dim }}>{s}</span>)}
          <div style={{ flex: 1, textAlign: 'center', fontWeight: 600, color: R.text }}>{project}</div>
          {['Mixer', 'Metadata', 'Inspector'].map((s) => <span key={s} style={{ color: s === 'Inspector' ? R.text : R.dim }}>{s}</span>)}
        </div>
        {/* media pool */}
        <div style={{ position: 'absolute', left: 0, top: barH, width: poolW, height: upperH, background: R.panel, borderRight: `1px solid ${R.line}`, padding: 12, boxSizing: 'border-box' }}>
          <div style={{ color: R.dim, marginBottom: 10 }}>Master  ›  Footage</div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10 }}>
            {pool.map((p) => (
              <div key={p.name}>
                <div style={{ aspectRatio: '16 / 9', borderRadius: 3, overflow: 'hidden', boxShadow: under?.src === p.src ? `0 0 0 2px ${R.orange}` : '0 0 0 1px rgba(255,255,255,0.08)' }}>
                  <Img src={p.src} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                </div>
                <div style={{ marginTop: 5, font: `400 12px/1.2 ${SANS}`, color: R.dim, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{p.name}</div>
              </div>
            ))}
          </div>
        </div>
        {/* viewer */}
        <div style={{ position: 'absolute', left: poolW, top: barH, width: w - poolW - inspW, height: upperH, background: R.bg }}>
          <div style={{ height: 30, display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0 12px', color: R.dim }}>
            <span>Timeline 1</span>
            <span style={{ fontVariantNumeric: 'tabular-nums', color: R.text }}>{tc(t)}</span>
          </div>
          <div style={{ position: 'absolute', left: 14, right: 14, top: 34, bottom: 44, background: '#000', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            {under?.src ? <Img src={under.src} style={{ height: '100%', maxWidth: '100%', aspectRatio: '16 / 9', objectFit: 'cover' }} /> : null}
          </div>
          <div style={{ position: 'absolute', left: 0, right: 0, bottom: 8, height: 28, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 22, color: R.dim, fontSize: 15 }}>
            <span>⏮</span><span>◀</span><span>■</span><span style={{ color: R.text }}>▶</span><span>⏭</span>
          </div>
        </div>
        {/* inspector */}
        <div style={{ position: 'absolute', right: 0, top: barH, width: inspW, height: upperH, background: R.panel, borderLeft: `1px solid ${R.line}`, padding: '10px 14px', boxSizing: 'border-box' }}>
          <div style={{ display: 'flex', gap: 14, color: R.dim, marginBottom: 14 }}>
            <span style={{ color: R.text }}>Video</span><span>Audio</span><span>Effects</span><span>File</span>
          </div>
          <div style={{ fontWeight: 600, marginBottom: 10 }}>Transform</div>
          {[['Zoom', '1.000', '1.000'], ['Position', '0.000', '0.000'], ['Rotation Angle', '0.000', ''], ['Anchor Point', '0.000', '0.000'], ['Pitch', '0.000', ''], ['Yaw', '0.000', '']].map(([k, a, b]) => (
            <div key={k} style={{ display: 'flex', alignItems: 'center', height: 26, gap: 8 }}>
              <span style={{ flex: 1, color: R.dim }}>{k}</span>
              <span style={{ width: 54, textAlign: 'right', color: R.text }}>{a}</span>
              <span style={{ width: 54, textAlign: 'right', color: R.text }}>{b}</span>
            </div>
          ))}
          <div style={{ fontWeight: 600, margin: '14px 0 10px' }}>Cropping</div>
          {['Crop Left', 'Crop Right', 'Softness'].map((k) => (
            <div key={k} style={{ display: 'flex', alignItems: 'center', height: 26 }}>
              <span style={{ flex: 1, color: R.dim }}>{k}</span>
              <div style={{ width: 70, height: 3, borderRadius: 2, background: '#3A3A42', marginRight: 10 }} />
              <span style={{ width: 40, textAlign: 'right' }}>0.000</span>
            </div>
          ))}
        </div>
        {/* timeline */}
        <div style={{ position: 'absolute', left: 0, right: 0, top: barH + upperH, height: lowerH, background: R.bg, borderTop: `1px solid ${R.line}`, overflow: 'hidden' }}>
          <div style={{ position: 'absolute', left: 0, right: 0, top: 0, height: toolH, background: R.header, display: 'flex', alignItems: 'center', padding: '0 12px', gap: 16 }}>
            <span style={{ font: `600 20px/1 ${SANS}`, color: R.head, fontVariantNumeric: 'tabular-nums', width: headW - 12 }}>{tc(t)}</span>
            {[0, 1, 2, 3, 4, 5].map((i) => (
              <div key={i} style={{ width: 22, height: 18, borderRadius: 3, background: i === 0 ? '#4A4A55' : 'transparent', boxShadow: 'inset 0 0 0 1px #4A4A55' }} />
            ))}
          </div>
          {/* ruler */}
          <div style={{ position: 'absolute', left: headW, right: 0, top: toolH, height: rulerH, background: R.panel }}>
            {Array.from({ length: Math.ceil(span) + 1 }, (_, s) => (
              <React.Fragment key={s}>
                <div style={{ position: 'absolute', left: (s / span) * tlW, bottom: 0, width: 1, height: s % 5 === 0 ? 12 : 6, background: '#6A6A72' }} />
                {s % 5 === 0 ? <span style={{ position: 'absolute', left: (s / span) * tlW + 4, top: 5, font: `400 11px/1 ${SANS}`, color: R.dim }}>{tc(s)}</span> : null}
              </React.Fragment>
            ))}
          </div>
          {rows.map((r) => (
            <React.Fragment key={r.id}>
              <div style={{ position: 'absolute', left: 0, width: headW - 2, top: r.y, height: r.hh, background: R.panel, display: 'flex', alignItems: 'center', gap: 10, padding: '0 12px', boxSizing: 'border-box' }}>
                <span style={{ fontWeight: 600, color: R.text, width: 24 }}>{r.id}</span>
                <span style={{ color: R.dim, fontSize: 12 }}>{r.id.startsWith('V') ? `Video ${r.id[1]}` : `Audio ${r.id[1]}`}</span>
              </div>
              <div style={{ position: 'absolute', left: headW, right: 0, top: r.y, height: r.hh, background: 'rgba(255,255,255,0.015)' }} />
            </React.Fragment>
          ))}
          {clips.map((c, i) => {
            const row = rows.find((r) => r.id === c.track)!;
            const x0 = px(c.start) + 1;
            const cw = px(c.start + c.len) - px(c.start) - 2;
            const isV = c.track.startsWith('V');
            const body = isV ? (c.src ? R.video : '#7A4FB0') : R.audio;
            const top = isV ? (c.src ? R.videoTop : '#9468CC') : R.audioTop;
            return (
              <div key={i} style={{ position: 'absolute', left: x0, top: row.y, width: cw, height: row.hh, borderRadius: 3, overflow: 'hidden', background: body, boxShadow: 'inset 0 0 0 1px rgba(0,0,0,0.45)' }}>
                <div style={{ height: 16, background: top, padding: '0 6px', font: `500 11px/16px ${SANS}`, color: '#F4F4F6', whiteSpace: 'nowrap', overflow: 'hidden' }}>{c.name}</div>
                {isV && c.src ? (
                  <div style={{ position: 'absolute', left: 0, top: 16, bottom: 0, right: 0, display: 'flex', opacity: 0.9 }}>
                    <Img src={c.src} style={{ height: '100%', aspectRatio: '16 / 9', objectFit: 'cover' }} />
                    <Img src={c.src} style={{ height: '100%', aspectRatio: '16 / 9', objectFit: 'cover', marginLeft: 'auto' }} />
                  </div>
                ) : null}
                {!isV ? (
                  <div style={{ position: 'absolute', left: 0, top: 16, right: 0, bottom: 0 }}>
                    <Wave w={cw} h={row.hh - 16} seed={i * 97 + 13} color="rgba(220,255,236,0.55)" />
                  </div>
                ) : null}
              </div>
            );
          })}
          {/* playhead */}
          <div style={{ position: 'absolute', left: px(t), top: toolH, bottom: 0, width: 2, marginLeft: -1, background: R.head }} />
          <svg width={16} height={14} style={{ position: 'absolute', left: px(t) - 8, top: toolH }}>
            <path d="M0 0 H16 V6 L8 14 L0 6 Z" fill={R.head} />
          </svg>
        </div>
        {/* page bar */}
        <div style={{ position: 'absolute', left: 0, right: 0, bottom: 0, height: pageH, background: R.header, borderTop: `1px solid ${R.line}`, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 46 }}>
          <div style={{ position: 'absolute', left: 14, display: 'flex', alignItems: 'center', gap: 8, color: R.dim }}>
            <AppMark id="resolve" size={22} />
            DaVinci Resolve 21
          </div>
          {PAGES.map((p, i) => (
            <div key={p} title={p} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
              <PageIcon i={i} on={p === 'Edit'} />
            </div>
          ))}
        </div>
      </div>
    </Window>
  );
};
