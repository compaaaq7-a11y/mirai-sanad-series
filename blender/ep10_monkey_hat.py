"""سند وميراي: القرد سرق قبعة سند! (شورت 35 ثانية، بلا تعليق صوتي).

نفس مجسّمي سند وميراي v2 وشعر الخصلات والفلتر البرّاق، في الحديقة: شجرة كبيرة لها غصن
فوق الممر، وقرد يخطف القبعة الحمراء، وميراي تبادله القبعة بموزة.

    python blender/ep10_monkey_hat.py --still 1,9,20 --res 540x960 --samples 16 --out build/ep10/stills
    python blender/ep10_monkey_hat.py --frames 1 40 --res 540x960 --samples 16 --out build/ep10/frames
    python blender/ep10_monkey_hat.py --events build/ep10/events.json
"""

import argparse
import json
import math
import random
import sys
from math import cos, radians, sin
from pathlib import Path

import bpy
from mathutils import Euler, Matrix, Vector

HERE = Path(__file__).resolve().parent
FPS = 24
DURATION = 35.0
random.seed(11)


def F(t: float) -> int:
    return int(round(t * FPS)) + 1


# ============================================================ الشخصيتان v2
src = (HERE / "chars_v2.py").read_text(encoding="utf-8")
src = src[: src.index("# ---------------- set:")]
CH = {"__name__": "chars_v2"}
exec(compile(src, "chars_v2.py", "exec"), CH)
# شعر الخصلات المتموّجة (النموذج B الذي اختاره صاحب القناة) بدل الكرات
_hs = (HERE / "hair_styles.py").read_text(encoding="utf-8")
_hs = _hs[_hs.index("HAIR_PARTS ="): _hs.index("def stage():")]
import math as _m, random as _r
from math import cos as _c, sin as _s, radians as _rad
_HS = {"G": CH, "sc": bpy.context.scene, "bpy": bpy, "math": _m, "random": _r, "Vector": Vector, "cos": _c, "sin": _s, "radians": _rad}
exec(compile(_hs, "hair_styles.py", "exec"), _HS)
_HS["style_B"]()

scene = bpy.context.scene
scene.render.fps = FPS
scene.frame_start = 1
scene.frame_end = F(DURATION) - 1

EVENTS: dict = {"steps": [], "giggle": [], "plop": [], "thud": [], "sparkle": [], "clap": [],
                "whoosh": [], "munch": [], "jump": [], "land": [], "swoosh": []}


def lin(h: str):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


_mats: dict = {}


def mat(name, hexc, rough=0.6, emit=0.0, vary=None, bump=None, metal=0.0):
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*lin(hexc), 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*lin(hexc), 1)
        b.inputs["Emission Strength"].default_value = emit
    if vary:
        tex = nt.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = vary[1]
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.35
        ramp.color_ramp.elements[1].position = 0.72
        ramp.color_ramp.elements[0].color = (*lin(hexc), 1)
        ramp.color_ramp.elements[1].color = (*lin(vary[0]), 1)
        nt.links.new(tex.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    if bump:
        tex2 = nt.nodes.new("ShaderNodeTexNoise")
        tex2.inputs["Scale"].default_value = bump[1]
        tex2.inputs["Detail"].default_value = 6
        bn = nt.nodes.new("ShaderNodeBump")
        bn.inputs["Strength"].default_value = bump[0]
        nt.links.new(tex2.outputs["Fac"], bn.inputs["Height"])
        nt.links.new(bn.outputs["Normal"], b.inputs["Normal"])
    _mats[name] = m
    return m


_meshes: dict = {}


def base_mesh(kind):
    if kind in _meshes:
        return _meshes[kind]
    ops = bpy.ops.mesh
    if kind == "sphere":
        ops.primitive_uv_sphere_add(radius=1, segments=32, ring_count=16)
    elif kind == "ball":
        ops.primitive_uv_sphere_add(radius=1, segments=14, ring_count=8)
    elif kind == "ico":
        ops.primitive_ico_sphere_add(radius=1, subdivisions=3)
    elif kind == "cyl":
        ops.primitive_cylinder_add(radius=1, depth=1, vertices=20)
    elif kind == "taper":
        ops.primitive_cone_add(radius1=1, radius2=0.6, depth=1, vertices=20)
    elif kind == "bucket":
        ops.primitive_cone_add(radius1=0.78, radius2=1, depth=1, vertices=28, end_fill_type="NOTHING")
    elif kind == "cube":
        ops.primitive_cube_add(size=1)
    elif kind == "star":
        ops.primitive_cone_add(radius1=1, radius2=0, depth=0.2, vertices=5)
    o = bpy.context.object
    me = o.data
    me.name = kind
    if kind not in ("cube", "star"):
        for p in me.polygons:
            p.use_smooth = True
    if kind == "bucket":
        bm_bottom = o.data
        o.modifiers.new("sol", "SOLIDIFY").thickness = 0.06
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier="sol")
        ops.primitive_cylinder_add(radius=0.78, depth=0.05, vertices=28, location=(0, 0, -0.5))
        bottom = bpy.context.object
        bottom.select_set(True)
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.join()
        me = o.data
        me.name = kind
        for p in me.polygons:
            p.use_smooth = True
        del bm_bottom
    bpy.data.objects.remove(o)
    _meshes[kind] = me
    return me


def link(o):
    scene.collection.objects.link(o)
    return o


def part(kind, name, loc=(0, 0, 0), scale=1.0, m=None, parent=None, rot=(0, 0, 0)):
    me = base_mesh(kind)
    o = link(bpy.data.objects.new(name, me))
    if len(o.material_slots) == 0:
        me.materials.append(None)
    o.material_slots[0].link = "OBJECT"
    o.material_slots[0].material = m
    o.parent = parent
    o.location = loc
    o.scale = scale if isinstance(scale, (tuple, list)) else (scale,) * 3
    o.rotation_euler = [radians(a) for a in rot]
    return o


def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    o = link(bpy.data.objects.new(name, None))
    o.empty_display_size = 0.1
    o.parent = parent
    o.location = loc
    o.rotation_euler = [radians(a) for a in rot]
    return o


def rod(name, p0, p1, r, m, parent=None, kind="cyl"):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    o = part(kind, name, (p0 + p1) / 2, (r, r, d.length), m, parent)
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return o


def K(o, t, loc=None, rx=None, ry=None, rz=None, s=None, interp=None):
    """مفتاح حركة عند الثانية t (الزوايا بالدرجات)."""
    f = F(t)
    if loc is not None:
        o.location = loc
        o.keyframe_insert("location", frame=f)
    for i, v in enumerate((rx, ry, rz)):
        if v is not None:
            o.rotation_euler[i] = radians(v)
            o.keyframe_insert("rotation_euler", index=i, frame=f)
    if s is not None:
        o.scale = s if isinstance(s, (tuple, list)) else (s,) * 3
        o.keyframe_insert("scale", frame=f)


def heading(p_from, p_to):
    """زاوية الدوران حول Z ليواجه الجسم (المصمَّم نحو -Y) النقطة p_to."""
    return math.degrees(math.atan2(p_to[0] - p_from[0], -(p_to[1] - p_from[1])))


def frange(a, b, step):
    t = a
    while t < b - 1e-6:
        yield t
        t += step


# ============================================================ المواد
GRASS = mat("grass", "#5DB84A", 0.85, vary=("#82CC55", 0.5))
BLADES = mat("blades", "#66C24F", 0.6, vary=("#8ED85E", 2))
STONE = mat("stone", "#CFC7BA", 0.8, vary=("#B8AFA2", 4), bump=(0.25, 30))
KERB = mat("kerb", "#B3AA9C", 0.8, bump=(0.2, 20))
CONCRETE = mat("pit", "#4A4842", 0.9, bump=(0.3, 25))
IRON = mat("iron", "#3B3F45", 0.45, metal=0.6, bump=(0.15, 40))
WATER = mat("water", "#2F6E8A", 0.08)
BARK = mat("bark", "#7A4B2A", 0.85, vary=("#5C3820", 12), bump=(0.4, 18))
LEAF = mat("leaves", "#4FAE45", 0.65, vary=("#7ACB4C", 3), bump=(0.5, 14))
STICK = mat("stick", "#8A5A33", 0.85, vary=("#6B4426", 20), bump=(0.4, 40))
BUCKET = mat("bucket", "#E8453C", 0.35)
HANDLE = mat("handle", "#F6D24B", 0.4)
ROPE = mat("rope", "#E9DDC2", 0.9)
CLOUD = mat("cloud", "#FFFFFF", 0.9, emit=0.15)
HILL = mat("hill", "#7CC45A", 0.9, vary=("#9AD36B", 0.2))
DUCK_W = mat("duck_white", "#FBF6EC", 0.55)
DUCK_Y = mat("duckling", "#FFD84A", 0.65, vary=("#FFE68A", 9))
DUCK_BILL = mat("bill", "#FF9A1F", 0.4)
DUCK_EYE = mat("duck_eye", "#120A05", 0.15)
SHINE = mat("shine", "#FFFFFF", 0.1, emit=3.0)
SPARK = mat("spark", "#FFD95A", 0.3, emit=6.0)
PETALS = [mat(f"petal{i}", c, 0.5) for i, c in enumerate(["#FF6FA3", "#FFFFFF", "#B98CFF", "#FF8A3D"])]
FLOWER_C = mat("flower_center", "#FFD23F", 0.5)
BENCH = mat("bench", "#C98B4E", 0.7, vary=("#A86F3A", 14))

# ============================================================ مواد خاصة بالحلقة
FUR = mat("fur", "#7A4A2B", 0.8, vary=("#5E3820", 30), bump=(0.25, 60))
MFACE = mat("monkey_face", "#F1C79E", 0.6)
DARK = mat("dark", "#1A0E07", 0.2)
MOUTH = mat("monkey_mouth", "#8E2B2B", 0.5)
CAP_RED = mat("cap_red", "#E43B32", 0.45)
CAP_WHITE = mat("cap_white", "#FFFFFF", 0.5)
CAP_IN = mat("cap_inside", "#7E1C18", 0.8)
BANANA = mat("banana", "#FFD93B", 0.45, vary=("#F7C928", 6))
BANANA_TIP = mat("banana_tip", "#5B3A1E", 0.6)
PEEL_IN = mat("peel_inside", "#FFF3B8", 0.6)

# ============================================================ الحديقة: ممر وشجرة كبيرة لها غصن فوق الممر
PATH_Y = (-1.1, 1.1)


def slab(name, x0, x1, y0, y1, z0, z1, m):
    return part("cube", name, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), m)


for side, (y0, y1) in (("back", (PATH_Y[1], 14)), ("front", (-10, PATH_Y[0]))):
    bpy.ops.mesh.primitive_plane_add(size=1)
    g = bpy.context.object
    g.name = f"lawn_{side}"
    g.scale = (30, y1 - y0, 1)
    g.location = (0, (y0 + y1) / 2, 0)
    bpy.ops.object.transform_apply(scale=True)
    g.data.materials.append(GRASS)
    g.data.materials.append(BLADES)
    g.modifiers.new("grass", "PARTICLE_SYSTEM")
    ps = g.particle_systems[0].settings
    ps.type = "HAIR"
    ps.count = 14000 if side == "back" else 9000
    ps.hair_length = 0.09
    ps.material_slot = "blades"
    ps.root_radius = 1.0
    ps.tip_radius = 0.0
    ps.radius_scale = 0.012
    ps.child_type = "INTERPOLATED"
    ps.rendered_child_count = 3
    ps.child_percent = 2
bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, -0.004))
bpy.context.object.data.materials.append(GRASS)
slab("path", -16, 16, PATH_Y[0], PATH_Y[1], -0.05, 0.03, STONE)
for i, y in enumerate(PATH_Y):
    slab(f"kerb{i}", -16, 16, y - 0.06, y + 0.06, -0.05, 0.07, KERB)
for i in range(-16, 17):
    x = i * 0.95 + 0.3
    slab(f"joint{i}", x - 0.012, x + 0.012, PATH_Y[0] + 0.06, PATH_Y[1] - 0.06, 0.03, 0.034, KERB)

# شجرة القرد: جذع خلف الممر وغصن طويل يمتد فوقه نحو الكاميرا
TRUNK = Vector((-0.1, 2.7, 0))
BR_Z = 2.6                       # ارتفاع محور الغصن
B = Vector((-0.1, 0.5, BR_Z + 0.09))   # مقعد القرد فوق الغصن
part("taper", "trunk", (TRUNK.x, TRUNK.y, 1.9), (0.34, 0.34, 3.8), BARK)
for i, (dx, dy, r) in enumerate(((0.35, 0.1, 0.16), (-0.3, 0.15, 0.14), (0.05, -0.32, 0.15))):
    rod(f"root{i}", (TRUNK.x, TRUNK.y, 0.25), (TRUNK.x + dx * 2, TRUNK.y + dy * 2, 0.0), r, BARK, kind="taper")
rod("branch", (TRUNK.x, TRUNK.y, BR_Z - 0.25), (TRUNK.x, 0.0, BR_Z + 0.05), 0.11, BARK, kind="taper")
rod("branch_twig", (TRUNK.x, 1.5, BR_Z), (TRUNK.x + 0.55, 1.2, BR_Z + 0.4), 0.04, BARK)
part("ico", "twig_leaves", (TRUNK.x + 0.65, 1.15, BR_Z + 0.5), (0.32, 0.3, 0.26), LEAF)
for i, (dx, dy, dz, rr) in enumerate([(0, 0, 4.4, 1.5), (1.1, 0.2, 4.0, 1.1), (-1.1, 0.1, 4.1, 1.15),
                                      (0.3, 0.4, 5.2, 1.0), (-0.5, -0.6, 3.9, 0.9), (0.7, -0.7, 3.8, 0.8)]):
    part("ico", f"crown{i}", (TRUNK.x + dx, TRUNK.y + dy + 0.3, dz + 0.5), (rr, rr * 0.95, rr * 0.85), LEAF)


def tree(name, p, h=3.0, r=1.1):
    part("taper", f"{name}_trunk", (p.x, p.y, h / 2), (0.26, 0.26, h), BARK)
    for i, (dx, dy, dz, rr) in enumerate([(0, 0, h + 0.6, r * 1.15), (0.8, 0.2, h + 0.2, r * 0.85),
                                          (-0.8, 0.1, h + 0.3, r * 0.9), (0.2, 0.5, h + 1.2, r * 0.8),
                                          (-0.4, -0.4, h + 0.1, r * 0.75)]):
        part("ico", f"{name}_leaf{i}", (p.x + dx, p.y + dy, dz), (rr, rr * 0.95, rr * 0.85), LEAF)


tree("tree_b1", Vector((-6.0, 5.0, 0)), 2.6, 1.0)
tree("tree_b2", Vector((6.5, 5.5, 0)), 3.2, 1.2)
for i, x in enumerate((3.0, 4.8)):
    slab(f"bench_leg{i}", x - 0.06, x + 0.06, 2.0, 2.5, 0, 0.45, IRON)
for j in range(3):
    slab(f"bench_seat{j}", 2.85, 4.95, 2.0 + j * 0.17, 2.14 + j * 0.17, 0.45, 0.5, BENCH)
for j in range(2):
    slab(f"bench_back{j}", 2.85, 4.95, 2.52, 2.56, 0.62 + j * 0.2, 0.74 + j * 0.2, BENCH)
for i, (x, y, r) in enumerate([(-14, 40, 14), (6, 45, 16), (24, 38, 12), (-30, 35, 10)]):
    part("sphere", f"hill{i}", (x, y, -r * 0.55), (r * 1.6, r, r), HILL)
for i, (x, z) in enumerate([(-6, 9), (3, 10.5), (9, 8.5), (-1, 12)]):
    for j in range(5):
        r = random.uniform(0.9, 1.6)
        part("ball", f"cloud{i}_{j}", (x + j * 1.1 - 2.2, 32, z + random.uniform(-0.4, 0.5)), (r, r * 0.7, r * 0.8), CLOUD)
for i in range(12):
    x = -9 + i * 1.6 + random.uniform(-0.3, 0.3)
    for j in range(3):
        r = random.uniform(0.35, 0.55)
        part("ico", f"bush{i}_{j}", (x + random.uniform(-0.3, 0.3), 7.2 + random.uniform(-0.3, 0.3), r * 0.8), (r, r, r * 0.9), LEAF)
n = 0
while n < 70:
    x, y = random.uniform(-9, 9), random.uniform(1.4, 6.5)
    if -1.4 < x < 1.2 and 1.4 < y < 4.0:
        continue
    pm = random.choice(PETALS)
    h = random.uniform(0.1, 0.18)
    rod(f"stem{n}", (x, y, 0), (x, y, h), 0.01, LEAF)
    part("ball", f"fc{n}", (x, y, h), (0.03, 0.03, 0.022), FLOWER_C)
    for k in range(5):
        a = k * 2 * math.pi / 5
        part("ball", f"fp{n}_{k}", (x + 0.05 * cos(a), y + 0.05 * sin(a), h - 0.005), (0.04, 0.04, 0.012), pm, rot=(0, 0, math.degrees(a)))
    n += 1

# ============================================================ تركيب مفاصل v2
HEAD_KEYS = ("_head", "_ear", "_eyeW", "_iris", "_pupil", "_hl", "_brow", "_cheek", "_lash", "_earring",
             "_nose", "_smile", "_hairCap", "_curl", "_fringe", "_bang", "_tail", "_bead")


def rig(who, cx):
    """مفاصل صلبة: جذع وعنق وكتفان ووركان. الجذر في منتصف القدمين، والوجه نحو -Y."""
    root = empty(f"{who}_root", (0, 0, 0))
    spine = empty(f"{who}_spine", (cx, 0, 0.58), root)
    neck = empty(f"{who}_neck_pivot", (0, 0, 1.2 - 0.58), spine)
    arms = [empty(f"{who}_shoulder{s}", (s * 0.29, 0, 1.07 - 0.58), spine) for s in (-1, 1)]
    legs = [empty(f"{who}_hip{s}", (cx + s * 0.12, 0, 0.55), root) for s in (-1, 1)]
    bpy.context.view_layer.update()
    for o in [o for o in bpy.data.objects if o.get("who") == who and o.type in ("MESH", "CURVE")]:
        nm = o.name
        tgt = neck if any(kk in nm for kk in HEAD_KEYS) and "teddy" not in nm else spine
        for i, s in enumerate((-1, 1)):
            if nm in (f"{who}_arm{s}", f"{who}_hand{s}"):
                tgt = arms[i]
            if nm in (f"{who}_leg{s}", f"{who}_shoe{s}"):
                tgt = legs[i]
        mw = o.matrix_world.copy()
        o.parent = tgt
        o.matrix_world = mw
    for e in (spine, *legs):
        e.location.x -= cx
    bpy.context.view_layer.update()
    return {"root": root, "spine": spine, "head": neck, "arms": arms, "legs": legs, "name": who,
            "hands": [bpy.data.objects[f"{who}_hand{s}"] for s in (-1, 1)]}


SANAD = rig("Sanad", -0.68)
MIRAI = rig("Mirai", 0.68)
KIDS = (SANAD, MIRAI)


def place(k, t, p, rz):
    K(k["root"], t, loc=(p[0], p[1], p[2] if len(p) > 2 else 0), rz=rz)


def face(k, t, p, target, z=0.0):
    place(k, t, (p[0], p[1], z), heading(p, target))


def pose(k, t, spine=None, head=None, a=None, b=None, la=None, lb=None):
    """spine/head: (rx, ry, rz). a/b: الذراع -x/+x (rx, ry)، rx سالبة = إلى الأمام. la/lb: الساقان rx."""
    if spine is not None:
        K(k["spine"], t, rx=spine[0], ry=spine[1], rz=spine[2])
    if head is not None:
        K(k["head"], t, rx=head[0], ry=head[1], rz=head[2])
    for arm, v in ((k["arms"][0], a), (k["arms"][1], b)):
        if v is not None:
            K(arm, t, rx=v[0], ry=v[1])
    for leg, v in ((k["legs"][0], la), (k["legs"][1], lb)):
        if v is not None:
            K(leg, t, rx=v)


def rest(k, t):
    pose(k, t, spine=(0, 0, 0), head=(0, 0, 0), a=(0, 0), b=(0, 0), la=0, lb=0)


def walk(k, t0, t1, pts, step=0.36, lift=0.07, swing=28, arm=24, arms=True):
    """مشي/ركض عبر نقاط مع قفزة خفيفة في كل خطوة وتأرجح الذراعين والساقين."""
    segs = [(Vector((*pts[i], 0)), Vector((*pts[i + 1], 0))) for i in range(len(pts) - 1)]
    total = sum((b - a).length for a, b in segs)
    pose(k, t0 - 0.05, la=0, lb=0)      # تثبيت الساقين قبل المشي (لا تنفرجان ببطء)
    if arms:
        pose(k, t0 - 0.05, a=(0, 0), b=(0, 0))
    n = max(2, int(round((t1 - t0) / step)))
    for i in range(n + 1):
        u = i / n
        t = t0 + (t1 - t0) * u
        d = total * u
        for a, b in segs:
            L = (b - a).length
            if d <= L + 1e-6 or (a, b) == segs[-1]:
                p = a + (b - a) * (d / L if L else 0)
                rz = heading(a, b)
                break
            d -= L
        place(k, t, (p.x, p.y, 0 if i % 2 == 0 or i == n else lift), rz)
        sgn = 0 if i == n else (1 if i % 2 else -1)
        pose(k, t, la=swing * sgn, lb=-swing * sgn)
        if arms:
            pose(k, t, a=(-arm * sgn, 0), b=(arm * sgn, 0))
        if i > 0:
            EVENTS["steps"].append(round(t, 3))


def blink(k, t):
    for s in (-1, 1):
        for nm in (f"{k['name']}_eyeW{s}", f"{k['name']}_iris{s}", f"{k['name']}_pupil{s}", f"{k['name']}_hl{s}"):
            o = bpy.data.objects[nm]
            sc = o.scale.copy()
            for tt, f in ((t - 0.06, 1), (t, 0.1), (t + 0.08, 1)):
                o.scale = (sc.x, sc.y, sc.z * f)
                o.keyframe_insert("scale", frame=F(tt))
            o.scale = sc


from mathutils import Euler

# ============================================================ القرد (مجسّم أصلي مبسّط، الوجه نحو -Y)
MK_SEAT_Z = BR_Z + 0.08      # جلوس فوق الغصن
MK_LIE_Z = MK_SEAT_Z + 0.19  # مستلقٍ على بطنه فوق الغصن
MK_GROUND_Z = 0.24


def monkey(name="monkey"):
    root = empty(name, (0, 0, 0))
    body = empty(f"{name}_body", (0, 0, 0), root)
    part("sphere", f"{name}_torso", (0, 0, 0.27), (0.21, 0.18, 0.26), FUR, body)
    part("sphere", f"{name}_belly", (0, -0.1, 0.25), (0.14, 0.1, 0.17), MFACE, body)
    head = empty(f"{name}_headpivot", (0, 0, 0.5), body)
    part("sphere", f"{name}_head", (0, 0, 0.17), (0.23, 0.21, 0.21), FUR, head)
    part("sphere", f"{name}_mask", (0, -0.1, 0.16), (0.17, 0.13, 0.15), MFACE, head)
    part("sphere", f"{name}_muzzle", (0, -0.2, 0.08), (0.12, 0.09, 0.08), MFACE, head)
    mouth = part("sphere", f"{name}_mouth", (0, -0.282, 0.06), (0.055, 0.012, 0.012), MOUTH, head)
    eyes = []
    for sx in (-1, 1):
        part("ball", f"{name}_nostril{sx}", (0.025 * sx, -0.285, 0.105), 0.012, DARK, head)
        ew = part("sphere", f"{name}_eyeW{sx}", (0.075 * sx, -0.205, 0.21), (0.05, 0.03, 0.055), CAP_WHITE, head)
        ep = part("sphere", f"{name}_pupil{sx}", (0.075 * sx, -0.232, 0.205), (0.03, 0.012, 0.035), DARK, head)
        part("ball", f"{name}_shine{sx}", (0.083 * sx, -0.245, 0.222), 0.009, SHINE, head)
        part("sphere", f"{name}_brow{sx}", (0.075 * sx, -0.2, 0.285), (0.05, 0.015, 0.012), FUR, head, rot=(0, -12 * sx, 0))
        part("sphere", f"{name}_ear{sx}", (0.245 * sx, 0.0, 0.18), (0.05, 0.08, 0.09), FUR, head)
        part("sphere", f"{name}_earIn{sx}", (0.255 * sx, -0.02, 0.18), (0.03, 0.05, 0.06), MFACE, head)
        eyes += [ew, ep]
    for i, (dx, dz) in enumerate(((0, 0.38), (0.05, 0.36), (-0.05, 0.36))):
        part("sphere", f"{name}_tuft{i}", (dx, 0.0, dz), (0.045, 0.045, 0.06), FUR, head, rot=(0, dx * 300, 0))
    arms, hands = [], []
    for sx in (-1, 1):
        sh = empty(f"{name}_sh{sx}", (0.19 * sx, 0, 0.43), body)
        rod(f"{name}_arm{sx}", (0, 0, 0), (0, 0, -0.5), 0.045, FUR, sh)
        hands.append(part("sphere", f"{name}_hand{sx}", (0, 0, -0.54), (0.06, 0.05, 0.065), MFACE, sh))
        arms.append(sh)
    legs = []
    for sx in (-1, 1):
        hp = empty(f"{name}_hip{sx}", (0.11 * sx, -0.02, 0.1), root)
        rod(f"{name}_leg{sx}", (0, 0, 0), (0, -0.03, -0.27), 0.05, FUR, hp)
        part("sphere", f"{name}_foot{sx}", (0, -0.08, -0.3), (0.06, 0.1, 0.04), MFACE, hp)
        legs.append(hp)
    tail, prev = [], empty(f"{name}_tail0", (0, 0.16, 0.1), body, rot=(-70, 0, 0))
    tail.append(prev)
    for i in range(1, 9):
        rod(f"{name}_tailseg{i}", (0, 0, 0), (0, 0, 0.1), 0.03 - 0.002 * i, FUR, prev)
        e = empty(f"{name}_tail{i}", (0, 0, 0.1), prev, rot=(-14 - 4 * i, 0, 0))
        tail.append(e)
        prev = e
    return {"root": root, "body": body, "head": head, "mouth": mouth, "eyes": eyes, "arms": arms,
            "hands": hands, "legs": legs, "tail": tail}


MK = monkey()


def mk_at(t, loc, rx=0, ry=0, rz=0):
    K(MK["root"], t, loc=loc, rx=rx, ry=ry, rz=rz)


def mk_pose(t, body=None, head=None, a=None, b=None, la=None, lb=None, mouth=None):
    if body is not None:
        K(MK["body"], t, rx=body[0], ry=body[1], rz=body[2])
    if head is not None:
        K(MK["head"], t, rx=head[0], ry=head[1], rz=head[2])
    for arm, v in ((MK["arms"][0], a), (MK["arms"][1], b)):
        if v is not None:
            K(arm, t, rx=v[0], ry=v[1])
    for leg, v in ((MK["legs"][0], la), (MK["legs"][1], lb)):
        if v is not None:
            K(leg, t, rx=v)
    if mouth is not None:
        K(MK["mouth"], t, s=(0.055, 0.012, 0.012 + 0.05 * mouth))


def mk_lie(t, reach=True):
    """مستلقٍ على بطنه فوق الغصن ويده اليمنى تتدلّى نحو قبعة سند."""
    mk_at(t, (B.x, B.y, MK_LIE_Z))
    mk_pose(t, body=(90, 0, 0), head=(-55, 0, 0), a=(-55, 0), b=(-90 if reach else -20, 0), la=0, lb=0, mouth=0.2)


def mk_sit(t, rz=0):
    mk_at(t, (B.x, B.y, MK_SEAT_Z), rz=rz)
    mk_pose(t, body=(0, 0, 0), head=(0, 0, 0), la=-25, lb=-25)


def giggle(t, dur=1.4, arms=True):
    """ضحكة القرد الساخرة: يهتزّ ويفتح فمه ويرمي رأسه للخلف."""
    EVENTS["giggle"].append(round(t, 3))
    for i, tt in enumerate(frange(t, t + dur, 0.14)):
        sg = 1 if i % 2 else -1
        mk_pose(tt, body=(-6, 7 * sg, 0), head=(-18, 0, 6 * sg), mouth=1.0 if i % 2 else 0.6)
        if arms:
            mk_pose(tt, a=(-40, 18), b=(-40, -18))
    mk_pose(t + dur + 0.05, body=(0, 0, 0), head=(0, 0, 0), mouth=0.2)
    if arms:
        mk_pose(t + dur + 0.05, a=(0, 0), b=(0, 0))


def mk_hop(t0, t1, p0, p1, z=MK_GROUND_Z, h=0.16, step=0.2, rz=None):
    rz = heading(p0, p1) if rz is None else rz
    n = max(2, int(round((t1 - t0) / step)))
    for i in range(n + 1):
        u = i / n
        tt = t0 + (t1 - t0) * u
        up = (i % 2 == 1) and i < n
        mk_at(tt, (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, z + (h if up else 0)), rz=rz)
        mk_pose(tt, body=(18, 0, 0), a=(-35 if up else 10, 0), b=(-35 if up else 10, 0), la=-30 if up else 0, lb=-30 if up else 0)
        if not up and i > 0:
            EVENTS["steps"].append(round(tt, 3))
    return rz


def mk_blink(t):
    for o in MK["eyes"]:
        sc = o.scale.copy()
        for tt, f in ((t - 0.06, 1), (t, 0.1), (t + 0.08, 1)):
            o.scale = (sc.x, sc.y, sc.z * f)
            o.keyframe_insert("scale", frame=F(tt))
        o.scale = sc


for i, tt in enumerate(frange(0, DURATION + 0.1, 0.55)):          # الذيل يتمايل دائماً
    for j, e in enumerate(MK["tail"][1:]):
        K(e, tt, rx=-14 - 4 * (j + 1), ry=9 * sin(i * 1.3 + j * 0.6))
for tt in (3.0, 9.5, 15.0, 18.5, 26.0, 31.5):
    mk_blink(tt)

# ============================================================ القبعة والموزة والقشرة والنجمة
_hemi = None


def hemisphere():
    global _hemi
    if _hemi is None:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=40, ring_count=20)
        o = bpy.context.object
        import bmesh as _bmesh
        bm = _bmesh.new()
        bm.from_mesh(o.data)
        _bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.02], context="VERTS")
        bm.to_mesh(o.data)
        bm.free()
        for p in o.data.polygons:
            p.use_smooth = True
        sol = o.modifiers.new("sol", "SOLIDIFY")
        sol.thickness = 0.03
        sol.material_offset = 1          # الوجه الداخلي بلون أغمق ليظهر التجويف
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier="sol")
        _hemi = o.data
        bpy.data.objects.remove(o)
    return _hemi


cap = empty("cap")
_dome = link(bpy.data.objects.new("cap_dome", hemisphere()))
_dome.data.materials.append(CAP_RED)
_dome.data.materials.append(CAP_IN)
_dome.parent = cap
_dome.scale = (0.6, 0.58, 0.42)
part("cyl", "cap_brim", (0, -0.5, 0.0), (0.34, 0.3, 0.03), CAP_RED, cap, rot=(6, 0, 0))
part("ball", "cap_button", (0, 0, 0.42), 0.05, CAP_WHITE, cap)
part("sphere", "cap_logo", (0, -0.5, 0.2), (0.11, 0.03, 0.11), CAP_WHITE, cap, rot=(-25, 0, 0))
part("star", "cap_logo_star", (0, -0.53, 0.205), 0.07, CAP_RED, cap, rot=(65, 0, 0))
bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.035, major_segments=48, minor_segments=10)
_band = bpy.context.object
_band.name = "cap_band"
for _p in _band.data.polygons:
    _p.use_smooth = True
_band.data.materials.append(CAP_WHITE)
_band.parent = cap
_band.location = (0, 0, 0.02)
_band.scale = (0.6, 0.58, 0.6)       # حلقة مفتوحة: القبعة مجوّفة من الأسفل

banana = empty("banana")
R_B = 0.17
for i in range(9):
    u = i / 8
    a = radians(-55 + 110 * u)
    r = 0.04 * (1 - 0.55 * abs(u - 0.5) * 2) + 0.008
    part("ball", f"banana{i}", (R_B * sin(a), 0, R_B * (1 - cos(a))), (r, r, r), BANANA, banana)
part("ball", "banana_tip", (R_B * sin(radians(57)), 0, R_B * (1 - cos(radians(57)))), 0.014, BANANA_TIP, banana)
rod("banana_stem", (R_B * sin(radians(-55)), 0, R_B * (1 - cos(radians(-55)))),
    (R_B * sin(radians(-68)), 0, R_B * (1 - cos(radians(-68))) + 0.02), 0.012, BANANA_TIP, banana)

peel = empty("peel")
for k in range(4):
    a = k * 90 + 45
    part("sphere", f"peel{k}", (0.05 * cos(radians(a)), 0.05 * sin(radians(a)), -0.06), (0.03, 0.012, 0.09), BANANA, peel,
         rot=(35 * sin(radians(a)), -35 * cos(radians(a)), a))
    part("sphere", f"peelIn{k}", (0.045 * cos(radians(a)), 0.045 * sin(radians(a)), -0.055), (0.024, 0.008, 0.075), PEEL_IN, peel,
         rot=(35 * sin(radians(a)), -35 * cos(radians(a)), a))
rod("peel_stem", (0, 0, -0.01), (0, 0, 0.05), 0.014, BANANA_TIP, peel)

idea = empty("idea_star", (0, 0, 0))
part("star", "idea_star_mesh", (0, 0, 0), 0.12, SPARK, idea, rot=(90, 0, 0))
idea.scale = (0.001,) * 3
sparks = [part("star", f"spark{i}", (0, 0, 0), 0.0001, SPARK, rot=(90, 0, i * 36)) for i in range(10)]


def pop_sparks(t, center, radius=0.6):
    EVENTS["sparkle"].append(round(t, 3))
    for i, sp in enumerate(sparks):
        a = i * 2 * math.pi / len(sparks)
        K(sp, t - 0.01, loc=center, s=0.0001)
        K(sp, t, loc=center, s=0.08)
        K(sp, t + 0.45, loc=(center[0] + radius * cos(a), center[1] - 0.2, center[2] + radius * sin(a)), s=0.06)
        K(sp, t + 0.75, s=0.0001)


# ============================================================ الحمل: من يمسك القبعة/الموزة/القشرة في كل لحظة
CARRY: dict = {}


def carry(obj, t0, holder, off=(0, 0, 0), rot=(0, 0, 0), s=1.0, blend=0.0, arc=0.0, yaw_of=None):
    """من الثانية t0 يتبع obj «الحامل» (جسم أو نقطة ثابتة)؛ blend: انتقال ناعم بقوس arc.
    yaw_of: إن أُعطي، يُؤخذ موضع الحامل فقط ويُوجَّه الجسم باتجاه جسم الشخصية (لا بزاوية الذراع)."""
    m = Matrix.Translation(Vector(off)) @ Euler([radians(v) for v in rot]).to_matrix().to_4x4()
    CARRY.setdefault(obj, []).append((t0, (holder, yaw_of), m, s, blend, arc))


def hold_cap(t0, who, hand, s=1.0, blend=0.0):
    """إمساك القبعة من طرف الحافة: الفتحة نحو الأمام فيظهر تجويفها، والقبة إلى الخلف."""
    rot = (-20, 0, 0)
    tip = Euler([radians(v) for v in rot]).to_matrix() @ Vector((0, -0.78, 0.02))
    carry(cap, t0, who["hands"][hand], tuple(-tip * s + Vector((0, -0.04, -0.03))), rot, s=s, blend=blend,
          yaw_of=who["root"])


def holder_matrix(seg, t):
    _, (holder, yaw_of), m, s, _, _ = seg
    sv = s(t) if callable(s) else s
    if isinstance(holder, (tuple, list, Vector)):
        base = Matrix.Translation(Vector(holder))
    elif yaw_of is not None:
        yaw = yaw_of.matrix_world.to_euler().z
        base = Matrix.Translation(holder.matrix_world.translation) @ Matrix.Rotation(yaw, 4, "Z")
    else:
        loc, q, _ = holder.matrix_world.decompose()
        base = Matrix.Translation(loc) @ q.to_matrix().to_4x4()
    return base @ m, sv


# ============================================================ القصة (35 ثانية)
S, M = SANAD, MIRAI
S0 = (B.x, B.y - 0.45)          # تحت يد القرد مباشرة
J = (-0.1, -0.45)                # مكان القفز أمام طرف الغصن
TS = (0.42, TRUNK.y)             # بجانب الجذع للتسلّق
S_FALL = (0.95, TRUNK.y)
S1 = (-1.65, 0.0)
M_IN = (7.5, -0.3)
M1 = (1.15, -0.1)
MK_G = (0.4, -0.1)                # قريب من ميراي لتلتقي الأيدي
TB = (TRUNK.x, TRUNK.y - 0.58)    # أسفل الجذع من الأمام
M2 = (-0.15, -0.05)
S3, M3 = (-1.1, -0.4), (0.45, -0.4)
M_OUT = (3.6, -0.6)


def look_up(k, t, amt=30):
    pose(k, t, head=(-amt, 0, 0))


# البداية: سند تحت الغصن والقبعة على رأسه، والقرد مستلقٍ فوقه يمدّ يده
face(S, 0, S0, (S0[0], S0[1] - 1))
rest(S, 0)
place(M, 0, M_IN, 90)
rest(M, 0)
mk_lie(0)
carry(cap, 0, S["head"], (0, -0.02, 0.72))
carry(banana, 0, M["hands"][1], (0, -0.04, -0.05), (0, 0, 90))
carry(peel, 0, (0, 0, -5), s=0.001)

# 0–2: الخطّاف — يد القرد تخطف القبعة!
mk_pose(0.45, b=(-92, 0), mouth=0.3)
hold_cap(0.5, MK, 1, s=0.62, blend=0.08)
EVENTS["swoosh"].append(0.5)
mk_pose(0.95, b=(-15, 0), head=(-40, 0, 0))
mk_lie(1.0, reach=False)
mk_at(1.5, (B.x, B.y, MK_SEAT_Z))
mk_pose(1.5, body=(0, 0, 0), head=(0, 0, 0), a=(0, 0), b=(-165, -10), la=-25, lb=-25)
carry(cap, 1.75, MK["head"], (0, -0.02, 0.33), s=0.52, blend=0.25)
mk_pose(1.95, b=(0, 0))
giggle(2.0, 1.3)
pose(S, 0.5, a=(0, 0), b=(0, 0))
pose(S, 0.8, a=(-150, 10), b=(-150, -10))          # يتحسّس رأسه
pose(S, 1.4, a=(-150, 10), b=(-150, -10), head=(0, 0, 0))
look_up(S, 1.8, 35)
pose(S, 2.2, spine=(-8, 0, 0), a=(-40, 35), b=(-40, -35))
blink(S, 2.6)
pose(S, 3.3, spine=(0, 0, 0), a=(-20, 25), b=(-20, -25))
giggle(3.4, 0.8, arms=False)
mk_pose(4.3, body=(0, 0, 0), head=(0, 0, 0), a=(0, 0), b=(0, 0))

# 4–9: سند يقفز ثلاث مرات ليستردّها، والقرد يغيظه
walk(S, 3.8, 4.45, [S0, J], step=0.3)
face(S, 4.5, J, (B.x, B.y))
rest(S, 4.5)
rz_j = heading(J, (B.x, B.y))
for i, t in enumerate((4.8, 6.0, 7.2)):
    place(S, t, (J[0], J[1], 0), rz_j)
    pose(S, t, spine=(12, 0, 0), a=(-20, 0), b=(-20, 0), la=-20, lb=-20)
    EVENTS["jump"].append(round(t + 0.05, 3))
    place(S, t + 0.25, (J[0], J[1], 0.45), rz_j)
    pose(S, t + 0.25, spine=(-6, 0, 0), head=(-30, 0, 0), a=(-175, 0), b=(-170, 0), la=0, lb=0)
    place(S, t + 0.5, (J[0], J[1], 0), rz_j)
    pose(S, t + 0.5, spine=(10, 0, 0), a=(-30, 0), b=(-30, 0), la=-15, lb=-15)
    EVENTS["land"].append(round(t + 0.5, 3))
    pose(S, t + 0.75, spine=(0, 0, 0), head=(-25, 0, 0), a=(0, 0), b=(0, 0), la=0, lb=0)
    mk_pose(t + 0.15, body=(0, 0, 0))
    mk_pose(t + 0.3, body=(22, 0, 0), head=(10, 0, 0), b=(-60, 20), mouth=0.8)   # ينحني ويلوّح بيده
    mk_pose(t + 0.55, body=(0, 0, 0), head=(0, 0, 0), b=(0, 0), mouth=0.2)
giggle(5.3, 0.7)
giggle(7.75, 1.0)
pose(S, 8.3, spine=(18, 0, 0), head=(10, 0, 0), a=(-10, 25), b=(-10, -25))       # يضرب الأرض بقدمه غاضباً
pose(S, 8.45, la=-25)
pose(S, 8.6, la=0)
EVENTS["thud"].append(8.6)

# 9–13: يحاول تسلّق الجذع… فينزلق ويقع
rest(S, 8.9)
walk(S, 9.0, 10.0, [J, (0.6, 1.2), TS], step=0.3)
rz_t = heading(TS, (TRUNK.x, TRUNK.y))
face(S, 10.05, TS, (TRUNK.x, TRUNK.y))
for i, (t, z) in enumerate(((10.2, 0.0), (10.5, 0.12), (10.8, 0.2), (11.1, 0.28))):
    place(S, t, (TS[0], TS[1], z), rz_t)
    sg = 1 if i % 2 else -1
    pose(S, t, spine=(8, 0, 0), head=(-25, 0, 0), a=(-160 + 15 * sg, 0), b=(-160 - 15 * sg, 0), la=-40 * (i % 2), lb=-40 * (1 - i % 2))
EVENTS["swoosh"].append(11.3)
place(S, 11.45, (TS[0], TS[1], 0), rz_t)
pose(S, 11.45, spine=(0, 0, 0), a=(-170, 0), b=(-170, 0), la=0, lb=0)
K(S["root"], 11.6, loc=(TS[0], TS[1], 0), rx=0, rz=rz_t)
K(S["root"], 11.9, loc=(S_FALL[0], S_FALL[1], -0.3), rx=-25, rz=rz_t)
pose(S, 11.9, spine=(-12, 0, 0), head=(0, 0, 0), a=(-115, 50), b=(-115, -50), la=-75, lb=-75)
EVENTS["thud"].append(11.9)
K(S["root"], 13.5, loc=(S_FALL[0], S_FALL[1], -0.3), rx=-25, rz=rz_t)
pose(S, 12.6, a=(-30, 40), b=(-160, -10))                           # يفرك رأسه
pose(S, 13.4, a=(-30, 40), b=(-160, -10), la=-75, lb=-75)
giggle(12.1, 1.5)
K(S["root"], 13.8, loc=(S_FALL[0], S_FALL[1], 0), rx=0, rz=rz_t)
rest(S, 13.8)
walk(S, 13.9, 15.4, [S_FALL, (0.2, 1.3), S1], step=0.3)

# 13–16: ميراي تصل وفي يدها موزة
walk(M, 13.0, 15.6, [M_IN, M1], step=0.32, arm=20)
face(M, 15.7, M1, (B.x, B.y))
rest(M, 15.7)
face(S, 15.5, S1, M1)
rest(S, 15.5)
look_up(M, 16.0, 30)
K(idea, 16.2, loc=(M1[0], M1[1] - 0.1, 2.55), s=0.001)
K(idea, 16.35, s=1.4)
K(idea, 16.9, s=1.0)
K(idea, 17.1, s=0.001)
EVENTS["sparkle"].append(16.3)
pose(M, 17.0, b=(-172, 0), head=(-25, 0, 0))                                  # ترفع الموزة عالياً
for i, t in enumerate(frange(17.3, 18.9, 0.3)):
    pose(M, t, b=(-170, 22 if i % 2 else -22))
pose(M, 19.0, b=(-120, 0))
# القرد تتبع عيناه الموزة
mk_pose(16.8, head=(0, 0, 0))
mk_pose(17.2, head=(15, 0, 38), body=(18, 0, 0), mouth=0.9)
for i, t in enumerate(frange(17.5, 18.9, 0.3)):
    mk_pose(t, head=(15, 0, 30 + (8 if i % 2 else -8)))
look_up(S, 16.5, 25)
pose(S, 17.5, head=(0, 0, 20))

# 19–23: القرد ينزل، ويبادل القبعة بالموزة، ويصعد ثانية
mk_pose(19.0, body=(0, 0, 0), head=(0, 0, 0), a=(0, 0), b=(-160, -10), mouth=0.4)
hold_cap(19.25, MK, 1, s=0.62, blend=0.2)
mk_pose(19.4, b=(-30, 0))
mk_at(19.5, (B.x, B.y, MK_SEAT_Z), rz=0)
mk_at(19.6, (B.x, B.y, MK_SEAT_Z), rz=180)
mk_pose(19.6, body=(45, 0, 0), la=-40, lb=-40)
mk_at(20.0, (TRUNK.x, TB[1] - 0.05, MK_SEAT_Z + 0.05), rz=180)
mk_pose(20.05, body=(0, 0, 0), a=(-150, 0), b=(-150, 0), la=-20, lb=-20)
EVENTS["swoosh"].append(20.1)
mk_at(20.55, (TRUNK.x, TB[1] - 0.05, MK_GROUND_Z), rz=180)
mk_pose(20.6, a=(0, 0), b=(-30, 0), la=0, lb=0)
rz_g = mk_hop(20.65, 21.25, (TRUNK.x, TB[1] - 0.05), MK_G)
rz_gm = heading(MK_G, M1)
mk_at(21.35, (MK_G[0], MK_G[1], MK_GROUND_Z), rz=rz_gm)
mk_pose(21.35, body=(0, 0, 0), head=(-20, 0, 0), a=(-80, 0), b=(-85, 0), mouth=0.6)
face(M, 21.2, M1, MK_G)
pose(M, 21.4, spine=(12, 0, 0), head=(8, 0, 0), a=(-20, 0), b=(-75, 0))
carry(banana, 21.5, MK["hands"][0], (0, -0.03, -0.06), (0, 0, 90), blend=0.2)   # ميراي تعطيه الموزة
mk_pose(21.6, a=(-110, 0), b=(-95, 0), mouth=1.0)
carry(cap, 21.8, M["hands"][1], (0, 0, 0.07), s=0.55, blend=0.25, yaw_of=M["root"])   # ويعطيها القبعة: على قبضتها من الداخل
EVENTS["whoosh"].append(21.8)
pop_sparks(21.9, (0.9, -0.1, 1.0), radius=0.4)
mk_pose(22.0, a=(-120, 0), b=(0, 0), mouth=1.0, head=(-10, 0, 0))
pose(M, 21.85, spine=(12, 0, 0), a=(-20, 0), b=(-70, 0))
pose(M, 22.2, spine=(0, 0, 0), head=(0, 0, 0), a=(-45, 0), b=(0, 0))
mk_at(22.0, (MK_G[0], MK_G[1], MK_GROUND_Z), rz=rz_gm)       # يبقى مواجهاً لميراي حتى ينتهي التبادل
mk_hop(22.05, 22.5, MK_G, (TRUNK.x, TB[1] - 0.05), rz=heading(MK_G, (TRUNK.x, TB[1] - 0.05)) % 360)
mk_at(22.55, (TRUNK.x, TB[1] - 0.05, MK_GROUND_Z), rz=180)
mk_pose(22.55, body=(0, 0, 0), a=(-150, 0), b=(-150, 0), la=-20, lb=-20)
mk_at(23.0, (TRUNK.x, TB[1] - 0.05, MK_SEAT_Z + 0.05), rz=180)
EVENTS["swoosh"].append(22.6)
mk_at(23.1, (TRUNK.x, TB[1] - 0.05, MK_SEAT_Z + 0.05), rz=0)
mk_pose(23.1, body=(30, 0, 0))
mk_sit(23.5)
mk_pose(23.5, a=(-100, 10), b=(-60, -10), mouth=0.3)

# 23.5–25.5: القرد يأكل الموزة سعيداً… وميراي تعيد القبعة إلى رأس سند
bites = (24.0, 24.55, 25.1)
for i, t in enumerate(bites):
    mk_pose(t - 0.15, a=(-125, 10), head=(12, 0, 0), mouth=1.0)
    mk_pose(t, a=(-100, 10), head=(0, 0, 0), mouth=0.15)
    mk_pose(t + 0.2, mouth=0.6)
    mk_pose(t + 0.35, mouth=0.1)
    EVENTS["munch"].append(round(t, 3))


def banana_scale(t):
    left = 1.0 - sum(0.3 for b in bites if t >= b)
    return max(0.001, left)


carry(banana, 23.9, MK["hands"][0], (0, -0.03, -0.06), (0, 0, 90), s=banana_scale)
carry(banana, 25.3, (0, 0, -5), s=0.001)
carry(peel, 25.3, MK["hands"][0], (0, -0.02, -0.06))
walk(M, 22.4, 23.4, [M1, M2], step=0.3, arms=False)
face(M, 23.5, M2, S1)
rest(M, 23.5)
pose(M, 23.6, a=(-20, 0), b=(-75, -10))
face(S, 23.5, S1, M2)
pose(S, 24.2, head=(0, 0, 0))
pose(S, 24.45, head=(18, 0, 0), spine=(8, 0, 0))
pose(M, 24.4, a=(-150, 15), b=(-150, -15))
carry(cap, 24.5, S["head"], (0, -0.02, 0.72), blend=0.45, arc=0.4)
EVENTS["whoosh"].append(24.5)
pose(M, 24.7, a=(-60, 10), b=(-60, -10))
pop_sparks(24.98, (S1[0], S1[1] - 0.2, 2.2), radius=0.5)
pose(S, 25.2, head=(0, 0, 0), spine=(0, 0, 0), b=(-165, -10))
pose(S, 25.7, b=(0, 0))
rest(M, 25.4)

# 26–30: كفٌّ بكف، والقرد يصفّق معهما
walk(S, 25.9, 26.6, [S1, S3], step=0.3)
walk(M, 25.9, 26.6, [M2, M3], step=0.3)
face(M, 26.7, M3, S3)
face(S, 26.7, S3, M3)
rest(M, 26.7)
rest(S, 26.7)
pose(M, 27.2, a=(-105, 0))
pose(S, 27.2, b=(-105, 0))
pose(M, 27.5, a=(-95, 0))
pose(S, 27.5, b=(-95, 0))
EVENTS["clap"].append(27.5)
pop_sparks(27.55, ((S3[0] + M3[0]) / 2, -0.45, 1.3), radius=0.7)
for kk, p, q in ((S, S3, M3), (M, M3, S3)):
    rz = heading(p, q)
    place(kk, 27.5, p, rz)
    place(kk, 27.78, (p[0], p[1], 0.2), rz)
    place(kk, 28.05, p, rz)
pose(M, 28.2, a=(0, 0))
pose(S, 28.2, b=(0, 0))
for kk, p in ((S, S3), (M, M3)):
    face(kk, 28.6, p, (p[0], p[1] - 1))
blink(M, 28.9)
for i, t in enumerate(frange(27.6, 28.8, 0.2)):                  # القرد يصفّق
    mk_pose(t, a=(-80, 30 if i % 2 else 8), b=(-80, -30 if i % 2 else -8), mouth=0.8 if i % 2 else 0.3)
    if i % 2:
        EVENTS["clap"].append(round(t, 3))
mk_pose(29.0, a=(-40, 10), b=(0, 0), mouth=0.2)
giggle(28.9, 0.6, arms=False)

# 30–33: … ويرمي القشرة على قبعة سند!
mk_pose(29.9, a=(-160, 10), head=(10, 0, 0), mouth=0.6)
mk_pose(30.2, a=(-60, 10))
carry(peel, 30.2, S["head"], (0.05, -0.06, 1.13), blend=0.6, arc=0.55)
EVENTS["whoosh"].append(30.25)
EVENTS["plop"].append(30.8)
look_up(S, 31.0, 25)
look_up(M, 31.0, 20)
giggle(31.0, 1.2)
pose(M, 31.3, a=(-150, 20), head=(0, 0, 0))                          # تضحك وتغطي فمها
for i, t in enumerate(frange(31.4, 32.4, 0.15)):
    pose(M, t, spine=(0, 6 if i % 2 else -6, 0))
pose(M, 32.5, spine=(0, 0, 0), a=(0, 0))
pose(S, 31.6, head=(0, 0, 0), b=(-172, -5))
carry(peel, 31.85, S["hands"][1], (0, 0, -0.08), blend=0.12)
pose(S, 32.1, b=(-120, -5))
pose(S, 32.3, b=(-20, -5))
carry(peel, 32.3, (2.3, -1.8, 0.03), blend=0.5, arc=0.7)
carry(peel, 33.0, (0, 0, -5), s=0.001)
EVENTS["swoosh"].append(32.3)
pose(S, 32.7, b=(0, 0))

# 33–35: ميراي تبتعد، وسند يعود تحت الغصن… والقرد يمدّ يده من جديد (حلقة)
walk(M, 32.9, 35.0, [M3, M_OUT], step=0.32)
walk(S, 32.8, 33.9, [S3, S0], step=0.3)
face(S, 34.0, S0, (S0[0], S0[1] - 1))
rest(S, 34.0)
look_up(S, 34.2, 25)
pose(S, 34.3, b=(-165, -15))
pose(S, 34.55, b=(-165, 15))
pose(S, 34.8, b=(-60, 0), head=(0, 0, 0))
pose(S, 35.0, b=(0, 0))
mk_sit(33.9)
mk_lie(34.5, reach=False)
mk_pose(34.95, b=(-88, 0))

# ============================================================ حساب الحمل إطاراً بإطار
for obj in CARRY:
    obj.rotation_mode = "QUATERNION"
last_q = {}
for f in range(1, F(DURATION)):
    scene.frame_set(f)
    t = (f - 1) / FPS
    for obj, segs in CARRY.items():
        segs.sort(key=lambda x: x[0])
        idx = max(i for i, sg in enumerate(segs) if sg[0] <= t + 1e-6)
        mtx, sv = holder_matrix(segs[idx], t)
        loc, q, _ = mtx.decompose()
        t0, _, _, _, blend, arc = segs[idx]
        if blend > 0 and idx > 0 and t < t0 + blend:
            pm, ps = holder_matrix(segs[idx - 1], t)
            pl, pq, _ = pm.decompose()
            u = (t - t0) / blend
            u = u * u * (3 - 2 * u)
            loc = pl.lerp(loc, u) + Vector((0, 0, arc * sin(math.pi * u)))
            q = pq.slerp(q, u)
            sv = ps + (sv - ps) * u
        if obj in last_q and last_q[obj].dot(q) < 0:
            q = -q
        last_q[obj] = q
        obj.location = loc
        obj.rotation_quaternion = q
        obj.scale = (sv,) * 3
        obj.keyframe_insert("location", frame=f)
        obj.keyframe_insert("rotation_quaternion", frame=f)
        obj.keyframe_insert("scale", frame=f)

# ============================================================ الكاميرا (أوسع بنحو 35٪)
cam_d = bpy.data.cameras.new("cam")
cam = link(bpy.data.objects.new("cam", cam_d))
scene.camera = cam
tgt = empty("cam_target")
con = cam.constraints.new("TRACK_TO")
con.target = tgt
con.track_axis = "TRACK_NEGATIVE_Z"
con.up_axis = "UP_Y"
cam_d.dof.use_dof = True
cam_d.dof.focus_object = tgt
cam_d.dof.aperture_fstop = 5.6
cam_d.clip_start = 0.05

SHOTS = [
    # (t0, t1, cam0, cam1, tgt0, tgt1, lens)
    (0.0, 1.9, (0.9, -2.3, 1.9), (0.8, -2.4, 2.0), (-0.1, 0.4, 2.35), (-0.1, 0.6, 2.55), 28),
    (1.9, 3.8, (0.7, -4.6, 1.3), (0.6, -4.4, 1.35), (-0.1, 0.5, 2.25), (-0.1, 0.5, 2.3), 30),
    (3.8, 8.9, (3.4, -0.7, 1.8), (3.2, -0.5, 1.8), (-0.1, 0.1, 2.0), (-0.1, 0.2, 2.05), 28),
    (8.9, 13.4, (3.4, -1.4, 1.7), (3.2, -1.2, 1.6), (0.5, 2.3, 1.5), (0.75, 2.5, 1.1), 28),
    (13.4, 16.0, (3.2, -5.2, 1.6), (2.2, -5.0, 1.6), (3.0, -0.1, 1.1), (0.4, 0.0, 1.3), 32),
    (16.0, 17.8, (-0.9, 1.9, 1.5), (-0.8, 1.8, 1.5), (1.15, -0.1, 1.7), (1.15, -0.1, 1.75), 30),
    (17.8, 19.0, (0.6, -1.3, 2.5), (0.55, -1.2, 2.55), (-0.1, 0.8, 3.05), (-0.1, 0.8, 3.05), 28),
    (19.0, 21.0, (1.6, -5.8, 1.9), (1.4, -5.7, 1.85), (0.3, 1.0, 1.45), (0.35, 0.8, 1.3), 28),
    (21.0, 23.4, (0.15, -3.5, 1.15), (0.1, -3.7, 1.2), (0.8, -0.1, 0.85), (0.7, 0.1, 0.95), 30),   # التبادل يداً بيد
    (23.4, 25.8, (-0.6, -4.8, 1.7), (-0.6, -4.6, 1.7), (-0.6, 0.2, 1.75), (-0.6, 0.2, 1.75), 30),
    (25.8, 29.8, (-0.3, -4.7, 1.5), (-0.3, -4.5, 1.5), (-0.3, -0.3, 1.45), (-0.3, -0.3, 1.45), 30),
    (29.8, 32.9, (0.0, -5.0, 1.7), (0.1, -4.8, 1.7), (-0.5, 0.0, 1.95), (-0.5, 0.0, 1.95), 30),
    (32.9, 35.0, (1.2, -3.8, 1.7), (0.9, -2.4, 1.95), (-0.1, 0.3, 2.1), (-0.1, 0.4, 2.35), 28),
]
for t0, t1, c0, c1, g0, g1, lens in SHOTS:
    for f, c, g in ((F(t0), c0, g0), (F(t1) - 1, c1, g1)):
        cam.location = c
        cam.keyframe_insert("location", frame=f)
        tgt.location = g
        tgt.keyframe_insert("location", frame=f)
        cam_d.lens = lens
        cam_d.keyframe_insert("lens", frame=f)
# قطع حادّ بين اللقطات: مفاتيح ثابتة للكاميرا
for o in (cam, tgt, cam_d):
    ad = o.animation_data
    if ad and ad.action:
        for fc in getattr(ad.action, "fcurves", []):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"

# ============================================================ الإضاءة والسماء
sun_d = bpy.data.lights.new("sun", "SUN")
sun_d.energy = 3.4
sun_d.color = (1.0, 0.93, 0.8)
sun_d.angle = radians(8)
sun = link(bpy.data.objects.new("sun", sun_d))
sun.rotation_euler = (radians(45), 0, radians(-30))
fill_d = bpy.data.lights.new("fill", "SUN")
fill_d.energy = 0.7
fill_d.color = (0.75, 0.85, 1.0)
fill_d.angle = radians(30)
fill = link(bpy.data.objects.new("fill", fill_d))
fill.rotation_euler = (radians(60), 0, radians(150))
world = bpy.data.worlds.new("sky")
scene.world = world
world.use_nodes = True
wn = world.node_tree
bg = wn.nodes["Background"]
grad = wn.nodes.new("ShaderNodeTexGradient")
mapn = wn.nodes.new("ShaderNodeMapping")
tco = wn.nodes.new("ShaderNodeTexCoord")
ramp = wn.nodes.new("ShaderNodeValToRGB")
mapn.inputs["Rotation"].default_value = (0, radians(-90), 0)
wn.links.new(tco.outputs["Generated"], mapn.inputs["Vector"])
wn.links.new(mapn.outputs["Vector"], grad.inputs["Vector"])
wn.links.new(grad.outputs["Fac"], ramp.inputs["Fac"])
ramp.color_ramp.elements[0].color = (*lin("#BFE3FF"), 1)
ramp.color_ramp.elements[1].color = (*lin("#5BA8F0"), 1)
wn.links.new(ramp.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 0.9


# ============================================================ الرسم
def main():
    if "--" in sys.argv:
        argv = sys.argv[sys.argv.index("--") + 1:]
    else:
        argv = sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="build/ep10/frames")
    ap.add_argument("--res", default="540x960")
    ap.add_argument("--samples", type=int, default=16)
    ap.add_argument("--frames", nargs=2, type=int)
    ap.add_argument("--still")
    ap.add_argument("--events")
    ap.add_argument("--save")
    args = ap.parse_args(argv)

    if args.events:
        Path(args.events).parent.mkdir(parents=True, exist_ok=True)
        Path(args.events).write_text(json.dumps({k: sorted(v) for k, v in EVENTS.items()}), encoding="utf-8")
        print(f"events -> {args.events}")
        return

    w, h = (int(v) for v in args.res.lower().split("x"))
    r = scene.render
    r.engine = "CYCLES"
    r.resolution_x, r.resolution_y = w, h
    r.resolution_percentage = 100
    r.use_persistent_data = True
    cy = scene.cycles
    cy.device = "CPU"
    cy.samples = args.samples
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.03
    cy.use_denoising = True
    cy.max_bounces = 4
    cy.diffuse_bounces = 2
    cy.glossy_bounces = 1
    cy.transmission_bounces = 1
    cy.transparent_max_bounces = 2
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    # فلتر برّاق: ألوان المواد كما هي بلا تبهيت
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    if args.save:
        bpy.ops.wm.save_as_mainfile(filepath=str(Path(args.save).resolve()))
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    if args.still:
        for t in [float(x) for x in args.still.split(",")]:
            scene.frame_set(F(t))
            r.filepath = str(out / f"still_{t:05.2f}.png")
            bpy.ops.render.render(write_still=True)
        return
    if args.frames:
        scene.frame_start, scene.frame_end = args.frames
    r.filepath = str(out / "f_")
    r.use_file_extension = True
    bpy.ops.render.render(animation=True)


main()
