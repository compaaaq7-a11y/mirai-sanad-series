"""سند وميراي: البطة الصغيرة سقطت في المصرف (شورت 35 ثانية، بلا تعليق صوتي).

يستعمل مجسّمي سند وميراي الرسميين v2 (chars_v2.py) مع مفاصل صلبة، ويبني حديقة فيها
ممر حجري وغطاء مصرف وعائلة بط.

    python blender/ep09_duck_drain.py --still 1,9,20 --res 540x960 --samples 16 --out build/ep09/stills
    python blender/ep09_duck_drain.py --frames 1 40 --res 540x960 --samples 16 --out build/ep09/frames
    python blender/ep09_duck_drain.py --events build/ep09/events.json
"""

import argparse
import json
import math
import random
import sys
from math import cos, radians, sin
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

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

EVENTS: dict = {"steps": [], "quack": [], "plop": [], "clank": [], "splash": [], "thud": [],
                "sparkle": [], "clap": [], "peep": [], "whoosh": []}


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

# ============================================================ الحديقة والمصرف
PATH_Y = (-1.1, 1.1)     # الممر الحجري على امتداد X
HOLE = (0.55, 0.36)       # نصف عرض فتحة المصرف (x, y) حول الأصل
PIT_D = 0.9               # عمق المصرف
WATER_Z0, WATER_Z1 = -0.62, -0.5


def slab(name, x0, x1, y0, y1, z0, z1, m):
    return part("cube", name, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), m)


# العشب على جانبي الممر (بشعيرات قليلة قرب الكاميرا)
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
# الأرضية الكبيرة كانت تسدّ فتحة المصرف: نثقبها
import bmesh as _bm
_g = bpy.context.object; _b = _bm.new(); _b.from_mesh(_g.data)
_bm.ops.bisect_plane  # noqa
for _x in (-HOLE[0], HOLE[0]):
    _bm.ops.bisect_plane(_b, geom=_b.verts[:] + _b.edges[:] + _b.faces[:], plane_co=(_x, 0, 0), plane_no=(1, 0, 0))
for _y in (-HOLE[1], HOLE[1]):
    _bm.ops.bisect_plane(_b, geom=_b.verts[:] + _b.edges[:] + _b.faces[:], plane_co=(0, _y, 0), plane_no=(0, 1, 0))
_bm.ops.delete(_b, geom=[f for f in _b.faces if abs(f.calc_center_median().x) < HOLE[0] and abs(f.calc_center_median().y) < HOLE[1]], context="FACES")
_b.to_mesh(_g.data); _b.free()

# الممر: بلاطات حول فتحة المصرف، وحافّتان
hx, hy = HOLE
slab("path_l", -16, -hx, PATH_Y[0], PATH_Y[1], -0.05, 0.03, STONE)
slab("path_r", hx, 16, PATH_Y[0], PATH_Y[1], -0.05, 0.03, STONE)
slab("path_f", -hx, hx, PATH_Y[0], -hy, -0.05, 0.03, STONE)
slab("path_b", -hx, hx, hy, PATH_Y[1], -0.05, 0.03, STONE)
for i, y in enumerate(PATH_Y):
    slab(f"kerb{i}", -16, 16, y - 0.06, y + 0.06, -0.05, 0.07, KERB)
# خطوط البلاط
for i in range(-16, 17):
    x = i * 0.95 + 0.3
    if abs(x) > hx + 0.05:
        slab(f"joint{i}", x - 0.012, x + 0.012, PATH_Y[0] + 0.06, PATH_Y[1] - 0.06, 0.03, 0.034, KERB)

# حفرة المصرف والماء
slab("pit_floor", -hx, hx, -hy, hy, -PIT_D - 0.05, -PIT_D, CONCRETE)
slab("pit_wl", -hx - 0.05, -hx, -hy, hy, -PIT_D, 0.03, CONCRETE)
slab("pit_wr", hx, hx + 0.05, -hy, hy, -PIT_D, 0.03, CONCRETE)
slab("pit_wf", -hx, hx, -hy - 0.05, -hy, -PIT_D, 0.03, CONCRETE)
slab("pit_wb", -hx, hx, hy, hy + 0.05, -PIT_D, 0.03, CONCRETE)
water = part("cube", "water", (0, 0, WATER_Z0), (2 * hx - 0.01, 2 * hy - 0.01, 0.02), WATER)
pit_light_d = bpy.data.lights.new("pit_light", "POINT")
pit_light_d.energy = 25
pit_light_d.color = (1.0, 0.95, 0.85)
pit_light_d.shadow_soft_size = 0.4
link(bpy.data.objects.new("pit_light", pit_light_d)).location = (0, -0.1, -0.15)

# غطاء المصرف: مفصّل على الحافة -x، وفيه فراغ قضيبين في الوسط (قضبان مكسورة)
GRATE = empty("grate_hinge", (-hx, 0, 0.035))
gw, gd = 2 * hx, 2 * hy
for nm, (x0, x1, y0, y1) in {"gf": (0, gw, -hy, -hy + 0.06), "gb": (0, gw, hy - 0.06, hy),
                              "gl": (0, 0.06, -hy, hy), "gr": (gw - 0.06, gw, -hy, hy)}.items():
    part("cube", nm, ((x0 + x1) / 2, (y0 + y1) / 2, 0), (x1 - x0, y1 - y0, 0.05), IRON, GRATE)
BARS_X = [0.14 + i * 0.11 for i in range(9)]
for i, x in enumerate(BARS_X):
    if i in (4, 5):
        continue  # الفتحة التي تسقط منها البطة
    part("cube", f"bar{i}", (x, 0, 0), (0.035, gd - 0.06, 0.045), IRON, GRATE)
GAP_X = -hx + (BARS_X[4] + BARS_X[5]) / 2   # موضع الفتحة في إحداثيات العالم

# شجرة قريبة يؤخذ منها الغصن، وشجرتان بعيدتان ومقعد
TREE = Vector((3.6, 2.6, 0))


def tree(name, p, h=3.0, r=1.1):
    part("taper", f"{name}_trunk", (p.x, p.y, h / 2), (0.26, 0.26, h), BARK)
    for i, (dx, dy, dz, rr) in enumerate([(0, 0, h + 0.6, r * 1.15), (0.8, 0.2, h + 0.2, r * 0.85),
                                          (-0.8, 0.1, h + 0.3, r * 0.9), (0.2, 0.5, h + 1.2, r * 0.8),
                                          (-0.4, -0.4, h + 0.1, r * 0.75)]):
        part("ico", f"{name}_leaf{i}", (p.x + dx, p.y + dy, dz), (rr, rr * 0.95, rr * 0.85), LEAF)


tree("tree", TREE)
tree("tree_b1", Vector((-5.5, 4.5, 0)), 2.6, 1.0)
tree("tree_b2", Vector((8.0, 6.0, 0)), 3.2, 1.2)
for i, x in enumerate((-4.4, -2.6)):
    slab(f"bench_leg{i}", x - 0.06, x + 0.06, 2.0, 2.5, 0, 0.45, IRON)
for j in range(3):
    slab(f"bench_seat{j}", -4.55, -2.45, 2.0 + j * 0.17, 2.14 + j * 0.17, 0.45, 0.5, BENCH)
for j in range(2):
    slab(f"bench_back{j}", -4.55, -2.45, 2.52, 2.56, 0.62 + j * 0.2, 0.74 + j * 0.2, BENCH)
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
    if 2.6 < x < 4.6 and 1.4 < y < 3.6:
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


# ============================================================ البط
def duck(name, pos, rz, mom=False):
    s = 1.0 if mom else 0.42
    body_m = DUCK_W if mom else DUCK_Y
    root = empty(name, pos, rot=(0, 0, rz))
    root.scale = (s,) * 3
    bd = empty(f"{name}_body", (0, 0, 0), root)
    part("sphere", f"{name}_torso", (0, 0.02, 0.26), (0.2, 0.3, 0.17), body_m, bd)
    part("sphere", f"{name}_rump", (0, 0.24, 0.3), (0.13, 0.13, 0.11), body_m, bd, rot=(-25, 0, 0))
    tail = empty(f"{name}_tailpivot", (0, 0.33, 0.34), bd)
    part("sphere", f"{name}_tail", (0, 0.04, 0.05), (0.06, 0.07, 0.04), body_m, tail, rot=(-40, 0, 0))
    hp = empty(f"{name}_neckpivot", (0, -0.2, 0.36), bd)
    part("sphere", f"{name}_neck", (0, -0.02, 0.08), (0.09, 0.09, 0.13), body_m, hp)
    head = empty(f"{name}_headpivot", (0, -0.03, 0.22), hp)
    part("sphere", f"{name}_head", (0, 0, 0.04), (0.13, 0.14, 0.12), body_m, head)
    part("sphere", f"{name}_bill", (0, -0.17, 0.01), (0.075, 0.1, 0.03), DUCK_BILL, head)
    for sx in (1, -1):
        part("sphere", f"{name}_eye{sx}", (0.085 * sx, -0.07, 0.08), (0.022, 0.018, 0.026), DUCK_EYE, head)
        part("sphere", f"{name}_shine{sx}", (0.093 * sx, -0.085, 0.09), 0.006, SHINE, head)
    wings = []
    for sx in (1, -1):
        wp = empty(f"{name}_wing{sx}", (0.18 * sx, -0.08, 0.32), bd)
        part("sphere", f"{name}_wingm{sx}", (0.02 * sx, 0.12, -0.02), (0.05, 0.18, 0.09), body_m, wp, rot=(-12, 0, 0))
        wings.append(wp)
    feet = []
    for sx in (1, -1):
        fp = empty(f"{name}_hip{sx}", (0.08 * sx, 0.0, 0.12), root)
        rod(f"{name}_leg{sx}", (0, 0, 0), (0, 0, -0.1), 0.018, DUCK_BILL, fp)
        part("sphere", f"{name}_foot{sx}", (0, -0.05, -0.115), (0.055, 0.075, 0.012), DUCK_BILL, fp)
        feet.append(fp)
    return {"root": root, "body": bd, "neck": hp, "head": head, "tail": tail, "wings": wings, "feet": feet, "s": s}


def waddle(d, t0, t1, p0, p1, step=0.22, roll=9):
    rz = heading(p0, p1)
    n = max(2, int(round((t1 - t0) / step)))
    for i in range(n + 1):
        u = i / n
        t = t0 + (t1 - t0) * u
        K(d["root"], t, loc=(p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, p0[2] if len(p0) > 2 else 0), rz=rz)
        sg = (1 if i % 2 else -1) if i < n else 0
        K(d["body"], t, ry=roll * sg)
        K(d["feet"][0], t, rx=25 * sg)
        K(d["feet"][1], t, rx=-25 * sg)
        K(d["tail"], t, rz=14 * sg)
    return rz


def quack(d, t, big=True):
    """البطة تفتح منقارها وتمدّ عنقها وترفرف."""
    K(d["neck"], t - 0.1, rx=0)
    K(d["neck"], t, rx=-22 if big else -10)
    K(d["neck"], t + 0.22, rx=0)
    if big:
        for w, sx in zip(d["wings"], (1, -1)):
            for k, tt in enumerate((t - 0.1, t, t + 0.1, t + 0.2, t + 0.3)):
                K(w, tt, ry=(55 if k % 2 else 0) * sx)
    EVENTS["quack" if d["s"] > 0.6 else "peep"].append(round(t, 3))


MOM = duck("mom", (3.2, 0.0, 0.03), 90, mom=True)
DUCKLINGS = [duck(f"duckling{i}", (3.9 + 0.5 * i, 0.0, 0.03), 90) for i in range(3)]
LOST = DUCKLINGS[2]

# ============================================================ الأدوات: الدلو والحبل والغصن والشرارات
bucket = empty("bucket", (0, 0, 0))
part("bucket", "bucket_body", (0, 0, 0.11), (0.14, 0.14, 0.22), BUCKET, bucket)
bucket_handle = empty("bucket_handle", (0, 0, 0.22), bucket)
bpy.ops.mesh.primitive_torus_add(major_radius=0.14, minor_radius=0.012, location=(0, 0, 0))
hd = bpy.context.object
hd.name = "bucket_handle_ring"
hd.rotation_euler = (radians(90), 0, 0)
hd.parent = bucket_handle
hd.data.materials.append(HANDLE)
rope = part("cyl", "rope", (0, 0, 0), (0.012, 0.012, 1.0), ROPE)
rope.hide_render = True
stick = empty("stick", (TREE.x + 0.6, TREE.y - 0.7, 0.05), rot=(0, 90, 20))
rod("stick_body", (0, 0, -0.85), (0, 0, 0.85), 0.04, STICK, stick, kind="taper")
rod("stick_twig", (0, 0, 0.3), (0.18, 0, 0.55), 0.015, STICK, stick)

idea = empty("idea_star", (0, 0, 0))
part("star", "idea_star_mesh", (0, 0, 0), 0.12, SPARK, idea, rot=(90, 0, 0))
idea.scale = (0.001,) * 3
sparks = []
for i in range(10):
    sp = part("star", f"spark{i}", (0, 0, 0), 0.0001, SPARK, rot=(90, 0, i * 36))
    sparks.append(sp)


def pop_sparks(t, center, radius=0.6):
    EVENTS["sparkle"].append(round(t, 3))
    for i, sp in enumerate(sparks):
        a = i * 2 * math.pi / len(sparks)
        K(sp, t - 0.01, loc=center, s=0.0001)
        K(sp, t, loc=center, s=0.08)
        K(sp, t + 0.45, loc=(center[0] + radius * cos(a), center[1] - 0.2, center[2] + radius * sin(a)), s=0.06)
        K(sp, t + 0.75, s=0.0001)


# ============================================================ القصة (35 ثانية)
S, M = SANAD, MIRAI
FOLLOWS = []   # (جسم، طفل، يد، t0، t1، إزاحة): تُحسب بعد اكتمال كل الحركة


def follow(obj, k, i, t0, t1, offset=(0, 0, 0)):
    FOLLOWS.append((obj, k, i, t0, t1, offset))


def water_z(t):
    u = min(1.0, max(0.0, (t - 7.0) / 15.0))
    return WATER_Z0 + (WATER_Z1 - WATER_Z0) * u


MOM_REST, D_REST = (-1.45, 0.62), [(-0.85, 0.6), (-1.05, 1.05)]
S_LOOK, M_LOOK = (0.98, -1.05), (-1.0, -0.98)
S_PULL = (0.25, -0.74)
STICK_P = (TREE.x - 0.6, TREE.y - 0.7)
M_STICK = (STICK_P[0] - 0.35, STICK_P[1] - 0.55)
M_LEV, S_LEV = (2.3, 0.64), (2.3, -0.64)
BUCKET_DOWN = (0.95, -1.4)
S_LOWER = (0.0, -0.8)
M_FIVE, S_FIVE = (0.6, -1.95), (-0.4, -1.95)

# البداية خارج المشهد
place(S, 0, (-9.5, -1.6), 90)
place(M, 0, (-8.5, 0.3), 90)
for kk in KIDS:
    rest(kk, 0)

# 0–2: الخطّاف — عائلة البط تمشي، والصغيرة الأخيرة تسقط من فتحة الغطاء
waddle(MOM, 0.0, 1.5, (2.2, 0.0, 0.03), (MOM_REST[0], MOM_REST[1], 0.03), step=0.23)
for i, d in enumerate(DUCKLINGS[:2]):
    waddle(d, 0.0, 1.5, (2.9 + 0.45 * i, 0.0, 0.03), (D_REST[i][0], D_REST[i][1], 0.03), step=0.16)
waddle(LOST, 0.0, 0.95, (3.8, 0.0, 0.03), (GAP_X, 0.0, 0.03), step=0.16)
K(LOST["root"], 1.02, loc=(GAP_X, 0.0, 0.0))
K(LOST["root"], 1.25, loc=(GAP_X, 0.0, water_z(1.25) + 0.02), rz=110)
EVENTS["plop"].append(1.25)
EVENTS["splash"].append(1.27)
K(LOST["body"], 1.02, rx=0)
K(LOST["body"], 1.15, rx=-35)
K(LOST["body"], 1.35, rx=0)
K(MOM["root"], 1.55, rz=heading(MOM_REST, (0, 0)) + 180)
K(MOM["root"], 1.8, rz=heading(MOM_REST, (0, 0)))
for t in (1.7, 2.3, 3.1, 3.9, 4.8, 5.7):
    quack(MOM, t)
for t in (1.55, 2.6, 3.5, 4.4):
    quack(LOST, t, big=False)
for i, d in enumerate(DUCKLINGS[:2]):
    K(d["root"], 1.6, rz=heading(D_REST[i], (0, 0)) + 160)
    K(d["root"], 1.9, rz=heading(D_REST[i], (0, 0)))
# الصغيرة في الماء تسبح في دوائر صغيرة
for i, t in enumerate(frange(1.4, 25.6, 0.5)):
    a = i * 0.9
    K(LOST["root"], t, loc=(0.12 * cos(a), 0.08 * sin(a), water_z(t) + 0.02), rz=110 + i * 40)

# 2–6.5: ميراي تسمع وتركض، وسند خلفها يحمل الدلو
pose(M, 1.9, head=(0, 0, 0))
pose(M, 2.3, head=(0, 0, -25))
pose(M, 2.5, head=(0, 0, 0))
walk(M, 2.5, 5.6, [(-8.5, 0.3), M_LOOK], step=0.27, lift=0.1, swing=38, arm=40)
walk(S, 3.0, 6.4, [(-9.5, -1.6), (-1.0, -1.85), S_LOOK], step=0.27, lift=0.1, swing=38, arm=0)
pose(S, 3.0, b=(-25, -8))
follow(bucket, S, 1, 0.0, 11.6, offset=(0, -0.02, -0.3))

# 6.5–11.5: ينحنيان وينظران إلى الأسفل، والماء يرتفع
face(M, 5.6, M_LOOK, (-0.35, 0))
face(S, 6.4, S_LOOK, (0.35, 0))
rest(M, 6.0)
pose(S, 6.5, spine=(0, 0, 0), head=(0, 0, 0), a=(0, 0), la=0, lb=0)
pose(M, 6.9, spine=(36, 0, 0), head=(20, 0, 0), a=(-30, 10), b=(-30, -10), la=-18, lb=-18)
pose(S, 7.2, spine=(36, 0, 0), head=(20, 0, 0), a=(-30, 10), b=(-40, -5), la=-18, lb=-18)
pose(M, 10.9, spine=(36, 0, 0), head=(22, 0, 0), a=(-30, 10), b=(-30, -10), la=-18, lb=-18)
pose(S, 10.9, spine=(36, 0, 0), head=(22, 0, 0), a=(-30, 10), b=(-40, -5), la=-18, lb=-18)
blink(M, 6.2)
blink(S, 9.2)
pose(M, 9.6, head=(22, 0, 12))
pose(M, 10.4, head=(22, 0, -10))
K(water, 7.0, loc=(0, 0, WATER_Z0))
K(water, 22.0, loc=(0, 0, WATER_Z1))

# 11.5–17.5: سند يضع الدلو ويحاول رفع الغطاء وحده فيعجز ويقع
pose(S, 11.4, spine=(36, 0, 0), b=(-40, -5))
pose(S, 11.7, spine=(50, 0, 0), b=(-60, -5))
K(bucket, 11.75, loc=(BUCKET_DOWN[0], BUCKET_DOWN[1], 0.035))
K(bucket, 24.9, loc=(BUCKET_DOWN[0], BUCKET_DOWN[1], 0.035))
rest(S, 12.0)
walk(S, 12.0, 12.6, [S_LOOK, S_PULL], step=0.3)
face(S, 12.65, S_PULL, (S_PULL[0], 0))
pose(S, 13.1, spine=(52, 0, 0), head=(10, 0, 0), a=(-55, 8), b=(-55, -8), la=-35, lb=-35)
for i, t in enumerate(frange(13.25, 14.85, 0.2)):   # يشدّ بكل قوته
    pose(S, t, spine=(40 + 7 * (i % 2), 0, 0), a=(-62, 8), b=(-62, -8))
    K(GRATE, t, ry=-2.5 * (i % 2))
    if i % 2:
        EVENTS["clank"].append(round(t, 3))
K(GRATE, 14.9, ry=0)
# يفلت ويقع جالساً
rz_pull = heading(S_PULL, (S_PULL[0], 0))
K(S["root"], 14.9, loc=(S_PULL[0], S_PULL[1], 0), rx=0, rz=rz_pull)
pose(S, 14.9, spine=(-10, 0, 0), head=(-10, 0, 0), a=(-80, 30), b=(-80, -30), la=-10, lb=-10)
K(S["root"], 15.25, loc=(S_PULL[0], S_PULL[1] - 0.45, -0.3), rx=-25, rz=rz_pull)
pose(S, 15.25, spine=(-12, 0, 0), a=(-115, 50), b=(-115, -50), la=-75, lb=-75)
EVENTS["thud"].append(15.25)
K(S["root"], 17.4, loc=(S_PULL[0], S_PULL[1] - 0.45, -0.3), rx=-25, rz=rz_pull)
pose(S, 16.4, spine=(-5, 0, 0), head=(0, 0, 0), a=(-30, 40), b=(-30, -40), la=-80, lb=-80)
pose(S, 17.4, spine=(-5, 0, 0), head=(0, 0, 0), a=(-30, 40), b=(-30, -40), la=-80, lb=-80)
blink(S, 16.0)
# ميراي تضحك وهي تغطي فمها
pose(M, 11.6, spine=(36, 0, 0), head=(22, 0, 0))
pose(M, 12.1, spine=(0, 0, 0), head=(0, 0, 0), a=(0, 0), b=(0, 0), la=0, lb=0)
face(M, 12.1, M_LOOK, (-0.35, 0))
face(M, 12.6, M_LOOK, S_PULL)
pose(M, 15.35, a=(0, 0), b=(0, 0), head=(0, 0, 0))
pose(M, 15.7, a=(-150, 30), head=(10, 0, 0))
pose(M, 16.0, head=(10, 7, 0))
pose(M, 16.3, head=(10, -7, 0))
pose(M, 16.6, head=(10, 7, 0))
pose(M, 17.0, a=(0, 0), head=(0, 0, 0))

# 17.5–23.5: فكرة! ميراي تجلب غصناً، والطفلان يرفعان الغطاء معاً
pose(M, 17.4, head=(0, 0, 0))
pose(M, 17.8, head=(-15, 0, 35))
pose(M, 18.3, head=(-15, 0, -25))
pose(M, 18.6, head=(0, 0, 0))
K(idea, 18.55, loc=(M_LOOK[0], M_LOOK[1] - 0.1, 2.5), s=0.001)
K(idea, 18.7, s=1.4)
K(idea, 19.35, s=1.0)
K(idea, 19.55, s=0.001)
EVENTS["sparkle"].append(18.65)
pose(M, 18.7, a=(-165, 10))
pose(M, 19.2, a=(0, 0))
walk(M, 19.2, 20.6, [M_LOOK, (-0.3, 0.0), (0.8, 0.85), M_STICK], step=0.32, lift=0.1, swing=40, arm=38)
face(M, 20.65, M_STICK, STICK_P)
pose(M, 20.65, spine=(0, 0, 0), a=(0, 0), b=(0, 0))
pose(M, 21.0, spine=(55, 0, 0), b=(-70, -5), a=(-70, 5))
K(stick, 21.0, loc=(STICK_P[0], STICK_P[1], 0.05), rx=0, ry=90, rz=20)
pose(M, 21.3, spine=(0, 0, 0), b=(-55, -10), a=(-55, 10))
walk(M, 21.3, 22.2, [M_STICK, M_LEV], step=0.3, lift=0.06, swing=30, arms=False)
follow(stick, M, 1, 21.02, 22.2, offset=(0.0, 0.0, 0.0))
K(stick, 21.02, rx=0, ry=70, rz=-60)
K(stick, 22.2, rx=0, ry=-40, rz=90)
# سند ينهض ويذهب إلى طرف الغصن
K(S["root"], 18.1, loc=(S_PULL[0], S_PULL[1] - 0.45, 0), rx=0, rz=rz_pull)
rest(S, 18.1)
blink(S, 18.6)
walk(S, 20.4, 22.0, [(S_PULL[0], S_PULL[1] - 0.45), (1.6, -1.2), S_LEV], step=0.3)
# الرافعة: طرف الغصن تحت حافة الغطاء (+x)، والطفلان يضغطان على طرفه الآخر
LEVER_TIP = Vector((hx - 0.05, 0.0, 0.02))
LEVER_UP = Vector((hx + 1.15, 0.0, 1.12))
LEVER_DN = Vector((hx + 1.15, 0.0, 0.48))


def lever(t, end):
    mid = (LEVER_TIP + end) / 2
    d = end - LEVER_TIP
    stick.location = mid
    stick.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    stick.keyframe_insert("location", frame=F(t))
    stick.keyframe_insert("rotation_euler", frame=F(t))


lever(22.45, LEVER_UP)
lever(22.95, LEVER_UP)
lever(23.65, LEVER_DN)
lever(24.15, LEVER_DN)
K(stick, 24.6, loc=(2.0, 1.55, 0.05), rx=0, ry=90, rz=15)
face(M, 22.2, M_LEV, (LEVER_UP.x - 1.0, M_LEV[1]))   # ينظران للأمام مباشرة كي لا تتلاصق الرأسان
face(S, 22.0, S_LEV, (LEVER_UP.x - 1.0, S_LEV[1]))
for kk in KIDS:
    pose(kk, 22.45, spine=(0, 0, 0), a=(-115, 0), b=(-115, 0), la=0, lb=0)
    pose(kk, 22.95, spine=(8, 0, 0), a=(-118, 0), b=(-118, 0))
    pose(kk, 23.65, spine=(36, 0, 0), a=(-80, 0), b=(-80, 0), la=-15, lb=-15)
    pose(kk, 24.15, spine=(36, 0, 0), a=(-80, 0), b=(-80, 0), la=-15, lb=-15)
EVENTS["whoosh"].append(23.1)
K(GRATE, 22.95, ry=0)
K(GRATE, 23.65, ry=-100)
EVENTS["clank"].append(23.65)
rest(M, 24.5)

# 23.5–29: سند يجلب الدلو ويُنزله بالحبل، والصغيرة تقفز فيه
rest(S, 24.4)
walk(S, 24.4, 25.0, [S_LEV, (BUCKET_DOWN[0] + 0.35, BUCKET_DOWN[1] - 0.1)], step=0.3)
face(S, 25.0, (BUCKET_DOWN[0] + 0.35, BUCKET_DOWN[1] - 0.1), BUCKET_DOWN)
pose(S, 25.05, spine=(0, 0, 0), b=(0, 0))
pose(S, 25.3, spine=(55, 0, 0), b=(-70, -5))
pose(S, 25.55, spine=(0, 0, 0), b=(-30, -5))
follow(bucket, S, 1, 25.32, 26.1, offset=(0, -0.02, -0.3))
walk(S, 25.55, 26.1, [(BUCKET_DOWN[0] + 0.35, BUCKET_DOWN[1] - 0.1), S_LOWER], step=0.3, arms=False)
face(S, 26.15, S_LOWER, (0, 0))
pose(S, 26.3, spine=(40, 0, 0), head=(28, 0, 0), b=(-80, -5), a=(-35, 10), la=-22, lb=-22)
pose(S, 28.3, spine=(40, 0, 0), head=(28, 0, 0), b=(-80, -5), a=(-35, 10), la=-22, lb=-22)
K(bucket, 26.3, loc=(0.0, -0.08, 0.35))
K(bucket, 26.9, loc=(0.0, -0.02, WATER_Z1 - 0.07))
EVENTS["splash"].append(26.9)
K(LOST["root"], 25.6, loc=(0.2, 0.1, WATER_Z1 + 0.02), rz=-200)
K(LOST["root"], 27.0, loc=(0.2, 0.1, WATER_Z1 + 0.02), rz=-200)
K(LOST["root"], 27.25, loc=(0.1, 0.03, WATER_Z1 + 0.26), rz=-180)
K(LOST["root"], 27.45, loc=(0.0, -0.02, WATER_Z1 - 0.06), rz=-180)
EVENTS["peep"].extend([27.0, 27.5])
K(bucket, 27.6, loc=(0.0, -0.02, WATER_Z1 - 0.07))
K(LOST["root"], 27.6, loc=(0.0, -0.02, WATER_Z1 - 0.06))
pose(S, 28.6, spine=(15, 0, 0), b=(-115, -5), head=(5, 0, 0))
K(bucket, 28.6, loc=(0.0, -0.12, 0.55))
K(LOST["root"], 28.6, loc=(0.0, -0.12, 0.56))
K(bucket, 29.0, loc=(0.35, -1.45, 0.035))
K(LOST["root"], 29.0, loc=(0.35, -1.45, 0.045), rz=-110)
pose(S, 29.0, spine=(35, 0, 0), b=(-60, -5))

# 29–33: الصغيرة تعود إلى أمها، والطفلان يتبادلان كفّاً بكفّ
K(LOST["root"], 29.15, loc=(0.35, -1.45, 0.045), rz=-110)
K(LOST["root"], 29.35, loc=(0.55, -1.42, 0.03), rz=-110)
waddle(LOST, 29.35, 30.5, (0.55, -1.42, 0.03), (1.55, -0.6, 0.03), step=0.13)
waddle(MOM, 28.6, 29.5, (MOM_REST[0], MOM_REST[1], 0.03), (1.0, 0.82, 0.03), step=0.2)
waddle(MOM, 29.5, 30.0, (1.0, 0.82, 0.03), (2.05, -0.35, 0.03), step=0.2)
K(MOM["root"], 30.45, rz=heading((2.05, -0.35), (1.55, -0.6)))
for d, mid, end in ((DUCKLINGS[0], (1.2, 1.0), (2.25, 0.25)), (DUCKLINGS[1], (1.4, 1.25), (2.6, 0.5))):
    i = DUCKLINGS.index(d)
    waddle(d, 28.8, 29.7, (D_REST[i][0], D_REST[i][1], 0.03), (mid[0], mid[1], 0.03), step=0.15)
    waddle(d, 29.7, 30.3, (mid[0], mid[1], 0.03), (end[0], end[1], 0.03), step=0.15)
for w, sx in zip(MOM["wings"], (1, -1)):
    K(w, 30.45, ry=0)
    K(w, 30.85, ry=70 * sx)
    K(w, 32.2, ry=70 * sx)
    K(w, 32.6, ry=0)
K(MOM["neck"], 30.5, rx=0)
K(MOM["neck"], 30.9, rx=35)
K(MOM["neck"], 32.2, rx=35)
K(MOM["neck"], 32.6, rx=0)
quack(MOM, 30.6, big=False)
for t in (30.9, 31.5, 32.1):
    quack(LOST, t, big=False)
walk(M, 28.0, 29.6, [M_LEV, (1.6, -1.1), M_FIVE], step=0.3)
rest(S, 29.2)
walk(S, 29.4, 30.2, [S_LOWER, S_FIVE], step=0.3)
face(M, 30.3, M_FIVE, S_FIVE)
face(S, 30.3, S_FIVE, M_FIVE)
rest(M, 30.3)
rest(S, 30.3)
# ذراع ميراي +x وذراع سند -x هما في جهة الكاميرا حين يتقابلان
pose(M, 31.15, b=(-105, 0))
pose(S, 31.15, a=(-105, 0))
pose(M, 31.5, b=(-95, 0))
pose(S, 31.5, a=(-95, 0))
EVENTS["clap"].append(31.5)
pop_sparks(31.55, (0.1, -2.05, 1.25), radius=0.7)
for kk, p in ((S, S_FIVE), (M, M_FIVE)):
    rz = heading(p, M_FIVE if kk is S else S_FIVE)
    place(kk, 31.5, p, rz)
    place(kk, 31.78, (p[0], p[1], 0.2), rz)
    place(kk, 32.05, p, rz)
pose(M, 32.2, b=(0, 0))
pose(S, 32.2, a=(0, 0))
blink(M, 32.4)

# 33–35: عائلة البط تمشي في صف، والطفلان خلفها يقلّدان مشيتها، والصغيرة تقترب من الفتحة ثانية
waddle(MOM, 32.7, 35.0, (2.05, -0.35, 0.03), (4.6, 0.1, 0.03), step=0.22)
waddle(DUCKLINGS[0], 32.8, 35.0, (2.25, 0.25, 0.03), (4.1, 0.1, 0.03), step=0.15)
waddle(DUCKLINGS[1], 32.9, 35.0, (2.6, 0.5, 0.03), (3.6, 0.1, 0.03), step=0.15)
waddle(LOST, 32.8, 34.6, (1.55, -0.6, 0.03), (hx + 0.12, -0.05, 0.03), step=0.13)
K(LOST["root"], 34.9, rz=heading((hx + 0.12, -0.05), (0, 0)))
K(LOST["body"], 34.6, rx=0)
K(LOST["body"], 34.95, rx=-28)
for kk, p in ((M, M_FIVE), (S, S_FIVE)):
    for i, t in enumerate(frange(32.6, 35.01, 0.22)):
        sg = 1 if i % 2 else -1
        place(kk, t, (p[0] + 0.12 * i, p[1] + 0.02 * i, 0.03 * (i % 2)), 90)
        pose(kk, t, spine=(8, 12 * sg, 0), a=(-15, 45), b=(-15, -45), la=20 * sg, lb=-20 * sg)
EVENTS["peep"].append(34.95)

# الأجسام التي تتبع اليد، ثم الحبل من يد سند إلى مقبض الدلو
for obj, kk, i, t0, t1, off in FOLLOWS:
    for f in range(F(t0), F(t1) + 1, 2):
        scene.frame_set(f)
        obj.location = kk["hands"][i].matrix_world.translation + Vector(off)
        obj.keyframe_insert("location", frame=f)
for f in range(F(26.25), F(29.0) + 1, 2):
    scene.frame_set(f)
    hpos = S["hands"][1].matrix_world.translation
    top = bucket.matrix_world.translation + Vector((0, 0, 0.36))
    d = hpos - top
    rope.location = (hpos + top) / 2
    rope.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    rope.scale = (0.012, 0.012, max(0.01, d.length))
    for pth in ("location", "rotation_euler", "scale"):
        rope.keyframe_insert(pth, frame=f)
for t, hide in ((0, True), (26.2, True), (26.3, False), (29.05, True)):
    rope.hide_render = hide
    rope.keyframe_insert("hide_render", frame=F(t))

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
    (0.0, 2.2, (1.5, -2.7, 0.85), (1.0, -2.9, 0.9), (0.5, 0.0, 0.15), (0.0, 0.0, 0.1), 30),
    (2.2, 6.6, (-1.5, -9.0, 2.6), (-0.8, -8.6, 2.5), (-3.2, 0.0, 0.9), (-0.5, -0.4, 0.8), 34),
    (6.6, 8.6, (-0.6, 4.2, 2.3), (-0.5, 4.0, 2.2), (0.0, -0.8, 0.8), (0.0, -0.8, 0.75), 34),
    (8.6, 10.2, (GAP_X + 0.05, 0.55, 0.8), (GAP_X + 0.03, 0.5, 0.72), (GAP_X, -0.05, -0.55), (GAP_X, -0.05, -0.55), 28),
    (10.2, 11.6, (0.0, 1.05, 0.25), (0.0, 1.0, 0.22), (0.0, -0.9, 1.3), (0.0, -0.9, 1.25), 18),
    (11.6, 17.5, (1.9, 4.4, 2.3), (1.6, 4.2, 2.2), (0.0, -0.6, 0.8), (-0.1, -0.7, 0.75), 34),
    (17.5, 20.4, (0.2, 4.8, 2.3), (0.7, 4.6, 2.2), (-0.4, -0.9, 1.25), (0.4, -0.3, 1.1), 32),
    (20.4, 23.8, (-2.6, -1.7, 1.9), (-2.3, -1.6, 1.85), (1.9, 0.0, 1.0), (1.6, 0.0, 0.9), 30),
    (23.8, 26.2, (2.4, -6.4, 2.2), (2.2, -6.2, 2.1), (0.8, -0.6, 0.6), (0.4, -0.6, 0.6), 34),
    (26.2, 28.8, (0.2, 0.8, 2.3), (0.15, 0.75, 2.1), (0.0, -0.05, -0.4), (0.0, -0.1, 0.1), 22),
    (28.8, 33.0, (0.9, -7.6, 2.0), (0.7, -7.4, 1.9), (0.6, -0.8, 1.25), (0.6, -0.9, 1.2), 34),
    (33.0, 35.0, (3.4, -7.0, 1.7), (3.0, -6.6, 1.6), (1.2, -0.4, 0.6), (0.8, -0.3, 0.5), 30),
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
    ap.add_argument("--out", default="build/ep09/frames")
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
