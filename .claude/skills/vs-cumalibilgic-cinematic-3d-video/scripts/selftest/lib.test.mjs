// Self-test: the renderer's modules in scripts/lib, called directly (no Chrome, under a second). Run all files with: node scripts/selftest.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { root, run, tmp } from './helpers.mjs';
import { closestFlag, parseArgs, parseNumberOpt, parseSizeOpt, stillName } from '../lib/cli.mjs';
import { initProject, nextSteps } from '../lib/init.mjs';
import { readSoundCues } from '../lib/audio.mjs';
import { qaPicture, runsOf } from '../lib/qa-picture.mjs';
import { contrastMoments, qaText, textContrast, textNames } from '../lib/qa-text.mjs';
import { parseQaAllow } from '../lib/qa-report.mjs';

test('cli: options, switches before the scene, and typos', () => {
  assert.deepEqual(parseArgs(['--check', 'a.html', '--fps=24', '--out', 'v.mp4', '--loudnorm']), { _: ['a.html'], check: true, fps: '24', out: 'v.mp4', loudnorm: true });
  assert.equal(closestFlag('heigth'), 'height');
  assert.equal(closestFlag('something-else'), null);
  assert.throws(() => parseArgs(['--heigth', '2']), /Unknown option --heigth \(did you mean --height\?\)/);
});

test('cli: numbers, sizes and still names', () => {
  assert.equal(parseNumberOpt(undefined, 30, '--fps'), 30);
  assert.equal(parseNumberOpt('12.5', 30, '--fps'), 12.5);
  assert.throws(() => parseNumberOpt(true, 30, '--fps'), /--fps requires a numeric value/);
  assert.throws(() => parseNumberOpt('0', 30, '--fps', { min: 0, exclusiveMin: true }), /greater than 0/);
  assert.throws(() => parseNumberOpt('2.5', 1, '--workers', { integer: true }), /must be an integer/);
  assert.deepEqual(parseSizeOpt('vertical'), [1080, 1920]);
  assert.deepEqual(parseSizeOpt('640x360'), [640, 360]);
  assert.throws(() => parseSizeOpt('huge'), /--size must be one of/);
  assert.deepEqual([0.5, 12, 0.125].map(stillName), ['000.50', '012.00', '000.125']);
});

test('init: copies the starter into a new or empty folder and never overwrites', () => {
  const files = (d) => fs.readdirSync(d, { recursive: true }).map(String).sort();
  const starter = path.join(root, 'templates', 'starter');
  const dir = path.join(tmp, 'new', 'my video');
  const r = run(['--init', dir]);
  assert.equal(r.code, 0, r.out);
  assert.deepEqual(files(dir), files(starter));
  assert.ok(r.out.includes(`"${path.join(dir, 'index.html')}"`) || r.out.includes('my video'), r.out);
  fs.writeFileSync(path.join(dir, 'index.html'), 'mine');
  assert.throws(() => initProject(dir), /is not empty, so nothing was copied/);
  assert.equal(fs.readFileSync(path.join(dir, 'index.html'), 'utf8'), 'mine');
  fs.mkdirSync(path.join(tmp, 'empty'));
  assert.ok(fs.existsSync(initProject(path.join(tmp, 'empty'))));
  fs.writeFileSync(path.join(tmp, 'a-file'), '');
  assert.throws(() => initProject(path.join(tmp, 'a-file')), /is a file/);
  assert.throws(() => initProject(true), /--init needs a folder name/);
  assert.throws(() => initProject(path.join(starter, 'sub')), /outside templates\/starter/);
  assert.match(run(['--init', 'my', 'video']).out, /takes no scene \(got "video"\)/);
  // The printed commands quote paths with spaces.
  assert.match(nextSteps(path.join(process.cwd(), 'my video', 'index.html'), path.join(process.cwd(), 'render.mjs')), /node render\.mjs "my video[\\/]index\.html" --serve/);
});

test('audio: sound cues are read relative to their file, and a bad one is named', () => {
  const dir = path.join(tmp, 'cues'), json = path.join(dir, 'cues.json');
  fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(path.join(dir, 'hit.wav'), '');
  const read = (cues) => { fs.writeFileSync(json, JSON.stringify(cues)); return readSoundCues(json); };
  assert.deepEqual(read([{ file: 'hit.wav', at: 2 }, { file: 'hit.wav', at: 0, db: -3 }]),
    [{ file: path.join(dir, 'hit.wav'), at: 2, db: 0 }, { file: path.join(dir, 'hit.wav'), at: 0, db: -3 }]);
  assert.throws(() => read([{ file: 'hit.wav', at: 1 }, { file: 'hit.wav', at: -1 }]), /cue 2 \(hit\.wav\) needs "at"/);
  assert.throws(() => read([]), /non-empty array/);
});

test('qa: --qa-allow ranges, and runs of frames', () => {
  assert.deepEqual(runsOf(6, (i) => [1, 2, 5].includes(i)), [[1, 2], [5, 5]]);
  assert.deepEqual(parseQaAllow(undefined), []);
  const [a, b] = parseQaAllow('static@6-8,flicker');
  assert.deepEqual([a.check, a.start, a.end, b.check], ['static', 6, 8, 'flicker']);
  assert.throws(() => parseQaAllow('nonsense'), /--qa-allow/);
});

const W = 1920, H = 1080;
const rect = (text, id, o = {}) => ({ text, id, x0: 400, y0: 400, x1: 600, y1: 460, color: [255, 255, 255, 1], opacity: 1, size: 48, weight: 700, halo: null, ...o });
const samples = (rectsAt, n = 60, fps = 30) => Array.from({ length: n }, (_, i) => ({ t: i / fps, rects: rectsAt(i / fps), cover: true }));

test('qa text: edges, short stretches, and numbers for texts with the same wording', () => {
  const run = (s, size = { width: W, height: H }) => qaText(s, { ...size, stills: false, fps: 30 });
  assert.deepEqual(run(samples(() => [rect('OK', 'html 1')])), []);
  assert.match(run(samples(() => [rect('OUT', 'html 1', { x1: W + 5 })]))[0].message, /^text "OUT" is cut off at the right edge at 0\.00-1\.97 s/);
  assert.match(run(samples(() => [rect('LOW', 'html 1', { y1: H - 10 })]))[0].message, /inside the bottom 5% safe margin/);
  // Two badges outside for 0.2 s each: neither reaches 0.25 s, and their times are not added up.
  assert.deepEqual(run(samples((t) => (t < 0.19 ? ['html 1', 'html 2'].map((id) => rect('200 OK', id, { x1: W + 5 })) : []))), []);
  const two = samples(() => [rect('200 OK', 'html 2'), rect('200 OK', 'html 10', { x1: W + 5 }), rect('ONE', 'html 1')]);
  assert.deepEqual(run(two).map((w) => w.message.split(' is ')[0]), ['text "200 OK" #2']);
  assert.deepEqual([...textNames(two).values()].map((n) => n.name).sort(), ['200 OK #1', '200 OK #2', 'ONE']);
});

test('qa contrast: when each text is looked at, and the ratio', () => {
  const size = { width: W, height: H };
  // Both badges share the moments; a fading title is only looked at while fully shown.
  const both = contrastMoments(samples(() => [rect('200 OK', 'html 1'), rect('200 OK', 'html 2')]), size);
  assert.deepEqual(both.map((m) => m.items.map((r) => r.id)), Array(4).fill(['html 1', 'html 2']));
  assert.ok(contrastMoments(samples((t) => [rect('FADE', 'html 1', { opacity: Math.min(1, t) })]), size).every((m) => m.t >= 0.95 - 1e-9));
  const ratio = (color, bg, o) => textContrast([bg], rect('A', 'html 1', { color, ...o }));
  assert.ok(Math.abs(ratio([255, 255, 255, 1], [0, 0, 0]) - 21) < 0.01);
  assert.equal(ratio([80, 80, 80, 1], [80, 80, 80]), 1);
  assert.ok(ratio([80, 80, 80, 1], [80, 80, 80], { halo: [0, 0, 0, 0.9] }) > 2, 'a dark outline helps');
});

test('qa picture: a frozen stretch, a black gap and a clean video', () => {
  // Statistics as qaVideoFrames() makes them: d1 is the mean change from the frame before.
  const frame = ({ d1 = 3, mean = 100, ...o }) => ({ min: 10, max: 200, mean, white: 0, cells: Array(4).fill(mean), d1, dc1: Array(5).fill(d1), dc2: Array(5).fill(d1), ...o });
  const check = (frames) => qaPicture(frames, frames.map((_, i) => i / 30), { stills: false, duration: frames.length / 30, fps: 30, alpha: false }).warnings.map((w) => w.check);
  const frames = (o = () => ({})) => Array.from({ length: 120 }, (_, i) => frame(o(i)));
  assert.deepEqual(check(frames()), []);
  assert.deepEqual(check(frames((i) => (i > 30 && i < 90 ? { d1: 0 } : {}))), ['static']);
  assert.ok(check(frames((i) => (i > 40 && i < 70 ? { min: 0, max: 2, mean: 1 } : {}))).includes('blank'));
});
