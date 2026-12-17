---
name: vs-maobao-ai-banana3-3d-poster
description: >-
  Turn ONE flat portrait, product photo, or editorial artwork into a 60fps
  commercial 3D spatial typography motion poster using Nano Banana 3 native RGBA
  layer decomposition (max 3 concurrent calls) and HyperFrames 3D multi-plate
  rendering. Dynamically determines optimal depth planes (N layers), applies
  selling-point-driven 5-dimension copy & art direction (content, 50 curated
  commercial fonts, silhouette-aware layout, material-matched styling, and
  context-driven front/back Z-layer assignment), and renders flexible 3D motion
  posters across widescreen/vertical/fullbleed canvases and dark/Apple-gray
  stages. Use whenever the user sends an image and asks to make a 3D magazine
  cover, text-behind-subject poster, luxury e-commerce motion ad, or Apple/Vogue
  spatial typography video.
---
# Banana 3 → 3D Spatial Typography Poster Skill (`banana3-3d-poster`)

Turn ONE flat photo or product shot into a **60fps commercial 3D spatial typography motion poster** with zero AI redrawing, zero face/product drift, and true multi-plate depth.

Every run gets an isolated timestamped workspace (`YYYYMMDD_HHMMSS`), saves all Nano Banana 3 prompts (`prompts.md` + `prompts.json`), enforces rate-limit-safe concurrency (**max 3 concurrent calls**), verifies native RGBA alpha channels, and renders a visually QA-checked 60fps MP4.

## Directory Convention

Default task root (override with `--base-dir` if specified):
`./3d-poster-tasks/YYYYMMDD_HHMMSS/`

```text
YYYYMMDD_HHMMSS/
├── original_raw.<ext>        # Exact user-supplied source image
├── original_clean.png        # Border-cropped clean artwork
├── prompts.md                # Saved depth analysis + Per-Layer English prompts
├── prompts.json              # Machine-readable prompt manifest
├── poster_config.json        # Art direction, copy, fonts, canvas, depth & layer config
├── layers_raw/               # Untouched raw Nano Banana 3 backups (auto-created)
├── layers/                   # Verified, ECC-aligned & pixel-grafted L1..LN
├── video-demo/               # Generated HyperFrames 60fps 3D multi-plate project
├── qa/                       # qa_layers_composite.png, qa_diff_heatmap.png, qa_detail_crops.png & qa_video_keyframes.png
└── output/                   # poster_3d_60fps.mp4
```

## Workflow

*(Below, `<SKILL_DIR>` refers to the folder containing this `SKILL.md`.)*

### Step 1 — Initialize Workspace & Inspect Image
Run [init_poster_task.py](./scripts/init_poster_task.py):

```bash
python "<SKILL_DIR>/scripts/init_poster_task.py" --image "<path-to-image>" --base-dir "./3d-poster-tasks"
```

Visually inspect the source image to understand its product/subject selling points, natural depth planes, lighting palette, and negative-space zones.

### Step 2 — Dynamic Depth Plan & 5-Dimension Commercial Art Direction
Read [art-direction-and-typography.md](./references/art-direction-and-typography.md) and [font-catalog-50.md](./references/font-catalog-50.md), then plan:

1. **Dynamic Depth-Plane Analysis (No Fixed Layer Count)**:
   Never assume a fixed layer count. Analyze the image's actual spatial depth from farthest to nearest, and split it into however many distinct, visually meaningful depth planes (`L1..LN`) the composition naturally supports so the 3D parallax feels rich and clean.

2. **5-Dimension Selling-Point-Driven Copy & Layer Plan**:
   Extract the product's core commercial selling points and explicitly plan all **5 dimensions** for every text element:
   - **Copy Content (文案内容)**: Derive directly from real product selling points and brand mood. Default to bilingual Chinese-English (`中英混排`) with restrained luxury commercial taste; adapt cleanly to pure English/Chinese or promotional/cyberpunk campaigns when the user's brief calls for it.
   - **Font Pairing (字体选择)**: Pick 2–3 complementary fonts from our **50-font curated commercial catalog** ([font-catalog-50.md](./references/font-catalog-50.md)) matching the product's personality.
   - **Layout Geometry (排版结构)**: Adapt to the subject's silhouette, openings, and negative space. Ensure any partially occluded headline stays **instantly readable at a glance** rather than being cut into illegible fragments.
   - **Visual Styling (视觉样式)**: Harmonize colors, gradients, shadows, and UI pills with the artwork's lighting and material texture.
   - **Context-Driven Z-Layer Assignment (空间层级规划)**:
     - **Explicit Decision Required**: Actively choose the Z-plane of every text block rather than reflexively dumping all copy onto one layer.
     - **Default Front + Back Preference**: In most commercial posters, sandwiching the subject between a back display headline (`plate-text-back`) and foreground selling-point/brand copy (`plate-front`) yields strong dimensionality.
     - **Context-First Override**: Let the poster's real spatial geometry, subject relationship, selling points, and layout make the final call (e.g., framing a CTA inside a hollow arch behind a subject, placing copy between midground & foreground layers, or keeping a minimalist ad single-plane).

3. **Save `prompts.md` and `prompts.json` inside `task_dir` BEFORE calling `image-generator`.**

### Step 3 — Rate-Limited Native RGBA Extraction (Engineering Safety Guardrails)
**STRICT CONCURRENCY CAP — MAX 3 CONCURRENT CALLS:**
- **NEVER launch more than 3 `invoke_subagent` (`TypeName: "image-generator"`) calls simultaneously.** If >3 layers exist, wait for Batch 1 (up to 3) to finish completely before starting Batch 2.
- **CRITICAL RULE — NEVER mention green screen (`#00FF00`) or solid-color fallback!** Request strictly:
  `Output a PNG with a 100% true transparent alpha background (RGBA PNG, no solid color fill, no white background, no black background, no checkerboard pattern).`
- Enforce pixel-locked alignment and exact `aspect_ratio` from Step 1.
- **Fail-Fast on 429 / 503**: If any call returns `HTTP 429 RESOURCE_EXHAUSTED` or `HTTP 503 UNAVAILABLE`, stop immediately without retry loops, save completed layers, and point the user to `<task_dir>/prompts.md` and `<task_dir>/layers/`.

### Step 4 — Verify Alpha Channels, Auto-Align, Original Pixel Grafting & Agent Visual Self-Repair
Copy layers into `<task_dir>/layers/` (`L1.jpg`/`L1.png`, `L2.png`, ..., `LN.png`) and run [verify_poster_layers.py](./scripts/verify_poster_layers.py):

```bash
python "<SKILL_DIR>/scripts/verify_poster_layers.py" --task-dir "<task_dir>"
```

What `verify_poster_layers.py` does automatically (backing up untouched raw AI outputs to `layers_raw/`):
1. **Alpha Integrity Check**: Confirms `L2..LN` have genuine RGBA transparency (`alpha_zero_pct > 5%`).
2. **Sub-Pixel ECC Alignment**: Detects and corrects translation/minor scale drift against `original_clean.png` on unoccluded visible regions.
3. **Uniform Tone Lock + Original Pixel Grafting** *(disable with `--no-graft` if unwanted)*: Matches tone uniformly across `L1..LN` (no background seams) and grafts exact RGB pixels from `original_clean.png` onto unoccluded opaque product/portrait interiors (`L2..LN`), locking brand logos, packaging typography, and facial likeness directly to the original photograph while keeping soft AI alpha edges.
4. **Quantitative Fidelity & Visual Diagnostics**: Computes before/after `SSIM / PSNR / MAE / P99` (overall + subject mask) and outputs `qa_layers_composite.png`, 4× `qa_diff_heatmap.png`, and 1:1 `qa_detail_crops.png`.

**Agent Visual Self-Repair Loop (Max 2 Targeted Retries)**:
- Inspect `verdict` (`PASS` / `WARN` / `FAIL`), `subject_fidelity_final.ssim`, and visually read `qa_layers_composite.png`, `qa_diff_heatmap.png`, and `qa_detail_crops.png`.
- If any single layer lacks transparency or drops a key product detail highlighted in `top_error_hotspots`, re-extract ONLY that single layer using the exact region (`bbox_norm`), copy it to `layers/`, and re-run `verify_poster_layers.py`.

### Step 5 — Author `poster_config.json`, Build & Render 60fps 3D Poster
Write `<task_dir>/poster_config.json` tailored to the product and delivery channel:
- **`depth_intensity`**: `"low"` / `"medium"` *(default — steady commercial depth)* / `"high"` *(dramatic showcase)*
- **`fonts`**: Any families from [font-catalog-50.md](./references/font-catalog-50.md) (`{"display": "...", "spec": "...", "mono": "...", "chinese": "..."}`)
- **`canvas_mode`**: `"widescreen"` (`1920×1080`, default) / `"vertical"` (`1080×1920` for 9:16 social) / `"fullbleed"` (exact source aspect ratio)
- **`stage_theme`**: `"dark"` or `"apple-gray"`
- **`motion_style` & `entry_style`**:
  - `motion_style`: `"showcase"` (kinetic entry + optional multi-plate 3D explosion via `explode_plates`) or `"subtle"` (gentle luxury float & fade without glass-plate explosion)
  - `entry_style` (match text entrance choreography to product mood, never force one template!): `"bilateral"` (high-energy left/right convergence for streetwear/eyewear), `"counter_stack"` (staggered opposing slide for 3C audio/hardware), `"editorial_mask"` (unbroken vertical mask rise + delicate tracking breathe for luxury magazines/fashion/beauty), or `"zero_g_scale"` (anti-gravity vertical rise + scale lock for floating sneakers/tech)
- **`hero_layer` & `text_back_after_layer`**: Automatically defaults to inserting back text directly behind the hero layer; override freely for arbitrary N-layer stacks.

Run [build_poster_project.py](./scripts/build_poster_project.py) and render with HyperFrames:

```bash
python "<SKILL_DIR>/scripts/build_poster_project.py" --config "<task_dir>/poster_config.json"
cd "<task_dir>/video-demo" && npx hyperframes render --output "../output/poster_3d_60fps.mp4"
```

### Step 6 — Visual Keyframe Inspection & Delivery
Run [qa_video_strip.py](./scripts/qa_video_strip.py) to extract keyframes (`0.6s`, `1.4s`, `2.6s`, `4.2s`, `6.8s`, `10.5s`):

```bash
python "<SKILL_DIR>/scripts/qa_video_strip.py" \
  --video "<task_dir>/output/poster_3d_60fps.mp4" \
  --output "<task_dir>/qa/qa_video_keyframes.png"
```

Visually inspect `qa_video_keyframes.png` to verify:
1. Typography enters cleanly without clipping and stays immediately readable;
2. Zero black borders or 3D plane-intersection glitches during parallax or plate transitions;
3. Visual style, canvas, and depth intensity fit the product's commercial positioning.

Deliver clickable links to `output/poster_3d_60fps.mp4`, `prompts.md`, and both QA sheets.
