"""TEMPLATE - a 4 s two-shot starter. Copy this folder to films/<name>/ and replace everything marked EDIT.

Beat sheet (24 fps, 96 frames, 1920x804)                                  EDIT: one line per shot
  wait   1-48    a small round creature sits in a cold blue room, looking at a dark lamp.
  light  49-96   it hops to the lamp; the lamp blooms and the room turns warm.

Run from this folder:
  blender -b --factory-startup -P film.py -- --stills --draft --out render/stills
  ../../.claude/skills/blender-film-making/scripts/final.sh "wait light"
Env: FILM_SPP overrides samples, FILM_RANGE=a,b renders part of a shot.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(HERE, "..", "..", ".claude", "skills")
sys.path[:0] = [os.path.join(SK, "blender-film", "scripts"), os.path.join(SK, "blender-film-making", "scripts"), HERE]
import filmkit as fk   # noqa: E402
import cinekit as ck   # noqa: E402
import kit             # noqa: E402

args = ck.parse_args()
SHOTS = [
    {"name": "wait", "start": 1, "end": 48, "key": 30, "spp": 13},
    {"name": "light", "start": 49, "end": 96, "key": 90, "spp": 13},
]
LAST = SHOTS[-1]["end"]
LAMP = Vector((0.8, 0.3, 0.0))

# ---- the performance, as data: every number that moves lives here                       EDIT
HOP = (56, 66, 0.22)                                            # take-off frame, landing frame, height
POS = ck.VTr((1, (-0.3, 0.0, 0.0)), (HOP[0], (-0.3, 0.0, 0.0)), (HOP[1], (0.35, 0.2, 0.0), "lin"))
LOOK = ck.Tr((1, -8), (20, 6), (40, -4), (HOP[1], 10), (80, 24, "back"))     # head pitch, degrees
BLINK = ck.blink(24, 74)
GLOW = lambda f: ck.Tr((70, 0), (74, 0.5, "out"), (76, 0.15), (82, 1.0, "back"))(f)   # noqa: E731  lamp 0..1
WARM = ck.Tr((76, 0), (96, 1))                                  # room mood 0 = cold, 1 = warm


def build_set():
    w = fk.world((0.01, 0.015, 0.03), 1.0)
    floor = kit.mat_simple("floor", (0.20, 0.16, 0.13), 0.6)
    wall = kit.mat_simple("wall", (0.05, 0.09, 0.10), 0.8)
    fk.prim("plane", "floor", (0, 0, 0), (0, 0, 0), 12, floor)
    fk.prim("cube", "wall", (0, 2.2, 1.5), (0, 0, 0), (12, 0.2, 3), wall, size=1.0)
    haze = fk.prim("cube", "haze", (0, 0, 1.5), (0, 0, 0), (8, 6, 3), kit.mat_haze(0.03, (0.6, 0.72, 1.0), 0.5), size=1.0)
    haze.visible_shadow = False
    return w


def build_hero():
    """Rig of empties: animate R['root'] / R['body'] / R['head'], never the meshes."""
    R = {"root": fk.empty("hero_root")}
    R["body"] = fk.empty("hero_body", parent=R["root"])
    skin = kit.mat_simple("skin", (0.75, 0.45, 0.20), 0.55, sss=0.2)
    kit.lathe("hero_torso", [(0.0, 0.0), (0.10, 0.01), (0.15, 0.10), (0.11, 0.22), (0.0, 0.26)], mat=skin, parent=R["body"])
    R["head"] = fk.empty("hero_head", (0, 0, 0.26), parent=R["body"])
    fk.prim("sphere", "hero_skull", (0, 0, 0.09), (0, 0, 0), 1.0, skin, R["head"], r=0.12)
    white = kit.mat_simple("eye", (0.9, 0.9, 0.9), 0.15, coat=1.0)
    pupil = kit.mat_simple("pupil", (0.01, 0.01, 0.01), 0.1, coat=1.0)
    R["lids"] = []
    for sx in (-1, 1):
        fk.prim("sphere", "hero_eye", (0.05 * sx, -0.095, 0.10), (0, 0, 0), 1.0, white, R["head"], r=0.034)
        fk.prim("sphere", "hero_pupil", (0.05 * sx, -0.122, 0.10), (0, 0, 0), (1, 0.4, 1), pupil, R["head"], r=0.018)
        lid = fk.prim("sphere", "hero_lid", (0.05 * sx, -0.097, 0.10), (0, 0, 0), (1, 1, 0.02), skin, R["head"], r=0.036)
        R["lids"].append(lid)
    return R


def build_lamp():
    n = kit.NT("lamp_glass")                       # emission driven by object alpha (see ck.key_alpha)
    oi = n.new("ShaderNodeObjectInfo")
    n.set("Base Color", (1.0, 0.8, 0.5))
    n.set("Emission Color", (1.0, 0.62, 0.18))
    n.set("Emission Strength", n.math("MULTIPLY", oi.outputs["Alpha"], 3.0))
    fk.prim("cyl", "lamp_post", LAMP + Vector((0, 0, 0.2)), (0, 0, 0), 1.0, kit.mat_simple("post", (0.1, 0.1, 0.1), 0.4), r=0.02, d=0.4)
    g = fk.prim("sphere", "lamp_glass", LAMP + Vector((0, 0, 0.48)), (0, 0, 0), 1.0, n.mat, r=0.09)
    ck.glow_only(g)
    lt = fk.light("POINT", "lamp_light", LAMP + Vector((0, -0.12, 0.48)), 0.0, (1.0, 0.66, 0.26), size=0.08)
    return g, lt


def build_lights():
    """Key / fill / rim, cold. One shaft light scatters in the haze; everything else is kept out of it."""
    L = {}
    L["key"] = ck.spot("key", (-3.5, -1.0, 4.0), (0, 0, 0.2), 9000, (0.5, 0.66, 1.0), 22, 0.3, 0.1)     # the shaft
    L["fill"] = ck.area("fill", (1.5, -4.0, 2.5), (0, 0, 0.3), 40, (0.25, 0.42, 1.0), 4.0)
    L["rim"] = ck.area("rim", (0.5, 2.0, 1.6), (0, 0, 0.3), 60, (0.6, 0.75, 1.0), 1.0)
    L["warm"] = ck.area("warm_fill", (0.5, -3.0, 1.6), (0.3, 0, 0.4), 0.0, (1.0, 0.66, 0.34), 3.0)
    ck.no_haze(L["fill"], L["rim"], L["warm"])
    return L


def animate(R, lamp, lamp_light, L):
    cool = [(L[k], L[k].data.energy) for k in ("key", "fill", "rim")]
    ear = ck.Spring(2.2, 0.35)                     # follow-through: the head lags the body
    for f in range(1, LAST + 1):
        u, z, s = ck.hop(f, *HOP)
        p = POS(f)
        ck.keyobj(R["root"], f, loc=(p.x, p.y, z), rot=(0, 0, math.atan2(LAMP.x - p.x, -(LAMP.y - p.y))))      # rig faces -Y; turn it to the lamp
        ck.keyobj(R["body"], f, scale=(1 / math.sqrt(s), 1 / math.sqrt(s), s))         # squash & stretch, volume kept
        ck.keyobj(R["head"], f, rot=(ck.D(ear.step(LOOK(f))), 0, 0))
        for lid in R["lids"]:
            ck.keyobj(lid, f, scale=(1, 1, 0.02 + 0.98 * BLINK(f)))
        g, w = ck.glow_curve(GLOW(f)), WARM(f)        # squared: a half-lit lamp must not look fully on
        ck.key_alpha(lamp, f, g)
        lamp_light.data.energy = 14 * g
        lamp_light.data.keyframe_insert("energy", frame=f)
        L["warm"].data.energy = 120 * w
        L["warm"].data.keyframe_insert("energy", frame=f)
        for o, e in cool:
            o.data.energy = e * (1 - 0.45 * w)
            o.data.keyframe_insert("energy", frame=f)
    for o in list(R.values())[:3] + R["lids"]:
        for path in ("location", "rotation_euler", "scale"):
            fk.interp(o, "LINEAR", path=path)


def build_cameras():
    s = {x["name"]: x for x in SHOTS}
    ck.cam(s["wait"], 40, [(1, (-0.9, -2.4, 0.45)), (48, (-0.8, -2.2, 0.42))], [(1, (0.15, 0.1, 0.3))], 2.8,
           focus=[(1, (-0.3, 0.0, 0.3))])
    ck.cam(s["light"], 55, [(49, (-0.6, -1.9, 0.30)), (96, (-0.35, -1.6, 0.34))], [(49, (0.3, 0.1, 0.3)), (96, (0.5, 0.2, 0.34))], 2.4,
           focus=[(49, (-0.3, 0.0, 0.3)), (70, (0.35, 0.2, 0.3))])
    fk.bind_shots(SHOTS)


def main():
    fk.reset()
    build_set()
    R = build_hero()
    lamp, lamp_light = build_lamp()
    L = build_lights()
    animate(R, lamp, lamp_light, L)
    build_cameras()
    ck.freeze_static(moving_prefixes=("hero_",))
    ck.setup_cycles(args, res=(1920, 804))
    fk.bloom(strength=0.5, threshold=2.5)
    ck.render_shots(SHOTS, args, env="FILM")


main()
