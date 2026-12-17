// The menu bar every real Mac shows. The bold name follows the app in
// front; the menus are that app's own.
import React from 'react';
import { AppleLogo, Glyph } from './icons';
import { SANS, SCREEN } from './theme';

export const MENU_H = 32;

const MENUS: Record<string, string[]> = {
  Finder: ['File', 'Edit', 'View', 'Go', 'Window', 'Help'],
  Chrome: ['File', 'Edit', 'View', 'History', 'Bookmarks', 'Profiles', 'Tab', 'Window', 'Help'],
  Notion: ['File', 'Edit', 'View', 'History', 'Window', 'Help'],
  Claude: ['File', 'Edit', 'View', 'Window', 'Help'],
  Terminal: ['Shell', 'Edit', 'View', 'Window', 'Help'],
  Blender: ['File', 'Edit', 'Window', 'Help'],
  'DaVinci Resolve': ['File', 'Edit', 'Trim', 'Timeline', 'Clip', 'Mark', 'View', 'Playback', 'Fusion', 'Color', 'Fairlight', 'Workspace', 'Help'],
};

export const MenuBar: React.FC<{ app?: string; time?: string }> = ({ app = 'Finder', time = 'Sat 6 Dec  10:42' }) => {
  const menus = MENUS[app] ?? ['File', 'Edit', 'View', 'Window', 'Help'];
  const item: React.CSSProperties = { font: `500 15px/1 ${SANS}`, color: 'rgba(255,255,255,0.92)', letterSpacing: '0.005em' };
  return (
    <div
      style={{
        position: 'absolute', left: 0, top: 0, width: SCREEN.w, height: MENU_H,
        background: 'rgba(18,18,20,0.32)', backdropFilter: 'blur(30px) saturate(160%)',
        display: 'flex', alignItems: 'center', padding: '0 18px', gap: 22,
        textShadow: '0 1px 2px rgba(0,0,0,0.25)',
      }}
    >
      <div style={{ marginRight: 4, marginTop: -2 }}>
        <AppleLogo size={15} color="rgba(255,255,255,0.95)" />
      </div>
      <span style={{ ...item, fontWeight: 700 }}>{app}</span>
      {menus.map((m) => (
        <span key={m} style={item}>{m}</span>
      ))}
      <div style={{ flex: 1 }} />
      <div style={{ display: 'flex', alignItems: 'center', gap: 18, color: 'rgba(255,255,255,0.92)' }}>
        <svg width="26" height="13" viewBox="0 0 26 13">
          <rect x="0.6" y="0.6" width="22" height="11.8" rx="3.2" fill="none" stroke="rgba(255,255,255,0.55)" strokeWidth="1.1" />
          <rect x="2.4" y="2.4" width="15.5" height="8.2" rx="1.8" fill="rgba(255,255,255,0.92)" />
          <rect x="23.6" y="4.4" width="1.6" height="4.2" rx="0.8" fill="rgba(255,255,255,0.55)" />
        </svg>
        <Glyph name="wifi" size={17} color="rgba(255,255,255,0.92)" />
        <Glyph name="search" size={16} color="rgba(255,255,255,0.92)" />
        <Glyph name="toggles" size={17} color="rgba(255,255,255,0.92)" />
        <span style={{ ...item, fontWeight: 500 }}>{time}</span>
      </div>
    </div>
  );
};
