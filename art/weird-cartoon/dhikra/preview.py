"""معاينة «المدينة التي تسرق الذكريات»: لقطات مفتاحية + ورقة الشخصيات الجديدة للموافقة."""
import os, json, subprocess, math
from elements import *

S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/dhikra"
os.makedirs(S, exist_ok=True)
svg = lambda b: f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{b}</svg>'
SK.REPORT.clear()
sc = {}

# ١) يستيقظ في غابة الفجر، الورقة على الجذع، ولحنٌ يناديه من بين الأشجار
b = dawn_forest(0.3)
b += shape(f"M1180,{GROUND} C1200,700 1170,300 1200,-10 L1420,-10 C1440,300 1400,700 1440,{GROUND}Z", TREE, 4)
b += place(note(1.0), 1310, 560, 1.15)
b += tune_notes(180, 420, 1.0, DAWN3, 3, 0.4)
b += place(draw_bird(Pose(crest=0.3, lid=0.55, lid2=0.6, look=(1, -0.3), mouth="none", armR=(110, -60), pencil=-20, armL=(-110, -130), tilt=-4), t=0.2), 900, GROUND + 6, 1.2)
b += place(draw_twig(Pose(leaves=0.5, look=(-1, 0), lid=0.2, armL=(-80, -190), armR=(70, -200), ankles=[(-34, -40), (34, -40)]), t=0.3), 1560, GROUND + 6, 0.85)
sc["s1"] = b

# ٢) بوابة المدينة: الحارس يمدّ قارورة فارغة، وأهل المدينة يبتسمون بعيون فارغة
b = city_outside(0.5)
b += place(guard(0.5, arm=0.6, look=(1, 0.3), lid=0.3), 520, GROUND + 6, 1.0)
for i, x in enumerate((1420, 1530, 1640)):
    b += place(townsfolk(i, t=i), x, GROUND + 6, 0.9)
b += place(draw_bird(Pose(crest=0.8, brow=1, mouth="grit", look=(-1, -0.2), pupil=0.18, armR=(104, -70), pencil=-30, armL=(-110, -150)), t=0.5), 1100, GROUND + 6, 1.0, flip=True)
b += place(draw_twig(Pose(leaves=0.2, look=(-1, 0), lid=0.3, brow=-1, armL=(-70, -160), armR=(60, -150)), t=0.6), 1800, GROUND + 6, 0.75)
sc["s2"] = b

# ٣) السوق: قوارير ذكريات، ورصّوص يلمس قارورة الفرخ الذي يرسم بالفحم، وغُصين يدير وجهه
b = city_inside(0.7)
b += shelf(180, 520, ["laugh", "rain", "friend", "empty", "laugh"], 0.7)
b += shelf(1100, 470, ["rain", "friend", "chick", "empty", "laugh"], 1.2)
b += place(townsfolk(1, t=1), 260, GROUND + 6, 0.8) + place(townsfolk(2, t=2), 520, GROUND + 6, 0.8)
b += place(draw_bird(Pose(crest=0.5, brow=1, mouth="none", look=(1, -0.8), pupil=0.2, armR=(96, -120), pencil=-80, armL=(-100, -120), tilt=4), t=0.8), 1220, GROUND + 6, 1.1)
b += place(draw_twig(Pose(leaves=0.1, look=(1, 0.3), lid=0.8, brow=-1, armL=(-60, -230), armR=(60, -150), tilt=-6), t=0.9), 860, GROUND + 6, 0.85, flip=True)
sc["s3"] = b

# ٤) غرفة القلب: رسوم قديمة لهما بتواريخ القمر، وباب ينبض، ورصّوص يرسم باباً ويتردّد
b = heart_room(0.35, squeeze=0.25)
b += drawn_door(0.75, 1500, GROUND)
b += place(draw_bird(Pose(crest=0.9, brow=1, mouth="grit", look=(-1, 0), pupil=0.16, armR=(110, -90), pencil=-60, armL=(-110, -150)), t=0.8), 1300, GROUND + 6, 1.0, flip=True)
b += place(draw_twig(Pose(leaves=0.0, look=(1, 0.2), lid=0.1, pupil=0.22, armL=(-80, -200), armR=(70, -190)), t=0.9), 560, GROUND + 6, 0.8)
sc["s4"] = b

# ٥) النهاية: غُصين يُخرج من حقيبته قارورة فيها ذكرى رصّوص وهو يسلّمه إياها ويقول «انسَني»… والرسم يختفي من الورقة
b = dawn_forest(2.0)
b += place(note(1.0, fade=0.7), 360, 400, 1.0)
b += place(draw_bird(Pose(crest=0.2, brow=1, mouth="none", look=(1, 0.2), pupil=0.3, armR=(104, -80), pencil=-20, armL=(-110, -140)), t=1.0), 820, GROUND + 6, 1.15)
b += place(draw_twig(Pose(leaves=0.6, look=(-1, 0.1), lid=0.3, armL=(-100, -170), armR=(60, -180)), t=1.0), 1300, GROUND + 6, 0.85)
b += place(jar("duo", 1.0, k=0.7), 1220, 760)
sc["s5"] = b

# ٦) ورقة الشخصيات الجديدة: الحارس + أهل المدينة + قوارير الذكريات
b = f'<rect width="{W}" height="{H}" fill="#EFE3C8"/>'
b += place(guard(0.0, arm=0.0, look=(0.6, 0.2), lid=0.3), 330, 980, 1.25)
for i in range(3):
    b += place(townsfolk(i, t=i), 820 + i * 200, 620, 1.2)
for i, kd in enumerate(["laugh", "rain", "friend", "chick", "duo", "empty"]):
    b += place(jar(kd, 0.4), 760 + i * 190, 990, 1.1)
sc["chars"] = b

for n, b in sc.items():
    open(f"{S}/{n}.svg", "w").write(svg(b))
ok = SK.report("المعاينة")
json.dump([{"svg": f"{S}/{n}.svg", "png": f"{S}/{n}.png", "w": W, "h": H} for n in sc], open(f"{S}/m.json", "w"))
subprocess.run(["node", "/home/user/mirai-sanad-series/ads/characters/2d/render_svgs.js", f"{S}/m.json"], check=True, stdout=subprocess.DEVNULL)
print("ok" if ok else "ERR")
