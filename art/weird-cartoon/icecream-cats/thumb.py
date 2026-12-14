"""الصورة المصغّرة 1280×720: قمر ضخم مقضوم، رقبة فستق تقضمه، بوزة بمغرفة وحليب في المقدّمة."""
import json, subprocess
from bg import *
S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/icecats"
W2, H2 = 1280, 720
g = f'<rect width="{W2}" height="{H2}" fill="{INK}"/>'
g += stars()
g += moon(True, (720, 250), 0, 1.0)
g += island(110, 110, 70, 20, PINK, 1) + island(1150, 150, 60, 18, LIME, 2)
g += shape(f"M-20,640 Q640,600 1300,640 L1300,760 L-20,760Z", LIME, 5)
def place(s, x, y, k, flip=False):
    return f'<g transform="translate({x},{y}) scale({-k if flip else k},{k})">{s}</g>'
g += place(draw_fustuq(Pose(head=(250, -585), bend=70, mouth="chomp", carry=CREAM, look=(0.3, -0.6), lid=0.4, tilt=8)), 640, 690, 1.0)
g += place(draw_booza(Pose(long=(150, -180), long_hint=(140, -300), scoop_full=LIME, look=(0.8, -0.6), lid=0.35, tail=1.0)), 250, 690, 1.25)
g += place(draw_haleeb(Pose(mouth="o", lid=0.15, look=(-0.4, -1), arm0=(-50, -176), arm1=(50, -176))), 1040, 690, 1.25)
open(f"{S}/thumb.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W2} {H2}" width="{W2}" height="{H2}">{g}</svg>')
json.dump([{"svg": f"{S}/thumb.svg", "png": f"{S}/thumb.png", "w": W2, "h": H2}], open(f"{S}/thm.json", "w"))
subprocess.run(["node", "/home/user/mirai-sanad-series/ads/characters/2d/render_svgs.js", f"{S}/thm.json"], check=True)
SK.report("الصورة المصغّرة")
