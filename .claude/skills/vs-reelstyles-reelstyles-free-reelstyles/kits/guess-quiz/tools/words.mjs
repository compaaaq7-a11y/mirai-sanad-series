// tools/words.mjs: turn a voice's word timings into words.js for templates/story-v.js (WORDS = [{ word, start, end }]).
//   node tools/words.mjs timings.json > words.js
// Reads: [{word,start,end}] (HyperFrames transcribe --json, WhisperX/faster-whisper word lists), { words: [...] }, { segments: [{ words }] }
// (Whisper verbose_json), and ElevenLabs alignment { characters, character_start_times_seconds, character_end_times_seconds }
// (also under .alignment / .normalized_alignment). Times in seconds; text is kept as spoken (the film upper-cases it).
import { readFileSync } from 'node:fs';
const j = JSON.parse(readFileSync(process.argv[2] || 0, 'utf8'));
const pick = (w) => ({ word: String(w.word ?? w.text ?? w.punctuated_word ?? '').trim(), start: +(w.start ?? w.start_time ?? 0), end: +(w.end ?? w.end_time ?? 0) });
let words = [];
const al = j.alignment || j.normalized_alignment || (j.characters ? j : null);
if (al && al.characters) {   // ElevenLabs: characters → words
  let cur = null;
  al.characters.forEach((c, i) => { const s = al.character_start_times_seconds[i], e = al.character_end_times_seconds[i];
    if (/\s/.test(c)) { if (cur) words.push(cur); cur = null; } else if (!cur) cur = { word: c, start: s, end: e }; else { cur.word += c; cur.end = e; } });
  if (cur) words.push(cur);
} else if (Array.isArray(j)) words = j.map(pick);
else if (j.words) words = j.words.map(pick);
else if (j.segments) words = j.segments.flatMap((s) => (s.words || []).map(pick));
words = words.filter((w) => w.word && w.end >= w.start);
if (!words.length) { console.error('words.mjs: no word timings found in this file'); process.exit(1); }
console.log(`// words.js: word timings of the voice (made by tools/words.mjs). templates/story-v.js reads WORDS.\nconst WORDS = ${JSON.stringify(words.map((w) => ({ word: w.word, start: +w.start.toFixed(2), end: +w.end.toFixed(2) })))};`);
