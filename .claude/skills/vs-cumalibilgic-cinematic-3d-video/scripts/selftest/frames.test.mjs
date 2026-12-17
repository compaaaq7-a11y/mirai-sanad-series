// Self-test: --from-frames, a video from PNG frames of another program (ffmpeg only, no Chrome). Run all files with: node scripts/selftest.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { BT709, colorTags, firstFrameRGBA, hasEncoder, meanVolume, ok, probe, qaJson, run, tmp } from './helpers.mjs';
import { findFrames } from '../lib/frames.mjs';

/** n numbered PNGs of a moving picture, as Blender writes them (from 1). */
const makeFrames = (name, n, { pattern = 'frame_%04d.png', start = 1, size = '320x180', pix = 'rgb24', source = `testsrc2=s=${size}:r=30` } = {}) => {
  const dir = path.join(tmp, name);
  fs.mkdirSync(dir, { recursive: true });
  const r = spawnSync('ffmpeg', ['-v', 'error', '-y', '-f', 'lavfi', '-i', source, '-frames:v', String(n), '-pix_fmt', pix, '-start_number', String(start), pattern], { cwd: dir, encoding: 'utf8' });
  assert.equal(r.status, 0, r.stderr);
  return dir;
};
const tone = (file, seconds) => { assert.equal(spawnSync('ffmpeg', ['-v', 'error', '-y', '-f', 'lavfi', '-i', `sine=f=440:d=${seconds}`, file]).status, 0); return file; };

test('--from-frames: numbered PNGs become a BT.709 video with sound, poster, GIF and a QA report', () => {
  const dir = makeFrames('bl ender #1 100%', 60);
  const f = path.join(tmp, 'from.mp4');
  const out = ok(['--from-frames', dir, '--out', f, '--fps', '30', '--audio', tone(path.join(tmp, 'long.wav'), 5), '--audio-fade', '1', '--poster', '1', '--gif', '--qa']);
  const { video, audio } = probe(f);
  assert.deepEqual([video.width, video.height, video.nb_read_frames, video.r_frame_rate, audio.codec_name], [320, 180, '60', '30/1', 'aac']);
  assert.deepEqual(colorTags(f), { pix_fmt: 'yuv420p', ...BT709 });
  assert.ok(meanVolume(f, 0.2, 0.2) - meanVolume(f, 1.9, 0.1) > 15, 'the music fades out');
  // The poster is the frame itself: 1 s at 30 fps is the 31st frame.
  assert.deepEqual(fs.readFileSync(path.join(tmp, 'from.poster.png')), fs.readFileSync(path.join(dir, 'frame_0031.png')));
  assert.ok(fs.statSync(path.join(tmp, 'from.gif')).size > 1000);
  const report = qaJson(f + '.qa.json');
  assert.deepEqual(report.checks, ['blank', 'blown-out', 'static', 'flicker']);
  assert.deepEqual(report.warnings, []);
  assert.match(out, /QA {2}SKIP {2}text, contrast/);
  assert.ok(!fs.existsSync(f + '.work'), 'no work folder is left');
});

test('--from-frames: --start/--end pick frames, and sound cues stay at their scene time', () => {
  // Frame k is a grey of 4k, so the first frame of the video shows where it starts.
  const dir = makeFrames('ranged', 60, { start: 0, source: "color=c=black:s=320x180:r=30,geq=lum='16+3*N':cb=128:cr=128" });
  tone(path.join(tmp, 'beep.wav'), 0.2);
  const cues = path.join(tmp, 'cues.json');
  fs.writeFileSync(cues, JSON.stringify([{ file: 'beep.wav', at: 1.5 }]));
  const all = path.join(tmp, 'all.mp4'), part = path.join(tmp, 'part.mp4');
  ok(['--from-frames', dir, '--out', all]);
  ok(['--from-frames', dir, '--out', part, '--start', '1', '--end', '2', '--sfx', cues]);
  assert.equal(probe(part).video.nb_read_frames, '30');
  const still = path.join(tmp, 'at1s.png');
  spawnSync('ffmpeg', ['-v', 'error', '-y', '-ss', '1', '-i', all, '-frames:v', '1', still]);
  const a = firstFrameRGBA(part, 320, 180)(100, 100)[0], b = firstFrameRGBA(still, 320, 180)(100, 100)[0];
  assert.ok(Math.abs(a - b) <= 3 && a > 60, `starts at frame 30 (${a} vs ${b})`);
  assert.ok(meanVolume(part, 0.52, 0.15) > -35 && meanVolume(part, 0.1, 0.3) < -60, 'the cue at 1.5 s plays 0.5 s into the part');
  assert.match(run(['--from-frames', dir, '--out', part, '--end', '3']).out, /the 60 frames last 2 s at 30 fps/);
});

test('--from-frames --alpha keeps the transparency of the frames', { skip: !hasEncoder('libvpx-vp9') }, () => {
  const dir = makeFrames('rgba', 3, { pix: 'rgba', source: 'color=c=red@0.0:s=320x180:r=30,format=rgba,drawbox=x=100:y=50:w=100:h=80:color=lime@1:t=fill:replace=1' });
  const f = path.join(tmp, 'alpha.webm');
  ok(['--from-frames', dir, '--out', f, '--alpha']);
  const px = firstFrameRGBA(f, 320, 180, 'libvpx-vp9');
  assert.ok(px(10, 10)[3] < 10 && px(150, 90)[3] > 245, `${px(10, 10)} ${px(150, 90)}`);
  assert.match(run(['--from-frames', makeFrames('opaque', 2), '--out', f, '--alpha']).out, /the frames have no transparency/);
});

test('--from-frames finds the frames, and names what is wrong with them', () => {
  const plain = findFrames(makeFrames('plain', 12, { pattern: 'f%d.png' }));
  assert.deepEqual([plain.files[0], plain.files[11], plain.first, plain.pattern], ['f1.png', 'f12.png', 1, 'f%01d.png']);
  const dir = makeFrames('faulty', 5);
  const two = findFrames(dir);
  assert.deepEqual([two.files.length, two.pattern, two.width, two.height, two.alpha], [5, 'frame_%04d.png', 320, 180, false]);
  makeFrames('faulty', 2, { pattern: 'other-%03d.png' });
  assert.throws(() => findFrames(dir), /more than one set of frames/);
  assert.equal(findFrames(path.join(dir, 'other-%03d.png')).files.length, 2);
  const frames = path.join(dir, 'frame_%04d.png'), third = path.join(dir, 'frame_0003.png'), whole = fs.readFileSync(third);
  fs.writeFileSync(third, whole.subarray(0, whole.length / 2)); // Blender was stopped while writing it
  assert.throws(() => findFrames(frames), /not complete PNG files: frame_0003\.png/);
  fs.rmSync(third);
  assert.throws(() => findFrames(frames), /frames are missing between 1 and 5: frame_0003\.png\./);
  fs.copyFileSync(path.join(makeFrames('small', 1, { size: '160x90' }), 'frame_0001.png'), third);
  assert.throws(() => findFrames(frames), /differ in size: frame_0001\.png is 320x180, but not frame_0003\.png/);
  assert.throws(() => findFrames(path.join(tmp, 'nowhere')), /folder not found/);
  fs.mkdirSync(path.join(tmp, 'none'));
  assert.throws(() => findFrames(path.join(tmp, 'none')), /no numbered PNG files/);
});

test('--from-frames refuses options for scenes, and sizes video cannot have', () => {
  const dir = makeFrames('odd', 2, { source: 'color=c=red:s=321x181:r=30,format=rgb24' }), out = path.join(tmp, 'never.mp4');
  for (const [args, msg] of [[['--workers', '2', '--size', '720p'], /--size, --workers cannot be used with --from-frames/], [['--check'], /--check cannot/],
    [['extra.html'], /takes no scene/], [[], /even width and height; render them at 322x182/]]) {
    const r = run([...args, '--from-frames', dir, '--out', out]);
    assert.equal(r.code, 1, r.out);
    assert.match(r.out, msg);
  }
  assert.ok(!fs.existsSync(out));
});
