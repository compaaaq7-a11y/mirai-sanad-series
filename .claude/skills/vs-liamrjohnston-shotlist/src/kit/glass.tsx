// Glass tile used for logo squares and cards.
import React from 'react';
import {GLASS, W} from './text';

export const GlassTile: React.FC<{style?: React.CSSProperties; children?: React.ReactNode}> = ({style, children}) => (
  <div style={{...GLASS, borderRadius: 40, ...style}}>{children}</div>
);
export const frosted = (alpha = 0.8): React.CSSProperties => ({
  background: `linear-gradient(155deg, ${W(0.11)} 0%, ${W(0.03)} 50%, ${W(0.06)} 100%), rgba(16,16,18,${alpha})`,
  backdropFilter: 'blur(16px)', WebkitBackdropFilter: 'blur(16px)', border: `1.5px solid ${W(0.2)}`,
  boxShadow: `inset 0 1.5px 0 ${W(0.24)}, 0 40px 90px rgba(0,0,0,.55)`,
});
