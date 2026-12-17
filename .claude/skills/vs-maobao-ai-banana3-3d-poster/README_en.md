# banana3-3d-poster

[简体中文](README.md) | **English**

> 𝕏 **Follow [@maobao_ai](https://x.com/maobao_ai) on X** for more controllable AI visual skills.

> **Turn ONE flat portrait or product photo into a 60fps Vogue-magazine / luxury e-commerce 3D spatial typography motion poster — native RGBA layers, bilateral kinetic text, real 3D multi-plate depth, zero AI morphing.**

> 🔥 **Sister Skill**: Looking for pure 60fps 2.5D parallax reels for illustrations & landscapes? Check out [banana3-25d-parallax](https://github.com/maobao-ai/banana3-25d-parallax).

![4-Category Commercial 3D Spatial Typography Motion Poster Showcase](assets/showcase_trio.png)

![AI Selling-Point Analysis & Dual-Layer Copy Auto-Fill Pipeline](assets/showcase_workflow.png)

![Native RGBA Decomposition & 4-Plane Sneaker Composite QA](assets/showcase_layers.png)

---

## Features

* **Dynamic N-Layer Native RGBA Decomposition (Max 3 Concurrent)**: Dynamically determines optimal depth planes (`L1..LN`) from far to near without fixed presets, invoking Antigravity's built-in `Nano Banana 3` (`image-generator`) in rate-limit-safe batches of **up to 3 concurrent calls** — outputting true 4-channel transparent PNGs with seamless background inpainting and zero green-screen keying.
* **5-Dimension Selling-Point-Driven Art Direction Engine**:
  * **Selling-Point Copywriting**: Crafts commercial headlines, specs, and slogans directly from product materials and benefits.
  * **50 Curated Commercial Google Fonts**: 10 verticals × 5 open-source fonts covering luxury magazine serifs, streetwear wide displays, athletic condensed, 3C tech geometric, Apple minimalist sans, beauty/fragrance, technical mono, retro slab, script accents, and Chinese pairings ([font-catalog-50.md](references/font-catalog-50.md)).
  * **Context-Driven Front & Back Z-Layering**: Assigns every text block intentionally across back and front planes based on the poster's spatial geometry, subject relationship, and readability.
  * **Flexible Canvas, Stage & Motion**: Supports `widescreen` (16:9), `vertical` (9:16), and `fullbleed` native aspect ratios; `dark` or `apple-gray` stages; and `showcase` (3D glass-plate explosion) or `subtle` luxury motion.
* **3-Tier 3D Depth Intensity (`low` / `medium` / `high` — Default: `medium`)**: Balances steady commercial depth out of the box (`medium`), with `low` for quiet luxury and `high` for dramatic stereoscopic showcases.
* **Auto Alignment + Original Pixel Grafting (Locked Logos & Faces)**: Commercial logos, packaging text, and portraits cannot tolerate generative drift. `verify_poster_layers.py` auto-aligns every layer, keeps only AI alpha edges and background inpainting, and grafts exact original pixels back onto opaque product/portrait interiors (up to **99.6%** subject fidelity; raw layers backed up to `layers_raw/`), alongside fidelity scores and diff heatmaps for single-layer agent review.
* **Prompt Archiving & Isolated Workspaces**: Auto-creates `YYYYMMDD_HHMMSS` folders with saved `prompts.md` / `prompts.json` for effortless manual web fallback if servers hit peak capacity.

---

## Requirements

1. **Agent Environment**: [Google Antigravity](https://antigravity.google/) (with built-in `Nano Banana 3`)
2. **Python 3.10+** & dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   *(Packages: `pillow`, `numpy`, `opencv-python`)*
3. **Node.js 18+ & HyperFrames** (for 60fps vector-typography 3D video rendering)
4. **FFmpeg** on system `PATH`

---

## Installation

### Option 1: Global Install in Antigravity (Recommended)

**Windows (PowerShell):**
```powershell
git clone https://github.com/maobao-ai/banana3-3d-poster.git "$env:USERPROFILE\.gemini\config\skills\banana3-3d-poster"
pip install -r "$env:USERPROFILE\.gemini\config\skills\banana3-3d-poster\requirements.txt"
```

**macOS / Linux:**
```bash
git clone https://github.com/maobao-ai/banana3-3d-poster.git ~/.gemini/config/skills/banana3-3d-poster
pip install -r ~/.gemini/config/skills/banana3-3d-poster/requirements.txt
```

### Option 2: Workspace-Local Install
```bash
git clone https://github.com/maobao-ai/banana3-3d-poster.git .agents/skills/banana3-3d-poster
```

---

## Usage

Drop any portrait or product photo into Antigravity and send one prompt:

```text
Use banana3-3d-poster to turn this photo into a Vogue-style 3D motion magazine cover
```

Or for e-commerce products:

```text
Use banana3-3d-poster to create a 3D eyewear commercial poster for these sunglasses (3D depth presets: low / medium [default] / high)
```

---

## Author

* X (Twitter): [@maobao_ai](https://x.com/maobao_ai)
* Sister Skill: [banana3-25d-parallax](https://github.com/maobao-ai/banana3-25d-parallax)
* License: [MIT](LICENSE)
