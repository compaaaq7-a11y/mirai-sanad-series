// tools/story-cues.mjs: write the story film's sound cues (engine/story.js window.__cues: one per cut, fall, jump, payoff, plus each
// shot's sfx list) to cues.json for the shared sound tool. Loads index.html in headless Chrome (same lookup as tools/layout-check.mjs).
//   usage: node tools/story-cues.mjs [dir] > cues.json      then: node ../../tools/sfx.mjs cues.json audio/sfx.wav --length <film s>
import { readdirSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { homedir } from 'node:os';
import { createRequire } from 'node:module';
const dir = resolve(process.argv[2] || '.'), home = homedir();
const find = (root, test, depth = 6) => { let q = [root]; for (let d = 0; d < depth && q.length; d++) { const nq = []; for (const p of q) { let es = []; try { es = readdirSync(p, { withFileTypes: true }); } catch { continue; }
  for (const e of es) { const f = join(p, e.name); if (test(f, e)) return f; if (e.isDirectory()) nq.push(f); } } q = nq; } return null; };
const pc = process.env.PUPPETEER_CORE || find(join(home, '.npm/_npx'), (f, e) => e.isDirectory() && f.endsWith('node_modules/puppeteer-core'), 3);
const chrome = process.env.CHROME || find(join(home, '.cache/hyperframes/chrome'), (f, e) => e.isFile() && /^(chrome-headless-shell|chrome)$/.test(e.name), 5);
if (!pc || !chrome) { console.error('story-cues: no Chrome / puppeteer-core yet: run npx hyperframes once'); process.exit(1); }
const puppeteer = createRequire(join(pc, 'package.json'))(pc);
const b = await puppeteer.launch({ executablePath: chrome, headless: true, args: ['--allow-file-access-from-files', '--no-sandbox'] });
try {
  const p = await b.newPage(); await p.goto('file://' + join(dir, 'index.html'));
  for (let i = 0; i < 120; i++) { if (await p.evaluate('Array.isArray(window.__cues)')) break; await new Promise((r) => setTimeout(r, 250)); }
  const cues = await p.evaluate('window.__cues || []');
  if (!cues.length) { console.error('story-cues: no cues (is film.js a storyFilm() film?)'); process.exitCode = 1; }
  console.log(JSON.stringify(cues, null, 1));
} finally { await b.close(); }
