"""ورقة الشخصيات الثابتة: بخبخ وشرشور — وضعيات، ومقياس المشاعر (البخار والشعلة)، ولقطة الثنائي."""
import os, json, subprocess
from chars import *

S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/duo"
os.makedirs(S, exist_ok=True)
W, H = 1920, 1080


def svg(b, w=W, h=H):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{b}</svg>'


def place(s, x, y, k=1.0, flip=False):
    return f'<g transform="translate({x},{y}) scale({-k if flip else k},{k})">{s}</g>'


SK.REPORT.clear()
# ١) بخبخ: هادئ، يمشي، يحمل كوبه، غاضب يصفّر، مفاجأة
bk = [Pose(steam=0.2, lid=0.55),
      Pose(steam=0.3, ankles=[(-40, -14), (30, -6)], tilt=-6, look=(1, 0), armL=(-100, -60), armR=(100, -70)),
      Pose(steam=0.25, cup=True, armR=(100, -96), lid=0.6, mouth="smile", look=(0.6, -0.4)),
      Pose(steam=1.0, lid_up=1.0, lid=0.0, pupil=0.12, mouth="o", armL=(-104, -110), armR=(104, -112), dy=-6)]
sheet = f'<rect width="{W}" height="{H}" fill="{CREAM}"/>'
for i, p in enumerate(bk):
    sheet += line(f"M{40 + i * 470},950 h400", 2, SAGE)
    sheet += place(draw_bukhbukh(p, t=0.3 + i), 220 + i * 470, 950, 2.2)
open(f"{S}/bukhbukh.svg", "w").write(svg(sheet))

# ٢) شرشور: هادئ، يمشي، متحمّس (شعلة كبيرة)، خائف (شعلة صغيرة/دخان)
sh = [Pose(flame=0.35),
      Pose(flame=0.5, ankles=[(-50, -26), (40, -6)], tilt=6, look=(1, 0), armL=(-70, -190), armR=(80, -170)),
      Pose(flame=1.0, mouth="grin", lid=0.1, armL=(-50, -320), armR=(56, -318), dy=-10, ankles=[(-20, -24), (26, -16)]),
      Pose(flame=0.0, mouth="o", lid=0.0, pupil=0.1, look=(-0.8, 0.4), armL=(-30, -170), armR=(34, -170), dy=14, tilt=-6)]
sheet2 = f'<rect width="{W}" height="{H}" fill="{CREAM}"/>'
for i, p in enumerate(sh):
    sheet2 += line(f"M{40 + i * 470},1000 h400", 2, SAGE)
    sheet2 += place(draw_sharshour(p, t=0.2 + i), 240 + i * 470, 1000, 1.9)
open(f"{S}/sharshour.svg", "w").write(svg(sheet2))

# ٣) مقياس المشاعر: البخار والشعلة من 0 إلى 1
sc = f'<rect width="{W}" height="{H}" fill="{CREAM}"/>'
for i, k in enumerate((0.0, 0.25, 0.5, 0.75, 1.0)):
    x = 220 + i * 370
    sc += place(steam(0, 0, k, t=0.4), x - 60, 420, 1.6)
    sc += place(flame(0, 0, k, t=0.4), x, 900, 1.6)
    sc += shape(blob(x, 920, 34 * 1.0, 20, seed=i, amp=0.05), PINK, 3)
open(f"{S}/emotions.svg", "w").write(svg(sc))

# ٤) لقطة الثنائي: شرشور يسخّن كوب بخبخ بشعلته (طولهما الثابت)
duo = f'<rect width="{W}" height="{H}" fill="#2B2540"/>'
import random
_r = random.Random(5)
for i in range(40):
    x, y = _r.randint(0, W), _r.randint(0, 520)
    duo += f'<circle cx="{x}" cy="{y}" r="3" fill="{CREAM}" opacity="0.7"/>'
duo += shape("M0,880 Q480,840 960,890 T1920,870 L1920,1080 L0,1080Z", SAGE, 4)
duo += place(draw_bukhbukh(Pose(steam=0.5, cup=True, armR=(104, -96), lid=0.4, mouth="smile", look=(1, -0.5)), t=1.1), 660, 900, 2.3)
duo += place(draw_sharshour(Pose(flame=0.75, mouth="grin", lid=0.3, look=(-1, 0.5), armL=(-80, -210), armR=(40, -160), tilt=-12), t=1.3), 1330, 900, 1.8)
open(f"{S}/duo.svg", "w").write(svg(duo))

ok = SK.report("الثنائي")
names = ["bukhbukh", "sharshour", "emotions", "duo"]
json.dump([{"svg": f"{S}/{n}.svg", "png": f"{S}/{n}.png", "w": W, "h": H} for n in names], open(f"{S}/m.json", "w"))
subprocess.run(["node", "/home/user/mirai-sanad-series/ads/characters/2d/render_svgs.js", f"{S}/m.json"], check=True, stdout=subprocess.DEVNULL)
print("ok" if ok else "ERR")
