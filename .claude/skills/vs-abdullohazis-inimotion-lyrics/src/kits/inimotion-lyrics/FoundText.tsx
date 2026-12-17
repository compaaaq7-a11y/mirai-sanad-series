import React from "react";
import { Easing, interpolate } from "remotion";
import { LYRIC_PALETTES } from "./palettes";

export interface TypedSpanProps {
  text: string;
  frame: number;
  start: number;
  duration: number;
  caretColor?: string;
  keepCaretAfter?: number;
  style?: React.CSSProperties;
}

/** Smooth character-by-character typing with glowing caret. */
export const TypedSpan: React.FC<TypedSpanProps> = ({
  text,
  frame,
  start,
  duration,
  caretColor = LYRIC_PALETTES.dark.crimson,
  keepCaretAfter = 24,
  style,
}) => {
  if (frame < start) return null;
  const p = interpolate(frame, [start, start + Math.max(1, duration)], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const count = Math.floor(p * text.length);
  const visible = text.slice(0, count);
  const isTyping = frame >= start && frame <= start + duration + keepCaretAfter;
  const blink =
    frame > start + duration ? Math.floor((frame - start - duration) / 14) % 2 === 0 : true;

  return (
    <span style={{ position: "relative", ...style }}>
      {visible}
      {isTyping && blink && (
        <span
          style={{
            display: "inline-block",
            width: "0.1em",
            height: "0.95em",
            backgroundColor: caretColor,
            boxShadow: `0 0 14px ${caretColor}`,
            verticalAlign: "-0.12em",
            marginLeft: 2,
          }}
        />
      )}
    </span>
  );
};

export interface StabiloProps {
  frame: number;
  start: number;
  duration?: number;
  bg?: string;
  color?: string;
  glow?: string;
  padding?: string;
  children: React.ReactNode;
}

/** Left-to-right marker / stabilo highlight sweep over inline text. */
export const Stabilo: React.FC<StabiloProps> = ({
  frame,
  start,
  duration = 22,
  bg = LYRIC_PALETTES.lightPrint.oxblood,
  color = LYRIC_PALETTES.lightPrint.oxbloodText,
  glow,
  padding = "2px 10px",
  children,
}) => {
  const raw = interpolate(frame, [start, start + duration], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const p = Easing.bezier(0.22, 1, 0.36, 1)(raw);
  const active = p > 0.05;

  return (
    <span
      style={{
        position: "relative",
        display: "inline-block",
        padding,
        color: active ? color : "inherit",
      }}
    >
      <span
        aria-hidden
        style={{
          position: "absolute",
          inset: 0,
          backgroundColor: bg,
          transformOrigin: "left center",
          transform: `scaleX(${p.toFixed(4)})`,
          boxShadow: active && glow ? `0 0 26px ${glow}` : undefined,
          borderRadius: 3,
          zIndex: 0,
        }}
      />
      <span style={{ position: "relative", zIndex: 1 }}>{children}</span>
    </span>
  );
};
