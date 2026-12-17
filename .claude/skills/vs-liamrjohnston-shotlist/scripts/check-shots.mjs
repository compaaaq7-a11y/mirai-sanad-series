// Checks the gallery (at least the 34 built-in shots, plus any spin-offs you add; unique ids with matching files and registry entries), then renders frame 60 of every
// composition to out/stills/. Pass --previews to also render LogoOrbit, CostDrop and ClipWallDive to out/previews/*.mp4.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {bundle} from '@remotion/bundler';
import {renderMedia, renderStill, selectComposition, openBrowser} from '@remotion/renderer';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const fail = (m) => { console.error('FAIL:', m); process.exit(1); };

const index = fs.readFileSync(path.join(root, 'src/shots/index.ts'), 'utf8');
const ids = [...index.matchAll(/\{id: "([A-Za-z0-9]+)"/g)].map((m) => m[1]);
if (ids.length < 34) fail(`expected at least 34 gallery entries, found ${ids.length}`);
if (new Set(ids).size !== ids.length) fail('gallery ids are not unique');
const registry = fs.readFileSync(path.join(root, 'src/shots/registry.ts'), 'utf8');
for (const id of ids) {
  if (!fs.existsSync(path.join(root, 'src/shots', `${id}.tsx`))) fail(`missing file src/shots/${id}.tsx`);
  if (!registry.includes(`${id}Shot`)) fail(`${id} is not in the registry`);
}
const files = fs.readdirSync(path.join(root, 'src/shots')).filter((f) => f.endsWith('.tsx'));
if (files.length !== ids.length) fail(`${files.length} shot files but ${ids.length} gallery entries: add every new shot to src/shots/index.ts and registry.ts`);
console.log(`gallery ok: ${ids.length} entries, unique, files and registry match`);

const stills = path.join(root, 'out/stills'), previews = path.join(root, 'out/previews');
fs.mkdirSync(stills, {recursive: true});
fs.mkdirSync(previews, {recursive: true});
const serveUrl = await bundle({entryPoint: path.join(root, 'src/index.ts'), publicDir: path.join(root, 'public')});
const browser = await openBrowser('chrome', {chromiumOptions: {gl: 'angle'}});
const opts = {serveUrl, puppeteerInstance: browser, timeoutInMilliseconds: 120000};
let bad = 0;
for (const id of ids) {
  try {
    const comp = await selectComposition({...opts, id});
    if (comp.durationInFrames <= 60) throw new Error(`duration ${comp.durationInFrames} too short for frame 60`);
    if (comp.width !== 1080 || comp.height !== 1920 || comp.fps !== 30) throw new Error(`format ${comp.width}x${comp.height}@${comp.fps}`);
    await renderStill({...opts, composition: comp, frame: 60, output: path.join(stills, `${id}.png`)});
    console.log('still ok', id);
  } catch (e) { bad++; console.error('still FAIL', id, String(e.message || e).split('\n')[0]); }
}
if (process.argv.includes('--previews')) {
  for (const id of ['LogoOrbit', 'CostDrop', 'ClipWallDive']) {
    try {
      const comp = await selectComposition({...opts, id});
      await renderMedia({...opts, composition: comp, codec: 'h264', crf: 18, outputLocation: path.join(previews, `${id}.mp4`)});
      console.log('preview ok', id);
    } catch (e) { bad++; console.error('preview FAIL', id, String(e.message || e).split('\n')[0]); }
  }
}
await browser.close({silent: true});
if (bad) fail(`${bad} render(s) failed`);
console.log('all checks passed');
