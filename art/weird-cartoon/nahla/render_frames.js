// node render_frames.js DIR A B  ← يرسم DIR/NNNNN.svg إلى DIR/NNNNN.jpg
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [dir, a, b] = [process.argv[2], +process.argv[3], +process.argv[4]];
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: +(process.env.VW || 1920), height: +(process.env.VH || 1080) } });
  for (let i = a; i < b; i++) {
    const n = String(i).padStart(5, '0');
    await page.setContent(`<html><body style="margin:0;background:#1A1625">${fs.readFileSync(`${dir}/${n}.svg`, 'utf8')}</body></html>`);
    await page.screenshot({ path: `${dir}/${n}.jpg`, type: 'jpeg', quality: 92 });
    fs.unlinkSync(`${dir}/${n}.svg`);
  }
  await browser.close();
})();
