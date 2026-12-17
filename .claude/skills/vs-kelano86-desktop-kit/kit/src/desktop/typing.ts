// Human typing. Typing at a fixed rate (say 40 characters a second, 4 every 3 frames) reads as a
// machine once you look. Here each key gets its own interval: a little jitter on every
// key, a beat after each word, a longer one after punctuation, and the odd quick burst.
import { hash, rng } from './time';

export type TypeOpts = {
  /** Average characters a second while typing. 14 is a quick typist; 20+ reads as sped up. */
  cps?: number;
  /** Extra seed so two identical strings don't type identically. */
  seed?: number;
};

const cache = new Map<string, number[]>();

/** Frame offsets (from the start, at 30 fps) at which each character appears. */
export function schedule(text: string, opts: TypeOpts = {}, fps = 30): number[] {
  const cps = opts.cps ?? 15;
  const key = `${text}|${cps}|${opts.seed ?? 0}|${fps}`;
  const hit = cache.get(key);
  if (hit) return hit;
  const r = rng(hash(text) ^ (opts.seed ?? 0));
  const base = fps / cps;
  const out: number[] = [];
  let t = 0;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    const prev = text[i - 1] ?? '';
    // log-normal-ish jitter around the base interval
    let dt = base * Math.exp((r() - 0.5) * 0.9);
    if (prev === ' ') dt *= 1.35;
    if (/[.,!?;:]/.test(prev)) dt *= 2.1;
    if (ch === ' ' && r() < 0.18) dt *= 1.8; // a small think between words
    if (r() < 0.12) dt *= 0.45; // a burst: two keys nearly together
    t += i === 0 ? 0 : dt;
    out.push(t);
  }
  cache.set(key, out);
  return out;
}

/** How long the text takes to type, in frames. */
export const typeFrames = (text: string, opts: TypeOpts = {}) => {
  const s = schedule(text, opts);
  return s.length ? Math.ceil(s[s.length - 1]) + 1 : 0;
};

/** The part of `text` showing at frame f when typing starts at `at`. */
export function typed(text: string, f: number, at: number, opts: TypeOpts = {}): { shown: string; typing: boolean; done: boolean } {
  if (f < at) return { shown: '', typing: false, done: false };
  const s = schedule(text, opts);
  let n = 0;
  while (n < s.length && s[n] <= f - at) n++;
  return { shown: text.slice(0, n), typing: n > 0 && n < text.length, done: n >= text.length };
}

/** Text that streams in word by word (an AI reply), at `wps` words a second. */
export function streamed(text: string, f: number, at: number, wps = 24, fps = 30): { shown: string; done: boolean } {
  if (f < at) return { shown: '', done: false };
  const parts = text.split(/(\s+)/);
  const words = Math.floor(((f - at) / fps) * wps) + 1;
  let count = 0;
  let out = '';
  for (const p of parts) {
    if (!/\s+/.test(p)) {
      if (count >= words) return { shown: out, done: false };
      count++;
    }
    out += p;
  }
  return { shown: out, done: true };
}

/** A caret that blinks when idle (macOS: about 0.5 s on, 0.5 s off) and holds solid while typing. */
export const caretOn = (f: number, typing: boolean, fps = 30) => typing || Math.floor(f / (fps * 0.53)) % 2 === 0;
