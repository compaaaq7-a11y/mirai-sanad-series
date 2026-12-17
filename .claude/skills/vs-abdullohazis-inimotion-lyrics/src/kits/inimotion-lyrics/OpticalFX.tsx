import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { LYRIC_PALETTES } from "./palettes";

export interface OpticalFXProps {
  rmsData?: number[];
  bassData?: number[];
  /** Accent color for subtle audio-reactive Pro-Mist edge halation */
  accentRgba?: string;
  /** Vignette opacity (0..1, default 0.72) */
  vignetteStrength?: number;
}

export const OpticalFX: React.FC<OpticalFXProps> = ({
  rmsData = [],
  bassData = [],
  accentRgba = "255,46,76",
  vignetteStrength = 0.72,
}) => {
  const frame = useCurrentFrame();
  const rms = rmsData.length ? (rmsData[Math.min(rmsData.length - 1, frame)] ?? 0) : 0.25;
  const bass = bassData.length ? (bassData[Math.min(bassData.length - 1, frame)] ?? 0) : 0.25;

  const dust = Array.from({ length: 16 }).map((_, i) => {
    const seed = (i + 1) * 97.31;
    const x = (seed * 37) % 1080;
    const baseY = (seed * 53) % 1920;
    const y = (baseY - frame * (0.4 + (i % 4) * 0.22) + 3840) % 1920;
    const size = 2 + (i % 4) * 1.3;
    const alpha = 0.08 + (i % 3) * 0.05 + rms * 0.07;
    return { x, y, size, alpha };
  });

  const grainSeed = Math.floor(frame / 2) % 100;
  const glowAlpha = 0.04 + Math.max(0, bass - 0.45) * 0.2;

  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <svg width="1080" height="1920" style={{ position: "absolute", inset: 0, opacity: 0.85 }}>
        {dust.map((d, i) => (
          <circle
            key={i}
            cx={d.x}
            cy={d.y}
            r={d.size}
            fill={i % 5 === 0 ? LYRIC_PALETTES.dark.crimson : LYRIC_PALETTES.dark.ink}
            opacity={d.alpha}
          />
        ))}
      </svg>

      <AbsoluteFill
        style={{
          background: `radial-gradient(ellipse at 50% 48%, rgba(${accentRgba},${glowAlpha.toFixed(3)}) 0%, transparent 62%)`,
          mixBlendMode: "screen",
        }}
      />

      <svg
        width="100%"
        height="100%"
        style={{ position: "absolute", inset: 0, opacity: 0.06, mixBlendMode: "overlay" }}
      >
        <filter id={`im-grain-${grainSeed}`}>
          <feTurbulence
            type="fractalNoise"
            baseFrequency="0.78"
            numOctaves={2}
            seed={grainSeed}
            stitchTiles="stitch"
          />
        </filter>
        <rect width="100%" height="100%" filter={`url(#im-grain-${grainSeed})`} />
      </svg>

      <AbsoluteFill
        style={{
          background: `radial-gradient(circle at 50% 50%, transparent 48%, rgba(0,0,0,${vignetteStrength}) 100%)`,
        }}
      />
    </AbsoluteFill>
  );
};
