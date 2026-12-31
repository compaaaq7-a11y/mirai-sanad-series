// يصوّر 1800 إطاراً (30 fps × 60 ث) من scene.html بالمتصفح المحلي
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const dir = process.argv[2];
  fs.mkdirSync(dir, { recursive: true });
  const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--no-sandbox'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await p.goto('file:///home/user/mirai-sanad-series/ads/school-stage/scene.html');
  const N = 1800;
  for (let i = 0; i < N; i++) {
    await p.evaluate(t => setT(t), i / 30);
    await p.screenshot({ path: `${dir}/${String(i).padStart(5, '0')}.png` });
  }
  console.log('frames done', N);
  await b.close();
})();
