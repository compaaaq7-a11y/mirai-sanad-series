// Blender 4 in its default dark theme: top bar with workspaces, the 3D viewport (a real render as
// the picture, with a slow orbit drift), outliner, properties and the timeline with a moving
// playhead. The shell is drawn; the viewport is whatever render you give it.
import React from 'react';
import { Img, useCurrentFrame } from 'remotion';
import { AppMark } from '../icons';
import { asset, SANS } from '../theme';
import { track, type Key } from '../time';
import { Window, type WindowProps } from '../Window';

const B = {
  bg: '#1D1D1D',
  header: '#303030',
  region: '#2B2B2B',
  panel: '#3D3D3D',
  field: '#545454',
  fieldDark: '#282828',
  text: '#E5E5E5',
  dim: '#A5A5A5',
  faint: '#777777',
  blue: '#4772B3',
  sel: '#334D80',
  orange: '#E89C3C',
  line: '#161616',
};

export type BlenderProps = Omit<WindowProps, 'titlebar' | 'children' | 'title'> & {
  file?: string;
  viewport?: string;
  /** Current frame by video frame, e.g. [{f:0,v:1},{f:90,v:120}]. */
  playhead?: Key<number>[];
  /** Slow drift of the viewport picture, as if orbiting. */
  orbit?: boolean;
  objects?: { name: string; kind: 'mesh' | 'camera' | 'light' }[];
  selected?: string;
  workspace?: string;
  version?: string;
};

const WORKSPACES = ['Layout', 'Modeling', 'Sculpting', 'UV Editing', 'Texture Paint', 'Shading', 'Animation', 'Rendering', 'Compositing', 'Geometry Nodes', 'Scripting'];
// Blender's tool shelf, top to bottom: tweak, select box, cursor, move, rotate, scale, transform,
// annotate, measure.
const TOOLS = [
  'M5 2.5 V14 L8 11 L10.5 16 L12.5 15 L10 10 H14 Z',
  'M2.5 2.5 H6 M9 2.5 H12 M15.5 2.5 V6 M15.5 9 V12 M15.5 15.5 H12 M9 15.5 H6 M2.5 15.5 V12 M2.5 9 V6',
  'M9 4 A5 5 0 1 1 8.99 4 M9 1.5 V6 M9 12 V16.5 M1.5 9 H6 M12 9 H16.5',
  'M9 1.5 V16.5 M1.5 9 H16.5 M9 1.5 L6.8 3.7 M9 1.5 L11.2 3.7 M9 16.5 L6.8 14.3 M9 16.5 L11.2 14.3 M1.5 9 L3.7 6.8 M1.5 9 L3.7 11.2 M16.5 9 L14.3 6.8 M16.5 9 L14.3 11.2',
  'M14.5 9 A5.5 5.5 0 1 1 12.9 5.1 M12.9 5.1 L13.2 1.8 M12.9 5.1 L9.7 4.6',
  'M2.5 7 V15.5 H11 M7 11 L15.5 2.5 M10.5 2.5 H15.5 V7.5',
  'M9 2 V16 M2 9 H16 M9 9 m-4 0 a4 4 0 1 0 8 0 a4 4 0 1 0 -8 0',
  'M3 15 L4 11.5 L12.5 3 L15 5.5 L6.5 14 Z M11 4.5 L13.5 7',
  'M2 12.5 L12.5 2 L16 5.5 L5.5 16 Z M5.5 9 L7 10.5 M8 6.5 L9.5 8 M10.5 4 L12 5.5',
];

const KIND_COLOR ={ mesh: B.orange, camera: '#8FB95F', light: '#E8D45A' };

const ObjIcon: React.FC<{ kind: keyof typeof KIND_COLOR }> = ({ kind }) => (
  <svg width={14} height={14} viewBox="0 0 14 14" style={{ flex: 'none' }}>
    {kind === 'mesh' ? <path d="M7 1.5 L12.5 11.5 H1.5 Z" fill="none" stroke={KIND_COLOR.mesh} strokeWidth={1.6} strokeLinejoin="round" /> : null}
    {kind === 'camera' ? <><rect x={1.5} y={4} width={8} height={7} rx={1} fill={KIND_COLOR.camera} /><path d="M9.5 6.5 L12.5 4.5 V10.5 L9.5 8.5 Z" fill={KIND_COLOR.camera} /></> : null}
    {kind === 'light' ? <><circle cx={7} cy={6} r={3.5} fill={KIND_COLOR.light} /><rect x={5.5} y={10} width={3} height={2.5} rx={0.6} fill={KIND_COLOR.light} /></> : null}
  </svg>
);

const Field: React.FC<{ label?: string; value: string; w?: number; accent?: string }> = ({ label, value, w, accent }) => (
  <div style={{ display: 'flex', alignItems: 'center', justifyContent: label ? 'space-between' : 'center', width: w, height: 24, padding: '0 10px', borderRadius: 4, background: B.field, font: `400 13px/1 ${SANS}`, color: B.text, boxSizing: 'border-box', boxShadow: accent ? `inset 3px 0 0 ${accent}` : undefined }}>
    {label ? <span style={{ color: B.dim }}>{label}</span> : null}
    <span>{value}</span>
  </div>
);

const Menu: React.FC<{ items: string[] }> = ({ items }) => (
  <>
    {items.map((m) => (
      <span key={m} style={{ padding: '0 9px', color: B.text }}>{m}</span>
    ))}
  </>
);

export const Blender: React.FC<BlenderProps> = ({
  file = 'coupe.blend', viewport = asset('media/viewport.jpg'), playhead = [{ f: 0, v: 1 }], orbit = true,
  objects = [{ name: 'Camera', kind: 'camera' }, { name: 'Key light', kind: 'light' }, { name: 'Rim light', kind: 'light' }, { name: 'Body', kind: 'mesh' }, { name: 'Doors', kind: 'mesh' }, { name: 'Wheels', kind: 'mesh' }, { name: 'Studio floor', kind: 'mesh' }],
  selected = 'Body', workspace = 'Layout', version = '4.5.3', active = true, ...win
}) => {
  const f = useCurrentFrame();
  const { w, h } = win.rect;
  const titleH = 34;
  const topH = 32;
  const sideW = Math.round(Math.min(380, w * 0.25));
  const tlH = 150;
  const statusH = 24;
  const vpH = h - titleH - topH - tlH - statusH;
  const vpW = w - sideW;
  const outH = Math.round(vpH * 0.4);
  const cur = Math.round(track(f, playhead));
  const end = 250;
  const drift = orbit ? f / 30 : 0;
  return (
    <Window {...win} active={active} titlebar="standard" titleH={titleH} title={`${file} — Blender ${version}`} bg={B.bg}>
      <div style={{ position: 'absolute', inset: 0, font: `400 13px/1 ${SANS}`, color: B.text }}>
        {/* top bar */}
        <div style={{ position: 'absolute', left: 0, right: 0, top: 0, height: topH, background: B.header, display: 'flex', alignItems: 'center', paddingLeft: 8, borderBottom: `1px solid ${B.line}` }}>
          <AppMark id="blender" size={20} style={{ marginRight: 6 }} />
          <Menu items={['File', 'Edit', 'Render', 'Window', 'Help']} />
          <div style={{ display: 'flex', marginLeft: 14, alignSelf: 'flex-end', overflow: 'hidden' }}>
            {WORKSPACES.map((s) => (
              <span key={s} style={{ padding: '8px 11px', borderRadius: '5px 5px 0 0', background: s === workspace ? B.bg : 'transparent', color: s === workspace ? B.text : B.dim, whiteSpace: 'nowrap' }}>{s}</span>
            ))}
          </div>
        </div>
        {/* 3D viewport */}
        <div style={{ position: 'absolute', left: 0, top: topH, width: vpW, height: vpH, overflow: 'hidden', background: '#393939', borderRight: `2px solid ${B.line}` }}>
          <div style={{ position: 'absolute', inset: 0, overflow: 'hidden' }}>
            <Img src={viewport} style={{ position: 'absolute', left: 0, top: 0, width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${1.08 + Math.sin(drift * 0.35) * 0.02}) translate(${Math.sin(drift * 0.22) * 14}px, ${Math.cos(drift * 0.18) * 6}px)` }} />
          </div>
          <div style={{ position: 'absolute', left: 0, right: 0, top: 0, height: 32, display: 'flex', alignItems: 'center', gap: 4, padding: '0 8px', background: 'rgba(48,48,48,0.92)' }}>
            <div style={{ padding: '5px 10px', borderRadius: 4, background: B.panel }}>Object Mode ▾</div>
            <Menu items={['View', 'Select', 'Add', 'Object']} />
            <div style={{ flex: 1 }} />
            {[0, 1, 2, 3].map((i) => (
              <div key={i} style={{ width: 24, height: 22, borderRadius: 4, background: i === 2 ? B.blue : B.panel, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                <div style={{ width: 11, height: 11, borderRadius: 6, background: i === 0 ? 'transparent' : i === 1 ? '#bbb' : i === 2 ? 'radial-gradient(circle at 35% 35%, #fff, #8aa6d6 60%, #3b5480)' : 'radial-gradient(circle at 35% 35%, #fff, #c9a36a 55%, #5b4520)', boxShadow: i === 0 ? 'inset 0 0 0 1.5px #bbb' : 'none' }} />
              </div>
            ))}
          </div>
          {/* toolbar */}
          <div style={{ position: 'absolute', left: 8, top: 44, display: 'flex', flexDirection: 'column', gap: 3, padding: 3, borderRadius: 6, background: 'rgba(40,40,40,0.85)' }}>
            {TOOLS.map((d, i) => (
              <div key={i} style={{ width: 30, height: 30, borderRadius: 4, background: i === 1 ? B.blue : 'transparent', display: 'flex', alignItems: 'center', justifyContent: 'center', marginTop: i === 3 || i === 7 ? 6 : 0 }}>
                <svg width={18} height={18} viewBox="0 0 18 18">
                  <path d={d} fill="none" stroke={i === 1 ? '#fff' : '#D0D0D0'} strokeWidth={1.4} strokeLinecap="round" strokeLinejoin="round" />
                </svg>
              </div>
            ))}
          </div>
          <div style={{ position: 'absolute', left: 52, top: 46, font: `400 14px/1.5 ${SANS}`, color: '#F2F2F2', textShadow: '0 1px 2px rgba(0,0,0,0.6)' }}>
            User Perspective<br />(<span>{cur}</span>) Collection | {selected}
          </div>
          {/* navigation gizmo */}
          <svg width={96} height={96} viewBox="-48 -48 96 96" style={{ position: 'absolute', right: 14, top: 44 }}>
            <circle r={44} fill="rgba(255,255,255,0.06)" />
            {[
              { c: '#FF3352', a: -20 + Math.sin(drift * 0.22) * 6, l: 'X' },
              { c: '#8BDC00', a: 215 + Math.sin(drift * 0.22) * 6, l: 'Y' },
              { c: '#2890FF', a: 270, l: 'Z' },
            ].map(({ c, a, l }) => {
              const x = Math.cos((a * Math.PI) / 180) * 30;
              const y = Math.sin((a * Math.PI) / 180) * 30;
              return (
                <g key={l}>
                  <line x1={0} y1={0} x2={x} y2={y} stroke={c} strokeWidth={2.5} />
                  <circle cx={x} cy={y} r={9} fill={c} />
                  <text x={x} y={y + 4} textAnchor="middle" fontFamily={SANS} fontSize={11} fontWeight={700} fill="#1a1a1a">{l}</text>
                  <circle cx={-x * 0.85} cy={-y * 0.85} r={7} fill="none" stroke={c} strokeOpacity={0.7} strokeWidth={1.6} />
                </g>
              );
            })}
          </svg>
        </div>
        {/* outliner */}
        <div style={{ position: 'absolute', right: 0, top: topH, width: sideW, height: outH, background: B.region, borderBottom: `2px solid ${B.line}` }}>
          <div style={{ height: 30, display: 'flex', alignItems: 'center', gap: 8, padding: '0 8px', background: B.header }}>
            <div style={{ flex: 1, height: 20, borderRadius: 10, background: B.fieldDark, color: B.faint, padding: '0 10px', display: 'flex', alignItems: 'center' }}>Search</div>
          </div>
          <div style={{ padding: '6px 0' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, height: 24, padding: '0 12px' }}>
              <div style={{ width: 13, height: 11, borderRadius: 2, background: '#E5E5E5' }} />Scene Collection
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, height: 24, padding: '0 12px 0 26px' }}>
              <span style={{ color: B.dim }}>▾</span>
              <div style={{ width: 13, height: 11, borderRadius: 2, background: '#E5E5E5' }} />Collection
            </div>
            {objects.map((o, i) => (
              <div key={o.name} style={{ display: 'flex', alignItems: 'center', gap: 8, height: 24, padding: '0 12px 0 58px', background: o.name === selected ? B.sel : i % 2 ? 'rgba(255,255,255,0.02)' : 'transparent', color: o.name === selected ? '#FFD9A8' : B.text }}>
                <ObjIcon kind={o.kind} />{o.name}
              </div>
            ))}
          </div>
        </div>
        {/* properties */}
        <div style={{ position: 'absolute', right: 0, top: topH + outH, width: sideW, height: vpH - outH, background: B.region, display: 'flex' }}>
          <div style={{ width: 32, background: B.header, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6, paddingTop: 8 }}>
            {['#cfcfcf', '#cfcfcf', '#cfcfcf', '#E89C3C', '#4FA3E0', '#E35E5E', '#8FB95F', '#B886E0'].map((c, i) => (
              <div key={i} style={{ width: 24, height: 24, borderRadius: 4, background: i === 3 ? B.panel : 'transparent', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                <div style={{ width: 12, height: 12, borderRadius: i % 2 ? 6 : 2, background: c, opacity: 0.85 }} />
              </div>
            ))}
          </div>
          <div style={{ flex: 1, padding: '10px 12px', display: 'flex', flexDirection: 'column', gap: 8 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <ObjIcon kind="mesh" />
              <div style={{ flex: 1, height: 24, borderRadius: 4, background: B.fieldDark, padding: '0 10px', display: 'flex', alignItems: 'center' }}>{selected}</div>
            </div>
            <div style={{ marginTop: 4, padding: '6px 4px', borderRadius: 4, background: B.panel, fontWeight: 500 }}>▾ Transform</div>
            {[['Location', ['0 m', '0 m', '0.42 m']], ['Rotation', ['0°', '0°', `${(cur * 1.44).toFixed(0)}°`]], ['Scale', ['1.000', '1.000', '1.000']]].map(([label, vals]) => (
              <div key={label as string} style={{ display: 'flex', gap: 10 }}>
                <span style={{ width: 62, textAlign: 'right', color: B.dim, paddingTop: 6 }}>{label as string}</span>
                <div style={{ flex: 1, display: 'flex', flexDirection: 'column', gap: 2 }}>
                  {(vals as string[]).map((v, i) => (
                    <Field key={i} label={'XYZ'[i]} value={v} accent={label === 'Rotation' && i === 2 ? '#C9B23A' : undefined} />
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
        {/* timeline */}
        <div style={{ position: 'absolute', left: 0, right: 0, bottom: statusH, height: tlH, background: B.region, borderTop: `2px solid ${B.line}` }}>
          <div style={{ height: 30, display: 'flex', alignItems: 'center', gap: 2, padding: '0 8px', background: B.header }}>
            <Menu items={['Playback', 'Keying', 'View', 'Marker']} />
            <div style={{ flex: 1, display: 'flex', justifyContent: 'center', gap: 6, color: B.dim }}>⏮ ◀ ▶ ⏭</div>
            <Field value={String(cur)} w={70} />
            <div style={{ width: 10 }} />
            <Field label="Start" value="1" w={90} />
            <Field label="End" value={String(end)} w={96} />
          </div>
          <TimelineRuler cur={cur} end={end} w={w} />
        </div>
        {/* status bar */}
        <div style={{ position: 'absolute', left: 0, right: 0, bottom: 0, height: statusH, background: B.header, display: 'flex', alignItems: 'center', gap: 22, padding: '0 12px', font: `400 12px/1 ${SANS}`, color: B.dim }}>
          <span>Select</span><span>Pan View</span><span>Context Menu</span>
          <div style={{ flex: 1 }} />
          <span>{version}</span>
        </div>
      </div>
    </Window>
  );
};

const TimelineRuler: React.FC<{ cur: number; end: number; w: number }> = ({ cur, end, w }) => {
  const left = 30;
  const span = w - left - 30;
  const x = (fr: number) => left + (fr / (end + 10)) * span;
  const keys = [1, 40, 80, 120, 160, 200, 250];
  return (
    <div style={{ position: 'absolute', left: 0, right: 0, top: 30, bottom: 0 }}>
      <div style={{ position: 'absolute', left: x(1), width: x(end) - x(1), top: 0, bottom: 0, background: 'rgba(255,255,255,0.03)' }} />
      {Array.from({ length: Math.floor(end / 10) + 2 }, (_, i) => i * 10).map((fr) => (
        <React.Fragment key={fr}>
          <div style={{ position: 'absolute', left: x(fr), top: 0, bottom: 0, width: 1, background: fr % 50 === 0 ? 'rgba(255,255,255,0.08)' : 'rgba(255,255,255,0.035)' }} />
          {fr % 20 === 0 ? <span style={{ position: 'absolute', left: x(fr) - 20, width: 40, top: 6, textAlign: 'center', font: `400 12px/1 ${SANS}`, color: '#9A9A9A' }}>{fr}</span> : null}
        </React.Fragment>
      ))}
      {keys.map((k) => (
        <div key={k} style={{ position: 'absolute', left: x(k) - 6, top: 54, width: 11, height: 11, transform: 'rotate(45deg)', background: k <= cur ? '#E8E8E8' : '#C9C9C9', border: '1px solid #111' }} />
      ))}
      <div style={{ position: 'absolute', left: x(cur), top: 0, bottom: 0, width: 2, marginLeft: -1, background: '#5680C2' }} />
      <div style={{ position: 'absolute', left: x(cur) - 22, top: 2, width: 44, height: 20, borderRadius: 5, background: '#5680C2', font: `500 12px/20px ${SANS}`, color: '#fff', textAlign: 'center' }}>{cur}</div>
    </div>
  );
};
