// يرسم ملفات SVG إلى PNG شفافة بمتصفح Chromium (يدعم التدرّجات والأنماط والمرشّحات كما تظهر في المتصفح)
// node render_svgs.js manifest.json   ← [{"svg": "...", "png": "...", "w": 520, "h": 1060}]
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const list = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const browser = await chromium.launch();
  const page = await browser.newPage({ deviceScaleFactor: 1 });
  for (const it of list) {
    await page.setViewportSize({ width: it.w, height: it.h });
    await page.setContent(`<html><body style="margin:0;background:transparent">${fs.readFileSync(it.svg, 'utf8')}</body></html>`);
    await page.screenshot({ path: it.png, omitBackground: true, clip: { x: 0, y: 0, width: it.w, height: it.h } });
  }
  await browser.close();
  console.log(`rendered ${list.length}`);
})();
