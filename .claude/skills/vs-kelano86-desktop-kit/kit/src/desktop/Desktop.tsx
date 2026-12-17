// The whole Mac: wallpaper, windows, marks, menu bar, Dock and pointer, in that order from back to
// front, on the virtual screen. Wrap it in a Camera to frame it.
import React from 'react';
import { Cursor, type CursorKey } from './Cursor';
import { Dock, type DockProps } from './Dock';
import { MenuBar } from './MenuBar';
import { SCREEN } from './theme';
import { Wallpaper, type WallpaperName } from './Wallpaper';

export type DesktopProps = {
  wallpaper?: WallpaperName | string;
  /** The app in front: names the menu bar. */
  app?: string;
  time?: string;
  menuBar?: boolean;
  dock?: DockProps | false;
  cursor?: CursorKey[];
  /** Highlights, spotlights and click rings: drawn over the windows, under the menu bar and Dock. */
  overlays?: React.ReactNode;
  children?: React.ReactNode;
};

export const Desktop: React.FC<DesktopProps> = ({ wallpaper = 'ember', app = 'Finder', time, menuBar = true, dock = {}, cursor, overlays, children }) => (
  <div style={{ position: 'absolute', left: 0, top: 0, width: SCREEN.w, height: SCREEN.h, overflow: 'hidden' }}>
    <Wallpaper name={wallpaper} />
    {children}
    {overlays}
    {menuBar ? <MenuBar app={app} time={time} /> : null}
    {dock !== false ? <Dock {...dock} /> : null}
    {cursor ? <Cursor keys={cursor} /> : null}
  </div>
);
