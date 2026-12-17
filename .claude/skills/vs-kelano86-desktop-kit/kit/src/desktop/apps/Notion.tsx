// Notion's desktop app in dark mode: the sidebar, the top bar with breadcrumbs, and a page built
// from blocks. To-dos tick at their own frames; a block can type in.
import React from 'react';
import { useCurrentFrame } from 'remotion';
import { Glyph } from '../icons';
import { SANS } from '../theme';
import { prog, settle } from '../time';
import { caretOn, typed, type TypeOpts } from '../typing';
import { Lights, Window, type WindowProps } from '../Window';

const N = {
  side: '#202020',
  page: '#191919',
  text: '#E6E6E4',
  dim: '#9B9B9B',
  faint: '#6B6B6B',
  line: 'rgba(255,255,255,0.08)',
  hover: 'rgba(255,255,255,0.055)',
  blue: '#2383E2',
  callout: '#252525',
};

export type NotionBlock =
  | { type: 'h1' | 'h2' | 'h3' | 'text'; text: string; at?: number; typeAt?: number; opts?: TypeOpts }
  | { type: 'todo'; text: string; doneAt?: number; done?: boolean; at?: number }
  | { type: 'bullet'; text: string; at?: number }
  | { type: 'callout'; text: string; at?: number }
  | { type: 'divider'; at?: number }
  | { type: 'props'; rows: [string, React.ReactNode][]; at?: number };

export type NotionProps = Omit<WindowProps, 'titlebar' | 'children'> & {
  workspace?: string;
  path?: string[];
  title: string;
  blocks: NotionBlock[];
  pages?: { name: string; active?: boolean; indent?: number }[];
};

export const Tag: React.FC<{ text: string; color?: string; bg?: string }> = ({ text, color = '#D3E5EF', bg = 'rgba(35,131,226,0.32)' }) => (
  <span style={{ padding: '2px 8px', borderRadius: 4, background: bg, color, font: `400 15px/1.4 ${SANS}` }}>{text}</span>
);

export const Notion: React.FC<NotionProps> = ({
  workspace = 'Studio', path = ['Content', 'Videos'], title, blocks, active = true,
  pages = [{ name: 'Content calendar' }, { name: 'Videos' }, { name: title, active: true, indent: 1 }, { name: 'Ideas' }, { name: 'Shoot list' }, { name: 'Archive' }],
  ...win
}) => {
  const f = useCurrentFrame();
  const sideW = 270;
  return (
    <Window {...win} active={active} titlebar="none" bg={N.page}>
      <div style={{ position: 'absolute', left: 0, top: 0, bottom: 0, width: sideW, background: N.side, font: `500 15px/1.2 ${SANS}`, color: N.dim }}>
        <Lights active={active} y={22} />
        <div style={{ position: 'absolute', left: 14, right: 14, top: 48 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '6px 8px', color: N.text, fontWeight: 600 }}>
            <div style={{ width: 24, height: 24, borderRadius: 5, background: '#F5F0E8', color: '#0A0A0A', font: `700 13px/24px ${SANS}`, textAlign: 'center' }}>{workspace[0]}</div>
            {workspace}
            <Glyph name="chevronDown" size={13} color={N.faint} />
          </div>
          {[['search', 'Search'], ['home', 'Home'], ['inbox', 'Inbox']].map(([g, l]) => (
            <div key={l} style={{ display: 'flex', alignItems: 'center', gap: 12, padding: '7px 10px' }}><Glyph name={g} size={17} color={N.dim} />{l}</div>
          ))}
          <div style={{ marginTop: 18, padding: '0 10px', font: `500 13px/1 ${SANS}`, color: N.faint }}>Teamspaces</div>
          {pages.map((p) => (
            <div key={p.name} style={{ display: 'flex', alignItems: 'center', gap: 10, marginTop: 4, padding: `7px 10px 7px ${10 + (p.indent ?? 0) * 18}px`, borderRadius: 6, background: p.active ? N.hover : 'transparent', color: p.active ? N.text : N.dim, whiteSpace: 'nowrap', overflow: 'hidden' }}>
              <Glyph name={p.active ? 'film' : 'page'} size={17} color={p.active ? N.text : N.dim} />{p.name}
            </div>
          ))}
        </div>
      </div>
      <div style={{ position: 'absolute', left: sideW, right: 0, top: 0, height: 46, display: 'flex', alignItems: 'center', gap: 8, padding: '0 18px', font: `400 15px/1 ${SANS}`, color: N.dim }}>
        {[...path, title].map((p, i, a) => (
          <React.Fragment key={i}>
            <span style={{ color: i === a.length - 1 ? N.text : N.dim }}>{p}</span>
            {i < a.length - 1 ? <span style={{ color: N.faint }}>/</span> : null}
          </React.Fragment>
        ))}
        <div style={{ flex: 1 }} />
        <span style={{ color: N.faint }}>Edited just now</span>
        <span style={{ marginLeft: 14, color: N.text }}>Share</span>
        <Glyph name="star" size={17} color={N.dim} style={{ marginLeft: 12 }} />
        <Glyph name="dots" size={17} color={N.dim} style={{ marginLeft: 8 }} />
      </div>
      <div style={{ position: 'absolute', left: sideW, right: 0, top: 46, bottom: 0, overflow: 'hidden' }}>
        <div style={{ width: Math.min(760, win.rect.w - sideW - 120), margin: '0 auto', paddingTop: 56, font: `400 17px/1.6 ${SANS}`, color: N.text }}>
          <div style={{ width: 64, height: 64, borderRadius: 12, background: '#2C2C2C', display: 'flex', alignItems: 'center', justifyContent: 'center' }}><Glyph name="film" size={40} color="#D8D8D6" /></div>
          <div style={{ marginTop: 20, font: `700 42px/1.2 ${SANS}`, letterSpacing: '-0.01em' }}>{title}</div>
          <div style={{ marginTop: 18 }}>
            {blocks.map((b, i) => <Block key={i} b={b} f={f} />)}
          </div>
        </div>
      </div>
    </Window>
  );
};

const Block: React.FC<{ b: NotionBlock; f: number }> = ({ b, f }) => {
  if (b.at !== undefined && f < b.at) return null;
  const rise = b.at !== undefined ? prog(f, b.at, b.at + 8) : 1;
  const wrap: React.CSSProperties = { opacity: rise, transform: `translateY(${(1 - rise) * 6}px)` };
  if (b.type === 'divider') return <div style={{ ...wrap, height: 1, background: N.line, margin: '14px 0' }} />;
  if (b.type === 'props') {
    return (
      <div style={{ ...wrap, margin: '4px 0 18px', display: 'grid', gridTemplateColumns: '160px 1fr', rowGap: 10, font: `400 15px/1.6 ${SANS}` }}>
        {b.rows.map(([k, v], i) => (
          <React.Fragment key={i}>
            <span style={{ color: N.dim }}>{k}</span>
            <span>{v}</span>
          </React.Fragment>
        ))}
      </div>
    );
  }
  if (b.type === 'todo') {
    const d = b.done || (b.doneAt !== undefined && f >= b.doneAt);
    const pop = b.doneAt !== undefined ? settle(f, b.doneAt, 10) : 1;
    return (
      <div style={{ ...wrap, display: 'flex', alignItems: 'center', gap: 12, padding: '3px 0' }}>
        <div style={{ width: 18, height: 18, borderRadius: 3, flex: 'none', background: d ? N.blue : 'transparent', boxShadow: d ? 'none' : `inset 0 0 0 1.5px ${N.dim}`, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${d ? 0.85 + 0.15 * pop : 1})` }}>
          {d ? <Glyph name="check" size={14} color="#fff" /> : null}
        </div>
        <span style={{ color: d ? N.faint : N.text, textDecoration: d ? 'line-through' : 'none', textDecorationColor: N.faint }}>{b.text}</span>
      </div>
    );
  }
  if (b.type === 'bullet') return <div style={{ ...wrap, display: 'flex', gap: 12, padding: '2px 0 2px 6px' }}><span>•</span><span>{b.text}</span></div>;
  if (b.type === 'callout') {
    return (
      <div style={{ ...wrap, display: 'flex', gap: 14, padding: '16px 18px', margin: '10px 0', borderRadius: 6, background: N.callout }}>
        <Glyph name="pencil" size={20} color={N.dim} style={{ marginTop: 4 }} />
        <span>{b.text}</span>
      </div>
    );
  }
  const t = b.typeAt !== undefined ? typed(b.text, f, b.typeAt, b.opts) : { shown: b.text, typing: false, done: true };
  const size = b.type === 'h1' ? 30 : b.type === 'h2' ? 24 : b.type === 'h3' ? 20 : 17;
  const weight = b.type === 'text' ? 400 : 600;
  const showCaret = b.typeAt !== undefined && f >= b.typeAt - 6 && !t.done ? caretOn(f, t.typing) : false;
  return (
    <div style={{ ...wrap, font: `${weight} ${size}px/1.5 ${SANS}`, margin: b.type === 'text' ? '4px 0' : '22px 0 6px', minHeight: size * 1.5 }}>
      {t.shown}
      {showCaret ? <span style={{ display: 'inline-block', width: 1.8, height: size * 1.15, marginLeft: 1, background: N.text, verticalAlign: -size * 0.2 }} /> : null}
    </div>
  );
};
