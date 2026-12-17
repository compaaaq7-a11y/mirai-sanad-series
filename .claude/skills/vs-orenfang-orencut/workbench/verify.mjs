import assert from 'node:assert/strict';
import http from 'node:http';
import { createHash } from 'node:crypto';
import { readFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const apiPath = '/_workbench/open';
const hash = bytes => createHash('sha256').update(bytes).digest('hex');

async function httpStatus(base, path, method = 'GET', headers = {}) {
  return new Promise((resolve, reject) => {
    const req = http.request(base + path, {method, headers}, res => {
      res.resume();
      res.on('end', () => resolve({ status: res.statusCode, headers: res.headers }));
    });
    req.setTimeout(5000, () => req.destroy(new Error('接口检查超时')));
    req.on('error', reject);
    req.end();
  });
}

export async function checkShell(origin, sourceRoot) {
  const response = await fetch(origin);
  assert.equal(response.status, 200);
  const shell = await response.text();
  assert.ok(shell.includes('id="mode-cut"'), 'OrenCut 顶栏应有真实剪辑工作区入口');
  assert.ok(shell.includes('class="studio"'), '必须保留原组件库的 DOM');
  assert.ok(!shell.includes('?key=') && !shell.includes('&key='), 'OrenCut HTML 不得嵌入 OpenFilm 凭证');
  assert.match(response.headers.get('content-security-policy'), /frame-ancestors 'none'/);
  const catalog = await fetch(`${origin}/catalog.json`);
  const bytes = Buffer.from(await catalog.arrayBuffer());
  assert.equal(hash(bytes), hash(await readFile(join(sourceRoot, 'catalog.json'))), '组件目录须为原始文件');
  const {components} = JSON.parse(bytes);
  assert.ok(components.length >= 51);
  const asset = components.find(row => row.id === '51');
  assert.ok(asset);
  const range = await fetch(`${origin}/${asset.previewPath}`, {headers: {Range: 'bytes=0-63'}});
  assert.equal(range.status, 206);
  assert.match(range.headers.get('content-range'), /^bytes 0-63\//);
  assert.deepEqual(Buffer.from(await range.arrayBuffer()), (await readFile(join(sourceRoot, asset.previewPath))).subarray(0, 64));
  if (asset.downloadUrl.startsWith('downloads/')) {
    const zip = await fetch(`${origin}/${asset.downloadUrl}`, {method: 'HEAD'});
    assert.equal(zip.status, 200);
    assert.match(zip.headers.get('content-disposition'), /attachment; filename="orencut-51\.zip"/);
  } else {
    assert.match(asset.downloadUrl, /^https:\/\/github\.com\/OrenFang\/orencut\/releases\/download\/[\w.-]+\/orencut-51\.zip$/);
  }
  for (const [path, method, headers, status] of [
    ['/catalog.json', 'POST', {}, 405],
    [apiPath, 'POST', {}, 405],
    [apiPath, 'OPTIONS', {Origin: 'https://unrelated.invalid'}, 403],
    [apiPath, 'HEAD', {}, 405],
    [apiPath, 'GET', {}, 403],
    [`${apiPath}?project=abcdefghijkl`, 'GET', {}, 403],
    [`${apiPath}?project=bad`, 'GET', {'Sec-Fetch-Dest': 'iframe', 'Sec-Fetch-Site': 'same-origin', 'Sec-Fetch-Mode': 'navigate', Referer: `${origin}/`}, 403],
    [`${apiPath}?project=abcdefghijkl&to=other`, 'GET', {'Sec-Fetch-Dest': 'iframe', 'Sec-Fetch-Site': 'same-origin', 'Sec-Fetch-Mode': 'navigate', Referer: `${origin}/`}, 403],
    [apiPath, 'GET', {'Sec-Fetch-Dest': 'iframe', 'Sec-Fetch-Site': 'same-site', 'Sec-Fetch-Mode': 'navigate', Referer: 'http://127.0.0.1:39999/'}, 403],
    [apiPath, 'GET', {'Sec-Fetch-Dest': 'iframe', 'Sec-Fetch-Site': 'same-origin', 'Sec-Fetch-Mode': 'navigate', Referer: `${origin}/`, Origin: 'https://unrelated.invalid'}, 403],
    ['/catalog.json', 'GET', {Host: 'unrelated.invalid'}, 403],
    ['/package.json', 'GET', {}, 404],
    ['/downloads/local-zip-allowlist.json', 'GET', {}, 404],
    ['/previews/%2Fetc%2Fpasswd', 'GET', {}, 404],
    ['/.studio/home/run.json', 'GET', {}, 404],
  ]) {
    const actual = await httpStatus(origin, path, method, headers);
    assert.equal(actual.status, status, `${method} ${path}`);
    assert.equal(actual.headers.location, undefined, '拒绝请求不能重定向到 OpenFilm');
    assert.equal(actual.headers['access-control-allow-origin'], undefined, '本地工作区不得开启 CORS');
  }
  return components.length;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const origin = process.argv[2] || 'http://127.0.0.1:4184';
  const sourceRoot = join(dirname(fileURLToPath(import.meta.url)), 'orencut-library');
  await checkShell(origin, sourceRoot);
}
