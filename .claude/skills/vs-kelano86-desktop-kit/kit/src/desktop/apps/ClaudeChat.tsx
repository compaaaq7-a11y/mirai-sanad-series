// The Claude desktop app in dark mode: sidebar with recents, the conversation column, and the
// composer. A prompt types into the composer, sends, lands as the user's bubble, then the reply
// streams in under the thinking spark.
// Optional: a file attached to the prompt (`compose.attach`, shown in the composer, then on
// the sent message), the tools menu with a connector switched on (`tools`, `enabled`), and replies built from `blocks`:
// text, tool rows (a connector or Claude's own step, spinning until `doneAt`) and media (a grid of pictures or
// looping clips, as a connector's results land in the chat).
import React from 'react';
import { Img, Loop, OffthreadVideo, Sequence, useCurrentFrame } from 'remotion';
import { AppMark, Glyph } from '../icons';
import { asset, SANS } from '../theme';
import { prog, settle } from '../time';
import { caretOn, streamed, typed, type TypeOpts } from '../typing';
import { Lights, Window, type WindowProps } from '../Window';

const Z = {
  side: '#1F1E1D',
  main: '#262624',
  input: '#30302E',
  bubble: '#141413',
  text: '#ECEAE3',
  dim: '#A6A39A',
  faint: '#77756E',
  line: 'rgba(255,255,255,0.08)',
  orange: '#D97757',
  send: '#C6613F',
};

export type ChatAttach = { name: string; thumb: string; kind?: string };
export type ChatBlock =
  | { kind: 'text'; at: number; text: string; wps?: number }
  /** A tool row: a connector (`icon`, an image) or Claude's own step (`glyph`), spinning from `at` until `doneAt`. */
  | { kind: 'tool'; at: number; doneAt: number; label: string; detail?: string; result?: string; icon?: string; glyph?: string }
  /** A grid of results: pictures, or clips that loop (`video`, `frames` long); each lands 3 frames after the last. */
  | { kind: 'media'; at: number; cols: number; aspect?: number; items: { src: string; video?: boolean; frames?: number; label?: string }[] };
export type ChatMsg = { role: 'user' | 'assistant'; text: string; at: number; wps?: number; think?: number; blocks?: ChatBlock[]; attach?: ChatAttach };

export type ClaudeChatProps = Omit<WindowProps, 'titlebar' | 'children'> & {
  messages?: ChatMsg[];
  /** A prompt typed into the composer; at `send` it becomes the user's message. */
  compose?: { text: string; at: number; send?: number; opts?: TypeOpts; attach?: ChatAttach & { at: number } };
  /** The composer's tools menu, open from `open` to `close`; an item with `onAt` switches on then. */
  tools?: { open: number; close: number; items: { name: string; icon?: string; glyph?: string; on?: boolean; onAt?: number }[] };
  /** A connector's chip in the composer's bar once it's on. */
  enabled?: { name: string; icon: string; at: number };
  /** The greeting fades out from here (a tall composer, with a file on it, would reach it). */
  greetingUntil?: number;
  recents?: string[];
  model?: string;
  user?: string;
  plan?: string;
  /** The new-chat greeting over the centred composer (until the first message). */
  greeting?: string;
  /** false: the sidebar collapsed, as for a narrow window. */
  sidebar?: boolean;
};

/** Light markdown: paragraphs, "- " bullets, **bold**. */
const Md: React.FC<{ text: string }> = ({ text }) => {
  const blocks = text.split('\n');
  // Odd segments between ** are bold; an unclosed ** mid-stream is already bold, never shown raw.
  const bold = (s: string) => s.split('**').map((p, i) => (i % 2 ? <b key={i} style={{ fontWeight: 600, color: '#F5F3EC' }}>{p}</b> : <React.Fragment key={i}>{p}</React.Fragment>));
  return (
    <>
      {blocks.map((b, i) =>
        b.startsWith('- ') ? (
          <div key={i} style={{ display: 'flex', gap: 12, marginTop: 6, paddingLeft: 8 }}>
            <span style={{ color: Z.dim }}>•</span>
            <span>{bold(b.slice(2))}</span>
          </div>
        ) : b.trim() === '' ? (
          <div key={i} style={{ height: 12 }} />
        ) : (
          <div key={i}>{bold(b)}</div>
        ),
      )}
    </>
  );
};

export const Spark: React.FC<{ size: number; f: number; spin?: boolean }> = ({ size, f, spin }) => (
  <AppMark id="claude" size={size} style={{ transform: spin ? `rotate(${f * 4}deg) scale(${1 + Math.sin(f / 5) * 0.06})` : undefined }} />
);

export const ClaudeChat: React.FC<ClaudeChatProps> = ({
  messages = [], compose, recents = ['Plan the launch video', 'Script: first draft', 'Thumbnail ideas', 'Resolve render settings', 'Notion board clean-up'],
  model = 'Opus 5.5', user = 'Alex', plan = 'Max plan', greeting, sidebar = true, tools, enabled, greetingUntil, active = true, ...win
}) => {
  const f = useCurrentFrame();
  const sideW = sidebar ? 280 : 0;
  const colW = Math.min(760, win.rect.w - sideW - 120);
  const all: ChatMsg[] = [...messages];
  if (compose?.send !== undefined && f >= compose.send) all.push({ role: 'user', text: compose.text, at: compose.send, attach: compose.attach });
  const shown = all.filter((m) => f >= m.at).sort((a, b) => a.at - b.at);
  const t = compose && (compose.send === undefined || f < compose.send) ? typed(compose.text, f, compose.at, compose.opts) : { shown: '', typing: false, done: false };
  // A new chat: greeting and composer sit in the middle; the first message sends the composer down.
  const firstAt = shown.length ? shown[0].at : Infinity;
  const down = Number.isFinite(firstAt) ? settle(f, firstAt, 16) : 0;
  const centreBottom = Math.round(win.rect.h * 0.5 - 70);
  const composerBottom = centreBottom + (40 - centreBottom) * down;
  const hello = greeting ?? `Evening, ${user}`;
  const sendPulse = compose?.send !== undefined ? 1 - Math.abs(prog(f, compose.send - 4, compose.send + 4) * 2 - 1) : 0;
  return (
    <Window {...win} active={active} titlebar="none" bg={Z.main}>
      {/* sidebar */}
      {sidebar ? (
      <div style={{ position: 'absolute', left: 0, top: 0, bottom: 0, width: sideW, background: Z.side, borderRight: `1px solid ${Z.line}`, font: `400 15px/1.3 ${SANS}`, color: Z.text }}>
        <Lights active={active} y={26} />
        <div style={{ position: 'absolute', left: 230, top: 17 }}><Glyph name="sidebar" size={18} color={Z.dim} /></div>
        <div style={{ position: 'absolute', left: 18, right: 18, top: 62 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 12, padding: '8px 6px', color: Z.text, fontWeight: 500 }}>
            <div style={{ width: 26, height: 26, borderRadius: 13, background: Z.orange, display: 'flex', alignItems: 'center', justifyContent: 'center' }}><Glyph name="plus" size={14} color="#1F1E1D" /></div>
            New chat
          </div>
          {[['chat', 'Chats'], ['project', 'Projects'], ['grid', 'Artifacts'], ['code', 'Code']].map(([g, l]) => (
            <div key={l} style={{ display: 'flex', alignItems: 'center', gap: 14, padding: '8px 10px', color: Z.dim }}>
              <Glyph name={g} size={17} color={Z.dim} />
              {l}
            </div>
          ))}
          <div style={{ marginTop: 22, padding: '0 10px', font: `500 13px/1 ${SANS}`, color: Z.faint }}>Recents</div>
          {recents.map((r, i) => (
            <div key={r} style={{ marginTop: i ? 2 : 10, padding: '8px 10px', borderRadius: 8, background: i === 0 ? 'rgba(255,255,255,0.06)' : 'transparent', color: i === 0 ? Z.text : Z.dim, whiteSpace: 'nowrap', overflow: 'hidden' }}>{r}</div>
          ))}
        </div>
        <div style={{ position: 'absolute', left: 18, right: 18, bottom: 18, display: 'flex', alignItems: 'center', gap: 12, padding: '10px 6px', borderTop: `1px solid ${Z.line}` }}>
          <div style={{ width: 32, height: 32, borderRadius: 16, background: '#E8E4D8', color: '#1F1E1D', font: `600 14px/32px ${SANS}`, textAlign: 'center' }}>{user[0]}</div>
          <div>
            <div style={{ fontWeight: 500 }}>{user}</div>
            <div style={{ font: `400 13px/1.3 ${SANS}`, color: Z.faint }}>{plan}</div>
          </div>
        </div>
      </div>
      ) : (
        <>
          <Lights active={active} y={26} />
          <div style={{ position: 'absolute', left: 88, top: 17, zIndex: 1 }}><Glyph name="sidebar" size={18} color={Z.dim} /></div>
        </>
      )}
      {/* conversation */}
      <div style={{ position: 'absolute', left: sideW, right: 0, top: 0, bottom: 0 }}>
        <div style={{ position: 'absolute', left: 0, right: 0, top: 0, height: 54, display: 'flex', alignItems: 'center', justifyContent: 'center', font: `500 15px/1 ${SANS}`, color: Z.dim }}>
          {recents[0]}
          <Glyph name="chevronDown" size={14} color={Z.faint} style={{ marginLeft: 6 }} />
        </div>
        <div style={{ position: 'absolute', left: '50%', width: colW, marginLeft: -colW / 2, top: 80, bottom: 170, display: 'flex', flexDirection: 'column', justifyContent: 'flex-end', gap: 26, overflow: 'hidden' }}>
          {shown.map((m, i) => {
            if (m.role === 'user') {
              const bubble = (
                <div key={i} style={{ alignSelf: 'flex-end', maxWidth: colW * 0.8, padding: '14px 18px', borderRadius: 18, background: Z.bubble, font: `400 17px/1.5 ${SANS}`, color: Z.text }}>
                  {m.text}
                </div>
              );
              if (!m.attach) return bubble;
              return (
                <div key={i} style={{ alignSelf: 'flex-end', display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: 10 }}>
                  <FileCard a={m.attach} />
                  {React.cloneElement(bubble, { key: undefined })}
                </div>
              );
            }
            if (m.blocks) {
              const thinking = m.think ?? 18;
              const busy = m.blocks.some((b) => (b.kind === 'tool' ? f < b.doneAt : b.kind === 'text' ? !streamed(b.text, f, b.at, b.wps ?? 22).done : f < b.at + b.items.length * 3 + 8));
              return (
                <div key={i} style={{ display: 'flex', flexDirection: 'column', gap: 14, font: `400 17px/1.62 ${SANS}`, color: Z.text }}>
                  {f < m.at + thinking ? null : m.blocks.filter((b) => f >= b.at).map((b, j) => <Block key={j} b={b} f={f} colW={colW} />)}
                  <div><Spark size={28} f={f} spin={f < m.at + thinking || busy} /></div>
                </div>
              );
            }
            const thinking = m.think ?? 18;
            const s = streamed(m.text, f, m.at + thinking, m.wps ?? 22);
            return (
              <div key={i} style={{ font: `400 17px/1.62 ${SANS}`, color: Z.text }}>
                {f < m.at + thinking ? null : <Md text={s.shown} />}
                <div style={{ marginTop: 14 }}>
                  <Spark size={28} f={f} spin={!s.done} />
                </div>
              </div>
            );
          })}
        </div>
        {/* composer */}
        {down < 1 ? (
          <div style={{ position: 'absolute', left: 0, right: 0, bottom: centreBottom + 150, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 16, opacity: (Number.isFinite(firstAt) ? 1 - prog(f, firstAt - 2, firstAt + 6) : 1) * (greetingUntil === undefined ? 1 : 1 - prog(f, greetingUntil, greetingUntil + 6)), font: `400 40px/1.2 Georgia, 'Times New Roman', serif`, color: '#E8E4D8' }}>
            <Spark size={38} f={f} />
            {hello}
          </div>
        ) : null}
        <div style={{ position: 'absolute', left: '50%', width: colW, marginLeft: -colW / 2, bottom: composerBottom, borderRadius: 22, background: Z.input, boxShadow: `inset 0 0 0 1px ${Z.line}, 0 6px 20px rgba(0,0,0,0.25)`, padding: '18px 20px 14px' }}>
          {compose?.attach && f >= compose.attach.at && (compose.send === undefined || f < compose.send) ? (
            <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 12, opacity: prog(f, compose.attach.at, compose.attach.at + 5), transform: `scale(${0.92 + 0.08 * settle(f, compose.attach.at, 10)})`, transformOrigin: 'left center' }}>
              <Thumb src={compose.attach.thumb} w={104} h={58} />
              <div>
                <div style={{ font: `500 15px/1.3 ${SANS}`, color: Z.text }}>{compose.attach.name}</div>
                <div style={{ font: `400 13px/1.3 ${SANS}`, color: Z.faint }}>{compose.attach.kind ?? 'Video'}</div>
              </div>
            </div>
          ) : null}
          {tools && f >= tools.open && f < tools.close + 6 ? <ToolsMenu tools={tools} f={f} /> : null}
          <div style={{ minHeight: 30, font: `400 17px/1.5 ${SANS}`, color: t.shown ? Z.text : Z.faint }}>
            {t.shown || 'Reply to Claude…'}
            {compose && f >= compose.at - 8 && (compose.send === undefined || f < compose.send) && caretOn(f, t.typing) ? (
              <span style={{ display: 'inline-block', width: 1.8, height: 21, marginLeft: 1, background: Z.text, verticalAlign: -4 }} />
            ) : null}
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 14, marginTop: 12 }}>
            <div style={{ width: 34, height: 34, borderRadius: 10, boxShadow: `inset 0 0 0 1px ${Z.line}`, display: 'flex', alignItems: 'center', justifyContent: 'center' }}><Glyph name="plus" size={16} color={Z.dim} /></div>
            <div style={{ width: 34, height: 34, borderRadius: 10, boxShadow: `inset 0 0 0 1px ${Z.line}`, background: tools && f >= tools.open && f < tools.close ? 'rgba(255,255,255,0.08)' : 'transparent', display: 'flex', alignItems: 'center', justifyContent: 'center' }}><Glyph name="tune" size={16} color={Z.dim} /></div>
            {enabled && f >= enabled.at ? (
              <div style={{ height: 34, padding: '0 12px 0 8px', borderRadius: 10, boxShadow: `inset 0 0 0 1px ${Z.line}`, display: 'flex', alignItems: 'center', gap: 8, font: `500 14px/1 ${SANS}`, color: Z.text, opacity: prog(f, enabled.at, enabled.at + 5) }}>
                <IconTile src={enabled.icon} size={20} />
                {enabled.name}
              </div>
            ) : null}
            <div style={{ flex: 1 }} />
            <div style={{ font: `500 15px/1 ${SANS}`, color: Z.dim, display: 'flex', alignItems: 'center', gap: 6 }}>{model}<Glyph name="chevronDown" size={13} color={Z.faint} /></div>
            <div style={{ width: 36, height: 36, borderRadius: 10, background: t.shown ? Z.send : '#5A3A2E', display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${1 - sendPulse * 0.1})` }}>
              <Glyph name="arrowUp" size={17} color="#fff" />
            </div>
          </div>
        </div>
      </div>
    </Window>
  );
};

const IconTile: React.FC<{ src?: string; glyph?: string; size: number }> = ({ src, glyph, size }) => (
  <div style={{ width: size, height: size, borderRadius: size * 0.27, background: '#141413', display: 'flex', alignItems: 'center', justifyContent: 'center', flex: 'none' }}>
    {src ? <Img src={src} style={{ width: size * 0.62, height: size * 0.62, objectFit: 'contain' }} /> : <Glyph name={glyph ?? 'code'} size={size * 0.6} color={Z.dim} />}
  </div>
);

const Thumb: React.FC<{ src: string; w: number; h: number }> = ({ src, w, h }) => (
  <div style={{ position: 'relative', width: w, height: h, borderRadius: 10, overflow: 'hidden', boxShadow: `inset 0 0 0 1px ${Z.line}`, flex: 'none' }}>
    <Img src={src} style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover' }} />
    <div style={{ position: 'absolute', left: '50%', top: '50%', width: 26, height: 26, margin: '-13px 0 0 -13px', borderRadius: 13, background: 'rgba(0,0,0,0.55)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
      <Glyph name="play" size={12} color="#fff" />
    </div>
  </div>
);

const FileCard: React.FC<{ a: ChatAttach }> = ({ a }) => (
  <div style={{ display: 'flex', alignItems: 'center', gap: 12, padding: 8, paddingRight: 16, borderRadius: 14, background: Z.input, boxShadow: `inset 0 0 0 1px ${Z.line}` }}>
    <Thumb src={a.thumb} w={96} h={54} />
    <div>
      <div style={{ font: `500 15px/1.3 ${SANS}`, color: Z.text }}>{a.name}</div>
      <div style={{ font: `400 13px/1.3 ${SANS}`, color: Z.faint }}>{a.kind ?? 'Video'}</div>
    </div>
  </div>
);

const Ring: React.FC<{ f: number; size: number }> = ({ f, size }) => (
  <div style={{ width: size, height: size, borderRadius: '50%', border: '2px solid rgba(255,255,255,0.16)', borderTopColor: Z.orange, transform: `rotate(${f * 14}deg)`, flex: 'none' }} />
);

const Block: React.FC<{ b: ChatBlock; f: number; colW: number }> = ({ b, f, colW }) => {
  if (b.kind === 'text') return <Md text={streamed(b.text, f, b.at, b.wps ?? 22).shown} />;
  if (b.kind === 'tool') {
    const k = settle(f, b.at, 10);
    const done = f >= b.doneAt;
    return (
      <div style={{ display: 'flex', alignItems: 'center', gap: 12, padding: '8px 14px 8px 9px', borderRadius: 12, background: 'rgba(255,255,255,0.035)', boxShadow: `inset 0 0 0 1px ${Z.line}`, font: `400 15px/1.3 ${SANS}`, color: Z.dim, opacity: prog(f, b.at, b.at + 5), transform: `translateY(${(1 - k) * 8}px)` }}>
        <IconTile src={b.icon} glyph={b.glyph} size={28} />
        <div style={{ flex: 1, minWidth: 0, whiteSpace: 'nowrap', overflow: 'hidden' }}>
          <span style={{ color: Z.text, fontWeight: 500 }}>{b.label}</span>
          {b.detail ? <span>{` · ${b.detail}`}</span> : null}
        </div>
        {done ? (
          <>
            {b.result ? <span style={{ color: Z.faint, whiteSpace: 'nowrap', opacity: prog(f, b.doneAt, b.doneAt + 5) }}>{b.result}</span> : null}
            <Glyph name="check" size={16} color="#8FC28A" />
          </>
        ) : (
          <Ring f={f} size={15} />
        )}
      </div>
    );
  }
  const gap = 8;
  const w = (colW - gap * (b.cols - 1)) / b.cols;
  const h = w / (b.aspect ?? 16 / 9);
  return (
    <div style={{ display: 'grid', gridTemplateColumns: `repeat(${b.cols}, ${w}px)`, gap }}>
      {b.items.map((it, i) => {
        const t0 = b.at + i * 3;
        const k = settle(f, t0, 10);
        return (
          <div key={i} style={{ position: 'relative', width: w, height: h, borderRadius: 10, overflow: 'hidden', background: '#1B1B1A', opacity: prog(f, t0, t0 + 5), transform: `scale(${0.94 + 0.06 * k})` }}>
            {f < t0 ? null : it.video ? (
              <Sequence from={t0} layout="none">
                <Loop durationInFrames={it.frames ?? 45} layout="none">
                  <OffthreadVideo src={it.src} muted style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover' }} />
                </Loop>
              </Sequence>
            ) : (
              <Img src={it.src} style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover' }} />
            )}
            {it.label ? (
              <div style={{ position: 'absolute', left: 0, right: 0, bottom: 0, padding: '16px 9px 6px', background: 'linear-gradient(180deg, rgba(0,0,0,0), rgba(0,0,0,0.62))', font: `500 12px/1 ${SANS}`, color: '#fff' }}>{it.label}</div>
            ) : null}
          </div>
        );
      })}
    </div>
  );
};

const ToolsMenu: React.FC<{ tools: NonNullable<ClaudeChatProps['tools']>; f: number }> = ({ tools, f }) => {
  const k = prog(f, tools.open, tools.open + 5) * (1 - prog(f, tools.close, tools.close + 6));
  return (
    <div style={{ position: 'absolute', left: 54, bottom: 58, width: 280, padding: '10px 8px 8px', borderRadius: 14, background: Z.input, boxShadow: `inset 0 0 0 1px ${Z.line}, 0 14px 40px rgba(0,0,0,0.45)`, opacity: k, transform: `translateY(${(1 - k) * 8}px) scale(${0.97 + 0.03 * k})`, transformOrigin: '20px 100%', zIndex: 2 }}>
      <div style={{ padding: '2px 10px 8px', font: `500 13px/1 ${SANS}`, color: Z.faint }}>Connectors</div>
      {tools.items.map((it) => {
        const on = it.onAt !== undefined ? prog(f, it.onAt, it.onAt + 5) : it.on ? 1 : 0;
        return (
          <div key={it.name} style={{ display: 'flex', alignItems: 'center', gap: 12, height: 40, padding: '0 10px', borderRadius: 9, background: it.onAt !== undefined && f >= it.onAt - 8 && f < it.onAt + 14 ? 'rgba(255,255,255,0.06)' : 'transparent', font: `400 15px/1 ${SANS}`, color: Z.text }}>
            <IconTile src={it.icon} glyph={it.glyph} size={24} />
            <div style={{ flex: 1 }}>{it.name}</div>
            <div style={{ position: 'relative', width: 34, height: 20, borderRadius: 10, background: on > 0.5 ? Z.send : 'rgba(255,255,255,0.18)' }}>
              <div style={{ position: 'absolute', top: 2, left: 2 + 14 * on, width: 16, height: 16, borderRadius: 8, background: '#fff' }} />
            </div>
          </div>
        );
      })}
    </div>
  );
};
