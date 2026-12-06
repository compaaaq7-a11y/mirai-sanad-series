// node render.mjs <رسمة.js> <out.png> [W H]  — يصوّر رسمة «حِبر» على أبيض نقي (1920×1080 افتراضياً، 16:9)
import { createRequire } from 'module'; import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
const require = createRequire(import.meta.url); const { chromium } = require('playwright');
const here = path.dirname(fileURLToPath(import.meta.url));
const [drawing, out, Ws = '1920', Hs = '1080'] = process.argv.slice(2);
const font = f => 'data:font/woff2;base64,' + fs.readFileSync(path.join(here, f)).toString('base64');
const html = `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:Sch;src:url(${font('ScheherazadeNew-700-arabic.woff2')})}
@font-face{font-family:Ruqaa;src:url(${font('ArefRuqaa-700-arabic.woff2')})}
html,body{margin:0;background:#fff}</style></head><body>
<script>window.SK_W=${+Ws};window.SK_H=${+Hs};</script></body></html>`;
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: +Ws, height: +Hs } });
p.on('pageerror', e => { console.error('خطأ:', e.message); process.exitCode = 1; });
await p.setContent(html); await p.evaluate(() => document.fonts.load('46px Sch')); await p.evaluate(() => document.fonts.load('46px Ruqaa'));
await p.addScriptTag({ content: fs.readFileSync(path.join(here, 'sketch.js'), 'utf8') });
await p.addScriptTag({ content: fs.readFileSync(path.resolve(drawing), 'utf8') });
await p.screenshot({ path: out }); await b.close(); console.log('تمّ:', out);
