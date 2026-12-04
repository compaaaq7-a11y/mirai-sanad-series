# Sanad & Mirai 3D (from the official v2 drawing only — no real photos).
# Runs inside Blender via blender-mcp execute_blender_code (or blender --python).
# Front of characters faces -Y. Feet at z=0. Units ~ metres (height ~2.1).
import bpy, bmesh, math

bpy.ops.wm.read_homefile(use_empty=True)
SC = bpy.context.scene
ACT = lambda: bpy.context.view_layer.objects.active

def hexc(h, a=1.0):
    h = h.lstrip('#'); r, g, b = (int(h[i:i+2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (f(r), f(g), f(b), a)

MATS = {}
def mat(name, col, rough=0.75, metal=0.0, img=None, rep=(1, 1)):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if img is not None:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = img
        mp = nt.nodes.new("ShaderNodeMapping"); tc = nt.nodes.new("ShaderNodeTexCoord")
        mp.inputs["Scale"].default_value = (rep[0], rep[1], 1)
        nt.links.new(tc.outputs["UV"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = hexc(col)
    MATS[name] = m; return m

def stripes_img(name, w, h, fn):
    img = bpy.data.images.new(name, w, h); px = []
    for y in range(h):
        for x in range(w): px += list(fn(x, y))
    img.pixels = px; img.pack(); return img

plaid = stripes_img("plaid", 32, 32, lambda x, y:
    hexc("#6b5a4c") if (x % 16 < 2 or y % 16 < 2) else hexc("#b9ab9c") if (x % 16 in (8,) or y % 16 in (8,)) else hexc("#fbf8f2"))
cord = stripes_img("cord", 16, 4, lambda x, y: hexc(["#6b4528", "#56361e", "#56361e", "#7d5432"][(x // 2) % 4]))
ribB = stripes_img("ribB", 16, 4, lambda x, y: hexc("#d2b993" if (x // 4) % 2 else "#e2cda8"))
ribM = stripes_img("ribM", 16, 4, lambda x, y: hexc("#ebe0cb" if (x // 4) % 2 else "#f7f0e2"))

def smooth(o, sub=1):
    for p in o.data.polygons: p.use_smooth = True
    if sub:
        m = o.modifiers.new("sub", "SUBSURF"); m.levels = sub; m.render_levels = sub
    return o

def tag(o, who):
    o["who"] = who
    if who in COLL:
        for c in o.users_collection: c.objects.unlink(o)
        COLL[who].objects.link(o)
    return o

COLL = {}
for n in ("Sanad", "Mirai", "Set"):
    c = bpy.data.collections.new(n); SC.collection.children.link(c); COLL[n] = c

def sph(name, loc, scl, m, who, seg=32, sub=1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, location=loc)
    o = ACT(); o.name = name; o.scale = scl; o.data.materials.append(m)
    return tag(smooth(o, sub), who)

def cyl(name, loc, r, depth, m, who, rot=(0, 0, 0), sub=1):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=r, depth=depth, location=loc, rotation=rot)
    o = ACT(); o.name = name; o.data.materials.append(m)
    o.modifiers.new("bev", "BEVEL").width = r * 0.35
    return tag(smooth(o, sub), who)

def torus(name, loc, R, r, m, who, rot=(0, 0, 0), keep=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot, major_segments=40, minor_segments=12)
    o = ACT(); o.name = name; o.data.materials.append(m)
    if keep:
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep(v.co)], context="VERTS")
        bm.to_mesh(o.data); bm.free()
    return tag(smooth(o, 1), who)

def poly(name, verts, m, who, thick=0.02):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], [list(range(len(verts)))])
    o = bpy.data.objects.new(name, me); SC.collection.objects.link(o); o.data.materials.append(m)
    s = o.modifiers.new("sol", "SOLIDIFY"); s.thickness = thick
    return tag(o, who)

def hair_cap(name, c, scl, m, who, a=0.0, b=0.4):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, location=c)
    o = ACT(); o.name = name; o.scale = scl
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < a - b * v.co.y], context="VERTS")
    bm.to_mesh(o.data); bm.free(); o.data.materials.append(m)
    s = o.modifiers.new("sol", "SOLIDIFY"); s.thickness = 0.06; s.offset = -1
    return tag(smooth(o, 1), who)

def curls(prefix, c, R, m, who, r=0.12, a=0.0, b=0.4, n_el=5, n_az=14):
    k = 0
    for i in range(n_el):
        el = math.radians(-35 + i * (125 / (n_el - 1)))
        for j in range(n_az + (i % 2)):
            az = 2 * math.pi * (j + 0.5 * (i % 2)) / n_az
            x, y, z = math.cos(el) * math.sin(az), -math.cos(el) * math.cos(az), math.sin(el)
            if z < a - b * y + 0.1: continue
            rr = r * (0.85 + 0.3 * ((i * 7 + j * 3) % 5) / 4)
            sph(f"{prefix}{k}", (c[0] + R[0] * x, c[1] + R[1] * y, c[2] + R[2] * z), (rr, rr, rr * 0.9), m, who, seg=16); k += 1

def face(who, cx, skin, hair, girl=False):
    hz = 1.6
    sph(f"{who}_head", (cx, 0, hz), (0.5, 0.46, 0.47), skin, who)
    for s in (-1, 1):
        sph(f"{who}_ear{s}", (cx + s * 0.49, 0.02, hz - 0.03), (0.05, 0.07, 0.085), skin, who)
        ex = cx + s * 0.17
        sph(f"{who}_eyeW{s}", (ex, -0.40, hz - 0.05), (0.105, 0.05, 0.125), mat("eyeW", "#ffffff", 0.3), who)
        sph(f"{who}_iris{s}", (ex, -0.443, hz - 0.055), (0.078, 0.022, 0.092), mat("iris", "#5a3418", 0.3), who)
        sph(f"{who}_pupil{s}", (ex, -0.462, hz - 0.055), (0.042, 0.012, 0.05), mat("pupil", "#140a04", 0.25), who)
        sph(f"{who}_hl{s}", (ex + 0.025, -0.474, hz - 0.02), (0.022, 0.008, 0.022), mat("hl", "#ffffff", 0.2), who, seg=12)
        sph(f"{who}_brow{s}", (ex, -0.428, hz + 0.115), (0.065, 0.014, 0.016), mat(f"brow{who}", "#4a3426"), who, seg=16)
        sph(f"{who}_cheek{s}", (cx + s * 0.28, -0.365, hz - 0.14), (0.07, 0.02, 0.042), mat("cheek", "#ff9aa6", 0.6), who, seg=16)
        if girl:
            for t in range(2):
                a = math.radians(30 + t * 25) * s
                bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.01, depth=0.04,
                    location=(ex + s * (0.07 + t * 0.012), -0.43, hz + 0.065 - t * 0.022), rotation=(0, a + s * math.radians(40), 0))
                o = ACT(); o.name = f"{who}_lash{s}{t}"; o.data.materials.append(mat("pupil", "#140a04")); tag(o, who)
            bpy.ops.mesh.primitive_torus_add(major_radius=0.025, minor_radius=0.007, location=(cx + s * 0.5, -0.02, hz - 0.15), rotation=(0, math.pi / 2, 0))
            o = ACT(); o.name = f"{who}_earring{s}"; o.data.materials.append(mat("gold", "#e8c040", 0.25, 1.0)); tag(o, who)
    sph(f"{who}_nose", (cx, -0.455, hz - 0.1), (0.032, 0.022, 0.026), skin, who, seg=16)
    torus(f"{who}_smile", (cx, -0.41, hz - 0.2), 0.055, 0.013, mat("mouth", "#9a2a3a", 0.5), who,
          rot=(math.pi / 2, 0, 0), keep=lambda co: co.y < 0.01)

def body(who, cx, top, sleeve, pants, skin):
    cyl(f"{who}_neck", (cx, 0, 1.17), 0.08, 0.14, skin, who)
    sph(f"{who}_torso", (cx, 0, 0.88), (0.3, 0.22, 0.34), top, who)
    sph(f"{who}_hips", (cx, 0, 0.58), (0.23, 0.18, 0.11), pants, who)
    for s in (-1, 1):
        cyl(f"{who}_leg{s}", (cx + s * 0.12, 0, 0.33), 0.095, 0.44, pants, who)
        sph(f"{who}_shoe{s}", (cx + s * 0.12, -0.05, 0.075), (0.11, 0.17, 0.08), mat("shoe", "#fbf8f2", 0.5), who)
        a = math.radians(14); L = 0.44; sx, sz = cx + s * 0.29, 1.07
        dx, dz = s * math.sin(a), -math.cos(a)
        cyl(f"{who}_arm{s}", (sx + dx * L / 2, 0, sz + dz * L / 2), 0.075, L, sleeve, who, rot=(0, -s * a, 0))
        sph(f"{who}_hand{s}", (sx + dx * (L + 0.04), 0, sz + dz * (L + 0.04)), (0.075, 0.07, 0.08), skin, who)

# ---------------- Sanad ----------------
SX = -0.68
skinS = mat("skinS", "#eebc92", 0.6); hairS = mat("hairS", "#6a4630", 0.7)
body("Sanad", SX, mat("vest", None, 0.9, img=ribB, rep=(16, 1)), mat("plaid", None, 0.8, img=plaid, rep=(3, 3)),
     mat("cord", None, 0.85, img=cord, rep=(10, 1)), skinS)
poly("Sanad_V", [(SX - 0.12, -0.2, 1.13), (SX + 0.12, -0.2, 1.13), (SX, -0.228, 0.9)], mat("plaidV", None, img=plaid, rep=(1.5, 1.5)), "Sanad", 0.012)
for s in (-1, 1):
    poly(f"Sanad_collar{s}", [(SX, -0.22, 1.11), (SX + s * 0.1, -0.21, 1.13), (SX + s * 0.05, -0.235, 1.04)], mat("shoe", "#fbf8f2"), "Sanad", 0.012)
tb = (SX + 0.1, -0.22, 0.83); brown = mat("teddy", "#a8743f", 0.9)
sph("Sanad_teddy", tb, (0.07, 0.03, 0.065), brown, "Sanad", seg=20)
for s in (-1, 1):
    sph(f"Sanad_teddyEar{s}", (tb[0] + s * 0.055, tb[1] + 0.005, tb[2] + 0.055), (0.025, 0.015, 0.025), brown, "Sanad", seg=12)
    sph(f"Sanad_teddyEye{s}", (tb[0] + s * 0.024, tb[1] - 0.03, tb[2] + 0.015), (0.008, 0.005, 0.008), mat("pupil", "#140a04"), "Sanad", seg=8)
sph("Sanad_teddySnout", (tb[0], tb[1] - 0.03, tb[2] - 0.018), (0.028, 0.012, 0.02), mat("snout", "#d9a16a"), "Sanad", seg=12)
face("Sanad", SX, skinS, hairS)
hc = (SX, 0.02, 1.64)
hair_cap("Sanad_hairCap", hc, (0.53, 0.5, 0.5), hairS, "Sanad", a=0.0, b=0.42)
curls("Sanad_curl", hc, (0.52, 0.49, 0.5), hairS, "Sanad", r=0.13, a=0.0, b=0.42, n_el=5, n_az=13)
for k, (dx, dz, rr) in enumerate(((0.02, 1.93, 0.075), (0.08, 1.87, 0.06), (0.06, 1.81, 0.045))):
    sph(f"Sanad_fringe{k}", (SX + dx, -0.455 + 0.06 * (1.93 - dz), dz), (rr, rr * 0.8, rr), hairS, "Sanad", seg=16)

# ---------------- Mirai ----------------
MX = 0.68
skinM = mat("skinM", "#f1c6a6", 0.6); hairM = mat("hairM", "#7a5236", 0.7)
cardi = mat("cardigan", None, 0.9, img=ribM, rep=(16, 1))
body("Mirai", MX, cardi, cardi, mat("leggings", "#3d3b42", 0.7), skinM)
for k, z in enumerate((1.04, 0.9, 0.76, 0.62)):
    sph(f"Mirai_btn{k}", (MX, -0.225 if z > 0.7 else -0.2, z), (0.025, 0.012, 0.025), mat("btn", "#4a3426", 0.4), "Mirai", seg=12)
torus("Mirai_collar", (MX, 0, 1.13), 0.15, 0.05, cardi, "Mirai")
sph("Mirai_hood", (MX, 0.17, 1.14), (0.24, 0.1, 0.13), cardi, "Mirai")
face("Mirai", MX, skinM, hairM, girl=True)
hc = (MX, 0.02, 1.64)
hair_cap("Mirai_hairCap", hc, (0.53, 0.5, 0.5), hairM, "Mirai", a=0.02, b=0.4)
curls("Mirai_curl", hc, (0.52, 0.49, 0.5), hairM, "Mirai", r=0.1, a=0.02, b=0.4, n_el=6, n_az=16)
for k in range(7):
    ang = math.radians(-60 + k * 20)
    sph(f"Mirai_bang{k}", (MX + 0.47 * math.sin(ang), -0.47 * math.cos(ang) + 0.06, 1.88 - 0.05 * abs(math.sin(ang))), (0.075, 0.06, 0.07), hairM, "Mirai", seg=16)
bead = mat("bead", "#f2c24a", 0.35)
for s in (-1, 1):
    base = (MX + s * 0.5, 0.08, 1.7)
    for k in range(11):
        t = k / 10.0; a = k * 2.4
        sph(f"Mirai_tail{s}{k}", (base[0] + s * (0.14 + 0.1 * t + 0.05 * math.cos(a)), base[1] + 0.06 * math.sin(a), base[2] - 0.04 - 0.36 * t),
            (0.095 - 0.025 * t,) * 3, hairM, "Mirai", seg=16)
    for b in (0, 1):
        sph(f"Mirai_bead{s}{b}", (base[0] + s * 0.07, base[1] - 0.09 + b * 0.075, base[2] + 0.05 + b * 0.02), (0.042, 0.042, 0.042), bead, "Mirai", seg=16)

# ---------------- set: floor, lights, world, camera ----------------
bpy.ops.mesh.primitive_grid_add(x_subdivisions=40, y_subdivisions=80, size=40, location=(0, 0, 0)); fl = ACT(); fl.name = "floor"
for v in fl.data.vertices:  # curved cyclorama: flat floor that bends up behind the characters (no horizon line)
    if v.co.y > 2.5: v.co.z = 0.18 * (v.co.y - 2.5) ** 2
smooth(fl, 0)
fl.data.materials.append(mat("floor", "#efe2cc", 0.95)); tag(fl, "Set")
bpy.ops.object.light_add(type="SUN", rotation=(math.radians(50), math.radians(-10), math.radians(-30)))
sun = ACT(); sun.data.energy = 2.8; sun.data.angle = math.radians(12); tag(sun, "Set")
bpy.ops.object.light_add(type="AREA", location=(3, -4, 3)); fill = ACT(); fill.data.energy = 250; fill.data.size = 4
fill.rotation_euler = (math.radians(55), 0, math.radians(35)); tag(fill, "Set")
w = bpy.data.worlds.new("w"); SC.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = hexc("#efe2cc"); w.node_tree.nodes["Background"].inputs[1].default_value = 0.65
bpy.ops.object.empty_add(location=(0, 0, 1.12)); tgt = ACT(); tgt.name = "camTarget"; tag(tgt, "Set")
bpy.ops.object.camera_add(location=(0, -7.5, 1.6)); cam = ACT(); cam.name = "cam"; cam.data.lens = 50; tag(cam, "Set")
cam.constraints.new("TRACK_TO").target = tgt; SC.camera = cam
SC.render.engine = "BLENDER_EEVEE"; SC.view_settings.view_transform = "Standard"
SC.eevee.use_gtao = True; SC.eevee.use_soft_shadows = True; SC.eevee.taa_render_samples = 48
SC.render.resolution_x = 1080; SC.render.resolution_y = 1350
print("built objects:", len(bpy.data.objects))
