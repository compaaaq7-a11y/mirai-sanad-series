"""معاينة «العشّ الذي يتنفّس»: أربع لقطات مفتاحية للموافقة قبل التحريك."""
import os, json, subprocess, math
from elements import *

S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/nafas"
os.makedirs(S, exist_ok=True)


def svg(b):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{b}</svg>'


SK.REPORT.clear()
scenes = {}
# ١) العشّ يتنفّس وظلّه أكبر منه بكثير
b = forest(0.2)
b += place(giant_shadow(0.8), 960, GROUND + 30)
b += place(nest(0.8), 960, GROUND + 6)
for i, a in enumerate((0, 1, 2)):
    b += line(f"M{780 + i * 180},{GROUND - 180 - i * 10} q10,-14 0,-28", 3, MIST)      # خطوط تنفّس
b += place(draw_bird(Pose(crest=0.95, brow=1, mouth="grit", look=(1, 0.3), pupil=0.16, armR=(100, -70), pencil=-30, armL=(-110, -150), dy=4), t=0.2), 470, GROUND + 6, 1.25)
b += place(draw_twig(Pose(leaves=0.4, look=(-1, 0.4), lid=0.0, pupil=0.2, armL=(-80, -200), armR=(60, -170), ankles=[(-40, -40), (40, -40)], tilt=-6), t=0.3), 1460, GROUND + 6, 0.85)
scenes["s1"] = b

# ٢) آثار أقدام تدور حولهما وتتوقّف عندهما، والخطّ ينزلق وحده
b = forest(1.1)
fp = []
for i in range(22):
    a = math.radians(200 - i * 15)
    fp.append((960 + 560 * math.cos(a), GROUND + 70 + 80 * math.sin(a), -i * 15 - 70))
b += footprints(fp)
b += place(nest(0.3), 960, GROUND + 6)
b += f'<ellipse cx="1060" cy="{GROUND + 20}" rx="250" ry="58" fill="none" stroke="{CREAM}" stroke-width="7" stroke-dasharray="1 0"/>'
for i in range(3):
    b += line(f"M{1330 + i * 6},{GROUND - 10 + i * 18} h{60 - i * 14}", 3, CREAM)
b += place(draw_bird(Pose(crest=0.7, brow=1, look=(1, 0.6), armR=(110, -60), pencil=20, armL=(-110, -140), tilt=10), t=0.5), 560, GROUND + 6, 1.2)
b += place(draw_twig(Pose(leaves=0.2, look=(-1, 0.6), armR=(40, -170), armL=(-120, -230), ankles=[(-40, -40), (40, -40)]), t=0.6), 1560, GROUND + 6, 0.85)
scenes["s2"] = b

# ٣) مقطع في الأرض: البذرة العملاقة تستيقظ تحت العشّ، وهما يهربان
G2 = 560
b = forest(2.0)
b += f'<rect y="{G2}" width="{W}" height="{H - G2}" fill="{SOIL}"/>' + line(f"M0,{G2} H{W}", 4)
for i in range(14):
    x = 80 + i * 140
    b += line(f"M{x},{G2 + 10} q20,80 -10,160 q-20,60 10,120", 2, SOIL_D)
b += place(onion_creature(0.85, t=0.4, roots=0.25), 960, 1110, 1.0)
for d in ("M860,560 l-30,40 l20,30", "M1080,560 l40,36 l-10,40", "M980,560 l6,50"):
    b += line(d, 4, GLOW)
b += place(nest(1.0), 960, G2 + 4, 0.8)
b += place(draw_bird(Pose(crest=1.0, brow=1, mouth="open", look=(-1, 0), pupil=0.14, tilt=14, ankles=[(-56, -20), (50, -4)], armL=(-120, -110), armR=(100, -60), pencil=-10), t=0.8), 1420, G2 + 4, 0.8)
b += place(draw_twig(Pose(leaves=0.0, look=(-1, 0), pupil=0.15, tilt=12, ankles=[(-60, -50), (56, -40)], armL=(-110, -200), armR=(110, -260)), t=0.9), 1680, G2 + 4, 0.55)
scenes["s3"] = b

# ٤) النهاية: نقش يشبه رصّوص وتحته «الغد»، والعشّ بسيقانه يقترب من بعيد
b = forest(3.0, moon=(300, 170))
legs, L = nest_legs(1.0, t=0.7)
b += place(legs + place(nest(0.5, broken=False), 0, -L, 1.0), 1760, GROUND - 40, 0.42)
b += place(carving(1.0), 640, GROUND - 330, 1.0)
b += place(draw_bird(Pose(crest=1.0, brow=1, mouth="open", look=(1, -0.2), pupil=0.13, armR=(80, -60), pencil=-60, armL=(-110, -170), dy=-6), t=1.0), 1180, GROUND + 6, 1.15, flip=True)
b += place(draw_twig(Pose(leaves=0.1, look=(-1, -0.2), lid=0.0, pupil=0.18, armL=(-70, -150), armR=(70, -160)), t=1.0), 1480, GROUND + 6, 0.8)
scenes["s4"] = b

b = f'<rect width="{W}" height="{H}" fill="{SOIL}"/>'
for i, (g, w) in enumerate(((0.1, 0.0), (0.5, 0.5), (1.0, 1.0))):
    b += place(onion_creature(w, t=0.3 + i, roots=g), 330 + i * 630, 600, 0.72)
scenes["seed"] = b

for n, b in scenes.items():
    open(f"{S}/{n}.svg", "w").write(svg(b))
ok = SK.report("المعاينة")
json.dump([{"svg": f"{S}/{n}.svg", "png": f"{S}/{n}.png", "w": W, "h": H} for n in scenes], open(f"{S}/m.json", "w"))
subprocess.run(["node", "/home/user/mirai-sanad-series/ads/characters/2d/render_svgs.js", f"{S}/m.json"], check=True, stdout=subprocess.DEVNULL)
print("ok" if ok else "ERR")
