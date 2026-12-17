# LyricsEnrai Production Playbook (Read Before Every New Song)

Battle-tested rules from real ballad (43s), dark aesthetic (32s), and full-chorus (64s) studio productions so your first render is already sharp, clean, and on-beat.

---

## 1. Intake & Project Setup

- **Audio source** can be `.mp3`, `.mp4` (TikTok/Reels clip), or `.wav`. Extract clean stereo PCM with:
  `ffmpeg -i <in> -ac 2 -ar 48000 assets/source.wav` (or directly via `scripts/extract_audio_beats.mjs`).
- Default = the **whole clip** provided (25–65s). Only slice a specific climax window (`--start` / `--duration`) when requested.
- Always add a smooth fade on the last 0.3–0.5s (`afade=t=out`) so the ending never clicks; save `assets/edit.wav` + `assets/edit.mp3`.
- If a reference video (e.g. an *"About You"* / *"Multo"* or minimalist dark edit) is provided and its style differs from the flagship VS Code look, run **Mode B** first to lock `REFERENCE_DNA.md`.
- Create **one self-contained folder per song** using `scripts/init_project.mjs` so per-song engine tweaks never affect other projects.

## 2. Lyrics & Timing

- Word timestamps: `python -I scripts/transcribe_lyrics.py assets/edit.wav medium`.
- Envelopes/BPM: `node scripts/extract_audio_beats.mjs --input <song> --outdir assets` (or `python -I scripts/audio_envelopes.py assets/edit.wav assets/edit_envelopes.json <dur>`). Set `META.totalFrames = Math.round(duration * 120)`.
- **Whisper often mishears Indonesian / colloquial lyrics** (e.g., `"berpagi"` → `"berbagi"`, `"jalan"` → `"dalam"`, `"perih"` → `"pilu"`). Always cross-check against user-supplied lyrics or official lyrics, list any uncertain words clearly, and ask the user to confirm if unsure.
- Unknown song title: never guess the artist. Use a key phrase from the lyric as the title and note it clearly.

## 3. Native IDE Branding (`ENRAI` vs Song Title)

- By default, `META.author` can be `'ENRAI'` (with `brandTab: 'enrai.ts'`) for personal channel uploads, **or** set to the **SONG TITLE** (e.g. `'LONELY DECEMBER'`, `brandTab: 'lonely_december.rs'`) for clean song-centric / client edits without external watermarks.
- `META.author` renders natively across 7 IDE surfaces: titlebar, Explorer root, breadcrumbs, second tab (`META.brandTab`), terminal prompt, status bar `@`, and monitor bottom chin. Always keep `EXPLORER_FILES` and `TERMINAL_LOGS` consistent with `META.author`.

## 4. Code Layout Limits (Preventing Terminal Overlap)

- Lines sit at `worldY = -lineIdx * 25`; the terminal panel starts at world Y `-485`.
  **Without scroll, max 19 lines** (index 0–18) fit above the terminal.
- Engine v10 includes **VS Code-style smooth scroll**: the caret line never drops below `META.scrollKeepRow` (default `14`); finished lines spring up and fade cleanly under the tab bar, allowing songs of any length.
  For long songs (60s+): ~30 lines, blank lines between verses, and a repeated chorus wrapped in `loop { ... }` reads naturally.
- Keep each line `<= 41` columns including indent so text never collides with the right-hand Minimap divider.
- `squiggle.startChar/endChar`, `autocomplete.anchorChar`, and `liveReplace.colStart` count columns **excluding the indent**.
- After any layout change, verify stills at wide shots **and** the outro: the last line must remain cleanly above the terminal tab bar.

## 5. Color: Keep Syntax Text FULL COLOR

- Every token class gets a vivid syntax hue (orchid purple keywords, sky-blue functions, coral-red subjects, warm gold + emerald strings, icy cyan properties, crimson-rose emotional peak words, muted silver punctuation).
- Dark mood comes from the **optical color grade**, never from gray/washed-out text: use `darkFx: 1.0` with `darkDesat: 0.0`.

## 6. Recommended Look Knobs

| Knob | Recommended Value | Effect |
|---|---|---|
| `blurAmount` | `1.4` | Slight-to-medium cinematic softness (DOF, motion blur, Pro-Mist diffusion) |
| `monitorFx` | `1.0` | Filmed-monitor texture: fine scanlines, subtle rolling refresh band, faint phosphor flicker |
| `darkFx` | `1.0` (dark) / `0.0` (crisp) | Crushed shadow toe, cold steel shadows, deeper vignette, finer film grain |
| `darkDesat` | `0.0` | Keeps syntax colors vivid and saturated |
| `camBold` | `1.0` (calm) – `1.7` (bold) | Controls handheld Steadicam weave, impact punch, and kick breathing |

## 7. Camera Direction Vocabulary

- **"Calm / Like About You"**: `dist` `240–340`, `yaw` `±0.30`, mostly `float` + `snapOut`, `camBold: 1.0`.
- **"Kamera lebih berani" (Bolder)**: `dist` `200–260` on lyrics, `yaw` `±0.40–0.55`, `roll` `±0.10–0.14`, `whip` on phrase starts, `zolly` on 3–4 emotional peak words, wide `snapOut` slam-outs (`dist 520–620`) at phrase turns, ~1 shot per `1.0–1.5s`, `camBold: 1.7`, impact `s >= 1.15`.
- **"Sedikit menjauh" (Slightly farther)**: Scale every `dist` by a single factor (e.g., `CAM_PULL = 1.12`, ~10–15%) while keeping motion curves identical.
- **"Gaya kamera berbeda"**: Vary the shot grammar (orbit direction, `zolly` placement, wide/macro cadence), not just scalar multipliers.
- Never place two keyframes `< 0.3s` apart so the spring damper stays silky smooth.

## 8. Visual QA & Render Routine

1. Capture 8–12 stills (`?capture=1`, `window.__seek(t)`, `canvas.toDataURL`) across hero words, IntelliSense autocomplete, live replace, wide flyovers, last line, and outro. Tile into one contact sheet (`ffmpeg -i seq_%02d.png -vf "scale=270:480,tile=6x2"`) and inspect visually (`read_file` / `Read`).
2. Render 120fps master:
   `STUDIO_URL="http://127.0.0.1:4174/?capture=1" AUDIO_WAV="./assets/edit.wav" OUTPUT_MP4="./<slug>_120fps_fhd.mp4" node scripts/render_120fps.mjs`
3. Convert to TikTok HD 60fps:
   `node scripts/tiktok_prep.mjs ./<slug>_120fps_fhd.mp4 ./<slug>_TIKTOK_HD_60FPS.mp4`
   Verify JSON output (`1080x1920`, `60/1`, `fastStartOk: true`, `< 72 MB`) and inspect 1–2 decoded frames from the final MP4.
- Give each song folder its own `PORT` if running multiple previews; if `EADDRINUSE` occurs, pick another free port and pass `STUDIO_URL` accordingly.

## 9. Fast Revision Loop

- Apply targeted edits (`darkFx`, `camBold`, `dist` scale, `author`, lyric word fixes), re-capture affected preview frames to verify, re-render both master & TikTok HD files, and mention which knob in `choreography.js` was adjusted so future tweaks are effortless.
