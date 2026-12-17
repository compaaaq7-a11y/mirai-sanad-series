import { loadFont as loadCaveat } from "@remotion/google-fonts/Caveat";
import { loadFont as loadInstrumentSerif } from "@remotion/google-fonts/InstrumentSerif";
import { loadFont as loadJetBrainsMono } from "@remotion/google-fonts/JetBrainsMono";
import { loadFont as loadSpaceGrotesk } from "@remotion/google-fonts/SpaceGrotesk";

const serif = loadInstrumentSerif("normal", { weights: ["400"] });
const serifItalic = loadInstrumentSerif("italic", { weights: ["400"] });
const sans = loadSpaceGrotesk("normal", { weights: ["400", "500", "700"] });
const mono = loadJetBrainsMono("normal", { weights: ["400", "600", "700"] });
const hand = loadCaveat("normal", { weights: ["400", "600", "700"] });

export const LYRIC_FONTS = {
  serif: serif.fontFamily,
  serifItalic: serifItalic.fontFamily,
  sans: sans.fontFamily,
  mono: mono.fontFamily,
  hand: hand.fontFamily,
} as const;

/**
 * Curated Palettes for IniMotion Lyrics:
 * - Never use pure #FFFFFF on Light Paper (use warm newsprint/ivory/off-white).
 * - Never use neon LED glows on Light Paper (use Oxblood / Vintage Ochre / Ink).
 * - Reserve neon crimson/amber/cyan glows strictly for Dark OLED / Billboard / Code worlds.
 */
export const LYRIC_PALETTES = {
  dark: {
    void: "#000000",
    surface: "#0C0D12",
    border: "#222633",
    ink: "#F2EFE9",
    muted: "rgba(242, 239, 233, 0.36)",
    crimson: "#FF2E4C",
    crimsonGlow: "rgba(255, 46, 76, 0.35)",
    amber: "#F59E0B",
    cyan: "#38BDF8",
    emerald: "#22C55E",
  },
  lightPrint: {
    newsprint: "#E8DFCE",
    ivoryBook: "#EFE7D8",
    receipt: "#F1ECE1",
    notebook: "#EFECE3",
    clinical: "#EBF1F6",
    searchBg: "#F3F4F6",
    ink: "#1A1714",
    muted: "rgba(26, 23, 20, 0.46)",
    oxblood: "#9B1B24",
    oxbloodText: "#F6EFE2",
    ochre: "rgba(214, 168, 62, 0.56)",
    amberHighlight: "rgba(234, 179, 8, 0.44)",
    navyInk: "#0F172A",
  },
} as const;

export const DEFAULT_FPS = 60;
export const DEFAULT_WIDTH = 1080;
export const DEFAULT_HEIGHT = 1920;

/** Convert seconds to frame index (default 60fps). */
export const toFrames = (seconds: number, fps = DEFAULT_FPS) =>
  Math.round(seconds * fps);
