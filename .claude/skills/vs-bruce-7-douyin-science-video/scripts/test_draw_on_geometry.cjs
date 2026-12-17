// Run with the existing teaching Node. No dependencies are installed.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const ts = require(require.resolve('typescript', {paths: [process.env.REMOTION_PROJECT || process.cwd()]}));
const filename = path.join(__dirname, '../assets/draw-on/draw-on-geometry.ts');
const compiled = ts.transpileModule(fs.readFileSync(filename, 'utf8'), {
  compilerOptions: {module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2020},
});
const sandbox = {exports: {}};
vm.runInNewContext(compiled.outputText, sandbox);
const {toolMatrix, transformPoint, activePanel, displayedTip, DRAW_ON_LAYERS} = sandbox.exports;
const tool = {sourceSize:[600,800], displayWidth:270, tipAnchor:[91,113], rotationDeg:0};
const matrix = toolMatrix(tool, [453,789]);
const anchor = transformPoint(matrix, tool.tipAnchor);
assert.ok(Math.abs(anchor[0]-453) < 1e-9 && Math.abs(anchor[1]-789) < 1e-9);
const imagePoint = [240,180];
const first = transformPoint(matrix, imagePoint);
const second = transformPoint(toolMatrix(tool, [480,810]), imagePoint);
assert.ok(Math.abs(second[0]-first[0]-27) < 1e-9);
assert.ok(Math.abs(second[1]-first[1]-21) < 1e-9);
assert.throws(()=>toolMatrix({...tool,rotationDeg:1},[453,789]),/must remain 0/);
const panels = [
  {id:'first', startFrame:0, endFrame:90, presentation:'draw-on'},
  {id:'draw', startFrame:90, endFrame:181, presentation:'draw-on'},
  {id:'cta', startFrame:181, endFrame:211, presentation:'static', staticKind:'fixed-cta'},
];
for (let frame=0; frame<211; frame++) {
  const p = activePanel(panels, frame);
  assert.ok(p);
  assert.ok(frame-p.startFrame >= 0 && frame-p.startFrame < p.endFrame-p.startFrame);
}
assert.equal(activePanel(panels, 89).id, 'first');
assert.equal(activePanel(panels, 90).id, 'draw');
assert.equal(activePanel(panels, 181).id, 'cta');
assert.equal(activePanel(panels, 210).id, 'cta');
assert.equal(activePanel(panels, 211), undefined);
assert.equal(activePanel(panels, 0).presentation, 'draw-on');
assert.ok(DRAW_ON_LAYERS.page < DRAW_ON_LAYERS.hand && DRAW_ON_LAYERS.hand < DRAW_ON_LAYERS.text);
const vector = (actual, expected) => actual.forEach((v,i) => assert.ok(Math.abs(v-expected[i]) < 1e-9));
const event = {id:'ink', kind:'reveal', revealMode:'ink', startFrame:0, endFrame:5};
const panel = {...panels[0], drawPlan:{events:[event]}};
const hidden = {x:0,y:0,visible:false,penDown:false,phase:'hold',eventId:null};
const inkTip = {x:12,y:34,visible:true,penDown:true,phase:'reveal',eventId:'ink'};
const track = {frames:[hidden,inkTip,inkTip,hidden,hidden,hidden]};
assert.equal(displayedTip(panel,track,0),hidden);
assert.equal(track.frames[0],hidden); // never mutate derived trajectory
assert.equal(displayedTip(panel,track,1),inkTip);
assert.equal(displayedTip(panel,track,3),hidden); // no hand in later holds
const rawTrack = {frames:[
  {x:10,y:20,visible:true,penDown:false,phase:'point',eventId:'p'},
  {x:77,y:41,visible:true,penDown:false,phase:'point',eventId:'p'},
]};
for (let f=0; f<rawTrack.frames.length; f++) {
  assert.equal(displayedTip(panel,rawTrack,f),rawTrack.frames[f]); // no hand-only smoothing or delay
}
console.log('MECHANICALLY VALID: fixed canvas, stable hand size and anchor, raw tip positions, cuts and layers');
