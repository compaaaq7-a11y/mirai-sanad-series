"""فحص جودة مجسّم GLB/GLTF/OBJ/FBX في Blender بلا واجهة (بند «Mandatory mesh QA»).

  blender -b -P mesh_qa.py -- asset.glb outdir [--target-height 1.2]

يكتب outdir/qa.json (أبعاد، مثلثات، قطع منفصلة، ثقوب، UV، خامات بلا صور، أرضية)
ويرسم أربع لقطات (أمام، خلف، جانب، ظلّ أسود على أبيض) في outdir/*.png.
"""
import bpy, bmesh, sys, os, json, math
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
src, out = os.path.abspath(argv[0]), os.path.abspath(argv[1])
th = float(argv[argv.index('--target-height') + 1]) if '--target-height' in argv else None
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
ext = src.lower().rsplit('.', 1)[-1]
{'glb': lambda: bpy.ops.import_scene.gltf(filepath=src), 'gltf': lambda: bpy.ops.import_scene.gltf(filepath=src),
 'obj': lambda: bpy.ops.wm.obj_import(filepath=src), 'fbx': lambda: bpy.ops.import_scene.fbx(filepath=src)}[ext]()

meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
dg = bpy.context.evaluated_depsgraph_get()
lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
tris = parts = boundary = nonmani = 0; no_uv = []; mats = set(); missing_tex = []
for o in meshes:
    me = o.evaluated_get(dg).to_mesh()
    bm = bmesh.new(); bm.from_mesh(me); bm.transform(o.matrix_world)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)   # المستورد يفصل الرؤوس عند حواف UV؛ ندمجها قبل عدّ الثقوب
    bm.verts.index_update()
    for v in bm.verts: lo = Vector(map(min, lo, v.co)); hi = Vector(map(max, hi, v.co))
    tris += sum(len(f.verts) - 2 for f in bm.faces)
    boundary += sum(1 for e in bm.edges if e.is_boundary)
    nonmani += sum(1 for e in bm.edges if not e.is_manifold and not e.is_boundary)
    seen = set()   # قطع منفصلة (جزر متصلة)
    for v in bm.verts:
        if v.index in seen: continue
        parts += 1; stack = [v]
        while stack:
            x = stack.pop()
            if x.index in seen: continue
            seen.add(x.index); stack += [e.other_vert(x) for e in x.link_edges]
    if not me.uv_layers: no_uv.append(o.name)
    bm.free(); o.evaluated_get(dg).to_mesh_clear()
    for s in o.material_slots:
        if not s.material: continue
        mats.add(s.material.name)
        if s.material.use_nodes:
            for n in s.material.node_tree.nodes:
                if n.type == 'TEX_IMAGE' and (n.image is None or not n.image.has_data and not n.image.packed_file):
                    missing_tex.append(f'{s.material.name}/{n.name}')
size = hi - lo
rep = {'file': os.path.basename(src), 'objects': len(meshes), 'triangles': tris, 'separate_parts': parts,
       'open_edges(holes)': boundary, 'non_manifold_edges': nonmani, 'size_xyz': [round(c, 3) for c in size],
       'up_axis_guess': 'Z' if size.z >= max(size.x, size.y) * 0.5 else 'flat/Y?', 'floor_z': round(lo.z, 3),
       'floats_above_floor': lo.z > 0.01 * max(size), 'meshes_without_uv': no_uv, 'materials': sorted(mats),
       'missing_textures': missing_tex}
if th and size.z > 0: rep['scale_to_target_height'] = round(th / size.z, 4)
warn = []
if parts > 1: warn.append(f'{parts} قطع منفصلة — تأكد أنها مقصودة (عيون، أزرار) لا شظايا عائمة')
if boundary: warn.append(f'{boundary} حافة مفتوحة (ثقوب محتملة)')
if no_uv: warn.append('مجسّمات بلا UV')
if missing_tex: warn.append('صور خامات مفقودة')
if abs(lo.z) > 0.02 * max(size): warn.append('الأصل ليس على الأرض — أزحه إلى z=0 قبل التجميع')
rep['warnings'] = warn
json.dump(rep, open(os.path.join(out, 'qa.json'), 'w'), ensure_ascii=False, indent=1)

# لقطات فحص: أمام/خلف/جانب + ظلّ
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = sc.render.resolution_y = 768
sc.render.film_transparent = False; sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.92, 0.92, 0.92, 1)
c = (lo + hi) / 2; r = max(size) * 1.6
bpy.ops.object.light_add(type='SUN', rotation=(0.8, 0.2, 0.6)); bpy.context.object.data.energy = 3
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(size) * 1.25
def shot(name, ang):
    cam.location = c + Vector((math.sin(ang) * r, -math.cos(ang) * r, 0))
    cam.rotation_euler = (math.pi / 2, 0, ang)
    sc.render.filepath = os.path.join(out, name + '.png'); bpy.ops.render.render(write_still=True)
for n, a in (('front', 0), ('side', math.pi / 2), ('back', math.pi)): shot(n, a)
black = bpy.data.materials.new('sil'); black.diffuse_color = (0, 0, 0, 1)
w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1
sc.view_settings.view_transform = 'Standard'
for o in meshes:
    o.data.materials.clear(); o.data.materials.append(black)
black.use_nodes = True; bsdf = black.node_tree.nodes.get('Principled BSDF')
if bsdf: bsdf.inputs['Base Color'].default_value = (0, 0, 0, 1); bsdf.inputs['Roughness'].default_value = 1
shot('silhouette', 0)
print('QA:', json.dumps(rep, ensure_ascii=False))
