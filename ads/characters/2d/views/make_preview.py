"""لوحة المناظر ومقطع المشي لشخصية من صور *_views.py.

    python3 views/make_preview.py SRC_DIR NAME W H GROUND_ANKLE STEP OUT_DIR
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw

src, name, W, H, G, STEP, out = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:7]), sys.argv[7]
os.chdir(src)
rows = [["front"] + [f"side_R_{i}" for i in range(7)], [f"side_L_{i}" for i in range(8)], [f"back_{i}" for i in range(8)]]
s = 450 / H
w, h = int(W * s), int(H * s)
im = Image.new("RGB", (w * 8, h * 3), "#e9f3e4")
for r, row in enumerate(rows):
    for c, n in enumerate(row):
        a = Image.open(n + ".png").convert("RGBA").resize((w, h))
        im.paste(a, (c * w, r * h), a)
im.save(os.path.join(out, f"{name}-sheet.png"))

s = 630 / H
keys = [f"{d}_{i}" for d in ("side_R", "side_L", "back") for i in range(8)]
fr = {k: Image.open(k + ".png").convert("RGBA").resize((int(W * s), int(H * s))) for k in keys}
os.makedirs("clip", exist_ok=True)
for f in os.listdir("clip"):
    os.remove(os.path.join("clip", f))


def bg():
    b = Image.new("RGB", (1280, 720), "#cfe8f5")
    ImageDraw.Draw(b).rectangle([0, 600, 1280, 720], fill="#9ccc7a")
    return b


n = 0
v = 4 * STEP * s
top = 705 - int((G + 20) * s)
for d, x0, sign in (("side_R", -150, 1), ("side_L", 1150, -1)):
    for f in range(96):
        b = bg()
        a = fr[f"{d}_{f // 3 % 8}"]
        b.paste(a, (int(x0 + sign * v * f / 24), top), a)
        b.save(f"clip/{n:04d}.png")
        n += 1
for f in range(72):
    a = fr[f"back_{f // 3 % 8}"]
    sc = 1 - 0.35 * f / 72
    a = a.resize((int(a.size[0] * sc), int(a.size[1] * sc)))
    b = bg()
    b.paste(a, (int(640 - a.size[0] / 2), int(705 - 90 * f / 72 - (G + 20) * s * sc)), a)
    b.save(f"clip/{n:04d}.png")
    n += 1
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "24", "-i", "clip/%04d.png", "-c:v", "libx264",
                "-pix_fmt", "yuv420p", "-crf", "22", os.path.join(out, f"{name}-walk.mp4")], check=True)
print("preview:", name)
