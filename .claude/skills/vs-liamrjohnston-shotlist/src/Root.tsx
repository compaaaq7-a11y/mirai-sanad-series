// Registers every shot as a 1080x1920, 30 fps composition with demo defaults.
import React from 'react';
import {Composition} from 'remotion';
import {SHOTS} from './shots/registry';
import {FPS} from './kit/easing';

export const Root: React.FC = () => (
  <>
    {SHOTS.map((s) => (
      <Composition key={s.id} id={s.id} component={s.component} defaultProps={s.defaultProps} durationInFrames={s.durationInFrames} fps={FPS} width={1080} height={1920} />
    ))}
  </>
);
