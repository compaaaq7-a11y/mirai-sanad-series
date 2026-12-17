import React from 'react';
import { AbsoluteFill, Sequence } from 'remotion';
import rows from './catalog.json';
import { Episode as Scene01 } from './scenes/01/Episode';
import { Film as Scene02 } from './scenes/02/index';
import { Film as Scene03 } from './scenes/03/Film';
import { FullTimeline as Scene04 } from './scenes/04/FullRoot';
import { Episode as Scene05 } from './scenes/05/index';
import { Episode as Scene06 } from './scenes/06/episode';
import { FT1007 as Scene07 } from './scenes/07/index';
import { Movie as Scene08 } from './scenes/08/index';
import { Episode as Scene09 } from './scenes/09/index';
import { Film as Scene10 } from './scenes/10/index';
import { ChartWallTransition, type ChartWallOptions } from './scenes/34/ChartWall';
import { ChartCards, type ChartCardsProps } from './scenes/35/ChartCards';
import { ChartSuite, type ChartSuiteProps } from './scenes/36/ChartSuite';
import { VisualReference, type VisualReferenceProps } from './scenes/37/VisualReference';

export { ChartCards, type ChartCardsProps } from './scenes/35/ChartCards';
export { ChartSuite, type ChartSuiteProps } from './scenes/36/ChartSuite';
export { VisualReference, type VisualReferenceProps } from './scenes/37/VisualReference';

import { Carousel3D, type Carousel3DProps } from './scenes/38/Carousel3D';
export { Carousel3D, type Carousel3DProps } from './scenes/38/Carousel3D';

import { DeckDealFlyin, type DeckDealFlyinProps } from './scenes/39/DeckDealFlyin';
export { DeckDealFlyin, type DeckDealFlyinProps } from './scenes/39/DeckDealFlyin';

import { MultiplaneReal, type MultiplaneRealProps } from './scenes/40/MultiplaneReal';
export { MultiplaneReal, type MultiplaneRealProps } from './scenes/40/MultiplaneReal';

import { GrazeFaceTour, type GrazeFaceTourProps } from './scenes/41/GrazeFaceTour';
export { GrazeFaceTour, type GrazeFaceTourProps } from './scenes/41/GrazeFaceTour';

import { InkBleedReveal, type InkBleedRevealProps } from './scenes/42/InkBleedReveal';
export { InkBleedReveal, type InkBleedRevealProps } from './scenes/42/InkBleedReveal';

import { RadialRipplePhoneChips, type RadialRipplePhoneChipsProps } from './scenes/43/RadialRipplePhoneChips';
export { RadialRipplePhoneChips, type RadialRipplePhoneChipsProps } from './scenes/43/RadialRipplePhoneChips';

import { RowEmbed, type RowEmbedProps } from './scenes/44/RowEmbed';
export { RowEmbed, type RowEmbedProps } from './scenes/44/RowEmbed';

import { GlassPillDictationTyping, type GlassPillDictationTypingProps } from './scenes/45/GlassPillDictationTyping';
export { GlassPillDictationTyping, type GlassPillDictationTypingProps } from './scenes/45/GlassPillDictationTyping';

import { Fracture, type FractureProps } from './scenes/46/Fracture';
export { Fracture, type FractureProps } from './scenes/46/Fracture';

import { ExplodedView, type ExplodedViewProps } from './scenes/47/ExplodedView';
export { ExplodedView, type ExplodedViewProps } from './scenes/47/ExplodedView';

import { SpotlightHeroCard, type SpotlightHeroCardProps } from './scenes/48/SpotlightHeroCard';
export { SpotlightHeroCard, type SpotlightHeroCardProps } from './scenes/48/SpotlightHeroCard';

import { BlindsSlice, type BlindsSliceProps } from './scenes/49/BlindsSlice';
export { BlindsSlice, type BlindsSliceProps } from './scenes/49/BlindsSlice';

import { Dashboard as PersuasionDataWall, type DashboardProps } from './scenes/50/Dashboard';
import { ReferencePlates as PersuasionDataWallReference } from './scenes/50/ReferencePlates';
export { PersuasionDataWall, PersuasionDataWallReference, type DashboardProps };

import { SplitCompareSlider, type SplitCompareSliderProps } from './scenes/51/SplitCompareSlider';
export { SplitCompareSlider, type SplitCompareSliderProps } from './scenes/51/SplitCompareSlider';

export const clips = rows;
const scenes: Record<string, React.ComponentType> = { '01': Scene01, '02': Scene02, '03': Scene03, '04': Scene04, '05': Scene05, '06': Scene06, '07': Scene07, '08': Scene08, '09': Scene09, '10': Scene10 };

export function MotionClip({ id, chartWall, chartCards, chartSuite, visualReference, shotcraft38, shotcraft39, shotcraft40, shotcraft41, shotcraft42, shotcraft43, shotcraft44, shotcraft45, shotcraft46, shotcraft47, shotcraft48, shotcraft49, dataWall, splitCompare51 }: { id: string; chartWall?: ChartWallOptions; chartCards?: ChartCardsProps; chartSuite?: ChartSuiteProps; visualReference?: VisualReferenceProps; shotcraft38?: Carousel3DProps; shotcraft39?: DeckDealFlyinProps; shotcraft40?: MultiplaneRealProps; shotcraft41?: GrazeFaceTourProps; shotcraft42?: InkBleedRevealProps; shotcraft43?: RadialRipplePhoneChipsProps; shotcraft44?: RowEmbedProps; shotcraft45?: GlassPillDictationTypingProps; shotcraft46?: FractureProps; shotcraft47?: ExplodedViewProps; shotcraft48?: SpotlightHeroCardProps; shotcraft49?: BlindsSliceProps; dataWall?: DashboardProps; splitCompare51?: SplitCompareSliderProps }) {
  const entry = clips.find((clip) => clip.id === id);
  if (!entry) throw new Error(`Unknown clip ${id}`);
  if (id === '34') return <ChartWallTransition {...chartWall} />;
  if (id === '35') return <ChartCards showGrid {...chartCards} />;
  if (id === '36') return <ChartSuite {...chartSuite} />;
  if (id === '37') return <VisualReference {...visualReference} />;
  if (id === '38') return <Carousel3D {...shotcraft38} />;
  if (id === '39') return <DeckDealFlyin {...shotcraft39} />;
  if (id === '40') return <MultiplaneReal {...shotcraft40} />;
  if (id === '41') return <GrazeFaceTour {...shotcraft41} />;
  if (id === '42') return <InkBleedReveal {...shotcraft42} />;
  if (id === '43') return <RadialRipplePhoneChips {...shotcraft43} />;
  if (id === '44') return <RowEmbed {...shotcraft44} />;
  if (id === '45') return <GlassPillDictationTyping {...shotcraft45} />;
  if (id === '46') return <Fracture {...shotcraft46} />;
  if (id === '47') return <ExplodedView {...shotcraft47} />;
  if (id === '48') return <SpotlightHeroCard {...shotcraft48} />;
  if (id === '49') return <BlindsSlice {...shotcraft49} />;
  if (id === '50') return dataWall ? <PersuasionDataWall {...dataWall} /> : <PersuasionDataWallReference />;
  if (id === '51') return <SplitCompareSlider {...splitCompare51} />;
  const Scene = scenes[entry.slot];
  return (
    <AbsoluteFill data-motion-scene={entry.slot} style={{ overflow: 'hidden' }}>
      <Sequence from={-entry.window[0]} durationInFrames={entry.window[1]} layout="none">
        <Scene />
      </Sequence>
    </AbsoluteFill>
  );
}
