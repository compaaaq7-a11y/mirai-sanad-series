// The shape every shot file exports so Root.tsx and the gallery can register it.
import type React from 'react';

export type ShotEntry<P extends Record<string, unknown> = any> = {
  id: string;
  component: React.FC<P>;
  defaultProps: P;
  durationInFrames: number;
};
