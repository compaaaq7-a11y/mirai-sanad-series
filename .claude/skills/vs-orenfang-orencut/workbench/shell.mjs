import { constants } from 'node:fs';
import { open, readFile, realpath, stat } from 'node:fs/promises';
import { createServer } from 'node:http';
import { basename, extname, join, sep } from 'node:path';

const mime = {'.css':'text/css; charset=utf-8','.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.json':'application/json; charset=utf-8','.mp4':'video/mp4','.jpg':'image/jpeg','.gif':'image/gif','.zip':'application/zip'};
const assets = ['/studio-assets/studio.css','/studio-assets/mediabunny.js','/studio-assets/renderer.js','/studio-assets/studio.js','/studio-assets/27-clean.mp4'];
const allowedPreview = /^previews\/[A-Za-z0-9_-]+\.(?:jpg|gif|mp4)$/;
const allowedZip = /^downloads\/orencut-\d{2}\.zip$/;
const bootRoute = '/_workbench/open';

function insertOnce(html, marker, after) {
  if (html.split(marker).length !== 2) throw new Error('OrenCut 页面结构已变，未修改源文件。');
  return html.replace(marker, after);
}

function overlay(html, studioOrigin) {
  const changes = [
    ['</head>', '  <link rel="stylesheet" href="/_workbench/modes.css">\n  <script defer src="/_workbench/gallery.js"></script>\n  <script defer src="/_workbench/modes.js"></script>\n</head>'],
    ['<a class="brand" href="https://orenfang.github.io/orencut/studio.html"><span aria-hidden="true" class="brand-mark">O</span> OrenCut <span class="brand-section">Studio</span></a>', '<button type="button" class="brand" id="workbench-brand" title="返回当前剪辑"><span aria-hidden="true" class="brand-mark">O</span> OrenCut <span class="brand-section">Studio</span></button>'],
    ['    <nav aria-label="项目链接">\n      <a href="https://orenfang.github.io/orencut/">组件库</a>', `    <nav class="workbench-modes" aria-label="OrenCut 工作区">
      <button type="button" id="mode-library" aria-pressed="true" aria-controls="workbench-library">动效组件</button>
      <button type="button" id="mode-cut" aria-pressed="false" aria-controls="workbench-cut">剪辑</button>
    </nav>
    <nav class="workbench-links" aria-label="项目链接">`],
    ['href="https://orenfang.github.io/orencut/catalog.json"', 'href="/catalog.json"'],
    ['<main class="studio">', '<main class="studio" id="workbench-library">'],
    ['<aside class="library" id="library" aria-label="组件列表">', '<aside class="library" id="library" aria-label="组件列表" hidden>'],
    ['</main>', `</main>
  <main class="cut-space" id="workbench-cut" aria-label="OpenFilm 剪辑工作区" hidden>
    <aside id="cut-gallery" class="cut-gallery" aria-labelledby="dock-title">
      <header class="dock-head">
        <p class="dock-kicker">ORENCUT · LIBRARY</p>
        <div class="dock-heading"><h1 id="dock-title">动效组件库</h1><span id="dock-count" aria-live="polite"></span></div>
        <label class="sr" for="dock-search">搜索左列动效</label>
        <input id="dock-search" type="search" placeholder="搜索组件、分类或期数" autocomplete="off">
      </header>
      <div class="dock-list" id="dock-list"></div>
      <p class="dock-message" id="dock-message" role="status" hidden></p>
    </aside>
    <section class="cut-editor" aria-label="剪辑">
      <p id="cut-loading" role="status">正在启动 OpenFilm Cut…</p>
      <iframe title="OpenFilm Cut 剪辑工作区" id="cut-frame" data-editor-origin="${studioOrigin}" referrerpolicy="same-origin" sandbox="allow-scripts allow-same-origin allow-forms allow-downloads allow-modals" allow="clipboard-read; clipboard-write; fullscreen"></iframe>
    </section>
  </main>
  <dialog class="dock-prompt" id="dock-prompt" aria-labelledby="dock-prompt-title">
    <header><h2 id="dock-prompt-title">给 AI 的用法</h2><button type="button" id="dock-prompt-dismiss" aria-label="关闭">×</button></header>
    <p class="dock-prompt-intro">写下你想要的效果，再复制给 AI。</p>
    <label class="sr" for="dock-prompt-text">给 AI 的提示词</label>
    <textarea id="dock-prompt-text" rows="9" spellcheck="false"></textarea>
    <footer><p id="dock-prompt-status" role="status"></p><button type="button" id="dock-prompt-copy">复制</button></footer>
  </dialog>`],
  ];
  return changes.reduce((result, [marker, replaced]) => insertOnce(result, marker, replaced), html);
}

async function staticFile(root, file, req, res) {
  const filename = await realpath(file);
  if (!filename.startsWith(root + sep)) throw new Error('Outside root');
  const streamOwner = await open(filename, constants.O_RDONLY | constants.O_NOFOLLOW);
  try {
    const stats = await streamOwner.stat();
    if (!stats.isFile()) throw new Error('Not a file');
    const {size} = stats;
    const headers = {'Content-Type': mime[extname(file)], 'Content-Length':size, 'Accept-Ranges':'bytes'};
    if (extname(file) === '.zip') headers['Content-Disposition'] = `attachment; filename="${basename(file)}"`;
    let status = 200;
    let range;
    if (req.headers.range) {
      const parsed = /^bytes=(\d*)-(\d*)$/.exec(req.headers.range);
      if (parsed && (parsed[1] || parsed[2])) {
        const start = parsed[1] ? Number(parsed[1]) : Math.max(0, size - Number(parsed[2]));
        const end = parsed[1] && parsed[2] ? Math.min(size - 1, Number(parsed[2])) : size - 1;
        if (![start, end].every(Number.isSafeInteger) || start >= size || start > end) {
          res.writeHead(416, {'Content-Range': `bytes */${size}`}).end();
          return;
        }
        status = 206;
        range = {start, end};
        headers['Content-Range'] = `bytes ${start}-${end}/${size}`;
        headers['Content-Length'] = end - start + 1;
      }
    }
    res.writeHead(status, headers);
    if (req.method === 'HEAD') return res.end();
    const stream = streamOwner.createReadStream({...range, autoClose:false});
    try {
      await new Promise(resolve => {
        stream.once('error', () => {res.destroy(); resolve();});
        stream.once('end', resolve);
        res.once('close', () => {stream.destroy(); resolve();});
        stream.pipe(res);
      });
    } finally { stream.destroy(); }
  } finally { await streamOwner.close(); }
}

export async function createShell({sourceRoot, localRoot, studioOrigin, nativeOpenForProject}) {
  const html = overlay(await readFile(join(sourceRoot, 'studio.html'), 'utf8'), studioOrigin);
  const routeMap = new Set(['/catalog.json', ...assets]);
  const {components} = JSON.parse(await readFile(join(sourceRoot, 'catalog.json'), 'utf8'));
  const optional = await readFile(join(sourceRoot, 'downloads/local-zip-allowlist.json'), 'utf8');
  const localZips = new Set([...JSON.parse(optional), ...['34','35','36','37'].map(n => `orencut-${n}.zip`)]);
  for (const row of components) {
    for (const file of [row.previewPath, row.posterPath, row.previewUrl]) {
      if (typeof file === 'string' && allowedPreview.test(file)) routeMap.add('/' + file);
    }
    if (typeof row.downloadUrl === 'string' && allowedZip.test(row.downloadUrl) && localZips.has(basename(row.downloadUrl))) {
      const path = await realpath(join(sourceRoot, row.downloadUrl)).catch(() => null);
      if (path?.startsWith(sourceRoot + sep) && (await stat(path).catch(() => null))?.isFile()) routeMap.add('/' + row.downloadUrl);
    }
  }
  const galleryHtml = await readFile(join(sourceRoot, 'index.html'), 'utf8');
  const block = /<script\b[^>]*\bid="catalog-data"[^>]*>([\s\S]*?)<\/script>/.exec(galleryHtml);
  if (!block) throw new Error('没有找到原始画廊数据。');
  const gallery = JSON.parse(block[1]).map(({id,slot,group,title,seconds,portrait,poster,video,version}) => ({id,slot,group,title,seconds,portrait,poster,video,version}));
  const ids = new Set(gallery.map(row => row.id));
  if (ids.size !== gallery.length || components.length !== gallery.length || components.some(row => !ids.has(row.id))
    || gallery.some(row => typeof row.poster !== 'string' || typeof row.video !== 'string' || !routeMap.has('/' + row.poster) || !routeMap.has('/' + row.video))) {
    throw new Error('原始画廊与组件目录不一致，未启动缺失卡片的工作区。');
  }
  const catalogById = new Map(components.map(row => [row.id, row]));
  for (const card of gallery) {
    const row = catalogById.get(card.id);
    card.keywords = row.keywords;
    const studioUrl = `https://orenfang.github.io/orencut/studio.html?id=${encodeURIComponent(card.id)}`;
    const localZip = `downloads/orencut-${card.id}.zip`;
    const expectedZip = /^https:\/\/github\.com\/OrenFang\/orencut\/releases\/download\/[\w.-]+\/(orencut-\d{2}\.zip)$/;
    if (!row.localOnly && row.studioUrl === studioUrl) card.publicStudio = studioUrl;
    if (row.downloadUrl === localZip && routeMap.has('/' + localZip)) card.sourceZip = '/' + localZip;
    else if (!row.localOnly && expectedZip.exec(row.downloadUrl)?.[1] === basename(localZip)) card.sourceZip = row.downloadUrl;
  }
  const lifted = new Map([
    ['/_workbench/modes.css', await readFile(join(localRoot, 'modes.css'))],
    ['/_workbench/modes.js', await readFile(join(localRoot, 'modes.js'))],
    ['/_workbench/gallery.js', await readFile(join(localRoot, 'gallery.js'))],
    ['/_workbench/gallery.json', Buffer.from(JSON.stringify(gallery))],
  ]);
  const server = createServer(async (req, res) => {
    const ownHost = `127.0.0.1:${server.address().port}`;
    const own = `http://${ownHost}`;
    const stop = (status, message, extra = {}) => res.writeHead(status, {'Content-Type':'text/plain; charset=utf-8', ...extra}).end(req.method === 'HEAD' ? undefined : message);
    res.setHeader('X-Content-Type-Options', 'nosniff');
    res.setHeader('Referrer-Policy', 'same-origin');
    res.setHeader('Cache-Control', 'no-store');
    res.setHeader('Content-Security-Policy', `frame-ancestors 'none'; frame-src 'self' ${studioOrigin}; object-src 'none'; base-uri 'none'`);
    if (req.headers.host !== ownHost || (req.headers.origin !== undefined && req.headers.origin !== own)) return stop(403, 'Forbidden');
    if (!['GET','HEAD'].includes(req.method)) return stop(405, 'Method not allowed', {Allow:'GET, HEAD'});
    const pathname = req.url?.split('?')[0];
    if (pathname === bootRoute) {
      if (req.method !== 'GET') return stop(405, 'Method not allowed', {Allow:'GET'});
      const {referer, 'sec-fetch-dest':dest, 'sec-fetch-site':site, 'sec-fetch-mode':mode} = req.headers;
      let ref;
      try { ref = new URL(referer); } catch { /* Not an OrenCut document. */ }
      const requested = req.url === bootRoute ? null : /^\/_workbench\/open\?project=([A-Za-z0-9_-]{12})$/.exec(req.url)?.[1];
      if (requested === undefined || ref?.origin !== own || !['/','/studio.html'].includes(ref.pathname)
        || dest !== 'iframe' || site !== 'same-origin' || mode !== 'navigate') return stop(403, '请在 OrenCut 中点击剪辑。');
      // The provider establishes its own cookie from its own one-step bootstrap URL.
      // It is never sent in a page, script, cross-origin API or top-level location.
      let nativeOpen;
      try { nativeOpen = await nativeOpenForProject(requested); }
      catch { return stop(503, '无法读取剪辑工程，请刷新后重试。'); }
      res.writeHead(303, {Location:nativeOpen, 'Referrer-Policy':'no-referrer'}).end();
      return;
    }
    if (pathname === '/' || pathname === '/studio.html') {
      res.writeHead(200, {'Content-Type':mime['.html']}).end(req.method === 'HEAD' ? undefined : html);
      return;
    }
    if (lifted.has(pathname)) {
      res.writeHead(200, {'Content-Type':mime[extname(pathname)]}).end(req.method === 'HEAD' ? undefined : lifted.get(pathname));
      return;
    }
    if (!routeMap.has(pathname)) return stop(404, 'Not found');
    try { await staticFile(sourceRoot, join(sourceRoot, pathname.slice(1)), req, res); }
    catch { if (res.headersSent) res.destroy(); else stop(404, 'Not found'); }
  });
  return server;
}
