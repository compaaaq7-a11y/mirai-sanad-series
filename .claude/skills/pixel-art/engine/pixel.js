// pixel.js — محرّك «بكسل آرت 16-بت» حتمي: لوحة صغيرة (افتراضياً 180×320 عمودي أو 320×180 أفقي) تُكبَّر ×6 بلا تنعيم.
// لوحة ألوان ثابتة (Sweetie 16 — مجانية)، تظليل بالتنقيط (Bayer 4×4) فقط، حركة الشخصيات 8–12 إطاراً/ث،
// الكاميرا بالبكسل الكامل، وحوار يُكتب حرفاً حرفاً في صندوق بإطار. كل شيء دالة في الزمن t ← window.seek(t).
const PAL = { ink: '#1a1c2c', plum: '#5d275d', red: '#b13e53', orange: '#ef7d57', yellow: '#ffcd75', lime: '#a7f070', green: '#38b764', blue: '#41a6f6',
  g0: '#333c57', g1: '#566c86', g2: '#94b0c2', white: '#f4f4f4' };
const PAL_RGB = Object.values(PAL).map(h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)));
const BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]];

function makePixel(W, H, scale = 6) {
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H;
  cv.style.cssText = `width:${W * scale}px;height:${H * scale}px;image-rendering:pixelated;display:block`;
  const g = cv.getContext('2d'); g.imageSmoothingEnabled = false;
  document.body.style.margin = 0; document.body.style.background = PAL.ink; document.body.appendChild(cv);
  return { cv, g, W, H };
}
// تعبئة مستطيل بين لونين بالتنقيط: k (0..1) نسبة اللون الثاني — أو تدرّج عمودي بين k0 وk1
function dither(g, x, y, w, h, c1, c2, k0, k1 = k0) {
  x |= 0; y |= 0;
  for (let j = 0; j < h; j++) { const k = k0 + (k1 - k0) * (h > 1 ? j / (h - 1) : 0);
    for (let i = 0; i < w; i++) { const th = (BAYER[(y + j) & 3][(x + i) & 3] + .5) / 16; g.fillStyle = k > th ? c2 : c1; g.fillRect(x + i, y + j, 1, 1); } }
}
// شكل بكسل من نص: كل حرف = لون من خريطة، '.' = شفاف
// px = حجم بكسل الشخصية (1 أو 2): الشخصيات بـ 2 تبقى بكسلية ومقروءة على الجوال
function sprite(g, rows, map, x, y, flip = false, px = 1) {
  x = Math.round(x); y = Math.round(y);
  rows.forEach((r, j) => { for (let i = 0; i < r.length; i++) { const ch = r[flip ? r.length - 1 - i : i]; if (ch === '.' || !map[ch]) continue; g.fillStyle = map[ch]; g.fillRect(x + i * px, y + j * px, px, px); } });
}
// رقم إطار الحركة بمعدّل fps ثابت (8–12)
const frameAt = (t, fps, n) => Math.floor(t * fps) % n;
// كاميرا بالبكسل الكامل
const snap = v => Math.round(v);

// نص بكسلي: يُرسم بخط صغير ثم يُقطَّع إلى لون واحد (بلا تنعيم) — يعمل مع العربية (التشكيل الصحيح للحروف من المتصفح)
const _tc = document.createElement('canvas'), _tg = _tc.getContext('2d', { willReadFrequently: true });
function pixelText(g, str, x, y, { size = 8, font = 'Tajawal', weight = 800, color = PAL.white, align = 'right', rtl = true, thr = 110 } = {}) {
  if (!str) return 0;
  _tg.font = `${weight} ${size}px "${font}"`; const w = Math.ceil(_tg.measureText(str).width) + 4, h = Math.ceil(size * 1.6);
  _tc.width = w; _tc.height = h; _tg.font = `${weight} ${size}px "${font}"`; _tg.direction = rtl ? 'rtl' : 'ltr'; _tg.textAlign = rtl ? 'right' : 'left'; _tg.textBaseline = 'middle';
  _tg.fillStyle = '#fff'; _tg.fillText(str, rtl ? w - 2 : 2, h / 2);
  const d = _tg.getImageData(0, 0, w, h).data, ox = align === 'right' ? x - w : align === 'center' ? x - w / 2 : x;
  g.fillStyle = color;
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) if (d[(j * w + i) * 4 + 3] > thr) g.fillRect(Math.round(ox + i), Math.round(y - h / 2 + j), 1, 1);
  return w;
}
// صندوق حوار بإطار، والنص يُكتب تدريجياً (cps حرف/ث). يرجع true عند اكتمال الكتابة.
function dialog(g, W, H, text, t0, t, { cps = 14, name = '', y = null, size = 8, font = 'Tajawal' } = {}) {
  if (t < t0) return false;
  const bh = 34, by = y ?? H - bh - 6, bx = 6, bw = W - 12;
  g.fillStyle = PAL.ink; g.fillRect(bx, by, bw, bh);
  g.fillStyle = PAL.white; g.fillRect(bx + 1, by + 1, bw - 2, 1); g.fillRect(bx + 1, by + bh - 2, bw - 2, 1); g.fillRect(bx + 1, by + 1, 1, bh - 2); g.fillRect(bx + bw - 2, by + 1, 1, bh - 2);
  g.fillStyle = PAL.g1; g.fillRect(bx + 3, by + 3, bw - 6, 1);
  if (name) { const nw = pixelText(g, name, bx + bw - 8, by - 1, { size: 7, color: PAL.yellow, font }); }
  const n = Math.min(text.length, Math.floor((t - t0) * cps)); const shown = text.slice(0, n);
  // التفاف بسيط على سطرين عند المسافات
  const words = shown.split(' '), lines = ['']; const maxW = bw - 16; _tg.font = `800 ${size}px "${font}"`;
  words.forEach(wd => { const L = lines[lines.length - 1], tryL = L ? L + ' ' + wd : wd; if (_tg.measureText(tryL).width > maxW && L) lines.push(wd); else lines[lines.length - 1] = tryL; });
  lines.slice(0, 2).forEach((L, i) => pixelText(g, L, bx + bw - 8, by + 12 + i * 12, { size, font }));
  const done = n >= text.length;
  if (done && Math.floor(t * 3) % 2 === 0) { g.fillStyle = PAL.yellow; g.fillRect(bx + 8, by + bh - 7, 3, 2); g.fillRect(bx + 9, by + bh - 5, 1, 1); }  // سهم «التالي» يومض
  return done;
}
// تحميل خط عربي محلي قبل البدء
async function loadFont(name, url, weight = '800') { try { const f = new FontFace(name, `url(${url})`, { weight }); await f.load(); document.fonts.add(f); } catch (e) { console.error('font', e.message); } }
