// فحص ريغ ثنائي الأبعاد مقابل ملف SVG: كل جزء موجود؟ كل مفصل له pivot؟ الأب موجود؟
// ثم ورقة ريغ PNG: الوضع الأساسي + طرفا مدى كل مفصل، مع نقاط الارتكاز.
// الاستعمال: node rig_check.cjs <rig.json> <out.png>   (مجاني، Playwright المثبّت مسبقاً، بلا شبكة)
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const [, , rigPath, outPng = 'rig-sheet.png'] = process.argv;
if (!rigPath) { console.error('node rig_check.cjs <rig.json> <out.png>'); process.exit(2); }
const rig = JSON.parse(fs.readFileSync(rigPath, 'utf8'));
const root = path.resolve(path.dirname(rigPath), '../../../..');
const src = fs.readFileSync(path.join(root, rig.source), 'utf8');
const [defs, chars] = src.split('<!-- CHARS -->');
const [W, H] = rig.canvas;
const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}"><defs>${defs.replace('<!-- DEFS -->', '')}</defs>${chars}</svg>`;
const poses = [['أساسي', 'rest'], ['الحد الأدنى', 0], ['الحد الأعلى', 1]];
const html = `<!doctype html><meta charset=utf-8><style>body{margin:0;background:#fff;font:28px sans-serif;display:flex}
.c{text-align:center}svg{width:360px;height:640px;display:block}</style><body>` +
  poses.map(([l]) => `<div class=c>${svg}<div>${l}</div></div>`).join('') + '</body>';
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 700 }, deviceScaleFactor: 1 });
  await p.setContent(html); await p.evaluate(() => document.fonts.ready);
  const report = await p.evaluate(({ rig, poses }) => {
    const errs = [], warn = [], svgs = [...document.querySelectorAll('svg')];
    for (const [cid, ch] of Object.entries(rig.characters)) {
      const ids = new Set(ch.parts.map(x => x.id));
      for (const part of ch.parts) {
        if (!svgs[0].querySelector('#' + part.id)) errs.push(`${cid}: الجزء ${part.id} غير موجود في SVG`);
        if (part.parent && !ids.has(part.parent)) errs.push(`${cid}: أب ${part.parent} لـ ${part.id} غير معرّف`);
        if (['limb', 'head'].includes(part.kind) && !(ch.joints[part.id] || {}).pivot) errs.push(`${cid}: ${part.id} يتحرك بلا pivot`);
      }
      for (const [jid, j] of Object.entries(ch.joints)) if (j.pivot) {
        const el = svgs[0].querySelector('#' + jid), bb = el && el.getBBox();
        if (bb && (j.pivot[0] < bb.x - 40 || j.pivot[0] > bb.x + bb.width + 40 || j.pivot[1] < bb.y - 120 || j.pivot[1] > bb.y + bb.height + 40))
          warn.push(`${cid}: pivot ${jid} بعيد عن حدود الجزء (${bb.x | 0},${bb.y | 0} ${bb.width | 0}×${bb.height | 0})`);
      }
    }
    const NS = 'http://www.w3.org/2000/svg';
    poses.forEach(([, k], i) => {
      const s = svgs[i];
      for (const [cid, dx] of Object.entries(rig.spacing || {})) { const r = s.querySelector('#' + cid); if (r && typeof dx === 'number') r.setAttribute('transform', `translate(${dx} 0)`); }
      for (const ch of Object.values(rig.characters)) for (const [jid, j] of Object.entries(ch.joints)) {
        if (!j.pivot) continue;
        const a = k === 'rest' ? j.rest : j.rotation[k];
        s.querySelector('#' + jid).setAttribute('transform', `rotate(${a} ${j.pivot[0]} ${j.pivot[1]})`);
        const c = document.createElementNS(NS, 'circle');
        Object.entries({ cx: j.pivot[0], cy: j.pivot[1], r: 14, fill: '#e11d48', stroke: '#fff', 'stroke-width': 5 }).forEach(([a, v]) => c.setAttribute(a, v));
        const gx = (rig.spacing || {})[Object.keys(rig.characters).find(k => rig.characters[k] === ch)] || 0;
        c.setAttribute('cx', j.pivot[0] + gx);
        s.appendChild(c);
      }
    });
    return { errs, warn };
  }, { rig, poses });
  await p.screenshot({ path: outPng }); await b.close();
  report.warn.forEach(w => console.log('  ! ' + w)); report.errs.forEach(e => console.log('  ✗ ' + e));
  console.log(report.errs.length ? `fail (${report.errs.length})` : 'pass', '←', outPng);
  process.exit(report.errs.length ? 1 : 0);
})();
