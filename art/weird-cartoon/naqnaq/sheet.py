import sys
from PIL import Image, ImageDraw
S = sys.argv[1]; ts = sys.argv[2].split(","); out = sys.argv[3]
w, h = 640, 360
cols = 3
rows = (len(ts) + cols - 1) // cols
im = Image.new("RGB", (w * cols, h * rows), "white")
for i, t in enumerate(ts):
    a = Image.open(f"{S}/st_{float(t)}.png").convert("RGB").resize((w, h))
    ImageDraw.Draw(a).text((8, 8), t, fill="white")
    im.paste(a, ((i % cols) * w, (i // cols) * h))
im.save(out)
