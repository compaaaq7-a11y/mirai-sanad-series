// Generates 12 abstract vertical clips (gradients plus moving shapes) with ffmpeg into public/demo/clips, and 12 stills from them.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {execFileSync} from 'node:child_process';

const PALETTES = [
  ['#ff5a36', '#6d28d9'], ['#22d3ee', '#1e3a8a'], ['#f472b6', '#7c3aed'], ['#34d399', '#065f46'], ['#facc15', '#c2410c'], ['#60a5fa', '#312e81'],
  ['#fb7185', '#881337'], ['#a3e635', '#0f766e'], ['#38bdf8', '#9333ea'], ['#fbbf24', '#be123c'], ['#2dd4bf', '#1d4ed8'], ['#e879f9', '#be185d'],
];
const hex = (h) => '0x' + h.slice(1);
const sh = (cmd, args) => execFileSync(cmd, args, {stdio: ['ignore', 'ignore', 'inherit']});

export default async function run({demoDir, ffmpeg = 'ffmpeg'}) {
  const clips = path.join(demoDir, 'clips'), stills = path.join(demoDir, 'stills'), tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'cs-sprites-'));
  for (const d of [clips, stills]) fs.mkdirSync(d, {recursive: true});
  // shape sprites: circle, ring, rounded square (alpha)
  const sprites = {
    circle: "if(lt(hypot(X-160,Y-160),150),210,0)",
    ring: "if(between(hypot(X-160,Y-160),110,150),230,0)",
    square: "if(lt(max(abs(X-160),abs(Y-160)),130),200,0)",
  };
  for (const [name, a] of Object.entries(sprites)) {
    const out = path.join(tmp, `${name}.png`);
    if (!fs.existsSync(out)) sh(ffmpeg, ['-y', '-v', 'error', '-f', 'lavfi', '-i', 'color=c=white:s=320x320,format=rgba', '-vf', `geq=r=255:g=255:b=255:a='${a}'`, '-frames:v', '1', out]);
  }
  const names = Object.keys(sprites);
  for (let i = 0; i < 12; i++) {
    const id = String(i + 1).padStart(2, '0');
    const out = path.join(clips, `clip-${id}.mp4`);
    const [c0, c1] = PALETTES[i];
    const s1 = names[i % 3], s2 = names[(i + 1) % 3];
    const sp = 0.015 + 0.004 * (i % 4);
    const ph = (i * 0.9).toFixed(2);
    const fc = [
      `gradients=s=720x1280:c0=${hex(c0)}:c1=${hex(c1)}:x0=0:y0=0:x1=720:y1=1280:speed=${sp}:rate=30:d=10[bg]`,
      `[0:v]scale=${300 + 40 * (i % 3)}:-1,format=rgba,colorchannelmixer=aa=0.35[a]`,
      `[1:v]scale=${220 + 50 * (i % 4)}:-1,format=rgba,colorchannelmixer=aa=0.45[b]`,
      `[bg][a]overlay=x='(W-w)/2+(W/2-w/2-30)*sin(t*0.8+${ph})':y='(H-h)/2+(H/3)*sin(t*0.55+${ph}+1)':shortest=1[m]`,
      `[m][b]overlay=x='(W-w)/2+(W/2-w/2-30)*cos(t*1.1+${ph})':y='(H-h)/2+(H/3.2)*cos(t*0.7+${ph})':shortest=1[n]`,
      `[n]hue=h='t*${14 + 3 * (i % 5)}':s=1.15,vignette=PI/5,format=yuv420p[v]`,
    ].join(';');
    sh(ffmpeg, ['-y', '-v', 'error', '-loop', '1', '-framerate', '30', '-t', '10', '-i', path.join(tmp, `${s1}.png`), '-loop', '1', '-framerate', '30', '-t', '10', '-i', path.join(tmp, `${s2}.png`),
      '-filter_complex', fc, '-map', '[v]', '-an', '-t', '10', '-r', '30', '-c:v', 'libx264', '-crf', '24', '-preset', 'medium', '-movflags', '+faststart', out]);
    sh(ffmpeg, ['-y', '-v', 'error', '-ss', '3.5', '-i', out, '-frames:v', '1', path.join(stills, `still-${id}.png`)]);
  }
}
