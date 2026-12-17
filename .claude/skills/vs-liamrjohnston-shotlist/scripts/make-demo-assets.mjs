// Regenerates every demo asset in public/demo/: runs each module in scripts/demo/ (alphabetical).
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const demoDir = path.join(root, 'public', 'demo');
const only = process.argv.slice(2);
const files = fs.readdirSync(path.join(root, 'scripts', 'demo')).filter((f) => f.endsWith('.mjs')).sort();
for (const f of files) {
  if (only.length && !only.includes(f.replace('.mjs', ''))) continue;
  console.log('demo assets:', f);
  const mod = await import(pathToFileURL(path.join(root, 'scripts', 'demo', f)).href);
  await mod.default({root, demoDir, ffmpeg: process.env.FFMPEG || '/opt/homebrew/bin/ffmpeg'});
}
console.log('done');
