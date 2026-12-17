// Google Chrome in dark mode: tab strip with the traffic lights, toolbar, omnibox. The page is a
// real capture of the site (scripts/capture.mjs, 4x for a 4K video) that scrolls, or any
// children. The URL types into the omnibox.
import React from 'react';
import { Img, useCurrentFrame } from 'remotion';
import { Glyph } from '../icons';
import { SANS, type Rect } from '../theme';
import { prog, track, type Key } from '../time';
import { caretOn, typed, type TypeOpts } from '../typing';
import { Lights, Window, type WindowProps } from '../Window';

const C = {
  frame: '#1F2023',
  frameInactive: '#2A2B2E',
  tab: '#3A3B3F',
  toolbar: '#3A3B3F',
  omni: '#28292C',
  text: '#E8EAED',
  dim: '#9AA0A6',
  blue: '#8AB4F8',
};

export type ChromeTab = { title: string; favicon?: React.ReactNode };

export const TAB_H = 46;
export const TOOL_H = 50;
export const CHROME_TOP = TAB_H + TOOL_H;

export type ChromeProps = Omit<WindowProps, 'titlebar' | 'children'> & {
  tabs?: ChromeTab[];
  activeTab?: number;
  /** The address. Shown whole unless `typeUrl` types it in. */
  url?: string;
  typeUrl?: { at: number; opts?: TypeOpts };
  /** Frame Return is pressed: the page loads from here. Without it the page is already there. */
  go?: number;
  /** A captured page: image, its CSS width when captured, and scroll keys in page px. */
  page?: { src: string; width: number; scroll?: Key<number>[] };
  /** The letter on the profile button. */
  profile?: string;
  children?: React.ReactNode;
};

/** A plain favicon: the tab title's first letter. Pass `favicon` on a tab for a real one. */
const Favicon: React.FC<{ letter?: string; color?: string }> = ({ letter = '•', color = '#F2B33D' }) => (
  <div style={{ width: 18, height: 18, borderRadius: 5, background: '#111', color, font: `700 12px/18px ${SANS}`, textAlign: 'center' }}>{letter}</div>
);

export const Chrome: React.FC<ChromeProps> = ({ tabs = [{ title: 'New Tab' }], activeTab = 0, url = '', typeUrl, go, page, profile = 'A', children, active = true, ...win }) => {
  const f = useCurrentFrame();
  const r: Rect = win.rect;
  const t = typeUrl ? typed(url, f, typeUrl.at, typeUrl.opts) : { shown: url, typing: false, done: true };
  const editing = typeUrl && f >= typeUrl.at - 6 && (go === undefined || f < go);
  const loading = go !== undefined && f >= go && f < go + 22;
  const loaded = go === undefined || f >= go + 8;
  const pageO = go === undefined ? 1 : prog(f, go + 6, go + 16);
  const [host, ...rest] = (t.shown || '').split('/');
  const path = rest.length ? `/${rest.join('/')}` : '';
  return (
    <Window {...win} active={active} titlebar="none" bg="#FFFFFF">
      {/* tab strip */}
      <div style={{ position: 'absolute', left: 0, right: 0, top: 0, height: TAB_H, background: active ? C.frame : C.frameInactive }}>
        <Lights active={active} y={TAB_H / 2 + 1} />
        <div style={{ position: 'absolute', left: 92, bottom: 0, display: 'flex', alignItems: 'flex-end' }}>
          {tabs.map((tab, i) => {
            const on = i === activeTab;
            return (
              <div
                key={i}
                style={{
                  position: 'relative', width: 250, height: 36, marginRight: 2, padding: '0 12px', display: 'flex', alignItems: 'center', gap: 10,
                  background: on ? C.tab : 'transparent', borderRadius: '10px 10px 0 0',
                  font: `500 14px/1 ${SANS}`, color: on ? C.text : C.dim,
                }}
              >
                {on && loading ? (
                  <svg width="18" height="18" viewBox="0 0 18 18" style={{ transform: `rotate(${f * 24}deg)` }}>
                    <path d="M9 2 A7 7 0 1 1 2 9" fill="none" stroke={C.blue} strokeWidth="2.2" strokeLinecap="round" />
                  </svg>
                ) : (
                  tab.favicon ?? (tab.title === 'New Tab' ? <Glyph name="doc" size={16} color={C.dim} /> : <Favicon letter={tab.title.trim()[0]?.toUpperCase()} />)
                )}
                <span style={{ flex: 1, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'clip' }}>{tab.title}</span>
                <Glyph name="close" size={14} color={C.dim} />
              </div>
            );
          })}
          <div style={{ height: 36, width: 34, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <Glyph name="plus" size={16} color={C.dim} />
          </div>
        </div>
      </div>
      {/* toolbar */}
      <div style={{ position: 'absolute', left: 0, right: 0, top: TAB_H, height: TOOL_H, background: C.toolbar, display: 'flex', alignItems: 'center', gap: 18, padding: '0 16px' }}>
        <Glyph name="back" size={18} color={C.text} />
        <Glyph name="forward" size={18} color={C.dim} />
        <Glyph name="reload" size={18} color={C.text} />
        <div
          style={{
            flex: 1, height: 36, borderRadius: 18, background: editing ? '#1F2023' : C.omni, display: 'flex', alignItems: 'center', gap: 12, padding: '0 16px',
            boxShadow: editing ? `inset 0 0 0 2px ${C.blue}` : 'none',
          }}
        >
          <Glyph name={editing ? 'search' : 'tune'} size={16} color={C.dim} />
          <span style={{ font: `400 16px/1 ${SANS}`, color: C.text, whiteSpace: 'pre' }}>
            {host}
            <span style={{ color: editing ? C.text : C.dim }}>{path}</span>
            {editing && caretOn(f, t.typing) ? <span style={{ display: 'inline-block', width: 1.6, height: 19, marginLeft: 1, background: C.text, verticalAlign: -4 }} /> : null}
          </span>
          <div style={{ flex: 1 }} />
          <Glyph name="star" size={16} color={C.dim} />
        </div>
        <Glyph name="puzzle" size={18} color={C.dim} />
        <div style={{ width: 26, height: 26, borderRadius: 13, background: 'linear-gradient(135deg,#D67134,#7A3418)', color: '#fff', font: `600 13px/26px ${SANS}`, textAlign: 'center' }}>{profile}</div>
        <Glyph name="dots" size={18} color={C.dim} />
      </div>
      {/* page */}
      <div style={{ position: 'absolute', left: 0, right: 0, top: CHROME_TOP, bottom: 0, overflow: 'hidden', background: '#0A0A0A' }}>
        {/* a new window's New Tab page, cleared when the site starts to paint */}
        {go !== undefined && f < go + 6 ? <NewTabPage /> : null}
        {loaded && page ? (
          <Img
            src={page.src}
            style={{
              position: 'absolute', left: 0, top: 0, width: r.w,
              transform: `translateY(${-(page.scroll ? track(f, page.scroll) : 0) * (r.w / page.width)}px)`,
              opacity: pageO,
            }}
          />
        ) : null}
        {loaded && !page ? <div style={{ position: 'absolute', inset: 0, opacity: pageO }}>{children}</div> : null}
        {loading ? (
          <div style={{ position: 'absolute', left: 0, top: 0, height: 3, width: `${prog(f, go!, go! + 20, (x) => 1 - Math.pow(1 - x, 3)) * 100}%`, background: C.blue }} />
        ) : null}
      </div>
    </Window>
  );
};

/** Chrome's New Tab page in dark mode: the search box and a row of shortcuts. */
const NewTabPage: React.FC<{ shortcuts?: string[] }> = ({ shortcuts = ['Notion', 'YouTube', 'GitHub', 'Claude', 'Figma'] }) => (
  <div style={{ position: 'absolute', inset: 0, background: '#202124', display: 'flex', flexDirection: 'column', alignItems: 'center', paddingTop: '22%' }}>
    <div style={{ width: 580, height: 48, borderRadius: 24, background: '#303134', display: 'flex', alignItems: 'center', gap: 14, padding: '0 20px', boxSizing: 'border-box', font: `400 16px/1 ${SANS}`, color: C.dim }}>
      <Glyph name="search" size={18} color={C.dim} />
      Search Google or type a URL
      <div style={{ flex: 1 }} />
      <Glyph name="mic" size={18} color={C.dim} />
    </div>
    <div style={{ display: 'flex', gap: 30, marginTop: 36 }}>
      {shortcuts.map((s) => (
        <div key={s} style={{ width: 92, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 10 }}>
          <div style={{ width: 52, height: 52, borderRadius: 26, background: '#303134', display: 'flex', alignItems: 'center', justifyContent: 'center', font: `600 18px/1 ${SANS}`, color: C.text }}>{s[0]}</div>
          <span style={{ font: `400 13px/1.2 ${SANS}`, color: C.text }}>{s}</span>
        </div>
      ))}
    </div>
  </div>
);

/** Where a point of the captured page lands on screen (to aim highlights and the cursor). */
export const pageToScreen = (rect: Rect, page: { width: number }, px: number, py: number, scrollY = 0) => {
  const k = rect.w / page.width;
  return { x: rect.x + px * k, y: rect.y + CHROME_TOP + (py - scrollY) * k, k };
};
