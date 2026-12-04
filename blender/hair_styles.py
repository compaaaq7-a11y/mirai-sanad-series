"""نماذج شعر بديلة لسند وميراي (بدل الكرات المدوّرة) — للمعاينة والاختيار.

    python blender/hair_styles.py --style A|B|C --out build/hair/A.png
A: شعر منحوت ناعم (كتلة واحدة متموّجة)   B: خصلات ملفوفة مدبّبة   C: شعر خيوط ناعم حقيقي
"""
import argparse, math, random, sys
from math import cos, sin, radians
from pathlib import Path
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
src = (HERE / "chars_v2.py").read_text(encoding="utf-8")
src = src[: src.index("# ---------------- set:")]
G = {"__name__": "chars_v2"}
exec(compile(src, "chars_v2.py", "exec"), G)
sc = bpy.context.scene
HAIR_PARTS = ("_curl", "_fringe", "_bang", "_tail", "_hairCap")
HC = {"Sanad": (-0.68, 0.02, 1.64), "Mirai": (0.68, 0.02, 1.64)}
R = (0.53, 0.5, 0.5)


def scalp(who, el, az, out=1.0):
    """نقطة على فروة الرأس (el ارتفاع، az زاوية: 0 = الأمام)."""
    c = HC[who]
    x, y, z = cos(el) * sin(az), -cos(el) * cos(az), sin(el)
    p = Vector((c[0] + R[0] * x * out, c[1] + R[1] * y * out, c[2] + R[2] * z * out))
    n = Vector((x / R[0], y / R[1], z / R[2])).normalized()
    return p, n


def allowed(el, az, a=0.0, b=0.42):
    x, y, z = cos(el) * sin(az), -cos(el) * cos(az), sin(el)
    return z >= a - b * y + 0.05


def remove_hair(keep_cap=False):
    for o in list(bpy.data.objects):
        if any(p in o.name for p in HAIR_PARTS):
            if keep_cap and "_hairCap" in o.name:
                continue
            bpy.data.objects.remove(o, do_unlink=True)


def hair_mat(name, hexc, sheen=True):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = G["hexc"](hexc)
    b.inputs["Roughness"].default_value = 0.42
    try:
        b.inputs["Coat Weight"].default_value = 0.25; b.inputs["Coat Roughness"].default_value = 0.3
    except KeyError:
        pass
    return m


def link(o, who):
    for c in o.users_collection: c.objects.unlink(o)
    G["COLL"][who].objects.link(o); o["who"] = who; return o


# ------------------------------------------------------------ A: منحوت ناعم
def meta_hair(who, m, pts, res=0.035, thr=0.6):
    mb = bpy.data.metaballs.new(f"{who}Hair"); mb.resolution = mb.render_resolution = res; mb.threshold = thr
    o = bpy.data.objects.new(f"{who}Hair", mb); sc.collection.objects.link(o)
    for (p, r, s) in pts:
        e = mb.elements.new(); e.co = p; e.radius = r
        if s is not None:
            e.type = "ELLIPSOID"; e.size_x, e.size_y, e.size_z = s
    o.data.materials.append(m)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.convert(target="MESH"); o = bpy.context.view_layer.objects.active
    o.name = f"{who}_hairSculpt"; o.select_set(False)
    for p in o.data.polygons: p.use_smooth = True
    return link(o, who)


def style_A():
    remove_hair()
    for who, col in (("Sanad", "#5a3824"), ("Mirai", "#6b4429")):
        m = hair_mat(f"hairA{who}", col); pts = []
        for i in range(6):
            el = radians(-30 + i * 24)
            n = 11 + (i % 2)
            for j in range(n):
                az = 2 * math.pi * (j + 0.5 * (i % 2)) / n
                if not allowed(el, az): continue
                p, nn = scalp(who, el, az, 0.97)
                pts.append((p, 0.2 if who == "Sanad" else 0.18, None))
        c = HC[who]
        if who == "Sanad":   # خصلة أمامية مائلة
            for k in range(5):
                t = k / 4
                pts.append((Vector((c[0] - 0.22 + 0.36 * t, -0.36 - 0.03 * sin(t * 3.1), 1.97 - 0.1 * t * t)), 0.13 - 0.04 * t, None))
        else:                # غُرّة + ذيلان
            for k in range(7):
                ang = radians(-55 + k * 18)
                pts.append((Vector((c[0] + 0.43 * sin(ang), -0.4 * cos(ang) + 0.02, 1.96 - 0.05 * abs(sin(ang)))), 0.12, None))
            for s in (-1, 1):
                for k in range(9):
                    t = k / 8
                    pts.append((Vector((c[0] + s * (0.62 + 0.1 * t + 0.03 * sin(t * 7)), 0.1, 1.72 - 0.42 * t)), 0.17 - 0.08 * t, None))
        meta_hair(who, m, pts)
    beads()


# ------------------------------------------------------------ B: خصلات
def lock(name, who, pts, radii, m, bevel=0.07):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"
    cu.bevel_depth = bevel; cu.bevel_resolution = 4; cu.resolution_u = 10; cu.use_fill_caps = True
    sp = cu.splines.new("NURBS"); sp.points.add(len(pts) - 1)
    for p, q, r in zip(sp.points, pts, radii):
        p.co = (q[0], q[1], q[2], 1); p.radius = r
    sp.use_endpoint_u = True; sp.order_u = 3
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o); o.data.materials.append(m)
    return link(o, who)


def curl_path(p, n, d, length, curl, steps=6):
    """من نقطة الفروة p باتجاه d ثم تلتفّ الحافة."""
    side = n.cross(d).normalized()
    pts = [p - n * 0.04]; cur = Vector(p); dirv = Vector(d)
    for k in range(1, steps):
        ang = curl * (k / (steps - 1)) ** 1.6
        dirv = (d * cos(ang) + (-n) * sin(ang) * 0.9 + side * sin(ang) * 0.3).normalized()
        cur = cur + dirv * (length / (steps - 1)) + n * 0.012 * (steps - k)
        pts.append(cur.copy())
    return pts


def style_B():
    """خصلات عريضة تنساب على الرأس ثم تلتفّ أطرافها (مثل أفلام الرسوم ثلاثية الأبعاد)."""
    remove_hair(keep_cap=True)
    rnd = random.Random(4)
    for who, col in (("Sanad", "#5a3824"), ("Mirai", "#6b4429")):
        m = hair_mat(f"hairB{who}", col)
        cap = bpy.data.objects[f"{who}_hairCap"]; cap.data.materials[0] = m
        c = HC[who]; k = 0
        n_az = 16 if who == "Sanad" else 18
        for ring, (el0, el1, out) in enumerate(((88, 10, 1.07), (80, -8, 1.02))):
            for j in range(n_az):
                az = 2 * math.pi * (j + 0.5 * ring) / n_az + rnd.uniform(-0.08, 0.08)
                if who == "Sanad":
                    e1 = el1 + (18 if cos(az) > 0.3 else 0)              # أقصر من الأمام
                else:
                    e1 = el1 + (34 if cos(az) > 0.5 else 0)              # الغرة فوق العينين
                pts = []
                N = 7
                for q in range(N):
                    t = q / (N - 1)
                    el = radians(el0 + (e1 - el0) * t)
                    aa = az + 0.25 * t * (1 if sin(az) >= 0 else -1)
                    if not allowed(el, aa, b=0.42) and q > 0: break
                    pp, nn = scalp(who, el, aa, out + 0.02 * sin(t * 3.14))
                    pts.append(pp)
                if len(pts) < 3: continue
                # الطرف يلتفّ للخارج
                pp, nn = scalp(who, radians(e1), az, out)
                tip = pts[-1] + nn * 0.09 + Vector((0, 0, 0.05))
                pts.append(tip)
                radii = [0.6] + [1.0] * (len(pts) - 3) + [0.7, 0.15]
                lock(f"{who}_curlLock{k}", who, pts, radii, m, (0.11 if ring == 0 else 0.1) * (1 if who == "Sanad" else 0.92)); k += 1
        # تاج ناعم يغطي نقطة التقاء الخصلات أعلى الرأس
        top, _ = scalp(who, radians(90), 0.0, 1.07)
        G["sph"](f"{who}_curlCrown", (top.x, top.y - 0.03, top.z - 0.035), (0.2, 0.2, 0.07), m, who)
        if who == "Mirai":   # ذيلان مموّجان ناعمان
            for s in (-1, 1):
                base = Vector((c[0] + s * 0.5, 0.1, 1.74))
                for strand in range(3):
                    ph = strand * 2.09
                    pts = [base + Vector((s * (0.08 + 0.16 * t) + 0.045 * cos(ph + t * 8), 0.045 * sin(ph + t * 8), -0.5 * t)) for t in [q / 7 for q in range(8)]]
                    lock(f"Mirai_tailLock{s}{strand}", who, pts, [1.0, 1.0, 0.95, 0.9, 0.8, 0.6, 0.4, 0.12], m, 0.07)
    beads()


# ------------------------------------------------------------ C: خيوط حقيقية
def style_C():
    remove_hair(keep_cap=True)
    for who, col in (("Sanad", "#5a3824"), ("Mirai", "#6b4429")):
        cap = bpy.data.objects[f"{who}_hairCap"]
        m = bpy.data.materials.new(f"hairC{who}"); m.use_nodes = True
        nt = m.node_tree; out = nt.nodes["Material Output"]
        for nd in list(nt.nodes):
            if nd != out: nt.nodes.remove(nd)
        hb = nt.nodes.new("ShaderNodeBsdfHairPrincipled")
        try:
            hb.parametrization = "COLOR"
            hb.inputs["Color"].default_value = G["hexc"](col)
        except Exception:
            pass
        nt.links.new(hb.outputs[0], out.inputs[0])
        cap.data.materials.append(m)
        mod = cap.modifiers.new("hair", "PARTICLE_SYSTEM"); ps = mod.particle_system.settings
        ps.type = "HAIR"; ps.count = 2500; ps.hair_length = 0.16 if who == "Sanad" else 0.2
        ps.material = len(cap.data.materials)
        ps.child_type = "INTERPOLATED"; ps.rendered_child_count = 25; ps.child_percent = 25
        ps.kink = "CURL"; ps.kink_amplitude = 0.04; ps.kink_frequency = 3.0
        ps.clump_factor = 0.6; ps.roughness_2 = 0.02
        ps.root_radius = 0.6; ps.tip_radius = 0.1; ps.radius_scale = 0.012
        ps.effector_weights.gravity = 0.0
    beads()


def beads():
    for o in bpy.data.objects:
        if "_bead" in o.name: o.hide_render = False


def stage():
    G["SC"].render.engine = "CYCLES"
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = G["hexc"]("#bfe3ff"); bg.inputs[1].default_value = 0.9
    bpy.ops.object.light_add(type="SUN", rotation=(radians(50), radians(-10), radians(-30)))
    s = bpy.context.view_layer.objects.active; s.data.energy = 3.5; s.data.angle = radians(10)
    bpy.ops.object.light_add(type="AREA", location=(2.5, -4, 3)); f = bpy.context.view_layer.objects.active
    f.data.energy = 350; f.data.size = 4; f.rotation_euler = (radians(55), 0, radians(30))
    bpy.ops.object.light_add(type="AREA", location=(0, 3, 3)); r = bpy.context.view_layer.objects.active
    r.data.energy = 250; r.data.size = 3; r.rotation_euler = (radians(-50), 0, 0)
    bpy.ops.object.empty_add(location=(0, 0, 1.55)); t = bpy.context.view_layer.objects.active
    bpy.ops.object.camera_add(location=(0.3, -4.6, 1.75)); cam = bpy.context.view_layer.objects.active
    cam.data.lens = 50; cam.constraints.new("TRACK_TO").target = t; sc.camera = cam
    sc.cycles.samples = 48; sc.cycles.use_denoising = True
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
    sc.render.resolution_x, sc.render.resolution_y = 720, 560


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--style", default="A"); ap.add_argument("--out", required=True)
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
    {"A": style_A, "B": style_B, "C": style_C, "0": lambda: None}[a.style]()
    stage()
    sc.render.filepath = str(Path(a.out).resolve()); bpy.ops.render.render(write_still=True)
