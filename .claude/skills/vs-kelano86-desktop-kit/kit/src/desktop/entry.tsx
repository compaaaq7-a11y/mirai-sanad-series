// The kit's entry. Add your own scenes here as compositions.
//   npx remotion studio src/desktop/entry.tsx
//   npx remotion render src/desktop/entry.tsx DesktopDemo-16x9 out/desktop-demo-16x9-4k.mp4 --scale=2 --crf=16
import React from 'react';
import { Composition, registerRoot } from 'remotion';
import { DesktopDemo, DEMO_FRAMES } from './demo/Demo';
import { Probe } from './demo/Probe';

const Root: React.FC = () => (
  <>
    <Composition id="DesktopDemo-16x9" component={DesktopDemo} width={1920} height={1080} fps={30} durationInFrames={DEMO_FRAMES} defaultProps={{ portrait: false }} />
    <Composition id="DesktopDemo-9x16" component={DesktopDemo} width={1080} height={1920} fps={30} durationInFrames={DEMO_FRAMES} defaultProps={{ portrait: true }} />
    <Composition id="DesktopProbe" component={Probe} width={1920} height={1080} fps={30} durationInFrames={120} defaultProps={{ wallpaper: 'ember', scene: 'code' as const }} />
  </>
);

registerRoot(Root);
