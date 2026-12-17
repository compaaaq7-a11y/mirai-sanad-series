import React from 'react';
import {staticFile} from 'remotion';
import {z} from 'zod';
import UpstreamSplitCompareSlider from './split-compare-slider';

export const splitCompareSchema = z.object({
  srcBefore: z.string(),
  srcAfter: z.string(),
  labelBefore: z.string(),
  labelAfter: z.string(),
  transparent: z.boolean(),
});
export type SplitCompareSliderProps = Partial<z.infer<typeof splitCompareSchema>>;
export const splitCompareDefaults = {
  srcBefore: '', srcAfter: '', labelBefore: '调色前', labelAfter: '调色后', transparent: false,
};

const imageSource = (value: string) => /^(?:https?:|data:|blob:)/i.test(value) ? value : staticFile(value);

export const SplitCompareSlider: React.FC<SplitCompareSliderProps> = ({srcBefore = '', srcAfter = '', ...props}) => {
  const before = srcBefore.trim();
  const after = srcAfter.trim();
  return <UpstreamSplitCompareSlider
    {...props}
    srcBefore={before ? imageSource(before) : after ? undefined : staticFile('talkcraft-51/p-1043.jpg')}
    srcAfter={after ? imageSource(after) : undefined}
  />;
};
