// Every shot, in gallery order. Each shot file exports `<Name>Shot`.
import type {ShotEntry} from '../kit/shot';
import {InsideTheScreenShot} from './InsideTheScreen';
import {InsideTheScreenAngledShot} from './InsideTheScreenAngled';
import {InsideTheScreenBShot} from './InsideTheScreenB';
import {InsideTheScreenBAngledShot} from './InsideTheScreenBAngled';
import {PhoneTurnShot} from './PhoneTurn';
import {ExplodedViewShot} from './ExplodedView';
import {FragmentSnapShot} from './FragmentSnap';
import {LogoWallShot} from './LogoWall';
import {BrandMeetShot} from './BrandMeet';
import {LogoOrbitShot} from './LogoOrbit';
import {GiantLogoBehindShot} from './GiantLogoBehind';
import {GiantLogoBehindFullShot} from './GiantLogoBehindFull';
import {FilmStripShot} from './FilmStrip';
import {ClipWallDiveShot} from './ClipWallDive';
import {PanelPortalShot} from './PanelPortal';
import {VersusSplitShot} from './VersusSplit';
import {WipeCompareShot} from './WipeCompare';
import {PromptToRenderShot} from './PromptToRender';
import {CardStackFlickShot} from './CardStackFlick';
import {StillsToMotionShot} from './StillsToMotion';
import {ArenaClimbShot} from './ArenaClimb';
import {OutputGridShot} from './OutputGrid';
import {ShutterFlashShot} from './ShutterFlash';
import {LogoConstellationShot} from './LogoConstellation';
import {FormatTriptychShot} from './FormatTriptych';
import {ClipRingShot} from './ClipRing';
import {TimelineScrubShot} from './TimelineScrub';
import {ConnectionMapShot} from './ConnectionMap';
import {HandOffShot} from './HandOff';
import {ModelShelfShot} from './ModelShelf';
import {CostDropShot} from './CostDrop';
import {UsageBarAShot} from './UsageBarA';
import {UsageBarBShot} from './UsageBarB';
import {ResultStackShot} from './ResultStack';

export const SHOTS: ShotEntry[] = [
  InsideTheScreenShot,
  InsideTheScreenAngledShot,
  InsideTheScreenBShot,
  InsideTheScreenBAngledShot,
  PhoneTurnShot,
  ExplodedViewShot,
  FragmentSnapShot,
  LogoWallShot,
  BrandMeetShot,
  LogoOrbitShot,
  GiantLogoBehindShot,
  GiantLogoBehindFullShot,
  FilmStripShot,
  ClipWallDiveShot,
  PanelPortalShot,
  VersusSplitShot,
  WipeCompareShot,
  PromptToRenderShot,
  CardStackFlickShot,
  StillsToMotionShot,
  ArenaClimbShot,
  OutputGridShot,
  ShutterFlashShot,
  LogoConstellationShot,
  FormatTriptychShot,
  ClipRingShot,
  TimelineScrubShot,
  ConnectionMapShot,
  HandOffShot,
  ModelShelfShot,
  CostDropShot,
  UsageBarAShot,
  UsageBarBShot,
  ResultStackShot,
];
