"""معاينة «البئر الذي لا يعكس الوجوه»: لقطات مفتاحية + الشخصيات الجديدة للموافقة."""
import os, json, subprocess, math
from elements import *

S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/bir"
os.makedirs(S, exist_ok=True)
svg = lambda b: f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{b}</svg>'
SK.REPORT.clear()
sc = {}


def bird(x, pose, k=1.0, flip=False, y=GROUND + 6, inky=False):
    s = place(draw_bird(pose, 0.4), x, y, k, flip)
    if inky:
        hx, hy = LAST["bird_hand"]
        s += ink_drip(x + (-hx if flip else hx) * k, y + hy * k - 4, 24, 7, 0.3)
    return s


# ١) منتصف الليل: الساعة 12، لطخة حبر جديدة على حافة البئر، ورصّوص وغُصين يراقبان من خلف برميل
b = village_bg(0.2, hour=12.0, lit=0.0)
b += well(0.2, stain=1.0)
b += shape("M260,906 L250,760 Q330,740 410,760 L400,906Z", "#6A4A36", 4) + line("M252,800 h156 M256,860 h148", 3, "#4A3426")
b += place(draw_twig(Pose(leaves=0.2, look=(1, 0), lid=0.1, armL=(-80, -190), armR=(70, -200)), 0.3), 230, GROUND + 6, 0.75)
b += bird(470, Pose(crest=1.0, brow=1, mouth="none", look=(1, 0.2), pupil=0.15, armR=(104, -70), pencil=-30))
sc["s1"] = b

# ٢) البئر لا يعكس الوجوه: رصّوص ينظر في الماء فلا يرى إلا القمر
b = village_bg(0.4, hour=12.1, lit=0.0)
b += well(0.4, stain=1.0)
b += bird(700, Pose(crest=0.8, brow=1, mouth="none", look=(1, 1), pupil=0.15, tilt=18, armR=(100, -60), pencil=-20))
b += place(draw_twig(Pose(leaves=0.3, look=(1, 0.3), lid=0.2), 0.3), 430, GROUND + 6, 0.75)
sc["s2"] = b

# ٣) تحت البئر: قاعة الوجوه الممحوّة، والمخلوق الورقي بعيني رصّوص وريشة زرقاء
b = stairs_hall(0.5)
b += place(paper_creature(0.5, ink=1.0, look=(-1, 0.2), arms=0.2), 1450, GROUND + 6, 1.15)
b += bird(780, Pose(crest=1.0, brow=1, mouth="grit", look=(1, 0), pupil=0.12, armR=(104, -70), pencil=-30))
b += place(draw_twig(Pose(leaves=0.0, look=(1, 0), lid=0.0, pupil=0.16, armL=(-80, -200), armR=(70, -200)), 0.5), 520, GROUND + 6, 0.75)
sc["s3"] = b

# ٤) أهل القرية الشمعيّون بأوعيتهم الفارغة، والكبير يفتح السجلّ ويمحو وجهاً بالممحاة
b = stairs_hall(0.7)
for i, x in enumerate((250, 400, 1520, 1680)):
    b += place(candle_folk(i, 0.6), x, GROUND + 6, 0.9)
b += place(elder(0.6, erase=0.6), 960, GROUND + 6, 1.05)
b += bird(640, Pose(crest=0.9, brow=1, mouth="none", look=(1, 0.1), pupil=0.14, armR=(104, -70), pencil=-30), k=0.9)
b += place(draw_twig(Pose(leaves=0.1, look=(-1, 0), lid=0.3, brow=-1), 0.6), 1290, GROUND + 6, 0.7)
sc["s4"] = b

# ٥) الساحة: المخلوق يصفّر ألحان أسماء الممحوّين، فتعود وجوههم على الجدران بالحبر ويتذكّر الأهالي
b = village_bg(0.9, hour=12.3, lit=1.0, portraits=1.6)
b += well(0.9, stain=1.0, x=1300)
b += drawn_door(1.0, 1300, GROUND - 130, glow=0.4).replace("<g transform", '<g opacity="0.9" transform', 1)
b += place(paper_creature(0.9, ink=0.6, look=(0, -0.3), arms=1.0, mouth=1.0), 960, GROUND + 6, 1.0)
b += tune_notes(1010, 420, 1.2, CREAM, 3, 0.9)
for i, x in enumerate((160, 300, 1560, 1700, 1840)):
    b += place(candle_folk(i, 0.9, bowl=False, sad=1.0, look=(1 if x < 960 else -1, 0)), x, GROUND + 6, 0.85)
b += bird(560, Pose(crest=0.6, brow=1, mouth="none", look=(1, -0.3), pupil=0.18, armR=(104, -70), pencil=-30), k=0.85)
b += place(draw_twig(Pose(leaves=0.3, look=(1, -0.2), lid=0.2), 0.9), 430, GROUND + 6, 0.65)
sc["s5"] = b

# ٦) الفجر عند حافة الغابة: رصّوص ينظر إلى يده الملطّخة بالحبر، ولا يجيب
b = place(dawn_forest(1.0, moon=False), 0, 0)
b += bird(820, Pose(crest=0.3, brow=1, mouth="none", look=(1, 0.8), pupil=0.24, armR=(110, -96), pencil=-130, pencil_in="L"), k=1.2, inky=True)
b += place(draw_twig(Pose(leaves=0.4, look=(-1, 0.1), lid=0.3, armL=(-70, -180)), 1.0), 1220, GROUND + 6, 0.85)
sc["s6"] = b

# ٧) الكبير وحده (للموافقة)
b = stairs_hall(0.7)
b += place(elder(0.6, erase=0.0), 700, GROUND + 6, 1.6)
b += place(elder(1.6, erase=0.7), 1300, GROUND + 6, 1.6)
sc["elder"] = b

for n, b in sc.items():
    open(f"{S}/{n}.svg", "w").write(svg(b))
ok = SK.report("المعاينة")
json.dump([{"svg": f"{S}/{n}.svg", "png": f"{S}/{n}.png", "w": W, "h": H} for n in sc], open(f"{S}/m.json", "w"))
subprocess.run(["node", "/home/user/mirai-sanad-series/ads/characters/2d/render_svgs.js", f"{S}/m.json"], check=True, stdout=subprocess.DEVNULL)
from PIL import Image
ims = [Image.open(f"{S}/{n}.png").resize((960, 540)) for n in sc]
o = Image.new("RGB", (1920, 540 * ((len(ims) + 1) // 2)))
for i, im in enumerate(ims):
    o.paste(im, ((i % 2) * 960, (i // 2) * 540))
o.save(f"{S}/sheet.png")
print("ok" if ok else "ERR")
