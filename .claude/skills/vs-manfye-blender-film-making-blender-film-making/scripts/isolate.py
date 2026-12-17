"""isolate.py - find what is causing an artefact. Re-renders one small region of one frame from a saved
film.blend with each light (and each volume object) switched off in turn, and tiles the results.

  blender -b render/stills/film.blend -P isolate.py -- <frame> <x0> <y0> <x1> <y1> <out_dir>

Region is in full-frame pixels, origin top-left (as you see it in the PNG). Tiles are labelled; the tile
where the artefact disappears names the culprit. Seconds per tile.
"""
import os
import sys

import bpy

a = sys.argv[sys.argv.index("--") + 1:]
frame, x0, y0, x1, y1 = (int(v) for v in a[:5])
out = os.path.abspath(a[5])
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene
sc.frame_set(frame)
for m in sc.timeline_markers:                      # camera bound to the shot containing this frame
    if m.frame <= frame and m.camera:
        sc.camera = m.camera
r = sc.render
W, H = r.resolution_x, r.resolution_y
r.resolution_percentage = 100
r.use_border = r.use_crop_to_border = True
r.border_min_x, r.border_max_x = x0 / W, x1 / W
r.border_min_y, r.border_max_y = 1 - y1 / H, 1 - y0 / H
r.use_motion_blur = False
r.image_settings.file_format = "PNG"
names = []


def go(tag):
    r.filepath = os.path.join(out, "iso_%02d_%s.png" % (len(names), tag))
    bpy.ops.render.render(write_still=True)
    names.append(tag)


go("all")
for o in sc.objects:
    lit = o.type == "LIGHT" and o.data.energy > 0
    vol = o.type == "MESH" and any(s.material and s.material.node_tree and any(
        n.type.startswith("VOLUME") or n.type == "PRINCIPLED_VOLUME" for n in s.material.node_tree.nodes) for s in o.material_slots)
    if (lit or vol) and not o.hide_render:
        o.hide_render = True
        go("no_" + o.name)
        o.hide_render = False
print("ISOLATE tiles:", ", ".join("%d=%s" % (i, n) for i, n in enumerate(names)))
print("ISOLATE sheet: ffmpeg -y -pattern_type glob -i '%s/iso_*.png' -vf \"drawtext=text='%%{n}':x=4:y=4:fontsize=22:fontcolor=white,tile=6x3\" %s/sheet.png" % (out, out))
