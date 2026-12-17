#!/usr/bin/env node
/**
 * Checks an animation (the JSON described in references/format.md): fields, safe drawing and tracks.
 *
 *   node scripts/validate.mjs scene.json [more.json ...]
 *   node scripts/validate.mjs styles/*.md        (checks the ```json blocks that contain "svg" inside the .md)
 *
 * Exits with code 1 if any scene has an error. No dependencies (Node 18+).
 */
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

const ALLOWED = new Set(
  [
    "svg", "g", "defs", "symbol", "use", "path", "rect", "circle", "ellipse", "line", "polyline", "polygon",
    "text", "tspan", "textPath", "linearGradient", "radialGradient", "stop", "pattern", "clipPath", "mask", "marker",
    "filter", "feBlend", "feColorMatrix", "feComponentTransfer", "feComposite", "feConvolveMatrix", "feDiffuseLighting",
    "feDisplacementMap", "feDistantLight", "feDropShadow", "feFlood", "feFuncA", "feFuncB", "feFuncG", "feFuncR",
    "feGaussianBlur", "feMerge", "feMergeNode", "feMorphology", "feOffset", "fePointLight", "feSpecularLighting",
    "feSpotLight", "feTile", "feTurbulence",
  ].map((e) => e.toLowerCase()),
);

const SOUNDS = ["pop", "pop-agudo", "whoosh", "papel", "carimbo", "ding", "tique", "glitch", "brilho", "clique", "confete"];
const EASINGS = ["linear", "ease-in", "ease-out", "ease-in-out"];
const RANGES = { x: [-5000, 5000], y: [-5000, 5000], rotate: [-3600, 3600], scale: [0, 20], scaleX: [-20, 20], scaleY: [-20, 20], opacity: [0, 1] };
const FIELDS = new Set(["version", "duration", "background", "svg", "tracks", "grain", "vignette", "sons"]);

const FORBIDDEN = [
  [/<\s*(script|style|foreignObject|iframe|object|embed|image|img|audio|video|a|animate\w*|set)\b/i, "a forbidden element (script, style, image, foreignObject, a, animate...)"],
  [/\son\w+\s*=/i, "an event attribute (on...)"],
  [/javascript:/i, "javascript:"],
  [/(?:xlink:)?href\s*=\s*["'](?!#)/i, "an href pointing outside the drawing (only #id)"],
  [/url\(\s*["']?(?!#)/i, "a url() pointing outside the drawing (only url(#id))"],
  [/<!|<\?/, "a comment, DOCTYPE, CDATA or processing instruction"],
  [/\bid\s*=\s*["']__/i, "an id starting with __ (reserved for the player)"],
];

const isNum = (v) => typeof v === "number" && Number.isFinite(v);
const inRange = (v, [a, b]) => isNum(v) && v >= a && v <= b;
export const groupOpening = (id) =>
  new RegExp(`<g\\b([^>]*?\\s)id=(["'])${id.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}\\2([^>]*?)(/?)>`, "g");

function fieldErrors(a, errors, warnings) {
  if (!a || typeof a !== "object" || Array.isArray(a)) return errors.push("The animation must be a JSON object.");
  for (const k of Object.keys(a)) if (!FIELDS.has(k)) warnings.push(`Field "${k}" is not part of the format and is ignored.`);
  if (a.version !== undefined && a.version !== 1) errors.push("version: use 1.");
  if (!inRange(a.duration, [1, 120])) errors.push("duration: a number of seconds between 1 and 120.");
  if (typeof a.background !== "string" || !/^#[0-9a-fA-F]{6}$/.test(a.background)) errors.push('background: use a color like "#1b2133".');
  if (typeof a.svg !== "string" || a.svg.length < 20) errors.push("svg: the drawing (the elements inside <svg>), at least 20 characters.");
  else if (a.svg.length > 300_000) errors.push("svg: over 300,000 characters; simplify the shapes.");
  for (const k of ["grain", "vignette"]) if (a[k] !== undefined && typeof a[k] !== "boolean") errors.push(`${k}: true or false.`);
  if (!Array.isArray(a.tracks)) errors.push("tracks: a list of tracks (may be empty).");
  else {
    if (a.tracks.length > 60) errors.push("tracks: at most 60 tracks.");
    a.tracks.forEach((tr, i) => {
      const at = `tracks[${i}]`;
      if (!tr || typeof tr !== "object") return errors.push(`${at}: must be an object.`);
      if (typeof tr.target !== "string" || !/^[A-Za-z][\w-]{0,40}$/.test(tr.target)) errors.push(`${at}.target: invalid id (letters, digits, - and _, starting with a letter).`);
      if (tr.origin !== undefined && !(Array.isArray(tr.origin) && tr.origin.length === 2 && tr.origin.every(isNum))) errors.push(`${at}.origin: [x, y].`);
      if (tr.easing !== undefined && !EASINGS.includes(tr.easing)) errors.push(`${at}.easing: ${EASINGS.join(", ")}.`);
      if (tr.repeatUntil !== undefined && !inRange(tr.repeatUntil, [0, 120])) errors.push(`${at}.repeatUntil: seconds between 0 and 120.`);
      if (!Array.isArray(tr.keyframes) || tr.keyframes.length < 1 || tr.keyframes.length > 80) return errors.push(`${at}.keyframes: 1 to 80 keyframes.`);
      tr.keyframes.forEach((k, j) => {
        if (!inRange(k?.t, [0, 120])) errors.push(`${at}.keyframes[${j}].t: a second between 0 and 120.`);
        for (const [p, range] of Object.entries(RANGES)) if (k?.[p] !== undefined && !inRange(k[p], range)) errors.push(`${at}.keyframes[${j}].${p}: between ${range[0]} and ${range[1]}.`);
        for (const p of Object.keys(k ?? {})) if (p !== "t" && !(p in RANGES)) warnings.push(`${at}.keyframes[${j}]: "${p}" is not a keyframe property and is ignored.`);
      });
    });
  }
  if (a.sons !== undefined) {
    if (!Array.isArray(a.sons) || a.sons.length > 24) errors.push("sons: a list of up to 24 sound effects.");
    else a.sons.forEach((s, i) => {
      if (!inRange(s?.t, [0, 120])) errors.push(`sons[${i}].t: a second between 0 and 120.`);
      if (!SOUNDS.includes(s?.som)) errors.push(`sons[${i}].som: one of ${SOUNDS.join(", ")}.`);
      if (s?.volume !== undefined && !inRange(s.volume, [0, 1])) errors.push(`sons[${i}].volume: from 0 to 1.`);
    });
  }
}

function tagErrors(svg) {
  const errors = new Set();
  for (const [, name, rest = ""] of svg.matchAll(/<\s*\/?\s*([A-Za-z][\w:.-]*)([^>]*)>?/g)) {
    if (!ALLOWED.has(name.toLowerCase())) errors.add(`Element <${name}> is not allowed (only shapes, groups, gradients, filters and text).`);
    const attrs = [...rest.replace(/"[^"]*"|'[^']*'/g, " ").matchAll(/([^\s/=<>"']+)\s*=/g)].map((m) => m[1]);
    if (attrs.some((n) => /^on/i.test(n))) errors.add("Event attribute (on...).");
    if (/(?:^|[\s/"'])(?:xlink:)?href\s*=\s*(?!["']#)/i.test(rest)) errors.add("href pointing outside the drawing (only #id, quoted).");
  }
  return [...errors];
}

function xmlError(svg) {
  const near = (i) => svg.slice(Math.max(0, i - 15), i + 25).replace(/\s+/g, " ");
  const amp = /&(?![a-zA-Z][a-zA-Z0-9]*;|#[0-9]+;|#x[0-9a-fA-F]+;)/.exec(svg);
  if (amp) return `stray "&" (near "${near(amp.index)}"): write &amp; in text.`;
  const tag = /<(\/?)([A-Za-z][\w:.-]*)((?:\s+[^\s=<>"'/]+\s*=\s*(?:"[^"<]*"|'[^'<]*'))*)\s*(\/?)>/y;
  const open = [];
  for (let i = svg.indexOf("<"); i !== -1; i = svg.indexOf("<", i)) {
    tag.lastIndex = i;
    const m = tag.exec(svg);
    if (!m) return `stray "<" or malformed tag (near "${near(i)}"): write &lt; and &gt; in text and quote every attribute value.`;
    const [, closing, name, , selfClosing] = m;
    if (closing) {
      const last = open.pop();
      if (last !== name) return `</${name}> ${last ? `closes before <${last}>` : "closes a tag that was never opened"} (near "${near(i)}").`;
    } else if (!selfClosing) open.push(name);
    i = tag.lastIndex;
  }
  return open.length ? `<${open[open.length - 1]}> is never closed.` : null;
}

/** Errors (the scene is rejected) and warnings (probably a visual problem). */
export function validateAnimation(a) {
  const errors = [];
  const warnings = [];
  fieldErrors(a, errors, warnings);
  if (errors.length || typeof a?.svg !== "string") return { errors, warnings };
  for (const [re, what] of FORBIDDEN) if (re.test(a.svg)) errors.push(`The drawing has ${what}.`);
  errors.push(...tagErrors(a.svg));
  const xml = xmlError(a.svg);
  if (xml) errors.push(`XML: ${xml}`);
  const targets = a.tracks.map((t) => t.target);
  for (const d of new Set(targets.filter((t, i) => targets.indexOf(t) !== i))) errors.push(`Two tracks move <g id="${d}">: merge them or use an inner group.`);
  for (const tr of a.tracks) {
    const found = [...a.svg.matchAll(groupOpening(tr.target))];
    if (found.length !== 1) {
      errors.push(`Track "${tr.target}" needs exactly one <g id="${tr.target}"> in the drawing (found ${found.length}).`);
      continue;
    }
    if (/\b(transform|opacity)\s*=/.test(`${found[0][1]} ${found[0][3]}`)) errors.push(`<g id="${tr.target}"> must not have transform or opacity (the track controls them): put the transform on an inner group.`);
    const pivots = tr.keyframes.some((k) => ["rotate", "scale", "scaleX", "scaleY"].some((p) => k[p] !== undefined));
    if (pivots && !tr.origin) warnings.push(`Track "${tr.target}" rotates or scales without an origin: it will pivot around (0, 0).`);
    if (tr.keyframes.some((k) => k.t > a.duration)) warnings.push(`Track "${tr.target}" has a keyframe after the end (${a.duration} s).`);
  }
  return { errors, warnings };
}

/** Reads a .json (one scene) or a .md (its ```json blocks that contain "svg"). */
export function readScenes(path) {
  const text = readFileSync(path, "utf8");
  if (!path.endsWith(".md")) return [{ name: path, data: text }];
  return [...text.matchAll(/```json\n([\s\S]*?)```/g)]
    .map((m, i) => ({ name: `${path} (example ${i + 1})`, data: m[1] }))
    .filter((s) => s.data.includes('"svg"'));
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const files = process.argv.slice(2);
  if (!files.length) {
    console.error("Usage: node scripts/validate.mjs scene.json [more.json | style.md ...]");
    process.exit(2);
  }
  let failed = false;
  for (const file of files) {
    for (const { name, data } of readScenes(file)) {
      let anim;
      try {
        anim = JSON.parse(data);
      } catch (e) {
        failed = true;
        console.log(`✗ ${name}\n  invalid JSON: ${e.message}`);
        continue;
      }
      const { errors, warnings } = validateAnimation(anim);
      if (errors.length) failed = true;
      console.log(`${errors.length ? "✗" : "✓"} ${name}`);
      for (const e of errors) console.log(`  error: ${e}`);
      for (const w of warnings) console.log(`  warning: ${w}`);
    }
  }
  process.exit(failed ? 1 : 0);
}
