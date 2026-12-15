"""معاينة «آخر قطعة خشب»: ست لقطات مفتاحية للموافقة."""
import os, json, subprocess
from elements import *

S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/khashab"
os.makedirs(S, exist_ok=True)
svg = lambda b: f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{b}</svg>'
SK.REPORT.clear()
GY = GROUND + 6
TK = 0.85
sc = {}
B = lambda p, x, y=GY, k=1.0, flip=False, t=0.0: place(draw_bird(p, t), x, y, k, flip)
G = lambda p, x, y=GY, k=TK, flip=False, t=0.0: place(draw_twig(p, t), x, y, k, flip)

# ١) (0–10) الكوخ وسط العاصفة: يصلان مرتجفين إلى الباب
b = dark_world(0.4)
b += cabin_out(1180, GROUND - 30, 1.15, t=0.4)
b += G(Pose(leaves=0.1, look=(1, -0.2), lid=0.3, tilt=-4, armL=(-70, -170), armR=(84, -190)), 820, GROUND - 26)
b += B(Pose(crest=0.2, brow=1, mouth="grit", look=(1, -0.2), lid=0.2, pupil=0.2, armR=(100, -70), pencil=-40, dy=4), 520, GROUND - 26)
b += ash_fall(0.4, 140)
sc["s1"] = b

# ٢) (10–20) المدفأة الباردة: نقنق يفتح بابها، فلفل يطلّ… رماد متجمّد فقط
b = cabin_in(1.2)
b += stove(STOVEX, GY, 1.0, door=1.0, ash=1.0, t=1.2)
b += B(Pose(crest=0.5, brow=1, mouth="none", look=(-1, 0.3), pupil=0.18, armR=(104, -70), pencil=-130, pencil_in="L"), 1310, GY, 1.0, flip=True)
b += G(Pose(leaves=0.3, look=(1, 0.5), lid=0.0, pupil=0.16, armR=(80, -170), armL=(-70, -170), tilt=10), 700, GY)
b += ash_cloud(960, GY - 160, 1.2, 0.45)
sc["s2"] = b

# ٣) (30–40) الكرسي الوحيد ينهار تحتهما، ثم شدّ وجذب على لوح خشب
b = cabin_in(3.3)
b += stove(1560, GY, 1.0, door=0.0, t=3.3)
b += chair(860, GY, 1.0, broken=1.0)
b += plank(860, GY - 120, 0, 240)
b += B(Pose(crest=1.0, brow=-1, mouth="grit", look=(-1, 0), pupil=0.16, tilt=-10, armR=(108, -70), pencil=-130, pencil_in="L"), 1090, GY, 1.0, flip=True)
b += G(Pose(leaves=1.0, brow=-1, look=(1, 0), pupil=0.16, tilt=-12, armR=(90, -160), armL=(-60, -150), ankles=[(-50, -40), (40, -40)]), 640, GY)
sc["s3"] = b

# ٤) (40–60) شعلة صغيرة: يمدّان أيديهما إليها بفرح
b = cabin_in(5.0, warm=0.7)
b += stove(STOVEX, GY, 1.0, door=1.0, fire=0.6, t=5.0, smoke=0.6)
b += B(Pose(crest=0.9, brow=1, mouth="open", look=(-1, 0.4), lid=0.35, pupil=0.2, armR=(112, -84), pencil=-130, pencil_in="L"), 1300, GY, 1.0, flip=True)
b += G(Pose(leaves=1.0, look=(1, 0.4), lid=0.35, pupil=0.22, armR=(94, -186), armL=(-70, -170)), 650, GY)
sc["s4"] = b

# ٥) (100–110) الذروة: الأرضية تشتعل، والثلج يصير بخاراً يدفعهما للخلف
b = cabin_in(10.3, warm=1.0, window=1.0, fire_world=0.5)
b += stove(STOVEX, GY, 1.0, door=1.0, fire=1.0, t=10.3, smoke=1.0)
for i, fx in enumerate((420, 520, 640)):
    b += flame(fx, GY + 2, 1.0 + 0.2 * (i % 2), 10.3 + i)
b += steam(560, GY - 160, 10.3, 1.2)
b += smoke_room(10.3, 0.8)
b += B(Pose(crest=1.0, brow=1, mouth="open", look=(-1, 0), pupil=0.1, tilt=-12, armR=(100, -70), pencil=-130, pencil_in="L"), 1320, GY, 1.0, flip=True)
b += G(Pose(leaves=1.0, brow=1, look=(-1, 0), lid=0.0, pupil=0.1, tilt=10, armR=(60, -300), armL=(-60, -300)), 1640, GY)
sc["s5"] = b

# ٦) (110–120) المفارقة: أمام الكوخ المحترق، مغطّيان بالسخام، والجمرة الأخيرة بينهما
b = dark_world(11.5, fire=0.35)
b += cabin_out(960, GROUND - 60, 1.1, ruin=1.0, t=11.5)
b += shape(f"M0,{GROUND + 30} Q960,{GROUND - 10} 1920,{GROUND + 30} V{H} H0Z", "#3A2C44", 4)
b += G(Pose(leaves=0.3, look=(1, 0.6), lid=0.3, pupil=0.2, dy=46, tilt=-4, ankles=[(-60, -30), (40, -30)], armR=(84, -160), armL=(-70, -170)), 700, 1000, 0.95)
b += soot(700, 1000 - 190, 0.9, 4)
b += B(Pose(crest=0.6, brow=1, mouth="none", look=(-1, 0.6), lid=0.3, pupil=0.22, armR=(112, -60), pencil=-130, pencil_in="L"), 1240, 1000, 1.05, flip=True)
b += soot(1280, 1000 - 60, 0.8, 8)
b += ember(960, 985, 0.7, 11.5, r=24) + frost_flake(960, 930, 1.2)
b += ash_fall(11.5, 120)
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
