"""معاينة «نقنق»: ورقة الشخصيات + مشهد الغابة العاصفة + مشهد الصخرة والرسم الحيّ."""
import os, json, subprocess, math, random
from chars import *

S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/naqnaq"
os.makedirs(S, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1920, 1080
NIGHT, STORM = "#2B2540", "#3B3456"


def svg(body, w=W, h=H):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>'


def place(s, x, y, k=1.0, flip=False):
    return f'<g transform="translate({x},{y}) scale({-k if flip else k},{k})">{s}</g>'


def bolt(x, y, k=1.0):
    return place(shape("M0,0 L40,0 L18,70 L52,70 L-6,190 L10,96 L-20,96Z", LIME, 4), x, y, k)


def wind(x, y, s=1.0, seed=0):
    """دوّامة ريح بفم يضحك."""
    out = line(f"M0,0 C60,-50 140,-10 120,40 C100,80 40,60 60,20 C70,0 100,10 96,30", 5, CREAM)
    out += line("M108,36 q8,8 16,0", 2.4)
    return place(out, x, y, s)


# ---------------------------------------------------------- ١) ورقة الشخصيات
SK.REPORT.clear()
sheet = f'<rect width="{W}" height="{H}" fill="{CREAM}"/>'
for i in range(4):
    sheet += line(f"M{40+i*470},960 h400", 2, SAGE)
scared = Pose(shiver=1, lid=0.0, pupil=0.12, look=(-0.6, 0), wingL=(-50, -40), wingR=(44, -30), beak=0.3, tilt=-6)
cling = Pose(dy=-10, tilt=14, look=(0.2, -0.8), lid=0.1, wingR=(64, -40), wingL=(-62, -156), ankles=[(-30, -20), (14, -14)], beak=0.6)
draw = Pose(soot=0.6, look=(0.9, 0.2), lid=0.45, wingR=(74, -56), coal=True, tilt=8)
brave = Pose(soot=1.0, look=(1, -0.3), lid=0.35, pupil=0.25, wingR=(72, -70), wingL=(-60, -150), dy=-6)
for i, p in enumerate((scared, cling, draw, brave)):
    sheet += place(draw_naqnaq(p, t=0.37 * i), 240 + i * 470, 960, 2.4)
sheet += place(draw_acorn(20), 1800, 940, 1.6)
open(f"{S}/sheet_bird.svg", "w").write(svg(sheet))

sheet2 = f'<rect width="{W}" height="{H}" fill="{CREAM}"/>' + line("M40,1020 h1840", 2, SAGE)
sheet2 += place(draw_tree(Pose(ankles=[(-80, -6), (60, -40)], look=(0.8, 0.2)), seed=1, col=SAGE), 340, 1020, 1.5)
sheet2 += place(draw_tree(Pose(ankles=[(-30, -50), (90, -6)], look=(-0.6, 0.4), lid=0.2), seed=2, col=LIME), 900, 1020, 1.3, flip=True)
sheet2 += place(draw_cloudcat(Pose(meow=0.0), seed=1), 1450, 260, 1.6)
sheet2 += place(draw_cloudcat(Pose(meow=1.0, lid=0.2, look=(0.4, 0.8)), seed=4, col="#A9A3C0"), 1500, 640, 1.6)
open(f"{S}/sheet_world.svg", "w").write(svg(sheet2))

# ---------------------------------------------------------- ٢) الغابة في الليلة العاصفة
rnd = random.Random(3)
sc = f'<rect width="{W}" height="{H}" fill="{NIGHT}"/>'
for k in range(7):                                                   # تلال الوادي
    sc += shape(blob(rnd.randint(0, W), 1080, rnd.randint(300, 500), rnd.randint(160, 260), seed=k, amp=0.08), STORM, 0)
sc += place(draw_cloudcat(Pose(meow=1.0, lid=0.25), seed=2, col="#8A83A6"), 1290, 150, 1.15)
sc += place(draw_cloudcat(Pose(meow=0.2, look=(-0.5, 0.6)), seed=5, col="#6F6890"), 1780, 120, 1.0, flip=True)
sc += bolt(1090, 330, 0.9)
sc += wind(1180, 420, 1.2) + wind(200, 520, 0.9)
sc += shape(f"M0,880 Q480,840 960,890 T1920,870 L1920,1080 L0,1080Z", SAGE, 4)
sc += place(draw_tree(Pose(ankles=[(-90, -6), (50, -60)], look=(0.6, 0.3)), seed=3, col="#5E7A64"), 1500, 900, 1.2, flip=True)
sc += place(draw_tree(Pose(ankles=[(-50, -6), (50, -6)], branch=(300, -420), look=(0.9, 0.6), lid=0.4), seed=1, col=SAGE), 520, 900, 1.3)
# العش على الغصن ونقنق فيه
nest = shape(blob(0, 0, 70, 26, seed=9, amp=0.08), "#9B6B4C", 3.5) + line("M-60,-4 q30,10 60,0 q30,-10 56,2 M-50,8 q40,8 90,-2", 1.4)
sc += place(draw_naqnaq(scared, t=0.1), 520 + 300 * 1.3 - 10, 900 - 420 * 1.3 - 8, 1.5) + place(nest, 520 + 300 * 1.3, 900 - 420 * 1.3 + 6, 1.4)
sc += place(draw_acorn(-30), 1000, 880, 1.4)
open(f"{S}/scene_storm.svg", "w").write(svg(sc))

# ---------------------------------------------------------- ٣) الصخرة: الرسم يكتمل ثم يحيا
rk = f'<rect width="{W}" height="{H}" fill="{STORM}"/>' + wind(1500, 200, 1.4, 1) + wind(160, 160, 1.0)
rk += place(draw_rock({"branch": 1, "leaf": 1, "nest": 0.7}), 700, 900, 2.0)
rk += place(shape("M0,0 Q20,-60 6,-120 Q-10,-60 0,0Z", CREAM, 3), 700 - 40 * 2, 900 - 170 * 2, 1.0)    # الريشة العالقة
rk += place(draw_naqnaq(draw, t=0.2), 1080, 760, 1.8)
# النسخة الحيّة: الغصن يخرج من الصخرة كذراع ملتوية ويلتفّ حول نقنق
SK.CONTEXT["who"] = "الغصن الحيّ"
alive = place(draw_rock({"branch": 1, "leaf": 1, "nest": 0}, alive=1), 0, 0, 1.0)
arm_d = "M-220,-40 C-420,-160 40,-200 -120,-330 C-260,-440 60,-520 120,-420"
alive += line(arm_d, 40, INK) + line(arm_d, 28, "#7A5C4A") + line("M-200,-70 q-30,-20 -10,-50 M-150,-250 q20,-20 50,-10", 2)
for (x, y, a) in ((-300, -150, -30), (-60, -260, 20), (-200, -400, -40)):
    alive += place(shape(blob(0, 0, 26, 14, seed=x, amp=0.1), LIME, 3), x, y, 1.0)
e = (120, -420)
alive += shape(blob(e[0] + 10, e[1] + 6, 70, 26, seed=2, amp=0.08), "#9B6B4C", 3.5)
alive += line(f"M{e[0]-50},{e[1]-6} C{e[0]-90},{e[1]+60} {e[0]+110},{e[1]+70} {e[0]+70},{e[1]-6}", 12, "#7A5C4A")
alive += place(draw_naqnaq(brave, t=0.5), e[0] + 10, e[1] + 4, 1.0)
rk2 = f'<rect width="{W}" height="{H}" fill="#F4C9A8"/>' + place(alive, 900, 1000, 1.6)
open(f"{S}/scene_rock.svg", "w").write(svg(rk))
open(f"{S}/scene_alive.svg", "w").write(svg(rk2))

ok = SK.report("نقنق")
names = ["sheet_bird", "sheet_world", "scene_storm", "scene_rock", "scene_alive"]
json.dump([{"svg": f"{S}/{n}.svg", "png": f"{S}/{n}.png", "w": W, "h": H} for n in names], open(f"{S}/m.json", "w"))
subprocess.run(["node", "/home/user/mirai-sanad-series/ads/characters/2d/render_svgs.js", f"{S}/m.json"], check=True)
print("ok" if ok else "ERR")
