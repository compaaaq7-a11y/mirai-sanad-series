import React from "react";
import { AbsoluteFill, Easing, interpolate } from "remotion";
import { LYRIC_FONTS, LYRIC_PALETTES } from "./palettes";

/** Optical top/bottom tilt-shift macro bokeh keeping the central reading band razor-sharp. */
export const TiltShiftLens: React.FC<{ strength?: number }> = ({ strength = 4 }) => (
  <AbsoluteFill style={{ pointerEvents: "none" }}>
    <div
      style={{
        position: "absolute",
        top: 0,
        left: 0,
        right: 0,
        height: "30%",
        backdropFilter: `blur(${strength}px)`,
        WebkitBackdropFilter: `blur(${strength}px)`,
        maskImage: "linear-gradient(to bottom, black 0%, rgba(0,0,0,0.6) 45%, transparent 100%)",
        WebkitMaskImage:
          "linear-gradient(to bottom, black 0%, rgba(0,0,0,0.6) 45%, transparent 100%)",
      }}
    />
    <div
      style={{
        position: "absolute",
        bottom: 0,
        left: 0,
        right: 0,
        height: "30%",
        backdropFilter: `blur(${strength}px)`,
        WebkitBackdropFilter: `blur(${strength}px)`,
        maskImage: "linear-gradient(to top, black 0%, rgba(0,0,0,0.6) 45%, transparent 100%)",
        WebkitMaskImage:
          "linear-gradient(to top, black 0%, rgba(0,0,0,0.6) 45%, transparent 100%)",
      }}
    />
  </AbsoluteFill>
);

/** Soft volumetric spotlight tracking active text coordinates on Dark worlds. */
export const ReadingSpotlight: React.FC<{
  xPct?: number;
  yPct?: number;
  color?: string;
  intensity?: number;
}> = ({ xPct = 50, yPct = 50, color = "rgba(255,244,224,0.13)", intensity = 1 }) => (
  <AbsoluteFill
    style={{
      pointerEvents: "none",
      background: `radial-gradient(circle 480px at ${xPct}% ${yPct}%, ${color} 0%, rgba(0,0,0,0) 68%)`,
      opacity: intensity,
      mixBlendMode: "screen",
    }}
  />
);

/** Subtle fibrous paper texture overlay for printed/handwritten surfaces. */
export const PaperTexture: React.FC<{ opacity?: number }> = ({ opacity = 0.16 }) => (
  <svg
    width="100%"
    height="100%"
    style={{ position: "absolute", inset: 0, opacity, pointerEvents: "none", mixBlendMode: "overlay" }}
  >
    <filter id="im-paper-fiber">
      <feTurbulence type="fractalNoise" baseFrequency="0.65" numOctaves={3} seed={19} />
    </filter>
    <rect width="100%" height="100%" filter="url(#im-paper-fiber)" />
  </svg>
);

/** Pixel-pitch LED dot matrix overlay for night billboards & street banners. */
export const LedDotMatrix: React.FC<{ opacity?: number }> = ({ opacity = 0.3 }) => (
  <AbsoluteFill
    style={{
      pointerEvents: "none",
      opacity,
      backgroundImage: "radial-gradient(rgba(0,0,0,0.85) 1.5px, transparent 1.5px)",
      backgroundSize: "6px 6px",
    }}
  />
);

/** Animated hand-drawn marker circle around a hero word. */
export const HandCircle: React.FC<{
  frame: number;
  start: number;
  duration?: number;
  color?: string;
  children: React.ReactNode;
}> = ({ frame, start, duration = 26, color = LYRIC_PALETTES.lightPrint.oxblood, children }) => {
  const raw = interpolate(frame, [start, start + duration], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const p = Easing.bezier(0.22, 1, 0.36, 1)(raw);
  const pathLen = 620;
  return (
    <span style={{ position: "relative", display: "inline-block", padding: "2px 12px" }}>
      <span style={{ position: "relative", zIndex: 1 }}>{children}</span>
      {p > 0.01 && (
        <svg
          viewBox="0 0 260 88"
          preserveAspectRatio="none"
          style={{
            position: "absolute",
            left: -14,
            top: -12,
            width: "calc(100% + 28px)",
            height: "calc(100% + 24px)",
            overflow: "visible",
            pointerEvents: "none",
            zIndex: 2,
          }}
        >
          <path
            d="M 24 18 C 75 2, 210 0, 246 28 C 266 48, 240 80, 145 84 C 48 87, 4 70, 10 42 C 14 22, 54 10, 102 12"
            fill="none"
            stroke={color}
            strokeWidth="4.5"
            strokeLinecap="round"
            strokeDasharray={pathLen}
            strokeDashoffset={pathLen * (1 - p)}
          />
        </svg>
      )}
    </span>
  );
};

/** Animated editorial strikethrough crossing out a revised word. */
export const HandStrike: React.FC<{
  frame: number;
  start: number;
  duration?: number;
  color?: string;
  children: React.ReactNode;
}> = ({ frame, start, duration = 16, color = LYRIC_PALETTES.dark.crimson, children }) => {
  const p = interpolate(frame, [start, start + duration], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return (
    <span style={{ position: "relative", display: "inline-block", opacity: p > 0.5 ? 0.45 : 0.7 }}>
      {children}
      {p > 0.01 && (
        <span
          aria-hidden
          style={{
            position: "absolute",
            left: -4,
            right: -4,
            top: "52%",
            height: 4,
            backgroundColor: color,
            transformOrigin: "left center",
            transform: `rotate(-2deg) scaleX(${p.toFixed(3)})`,
          }}
        />
      )}
    </span>
  );
};

/** Animated Skeleton Loading Shimmer bar for realistic search/feed UX. */
export const SkeletonBar: React.FC<{
  frame: number;
  w: string;
  h: number;
  mb?: number;
  baseColor?: string;
}> = ({ frame, w, h, mb = 12, baseColor = "#E2E5EB" }) => {
  const shimmerPos = ((frame * 5.5) % 240) - 80;
  return (
    <div
      style={{
        width: w,
        height: h,
        marginBottom: mb,
        borderRadius: 8,
        backgroundColor: baseColor,
        position: "relative",
        overflow: "hidden",
      }}
    >
      <div
        style={{
          position: "absolute",
          inset: 0,
          background:
            "linear-gradient(90deg, transparent 0%, rgba(255,255,255,0.75) 50%, transparent 100%)",
          transform: `translateX(${shimmerPos}%)`,
        }}
      />
    </div>
  );
};

/** Crisp animated mouse cursor pointer for digital UI worlds. */
export const MouseCursor: React.FC<{ x: number; y: number; clicking?: boolean }> = ({
  x,
  y,
  clicking = false,
}) => (
  <div
    style={{
      position: "absolute",
      left: 0,
      top: 0,
      transform: `translate3d(${x}px, ${y}px, 0) scale(${clicking ? 0.86 : 1})`,
      pointerEvents: "none",
      zIndex: 50,
      filter: "drop-shadow(0 6px 14px rgba(0,0,0,0.85))",
    }}
  >
    <svg width="34" height="42" viewBox="0 0 34 42">
      <path
        d="M 2 2 L 2 34 L 10 26 L 17 39 L 22 36 L 15 23 L 28 23 Z"
        fill="#FFFFFF"
        stroke="#050507"
        strokeWidth="2.5"
        strokeLinejoin="round"
      />
    </svg>
  </div>
);

/** Optical cross-whip light-streak bridge between overlapping Sequences. */
export const WhipBridge: React.FC<{
  globalFrame: number;
  cutFrames: number[];
}> = ({ globalFrame, cutFrames }) => {
  let maxFlash = 0;
  for (const cf of cutFrames) {
    const dist = Math.abs(globalFrame - cf);
    if (dist < 10) {
      const f = 1 - dist / 10;
      if (f > maxFlash) maxFlash = f;
    }
  }
  if (maxFlash < 0.02) return null;

  return (
    <AbsoluteFill
      style={{
        pointerEvents: "none",
        background: `linear-gradient(105deg, transparent 15%, rgba(255,46,76,${(maxFlash * 0.26).toFixed(3)}) 48%, rgba(251,191,36,${(maxFlash * 0.14).toFixed(3)}) 55%, transparent 85%)`,
        mixBlendMode: "screen",
      }}
    />
  );
};

/** Non-dominant bottom footer watermark readable over both Dark and Light worlds. */
export const LyricWatermark: React.FC<{
  songTitle: string;
  artist: string;
  creator?: string;
}> = ({ songTitle, artist, creator = "@iniabdulloh" }) => (
  <div
    style={{
      position: "absolute",
      bottom: 52,
      left: 0,
      right: 0,
      display: "flex",
      justifyContent: "center",
      pointerEvents: "none",
      zIndex: 60,
    }}
  >
    <div
      style={{
        fontFamily: LYRIC_FONTS.mono,
        fontSize: 17,
        letterSpacing: "0.14em",
        color: "rgba(242, 239, 233, 0.64)",
        backgroundColor: "rgba(5, 5, 7, 0.38)",
        padding: "6px 18px",
        borderRadius: 999,
        backdropFilter: "blur(6px)",
        WebkitBackdropFilter: "blur(6px)",
        textShadow: "0 1px 6px rgba(0, 0, 0, 0.65)",
      }}
    >
      created by {creator} &nbsp;|&nbsp; {songTitle} — {artist}
    </div>
  </div>
);
