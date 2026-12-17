// The kit's showcase: one working session across every app, 36 s. It doubles as the worked
// example to copy from: every beat is absolute frames, the cursor arrives where things get clicked,
// windows open out of their Dock icons, and the camera has one key list per format (16:9 frames the
// windows, 9:16 follows the detail at a 600-unit-wide crop so it fills the height).
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { Blender } from '../apps/Blender';
import { Chrome } from '../apps/Chrome';
import { ClaudeChat } from '../apps/ClaudeChat';
import { ClaudeCode } from '../apps/ClaudeCode';
import { Finder } from '../apps/Finder';
import { Notion, Tag } from '../apps/Notion';
import { Resolve } from '../apps/Resolve';
import { Camera, type CamKey } from '../Camera';
import type { CursorKey } from '../Cursor';
import { Desktop } from '../Desktop';
import { dockIcon } from '../Dock';
import { ClickRing } from '../overlays';
import { asset, type Rect } from '../theme';
import { typeFrames } from '../typing';

export const DEMO_FRAMES = 1080;

// ---- where things are ----------------------------------------------------------------------
const FIN: Rect = { x: 150, y: 120, w: 1060, h: 620 };
const CHR: Rect = { x: 330, y: 64, w: 1400, h: 870 };
const CC: Rect = { x: 200, y: 100, w: 1200, h: 800 };
const NOT: Rect = { x: 640, y: 96, w: 1140, h: 800 };
const BL: Rect = { x: 120, y: 56, w: 1580, h: 900 };
const RS: Rect = { x: 220, y: 64, w: 1560, h: 890 };
const CH: Rect = { x: 400, y: 100, w: 1260, h: 830 };
/** 9:16 only: a narrow Claude window, sidebar collapsed, so the whole conversation fits the crop. */
const CHP: Rect = { x: 790, y: 120, w: 580, h: 800 };

const dock = {
  chrome: dockIcon('chrome'),
  terminal: dockIcon('terminal'),
  notion: dockIcon('notion'),
  blender: dockIcon('blender'),
  resolve: dockIcon('resolve'),
  claude: dockIcon('claude'),
};

/** Centre of a Finder icon-view item (5 columns, 160-unit rows). */
const finderItem = (i: number) => {
  const colW = (FIN.w - 268) / 5;
  return { x: FIN.x + 244 + colW * ((i % 5) + 0.5), y: FIN.y + 78 + Math.floor(i / 5) * 160 + 52 };
};

// ---- when things happen ----------------------------------------------------------------------
const T = {
  select: 34,
  chrome: 92,
  url: 126,
  terminal: 262,
  prompt: 290,
  notion: 500,
  blender: 606,
  resolve: 716,
  claude: 836,
  ask: 860,
};
const URL_TEXT = 'localhost:3000';
const GO = T.url + typeFrames(URL_TEXT) + 8;
const PROMPT = 'add a pricing section, then run the build';
const SUBMIT = T.prompt + typeFrames(PROMPT, { cps: 17 }) + 8;
const ASK = 'One-line hook for this video?';
const SEND = T.ask + typeFrames(ASK, { cps: 17 }) + 8;

const FRONT: [number, string][] = [[0, 'Finder'], [T.chrome, 'Chrome'], [T.terminal, 'Terminal'], [T.notion, 'Notion'], [T.blender, 'Blender'], [T.resolve, 'DaVinci Resolve'], [T.claude, 'Claude']];
const frontAt = (f: number) => FRONT.filter(([at]) => f >= at).pop()![1];

// ---- the pointer ----------------------------------------------------------------------------
const item = finderItem(6);
const CURSOR: CursorKey[] = [
  { f: 0, x: 1060, y: 700 },
  { f: T.select, x: item.x, y: item.y, click: true },
  { f: T.chrome, x: dock.chrome.cx, y: dock.chrome.cy - 6, click: true },
  { f: GO + 6, x: 1320, y: 640 },
  { f: T.terminal, x: dock.terminal.cx, y: dock.terminal.cy - 6, click: true },
  { f: T.terminal + 50, x: 1480, y: 620 },
  { f: T.notion, x: dock.notion.cx, y: dock.notion.cy - 6, click: true },
  { f: T.notion + 44, x: 1560, y: 760 },
  { f: T.blender, x: dock.blender.cx, y: dock.blender.cy - 6, click: true },
  { f: T.blender + 46, x: 820, y: 520 },
  { f: T.resolve, x: dock.resolve.cx, y: dock.resolve.cy - 6, click: true },
  { f: T.resolve + 50, x: 1080, y: 800 },
  { f: T.claude, x: dock.claude.cx, y: dock.claude.cy - 6, click: true },
  { f: T.claude + 40, x: 1610, y: 760 },
];
const CLICKS = CURSOR.filter((k) => k.click);

// ---- the camera -----------------------------------------------------------------------------
/** A 9:16 crop that fills the frame: w screen units wide, centred on (cx, cy), kept on the screen. */
const P = (f: number, cx: number, cy: number, w = 600, extra: Partial<CamKey> = {}): CamKey => {
  const h = (w * 16) / 9;
  const x = Math.max(0, Math.min(1920 - w, cx - w / 2));
  const y = Math.max(0, Math.min(1080 - h, cy - h / 2));
  return { f, x, y, w, h, fit: 'cover', ...extra };
};

const LAND: CamKey[] = [
  { f: 0, x: 110, y: 70, w: 1200, tiltY: 4 },
  { f: 48, x: 90, y: 60, w: 1320, tiltY: 2 },
  { f: T.chrome, x: 0, y: 0, w: 1920 },
  { f: T.chrome + 24, x: 300, y: 40, w: 1460, tiltY: -2 },
  { f: T.url + 6, x: 320, y: 50, w: 820, tiltY: -6, tiltX: 3 },
  { f: GO, x: 330, y: 60, w: 860, tiltY: -5, tiltX: 2 },
  { f: GO + 22, x: 300, y: 40, w: 1460, tiltY: -3 },
  { f: T.terminal - 14, x: 320, y: 60, w: 1400, tiltY: -4 },
  { f: T.terminal, x: 0, y: 0, w: 1920 },
  { f: T.prompt - 4, x: 180, y: 80, w: 1260, tiltY: 4 },
  { f: T.prompt + 16, x: 190, y: 120, w: 900, tiltY: 6, tiltX: 3 },
  { f: SUBMIT, x: 190, y: 120, w: 940, tiltY: 5, tiltX: 2 },
  { f: SUBMIT + 30, x: 180, y: 90, w: 1240, tiltY: 3 },
  { f: T.notion - 12, x: 170, y: 90, w: 1260, tiltY: 2 },
  { f: T.notion, x: 0, y: 0, w: 1920 },
  { f: T.notion + 26, x: 600, y: 70, w: 1220, tiltY: -4 },
  { f: T.notion + 70, x: 880, y: 260, w: 900, tiltY: -6, tiltX: 2 },
  { f: T.blender, x: 0, y: 0, w: 1920 },
  { f: T.blender + 26, x: 100, y: 40, w: 1620 },
  { f: T.blender + 80, x: 140, y: 130, w: 1160, tiltY: 5, tiltX: 2 },
  { f: T.resolve, x: 0, y: 0, w: 1920 },
  { f: T.resolve + 26, x: 200, y: 44, w: 1600 },
  { f: T.resolve + 50, x: 200, y: 470, w: 1180, tiltX: 7 },
  { f: T.resolve + 104, x: 260, y: 440, w: 1260, tiltX: 6, tiltY: -2 },
  { f: T.claude, x: 0, y: 0, w: 1920 },
  { f: T.claude + 22, x: 380, y: 80, w: 1300, tiltY: -3 },
  { f: T.ask + 8, x: 700, y: 330, w: 940, tiltY: -5, tiltX: 3 },
  { f: SEND + 4, x: 700, y: 340, w: 960, tiltY: -4, tiltX: 2 },
  { f: SEND + 30, x: 640, y: 220, w: 1080, tiltY: -3 },
  { f: SEND + 80, x: 620, y: 200, w: 1120, tiltY: -2 },
  { f: DEMO_FRAMES - 34, x: -60, y: -40, w: 2040, tiltX: 5, tiltY: -7 },
];

const PORT: CamKey[] = [
  P(0, item.x - 20, 330, 560),
  P(48, item.x + 40, 380),
  P(T.chrome, dock.chrome.cx, 700),
  P(T.chrome + 24, CHR.x + 300, 420),
  P(T.url + 6, CHR.x + 230, 330, 440),
  P(GO, CHR.x + 250, 340, 460),
  P(GO + 22, CHR.x + 310, 480),
  P(T.terminal - 14, CHR.x + 420, 520),
  P(T.terminal, dock.terminal.cx, 700),
  P(T.prompt - 4, CC.x + 300, 380),
  P(T.prompt + 16, CC.x + 240, 330, 460),
  P(SUBMIT, CC.x + 250, 340, 480),
  P(SUBMIT + 30, CC.x + 290, 420, 560),
  P(T.notion - 12, CC.x + 300, 440),
  P(T.notion, dock.notion.cx, 700),
  P(T.notion + 26, NOT.x + 580, 420),
  P(T.notion + 70, NOT.x + 568, 520, 520),
  P(T.blender, dock.blender.cx, 700),
  P(T.blender + 26, BL.x + 600, 450),
  P(T.blender + 80, BL.x + 640, 470, 480),
  P(T.resolve, dock.resolve.cx, 700),
  P(T.resolve + 26, RS.x + 780, 360),
  P(T.resolve + 50, RS.x + 420, 720, 560),
  P(T.resolve + 104, RS.x + 820, 720, 560),
  P(T.claude, dock.claude.cx, 700),
  P(T.claude + 22, CHP.x + CHP.w / 2, 520),
  P(T.ask + 8, CHP.x + CHP.w / 2, CHP.y + 380, 520),
  P(SEND + 4, CHP.x + CHP.w / 2, CHP.y + 400, 540),
  P(SEND + 30, CHP.x + CHP.w / 2, 520, 600),
  P(SEND + 80, CHP.x + CHP.w / 2, 520, 600),
  { f: DEMO_FRAMES - 34, x: -40, y: -20, w: 2000, h: 1120, tiltX: 6, tiltY: -8 },
];

// ---- the scene ------------------------------------------------------------------------------
export const DesktopDemo: React.FC<{ portrait?: boolean }> = ({ portrait = false }) => {
  const f = useCurrentFrame();
  const front = frontAt(f);
  return (
    <AbsoluteFill style={{ background: '#060606' }}>
      <Camera keys={portrait ? PORT : LAND}>
        <Desktop
          wallpaper="ember"
          app={front}
          dock={{
            running: { finder: true, chrome: T.chrome + 4, terminal: T.terminal + 4, notion: T.notion + 4, blender: T.blender + 4, resolve: T.resolve + 4, claude: T.claude + 4 },
            bounce: { chrome: T.chrome, terminal: T.terminal, notion: T.notion, blender: T.blender, resolve: T.resolve, claude: T.claude },
            bounces: 1,
            label: { chrome: [T.chrome - 18, T.chrome + 2], terminal: [T.terminal - 18, T.terminal + 2], notion: [T.notion - 18, T.notion + 2], blender: [T.blender - 18, T.blender + 2], resolve: [T.resolve - 18, T.resolve + 2], claude: [T.claude - 18, T.claude + 2] },
            press: { chrome: T.chrome, terminal: T.terminal, notion: T.notion, blender: T.blender, resolve: T.resolve, claude: T.claude },
          }}
          cursor={CURSOR}
          overlays={CLICKS.map((k) => <ClickRing key={k.f} x={k.x} y={k.y} at={k.f} />)}
        >
          <Finder
            rect={FIN}
            active={front === 'Finder'}
            folder="December"
            select={[[T.select, 6]]}
            items={[
              { name: 'Footage', kind: 'folder' },
              { name: 'Graphics', kind: 'folder' },
              { name: 'Music', kind: 'folder' },
              { name: 'Exports', kind: 'folder' },
              { name: 'Thumbnails', kind: 'folder' },
              { name: 'A-cam_intro.mov', kind: 'video', thumb: asset('media/clip0.jpg'), duration: '6:12' },
              { name: 'screen_build.mov', kind: 'video', thumb: asset('media/clip1.jpg'), duration: '4:36' },
              { name: 'A-cam_explain.mov', kind: 'video', thumb: asset('media/clip2.jpg'), duration: '7:24' },
              { name: 'coupe_turn.mov', kind: 'video', thumb: asset('media/clip3.jpg'), duration: '0:18' },
              { name: 'coupe_render.png', kind: 'image', thumb: asset('media/viewport.jpg') },
            ]}
          />
          <Chrome
            rect={CHR}
            active={front === 'Chrome'}
            open={{ at: T.chrome + 4, from: { x: dock.chrome.cx, y: dock.chrome.cy } }}
            tabs={[{ title: f < GO + 8 ? 'New Tab' : 'Halden: plan your week' }]}
            url={URL_TEXT}
            typeUrl={{ at: T.url }}
            go={GO}
            page={{ src: asset('pages/demo.jpg'), width: 1440, scroll: [{ v: 0, f: GO + 34 }, { v: 760, f: GO + 78 }, { v: 1460, f: T.terminal - 10 }] }}
          />
          <ClaudeCode
            rect={CC}
            active={front === 'Terminal'}
            open={{ at: T.terminal + 4, from: { x: dock.terminal.cx, y: dock.terminal.cy } }}
            dir="~/halden-site"
            prompts={[{ text: PROMPT, at: T.prompt, submit: SUBMIT, opts: { cps: 17 } }]}
            entries={[
              { type: 'think', at: SUBMIT + 2, until: SUBMIT + 30, verb: 'Thinking', tokens: 1200 },
              { type: 'say', at: SUBMIT + 30, text: "I'll add the pricing section under the hero, then run the build." },
              { type: 'todos', at: SUBMIT + 46, items: [{ text: 'Add the pricing section', doneAt: SUBMIT + 78 }, { text: 'Run the build', doneAt: SUBMIT + 108 }] },
              { type: 'tool', at: SUBMIT + 54, name: 'Edit', arg: 'app/page.tsx', result: ['Added 64 lines, removed 2'], doneAt: SUBMIT + 74 },
              { type: 'tool', at: SUBMIT + 80, name: 'Bash', arg: 'npm run build', result: ['Compiled successfully in 4.1s'], doneAt: SUBMIT + 104 },
              { type: 'say', at: SUBMIT + 112, text: 'Done. The pricing section sits under the hero and the build passes.' },
            ]}
          />
          <Notion
            rect={NOT}
            active={front === 'Notion'}
            open={{ at: T.notion + 4, from: { x: dock.notion.cx, y: dock.notion.cy } }}
            title="Launch video"
            blocks={[
              { type: 'props', rows: [['Stage', <Tag key="s" text="Edit" />], ['Format', <Tag key="f" text="Long form" color="#E8DEEE" bg="rgba(154,109,215,0.35)" />], ['Post', 'Friday 12 December']] },
              { type: 'h2', text: 'This week' },
              { type: 'todo', text: 'Rebuild the desktop in Remotion', done: true },
              { type: 'todo', text: 'Capture the site', done: true },
              { type: 'todo', text: 'Add the pricing section', doneAt: T.notion + 40 },
              { type: 'todo', text: 'Turntable of the coupe', doneAt: T.notion + 66 },
              { type: 'todo', text: 'Cut the timeline' },
              { type: 'callout', text: 'Every screen in this video is rebuilt, not recorded.' },
            ]}
          />
          <Blender
            rect={BL}
            active={front === 'Blender'}
            open={{ at: T.blender + 4, from: { x: dock.blender.cx, y: dock.blender.cy } }}
            playhead={[{ f: T.blender + 20, v: 1 }, { f: T.resolve, v: 132 }]}
          />
          <Resolve
            rect={RS}
            active={front === 'DaVinci Resolve'}
            open={{ at: T.resolve + 4, from: { x: dock.resolve.cx, y: dock.resolve.cy } }}
            playhead={[{ f: T.resolve + 24, v: 1.5 }, { f: T.claude - 6, v: 17.5 }]}
          />
          <ClaudeChat
            rect={portrait ? CHP : CH}
            sidebar={!portrait}
            active={front === 'Claude'}
            open={{ at: T.claude + 4, from: { x: dock.claude.cx, y: dock.claude.cy } }}
            compose={{ text: ASK, at: T.ask, send: SEND, opts: { cps: 17 } }}
            messages={[{ role: 'assistant', at: SEND + 4, think: 16, wps: 20, text: '**"Every screen in this video is fake. Here\'s how I built it."**\n\nIt opens on a claim the next frame proves.' }]}
          />
        </Desktop>
      </Camera>
    </AbsoluteFill>
  );
};
