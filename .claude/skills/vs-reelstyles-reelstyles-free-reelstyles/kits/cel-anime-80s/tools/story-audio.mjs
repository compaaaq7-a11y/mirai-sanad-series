// tools/story-audio.mjs: the sound track of a story film, from its shot list, with ffmpeg only (no network, no paid service).
//   node tools/story-audio.mjs [kit dir] [--voice audio/voice.wav] [--no-music]
// Reads film.js (SHOT_LIST), makes the same cues engine/story.js puts in window.__cues (whoosh on a whip cut, impact on a smash,
// tape click on a time cut, shimmer on a flash, steps on walks/runs, stings on scares, thuds on falls, a chime on the payoff,
// plus every shot's own sfx: [{ t, s }]), a city-pop pad that follows the beats (hook/build minor, turn darker, payoff and end
// major), a rain bed under wet night shots, and mixes them (and your voice, ducked music) into audio/mix.wav at -16 LUFS.
import { readFileSync, mkdirSync, existsSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { execFileSync } from 'node:child_process';
const args = process.argv.slice(2), dir = resolve(args.find((a) => !a.startsWith('--') && !args[args.indexOf(a) - 1]?.startsWith('--voice')) || '.');
const voice = args.includes('--voice') ? resolve(dir, args[args.indexOf('--voice') + 1]) : null, music = !args.includes('--no-music');
// run film.js with every engine name stubbed: we only need the data handed to storyFilm()
let LIST = null;
const stub = new Proxy(function () {}, { get: (t, k) => (k === Symbol.toPrimitive ? () => 0 : stub), apply: () => stub });
const env = new Proxy({ storyFilm: (l) => { LIST = l; return 0; }, mountFilm: () => {}, Object, Math, Array, JSON, Number, String }, { has: () => true, get: (t, k) => (k in t ? t[k] : k === Symbol.unscopables ? undefined : stub) });
new Function('env', 'with (env) {' + readFileSync(join(dir, 'film.js'), 'utf8') + '\n}')(env);
if (!LIST) { console.log('story-audio: film.js never called storyFilm(SHOT_LIST)'); process.exit(1); }
let t = 0; const shots = LIST.map((s) => { const o = { ...s, t0: t, dur: s.dur ?? 2 }; t += o.dur; return o; }), DUR = +t.toFixed(2);
const cues = [];
for (const [i, sh] of shots.entries()) {
  const ad = (dt, s, v = 0.6) => cues.push({ t: sh.t0 + dt, s, v });
  if (i > 0) ({ whip: () => ad(-0.1, 'whoosh', 0.7), smash: () => ad(0, 'impact', 0.85), flash: () => ad(0, 'shimmer', 0.6), dip: () => ad(-0.1, 'swish', 0.4), time: () => ad(0, 'tape', 0.7), match: () => ad(0, 'swish', 0.3) }[sh.cut || 'hard'] || (() => {}))();
  for (const c of sh.cast || []) for (const [a, n] of Array.isArray(c.act) ? c.act : [[0, c.act]]) { if (n === 'fall') ad(a + 0.5, 'thud', 0.8); if (n === 'run' || n === 'walk') ad(a, 'steps', 0.3); if (n === 'surprised' || n === 'scared') ad(a, 'sting', 0.45); }
  if (sh.beat === 'payoff' && shots[i - 1]?.beat !== 'payoff') ad(0.15, 'chime', 0.6);
  for (const s of sh.sfx || []) ad(s.t, s.s, s.v ?? 0.6);
}
const ff = (a) => execFileSync('ffmpeg', ['-v', 'error', '-y', ...a], { stdio: 'inherit' });
const A = join(dir, 'audio'), S = join(A, 'sfx'); mkdirSync(S, { recursive: true });
const SFX = {   // each effect synthesised once
  whoosh: 'anoisesrc=d=0.45:c=pink:a=0.8,bandpass=f=900:w=1.2,afade=t=in:d=0.25,afade=t=out:st=0.25:d=0.2',
  swish: 'anoisesrc=d=0.3:c=white:a=0.4,highpass=f=2500,afade=t=in:d=0.12,afade=t=out:st=0.12:d=0.18',
  impact: "aevalsrc='0.9*sin(2*PI*52*t)*exp(-6*t)+0.4*sin(2*PI*90*t)*exp(-10*t)':d=0.9",
  thud: "aevalsrc='0.8*sin(2*PI*70*t)*exp(-12*t)':d=0.4",
  shimmer: "aevalsrc='0.25*(sin(2*PI*1320*t)+sin(2*PI*1760*t)+sin(2*PI*2640*t))*exp(-3*t)':d=1.2",
  chime: "aevalsrc='0.3*(sin(2*PI*523.3*t)+sin(2*PI*659.3*t)*exp(-0.5*t)+sin(2*PI*784*t)*exp(-1*t))*exp(-1.6*t)':d=2.2",
  sting: "aevalsrc='0.3*(sin(2*PI*880*t)+sin(2*PI*1244.5*t))*exp(-4*t)':d=0.6",
  tape: "aevalsrc='0.7*exp(-80*t)*sin(2*PI*2000*t)':d=0.12,apad=pad_dur=0.1",
  steps: "aevalsrc='0.5*sin(2*PI*120*t)*exp(-40*mod(t,0.22))*lt(t,0.9)':d=0.9",
};
for (const [k, f] of Object.entries(SFX)) ff(['-f', 'lavfi', '-i', f + ',aformat=sample_rates=44100:channel_layouts=stereo', join(S, k + '.wav')]);
// music: a soft synth pad + pulse bass, chords by beat (hook/build Am, turn F-G, payoff C, end F-C)
const chord = { hook: [220, 261.6, 329.6], build: [220, 261.6, 329.6], turn: [174.6, 220, 261.6], payoff: [261.6, 329.6, 392], end: [174.6, 261.6, 349.2] };
const segs = []; for (const sh of shots) { const b = sh.beat || 'build', last = segs[segs.length - 1]; if (last && last.b === b) last.t1 = sh.t0 + sh.dur; else segs.push({ b, t0: sh.t0, t1: sh.t0 + sh.dur }); }
const expr = segs.map((g) => { const [a, b, c] = chord[g.b] || chord.build; return `between(t,${g.t0.toFixed(2)},${g.t1.toFixed(2)})*(sin(2*PI*${a}*t)+0.7*sin(2*PI*${b}*t)+0.6*sin(2*PI*${c}*t)+0.5*sin(2*PI*${(a / 2).toFixed(1)}*t)*(0.6+0.4*sin(2*PI*4*t)))`; }).join('+');
if (music) ff(['-f', 'lavfi', '-i', `aevalsrc='0.11*(${expr})':s=44100:d=${DUR}`, '-af', `lowpass=f=1400,chorus=0.6:0.8:40:0.3:0.25:2,aecho=0.8:0.6:300:0.25,afade=t=in:d=0.4,afade=t=out:st=${(DUR - 2).toFixed(2)}:d=2`, '-ac', '2', join(A, 'music.wav')]);
ff(['-f', 'lavfi', '-i', `anoisesrc=d=${DUR}:c=pink:a=0.22`, '-af', 'highpass=f=1200,lowpass=f=7000', '-ac', '2', join(A, 'rain.wav')]);
// mix: music + rain + every cue at its time (+ voice)
const ins = [], fl = [], mixIn = []; let n = 0;
const add = (file, filt) => { ins.push('-i', file); fl.push(`[${n}]${filt}[a${n}]`); mixIn.push(`[a${n}]`); n++; };
if (music) add(join(A, 'music.wav'), voice ? 'volume=0.45' : 'volume=0.8');
add(join(A, 'rain.wav'), 'volume=0.35');
for (const c of cues) add(join(S, c.s + '.wav'), `adelay=${Math.max(0, Math.round(c.t * 1000))}:all=1,volume=${c.v}`);
if (voice && existsSync(voice)) add(voice, 'volume=1.4');
fl.push(`${mixIn.join('')}amix=inputs=${n}:duration=first:normalize=0,atrim=0:${DUR},loudnorm=I=-16:TP=-1.5[out]`);
ff([...ins, '-filter_complex', fl.join(';'), '-map', '[out]', '-ar', '44100', join(A, 'mix.wav')]);
console.log(`story-audio: audio/mix.wav (${DUR} s, ${cues.length} cues). Add to index.html inside #root:\n<audio id="mix" class="clip" data-start="0" data-duration="${DUR}" data-track-index="0" src="audio/mix.wav" data-volume="1"></audio>`);
