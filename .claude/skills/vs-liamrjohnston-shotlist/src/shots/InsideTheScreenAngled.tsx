// Same as the straight version, but the box starts turned in 3D from the side and eases to straight-on by the send.
import React from 'react';
import {Stage, LayoutKey} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {BoxReplyScene, ChatCopyProps, DEFAULT_COPY, withCopy} from '../kit/chat';
import type {ShotEntry} from '../kit/shot';

export type InsideTheScreenAngledProps = ChatCopyProps & {
  background?: BackgroundLook;
  /** optional presenter video drawn in the framed panel under the graphic */
  presenter?: string;
};

const KEYS: LayoutKey[] = [{at: 0, mode: 'small'}];

export const InsideTheScreenAngled: React.FC<InsideTheScreenAngledProps> = ({background, presenter, ...copy}) => (
  <Stage keys={KEYS} background={background} presenter={presenter} behind={<BoxReplyScene copy={withCopy(copy)} angled />} />
);

export const InsideTheScreenAngledShot: ShotEntry<InsideTheScreenAngledProps> = {
  id: 'InsideTheScreenAngled', component: InsideTheScreenAngled, durationInFrames: 174,
  defaultProps: {...DEFAULT_COPY, background: 'shimmer'},
};
