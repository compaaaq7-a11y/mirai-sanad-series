# Commercial Art Direction, Typography & 3D Depth Reference

## 0. Dynamic Depth-Plane Analysis

Never assume a fixed layer count for any image category. Inspect the full composition from farthest to nearest and decompose it into however many distinct, visually meaningful depth planes (`L1..LN`) the scene naturally supports so the final 3D motion has strong, clean parallax.

---

## 1. The 5-Dimension Selling-Point-Driven Copy & Art Direction Framework

Before writing a single line of HTML/CSS for a 3D spatial poster, first analyze **what the product is selling** (material, silhouette, technology, lifestyle benefit), then explicitly plan all **5 dimensions** — **Copy Content, Font Pairing, Layout Geometry, Visual Styling, and Z-Layer Assignment**:

### Dimension 1 — Copy Content (Product Selling-Point Driven)
- Derive every headline, spec tag, and slogan from the product's tangible selling points and brand positioning — avoid generic filler text.
- **Default Taste**: Restrained high-end commercial copy in bilingual Chinese-English (`中英混排`), avoiding cluttered or cheap-looking stickers.
- **Flexible Adaptation**: Switch seamlessly to pure English, pure Chinese, cyberpunk/street hype, or elevated promotional campaign typography whenever the user's brief calls for it.

### Dimension 2 — Font Family Pairing (50 Curated Commercial Fonts)
Consult [font-catalog-50.md](./font-catalog-50.md) for **50 curated open-source Google Fonts** across 10 commercial verticals (Luxury Magazine Serif, Streetwear Wide, Athletic Condensed, 3C Tech Wide, Apple Minimalist Neo-Grotesk, Beauty/Fragrance, Technical Mono, Retro Slab, Signature/Brush Scripts, and Chinese Commercial Pairings). Keep each poster disciplined to **2–3 complementary families**.

### Dimension 3 — Layout Geometry & Readability
- Adapt layout geometry directly to the subject's contours, openings, and negative space (hollow arches, skyline headroom, clean corner pockets, or full editorial grids).
- **Readability-First Occlusion**: When placing typography behind a subject, ensure the letters remain **immediately readable at a glance** rather than being cut into illegible fragments — whether that means 0% overlap in clean negative space, gentle 20%–35% overlap, or architectural arch-framing.
- **Entrance & Motion Pairing (`entry_style` + `motion_style`)**: Match typography entrance choreography to the product's physical energy instead of using one repetitive slide-in:
  - **`bilateral`**: Fast left/right opposing convergence — streetwear, eyewear, energetic youth ads.
  - **`counter_stack`**: Staggered opposing horizontal lines — 3C headphones, audio, precision hardware.
  - **`editorial_mask`**: Unbroken masthead vertical mask rise + subtle letter-spacing contraction + poised short fades — luxury magazines, couture, beauty, fragrance.
  - **`zero_g_scale`**: Weightless vertical rise + depth scale lock (`1.18 → 1.0`) — floating sneakers, levitating gadgets, anti-gravity launches.
  - Pair with `motion_style: "showcase"` (with 3D glass explosion) or `"subtle"` (calm float without explosion).

### Dimension 4 — Visual Styling & Palette Harmony
- Sample primary accents from the image's natural highlights and material finishes (metallic silver gradients, smoked chrome fades, champagne gold, warm amber, glacial blue, frosted glass pills) so typography feels physically photographed inside the same light environment.
- Adapt stage themes (`dark`, `apple-gray`, or custom) and canvas ratios (`widescreen` 16:9, `vertical` 9:16, or `fullbleed` native aspect) to the target platform (X/YouTube showcase vs. e-commerce product video / Reels / Xiaohongshu).
- Keep clean studio floors free of unnecessary footer text when minimalist product elegance works better.

### Dimension 5 — Context-Driven Z-Layer Assignment
- **Explicit Decision Required**: Actively decide the Z-depth plane of every text block rather than reflexively dumping all copy onto a single plane.
- **Default Front + Back Preference**: In most commercial posters, sandwiching the subject between a back display headline (`plate-text-back`) and foreground selling-point/brand copy (`plate-front`) delivers strong 3D depth.
- **Context-First Override**: Let the image's real **spatial geometry, subject/character relationship, core selling points, and layout composition** determine the final placement (for example: framing a CTA pill *behind* a headphone headband arch, inserting copy *between* midground and foreground layers in a 3+ layer scene, or keeping an ultra-minimal luxury cover single-plane when cleaner).

---

## 2. True 3D Multi-Plate Engineering Guardrails (Zero Flattening & Zero Glitches)

These are **rendering-engine safety rules** (always enforce regardless of artistic style):
1. **Never Flatten `preserve-3d`**: Place `perspective(...) rotateX(...) rotateY(...)` + `transform-style: preserve-3d` directly on `.poster-rig`. NEVER wrap all layers inside a single `overflow: hidden` box — each depth plane (`L1..LN`, `plate-text-back`, `plate-front`) must be its own sibling `.plate` (`overflow: hidden`) directly under `.poster-rig`.
2. **Strictly Monotonic Z-Ordering (Zero Plane Intersection)**: Keep every plate on a strictly ordered Z-plane (`Z_1 < Z_2 < ... < Z_k`) and avoid applying opposite per-plate `rotateY` angles while plates still overlap horizontally.
3. **Overscan Safety (Zero Black Borders)**: Scale `L1` background slightly above `1.0` (`>= 1.18` for `medium`, `>= 1.28` for `high`) so parallax swings never expose empty canvas edges.

---

## 3. 3-Tier 3D Depth Intensity Presets (`low` / `medium` [Default] / `high`)

| Tier | Max Parallax (`L1..LN`) | Reverse Dolly-Zoom | Dynamic Cast Shadow | Optional Side Angle & Z-Span | `L1` Optical Blur | Best For |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`low`（低）** | `±18px` | Subtle (`+0.03` / `+0.04`) | `±9px` | `-16°`, `120px` span | `0.5px` | Quiet luxury, watches, jewelry, delicate portraits |
| **`medium`（中 · 默认）** | `±28px` | Balanced (`-0.04` / `+0.07`) | `±16px` | `-25°`, `220px` span | `0.9px` | E-commerce ads, brand posters, Apple-grade steady motion |
| **`high`（高）** | `±46px` | Dramatic (`-0.08` / `+0.12`) | `±26px` | `-32°`, `320px` span | `1.5px` | Viral social showcases, sneakers, high-energy drops |
