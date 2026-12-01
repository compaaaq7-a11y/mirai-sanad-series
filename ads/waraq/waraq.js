// «ورقٌ ونور» — أسلوبنا الخاص (styles/06-waraq-wa-noor.md) على رقصة سند وميراي.
// يغلّف seek من dance2.js: نفس الرقصة والنبضات، وعالم جديد من طبقات ورق مقصوص، ضوء مبرَّر، شرارات بكسل، وكوكبة ذهبية في الذرى.
(() => {
  const base = window.seek;
  ['clouds', 'waves', 'palms', 'shells', 'lanterns', 'stars', 'sunG', 'moonG', 'fireworks', 'night'].forEach(id => { const e = document.getElementById(id); if (e) e.style.display = 'none'; });
  ['S', 'M'].forEach(w => document.getElementById(w).setAttribute('filter', 'url(#fxSticker)'));
  const INK = '#2b1d14';
  // ألوان الوقت (سماء ورقية): نهار ← غروب ← ليل
  const PT = [[0, '#bfe0ee', '#f6ecd8', 0], [44, '#c8e4ee', '#f8eed8', 0], [DIP1[1] + 2, '#f7a46b', '#fbe0b0', .2], [DIP2[0] - 2, '#7a4f9a', '#f2a27a', .5], [DIP2[1] + 1, '#2a2457', '#4a3a7a', 1], [DUR, '#241f4d', '#3e3270', 1]];
  function pal(t) { let i = 0; while (i < PT.length - 2 && PT[i + 1][0] <= t) i++; const a = PT[i], b = PT[i + 1], k = sm(seg(t, a[0], b[0])); return { s0: hexL(a[1], b[1], k), s1: hexL(a[2], b[2], k), n: lerp(a[3], b[3], k) }; }
  // تلال مقصوصة بوجهين (مضيء/مظلّل)
  function hills(off, base0, h, n, lit, shade, seed, drawK) { const r = rnd(seed); let s = '', outl = '';
    for (let i = -1; i <= n; i++) { const w = 1480 / n, cx = i * w - (off % w) + w * .5 - 200, hh = h * (.6 + r() * .5), L = cx - w * .75, Rr = cx + w * .75;
      s += `<path d="M${L} ${base0} Q ${cx - w * .3} ${base0 - hh} ${cx} ${base0 - hh} L ${cx} ${base0} Z" fill="${lit}"/><path d="M${cx} ${base0 - hh} Q ${cx + w * .3} ${base0 - hh} ${Rr} ${base0} L ${cx} ${base0} Z" fill="${shade}"/>`;
      outl += `M${L} ${base0} Q ${cx - w * .3} ${base0 - hh} ${cx} ${base0 - hh} Q ${cx + w * .3} ${base0 - hh} ${Rr} ${base0} `; }
    return `<g filter="url(#fxLayer)">${s}<rect x="-200" y="${base0 - 2}" width="1480" height="900" fill="${shade}"/></g><path d="${outl}" fill="none" stroke="${INK}" stroke-width="4" opacity=".55" pathLength="1" stroke-dasharray="1" stroke-dashoffset="${1 - drawK}"/>`; }
  function trees(off, y, seed, night, drawK) { const r = rnd(seed); let s = '';
    for (let i = -1; i < 7; i++) { const x = i * 240 - (off % 240) + r() * 60, h = 120 + r() * 80, rad = 60 + r() * 30, lit = night ? '#3d6b5a' : '#5fbf6a', sh = night ? '#2a4f42' : '#3f9a52';
      s += `<g filter="url(#fxLayer)"><rect x="${x - 10}" y="${y - h}" width="20" height="${h}" fill="${night ? '#5a4030' : '#9a6a3a'}"/><circle cx="${x}" cy="${y - h - rad * .6}" r="${rad}" fill="${sh}"/><path d="M${x - rad} ${y - h - rad * .6} A ${rad} ${rad} 0 0 1 ${x} ${y - h - rad * 1.6} L ${x} ${y - h - rad * .6} Z" fill="${lit}"/><circle cx="${x}" cy="${y - h - rad * .6}" r="${rad}" fill="url(#dotsP)"/></g>
        <circle cx="${x}" cy="${y - h - rad * .6}" r="${rad}" fill="none" stroke="${INK}" stroke-width="4" opacity=".6" pathLength="1" stroke-dasharray="1" stroke-dashoffset="${1 - drawK}"/>`; }
    return s; }
  function world(t) { const P = pal(t), cam = t * 18, draw = i => eob(seg(t, .3 + i * .25, 1.6 + i * .25));
    document.getElementById('sk0').setAttribute('stop-color', P.s0); document.getElementById('sk1').setAttribute('stop-color', P.s1);
    let s = '';
    // شمس/قمر ورق مقصوص بنصف منقّط وأشعة ورقية
    const sunK = seg(t, 0, DIP2[1]), sx = lerp(820, 600, sunK), sy = lerp(330, 900, sm(sunK)), nk = P.n;
    if (nk < .95) s += `<g opacity="${1 - nk}" filter="url(#fxLayer)"><g transform="translate(${sx} ${sy}) rotate(${t * 8})">${[...Array(12)].map((_, i) => `<path transform="rotate(${i * 30})" d="M-16 -150 L16 -150 L0 -205 Z" fill="#ffcf7a"/>`).join('')}</g>
      <circle cx="${sx}" cy="${sy}" r="115" fill="${hexL('#ffd25a', '#ff8a4a', sunK)}"/><path d="M${sx} ${sy - 115} A 115 115 0 0 1 ${sx} ${sy + 115} Z" fill="#000" opacity=".08"/><circle cx="${sx}" cy="${sy}" r="115" fill="url(#dotsP)" opacity=".6"/></g>`;
    if (nk > .05) { s += `<g opacity="${nk}" filter="url(#fxLayer)"><circle cx="820" cy="${lerp(500, 320, nk)}" r="80" fill="#f8f1d8"/><circle cx="850" cy="${lerp(500, 320, nk) - 16}" r="72" fill="${P.s0}"/></g>`;
      const rr = rnd(77); for (let i = 0; i < 40; i++) { const x = rr() * 1080, y = rr() * 900, tw = Math.max(0, Math.sin(t * 2 + i)); s += `<rect x="${x}" y="${y}" width="8" height="8" fill="#fff4c8" opacity="${(nk * (.3 + .7 * tw)).toFixed(2)}"/>`; } }
    // غيوم ورقية
    for (let k = 0; k < 4; k++) { const x = ((k * 370 + t * 14) % 1500) - 260, y = 240 + k * 150; s += `<g transform="translate(${x} ${y}) scale(${.8 + k % 2 * .3})" opacity="${1 - nk * .7}" filter="url(#fxLayer)"><path d="M-110 40 Q -110 0 -60 5 Q -40 -40 10 -20 Q 50 -55 90 -10 Q 130 -5 125 40 Z" fill="#fffaf0"/><path d="M-110 40 H125" stroke="${INK}" stroke-width="3" opacity=".35"/></g>`; }
    // الطبقات: بعيدة/وسط/قريبة
    s += hills(cam * .2, 1180, 260, 4, nk > .5 ? '#5a4f8a' : hexL('#9ad0a6', '#c98a8a', seg(t, 50, 80)), nk > .5 ? '#463d73' : hexL('#79b487', '#a86f78', seg(t, 50, 80)), 3, draw(0));
    s += trees(cam * .45, 1290, 9, nk > .5, draw(1));
    s += hills(cam * .8, 1360, 90, 3, nk > .5 ? '#3a3268' : '#f2c77a', nk > .5 ? '#2c2552' : '#d9a95a', 5, draw(2));
    s += `<rect x="-200" y="1600" width="1480" height="400" fill="url(#dotsP)" opacity=".8"/>`;
    // فوانيس ورقية ليلاً (ضوء مبرَّر)
    const lk = sm(seg(t, DIP1[1] + 12, DIP2[0]));
    if (lk > 0) { s += `<path d="M-20 1150 Q 540 1240 1100 1150" stroke="${INK}" stroke-width="3" fill="none" opacity="${lk}"/>`;
      for (let i = 0; i < 7; i++) { const x = 60 + i * 160, y = 1170 + Math.sin(i) * 10 + Math.abs(i - 3) * -6, c = ['#ff7a8a', '#ffcf5a', '#7ad0ff', '#9be08a', '#c99aff', '#ffa45a', '#ff7a8a'][i];
        s += `<g opacity="${(lk * (.85 + .15 * Math.sin(t * 3 + i))).toFixed(2)}"><circle cx="${x}" cy="${y + 20}" r="62" fill="${c}" opacity=".25"/><rect x="${x - 22}" y="${y}" width="44" height="52" rx="16" fill="${c}" stroke="${INK}" stroke-width="3"/><path d="M${x - 22} ${y + 18} H${x + 22} M${x - 22} ${y + 34} H${x + 22}" stroke="${INK}" stroke-width="2" opacity=".5"/></g>`; } }
    document.getElementById('pool').setAttribute('opacity', (.55 + .45 * nk).toFixed(2));
    return s;
  }
  // شرارات بكسل مربعة على كل نبضة حول الراقصين
  function sparks(t) { const { b, p } = beatAt(t); if (b < 0 || t < INTRO || t > DUR - 2) return ''; let s = '';
    for (const [cx, sd] of [[370, 11], [720, 23]]) { const r = rnd(b * 31 + sd); for (let i = 0; i < 8; i++) { const a = r() * Math.PI * 2, d = 120 + r() * 160 + p * 140, x = cx + Math.cos(a) * d, y = 1180 + Math.sin(a) * d * .8 - p * 60, sz = Math.round((1 - p) * 14);
      if (sz > 1) s += `<rect x="${Math.round(x / 4) * 4}" y="${Math.round(y / 4) * 4}" width="${sz}" height="${sz}" fill="${['#ffd27a', '#ff7a8a', '#7ad0ff', '#fffaf0'][i % 4]}" opacity="${(1 - p).toFixed(2)}"/>`; } }
    return s; }
  // حركة التوقيع: «الكوكبة» — نقاط ذهبية تنطلق من الأيدي وترسم شكلاً في السماء
  const SHAPES = { star: [...Array(10)].map((_, i) => { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 80 : 190; return [Math.cos(a) * r, Math.sin(a) * r]; }),
    heart: [...Array(16)].map((_, i) => { const a = i / 16 * Math.PI * 2; return [16 * Math.pow(Math.sin(a), 3) * 11, -(13 * Math.cos(a) - 5 * Math.cos(2 * a) - 2 * Math.cos(3 * a) - Math.cos(4 * a)) * 11]; }),
    note: [[-80, 120], [-40, 140], [0, 120], [10, 80], [10, -160], [120, -200], [130, -160], [120, 40], [90, 70], [50, 60], [40, 20], [80, 0], [120, 20]] };
  const CONS = [[DIP1[1] + .1, 'star', 540, 520], [DIP2[1] + .1, 'heart', 540, 520], [nearBeat(100.5), 'note', 540, 520], [OUTRO + 7, 'heart', 540, 480]];
  function constel(t) { let s = '';
    for (const [t0, sh, cx, cy] of CONS) { const l = t - t0; if (l < 0 || l > 4.2) continue; const pts = SHAPES[sh], n = pts.length, fade = 1 - seg(l, 3.4, 4.2);
      const pos = pts.map(([x, y], i) => { const k = eob(seg(l, i * .04, .6 + i * .04)), hx = i % 2 ? 488 : 614, hy = 1180; return [lerp(hx, cx + x * 1.5, k), lerp(hy, cy + y * 1.5, k)]; });
      const dk = seg(l, .7, 1.6), segs = Math.floor(dk * n), part = dk * n - segs;
      let d = ''; for (let i = 0; i < segs; i++) { const [a, b] = [pos[i], pos[(i + 1) % n]]; d += `M${a[0]} ${a[1]} L${b[0]} ${b[1]} `; }
      if (segs < n) { const [a, b] = [pos[segs], pos[(segs + 1) % n]]; d += `M${a[0]} ${a[1]} L${lerp(a[0], b[0], part)} ${lerp(a[1], b[1], part)}`; }
      s += `<g filter="url(#fxGold)" opacity="${fade.toFixed(2)}"><path d="${d}" stroke="#ffd27a" stroke-width="8" fill="none" stroke-linecap="round"/>${pos.map(([x, y]) => `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="13" fill="#fff1c2"/>`).join('')}</g>`;
      if (l > 3.2) { const r = rnd(t0 * 100 | 0); for (let i = 0; i < 30; i++) { const [x, y] = pos[i % n], k = seg(l, 3.2, 4.2); s += `<rect x="${(x + (r() - .5) * 200 * k).toFixed(0)}" y="${(y + r() * 260 * k).toFixed(0)}" width="8" height="8" fill="#ffd27a" opacity="${(1 - k).toFixed(2)}"/>`; } } }
    return s; }
  window.seek = t => {
    base(t);
    const { p } = beatAt(t), ob = t > INTRO && t < OUTRO ? Math.pow(1 - clamp(p), 5) : 0, slide = Math.sin(t * .12) * 18;
    document.getElementById('cam').setAttribute('transform', `translate(${540 + slide} 1100) scale(${1 + ob * .01}) translate(-540 -1100)`);
    document.getElementById('world').innerHTML = world(t);
    document.getElementById('sparks').innerHTML = sparks(t);
    document.getElementById('constel').innerHTML = constel(t);
    document.getElementById('grainSeed').setAttribute('seed', (Math.floor(t * 24) % 50) + 1);
    return true;
  };
  window.engineReady = Promise.resolve(true); window.seek(0);
})();
