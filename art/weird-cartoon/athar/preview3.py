"""معاينة الترتيب الجديد لـ«أثر الدم»: هدف الرحلة = فانوس فارغ يملآنه بزهرة البرج المتوهجة."""
import os, json, subprocess, math
import render as R
from render import *

S = R.S
sc = {}
svg = lambda b, vb="0 0 1920 1080": f'<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="{vb}">{SHADOW_DEFS}{b}</svg>'
SK.REPORT.clear()


def hold_lantern(x, y, k, lit, t, up=False):
    hx, hy = LAST["twig_handR_w"]
    return lantern(hx, hy, 0.9 * k / 0.8, lit, t)


# ١) الخطّاف: اقتراب من الجذع والعينان داخله
b = ash_world(1.0) + hollow_log(1000, GY - 10, 1.6, eyes=1.0, t=1.0) + ash_fall(1.0, 60)
sc["1"] = (b, "500 650 400 225")

# ٢) الغابة: يجلسان بجانب الجذع، العينان خلفهما، البرج بعيداً خلف الهاوية والزهرة تتوهج، غُصين يرفع الفانوس الفارغ نحوه
b = ash_world(4.0)
b += shape(f"M1330,{FY - 20} C1500,700 1800,690 1920,700 L1920,{H} L1330,{H}Z", "#2B2338", 4)
b += bell_tower(1650, 720, 0.4, 4.0)
b += f'<circle cx="{1650 + 64}" cy="{720 - 133}" r="60" fill="{GLOW}" opacity="0.18"/>'
b += hollow_log(560, GY - 10, 1.1, eyes=0.8, t=4.0)
b += B(800, P(crest=0.4, brow=1, mouth="none", look=(1, -0.5), pupil=0.18, dy=0, **STD), 4.0)
b += G(1090, P(leaves=0.8, look=(1, -0.6), pupil=0.16, dy=46, ankles=[(-60, -30), (40, -30)], armL=(-60, -150), armR=(70, -330)), 4.0)
b += hold_lantern(0, 0, TK, 0.0, 4.0)
b += ash_fall(4.0, 70)
sc["2"] = (b, "0 0 1920 1080")

# ٣) الجسر: يعبرانه بحذر نحو البرج، وعينان خضراوان في ظلام الضفة الخلفية
t = 15.0
b = ash_world(t, ground=False) + chasm(620, 1300, BY) + bell_tower(1720, BY + 6, 0.6, t) + bridge(620, 1300, BY, t)
b += wolf(120, BY - 120, 0.5, False, t, eyes_only=True, glow=0.8)
b += B(720, P(bird_walk(1, 0.4), crest=0.8, brow=1, mouth="grit", look=(1, 0.5), pupil=0.16, **STD), t, y=bridge_y(720, t), k=0.85)
b += G(880, P(twig_walk(2, 0.4), leaves=0.6, brow=1, look=(1, 0.4), pupil=0.16, armL=(-70, -170), armR=(60, -150)), t, y=bridge_y(880, t))
b += hold_lantern(0, 0, TK, 0.0, t)
b += ash_fall(t, 60)
sc["3"] = (b, "0 0 1920 1080")

# ٤) البرج: رصّوص يقطف الزهرة من الرف ويُخدش جناحه، وغُصين يرفع الفانوس تحته
t = 24.0
b = ash_world(t) + bell_tower(900, GY - 20, 1.3, t, glow_flower=0.0)
b += B(1060, P(crest=1.0, brow=1, mouth="open", look=(-1, 0.6), pupil=0.12, armR=(96, -116), pencil=-130, pencil_in="L", wing_cut=1.0), t, y=500, k=0.62)
hx, hy = LAST["bird_hand_w"]
b += glow_seed(hx, hy - 6, 0.9, t)
b += blood_drop(1050, 640, 1.1, fall=True)
b += G(1200, P(leaves=1.0, look=(-1, -0.9), pupil=0.14, armL=(-60, -170), armR=(40, -330)), t, k=0.66)
b += hold_lantern(0, 0, 0.66, 0.0, t)
sc["4"] = (b, "600 300 900 506")

# ٥) الفانوس يضيء (تحقّق الهدف)… والذئب يعبر الجسر خلفهما فينهار الجسر وراءه ويشمّ القطرة
t = 31.0
b = ash_world(t, ground=False) + chasm(620, 1300, BY) + bell_tower(1720, BY + 6, 0.6, t, glow_flower=0.0)
b += bridge(620, 1300, BY, t, broken=0.7, gap=(0.0, 0.75))
b += blood_drop(1500, BY + 8, 1.1)
b += wolf(1330, BY, 0.85, False, t, sniff=1.0, crouch=0.3)
b += G(1760, P(leaves=1.0, brow=1, look=(-1, 0), pupil=0.1, armL=(-80, -220), armR=(60, -150)), t, y=BY, k=0.6, flip=True)
b += hold_lantern(0, 0, 0.6, 1.0, t)
b += B(1620, P(crest=1.0, brow=1, mouth="open", look=(-1, 0), pupil=0.1, armR=(96, -116), armL=(-110, -170), pencil=-40, wing_cut=1.0), t, y=BY, k=0.55, flip=True)
sc["5"] = (b, "880 380 1040 585")

# ٦) العلاج: الفانوس بالزهرة المتوهجة يضيء التجويف في الليالي الثلاث
b = R.scene_hollow(106.0)
b += lantern(1010, 780, 1.2, 1.0, 106.0)
sc["6"] = (b, "0 0 1920 1080")

# ٧) النهاية: يقف رصّوص متّكئاً، ويمشيان والفانوس المضيء في يد غُصين
t = 118.0
b = ash_world(t) + f'<ellipse cx="1500" cy="300" rx="700" ry="400" fill="#E8C47A" opacity="0.1"/>'
b += B(900, P(bird_walk(1, 0.4), crest=0.6, brow=1, mouth="none", look=(1, -0.3), lid=0.3, pupil=0.2, tilt=4, armL=(-60, -170), wounds=0.15, wing_cut=1.0, **STD), t)
b += bandage(838, FY - 140, 0.8, -40)
b += G(1080, P(twig_walk(2, 0.4), leaves=0.9, look=(-1, 0.3), lid=0.2, pupil=0.2, armL=(-80, -190), armR=(60, -150)), t)
b += hold_lantern(0, 0, TK, 1.0, t)
b += hollow_log(240, GY - 50, 0.9, eyes=0.6, t=t, flip=True)
sc["7"] = (b, "0 0 1920 1080")

for n, (b, vb) in sc.items():
    open(f"{S}/p3_{n}.svg", "w").write(svg(b, vb))
SK.report("معاينة الترتيب الجديد")
json.dump([{"svg": f"{S}/p3_{n}.svg", "png": f"{S}/p3_{n}.png", "w": 1920, "h": 1080} for n in sc], open(f"{S}/p3.json", "w"))
subprocess.run(["node", "/home/user/mirai-sanad-series/ads/characters/2d/render_svgs.js", f"{S}/p3.json"], check=True, stdout=subprocess.DEVNULL)
from PIL import Image
ims = [Image.open(f"{S}/p3_{n}.png").resize((960, 540)) for n in sc]
o = Image.new("RGB", (1920, 540 * 4), "#111")
for i, im in enumerate(ims):
    o.paste(im, ((i % 2) * 960, (i // 2) * 540))
o.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "preview-story.png"))
