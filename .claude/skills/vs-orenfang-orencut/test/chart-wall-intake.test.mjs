import test from 'node:test';
import assert from 'node:assert/strict';
import {existsSync, readFileSync} from 'node:fs';
const root = new URL('../', import.meta.url);
const text = path => readFileSync(new URL(path, root), 'utf8');
const json = path => JSON.parse(text(path));

test('local chart wall recipe resolves end to end without a public release URL', () => {
  const list = json('catalog.json').components;
  const items = list.filter(item => item.id === '34');
  assert.equal(items.length, 1, 'local Studio needs one chart wall entry');
  const [item] = items;
  assert.equal(item.localOnly, true);
  assert.equal(item.frames, 102);
  assert.equal(item.fps, 30);
  assert.equal(item.audio, false);
  assert.deepEqual([item.width,item.height],[1920,1080]);
  const source = json('src/catalog.json').find(row => row.id === item.id);
  assert.deepEqual(source.window,[0,item.frames]);
  assert.ok(source.sources.every(s => existsSync(new URL(s.file,root))));
  const gallery = JSON.parse(text('index.html').match(/id="catalog-data">([^<]*)<\/script>/)[1]);
  assert.ok(gallery.some(row => row.id === item.id && row.studioUrl === item.studioUrl));
  assert.deepEqual(item.downloadUrl, 'downloads/orencut-34.zip');
  for(const path of [item.previewPath,item.posterPath,item.downloadUrl]) assert.ok(existsSync(new URL(path,root)),path);
  assert.equal(new Set(list.map(row=>row.id)).size,list.length);
});
