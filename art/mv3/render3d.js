// node render3d.js ENTRY OUTDIR T1,T2,...   أو   node render3d.js ENTRY OUTDIR --range A B FPS
// يرسم المشهد ثلاثي الأبعاد في Chromium (WebGL) ويحفظ كل إطار JPEG باسم NNNNN.jpg أو بالزمن.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const APP = __dirname;
const THREE_DIR = process.env.THREE_DIR || '/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/three/node_modules/three';
const TYPES = { '.js': 'text/javascript', '.html': 'text/html', '.json': 'application/json' };
(async () => {
  const [entry, out] = [process.argv[2], process.argv[3]];
  let jobs;
  if (process.argv[4] === '--range') {
    const a = +process.argv[5], b = +process.argv[6], fps = +process.argv[7];
    jobs = []; for (let i = a; i < b; i++) jobs.push({ t: i / fps, name: String(i).padStart(5, '0') + '.jpg' });
  } else jobs = process.argv[4].split(',').map(x => ({ t: x, name: 'p_' + x + '.jpg' }));
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on('console', m => { if (m.type() === 'error') console.error('PAGE:', m.text()); });
  await page.route('http://mv3.local/**', async r => {
    const u = new URL(r.request().url());
    let f = u.pathname.startsWith('/three/') ? path.join(THREE_DIR, u.pathname.slice(7)) : u.pathname.startsWith('/app/') ? path.join(APP, u.pathname.slice(5)) : path.join(APP, 'index.html');
    if (!fs.existsSync(f)) return r.fulfill({ status: 404, body: 'nf ' + f });
    r.fulfill({ status: 200, contentType: TYPES[path.extname(f)] || 'application/octet-stream', body: fs.readFileSync(f) });
  });
  await page.goto('http://mv3.local/index.html?entry=' + entry);
  await page.waitForFunction(() => window.__ready || window.__err, null, { timeout: 120000 });
  const err = await page.evaluate(() => window.__err);
  if (err) { console.error(err); process.exit(1); }
  for (const j of jobs) {
    const data = await page.evaluate(async t => { await window.renderAt(t); return document.getElementById('c').toDataURL('image/jpeg', 0.93); }, j.t);
    fs.writeFileSync(path.join(out, j.name), Buffer.from(data.split(',')[1], 'base64'));
  }
  await browser.close();
})();
