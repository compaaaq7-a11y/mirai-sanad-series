// Pure geometry for the integrated hand, pen and baked-in lettering PNG.
export type Point = [number, number];
export type DrawingTool = {
  file: string;
  sourceSize: Point;
  displayWidth: number;
  tipAnchor: Point; // original, untrimmed PNG pixels
  rotationDeg: 0;
};
export type Tip = {
  x: number;
  y: number;
  visible: boolean;
  penDown: boolean;
  phase: string;
  regionId: string | null;
  eventId: string | null;
  pathProgress?: number;
  annotationVisiblePixels?: number;
  annotationTotalPixels?: number;
  annotationStrokeComplete?: boolean;
};
export type TipTrack = {
  panelId: string;
  width: number;
  height: number;
  fps: number;
  durationInFrames: number;
  frames: Tip[];
};
export type Panel = {
  id: string;
  file?: string;
  startFrame: number;
  endFrame: number;
  presentation: 'draw-on' | 'static';
  staticKind?: 'image' | 'fixed-cta';
  compositionPlan?: {openingStates?: Array<{globalFrame: number; requiredReadyIds: string[]; purpose: string}>};
  drawPlan?: DrawPlan;
  drawOutputs?: {video: string; tipTrack: string};
};

export type FixedCta = {
  lines: [string, string]; // 本期用户确认的两行；样式仍固定
  fontFamily: 'Wawati SC';
  fill: '#FFFFFF';
  stroke: '#000000';
  strokeWidth: 4;
  center: [540, 960];
  minDurationFrames: 30 | 60; // 新制作 30；兼容旧数据显式声明的 60
};

// The actual font pixels are shared by G4, G5 and G6. Never reflow here.
export type HeaderTitle = {
  lines: string[];
  fontFile: string;
  fontFamily: 'Wawati SC';
  fontSize: number;
  fill: '#B34A42';
  strokeWidth: 0;
  background: null;
  shadow: 'none';
  center: [540,number];
  safeRect: [80,32,920,144 | 188];
  layoutVersion?: 2;
  bottomInsetPx?: 4;
  contentTopBoundary?: 196;
  lineGapPx?: 12;
  lineLayouts: Array<{visibleRect: [number,number,number,number]}>;
  visibleRect: [number,number,number,number];
  layerFile: string;
  startFrame: 0;
  endFrame: number;
};

export function headerTitleVisibleAt(title: HeaderTitle | undefined, frame: number): boolean {
  return !!title && title.startFrame <= frame && frame < title.endFrame;
}

export function displayedTip(panel: Panel, track: TipTrack, frame: number): Tip {
  const tip = track.frames[frame];
  if (!tip) throw new Error('Missing pen trajectory frame');
  return tip;
}

export type Shape = {rect: [number, number, number, number]} | {polygon: Point[]};
export type DrawRegion = {id: string; semanticObjectId?: string; shape: Shape; protectedRegions?: Shape[];
  sourceFile?: string; inkMaskFile?: string; accentMaskFile?: string;
  sourceToneMaskFile?: string; orderedSourceFile?: string; plannedVisibleSize?: Point};
export type SpeechAnchor = {cueId?: string; cueIds?: string[]; sourcePhrase: string; sourceTextRange?: Point; preparationSourceTextRange?: Point; startFrame: number; endFrame: number; revealMode?: 'synchronous' | 'delayed'; revealReason?: string};
export type TeachingUnit = {id: string; semanticCueIds: string[]; setupCueIds: string[];
  focusIds: string[]; purpose: string;
  readyObjects: Array<{objectId: string; byFrame: number; forCueId: string; setupSourceTextRange?: Point; requiredSourceTextRange?: Point}>};
type AnnotationBase = {standalone?: boolean; id: string; subjectIds: string[]; meaning: string; color: string; speechAnchor?: SpeechAnchor; anchorSubjectId?: string; orderedStrokeFile?: string; textSourceRanges?: Point[]};
export type Annotation = AnnotationBase & (
  | {kind: 'path'; points: Point[]; width: number; closed?: boolean; arrow?: boolean;
      role?: 'leader'; bindsTextId?: string; fromSubjectId?: string; toSubjectId?: string}
  | {kind: 'text'; revealStyle?: 'draw'; text: string; rect: [number, number, number, number]; fontSize: number;
     strokeColor: string; strokeWidth: number}
);
type EventBase = {id: string; targetIds: string[]; semanticCueIds: string[];
  teachingUnitId?: string; teachingIntent?: string;
  startFrame: number; endFrame: number};
export type DrawEvent = EventBase & (
  | {kind: 'reveal'; revealMode: 'ink' | 'fill' | 'source'}
  | {kind: 'annotate'}
  | {kind: 'point'; points: Point[]; pointReason?: string}
  | {kind: 'hold'; holdReason?: string}
);
export type DrawPlan = {
  handContinuityPolicy?: {shortTransitionMaxFrames: number};
  teachingUnits?: TeachingUnit[];
  baseColor: string;
  inkMaskFile: string;
  accentMaskFile?: string;
  sourceToneMaskFile?: string;
  baseFile?: string;
  completeFrame: number;
  inkPath?: 'skeleton';
  inkRadius?: number;
  brushRadius?: number;
  textClearancePx?: number;
  leaderMaxLengthPx?: number;
  layoutPolicy?: {
    objectClearancePx: number;
    complexOutlineTargetPx: number;
    objectOrder: string[];
    overlapExceptions: Array<{
      objectIds: [string, string];
      type: 'contact' | 'holding' | 'occlusion';
      reason: string;
    }>;
  };
  regions: DrawRegion[];
  annotations: Annotation[];
  events: DrawEvent[];
};

export type SourceAssetCell = {
  id: string;
  row: number;
  column: number;
  cropRect: [number, number, number, number];
  contentMaskFile: string;
  outputFile: string;
  outputMaskFile: string;
  semanticObjectId: string;
  targetPanelId: string;
  targetRegionId: string;
};

export type SourceAsset = {
  id: string;
  mode: 'single' | 'grid';
  file: string;
  size: Point;
  backgroundColor: string;
  rows: 1 | 2 | 3;
  columns: 1 | 2 | 3;
  outerPaddingPx: number;
  gutterPx: number;
  cellSafeInsetPx: number;
  cells: SourceAssetCell[];
};

export function activePanel(panels: Panel[], globalFrame: number): Panel | undefined {
  return panels.find((p) => p.startFrame <= globalFrame && globalFrame < p.endFrame);
}

export function toolMatrix(tool: DrawingTool, tip: Point): [number, number, number, number, number, number] {
  const scale = tool.displayWidth / tool.sourceSize[0];
  if (tool.rotationDeg !== 0) throw new Error('drawingTool.rotationDeg must remain 0');
  const a = scale;
  const b = 0;
  const c = 0;
  const d = scale;
  const [x, y] = tool.tipAnchor;
  return [a, b, c, d, tip[0] - a*x - c*y, tip[1] - b*x - d*y];
}

export function transformPoint(matrix: number[], point: Point): Point {
  const [a,b,c,d,e,f] = matrix;
  return [a*point[0] + c*point[1] + e, b*point[0] + d*point[1] + f];
}

export const DRAW_ON_LAYERS = {page: 0, hand: 1, text: 2} as const;
