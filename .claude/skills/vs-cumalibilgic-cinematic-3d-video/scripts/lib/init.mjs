// --init: copies the starter scene into a new folder.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { die } from './util.mjs';

const STARTER = fileURLToPath(new URL('../../templates/starter', import.meta.url));

/** Copies templates/starter to dir (created if needed) and returns the path of its index.html. Never overwrites. */
export function initProject(dir) {
  if (dir === undefined || dir === true || !String(dir).trim()) die('--init needs a folder name, e.g. --init my-video');
  const to = path.resolve(String(dir));
  if (fs.existsSync(to)) {
    if (!fs.statSync(to).isDirectory()) die(`--init: ${to} is a file; pass the name of a new folder`);
    if (fs.readdirSync(to).length) die(`--init: ${to} is not empty, so nothing was copied; pass the name of a new folder`);
  }
  if (!fs.existsSync(path.join(STARTER, 'index.html'))) die(`--init: the starter scene is missing (${STARTER}); install the skill again`);
  if (!path.relative(STARTER, to).startsWith('..') && !path.isAbsolute(path.relative(STARTER, to))) die('--init: pick a folder outside templates/starter');
  fs.cpSync(STARTER, to, { recursive: true });
  return path.join(to, 'index.html');
}

/** The commands to run next, as they can be pasted into the same terminal. */
export function nextSteps(scene, script = process.argv[1]) {
  const short = (p) => { const rel = path.relative(process.cwd(), p); return rel.length < p.length ? rel : p; };
  // Windows paths are quoted too: without quotes Git Bash drops the backslashes.
  const quote = (p) => (/[^\w./:~-]/.test(p) ? `"${p}"` : p);
  const run = `node ${quote(short(script))} ${quote(short(scene))}`, at = (f) => quote(short(path.join(path.dirname(scene), f)));
  return [`Created ${path.dirname(scene)} (edit index.html)`, '',
    'Live preview in a browser:', `  ${run} --serve`,
    'Look at a few frames:', `  ${run} --stills 0,3,5.6,7.5 --sheet --out ${at('stills')}`,
    'Render the video:', `  ${run} --out ${at('video.mp4')}`].join('\n');
}
