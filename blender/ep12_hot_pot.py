"""سند وميراي: القدر حار! (أغنية مصوّرة ثلاثية الأبعاد بأسلوب سينمائي، 56 ثانية، شورتس عمودي 9:16).

على أغنية صاحب القناة «القدر حار» (اللهجة العراقية): سند يرى القدر يفور فيمدّ يده ويلمسه — أخ حار! — فتبعده ميراي
وتنادي الأم، فتضع يده تحت الماء البارد. اللازمة: «حار حار، القدر حار، إيدك تبعد عن النار، خطوة لورا خطوة كمان،
ونادي واحد من الكبار» مع حركات تطابق الكلمات (خطوتان للخلف فعلاً). المقبض يتوهّج حين تقول ميراي «حتى المقبض مرّات يحترّ»،
وفي الختام تنقل يدا الأم (بقفّازي الفرن) القدر إلى الشعلة الخلفية، وتنتهي اللقطة على القدر كما بدأت (حلقة متصلة).
الأم تظهر يدين فقط بلا وجه. بلا كتابة على الشاشة. الصوت: الأغنية وحدها.

    python blender/ep12_hot_pot.py --still 1,5,9.6,13,20.5,23.5,28,33,39,42,48,52,55.5 --res 540x960 --samples 8 --out build/ep12/stills
    python blender/ep12_hot_pot.py --frames 1 60 --res 720x1280 --samples 24 --out build/ep12/frames
    python blender/ep12_hot_pot.py --check build/ep12/check.txt --res 720x1280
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
DURATION = 56.04
random.seed(12)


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

# ============================================================ المواد (مطبخ بألوان الباستيل)
FLOOR_A = mat("floor_a", "#F3E3CF", 0.55)
FLOOR_B = mat("floor_b", "#E2C7A8", 0.55)
WALL = mat("wall", "#FFF3E2", 0.85)
TILE = mat("tile", "#BFE6DA", 0.3)
GROUT = mat("grout", "#F7FBF8", 0.6)
CAB = mat("cabinet", "#F6B8A8", 0.55)
CAB_D = mat("cabinet_dark", "#E89C8B", 0.55)
TOP = mat("counter_top", "#FFFFFF", 0.25)
KNOB = mat("knob", "#C9A15A", 0.3, metal=0.6)
STEEL = mat("steel", "#C9CED6", 0.22, metal=0.85)
HOB = mat("hob", "#2B2E36", 0.18)
RING = mat("burner_ring", "#575C66", 0.35, metal=0.5)
FLAME_B = mat("flame_blue", "#4FA8FF", 0.3, emit=7.0)
FLAME_O = mat("flame_orange", "#FFA23A", 0.3, emit=6.0)
OVEN_G = mat("oven_glass", "#3A3F4A", 0.1)
WIN_F = mat("win_frame", "#FFFFFF", 0.5)
SKY = mat("window_sky", "#BFE5FF", 0.3, emit=1.6)
CURT = mat("curtain", "#FFD7E0", 0.8)
SHELF = mat("shelf", "#D9A877", 0.6)
JARS = [mat(f"jar{i}", c, 0.25) for i, c in enumerate(["#A9D8B8", "#F6A9B9", "#FFD98A", "#B8C8F2"])]
LID_C = mat("jar_lid", "#FFFFFF", 0.4)
FRIDGE = mat("fridge", "#CFE7F5", 0.3)
PLANT = mat("plant", "#5DB26A", 0.6)
POTTERY = mat("pottery", "#F2A57E", 0.6)
WOOD = mat("wood", "#B97C4E", 0.6)
# القدر: جسم أزرق مخضرّ، ومقابض تتوهّج بالحرارة (قيمة التوهّج متحرّكة)
POT = mat("pot_body", "#3E8FA8", 0.3, metal=0.25)
POT_IN = mat("pot_inside", "#2A5E70", 0.4)
SOUP = mat("soup", "#F2A83B", 0.35)
HANDLE = mat("pot_handle", "#2F3138", 0.35)
HANDLE.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*lin("#FF5A1F"), 1)
POT.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*lin("#FF4A2A"), 1)   # الجسم يحمرّ لحظة اللمس
POT_LID = mat("pot_lid", "#4FA3BC", 0.28, metal=0.25)
STEAM = mat("steam", "#FFFFFF", 0.9)
_sb = STEAM.node_tree.nodes["Principled BSDF"]
_sb.inputs["Alpha"].default_value = 0.42
_sb.inputs["Emission Color"].default_value = (1, 1, 1, 1)
_sb.inputs["Emission Strength"].default_value = 0.35
WATER = mat("water", "#9ED8FF", 0.05, emit=0.6)
WATER.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.6
# ذراعا الأم (بلا وجه): كمّ بنفسجي، ويد، وقفّاز فرن برتقالي
SLEEVE = mat("mom_sleeve", "#8E6BB5", 0.7)
CUFF = mat("mom_cuff", "#E9C46A", 0.5)
MOM_SKIN = mat("mom_skin", "#E8B48E", 0.5)
MITT = mat("oven_mitt", "#FF8C5A", 0.75)
MITT_D = mat("oven_mitt_dot", "#FFFFFF", 0.7)
SHINE = mat("shine", "#FFFFFF", 0.1, emit=3.0)
PAIN = mat("pain_star", "#FF5A4A", 0.3, emit=5.0)
SPARK = mat("spark", "#FFD95A", 0.3, emit=6.0)
HEART = mat("heart", "#FF6F91", 0.35, emit=1.5)
MOUTH_O = mat("mouth_open", "#7A1F2E", 0.5)
TONGUE_K = mat("kid_tongue", "#FF8C9A", 0.5)


def slab(name, x0, x1, y0, y1, z0, z1, m, parent=None):
    return part("cube", name, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), m, parent)


def anim_value(sock, t, v):
    sock.default_value = v
    sock.keyframe_insert("default_value", frame=F(t))


# ============================================================ المطبخ
CT_Y0, CT_Y1, CT_Z = 1.3, 2.0, 0.72          # عمق سطح العمل وارتفاعه
WY = 2.0                                      # الجدار الخلفي
# أرضية بلاط مربّع (رقعة شطرنج ناعمة)
slab("floor", -6, 6, -6, WY, -0.02, 0, FLOOR_A)
for i in range(-12, 12):
    for j in range(-12, 4):
        if (i + j) % 2 == 0:
            slab(f"ftile{i}_{j}", i * 0.5 + 0.01, i * 0.5 + 0.49, j * 0.5 + 0.01, j * 0.5 + 0.49, 0, 0.004, FLOOR_B)
slab("wall_back", -6, 6, WY, WY + 0.2, 0, 3.4, WALL)
slab("wall_left", -3.6, -3.4, -6, WY, 0, 3.4, WALL)
slab("wall_right", 3.4, 3.6, -6, WY, 0, 3.4, WALL)
slab("ceiling", -6, 6, -6, WY + 0.2, 3.4, 3.5, WALL)
# بلاط الحائط فوق سطح العمل
slab("backsplash", -3.4, 3.4, WY - 0.02, WY, CT_Z, 1.45, GROUT)
for i in range(34):
    for j in range(4):
        x = -3.4 + i * 0.2
        z = CT_Z + j * 0.18
        slab(f"btile{i}_{j}", x + 0.008, x + 0.192, WY - 0.03, WY - 0.02, z + 0.008, z + 0.172, TILE)
# خزائن سفلية وسطح عمل أبيض
for i, x in enumerate([-3.4, -2.6, -1.0, 1.1, 1.9]):
    w = 0.8 if i != 2 else 0.8
    slab(f"cab{i}", x, x + w, CT_Y0 + 0.04, CT_Y1, 0.08, CT_Z - 0.04, CAB)
    slab(f"cab{i}_door", x + 0.05, x + w - 0.05, CT_Y0 + 0.02, CT_Y0 + 0.04, 0.14, CT_Z - 0.1, CAB_D)
    part("ball", f"cab{i}_knob", (x + w / 2, CT_Y0, CT_Z - 0.2), 0.03, KNOB)
slab("cab_sink", -1.8, -1.0, CT_Y0 + 0.04, CT_Y1, 0.08, CT_Z - 0.04, CAB)
slab("cab_sink_door", -1.75, -1.05, CT_Y0 + 0.02, CT_Y0 + 0.04, 0.14, CT_Z - 0.1, CAB_D)
slab("toekick", -3.4, 3.4, CT_Y0 + 0.1, CT_Y1, 0, 0.08, CAB_D)
slab("counter_l", -3.4, -0.2, CT_Y0 - 0.04, CT_Y1, CT_Z - 0.04, CT_Z, TOP)
slab("counter_r", 1.1, 2.7, CT_Y0 - 0.04, CT_Y1, CT_Z - 0.04, CT_Z, TOP)
# الموقد: فرن تحته وسطح أسود بأربع شعلات
ST_X0, ST_X1 = -0.2, 1.1
slab("oven", ST_X0, ST_X1, CT_Y0, CT_Y1, 0.08, CT_Z - 0.06, STEEL)
slab("oven_glass", ST_X0 + 0.15, ST_X1 - 0.15, CT_Y0 - 0.01, CT_Y0, 0.18, 0.48, OVEN_G)
rod("oven_bar", (ST_X0 + 0.15, CT_Y0 - 0.06, 0.55), (ST_X1 - 0.15, CT_Y0 - 0.06, 0.55), 0.018, STEEL)
for i in range(4):
    part("cyl", f"stove_knob{i}", (ST_X0 + 0.25 + i * 0.27, CT_Y0 - 0.02, CT_Z - 0.03), (0.035, 0.035, 0.04), HOB, rot=(90, 0, 0))
slab("hob", ST_X0, ST_X1, CT_Y0 - 0.04, CT_Y1, CT_Z - 0.06, CT_Z, HOB)
BURN = {"front": Vector((0.25, 1.52, CT_Z)), "back": Vector((0.68, 1.8, CT_Z)),
        "fl2": Vector((0.68, 1.52, CT_Z)), "bk2": Vector((0.25, 1.8, CT_Z))}
for n, c in BURN.items():
    bpy.ops.mesh.primitive_torus_add(major_radius=0.11, minor_radius=0.012, location=(c.x, c.y, CT_Z + 0.005))
    o = bpy.context.object
    o.name = f"burner_{n}"
    o.data.materials.append(RING)
# لهب الشعلة الأمامية (حلقة لهب زرقاء بأطراف برتقالية) — يظهر ويختفي بالحجم
flame = empty("flame", (BURN["front"].x, BURN["front"].y, CT_Z + 0.01))
for i in range(14):
    a = i * 2 * math.pi / 14
    fo = part("taper", f"flame_b{i}", (0.1 * cos(a), 0.1 * sin(a), 0.025), (0.016, 0.016, 0.05), FLAME_B, flame)
    part("taper", f"flame_o{i}", (0.1 * cos(a), 0.1 * sin(a), 0.06), (0.008, 0.008, 0.025), FLAME_O, flame)
flame_back = empty("flame_back", (BURN["back"].x, BURN["back"].y, CT_Z + 0.01))
for i in range(14):
    a = i * 2 * math.pi / 14
    part("taper", f"flameB_b{i}", (0.1 * cos(a), 0.1 * sin(a), 0.025), (0.016, 0.016, 0.05), FLAME_B, flame_back)
    part("taper", f"flameB_o{i}", (0.1 * cos(a), 0.1 * sin(a), 0.06), (0.008, 0.008, 0.025), FLAME_O, flame_back)

# الحوض والصنبور تحت النافذة
SINK = Vector((-1.4, 1.62, CT_Z))
slab("sink_rim_f", -1.75, -1.05, 1.32, 1.38, CT_Z - 0.01, CT_Z + 0.01, STEEL)
slab("sink_basin", -1.7, -1.1, 1.38, 1.88, CT_Z - 0.2, CT_Z - 0.18, STEEL)
for s in (-1, 1):
    slab(f"sink_side{s}", -1.4 + s * 0.31, -1.4 + s * 0.29, 1.38, 1.88, CT_Z - 0.2, CT_Z, STEEL)
slab("sink_back", -1.72, -1.08, 1.86, 1.9, CT_Z - 0.2, CT_Z, STEEL)
slab("counter_sink_back", -1.8, -1.0, 1.9, CT_Y1, CT_Z - 0.04, CT_Z, TOP)
slab("counter_sink_front", -1.8, -1.0, 1.26, 1.32, CT_Z - 0.04, CT_Z, TOP)
rod("tap_post", (-1.4, 1.93, CT_Z), (-1.4, 1.93, CT_Z + 0.36), 0.025, STEEL)
rod("tap_spout", (-1.4, 1.93, CT_Z + 0.36), (-1.4, 1.5, CT_Z + 0.33), 0.022, STEEL)
part("cyl", "tap_mouth", (-1.4, 1.5, CT_Z + 0.31), (0.026, 0.026, 0.05), STEEL)
part("cyl", "tap_lever", (-1.4, 1.95, CT_Z + 0.42), (0.02, 0.02, 0.1), STEEL, rot=(-30, 0, 0))
water = empty("water", (-1.4, 1.5, CT_Z + 0.06))
part("cyl", "water_stream", (0, 0, 0), (0.018, 0.018, 0.48), WATER, water)
water.scale = (0.001, 0.001, 1)
# النافذة فوق الحوض: سماء مضيئة وستارة وردية
slab("win_frame", -2.15, -0.65, WY - 0.05, WY, 1.5, 2.6, WIN_F)
slab("win_sky", -2.05, -0.75, WY - 0.06, WY - 0.04, 1.6, 2.5, SKY)
slab("win_bar_v", -1.42, -1.38, WY - 0.08, WY - 0.06, 1.6, 2.5, WIN_F)
slab("win_bar_h", -2.05, -0.75, WY - 0.08, WY - 0.06, 2.03, 2.07, WIN_F)
slab("win_sill", -2.25, -0.55, WY - 0.16, WY, 1.46, 1.52, WIN_F)
for s in (-1, 1):
    part("sphere", f"curtain{s}", (-1.4 + s * 0.78, WY - 0.12, 2.15), (0.16, 0.05, 0.55), CURT)
part("cyl", "plant_pot", (-1.95, WY - 0.09, 1.58), (0.07, 0.07, 0.12), POTTERY)
for i in range(5):
    part("sphere", f"plant_leaf{i}", (-1.95 + 0.05 * cos(i * 1.3), WY - 0.09, 1.7 + 0.03 * i), (0.05, 0.03, 0.08), PLANT, rot=(0, 25 * (i - 2), 0))
# رف ومرطبانات ملوّنة
slab("shelf", 1.2, 2.6, WY - 0.25, WY, 1.75, 1.79, SHELF)
for i in range(4):
    x = 1.38 + i * 0.36
    part("cyl", f"jar{i}", (x, WY - 0.12, 1.79 + 0.11), (0.08, 0.08, 0.22), JARS[i])
    part("cyl", f"jar_lid{i}", (x, WY - 0.12, 1.79 + 0.23), (0.083, 0.083, 0.03), LID_C)
# خزائن علوية
for i, x in enumerate([-3.4, -2.6, 1.1, 1.9]):
    slab(f"ucab{i}", x, x + 0.8, WY - 0.38, WY, 2.0, 2.75, CAB)
    slab(f"ucab{i}_door", x + 0.05, x + 0.75, WY - 0.4, WY - 0.38, 2.05, 2.7, CAB_D)
    part("ball", f"ucab{i}_knob", (x + 0.4, WY - 0.42, 2.12), 0.03, KNOB)
# شفّاط فوق الموقد
slab("hood", ST_X0 - 0.05, ST_X1 + 0.05, WY - 0.55, WY, 2.1, 2.3, STEEL)
part("taper", "hood_chimney", ((ST_X0 + ST_X1) / 2, WY - 0.2, 2.6), (0.3, 0.2, 0.6), STEEL)
# الثلاجة وطاولة صغيرة
slab("fridge", 2.7, 3.38, 1.2, WY, 0, 2.2, FRIDGE)
slab("fridge_gap", 2.7, 3.38, 1.18, 1.2, 1.38, 1.4, STEEL)
for z0, z1 in ((0.6, 1.2), (1.6, 2.0)):
    rod(f"fridge_handle{z0}", (2.8, 1.15, z0), (2.8, 1.15, z1), 0.02, STEEL)
for i, (x, z, c) in enumerate([(2.95, 1.7, "#FFD23F"), (3.15, 1.85, "#FF6F91"), (3.1, 1.0, "#7CDB5A")]):
    part("star", f"magnet{i}", (x, 1.18, z), 0.06, mat(f"magnet{i}", c, 0.4), rot=(90, 0, 0))
# باب جانبي على اليسار (منه تأتي الأم)
slab("door_frame", -3.42, -3.38, -1.2, 0.0, 0, 2.3, WIN_F)
slab("door", -3.44, -3.4, -1.12, -0.08, 0, 2.22, WOOD)

# ============================================================ القدر وغطاؤه
pot = empty("pot", (BURN["front"].x, BURN["front"].y, CT_Z + 0.012))
pot_body = part("bucket", "pot_body", (0, 0, 0.15), (0.24, 0.24, 0.3), POT, pot)
part("cyl", "pot_rim", (0, 0, 0.3), (0.245, 0.245, 0.02), POT, pot)
part("cyl", "pot_soup", (0, 0, 0.26), (0.23, 0.23, 0.01), SOUP, pot)
handles = []
for s in (-1, 1):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.06, minor_radius=0.018, major_segments=24, minor_segments=10)
    h = bpy.context.object
    h.name = f"pot_handle{s}"
    h.data.materials.append(HANDLE)
    for p_ in h.data.polygons:
        p_.use_smooth = True
    h.parent = pot
    h.location = (s * 0.27, 0, 0.24)
    h.rotation_euler = (0, 0, 0)
    handles.append(h)
lid = empty("lid", (0, 0, 0.31), pot)
part("sphere", "lid_dome", (0, 0, 0), (0.25, 0.25, 0.06), POT_LID, lid)
part("ball", "lid_knob", (0, 0, 0.07), (0.05, 0.05, 0.035), HANDLE, lid)
part("ball", "lid_hl", (-0.08, -0.12, 0.04), (0.05, 0.02, 0.012), SHINE, lid)

# بخار: كرات بيضاء شبه شفافة تصعد وتدور
puffs = [part("sphere", f"steam{i}", (0, 0, -5), 0.001, STEAM) for i in range(22)]

# نجوم الألم الحمراء وشرارات ذهبية وقلوب
pain = [part("star", f"pain{i}", (0, 0, -5), 0.0001, PAIN, rot=(90, 0, i * 36)) for i in range(8)]
sparks = [part("star", f"spark{i}", (0, 0, -5), 0.0001, SPARK, rot=(90, 0, i * 36)) for i in range(12)]
hearts = []
for i in range(5):
    hh = empty(f"heart{i}", (0, 0, -5))
    for s in (-1, 1):
        part("sphere", f"heart{i}_lobe{s}", (s * 0.045, 0, 0.03), 0.055, HEART, hh)
    part("taper", f"heart{i}_tip", (0, 0, -0.03), (0.075, 0.03, 0.08), HEART, hh, rot=(180, 0, 0))
    hh.scale = (0.001,) * 3
    hearts.append(hh)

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
KS = 0.9                                 # حجم الطفلين نسبةً إلى المطبخ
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

# ============================================================ تعابير الوجه: فم مفتوح، حاجبان، عينان مغمضتان
MOUTH = {}
for _k in KIDS:
    sm = bpy.data.objects[_k["name"] + "_smile"]
    bpy.context.view_layer.update()
    w = sm.matrix_world.translation.copy()
    mo = part("sphere", _k["name"] + "_mouthO", (w.x, w.y - 0.005, w.z + 0.01), (0.05 * KS, 0.02 * KS, 0.045 * KS), MOUTH_O)
    tg = part("sphere", _k["name"] + "_mouthT", (w.x, w.y - 0.012, w.z - 0.012 * KS), (0.032 * KS, 0.012 * KS, 0.018 * KS), TONGUE_K)
    bpy.context.view_layer.update()
    for o in (mo, tg):
        mw = o.matrix_world.copy()
        o.parent = _k["head"]
        o.matrix_world = mw
    MOUTH[_k["name"]] = (mo, tg, sm, mo.scale.copy(), tg.scale.copy(), sm.scale.copy())
    for o, sc in ((mo, 0.001), (tg, 0.001)):
        o.scale = (sc,) * 3
        o.keyframe_insert("scale", frame=1)


def mouth(k, t, v):
    """v=0 ابتسامة، v>0 فم مفتوح (غناء/صراخ/دهشة) بحجم v."""
    mo, tg, sm, s_mo, s_tg, s_sm = MOUTH[k["name"]]
    if v <= 0.01:
        mo.scale = (0.001,) * 3; tg.scale = (0.001,) * 3; sm.scale = s_sm
    else:
        mo.scale = (s_mo.x * (0.7 + 0.3 * v), s_mo.y, s_mo.z * v); tg.scale = s_tg; sm.scale = (0.001,) * 3
    for o in (mo, tg, sm):
        o.keyframe_insert("scale", frame=F(t))


def sing(k, t0, t1, rate=0.22, big=0.9, small=0.35):
    """يحرّك الفم مع الكلمات."""
    i = 0
    for tt in frange(t0, t1, rate):
        mouth(k, tt, big if i % 2 == 0 else small)
        i += 1
    mouth(k, t1, 0)


BROW0 = {}
for _k in KIDS:
    for s in (-1, 1):
        b = bpy.data.objects[f"{_k['name']}_brow{s}"]
        BROW0[b.name] = (b.location.copy(), b.rotation_euler.copy())


def brows(k, t, ang=0.0, up=0.0):
    """ang>0 حاجبان قلقان/متألّمان (مرتفعان من الداخل)، ang<0 حازمان. up: رفع الحاجبين (دهشة)."""
    for s in (-1, 1):
        b = bpy.data.objects[f"{k['name']}_brow{s}"]
        l0, r0 = BROW0[b.name]
        b.location = (l0.x, l0.y, l0.z + up * 0.04)
        b.rotation_euler = (r0.x, r0.y + radians(ang * s), r0.z)
        b.keyframe_insert("location", frame=F(t))
        b.keyframe_insert("rotation_euler", frame=F(t))


def squint(k, t0, t1, f=0.25):
    for s in (-1, 1):
        for nm in (f"{k['name']}_eyeW{s}", f"{k['name']}_iris{s}", f"{k['name']}_pupil{s}", f"{k['name']}_hl{s}"):
            o = bpy.data.objects[nm]
            sc = o.scale.copy()
            for tt, v in ((t0 - 0.05, 1), (t0 + 0.05, f), (t1 - 0.05, f), (t1 + 0.05, 1)):
                o.scale = (sc.x, sc.y, sc.z * v)
                o.keyframe_insert("scale", frame=F(tt))
            o.scale = sc


def wide_eyes(k, t0, t1, f=1.3):
    for s in (-1, 1):
        for nm in (f"{k['name']}_eyeW{s}", f"{k['name']}_iris{s}", f"{k['name']}_pupil{s}"):
            o = bpy.data.objects[nm]
            sc = o.scale.copy()
            for tt, v in ((t0 - 0.06, 1), (t0 + 0.06, f), (t1 - 0.08, f), (t1 + 0.06, 1)):
                o.scale = (sc.x * v, sc.y, sc.z * v)
                o.keyframe_insert("scale", frame=F(tt))
            o.scale = sc


# ============================================================ ذراعا الأم (بلا وجه ولا جسد في الكادر)
MOM = []
for s in (-1, 1):
    hnd = empty(f"mom_hand{s}", (-4.5, -1.0, 1.4))
    sk = empty(f"mom_skin{s}", (0, 0, 0), hnd)
    part("sphere", f"mom_palm{s}", (0, 0, 0), (0.06, 0.045, 0.085), MOM_SKIN, sk)
    part("sphere", f"mom_thumb{s}", (0.05 * s, -0.02, 0.02), (0.022, 0.02, 0.04), MOM_SKIN, sk, rot=(0, -30 * s, 0))
    mt = empty(f"mom_mitt{s}", (0, 0, 0), hnd)
    part("sphere", f"mom_mitt_body{s}", (0, 0, 0), (0.085, 0.06, 0.115), MITT, mt)
    part("sphere", f"mom_mitt_thumb{s}", (0.07 * s, -0.02, 0.03), (0.03, 0.03, 0.055), MITT, mt, rot=(0, -30 * s, 0))
    for j in range(4):
        part("ball", f"mom_mitt_dot{s}_{j}", (0.03 * (j % 2) - 0.015, -0.058, -0.04 + 0.03 * j), 0.012, MITT_D, mt)
    rod(f"mom_cuff{s}", (0, 0, 0.09), (0, 0, 0.14), 0.062, CUFF, hnd)
    rod(f"mom_sleeve{s}", (0, 0, 0.13), (0, 0, 1.6), 0.1, SLEEVE, hnd)
    part("sphere", f"mom_puff{s}", (0, 0, 0.2), (0.115, 0.115, 0.1), SLEEVE, hnd)
    mt.scale = (0.001,) * 3
    MOM.append({"hand": hnd, "skin": sk, "mitt": mt, "s": s})


def mom(t, side, hand, shoulder, mitt=None):
    """يد الأم عند hand والكُمّ ممتدّ نحو shoulder (خارج الكادر)."""
    m = MOM[0 if side < 0 else 1]
    d = Vector(shoulder) - Vector(hand)
    e = d.to_track_quat("Z", "Y").to_euler()
    m["hand"].location = hand
    m["hand"].rotation_euler = e
    m["hand"].keyframe_insert("location", frame=F(t))
    m["hand"].keyframe_insert("rotation_euler", frame=F(t))
    if mitt is not None:
        K(m["mitt"], t, s=1.0 if mitt else 0.001)
        K(m["skin"], t, s=0.001 if mitt else 1.0)


def mom_hidden(t):
    for side in (-1, 1):
        mom(t, side, (-4.6, -1.2 + 0.2 * side, 1.3), (-6.0, -1.5, 2.0))


# ============================================================ بخار القدر، اللهب، الغطاء
POT_KEYS = [(0.0, (BURN["front"].x, BURN["front"].y, CT_Z + 0.012))]


def pot_key(t, p):
    POT_KEYS.append((t, p))
    K(pot, t, loc=p)


def pot_pos(t):
    ks = sorted(POT_KEYS)
    if t <= ks[0][0]:
        return Vector(ks[0][1])
    for (t0, p0), (t1, p1) in zip(ks, ks[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0) if t1 > t0 else 1
            u = u * u * (3 - 2 * u)
            return Vector(p0).lerp(Vector(p1), u)
    return Vector(ks[-1][1])


def steam(level_fn, period=1.9):
    """كل كرة بخار تولد فوق القدر، تصعد وتدور وتكبر ثم تتلاشى — شدّتها من level_fn(t)."""
    n = len(puffs)
    for i, pf in enumerate(puffs):
        off = i * period / n
        ang0 = i * 2.39996
        c = -off
        while c < DURATION:
            t0 = max(0.0, c)
            if t0 >= DURATION:
                break
            lv = level_fn(t0 + period * 0.3)
            base = pot_pos(t0) + Vector((0, 0, 0.36))
            pts = []
            for u in (0.0, 0.35, 0.7, 0.95):
                tt = c + period * u
                if tt < 0 or tt > DURATION:
                    continue
                a = ang0 + u * 2.6
                r = 0.05 + 0.1 * u
                p = base + Vector((r * cos(a), r * sin(a) * 0.6, 0.85 * u * (0.6 + 0.6 * lv)))
                sz = (0.04 + 0.13 * u) * lv if u < 0.9 else 0.001
                if u == 0.0:
                    sz = 0.001
                pts.append((tt, p, max(sz, 0.001)))
            for tt, p, sz in pts:
                K(pf, tt, loc=tuple(p), s=sz)
            c += period


def rattle(t0, t1, amp=6, rate=0.09):
    i = 0
    for tt in frange(t0, t1, rate):
        K(lid, tt, loc=(0, 0, 0.31 + (0.025 if i % 2 else 0.0)), rx=amp * (1 if i % 2 else -1) * 0.6, ry=amp * (1 if i % 4 < 2 else -1))
        if i % 2:
            EVENTS["rattle"].append(round(tt, 3))
        i += 1
    K(lid, t1, loc=(0, 0, 0.31), rx=0, ry=0)


def flame_on(f, t0, t1, on=True):
    """لهب يرتعش بين t0 و t1."""
    K(f, t0 - 0.05, s=0.001 if on else 1.0)
    i = 0
    for tt in frange(t0, t1, 0.14):
        v = 1.0 + 0.12 * (1 if i % 2 else -1) * random.random()
        f.scale = (1.0, 1.0, v if on else 0.001)
        if not on:
            f.scale = (0.001,) * 3
        f.keyframe_insert("scale", frame=F(tt))
        i += 1


def pop(stars, t, center, radius=0.35, ev="sparkle", size=0.07):
    EVENTS[ev].append(round(t, 3))
    for i, sp in enumerate(stars):
        a = i * 2 * math.pi / len(stars)
        K(sp, t - 0.08, loc=center, s=0.0001)
        K(sp, t, loc=center, s=size)
        K(sp, t + 0.4, loc=(center[0] + radius * cos(a), center[1] - 0.15, center[2] + radius * sin(a)), s=size * 0.8)
        K(sp, t + 0.7, s=0.0001)


def float_hearts(t, center):
    EVENTS["hearts"].append(round(t, 3))
    for i, h in enumerate(hearts):
        x = center[0] + (i - 2) * 0.16
        K(h, t + i * 0.08 - 0.06, loc=(x, center[1], center[2]), s=0.001)
        K(h, t + i * 0.08 + 0.15, loc=(x, center[1], center[2] + 0.1), s=0.9)
        K(h, t + i * 0.08 + 1.3, loc=(x + 0.05 * (i % 2), center[1], center[2] + 0.6), s=0.7)
        K(h, t + i * 0.08 + 1.5, s=0.001)


# ============================================================ الحمل (للتوافق مع خبز الحركة)
CARRY: dict = {}


def holder_matrix(seg, t):
    _, (holder, yaw_of), m, s, _, _ = seg
    sv = s(t) if callable(s) else s
    loc, q, _ = holder.matrix_world.decompose()
    return Matrix.Translation(loc) @ q.to_matrix().to_4x4() @ m, sv

# ============================================================ القصة على كلمات الأغنية (56 ثانية، شورتس عمودي)
S, M = SANAD, MIRAI
POTXY = (BURN["front"].x, BURN["front"].y)
S0 = (-1.0, 0.15)                 # سند يراقب القدر من بعيد
S_ST = (-0.12, 0.88)              # أمام الموقد مباشرة
S_BK = (-0.45, 0.42)              # بعد أن يقفز للخلف
M_IN = (3.3, -0.5)                # ميراي تدخل من اليمين
M1 = (1.1, 0.35)
S_SAFE, M_SAFE = (-0.95, -0.35), (0.75, -0.45)
S_SINK = (-1.4, 0.96)
S_C, M_C = (-0.85, -0.15), (0.85, -0.15)     # مسرح اللازمة أمام الموقد
S_V, M_V = (-0.6, 0.4), (1.1, 0.42)          # المقطع الثاني
S_L, M_L = (-1.15, -0.05), (0.5, -0.2)     # يلتفتان إلى الأم (يساراً)
S_E, M_E = (-0.9, -0.3), (0.95, -0.3)         # الختام
CAM_FWD = (0, -6)                            # اتجاه الكاميرا (الوجه نحو المشاهد)


def hold(k, t, p, target):
    face(k, t, p, target)


def front(k, t, p):
    face(k, t, p, (p[0], p[1] - 5))


def clap(k, t0, t1, rate=0.25):
    i = 0
    for tt in frange(t0, t1, rate):
        c = i % 2 == 0
        pose(k, tt, a=(-75, -30 if c else 8), b=(-75, 30 if c else -8))
        if c:
            EVENTS["clap"].append(round(tt + 0.05, 3))
        i += 1
    pose(k, t1, a=(0, 0), b=(0, 0))


def wave_no(k, t0, t1, rate=0.18):
    """تلويح «لا لا» بالكفّين أمام الصدر."""
    i = 0
    for tt in frange(t0, t1, rate):
        v = 1 if i % 2 else -1
        pose(k, tt, a=(-95, 22 * v), b=(-95, 22 * v), head=(0, 0, 8 * v))
        i += 1


def step_back(k, t, p0, p1):
    rz = k["root"].rotation_euler.z
    place(k, t, (p0[0], p0[1], 0), heading(p0, (p0[0], p0[1] - 5)))
    pose(k, t, la=0, lb=0, spine=(0, 0, 0))
    mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 0.09)
    place(k, t + 0.18, mid, heading(p0, (p0[0], p0[1] - 5)))
    pose(k, t + 0.18, la=22, lb=-8, spine=(-8, 0, 0))
    place(k, t + 0.36, (p1[0], p1[1], 0), heading(p1, (p1[0], p1[1] - 5)))
    pose(k, t + 0.36, la=0, lb=0, spine=(0, 0, 0))
    EVENTS["step"].append(round(t + 0.36, 3))


# ---- البداية: كل شيء في مكانه ----
for k, p in ((S, S0), (M, M_IN)):
    place(k, 0, (p[0], p[1], 0), heading(p, POTXY))
    rest(k, 0)
    mouth(k, 0, 0)
    brows(k, 0, 0)
place(M, 0, (M_IN[0], M_IN[1], -6), 0)
place(M, 10.9, (M_IN[0], M_IN[1], -6), 0)
mom_hidden(0)
K(water, 0, s=(0.001, 0.001, 1))
anim_value(HANDLE.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], 0, 0.0)
anim_value(POT.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], 0, 0.0)
K(pot, 0, loc=POT_KEYS[0][1])
K(lid, 0, loc=(0, 0, 0.31), rx=0, ry=0)
K(flame_back, 0, s=0.001)

# ---- 0–4 «سند شاف القدر يفور»: الخطّاف — الغطاء يقفز والبخار يتصاعد ----
rattle(0.0, 3.6, amp=7)
wide_eyes(S, 2.6, 6.2, 1.28)
brows(S, 2.5, 0, up=1)
mouth(S, 2.6, 0.5)
mouth(S, 3.4, 0)
pose(S, 2.4, spine=(0, 0, 0), head=(0, 0, 0))
pose(S, 3.2, spine=(8, 0, 0), head=(6, 0, 0))                     # يميل بفضول

# ---- 4–6.4 «والبخار يصعد ويدور»: يتابع البخار برأسه ----
pose(S, 4.2, head=(-14, 0, -10))
pose(S, 5.0, head=(-26, 0, 10))
pose(S, 5.8, head=(-20, 0, -8))
pose(S, 6.4, head=(0, 0, 0), spine=(0, 0, 0))
brows(S, 6.3, 0, up=0)

# ---- 6.4–8.8 «مدّ إيده صوب المطبخ» ----
walk(S, 6.4, 7.9, [S0, (-0.6, 0.5), S_ST], step=0.3, lift=0.06)
hold(S, 8.0, S_ST, POTXY)
pose(S, 8.0, spine=(0, 0, 0), a=(0, 0), b=(0, 0), head=(5, 0, 0))
pose(S, 8.9, spine=(14, 0, 0), a=(-82, -8), head=(-4, 0, 0))     # يمدّ يده ببطء
# ---- 8.8–10 «لمسه وصاح» ----
pose(S, 9.25, spine=(18, 0, 0), a=(-88, -6))
EVENTS["touch"].append(9.3)
anim_value(POT.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], 9.25, 0.0)
anim_value(POT.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], 9.4, 2.6)
anim_value(POT.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], 10.6, 0.0)
# ---- 10–11.1 «أخ حار!»: يسحب يده ويقفز للخلف وينفخ عليها ----
pose(S, 9.45, spine=(-12, 0, 0), a=(-150, 30), head=(-10, 0, 0))
squint(S, 9.45, 10.9, 0.2)
brows(S, 9.45, 22)
mouth(S, 9.45, 1.0)
pop(pain, 9.42, (S_ST[0] + 0.25, S_ST[1] + 0.35, 1.0), radius=0.28, ev="ouch", size=0.06)
place(S, 9.45, (S_ST[0], S_ST[1], 0), heading(S_ST, POTXY))
place(S, 9.7, ((S_ST[0] + S_BK[0]) / 2, (S_ST[1] + S_BK[1]) / 2, 0.22), heading(S_ST, POTXY))
place(S, 9.95, (S_BK[0], S_BK[1], 0), heading(S_BK, POTXY))
EVENTS["land"].append(9.95)
for i, tt in enumerate(frange(10.0, 11.0, 0.12)):                  # يهزّ يده من الألم
    pose(S, tt, a=(-70 if i % 2 else -100, 20 if i % 2 else 40), spine=(0, 0, 0))
pose(S, 11.1, a=(-75, -45), b=(-60, 35), head=(15, 0, 0))          # يمسك يده
mouth(S, 11.0, 0.5)
mouth(S, 11.4, 0)

# ---- 11.1–12.4 «ميراي قالت» : تدخل ميراي مسرعة ----
walk(M, 11.0, 12.2, [M_IN, (1.8, 0.1), M1], step=0.2, lift=0.1, swing=38, arm=45)
hold(M, 12.3, M1, S_BK)
brows(M, 11.2, 16)
# ---- 12.4–13.4 «سند تعال»: تشير إليه بيدها ----
for i, tt in enumerate(frange(12.4, 13.3, 0.22)):
    pose(M, tt, b=(-100 if i % 2 else -70, -30), head=(0, 0, 0))
sing(M, 12.45, 13.35, rate=0.2)
# ---- 13.4–15.8 «خلّينا نبعد عن هالمكان»: يبتعدان معاً عن الموقد ----
pose(M, 13.4, b=(0, 0))
pose(S, 13.2, a=(0, 0), b=(0, 0), head=(0, 0, 0))
brows(S, 13.2, 10)
walk(S, 13.4, 15.2, [S_BK, (-0.85, 0.05), S_SAFE], step=0.3)
walk(M, 13.5, 15.4, [M1, (0.95, -0.1), M_SAFE], step=0.3)
hold(S, 15.35, S_SAFE, M_SAFE)
hold(M, 15.5, M_SAFE, S_SAFE)
# ---- 15.8–17 «أنا يمّك»: يدها على كتفه ----
pose(M, 15.8, a=(-70, 35), spine=(6, 0, 0), head=(8, 0, 12))
sing(M, 15.85, 16.85, rate=0.24)
brows(M, 15.8, 6)
pose(S, 16.0, head=(10, 0, -8))
# ---- 17–18.2 «راح أنادي»: تضع يديها حول فمها وتنادي نحو الباب ----
face(M, 17.0, M_SAFE, (-3.4, -0.6))
pose(M, 17.0, a=(-120, 60), b=(-120, -60), spine=(-6, 0, 0), head=(-10, 0, 0))
sing(M, 17.05, 18.15, rate=0.26, big=1.0)
# ---- 18.2–19.8 «يمّه تعالي»: تدخل يدا الأم من اليسار ----
sing(M, 18.25, 19.7, rate=0.24, big=1.0)
pose(M, 19.8, a=(0, 0), b=(0, 0), spine=(0, 0, 0), head=(0, 0, 0))
mom_hidden(18.5)
mom(19.4, -1, (-1.95, 0.25, 1.3), (-3.1, -0.3, 2.4), mitt=False)    # تشير من اليسار بعيدًا عن سند
mom(19.4, 1, (-2.0, -0.25, 1.25), (-3.2, -0.8, 2.3), mitt=False)
mom(20.3, 1, (-3.6, -0.6, 1.3), (-4.8, -1.0, 2.2))
# ---- 19.8–21.2 «إيده توجع»: الأم تأخذه إلى الحوض ويضع يده تحت الماء البارد ----
face(S, 19.6, S_SAFE, (-3.4, -0.6))
pose(S, 19.7, a=(-80, -20), head=(-6, 0, 0))                        # يريها يده
brows(S, 19.7, 20)
walk(S, 19.9, 20.9, [S_SAFE, (-1.2, 0.45), S_SINK], step=0.3)
mom(20.2, -1, (-3.6, -0.4, 1.3), (-4.8, -0.8, 2.2))                 # تبتعد اليدان ليظهر سند وحده عند الحوض
hold(S, 21.0, S_SINK, (S_SINK[0], 2.0))
pose(S, 21.0, a=(-78, 0), b=(0, 0), spine=(14, 0, 0), head=(14, 0, 0))
K(water, 20.95, s=(0.001, 0.001, 1))
K(water, 21.05, s=(1, 1, 1))
EVENTS["water"].append(21.0)
brows(S, 21.6, 0)
squint(S, 21.2, 21.8, 0.5)
mouth(S, 21.7, 0)
hold(M, 20.0, M_SAFE, (-1.4, 1.2))                                   # تراقب من بعيد
pose(M, 20.2, a=(-60, 30), b=(-60, -30), head=(6, 0, 0))
pose(M, 21.6, a=(0, 0), b=(0, 0), head=(0, 0, 0))
K(water, 21.95, s=(1, 1, 1))
K(water, 22.05, s=(0.001, 0.001, 1))
mom_hidden(23.1)

# ---- 22–31.7 اللازمة: «حار حار / القدر حار / إيدك تبعد عن النار / خطوة لورا خطوة كمان / ونادي واحد من الكبار» ----
walk(S, 21.95, 22.55, [S_SINK, (-1.0, 0.4), S_C], step=0.15, lift=0.1, swing=40, arm=50)
walk(M, 21.95, 22.5, [M_SAFE, M_C], step=0.15, lift=0.1, swing=40, arm=50)
for k, p in ((S, S_C), (M, M_C)):
    front(k, 22.6, p)
    brows(k, 22.6, -8)
rattle(21.9, 24.4, amp=6)
for k in KIDS:
    wave_no(k, 22.6, 23.3)
    sing(k, 22.65, 23.3, rate=0.3, big=1.0)
# «القدر حار»: يلتفتان ويشيران إلى القدر خلفهما
for k, p, sgn in ((S, S_C, 1), (M, M_C, -1)):
    pose(k, 23.35, spine=(0, 0, 0), head=(-5, 0, 30 * sgn), a=(0, 0), b=(0, 0))
    if sgn > 0:
        pose(k, 23.45, a=(-130, -40))
    else:
        pose(k, 23.45, b=(-130, 40))
    sing(k, 23.4, 24.4, rate=0.25)
# «إيدك تبعد عن النار»: يخبّئان أيديهما خلف ظهريهما ويهزّان الرأس
for k in KIDS:
    pose(k, 24.6, a=(35, 10), b=(35, -10), head=(0, 0, 0), spine=(-4, 0, 0))
    for i, tt in enumerate(frange(24.8, 26.8, 0.25)):
        pose(k, tt, head=(0, 0, 14 if i % 2 else -14))
    pose(k, 26.85, head=(0, 0, 0))
    sing(k, 24.6, 26.8, rate=0.27)
# «خطوة لورا… خطوة كمان»
for k, p in ((S, S_C), (M, M_C)):
    pose(k, 26.95, a=(-20, 25), b=(-20, -25))
    p1 = (p[0], p[1] - 0.3)
    p2 = (p[0], p[1] - 0.6)
    step_back(k, 27.05, p, p1)
    step_back(k, 28.15, p1, p2)
    sing(k, 27.0, 29.1, rate=0.3)
# «ونادي واحد من الكبار»: يدان حول الفم ثم إشارة للأعلى
for k, p in ((S, (S_C[0], S_C[1] - 0.6)), (M, (M_C[0], M_C[1] - 0.6))):
    pose(k, 29.3, a=(-125, 60), b=(-125, -60), head=(-8, 0, 0))
    sing(k, 29.3, 30.6, rate=0.25, big=1.0)
    pose(k, 30.7, a=(-170, 10), b=(0, 0), head=(-15, 0, 0))
    pose(k, 31.5, a=(0, 0), b=(0, 0), head=(0, 0, 0))
    brows(k, 31.4, 0)
float_hearts(30.8, (0.0, -0.75, 1.75))

# ---- 31.7–36.5 «سند قال: شكله عادي… ما حسبته يحرق إيدي» ----
walk(S, 31.5, 32.4, [(S_C[0], S_C[1] - 0.6), S_V], step=0.28)
walk(M, 31.6, 32.6, [(M_C[0], M_C[1] - 0.6), M_V], step=0.28)
hold(S, 32.5, S_V, POTXY)
hold(M, 32.7, M_V, S_V)
pose(S, 32.9, a=(-40, 45), b=(-40, -45), head=(0, 12, 0), spine=(0, 0, 0))   # يهزّ كتفيه: عادي!
pose(S, 33.3, a=(-55, 55), b=(-55, -55))
sing(S, 32.85, 34.1, rate=0.22)
brows(S, 32.8, 0, up=0.8)
front(S, 34.1, S_V)
for i, tt in enumerate(frange(34.2, 35.3, 0.2)):
    pose(S, tt, head=(0, 0, 16 if i % 2 else -16), a=(0, 0), b=(0, 0))
sing(S, 34.2, 35.3, rate=0.24)
brows(S, 34.2, 14)
pose(S, 35.4, head=(18, 0, 0), a=(-70, -40), b=(-60, 35))       # يمسك يده
sing(S, 35.45, 36.45, rate=0.26, small=0.2)

# ---- 36.5–41.2 «ميراي قالت: حتى المقبض مرّات يحترّ مثل القدر» ----
face(M, 36.5, M_V, POTXY)
pose(M, 36.6, b=(-105, -25), head=(-6, 0, 0))
sing(M, 36.55, 41.1, rate=0.24)
brows(M, 36.6, -10)
HS = HANDLE.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
anim_value(HS, 37.5, 0.0)
for i, tt in enumerate(frange(37.9, 41.0, 0.35)):
    anim_value(HS, tt, 4.0 if i % 2 == 0 else 2.2)
anim_value(HS, 41.3, 0.0)
EVENTS["glow"].append(37.6)
pose(S, 37.6, head=(0, 0, 0), a=(0, 0), b=(0, 0))
hold(S, 37.6, S_V, (POTXY[0] + 0.27, POTXY[1]))
wide_eyes(S, 38.0, 40.8, 1.25)
brows(S, 38.0, 0, up=1)
mouth(S, 38.2, 0.6)
mouth(S, 40.9, 0)
pose(M, 41.1, b=(0, 0), head=(0, 0, 0))

# ---- 41.2–45.9 «القدر على النار ما نلمسه، والبخار يصعد نبتعد عنه» ----
for k, p in ((S, S_V), (M, M_V)):
    front(k, 41.3, p)
    pose(k, 41.5, a=(-100, -45), b=(-100, 45), head=(0, 0, 0))      # ذراعان متقاطعتان: لا!
    brows(k, 41.5, -10)
    sing(k, 41.3, 43.5, rate=0.25)
for k in KIDS:
    for i, tt in enumerate(frange(42.4, 43.4, 0.2)):
        pose(k, tt, head=(0, 0, 12 if i % 2 else -12))
rattle(43.2, 44.6, amp=8)
for k, p in ((S, S_V), (M, M_V)):
    pose(k, 43.6, a=(0, 0), b=(0, 0), head=(0, 0, 0))
    hold(k, 43.6, p, (p[0], p[1] + 2))
    pose(k, 43.7, head=(-25, 0, 0), spine=(-6, 0, 0))               # ينظران إلى البخار
    p2 = (p[0] + (0.0 if k is S else 0.15), p[1] - 0.45)
    walk(k, 44.8, 45.7, [p, p2], step=0.3)
    sing(k, 43.7, 45.8, rate=0.27)
    front(k, 45.8, p2)
    brows(k, 45.8, 0)

# ---- 45.9–50.4 «وإذا إيدنا توجعنا نخبر أهلنا» ----
S_V2, M_V2 = (S_V[0], S_V[1] - 0.45), (M_V[0] + 0.15, M_V[1] - 0.45)
pose(S, 46.0, a=(-70, -40), b=(-60, 35), head=(18, 0, 0))          # يمسك يده
brows(S, 46.0, 18)
pose(M, 46.0, a=(-60, 30), head=(10, 0, -10))
walk(S, 47.6, 48.5, [S_V2, S_L], step=0.3)
walk(M, 47.7, 48.7, [M_V2, M_L], step=0.3)
face(S, 48.6, S_L, (-3.4, -0.6))
face(M, 48.8, M_L, (-3.4, -0.6))
for k in KIDS:
    sing(k, 46.0, 50.3, rate=0.26)
    pose(k, 48.7, a=(-150, 30), b=(-20, -10), head=(-8, 0, 0))     # يلوّحان للأم
    pose(k, 49.1, a=(-150, -10))
    pose(k, 49.5, a=(-150, 30))
mom_hidden(47.8)
mom(49.0, -1, (-1.6, 0.25, 2.6), (-2.1, 0.6, 3.9), mitt=False)          # تنزل من الأعلى
mom(49.0, 1, (-3.6, -0.6, 1.3), (-4.8, -1.0, 2.2), mitt=False)
mom(49.1, 1, (-3.6, -0.6, 6.0), (-4.8, -1.0, 7.0))                      # اليد اليمنى تمرّ فوق الكادر لا عبر رأس سند
mom(49.3, 1, (1.2, 1.4, 6.0), (1.8, 1.7, 7.0))
mom(49.9, 1, (1.1, 1.35, 3.8), (1.7, 1.65, 5.1))
mom(49.5, -1, (S_L[0] - 0.05, S_L[1] + 0.02, 1.98), (S_L[0] - 0.2, S_L[1] + 0.25, 3.6))    # تربّت على رأس سند
mom(49.8, -1, (S_L[0] - 0.05, S_L[1] + 0.02, 1.93), (S_L[0] - 0.2, S_L[1] + 0.25, 3.55))
mom(50.1, -1, (S_L[0] - 0.05, S_L[1] + 0.02, 1.98), (S_L[0] - 0.2, S_L[1] + 0.25, 3.6))
mom(50.35, -1, (-1.0, 0.7, 2.6), (-1.6, 1.1, 3.9))
mom(50.2, 1, (1.0, 1.3, 2.6), (1.6, 1.6, 3.9))
pose(S, 49.5, a=(0, 0), b=(0, 0), head=(-6, 0, 0))
brows(S, 49.6, 0)
float_hearts(49.7, (S_L[0], S_L[1] - 0.1, 1.85))

# ---- 51–55.7 الختام: «حار حار، القدر حار، خلّيه بإيدين الكبار» ----
mom(50.6, -1, (-0.35, 1.5, 3.4), (-1.0, 1.8, 4.6), mitt=True)        # تلبس قفّازي الفرن وتنتظر أعلى الكادر
mom(50.6, 1, (0.85, 1.5, 3.4), (1.5, 1.8, 4.6), mitt=True)
mom(50.95, -1, (-0.35, 1.5, 3.2), (-1.0, 1.8, 4.4))
mom(50.95, 1, (0.85, 1.5, 3.2), (1.5, 1.8, 4.4))
P0 = Vector(POT_KEYS[0][1])
for t, dz, xy in ((51.2, 0.0, (P0.x, P0.y)), (51.6, 0.14, (P0.x, P0.y)), (52.9, 0.14, (BURN["back"].x, BURN["back"].y)),
                  (53.3, 0.0, (BURN["back"].x, BURN["back"].y))):
    pp = (xy[0], xy[1], P0.z + dz)
    pot_key(t, pp)
    mom(t, -1, (pp[0] - 0.33, pp[1], pp[2] + 0.24), (pp[0] - 1.3, pp[1] + 0.2, 2.5))
    mom(t, 1, (pp[0] + 0.33, pp[1], pp[2] + 0.24), (pp[0] + 1.6, pp[1] + 0.25, 2.1))
EVENTS["lift"].append(51.6)
EVENTS["set_down"].append(53.3)
flame_on(flame, 0.0, 51.5)
K(flame, 51.55, s=0.001)
K(flame_back, 53.25, s=0.001)
flame_on(flame_back, 53.35, DURATION)
mom(53.9, -1, (P0.x - 0.6, 1.4, 2.2), (-1.4, 1.7, 3.3))              # تنسحب اليدان إلى الأعلى
mom(53.9, 1, (1.05, 1.85, 2.5), (1.5, 1.95, 3.8))
mom(54.6, -1, (P0.x - 0.9, 1.6, 3.6), (-1.6, 1.8, 4.9))
mom(54.6, 1, (1.05, 1.85, 3.9), (1.5, 1.95, 5.2))
walk(S, 50.6, 51.2, [S_L, S_E], step=0.3)
walk(M, 50.6, 51.3, [M_L, M_E], step=0.3)
for k, p in ((S, S_E), (M, M_E)):
    front(k, 51.35, p)
    wave_no(k, 51.4, 52.2)
    sing(k, 51.0, 55.6, rate=0.25)
    face(k, 52.3, p, P0.to_2d())                                       # يراقبان الأم وهي تنقله
    pose(k, 52.3, a=(0, 0), b=(0, 0), head=(-8, 0, 0))
    front(k, 53.5, p)
    clap(k, 53.5, 54.7)
    pose(k, 54.9, a=(-120, 20), b=(-30, -10), head=(0, 0, 0))         # إبهام للأعلى
    brows(k, 53.5, 0, up=0.6)
pose(S, 55.8, a=(0, 0), b=(0, 0))
pose(M, 55.8, a=(0, 0), b=(0, 0))
pop(sparks, 54.9, (0.1, -0.5, 1.6), radius=0.6, ev="sparkle", size=0.08)
rattle(55.0, 56.0, amp=6)


def _steam_level(t):
    if t < 8.5:
        return 1.0
    if 31.7 < t < 36.5:
        return 0.35                    # «شكله عادي»: بخار قليل
    if 43.4 < t < 45.0:
        return 1.35                    # «والبخار يصعد»
    if 51.4 < t < 53.4:
        return 0.5
    return 0.75


steam(_steam_level)

for k in KIDS:                          # رمشات طبيعية
    for tt in frange(1.3, DURATION, 3.1 if k is S else 3.7):
        if not (2.4 < tt < 6.4 or 9.3 < tt < 11.0 or 21.1 < tt < 21.9 or 37.8 < tt < 41.0):
            blink(k, tt)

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
    # (t0, t1, cam0, cam1, tgt0, tgt1, lens) — عمودي 9:16 لشورتس
    (0.0, 2.6, (0.25, 0.72, 1.28), (0.25, 0.84, 1.22), (0.25, 1.52, 1.0), (0.25, 1.52, 1.0), 30),          # الخطّاف: القدر يفور
    (2.6, 6.4, (-0.05, -1.5, 1.3), (-0.15, -1.95, 1.35), (-0.4, 0.8, 1.05), (-0.4, 0.8, 1.15), 26),       # سند يراقب البخار
    (6.4, 8.8, (0.9, -1.35, 1.25), (0.8, -1.0, 1.2), (-0.3, 0.7, 0.95), (-0.1, 0.95, 0.95), 26),           # يمدّ يده
    (8.8, 11.1, (1.55, 0.45, 1.3), (1.65, 0.3, 1.3), (-0.2, 1.0, 1.05), (-0.3, 0.8, 1.0), 24),          # لمسه وصاح: أخ!
    (11.1, 15.8, (0.25, -3.35, 1.40), (0.00, -3.45, 1.40), (0.25, 0.30, 1.25), (-0.05, 0.00, 1.25), 18),   # ميراي: سند تعال
    (15.8, 20.6, (-0.10, -3.35, 1.35), (-0.25, -3.6, 1.35), (-0.10, -0.30, 1.30), (-0.20, 0.20, 1.30), 18),   # أنا يمّك… يمّه تعالي
    (20.6, 22.0, (-0.15, 0.2, 1.45), (-0.2, 0.35, 1.45), (-1.2, 0.8, 0.9), (-1.45, 1.3, 0.9), 24),       # الماء البارد
    (22.0, 26.9, (0.00, -3.35, 1.20), (0.00, -3.20, 1.20), (0.00, 0.10, 1.30), (0.00, 0.10, 1.30), 20.5),   # اللازمة
    (26.9, 31.7, (0.00, -3.6, 1.25), (0.00, -4.05, 1.3), (0.00, -0.10, 1.30), (0.00, -0.30, 1.30), 18),   # خطوة لورا خطوة كمان
    (31.7, 36.5, (0.25, -3.25, 1.20), (0.30, -3.15, 1.20), (0.25, 0.40, 1.25), (0.30, 0.40, 1.25), 18),   # شكله عادي
    (36.5, 38.6, (0.25, -3.15, 1.30), (0.30, -3.05, 1.30), (0.25, 0.50, 1.30), (0.30, 0.50, 1.30), 20.5),   # حتى المقبض
    (38.6, 41.2, (1.05, 0.95, 1.05), (1.0, 1.0, 1.05), (0.52, 1.52, 0.97), (0.52, 1.52, 0.97), 32),        # المقبض يتوهّج
    (41.2, 43.4, (0.25, -3.25, 1.20), (0.25, -3.15, 1.20), (0.25, 0.40, 1.25), (0.25, 0.40, 1.25), 20.5),   # ما نلمسه
    (43.4, 45.9, (0.30, -3.35, 1.10), (0.30, -3.55, 1.20), (0.30, 0.40, 1.60), (0.30, 0.20, 1.50), 20.5),   # والبخار يصعد
    (45.9, 50.6, (0.4, -3.5, 1.35), (-0.3, -3.5, 1.4), (0.40, -0.10, 1.30), (-0.33, -0.10, 1.35), 18),   # نخبر أهلنا
    (50.6, 53.5, (0.03, -3.75, 2.25), (0.05, -3.65, 2.25), (0.05, 0.80, 1.25), (0.10, 0.90, 1.25), 20.5),   # بإيدين الكبار
    (53.5, 55.2, (0.03, -3.35, 1.20), (0.03, -3.15, 1.20), (0.03, -0.20, 1.35), (0.03, -0.20, 1.35), 18),   # تصفيق
    (55.2, 56.04, (0.68, 0.9, 1.3), (0.68, 1.03, 1.25), (0.68, 1.8, 1.0), (0.68, 1.8, 1.0), 30),         # عودة إلى القدر (حلقة متصلة)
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

# ============================================================ الإضاءة: ضوء نهار من النافذة ومصباح سقف دافئ
sun_d = bpy.data.lights.new("sun", "SUN")
sun_d.energy = 1.2
sun_d.color = (1.0, 0.93, 0.8)
sun_d.angle = radians(8)
sun = link(bpy.data.objects.new("sun", sun_d))
sun.rotation_euler = (radians(48), 0, radians(-28))
key_d = bpy.data.lights.new("key", "AREA")                 # ضوء ناعم من جهة الكاميرا يضيء الوجوه
key_d.energy = 70
key_d.size = 2.5
key_d.color = (1.0, 0.92, 0.82)
key = link(bpy.data.objects.new("key", key_d))
key.location = (1.2, -3.0, 2.6)
key.rotation_euler = (Vector((0.1, 1.5, 0.9)) - Vector((1.2, -3.0, 2.6))).to_track_quat("-Z", "Y").to_euler()
top_d = bpy.data.lights.new("ceiling", "AREA")
top_d.energy = 90
top_d.size = 3.0
top_d.color = (1.0, 0.9, 0.78)
top = link(bpy.data.objects.new("ceiling_light", top_d))
top.location = (0.0, 0.3, 3.2)
win_d = bpy.data.lights.new("window", "AREA")              # ضوء النافذة السماوي خلفهم (حدود ناعمة)
win_d.energy = 40
win_d.size = 1.3
win_d.color = (0.8, 0.9, 1.0)
win = link(bpy.data.objects.new("window_light", win_d))
win.location = (-1.4, 1.85, 2.05)
win.rotation_euler = (radians(-80), 0, 0)
world = bpy.data.worlds.new("sky")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (*lin("#FFF1E0"), 1)
bg.inputs["Strength"].default_value = 0.3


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
        elif n in ("oven_mitt", "mom_sleeve"):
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
def check(step=3, out=None):
    """فحص آلي: تداخل الطفلين فيما بينهما ومع خزائن المطبخ والثلاجة، وقطع الرؤوس من أعلى الصورة، وتراكب الرؤوس على الشاشة."""
    from bpy_extras.object_utils import world_to_camera_view as w2c
    KD = {k["name"]: k for k in KIDS}
    heads = {k["name"]: bpy.data.objects[k["name"] + "_head"] for k in KIDS}
    RECTS = {"counter": (-3.4, 2.7, CT_Y0 - 0.04, CT_Y1), "fridge": (2.7, 3.38, 1.2, WY)}
    def rd(p, r):
        dx = max(r[0] - p.x, 0, p.x - r[1]); dy = max(r[2] - p.y, 0, p.y - r[3]); return (dx * dx + dy * dy) ** 0.5
    AR = scene.render.resolution_y / scene.render.resolution_x
    HOBJ = {k["name"]: [o for o in bpy.data.objects if o.get("who") == k["name"] and o.type == "MESH"
                        and any(kk in o.name for kk in HEAD_KEYS) and "teddy" not in o.name] for k in KIDS}
    HV = {o.name: [v.co.copy() for v in o.data.vertices][::max(1, len(o.data.vertices) // 60)] for L in HOBJ.values() for o in L}
    issues = []
    for f in range(1, F(DURATION), step):
        scene.frame_set(f); t = round((f - 1) / FPS, 2)
        R = {k["name"]: k["root"].matrix_world.translation.copy() for k in KIDS}
        Hp = {n: h.matrix_world.translation.copy() for n, h in heads.items()}
        hr = {n: 0.5 * h.matrix_world.to_scale().x for n, h in heads.items()}
        body = {n: 0.3 * KD[n]["root"].matrix_world.to_scale().x for n in R}
        a, b = "Sanad", "Mirai"
        vis = {n: R[n].z > -1 for n in R}
        if vis[a] and vis[b]:
            d = ((R[a] - R[b]).to_2d()).length
            if d < body[a] + body[b] + 0.3: issues.append((t, "kids_body", round(d, 2)))
            dh = (Hp[a] - Hp[b]).length
            if dh < hr[a] + hr[b] + 0.3: issues.append((t, "kids_heads", round(dh, 2)))
            ca, cb = w2c(scene, cam, Hp[a]), w2c(scene, cam, Hp[b])
            if ca.z > 0 and cb.z > 0 and 0 < ca.x < 1 and 0 < cb.x < 1:
                ta = w2c(scene, cam, Hp[a] + Vector((0, 0, hr[a]))); ra = abs(ta.y - ca.y) * AR
                tb = w2c(scene, cam, Hp[b] + Vector((0, 0, hr[b]))); rb = abs(tb.y - cb.y) * AR
                sd = ((ca.x - cb.x) ** 2 + ((ca.y - cb.y) * AR) ** 2) ** 0.5
                if sd < (ra + rb) * 1.15: issues.append((t, "heads_overlap_on_screen", round(sd / (ra + rb), 2)))
        if vis[a] and vis[b]:                              # مسافة ظاهرة بين رأسَي الطفلين (مع الشعر) على الشاشة
            bb = {}
            for n in (a, b):
                xs, ys = [], []
                for o in HOBJ[n]:
                    mw = o.matrix_world
                    for c8 in HV[o.name]:
                        q = w2c(scene, cam, mw @ c8)
                        if q.z > 0: xs.append(q.x); ys.append(q.y)
                if xs: bb[n] = (min(xs), max(xs), min(ys), max(ys))
            if len(bb) == 2:
                A, B = bb[a], bb[b]
                inside = lambda r: r[1] > 0 and r[0] < 1 and r[3] > 0 and r[2] < 1
                if inside(A) and inside(B):
                    gx = max(A[0] - B[1], B[0] - A[1]); gy = max(A[2] - B[3], B[2] - A[3]) / AR
                    gap = max(gx, gy)
                    if gap < 0.06: issues.append((t, "heads_touch_on_screen", round(gap, 3)))
            for n, r in bb.items():                         # رأس مقصوص عند حافة الصورة اليمنى أو اليسرى
                if r[3] > 0.05 and r[2] < 0.95 and ((r[0] < 0 < r[1]) or (r[0] < 1 < r[1])):
                    issues.append((t, n + "_head_cut_side", round(min(r[1], 1 - r[0]), 2)))
        for n in R:
            if not vis[n]:
                continue
            for rn, r in RECTS.items():
                if rd(R[n], r) < body[n] * 0.8: issues.append((t, n + "_in_" + rn, round(rd(R[n], r), 2)))
            c = w2c(scene, cam, Hp[n]); top = w2c(scene, cam, Hp[n] + Vector((0, 0, hr[n])))
            if 0.05 < c.x < 0.95 and c.z > 0 and top.y > 1.0 and c.y < 1.0: issues.append((t, n + "_head_cut", round(top.y, 2)))
            for m in MOM:                                   # يد الأم داخل رأس أحد الطفلين
                hp = m["hand"].matrix_world.translation
                if (hp - Hp[n]).length < hr[n] + 0.04: issues.append((t, n + "_mom_hand_in_head", round((hp - Hp[n]).length, 2)))
                ax = m["hand"].matrix_world.to_quaternion() @ Vector((0, 0, 1))
                best = 9
                for i in range(0, 31):                      # كُمّ الأم (أسطوانة نصف قطرها 0.1) يخترق رأس الطفل أو جسمه
                    q = hp + ax * (0.13 + 1.47 * i / 30)
                    best = min(best, (q - Hp[n]).length - hr[n] - 0.1)
                    bz = R[n] + Vector((0, 0, 0.75 * KD[n]["root"].matrix_world.to_scale().x))
                    dxy = (q - bz).to_2d().length
                    if abs(q.z - bz.z) < 0.45 and dxy < body[n] + 0.1:
                        best = min(best, dxy - body[n] - 0.1)
                if best < 0.04: issues.append((t, n + "_mom_sleeve_hits", round(best, 2)))
                c = w2c(scene, cam, Hp[n]); tp = w2c(scene, cam, Hp[n] + Vector((0, 0, hr[n]))); rr = abs(tp.y - c.y) * AR
                if c.z > 0 and -0.1 < c.x < 1.1:
                    sb = 9
                    for i in range(0, 31):                  # الكُمّ يمرّ فوق وجه الطفل في الصورة
                        q = w2c(scene, cam, hp + ax * (0.13 + 1.47 * i / 30))
                        if q.z > 0 and 0 < q.x < 1 and 0 < q.y < 1:
                            sb = min(sb, ((q.x - c.x) ** 2 + ((q.y - c.y) * AR) ** 2) ** 0.5 / rr)
                    if sb < 1.15: issues.append((t, n + "_mom_sleeve_over_face", round(sb, 2)))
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
    ap.add_argument("--out", default="build/ep12/frames")
    ap.add_argument("--res", default="540x960")
    ap.add_argument("--samples", type=int, default=16)
    ap.add_argument("--frames", nargs=2, type=int)
    ap.add_argument("--still")
    ap.add_argument("--events")
    ap.add_argument("--save")
    ap.add_argument("--check")
    args = ap.parse_args(argv)

    if args.events:
        Path(args.events).parent.mkdir(parents=True, exist_ok=True)
        Path(args.events).write_text(json.dumps({k: sorted(v) for k, v in EVENTS.items()}), encoding="utf-8")
        print(f"events -> {args.events}")
        return

    w, h = (int(v) for v in args.res.lower().split("x"))
    r = scene.render
    r.resolution_x, r.resolution_y = w, h
    r.resolution_percentage = 100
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
