// The prompt box types a question on one line while the camera slides across with the cursor to the send button, then slides up to the answer above it.
import React from 'react';
import {Stage, LayoutKey} from '../kit/stage';
import type {BackgroundLook} from '../kit/background';
import {BoxReplyScene, ChatCopyProps, DEFAULT_COPY, withCopy} from '../kit/chat';
import type {ShotEntry} from '../kit/shot';

export type InsideTheScreenProps = ChatCopyProps & {
  background?: BackgroundLook;
  /** optional presenter video drawn in the framed panel under the graphic */
  presenter?: string;
};

const KEYS: LayoutKey[] = [{at: 0, mode: 'small'}];

export const InsideTheScreen: React.FC<InsideTheScreenProps> = ({background, presenter, ...copy}) => (
  <Stage keys={KEYS} background={background} presenter={presenter} behind={<BoxReplyScene copy={withCopy(copy)} />} />
);

export const InsideTheScreenShot: ShotEntry<InsideTheScreenProps> = {
  id: 'InsideTheScreen', component: InsideTheScreen, durationInFrames: 174,
  defaultProps: {...DEFAULT_COPY, background: 'shimmer'},
};
