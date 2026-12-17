// Names the fonts a page asks for that this machine does not have.
import { evaluate } from './chrome.mjs';

// Fonts the page's text asks for that this machine does not have. A system font ("Segoe UI", Consolas, Arial Black)
// exists on some machines only; elsewhere the text is drawn in another font (the next one in the list, or one that
// fontconfig substitutes on Linux) and the video changes from machine to machine. FONT_MARK tags one element per
// font-family list among those with text of their own (hidden ones too: a title that fades in later); Chrome then
// says which font it really drew each one with (CSS.getPlatformFontsForNode), which is compared with the first
// family of the list. Generic families (sans-serif) are not checked: they never promise a particular font.
const FONT_MARK = `(() => {
  const GENERIC = new Set(['serif', 'sans-serif', 'monospace', 'cursive', 'fantasy', 'system-ui', 'ui-serif', 'ui-sans-serif',
    'ui-monospace', 'ui-rounded', 'math', 'emoji', 'fangsong', '-apple-system', 'blinkmacsystemfont']);
  const unquote = (f) => f.trim().replace(/^["']|["']$/g, '');
  const seen = new Set(), out = [];
  for (const el of document.body ? document.body.querySelectorAll('*') : []) {
    if (['SCRIPT', 'STYLE', 'NOSCRIPT', 'TEMPLATE'].includes(el.tagName)) continue;
    const own = [...el.childNodes].filter((n) => n.nodeType === 3).map((n) => n.textContent).join('').replace(/\\s+/g, ' ').trim();
    if (!own) continue;
    const st = getComputedStyle(el);
    if (st.display === 'none') continue;
    const list = st.fontFamily.split(',').map(unquote).filter(Boolean);
    if (!list.length || GENERIC.has(list[0].toLowerCase()) || seen.has(st.fontFamily)) continue;
    seen.add(st.fontFamily);
    el.setAttribute('data-c3v-font', String(out.length));
    out.push({ family: list[0], text: own.slice(0, 40) });
  }
  return out;
})()`;
const normFont = (name) => name.toLowerCase().replace(/[^a-z0-9]/g, '');

/** [{ family, used, text }] for text drawn in another font than the first one its font-family list names; null when
 * the check could not run. */
export async function missingFonts(S, verbose = false) {
  const missing = [];
  try {
    const marked = await evaluate(S, FONT_MARK);
    if (!marked.length) return [];
    await S('DOM.enable');
    await S('CSS.enable');
    const { root } = await S('DOM.getDocument', { depth: 0 });
    for (const [i, m] of marked.entries()) {
      const { nodeId } = await S('DOM.querySelector', { nodeId: root.nodeId, selector: `[data-c3v-font="${i}"]` });
      if (!nodeId) continue;
      const { fonts } = await S('CSS.getPlatformFontsForNode', { nodeId });
      if (!fonts?.length) continue; // nothing laid out (e.g. inside a display: none parent)
      const top = fonts.reduce((a, b) => (b.glyphCount > a.glyphCount ? b : a));
      const want = normFont(m.family);
      // An @font-face family may name its file differently ("Pop" for Poppins), so any web font counts for it.
      const webFont = await evaluate(S, `[...document.fonts].some((f) => f.family.replace(/^["']|["']$/g, '').toLowerCase() === ${JSON.stringify(m.family.toLowerCase())} && f.status === 'loaded')`);
      if (webFont ? !top.isCustomFont : (normFont(top.familyName) !== want && normFont(top.postScriptName || '').indexOf(want) !== 0)) {
        missing.push({ family: m.family, used: top.familyName, text: m.text });
      }
    }
  } catch (e) {
    // The font check only warns: if Chrome cannot answer it (an older version, a DevTools error), skip it, never the render.
    if (verbose) console.error(`[font check skipped] ${e.message}`);
    return null;
  } finally {
    await evaluate(S, `document.querySelectorAll('[data-c3v-font]').forEach((e) => e.removeAttribute('data-c3v-font'))`).catch(() => {});
    await S('CSS.disable').catch(() => {});
    await S('DOM.disable').catch(() => {});
  }
  return missing;
}
export const fontLines = (missing) => [...new Map(missing.map((f) => [`${f.family}>${f.used}`, f])).values()].map((f) =>
  `"${f.family}" is not on this machine, so "${f.text}" is drawn in "${f.used}"; `
  + 'ship the font with the scene (@font-face, as templates/starter/fonts/fonts.css does) so it looks the same everywhere');
