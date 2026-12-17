<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/brand/logo-mark-reverse.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/brand/logo-mark.svg">
  <img alt="codefilm-studio" src="./assets/brand/logo-mark.svg" width="80" height="80">
</picture>

# codefilm-studio

**1 Unified Agent Skill · 33 Pure-Code WebGL2 & Canvas Commercial Film Style Packs**

**English** | [中文](README_CN.md)

[![License](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-skill-d97757)](SKILL.md)
[![Codex](https://img.shields.io/badge/Codex-skill-10a37f)](SKILL.md)
[![Antigravity](https://img.shields.io/badge/Antigravity-skill-4285F4)](SKILL.md)

<img src="./assets/readme/cover.webp" width="100%" alt="codefilm-studio 12-style showcase">

</div>

Turn any product brief or GitHub repo into a deterministic **1080p @ 60fps** commercial launch film—pure HTML5 Canvas + WebGL2 + key-matched procedural audio. **Zero AI video credits, zero Blender, zero Remotion.**

![Workflow](assets/readme/workflow.webp)

## Install

```bash
npx skills add WoYun520/codefilm-studio
```

<details>
<summary>Manual install (Claude Code / Codex / Antigravity)</summary>

```bash
git clone https://github.com/WoYun520/codefilm-studio.git && cd codefilm-studio
ln -s "$(pwd)" ~/.claude/skills/codefilm-studio        # Claude Code
ln -s "$(pwd)" ~/.codex/skills/codefilm-studio         # Codex
ln -s "$(pwd)" ~/.gemini/config/skills/codefilm-studio # Antigravity
```

</details>

## Use

| Say | What happens |
|---|---|
| `Make a launch film for my product with codefilm-studio.` | Picks matching Style Packs, syncs to beat, renders dual 1080p60 MP4s |
| `Use 08-editorial-teal-search for our AI research app.` | Loads the deep-teal editorial citation pack on demand |
| `Mix 03-monochrome-3d-dof with 25-amber-quant-terminal.` | Combines 3D shallow bokeh with live Supercharts candlesticks |
| `Turn my repo into a 09-repo-showcase-grid film + 6-panel grid.` | Pulls real repo assets into a 30s launch video + README grid |

## Style Packs (33)

All previews below are real 1080p60 code renders.

<table>
<tr>
<td align="center" width="50%"><b>08 · Editorial Teal Search</b><br><img src="./assets/readme/examples/saas-search.webp" width="100%" alt="08-editorial-teal-search"><br><sub><code>08-editorial-teal-search</code> · inline citation proof & parabolic glides</sub></td>
<td align="center" width="50%"><b>07 · Elastic Auto-Zoom Demo</b><br><img src="./assets/readme/examples/saas-zoom.webp" width="100%" alt="07-elastic-zoom-demo"><br><sub><code>07-elastic-zoom-demo</code> · spring 3D auto-zoom & Bezier cursor</sub></td>
</tr>
<tr>
<td align="center" width="50%"><b>06 · Codeflow Diff IDE</b><br><img src="./assets/readme/examples/dev-codeflow.webp" width="100%" alt="06-codeflow-diff-ide"><br><sub><code>06-codeflow-diff-ide</code> · multi-file unified diff & parallel agents</sub></td>
<td align="center" width="50%"><b>03 · Monochrome 3D Shallow-DOF</b><br><img src="./assets/readme/examples/dev-dof.webp" width="100%" alt="03-monochrome-3d-dof"><br><sub><code>03-monochrome-3d-dof</code> · WebGL2 ray-plane UI & Vogel-disk bokeh</sub></td>
</tr>
<tr>
<td align="center" width="50%"><b>19 · Crank 1-Bit Handheld</b><br><img src="./assets/readme/examples/hw-crank.webp" width="100%" alt="19-crank-1bit-handheld"><br><sub><code>19-crank-1bit-handheld</code> · 360° analog crank & 400×240 1-bit Bayer LCD</sub></td>
<td align="center" width="50%"><b>18 · Liquid Glass Optics</b><br><img src="./assets/readme/examples/hw-glass.webp" width="100%" alt="18-liquid-glass-optics"><br><sub><code>18-liquid-glass-optics</code> · real-time GLSL 2.5D SDF refraction & caustics</sub></td>
</tr>
<tr>
<td align="center" width="50%"><b>25 · Amber Quant Terminal</b><br><img src="./assets/readme/examples/fin-terminal.webp" width="100%" alt="25-amber-quant-terminal"><br><sub><code>25-amber-quant-terminal</code> · <code>&lt;GO&gt;</code> deck, axis-rescale breakout & L2 depth</sub></td>
<td align="center" width="50%"><b>24 · Split-Flap Fintech Board</b><br><img src="./assets/readme/examples/fin-splitflap.webp" width="100%" alt="24-splitflap-fintech-board"><br><sub><code>24-splitflap-fintech-board</code> · 3D hinged Solari board & titanium card</sub></td>
</tr>
<tr>
<td align="center" width="50%"><b>11 · Emotive Watercolor Point</b><br><img src="./assets/readme/examples/brand-watercolor.webp" width="100%" alt="11-emotive-watercolor-point"><br><sub><code>11-emotive-watercolor-point</code> · daylight watercolor shader & 1,400-dot pointillism</sub></td>
<td align="center" width="50%"><b>27 · Gamified Candy 3D</b><br><img src="./assets/readme/examples/pop-candy.webp" width="100%" alt="27-gamified-candy-3d"><br><sub><code>27-gamified-candy-3d</code> · zero-blur 3D candy buttons & confetti streaks</sub></td>
</tr>
</table>

<details>
<summary><b>All 33 Style Packs (5 categories)</b></summary>

- **SaaS & Dev (01–09)**: [`01-kinetic-rsvp-launch`](styles/01-kinetic-rsvp-launch/style.md) · [`02-macro-ui-shader`](styles/02-macro-ui-shader/style.md) · [`03-monochrome-3d-dof`](styles/03-monochrome-3d-dof/style.md) · [`04-3d-command-palette`](styles/04-3d-command-palette/style.md) · [`05-prism-edge-network`](styles/05-prism-edge-network/style.md) · [`06-codeflow-diff-ide`](styles/06-codeflow-diff-ide/style.md) · [`07-elastic-zoom-demo`](styles/07-elastic-zoom-demo/style.md) · [`08-editorial-teal-search`](styles/08-editorial-teal-search/style.md) · [`09-repo-showcase-grid`](styles/09-repo-showcase-grid/style.md)
- **Brand & Editorial (10–17)**: [`10-parchment-serif-editorial`](styles/10-parchment-serif-editorial/style.md) · [`11-emotive-watercolor-point`](styles/11-emotive-watercolor-point/style.md) · [`12-monochrome-ink-blocks`](styles/12-monochrome-ink-blocks/style.md) · [`13-multiplayer-vector-canvas`](styles/13-multiplayer-vector-canvas/style.md) · [`14-swiss-bauhaus-poster`](styles/14-swiss-bauhaus-poster/style.md) · [`15-tactile-gouache-motion`](styles/15-tactile-gouache-motion/style.md) · [`16-editorial-data-explainer`](styles/16-editorial-data-explainer/style.md) · [`17-cinemascope-35mm-trailer`](styles/17-cinemascope-35mm-trailer/style.md)
- **Hardware & Optics (18–22)**: [`18-liquid-glass-optics`](styles/18-liquid-glass-optics/style.md) · [`19-crank-1bit-handheld`](styles/19-crank-1bit-handheld/style.md) · [`20-glyph-dot-matrix`](styles/20-glyph-dot-matrix/style.md) · [`21-industrial-spec-manual`](styles/21-industrial-spec-manual/style.md) · [`22-optical-lens-monograph`](styles/22-optical-lens-monograph/style.md)
- **Fintech & Telemetry (23–26)**: [`23-luminous-mesh-fintech`](styles/23-luminous-mesh-fintech/style.md) · [`24-splitflap-fintech-board`](styles/24-splitflap-fintech-board/style.md) · [`25-amber-quant-terminal`](styles/25-amber-quant-terminal/style.md) · [`26-tactical-contour-sandtable`](styles/26-tactical-contour-sandtable/style.md)
- **Consumer & Sci-Fi (27–33)**: [`27-gamified-candy-3d`](styles/27-gamified-candy-3d/style.md) · [`28-dopamine-wrapped-data`](styles/28-dopamine-wrapped-data/style.md) · [`29-elastic-pastel-browser`](styles/29-elastic-pastel-browser/style.md) · [`30-cosmos-starfield-chronicle`](styles/30-cosmos-starfield-chronicle/style.md) · [`31-phosphor-crt-arcade`](styles/31-phosphor-crt-arcade/style.md) · [`32-high-contrast-mincho-teaser`](styles/32-high-contrast-mincho-teaser/style.md) · [`33-inflatable-ceramic-3d`](styles/33-inflatable-ceramic-3d/style.md)

</details>

## Audio (Gemini Lyria · Local · Offline Synth)

| Mode | How it works |
|---|---|
| **Gemini API · Lyria (Recommended AI)** | Just set `GEMINI_API_KEY` — [`scripts/gemini_bgm.py`](scripts/gemini_bgm.py) generates vocal-free BGM for all 32 styles with exact BPM + musical scale lock (`lyria-realtime-exp`) or full Lyria 3 arrangement (`lyria-3-clip-preview` / `lyria-3-pro-preview`) |
| **Any Local Track** | Drop any `.mp3` / `.wav` / `.m4a` — [`scripts/beat_probe.py`](scripts/beat_probe.py) auto-detects BPM & bar energy to lock every cut |
| **Built-in Offline Synth (Zero-Key Fallback)** | Zero setup — [`scripts/synth_bgm.py`](scripts/synth_bgm.py) generates style-matched 4-act BGM + foley locally with pure NumPy |
| **Suno MCP (Optional)** | Used automatically only if installed & approved; swap any rendered BGM losslessly in 1s via `ffmpeg -c:v copy` |

## Outputs & Requirements

- **Outputs**: `*_1080p60.mp4` (music + foley), `*_bgm_only_1080p60.mp4` (clean BGM), editable HTML/WebGL2 source, Python foley script, and 16-frame `qa_sheet.png`.
- **Requires**: Node.js 18+, Chrome/Chromium, Python 3.9+ (`numpy`, `pillow`; optional `google-genai>=1.52.0` for Gemini Lyria BGM), FFmpeg.

---

[Apache-2.0 License](LICENSE) · Brand names inside style docs are cited strictly as aesthetic inspiration; always use your own marks and copy in rendered outputs.
