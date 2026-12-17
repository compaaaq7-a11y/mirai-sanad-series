# Changelog

## 1.1.0 — 2026-11-26
- **Piper voices**: free, offline, natural-sounding neural TTS as a third voice option between the built-in system voices and Cartesia. `provider: "auto"` now picks Cartesia, then Piper, then the system voice.
- **Hosted on Starwish**: PolyCast runs as a hire-able agent at [starwish.ing/@mahamsultana/polycast](https://starwish.ing/@mahamsultana/polycast). `starwish/job.js` turns a plain "Host: … / Orb: …" script into a finished video with automatic direction (camera cuts, expressions, screenshots on the monitors, stat cards, end card); `agent.yaml` and `starwish/harness.mjs` wire it to Starwish.
- `render.js`: `POLYCAST_GL_ARGS` overrides Chrome's graphics flags (e.g. GPU rendering on Linux), and the WebGL renderer in use is logged.
- README: "works with any AI agent" section with agent logos, new logo, social preview banner.

## 1.0.0 — 2026-11-11
First public release.

- `studio` template: a 1920×1080 low-poly podcast studio with a host and the floating orb Byte. Soft shadows, depth of field, neon sign, wall monitors, topic card, stat cards, captions, contact card and end card, all driven by a `CONFIG` block with word-level cues.
- `retro-horror` template: a vertical PS1-style horror short with dithering, vertex wobble and a VHS overlay.
- Voices: free system TTS (Windows SAPI, macOS `say`, Linux `espeak-ng`) or Cartesia, with per-voice effects (`robot`, `radio`, `deep`), pronunciation overrides (`say`), and speech-to-text verification.
- Lip-sync driven by each line's real audio envelope.
- Scripts: `doctor`, `new`, `voice`, `preview` (with contact sheet), `render`, `build`.
- Claude Code skill (`SKILL.md`): describe a video and Claude builds it end to end.
