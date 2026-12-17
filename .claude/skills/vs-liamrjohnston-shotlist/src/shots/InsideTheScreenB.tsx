// The prompt box types and sends, then a chat window opens out around it and the answer lands big.
import React from 'react';
import {Stage, LayoutKey} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {WindowScene, ChatCopyProps, DEFAULT_COPY, withCopy} from '../kit/chat';
import type {ShotEntry} from '../kit/shot';

export type InsideTheScreenBProps = ChatCopyProps & {
  background?: BackgroundLook;
  /** optional presenter video drawn in the framed panel under the graphic */
  presenter?: string;
};

const KEYS: LayoutKey[] = [{at: 0, mode: 'small'}];

export const InsideTheScreenB: React.FC<InsideTheScreenBProps> = ({background, presenter, ...copy}) => (
  <Stage keys={KEYS} background={background} presenter={presenter} behind={<WindowScene copy={withCopy(copy)} />} />
);

export const InsideTheScreenBShot: ShotEntry<InsideTheScreenBProps> = {
  id: 'InsideTheScreenB', component: InsideTheScreenB, durationInFrames: 174,
  defaultProps: {...DEFAULT_COPY, background: 'shimmer'},
};
