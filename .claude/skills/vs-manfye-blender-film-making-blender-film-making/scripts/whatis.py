"""whatis.py - what is at this pixel? Casts a ray through full-frame pixels of a saved film.blend.

  blender -b render/stills/film.blend -P whatis.py -- <frame> <x,y> [<x,y> ...]

Prints the camera and, per pixel, every object the ray passes through with its distance (top-left origin).
"""
import sys

import bpy

a = sys.argv[sys.argv.index("--") + 1:]
sc = bpy.context.scene
frame = int(a[0])
sc.frame_set(frame)
for m in sc.timeline_markers:
    if m.frame <= frame and m.camera:
        sc.camera = m.camera
cam = sc.camera
o0 = cam.matrix_world.translation.copy()
print("WHATIS cam", cam.name, tuple(round(v, 3) for v in o0), "lens", cam.data.lens, "fstop", cam.data.dof.aperture_fstop)
dg = bpy.context.evaluated_depsgraph_get()
tr, br, bl, tl = cam.data.view_frame(scene=sc)
W, H = sc.render.resolution_x, sc.render.resolution_y
for px in a[1:]:
    x, y = (float(v) for v in px.split(","))
    p = tl + (tr - tl) * (x / W) + (bl - tl) * (y / H)
    d = (cam.matrix_world.to_3x3() @ p).normalized()
    o, hits = o0.copy(), []
    for _ in range(8):
        ok, loc, _n, _i, ob, _m = sc.ray_cast(dg, o, d)
        if not ok:
            break
        hits.append("%s@%.2f" % (ob.name, (loc - o0).length))
        o = loc + d * 1e-4
    print("WHATIS", px, " -> ".join(hits) or "nothing")
