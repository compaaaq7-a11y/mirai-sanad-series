"""cinekit.py - animation, lighting, camera and Cycles render helpers for code-built cinematic shorts.

Sits on top of filmkit (blender-film skill). A film.py does:

    import filmkit as fk, cinekit as ck
    args = ck.parse_args()                       # filmkit args, engine forced to cycles
    SHOTS = [{"name": "open", "start": 1, "end": 96, "key": 40, "spp": 13}, ...]
    ... build, bake the performance per frame with Tr / Spring / keyobj ...
    ck.cam(SHOTS[0], 35, [(1, pos0), (96, pos1)], [(1, aim0)], fstop=2.8)
    fk.bind_shots(SHOTS)
    ck.freeze_static(moving_prefixes=("hero_",))
    ck.setup_cycles(args, res=(1920, 804))
    fk.bloom(strength=0.5, threshold=2.5)
    ck.render_shots(SHOTS, args, env="FILM")     # FILM_SPP / FILM_RANGE=a,b override per run
"""
import math
import os
import sys
import time

import bpy
from mathutils import Vector

import filmkit as fk

FPS = 24
D = math.radians


def parse_args():
    if "--engine" not in sys.argv:
        sys.argv += ["--engine", "cycles"] if "--" in sys.argv else ["--", "--engine", "cycles"]
    return fk.parse_args()


# ================================================================ performance tracks
def ease(t, kind="io"):
    """lin | in | out | back (overshoot) | hold (step) | io (smootherstep, default)."""
    if kind == "lin":
        return t
    if kind == "in":
        return t * t
    if kind == "out":
        return 1 - (1 - t) ** 2
    if kind == "back":
        c = 1.9
        return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2
    if kind == "hold":
        return 0.0 if t < 1 else 1.0
    return t * t * t * (t * (6 * t - 15) + 10)


class Tr:
    """Keyed scalar track: Tr((frame, value[, ease-into-this-key]), ...); call it with a frame."""

    def __init__(self, *keys):
        self.k = [(k[0], k[1], k[2] if len(k) > 2 else "io") for k in keys]

    def __call__(self, f):
        k = self.k
        if f <= k[0][0]:
            return k[0][1]
        for (f0, v0, _), (f1, v1, e) in zip(k, k[1:]):
            if f <= f1:
                return v0 + (v1 - v0) * ease((f - f0) / (f1 - f0), e)
        return k[-1][1]


class VTr:
    """Keyed point track: VTr((frame, (x, y, z)[, ease]), ...) -> Vector."""

    def __init__(self, *keys):
        self.t = [Tr(*[(k[0], k[1][i]) + tuple(k[2:]) for k in keys]) for i in range(3)]

    def __call__(self, f):
        return Vector((self.t[0](f), self.t[1](f), self.t[2](f)))


class Spring:
    """Damped follower for overlap / follow-through (ears, tails, antennae). Step it once per frame, in order."""

    def __init__(self, hz, zeta, x0=0.0, fps=None):
        self.w, self.z, self.x, self.v = math.tau * hz / (fps or FPS), zeta, x0, 0.0

    def step(self, target, sub=8):
        h = 1.0 / sub
        for _ in range(sub):
            a = self.w * self.w * (target - self.x) - 2 * self.z * self.w * self.v
            self.v += a * h
            self.x += self.v * h
        return self.x


def blink(*frames, dur=3):
    """Track that is 0 (open) and closes to 1 at each given frame."""
    ks = [(0, 0)]
    for f in frames:
        ks += [(f - dur, 0), (f, 1, "in"), (f + 1, 1), (f + 1 + dur + 1, 0, "out")]
    return Tr(*ks)


def pulses(*items):
    """Sum of short bumps: (frame, amplitude, half-width) -> fn(frame). For flickers, twitches, impacts."""
    def fn(f):
        return sum(a * max(0.0, 1 - abs(f - f0) / w) ** 2 for f0, a, w in items)
    return fn


def hop(f, f0, f1, height, squash=0.25):
    """One hop between frames f0..f1: returns (progress 0..1, z offset, vertical scale) with
    anticipation squash before take-off, stretch in the air and squash on landing."""
    ant, land = 4, 4
    if f < f0 - ant or f > f1 + land:
        return (0.0 if f < f0 else 1.0), 0.0, 1.0
    if f < f0:
        u = (f - (f0 - ant)) / ant
        return 0.0, 0.0, 1 - squash * math.sin(u * math.pi / 2)
    if f <= f1:
        u = (f - f0) / (f1 - f0)
        return u, height * 4 * u * (1 - u), 1 + squash * 0.8 * math.sin(u * math.pi)
    u = (f - f1) / land
    return 1.0, 0.0, 1 - squash * (1 - u) ** 2


def keyobj(o, f, loc=None, rot=None, scale=None):
    """Bake one frame of a rig empty. Bake every frame, then fk.interp(o, 'LINEAR', path=...)."""
    if loc is not None:
        o.location = loc
        o.keyframe_insert("location", frame=f)
    if rot is not None:
        o.rotation_euler = rot
        o.keyframe_insert("rotation_euler", frame=f)
    if scale is not None:
        o.scale = scale
        o.keyframe_insert("scale", frame=f)


def glow_curve(v):
    """Perceptual on/off for emission: under AgX, 10-50 % of full strength already looks fully lit, so a
    0..1 'how lit does it look' track must be squared before it drives emission or light energy."""
    return max(0.0, v) ** 2.2


def key_alpha(o, f, v):
    """Per-object shader value: key object colour alpha, read it in the material with Object Info -> Alpha.
    (Keyed node sockets go stale between frames in 5.x; this does not.)"""
    c = list(o.color)
    c[3] = v
    o.color = c
    o.keyframe_insert("color", frame=f)


# ================================================================ lights
def spot(name, loc, target, watts, color, cone, blend=0.5, size=0.3):
    o = fk.light("SPOT", name, loc, watts, color, size=size)
    o.data.spot_size = D(cone)
    o.data.spot_blend = blend
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def area(name, loc, target, watts, color, size, shape="DISK"):
    """Soft light aimed at target. DISK by default: a square light shows as a square catch-light in glossy eyes."""
    o = fk.light("AREA", name, loc, watts, color, size=size)
    o.data.shape = shape
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def no_haze(*lights):
    """Stop lights from lighting the haze volume. Only the one shaft light should scatter: every other light
    in fog is speckle at low samples. (light.data.volume_factor = 0 is NOT honoured - use this.)"""
    for o in lights:
        o.visible_volume_scatter = False


def glow_only(mesh):
    """An emissive mesh the camera sees, that does not act as a (noisy) light: pair it with a real light."""
    mesh.visible_diffuse = False
    mesh.visible_volume_scatter = False


# ================================================================ cameras
def cam(shot, lens, pos, aim, fstop=2.0, focus=None, lens_keys=None):
    """Shot camera with keyed position, aim target and (optional) separate focus target.
    pos / aim / focus are [(frame, (x, y, z)), ...]. Stores the camera in shot['cam']."""
    tgt = fk.empty("aim_" + shot["name"], aim[0][1])
    c = fk.camera("cam_" + shot["name"], lens, pos[0][1], tgt, None, clip_end=300)
    c.data.sensor_width = 36
    for f, p in pos:
        fk.key(c, "location", f, p)
    for f, p in aim:
        fk.key(tgt, "location", f, p)
    foc = tgt
    if focus:
        foc = fk.empty("focus_" + shot["name"], focus[0][1])
        for f, p in focus:
            fk.key(foc, "location", f, p)
    c.data.dof.use_dof = True
    c.data.dof.focus_object = foc
    c.data.dof.aperture_fstop = fstop
    c.data.dof.aperture_blades = 0
    for f, v in lens_keys or []:
        fk.key(c.data, "lens", f, v)
    shot["cam"] = c
    return c


# ================================================================ render
def freeze_static(moving_prefixes=()):
    """Motion blur is only paid for where it shows: rigid rigs never need deformation blur, and anything whose
    top-level parent is not named with one of moving_prefixes is treated as static."""
    for o in bpy.data.objects:
        o.cycles.use_deform_motion = False
        top = o
        while top.parent is not None:
            top = top.parent
        if not (top.name.startswith(tuple(moving_prefixes)) or o.type in ("CAMERA", "EMPTY")):
            o.cycles.use_motion_blur = False


def setup_cycles(args, res=(1920, 804), fps=24, seed=3):
    """Low-sample path tracing + OIDN, tuned for flicker-free animation on an Apple GPU."""
    global FPS
    FPS = fps
    sc = fk.setup_render(args, res=res, fps=fps)
    sc.render.image_settings.color_depth = "16"
    sc.render.image_settings.compression = 30
    sc.render.use_motion_blur = not (args.no_mblur or args.stills or args.frames)
    sc.render.motion_blur_shutter = 0.5
    if sc.render.engine == "CYCLES":
        cy = sc.cycles
        cy.samples = args.samples or (12 if args.draft else 16)
        cy.use_adaptive_sampling = False
        cy.use_denoising = True
        cy.denoiser = "OPENIMAGEDENOISE"
        cy.denoising_input_passes = "RGB_ALBEDO_NORMAL"
        try:
            cy.denoising_prefilter = "ACCURATE"
            cy.denoising_use_gpu = True
        except Exception:  # noqa: BLE001
            pass
        cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces = 5, 2, 3
        cy.transmission_bounces, cy.volume_bounces, cy.transparent_max_bounces = 4, 0, 8
        cy.sample_clamp_indirect = 4.0
        cy.sample_clamp_direct = 0.0
        cy.caustics_reflective = cy.caustics_refractive = False
        cy.blur_glossy = 1.0
        cy.use_light_tree = True
        cy.volume_step_rate = 4.0
        cy.seed = seed
        cy.use_animated_seed = False        # fixed seed: the residual noise pattern holds still instead of boiling
        cy.filter_width = 1.5
        sc.render.use_persistent_data = False
    return sc


def render_shots(shots, args, env="FILM"):
    """Which mode renders what:
      --stills / --frames  : filmkit path, global samples (16, or 12 with --draft), NO motion blur.
      --draft (whole film) : filmkit path at 25 % size, global samples; per-shot spp and env overrides ignored.
      final (no flag) / --shot NAME : each shot's own 'spp' (default 13) with motion blur; logs s/frame.
    Env overrides for the final path: <env>_SPP, <env>_RANGE=a,b. Stills are therefore slightly cleaner and
    sharper than final frames; judge noise and blur on a <env>_RANGE test frame, not on a still."""
    sc = bpy.context.scene
    if args.stills or args.frames or sc.render.engine != "CYCLES" or args.samples or args.draft:
        return fk.render(shots, args)
    out = os.path.abspath(args.out)
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "film.blend"))
    for sh in shots:
        if args.shot and sh["name"] != args.shot:
            continue
        t0 = time.time()
        sc.cycles.samples = int(os.environ.get(env + "_SPP", sh.get("spp", 13)))
        sc.frame_start, sc.frame_end = sh["start"], sh["end"]
        if os.environ.get(env + "_RANGE"):
            sc.frame_start, sc.frame_end = (int(v) for v in os.environ[env + "_RANGE"].split(","))
        sc.camera = sh["cam"]
        sc.render.filepath = os.path.join(out, "frame_")
        bpy.ops.render.render(animation=True)
        n = sc.frame_end - sc.frame_start + 1
        dt = time.time() - t0
        print("[film] shot %s done: %d frames, %.0f s, %.1f s/frame" % (sh["name"], n, dt, dt / n), flush=True)
