// Soundtrack: loudness envelope, sound cues and the premix.
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { die } from './util.mjs';

// Loudness envelope of the soundtrack so a scene can react to the music: rms plus three bands
// (low < 200 Hz, mid, high > 2 kHz), 60 samples per second, each scaled to 0..1.
export function analyseAudio(file, seconds, offset = 0) {
  const sr = 8000, rate = 60, win = Math.round(sr / rate);
  const r = spawnSync('ffmpeg', ['-v', 'error', ...(offset ? ['-ss', String(offset)] : []), '-i', file, '-t', String(seconds), '-ac', '1', '-ar', String(sr), '-f', 's16le', '-'], { maxBuffer: 1 << 30 });
  if (r.error || r.status !== 0) die(`could not decode the audio file: ${file}${r.stderr?.length ? '\n' + r.stderr : ''}`);
  const buf = r.stdout, frames = Math.floor(buf.length / 2 / win);
  const aLow = 1 - Math.exp(-2 * Math.PI * 200 / sr), aMid = 1 - Math.exp(-2 * Math.PI * 2000 / sr);
  const out = { rate, rms: [], low: [], mid: [], high: [] };
  let y1 = 0, y2 = 0;
  for (let f = 0; f < frames; f++) {
    let s = 0, l = 0, m = 0, h = 0;
    for (let i = 0; i < win; i++) {
      const x = buf.readInt16LE((f * win + i) * 2) / 32768;
      y1 += aLow * (x - y1); y2 += aMid * (x - y2);
      const mi = y2 - y1, hi = x - y2;
      s += x * x; l += y1 * y1; m += mi * mi; h += hi * hi;
    }
    out.rms.push(Math.sqrt(s / win)); out.low.push(Math.sqrt(l / win)); out.mid.push(Math.sqrt(m / win)); out.high.push(Math.sqrt(h / win));
  }
  for (const k of ['rms', 'low', 'mid', 'high']) {
    const sorted = [...out[k]].sort((a, b) => a - b);
    const ref = sorted[Math.floor(sorted.length * 0.99)] || 1e-9; // 99th percentile: one click does not flatten the rest
    out[k] = out[k].map((v) => Math.round(Math.min(1, v / ref) * 1000) / 1000);
  }
  return out;
}

/** Length of a media file in seconds (ffprobe), or Infinity when it cannot be told (no ffprobe, no duration). */
function mediaSeconds(file) {
  const r = spawnSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', file], { encoding: 'utf8' });
  const d = Number.parseFloat(r.stdout);
  return Number.isFinite(d) && d > 0 ? d : Infinity;
}

/**
 * Reads --sfx: a JSON array of { file, at, db } (file relative to the JSON file, at in scene seconds, db the gain,
 * default 0). Returns the cues with absolute paths, or stops with a message that names the bad entry.
 */
export function readSoundCues(jsonPath) {
  if (!fs.existsSync(jsonPath)) die(`--sfx file not found: ${jsonPath}`);
  let list;
  try { list = JSON.parse(fs.readFileSync(jsonPath, 'utf8')); } catch (e) { die(`--sfx ${jsonPath} is not valid JSON: ${e.message}`); }
  if (!Array.isArray(list) || !list.length) die(`--sfx ${jsonPath} must hold a non-empty array of cues: [{ "file": "hit.wav", "at": 2.5 }]`);
  const dir = path.dirname(path.resolve(jsonPath));
  return list.map((c, i) => {
    const where = `--sfx cue ${i + 1}`;
    if (!c || typeof c !== 'object' || typeof c.file !== 'string' || !c.file) die(`${where} needs "file" (a sound file, relative to ${path.basename(jsonPath)})`);
    if (typeof c.at !== 'number' || !Number.isFinite(c.at) || c.at < 0) die(`${where} (${c.file}) needs "at": the scene time in seconds, 0 or more`);
    if (c.db !== undefined && (typeof c.db !== 'number' || !Number.isFinite(c.db))) die(`${where} (${c.file}): "db" must be a number (gain in dB)`);
    const file = path.resolve(dir, c.file);
    if (!fs.existsSync(file)) die(`${where}: sound file not found: ${file}`);
    return { file, at: c.at, db: c.db ?? 0 };
  });
}

/**
 * Mixes the music (from musicStart on, or silence) and the sound cues into one stereo WAV that starts at scene time 0
 * and lasts `seconds`. musicFade { start, duration } fades the music alone (scene seconds). A limiter holds the sum near
 * -3 dBFS where several sounds overlap: AAC encoding raises sharp peaks again, by up to about 3 dB on overlapping noisy
 * hits, so a limit near full scale still let the MP4 clip. --loudnorm sets an exact level and true peak.
 */
const PREMIX_LIMIT = 0.7;
function premixSound({ music, musicStart, musicFade, cues, seconds, dir }) {
  const out = path.join(dir, 'sound.wav');
  const inputs = music
    ? [...(musicStart ? ['-ss', String(musicStart)] : []), '-i', music]
    : ['-f', 'lavfi', '-t', String(seconds), '-i', 'anullsrc=r=48000:cl=stereo'];
  for (const c of cues) inputs.push('-i', c.file);
  const norm = 'aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo';
  const fade = music && musicFade ? `,afade=t=out:st=${musicFade.start.toFixed(3)}:d=${musicFade.duration.toFixed(3)}` : '';
  const graph = [`[0:a]${norm}${fade},apad,atrim=0:${seconds}[base]`,
    ...cues.map((c, i) => `[${i + 1}:a]${norm},volume=${c.db}dB,adelay=${Math.round(c.at * 1000)}:all=1[c${i}]`),
    `[base]${cues.map((_, i) => `[c${i}]`).join('')}amix=inputs=${cues.length + 1}:normalize=0:duration=first,alimiter=limit=${PREMIX_LIMIT}:level=disabled[mix]`].join(';');
  const r = spawnSync('ffmpeg', ['-y', '-hide_banner', '-loglevel', 'error', '-nostdin', ...inputs, '-filter_complex', graph, '-map', '[mix]', '-c:a', 'pcm_s16le', out], { encoding: 'utf8' });
  if (r.error || r.status !== 0) die(`could not mix the sound cues: ${r.stderr || r.error?.message}`);
  return out;
}

/**
 * The finished sound track for --sfx: the cues over the music, from scene time 0 to a second past `end` (the end of the
 * video or the last still). The mix lasts the whole video, so the end of the music is no longer the end of the track:
 * --audio-start past the music and --audio-fade at a short track's end are both handled here, on the music alone.
 */
export function mixCues({ musicFile, audioStart, audioFade, sfx, end, stills = false, dir }) {
  let musicFade = null;
  if (musicFile) {
    const musicEnd = mediaSeconds(musicFile) - audioStart; // scene time at which the music runs out
    if (!(musicEnd > 0)) die(`--audio-start ${audioStart}s is at or past the end of the track`);
    const stop = stills ? musicEnd : Math.min(musicEnd, end);
    if (audioFade > 0 && stop > 0) musicFade = { start: Math.max(0, stop - audioFade), duration: Math.min(audioFade, stop) };
  }
  const file = premixSound({ music: musicFile, musicStart: audioStart, musicFade, cues: sfx, seconds: end + 1, dir });
  for (const c of sfx.filter((s) => s.at >= end)) console.error(`Note: sound cue ${path.basename(c.file)} at ${c.at}s starts after the ${stills ? 'last still' : 'video'} ends`);
  console.error(`Sound: ${sfx.length} cue(s) mixed${musicFile ? ` over ${path.basename(musicFile)}` : ''}`);
  return file;
}

/**
 * Puts the sound from second `from` of audioFile under the video. `seconds` is the video's length, `soundSeconds` how
 * long the sound lasts from there; audioFade ends at whichever comes first (0: no fade here).
 */
export function muxSound({ video, final, ext, audioFile, from, seconds, soundSeconds, loudnorm, audioFade, faststart }) {
  // Always stereo: ffmpeg 9.1's built-in AAC encoder never finishes on some mono tracks at this bitrate.
  const ac = [...(ext === '.webm' ? ['-c:a', 'libopus', '-b:a', '160k'] : ['-c:a', 'aac', '-b:a', '192k']), '-ac', '2'];
  const soundEnd = Math.min(seconds, soundSeconds);
  // Loudness first, then the fade: normalised after the fade, the quiet end would be turned up again.
  const filters = [
    ...(loudnorm !== null ? [`loudnorm=I=${loudnorm}:TP=-1.5:LRA=11`, 'aresample=48000'] : []),
    ...(audioFade > 0 && soundEnd > 0 ? [`afade=t=out:st=${Math.max(0, soundEnd - audioFade).toFixed(3)}:d=${Math.min(audioFade, soundEnd).toFixed(3)}`] : []),
  ];
  const af = filters.length ? ['-af', filters.join(',')] : [];
  // -t (the video's length), not -shortest: a track shorter than the video must end early, not cut the video.
  const r = spawnSync('ffmpeg', ['-y', '-hide_banner', '-loglevel', 'error', '-i', video, '-ss', String(from), '-i', audioFile, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', ...af, ...ac, '-t', String(seconds), ...faststart, final]);
  if (r.status !== 0) die('could not add the audio track: ' + r.stderr);
}
