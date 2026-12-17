import React from "react";
import { AbsoluteFill, interpolate, Sequence, useCurrentFrame } from "remotion";
import {
  CameraRig,
  HandCircle,
  HandStrike,
  Layer3D,
  LedDotMatrix,
  LYRIC_FONTS,
  LYRIC_PALETTES,
  LyricWatermark,
  OpticalFX,
  PaperTexture,
  ReadingSpotlight,
  Stabilo,
  TiltShiftLens,
  toFrames,
  TypedSpan,
  WhipBridge,
} from "../../kits/inimotion-lyrics";

export const DEMO_DURATION_FRAMES = toFrames(12);
const OVERLAP = 12;

/** World 1 (DARK): Screenplay Script */
const DemoScript: React.FC = () => {
  const frame = useCurrentFrame();
  const exitFade = interpolate(frame, [236, 252], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill style={{ backgroundColor: "#040406", opacity: exitFade }}>
      <CameraRig
        globalFrom={0}
        handheld={1.0}
        shots={[
          { at: 0, x: 130, y: 70, z: 220, rx: 10, ry: -16, rz: -2, blur: 5 },
          { at: 28, x: 85, y: 15, z: 195, rx: 7, ry: -10, rz: -1.2, blur: 0, ease: "snapOut" },
          { at: 135, x: 25, y: -10, z: 205, rx: 5, ry: 6, rz: 0.8, ease: "smooth" },
          { at: 248, x: -740, y: 0, z: 220, rx: 0, ry: -34, rz: 3, blur: 7, ease: "whip" },
        ]}
      >
        <Layer3D z={0}>
          <div
            style={{
              width: 1040,
              minHeight: 1500,
              backgroundColor: "#141317",
              border: "1px solid #2A2833",
              padding: "96px 96px 96px 128px",
              fontFamily: LYRIC_FONTS.mono,
              color: LYRIC_PALETTES.dark.muted,
              fontSize: 23,
              lineHeight: 1.72,
              position: "relative",
              overflow: "hidden",
            }}
          >
            <PaperTexture opacity={0.12} />
            <div style={{ marginBottom: 30, fontWeight: 700, color: "rgba(242,239,233,0.52)" }}>
              INT. MIDNIGHT STUDIO — 02:14 AM
            </div>
            <p style={{ marginBottom: 36 }}>
              Every frame carries a story. Instead of trapping every song inside
              one repetitive template, the lyrics live inside real tactile worlds.
            </p>
            <div
              style={{
                borderLeft: `4px solid ${LYRIC_PALETTES.dark.crimson}`,
                padding: "20px 28px",
                margin: "24px 0 36px -32px",
                backgroundColor: "rgba(255,46,76,0.06)",
              }}
            >
              <div style={{ fontSize: 22, marginBottom: 10 }}>
                <HandStrike frame={frame} start={16} duration={16}>
                  generic floating text on black
                </HandStrike>
              </div>
              <div style={{ fontSize: 44, color: LYRIC_PALETTES.dark.ink, fontWeight: 700 }}>
                <TypedSpan text="Hidden in " frame={frame} start={32} duration={46} caretColor="#FBBF24" />
                {frame >= 82 && (
                  <Stabilo
                    frame={frame}
                    start={82}
                    duration={24}
                    bg={LYRIC_PALETTES.dark.crimson}
                    color="#FFFFFF"
                    glow={LYRIC_PALETTES.dark.crimsonGlow}
                  >
                    <TypedSpan text="plain sight" frame={frame} start={82} duration={42} caretColor="#FFF" />
                  </Stabilo>
                )}
              </div>
            </div>
            <p>
              The camera tracks each word in 3D macro perspective before whipping
              into the next real-world surface.
            </p>
          </div>
        </Layer3D>
      </CameraRig>
      <ReadingSpotlight xPct={52} yPct={50} />
      <TiltShiftLens strength={4} />
    </AbsoluteFill>
  );
};

/** World 2 (LIGHT): Warm Aged Broadsheet Newspaper */
const DemoNewspaper: React.FC = () => {
  const frame = useCurrentFrame();
  const entryFade = interpolate(frame, [0, 10], [0, 1], { extrapolateRight: "clamp" });
  const exitFade = interpolate(frame, [236, 252], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill style={{ backgroundColor: "#14110D", opacity: entryFade * exitFade }}>
      <CameraRig
        globalFrom={toFrames(4)}
        handheld={1.0}
        shots={[
          { at: 0, x: 480, y: 60, z: 170, rx: 10, ry: 20, rz: -2, blur: 6 },
          { at: 26, x: 60, y: 15, z: 205, rx: 6, ry: -8, rz: -1, blur: 0, ease: "snapOut" },
          { at: 145, x: -30, y: -15, z: 215, rx: 4, ry: 8, rz: 1, ease: "smooth" },
          { at: 248, x: 0, y: -480, z: 220, rx: -20, ry: 0, rz: 0, blur: 7, ease: "whip" },
        ]}
      >
        <Layer3D z={0}>
          <div
            style={{
              width: 1120,
              minHeight: 1520,
              backgroundColor: LYRIC_PALETTES.lightPrint.newsprint,
              color: LYRIC_PALETTES.lightPrint.muted,
              padding: "76px 76px",
              fontFamily: LYRIC_FONTS.serif,
              fontSize: 32,
              lineHeight: 1.65,
              position: "relative",
              overflow: "hidden",
            }}
          >
            <PaperTexture opacity={0.18} />
            <div
              style={{
                borderTop: "4px double #1A1714",
                borderBottom: "2px solid #1A1714",
                padding: "16px 0",
                textAlign: "center",
                fontSize: 66,
                color: LYRIC_PALETTES.lightPrint.ink,
                marginBottom: 34,
              }}
            >
              THE DAILY EDITION
            </div>
            <p style={{ marginBottom: 32 }}>
              Editorial contrast turns passive viewers into engaged readers. By
              alternating{" "}
              <Stabilo
                frame={frame}
                start={24}
                duration={26}
                bg={LYRIC_PALETTES.lightPrint.ochre}
                color={LYRIC_PALETTES.lightPrint.ink}
              >
                <span style={{ fontFamily: LYRIC_FONTS.sans, fontWeight: 700, fontSize: 38 }}>
                  Dark &amp; Light worlds
                </span>
              </Stabilo>{" "}
              every few seconds, every beat drop hits{" "}
              <HandCircle frame={frame} start={96} duration={26} color="#1A1714">
                <Stabilo
                  frame={frame}
                  start={82}
                  duration={24}
                  bg={LYRIC_PALETTES.lightPrint.oxblood}
                  color={LYRIC_PALETTES.lightPrint.oxbloodText}
                >
                  <span style={{ fontFamily: LYRIC_FONTS.sans, fontWeight: 700, fontSize: 40 }}>
                    ten times harder
                  </span>
                </Stabilo>
              </HandCircle>{" "}
              without ever losing typographic cohesion.
            </p>
            <p>
              Print-authentic inks replace digital neon whenever lyrics appear on
              warm newsprint, receipts, or handwritten notebooks.
            </p>
          </div>
        </Layer3D>
      </CameraRig>
      <TiltShiftLens strength={4} />
    </AbsoluteFill>
  );
};

/** World 3 (DARK NEON): Urban Night LED Billboard */
const DemoBillboard: React.FC = () => {
  const frame = useCurrentFrame();
  const entryFade = interpolate(frame, [0, 10], [0, 1], { extrapolateRight: "clamp" });
  const exitFade = interpolate(frame, [205, 240], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill style={{ backgroundColor: "#040406", opacity: entryFade * exitFade }}>
      <CameraRig
        globalFrom={toFrames(8)}
        handheld={1.15}
        shots={[
          { at: 0, x: 0, y: 260, z: 180, rx: 12, ry: -10, rz: -1.5, blur: 6 },
          { at: 26, x: 0, y: 0, z: 185, rx: 4, ry: -6, rz: -0.8, blur: 0, ease: "snapOut" },
          { at: 235, x: 0, y: 0, z: -280, rx: 0, ry: 0, rz: 0, ease: "smooth" },
        ]}
      >
        <Layer3D z={0}>
          <div
            style={{
              width: 1100,
              minHeight: 1480,
              backgroundColor: "#090A0F",
              border: "2px solid #232634",
              padding: "64px 56px",
              fontFamily: LYRIC_FONTS.sans,
              color: "rgba(242,239,233,0.24)",
              position: "relative",
              overflow: "hidden",
              display: "flex",
              flexDirection: "column",
              justifyContent: "center",
              gap: 32,
            }}
          >
            <div style={{ fontFamily: LYRIC_FONTS.mono, fontSize: 18, letterSpacing: "0.24em", color: LYRIC_PALETTES.dark.crimson }}>
              LED BILLBOARD // INIMOTION LYRICS ENGINE
            </div>
            <div style={{ fontSize: 58, fontWeight: 700, lineHeight: 1.2 }}>
              BUILD ANY SONG IN REMOTION WITH{" "}
              <Stabilo
                frame={frame}
                start={24}
                duration={24}
                bg={LYRIC_PALETTES.dark.crimson}
                color="#FFFFFF"
                glow={LYRIC_PALETTES.dark.crimsonGlow}
                padding="4px 18px"
              >
                15+ FOUND WORLDS
              </Stabilo>{" "}
              AND ZERO TEMPLATES
            </div>
            <LedDotMatrix opacity={0.32} />
          </div>
        </Layer3D>
      </CameraRig>
      <TiltShiftLens strength={3.5} />
    </AbsoluteFill>
  );
};

export const DemoShowcase: React.FC = () => {
  const frame = useCurrentFrame();

  return (
    <AbsoluteFill style={{ backgroundColor: "#000000" }}>
      <Sequence from={toFrames(0)} durationInFrames={toFrames(4) + OVERLAP}>
        <DemoScript />
      </Sequence>
      <Sequence from={toFrames(4)} durationInFrames={toFrames(4) + OVERLAP}>
        <DemoNewspaper />
      </Sequence>
      <Sequence from={toFrames(8)} durationInFrames={toFrames(4)}>
        <DemoBillboard />
      </Sequence>

      <WhipBridge globalFrame={frame} cutFrames={[toFrames(4), toFrames(8)]} />
      <OpticalFX />
      <LyricWatermark songTitle="Demo Showcase" artist="IniMotion Lyrics" />
    </AbsoluteFill>
  );
};
