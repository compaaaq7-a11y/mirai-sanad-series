import React from 'react';
import {
  AbsoluteFill, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import {
  DRAW_ON_LAYERS, displayedTip, toolMatrix,
  headerTitleVisibleAt,
  type DrawingTool, type FixedCta, type Panel, type TipTrack, type HeaderTitle,
} from './draw-on-geometry';

/** Mount at composition frame 0, outside page/caption sequences. */
export const HeaderTitleLayer: React.FC<{headerTitle?: HeaderTitle}> = ({headerTitle}) => {
  const frame=useCurrentFrame();
  if (!headerTitleVisibleAt(headerTitle,frame)) return null;
  return <Img src={staticFile(headerTitle!.layerFile)} style={{
    position:'absolute',left:0,top:0,width:'100%',height:'100%',
    zIndex:DRAW_ON_LAYERS.text,pointerEvents:'none',
  }} />;
};

const FixedCtaPage: React.FC<{cta: FixedCta}> = ({cta}) => <AbsoluteFill style={{
  backgroundColor: '#E8DFCF', color: cta.fill, fontFamily: cta.fontFamily,
  WebkitTextStroke: `${cta.strokeWidth}px ${cta.stroke}`,
  paintOrder: 'stroke fill', alignItems: 'center', justifyContent: 'center',
  textAlign: 'center', lineHeight: 1.25,
}}>
  <div style={{position: 'absolute', left: cta.center[0], top: cta.center[1],
    transform: 'translate(-50%, -50%)', whiteSpace: 'nowrap'}}>
    <div style={{fontSize: 96}}>{cta.lines[0]}</div>
    <div style={{fontSize: 64, marginTop: 28}}>{cta.lines[1]}</div>
  </div>
</AbsoluteFill>;

const DrawingHand: React.FC<{panel: Panel; tool: DrawingTool; track: TipTrack}> = ({panel, tool, track}) => {
  const localFrame = useCurrentFrame();
  const tip = displayedTip(panel, track, localFrame);
  // A pointing event is visible without putting ink on the canvas.
  if (!tip.visible) return null;
  const matrix = toolMatrix(tool, [tip.x, tip.y]);
  const [w,h] = tool.sourceSize;
  return <div style={{position: 'absolute', left: 0, top: 0, width: w, height: h,
    transformOrigin: '0 0', transform: `matrix(${matrix.join(',')})`,
    zIndex: DRAW_ON_LAYERS.hand, pointerEvents: 'none'}}>
    <Img src={staticFile(tool.file)} style={{position: 'absolute', width: w, height: h}} />
  </div>;
};

const Page: React.FC<{panel: Panel; track?: TipTrack; tool?: DrawingTool; fixedCta?: FixedCta}> = ({panel, track, tool, fixedCta}) => {
  const {width, height, fps} = useVideoConfig();
  if (panel.presentation === 'static') {
    if (panel.staticKind === 'fixed-cta') {
      if (!fixedCta) throw new Error('fixed-cta panel requires fixedCta');
      return <FixedCtaPage cta={fixedCta} />;
    }
    if (panel.staticKind !== 'image' || !panel.file) throw new Error('static image panel requires staticKind=image and file');
    return <Img src={staticFile(panel.file)} style={{width: '100%', height: '100%', objectFit: 'contain'}} />;
  }
  const count = panel.endFrame - panel.startFrame;
  if (!tool || !track || !panel.drawOutputs || !panel.drawPlan || track.panelId !== panel.id ||
      track.fps !== fps || fps !== 30 || track.width !== width || track.height !== height ||
      track.durationInFrames !== count || track.frames.length !== count ||
      count - panel.drawPlan.completeFrame < 30) {
    throw new Error(`Invalid draw-on production inputs: ${panel.id}`);
  }
  return <AbsoluteFill style={{overflow: 'hidden',
    backgroundColor: panel.drawPlan.baseColor}}>
    <OffthreadVideo src={staticFile(panel.drawOutputs.video)} muted
      style={{width: '100%', height: '100%', objectFit: 'fill', zIndex: DRAW_ON_LAYERS.page}} />
    <DrawingHand panel={panel} tool={tool} track={track} />
  </AbsoluteFill>;
};

/** Mount once at composition frame 0. Keep captions/CTA above this layer.
 * Tracks must be loaded from drawOutputs.tipTrack before rendering (JSON import
 * or the story's existing delayRender loader); never rebuild time from seconds.
 */
export const ComicDrawOnSequence: React.FC<{
  panels: Panel[];
  tracks: Record<string, TipTrack>;
  drawingTool?: DrawingTool;
  fixedCta?: FixedCta;
  headerTitle?: HeaderTitle;
}> = ({panels, tracks, drawingTool, fixedCta, headerTitle}) => <AbsoluteFill style={{zIndex: DRAW_ON_LAYERS.page}}>
  {panels.map((panel) => <Sequence key={panel.id} from={panel.startFrame}
    durationInFrames={panel.endFrame-panel.startFrame}>
    <Page panel={panel} track={tracks[panel.id]} tool={drawingTool} fixedCta={fixedCta} />
  </Sequence>)}
  <HeaderTitleLayer headerTitle={headerTitle} />
</AbsoluteFill>;
