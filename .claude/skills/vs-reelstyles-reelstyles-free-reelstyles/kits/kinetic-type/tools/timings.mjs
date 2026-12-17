// tools/timings.mjs words.json > timings.js: turns a transcript with word times into the TIMINGS array engine/story.js reads.
// Accepts: [{word|text, start, end}] · {words: [...]} · {segments: [{words: [...]}]} (Whisper) · ElevenLabs {alignment:
// {characters, character_start_times_seconds, character_end_times_seconds}} (letters are joined into words at spaces).
import { readFileSync } from 'node:fs';
const j = JSON.parse(readFileSync(process.argv[2], 'utf8'));
let w = Array.isArray(j) ? j : j.words || (j.segments ? j.segments.flatMap((s) => s.words || []) : null);
const al = j.alignment || j.normalized_alignment;
if (!w && al) {
  w = []; let cur = null;
  al.characters.forEach((c, i) => { const s = al.character_start_times_seconds[i], e = al.character_end_times_seconds[i];
    if (/\s/.test(c)) { cur = null; return; } if (!cur) { cur = { word: '', start: s, end: e }; w.push(cur); } cur.word += c; cur.end = e; });
}
if (!w || !w.length) { console.error('timings: no words found (need word-level timestamps)'); process.exit(1); }
const out = w.map((x) => ({ word: String(x.word ?? x.text ?? '').trim(), start: +(+x.start).toFixed(2), end: +(+x.end).toFixed(2) })).filter((x) => x.word);
console.log('// made by tools/timings.mjs from ' + process.argv[2] + '\nconst TIMINGS = ' + JSON.stringify(out) + ';');
