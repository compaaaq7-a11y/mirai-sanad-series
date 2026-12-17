# Craft notes

What made the two films read as "cinematic". Patterns, not rules - adapt them to the new story.

## Story shape (20 s)
- One hero, one want, a small obstacle, a payoff the lighting can show. Little Light: lost in the dark →
  a firefly leads her to a lit glade. Star Kitten: bare tree top → kitten carries the star up → room warms.
- 4-6 shots: establish (wide, cold) → discovery (close) → effort (wide/tracking) → payoff (close on the
  face) → resolve (pull back, warm). Hold the last pose ~1 s.
- Each shot needs anticipation → action → reaction. The reaction (eyes widening, a slow blink) is what
  people remember; give it frames.

## Hero character
- Rig = empties: `root` (world position, heading) → `body` (squash/stretch pivot at the feet) → `head`
  (pivot at the neck) → eyes, lids, ears; arms/tail as their own pivots. Meshes hang off empties.
- Bodies: `kit.lathe` profiles for torsos/heads, `grid_object` for swept shapes, primitives for the rest.
  Chunky proportions: head ≈ 0.6-1.0 × body height, short limbs.
- Eyes carry the acting. `kit.mat_eye(radius=...)` on a sphere draws iris + pupil in object space; pupil
  size is the eye object's colour alpha (`ck.key_alpha`), so it can dilate at the payoff. Add a small
  specular-only "eye light" (`ck.area` with `visible_diffuse = False`) so there is always a catch-light;
  area lights are disks by default because square ones reflect as squares.
- Lids: `kit.eyelid` shells rotating over the eye, in the face material a shade darker. A fully closed
  lid is a blank disc - still an open problem in all three films. Keep full closures to 2-3 frames,
  prefer half-lidded poses for "sleepy/sad", and if a held closed pose matters, add a thin dark curve
  (`fk.curve_tube`) along the lid edge as a lash line. On furry heads, put fur on the lids or keep
  squints short, or the bare shell shows.
- Automatic look-at: key a world-space "interest" point per shot and derive head yaw/pitch (clamped,
  through a `Spring`) and pupil offset from it. Much faster than keying rotations by hand.
- Mouth: a thin dark tube/curve slightly in front of the muzzle. Too thick or too bright looks like a worm.
- Skin (no fur): Principled with subsurface 0.2-0.3, Burley method (≈2× cheaper than random walk).

## Fur (`kit.fur`)
- Pelt first: the body mesh gets `mat_pelt` and a `tint` vertex colour (`set_tint(obj, fn)`), so gaps in
  the fur show coat colour, not grey.
- Then ribbons: `fur(obj, n, length, mat_fur(), color_fn, comb=(0,0,-1), comb_w=0.55)`.
  Sizing that worked: Star Kitten ~105k strands, length 0.02-0.03 m on a 0.5 m character; Snow Owl 138k
  strands, width 0.0008, extra frizz on a 0.36 m character. Too few / too wide reads as hedgehog quills.
- A coat that changes (fluff up, bristle, sleek down): `fur(..., fluffed=(length, comb_w))` adds a
  `fluff` shape key; key `o.data.shape_keys.key_blocks["fluff"].value`.
- Apply non-uniform object scale to the vertices (`kit.get_co` / `put_co`) before growing fur on a part.
- Pattern = a numpy function of root position (stripes, bib, socks) shared by pelt and fur.
- Saturated mid-value coat colours (albedo ~0.2-0.6). Under blue light warm fur goes brown; give the
  cold scenes a little neutral fill on the hero or accept it and let the payoff restore the colour.
- `FUR_SCALE=0.3` in the environment thins every coat for fast previews.

## Acting in code
- Tracks as data: `Tr((frame, value, ease), ...)`; eases `io` (default), `in`, `out`, `back`
  (overshoot - great for settles and eye pops), `lin`, `hold`.
- Hops: a table of (take-off, landing, from, to, height). `ck.hop` gives arc + squash/stretch; add 3-4
  frames of anticipation squash and a landing squash, then a `Spring` settle on the head.
- Overlap: ears, tail, antennae follow the body through `Spring(hz≈2-3, zeta≈0.3-0.4)`, stepped every
  frame in order.
- Blinks: `ck.blink(f1, f2, ...)` - before a head turn, after a surprise, and one slow blink at the end.
- Secondary life: breathing (±1.5 % body scale, 0.4 Hz), tail-tip flick, ear twitch on sounds.

## Lighting
- Cold act: moon/sky key as a spot through a window or canopy gap (this is the only light that scatters
  in the haze → the visible shaft), cool area fill from camera side at ~1/8 key, soft top "ceiling
  bounce" so shadows aren't black, rim from behind.
- Warm act: practicals wake (points near bulbs/fireflies + a large warm fill), cool lights dim to ~55 %.
  Drive both from one `WARM(f)` 0..1 track so mood is a single curve; mirror it in the music.
- Haze: one bounded cube with `mat_haze(0.03-0.035)`; never a world volume.
- Bloom via `fk.bloom(strength=0.5, threshold=2.5)`; emissive strength 2-4, not 20. Flickers and fades go
  through `ck.glow_curve` so "half lit" looks half lit.
- Exposure: check the darkest shot on a still - the hero's face must read. Albedos 0.05-0.8.

## Camera
- 35-62 mm lenses, f/2.2-2.8, slow push or drift on every shot (never locked off), separate focus
  target so focus can rack from one subject to another.
- Keep the camera ≥ 0.5 m from props; check first and last frame of each shot.
- Show the face at the payoff. Both films lost appeal wherever the hero was seen from behind for long.

## Score (`synth.py`)
- Structure follows the beat sheet: cold open (open fifth, tremolo strings, lonely bell) → playful
  pizzicato for the discovery → rising chord steps for effort → held breath → bloom into the relative
  major on the exact frame the light blooms → short lullaby melody → final chord with a fade.
- A sound on every visible action: whoosh (noise_swell) on jumps, thump on landings, bell on glints,
  mew/chirp for the character, purr/buzz for texture. Pan to screen position, more reverb send for
  distant things.
- Original melodies only. Master peaks at -1.5 dBFS; `finish.sh` gains the mix to -16 LUFS.
- Verify without ears: `ffmpeg -i soundtrack.wav -filter_complex showwavespic=s=1600x240 -frames:v 1 wave.png`
  and check transients sit at x = t / length × width.
