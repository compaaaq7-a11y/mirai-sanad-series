// Same as the window version, but the box starts turned in 3D from the side and eases to straight-on by the send.
import React from 'react';
import {Stage, LayoutKey} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {WindowScene, ChatCopyProps, DEFAULT_COPY, withCopy} from '../kit/chat';
import type {ShotEntry} from '../kit/shot';

export type InsideTheScreenBAngledProps = ChatCopyProps & {
  background?: BackgroundLook;
  /** optional presenter video drawn in the framed panel under the graphic */
  presenter?: string;
};

const KEYS: LayoutKey[] = [{at: 0, mode: 'small'}];

export const InsideTheScreenBAngled: React.FC<InsideTheScreenBAngledProps> = ({background, presenter, ...copy}) => (
  <Stage keys={KEYS} background={background} presenter={presenter} behind={<WindowScene copy={withCopy(copy)} angled />} />
);

export const InsideTheScreenBAngledShot: ShotEntry<InsideTheScreenBAngledProps> = {
  id: 'InsideTheScreenBAngled', component: InsideTheScreenBAngled, durationInFrames: 174,
  defaultProps: {...DEFAULT_COPY, background: 'shimmer'},
};
