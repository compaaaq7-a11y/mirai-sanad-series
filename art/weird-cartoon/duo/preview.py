"""ورقة الشخصيتين الثابتتين (على نسق reference.png): لقطة كبيرة + ثلاث وضعيات لكل شخصية."""
import os, json, subprocess, random, math
from chars import *

S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/duo2"
os.makedirs(S, exist_ok=True)
W, H = 1920, 1280


def svg(b, w=W, h=H):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{b}</svg>'


def place(s, x, y, k=1.0, flip=False):
    return f'<g transform="translate({x},{y}) scale({-k if flip else k},{k})">{s}</g>'


def space():
    r = random.Random(3)
    b = f'<rect width="{W}" height="{H}" fill="{NIGHT}"/>'
    for i in range(90):
        x, y = r.randint(0, W), r.randint(0, H)
        b += f'<circle cx="{x}" cy="{y}" r="{r.choice((1.5, 2, 2.6))}" fill="{CREAM}" opacity="{r.uniform(.3,.8):.2f}"/>'
    for (x, y, c) in ((90, 140, PINK), (1840, 220, WING), (240, 900, SCARF), (1700, 940, "#B08CF0")):
        b += line(f"M{x-9},{y} h18 M{x},{y-9} v18", 2.6, c)
    b += shape(blob(150, 160, 34, 34, seed=2, amp=.03), "#D86A9A", 3) + line("M96,176 Q150,130 206,148", 4, SCARF)
    b += line("M1720,120 m-40,0 a40,26 0 1,0 80,0 a40,26 0 1,0 -80,0 M1700,120 m-20,0 a20,13 0 1,0 40,0 a20,13 0 1,0 -40,0", 4, WING)
    b += shape(blob(1770, 520, 26, 20, seed=9, amp=.15), "#D86A9A", 3)
    b += shape("M900,140 l8,16 18,2 -13,12 4,18 -17,-9 -16,9 4,-18 -13,-12 18,-2Z", SCARF, 2.4)
    b += line("M930,150 Q1000,110 1080,100 M934,160 Q1004,124 1080,116", 4, PINK)
    return b


SK.REPORT.clear()
b = space()
for x0, x1, y in ((60, 900, 860), (1000, 1860, 860), (60, 900, 1230), (1000, 1860, 1230)):
    b += f'<ellipse cx="{(x0+x1)/2}" cy="{y}" rx="{(x1-x0)/2.4}" ry="22" fill="#2A1352" opacity="0.8"/>'
# اللقطة الكبيرة
b += place(draw_bird(Pose(crest=0.75, look=(0.8, -0.4), armR=(120, -60), pencil=-42, armL=(-118, -164)), t=0.3), 450, 860, 2.6)
b += place(draw_twig(Pose(look=(-0.3, -0.2), armL=(-90, -250), armR=(96, -210), ankles=[(-60, -40), (70, -40)], tilt=-4, leaves=0.9), t=0.4), 1440, 860, 1.75)
# وضعيات العصفور: فرح، خائف، غاضب
bp = [Pose(crest=1.0, lid=0.0, look=(0, -0.3), armL=(-124, -190), pencil=None, armR=(100, -158), ankles=[(-40, -14), (34, -4)], dy=-6),
      Pose(crest=0.1, look=(-0.4, 0.4), pupil=0.16, mouth="grit", brow=1, armR=(96, -56), pencil=28, armL=(-96, -110), dy=8),
      Pose(crest=0.9, look=(1, 0), brow=-1, mouth="grit", armR=(100, -66), pencil=-8, armL=(-118, -140), tilt=8, ankles=[(-46, -4), (40, -4)])]
for i, p in enumerate(bp):
    b += place(draw_bird(p, t=i), 170 + i * 280, 1230, 0.95)
# وضعيات الغصين: فرح، حزين، يشير
tp = [Pose(leaves=1.0, armL=(-70, -330), armR=(74, -330), ankles=[(-50, -54), (40, -40)], look=(0, -0.4)),
      Pose(leaves=0.0, lid=0.45, look=(-0.3, 0.6), armL=(-30, -150), armR=(36, -150), dy=10, tilt=4),
      Pose(leaves=0.8, lid=0.3, brow=-1, look=(1, 0), armR=(120, -250), armL=(-60, -170), ankles=[(-52, -40), (44, -40)])]
for i, p in enumerate(tp):
    b += place(draw_twig(p, t=i), 1150 + i * 280, 1230, 0.72)
open(f"{S}/sheet.svg", "w").write(svg(b))
ok = SK.report("الثنائي")
json.dump([{"svg": f"{S}/sheet.svg", "png": f"{S}/sheet.png", "w": W, "h": H}], open(f"{S}/m.json", "w"))
subprocess.run(["node", "/home/user/mirai-sanad-series/ads/characters/2d/render_svgs.js", f"{S}/m.json"], check=True, stdout=subprocess.DEVNULL)
print("ok" if ok else "ERR")
