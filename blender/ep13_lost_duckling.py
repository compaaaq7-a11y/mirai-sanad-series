"""سند وميراي وفرخ البطة الضائع (قصة قصيرة ثلاثية الأبعاد، 52 ثانية، شورتس عمودي 9:16، بلا كلام وبلا كتابة).

فرخ بطة يرتجف بين القصب قرب البركة؛ سند (بشبكة الفراشات) وميراي يسمعانه فيجدانه، ويمشيان معه حول البركة.
الضفدع على الصخرة ينقّ ويشير نحو الجسر الخشبي ثم يقفز في الماء؛ الفرخ يركض فيجد أمه، فتحضنه بجناحيها
وتنحني شكراً للطفلين، ثم تسبح العائلة في البركة والطفلان يلوّحان في ضوء الغروب.

التقنيات: أرض إجرائية (ضجيج فراكتالي وحوض بركة)، مواد فيزيائية PBR (خشونة وتنتوءات إجرائية، ماء شفاف بانكسار،
خشب بعروق)، ساعة الغروب الذهبية (سماء فيزيائية وشمس منخفضة)، كاميرا مطاردة (تتبع الهدف بتأخّر ناعم)،
أنظمة جسيمات (عشب، أزهار، قصب، غبار ذهبي طافٍ، رذاذ الماء)، ومعالجة لاحقة (توهّج، تشتّت عدسة، تدرّج ألوان).

    python blender/ep13_lost_duckling.py --still 1.5,5,9.5,14.5,20,25.5,28.3,33,37,39.8,49 --res 540x960 --samples 12 --out build/ep13/stills
    python blender/ep13_lost_duckling.py --frames 1 40 --res 720x1280 --samples 24 --out build/ep13/frames
    python blender/ep13_lost_duckling.py --check build/ep13/check.txt --res 720x1280
    python blender/ep13_lost_duckling.py --events build/ep13/events.json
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
DURATION = 52.0
random.seed(13)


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

# تسجيل مواضع الجذور لحساب كاميرا المطاردة لاحقاً بلا تقييم المشهد إطاراً بإطار
PATHS: dict = defaultdict(dict)
_K0 = K


def K(o, t, loc=None, rx=None, ry=None, rz=None, s=None, interp=None):
    if loc is not None:
        PATHS[o.name][F(t)] = tuple(loc)
    _K0(o, t, loc=loc, rx=rx, ry=ry, rz=rz, s=s, interp=interp)


def smoothstep(a, b, x):
    u = min(1.0, max(0.0, (x - a) / (b - a)))
    return u * u * (3 - 2 * u)


# ============================================================ المواد الفيزيائية (PBR)
def nodes_of(m):
    nt = m.node_tree
    return nt, nt.nodes["Principled BSDF"]


def pbr(name, hexc, rough=0.6, rough_var=0.18, rough_scale=18.0, bump=0.0, bump_scale=40.0, vary=None,
        metal=0.0, sheen=0.0, sss=0.0, coat=0.0, spec=0.5, emit=0.0):
    """مادة فيزيائية: لون مع تباين طبيعي، خشونة يغيّرها ملمس إجرائي، ونتوءات دقيقة."""
    m = mat(name, hexc, rough, emit=emit, vary=vary, bump=(bump, bump_scale) if bump else None, metal=metal)
    nt, b = nodes_of(m)
    if rough_var:
        tx = nt.nodes.new("ShaderNodeTexNoise")
        tx.inputs["Scale"].default_value = rough_scale
        tx.inputs["Detail"].default_value = 4
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = max(0.02, rough - rough_var)
        mr.inputs["To Max"].default_value = min(1.0, rough + rough_var)
        nt.links.new(tx.outputs["Fac"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = spec
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen
        b.inputs["Sheen Roughness"].default_value = 0.45
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (1.0, 0.5, 0.25)
        b.inputs["Subsurface Scale"].default_value = 0.05
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.08
    return m


def wood(name, a, b2, grain=14.0):
    """خشب بعروق طبيعية (موجات ملتوية) وخشونة متغيّرة."""
    m = pbr(name, a, 0.62, 0.15, 30, bump=0.25, bump_scale=60)
    nt, b = nodes_of(m)
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.inputs["Scale"].default_value = grain
    wv.inputs["Distortion"].default_value = 6.0
    wv.inputs["Detail"].default_value = 3.0
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 9.0)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].color = (*lin(a), 1)
    rp.color_ramp.elements[1].color = (*lin(b2), 1)
    nt.links.new(wv.outputs["Fac"], rp.inputs["Fac"])
    nt.links.new(rp.outputs["Color"], b.inputs["Base Color"])
    return m


GRASS = pbr("grass", "#5FA83E", 0.78, 0.15, 6, bump=0.35, bump_scale=120, vary=("#A5D65C", 0.35), sheen=0.3)
BLADES = pbr("blades", "#4F9A36", 0.55, 0.15, 30, vary=("#8CC24E", 1.5), sss=0.15)
MUD = pbr("mud", "#5E4A33", 0.55, 0.3, 14, bump=0.5, bump_scale=30, vary=("#3F3224", 3))
WATER = mat("water", "#4FB0BE", 0.04)
_wnt, _wb = nodes_of(WATER)
_wb.inputs["Transmission Weight"].default_value = 0.55
_wb.inputs["IOR"].default_value = 1.33
_wtx = _wnt.nodes.new("ShaderNodeTexNoise")
_wtx.noise_dimensions = "4D"
_wtx.inputs["Scale"].default_value = 7.0
_wtx.inputs["Detail"].default_value = 3.0
_wbn = _wnt.nodes.new("ShaderNodeBump")
_wbn.inputs["Strength"].default_value = 0.12
_wnt.links.new(_wtx.outputs["Fac"], _wbn.inputs["Height"])
_wnt.links.new(_wbn.outputs["Normal"], _wb.inputs["Normal"])
for _t, _w in ((0.0, 0.0), (DURATION, 7.0)):                 # تموّج الماء طوال الحلقة
    _wtx.inputs["W"].default_value = _w
    _wtx.inputs["W"].keyframe_insert("default_value", frame=F(_t))
POND_BED = pbr("pond_bed", "#5E8A4A", 0.7, 0.2, 8, bump=0.4, bump_scale=10, vary=("#2C4124", 2))
STONE = pbr("stone", "#9C968C", 0.72, 0.2, 10, bump=0.8, bump_scale=14, vary=("#7D786F", 5))
MOSS = pbr("moss", "#5E8F3A", 0.85, 0.1, 20, bump=0.6, bump_scale=60, sheen=0.6)
PLANK = wood("plank", "#B37A45", "#8A5730")
RAIL = wood("rail", "#9C6638", "#774A26", 10)
BARK = pbr("bark", "#6E4628", 0.88, 0.1, 10, bump=0.9, bump_scale=22, vary=("#4F321D", 12))
LEAF = pbr("leaves", "#4FA23E", 0.6, 0.2, 8, bump=0.5, bump_scale=14, vary=("#8CC84E", 2.5), sss=0.25)
LEAF_W = pbr("leaves_warm", "#7DAE3A", 0.6, 0.2, 8, bump=0.5, bump_scale=14, vary=("#C9C24E", 2.5), sss=0.25)
REED = pbr("reed", "#5C9A35", 0.5, 0.15, 30, vary=("#8DBB4C", 4), sss=0.2)
CATTAIL = pbr("cattail", "#6A3E22", 0.8, 0.1, 40, bump=0.3, bump_scale=200, sheen=0.7)
LILY = pbr("lily_pad", "#3F8F36", 0.25, 0.1, 20, vary=("#5FAE45", 3), coat=0.5)
LOTUS = pbr("lotus", "#FF9CC2", 0.45, 0.1, 20, vary=("#FFFFFF", 2), sss=0.35)
LOTUS_C = pbr("lotus_center", "#FFD34D", 0.5)
HILL = pbr("hill", "#79B24A", 0.85, 0.1, 3, vary=("#A8C760", 0.15))
CLOUD = mat("cloud", "#FFF4E6", 0.9, emit=0.35)
CLOUD.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*lin("#FFC98A"), 1)
PETALS = [pbr(f"petal{i}", c, 0.45, 0.1, 20, sss=0.3) for i, c in enumerate(["#FF6FA3", "#FFFFFF", "#B98CFF", "#FFB23D"])]
FLOWER_C = pbr("flower_center", "#FFD23F", 0.5)
DUCK_W = pbr("duck_white", "#FBF6EC", 0.6, 0.1, 40, sheen=0.8)
DUCK_Y = pbr("duckling", "#FFD84A", 0.7, 0.1, 40, vary=("#FFE68A", 9), sheen=1.0)
DUCK_BILL = pbr("bill", "#FF9A1F", 0.35, 0.1, 30, coat=0.3)
DUCK_EYE = mat("duck_eye", "#120A05", 0.1)
FROG = pbr("frog", "#62B83F", 0.35, 0.15, 25, vary=("#8FD35A", 6), coat=0.8, sss=0.15)
FROG_B = pbr("frog_belly", "#E8EFA0", 0.4, 0.1, 25, coat=0.6)
FROG_SAC = pbr("frog_sac", "#F2E6A0", 0.3, 0.05, 25, coat=0.7, sss=0.4)
FROG_SPOT = pbr("frog_spot", "#3F7F2A", 0.4)
EYE_W = pbr("eye_white", "#FFFFFF", 0.2, 0.05, 20, coat=0.6)
BFLY = pbr("butterfly", "#FF8A2B", 0.45, 0.1, 20, sss=0.4, emit=0.3)
BFLY_D = mat("butterfly_dark", "#2A1E18", 0.5)
NET_H = wood("net_handle", "#C58B52", "#9E6A3A", 20)
NET_R = pbr("net_ring", "#F2C94C", 0.35, 0.1, 20, metal=0.3)
NET_M = mat("net_mesh", "#FFFFFF", 0.6)
NET_M.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.45
SHINE = mat("shine", "#FFFFFF", 0.1, emit=3.0)
SPARK = mat("spark", "#FFD95A", 0.3, emit=3.0)
HEART = mat("heart", "#FF6F91", 0.35, emit=1.5)
MOUTH_O = mat("mouth_open", "#7A1F2E", 0.5)
TONGUE_K = mat("kid_tongue", "#FF8C9A", 0.5)
POLLEN = mat("pollen", "#FFE2A0", 0.5, emit=5.0)
DROP = mat("drop", "#D9F3FF", 0.05, emit=0.6)
DROP.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.8
RIPPLE = mat("ripple", "#FFFFFF", 0.1, emit=0.8)
RIPPLE.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.35

# ============================================================ الأرض الإجرائية والبركة
from mathutils import noise as mnoise

PC = Vector((1.0, 3.2))          # مركز البركة
PRX, PRY = 4.3, 2.6              # نصفا قطر البركة
WATER_Z = -0.1


def pond_d(x, y):
    return math.hypot((x - PC.x) / PRX, (y - PC.y) / PRY)


def terrain_z(x, y):
    """ارتفاع الأرض: مستوية حيث يمشي الجميع (لتلامس الأقدام الأرض)، وحوض البركة، وتلال متموّجة بعيداً."""
    d = pond_d(x, y)
    z = 0.0
    if d < 1.0:
        z = -0.78 * (1 - d * d) ** 0.7
    r = math.hypot(x - PC.x, (y - PC.y) * 0.8)
    hill = smoothstep(10.0, 26.0, r)
    if hill > 0:
        n = mnoise.fractal(Vector((x * 0.07, y * 0.07, 0.37)), 0.55, 2.0, 5)
        z += hill * (2.4 + 2.2 * n)
        z += hill * 0.25 * mnoise.noise(Vector((x * 0.6, y * 0.6, 1.3)))
    return z


GX0, GX1, GY0, GY1, GS = -34.0, 36.0, -22.0, 44.0, 0.2
nx, ny = int((GX1 - GX0) / GS) + 1, int((GY1 - GY0) / GS) + 1
verts, faces = [], []
for j in range(ny):
    y = GY0 + j * GS
    for i in range(nx):
        x = GX0 + i * GS
        verts.append((x, y, terrain_z(x, y)))
for j in range(ny - 1):
    for i in range(nx - 1):
        a = j * nx + i
        faces.append((a, a + 1, a + nx + 1, a + nx))
_tm = bpy.data.meshes.new("terrain")
_tm.from_pydata(verts, [], faces)
_tm.update()
for p in _tm.polygons:
    p.use_smooth = True
TERRAIN = link(bpy.data.objects.new("terrain", _tm))
for m_ in (GRASS, BLADES, MUD, POND_BED):
    _tm.materials.append(m_)
for p in _tm.polygons:                       # الطين على حافة الماء، وقاع البركة أخضر داكن
    c = p.center
    d = pond_d(c.x, c.y)
    p.material_index = 3 if d < 0.88 else 0          # قاع البركة تحت الماء فقط: بلا شريط داكن متعرّج عند الحافة
# مجموعات الكثافة: العشب، والأزهار، والقصب حول البركة
vg_g = TERRAIN.vertex_groups.new(name="grass")
vg_f = TERRAIN.vertex_groups.new(name="flowers")
vg_r = TERRAIN.vertex_groups.new(name="reeds")
for v in _tm.vertices:
    x, y = v.co.x, v.co.y
    d = pond_d(x, y)
    r = math.hypot(x - PC.x, y - PC.y)
    wg = smoothstep(1.04, 1.12, d) * (1 - smoothstep(13.0, 17.0, r))
    if wg > 0.01:
        vg_g.add([v.index], wg, "REPLACE")
    wf = smoothstep(1.35, 1.6, d) * (1 - smoothstep(9.0, 12.0, r)) * (0.5 + 0.5 * mnoise.noise(Vector((x * 0.5, y * 0.5, 4.0))))
    if wf > 0.05 and not (-1.6 < y < 0.4 and x < 3.2):        # لا أزهار على ممرّ المشي الأمامي
        vg_f.add([v.index], wf, "REPLACE")
    wr = smoothstep(0.9, 0.97, d) * (1 - smoothstep(1.06, 1.14, d))
    if wr > 0.01 and (y > PC.y - 0.6 or x > 4.6 or x < -3.6):  # القصب على الضفاف الجانبية والخلفية فقط
        vg_r.add([v.index], wr, "REPLACE")

# الماء: سطح شفاف يغطي الحوض
bpy.ops.mesh.primitive_circle_add(vertices=96, radius=1.0, fill_type="NGON", location=(PC.x, PC.y, WATER_Z))
POND = bpy.context.object
POND.name = "pond_water"
POND.scale = (PRX * 1.02, PRY * 1.02, 1)
POND.data.materials.append(WATER)


def hair_system(obj, name, group, count, length, material_slot=None, children=0, inst=None, size=1.0,
                size_rand=0.4, seed=1):
    """نظام جسيمات شعري ثابت (يُحسب بلا محاكاة، فيتطابق في كل الأجهزة)."""
    mod = obj.modifiers.new(name, "PARTICLE_SYSTEM")
    psys = obj.particle_systems[mod.particle_system.name] if hasattr(mod, "particle_system") else obj.particle_systems[-1]
    psys.seed = seed
    ps = psys.settings
    ps.name = name
    ps.type = "HAIR"
    ps.count = count
    ps.hair_length = length
    ps.use_advanced_hair = False
    ps.emit_from = "FACE"
    ps.use_even_distribution = True
    psys.vertex_group_density = group
    if inst is not None:
        ps.render_type = "COLLECTION"
        ps.instance_collection = inst
        ps.use_collection_pick_random = True
        ps.particle_size = size
        ps.size_random = size_rand
        ps.use_rotations = True
        ps.rotation_mode = "GLOB_Z"
        ps.phase_factor_random = 2.0
    else:
        ps.material_slot = material_slot
        ps.root_radius = 1.0
        ps.tip_radius = 0.0
        ps.radius_scale = 0.0045
        ps.use_hair_bspline = True
        ps.brownian_factor = 0.02
        ps.factor_random = 0.0
        if children:
            ps.child_type = "INTERPOLATED"
            ps.rendered_child_count = children
            ps.child_percent = 1
            ps.child_radius = 0.06
            ps.roughness_1 = 0.02
            ps.roughness_endpoint = 0.03
            ps.clump_factor = 0.15
    return ps


GRASS_PS = hair_system(TERRAIN, "grass", "grass", 42000, 0.075, "blades", children=5, seed=3)


def instance_collection(name, builders):
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    for fn in builders:
        for o in fn():
            for c in o.users_collection:
                c.objects.unlink(o)
            col.objects.link(o)
    col.hide_render = False
    return col


def flower_proto(i):
    def make():
        pm = PETALS[i]
        root = link(bpy.data.objects.new(f"flower_proto{i}", None))
        out = [root]
        stem = rod(f"fstem{i}", (0, 0, 0), (0, 0, 1.0), 0.06, LEAF, root)
        out.append(stem)
        out.append(part("ball", f"fcen{i}", (0, 0, 1.0), (0.2, 0.2, 0.14), FLOWER_C, root))
        for k in range(6):
            a = k * 2 * math.pi / 6
            out.append(part("ball", f"fpet{i}_{k}", (0.28 * cos(a), 0.28 * sin(a), 0.97), (0.26, 0.15, 0.06), pm, root,
                            rot=(0, 0, math.degrees(a))))
        return out
    return make


def reed_proto(i):
    def make():
        root = link(bpy.data.objects.new(f"reed_proto{i}", None))
        out = [root]
        h = 1.0 + 0.2 * i
        for k in range(3):
            a = k * 2.1 + i
            tip = (0.08 * cos(a), 0.08 * sin(a), h * (0.8 + 0.1 * k))
            out.append(rod(f"reedb{i}_{k}", (0.02 * cos(a), 0.02 * sin(a), 0), tip, 0.018, REED, root, kind="taper"))
        if i % 2 == 0:
            out.append(part("cyl", f"cat{i}", (0.03, 0.0, h * 0.86), (0.035, 0.035, 0.16), CATTAIL, root))
        return out
    return make


FLOWERS = instance_collection("flower_instances", [flower_proto(i) for i in range(4)])
REEDS = instance_collection("reed_instances", [reed_proto(i) for i in range(3)])
# القوالب عند الأصل في مجموعة مستبعدة من الرسم: تظهر نسخها في الجسيمات فقط
for col in (FLOWERS, REEDS):
    bpy.context.view_layer.layer_collection.children[col.name].exclude = True
FLOWER_PS = hair_system(TERRAIN, "flowers", "flowers", 900, 0.1, inst=FLOWERS, size=0.15, size_rand=0.35, seed=5)
REED_PS = hair_system(TERRAIN, "reeds", "reeds", 700, 0.1, inst=REEDS, size=0.9, size_rand=0.35, seed=7)
_ss = TERRAIN.modifiers.new("smooth_bank", "SUBSURF")          # حافة ماء ناعمة بلا تعرّج (الأرض المستوية تبقى مستوية)
_ss.levels = _ss.render_levels = 1

# ============================================================ القصب الذي يختبئ فيه الفرخ (يدوي، لتحكّم أدق)
DK0 = Vector((-2.78, 0.95, 0.0))      # مكان الفرخ الضائع
for gi, (gx, gy, n_) in enumerate(((-3.3, 0.7, 30), (-2.25, 0.72, 26))):   # أمام الفرخ (من جهة الجنوب) لا بين الكاميرا والطفلين
    for k in range(n_):
        a = random.uniform(0, 2 * math.pi)
        rr = random.uniform(0, 0.22)
        x, y = gx + rr * cos(a), gy + rr * sin(a) * 0.8
        h = random.uniform(0.4, 0.75)
        lean = random.uniform(-0.12, 0.12)
        rod(f"clump{gi}_{k}", (x, y, 0), (x + lean, y + lean * 0.5, h), 0.0075, REED, kind="taper")
        if k % 5 == 0:
            part("cyl", f"clumpcat{gi}_{k}", (x + lean * 0.86, y + lean * 0.43, h * 0.86), (0.022, 0.022, 0.11), CATTAIL)

# ============================================================ الصخرة التي يجلس عليها الضفدع
ROCK_P = Vector((0.5, 0.82, 0.0))
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1.0, location=(ROCK_P.x, ROCK_P.y, 0.02))
ROCK = bpy.context.object
ROCK.name = "frog_rock"
ROCK.scale = (0.42, 0.36, 0.24)
for p in ROCK.data.polygons:
    p.use_smooth = True
_tx = bpy.data.textures.new("rock_noise", "CLOUDS")
_tx.noise_scale = 0.45
_dm = ROCK.modifiers.new("displace", "DISPLACE")
_dm.texture = _tx
_dm.strength = 0.18
ROCK.data.materials.append(STONE)
ROCK.data.materials.append(MOSS)
for p in ROCK.data.polygons:
    if p.normal.z > 0.55 and p.center.y > 0.1:
        p.material_index = 1
ROCK_TOP = 0.02 + 0.24 + 0.03

# ============================================================ أوراق اللوتس والزهور على الماء
PADS = [(-0.6, 2.6, 0.32), (0.2, 3.9, 0.36), (1.9, 3.5, 0.3), (2.6, 4.6, 0.28), (-1.6, 3.8, 0.34), (0.9, 1.55, 0.26),
        (-2.2, 2.7, 0.3), (3.4, 3.2, 0.26), (1.4, 4.9, 0.3)]
for i, (x, y, r) in enumerate(PADS):
    part("cyl", f"pad{i}", (x, y, WATER_Z + 0.008), (r, r, 0.012), LILY, rot=(0, 0, random.uniform(0, 360)))
    if i % 3 == 0:
        for k in range(7):
            a = k * 2 * math.pi / 7
            part("ball", f"lotus{i}_{k}", (x + 0.06 * cos(a), y + 0.06 * sin(a), WATER_Z + 0.06), (0.09, 0.04, 0.05), LOTUS,
                 rot=(0, -35, math.degrees(a)))
        part("ball", f"lotusc{i}", (x, y, WATER_Z + 0.07), (0.05, 0.05, 0.03), LOTUS_C)

# ============================================================ الجسر الخشبي
BX, BY0, BY1, BH, BW = 4.6, 0.75, 5.65, 0.55, 1.05


def bridge_z(y):
    u = (y - BY0) / (BY1 - BY0)
    return 0.05 + BH * math.sin(math.pi * min(1, max(0, u)))


NPL = 26
for i in range(NPL):
    y = BY0 + (i + 0.5) * (BY1 - BY0) / NPL
    z = bridge_z(y)
    dz = bridge_z(y + 0.05) - bridge_z(y - 0.05)
    ang = math.degrees(math.atan2(dz, 0.1))
    part("cube", f"plank{i}", (BX + random.uniform(-0.02, 0.02), y, z), (BW, (BY1 - BY0) / NPL * 0.86, 0.05), PLANK,
         rot=(ang, 0, random.uniform(-1.5, 1.5)))
for s in (-1, 1):
    x = BX + s * (BW / 2 - 0.04)
    prev = None
    for i in range(9):
        y = BY0 + 0.1 + i * (BY1 - BY0 - 0.2) / 8
        z = bridge_z(y)
        rod(f"post{s}_{i}", (x, y, z - 0.02 if i not in (0, 8) else -0.3), (x, y, z + 0.5), 0.035, RAIL)
        top = (x, y, z + 0.5)
        if prev:
            rod(f"rail{s}_{i}", prev, top, 0.028, RAIL)
        prev = top
    for i in range(3):                                      # دعامات تحت الجسر داخل الماء
        y = BY0 + (BY1 - BY0) * (0.3 + 0.2 * i)
        rod(f"pile{s}_{i}", (x, y, -0.7), (x, y, bridge_z(y) - 0.03), 0.06, RAIL)

# ============================================================ الأشجار والشجيرات والتلال والغيوم


def tree(name, p, h=3.0, r=1.1, warm=False):
    z0 = terrain_z(p.x, p.y)
    part("taper", f"{name}_trunk", (p.x, p.y, z0 + h / 2), (0.24, 0.24, h), BARK)
    lf = LEAF_W if warm else LEAF
    for i, (dx, dy, dz, rr) in enumerate([(0, 0, h + 0.6, r * 1.15), (0.8, 0.2, h + 0.2, r * 0.85),
                                          (-0.8, 0.1, h + 0.3, r * 0.9), (0.2, 0.5, h + 1.2, r * 0.8),
                                          (-0.4, -0.4, h + 0.1, r * 0.75), (0.5, -0.5, h + 0.7, r * 0.7)]):
        part("ico", f"{name}_leaf{i}", (p.x + dx, p.y + dy, z0 + dz), (rr, rr * 0.95, rr * 0.85), lf)


for i, (x, y, h, r, w) in enumerate([(-6.2, 5.8, 3.2, 1.25, False), (7.6, 6.4, 3.6, 1.35, True), (-9.0, 1.2, 2.8, 1.1, True),
                                     (10.0, 1.0, 3.0, 1.2, False), (2.2, 9.6, 3.4, 1.3, False), (-3.0, 10.5, 3.0, 1.2, True),
                                     (12.5, 9.0, 3.8, 1.4, True), (-13.0, 8.0, 3.5, 1.3, False), (-11.5, -6.0, 3.0, 1.2, True),
                                     (11.0, -7.0, 3.2, 1.25, False)]):
    tree(f"tree{i}", Vector((x, y, 0)), h, r, w)
for i in range(30):
    a = random.uniform(0, 2 * math.pi)
    rr_ = random.uniform(7.2, 12.0)
    x, y = PC.x + rr_ * cos(a), PC.y + rr_ * sin(a) * 0.9
    if (-4.5 < x < 6.5 and y < 0.5) or (-2.8 < x < 2.2 and y > 5.0):
        continue
    for j in range(3):
        r = random.uniform(0.3, 0.55)
        part("ico", f"bush{i}_{j}", (x + random.uniform(-0.3, 0.3), y + random.uniform(-0.3, 0.3),
                                     terrain_z(x, y) + r * 0.7), (r, r, r * 0.85), random.choice((LEAF, LEAF_W)))
for i, (x, z) in enumerate([(-22, 14), (-6, 17), (10, 15.5), (26, 13), (2, 19)]):
    for j in range(6):
        r = random.uniform(1.4, 2.6)
        part("ball", f"cloud{i}_{j}", (x + j * 1.7 - 4.2, 70, z + random.uniform(-0.6, 0.8)), (r * 1.4, r * 0.7, r * 0.8), CLOUD)
for i, (x, z) in enumerate([(-30, 12), (-12, 14), (14, 13.5), (30, 12.5)]):
    for j in range(5):
        r = random.uniform(1.2, 2.2)
        part("ball", f"cloudS{i}_{j}", (x + j * 1.6 - 3.2, -60, z + random.uniform(-0.5, 0.6)), (r * 1.4, r * 0.7, r * 0.8), CLOUD)

# ============================================================ الشخصيتان v2: تركيب المفاصل والتعابير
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



# ============================================================ شبكة الفراشات في يد سند
bpy.context.view_layer.update()
_hand = SANAD["hands"][1]
_hp = _hand.matrix_world.translation.copy()
NET = empty("net_root", _hp)
_tip = _hp + Vector((0.0, -0.55, -0.35))
rod("net_handle", (0, 0, 0), tuple(_tip - _hp), 0.018, NET_H, NET)
_dir = (_tip - _hp).normalized()
_ring_c = (_tip - _hp) + _dir * 0.16
_ring = part("ico", "net_ring_dummy", tuple(_ring_c), 0.001, NET_R, NET)
bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.012, location=(0, 0, 0))
_tor = bpy.context.object
_tor.name = "net_ring"
_tor.data.materials.append(NET_R)
_tor.parent = NET
_tor.location = _ring_c
_tor.rotation_euler = _dir.to_track_quat("Z", "Y").to_euler()
bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.16, radius2=0.02, depth=0.3, end_fill_type="NOTHING")
_cone = bpy.context.object
_cone.name = "net_bag"
_cone.data.materials.append(NET_M)
_cone.parent = NET
_cone.location = _ring_c + _dir * 0.15
_cone.rotation_euler = _dir.to_track_quat("Z", "Y").to_euler()
for _o in (_cone,):
    for p in _o.data.polygons:
        p.use_smooth = True
NET.parent = _hand
NET.matrix_parent_inverse = _hand.matrix_world.inverted()

# ============================================================ البط
def duck(name, pos, rz, mom=False, s=None):
    s = s if s is not None else (1.0 if mom else 0.5)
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
    hs = 1.0 if mom else 1.25                           # رأس الفرخ أكبر نسبياً (ألطف)
    part("sphere", f"{name}_head", (0, 0, 0.04), (0.13 * hs, 0.14 * hs, 0.12 * hs), body_m, head)
    part("sphere", f"{name}_bill", (0, -0.17 * hs, 0.01), (0.075, 0.1, 0.03), DUCK_BILL, head)
    es = 1.0 if mom else 1.35
    for sx in (1, -1):
        part("sphere", f"{name}_eye{sx}", (0.085 * sx * hs, -0.07 * hs, 0.08), (0.022 * es, 0.018 * es, 0.026 * es), DUCK_EYE, head)
        part("sphere", f"{name}_shine{sx}", (0.093 * sx * hs, -0.085 * hs, 0.092), 0.007 * es, SHINE, head)
    if not mom:
        part("sphere", f"{name}_tuft", (0, 0.02, 0.04 + 0.12 * hs), (0.03, 0.05, 0.05), body_m, head, rot=(-30, 0, 0))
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
    return {"root": root, "body": bd, "neck": hp, "head": head, "tail": tail, "wings": wings, "feet": feet, "s": s,
            "name": name}


def waddle(d, t0, t1, p0, p1, step=0.2, roll=9, z=0.0, ev="duck_steps"):
    rz = heading(p0, p1)
    n = max(2, int(round((t1 - t0) / step)))
    for i in range(n + 1):
        u = i / n
        t = t0 + (t1 - t0) * u
        K(d["root"], t, loc=(p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, z), rz=rz)
        sg = (1 if i % 2 else -1) if i < n else 0
        K(d["body"], t, ry=roll * sg)
        K(d["feet"][0], t, rx=25 * sg)
        K(d["feet"][1], t, rx=-25 * sg)
        K(d["tail"], t, rz=14 * sg)
        if i and z == 0.0:
            EVENTS[ev].append(round(t, 3))
    return rz


def waddle_path(d, t0, t1, pts, **kw):
    segs = [(Vector(pts[i]), Vector(pts[i + 1])) for i in range(len(pts) - 1)]
    total = sum((b - a).length for a, b in segs)
    t = t0
    for a, b in segs:
        dt = (t1 - t0) * (b - a).length / total
        waddle(d, t, t + dt, tuple(a), tuple(b), **kw)
        t += dt


def quack(d, t, big=True):
    K(d["neck"], t - 0.1, rx=0)
    K(d["neck"], t, rx=-22 if big else -10)
    K(d["neck"], t + 0.22, rx=0)
    if big:
        flap(d, t - 0.1, t + 0.3)
    EVENTS["quack" if d["s"] > 0.7 else "peep"].append(round(t, 3))


def flap(d, t0, t1, amp=55, rate=0.1):
    k = 0
    for tt in frange(t0, t1, rate):
        for w, sx in zip(d["wings"], (1, -1)):
            K(w, tt, ry=(amp if k % 2 else 0) * sx)
        k += 1
    for w in d["wings"]:
        K(w, t1, ry=0)


def tremble(d, t0, t1, amp=4.0, rate=0.07):
    k = 0
    for tt in frange(t0, t1, rate):
        K(d["body"], tt, ry=amp * (1 if k % 2 else -1))
        k += 1
    K(d["body"], t1, ry=0)


def hop(d, t, p, h=0.14, rz=None, dur=0.34):
    z0 = p[2] if len(p) > 2 else 0.0
    K(d["root"], t, loc=(p[0], p[1], z0), rz=rz)
    K(d["root"], t + dur / 2, loc=(p[0], p[1], z0 + h), rz=rz)
    K(d["root"], t + dur, loc=(p[0], p[1], z0), rz=rz)
    EVENTS["hop"].append(round(t + dur, 3))


def feet_visible(d, t, on=True):
    for fp in d["feet"]:
        K(fp, t, s=1.0 if on else 0.001)


SWIM_Z = WATER_Z - 0.2            # جذر البطة حين تطفو (الماء عند منتصف الجسم)
LOST = duck("lost", (DK0.x, DK0.y, 0), 0)
MOM = duck("mom", (4.05, 0.62, 0), 160, mom=True)
SIBS = [duck(f"sib{i}", (-0.55 + 0.75 * i, 3.95 + 0.25 * i, SWIM_Z * 0.5), 110, s=0.5) for i in range(2)]
for _sb in SIBS:
    K(_sb["root"], 0, loc=(_sb["root"].location.x, _sb["root"].location.y, WATER_Z - 0.1))
    feet_visible(_sb, 0, False)

# ============================================================ الضفدع
def frog(name, pos, rz):
    root = empty(name, pos, rot=(0, 0, rz))
    bd = empty(f"{name}_body", (0, 0, 0), root)
    part("sphere", f"{name}_torso", (0, 0.02, 0.11), (0.15, 0.18, 0.11), FROG, bd)
    part("sphere", f"{name}_belly", (0, -0.06, 0.09), (0.11, 0.1, 0.08), FROG_B, bd)
    for k, (sx, sy) in enumerate(((0.07, 0.08), (-0.06, 0.1), (0.02, 0.15))):
        part("sphere", f"{name}_spot{k}", (sx, sy, 0.2), (0.03, 0.03, 0.012), FROG_SPOT, bd)
    hd = empty(f"{name}_head", (0, -0.1, 0.16), bd)
    part("sphere", f"{name}_headm", (0, -0.02, 0.02), (0.14, 0.11, 0.08), FROG, hd)
    for sx in (1, -1):
        part("sphere", f"{name}_eyeb{sx}", (0.075 * sx, -0.02, 0.09), (0.05, 0.05, 0.05), FROG, hd)
        part("sphere", f"{name}_eyew{sx}", (0.078 * sx, -0.045, 0.1), (0.038, 0.03, 0.04), EYE_W, hd)
        part("sphere", f"{name}_pupil{sx}", (0.08 * sx, -0.072, 0.1), (0.02, 0.01, 0.024), DUCK_EYE, hd)
        part("sphere", f"{name}_fshine{sx}", (0.087 * sx, -0.08, 0.112), 0.006, SHINE, hd)
    part("sphere", f"{name}_mouth", (0, -0.105, 0.0), (0.09, 0.012, 0.01), FROG_SPOT, hd)
    sac = part("sphere", f"{name}_sac", (0, -0.08, -0.04), (0.06, 0.05, 0.045), FROG_SAC, hd)
    arms = []
    for sx in (1, -1):
        ap = empty(f"{name}_arm{sx}", (0.1 * sx, -0.1, 0.1), bd)
        rod(f"{name}_arml{sx}", (0, 0, 0), (0.02 * sx, -0.03, -0.1), 0.022, FROG, ap)
        part("sphere", f"{name}_hand{sx}", (0.025 * sx, -0.05, -0.105), (0.035, 0.035, 0.012), FROG, ap)
        arms.append(ap)
        part("sphere", f"{name}_thigh{sx}", (0.12 * sx, 0.1, 0.07), (0.06, 0.11, 0.06), FROG, bd)
        part("sphere", f"{name}_foot{sx}", (0.15 * sx, 0.0, 0.01), (0.05, 0.08, 0.012), FROG, bd)
    return {"root": root, "body": bd, "head": hd, "sac": sac, "arms": arms}


FROGGY = frog("frog", (ROCK_P.x, ROCK_P.y, ROCK_TOP), 8)


def croak(t):
    for k in range(2):
        tt = t + k * 0.42
        K(FROGGY["sac"], tt - 0.1, s=(0.06, 0.05, 0.045))
        K(FROGGY["sac"], tt + 0.08, s=(0.12, 0.1, 0.09))
        K(FROGGY["sac"], tt + 0.3, s=(0.06, 0.05, 0.045))
        EVENTS["croak"].append(round(tt, 3))


# ============================================================ الفراشة
BF = empty("butterfly", (-6.6, -2.2, 1.5))
part("sphere", "bf_body", (0, 0, 0), (0.012, 0.045, 0.012), BFLY_D, BF)
BF_W = []
for sx in (1, -1):
    wp = empty(f"bf_wing{sx}", (0.008 * sx, 0, 0), BF)
    part("sphere", f"bf_wa{sx}", (0.055 * sx, -0.015, 0), (0.055, 0.04, 0.004), BFLY, wp)
    part("sphere", f"bf_wb{sx}", (0.04 * sx, 0.035, 0), (0.038, 0.03, 0.004), BFLY, wp)
    part("sphere", f"bf_dot{sx}", (0.07 * sx, -0.02, 0.005), (0.012, 0.012, 0.002), BFLY_D, wp)
    BF_W.append(wp)
for k, tt in enumerate(frange(0, 12, 0.07)):
    for w, sx in zip(BF_W, (1, -1)):
        K(w, tt, ry=(65 if k % 2 else -10) * sx)

# ============================================================ أدوات المؤثرات: نجوم، قلوب، حلقات الماء
stars = [part("ico", f"star{i}", (0, 0, -5), 0.0001, SPARK) for i in range(10)]
hearts = []
for i in range(5):
    hh = empty(f"heart{i}", (0, 0, -5))
    hh.scale = (0.001,) * 3
    for s in (-1, 1):
        part("sphere", f"heart{i}_lobe{s}", (s * 0.045, 0, 0.03), 0.055, HEART, hh)
    part("taper", f"heart{i}_tip", (0, 0, -0.03), (0.075, 0.03, 0.08), HEART, hh, rot=(180, 0, 0))
    hearts.append(hh)


def pop(t, center, radius=0.35, size=0.05, ev="sparkle"):
    EVENTS[ev].append(round(t, 3))
    for i, sp in enumerate(stars):
        a = i * 2 * math.pi / len(stars)
        K(sp, t - 0.08, loc=center, s=0.0001)
        K(sp, t, loc=center, s=size)
        K(sp, t + 0.45, loc=(center[0] + radius * cos(a), center[1] - 0.1, center[2] + radius * sin(a)), s=size * 0.8)
        K(sp, t + 0.75, s=0.0001)


def float_hearts(t, center, face_cam_dir=(0, -1)):
    EVENTS["hearts"].append(round(t, 3))
    for i, h in enumerate(hearts):
        x = center[0] + (i - 2) * 0.12
        K(h, t + i * 0.08 - 0.06, loc=(x, center[1], center[2]), s=0.001)
        K(h, t + i * 0.08 + 0.15, loc=(x, center[1], center[2] + 0.1), s=0.8)
        K(h, t + i * 0.08 + 1.4, loc=(x + 0.05 * (i % 2), center[1], center[2] + 0.6), s=0.6)
        K(h, t + i * 0.08 + 1.6, s=0.001)


ripples = []
for i in range(9):
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.025, major_segments=48, minor_segments=6,
                                     location=(0, 0, -5))
    rp = bpy.context.object
    rp.name = f"ripple{i}"
    rp.data.materials.append(RIPPLE)
    rp.scale = (0.001,) * 3
    ripples.append(rp)
_rip_i = [0]


def ripple(t, p, r=0.6, dur=1.3):
    rp = ripples[_rip_i[0] % len(ripples)]
    _rip_i[0] += 1
    K(rp, t - 0.02, loc=(p[0], p[1], WATER_Z + 0.004), s=0.001)
    K(rp, t, s=(0.08, 0.08, 0.3))
    K(rp, t + dur, s=(r, r, 0.05))
    K(rp, t + dur + 0.02, s=0.001)


# ============================================================ القصة (52 ثانية)
S, M = SANAD, MIRAI


def look(k, t, yaw=0.0, pitch=0.0, tilt=0.0):
    pose(k, t, head=(pitch, tilt, yaw))


def nod(k, t, n=2):
    for i in range(n):
        look(k, t + i * 0.3, pitch=12)
        look(k, t + i * 0.3 + 0.15, pitch=-4)
    look(k, t + n * 0.3, pitch=0)


def wave_hand(k, t0, t1, side=1, rate=0.22):
    """تلويح فوق الرأس: ry سالبة للذراع +x وموجبة للذراع -x."""
    i = 0
    for tt in frange(t0, t1, rate):
        v = -1 if side > 0 else 1
        ang = 150 if i % 2 == 0 else 125
        if side > 0:
            pose(k, tt, b=(-10, v * ang))
        else:
            pose(k, tt, a=(-10, v * ang))
        i += 1
    if side > 0:
        pose(k, t1 + 0.2, b=(0, 0))
    else:
        pose(k, t1 + 0.2, a=(0, 0))


# --- المشهد 1أ (0–3): الفرخ يرتجف بين القصب ويلتفت حزيناً
K(LOST["root"], 0, loc=tuple(DK0), rz=-10)
K(LOST["neck"], 0, rx=14)
tremble(LOST, 0.0, 3.0)
K(LOST["neck"], 0.5, rx=-8, rz=30)
quack(LOST, 0.7, big=False)
K(LOST["neck"], 1.4, rx=-6, rz=-32)
K(LOST["neck"], 2.1, rx=16, rz=0)
quack(LOST, 2.35, big=False)
K(LOST["neck"], 3.0, rx=14, rz=0)
tremble(LOST, 3.0, 11.0, amp=3.0, rate=0.09)

# --- المشهد 1ب (3–8): سند يطارد الفراشة بالشبكة، وميراي تلعب قرب البركة
S_START, S1 = (-7.6, -2.9), (-4.7, -1.05)
place(S, 0, (*S_START, 0), heading(S_START, S1))
rest(S, 0)
walk(S, 3.0, 7.6, [S_START, (-6.2, -1.7), S1], step=0.3, lift=0.06, swing=34, arm=30, arms=False, ev="run")
for i, tt in enumerate(frange(3.0, 7.6, 0.3)):                     # الشبكة مرفوعة تتأرجح نحو الفراشة
    pose(S, tt, b=(-85 + (16 if i % 2 else -10), -12), a=(-20 if i % 2 else 20, 0))
pose(S, 7.8, b=(-60, -8), a=(0, 0))
mouth(S, 3.2, 0.5)
mouth(S, 4.2, 0)
mouth(S, 5.6, 0.6)
mouth(S, 6.4, 0)
# الفراشة أمام سند، ثم تطير بعيداً
for tt, p in ((0, (-6.8, -2.3, 1.55)), (3.0, (-6.8, -2.3, 1.55)), (4.0, (-6.0, -1.7, 1.8)), (5.0, (-5.6, -1.3, 1.5)),
              (6.0, (-5.0, -0.95, 1.9)), (7.0, (-4.5, -0.7, 1.6)), (8.0, (-4.1, -0.5, 1.9)), (9.5, (-3.0, 1.0, 3.2)),
              (12.0, (-1.0, 4.0, 5.0))):
    K(BF, tt, loc=p, rz=-50 + 20 * math.sin(tt * 3))
M0 = (-1.55, 0.2)
place(M, 0, (*M0, 0), heading(M0, (-0.4, 2.4)))
rest(M, 0)
for i, tt in enumerate(frange(3.0, 8.0, 0.5)):                     # تشير إلى زهرة اللوتس وتتمايل فرحاً
    pose(M, tt, spine=(0, 0, 6 if i % 2 else -6), b=(-100, -10) if i < 6 else (0, 0), head=(-6, 0, 8 if i % 2 else -8))
mouth(M, 4.0, 0.6)
mouth(M, 4.8, 0.2)
mouth(M, 5.5, 0.6)
mouth(M, 6.3, 0)
EVENTS["giggle"].append(4.0)

# --- 8–11: «بط بط!» صوت حزين: يتوقفان ويلتفتان نحو القصب
quack(LOST, 8.05, big=False)
quack(LOST, 8.9, big=False)
look(S, 8.1, 0)
look(S, 8.5, yaw=-25)
wide_eyes(S, 8.5, 9.6)
brows(S, 8.5, up=1.0)
brows(S, 9.8, up=0.0)
place(S, 8.6, (*S1, 0), heading(S1, DK0))
place(M, 8.3, (*M0, 0), heading(M0, (-0.4, 2.4)))
place(M, 8.9, (*M0, 0), heading(M0, DK0))
pose(M, 8.3, b=(0, 0), spine=(0, 0, 0), head=(0, 0, 0))
wide_eyes(M, 8.6, 9.6)
brows(M, 8.9, ang=10, up=0.4)
look(S, 9.4, yaw=0)
look(M, 9.6, yaw=0, tilt=8)
brows(M, 11.0, ang=0)

# --- 11–15.5: يقتربان فيجدان الفرخ يرتجف
SA, MA = (-3.75, -0.05), (-1.8, 0.22)
place(S, 10.95, (*S1, 0), heading(S1, DK0))
face(M, 11.15, M0, DK0)
walk(S, 11.0, 13.2, [S1, SA], step=0.38, lift=0.015, swing=24, arm=18, arms=False)
pose(S, 11.0, b=(-45, -8))
pose(S, 13.0, b=(-15, -8))
walk(M, 11.2, 13.3, [M0, MA], step=0.38, lift=0.015, swing=24, arm=20)
face(S, 13.4, SA, DK0)
face(M, 13.5, MA, DK0)
pose(S, 13.6, spine=(0, 0, 0), head=(0, 0, 0), b=(-15, -8), a=(0, 0))
pose(M, 13.6, spine=(0, 0, 0), head=(0, 0, 0), a=(0, 0), b=(0, 0))
pose(S, 14.2, spine=(20, 0, 0), head=(14, 0, 0), b=(-10, -8))
pose(M, 14.3, spine=(24, 0, 0), head=(12, 0, 0), b=(-55, 6), a=(-10, 0))
brows(S, 14.0, ang=12)
brows(M, 14.0, ang=14)
K(LOST["neck"], 13.9, rx=14, rz=0)
K(LOST["root"], 13.9, loc=tuple(DK0), rz=-10)
K(LOST["root"], 14.4, loc=tuple(DK0), rz=heading(DK0, (MA[0] - 0.4, MA[1])))
tremble(LOST, 11.0, 14.6, amp=3.5, rate=0.08)
K(LOST["neck"], 14.9, rx=-14, rz=0)                     # يرفع رأسه وينظر إليهما
pop(15.0, (DK0.x, DK0.y - 0.05, 0.42), radius=0.25, size=0.02)
brows(S, 15.2, ang=0)
brows(M, 15.2, ang=0)
mouth(M, 15.1, 0.35)
mouth(M, 15.9, 0)

# --- 15.5–18: ميراي تشير حول البركة «سنبحث عن أمك»، سند يومئ، الفرخ يقفز فرحاً
pose(S, 15.6, spine=(0, 0, 0), head=(0, 0, 0))
pose(M, 15.6, spine=(0, 0, 0), head=(0, 0, 0), a=(0, 0), b=(0, 0))
pose(M, 16.0, b=(-95, -40), head=(0, 0, -30))
pose(M, 17.4, b=(-95, -40), head=(0, 0, -30))
pose(M, 17.8, b=(0, 0), head=(0, 0, 0))
nod(S, 16.3)
mouth(S, 16.2, 0.4)
mouth(S, 16.9, 0)
hop(LOST, 16.9, tuple(DK0), rz=heading(DK0, (MA[0] - 0.4, MA[1])))
flap(LOST, 16.9, 17.3, amp=60, rate=0.08)
quack(LOST, 17.0, big=False)

# --- 18–23: يمشون معاً على حافة البركة (ضوء الغروب الذهبي)
S2, M2, D2 = (-0.3, -0.38), (1.4, -0.48), (0.55, -0.2)
face(S, 17.95, SA, DK0)
face(M, 18.15, MA, DK0)
walk(S, 18.0, 22.8, [SA, (-1.9, -1.05), S2], step=0.4, lift=0.015, swing=24, arm=18, arms=False)
for i, tt in enumerate(frange(18.0, 22.8, 0.4)):
    pose(S, tt, b=(-20 + (10 if i % 2 else -10), -8), a=(18 if i % 2 else -18, 0))
walk(M, 18.2, 22.9, [MA, (-0.6, -0.78), M2], step=0.4, lift=0.015, swing=24, arm=20)
waddle_path(LOST, 18.0, 22.8, [tuple(DK0), (-1.25, 0.15, 0), (D2[0], D2[1], 0)], step=0.18)   # بين الطفلين دائماً
face(S, 23.0, S2, ROCK_P)
face(M, 23.0, M2, ROCK_P)
rest(S, 23.0)
rest(M, 23.0)
pose(S, 23.0, b=(-15, -8))
K(LOST["root"], 23.2, loc=(D2[0], D2[1], 0), rz=heading(D2, ROCK_P))
K(LOST["body"], 23.2, ry=0)

# --- 23–28.6: الضفدع على الصخرة: ميراي تسأله، فينقّ ويشير نحو الجسر ثم يقفز في الماء
pose(M, 23.5, a=(-40, 35), b=(-40, -35), head=(0, 12, 0))    # كفّان مفتوحتان: سؤال
brows(M, 23.5, up=0.8)
mouth(M, 23.6, 0.45)
mouth(M, 24.3, 0)
pose(M, 24.8, a=(0, 0), b=(0, 0), head=(0, 0, 0))
brows(M, 24.8, up=0)
K(FROGGY["head"], 23.0, rx=0, rz=0)
K(FROGGY["head"], 24.2, rx=-8, rz=-14)
croak(24.5)
K(FROGGY["arms"][0], 25.2, rx=0, ry=0, rz=0)
K(FROGGY["arms"][0], 25.5, rx=-75, ry=0, rz=55)       # يشير بيده نحو الجسر
K(FROGGY["head"], 25.5, rx=-4, rz=55)
K(FROGGY["arms"][0], 26.6, rx=-75, ry=0, rz=55)
K(FROGGY["arms"][0], 26.9, rx=0, ry=0, rz=0)
K(FROGGY["head"], 26.9, rx=0, rz=0)
for k in (S, M):
    look(k, 25.6, 0)
    look(k, 26.0, yaw=45, pitch=-4)
    look(k, 27.2, yaw=45)
    look(k, 27.6, 0)
pose(S, 26.0, b=(-100, -30))
pose(S, 27.2, b=(-100, -30))
pose(S, 27.6, b=(-15, -8))
K(LOST["neck"], 25.6, rz=0)
K(LOST["neck"], 26.0, rz=50)
K(LOST["neck"], 27.3, rz=50)
K(LOST["neck"], 27.6, rz=0)
# القفزة: قوس من الصخرة إلى الماء، مع رذاذ وحلقات
FJ0 = (ROCK_P.x, ROCK_P.y, ROCK_TOP)
FJ1 = (1.15, 2.05, WATER_Z - 0.05)
FJ_RZ = heading(FJ0, FJ1)
K(FROGGY["root"], 27.45, loc=FJ0, rz=8)
K(FROGGY["root"], 27.75, loc=FJ0, rz=FJ_RZ)
for i in range(1, 7):
    u = i / 6
    z = FJ0[2] + (FJ1[2] - FJ0[2]) * u + 0.7 * math.sin(math.pi * u)
    K(FROGGY["root"], 27.75 + 0.45 * u, loc=(FJ0[0] + (FJ1[0] - FJ0[0]) * u, FJ0[1] + (FJ1[1] - FJ0[1]) * u, z), rz=FJ_RZ)
K(FROGGY["root"], 28.6, loc=(FJ1[0], FJ1[1], WATER_Z - 0.45), rz=FJ_RZ)
for _tt, _sc in ((28.62, 1.0), (28.66, 0.001)):                 # غاص الضفدع واختفى تحت الماء
    FROGGY["root"].scale = (_sc,) * 3
    FROGGY["root"].keyframe_insert("scale", frame=F(_tt))
K(FROGGY["body"], 27.75, rx=0)
K(FROGGY["body"], 27.95, rx=-40)
K(FROGGY["body"], 28.2, rx=30)
SPLASH_T, SPLASH_P = 28.2, (FJ1[0], FJ1[1])
EVENTS["splash"].append(SPLASH_T)
ripple(28.2, SPLASH_P, 0.9)
ripple(28.45, SPLASH_P, 0.6)

# --- 28.6–30: الفرخ يقفز فرحاً، وميراي تصفّق
hop(LOST, 28.7, (D2[0], D2[1], 0), rz=heading(D2, (BX, 0.4)), h=0.16)
flap(LOST, 28.7, 29.1)
hop(LOST, 29.15, (D2[0], D2[1], 0), rz=heading(D2, (BX, 0.4)), h=0.16)
flap(LOST, 29.15, 29.55)
quack(LOST, 28.8, big=False)
for i, tt in enumerate(frange(28.8, 29.9, 0.25)):
    c = i % 2 == 0
    pose(M, tt, a=(-75, -30 if c else 8), b=(-75, 30 if c else -8))
    if c:
        EVENTS["clap"].append(round(tt + 0.05, 3))
pose(M, 30.0, a=(0, 0), b=(0, 0))
mouth(S, 28.8, 0.6)
mouth(S, 29.8, 0)
mouth(M, 28.8, 0.7)
mouth(M, 29.9, 0)

# --- 30–35.8: مطاردة: الفرخ يركض نحو الجسر، والطفلان يهرولان خلفه
D3 = (3.2, 0.18)
face(S, 30.35, S2, ROCK_P)
face(M, 32.55, M2, ROCK_P)
waddle_path(LOST, 30.0, 35.0, [(D2[0], D2[1], 0), (1.6, 0.45, 0), D3 + (0,)], step=0.13, roll=12)
S3, M3 = (0.75, -0.5), (2.5, -1.15)
walk(S, 30.4, 35.2, [S2, (0.4, -0.85), S3], step=0.3, lift=0.05, swing=32, arm=26, arms=False, ev="run")
for i, tt in enumerate(frange(30.4, 35.2, 0.3)):
    pose(S, tt, b=(-25 + (14 if i % 2 else -14), -8), a=(26 if i % 2 else -26, 0))
walk(M, 32.6, 35.4, [M2, (2.0, -0.95), M3], step=0.3, lift=0.05, swing=32, arm=26, ev="run")
face(S, 35.5, S3, D3)
face(M, 35.5, M3, D3)
rest(S, 35.5)
rest(M, 35.5)
pose(S, 35.5, b=(-15, -8))

# الأم قرب الجسر تبحث بقلق (منذ البداية)، والأخوان في الماء
MP = (4.05, 0.62)
K(MOM["root"], 0, loc=(*MP, 0), rz=160)
for i, tt in enumerate(frange(30.0, 35.4, 0.9)):
    K(MOM["root"], tt, loc=(*MP, 0), rz=160 + (40 if i % 2 else -40))
    K(MOM["neck"], tt, rx=-6, rz=(-25 if i % 2 else 25))
quack(MOM, 31.0)
quack(MOM, 33.0)
for i, sb in enumerate(SIBS):
    x0, y0 = sb["root"].location.x, sb["root"].location.y
    for k, tt in enumerate(frange(0, DURATION, 1.1)):
        K(sb["root"], tt, loc=(x0 + 0.04 * math.sin(tt * 0.7 + i), y0 + 0.04 * math.cos(tt * 0.6 + i), WATER_Z - 0.1),
          rz=(110 if tt < 46 else 150) + 20 * math.sin(tt * 0.5 + i))

# --- 35.5–38.5: اللقاء: الأم ترى صغيرها، تفتح جناحيها وتحضنه
rz_meet = heading(MP, D3)
K(MOM["root"], 35.4, loc=(*MP, 0), rz=rz_meet + 30)
K(MOM["root"], 35.7, loc=(*MP, 0), rz=rz_meet)
K(MOM["neck"], 35.4, rx=-6, rz=0)
K(MOM["neck"], 35.7, rx=-20, rz=0)
for w, sx in zip(MOM["wings"], (1, -1)):
    K(w, 35.6, ry=0)
    K(w, 35.9, ry=75 * sx)
    K(w, 36.5, ry=75 * sx)
    K(w, 36.9, ry=40 * sx)       # جناحان مفتوحان نحو الفرخ كأنهما حضن (بلا لمس)
    K(w, 38.3, ry=40 * sx)
    K(w, 38.6, ry=0)
quack(MOM, 35.8, big=False)
HUG = (3.3, 0.24)              # مسافة واضحة بين الأم والفرخ (بلا تداخل)
waddle(LOST, 35.0, 36.2, D3 + (0,), HUG + (0,), step=0.12, roll=12)
K(LOST["root"], 36.5, loc=(*HUG, 0), rz=heading(HUG, MP))
K(LOST["neck"], 36.4, rx=-18, rz=0)
K(MOM["neck"], 36.6, rx=16, rz=0)
K(MOM["neck"], 38.2, rx=16, rz=0)
for i in range(3):
    K(MOM["neck"], 36.8 + i * 0.45, rz=12 if i % 2 else -12)
quack(LOST, 36.6, big=False)
float_hearts(36.8, (3.65, 0.42, 0.8))
for k in (S, M):
    mouth(k, 36.6, 0.5)
    mouth(k, 37.6, 0)
brows(M, 36.8, up=0.6)
brows(M, 38.0, up=0)

# --- 38.5–41: الأم تلتفت إلى الطفلين وتنحني شكراً، ميراي تضع يديها على قلبها، سند يلوّح
KIDS_MID = ((S3[0] + M3[0]) / 2, (S3[1] + M3[1]) / 2)
K(MOM["root"], 38.6, loc=(*MP, 0), rz=rz_meet)
K(MOM["root"], 39.0, loc=(*MP, 0), rz=heading(MP, KIDS_MID))
K(MOM["neck"], 38.6, rx=0, rz=0)
for i in range(2):
    K(MOM["neck"], 39.3 + i * 0.75, rx=38)
    K(MOM["body"], 39.3 + i * 0.75, rx=14)
    K(MOM["neck"], 39.7 + i * 0.75, rx=0)
    K(MOM["body"], 39.7 + i * 0.75, rx=0)
quack(MOM, 39.35, big=False)
K(LOST["root"], 38.6, loc=(*HUG, 0), rz=heading(HUG, MP))
K(LOST["root"], 39.0, loc=(*HUG, 0), rz=heading(HUG, KIDS_MID))
K(LOST["neck"], 39.0, rx=-10)
pose(M, 39.2, a=(-62, 34), b=(-62, -34), head=(0, 10, 0))
pose(M, 40.6, a=(-62, 34), b=(-62, -34), head=(0, 10, 0))
pose(M, 41.0, a=(0, 0), b=(0, 0), head=(0, 0, 0))
squint(M, 39.3, 40.4, f=0.35)
wave_hand(S, 39.3, 40.8, side=1)
mouth(S, 39.4, 0.5)
mouth(S, 40.6, 0)
pop(39.5, (3.9, 0.55, 0.95), radius=0.4, size=0.025)

# --- 41–46: الأم والفرخ ينزلان إلى الماء ويلحقان بالأخوين، والطفلان يقتربان من الحافة
E1 = (3.05, 1.55)
waddle(MOM, 41.0, 42.6, MP + (0,), E1 + (0,), step=0.22)
K(LOST["root"], 42.55, loc=(*HUG, 0), rz=heading(HUG, KIDS_MID))
waddle(LOST, 42.6, 43.6, HUG + (0,), (3.15, 1.25, 0), step=0.14, roll=12)   # ينتظر حتى تنزل أمه أولاً
feet_visible(MOM, 42.6)
feet_visible(MOM, 42.9, False)
feet_visible(LOST, 43.6)
feet_visible(LOST, 43.9, False)
SW = [(2.6, 2.2), (1.6, 2.6), (0.6, 2.75), (-0.2, 2.6)]
K(MOM["root"], 42.9, loc=(E1[0] - 0.15, E1[1] + 0.2, WATER_Z - 0.2), rz=heading(E1, SW[0]))
K(LOST["root"], 43.9, loc=(3.1, 1.55, WATER_Z - 0.1), rz=heading((3.15, 1.25), (2.8, 1.9)))
ripple(42.9, (E1[0] - 0.15, E1[1] + 0.2), 0.7)
ripple(43.9, (3.1, 1.55), 0.5)
EVENTS["water_in"].extend([42.9, 43.9])
# سباحة العائلة في صف واحد: الأم في المقدمة
# سباحة العائلة في صف واحد على مسار، مع مسافة ثابتة بين كل بطة والتي تليها (بلا تداخل)
SWP = [Vector((2.9, 1.8)), Vector((2.3, 2.2)), Vector((1.7, 2.45)), Vector((1.0, 2.75)), Vector((0.55, 2.9))]


def swim_at(sv):
    for a, b in zip(SWP, SWP[1:]):
        L = (b - a).length
        if sv <= L:
            return a + (b - a) * (max(0.0, sv) / L), (b - a)
        sv -= L
    return SWP[-1], SWP[-1] - SWP[-2]


FAM = [(MOM, 0.0, WATER_Z - 0.2), (LOST, 0.9, WATER_Z - 0.1)]
for d, gap, z in FAM:
    for tt in frange(44.5 if d is LOST else 44.0, 52.01, 0.5):
        sv = 0.9 + (tt - 44.0) * 0.2 - gap
        p, dv = swim_at(sv)
        K(d["root"], tt, loc=(p.x, p.y + 0.03 * math.sin(tt * 2 + gap), z), rz=heading((0, 0), (dv.x, dv.y)) + 5 * math.sin(tt * 3 + gap))
    K(d["body"], 44.0, ry=0)
for i, tt in enumerate(frange(44.5, 52.0, 1.5)):
    ripple(tt, tuple(swim_at(0.9 + (tt - 44.0) * 0.2)[0]), 0.5, 1.6)
quack(MOM, 45.2, big=False)
quack(LOST, 46.4, big=False)
quack(LOST, 49.3, big=False)
S4, M4 = S3, M3                      # يبقيان في مكانيهما بمسافة واضحة، ويلتفتان نحو البركة
face(S, 41.95, S3, D3)
face(M, 42.15, M3, D3)
face(S, 44.6, S4, (1.2, 2.6))
face(M, 44.8, M4, (1.6, 2.6))
rest(S, 45.4)
rest(M, 45.4)
pose(S, 45.4, b=(-15, -8))

# --- 46–52: الختام: الطفلان يلوّحان للعائلة، والكاميرا ترتفع في ضوء الغروب
wave_hand(S, 46.4, 51.2, side=-1, rate=0.26)
wave_hand(M, 46.6, 51.4, side=1, rate=0.24)
for k in (S, M):
    mouth(k, 46.5, 0.5)
    mouth(k, 47.6, 0)
    mouth(k, 49.0, 0.45)
    mouth(k, 50.2, 0)
EVENTS["giggle"].append(46.6)
for k, t0 in ((S, 0.9), (M, 1.6)):
    for tt in frange(t0, DURATION, 3.1):
        blink(k, tt)


# ============================================================ جسيمات متحرّكة: غبار ذهبي يطفو، ورذاذ قفزة الضفدع
def emitter_system(name, loc, size, count, f0, f1, life, vel=(0, 0, 0), normal=0.0, rand=0.0, gravity=1.0,
                   brownian=0.0, inst=None, psize=0.02, emit_from="VOLUME", seed=1):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    em = bpy.context.object
    em.name = name
    em.scale = size
    em.hide_render = True
    em.show_instancer_for_render = False
    mod = em.modifiers.new(name, "PARTICLE_SYSTEM")
    psys = em.particle_systems[-1]
    psys.seed = seed
    ps = psys.settings
    ps.name = name
    ps.type = "EMITTER"
    ps.count = count
    ps.frame_start = f0
    ps.frame_end = f1
    ps.lifetime = life
    ps.lifetime_random = 0.4
    ps.emit_from = emit_from
    ps.physics_type = "NEWTON"
    ps.normal_factor = normal
    ps.object_align_factor = vel
    ps.factor_random = rand
    ps.brownian_factor = brownian
    ps.effector_weights.gravity = gravity
    ps.render_type = "OBJECT"
    ps.instance_object = inst
    ps.particle_size = psize
    ps.size_random = 0.6
    ps.use_rotations = True
    ps.rotation_factor_random = 1.0
    em.show_instancer_for_viewport = False
    return em, ps


POLLEN_P = part("ico", "pollen_proto", (0, 0, -40), 1.0, POLLEN)
DROP_P = part("ball", "drop_proto", (0, 0, -40), 1.0, DROP)
POLLEN_EM, _ = emitter_system("pollen", (PC.x - 1.0, PC.y - 1.2, 1.4), (16, 9, 2.6), 900, -240, F(DURATION), 420,
                              vel=(0, 0, 0.02), gravity=0.0, brownian=0.18, inst=POLLEN_P, psize=0.012, seed=11)
SPLASH_EM, _ = emitter_system("splash", (SPLASH_P[0], SPLASH_P[1], WATER_Z + 0.02), (0.3, 0.3, 0.02), 140,
                              F(SPLASH_T), F(SPLASH_T) + 2, 16, normal=0.0, vel=(0, 0, 2.3), rand=1.1, gravity=1.0,
                              inst=DROP_P, psize=0.028, seed=13)

# ============================================================ الكاميرا: لقطات سينمائية + كاميرا مطاردة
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
cam_d.clip_start = 0.03
cam_d.clip_end = 400

SHOTS = [
    # (t0, t1, cam0, cam1, tgt0, tgt1, lens, fstop)
    (0.0, 3.0, (-2.55, -0.75, 0.36), (-2.68, -0.5, 0.32), (-2.78, 0.95, 0.22), (-2.78, 0.95, 0.2), 38, 2.2),  # الفرخ بين القصب
    "CHASE_S",                                                                                         # 3–8 مطاردة سند
    (8.0, 11.0, (-3.1, -4.9, 1.45), (-3.05, -4.6, 1.4), (-3.1, 0.0, 0.9), (-3.05, 0.1, 0.88), 16, 5.6),  # يلتفتان
    (11.0, 15.5, (-2.78, 3.0, 1.2), (-2.78, 2.9, 1.2), (-2.75, 0.1, 0.55), (-2.75, 0.15, 0.6), 22, 3.2),  # يجدانه
    (15.5, 18.0, (-2.75, 2.7, 1.05), (-2.75, 2.55, 1.05), (-2.75, 0.05, 0.7), (-2.75, 0.05, 0.72), 19, 4.0),  # سنبحث عن أمك
    (18.0, 23.0, (-2.8, -5.3, 1.55), (-0.1, -5.05, 1.85), (-2.3, -0.3, 0.75), (0.25, -0.1, 0.75), 24, 5.6),  # المشي الذهبي
    (23.0, 24.3, (1.25, 2.4, 2.3), (1.22, 2.3, 2.28), (0.55, -0.35, 0.35), (0.55, -0.35, 0.35), 20, 4.0),  # خلف الضفدع
    (24.3, 26.7, (0.95, 0.0, 0.45), (0.92, 0.1, 0.43), (0.5, 0.85, 0.42), (0.5, 0.85, 0.4), 42, 2.4),     # الضفدع ينقّ ويشير
    (26.7, 28.7, (3.1, 0.25, 1.15), (3.0, 0.35, 1.1), (0.95, 1.3, 0.3), (1.1, 1.8, 0.1), 24, 5.6),    # القفزة والرذاذ
    (28.7, 30.0, (0.55, 2.45, 1.4), (0.55, 2.35, 1.35), (0.55, -0.25, 0.35), (0.55, -0.25, 0.35), 20, 4.0),      # الفرخ يقفز فرحاً
    "CHASE_D",                                                                                         # 30–35.5 مطاردة الفرخ نحو أمه                                                                                         # 30–35.5 مطاردة الفرخ
    (35.5, 38.5, (4.65, -1.5, 0.55), (4.6, -1.38, 0.55), (3.68, 0.43, 0.32), (3.68, 0.43, 0.32), 30, 2.8),   # اللقاء والعناق
    (38.5, 41.0, (3.1, 2.3, 1.3), (3.05, 2.2, 1.28), (2.1, -0.5, 0.6), (2.1, -0.5, 0.6), 20, 5.6),     # الأم تشكر
    (41.0, 46.0, (3.6, 3.5, 2.3), (3.3, 3.7, 2.3), (3.05, 2.2, 0.0), (2.4, 2.75, 0.0), 28, 8.0),          # إلى الماء
    (46.0, DURATION, (-0.2, 6.2, 1.0), (-0.3, 8.6, 3.6), (0.9, 0.3, 0.9), (0.9, 1.6, 0.5), 22, 8.0),        # الختام
]
CHASE = {
    # (t0, t1, subject, back, height, side, aim_height, lens, fstop, lag)
    "CHASE_S": (3.0, 8.0, S["root"].name, -2.7, 1.15, 1.5, 1.05, 24, 5.6, 0.12),
    "CHASE_D": (30.0, 35.5, LOST["root"].name, 1.5, 0.6, 0.3, 0.2, 32, 4.0, 0.14),
}


def path_at(name, f):
    """موضع الجذر عند الإطار f بالاستيفاء بين مفاتيحه المسجّلة."""
    keys = PATHS[name]
    fs = sorted(keys)
    if f <= fs[0]:
        return Vector(keys[fs[0]])
    if f >= fs[-1]:
        return Vector(keys[fs[-1]])
    for a, b in zip(fs, fs[1:]):
        if a <= f <= b:
            u = (f - a) / (b - a) if b > a else 0
            u = u * u * (3 - 2 * u)
            return Vector(keys[a]).lerp(Vector(keys[b]), u)


def key_cam(f, c, g, lens, fstop, interp):
    cam.location = c
    cam.keyframe_insert("location", frame=f)
    tgt.location = g
    tgt.keyframe_insert("location", frame=f)
    cam_d.lens = lens
    cam_d.keyframe_insert("lens", frame=f)
    cam_d.dof.aperture_fstop = fstop
    cam_d.dof.keyframe_insert("aperture_fstop", frame=f)


CAM_INTERP: dict = {}
for sh in SHOTS:
    if isinstance(sh, str):
        t0, t1, subj, back, hgt, side, aim, lens, fstop, lag = CHASE[sh]
        cpos = None
        gpos = None
        for f in range(F(t0), F(t1)):
            p = path_at(subj, f)
            ahead = path_at(subj, f + 10) - path_at(subj, f - 10)
            ahead.z = 0
            d = ahead.normalized() if ahead.length > 1e-3 else Vector((1, 0, 0))
            sidev = Vector((-d.y, d.x, 0))
            want_c = Vector((p.x, p.y, 0)) - d * back + sidev * side + Vector((0, 0, hgt))
            want_g = Vector((p.x, p.y, aim)) + d * (1.2 if back > 0 else -0.5)   # أمامه إن كانت الكاميرا خلفه، وخلفه إن كانت تسبقه
            cpos = want_c if cpos is None else cpos.lerp(want_c, lag)      # تأخّر ناعم خلف الهدف
            gpos = want_g if gpos is None else gpos.lerp(want_g, lag * 1.6)
            key_cam(f, cpos, gpos, lens, fstop, "LINEAR")
            CAM_INTERP[f] = "LINEAR"
        continue
    t0, t1, c0, c1, g0, g1, lens, fstop = sh
    for f, c, g in ((F(t0), c0, g0), (F(t1) - 1, c1, g1)):
        key_cam(f, c, g, lens, fstop, "BEZIER")
        CAM_INTERP[f] = "BEZIER"


def _fcurves(idblock):
    ad = idblock.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, "fcurves") and len(getattr(act, "fcurves", [])):
        return list(act.fcurves)
    out = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for bag in getattr(strip, "channelbags", []):
                out.extend(bag.fcurves)
    return out


for o in (cam, tgt, cam_d):
    for fc in _fcurves(o):
        for kp in fc.keyframe_points:
            f = int(round(kp.co.x))
            if CAM_INTERP.get(f) == "LINEAR":
                kp.interpolation = "LINEAR"
            else:
                kp.interpolation = "BEZIER"
                kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
        # قطع حادّ بين اللقطات: آخر مفتاح في كل لقطة ثابت حتى الإطار التالي
        kps = fc.keyframe_points
        for i in range(len(kps) - 1):
            if int(round(kps[i + 1].co.x)) - int(round(kps[i].co.x)) == 1 and CAM_INTERP.get(int(round(kps[i].co.x))) != "LINEAR":
                kps[i].interpolation = "CONSTANT"

# ============================================================ الإضاءة: ساعة الغروب الذهبية
SUN_AZ, SUN_EL = radians(-118), radians(7.5)    # الشمس منخفضة في الغرب الجنوبي
sun_vec = Vector((math.sin(SUN_AZ) * math.cos(SUN_EL), math.cos(SUN_AZ) * math.cos(SUN_EL), math.sin(SUN_EL)))
sun_d = bpy.data.lights.new("sun", "SUN")
sun_d.energy = 6.5
sun_d.color = (1.0, 0.62, 0.34)
sun_d.angle = radians(2.5)
sun = link(bpy.data.objects.new("sun", sun_d))
sun.rotation_euler = (-sun_vec).to_track_quat("-Z", "Y").to_euler()
key_d = bpy.data.lights.new("face_key", "AREA")        # ضوء ناعم دافئ يضيء الوجوه من جهة الكاميرا
key_d.energy = 0.0
key_d.size = 3.0
key_d.color = (1.0, 0.84, 0.66)
key = link(bpy.data.objects.new("face_key", key_d))
key.visible_glossy = False                             # لا ينعكس مربّعاً على سطح الماء
key.parent = cam
key.location = (0.6, 0.5, 0.2)
world = bpy.data.worlds.new("sky")
scene.world = world
world.use_nodes = True
wn = world.node_tree
bg = wn.nodes["Background"]
sky = wn.nodes.new("ShaderNodeTexSky")
sky.sky_type = "MULTIPLE_SCATTERING"
sky.sun_elevation = SUN_EL
sky.sun_rotation = math.atan2(sun_vec.x, sun_vec.y)
sky.sun_disc = False                               # الضوء المباشر من مصباح الشمس وحده؛ قرص الشمس الظاهر كرة متوهجة بعيدة
sky.sun_size = radians(2.2)
sky.altitude = 80.0
sky.air_density = 1.4
sky.aerosol_density = 2.2
wn.links.new(sky.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 0.2
SUN_DISC = mat("sun_disc", "#FFE3B0", 0.5, emit=60.0)
part("sphere", "sun_disc", tuple(sun_vec * 320 + Vector((PC.x, PC.y, 0))), 7.0, SUN_DISC)


def face_key_energy(t, e):
    key_d.energy = e
    key_d.keyframe_insert("energy", frame=F(t))


for sh in SHOTS:                                        # شدّة إضاءة الوجه حسب اللقطة (أقوى في اللقطات المقرّبة)
    t0 = CHASE[sh][0] if isinstance(sh, str) else sh[0]
    lens = CHASE[sh][7] if isinstance(sh, str) else sh[6]
    face_key_energy(t0, 35 if lens >= 30 else 60)

# ============================================================ المعالجة اللاحقة (داخل Blender): توهّج، تشتّت عدسة، تدرّج ألوان


def post_processing():
    ng = bpy.data.node_groups.new("post", "CompositorNodeTree")
    scene.compositing_node_group = ng
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    N = ng.nodes
    rl = N.new("CompositorNodeRLayers")
    gl = N.new("CompositorNodeGlare")
    for val in ("Bloom", "BLOOM"):
        try:
            gl.inputs["Type"].default_value = val
            break
        except Exception:
            pass
    gl.inputs["Threshold"].default_value = 1.2
    gl.inputs["Strength"].default_value = 0.18
    gl.inputs["Size"].default_value = 0.6
    ld = N.new("CompositorNodeLensdist")
    ld.inputs["Distortion"].default_value = -0.015
    ld.inputs["Dispersion"].default_value = 0.012
    cb = N.new("CompositorNodeColorBalance")
    try:
        cb.inputs["Type"].default_value = "Lift/Gamma/Gain"
    except Exception:
        pass
    lifts = [i for i in cb.inputs if i.name == "Lift" and i.type in ("RGBA", "VECTOR")]
    gains = [i for i in cb.inputs if i.name == "Gain" and i.type in ("RGBA", "VECTOR")]
    if lifts:
        lifts[0].default_value = (1.0, 0.98, 1.03, 1.0) if len(lifts[0].default_value) == 4 else (1.0, 0.98, 1.03)
    if gains:
        gains[0].default_value = (1.12, 1.0, 0.84, 1.0) if len(gains[0].default_value) == 4 else (1.12, 1.0, 0.84)
    out = N.new("NodeGroupOutput")
    L = ng.links
    L.new(rl.outputs["Image"], gl.inputs["Image"])
    L.new(gl.outputs["Image"], ld.inputs["Image"])
    L.new(ld.outputs["Image"], cb.inputs["Image"])
    L.new(cb.outputs["Image"], out.inputs[0])
    scene.render.use_compositing = True


# ============================================================ الفحص الآلي
def check(step=3, out=None):
    """تداخل الطفلين، ودخول أحدهما الماء، وقطع الرأس أعلى الصورة، وتلامس الرأسين على الشاشة، وارتفاع القدمين عن الأرض."""
    from bpy_extras.object_utils import world_to_camera_view as w2c
    heads = {k["name"]: bpy.data.objects[k["name"] + "_head"] for k in KIDS}
    AR = scene.render.resolution_y / scene.render.resolution_x
    issues = []
    for f in range(1, F(DURATION), step):
        scene.frame_set(f)
        t = round((f - 1) / FPS, 2)
        R = {k["name"]: k["root"].matrix_world.translation.copy() for k in KIDS}
        Hp = {n: h.matrix_world.translation.copy() for n, h in heads.items()}
        hr = {n: max(h.matrix_world.to_scale()) for n, h in heads.items()}   # الرأس كرة نصف قطرها 1 محلياً
        a, b = "Sanad", "Mirai"
        d = (R[a] - R[b]).to_2d().length
        if d < 0.84:
            issues.append((t, "kids_body", round(d, 2)))
        ca, cb = w2c(scene, cam, Hp[a]), w2c(scene, cam, Hp[b])
        if ca.z > 0 and cb.z > 0 and 0 < ca.x < 1 and 0 < cb.x < 1 and 0 < ca.y < 1 and 0 < cb.y < 1:
            ta = w2c(scene, cam, Hp[a] + Vector((0, 0, hr[a])))
            tb = w2c(scene, cam, Hp[b] + Vector((0, 0, hr[b])))
            ra, rb = abs(ta.y - ca.y) * AR, abs(tb.y - cb.y) * AR
            sd = ((ca.x - cb.x) ** 2 + ((ca.y - cb.y) * AR) ** 2) ** 0.5
            if sd < (ra + rb) * 1.2:
                issues.append((t, "heads_overlap_on_screen", round(sd / (ra + rb), 2)))
        # تداخل أي شخصيتين على الشاشة (كرات تقريبية للرأس والجسم): يجب أن تبقى بينها فجوة ظاهرة
        blobs = []
        for k in KIDS:
            n = k["name"]
            blobs.append((n, Hp[n], hr[n] * 1.05))
            blobs.append((n, (R[n] + Hp[n]) * 0.5 - Vector((0, 0, hr[n] * 0.4)), hr[n] * 0.75))
        for dn in [LOST, MOM] + SIBS:
            sc = dn["s"]
            blobs.append((dn["name"], dn["body"].matrix_world @ Vector((0, 0.05, 0.27)), 0.3 * sc))
            blobs.append((dn["name"], dn["head"].matrix_world @ Vector((0, 0, 0.04)), 0.17 * sc))
        if FROGGY["root"].scale.x > 0.5:
            blobs.append(("frog", FROGGY["root"].matrix_world @ Vector((0, 0, 0.14)), 0.2))
        sp = []
        for n, c, r in blobs:
            v = w2c(scene, cam, c)
            if v.z <= 0 or not (-0.05 < v.x < 1.05 and -0.05 < v.y < 1.05):
                continue
            up = w2c(scene, cam, c + Vector((0, 0, r)))
            sp.append((n, v, abs(up.y - v.y) * AR))
        seen = set()
        for i in range(len(sp)):
            for j in range(i + 1, len(sp)):
                (na, va, raa), (nb, vb, rbb) = sp[i], sp[j]
                if na == nb or (na, nb) in seen:
                    continue
                if max(va.z, vb.z) / min(va.z, vb.z) > 1.25:      # واحدة بعيدة في الخلفية: ليست تلامساً
                    continue
                dd = ((va.x - vb.x) ** 2 + ((va.y - vb.y) * AR) ** 2) ** 0.5
                if dd < (raa + rbb) * 1.03:
                    seen.add((na, nb))
                    issues.append((t, f"screen_{na}_{nb}", round(dd / (raa + rbb), 2)))
        for n in R:
            if pond_d(R[n].x, R[n].y) < 1.12:
                issues.append((t, n + "_in_pond", round(pond_d(R[n].x, R[n].y), 2)))
            c = w2c(scene, cam, Hp[n])
            top = w2c(scene, cam, Hp[n] + Vector((0, 0, hr[n] * 1.6)))
            if 0.05 < c.x < 0.95 and c.z > 0 and top.y > 1.0 and 0 < c.y < 1.0:
                issues.append((t, n + "_head_cut", round(top.y, 2)))
            if R[n].z > 0.075:
                issues.append((t, n + "_feet_up", round(R[n].z, 2)))
        DUCKS = [LOST, MOM] + SIBS
        for dn in DUCKS:                                   # مسافة بين البط والطفلين
            p = dn["root"].matrix_world.translation
            for n in R:
                dd = (p - R[n]).to_2d().length
                if dd < 0.6:
                    issues.append((t, dn["name"] + "_near_" + n, round(dd, 2)))
        for i, d1 in enumerate(DUCKS):                     # مسافة بين البطات نفسها
            for d2 in DUCKS[i + 1:]:
                dd = (d1["root"].matrix_world.translation - d2["root"].matrix_world.translation).to_2d().length
                need = 0.42 * (d1["s"] + d2["s"]) + 0.12
                if dd < need:
                    issues.append((t, d1["name"] + "_near_" + d2["name"], round(dd, 2)))
        fp = FROGGY["root"].matrix_world.translation
        for dn in DUCKS:
            dd = (fp - dn["root"].matrix_world.translation).to_2d().length
            if dd < 0.45:
                issues.append((t, "frog_near_" + dn["name"], round(dd, 2)))
    from collections import defaultdict as _dd
    g = _dd(list)
    for t, k, v in issues:
        g[k].append((t, v))
    lines = []
    for k, L in sorted(g.items()):
        runs = []
        s = L[0][0]
        prev = s
        worst = L[0][1]
        for t, v in L[1:]:
            if t - prev > step / FPS * 1.6:
                runs.append((s, prev, worst))
                s = t
                worst = v
            else:
                worst = min(worst, v)
            prev = t
        runs.append((s, prev, worst))
        lines.append(k + ": " + ", ".join(f"{x:.1f}-{y:.1f}({w})" for x, y, w in runs))
    txt = "\n".join(lines) or "لا مشكلات"
    print(txt)
    if out:
        Path(out).write_text(txt, encoding="utf-8")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="build/ep13/frames")
    ap.add_argument("--res", default="540x960")
    ap.add_argument("--samples", type=int, default=16)
    ap.add_argument("--frames", nargs=2, type=int)
    ap.add_argument("--still")
    ap.add_argument("--events")
    ap.add_argument("--save")
    ap.add_argument("--check")
    ap.add_argument("--no-post", action="store_true")
    ap.add_argument("--cam", help="معاينة من كاميرا ثابتة: x,y,z,tx,ty,tz,lens")
    args = ap.parse_args(argv)
    if args.cam:
        v = [float(x) for x in args.cam.split(",")]
        for o in (cam, tgt, cam_d):
            o.animation_data_clear()
        cam.location = v[:3]
        tgt.location = v[3:6]
        cam_d.lens = v[6]
        cam_d.dof.use_dof = False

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
    cy.max_bounces = 6
    cy.diffuse_bounces = 3
    cy.glossy_bounces = 2
    cy.transmission_bounces = 4
    cy.transparent_max_bounces = 6
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    r.use_motion_blur = True
    r.motion_blur_shutter = 0.4
    scene.view_settings.view_transform = "Standard"      # ألوان الأطفال الزاهية كما هي (AgX يبهّتها)
    scene.view_settings.look = "None"
    scene.view_settings.exposure = -0.2
    if not args.no_post:
        post_processing()
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    # محاكاة الجسيمات المتحركة من أول الحلقة (نتيجتها واحدة في كل جهاز)
    scene.frame_set(1)
    try:
        with bpy.context.temp_override(scene=scene):
            bpy.ops.ptcache.bake_all(bake=True)
    except Exception as e:
        print("ptcache bake skipped:", e)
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


if __name__ == "__main__":
    main()
