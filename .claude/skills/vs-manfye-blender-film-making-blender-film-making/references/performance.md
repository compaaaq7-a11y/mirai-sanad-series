# Render time: what was measured

Machine: Apple M2, Metal GPU, Blender 5.3, 1920×804, motion blur on, haze volume in every shot.

| Film | Setup | s/frame | 480 frames |
|---|---|---|---|
| Little Light | 12-20 spp, SSS skin, forest | ~16-26 | 2 h 12 min first pass |
| Star Kitten | hair curves, 16 spp | 41 | (5.5 h - rejected) |
| Star Kitten | mesh-ribbon fur, 16 spp | 24 | 3.2 h |
| Star Kitten | mesh-ribbon fur, 13 spp | 17-23 | 2 h 29 min |
| Snow Owl (6 s) | 138k ribbons, simple outdoor set, 12 spp | 7-9 | 144 frames in 20.7 min |

These are for dense sets (a furnished room with a 300k-needle tree; a forest). A simple set is 2-3× faster.
Scene build (Python) is 2-25 s per process depending on set and fur; a full-size still 8-60 s. Always
measure your own film - don't size the fur or the film from this table.

## What moved the number
- **Hair curves → mesh ribbons: −40 %.** The single biggest win. Also looked better (per-vertex colour,
  darker roots).
- **Samples** scale almost linearly. 13 spp with OIDN (albedo + normal, prefilter accurate) was clean in
  every shot except light-in-haze, which no sample count fixes (see troubleshooting).
- **Thousands of objects → one mesh**: scene sync time per frame drops; needed for trees and grass.
- **Close-ups cost more** (fur fills the frame): 22.7 s vs 17 s for wides. Budget per shot.
- **SSS**: Burley instead of random walk ≈ 2× cheaper on skin.

## What did not matter (don't waste time here)
- Bounce counts (already 5/2/3), persistent data (on was worse), motion blur itself, curve-vs-mesh twigs.

## Settings (`ck.setup_cycles`) and why
- `use_adaptive_sampling=False`, fixed `seed`, `use_animated_seed=False`: the noise pattern is identical
  every frame, so what the denoiser leaves behind holds still instead of shimmering.
- `sample_clamp_indirect=4`, caustics off, `blur_glossy=1`: kills fireflies that the denoiser would turn
  into blobs.
- `volume_bounces=0`, `volume_step_rate=4`: single-scatter haze, coarse steps - fine for soft shafts.
- 16-bit PNG out; `finish.sh` adds light grain so dark gradients don't band in 8-bit H.264.
- Motion blur shutter 0.5; deformation blur off everywhere (rigs are rigid); static props off entirely.

## Budgeting
1. Time 3 representative final frames per shot (`FILM_RANGE=a,a+2 ... --shot NAME`); one frame alone reads
   10-15 % high.
2. Σ frames × s/frame ≤ budget − 20 % (re-renders after review always happen: Little Light needed ~2 h
   of fixes on top of a 2 h 12 min pass).
3. Over budget? In order: fewer fur strands on distant shots, 13 → 11 spp on wides, simplify the set
   outside the frame, shorten the film. Resolution last.
4. Never run test renders while the final is going - both slow down (26 s vs 16 s/frame observed).

## More than one machine
Shots are independent processes, so splitting a final across machines is just running `final.sh` with
different shot lists on each one, then copying the frames back. Needs the same Blender version on both
(and SSH access if you drive it remotely); ask the user for the hostname before a long final.
