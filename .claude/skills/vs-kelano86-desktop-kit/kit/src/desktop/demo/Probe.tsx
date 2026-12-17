// A static check of the kit's parts, one app per `scene`, for looking at each look in isolation:
//   npx remotion still src/desktop/entry.tsx DesktopProbe out/desktop/probe-notion.png --props='{"scene":"notion"}' --frame=60
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { Blender } from '../apps/Blender';
import { Chrome } from '../apps/Chrome';
import { ClaudeChat } from '../apps/ClaudeChat';
import { ClaudeCode } from '../apps/ClaudeCode';
import { Finder } from '../apps/Finder';
import { Notion, Tag } from '../apps/Notion';
import { Resolve } from '../apps/Resolve';
import { Camera } from '../Camera';
import { Desktop } from '../Desktop';
import { dockIcon } from '../Dock';
import { asset } from '../theme';

export type ProbeScene = 'code' | 'chat' | 'notion' | 'finder' | 'blender' | 'resolve' | 'chrome';

const APP_NAME: Record<ProbeScene, string> = { code: 'Terminal', chat: 'Claude', notion: 'Notion', finder: 'Finder', blender: 'Blender', resolve: 'DaVinci Resolve', chrome: 'Chrome' };
const BIG = { x: 210, y: 70, w: 1500, h: 860 };

export const Probe: React.FC<{ wallpaper: string; scene?: ProbeScene }> = ({ wallpaper, scene = 'code' }) => {
  const t = dockIcon('terminal');
  return (
    <AbsoluteFill>
      <Camera keys={[{ f: 0, x: 0, y: 0, w: 1920 }]} drift={false}>
        <Desktop
          wallpaper={wallpaper}
          app={APP_NAME[scene]}
          dock={{ running: { finder: true, terminal: true, chrome: true, notion: true, claude: true, blender: true, resolve: true }, label: scene === 'code' ? { chrome: [0, 200] } : {} }}
          cursor={[{ f: 0, x: t.cx + 6, y: t.cy - 4 }]}
        >
          {scene === 'code' ? (
            <ClaudeCode
              rect={{ x: 300, y: 110, w: 1180, h: 720 }}
              dir="~/projects/desktop-kit"
              entries={[
                { type: 'say', at: 0, text: "I'll build the landing page first, then run the build to check it compiles." },
                { type: 'todos', at: 0, items: [{ text: 'Build the landing page', doneAt: 0 }, { text: 'Run the build' }, { text: 'Fix anything that breaks' }] },
                { type: 'tool', at: 0, name: 'Write', arg: 'src/pages/index.tsx', result: ['Wrote 128 lines to src/pages/index.tsx'] },
                { type: 'tool', at: 0, name: 'Bash', arg: 'npm run build', doneAt: 999 },
                { type: 'think', at: 0, until: 999, verb: 'Compiling', tokens: 3400 },
              ]}
              prompts={[{ text: 'build me a landing page for the desktop kit, then run the build', at: 0, submit: 0 }, { text: 'and make the hero', at: 0 }]}
            />
          ) : null}
          {scene === 'chat' ? (
            <ClaudeChat
              rect={BIG}
              messages={[
                { role: 'user', text: 'Give me three hooks for a video about building a fake desktop for my edits', at: 0 },
                { role: 'assistant', at: 0, think: 0, wps: 999, text: 'Here are three, each opening on the result:\n\n- **"I never screen record. This is what I do instead."**\n- **"Every screen in my videos is fake. Here\'s why."**\n- **"This Mac doesn\'t exist."**\n\nThe third is the strongest: it makes a claim the first frame can prove.' },
              ]}
              compose={{ text: 'Make the third one shorter', at: 20 }}
            />
          ) : null}
          {scene === 'notion' ? (
            <Notion
              rect={BIG}
              title="Fake desktop long form"
              blocks={[
                { type: 'props', rows: [['Stage', <Tag key="s" text="Edit" />], ['Format', <Tag key="f" text="Long form" color="#E8DEEE" bg="rgba(154,109,215,0.35)" />], ['Shoot', 'Thursday 11 December']] },
                { type: 'h2', text: 'Shot list' },
                { type: 'todo', text: 'Open on the finished desktop, no explanation', done: true },
                { type: 'todo', text: 'Claude Code builds the landing page', done: true },
                { type: 'todo', text: 'Blender turntable of the coupe', doneAt: 30 },
                { type: 'todo', text: 'Resolve timeline, the cut comes together' },
                { type: 'callout', text: 'Every screen is rebuilt in Remotion: nothing on this list is a screen recording.' },
              ]}
            />
          ) : null}
          {scene === 'finder' ? (
            <Finder
              rect={{ x: 330, y: 150, w: 1260, h: 700 }}
              folder="December"
              select={[[0, 6]]}
              items={[
                { name: 'Footage', kind: 'folder' },
                { name: 'Graphics', kind: 'folder' },
                { name: 'Music', kind: 'folder' },
                { name: 'Exports', kind: 'folder' },
                { name: 'Thumbnails', kind: 'folder' },
                { name: 'A-cam_intro.mov', kind: 'video', thumb: asset('media/clip0.jpg'), duration: '6:12' },
                { name: 'screen_build.mov', kind: 'video', thumb: asset('media/clip1.jpg'), duration: '4:36' },
                { name: 'A-cam_explain.mov', kind: 'video', thumb: asset('media/clip2.jpg'), duration: '7:24' },
                { name: 'coupe_turntable.mov', kind: 'video', thumb: asset('media/clip3.jpg'), duration: '0:18' },
                { name: 'coupe_render.png', kind: 'image', thumb: asset('media/viewport.jpg') },
              ]}
            />
          ) : null}
          {scene === 'blender' ? <Blender rect={BIG} playhead={[{ f: 0, v: 1 }, { f: 120, v: 96 }]} /> : null}
          {scene === 'resolve' ? <Resolve rect={BIG} playhead={[{ f: 0, v: 0 }, { f: 120, v: 13.2 }]} /> : null}
          {scene === 'chrome' ? (
            <Chrome rect={BIG} tabs={[{ title: 'Halden: plan your week' }, { title: 'Notion' }]} url="localhost:3000" page={{ src: asset('pages/demo.jpg'), width: 1440 }} />
          ) : null}
        </Desktop>
      </Camera>
    </AbsoluteFill>
  );
};
