"""معاينة التصميم: «طنّانة» بثلاث حالات + لقطة مع الثنائي."""
import os, json, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
from mosquito import *
S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/baouda"
os.makedirs(S, exist_ok=True)
W, H = 1920, 1080
def place(s, x, y, k=1.0, flip=False):
    return f'<g transform="translate({x},{y}) scale({-k if flip else k},{k})">{s}</g>'
def lab(x, y, t):
    return f'<text x="{x}" y="{y}" font-family="DejaVu Sans" font-weight="bold" font-size="34" fill="{CREAM}" text-anchor="middle" direction="rtl">{t}</text>'
b = f'<rect width="{W}" height="{H}" fill="{NIGHT}"/>'
# الحالات الثلاث
for i, (fl, lq, sw, md, tl) in enumerate(((0.0, "water", 0, "flat", "فارغة"), (0.75, "water", 0.0, "smile", "شربت ماءً"), (0.8, "blood", 0.25, "flat", "شربت دماً"))):
    b += place(draw_mosq(t=0.2 + i, fill=fl, liquid=lq, swell=sw, mood=md, flap=20), 330 + i * 620, 300, 1.7)
    b += lab(330 + i * 620, 470, tl)
# لقطة مع الثنائي: غُصين يقدّم قطرة ماء على ورقة، ورصّوص نائم
b += f'<rect x="0" y="600" width="{W}" height="480" fill="#2A1352"/>'
b += f'<ellipse cx="960" cy="1010" rx="900" ry="40" fill="#1E0D40"/>'
b += place(draw_bird(Pose(crest=0.15, look=(0, 0.6), armR=(110, -40), pencil=-80, armL=(-110, -60))), 560, 1000, 1.15)
b += place(draw_twig(Pose(look=(0.6, -0.3), armL=(-90, -200), armR=(140, -300), ankles=[(-60, -40), (70, -40)], leaves=0.9)), 1300, 1000, 1.0)
b += shape(blob(1460, 700, 70, 26, seed=3, amp=0.05, rot=-0.2), LEAF) + f'<circle cx="1460" cy="678" r="24" fill="{WATER}" stroke="{INK}" stroke-width="3"/><circle cx="1452" cy="670" r="6" fill="#FFFFFF"/>'
b += place(draw_mosq(t=1.3, fill=0.35, liquid="water", sip=0.6, look=(0.8, 0.6), flap=-25), 1590, 640, 1.0, flip=True)
svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{b}</svg>'
open(f"{S}/p1.svg", "w").write(svg)
json.dump([{"svg": f"{S}/p1.svg", "png": f"{S}/p1.png", "w": W, "h": H}], open(f"{S}/p.json", "w"))
subprocess.run(["node", "/home/user/mirai-sanad-series/ads/characters/2d/render_svgs.js", f"{S}/p.json"], check=True, stdout=subprocess.DEVNULL)
SK.report("معاينة")
