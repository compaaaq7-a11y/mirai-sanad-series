"""ورقة المعاينة: المشهد بالشخصيات + ثلاث وضعيات لكل قطة مع فحص الهيكل."""
import json, subprocess, os
from bg import *

S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/icecats"
os.makedirs(S, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))


def place(svgtxt, x, y, s=1.0, flip=False):
    return f'<g transform="translate({x},{y}) scale({-s if flip else s},{s})">{svgtxt}</g>'


# المشهد
scene = background()
scene += place(draw_booza(Pose(long=(150, -60), long_hint=(110, -200), look=(0.6, 0.2), tail=0.6)), 690, GROUND, 1.15)
scene += place(draw_fustuq(Pose(head=(60, -340), look=(0.5, -0.3), armR=(80, -150))), 1060, GROUND, 1.15)
scene += place(draw_haleeb(Pose(arm1=(70, -140), look=(0.8, 0))), 1400, GROUND, 1.15)
scene += place(draw_alien(Pose(look=(-0.5, 0), tower=3)), 1780, GROUND - 150, 1.7, flip=True)
open(f"{S}/scene.svg", "w").write(svg(scene))

# ورقة الوضعيات: 3 صفوف × 3 أعمدة
poses = {
    "booza": [Pose(), Pose(long=(160, -30), long_hint=(120, -180), dy=6, tilt=6, look=(0.8, 0.3), scoop_full=LIME),
              Pose(long=(30, -260), long_hint=(170, -170), small=(-80, -110), dy=-10, ankles=[(-40, -6), (40, -6)], mouth="o", lid=0.2, tail=2)],
    "fustuq": [Pose(), Pose(head=(170, -300), bend=70, armR=(90, -120), armL=(-70, -130), tilt=8, ankles=[(-40, -6), (34, -6)]),
               Pose(head=(40, -470), bend=-30, look=(0, -1), lid=0.3, mouth="chomp", armL=(-80, -260), armR=(80, -260), dy=-20, ankles=[(-34, -24), (30, -30)])],
    "haleeb": [Pose(), Pose(arm0=(-62, -140), arm1=(62, -140), tilt=-8, dy=4, ankles=[(-44, -10), (18, -6)]),
               Pose(arm0=(-58, -185), arm1=(58, -185), dy=-14, mouth="o", lid=0.2, ankles=[(-34, -6), (34, -6)])],
}
fn = {"booza": draw_booza, "fustuq": draw_fustuq, "haleeb": draw_haleeb}
cell_w, cell_h = 640, 560
sheet = f'<rect width="1920" height="{cell_h*3}" fill="{CREAM}"/>'
for r, (name, pl) in enumerate(poses.items()):
    for c, p in enumerate(pl):
        sheet += line(f"M{c*cell_w+40},{r*cell_h+cell_h-40} h{cell_w-80}", 2, SAGE)
        sheet += place(fn[name](p), c * cell_w + 300, r * cell_h + cell_h - 40, 1.0)
sheet += place(draw_alien(Pose()), 1840, cell_h * 3 - 40, 0.9)
open(f"{S}/poses.svg", "w").write(svg(sheet, 1920, cell_h * 3))

SK.report("قطط الأيسكريم")
json.dump([{"svg": f"{S}/scene.svg", "png": f"{S}/scene.png", "w": 1920, "h": 1080},
           {"svg": f"{S}/poses.svg", "png": f"{S}/poses.png", "w": 1920, "h": cell_h * 3}], open(f"{S}/m.json", "w"))
subprocess.run(["node", "/home/user/mirai-sanad-series/ads/characters/2d/render_svgs.js", f"{S}/m.json"], check=True)
