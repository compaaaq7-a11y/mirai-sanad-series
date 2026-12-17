#!/usr/bin/env node
/**
 * Preview of an animation. Only generated if the scene passes the validator.
 *
 *   node scripts/preview.mjs scene.json --out /tmp/scene.html      → player with play and a time slider
 *   node scripts/preview.mjs scene.json --t 1.5 --out /tmp/f.svg   → one still frame as SVG
 *   --format 16:9                                                  → horizontal screen (default 9:16)
 */
import { readFileSync, writeFileSync } from "node:fs";
import { frameSVG } from "./frame.mjs";
import { validateAnimation } from "./validate.mjs";

const args = process.argv.slice(2);
const option = (name) => {
  const i = args.indexOf(`--${name}`);
  return i === -1 ? undefined : args[i + 1];
};
const file = args.find((a, i) => !a.startsWith("--") && !args[i - 1]?.startsWith("--"));
if (!file) {
  console.error("Usage: node scripts/preview.mjs scene.json [--format 9:16|16:9] [--t seconds] [--out file]");
  process.exit(2);
}

const anim = JSON.parse(readFileSync(file, "utf8"));
const { errors, warnings } = validateAnimation(anim);
for (const w of warnings) console.error(`warning: ${w}`);
if (errors.length) {
  for (const e of errors) console.error(`error: ${e}`);
  console.error("The scene did not pass the validator; fix it before previewing.");
  process.exit(1);
}

const format = option("format") === "16:9" ? "16:9" : "9:16";
const t = option("t");
const base = file.replace(/\.json$/i, "");

if (t !== undefined) {
  const out = option("out") ?? `${base}-t${t}.svg`;
  writeFileSync(out, frameSVG(anim, format, Number(t)));
  console.log(out);
} else {
  const out = option("out") ?? `${base}.html`;
  const data = JSON.stringify(anim).replace(/</g, "\\u003c");
  const html = `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Animation preview</title>
<style>
  body { margin: 0; background: #111; color: #eee; font: 14px system-ui, sans-serif; display: grid; place-items: center; min-height: 100vh; gap: 12px; padding: 16px; box-sizing: border-box; }
  #stage { width: min(92vw, ${format === "9:16" ? "48vh" : "150vh"}); aspect-ratio: ${format === "9:16" ? "9 / 16" : "16 / 9"}; }
  #stage svg { width: 100%; height: 100%; display: block; border-radius: 8px; }
  .controls { display: flex; gap: 10px; align-items: center; width: min(92vw, 640px); }
  input[type=range] { flex: 1; }
  button { background: #333; color: #eee; border: 0; border-radius: 6px; padding: 6px 12px; cursor: pointer; }
</style></head><body>
<div id="stage"></div>
<div class="controls"><button id="play">Pause</button><input id="slider" type="range" min="0" max="${anim.duration}" step="0.01" value="0"><span id="time">0.00 s</span></div>
<script>
const anim = ${data};
const frameSVG = ${frameSVG.toString()};
const stage = document.getElementById("stage"), slider = document.getElementById("slider"), time = document.getElementById("time"), play = document.getElementById("play");
let running = true, t = 0, before = performance.now();
const draw = () => { stage.innerHTML = frameSVG(anim, "${format}", t); slider.value = t; time.textContent = t.toFixed(2) + " s"; };
const loop = (now) => { if (running) { t = (t + (now - before) / 1000) % anim.duration; draw(); } before = now; requestAnimationFrame(loop); };
play.onclick = () => { running = !running; play.textContent = running ? "Pause" : "Play"; };
slider.oninput = () => { running = false; play.textContent = "Play"; t = Number(slider.value); draw(); };
draw(); requestAnimationFrame(loop);
</script></body></html>`;
  writeFileSync(out, html);
  console.log(out);
}
