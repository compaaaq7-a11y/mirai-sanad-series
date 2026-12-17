import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";

export interface CamShot {
  /** Local frame inside the current Sequence where this camera pose lands */
  at: number;
  x?: number;
  y?: number;
  z?: number;
  rx?: number;
  ry?: number;
  rz?: number;
  scale?: number;
  blur?: number;
  ease?: "smooth" | "whip" | "snapOut" | "linear";
}

export interface CameraRigProps {
  /** Global start frame of this Sequence (used to sample bassData/rmsData) */
  globalFrom: number;
  shots: CamShot[];
  /** Optional 60fps bass energy array (0..1) from prep-lyric-audio.mjs */
  bassData?: number[];
  /** Optional 60fps RMS energy array (0..1) from prep-lyric-audio.mjs */
  rmsData?: number[];
  fps?: number;
  /** Handheld organic weave intensity (default 1) */
  handheld?: number;
  /** Audio bass Z-punch intensity (default 1) */
  audioPunch?: number;
  perspective?: number;
  children: React.ReactNode;
}

const getEasing = (mode?: CamShot["ease"]) => {
  switch (mode) {
    case "whip":
      return Easing.bezier(0.76, 0, 0.14, 1);
    case "snapOut":
      return Easing.bezier(0.16, 1, 0.3, 1);
    case "linear":
      return Easing.linear;
    case "smooth":
    default:
      return Easing.bezier(0.42, 0, 0.2, 1);
  }
};

function sampleCam(frame: number, shots: CamShot[]) {
  if (shots.length === 0) {
    return { x: 0, y: 0, z: 0, rx: 0, ry: 0, rz: 0, scale: 1, blur: 0, vel: 0 };
  }
  const sorted = [...shots].sort((a, b) => a.at - b.at);
  if (frame <= sorted[0].at) {
    const s = sorted[0];
    return {
      x: s.x ?? 0,
      y: s.y ?? 0,
      z: s.z ?? 0,
      rx: s.rx ?? 0,
      ry: s.ry ?? 0,
      rz: s.rz ?? 0,
      scale: s.scale ?? 1,
      blur: s.blur ?? 0,
      vel: 0,
    };
  }
  const last = sorted[sorted.length - 1];
  if (frame >= last.at) {
    return {
      x: last.x ?? 0,
      y: last.y ?? 0,
      z: last.z ?? 0,
      rx: last.rx ?? 0,
      ry: last.ry ?? 0,
      rz: last.rz ?? 0,
      scale: last.scale ?? 1,
      blur: last.blur ?? 0,
      vel: 0,
    };
  }

  let idx = 0;
  for (let i = 0; i < sorted.length - 1; i++) {
    if (frame >= sorted[i].at && frame <= sorted[i + 1].at) {
      idx = i;
      break;
    }
  }
  const a = sorted[idx];
  const b = sorted[idx + 1];
  const span = Math.max(1, b.at - a.at);
  const rawT = (frame - a.at) / span;
  const easing = getEasing(b.ease);
  const t = easing(rawT);

  const tPrev = easing(Math.max(0, rawT - 0.04));
  const tNext = easing(Math.min(1, rawT + 0.04));
  const speedNorm = Math.abs(tNext - tPrev) / 0.08;
  const dist =
    Math.hypot((b.x ?? 0) - (a.x ?? 0), (b.y ?? 0) - (a.y ?? 0)) +
    Math.abs((b.z ?? 0) - (a.z ?? 0)) * 0.7 +
    Math.abs((b.ry ?? 0) - (a.ry ?? 0)) * 12;
  const vel = (dist / span) * speedNorm;

  return {
    x: interpolate(t, [0, 1], [a.x ?? 0, b.x ?? 0]),
    y: interpolate(t, [0, 1], [a.y ?? 0, b.y ?? 0]),
    z: interpolate(t, [0, 1], [a.z ?? 0, b.z ?? 0]),
    rx: interpolate(t, [0, 1], [a.rx ?? 0, b.rx ?? 0]),
    ry: interpolate(t, [0, 1], [a.ry ?? 0, b.ry ?? 0]),
    rz: interpolate(t, [0, 1], [a.rz ?? 0, b.rz ?? 0]),
    scale: interpolate(t, [0, 1], [a.scale ?? 1, b.scale ?? 1]),
    blur: interpolate(t, [0, 1], [a.blur ?? 0, b.blur ?? 0]),
    vel,
  };
}

export const CameraRig: React.FC<CameraRigProps> = ({
  globalFrom,
  shots,
  bassData = [],
  rmsData = [],
  fps = 60,
  handheld = 1,
  audioPunch = 1,
  perspective = 1100,
  children,
}) => {
  const frame = useCurrentFrame();
  const gFrame = Math.max(0, globalFrom + frame);
  const rms = rmsData.length ? (rmsData[Math.min(rmsData.length - 1, gFrame)] ?? 0) : 0;

  // Smooth bass envelope (8-frame exponential release) — silky subwoofer thump, zero frame-jitter!
  let smoothBass = 0;
  if (bassData.length > 0) {
    let wSum = 0;
    for (let k = 0; k < 8; k++) {
      const idx = Math.max(0, Math.min(bassData.length - 1, gFrame - k));
      const w = Math.exp(-k * 0.35);
      smoothBass += (bassData[idx] ?? 0) * w;
      wSum += w;
    }
    smoothBass = wSum > 0 ? smoothBass / wSum : 0;
  }

  const cam = sampleCam(frame, shots);

  // Organic multi-harmonic handheld weave
  const t = gFrame / fps;
  const driftX = (Math.sin(t * 1.13) * 7 + Math.sin(t * 2.71) * 3) * handheld;
  const driftY = (Math.cos(t * 0.89) * 6 + Math.sin(t * 2.17) * 2.5) * handheld;
  const driftRx = Math.sin(t * 0.97) * 0.9 * handheld;
  const driftRy = Math.cos(t * 0.73) * 1.3 * handheld;
  const driftRz = Math.sin(t * 0.61) * 0.55 * handheld;

  // Silky subwoofer Z-swell (no high-frequency roll jitter that looks like lag after 30fps compression)
  const kick = Math.max(0, smoothBass - 0.48) * 1.45 * audioPunch;
  const zKick = kick * 26;

  // Automatic optical motion blur on fast camera whips
  const motionBlur = Math.min(8, Math.max(0, (cam.vel - 18) * 0.14));
  const totalBlur = cam.blur + motionBlur;
  const rmsScale = 1 + rms * 0.012 * audioPunch;

  return (
    <AbsoluteFill
      style={{
        perspective: `${perspective}px`,
        perspectiveOrigin: "50% 50%",
        overflow: "hidden",
      }}
    >
      <AbsoluteFill
        style={{
          transformStyle: "preserve-3d",
          transform: `translate3d(${(cam.x + driftX).toFixed(2)}px, ${(cam.y + driftY).toFixed(2)}px, ${(cam.z + zKick).toFixed(2)}px) rotateX(${(cam.rx + driftRx).toFixed(2)}deg) rotateY(${(cam.ry + driftRy).toFixed(2)}deg) rotateZ(${(cam.rz + driftRz).toFixed(2)}deg) scale(${(cam.scale * rmsScale).toFixed(4)})`,
          filter: totalBlur > 0.15 ? `blur(${totalBlur.toFixed(2)}px)` : undefined,
          willChange: "transform",
        }}
      >
        {children}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export interface Layer3DProps {
  z?: number;
  x?: number;
  y?: number;
  rx?: number;
  ry?: number;
  rz?: number;
  scale?: number;
  opacity?: number;
  blur?: number;
  style?: React.CSSProperties;
  children: React.ReactNode;
}

export const Layer3D: React.FC<Layer3DProps> = ({
  z = 0,
  x = 0,
  y = 0,
  rx = 0,
  ry = 0,
  rz = 0,
  scale = 1,
  opacity = 1,
  blur = 0,
  style,
  children,
}) => (
  <AbsoluteFill
    style={{
      transformStyle: "preserve-3d",
      justifyContent: "center",
      alignItems: "center",
      opacity,
      transform: `translate3d(${x}px, ${y}px, ${z}px) rotateX(${rx}deg) rotateY(${ry}deg) rotateZ(${rz}deg) scale(${scale})`,
      filter: blur > 0.1 ? `blur(${blur.toFixed(2)}px)` : undefined,
      ...style,
    }}
  >
    {children}
  </AbsoluteFill>
);
