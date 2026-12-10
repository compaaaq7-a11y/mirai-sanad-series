"""سند وميراي: الجرو أضاع كرته! (حلقة سينمائية ثلاثية الأبعاد ≈ 95 ثانية لليوتيوب، أفقية 16:9، بلا تعليق صوتي).

الجرو «بندق» يجد سريره بلا كرته الحمراء فيبكي. سند يبحث مذعوراً، وميراي تعلّمهم أن يهدؤوا بنفَس عميق،
ثم تظهر آثار أقدام مضيئة يتبعونها على رؤوس الأصابع (عطسة عند الزهور، وسند يتزحلق!) حتى الشجيرات،
فيُخرج سند بطة مطاطية، وتبحث ميراي في الأماكن المنخفضة فتجد الكرة تحت المقعد. احتفال، ثم تقفز الكرة
من فم الجرو مرة أخرى فتعيدها ميراي، وختام هادئ بلعبة «أحضِر الكرة».
الدرس: اهدأ، تتبّع خطواتك، وابحث في الأماكن المنخفضة. أسلوب سينمائي: شمس العصر وضوء خلفي، بشرة ناعمة يعبرها الضوء، فرو مخملي، عمق ميدان وضبابية حركة.

    python blender/ep11_lost_ball.py --still 0.5,9,22,40,49.5,59.3,64.5,88 --res 960x540 --samples 8 --out build/ep11/stills
    python blender/ep11_lost_ball.py --frames 1 60 --res 1280x720 --samples 24 --out build/ep11/frames
    python blender/ep11_lost_ball.py --events build/ep11/events.json --anchors build/ep11/anchors.json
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
DURATION = 95.0
random.seed(23)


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

from collections import defaultdict
EVENTS: dict = defaultdict(list)

# ============================================================ المواد (ألوان أنمي صافية)
GRASS = mat("grass", "#6CC24A", 0.85)
GRASS_D = mat("grass_dark", "#4FA83E", 0.85)
WALL = mat("wall", "#F6E6C8", 0.8)
TRIM = mat("trim", "#D9885F", 0.7)
ROOF = mat("roof", "#C6503F", 0.6)
WIN_F = mat("win_frame", "#FFFFFF", 0.5)
WIN_G = mat("win_glass", "#A8DCF7", 0.2, emit=0.25)
DOOR = mat("door", "#7B5236", 0.6)
PICKET = mat("picket", "#FFFDF6", 0.6)
DH_BLUE = mat("doghouse", "#4FA3DB", 0.6)
DH_ROOF = mat("doghouse_roof", "#F05A45", 0.5)
HOLE = mat("hole", "#2A1C14", 0.9)
PLATE = mat("plate", "#FFD23F", 0.5)
BED_R = mat("bed_ring", "#E9566B", 0.7)
BED_C = mat("bed_cushion", "#FFF0D6", 0.8)
BOWL = mat("bowl", "#3FB6A8", 0.4)
SOIL = mat("soil", "#7A4B2A", 0.9)
STONE = mat("stone", "#D8D0C2", 0.8)
LEAF = mat("leaves", "#4FAE45", 0.65)
HEDGE = mat("hedge", "#3C9A45", 0.7)
HEDGE_L = mat("hedge_light", "#5DBB4F", 0.7)
BARK = mat("bark", "#7A4B2A", 0.85)
SLIDE = mat("slide", "#FFC93C", 0.35)
SLIDE_R = mat("slide_rail", "#E4553F", 0.5)
BENCH = mat("bench", "#C98B4E", 0.7)
IRON = mat("iron", "#3B3F45", 0.45)
CLOUD = mat("cloud", "#FFFFFF", 0.9, emit=0.25)
HILL = mat("hill", "#8ACB62", 0.9)
SHINE = mat("shine", "#FFFFFF", 0.1, emit=3.0)
SPARK = mat("spark", "#FFD95A", 0.3, emit=6.0)
PAW_GLOW = mat("paw_glow", "#FFC94A", 0.3, emit=5.0)
PETALS = [mat(f"petal{i}", c, 0.5) for i, c in enumerate(["#FF6FA3", "#FFFFFF", "#B98CFF", "#FF8A3D", "#FFE14D"])]
FLOWER_C = mat("flower_center", "#FFD23F", 0.5)
# الجرو
PUP = mat("pup_fur", "#EDAA57", 0.7)
PUP_W = mat("pup_white", "#FFF6EA", 0.7)
PUP_EAR = mat("pup_ear", "#B96A2E", 0.7)
PUP_EYE = mat("pup_eyeW", "#FFFFFF", 0.3)
PUP_IRIS = mat("pup_iris", "#5A3214", 0.3)
PUP_PUPIL = mat("pup_pupil", "#1A0D05", 0.25)
NOSE = mat("pup_nose", "#2B1A12", 0.3)
TONGUE = mat("pup_tongue", "#FF7D93", 0.5)
BLUSH = mat("pup_blush", "#FF9AA6", 0.6)
COLLAR = mat("collar", "#2F7BE0", 0.5)
GOLD = mat("gold_tag", "#FFCB3A", 0.3, emit=0.4)
TEAR = mat("tear", "#7FD0FF", 0.1, emit=1.2)
# الكرة والبطة
BALL_R = mat("ball_red", "#F23A3A", 0.35)
BALL_W = mat("ball_white", "#FFFFFF", 0.4)
DUCK = mat("rubber_duck", "#FFD733", 0.3)
DUCK_B = mat("duck_bill", "#FF8A1F", 0.4)
DUCK_E = mat("duck_eye", "#120A05", 0.2)
CONF = [mat(f"confetti{i}", c, 0.5, emit=0.3) for i, c in enumerate(["#FF5C8A", "#FFD23F", "#4FC3F7", "#7CDB5A", "#B98CFF", "#FF8A3D"])]


def slab(name, x0, x1, y0, y1, z0, z1, m, parent=None):
    return part("cube", name, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), m, parent)


# ============================================================ الحديقة الخلفية لبيت الجرو
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 4, 0))
lawn = bpy.context.object
lawn.name = "lawn"
lawn.scale = (60, 60, 1)
lawn.data.materials.append(GRASS)
# بقع عشب أغمق وخصلات صغيرة (أسلوب أنمي مسطّح)
for i in range(150):
    x, y = random.uniform(-7, 7), random.uniform(-4, 5.3)
    if -2.4 < x < -1.0 and 0.5 < y < 2.6:
        continue
    for k in range(3):
        a = k * 120 + random.uniform(-25, 25)
        h = random.uniform(0.07, 0.13)
        rod(f"tuft{i}_{k}", (x, y, 0), (x + 0.03 * cos(radians(a)), y + 0.03 * sin(radians(a)), h), 0.012, GRASS_D, kind="taper")

# جدار البيت خلف الحديقة: نوافذ وباب وسقف
WY = 5.2
slab("house_wall", -9, 9, WY, WY + 0.4, 0, 3.6, WALL)
slab("house_trim", -9, 9, WY - 0.03, WY, 0, 0.35, TRIM)
part("cube", "house_roof", (0, WY + 0.6, 3.9), (18.6, 1.6, 0.18), ROOF, rot=(-22, 0, 0))
for i, x in enumerate((-4.6, -0.2, 4.2)):
    slab(f"win{i}_frame", x - 0.75, x + 0.75, WY - 0.06, WY, 1.35, 2.75, WIN_F)
    slab(f"win{i}_glass", x - 0.64, x + 0.64, WY - 0.08, WY - 0.05, 1.46, 2.64, WIN_G)
    slab(f"win{i}_bar_v", x - 0.03, x + 0.03, WY - 0.1, WY - 0.07, 1.46, 2.64, WIN_F)
    slab(f"win{i}_bar_h", x - 0.64, x + 0.64, WY - 0.1, WY - 0.07, 2.02, 2.08, WIN_F)
    slab(f"win{i}_sill", x - 0.85, x + 0.85, WY - 0.18, WY, 1.28, 1.36, TRIM)
    for j, dx in enumerate((-0.3, 0.0, 0.3)):                     # أصيص زهور تحت النافذة
        part("ball", f"win{i}_pot_flower{j}", (x + dx, WY - 0.12, 1.45), 0.11, PETALS[(i + j) % 5])
slab("door", 1.9, 2.9, WY - 0.05, WY, 0, 2.3, DOOR)
slab("door_frame", 1.8, 3.0, WY - 0.03, WY, 0, 2.4, WIN_F)
part("ball", "door_knob", (2.75, WY - 0.08, 1.1), 0.05, GOLD)
# أشجار خلف الجدار وتلال وغيوم أنمي
for i, (x, y, r) in enumerate([(-7.5, 7.5, 1.6), (-2.5, 8.5, 1.9), (6.8, 7.8, 1.7), (2.8, 9.5, 1.5)]):
    part("taper", f"bg_trunk{i}", (x, y, 2.2), (0.25, 0.25, 4.4), BARK)
    for j, (dx, dz, rr) in enumerate([(0, 4.6, r), (0.9 * r, 4.1, r * 0.75), (-0.9 * r, 4.2, r * 0.8), (0.2, 5.4, r * 0.7)]):
        part("ico", f"bg_crown{i}_{j}", (x + dx, y, dz), (rr, rr * 0.9, rr * 0.85), LEAF)
for i, (x, y, r) in enumerate([(-16, 45, 15), (8, 50, 18), (26, 42, 13), (-34, 40, 11)]):
    part("sphere", f"hill{i}", (x, y, -r * 0.55), (r * 1.6, r, r), HILL)
for i, (x, z) in enumerate([(-7, 11), (2, 13), (9, 10.5), (-2, 15.5)]):
    for j in range(6):
        r = random.uniform(1.0, 1.8)
        part("ball", f"cloud{i}_{j}", (x + j * 1.1 - 2.7, 34, z + random.uniform(-0.3, 0.6) + (0.6 if 1 < j < 4 else 0)),
             (r, r * 0.6, r * 0.75), CLOUD)

# سياج أبيض مدبّب على الجانبين
for side in (-1, 1):
    X = side * 6.3
    for j in range(36):
        y = -4.0 + j * 0.26
        slab(f"picket{side}_{j}", X - 0.03, X + 0.03, y - 0.05, y + 0.05, 0, 0.95, PICKET)
        part("cube", f"picket_tip{side}_{j}", (X, y, 0.95), (0.06, 0.071, 0.071), PICKET, rot=(45, 0, 0))
    for z in (0.3, 0.72):
        slab(f"rail{side}_{z}", X - 0.05 * side - 0.02, X - 0.05 * side + 0.02, -4.0, 5.2, z - 0.04, z + 0.04, PICKET)

# بيت الجرو + سريره + صحنه
DH = Vector((-1.7, 2.15, 0))
slab("dh_body", DH.x - 0.7, DH.x + 0.7, DH.y - 0.6, DH.y + 0.6, 0, 1.0, DH_BLUE)
for s in (-1, 1):
    part("cube", f"dh_roof{s}", (DH.x + s * 0.42, DH.y, 1.22), (0.95, 1.4, 0.08), DH_ROOF, rot=(0, s * 35, 0))
part("cube", "dh_ridge", (DH.x, DH.y, 1.5), (0.08, 1.42, 0.08), DH_ROOF)
part("cube", "dh_gable", (DH.x, DH.y - 0.6, 1.0), (0.98, 0.04, 0.98), DH_BLUE, rot=(0, 45, 0))
part("sphere", "dh_hole", (DH.x, DH.y - 0.6, 0.38), (0.32, 0.03, 0.4), HOLE)
slab("dh_hole_cut", DH.x - 0.34, DH.x + 0.34, DH.y - 0.63, DH.y - 0.58, 0, 0.38, HOLE)
slab("dh_plate", DH.x - 0.25, DH.x + 0.25, DH.y - 0.66, DH.y - 0.62, 0.86, 1.0, PLATE)
part("ball", "dh_plate_paw", (DH.x, DH.y - 0.67, 0.93), (0.04, 0.01, 0.04), DH_ROOF)
BED = Vector((-1.7, 0.95, 0))
part("cyl", "bed_ring", (BED.x, BED.y, 0.08), (0.62, 0.55, 0.16), BED_R)
part("cyl", "bed_cushion", (BED.x, BED.y, 0.12), (0.5, 0.44, 0.1), BED_C)
part("bucket", "bowl", (0.35, 2.4, 0.09), (0.18, 0.18, 0.18), BOWL)
part("ball", "bowl_kibble", (0.35, 2.4, 0.16), (0.13, 0.13, 0.03), DOOR)

# حوض زهور
FB = (-0.2, 1.9, 2.75, 3.55)
slab("flowerbed", FB[0], FB[1], FB[2], FB[3], 0, 0.12, SOIL)
for i in range(16):
    u = i / 15
    for y in (FB[2] - 0.06, FB[3] + 0.06):
        part("ball", f"fb_stone{i}_{y:.1f}", (FB[0] + (FB[1] - FB[0]) * u, y, 0.07), (0.09, 0.07, 0.07), STONE)
for n in range(22):
    x, y = random.uniform(FB[0] + 0.12, FB[1] - 0.12), random.uniform(FB[2] + 0.1, FB[3] - 0.1)
    h = random.uniform(0.35, 0.6)
    pm = PETALS[n % 5]
    rod(f"stem{n}", (x, y, 0.1), (x, y, h), 0.015, LEAF)
    part("sphere", f"leafy{n}", (x + 0.05, y, h * 0.55), (0.06, 0.02, 0.025), LEAF, rot=(0, -30, 0))
    part("ball", f"fc{n}", (x, y - 0.01, h), (0.045, 0.03, 0.045), FLOWER_C)
    for k in range(5):
        a = k * 2 * math.pi / 5
        part("sphere", f"fp{n}_{k}", (x + 0.07 * cos(a), y, h + 0.07 * sin(a)), (0.055, 0.018, 0.035), pm,
             rot=(0, -math.degrees(a), 0))

# زحليقة صفراء
SL_TOP = Vector((3.6, 2.2, 1.25))
SL_BOT = Vector((2.0, 2.2, 0.18))
for s in (-1, 1):
    for dx in (0, 0.5):
        rod(f"slide_post{s}_{dx}", (SL_TOP.x + dx, SL_TOP.y + s * 0.27, 0), (SL_TOP.x + dx, SL_TOP.y + s * 0.27, SL_TOP.z + 0.45), 0.035, SLIDE_R)
slab("slide_platform", SL_TOP.x - 0.02, SL_TOP.x + 0.52, SL_TOP.y - 0.3, SL_TOP.y + 0.3, SL_TOP.z - 0.04, SL_TOP.z + 0.04, SLIDE)
for i in range(5):
    z = 0.25 * (i + 1)
    rod(f"rung{i}", (SL_TOP.x + 0.5, SL_TOP.y - 0.27, z), (SL_TOP.x + 0.5, SL_TOP.y + 0.27, z), 0.025, SLIDE_R)
d = SL_TOP - SL_BOT
ch = part("cube", "slide_chute", (SL_TOP + SL_BOT) / 2, (d.length, 0.5, 0.05), SLIDE)
ch.rotation_euler = (0, math.atan2(d.z, d.x), 0)
for s in (-1, 1):
    rod(f"slide_rail{s}", (SL_BOT.x, SL_BOT.y + s * 0.26, SL_BOT.z + 0.08), (SL_TOP.x, SL_TOP.y + s * 0.26, SL_TOP.z + 0.1), 0.03, SLIDE)
slab("slide_lip", SL_BOT.x - 0.25, SL_BOT.x + 0.05, SL_BOT.y - 0.25, SL_BOT.y + 0.25, 0.1, 0.16, SLIDE)

# سياج شجيرات (التحوّط) — مخبأ البطة المطاطية
HG = (4.0, 5.6, -0.55, 0.55)
for i in range(7):
    for j in range(3):
        x = HG[0] + 0.15 + i * 0.24 + random.uniform(-0.05, 0.05)
        y = HG[2] + 0.2 + j * 0.36
        r = random.uniform(0.33, 0.42)
        part("ico", f"hedge{i}_{j}", (x, y, 0.55 + random.uniform(-0.05, 0.1)), (r, r, r * 1.05), HEDGE if (i + j) % 3 else HEDGE_L)
for i in range(6):
    part("ball", f"hedge_berry{i}", (HG[0] + 0.3 + i * 0.25, HG[2] - 0.02, 0.5 + 0.25 * sin(i * 2.1)), 0.04, PETALS[0])

# مقعد الحديقة — الكرة الضائعة تحته!
BN = (1.4, 3.0, -1.6, -1.15)
BN_Z = 0.66
for x in (BN[0] + 0.12, BN[1] - 0.12):
    for y in (BN[2] + 0.06, BN[3] - 0.06):
        slab(f"bench_leg{x:.1f}_{y:.1f}", x - 0.04, x + 0.04, y - 0.04, y + 0.04, 0, BN_Z, IRON)
for j in range(3):
    y0 = BN[2] + j * 0.155
    slab(f"bench_seat{j}", BN[0], BN[1], y0, y0 + 0.13, BN_Z, BN_Z + 0.05, BENCH)
for x in (BN[0] + 0.12, BN[1] - 0.12):
    slab(f"bench_backpost{x:.1f}", x - 0.035, x + 0.035, BN[3] - 0.04, BN[3] + 0.03, BN_Z, BN_Z + 0.6, IRON)
for j in range(2):
    slab(f"bench_back{j}", BN[0], BN[1], BN[3] - 0.03, BN[3] + 0.02, BN_Z + 0.25 + j * 0.2, BN_Z + 0.38 + j * 0.2, BENCH)
BALL_HIDE = Vector((2.35, -1.38, 0.13))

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
KS = 0.78                                # حجم الطفلين نسبةً إلى الحديقة (كانا أضخم من بيت الجرو والمقعد)
for _k in KIDS:
    _k["root"].scale = (KS, KS, KS)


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


def walk(k, t0, t1, pts, step=0.36, lift=0.07, swing=28, arm=24, arms=True, ev="steps"):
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
            EVENTS[ev].append(round(t, 3))


def blink(k, t):
    for s in (-1, 1):
        for nm in (f"{k['name']}_eyeW{s}", f"{k['name']}_iris{s}", f"{k['name']}_pupil{s}", f"{k['name']}_hl{s}"):
            o = bpy.data.objects[nm]
            sc = o.scale.copy()
            for tt, f in ((t - 0.06, 1), (t, 0.1), (t + 0.08, 1)):
                o.scale = (sc.x, sc.y, sc.z * f)
                o.keyframe_insert("scale", frame=F(tt))
            o.scale = sc

# ============================================================ الجرو «بندق» (مجسّم أصلي، الوجه نحو -Y)
PS = 1.45                     # حجم الجرو نسبةً إلى الطفلين
HIP_Z = 0.25


def puppy(name="pup"):
    root = empty(name, (0, 0, 0))
    root.scale = (PS,) * 3
    body = empty(f"{name}_body", (0, 0.12, HIP_Z), root)          # المحور عند الورك: الجلوس يرفع الصدر
    part("sphere", f"{name}_torso", (0, -0.12, 0.04), (0.15, 0.25, 0.15), PUP, body)
    part("sphere", f"{name}_spot", (0.06, -0.06, 0.15), (0.09, 0.12, 0.05), PUP_EAR, body, rot=(0, 25, 0))
    part("sphere", f"{name}_chest", (0, -0.31, 0.0), (0.1, 0.07, 0.12), PUP_W, body)
    head = empty(f"{name}_headpivot", (0, -0.3, 0.14), body)
    part("sphere", f"{name}_head", (0, -0.04, 0.13), (0.17, 0.155, 0.155), PUP, head)
    part("sphere", f"{name}_blaze", (0, -0.15, 0.19), (0.035, 0.03, 0.08), PUP_W, head)
    part("sphere", f"{name}_muzzle", (0, -0.16, 0.06), (0.09, 0.08, 0.065), PUP_W, head)
    part("sphere", f"{name}_nose", (0, -0.238, 0.095), (0.032, 0.022, 0.024), NOSE, head)
    part("ball", f"{name}_nose_hl", (0.01, -0.258, 0.105), (0.01, 0.005, 0.007), SHINE, head)
    mouth = part("sphere", f"{name}_mouth", (0, -0.222, 0.035), (0.035, 0.012, 0.008), NOSE, head)
    tongue = part("sphere", f"{name}_tongue", (0, -0.228, 0.012), (0.026, 0.016, 0.0002), TONGUE, head)
    mouthpt = empty(f"{name}_mouthpt", (0, -0.27, 0.02), head)
    collar = part("cyl", f"{name}_collar", (0, 0.01, -0.03), (0.105, 0.1, 0.035), COLLAR, head, rot=(62, 0, 0))
    part("ball", f"{name}_tag", (0, -0.075, -0.085), (0.028, 0.012, 0.028), GOLD, head)
    eyes, brows, ears, tears = [], [], [], []
    for sx in (-1, 1):
        e = empty(f"{name}_eye{sx}", (0.068 * sx, -0.135, 0.15), head)
        part("sphere", f"{name}_eyeW{sx}", (0, 0, 0), (0.05, 0.024, 0.06), PUP_EYE, e)
        part("sphere", f"{name}_iris{sx}", (0, -0.016, -0.004), (0.04, 0.014, 0.05), PUP_IRIS, e)
        part("sphere", f"{name}_pupil{sx}", (0, -0.025, -0.006), (0.024, 0.008, 0.03), PUP_PUPIL, e)
        part("ball", f"{name}_hl{sx}", (-0.012 * sx, -0.034, 0.018), (0.014, 0.006, 0.016), SHINE, e)
        part("ball", f"{name}_hl2{sx}", (0.012 * sx, -0.034, -0.02), (0.007, 0.004, 0.007), SHINE, e)
        eyes.append(e)
        brows.append(part("sphere", f"{name}_brow{sx}", (0.068 * sx, -0.14, 0.225), (0.032, 0.01, 0.009), PUP_EAR, head))
        part("sphere", f"{name}_blush{sx}", (0.112 * sx, -0.12, 0.075), (0.03, 0.01, 0.017), BLUSH, head)
        ep = empty(f"{name}_earpivot{sx}", (0.125 * sx, 0.0, 0.24), head)
        part("sphere", f"{name}_ear{sx}", (0.035 * sx, 0, -0.1), (0.055, 0.03, 0.125), PUP_EAR, ep, rot=(0, 18 * sx, 0))
        ears.append(ep)
        # دموع أنمي: خطّان تحت العينين + قطرات تسقط
        tr = part("sphere", f"{name}_tearstream{sx}", (0.075 * sx, -0.15, 0.06), (0.016, 0.01, 0.0001), TEAR, head)
        drops = [part("ball", f"{name}_tear{sx}_{k}", (0.09 * sx, -0.16, 0.0), 0.0001, TEAR, head) for k in range(5)]
        tears.append((tr, drops))
    legs = []
    for fy, tag in ((-0.25, "f"), (0.0, "b")):
        for sx in (-1, 1):
            lp = empty(f"{name}_leg{tag}{sx}", (0.085 * sx, fy, -0.04), body)
            rod(f"{name}_legrod{tag}{sx}", (0, 0, 0), (0, 0, -0.16), 0.042, PUP, lp)
            part("sphere", f"{name}_paw{tag}{sx}", (0, -0.025, -0.185), (0.048, 0.065, 0.032), PUP_W, lp)
            legs.append(lp)
    tail = empty(f"{name}_tailpivot", (0, 0.11, 0.07), body, rot=(-30, 0, 0))
    rod(f"{name}_tailrod", (0, 0, 0), (0, 0, 0.15), 0.028, PUP, tail, kind="taper")
    part("ball", f"{name}_tailtip", (0, 0, 0.16), 0.03, PUP_W, tail)
    return {"root": root, "body": body, "head": head, "mouth": mouth, "tongue": tongue, "mouthpt": mouthpt,
            "eyes": eyes, "brows": brows, "ears": ears, "tears": tears, "legs": legs, "tail": tail}


PUPPY = puppy()
P = PUPPY


def p_at(t, xy, rz=0.0, z=0.0, rx=0.0):
    K(P["root"], t, loc=(xy[0], xy[1], z), rx=rx, rz=rz)


def p_pose(t, body=None, head=None, ears=None, mouth=None, tongue=None, legs=None, brows=None):
    """body/head: (rx, ry, rz) — rx سالبة ترفع الصدر/الرأس. ears: زاوية الأذن (0 متدلّية، 60 منتصبة).
    legs: (fl, fr, bl, br) دوران rx. brows: سالبة = حزن (الطرف الداخلي يرتفع)."""
    if body is not None:
        K(P["body"], t, rx=body[0], ry=body[1], rz=body[2])
    if head is not None:
        K(P["head"], t, rx=head[0], ry=head[1], rz=head[2])
    if ears is not None:
        e = ears if isinstance(ears, (tuple, list)) else (ears, ears)
        for ep, sx, a in zip(P["ears"], (-1, 1), e):
            K(ep, t, ry=-sx * a)
    if mouth is not None:
        K(P["mouth"], t, s=(0.035, 0.012, 0.008 + 0.035 * mouth))
    if tongue is not None:
        K(P["tongue"], t, s=(0.026, 0.016, 0.0002 + 0.04 * tongue))
    if legs is not None:
        for lp, a in zip(P["legs"], legs):
            K(lp, t, rx=a)
    if brows is not None:
        for b, sx in zip(P["brows"], (-1, 1)):
            K(b, t, ry=brows * sx)


def p_eyes(t, s=1.0, squint=1.0):
    """s: حجم العين (1.35 = صدمة)، squint: 0.25 = عينان مغمضتان فرحاً."""
    for e in P["eyes"]:
        K(e, t, s=(s, s, s * squint))


def p_sit(t):
    p_pose(t, body=(-32, 0, 0), legs=(32, 32, -78, -78))


def p_stand(t):
    p_pose(t, body=(0, 0, 0), legs=(0, 0, 0, 0))


def wag(t0, t1, amp=35, rate=0.12):
    for i, tt in enumerate(frange(t0, t1, rate)):
        K(P["tail"], tt, rx=-30, ry=amp if i % 2 else -amp)
    K(P["tail"], t1, rx=-30, ry=0)


def droop_tail(t):
    K(P["tail"], t, rx=-115, ry=0)


def trot(t0, t1, pts, step=0.16, z=0.0, ev="paws", lift=0.04):
    segs = [(Vector((*pts[i], 0)), Vector((*pts[i + 1], 0))) for i in range(len(pts) - 1)]
    total = sum((b - a).length for a, b in segs)
    n = max(2, int(round((t1 - t0) / step)))
    rz = 0.0
    for i in range(n + 1):
        u = i / n
        t = t0 + (t1 - t0) * u
        dd = total * u
        for a, b in segs:
            L = (b - a).length
            if dd <= L + 1e-6 or (a, b) == segs[-1]:
                p = a + (b - a) * (dd / L if L else 0)
                rz = heading(a, b)
                break
            dd -= L
        up = i % 2 == 1 and i < n
        p_at(t, (p.x, p.y), rz, z + (lift if up else 0))
        sg = 0 if i == n else (1 if i % 2 else -1)
        p_pose(t, legs=(30 * sg, -30 * sg, -30 * sg, 30 * sg))
        if i > 0 and not up:
            EVENTS[ev].append(round(t, 3))
    return rz


def tears_on(t0, t1):
    for tr, drops in P["tears"]:
        K(tr, t0, s=(0.016, 0.01, 0.0001))
        K(tr, t0 + 0.3, s=(0.02, 0.012, 0.075))
        K(tr, t1 - 0.3, s=(0.02, 0.012, 0.075))
        K(tr, t1, s=(0.016, 0.01, 0.0001))
        bx = tr.location.x * 1.2
        for k, dr in enumerate(drops):
            for c, tt in enumerate(frange(t0 + 0.2 + k * 0.17, t1 - 0.3, 0.85)):
                K(dr, tt - 0.01, loc=(bx, -0.16, 0.0), s=0.0001)
                K(dr, tt, loc=(bx, -0.16, 0.0), s=0.018)
                K(dr, tt + 0.5, loc=(bx * 1.6, -0.2, -0.3), s=0.013)
                K(dr, tt + 0.51, s=0.0001)


def p_blink(t):
    for e in P["eyes"]:
        sc = e.scale.copy()
        for tt, f in ((t - 0.06, 1), (t, 0.1), (t + 0.08, 1)):
            e.scale = (sc.x, sc.y, sc.z * f)
            e.keyframe_insert("scale", frame=F(tt))
        e.scale = sc


# ============================================================ الكرة والبطة المطاطية والأثر المضيء والزينة
ball = empty("ball")
part("sphere", "ball_body", (0, 0, 0), 0.13, BALL_R, ball)
bpy.ops.mesh.primitive_torus_add(major_radius=0.131, minor_radius=0.022, major_segments=40, minor_segments=8)
_st = bpy.context.object
_st.name = "ball_stripe"
for _p in _st.data.polygons:
    _p.use_smooth = True
_st.data.materials.append(BALL_W)
_st.parent = ball
_st.rotation_euler = (radians(70), radians(20), 0)
part("ball", "ball_hl", (-0.05, -0.08, 0.08), (0.03, 0.015, 0.02), SHINE, ball)

duck = empty("duck")
duck_sq = empty("duck_sq", (0, 0, 0), duck)
part("sphere", "duck_body", (0, 0.02, 0.07), (0.12, 0.15, 0.09), DUCK, duck_sq)
part("sphere", "duck_head", (0, -0.08, 0.18), 0.075, DUCK, duck_sq)
part("sphere", "duck_bill", (0, -0.155, 0.17), (0.045, 0.04, 0.018), DUCK_B, duck_sq)
part("sphere", "duck_tail", (0, 0.15, 0.12), (0.04, 0.05, 0.04), DUCK, duck_sq, rot=(-40, 0, 0))
for sx in (-1, 1):
    part("ball", f"duck_eye{sx}", (0.04 * sx, -0.135, 0.205), 0.014, DUCK_E, duck_sq)
    part("sphere", f"duck_wing{sx}", (0.1 * sx, 0.03, 0.09), (0.03, 0.08, 0.05), DUCK, duck_sq)

idea = empty("idea_star")
part("star", "idea_star_mesh", (0, 0, 0), 0.17, SPARK, idea, rot=(90, 0, 0))
idea.scale = (0.001,) * 3
sparks = [part("star", f"spark{i}", (0, 0, 0), 0.0001, SPARK, rot=(90, 0, i * 36)) for i in range(12)]


def pop_sparks(t, center, radius=0.6, ev="sparkle"):
    EVENTS[ev].append(round(t, 3))
    for i, sp in enumerate(sparks):
        a = i * 2 * math.pi / len(sparks)
        K(sp, t - 0.01, loc=center, s=0.0001)
        K(sp, t, loc=center, s=0.09)
        K(sp, t + 0.45, loc=(center[0] + radius * cos(a), center[1] - 0.2, center[2] + radius * sin(a)), s=0.07)
        K(sp, t + 0.75, s=0.0001)


def sweat_drop(k, t0, t1):
    """قطرة عرق أنمي زرقاء بجانب الرأس."""
    sd = empty(f"{k['name']}_sweat_{t0}", (0.52, -0.22, 0.62), k["head"])
    part("sphere", f"{k['name']}_sweat_body_{t0}", (0, 0, 0), (0.06, 0.03, 0.08), TEAR, sd)
    K(sd, t0 - 0.01, loc=(0.52, -0.22, 0.66), s=0.001)
    K(sd, t0 + 0.12, loc=(0.52, -0.22, 0.66), s=1.0)
    K(sd, t1 - 0.12, loc=(0.54, -0.22, 0.5), s=1.0)
    K(sd, t1, loc=(0.54, -0.22, 0.48), s=0.001)
    EVENTS["sweat"].append(round(t0, 3))


# أثر الأقدام المضيء: من السرير حتى سياج الشجيرات
TRAIL = [(BED.x + 0.3, BED.y + 0.15), (-0.7, 1.75), (0.0, 2.25), (1.0, 2.35), (1.75, 1.55), (2.7, 1.15),
         (3.35, 0.75), (3.9, 0.3)]
prints = []
_segs = [(Vector((*TRAIL[i], 0)), Vector((*TRAIL[i + 1], 0))) for i in range(len(TRAIL) - 1)]
_dist, _side = 0.0, 1
for a, b in _segs:
    L = (b - a).length
    dirv = (b - a).normalized()
    perp = Vector((-dirv.y, dirv.x, 0))
    while _dist < L:
        p = a + dirv * _dist + perp * 0.07 * _side
        pp = empty(f"print{len(prints)}", (p.x, p.y, 0.012), rot=(0, 0, math.degrees(math.atan2(dirv.y, dirv.x)) - 90))
        part("sphere", f"print_pad{len(prints)}", (0, 0, 0), (0.055, 0.045, 0.006), PAW_GLOW, pp)
        for j, dx in enumerate((-0.045, -0.016, 0.016, 0.045)):
            part("sphere", f"print_toe{len(prints)}_{j}", (dx, 0.06 - abs(dx) * 0.4, 0), (0.017, 0.02, 0.006), PAW_GLOW, pp)
        pp.scale = (0.001,) * 3
        prints.append(pp)
        _dist += 0.32
        _side = -_side
    _dist -= L

confetti = []
for i in range(80):
    c = part("cube", f"confetti{i}", (0, 0, -5), (0.05, 0.03, 0.004), CONF[i % len(CONF)])
    confetti.append(c)

# ============================================================ الحمل: من يمسك الكرة/البطة في كل لحظة
CARRY: dict = {}


def carry(obj, t0, holder, off=(0, 0, 0), rot=(0, 0, 0), s=1.0, blend=0.0, arc=0.0, yaw_of=None):
    m = Matrix.Translation(Vector(off)) @ Euler([radians(v) for v in rot]).to_matrix().to_4x4()
    CARRY.setdefault(obj, []).append((t0, (holder, yaw_of), m, s, blend, arc))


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

# ============================================================ القصة (≈ 95 ثانية، يوتيوب أفقي)
S, M = SANAD, MIRAI
PB = (BED.x, BED.y)                       # الجرو فوق سريره
PZ_BED = 0.1
S_IN, M_IN = (2.0, 4.85), (2.6, 4.85)     # يخرجان من باب البيت
S1, M1 = (-2.8, 1.3), (-0.8, 1.15)
S_PEEK = (-2.85, 1.95)                    # بجانب بيت الجرو (لا فوق السرير)
S_BOWL = (0.8, 2.1)
S_FB = (1.65, 2.3)
S2 = (-2.95, 0.4)
M_C = (-0.85, -0.15)                       # ميراي أمام الجرو تعلّمهم التنفّس
S_H = (3.55, -0.35)
M_H = (0.55, -2.25)                        # أمام المقعد من اليسار: تنحني وتنظر تحته
P_H = (3.2, 0.9)
S_F, M_F = (3.95, -2.1), (0.95, -2.1)
P_F = (2.45, -2.3)
SNEAK = dict(spine=(16, 0, 0), a=(-70, 28), b=(-70, -28))


def look_down(k, t, amt=22):
    pose(k, t, head=(amt, 0, 0))


def hold(k, t, p, target):
    face(k, t, p, target)


def kid_jump(k, t, p, rz, h=0.42, arms=True):
    ex0 = {"a": (-20, 0), "b": (-20, 0)} if arms else {}
    ex1 = {"a": (-170, 15), "b": (-170, -15)} if arms else {}
    place(k, t, p, rz)
    pose(k, t, spine=(10, 0, 0), la=-15, lb=-15, **ex0)
    place(k, t + 0.22, (p[0], p[1], h), rz)
    pose(k, t + 0.22, spine=(-6, 0, 0), la=-25, lb=10, **ex1)
    place(k, t + 0.45, p, rz)
    pose(k, t + 0.45, spine=(0, 0, 0), la=0, lb=0)
    EVENTS["jump"].append(round(t + 0.05, 3))
    EVENTS["land"].append(round(t + 0.45, 3))


def breathe(t0, t1):
    """شهيق (الذراعان للأعلى، صدر الجرو ينتفخ) ثم زفير."""
    tm = (t0 + t1) / 2
    for k in KIDS:
        pose(k, t0, a=(0, 0), b=(0, 0), head=(0, 0, 0), spine=(0, 0, 0))
        pose(k, tm, a=(-165, 30), b=(-165, -30), head=(-12, 0, 0), spine=(-6, 0, 0))
        pose(k, t1, a=(0, 0), b=(0, 0), head=(0, 0, 0), spine=(0, 0, 0))
    K(P["root"], t0, s=PS)
    K(P["root"], tm, s=PS * 1.08)
    K(P["root"], t1, s=PS)
    p_pose(tm, head=(-15, 0, 0), ears=40)
    p_pose(t1, head=(0, 0, 0), ears=20)
    EVENTS["breath_in"].append(round(t0, 3))
    EVENTS["breath_out"].append(round(tm, 3))


# ---- 0–5: الخطّاف — الجرو على سريره الفارغ… أين كرتي؟! ----
p_at(0, PB, 0, PZ_BED)
p_sit(0)
p_pose(0, head=(24, 0, 0), ears=60, mouth=0.6, tongue=0, brows=-5)
p_eyes(0, 1.38)
K(P["tail"], 0, rx=-30, ry=0)
EVENTS["shock"].append(0.0)
for i, tt in enumerate(frange(0.08, 0.6, 0.06)):
    p_pose(tt, body=(-32, 0, 3 if i % 2 else -3))
p_pose(0.6, body=(-32, 0, 0), head=(5, 0, 0), mouth=0.2)
p_pose(0.85, ears=8, brows=-28, mouth=0.35)
p_eyes(0.85, 1.15)
droop_tail(0.9)
tears_on(0.9, 20.5)
EVENTS["whimper"].append(1.0)
p_pose(1.8, head=(0, 0, 35))                                           # يبحث بعينيه يميناً ويساراً
p_pose(2.4, head=(0, 0, -35))
p_pose(3.0, head=(0, 0, 30))
p_pose(3.5, head=(10, 0, 0))
for i, tt in enumerate(frange(3.6, 7.6, 0.34)):                        # ينشج
    p_pose(tt, head=(10 if i % 2 else 3, 0, 0), mouth=0.5 if i % 2 else 0.25)
place(S, 0, (S_IN[0], S_IN[1], -6), 0)          # داخل البيت (خارج الكادر) حتى يخرجا من الباب
rest(S, 0)
place(M, 0, (M_IN[0], M_IN[1], -6), 0)
rest(M, 0)
place(S, 4.35, (S_IN[0], S_IN[1], -6), 0)
place(M, 4.75, (M_IN[0], M_IN[1], -6), 0)
carry(ball, 0, BALL_HIDE)
carry(duck, 0, (4.45, -0.3, 0.3), rot=(0, 0, 60), s=1.8)

# ---- 4.5–13: سند وميراي يخرجان من البيت ويواسيان الجرو ----
walk(S, 4.4, 7.6, [S_IN, (-0.6, 4.0), (-3.1, 2.9), S1], step=0.26, lift=0.09)
walk(M, 4.8, 8.0, [M_IN, (2.1, 4.0), (-0.65, 4.0), (-0.45, 2.15), M1], step=0.26, lift=0.09)
hold(S, 7.7, S1, PB)
hold(M, 8.1, M1, PB)
rest(S, 7.7)
rest(M, 8.1)
pose(S, 8.3, a=(-45, 38), b=(-45, -38), head=(0, 10, 0))               # ما الذي حدث؟
pose(S, 9.2, a=(0, 0), b=(0, 0), head=(0, 0, 0))
pose(M, 8.5, spine=(30, 0, 0), head=(15, 0, 0), a=(-80, 10))
for i, tt in enumerate(frange(8.7, 10.3, 0.32)):                       # تمسح على رأسه
    pose(M, tt, a=(-86 if i % 2 else -72, 10))
    if i % 2 == 0:
        EVENTS["pat"].append(round(tt, 3))
pose(M, 10.5, spine=(0, 0, 0), head=(0, 0, 0), a=(0, 0))
p_pose(8.4, head=(-18, 0, 30), ears=14)                                # يرفع رأسه نحو ميراي
p_eyes(8.4, 1.2)
p_blink(9.4)
p_pose(10.6, head=(32, 0, 0), ears=8)                                  # يشير بأنفه إلى السرير الفارغ
EVENTS["whimper2"].append(10.7)
look_down(S, 10.8)
look_down(M, 10.8)
pose(S, 11.6, head=(0, 0, 0), b=(-160, -10))                           # يحكّ رأسه
pose(S, 12.6, b=(0, 0))
pose(M, 11.8, head=(0, 0, 0))
p_pose(12.4, head=(0, 0, 0), ears=10)

# ---- 13–20: سند يبحث مذعوراً في كل مكان… وميراي تفكّر ----
EVENTS["panic"].append(13.0)
walk(S, 13.0, 13.5, [S1, S_PEEK], step=0.16, lift=0.12, swing=40, arm=50)
hold(S, 13.55, S_PEEK, (DH.x - 0.2, DH.y - 0.6))
pose(S, 13.7, spine=(55, 0, 0), head=(15, 0, 0), a=(-40, 20), b=(-40, -20))
for i, tt in enumerate(frange(13.9, 14.7, 0.2)):
    pose(S, tt, head=(15, 0, 20 if i % 2 else -20))
pose(S, 14.8, spine=(0, 0, 0), head=(0, 0, 0), a=(-30, 30), b=(-30, -30))
sweat_drop(S, 14.8, 19.8)
walk(S, 14.9, 15.9, [S_PEEK, (-3.05, -0.1), (-0.1, -0.05), (0.45, 1.5), S_BOWL], step=0.16, lift=0.12, swing=40, arm=50)
hold(S, 15.95, S_BOWL, (0.35, 2.4))
pose(S, 16.0, spine=(45, 0, 0), head=(20, 0, 0), a=(-60, 0), b=(-60, 0))
EVENTS["panic"].append(16.3)
pose(S, 16.5, spine=(0, 0, 0), head=(0, 0, 0))
walk(S, 16.6, 17.2, [S_BOWL, S_FB], step=0.16, lift=0.12, swing=40, arm=50)
hold(S, 17.25, S_FB, (1.65, 3.1))
pose(S, 17.3, spine=(35, 0, 0), head=(15, 0, -25))
pose(S, 17.6, head=(15, 0, 25))
pose(S, 17.85, spine=(0, 0, 0), head=(0, 0, 0))
walk(S, 17.9, 18.7, [S_FB, (0.6, 0.15), (-1.1, -0.05), S2], step=0.16, lift=0.12, swing=40, arm=50)
for i, tt in enumerate(frange(18.75, 19.4, 0.09)):                     # يدور حول نفسه
    place(S, tt, S2, (i + 1) * 60)
pose(S, 18.8, a=(-165, 20), b=(-165, -20))
place(S, 19.5, S2, 0)
for i, tt in enumerate(frange(19.5, 20.3, 0.16)):                      # دوخة
    pose(S, tt, spine=(0, 10 if i % 2 else -10, 0), head=(0, 12 if i % 2 else -12, 0), a=(-20, 40), b=(-20, -40))
pose(S, 20.4, spine=(0, 0, 0), head=(0, 0, 0), a=(0, 0), b=(0, 0))
EVENTS["dizzy"].append(19.5)
M_W = (2.5, 0.55)                                                       # تبتعد لتراقب سند من جانب الحديقة (مسافة بينهما)
walk(M, 13.2, 14.4, [M1, (0.6, 0.6), M_W], step=0.3)
hold(M, 14.45, M_W, (M_W[0] - 0.4, M_W[1] - 1))
pose(M, 14.5, head=(-8, 14, 0), b=(-128, -38), a=(-25, 25))            # يدها تحت ذقنها
pose(M, 15.5, head=(-8, -14, 0))
pose(M, 17.5, head=(-8, 14, 0))
p_pose(13.2, head=(-5, 0, -40))                                         # الجرو يتابع سند بعينيه
p_pose(15.2, head=(-5, 0, 35))
p_pose(17.3, head=(-12, 0, 50))
p_pose(18.4, head=(-5, 0, -40))
K(idea, 20.0, loc=(M_W[0], M_W[1] - 0.05, 2.05), s=0.001)
K(idea, 20.15, s=1.4)
K(idea, 20.7, s=1.0)
K(idea, 20.9, s=0.001)
EVENTS["idea"].append(20.05)
pose(M, 20.1, head=(0, 0, 0), b=(-172, -5), a=(0, 0))                  # فكرة!

# ---- 20.5–27: «اهدأ أولاً»: نفَسٌ عميق معاً ----
walk(M, 20.7, 22.0, [M_W, (0.8, 0.05), M_C], step=0.34)
hold(M, 22.05, M_C, (M_C[0], M_C[1] - 1))
rest(M, 22.05)
hold(S, 21.0, S2, (S2[0] + 0.3, S2[1] - 1))
p_pose(21.5, head=(-10, 0, 0), ears=20, brows=-8, mouth=0.1)
p_eyes(21.5, 1.0)
breathe(22.2, 24.0)
breathe(24.2, 26.0)
p_pose(26.1, brows=8, mouth=0.3)
p_eyes(26.0, 1.0, 0.3)
p_eyes(26.6, 1.0, 1.0)
K(P["tail"], 26.2, rx=-30, ry=0)
EVENTS["calm"].append(26.1)

# ---- 26.5–31: «لنتتبّع خطواته!» — الأثر المضيء ----
hold(M, 26.5, M_C, PB)
pose(M, 26.7, spine=(18, 0, 0), head=(20, 0, 0), b=(-55, 0))            # تشير إلى الأرض
EVENTS["magic"].append(26.8)
for i, pp in enumerate(prints):
    t = 27.0 + i * 0.16
    K(pp, t - 0.01, s=0.001)
    K(pp, t + 0.08, s=1.35)
    K(pp, t + 0.2, s=1.0)
    K(pp, 55.0 + i * 0.02, s=1.0)
    K(pp, 55.4 + i * 0.02, s=0.001)
    if i % 3 == 0:
        EVENTS["trail"].append(round(t, 3))
p_pose(27.3, head=(-20, 0, 0), ears=50, brows=0, mouth=0.4)
p_eyes(27.3, 1.25)
pose(S, 27.8, a=(-40, 30), b=(-40, -30), head=(10, 0, 0))              # مندهش
pose(S, 28.8, a=(0, 0), b=(0, 0), head=(0, 0, 0))
pose(M, 28.0, spine=(0, 0, 0), head=(0, 0, 0), b=(0, 0))
p_stand(29.0)
p_at(29.0, PB, 0, PZ_BED)
p_at(29.3, (PB[0] + 0.2, PB[1] + 0.05), -60, 0)
p_pose(29.5, head=(35, 0, 0), mouth=0.1)
EVENTS["sniff"].append(29.5)
p_eyes(29.6, 1.0)
wag(29.4, 31.0, amp=30, rate=0.13)
p_pose(30.4, head=(-15, 0, 30), mouth=0.5, ears=55)
EVENTS["bark"].append(30.5)

# ---- 31–47: على رؤوس الأصابع نتبع الأثر ----
P_PATH = [(PB[0] + 0.2, PB[1] + 0.05)] + TRAIL[1:-1] + [P_H]
trot(31.2, 35.0, P_PATH[:4], step=0.22)
p_pose(35.1, head=(30, 0, -50), ears=25)                               # يشمّ زهرة
EVENTS["sniff"].append(35.2)
p_pose(35.9, head=(-25, 0, -30), ears=60, mouth=0.2)                   # آآآ…
p_eyes(35.9, 1.0, 0.25)
p_pose(36.25, head=(30, 0, -10), ears=5, mouth=0.9)                   # …تشو!
K(P["root"], 36.25, loc=(P_PATH[3][0], P_PATH[3][1] + 0.12, 0))
EVENTS["sneeze"].append(36.2)
pop_sparks(36.3, (P_PATH[3][0] - 0.3, P_PATH[3][1] + 0.1, 0.55), radius=0.35, ev="petals")
p_pose(36.7, head=(0, 0, 0), ears=30, mouth=0.3)
p_eyes(36.8, 1.0, 1.0)
p_pose(37.0, head=(0, 0, 20))
p_pose(37.4, head=(0, 0, -20))
trot(37.6, 45.8, P_PATH[3:], step=0.24)
wag(31.2, 45.8, amp=22, rate=0.16)
for tt in (39.0, 41.2, 43.4, 45.0):
    p_pose(tt, head=(30, 0, 0), ears=20, mouth=0.1)
    p_pose(tt + 0.5, head=(10, 0, 0))
    EVENTS["sniff"].append(round(tt + 0.1, 3))
# ميراي
M_PATH1 = [M_C, (-0.3, 0.85), (0.3, 1.45)]
walk(M, 31.6, 35.2, M_PATH1, step=0.42, lift=0.1, swing=20, arms=False, ev="tiptoe")
pose(M, 31.6, **SNEAK)
pose(M, 35.1, **SNEAK)
hold(M, 35.3, M_PATH1[-1], P_PATH[3])
pose(M, 36.4, spine=(0, 0, 0), head=(0, 10, 0), a=(-120, 30), b=(0, 0))   # تضحك وتغطي فمها
EVENTS["giggle"].append(36.5)
pose(M, 37.0, a=(-150, 10))                                            # «شششش»
pose(M, 37.5, **SNEAK)
M_PATH2 = [M_PATH1[-1], (0.3, 0.3), (0.4, -0.5), (0.45, -1.4), M_H]
walk(M, 37.8, 46.0, M_PATH2, step=0.42, lift=0.1, swing=20, arms=False, ev="tiptoe")
pose(M, 45.9, **SNEAK)
pose(M, 46.2, spine=(0, 0, 0), a=(0, 0), b=(0, 0))
for tt in frange(38.0, 45.6, 0.84):
    pose(M, tt, head=(0, 0, 22))
    pose(M, tt + 0.42, head=(0, 0, -22))
pose(M, 46.2, head=(0, 0, 0))
# سند: يتبع الأثر… ثم يرى الزحليقة فيتزحلق!
S_PATH1 = [S2, (-2.0, -0.3), (-1.3, -0.3), (-0.9, -0.15)]
walk(S, 32.0, 36.0, S_PATH1, step=0.42, lift=0.1, swing=20, arms=False, ev="tiptoe")
pose(S, 32.0, **SNEAK)
pose(S, 35.9, **SNEAK)
pose(S, 36.4, spine=(0, 0, 0), head=(0, 0, 0), a=(-100, 30), b=(-100, -30))   # يقفز من العطسة
EVENTS["boing"].append(36.35)
walk(S, 37.0, 38.6, [S_PATH1[-1], (0.6, -0.45), (2.7, 0.2), (3.7, 1.0), (4.42, 2.2)], step=0.25)
LAD = (4.42, 2.2)
rz_l = heading(LAD, (3.0, 2.2))
place(S, 38.7, (LAD[0], LAD[1], 0), rz_l + 180)                        # يصعد السلّم
for i, tt in enumerate(frange(38.8, 39.9, 0.22)):
    z = 0.25 * (i + 1)
    place(S, tt, (LAD[0], LAD[1], min(z, 1.2)), rz_l + 180)
    sg = 1 if i % 2 else -1
    pose(S, tt, a=(-150 + 15 * sg, 0), b=(-150 - 15 * sg, 0), la=-40 * (i % 2), lb=-40 * (1 - i % 2))
EVENTS["climb"] += [38.8, 39.25, 39.7]
place(S, 40.1, (3.85, SL_TOP.y, SL_TOP.z), rz_l)
pose(S, 40.1, spine=(-10, 0, 0), a=(-30, 30), b=(-30, -30), la=-85, lb=-85)   # يجلس أعلى الزحليقة
place(S, 40.45, (3.6, SL_TOP.y, SL_TOP.z - 0.05), rz_l)
EVENTS["slide"].append(40.5)
place(S, 41.3, (SL_BOT.x + 0.05, SL_BOT.y, SL_BOT.z - 0.05), rz_l)
pose(S, 40.6, a=(-170, 25), b=(-170, -25), head=(-15, 0, 0))            # «ووووي!»
place(S, 41.55, (1.5, 2.05, 0.25), rz_l)
pose(S, 41.55, la=-30, lb=-30)
place(S, 41.8, (1.3, 1.95, 0), rz_l)
pose(S, 41.8, spine=(0, 0, 0), la=0, lb=0, a=(-160, 20), b=(-160, -20), head=(0, 0, 0))
EVENTS["land"].append(41.8)
EVENTS["laugh"].append(41.9)
pose(S, 42.4, a=(0, 0), b=(0, 0))
pose(M, 42.0, head=(0, 18, 0))                                         # ميراي تهزّ رأسها مبتسمة
pose(M, 42.3, head=(0, -18, 0))
pose(M, 42.6, head=(0, 0, 0))
S_PATH2 = [(1.3, 1.95), (2.0, 0.85), (2.6, -0.55), S_H]
walk(S, 42.6, 46.6, S_PATH2, step=0.42, lift=0.1, swing=20, arms=False, ev="tiptoe")
pose(S, 42.6, **SNEAK)
pose(S, 46.5, **SNEAK)
pose(S, 46.8, spine=(0, 0, 0), a=(0, 0), b=(0, 0))
p_at(45.9, P_H, heading(P_H, (4.6, 0.3)))
p_pose(46.0, head=(-10, 0, 0), ears=55, mouth=0.4)
p_stand(46.0)
EVENTS["bark"].append(46.1)

# ---- 47–53: سند يبحث داخل الشجيرات… فيُخرج بطة مطاطية! ----
hold(S, 46.9, S_H, (4.6, -0.2))
pose(S, 47.2, spine=(48, 0, 0), head=(10, 0, 0), a=(-95, 10), b=(-95, -10))
for i, tt in enumerate(frange(47.4, 48.9, 0.12)):
    pose(S, tt, spine=(48, 8 if i % 2 else -8, 0))
EVENTS["rustle"].append(47.4)
pose(S, 49.1, spine=(0, 0, 0), a=(-30, 0), b=(-168, -5), head=(-15, 0, 0))     # يرفعها منتصراً!
carry(duck, 49.0, S["hands"][1], (0, -0.05, 0.02), s=1.8, blend=0.2)
hold(S, 49.2, S_H, (S_H[0] - 0.6, S_H[1] - 1))
EVENTS["tada"].append(49.2)
K(duck_sq, 49.6, s=1.0)
K(duck_sq, 49.75, s=(1.2, 1.2, 0.7))
K(duck_sq, 49.9, s=1.0)
EVENTS["squeak"].append(49.75)
p_pose(50.3, head=(0, 28, 0), ears=(60, 15))                           # الجرو يميل رأسه متعجّباً
EVENTS["boing"].append(50.3)
EVENTS["wahwah"].append(50.6)
sweat_drop(S, 50.6, 53.0)
blink(S, 51.0)
pose(S, 51.3, b=(-120, -5), head=(0, 0, 0))
K(duck_sq, 51.7, s=1.0)
K(duck_sq, 51.85, s=(1.2, 1.2, 0.7))
K(duck_sq, 52.0, s=1.0)
EVENTS["squeak"].append(51.85)
p_pose(52.1, head=(0, -24, 0), ears=(15, 60))
p_pose(53.0, head=(0, 0, 0), ears=40)
pose(S, 53.1, b=(-160, -20), head=(0, 0, 0))                          # يعيد البطة إلى الشجيرات
pose(S, 53.45, b=(-40, -10))
carry(duck, 53.4, (4.5, -0.15, 0.35), rot=(0, 0, 60), s=1.8, blend=0.45, arc=0.6)
EVENTS["whoosh"].append(53.4)
pose(S, 53.9, b=(0, 0))
hold(M, 46.3, M_H, (S_H[0], S_H[1]))
pose(M, 50.4, spine=(8, 0, 0), head=(0, 12, 0), a=(-120, 30))          # تكتم ضحكتها
EVENTS["giggle"].append(50.9)
pose(M, 51.8, spine=(0, 0, 0), head=(0, 0, 0), a=(0, 0))

# ---- 53–58: ميراي تبحث في الأماكن المنخفضة ----
hold(M, 53.2, M_H, (M_H[0] - 1, M_H[1] - 0.3))
pose(M, 53.4, head=(-25, 0, 0))                                        # فوق؟ لا…
pose(M, 54.2, head=(0, 0, 0))
pose(M, 54.6, spine=(18, 0, 0), head=(30, 0, 0), a=(-20, 10), b=(-20, -10))   # تنحني…
hold(M, 55.2, M_H, (M_H[0] - 1, M_H[1] + 0.2))
hold(M, 55.9, M_H, (M_H[0] + 0.3, M_H[1] - 1))
hold(M, 56.6, M_H, (BALL_HIDE.x, BALL_HIDE.y))
pose(M, 56.7, spine=(20, 0, 0), head=(34, 0, 0))
pop_sparks(57.1, (BALL_HIDE.x, BALL_HIDE.y - 0.15, 0.3), radius=0.3, ev="spot")
pose(M, 57.3, a=(-60, 0))
pose(M, 57.7, spine=(10, 0, 0), head=(0, 0, 0), a=(-80, 0))
p_pose(57.6, head=(0, 0, 0), ears=60)
p_eyes(57.6, 1.3)
pose(S, 57.7, head=(0, 0, 25))

# ---- 58–62: وجدناها! الجرو يندفع تحت المقعد ويخرج بالكرة ----
EVENTS["whoosh"].append(58.2)
trot(58.2, 58.9, [P_H, (3.0, -0.2), (2.35, -0.5)], step=0.12, lift=0.08)
p_at(58.95, (2.35, -0.55), 0)
p_pose(58.95, body=(14, 0, 0), head=(30, 0, 0), ears=10, legs=(-20, -20, 10, 10), mouth=0.8)
p_at(59.1, (2.35, -0.72), 0, -0.06)
carry(ball, 59.1, P["mouthpt"], (0, -0.03, 0), s=1.0, blend=0.08)
EVENTS["found"].append(59.1)
p_pose(59.3, body=(0, 0, 0), head=(-10, 0, 0), mouth=0.9, legs=(0, 0, 0, 0))
p_eyes(59.3, 1.3)
pop_sparks(59.4, (2.35, -1.3, 0.7), radius=0.7)
p_at(59.4, (2.35, -0.6), 0, 0)
trot(59.45, 60.3, [(2.35, -0.6), (3.35, -0.8), (3.35, -1.95), P_F], step=0.12)
p_at(60.35, P_F, 0)
p_sit(60.4)
p_pose(60.4, head=(-8, 0, 0), ears=50, brows=10)
p_eyes(60.5, 1.0, 0.28)
wag(60.3, 63.0, amp=45, rate=0.08)
walk(S, 59.3, 60.6, [S_H, (4.15, -1.0), S_F], step=0.28)
walk(M, 59.0, 60.6, [M_H, (0.8, -2.3), M_F], step=0.28)
hold(S, 60.7, S_F, (P_F[0], P_F[1] - 0.6))
hold(M, 60.7, M_F, (P_F[0], P_F[1] - 0.6))
rest(S, 60.7)
rest(M, 60.7)
pose(S, 60.7, b=(-30, -5))
for kk, p in ((S, S_F), (M, M_F)):
    rz = heading(p, (P_F[0], P_F[1] - 0.6))
    for t in (61.1, 61.9):
        kid_jump(kk, t, p, rz, arms=kk is M)
EVENTS["bark"].append(60.8)

# ---- 63–74: احتفال: قصاصات ملوّنة، لعقات، ضحك ورقصة ----
carry(ball, 62.9, (P_F[0], P_F[1] - 0.35, 0.13), blend=0.25, arc=0.15)
p_pose(62.9, head=(20, 0, 0), mouth=0.2)
p_pose(63.2, head=(-10, 0, 0), mouth=0.7, tongue=1.0)
EVENTS["confetti"].append(63.0)
for i, c in enumerate(confetti):
    x0 = random.uniform(0.2, 4.5)
    y0 = random.uniform(-2.9, -0.9)
    z0 = random.uniform(2.6, 3.8)
    tf = random.uniform(2.6, 4.0)
    dims = tuple(c.scale)
    K(c, 62.95, loc=(x0, y0, z0), s=0.001, rx=0, ry=0, rz=0)
    K(c, 63.05, s=dims)
    for j in range(1, 5):
        u = j / 4
        K(c, 63.05 + tf * u, loc=(x0 + 0.25 * sin(i + j * 1.7), y0, z0 * (1 - u) + 0.01),
          rx=random.uniform(0, 720) * u, ry=random.uniform(0, 540) * u, rz=random.uniform(0, 360) * u)
    K(c, 69.0, s=dims)
    K(c, 69.2, s=0.001)
pose(S, 63.1, b=(-150, -10))
pose(S, 63.6, b=(0, 0))
# يقفز نحو ميراي ويلعق خدّها
trot(63.8, 64.3, [P_F, (M_F[0] + 0.55, M_F[1] - 0.15)], step=0.15)
rz_m = heading((M_F[0] + 0.55, M_F[1] - 0.15), M_F)
p_at(64.35, (M_F[0] + 0.45, M_F[1] - 0.12), rz_m, 0.1)
p_pose(64.35, body=(-62, 0, 0), legs=(-70, -70, 0, 0), head=(-25, 0, 0), tongue=1.0, mouth=0.8)
hold(M, 64.2, M_F, (M_F[0] + 0.5, M_F[1] - 0.1))
pose(M, 64.4, spine=(14, 0, 0), head=(10, 0, 0), a=(-60, 25), b=(-60, -25))
for i, tt in enumerate(frange(64.5, 65.3, 0.14)):
    p_pose(tt, head=(-25, 0, 12 if i % 2 else -12))
EVENTS["lick"].append(64.55)
EVENTS["giggle"].append(64.6)
pose(M, 65.4, spine=(-8, 0, 0), head=(-18, 0, 0), a=(-150, 30), b=(-40, -10))
p_at(65.45, (M_F[0] + 0.45, M_F[1] - 0.12), rz_m, 0)
p_pose(65.45, body=(0, 0, 0), legs=(0, 0, 0, 0), head=(0, 0, 0))
trot(65.5, 66.0, [(M_F[0] + 0.45, M_F[1] - 0.12), (S_F[0] - 0.5, S_F[1] - 0.12)], step=0.15)
rz_s = heading((S_F[0] - 0.5, S_F[1] - 0.12), S_F)
p_at(66.05, (S_F[0] - 0.45, S_F[1] - 0.12), rz_s, 0.1)
p_pose(66.05, body=(-62, 0, 0), legs=(-70, -70, 0, 0), head=(-25, 0, 0), tongue=1.0)
hold(S, 65.9, S_F, (S_F[0] - 0.5, S_F[1] - 0.1))
pose(S, 66.1, spine=(-10, 0, 0), head=(-18, 0, 0), a=(-50, 30), b=(-120, -20))
for i, tt in enumerate(frange(66.2, 66.9, 0.14)):
    p_pose(tt, head=(-25, 0, 12 if i % 2 else -12))
EVENTS["lick"].append(66.25)
EVENTS["laugh"].append(66.3)
p_at(67.0, (S_F[0] - 0.45, S_F[1] - 0.12), rz_s, 0)
p_pose(67.0, body=(0, 0, 0), legs=(0, 0, 0, 0), head=(0, 0, 0), tongue=0.6)
# رقصة فرح: خطوات جانبية وتلويح، والجرو يدور حول نفسه
for kk, p in ((S, S_F), (M, M_F)):
    hold(kk, 67.3, p, (p[0], p[1] - 1))
    rest(kk, 67.3)
    for i, tt in enumerate(frange(67.6, 72.0, 0.455)):
        dx = 0.18 if i % 2 else -0.18
        place(kk, tt, (p[0] + dx, p[1], 0.06 if i % 2 else 0), 0)
        pose(kk, tt, spine=(0, -8 if i % 2 else 8, 0), a=(-150, 40 if i % 2 else 10), b=(-150, -10 if i % 2 else -40),
             la=-15 if i % 2 else 0, lb=0 if i % 2 else -15)
        EVENTS["steps"].append(round(tt, 3))
P_SPIN = (S_F[0] - 0.45, S_F[1] - 0.12)
for i, tt in enumerate(frange(67.6, 71.6, 0.2)):
    p_at(tt, (P_SPIN[0] - 1.1 * min(1, (tt - 67.6) / 1.2), P_SPIN[1] - 0.25), rz_s + (i + 1) * 45, 0.12 if i % 2 else 0)
    p_pose(tt, legs=(25, 25, -25, -25) if i % 2 else (0, 0, 0, 0), tongue=1.0, mouth=0.8)
EVENTS["bark"].append(68.4)
p_eyes(64.3, 1.0, 0.28)
# صورة جماعية: قفزة أخيرة معاً
for kk, p in ((S, S_F), (M, M_F)):
    kid_jump(kk, 72.3, p, 0)
p_at(72.3, (P_F[0], P_F[1] - 0.3), 0, 0)
p_pose(72.3, body=(0, 0, 0), legs=(0, 0, 0, 0))
p_at(72.55, (P_F[0], P_F[1] - 0.3), 0, 0.45)
p_pose(72.55, legs=(-40, -40, 40, 40), ears=70, mouth=1.0, tongue=1.0)
p_at(72.8, (P_F[0], P_F[1] - 0.3), 0, 0)
p_pose(72.8, legs=(0, 0, 0, 0), ears=40)
pop_sparks(72.55, (P_F[0], P_F[1] - 0.6, 1.3), radius=1.2)
p_eyes(73.2, 1.0, 1.0)

# ---- 73–82: يحمل كرته عائداً… فتقفز من فمه! ثم تعيدها ميراي ----
BALL_GROUND = (P_F[0], P_F[1] - 0.35)
trot(73.4, 73.8, [(P_F[0], P_F[1] - 0.3), (BALL_GROUND[0] + 0.15, BALL_GROUND[1] + 0.35)], step=0.15)
p_pose(73.85, head=(30, 0, 0), mouth=0.8)
carry(ball, 73.9, P["mouthpt"], (0, -0.03, 0), blend=0.06)
p_pose(74.0, head=(-5, 0, 0), mouth=0.9, tongue=0)
HOME = [(BALL_GROUND[0] + 0.15, BALL_GROUND[1] + 0.35), (1.7, -2.75), (0.1, -2.7), (-0.55, -0.6), (PB[0] + 0.7, PB[1] - 0.6)]
trot(74.1, 75.9, HOME, step=0.13)
wag(74.1, 75.9, amp=40, rate=0.1)
carry(ball, 74.7, (1.0, -1.75, 0.13), blend=0.3, arc=0.55)
carry(ball, 75.05, (1.05, -0.6, 0.13), blend=0.3, arc=0.35)
carry(ball, 75.4, (1.1, 0.4, 0.13), blend=0.3, arc=0.2)
EVENTS["boing"] += [75.0, 75.35, 75.7]
p_at(76.0, (PB[0] + 0.3, PB[1] - 0.3), -40, 0.05)
p_at(76.2, PB, 0, PZ_BED)
p_sit(76.2)
p_pose(76.2, head=(0, 0, 0), ears=40, mouth=0.4, tongue=0, brows=0)
p_eyes(76.2, 1.0, 1.0)
p_pose(76.6, head=(24, 0, 0), mouth=0.6, ears=60, brows=-5)            # ينظر إلى السرير… فارغ مرة أخرى!
p_eyes(76.8, 1.38)
EVENTS["shock"].append(76.8)
for i, tt in enumerate(frange(76.85, 77.4, 0.06)):
    p_pose(tt, body=(-32, 0, 3 if i % 2 else -3))
p_pose(77.45, body=(-32, 0, 0), brows=-25, ears=10)
# ميراي تلتقط الكرة من تحت الزحليقة وتعيدها
walk(M, 75.2, 76.6, [M_F, (0.35, -1.2), (0.6, -0.05)], step=0.28)
hold(M, 76.7, (0.6, -0.05), (1.1, 0.4))
pose(M, 76.8, spine=(55, 0, 0), b=(-70, 0))
carry(ball, 77.0, M["hands"][1], (0, -0.05, -0.08), blend=0.15)
pose(M, 77.3, spine=(0, 0, 0), b=(-150, -10))
walk(M, 77.5, 78.9, [(0.6, -0.05), (-0.2, 0.2), (-0.85, 0.4)], step=0.28, arms=False)
pose(M, 77.5, a=(0, 0), b=(-150, -10))
hold(M, 79.0, (-0.85, 0.4), PB)
pose(M, 79.1, spine=(25, 0, 0), b=(-70, 0))
p_pose(78.6, head=(-15, 0, 45), ears=60, brows=10)
p_eyes(78.6, 1.25)
carry(ball, 79.4, (PB[0] + 0.25, PB[1] - 0.4, 0.25), blend=0.3)
p_pose(79.5, head=(15, 0, 0), mouth=0.8, tongue=1.0)
p_eyes(79.6, 1.0, 0.28)
wag(79.4, 82.0, amp=45, rate=0.08)
EVENTS["bark"].append(79.7)
pose(M, 79.8, spine=(0, 0, 0), b=(0, 0))
walk(S, 74.4, 78.6, [S_F, (3.5, -0.6), (1.8, 0.95), (0.9, 0.95)], step=0.3)
hold(S, 78.7, (0.9, 0.95), PB)
rest(S, 78.7)
pose(S, 80.0, a=(-40, 20), b=(-140, -10), head=(-10, 0, 0))
EVENTS["laugh"].append(80.0)
EVENTS["giggle"].append(80.3)
pose(S, 81.2, a=(0, 0), b=(-30, -5), head=(0, 0, 0))

# ---- 82–95: لعب «أحضِر الكرة» — مشهد ختامي هادئ ----
FETCH_S = (-0.4, -0.25)
FETCH_M = (-2.2, -0.3)
P_HOME = (-0.9, -1.4)
walk(S, 82.0, 83.0, [(0.9, 0.95), FETCH_S], step=0.3)
walk(M, 82.0, 83.0, [(-0.85, 0.4), (-1.2, -0.15), FETCH_M], step=0.3)
hold(S, 83.05, FETCH_S, (1.5, -0.2))
hold(M, 83.05, FETCH_M, (1.5, -1.6))
rest(S, 83.05)
rest(M, 83.05)
carry(ball, 82.3, P["mouthpt"], (0, -0.03, 0), blend=0.2)
p_stand(82.3)
trot(82.9, 83.55, [PB, (-1.3, 0.05), P_HOME], step=0.13)
for n, t in enumerate((83.6, 87.6, 91.4)):
    far = (1.9 + 0.4 * n, -0.3 + 0.5 * (n % 2))
    carry(ball, t, S["hands"][1], (0, -0.05, -0.08), blend=0.15)
    pose(S, t + 0.1, b=(-160, -10), spine=(-8, 0, 0))
    pose(S, t + 0.5, b=(-60, -10), spine=(10, 0, 0))
    carry(ball, t + 0.5, (far[0], far[1], 0.13), blend=1.0, arc=1.4)
    EVENTS["whoosh"].append(round(t + 0.5, 3))
    EVENTS["boing"].append(round(t + 1.5, 3))
    pose(S, t + 0.9, b=(0, 0), spine=(0, 0, 0))
    trot(t + 0.6, t + 1.7, [P_HOME, (far[0] - 0.3, far[1] - 0.1)], step=0.13)
    carry(ball, t + 1.8, P["mouthpt"], (0, -0.03, 0), blend=0.1)
    trot(t + 1.9, t + 3.2, [(far[0] - 0.3, far[1] - 0.1), P_HOME], step=0.13)
    p_at(t + 3.25, P_HOME, heading(P_HOME, FETCH_S))
    wag(t + 0.6, t + 3.5, amp=40, rate=0.1)
    for i, tt in enumerate(frange(t + 0.7, t + 3.0, 0.3)):                   # ميراي تصفّق
        pose(M, tt, a=(-80, 30 if i % 2 else 8), b=(-80, -30 if i % 2 else -8))
        if i % 2:
            EVENTS["clap"].append(round(tt, 3))
    pose(M, t + 3.1, a=(0, 0), b=(0, 0))
    EVENTS["bark"].append(round(t + 3.3, 3))
for tt in (2.6, 12.0, 33.0, 44.0, 54.0, 62.5, 70.5, 81.0, 88.0):
    p_blink(tt)
for tt in (7.0, 16.0, 30.0, 40.0, 48.5, 62.0, 75.0, 86.0, 93.0):
    blink(M, tt)
for tt in (11.0, 25.0, 34.0, 45.0, 56.0, 70.0, 85.0, 92.0):
    blink(S, tt)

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
    # (t0, t1, cam0, cam1, tgt0, tgt1, lens) — أفقي 16:9، أوسع من اللقطات القريبة
    (0.0, 4.4, (-1.6, -1.4, 0.95), (-1.65, -1.15, 0.9), (-1.7, 0.95, 0.6), (-1.7, 0.95, 0.6), 24),        # صدمة الجرو
    (4.4, 8.2, (-0.3, -5.2, 1.9), (-0.6, -4.9, 1.85), (-0.3, 2.4, 1.1), (-0.6, 2.2, 1.1), 26),            # يخرجان من البيت
    (8.2, 13.0, (-1.6, -3.6, 1.45), (-1.65, -3.3, 1.4), (-1.7, 1.15, 0.95), (-1.7, 1.15, 0.95), 28),     # مواساة
    (13.0, 20.5, (-0.9, -5.0, 1.9), (-0.9, -4.8, 1.85), (-0.9, 1.5, 0.95), (-0.9, 1.5, 0.95), 24),       # بحث مذعور
    (20.5, 26.4, (-1.75, -4.4, 1.35), (-1.75, -4.1, 1.3), (-1.8, 0.45, 0.8), (-1.8, 0.45, 0.8), 26),          # نفَس عميق
    (26.4, 31.2, (0.9, -5.2, 5.2), (1.0, -4.9, 4.9), (1.0, 1.2, 0.2), (1.0, 1.2, 0.2), 22),              # الأثر المضيء
    (31.2, 37.1, (-0.8, -3.9, 1.45), (0.2, -3.7, 1.4), (-0.6, 1.4, 0.7), (0.6, 1.6, 0.7), 26),           # تسلّل + عطسة
    (37.1, 42.8, (3.25, -2.6, 2.1), (3.15, -2.4, 1.95), (3.4, 2.0, 1.35), (2.2, 1.9, 0.85), 28),              # الزحليقة
    (42.8, 46.9, (1.2, -5.4, 2.3), (2.2, -5.2, 2.3), (1.6, 1.0, 0.8), (2.9, 0.0, 0.8), 22),
    (46.9, 53.0, (4.4, -4.6, 1.7), (4.3, -4.35, 1.65), (2.7, -0.85, 0.85), (2.7, -0.85, 0.85), 22),         # البطة
    (53.0, 58.2, (2.6, -4.8, 1.15), (2.5, -4.5, 1.1), (1.6, -1.6, 0.6), (1.6, -1.6, 0.6), 24),            # الأماكن المنخفضة
    (58.2, 60.4, (3.5, -4.1, 0.85), (3.48, -3.9, 0.82), (2.2, -1.2, 0.7), (2.2, -1.2, 0.7), 20),      # وجدناها!
    (60.4, 67.3, (2.35, -6.0, 1.3), (2.35, -5.7, 1.3), (2.35, -1.9, 1.0), (2.35, -1.9, 1.0), 24),        # احتفال
    (67.3, 73.4, (2.2, -6.4, 1.6), (2.4, -6.2, 1.6), (2.3, -1.9, 1.05), (2.3, -1.9, 1.05), 24),          # رقصة
    (73.4, 76.0, (1.0, -5.6, 1.6), (0.0, -5.3, 1.6), (1.4, -0.8, 0.5), (0.2, 0.6, 0.5), 22),             # الكرة تقفز
    (76.0, 78.4, (-1.6, -1.4, 0.95), (-1.65, -1.15, 0.9), (-1.7, 0.95, 0.6), (-1.7, 0.95, 0.6), 24),     # صدمة ثانية
    (78.4, 82.0, (-1.4, -3.4, 1.4), (-1.45, -3.2, 1.35), (-1.6, 1.0, 0.9), (-1.6, 1.0, 0.9), 26),        # ميراي تعيدها
    (82.0, 95.0, (0.3, -7.2, 2.4), (0.3, -7.0, 2.35), (0.3, 0.2, 0.8), (0.3, 0.2, 0.8), 24),             # ختام: أحضِر الكرة
]
for t0, t1, c0, c1, g0, g1, lens in SHOTS:
    for f, c, g in ((F(t0), c0, g0), (F(t1) - 1, c1, g1)):
        cam.location = c
        cam.keyframe_insert("location", frame=f)
        tgt.location = g
        tgt.keyframe_insert("location", frame=f)
        cam_d.lens = lens
        cam_d.keyframe_insert("lens", frame=f)
for o in (cam, tgt, cam_d):
    ad = o.animation_data
    if ad and ad.action:
        for fc in getattr(ad.action, "fcurves", []):
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"          # حركة سينمائية: تسارع وتباطؤ ناعم داخل كل لقطة
                kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"

# ============================================================ الإضاءة والسماء
sun_d = bpy.data.lights.new("sun", "SUN")
sun_d.energy = 3.5                                         # شمس العصر: دافئة ومنخفضة وظلال أطول
sun_d.color = (1.0, 0.86, 0.66)
sun_d.angle = radians(4)
sun = link(bpy.data.objects.new("sun", sun_d))
sun.rotation_euler = (radians(56), 0, radians(-34))
rim_d = bpy.data.lights.new("rim", "SUN")                  # ضوء خلفي يرسم حدود الشخصيات بالنور
rim_d.energy = 2.2
rim_d.color = (1.0, 0.9, 0.75)
rim_d.angle = radians(6)
rim = link(bpy.data.objects.new("rim", rim_d))
rim.rotation_euler = (radians(-62), 0, radians(18))
fill_d = bpy.data.lights.new("fill", "SUN")                 # ضوء سماوي ناعم يملأ الظلال (أسلوب ep10 الثلاثي الأبعاد)
fill_d.energy = 0.55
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
ramp.color_ramp.elements[0].color = (*lin("#D6ECFF"), 1)    # أفق فاتح وقبة زرقاء
ramp.color_ramp.elements[1].color = (*lin("#5FA6EE"), 1)
wn.links.new(ramp.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 0.95


def cinematic():
    """ترقية سينمائية للمواد: بشرة ناعمة يعبرها الضوء، فرو مخملي، لمعة شعر، عشب متنوّع اللون والملمس."""
    for m in bpy.data.materials:
        if not m.use_nodes or not m.node_tree:
            continue
        nt = m.node_tree
        b = nt.nodes.get("Principled BSDF")
        if b is None:
            continue
        n = m.name.lower()
        if "skin" in n:
            b.inputs["Subsurface Weight"].default_value = 0.22
            b.inputs["Subsurface Radius"].default_value = (1.0, 0.42, 0.22)
            b.inputs["Subsurface Scale"].default_value = 0.05
            b.inputs["Roughness"].default_value = 0.5
        elif n in ("pup_fur", "pup_white", "pup_ear"):
            b.inputs["Sheen Weight"].default_value = 0.9
            b.inputs["Sheen Roughness"].default_value = 0.4
            b.inputs["Roughness"].default_value = 0.8
            tx = nt.nodes.new("ShaderNodeTexNoise"); tx.inputs["Scale"].default_value = 420; tx.inputs["Detail"].default_value = 4
            bn = nt.nodes.new("ShaderNodeBump"); bn.inputs["Strength"].default_value = 0.25
            nt.links.new(tx.outputs["Fac"], bn.inputs["Height"]); nt.links.new(bn.outputs["Normal"], b.inputs["Normal"])
        elif n.startswith("hair"):
            b.inputs["Sheen Weight"].default_value = 0.35
            b.inputs["Roughness"].default_value = 0.45
        elif n in ("grass", "grass_dark"):
            base = tuple(b.inputs["Base Color"].default_value)
            tx = nt.nodes.new("ShaderNodeTexNoise"); tx.inputs["Scale"].default_value = 3.0; tx.inputs["Detail"].default_value = 5
            rp = nt.nodes.new("ShaderNodeValToRGB")
            rp.color_ramp.elements[0].color = (base[0] * 0.78, base[1] * 0.86, base[2] * 0.7, 1)
            rp.color_ramp.elements[1].color = (min(1, base[0] * 1.25), min(1, base[1] * 1.08), base[2] * 0.75, 1)
            nt.links.new(tx.outputs["Fac"], rp.inputs["Fac"]); nt.links.new(rp.outputs["Color"], b.inputs["Base Color"])
            t2 = nt.nodes.new("ShaderNodeTexNoise"); t2.inputs["Scale"].default_value = 160; t2.inputs["Detail"].default_value = 3
            bn = nt.nodes.new("ShaderNodeBump"); bn.inputs["Strength"].default_value = 0.35
            nt.links.new(t2.outputs["Fac"], bn.inputs["Height"]); nt.links.new(bn.outputs["Normal"], b.inputs["Normal"])
            b.inputs["Sheen Weight"].default_value = 0.3


# ============================================================ الرسم
def anchors(path):
    """إحداثيات الشاشة (0..1، الأصل أسفل اليسار) لرأس الجرو والكرة في كل إطار — لمؤثرات الأنمي الثنائية."""
    from bpy_extras.object_utils import world_to_camera_view
    out = {"head": [], "ball": []}
    for f in range(1, F(DURATION)):
        scene.frame_set(f)
        for key, ob in (("head", P["head"]), ("ball", ball)):
            v = world_to_camera_view(scene, cam, ob.matrix_world.translation)
            out[key].append([round(v.x, 4), round(v.y, 4)])
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(out), encoding="utf-8")
    print(f"anchors -> {path}")


def check(step=3, out=None):
    """فحص آلي: تداخل الشخصيات فيما بينها ومع الأشياء، وقطع الرؤوس من أعلى الصورة، وتراكب الرؤوس على الشاشة."""
    from bpy_extras.object_utils import world_to_camera_view as w2c
    KD = {k["name"]: k for k in KIDS}
    heads = {k["name"]: bpy.data.objects[k["name"] + "_head"] for k in KIDS}
    RECTS = {"doghouse": (DH.x - 0.7, DH.x + 0.7, DH.y - 0.6, DH.y + 0.6), "bench": BN, "hedge": HG, "flowers": FB,
             "bed": (BED.x - 0.62, BED.x + 0.62, BED.y - 0.55, BED.y + 0.55)}
    def rd(p, r):
        dx = max(r[0] - p.x, 0, p.x - r[1]); dy = max(r[2] - p.y, 0, p.y - r[3]); return (dx * dx + dy * dy) ** 0.5
    issues = []
    ARx = scene.render.resolution_y / scene.render.resolution_x
    HOBJ = {k["name"]: [o for o in bpy.data.objects if o.get("who") == k["name"] and o.type == "MESH"
                        and any(kk in o.name for kk in HEAD_KEYS) and "teddy" not in o.name] for k in KIDS}
    HV = {o.name: [v.co.copy() for v in o.data.vertices][::max(1, len(o.data.vertices) // 40)] for L in HOBJ.values() for o in L}
    BENCH_BOX = (BN[0] - 0.03, BN[1] + 0.03, BN[2] - 0.03, BN[3] + 0.05, 0.0, BN_Z + 0.68)
    for f in range(1, F(DURATION), step):
        scene.frame_set(f); t = round((f - 1) / FPS, 2)
        R = {k["name"]: k["root"].matrix_world.translation.copy() for k in KIDS}
        Hp = {n: h.matrix_world.translation.copy() for n, h in heads.items()}
        hr = {n: 0.5 * h.matrix_world.to_scale().x for n, h in heads.items()}
        body = {n: 0.3 * KD[n]["root"].matrix_world.to_scale().x for n in R}
        pp = P["body"].matrix_world.translation.copy(); prr = 0.28 * P["root"].matrix_world.to_scale().x / 1.45
        a, b = "Sanad", "Mirai"
        if R[a].z < -1 or R[b].z < -1:
            continue
        LICK = (64.3 <= t <= 65.5) or (66.0 <= t <= 67.05)
        def sbox(n):
            c0 = w2c(scene, cam, R[n]); c1 = w2c(scene, cam, Hp[n] + Vector((0, 0, hr[n])))
            hw = abs(w2c(scene, cam, Hp[n] + Vector((hr[n], 0, 0))).x - w2c(scene, cam, Hp[n]).x)
            return (c1.x - hw, c1.x + hw, c0.y, c1.y, c0.z)
        A, B = sbox(a), sbox(b)
        if A[4] > 0 and B[4] > 0:
            ox = max(0, min(A[1], B[1]) - max(A[0], B[0])); oy = max(0, min(A[3], B[3]) - max(A[2], B[2]))
            ar = min((A[1] - A[0]) * (A[3] - A[2]), (B[1] - B[0]) * (B[3] - B[2]))
            if ar > 0 and ox * oy / ar > 0.3 and max(A[0], B[0]) < 1 and min(A[1], B[1]) > 0: issues.append((t, "kids_overlap_on_screen", round(ox * oy / ar, 2)))
        d = ((R[a] - R[b]).to_2d()).length
        if d < body[a] + body[b] + 0.15: issues.append((t, "kids_body", round(d, 2)))
        dh = (Hp[a] - Hp[b]).length
        if dh < hr[a] + hr[b] + 0.05: issues.append((t, "kids_heads", round(dh, 2)))
        for n in R:
            dp = ((R[n] - pp).to_2d()).length
            if dp < body[n] + prr and not LICK: issues.append((t, n + "_pup", round(dp, 2)))
            for rn, r in RECTS.items():
                if R[n].z < 0.3 and rd(R[n], r) < body[n] * 0.8: issues.append((t, n + "_in_" + rn, round(rd(R[n], r), 2)))
            c = w2c(scene, cam, Hp[n]); top = w2c(scene, cam, Hp[n] + Vector((0, 0, hr[n])))
            if 0.05 < c.x < 0.95 and c.z > 0 and top.y > 1.0 and c.y < 1.0: issues.append((t, n + "_head_cut", round(top.y, 2)))
        for rn in ("doghouse", "bench", "hedge"):
            if pp.z < 0.5 and rd(pp, RECTS[rn]) < 0.02 and not (rn == "doghouse"): issues.append((t, "pup_in_" + rn, 0))
        ca, cb = w2c(scene, cam, Hp[a]), w2c(scene, cam, Hp[b])
        if ca.z > 0 and cb.z > 0 and 0 < ca.x < 1 and 0 < cb.x < 1:
            ta = w2c(scene, cam, Hp[a] + Vector((0, 0, hr[a]))); ra = abs(ta.y - ca.y) * 9 / 16
            tb = w2c(scene, cam, Hp[b] + Vector((0, 0, hr[b]))); rb = abs(tb.y - cb.y) * 9 / 16
            sd = ((ca.x - cb.x) ** 2 + ((ca.y - cb.y) * 9 / 16) ** 2) ** 0.5
            if sd < (ra + rb) * 0.8: issues.append((t, "heads_overlap_on_screen", round(sd / (ra + rb), 2)))
        # قاعدة المسافة: فجوة ظاهرة بين رأسَي الطفلين (مع الشعر) ورأس لا يدخل المقعد
        bb = {}
        for n in (a, b):
            xs, ys = [], []
            for o in HOBJ[n]:
                mw = o.matrix_world
                for v in HV[o.name]:
                    w = mw @ v
                    if n == b or n == a:
                        if BENCH_BOX[0] < w.x < BENCH_BOX[1] and BENCH_BOX[2] < w.y < BENCH_BOX[3] and BENCH_BOX[4] < w.z < BENCH_BOX[5]:
                            issues.append((t, n + "_head_in_bench", 0)); break
                    q = w2c(scene, cam, w)
                    if q.z > 0: xs.append(q.x); ys.append(q.y)
            if xs: bb[n] = (min(xs), max(xs), min(ys), max(ys))
        if len(bb) == 2:
            A2, B2 = bb[a], bb[b]
            ins = lambda r: r[1] > 0 and r[0] < 1 and r[3] > 0 and r[2] < 1
            if ins(A2) and ins(B2):
                gx = max(A2[0] - B2[1], B2[0] - A2[1]); gy = max(A2[2] - B2[3], B2[2] - A2[3]) * ARx
                if max(gx, gy) < 0.035: issues.append((t, "heads_touch_on_screen", round(max(gx, gy), 3)))
    # تجميع المتتاليات
    from collections import defaultdict
    g = defaultdict(list)
    for t, k, v in issues: g[k].append((t, v))
    lines = []
    for k, L in sorted(g.items()):
        runs = []; s = L[0][0]; prev = s; worst = L[0][1]
        for t, v in L[1:]:
            if t - prev > step / FPS * 1.6: runs.append((s, prev, worst)); s = t; worst = v
            else: worst = min(worst, v)
            prev = t
        runs.append((s, prev, worst))
        lines.append(k + ": " + ", ".join(f"{x:.1f}-{y:.1f}({w})" for x, y, w in runs))
    txt = "\n".join(lines) or "لا مشكلات"
    print(txt)
    if out: Path(out).write_text(txt, encoding="utf-8")


def main():
    if "--" in sys.argv:
        argv = sys.argv[sys.argv.index("--") + 1:]
    else:
        argv = sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="build/ep11/frames")
    ap.add_argument("--res", default="960x540")
    ap.add_argument("--samples", type=int, default=16)
    ap.add_argument("--frames", nargs=2, type=int)
    ap.add_argument("--still")
    ap.add_argument("--events")
    ap.add_argument("--anchors")
    ap.add_argument("--save")
    ap.add_argument("--check")
    args = ap.parse_args(argv)

    if args.events:
        Path(args.events).parent.mkdir(parents=True, exist_ok=True)
        Path(args.events).write_text(json.dumps({k: sorted(v) for k, v in EVENTS.items()}), encoding="utf-8")
        print(f"events -> {args.events}")
        if not args.anchors:
            return

    w, h = (int(v) for v in args.res.lower().split("x"))
    r = scene.render
    r.resolution_x, r.resolution_y = w, h
    r.resolution_percentage = 100
    if args.anchors:
        anchors(args.anchors)
        return
    if args.check:
        check(out=args.check)
        return
    r.engine = "CYCLES"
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
    # أسلوب سينمائي: مواد مطوّرة، عمق ميدان، ضبابية الحركة، وإدارة ألوان AgX
    cinematic()
    cam_d.dof.aperture_fstop = 3.2
    r.use_motion_blur = True
    r.motion_blur_shutter = 0.4
    cy.diffuse_bounces = 3
    scene.view_settings.view_transform = "Standard"      # ألوان الأطفال الزاهية كما هي (AgX يبهّتها)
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
