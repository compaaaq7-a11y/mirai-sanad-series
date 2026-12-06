// بديل agent-browser: لقطة PNG عالية الدقة لملف HTML بـ Playwright المثبّت مسبقاً.
// node shot.cjs diagram.html diagram.png [scale=2]
const { chromium } = require('playwright');
(async () => {
  const [html, png, scale = '2'] = process.argv.slice(2);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: +scale });
  await p.goto('file://' + require('path').resolve(html)); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
  await (await p.$('.container') || p).screenshot({ path: png }); await b.close(); console.log('PNG:', png);
})();
