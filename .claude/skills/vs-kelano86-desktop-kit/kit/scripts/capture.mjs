// Capture a web page as one tall image for the kit's Chrome window, with the Chrome already
// installed on the machine and nothing else: it speaks the DevTools protocol over Node's own
// WebSocket. The page is laid out at a normal window size (so 100vh heroes stay one screen tall),
// scrolled once top to bottom so on-scroll animations play, then shot whole at 2x for sharp zooms.
// Needs Node 22 or later and Google Chrome.
//
//   node scripts/capture.mjs https://example.com public/desktop/pages/example.jpg
//   node scripts/capture.mjs https://example.com public/desktop/pages/example.jpg --scale=4 --tiles --settle=1500   (for 4K)
//   options: --width=1440 --height=900 --scale=2 --max=9000 --wait=2500 --step=220 --settle=900 --tiles --chrome="C:/.../chrome.exe"
//
// --step is the pause at each scroll position and --settle the pause back at the top (and per
// screen with --tiles). At --scale=4 a whole-page shot drops the animated layers (reveals, the hero's
// strike-through), so pass --tiles: it shoots one screen at a time and stitches them in the page.
// A local file works too: file:///C:/path/to/page.html
//
// Prints the CSS width and height; pass the width to <Chrome page={{ src, width }} />. Pinned
// (position: sticky) scroll sections come out blank in a whole-page shot: set --max to stop above
// them.
import { spawn } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';

const args = process.argv.slice(2);
const pos = args.filter((a) => !a.startsWith('--'));
const opt = Object.fromEntries(args.filter((a) => a.startsWith('--')).map((a) => a.slice(2).split('=')));
const [url, out] = pos;
if (!url || !out) {
  console.error('usage: node scripts/capture.mjs <url> <out.jpg|png> [--width=1440 --height=900 --scale=2 --max=9000 --wait=2500 --step=220 --settle=900 --tiles]');
  process.exit(1);
}
const W = Number(opt.width ?? 1440);
const H = Number(opt.height ?? 900);
const SCALE = Number(opt.scale ?? 2);
const MAX = Number(opt.max ?? 9000);
const WAIT = Number(opt.wait ?? 2500);
const STEP = Number(opt.step ?? 220);
const SETTLE = Number(opt.settle ?? 900);
const TILES = 'tiles' in opt;
const CHROME = opt.chrome ?? [
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
  process.env.LOCALAPPDATA ? join(process.env.LOCALAPPDATA, 'Google/Chrome/Application/chrome.exe') : '',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/usr/bin/google-chrome',
  '/usr/bin/google-chrome-stable',
  '/usr/bin/chromium',
].find((p) => p && existsSync(p));
if (!CHROME) throw new Error('Chrome not found: pass --chrome=<path>');

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const profile = mkdtempSync(join(tmpdir(), 'desk-capture-'));
const chrome = spawn(CHROME, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--hide-scrollbars', '--no-first-run', '--no-default-browser-check', 'about:blank'], { stdio: 'ignore' });

try {
  let port;
  for (let i = 0; i < 100 && !port; i++) {
    await sleep(100);
    const f = join(profile, 'DevToolsActivePort');
    if (existsSync(f)) port = readFileSync(f, 'utf8').split('\n')[0].trim();
  }
  if (!port) throw new Error('Chrome did not open a DevTools port');
  const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
  const page = targets.find((t) => t.type === 'page');
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
  let id = 0;
  const pending = new Map();
  const events = [];
  ws.onmessage = (m) => {
    const msg = JSON.parse(m.data);
    if (msg.id && pending.has(msg.id)) {
      const { r, j } = pending.get(msg.id);
      pending.delete(msg.id);
      msg.error ? j(new Error(msg.error.message)) : r(msg.result);
    } else if (msg.method) events.push(msg.method);
  };
  const send = (method, params = {}) => new Promise((r, j) => { const i = ++id; pending.set(i, { r, j }); ws.send(JSON.stringify({ id: i, method, params })); });
  const evaluate = async (expression) => (await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true })).result.value;

  await send('Page.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: SCALE, mobile: false });
  await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'no-preference' }] });
  await send('Page.navigate', { url });
  for (let i = 0; i < 300 && !events.includes('Page.loadEventFired'); i++) await sleep(100);
  await sleep(WAIT);
  // Scroll through once so whileInView / IntersectionObserver reveals have played, then back to the top.
  await evaluate(`(async () => {
    const step = ${H} * 0.8, end = Math.min(document.documentElement.scrollHeight, ${MAX});
    for (let y = 0; y < end; y += step) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, ${STEP})); }
    window.scrollTo(0, 0); await new Promise(r => setTimeout(r, ${SETTLE}));
  })()`);
  const { cssContentSize } = await send('Page.getLayoutMetrics');
  const height = Math.min(Math.ceil(cssContentSize.height), MAX);
  const format = out.toLowerCase().endsWith('.png') ? 'png' : 'jpeg';
  let data;
  if (!TILES) {
    data = (await send('Page.captureScreenshot', { format, quality: format === 'jpeg' ? 90 : undefined, captureBeyondViewport: true, clip: { x: 0, y: 0, width: W, height, scale: 1 } })).data;
  } else {
    // One screen at a time, stitched in the page itself. Fixed elements (a pinned nav) show in the
    // first screen only (display, not visibility: a transition-all would delay visibility). Fixed
    // ::before/::after layers on html and body (ambient glows, grain) are left out of every screen,
    // or they'd repeat at each join.
    await evaluate(`(() => {
      const rules = [];
      for (const [el, sel] of [[document.documentElement, 'html'], [document.body, 'body']])
        for (const ps of ['::before', '::after']) if (getComputedStyle(el, ps).position === 'fixed') rules.push(sel + ps);
      if (rules.length) { const st = document.createElement('style'); st.textContent = rules.join(',') + '{display:none!important}'; document.head.appendChild(st); }
    })()`);
    const tiles = [];
    for (let y = 0; ; y += H) {
      await evaluate(`window.scrollTo(0, ${Math.min(y, height - H)})`);
      await sleep(SETTLE);
      if (y > 0) await evaluate(`document.querySelectorAll('body *').forEach((el) => { if (getComputedStyle(el).position === 'fixed') el.style.setProperty('display', 'none', 'important'); })`);
      const top = await evaluate('window.scrollY');
      tiles.push({ top, data: (await send('Page.captureScreenshot', { format: 'png' })).data });
      if (top + H >= height) break;
    }
    data = await evaluate(`(async () => {
      const c = new OffscreenCanvas(${W * SCALE}, ${height * SCALE}), g = c.getContext('2d');
      for (const t of ${JSON.stringify(tiles)}) g.drawImage(await createImageBitmap(await (await fetch('data:image/png;base64,' + t.data)).blob()), 0, Math.round(t.top * ${SCALE}));
      const blob = await c.convertToBlob({ type: 'image/${format}', quality: 0.92 });
      return await new Promise((r) => { const fr = new FileReader(); fr.onload = () => r(String(fr.result).split(',')[1]); fr.readAsDataURL(blob); });
    })()`);
  }
  mkdirSync(dirname(out), { recursive: true });
  writeFileSync(out, Buffer.from(data, 'base64'));
  console.log(JSON.stringify({ out, width: W, height, scale: SCALE, viewportHeight: H }));
  ws.close();
} finally {
  chrome.kill();
  await sleep(400);
  try { rmSync(profile, { recursive: true, force: true }); } catch {}
}
