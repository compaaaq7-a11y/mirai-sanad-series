// node render.js out_dir [t1,t2,...] — يخبز الخلفيات ثم يرسم الإطارات (12/ث)
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const out = process.argv[2]; fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  p.on('pageerror', e => console.error('PAGE', e.message)); p.on('console', m => m.type() === 'error' && console.error('CONSOLE', m.text()));
  await p.goto('file://' + path.resolve(__dirname, 'puppy.html')); await p.evaluate(() => window.engineReady);
  await p.evaluate(() => document.getElementById('vigR').style.display = 'none');
  const baked = {};
  for (const sc of await p.evaluate(() => window.SCENES_LIST)) for (const layer of ['back', 'front']) {
    const has = await p.evaluate(([s, l]) => window.bake(s, l), [sc, layer]); if (!has) continue;
    baked[`${sc}:${layer}`] = 'data:image/png;base64,' + (await p.screenshot({ omitBackground: true })).toString('base64'); }
  await p.evaluate(bk => { window.BAKED = bk; document.getElementById('vigR').style.display = ''; }, baked);
  const dur = await p.evaluate(() => window.DUR);
  const ts = process.argv[3] ? process.argv[3].split(',').map(Number) : [...Array(Math.round(dur * 12))].map((_, i) => i / 12);
  const t0 = Date.now();
  for (let i = 0; i < ts.length; i++) { await p.evaluate(t => window.seek(t), ts[i]); await p.screenshot({ path: path.join(out, String(i).padStart(4, '0') + '.png') });
    if (i % 60 === 0) console.log('frame', i, ((Date.now() - t0) / 1000).toFixed(0) + 's'); }
  await b.close(); console.log('frames', ts.length);
})();
