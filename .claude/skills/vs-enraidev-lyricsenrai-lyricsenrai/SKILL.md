---
name: vs-enraidev-lyricsenrai-lyricsenrai
description: >-
  LyricsEnrai by Enrai (enraidev) — all-in-one studio skill for (1) building 1080x1920 @ 120fps
  3D Curved OLED Monitor VS Code kinetic coding lyric typography videos synced to any song
  (flagship "About You" OLED aesthetic with After Effects Graph-Editor 3D camera, authentic VS Code
  IDE UI, IntelliSense, Live Replace, pure #000000 OLED black, and anti-burik TikTok HD 60fps
  delivery), and (2) forensically dissecting and cloning any reference video's exact visual
  aesthetic, typography anatomy, color science, 2D-vs-3D camera grammar, VFX fingerprint, and
  pacing with side-by-side A/B visual parity verification and zero AI slop or jedag-jedug. Use
  whenever the user invokes /lyricsenrai, asks for a coding lyric edit, VS Code kinetic typography,
  "bikin video lirik coding", "video lirik VS Code", clones a reference lyric edit, or exports
  clean 60fps TikTok HD masters.
---
# LyricsEnrai — 3D VS Code Kinetic Coding Typography & Reference Video Cloner

Created and maintained by **Enrai (`enraidev`)** · `https://github.com/enraidev/lyricsenrai`

Unified local production studio combining two modes:
- **Mode A (Flagship Primary)**: Studio-grade **VS Code 3D Curved OLED Monitor Kinetic Coding Typography** (`1080×1920 @ 120fps` master + anti-burik **TikTok HD 60fps** delivery).
- **Mode B (Reference Video Cloner)**: Forensic **Reference Video Reverse-Engineering & Exact Style Replication** — dissects real pixels, cuts, and transition bursts from ANY reference `.mp4`/`.mov` so you replicate its exact look & motion with zero *AI slop* and zero *jedag-jedug*.

---

## Quick Command Entry (`/lyricsenrai`)

When the user invokes `/lyricsenrai` (in **Antigravity** or **Claude Code**):
- **If invoked with `/lyricsenrai` alone (no audio/reference file attached yet)**: Greet concisely in the user's language (default Bahasa Indonesia if Indonesian) with the **LyricsEnrai Studio Menu**:
  1. **Mode A — 3D VS Code Lyric Video**: minta file lagu (`.mp3`/`.mp4`/`.wav`) + opsional detik mulai/durasi, lirik (atau transkripsi otomatis), nama brand (`ENRAI` atau judul lagu), & bahasa kode (`TS`, `RS`, `PY`, `JS`).
  2. **Mode B — Clone Gaya Video Referensi**: minta file video referensi (`.mp4`/`.mov`) + file lagu target.
  3. **TikTok HD 60fps Prep**: minta file master `.mp4` yang ingin dikonversi ke spek TikTok HD anti-burik.
- **If invoked with `/lyricsenrai <instruksi / file>`**: Immediately proceed to **Mode A** or **Mode B** below without redundant questions.

Let `<SKILL_DIR>` denote the directory containing this `SKILL.md` file.

---

## Bundled Studio Kit (`<SKILL_DIR>`)

- **Starter Templates**: [`templates/engine.js`](./templates/engine.js), [`templates/choreography.template.js`](./templates/choreography.template.js), [`templates/index.html`](./templates/index.html), [`templates/server.mjs`](./templates/server.mjs), [`templates/assets/CascadiaCode.ttf`](./templates/assets/CascadiaCode.ttf)
- **Executable Scripts**:
  - [`scripts/doctor.mjs`](./scripts/doctor.mjs) — Environment check (`node`, `ffmpeg`, `ffprobe`, `python`, `faster-whisper`, `playwright` / local Chromium).
  - [`scripts/init_project.mjs`](./scripts/init_project.mjs) — 1-command self-contained song project scaffolder (`--brand`, `--title`, `--artist`, `--fn`, `--lang`, `--port`).
  - [`scripts/extract_audio_beats.mjs`](./scripts/extract_audio_beats.mjs) — Slices song clip, detects exact BPM + beat phase, generates 120Hz `edit_envelopes.json`.
  - [`scripts/transcribe_lyrics.py`](./scripts/transcribe_lyrics.py) — `faster-whisper` word-level lyric timestamps (`python -I scripts/transcribe_lyrics.py assets/edit.wav medium`).
  - [`scripts/audio_envelopes.py`](./scripts/audio_envelopes.py) — `numpy`/`scipy` alternative envelope + BPM + per-0.1s vocal map + onset peaks.
  - [`scripts/analyze_reference.mjs`](./scripts/analyze_reference.mjs) — Forensically dissects any reference video into `reference_probe.json`, 4×3 contact sheet, per-scene keyframes, and 5-frame transition burst strips.
  - [`scripts/ab_compare.mjs`](./scripts/ab_compare.mjs) — Stitches side-by-side `[REFERENCE | GENERATED]` visual parity audit sheets.
  - [`scripts/render_120fps.mjs`](./scripts/render_120fps.mjs) — Deterministic 1080×1920 @ 120fps Playwright + FFmpeg master renderer.
  - [`scripts/tiktok_prep.mjs`](./scripts/tiktok_prep.mjs) — 100% local TikTok HD 60fps anti-burik converter (`tmix` 2:1 shutter blend, H.264 High L4.2, Rec.709, `aq-mode=3`, FastStart).
- **Technical Reference Manuals** (read before customizing shaders, cameras, references, or delivery):
  - **[LyricsEnrai Production Playbook](./references/production-lessons.md) — READ FIRST on every new song** (intake, lyric verification, branding, line limits & scroll, full-color syntax, camera vocabulary, revision loop)
  - [Architecture, VS Code IDE Geometry & Shaders](./references/architecture-and-shaders.md)
  - [After Effects Graph-Editor 3D Camera Choreography](./references/camera-choreography.md)
  - [TikTok HD 60fps Anti-Burik Delivery Spec](./references/tiktok-hd-delivery.md)
  - [9-Pillar Forensic Reference DNA Rubric](./references/dna-extraction-rubric.md)
  - [Anti-AI-Slop & Anti-Jedag-Jedug Pro-Editor Doctrine](./references/anti-slop-doctrine.md)

---

## Non-Negotiable Visual Laws

1. **Pure `#000000` OLED Black & Zero Gradients**: Keep empty void strictly `#000000` (VS Code editor body flat `#030406`) unless a reference video explicitly proves otherwise in `REFERENCE_DNA.md`. Never invent muddy gray fog or neon background gradients.
2. **Zero AI Slop & Zero Jedag-Jedug**: Read [anti-slop-doctrine.md](./references/anti-slop-doctrine.md). Never pump zoom mechanically on every kick drum, never trap lyrics in generic translucent boxes, and never use stiff linear camera slides.
3. **Strict 2D vs. 3D Separation**: When cloning a reference or building hybrid motion graphics (e.g., stickman / ASCII / kinetic lyrics), lock smooth 2D illustrations cleanly to 2D while reserving 3D camera motion strictly for transitions or real 3D surfaces (such as the curved OLED monitor).
4. **Native IDE Branding Only**: On VS Code edits, place branding inside native chrome (Explorer root, second tab `<brand>.ts`, titlebar, breadcrumbs, terminal prompt, status bar `@BRAND`, monitor bottom chin) — **never** fake inline GitLens clutter beside code lines. Default brand is `ENRAI` (or set `META.author` to the song title when making clean song-centric/client edits).
5. **Visual Audit Before Every Render**: Always inspect captured preview frames and contact sheets directly (`read_file` in Antigravity / `Read` in Claude Code) before starting a full 120fps render.
6. **Full-Color Code**: Every token class gets a vivid hue. Dark mood comes from the optical grade (`darkFx`), never from gray/monochrome text (`darkDesat: 0`).
7. **Code Never Enters the Terminal Panel**: Max 19 lines without scroll; longer songs rely on engine v10's smooth editor scroll (`scrollKeepRow`). Verify the last line at wide shots and the outro.

---

## Mode A — Flagship VS Code 3D Coding Typography Workflow

Use this mode whenever the user wants a VS Code coding lyric edit (with or without a reference video).

### 1. Intake & 1-Command Project Scaffold
Confirm audio file (`.mp3` / `.mp4` / `.wav` — default is the whole clip with a `0.3–0.5s` end fade unless start/duration are specified), lyrics, brand (`--brand`, default `ENRAI` or the song title), filename (`--title`, e.g. `aboutYou.ts` / `december.rs`), language skin (`--lang`: `TS`, `RS`, `PY`, `JS`, `GO`), and main function name (`--fn`). Create one self-contained folder per song:
```bash
node "<SKILL_DIR>/scripts/init_project.mjs" "<project>" --brand "ENRAI" --title "aboutYou.ts" --lang TS --fn remember --port 4174
```
Ensure `playwright` is available (`node "<SKILL_DIR>/scripts/doctor.mjs"`; if Playwright is missing, run `npm install playwright` inside `<project>`).

### 2. Extract Audio, BPM & 120Hz Envelopes
Run from `<project>`:
```bash
node scripts/extract_audio_beats.mjs --input "<song.mp3>" --start <sec> --duration <sec> --outdir "./assets"
```
Verify `assets/edit.wav`, `assets/edit.mp3`, and `assets/edit_envelopes.json`. If lyrics + word timestamps are needed, run `python -I scripts/transcribe_lyrics.py assets/edit.wav medium` and map `t0`/`t1` per token. Because Whisper can mishear Indonesian/colloquial words, cross-check lyrics carefully and list any uncertain words in your reply for confirmation.

### 3. Author `<project>/choreography.js`
Read [production-lessons.md](./references/production-lessons.md), [architecture-and-shaders.md](./references/architecture-and-shaders.md), and [camera-choreography.md](./references/camera-choreography.md), then customize `<project>/choreography.js`:
- Fill `META` (`title`, `artist`, `author`, `brandTab`, `fnName`, `duration`, `totalFrames`, `bpm`, `beatPhase`, `gitBumpAt`, `errorTimes`, `clearErrorAt`), `EXPLORER_FILES`, and `TERMINAL_LOGS`.
- Set look knobs: `blurAmount` (`1.4`), `monitorFx` (`1.0`), `darkFx` (`0` or `1`), `darkDesat` (`0`), `camBold` (`1.0` calm – `1.7` bold), optional `moodShift`, `flareWindow`, `highlightWord`/`highlightAt`, `scrollKeepRow`.
- Author authentic code `LINES` (`<= 19` lines for short clips; ~30+ lines with smooth scroll for 60s+ songs, blank lines between verses, repeated chorus in `loop { }`) incorporating `autocomplete` (`anchorChar <= 24`), `liveReplace`, `squiggle`, `badge`, and `hero` weights (`0.85–1.55`). Keep line lengths `<= 41` chars including indent. Column offsets exclude indent.
- Choreograph 16–30 Graph-Editor `CAMERA_SHOTS` mixing `snapOut`, `float`, `whip`, and `zolly` (*Hitchcock Vertigo dolly-zoom*), plus `IMPACT_TIMES`, `ERROR_GLITCH_WINDOWS`, and `RACK_FOCUS_WINDOWS`.

### 4. Live Preview & Visual QA Gate
Start `<project>/server.mjs` (`PORT=4174`, or a free port per song), capture 8–12 frames across all acts, longest lines, IntelliSense popups, wide flyovers, and outro (`?capture=1`, `window.__seek(t)`), tile into a contact sheet (`ffmpeg ... -vf "scale=270:480,tile=6x2"`), and inspect the image files directly (`read_file` / `Read`):
- Zero JS/WebGL console errors.
- Zero Minimap overlap and zero IntelliSense viewport clipping.
- Pure `#000000` OLED void, sleek balanced caret, crisp native branding.
- Last code line stays cleanly above the terminal panel at wide shots and in the outro.

### 5. Deterministic 120fps FHD Render & Clean TikTok HD 60fps Delivery
Run from `<project>`:
```bash
STUDIO_URL="http://127.0.0.1:4174/?capture=1" AUDIO_WAV="./assets/edit.wav" OUTPUT_MP4="./<slug>_vscode_120fps_fhd.mp4" node scripts/render_120fps.mjs
node scripts/tiktok_prep.mjs "./<slug>_vscode_120fps_fhd.mp4" "./<slug>_vscode_TIKTOK_HD_60FPS.mp4"
```
Confirm `ffprobe` reports `1080x1920`, `120/1` (master) and `60/1` CFR + `H.264 High L4.2` + `Rec.709` + `fastStartOk: true` + `< 72 MB` (TikTok HD), then extract and inspect 2–3 decoded frames from the final MP4 for visual sign-off.

---

## Mode B — Forensic Reference Video Learning & Exact Cloning Workflow

Run this mode **before** building whenever the user provides a reference video (`.mp4`/`.mov`) and asks to clone, study, or replicate its exact style.

### 1. Forensically Dissect the Reference Video
```bash
node "<SKILL_DIR>/scripts/analyze_reference.mjs" --input "<reference.mp4>" --outdir "./ref_audit"
```
Outputs `reference_probe.json` (resolution, FPS, duration, detected cuts, avg shot length), `contact_sheet.jpg` (4×3 overview), `keyframes/scene_*.png`, and `transitions/trans_*.jpg` (5-frame burst strips across cuts).

### 2. Inspect Pixels & Lock `<project>/REFERENCE_DNA.md`
Inspect `contact_sheet.jpg`, 4–6 `keyframes/scene_*.png`, and 2–3 `transitions/trans_*.jpg` directly (`read_file` / `Read`). Following [dna-extraction-rubric.md](./references/dna-extraction-rubric.md) and [anti-slop-doctrine.md](./references/anti-slop-doctrine.md), write `<project>/REFERENCE_DNA.md` locking all 9 pillars:
1. Exact color swatches & black-floor (`#000000` vs lifted, zero-gradient check).
2. Strict spatial topology (**Domain A: Pure 2D Grounded** vs **Domain B: 2.5D Parallax** vs **Domain C: True 3D Camera Space**).
3. Typography anatomy (font pairing, hierarchy, reveal physics, NO-box vs native chrome).
4. Subject/illustration grammar (VS Code IDE vs clean stickman vs high-res ASCII vs vector).
5. Measured camera grammar & transition physics (`whip` / `snapOut` / `zolly` / `float` / hard cut + shutter blur length).
6. Optical/VFX fingerprint (DOF, Pro-Mist bloom, halation, chromatic aberration, lit-only grain).
7. Musical sync & cut cadence.
8. Explicit **FORBIDDEN LIST** (what the reference NEVER does).
9. Measurable A/B acceptance criteria.

### 3. Build Strictly to `REFERENCE_DNA.md`
- If the reference is a **VS Code coding edit**, execute **Mode A** tuned directly to `REFERENCE_DNA.md`.
- If the reference is **dark aesthetic stickman / ASCII / kinetic lyrics**, build a modular WebGL2/Canvas2D engine honoring the exact 2D-vs-3D separation, typography craft, and Graph-Editor transitions documented in `REFERENCE_DNA.md`.

### 4. Mandatory Side-by-Side A/B Visual Parity Gate
Capture 4–6 stills from your build at matching structural moments and stitch side-by-side comparison sheets:
```bash
node "<SKILL_DIR>/scripts/ab_compare.mjs" --ref "./ref_audit/keyframes/scene_02.png" --gen "./preview/gen_02.png" --out "./preview/ab_02.jpg"
```
Inspect every `ab_*.jpg` sheet ruthlessly (`read_file` / `Read`). Fix any mismatch in black floor, typography personality, subject proportions, glow radius, or camera motion and re-run `ab_compare.mjs` until visual parity holds — only then proceed to final render & `scripts/tiktok_prep.mjs` delivery.
