"""معاينة «آخر غصن»: لقطات مفتاحية للموافقة."""
import os, json, subprocess
from elements import *

S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/ghusn"
os.makedirs(S, exist_ok=True)
svg = lambda b: f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{b}</svg>'
SK.REPORT.clear()
GY = GROUND + 6
sc = {}

# ١) البرد والجوع: رصّوص يرتجف، وغُصين يجرّ ساقاً متعبة فوق الثلج
b = winter_forest(0.3)
b += footprints(200, 640, GY + 4, 9)
b += place(draw_twig(Pose(leaves=0.2, look=(1, 0.2), lid=0.45, tilt=-6, ankles=[(-34, -40), (14, -34)], armL=(-70, -170)), 0.3), 640, GY, 0.85)
b += place(draw_bird(Pose(crest=0.2, brow=1, mouth="grit", look=(1, 0.1), lid=0.2, pupil=0.2, armR=(100, -70), pencil=-40, dy=4), 0.3), 960, GY, 1.0)
sc["s1"] = b

# ٢) الحبّة الحمراء الوحيدة داخل المصيدة
b = winter_forest(0.6, seed=7)
b += trap(0.0, 1300, GY + 6, 1.0, t=0.6)
b += place(draw_bird(Pose(crest=0.9, brow=1, mouth="none", look=(1, -0.6), pupil=0.15, armR=(100, -70), pencil=-40), 0.6), 820, GY, 1.0)
b += place(draw_twig(Pose(leaves=0.4, look=(1, -0.4), lid=0.2), 0.6), 560, GY, 0.85)
sc["s2"] = b

# ٣) المصيدة تنغلق على ساق غُصين؛ الحبر النيلي يسيل، ورصّوص يضرب الحديد بقلمه
b = winter_forest(1.0, dusk=0.2, seed=7)
tx = 1180
b += place(draw_twig(Pose(leaves=0.0, look=(-1, 0.1), lid=0.0, pupil=0.12, brow=-1, tilt=-18, dy=60,
                          ankles=[(-70, -30), (60, -40)], armL=(-70, -170), armR=(66, -170)), 1.0), tx, GY, 0.85, flip=True)
b += trap(1.0, tx - 60 * 0.85, GY + 4, 0.85, bait=True, bars=False, t=1.0)
b += shape(blob(tx - 40, GY + 14, 80, 14, seed=2, amp=.2), INKC, 0) + ink_drip(tx - 62, GY - 34, 40, 11)
b += place(draw_bird(Pose(crest=1.0, brow=-1, mouth="grit", look=(1, 0.6), pupil=0.13, armR=(110, -30), pencil=40), 1.0), 960, GY, 1.0)
sc["s3"] = b

# ٤) الغسق: غُصين يرفع حجراً حاداً ويشير لرصّوص أن يبتعد، ورصّوص يهزّ رأسه رافضاً
b = winter_forest(1.4, dusk=0.8, seed=7)
b += place(draw_twig(Pose(leaves=0.1, look=(-1, -0.1), lid=0.3, tilt=-8, dy=40, ankles=[(-60, -40), (60, -40)],
                          armL=(-80, -220), armR=(60, -150)), 1.4), tx, GY, 0.85, flip=True)
b += sharp_stone(tx - 40, GY - 140, -20, 0.9)
b += trap(1.0, tx - 60 * 0.85, GY + 4, 0.85, bars=False)
b += place(draw_bird(Pose(crest=0.8, brow=1, mouth="open", look=(1, 0), pupil=0.24, tilt=-8, armR=(100, -70), pencil=-40), 1.4), 760, GY, 1.0)
sc["s4"] = b

# ٥) تجويف الشجرة ليلاً: غُصين بساق مضمّدة بوشاح رصّوص، والحبّة مقسومة نصفين بينهما
b = winter_forest(2.0, dusk=1.0, seed=9, snow=0.6)
b += place(hollow_tree(0, 0), 960, GY, 1.35)
b += f'<circle cx="960" cy="{GY - 120}" r="220" fill="{BERRY}" opacity="0.08"/>'
b += place(draw_twig(Pose(leaves=0.0, look=(1, 0.3), lid=0.6, stump="wrap", tilt=-6, armR=(76, -164), armL=(-70, -160)), 2.0), 820, GY - 10, 0.85)
b += place(draw_bird(Pose(crest=0.3, brow=1, mouth="none", look=(-1, 0.4), pupil=0.22, scarf=False, armR=(110, -84), pencil=-130, pencil_in="L"), 2.0), 1150, GY - 10, 0.95, flip=True)
b += berry(975, GY - 90, 20, half="L") + berry(1005, GY - 90, 20, half="R")
sc["s5"] = b

# ٦) الصباح: القبر الصغير، والحبّة فوقه، وغصن أخضر يخرج بورقتَي غُصين وطرف الوشاح
b = winter_forest(3.0, morning=1.0, seed=11, snow=0.4)
b += mound(760, GY + 10)
b += place(sprout(1.0, 0, 0, 3.0), 760, GY - 64, 1.6)
b += berry(800, GY - 72, 14)
b += place(draw_bird(Pose(crest=0.3, brow=1, mouth="none", look=(-1, 0.3), pupil=0.24, lid=0.2, scarf=False, pencil=-130, pencil_in="L"), 3.0), 1260, GY, 0.95, flip=True)
sc["s6"] = b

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
