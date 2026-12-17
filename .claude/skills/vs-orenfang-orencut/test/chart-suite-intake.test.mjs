import assert from 'node:assert/strict';
import {readFileSync,existsSync} from 'node:fs';
import {resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
import {test} from 'node:test';
const root=process.argv[2]??fileURLToPath(new URL('../',import.meta.url)), file=(p)=>readFileSync(resolve(root,p),'utf8');
test('the three chart actions are registered as one local editable component',()=>{
 const native=JSON.parse(file('src/catalog.json')); const web=JSON.parse(file('catalog.json')).components;
 const gallery=JSON.parse(file('index.html').match(/<script[^>]+id="catalog-data"[^>]*>([\s\S]*?)<\/script>/)[1]);
 for(const rows of [native,web,gallery]){ const matching=rows.filter(x=>x.id==='36'); assert.equal(matching.length,1,'local ID #36 must exist exactly once in each catalog'); assert.equal(matching[0].localOnly,true); }
 const w=web.find(x=>x.id==='36'); assert.equal(w.frames,390); assert.equal(w.audio,false); assert.equal(w.downloadUrl,'downloads/orencut-36.zip'); assert.equal(w.sourceFormat,'remotion-project');
 assert.match(file('src/library.tsx'),/if \(id === '36'\)/); assert.ok(existsSync(resolve(root,'src/scenes/36/index.tsx')));
});
