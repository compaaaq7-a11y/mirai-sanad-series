"""معاينة التصميم: الشخصيات الأربع والخلية + حالات شَهدة (سليمة / مصابة / مضمّدة / فرِحة)."""
import os, json, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bees import *
S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/nahla"
W, H = 1920, 1080
def place(s, x, y, k=1.0, flip=False):
    return f'<g transform="translate({x},{y}) scale({-k if flip else k},{k})">{s}</g>'
def lab(x, y, t, sz=34):
    return f'<text x="{x}" y="{y}" font-family="DejaVu Sans" font-weight="bold" font-size="{sz}" fill="#3A2A1A" text-anchor="middle" direction="rtl">{t}</text>'
b = f'<rect width="{W}" height="{H}" fill="#FBEFD5"/><rect y="560" width="{W}" height="520" fill="#F3E0B8"/>'
# الصف الأول: الشخصيات
b += hive(200, 470, 0.85)
b += lab(200, 530, "الخلية")
b += place(draw_bee("shahda", t=0.3, flap=20, mood="smile", look=(0.5, 0.1)), 560, 300, 1.5) + lab(560, 500, "شَهدة (البطلة)")
b += place(draw_bee("dabdoub", t=0.6, flap=10, mood="worried", look=(0.3, 0.4), armL=(30, 12), armR=(40, 8)), 960, 300, 1.5) + lab(960, 500, "دبدوب (القلِق)")
b += place(draw_bee("ibra", t=0.9, flap=-10, mood="flat", look=(0.8, -0.1)), 1360, 300, 1.5) + lab(1360, 500, "إبرة (الحكيمة)")
b += place(draw_snail(t=0.4, mood="smile", hold_leaf=1.0), 1760, 440, 1.2) + lab(1700, 530, "بُطء (المعالج)")
# الصف الثاني: حالات شَهدة
for i, (kw, tl) in enumerate(((dict(mood="smile"), "سليمة"), (dict(hurt=1.0, mood="cry", flap=-30, lid=0.5), "الجناح ممزّق"),
                             (dict(hurt=1.0, wrap=1.0, mood="worried", flap=-20), "مضمّدة بورقة"), (dict(mood="joy", flap=40), "العودة!"))):
    b += place(draw_bee("shahda", t=1 + i, **kw), 330 + i * 430, 780, 1.6)
    b += lab(330 + i * 430, 990, tl, 30)
svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{b}</svg>'
open(f"{S}/p1.svg", "w").write(svg)
json.dump([{"svg": f"{S}/p1.svg", "png": f"{S}/p1.png", "w": W, "h": H}], open(f"{S}/p.json", "w"))
subprocess.run(["node", "/home/user/mirai-sanad-series/ads/characters/2d/render_svgs.js", f"{S}/p.json"], check=True, stdout=subprocess.DEVNULL)
