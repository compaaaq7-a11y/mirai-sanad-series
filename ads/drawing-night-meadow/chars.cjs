const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  let s = fs.readFileSync(require('path').join(__dirname, '../characters/sanad-mirai-v2.svg'), 'utf8');
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.setContent(`<html><body style="margin:0;background:transparent">${s}</body></html>`);
  await p.evaluate(() => {
    const svg = document.querySelector('svg');
    [...svg.children].forEach(c => { if (!['defs'].includes(c.tagName) && !['S', 'M'].includes(c.id)) c.remove(); });
    const R = (id, a, x, y) => { const g = document.getElementById(id); g.setAttribute('transform', `rotate(${a} ${x} ${y}) ` + (g.getAttribute('transform') || '')); };
    R('MaR', -112, 798, 1212);   // ميراي تشير إلى الهلال
    R('MH', -8, 720, 1140); R('SH', -6, 370, 1140);   // الرأسان يميلان نحو السماء
  });
  for (const id of ['S', 'M']) {
    const el = await p.$('#' + id);
    await p.evaluate(k => { document.getElementById(k === 'S' ? 'M' : 'S').style.display = 'none'; document.getElementById(k).style.display = ''; }, id);
    await p.screenshot({ path: require('path').join(__dirname, `char_${id}.png`), omitBackground: true });
  }
  await b.close();
})();
