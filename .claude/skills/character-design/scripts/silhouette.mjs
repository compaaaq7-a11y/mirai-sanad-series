// اختبار الظل: يصيّر ملف SVG (أو صفحة HTML تعرّف window.seek) بالأسود الصافي على أبيض لنرى هل الشخصية تُعرف من ظلّها وحده.
// node silhouette.mjs <ملف.svg|ملف.html> <out.png> [--ids S,M] [--t 9.5] [--keep man]
//   --ids: اعرض هذه المجموعات فقط (لملفات SVG فيها خلفية)، --t: زمن seek لصفحات المحرّك، --keep: معرّف مجموعة الشخصية في صفحة HTML
import { createRequire } from 'module'; import fs from 'fs'; import path from 'path';
const require = createRequire(import.meta.url); const { chromium } = require('playwright');
const args = process.argv.slice(2), [src, out] = args, opt = k => { const i = args.indexOf('--' + k); return i > 0 ? args[i + 1] : null; };
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
if (src.endsWith('.svg')) await p.setContent(`<html><body style="margin:0;background:#fff">${fs.readFileSync(src, 'utf8')}</body></html>`);
else { await p.goto('file://' + path.resolve(src)); await p.waitForFunction(() => window.engineReady !== undefined ? window.engineReady : true); if (opt('t')) await p.evaluate(t => window.seek(+t), opt('t')); }
await p.evaluate(({ ids, keep }) => {
  const svg = document.querySelector('svg'); document.body.style.background = '#fff';
  if (ids) { const keepSet = ids.split(','); [...svg.children].forEach(c => { if (c.tagName !== 'defs' && !keepSet.includes(c.id)) c.remove(); }); }
  if (keep) { const m = document.getElementById(keep); let n = m; while (n && n !== svg) { [...n.parentNode.children].forEach(s => { if (s !== n && s.tagName !== 'defs') s.style.display = 'none'; }); n = n.parentNode; }
    svg.querySelectorAll('[id="manRim"]').forEach(e => e.style.display = 'none'); }
  const st = document.createElement('style');
  st.textContent = `svg *{fill:#000!important;stroke:#000!important;filter:none!important;opacity:1!important;mix-blend-mode:normal!important} svg [fill="none"]{fill:none!important} svg{background:#fff}`;
  document.head.appendChild(st);
}, { ids: opt('ids'), keep: opt('keep') });
await p.screenshot({ path: out }); await b.close(); console.log('تمّ:', out);
