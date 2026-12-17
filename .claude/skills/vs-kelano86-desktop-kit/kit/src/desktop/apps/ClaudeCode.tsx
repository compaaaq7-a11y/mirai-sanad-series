// Claude Code in a macOS Terminal window. Laid out like the real thing: the header with the mascot
// drawn the way a terminal draws block characters, the transcript flowing down with the input box
// right after it (it only pins to the bottom once the screen is full), tool calls with their ⎿
// results, the spinner with its verb, and the permission-mode line. Wrapping is computed, not
// measured, so the scroll is exact on every frame.
import React from 'react';
import { useCurrentFrame } from 'remotion';
import { MONO, MONO_ADVANCE } from '../theme';
import { caretOn, streamed, typed, type TypeOpts } from '../typing';
import { Window, type WindowProps } from '../Window';

const K = {
  bg: '#161616',
  fg: '#E8E8E8',
  dim: '#8C8C8C',
  faint: '#5C5C5C',
  orange: '#D77757',
  green: '#4EBA65',
  red: '#FF6B80',
  purple: '#AF87FF',
  userBg: 'rgba(255,255,255,0.075)',
};

export type CCEntry =
  | { type: 'user'; at: number; text: string }
  | { type: 'say'; at: number; text: string; wps?: number }
  | { type: 'tool'; at: number; name: string; arg: string; result?: string[]; doneAt?: number; error?: boolean }
  | { type: 'todos'; at: number; items: { text: string; doneAt?: number }[] }
  | { type: 'think'; at: number; until: number; verb?: string; tokens?: number };

export type CCPrompt = { text: string; at: number; submit?: number; opts?: TypeOpts };

export type ClaudeCodeProps = Omit<WindowProps, 'children' | 'titlebar'> & {
  dir?: string;
  model?: string;
  plan?: string;
  version?: string;
  entries?: CCEntry[];
  /** Prompts typed into the input box; each one moves into the transcript when submitted. */
  prompts?: CCPrompt[];
  placeholder?: string;
  mode?: string;
  fontSize?: number;
};

type Seg = { t: string; c?: string; b?: boolean; strike?: boolean };
type Row = { segs: Seg[]; bg?: string; kind?: 'mascot'; mascotRow?: number; bullet?: string; blink?: boolean; elbow?: boolean; box?: 'done' | 'todo'; spinner?: boolean; play?: boolean };

function wrap(text: string, cols: number): string[] {
  const out: string[] = [];
  for (const para of text.split('\n')) {
    let line = '';
    for (const word of para.split(/(\s+)/)) {
      if (!word) continue;
      if ((line + word).length > cols && line.trim()) {
        out.push(line.replace(/\s+$/, ''));
        line = word.trimStart();
      } else line += word;
    }
    out.push(line);
  }
  return out;
}

// The spinner glyph (· ✢ ✳ ✶ ✻ ✽ and back), drawn so no emoji font can swap it in.
const SPIN: [number, number][] = [[4, 0.18], [4, 0.6], [8, 0.62], [6, 0.8], [8, 0.9], [12, 0.95], [8, 0.9], [6, 0.8], [8, 0.62], [4, 0.6]];
const Spinner: React.FC<{ f: number; size: number; color: string }> = ({ f, size, color }) => {
  const [n, len] = SPIN[Math.floor(f / 3) % SPIN.length];
  return (
    <svg width={size} height={size} viewBox="-10 -10 20 20" style={{ position: 'absolute', left: 0, top: '50%', marginTop: -size / 2 }}>
      {Array.from({ length: n }, (_, i) => {
        const a = (i / n) * Math.PI * 2 + Math.PI / 2;
        return <line key={i} x1={0} y1={0} x2={Math.cos(a) * 8 * len} y2={Math.sin(a) * 8 * len} stroke={color} strokeWidth={2.4} strokeLinecap="round" />;
      })}
    </svg>
  );
};

export const ClaudeCode: React.FC<ClaudeCodeProps> = ({
  dir = '~/projects/app', model = 'Opus 5.5', plan = 'Claude Max', version = 'v2.1.301', entries = [], prompts = [],
  placeholder = 'Try "write a test for app.ts"', mode = 'accept edits on', fontSize = 17, title, ...win
}) => {
  const f = useCurrentFrame();
  const lineH = Math.round(fontSize * 1.32);
  const charW = fontSize * MONO_ADVANCE;
  const padX = 22;
  const titleH = win.titleH ?? 40;
  const cols = Math.floor((win.rect.w - padX * 2) / charW);
  const viewH = win.rect.h - titleH - 16;

  // the transcript at this frame: given entries, plus each submitted prompt as a user entry
  const all: CCEntry[] = [...entries, ...prompts.filter((p) => p.submit !== undefined).map((p) => ({ type: 'user' as const, at: p.submit!, text: p.text }))]
    .filter((e) => f >= e.at)
    .sort((a, b) => a.at - b.at);

  const rows: Row[] = [];
  const short = dir;
  rows.push({ kind: 'mascot', mascotRow: 0, segs: [{ t: ' '.repeat(11) }, { t: 'Claude Code', b: true, c: K.fg }, { t: ` ${version}`, c: K.dim }] });
  rows.push({ kind: 'mascot', mascotRow: 1, segs: [{ t: ' '.repeat(11) }, { t: `${model} · ${plan}`, c: K.dim }] });
  rows.push({ kind: 'mascot', mascotRow: 2, segs: [{ t: ' '.repeat(11) }, { t: short, c: K.dim }] });
  rows.push({ segs: [] });

  for (const e of all) {
    if (e.type === 'user') {
      wrap(e.text, cols - 4).forEach((l, i) => rows.push({ bg: K.userBg, segs: [{ t: i ? '  ' : '> ', c: K.dim }, { t: l, c: K.fg }] }));
    } else if (e.type === 'say') {
      const s = streamed(e.text, f, e.at, e.wps ?? 26);
      wrap(s.shown, cols - 4).forEach((l, i) => rows.push({ bullet: i ? undefined : K.fg, segs: [{ t: '  ' }, { t: l, c: K.fg }] }));
    } else if (e.type === 'tool') {
      const done = e.doneAt === undefined || f >= e.doneAt;
      rows.push({ bullet: done ? (e.error ? K.red : K.green) : K.fg, blink: !done, segs: [{ t: '  ' }, { t: e.name, b: true, c: K.fg }, { t: `(${e.arg})`, c: K.fg }] });
      if (done && e.result) e.result.forEach((l, i) => rows.push({ elbow: i === 0, segs: [{ t: '     ' }, { t: l, c: e.error ? K.red : K.dim }] }));
      if (!done) rows.push({ elbow: true, segs: [{ t: '     ' }, { t: 'Running…', c: K.dim }] });
    } else if (e.type === 'todos') {
      rows.push({ bullet: K.green, segs: [{ t: '  ' }, { t: 'Update Todos', b: true, c: K.fg }] });
      e.items.forEach((it, i) => {
        const d = it.doneAt !== undefined && f >= it.doneAt;
        rows.push({ elbow: i === 0, box: d ? 'done' : 'todo', segs: [{ t: '       ' }, { t: it.text, c: d ? K.dim : K.fg, strike: d }] });
      });
    } else if (e.type === 'think') {
      if (f >= e.until) continue;
      const secs = Math.max(1, Math.floor((f - e.at) / 30));
      const tok = ((e.tokens ?? 2400) * Math.min(1, (f - e.at) / Math.max(1, e.until - e.at))) / 1000;
      rows.push({ spinner: true, segs: [{ t: '  ' }, { t: `${e.verb ?? 'Cogitating'}…`, c: K.orange }, { t: ` (${secs}s · ↓ ${tok.toFixed(1)}k tokens · esc to interrupt)`, c: K.dim }] });
    }
    rows.push({ segs: [] });
  }

  // the input box, right after the transcript
  const live = prompts.find((p) => f >= p.at && (p.submit === undefined || f < p.submit));
  const t = live ? typed(live.text, f, live.at, live.opts) : { shown: '', typing: false, done: false };
  const inputLines = live && t.shown ? wrap(t.shown, cols - 4) : [''];
  rows.push({ segs: [{ t: '─'.repeat(cols), c: K.faint }] });
  inputLines.forEach((l, i) =>
    rows.push({ segs: [{ t: i ? '  ' : '> ', c: K.fg }, ...(live && t.shown ? [{ t: l, c: K.fg }] : [{ t: placeholder, c: K.faint }])] }),
  );
  const caretRow = rows.length - 1;
  const caretCol = 2 + (live && t.shown ? inputLines[inputLines.length - 1].length : 0);
  rows.push({ segs: [{ t: '─'.repeat(cols), c: K.faint }] });
  rows.push({ play: true, segs: [{ t: '     ' }, { t: mode, c: K.purple }, { t: ' (shift+tab to cycle)', c: K.dim }] });

  const total = rows.length * lineH;
  const scroll = Math.max(0, total - viewH);
  const showCaret = caretOn(f, t.typing);

  return (
    <Window {...win} title={title ?? `${dir.split('/').pop()} — claude — ${cols}×${Math.floor(viewH / lineH)}`} titlebar="standard" bg={K.bg}>
      <div style={{ position: 'absolute', left: padX, top: 10 - scroll, right: padX, font: `400 ${fontSize}px/${lineH}px ${MONO}`, color: K.fg, whiteSpace: 'pre' }}>
        {rows.map((r, i) => (
          <div key={i} style={{ position: 'relative', height: lineH, background: r.bg, marginLeft: r.bg ? -6 : 0, paddingLeft: r.bg ? 6 : 0 }}>
            {r.kind === 'mascot' ? <MascotRow row={r.mascotRow!} cw={charW} lh={lineH} /> : null}
            {r.bullet ? (
              <span style={{ position: 'absolute', left: charW * 0.5 - fontSize * 0.27, top: lineH / 2 - fontSize * 0.27, width: fontSize * 0.54, height: fontSize * 0.54, borderRadius: fontSize, background: r.bullet, opacity: r.blink ? (Math.floor(f / 9) % 2 ? 0.25 : 1) : 1 }} />
            ) : null}
            {r.elbow ? (
              <span style={{ position: 'absolute', left: charW * 2.4, top: 0, width: charW * 1.2, height: lineH * 0.55, borderLeft: `1.5px solid ${K.dim}`, borderBottom: `1.5px solid ${K.dim}` }} />
            ) : null}
            {r.box ? (
              <span style={{ position: 'absolute', left: charW * 5.1, top: lineH / 2 - fontSize * 0.38, width: fontSize * 0.76, height: fontSize * 0.76, border: `1.5px solid ${r.box === 'done' ? K.dim : K.fg}`, borderRadius: 2 }}>
                {r.box === 'done' ? <svg viewBox="0 0 10 10" style={{ position: 'absolute', inset: 0 }}><path d="M2 2 L8 8 M8 2 L2 8" stroke={K.dim} strokeWidth="1.4" /></svg> : null}
              </span>
            ) : null}
            {r.spinner ? <Spinner f={f} size={fontSize * 0.95} color={K.orange} /> : null}
            {r.play ? (
              <svg width={charW * 2} height={lineH} viewBox="0 0 20 20" preserveAspectRatio="xMinYMid meet" style={{ position: 'absolute', left: charW * 2, top: 0 }}>
                <path d="M2 6 L8 10 L2 14 Z M10 6 L16 10 L10 14 Z" fill={K.purple} />
              </svg>
            ) : null}
            {r.segs.map((s, j) => (
              <span key={j} style={{ color: s.c, fontWeight: s.b ? 700 : 400, textDecoration: s.strike ? 'line-through' : undefined }}>{s.t}</span>
            ))}
            {i === caretRow && showCaret ? (
              <span style={{ position: 'absolute', left: (r.bg ? 6 : 0) + caretCol * charW, top: 1, width: charW, height: lineH - 2, background: K.fg, opacity: 0.92 }} />
            ) : null}
          </div>
        ))}
      </div>
    </Window>
  );
};

// The mascot as a terminal draws it: block characters filled cell by cell, quadrant by quadrant.
const MASCOT = [' ▐▛███▜▌', '▝▜█████▛▘', '  ▘▘ ▝▝'];
const QUAD: Record<string, [number, number, number, number]> = {
  '█': [1, 1, 1, 1], '▐': [0, 1, 0, 1], '▌': [1, 0, 1, 0], '▛': [1, 1, 1, 0], '▜': [1, 1, 0, 1], '▝': [0, 1, 0, 0], '▘': [1, 0, 0, 0], ' ': [0, 0, 0, 0],
};

const MascotRow: React.FC<{ row: number; cw: number; lh: number }> = ({ row, cw, lh }) => {
  const chars = [...MASCOT[row]];
  return (
    <svg width={cw * 10} height={lh} style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible' }} shapeRendering="crispEdges">
      {chars.flatMap((ch, i) => {
        const q = QUAD[ch] ?? QUAD[' '];
        const hw = cw / 2;
        const hh = lh / 2;
        return q.map((on, k) => (on ? <rect key={`${i}-${k}`} x={i * cw + (k % 2) * hw} y={Math.floor(k / 2) * hh} width={hw + 0.4} height={hh + 0.4} fill={K.orange} /> : null));
      })}
    </svg>
  );
};
