// طبقة المتصفح لفحص الجودة: تحمّل مشهد seek(t)، تجمع أخطاء الصفحة والكونسول والطلبات الفاشلة، وتلتقط إطارات.
// node frames.cjs <html مطلق> <outdir> <t1,t2,...>
const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const [html, out, ts] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
  const errs = [], b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', e => errs.push('pageerror: ' + e.message));
  p.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text()); });
  p.on('requestfailed', r => errs.push('requestfailed: ' + r.url()));
  await p.goto('file://' + html);
  const api = await p.evaluate(() => ({ seek: typeof window.seek, dur: window.DURATION, ready: !!window.engineReady }));
  if (api.ready) await p.evaluate(() => window.engineReady);
  const files = [];
  for (const t of ts.split(',').map(Number)) {
    if (api.seek === 'function') await p.evaluate(t => window.seek(t), t);
    const f = `${out}/f_${t.toFixed(2)}.png`; await p.screenshot({ path: f }); files.push(f);
  }
  await b.close(); console.log(JSON.stringify({ api, errors: errs, files }));
})();
