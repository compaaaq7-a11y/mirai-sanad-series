// tools/words.mjs: turn a word-timing file into the WORDS list the story film reads (engine/story.js subtitles + talking mouths).
// Reads: Whisper JSON (segments[].words[] with word/start/end), HyperFrames `transcribe --json` (same or a flat list), ElevenLabs
// alignment (characters + character_start_times_seconds + character_end_times_seconds, or alignment.{...}), or a flat [{word|text,start,end}].
//   usage: node tools/words.mjs transcript.json > words.js      then in index.html load words.js before film.js (the commented line in templates/story.html),
//          and in film.js: story(SHOTLIST, { words: WORDS })
import { readFileSync } from 'node:fs';
const j = JSON.parse(readFileSync(process.argv[2], 'utf8'));
let out = [];
const flat = (a) => a.map((w) => ({ word: String(w.word ?? w.text ?? '').trim(), start: +w.start, end: +w.end })).filter((w) => w.word);
if (Array.isArray(j)) out = flat(j);
else if (j.segments) out = flat(j.segments.flatMap((s) => s.words || []));
else if (j.words) out = flat(j.words);
else { const a = j.alignment || j.normalized_alignment || j; const ch = a.characters || [], s0 = a.character_start_times_seconds || [], s1 = a.character_end_times_seconds || [];
  let cur = null; ch.forEach((c, i) => { if (/\s/.test(c)) { if (cur) out.push(cur); cur = null; return; } if (!cur) cur = { word: '', start: s0[i], end: s1[i] }; cur.word += c; cur.end = s1[i]; }); if (cur) out.push(cur); }
if (!out.length) { console.error('words: no words found in ' + process.argv[2]); process.exit(1); }
console.log('// made by tools/words.mjs from ' + process.argv[2] + '\nconst WORDS = ' + JSON.stringify(out.map((w) => ({ word: w.word, start: +w.start.toFixed(3), end: +w.end.toFixed(3) }))) + ';');
