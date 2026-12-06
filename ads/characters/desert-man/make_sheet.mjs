// ورقة تصميم «رجل الصحراء» (شخصية الأعمال الدينية التأمّلية) من محرّك ../../dua-desert/dua.html نفسه — حتى تبقى الشخصية ثابتة في كل عمل قادم.
// node make_sheet.mjs  → sheet.png (1920×1080)
import { createRequire } from 'module'; import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
const require = createRequire(import.meta.url); const { chromium } = require('playwright');
const here = path.dirname(fileURLToPath(import.meta.url));
const ENGINE = path.join(here, '../../dua-desert/dua.html');
const POSES = [[4.5, 'واقف يتأمّل'], [7.0, 'ينزل للجلوس'], [9.2, 'جالس'], [11.5, 'يدعو'], [14.6, 'خشوع'], [26.5, 'يده على صدره']];
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
await p.goto('file://' + ENGINE); await p.waitForFunction(() => window.engineReady);
const shots = [];
for (const [t] of POSES) for (const mode of ['color', 'sil']) {
  await p.evaluate(({ t, mode }) => {
    window.seek(t); const cam = document.getElementById('cam'); cam.setAttribute('transform', '');
    [...cam.children].forEach(c => { c.style.display = c.id === 'man' ? '' : 'none'; });
    document.getElementById('tex').style.display = 'none'; document.querySelector('rect[fill="url(#vig)"]').style.display = 'none';
    document.body.style.background = mode === 'sil' ? '#ffffff' : '#efe4d6';
    document.querySelector('svg').style.background = document.body.style.background;
    let st = document.getElementById('silcss'); if (!st) { st = document.createElement('style'); st.id = 'silcss'; document.head.appendChild(st); }
    st.textContent = mode === 'sil' ? '#man *{fill:#000!important;stroke:#000!important} #manRim{display:none} #folds{display:none}' : '#manRim{opacity:1!important}';
  }, { t, mode });
  shots.push((await p.screenshot({ clip: { x: 240, y: 860, width: 380, height: 640 } })).toString('base64'));
}
const font = fs.readFileSync(path.join(here, '../../../.claude/skills/salam-skill/engine/fonts/ScheherazadeNew-700-arabic.woff2')).toString('base64');
const cell = (i, lbl) => `<div class="c"><img src="data:image/png;base64,${shots[i * 2]}"><img class="s" src="data:image/png;base64,${shots[i * 2 + 1]}"><span>${lbl}</span></div>`;
const html = `<!doctype html><html dir="rtl"><head><meta charset="utf-8"><style>
@font-face{font-family:S;src:url(data:font/woff2;base64,${font})}
body{margin:0;width:1920px;height:1080px;background:#f6efe5;font-family:S,serif;color:#2b1a17;overflow:hidden}
h1{position:absolute;top:26px;right:60px;margin:0;font-size:58px} .sub{position:absolute;top:122px;right:62px;font-size:28px;color:#7a5a4a}
.row{position:absolute;top:190px;right:40px;display:flex;gap:14px} .c{width:200px;text-align:center}
.c img{width:200px;height:500px;object-fit:contain;object-position:center bottom;background:#efe4d6;border-radius:10px;display:block} .c img.s{height:230px;object-fit:contain;background:#fff;margin-top:8px;object-position:center bottom}
.c span{font-size:28px;display:block;margin-top:4px}
.side{position:absolute;top:200px;left:46px;width:520px;font-size:27px;line-height:1.5}
.side b{color:#b5562e} .sw{display:flex;gap:10px;margin:8px 0 14px} .sw div{height:64px;border-radius:8px;color:#fff;font-size:22px;display:flex;align-items:end;padding:6px 8px;box-sizing:border-box}
.foot{position:absolute;bottom:26px;right:60px;font-size:24px;color:#7a5a4a}
</style></head><body>
<h1>رجل الصحراء — ورقة التصميم</h1><div class="sub">شخصية الأعمال الدينية والتأمّلية · ظلّ بلا ملامح · مطابق لبناء رجل الفيديو المرجعي</div>
<div class="row">${POSES.map(([, l], i) => cell(i, l)).join('')}</div>
<div class="side">
<b>الألوان (60/30/10)</b>
<div class="sw"><div style="flex:6;background:#2b1a17">٦٠٪ بني ليلي #2b1a17</div><div style="flex:3;background:#c86f86">٣٠٪ غروب</div><div style="flex:1.2;background:#ffae62;color:#2b1a17">١٠٪ حافة</div></div>
<b>لغة الأشكال</b><br>• مستطيل طويل (الثوب): ثبات ووقار<br>• دائرة صغيرة (العمامة): سكينة<br>• مثلّثان (ذيلا العمامة والبشت): حياة الريح وحركتها<br>
<b>الظلّ</b>: يُعرف من العمامة وذيليها واللحية والكمّين الواسعين والثوب المتّسع للأسفل.<br>
<b>سرد بصري</b>: بشت يطير = سفر وريح؛ قبضتان مضمومتان = بساطة؛ جلوس على الركبتين = خشوع.<br>
<b>ثوابت</b>: جانبي نحو الشمس · بلا وجه · ٧ رؤوس طولاً · يدان صغيرتان · لا موسيقى في أعماله.
</div>
<div class="foot">المحرّك: ads/dua-desert/dua.html · الصفّ العلوي بالألوان مع حافة الضوء، والسفلي اختبار الظلّ</div>
</body></html>`;
const q = await b.newPage({ viewport: { width: 1920, height: 1080 } }); await q.setContent(html); await q.evaluate(() => document.fonts.ready);
await q.screenshot({ path: path.join(here, 'sheet.png') }); await b.close(); console.log('تمّ: sheet.png');
