// Finder in dark mode: sidebar, toolbar and an icon view. Videos and images show their thumbnails
// the way Finder does; a selection can move from item to item.
import React from 'react';
import { Img, useCurrentFrame } from 'remotion';
import { Glyph } from '../icons';
import { MAC, SANS } from '../theme';
import { Lights, Window, type WindowProps } from '../Window';

export type FinderItem = { name: string; kind: 'folder' | 'video' | 'image' | 'doc'; thumb?: string; duration?: string };

export type FinderProps = Omit<WindowProps, 'titlebar' | 'children'> & {
  folder?: string;
  items: FinderItem[];
  /** Selected item by frame: [[fromFrame, index], ...]. */
  select?: [number, number][];
  cols?: number;
};

const SIDE = [
  ['Favorites', ''],
  ['airdrop', 'AirDrop'],
  ['clock', 'Recents'],
  ['apps', 'Applications'],
  ['desktop', 'Desktop'],
  ['doc', 'Documents'],
  ['download', 'Downloads'],
  ['iCloud', ''],
  ['cloud', 'iCloud Drive'],
  ['Locations', ''],
  ['disk', 'Macintosh HD'],
];

export const FolderIcon: React.FC<{ size: number }> = ({ size }) => (
  <svg width={size} height={size * 0.8} viewBox="0 0 100 80">
    <defs>
      <linearGradient id="fo-b" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor="#7CC4F4" />
        <stop offset="1" stopColor="#4BA3E3" />
      </linearGradient>
    </defs>
    <path d="M6 10 A6 6 0 0 1 12 4 H36 L44 12 H88 A6 6 0 0 1 94 18 V70 A6 6 0 0 1 88 76 H12 A6 6 0 0 1 6 70 Z" fill="#3E8FD0" />
    <path d="M6 22 A6 6 0 0 1 12 16 H88 A6 6 0 0 1 94 22 V70 A6 6 0 0 1 88 76 H12 A6 6 0 0 1 6 70 Z" fill="url(#fo-b)" />
    <path d="M6 22 A6 6 0 0 1 12 16 H88 A6 6 0 0 1 94 22" fill="none" stroke="rgba(255,255,255,0.45)" strokeWidth="1.2" />
  </svg>
);

export const Finder: React.FC<FinderProps> = ({ folder = 'Content', items, select = [], cols = 5, active = true, ...win }) => {
  const f = useCurrentFrame();
  let sel = -1;
  for (const [at, i] of select) if (f >= at) sel = i;
  const sideW = 220;
  return (
    <Window {...win} active={active} titlebar="none" bg="#1E1E1E">
      <div style={{ position: 'absolute', left: 0, top: 0, bottom: 0, width: sideW, background: 'rgba(42,42,44,0.96)', borderRight: '1px solid rgba(0,0,0,0.5)', font: `500 15px/1.2 ${SANS}` }}>
        <Lights active={active} y={26} />
        <div style={{ position: 'absolute', left: 12, right: 12, top: 56 }}>
          {SIDE.map(([g, l]) =>
            l ? (
              <div key={l} style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '6px 10px', borderRadius: 6, background: l === 'Documents' ? 'rgba(255,255,255,0.09)' : 'transparent', color: MAC.text }}>
                <Glyph name={g} size={17} color="#3B9BFF" />
                {l}
              </div>
            ) : (
              <div key={g} style={{ margin: '14px 10px 6px', font: `600 12.5px/1 ${SANS}`, color: MAC.textFaint }}>{g}</div>
            ),
          )}
        </div>
      </div>
      <div style={{ position: 'absolute', left: sideW, right: 0, top: 0, height: 54, display: 'flex', alignItems: 'center', gap: 16, padding: '0 18px', borderBottom: '1px solid rgba(0,0,0,0.5)', background: '#2A2A2A' }}>
        <Glyph name="back" size={18} color={MAC.textDim} />
        <Glyph name="forward" size={18} color={MAC.textFaint} />
        <span style={{ font: `700 17px/1 ${SANS}`, color: MAC.text, marginLeft: 6 }}>{folder}</span>
        <div style={{ flex: 1 }} />
        <Glyph name="grid" size={18} color={MAC.text} />
        <Glyph name="list" size={18} color={MAC.textDim} />
        <Glyph name="share" size={18} color={MAC.textDim} />
        <Glyph name="tag" size={18} color={MAC.textDim} />
        <Glyph name="search" size={18} color={MAC.textDim} />
      </div>
      <div style={{ position: 'absolute', left: sideW + 24, right: 24, top: 78, display: 'grid', gridTemplateColumns: `repeat(${cols}, 1fr)`, rowGap: 26, font: `400 14px/1.3 ${SANS}`, color: MAC.text }}>
        {items.map((it, i) => (
          <div key={it.name} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 8 }}>
            <div style={{ height: 104, width: 132, display: 'flex', alignItems: 'center', justifyContent: 'center', borderRadius: 8, background: sel === i ? 'rgba(255,255,255,0.1)' : 'transparent' }}>
              {it.kind === 'folder' ? (
                <FolderIcon size={96} />
              ) : it.thumb ? (
                <div style={{ position: 'relative', width: 120, height: 68, borderRadius: 4, overflow: 'hidden', boxShadow: '0 0 0 1px rgba(255,255,255,0.12), 0 3px 8px rgba(0,0,0,0.4)' }}>
                  <Img src={it.thumb} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                  {it.kind === 'video' ? <div style={{ position: 'absolute', right: 4, bottom: 4, padding: '1px 5px', borderRadius: 3, background: 'rgba(0,0,0,0.6)', font: `500 10px/1.3 ${SANS}` }}>{it.duration ?? '0:42'}</div> : null}
                </div>
              ) : (
                <div style={{ width: 62, height: 80, borderRadius: 3, background: '#F2F2F2', boxShadow: '0 2px 6px rgba(0,0,0,0.4)' }} />
              )}
            </div>
            <span style={{ maxWidth: 140, textAlign: 'center', padding: '2px 6px', borderRadius: 4, background: sel === i ? MAC.accent : 'transparent', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{it.name}</span>
          </div>
        ))}
      </div>
    </Window>
  );
};
