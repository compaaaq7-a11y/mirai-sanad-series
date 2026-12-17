# Artefacts seen, real causes, fixes

When a guess doesn't fix it first time, run `whatis.py` (what is at that pixel) and `isolate.py`
(which light/volume causes it). Cheaper than a third guess.

| Symptom | Real cause | Fix |
|---|---|---|
| Grainy speckle around a lamp/star that changes every frame | A point light near the camera scattering in the haze volume; unfixable with samples | `ck.no_haze(light)`; let bloom make the glow. `light.data.volume_factor = 0` does **not** work |
| Speckle everywhere in the fog | Fill/top/practical lights all scattering | Only the shaft light keeps volume scatter |
| Blotchy speckle on skin in one shot | A strong back/kick light at grazing angle + SSS at low spp | Remove or greatly soften that light for the shot, raise that shot's `spp` to 20 |
| Emissive object makes noisy light on walls | Mesh emission used as the light source | `ck.glow_only(mesh)` + a real light beside it |
| Glowing thing is a white blob | Emission strength far too high for AgX + bloom | Strength 2-4, bloom threshold ~2.5 |
| Unlit background fireflies/bulbs show as black dots | Emission 0 leaves a dark opaque body | Mix with Transparent BSDF by the glow value so "off" is invisible |
| Animated shader value stuck / wrong on some frames | Keyed Value-node sockets go stale in 5.x | Key object colour alpha, read Object Info → Alpha (`ck.key_alpha`) |
| Eyes render black | Pupil/iris value came from a stale keyed node, or lids closed by a track in the wrong units | As above; print the track value at that frame |
| Droopy, sleepy eyes | Lid track amplitude too large, lid same colour as face | Halve the track, darken the lid material |
| Part appears at the world origin | `fk.prim` called without `parent=` (positional order is `loc, rot, scale, mat, parent`) | Pass the parent |
| A carried object covers the face | Mouth/hand socket offset too close to the eyes | Offset the socket down/forward; check the close-up still |
| Square highlights in the eyes | Square area light reflected | `ck.area` is a disk by default; set `shape` on hand-made lights |
| Lamp looks fully on during its "flicker" | 10-50 % emission is already near-white under AgX | `ck.glow_curve` on the track |
| Fur looks like quills | Too few, too wide, too straight | More strands, width 0.0008, frizz 0.2 |
| Snow/dust reads as confetti | Flat quads | Tiny ico spheres or cubes, instanced |
| A shot is missing after the final | Blender crashed for that shot | `render/final_done.txt` marks it FAILED; read its log |
| Light source visible as a white rectangle | Area light in view | `light.visible_camera = False` |
| Window/frost glass looks like a white board | Frost too opaque | Drive frost only near pane edges via a vertex attribute |
| Whole frame 2× slower than expected | Hair curves, or thousands of separate objects | Mesh-ribbon fur; merge bulk detail into one mesh |
| Final slows mid-way | Another Blender render sharing the GPU | One render at a time |
| Posterised banding when viewing a PNG | The image viewer's downscale, not the render | Crop 1:1 with `review.sh crop` before believing it |
| Cut smears into the next shot | Motion blur sampling across a camera change | Check the first frame of each shot; key constant across the cut |

## Debugging placement
Open the saved `render/*/film.blend` headless with a small `-P` script that prints `matrix_world` or
bounding boxes, or use `whatis.py` on the pixel in question.

## Before re-rendering
Copy the frames you are about to replace to `render/final_v1/`, re-render only the shot (`--shot`) or
range (`FILM_RANGE`), then re-run the 3-frame crop on the area you fixed.
