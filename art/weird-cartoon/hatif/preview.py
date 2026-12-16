import json, subprocess, math, sys
sys.path.insert(0, ".")
from people import *
from people import P as Pose
import city as C

S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/hatif"
import os; os.makedirs(S, exist_ok=True)
W, H = 1920, 1080


def svg(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{body}</svg>'


# ١) لوحة الشخصيتين: وقوف، مع الهاتف، توتّر، ارتياح + وجوه
b = C.defs() + f'<rect width="{W}" height="{H}" fill="{C.BG}"/>' + C.L(f"M0,960 L{W},960", 3)
R0 = dict()
poses_R = [
    dict(face="neutral", hands=[(-34, -250), (40, -250)]),
    dict(face="worried", phone="near", screen=0.0, dead=True, hands=[(-30, -250), (84, -380)], look=(0.4, 0.9), nod=12),
    dict(face="stress", phone="near", hands=[(-20, -250), (76, -400)], nod=16, look=(0.2, 1)),
    dict(face="sad_smile", hands=[(-34, -250), (40, -250)], look=(0.6, -0.4)),
]
poses_G = [
    dict(face="neutral", hands=[(30, -360), (36, -240)]),
    dict(face="worried", hands=[(30, -360), (80, -370)], phone="near", screen=0.9, look=(0.3, 0.8), nod=10),
    dict(face="talk", talk=0.6, hands=[(30, -360), (90, -330)], look=(0.8, 0)),
    dict(face="smile", hands=[(30, -360), (36, -240)], look=(0.6, -0.3)),
]
for i, ps in enumerate(poses_R):
    b += place(draw("R", Pose(ps)), 130 + i * 220, 960, 1.4)
for i, ps in enumerate(poses_G):
    b += place(draw("G", Pose(ps)), 1040 + i * 225, 960, 1.4)
for x, t_ in ((560, "رصّوص"), (1420, "غُصين")):
    b += f'<text x="{x}" y="1030" font-family="DejaVu Sans" font-weight="bold" font-size="40" fill="#F3F2EE" text-anchor="middle">{t_}</text>'
open(f"{S}/p1.svg", "w").write(svg(b))

# ٢) الشقة: رصّوص يستيقظ والهاتف يتوقّف
b = C.apartment(0, 0.3) + place(draw("R", Pose(face="stress", phone="near", dead=True, hands=[(-30, -250), (84, -390)], nod=12, look=(0.3, 1))), 900, 960, 1.0)
b += C.finish() + subtitle("…لا. ليس اليوم.")
open(f"{S}/p2.svg", "w").write(svg(b))

# ٣) الشارع: يمشيان
b = C.street(2.0)
b += place(draw("G", Pose(walk(300, "G"), face="neutral", look=(0.6, 0))), 760, 920, 1.0)
b += place(draw("R", Pose(walk(320, "R"), face="tired", phone="near", hands=[(-40, -250), (84, -380)], look=(0.4, 0.9), nod=8)), 1060, 930, 1.0)
b += C.finish()
open(f"{S}/p3.svg", "w").write(svg(b))

# ٤) الحافلة واللوحة الإعلانية
b = C.bus(1.0) + C.ad_board(1380, 70 + 0, ["المقابلة: 10:30", "مبنى الواحة — الطابق 7"])
b += place(draw("R", Pose(face="worried", phone="near", hands=[(-20, -300), (84, -400)], dead=True, look=(0.4, 0.9), nod=10)), 820, 960, 1.05)
b += C.finish() + subtitle("…ردّ. أرجوك ردّ.")
open(f"{S}/p4.svg", "w").write(svg(b))

man = [{"svg": f"{S}/p{i}.svg", "png": f"{S}/p{i}.png", "w": W, "h": H} for i in (1, 2, 3, 4)]
json.dump(man, open(f"{S}/p.json", "w"))
subprocess.run(["node", "/home/user/mirai-sanad-series/ads/characters/2d/render_svgs.js", f"{S}/p.json"], check=True, stdout=subprocess.DEVNULL)
SK.report("معاينة")
