// التقاط إطارات PNG شفافة من صفحة حركة تكشف window.seek(t) و window.DURATION.
// node capture_frames.mjs <page.html> <outdir> [fps=20] [width=560] [height=800]
// الصفحة يمكنها تضمين ملف محلي بـ <!--INCLUDE:مسار نسبي--> (مثل قطعة الشخصيات chars-v2.part.svg).
import { createRequire } from 'module'; import fs from 'fs'; import path from 'path';
const require = createRequire(import.meta.url); const { chromium } = require('playwright');
const [html, outdir, fpsS = '20', wS = '560', hS = '800'] = process.argv.slice(2);
const fps = +fpsS, W = +wS, H = +hS, dir = path.dirname(path.resolve(html));
const src = fs.readFileSync(html, 'utf8').replace(/<!--INCLUDE:(.+?)-->/g, (_, p) => fs.readFileSync(path.join(dir, p.trim()), 'utf8'));
fs.mkdirSync(outdir, { recursive: true });
for (const f of fs.readdirSync(outdir)) if (/^frame_\d+\.png$/.test(f)) fs.unlinkSync(path.join(outdir, f));
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: W, height: H } });
p.on('pageerror', e => console.error('خطأ في الصفحة:', e.message));
const tmp = path.join(dir, `.capture-${process.pid}.html`); fs.writeFileSync(tmp, src);   // نسخة مؤقتة بجانب الأصل (المسارات النسبية تبقى صحيحة)
try { await p.goto('file://' + tmp); } finally { fs.unlinkSync(tmp); }
await p.evaluate(() => window.engineReady);
const dur = await p.evaluate(() => window.DURATION), N = Math.round(dur * fps);
for (let i = 0; i < N; i++) {
  await p.evaluate(t => window.seek(t), i / fps);
  await p.screenshot({ path: path.join(outdir, `frame_${String(i).padStart(4, '0')}.png`), omitBackground: true });
}
await b.close(); console.log(`تمّ: ${N} إطاراً (${dur} ث × ${fps} إطار/ث) في ${outdir}`);
