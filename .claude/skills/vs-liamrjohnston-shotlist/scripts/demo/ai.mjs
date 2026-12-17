// Extra demo assets for the generation-tool shots: the first frame of the first demo clip, used as the still that turns into motion.
import fs from 'node:fs';
import path from 'node:path';
import {execFileSync} from 'node:child_process';

export default async function run({demoDir, ffmpeg}) {
  const clip = path.join(demoDir, 'clips', 'clip-01.mp4');
  if (!fs.existsSync(clip)) { console.log('ai: demo clips missing, run the clips module first'); return; }
  fs.mkdirSync(path.join(demoDir, 'ai'), {recursive: true});
  execFileSync(ffmpeg, ['-y', '-loglevel', 'error', '-i', clip, '-frames:v', '1', path.join(demoDir, 'ai', 'clip-01-first.png')]);
}
