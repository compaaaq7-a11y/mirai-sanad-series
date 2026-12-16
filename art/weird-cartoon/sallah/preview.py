import json, subprocess, sys
from chars2 import *
from scenery import forest, front_trees, vignette, GROUND, W, H
S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/sallah"
import os; os.makedirs(S, exist_ok=True)
G = GROUND


def lab(x, y, s):
    return f'<text x="{x}" y="{y}" font-family="DejaVu Sans" font-weight="bold" font-size="30" fill="#1A1625" text-anchor="middle" direction="rtl">{s}</text>'


b = forest(1.0, 0.0)
b += place(draw_rassous(P(), 1.0), 180, G, 1.3)
b += place(draw_rassous(P(mouth="grin", browA=-3, look=(0.6, -0.4), armR=(70, -200), armL=(-60, -200)), 1.0), 420, G, 1.3)
b += place(draw_rassous(P(dy=22, ankles=[(-30, -12), (30, -12)], mouth="o", look=(0.5, -0.6), armR=(64, -60), armL=(-56, -60)), 1.0), 660, G, 1.3)
b += place(draw_ghusain(P(), 1.0), 900, G, 1.2)
b += place(draw_ghusain(P(lid=0.0, mouth="open", talk=0.6, armR=(64, -240), browA=2), 1.0), 1120, G, 1.2)
b += place(draw_ghusain(P(dy=60, ankles=[(-40, -12), (52, -12)], tilt=6, armR=(70, -200), armL=(-40, -150), lid=0.4), 1.0), 1340, G, 1.2)
b += rabbit(1520, G + 10, 1.1, t=1.0)
b += squirrel(1650, G + 10, 1.0)
b += hedgehog(1780, G + 10, 1.0)
b += songbird(1560, G - 260, 1.6, t=1.0)
b += fruit(1700, G - 240, 1.5, shine=1.0)
b += basket(1800, G - 150, 1.0, fill=4)
b += bubble(470, 470, "لنحصل عليها قبل أن تسقط!", tail=(-40, 110), size=32)
b += front_trees(1.0)
b += lab(180, 1040, "رصّوص") + lab(420, 1040, "متحمّس") + lab(660, 1040, "ثني الركبتين") + lab(900, 1040, "غُصين") + lab(1120, 1040, "يتكلم") + lab(1340, 1040, "يخطو")
b += lab(1650, 1040, "الحيوانات والثمرة والسلة")
svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{b}{vignette()}</svg>'
open(f"{S}/pv.svg", "w").write(svg)
json.dump([{"svg": f"{S}/pv.svg", "png": "preview-chars.png", "w": W, "h": H}], open(f"{S}/pv.json", "w"))
subprocess.run(["node", "/home/user/mirai-sanad-series/ads/characters/2d/render_svgs.js", f"{S}/pv.json"], check=True)
SK.report("معاينة")
