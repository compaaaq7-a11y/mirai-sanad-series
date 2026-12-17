// Limits of the --qa checks and how times are written in their messages.

// Picture checks run on a small grey copy of each frame (long side 320 px; transparent pixels shown over mid grey),
// decoded by ffmpeg from the finished file. Text checks read the page's text boxes after each seek(), in the same
// DevTools call that draws the frame, so they cost almost nothing.
export const QA = {
  size: 320,          // long side of the analysed copy
  blankRange: 8,      // brightest minus darkest pixel (0..255) at or below which a frame has no picture
  darkMax: 40,        // a frame whose brightest pixel stays below this is too dark
  whiteShare: 0.2,    // share of near-white pixels above which a frame is blown out
  staticDiff: 0.1,    // mean change per pixel (0..255) below which two frames count as the same picture
  flashSec: 0.2,      // blown-out stretches up to this long are a flash (a note), not a fault
  staticSec: 1,       // frozen stretches longer than this are reported
  flicker: 12,        // brightness jump (0..255) of the whole frame or a quarter of it that comes straight back
  flickerReturn: 0.5, // ... counted only where frames i-1 and i+1 differ less than this times the change into frame i
  fadeSec: 1,         // black or dark frames at the very start or end up to this long are a fade, not a fault
  gapSec: 0.5,        // ... and in the middle up to this long are a dip-to-black transition
  textSec: 0.25,      // text problems shorter than this (a title sliding in) are not reported
  coverShare: 0.08,   // share of a 3D text hidden by objects in front of it above which it is reported ...
  coverSec: 0.5,      // ... when that lasts at least this long in total (an object may pass quickly)
  coverStep: 0.2,     // seconds between the frames checked for it: each 3D text costs two extra small draws
  textOpacity: 0.3,   // text fainter than this is ignored
  contrastSmall: 4.5, // WCAG contrast ratio that text needs against what is behind it ...
  contrastLarge: 3,   // ... or, when large (24 px, or 18.5 px bold, at 1080p: scaled with the frame's short side)
  contrastShare: 0.2, // the ratio is the one that 80% of the area behind the text reaches (busy backgrounds vary)
  contrastStep: 0.5,  // seconds between the moments checked while a text is fully shown ...
  contrastMax: 40,    // ... and at most this many per text (a long video is checked more sparsely)
  loopRatio: 3,       // --qa-loop: the step from the last frame back to the first may be this many times the steps
                      // next to it (first and last step of the video): more is a jump
  loopMin: 1,         // ... and a jump is never reported below this mean change per pixel (0..255)
  loopRepeat: 0.5,    // a seam step below this share of the steps next to it is a repeated frame (a hitch) ...
  loopMoving: 0.6,    // ... when those steps show clear motion: identical frames still differ by about 0.3 after
                      // compression at 320 px, so smaller steps cannot be told apart from a repeat
};

export const fmtT = (t) => `${t.toFixed(2)} s`;
export const fmtRange = (a, b) => (Math.abs(b - a) < 1e-6 ? `at ${fmtT(a)}` : `at ${a.toFixed(2)}-${fmtT(b)}`);
