// node render.js [style ...] — يحفظ صورة PNG لكل أسلوب بجانب هذا الملف
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  p.on('pageerror', e => console.error('PAGE', e.message));
  await p.goto('file://' + path.resolve(__dirname, 'index.html'));
  const names = process.argv.length > 2 ? process.argv.slice(2) : await p.evaluate(() => window.STYLE_NAMES);
  for (const [i, n] of names.entries()) { const label = await p.evaluate(async n => { const l = window.render(n); await document.fonts.load('700 48px Sch'); await document.fonts.ready; return l; }, n); await p.screenshot({ path: path.join(__dirname, `${String(i + 1).padStart(2, '0')}-${n}.png`) }); console.log(n, label); }
  await b.close();
})();
