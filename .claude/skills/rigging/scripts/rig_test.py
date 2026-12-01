# اختبار خط التحريك الهيكلي في Blender بلا واجهة:
#   blender -b --python rig_test.py -- out.glb
# يبني مجسّم طفل بسيط (أجزاء تُدمج بـ Voxel Remesh في جسم واحد)، هيكلاً عظمياً بالتسمية القياسية،
# أوزاناً تلقائية، ورقصة 4 ثوانٍ على نبض 117.5، ثم يصدّر GLB مع الحركة.
import bpy, sys, math
from mathutils import Vector

out = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene; scn.render.fps = 30; scn.frame_start = 1; scn.frame_end = 120

def add(prim, loc, scale, **kw):
    getattr(bpy.ops.mesh, 'primitive_' + prim + '_add')(location=loc, **kw)
    o = bpy.context.object; o.scale = scale; bpy.ops.object.transform_apply(scale=True); return o

# أبعاد طفل صغير (الرأس كبير): الطول ~1.0
# الجسم قطعة واحدة متصلة: هيكل نقاط على مسار العظام + Skin modifier (القطع المنفصلة تُفسد الأوزان التلقائية)
J = {'pel': (0, 0, 0.30), 'sp1': (0, 0, 0.42), 'sp2': (0, 0, 0.52), 'sp3': (0, 0, 0.60), 'nk': (0, 0, 0.68)}
R = {'pel': (0.10, 0.08), 'sp1': (0.11, 0.08), 'sp2': (0.12, 0.085), 'sp3': (0.10, 0.075), 'nk': (0.045, 0.045)}
E = [('pel', 'sp1'), ('sp1', 'sp2'), ('sp2', 'sp3'), ('sp3', 'nk')]
for s, L in ((1, 'L'), (-1, 'R')):
    J.update({L + 'sh': (s * 0.13, 0, 0.58), L + 'el': (s * 0.23, 0, 0.47), L + 'wr': (s * 0.28, 0, 0.34), L + 'hd': (s * 0.29, 0, 0.27),
              L + 'hp': (s * 0.06, 0, 0.29), L + 'kn': (s * 0.06, 0, 0.14), L + 'an': (s * 0.06, 0, 0.04), L + 'to': (s * 0.06, 0.08, 0.02)})
    R.update({L + 'sh': (0.045, 0.045), L + 'el': (0.036, 0.036), L + 'wr': (0.032, 0.032), L + 'hd': (0.04, 0.035),
              L + 'hp': (0.055, 0.055), L + 'kn': (0.045, 0.045), L + 'an': (0.04, 0.04), L + 'to': (0.045, 0.03)})
    E += [('sp3', L + 'sh'), (L + 'sh', L + 'el'), (L + 'el', L + 'wr'), (L + 'wr', L + 'hd'),
          ('pel', L + 'hp'), (L + 'hp', L + 'kn'), (L + 'kn', L + 'an'), (L + 'an', L + 'to')]
names = list(J); me = bpy.data.meshes.new('skel')
me.from_pydata([J[n] for n in names], [(names.index(a), names.index(b)) for a, b in E], [])
body = bpy.data.objects.new('MESH_Child', me); bpy.context.collection.objects.link(body)
bpy.context.view_layer.objects.active = body; body.select_set(True)
sk = body.modifiers.new('skin', 'SKIN'); sv = me.skin_vertices[0].data
for i, n in enumerate(names): sv[i].radius = R[n]; sv[i].use_root = (n == 'pel')
bpy.ops.object.modifier_apply(modifier='skin')
head = add('uv_sphere', (0, 0, 0.82), (0.17, 0.16, 0.18), segments=32, ring_count=16)   # الرأس الكبير
body.select_set(True); head.select_set(True); bpy.context.view_layer.objects.active = body
bpy.ops.object.join(); body = bpy.context.object
m = body.modifiers.new('remesh', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = 0.010
bpy.ops.object.modifier_apply(modifier='remesh'); bpy.ops.object.shade_smooth()
# ألوان حسب الارتفاع (بشرة، صدرية بيج، بنطال بني، حذاء أبيض)
col = body.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
for v in body.data.vertices:
    z, x = v.co.z, abs(v.co.x)
    c = (0.93, 0.74, 0.58, 1) if z > 0.6 or (x > 0.24 and z < 0.36) else (0.85, 0.77, 0.62, 1) if z > 0.28 and x < 0.17 else \
        (0.9, 0.88, 0.85, 1) if x >= 0.17 and z > 0.28 else (0.42, 0.27, 0.16, 1) if z > 0.03 else (0.97, 0.97, 0.97, 1)
    col.data[v.index].color = c
mat = bpy.data.materials.new('MAT_Child'); mat.use_nodes = True
vc = mat.node_tree.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'
mat.node_tree.links.new(vc.outputs['Color'], mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
body.data.materials.append(mat)

# الهيكل العظمي (تسمية المهارة): root, spine_01..03, neck, head, L/R_clavicle, arm_upper, arm_lower, hand, leg_upper, leg_lower, foot
bpy.ops.object.armature_add(location=(0, 0, 0)); arm = bpy.context.object; arm.name = 'ARM_Child'
bpy.ops.object.mode_set(mode='EDIT'); eb = arm.data.edit_bones; eb.remove(eb[0])
def bone(name, h, t, parent=None, connect=False):
    b = eb.new(name); b.head = Vector(h); b.tail = Vector(t)
    if parent: b.parent = eb[parent]; b.use_connect = connect
    return b
bone('root', (0, 0, 0), (0, 0.1, 0))
bone('spine_01', (0, 0, 0.30), (0, 0, 0.42), 'root'); bone('spine_02', (0, 0, 0.42), (0, 0, 0.52), 'spine_01', True)
bone('spine_03', (0, 0, 0.52), (0, 0, 0.60), 'spine_02', True); bone('neck', (0, 0, 0.60), (0, 0, 0.66), 'spine_03', True)
bone('head', (0, 0, 0.66), (0, 0, 0.94), 'neck', True)
for s, L in ((1, 'L'), (-1, 'R')):
    bone(f'{L}_clavicle', (s * 0.03, 0, 0.58), (s * 0.14, 0, 0.58), 'spine_03')
    bone(f'{L}_arm_upper', (s * 0.15, 0, 0.58), (s * 0.23, 0, 0.47), f'{L}_clavicle', True)
    bone(f'{L}_arm_lower', (s * 0.23, 0, 0.47), (s * 0.28, 0, 0.34), f'{L}_arm_upper', True)
    bone(f'{L}_hand', (s * 0.28, 0, 0.34), (s * 0.29, 0, 0.27), f'{L}_arm_lower', True)
    bone(f'{L}_leg_upper', (s * 0.06, 0, 0.29), (s * 0.06, 0, 0.14), 'spine_01')
    bone(f'{L}_leg_lower', (s * 0.06, 0, 0.14), (s * 0.06, 0, 0.03), f'{L}_leg_upper', True)
    bone(f'{L}_foot', (s * 0.06, 0, 0.03), (s * 0.06, 0.09, 0.01), f'{L}_leg_lower', True)
bpy.ops.object.mode_set(mode='OBJECT')
# ربط الجلد بالعظم بأوزان تلقائية
body.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
print('vertex groups:', len(body.vertex_groups), 'bones:', len(arm.data.bones))

# الرقصة: 4 ثوانٍ، نبضة 117.5 (0.51 ث)
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='POSE'); pb = arm.pose.bones
for b in pb: b.rotation_mode = 'XYZ'
BEAT = 30 * 60 / 117.5
for f in range(1, 121):
    t = (f - 1) / BEAT; k = abs(math.sin(math.pi * t))
    pb['root'].location = (0.0, 0.0, 0.035 * k)   # نطّ على كل نبضة (محور y للعظم = أعلى)
    pb['spine_01'].rotation_euler = (0, math.radians(6 * math.sin(math.pi * t / 2)), 0)
    pb['head'].rotation_euler = (0, math.radians(10 * math.sin(math.pi * t / 2 + 1)), 0)
    up = (math.sin(math.pi * t / 2) + 1) / 2    # الذراعان ترتفعان وتنزلان بالتناوب
    pb['L_arm_upper'].rotation_euler = (0, 0, math.radians(-120 * up))
    pb['R_arm_upper'].rotation_euler = (0, 0, math.radians(120 * (1 - up)))
    pb['L_arm_lower'].rotation_euler = (0, 0, math.radians(-30 * up))
    pb['R_arm_lower'].rotation_euler = (0, 0, math.radians(30 * (1 - up)))
    bend = 25 * k
    pb['L_leg_upper'].rotation_euler = (math.radians(-bend), 0, 0); pb['L_leg_lower'].rotation_euler = (math.radians(bend * 1.6), 0, 0)
    pb['R_leg_upper'].rotation_euler = (math.radians(-bend), 0, 0); pb['R_leg_lower'].rotation_euler = (math.radians(bend * 1.6), 0, 0)
    for b in pb:
        b.keyframe_insert('rotation_euler', frame=f)
    pb['root'].keyframe_insert('location', frame=f)
bpy.ops.object.mode_set(mode='OBJECT')
arm.animation_data.action.name = 'dance'
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_animations=True, export_skins=True, export_colors=True)
print('exported', out)
