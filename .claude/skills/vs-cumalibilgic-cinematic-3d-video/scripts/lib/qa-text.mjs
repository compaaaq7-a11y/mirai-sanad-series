// --qa: text checks (frame edges, safe area, hidden 3D text, contrast).
import { spawnSync } from 'node:child_process';
import { QA, fmtRange } from './qa-limits.mjs';

// Visible text in the page: one box per text node (union of its line boxes), with its effective opacity.
export const TEXT_PROBE = `(() => {
  const out = [];
  // Which of several texts with the same wording this is: its place among them in the page, hidden ones counted, so the
  // number stays the same while others fade, when a scene rebuilds its text every frame, and in every worker.
  const seen = new Map();
  const nth = (text) => { seen.set(text, (seen.get(text) || 0) + 1); return seen.get(text); };
  // Colours as [r, g, b, a] (0-255, alpha 0-1), from a computed style or any CSS colour.
  const rgba = (v) => {
    const m = String(v).match(/-?[\\d.]+/g);
    if (!m || m.length < 3) return null;
    const k = String(v).startsWith('color(') ? 255 : 1;
    return [+m[0] * k, +m[1] * k, +m[2] * k, m[3] === undefined ? 1 : +m[3]];
  };
  const anyColor = (v) => {
    if (Array.isArray(v)) return v.length >= 3 && v.every(Number.isFinite) ? [v[0], v[1], v[2], v[3] ?? 1] : null;
    const c = document.createElement('canvas').getContext('2d');
    c.fillStyle = '#010203'; c.fillStyle = String(v);
    const f = c.fillStyle;
    if (f === '#010203' && String(v).toLowerCase() !== '#010203') return null;
    return f[0] === '#' ? [parseInt(f.slice(1, 3), 16), parseInt(f.slice(3, 5), 16), parseInt(f.slice(5, 7), 16), 1] : rgba(f);
  };
  const walk = document.createTreeWalker(document.body || document.documentElement, NodeFilter.SHOW_TEXT);
  for (let n = walk.nextNode(); n; n = walk.nextNode()) {
    const text = n.textContent.replace(/\\s+/g, ' ').trim();
    const el = n.parentElement;
    if (!text || !el || el.closest('script,style,noscript,template,canvas')) continue;
    const id = 'html ' + nth(text.slice(0, 40));
    let opacity = 1, shown = true;
    for (let e = el; e; e = e.parentElement) {
      const cs = getComputedStyle(e);
      if (cs.display === 'none') { shown = false; break; }
      opacity *= parseFloat(cs.opacity);
    }
    if (!shown || getComputedStyle(el).visibility !== 'visible' || opacity < ${QA.textOpacity}) continue;
    const range = document.createRange();
    range.selectNodeContents(n);
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    for (const r of range.getClientRects()) {
      if (r.width < 1 || r.height < 1) continue;
      x0 = Math.min(x0, r.left); y0 = Math.min(y0, r.top); x1 = Math.max(x1, r.right); y1 = Math.max(y1, r.bottom);
    }
    if (x1 <= x0) continue;
    // Colour, size and the strongest shadow or outline, for the contrast check. Colours as [r, g, b, a] in 0..255/0..1.
    const cs = getComputedStyle(el);
    const shadows = cs.textShadow === 'none' ? [] : (cs.textShadow.match(/(rgba?|color)\\([^)]*\\)/g) || []).map(rgba).filter(Boolean);
    if (parseFloat(cs.webkitTextStrokeWidth) > 0) shadows.push(rgba(cs.webkitTextStrokeColor));
    const halo = shadows.filter(Boolean).sort((a, b) => b[3] - a[3])[0] || null;
    // The glyphs are painted with -webkit-text-fill-color (color unless it is set). Gradient text paints a background
    // through them instead (background-clip: text, with a transparent fill): its colour is measured from the frame.
    const fill = rgba(cs.webkitTextFillColor) || rgba(cs.color);
    let clipped = false;
    if (fill && fill[3] === 0) for (let e = el; e && !clipped; e = e.parentElement) {
      const es = getComputedStyle(e);
      clipped = (es.backgroundClip === 'text' || es.webkitBackgroundClip === 'text') && (es.backgroundImage !== 'none' || rgba(es.backgroundColor)?.[3] > 0);
    }
    out.push({ text: text.slice(0, 40), id, x0, y0, x1, y1, color: clipped ? null : fill, measure: clipped, opacity, size: parseFloat(cs.fontSize), weight: parseInt(cs.fontWeight, 10) || 400, halo });
  }
  // Text the page draws itself (3D or canvas text) can be reported by window.__qaText() in CSS pixels.
  if (typeof window.__qaText === 'function') {
    seen.clear();
    try {
      for (const b of window.__qaText() || []) {
        if (!b || ![b.x0, b.y0, b.x1, b.y1].every(Number.isFinite) || b.x1 <= b.x0) continue;
        // For the contrast check: the page can hide this text (window.__qaHideText), so what is behind it can be
        // captured; its colour is measured from the frame unless b.color gives it. b.size is the font size in px.
        const text = String(b.text ?? '').slice(0, 40), n = nth(text);
        out.push({ text, id: 'page ' + (b.id ?? n), x0: b.x0, y0: b.y0, x1: b.x1, y1: b.y1, page: true,
          panel: Boolean(b.panel), covered: Number.isFinite(b.covered) ? b.covered : 0, coveredBy: b.coveredBy ? String(b.coveredBy).slice(0, 40) : '',
          hideable: !b.panel && typeof window.__qaHideText === 'function', color: b.color == null ? null : anyColor(b.color),
          opacity: Number.isFinite(b.opacity) ? b.opacity : 1, size: Number.isFinite(b.size) ? b.size : b.y1 - b.y0, weight: Number.isFinite(b.weight) ? b.weight : 700, halo: null });
      }
    } catch (e) { out.push({ error: String(e && e.message || e) }); }
  }
  return out;
})()`;

// Every how many frames 3D text is checked for objects in front of it.
export const coverEvery = (fps) => Math.max(1, Math.round(fps * QA.coverStep));

const textKey = (r) => `${r.text}\0${r.id}`;
/**
 * What to call each text in the report: Map of textKey -> { quoted, name }. Texts that share their wording (two
 * "200 OK" badges) are numbered in page order: "200 OK" #1, "200 OK" #2.
 */
export function textNames(samples) {
  const ids = new Map();
  for (const { rects } of samples) for (const r of rects || []) {
    if (r.error !== undefined) continue;
    if (!ids.has(r.text)) ids.set(r.text, new Set());
    ids.get(r.text).add(r.id);
  }
  const names = new Map();
  for (const [text, set] of ids) {
    [...set].sort((a, b) => a.localeCompare(b, 'en', { numeric: true })).forEach((id, i) => {
      const no = set.size > 1 ? ` #${i + 1}` : '';
      names.set(textKey({ text, id }), { quoted: `"${text}"${no}`, name: text + no });
    });
  }
  return names;
}

/** Text boxes outside the frame or inside the safe-area margins. samples: [{ t, rects }] in CSS pixels. */
export function qaText(samples, { width, height, stills, fps }) {
  const portrait = height > width;
  const margin = { left: 0.05, right: 0.05, top: portrait ? 0.1 : 0.05, bottom: portrait ? 0.15 : 0.05 };
  const groups = new Map();
  const errors = new Map(); // window.__qaText() failures: message -> times
  const covers = new Map(); // 3D text with something in front of it: textKey -> { text, times, worst, by }
  const names = textNames(samples);
  for (const { t, rects, cover } of samples) {
    for (const r of rects || []) {
      if (r.error !== undefined) { errors.set(r.error, [...(errors.get(r.error) || []), t]); continue; }
      if (r.x1 <= 0 || r.y1 <= 0 || r.x0 >= width || r.y0 >= height) continue; // entirely off screen: not seen
      if (cover && r.covered >= QA.coverShare) {
        const c = covers.get(textKey(r)) || { text: r.text, times: [], worst: 0, by: '' };
        c.times.push(t);
        if (r.covered > c.worst) { c.worst = r.covered; c.by = r.coveredBy; }
        covers.set(textKey(r), c);
      }
      if (r.panel) continue; // a panel may run out of the frame
      const outside = [r.x0 < -0.5 && 'left', r.x1 > width + 0.5 && 'right', r.y0 < -0.5 && 'top', r.y1 > height + 0.5 && 'bottom'].filter(Boolean);
      const unsafe = [r.x0 < margin.left * width && 'left', r.x1 > width * (1 - margin.right) && 'right',
        r.y0 < margin.top * height && 'top', r.y1 > height * (1 - margin.bottom) && 'bottom'].filter(Boolean);
      if (!outside.length && !unsafe.length) continue;
      const kind = outside.length ? 'outside' : 'unsafe', edges = outside.length ? outside : unsafe;
      const key = `${textKey(r)}\0${kind}\0${edges.join(',')}`;
      const g = groups.get(key) || { text: r.text, quoted: names.get(textKey(r)).quoted, kind, edges, times: [] };
      g.times.push(t);
      groups.set(key, g);
    }
  }
  const warnings = [];
  for (const g of groups.values()) {
    g.times.sort((a, b) => a - b);
    if (!stills && g.times.length / fps < QA.textSec - 1e-9) continue;
    const start = g.times[0], end = g.times.at(-1);
    const where = g.edges.map((e) => (g.kind === 'outside' ? e : `${e} ${Math.round(margin[e] * 100)}%`)).join(' and ');
    warnings.push({ check: 'text', start, end, text: g.text, edges: g.edges,
      message: g.kind === 'outside'
        ? `text ${g.quoted} is cut off at the ${where} edge ${fmtRange(start, end)}`
        : `text ${g.quoted} is inside the ${where} safe margin ${fmtRange(start, end)}` });
  }
  for (const [key, { text, times, worst, by }] of covers) {
    if (!stills && times.length * coverEvery(fps) / fps < QA.coverSec - 1e-9) continue;
    const start = Math.min(...times), end = Math.max(...times);
    warnings.push({ check: 'text', start, end, text, covered: +worst.toFixed(2), coveredBy: by,
      message: `text ${names.get(key).quoted} is partly hidden ${fmtRange(start, end)}: ${by ? `"${by}"` : 'an object'} is in front of it (up to ${Math.round(worst * 100)}% covered)` });
  }
  for (const [msg, times] of errors) {
    warnings.push({ check: 'text', start: Math.min(...times), end: Math.max(...times), message: `window.__qaText() threw "${msg}" ${fmtRange(Math.min(...times), Math.max(...times))}, so its text was not checked` });
  }
  return warnings.sort((a, b) => a.start - b.start);
}

// ---- contrast: can the text be read against what is behind it?
// For a few moments while each HTML text is visible, the frame is drawn again with all text made transparent and the
// area behind that text is captured. Each pixel there is compared with the text colour (blended by its opacity) as a
// WCAG contrast ratio, or with its shadow or outline when that is stronger, which is how such text stays readable.
// Hides all HTML text for the background capture: its colour and fill, outlines and shadows, and the background of
// gradient text (background-clip: text), which is what paints its glyphs. Other backgrounds stay: they are what the
// text is measured against.
export const HIDE_TEXT = `(() => { let s = document.getElementById('__qa_hide_text');
  if (!s) { s = document.createElement('style'); s.id = '__qa_hide_text'; (document.head || document.documentElement).appendChild(s); }
  for (const e of document.querySelectorAll('[data-qa-clip]')) e.removeAttribute('data-qa-clip');
  for (const e of document.querySelectorAll('body *')) {
    const cs = getComputedStyle(e);
    if (cs.backgroundClip === 'text' || cs.webkitBackgroundClip === 'text') e.setAttribute('data-qa-clip', '');
  }
  s.textContent = '*, *::before, *::after { color: transparent !important; -webkit-text-fill-color: transparent !important; -webkit-text-stroke-color: transparent !important; text-shadow: none !important; transition: none !important; } [data-qa-clip] { background: none !important; }'; })()`;
export const SHOW_TEXT = `document.getElementById('__qa_hide_text')?.remove()`;
const srgbToLinear = (c) => { c /= 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; };
const luminance = (r, g, b) => 0.2126 * srgbToLinear(r) + 0.7152 * srgbToLinear(g) + 0.0722 * srgbToLinear(b);
const contrastRatio = (a, b) => (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);

/**
 * The moments to check. Per text, one frame every QA.contrastStep seconds (at most QA.contrastMax, spread evenly) of
 * those where it is fully shown (at least 95% of its highest opacity: a fade in or out is not meant to be read). Texts share a moment when they are
 * fully shown within 0.25 s of it, so one redraw serves many texts (kinetic type has one element per letter).
 * Returns [{ t, items: [rect, ...] }].
 */
export function contrastMoments(samples, { width, height }) {
  const byText = new Map(), at = new Map();
  for (const { t, rects } of samples) {
    for (const r of rects || []) {
      if ((r.page ? !r.hideable : !r.color && !r.measure) || r.x1 <= 0 || r.y1 <= 0 || r.x0 >= width || r.y0 >= height) continue;
      const key = textKey(r);
      if (!byText.has(key)) byText.set(key, []);
      byText.get(key).push({ t, r });
    }
  }
  const strength = (r) => r.opacity * (r.color ? r.color[3] : 1);
  const picks = [];
  for (const [key, list] of byText) {
    const top = Math.max(...list.map(({ r }) => strength(r)));
    const full = list.filter(({ r }) => strength(r) >= 0.95 * top);
    for (const e of full) at.set(`${key}\0${e.t}`, e.r);
    let chosen = [];
    for (const e of full) if (!chosen.length || e.t - chosen[chosen.length - 1].t >= QA.contrastStep - 1e-6) chosen.push(e);
    if (chosen.length > QA.contrastMax) chosen = Array.from({ length: QA.contrastMax }, (_, j) => chosen[Math.floor(((j + 0.5) / QA.contrastMax) * chosen.length)]);
    for (const e of chosen) picks.push({ key, ...e });
  }
  picks.sort((a, b) => a.t - b.t);
  const moments = [];
  for (const p of picks) {
    const shared = moments.find((m) => Math.abs(m.t - p.t) <= 0.25 && at.has(`${p.key}\0${m.t}`) && !m.items.some((r) => textKey(r) === p.key));
    if (shared) shared.items.push(at.get(`${p.key}\0${shared.t}`));
    else if (!moments.some((m) => m.t === p.t && m.items.some((r) => textKey(r) === p.key))) moments.push({ t: p.t, items: [p.r] });
  }
  return moments;
}

/** Contrast ratio that 80% of the area behind the text reaches. px(x, y) gives the [r, g, b] behind the text. */
export function textContrast(pixels, r) {
  const [tr, tg, tb, ta] = r.color, a = Math.min(1, ta * r.opacity);
  const halo = r.halo && r.halo[3] * r.opacity >= 0.5 ? r.halo : null;
  const ratios = [];
  for (const [br, bg, bb] of pixels) {
    const lb = luminance(br, bg, bb);
    const lt = luminance(a * tr + (1 - a) * br, a * tg + (1 - a) * bg, a * tb + (1 - a) * bb);
    let c = contrastRatio(lt, lb);
    if (halo) {
      const ha = halo[3] * r.opacity;
      c = Math.max(c, contrastRatio(lt, luminance(ha * halo[0] + (1 - ha) * br, ha * halo[1] + (1 - ha) * bg, ha * halo[2] + (1 - ha) * bb)));
    }
    ratios.push(c);
  }
  ratios.sort((x, y) => x - y);
  return ratios[Math.floor(ratios.length * QA.contrastShare)] ?? Infinity;
}

/**
 * The colour a page-drawn text (3D or canvas) shows on screen: the median of the pixels that change most between the
 * frame with the text and the frame without it, at full strength (opacity 1). null when the text did not show.
 */
// The text's colour: the median of the pixels that change most when it is hidden. With a small change (under 30) the
// text may not be drawn at all, so there is nothing to measure, unless it is known to be drawn (HTML gradient text):
// then the small change means it barely stands out, and its colour is still taken.
function measuredTextColor(shown, hidden, box, cw, { drawn = false } = {}) {
  const px = [];
  let most = 0;
  for (let y = box.y0; y < box.y1; y++) for (let x = box.x0; x < box.x1; x++) {
    const i = (y * cw + x) * 3, d = Math.abs(shown[i] - hidden[i]) + Math.abs(shown[i + 1] - hidden[i + 1]) + Math.abs(shown[i + 2] - hidden[i + 2]);
    px.push([d, i]);
    most = Math.max(most, d);
  }
  if (most < (drawn ? 1 : 30)) return null;
  const core = px.filter(([d]) => d >= most / 2).map(([, i]) => i);
  const median = (c) => core.map((i) => shown[i + c]).sort((a, b) => a - b)[core.length >> 1];
  return [median(0), median(1), median(2), 1];
}

/**
 * Warnings for text that is hard to read. capture(t, { hidePage, showHtml }) returns a PNG of the whole frame at t
 * with the HTML text hidden (shown with showHtml), and with the page's own text (window.__qaHideText) hidden too when
 * hidePage is true.
 */
export async function qaContrast(samples, { width, height, capture }) {
  const short = Math.min(width, height);
  const k = Math.min(1, 640 / Math.max(width, height)), cw = Math.max(2, Math.round(width * k)), ch = Math.max(2, Math.round(height * k));
  const decode = async (opts) => {
    const dec = spawnSync('ffmpeg', ['-v', 'error', '-f', 'png_pipe', '-i', '-', '-vf', `scale=${cw}:${ch}:flags=area`, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
      { input: await capture(opts.t, opts), maxBuffer: 1 << 24 });
    return dec.status === 0 && dec.stdout.length >= cw * ch * 3 ? dec.stdout : null;
  };
  const groups = new Map(), names = textNames(samples);
  for (const { t, items } of contrastMoments(samples, { width, height })) {
    // 3D, canvas and gradient text: its colour is measured from the frame, against a capture with only it shown.
    const behind = await decode({ t, hidePage: true });
    const shown = items.some((r) => r.page && !r.color) ? await decode({ t, hidePage: false }) : null;
    const shownHtml = items.some((r) => r.measure) ? await decode({ t, hidePage: true, showHtml: true }) : null;
    if (!behind) continue;
    for (const item of items) {
      const box = { x0: Math.max(0, Math.floor(item.x0 * k)), y0: Math.max(0, Math.floor(item.y0 * k)), x1: Math.min(cw, Math.ceil(item.x1 * k)), y1: Math.min(ch, Math.ceil(item.y1 * k)) };
      if (box.x1 - box.x0 < 1 || box.y1 - box.y0 < 1) continue;
      let r = item;
      if (!r.color) {
        const drawn = r.measure ? shownHtml : shown;
        const color = drawn && measuredTextColor(drawn, behind, box, cw, { drawn: r.measure });
        if (!color) continue;
        r = { ...r, color, opacity: 1 };
      }
      const pixels = [];
      for (let y = box.y0; y < box.y1; y++) for (let x = box.x0; x < box.x1; x++) { const i = (y * cw + x) * 3; pixels.push([behind[i], behind[i + 1], behind[i + 2]]); }
      const ratio = textContrast(pixels, r);
      const large = r.size >= 0.022 * short || (r.weight >= 700 && r.size >= 0.017 * short);
      const need = large ? QA.contrastLarge : QA.contrastSmall;
      const g = groups.get(textKey(r)) || { text: r.text, ...names.get(textKey(r)), worst: Infinity, need, low: [] };
      g.worst = Math.min(g.worst, ratio);
      if (ratio < need) g.low.push(t);
      groups.set(textKey(r), g);
    }
  }
  const warnings = [], ratios = {};
  for (const g of groups.values()) {
    ratios[g.name] = +g.worst.toFixed(2);
    if (!g.low.length) continue;
    const start = Math.min(...g.low), end = Math.max(...g.low);
    warnings.push({ check: 'contrast', start, end, text: g.text, ratio: +g.worst.toFixed(2), need: g.need,
      message: `text ${g.quoted} is hard to read against what is behind it ${fmtRange(start, end)} (contrast ${g.worst.toFixed(1)}:1, needs ${g.need}:1); darken or blur what is behind it, change the text colour, or add a dark text-shadow` });
  }
  return { warnings, ratios };
}
