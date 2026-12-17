// Renders the demo landing page (public/demo/html) to PNG: whole page captures plus the separate page parts and their soft shadows.
import {execFileSync} from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {htmlToPng} from '../lib/html-to-png.mjs';

// text parts: name and padded source rectangle (px of the 1290 x 2796 phone capture); same list as src/kit/page.tsx
const pad = (r, p = 6) => ({x: r.x - p, y: r.y - p, w: r.w + 2 * p, h: r.h + 2 * p});
export const TEXT_PARTS = [
  ['wordmark', pad({x: 74, y: 93, w: 354, h: 28})],
  ['eyebrow', pad({x: 373, y: 373, w: 543, h: 21})],
  ['headline1', pad({x: 240, y: 499, w: 810, h: 112}, 10)],
  ['headline2', pad({x: 251, y: 655, w: 796, h: 112}, 10)],
  ['subline', pad({x: 96, y: 880, w: 1098, h: 130}, 8)],
  ['smallprint', pad({x: 315, y: 1312, w: 660, h: 30})],
  ['byline', pad({x: 495, y: 1605, w: 301, h: 35})],
  ['followers', pad({x: 416, y: 1666, w: 457, h: 30})],
];

export default async function run({demoDir, ffmpeg}) {
  const out = path.join(demoDir, 'site');
  const html = path.join(demoDir, 'html');
  const parts = path.join(out, 'parts');
  fs.mkdirSync(parts, {recursive: true});
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'site-'));
  const src = fs.readFileSync(path.join(html, 'site-mobile.html'), 'utf8');

  // whole page captures: 3x, so the phone capture is 1290 wide
  const raw = path.join(tmp, 'mobile-raw.png');
  await htmlToPng(path.join(html, 'site-mobile.html'), raw, 430, 1400, 3);
  const small = ['-compression_level', '100', '-pred', 'mixed'];
  execFileSync(ffmpeg, ['-y', '-loglevel', 'error', '-i', raw, ...small, path.join(out, 'mobile-full.png')]);
  execFileSync(ffmpeg, ['-y', '-loglevel', 'error', '-i', raw, '-vf', 'crop=1290:2796:0:0', ...small, path.join(out, 'mobile-top.png')]);
  await htmlToPng(path.join(html, 'site-desktop.html'), path.join(out, 'desktop-full.png'), 1440, 1900, 1);
  execFileSync(ffmpeg, ['-y', '-loglevel', 'error', '-i', path.join(out, 'desktop-full.png'), '-vf', 'crop=1440:900:0:0', path.join(out, 'desktop-top.png')]);

  // each text part alone on a transparent canvas, and a blurred dark copy used as its soft shadow (half size, 64 px margin)
  for (const [name, r] of TEXT_PARTS) {
    for (const shadow of [false, true]) {
      const file = path.join(tmp, `${name}${shadow ? '-sh' : ''}.html`);
      fs.writeFileSync(file, src.replace('<body>', `<body class="parts${shadow ? ' shadow' : ''}" data-only="${name}">`));
      const sheet = path.join(tmp, `${name}${shadow ? '-sh' : ''}-sheet.png`);
      const sc = shadow ? 1.5 : 3;
      await htmlToPng(file, sheet, 430, 932, sc, true);
      const crop = shadow ? `crop=${Math.round(r.w / 2 + 64)}:${Math.round(r.h / 2 + 64)}:${Math.round(r.x / 2 - 32)}:${Math.round(r.y / 2 - 32)}`
        : `crop=${r.w}:${r.h}:${r.x}:${r.y}`;
      execFileSync(ffmpeg, ['-y', '-loglevel', 'error', '-i', sheet, '-vf', crop, path.join(parts, `${name}${shadow ? '-shadow' : ''}.png`)]);
    }
  }
}
