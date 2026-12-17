# Blender path (photoreal, simulations)

Use this when a real object must look filmed, or for physics that a real-time engine cannot fake well. For logo
reveals, stylised product spins, abstract motion graphics and fly-throughs the Three.js path is faster to iterate and good enough.

## Requirements
Blender 4.x or 5.x on PATH (`blender --version`), ffmpeg. The template has been run on Blender 5.3, with Cycles on an
NVIDIA GPU through OptiX, on an AMD GPU through HIP and on the CPU, and on Blender 4.2 LTS (4.2.23) and 4.5 LTS (4.5.17)
on HIP and the CPU, where it gave the same picture (SSIM 0.994 and 0.999 against 5.3); 4.0, 4.1, 4.3 and 4.4 have not
been run. Blender is not available in every environment; check
`blender --version` first and tell the user to install it from blender.org (Windows: `winget install BlenderFoundation.Blender`)
if it is missing. The Windows installer does not add Blender to PATH: call it by its full path, e.g.
`"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"`. `node scripts/render.mjs --doctor` reports Blender
(optional): its version when it is on PATH, otherwise the newest install it finds (Program Files on Windows,
`/Applications/Blender.app` on macOS) with that full path and the line that puts it on PATH.

## Run
```bash
blender -b -P templates/blender/render_blender.py -- --out frames --frames 240 --fps 30 --res 1920x1080 --samples 64
node <skill-dir>/scripts/render.mjs --from-frames frames --fps 30 --out video.mp4 --qa --poster
```
`--from-frames` makes the video from the PNGs with the same encoding as a Three.js render, and takes the same options:
`--audio`, `--sfx cues.json` (`at` is seconds from the first frame), `--loudnorm`, `--audio-fade`, `--poster`, `--gif`,
`--crf`, `--start`/`--end`, and `--alpha` for frames rendered with `film_transparent`. Pass the `--fps` the scene was
animated for. It stops when a frame is missing or was cut off, and names it. `--qa` checks the picture (blank, blown out,
frozen, flicker); it cannot read text in finished frames, so look at that yourself.

The script builds a hero object on a glossy floor, three coloured area lights and an orbiting camera. Treat it as a
template: copy it, replace the hero (import a `.glb`/`.fbx` with `bpy.ops.import_scene.gltf`), the materials and the
camera path. The first run should be a test: `--frames 2 --samples 16` and read the console output.

The console names the device: `Cycles GPU: HIP [...]` (or OPTIX, CUDA, METAL, ONEAPI), `Cycles CPU (--device cpu)`, or
`No GPU device found for Cycles; rendering on CPU`. `--device` picks it:
- `auto` (default): the first GPU backend Cycles finds, else the CPU.
- `gpu`: stop with exit code 1 when there is no GPU, instead of a slow render on the CPU.
- `cpu`: always the CPU, e.g. when the GPU is busy or its driver fails.

The CPU is much slower: on a laptop with a Ryzen 5 7535HS and an RX 6550M, a 1920x1080 frame at 64 samples took about
36 s on the CPU and about 13 s on the GPU (HIP; the first frame 17 s, which includes loading the GPU kernels), and the
frames matched (SSIM 0.99999). Budget for it before rendering a long sequence on the CPU.

## Fast settings
Keep these in every scene, also one written from scratch; the template has them:
```python
scene.render.use_persistent_data = True        # do not load the scene again for every frame
scene.cycles.use_denoising = True
if hasattr(scene.cycles, "denoising_use_gpu"):  # Blender 4.1+; only when rendering on the GPU
    scene.cycles.denoising_use_gpu = True       # off by default: the CPU denoises while the GPU waits
```
Together they took the template from 6.2 to 1.5 s per frame (1920x1080, 64 samples, RTX 4070 Laptop GPU, Blender 5.3).
GPU denoising has not been timed on AMD.

What each setting costs, measured on a coffee-cup product shot on the same GPU (1080x1920, depth of field, motion blur,
steam and room haze as volumes; seconds per frame after the first, SSIM against a 1024-sample frame):

| Setting | s/frame | SSIM |
|---|---|---|
| 48 samples, denoised on the CPU (the default) | 11-19 | 0.997 |
| 48 samples, denoised on the GPU | 6.6-7.5 | 0.997 |
| ... with 24 samples | 4.6 | 0.996 |
| ... with 16 samples | 3.5 | 0.996 |
| ... without the room haze | 3.9 | changes the look |
| ... without haze and steam | 2.4 | changes the look |
| ... at 67% resolution, scaled up | 3.1 | 0.996 |

- **Start at 24 samples with the denoiser.** Fewer samples flicker a little more from frame to frame, which a still does
  not show: check a short range as video before going to 16.
- **Volumes are the expensive part.** Use one only where it is seen (steam over a cup). For a general haze or light
  beams, try a soft gradient or glow added in compositing first; a volume that fills the room cost about 40% of the frame.
- Motion blur cost almost nothing here.

## Practical notes
- **Test small, render once:** 1 frame at 50% resolution and 16 samples to judge composition; then 2-3 frames at full quality; then the sequence.
- **Time budget:** frames x seconds-per-frame. A 10 s / 30 fps clip is 300 frames; at 10 s/frame that is 50 minutes. The levers
  are in "Fast settings" above. EEVEE is far faster but its engine identifier changed
  across versions (`BLENDER_EEVEE_NEXT` in 4.2-4.4); if you switch, try both names in a `try/except TypeError`.
- **Render a PNG sequence, never a movie file:** a crash loses nothing, you can resume with `scene.frame_start`, and `--from-frames` does the encode.
- **Resume after a crash:** pass `-s <start> -e <end> -a` on the command line, or set the frame range in the script.
- **Camera moves:** animate an empty (`pivot`) the camera is parented to, as the template does; keyframe default Bezier interpolation gives an eased move.
- **Colour:** `--from-frames` converts with the BT.709 matrix and tags the file BT.709; a plain ffmpeg command
  uses BT.601 and players shift saturated colours. Use `AgX` (4.x) or `Filmic` view transform; "Standard" clips highlights.
- **Multi-scene videos:** render each scene's frames to its own folder, encode each with `--from-frames` and identical settings, join as in `references/formats.md`.
