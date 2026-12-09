// node render.js out_dir [t1,t2,...]  — بلا أوقات: كل إطارات 12/ث لكامل المدة
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const out = process.argv[2]; fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  p.on('pageerror', e => console.error('PAGE', e.message));
  await p.goto('file://' + path.resolve(__dirname, 'paper-forest.html')); await p.evaluate(() => window.engineReady);
  const dur = await p.evaluate(() => window.DUR);
  const ts = process.argv[3] ? process.argv[3].split(',').map(Number) : [...Array(Math.round(dur * 12))].map((_, i) => i / 12);
  for (let i = 0; i < ts.length; i++) { await p.evaluate(t => window.seek(t), ts[i]); await p.screenshot({ path: path.join(out, String(i).padStart(4, '0') + '.png') }); }
  await b.close(); console.log('frames', ts.length);
})();
