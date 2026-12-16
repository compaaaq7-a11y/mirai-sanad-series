"""معاينة «أثر الدم»: شكل الذئب ولقطات مفتاحية للموافقة قبل التحريك."""
import os, json, subprocess
from elements import *

S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/athar"
os.makedirs(S, exist_ok=True)
svg = lambda b: f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{SHADOW_DEFS}{b}</svg>'
SK.REPORT.clear()
GY = GROUND + 6
TK = 0.85
sc = {}
B = lambda p, x, y=GY, k=1.0, flip=False, t=0.0, rot=0.0: place(draw_bird(p, t), x, y, k, flip, rot)
G = lambda p, x, y=GY, k=TK, flip=False, t=0.0, rot=0.0: place(draw_twig(p, t), x, y, k, flip, rot)

# ١) الذئب (شخصية جديدة) مقارنةً بالبطلين
b = ash_world(0.3)
b += B(Pose(crest=1.0, brow=1, mouth="open", look=(1, -0.3), pupil=0.1, armR=(100, -70), pencil=-40), 300, GY - 30, 1.0)
b += G(Pose(leaves=1.0, brow=1, look=(1, -0.4), pupil=0.1, armL=(-70, -170), armR=(70, -170)), 520, GY - 30)
b += wolf(1240, GY - 30, 1.25, True, 0.3, mouth=0.35, crouch=0.3)
sc["s1"] = b

# ٢) الخطّاف (أول ثانيتين): قطرة دم على الثلج الرمادي… وعينان في جذع مجوّف
b = ash_world(1.0)
b += hollow_log(1350, GY - 10, 1.4, eyes=1.0, t=1.0)
b += blood_drop(700, GY - 6, 2.4) + blood_drop(700, GY - 110, 2.0, fall=True)
b += claw_print(880, GY + 40, 1.3, -10)
b += ash_fall(1.0, 90)
sc["s2"] = b

# ٣) (10–20) البرج: رصّوص على الرف يلتقط الزهرة المتوهجة، ويخدش جناحه فتسقط قطرة عند المدخل
b = ash_world(2.0)
b += bell_tower(900, GY - 20, 1.3, 2.0)
b += B(Pose(crest=0.9, brow=1, mouth="open", look=(1, -0.3), pupil=0.14, armR=(96, -120), pencil=-130, pencil_in="L", wing_cut=1.0), 1060, GY - 20 - 372, 0.62)
b += G(Pose(leaves=0.8, look=(1, -0.8), pupil=0.18, armL=(-60, -150), armR=(70, -220)), 640, GY - 20, 0.72)
b += blood_drop(1120, GY - 200, 1.4, fall=True) + blood_drop(1110, GY - 8, 1.5)
b += ash_fall(2.0, 70)
sc["s3"] = b

# ٤) (30–40) الجسر ينكسر: رصّوص يتدلّى، غُصين يمسك وشاحه من الحافة، والذئب على الضفة الأخرى
b = ash_world(3.4, ground=False)
b += chasm(620, 1300, GY - 160)
b += bridge(620, 1300, GY - 160, 3.4, broken=0.5, gap=(0.0, 0.62))
b += G(Pose(leaves=1.0, brow=-1, look=(1, 0.8), pupil=0.12, tilt=16, dy=40, armL=(96, -120), armR=(104, -110), ankles=[(-80, -36), (20, -36)]), 520, GY - 160, 0.8)
hx, hy = 600, GY - 230
b += line(f"M{hx},{hy} Q{hx + 20},{hy + 60} {hx + 10},{hy + 120}", 18 + OUT, INK) + line(f"M{hx},{hy} Q{hx + 20},{hy + 60} {hx + 10},{hy + 120}", 18, SCARF)
b += B(Pose(crest=1.0, brow=1, mouth="open", look=(-1, -0.7), pupil=0.1, armR=(-30, -180), pencil=-130, pencil_in="L", wing_cut=1.0, wounds=0.3), hx + 20, hy + 290, 0.85, rot=-8)
b += wolf(1560, GY - 160, 0.95, True, 3.4, crouch=0.8, mouth=0.6, head=10)
b += ash_fall(3.4, 70)
sc["s4"] = b

# ٥) (40–60) الهجوم كظلّ على جدار البرج المضاء بالقمر: الذئب يرفعه من الوشاح، ريش وقطرات، وغُصين يزحف إلى القلم
b = ash_world(5.2, ground=False)
b += shape(f"M0,{GY - 10} L0,60 L1920,40 L1920,{GY - 10}Z", "#5E4E80", 4)
for i in range(6):
    b += line(f"M0,{140 + i * 130} L1920,{120 + i * 130}", 2.4, "#4C3E6C")
b += ash_ground(5.2, GY - 30)
sh = wolf(760, GY - 40, 1.45, False, 5.2, mouth=0.3, head=-14)
jx, jy = WOLF_LAST["jaw_w"]
sh += line(f"M{jx},{jy} L{jx + 6},{jy + 60}", 22, INK)
sh += B(Pose(crest=1.0, brow=1, mouth="open", look=(-1, 0.4), pupil=0.1, armR=(60, -170), pencil_in="X", wounds=1.0), jx + 90, jy + 200, 1.2, rot=-14)
b += shadow_of(sh)
for i, (fx, fy, a) in enumerate(((1230, 520, 30), (1340, 420, -40), (1420, 610, 70), (1160, 700, -20))):
    b += feather(fx, fy, a, 1.3)
b += blood_trail([(1120, GY + 10), (1200, GY + 36), (1290, GY + 20), (1380, GY + 46)], 1.5)
b += G(Pose(leaves=0.6, brow=-1, look=(-1, 0.3), pupil=0.14, tilt=-14, dy=40, armL=(-90, -110), armR=(90, -110), ankles=[(-70, -30), (30, -30)]), 1680, GY + 40, 0.9, flip=True)
b += pencil((1460, GY + 50), 200)
sc["s5"] = b

# ٦) (70–80) الجرس: غُصين يتأرجح على الحبل، الجرس يرنّ، الذئب يرتدّ ويفتح فكيه فيسقط رصّوص
b = ash_world(7.4)
b += bell_tower(1380, GY - 20, 1.15, 7.4, swing=16, rope_sway=-2.4, glow_flower=0.0)
for r_ in (130, 210, 300):
    b += f'<circle cx="1380" cy="{GY - 20 - 600}" r="{r_}" fill="none" stroke="{GLOW}" stroke-width="7" opacity="{0.9 - r_ / 420:.2f}"/>'
b += G(Pose(leaves=1.0, brow=-1, look=(1, -0.4), pupil=0.12, armL=(30, -250), armR=(40, -262), ankles=[(-50, -60), (20, -70)]), 1300, GY - 140, 0.8, rot=-24)
b += wolf(520, GY - 10, 1.0, False, 7.4, mouth=1.0, recoil=0.8, head=-24, hurt=0.6)
b += B(Pose(crest=0.3, brow=1, mouth="open", look=(-1, 0.5), lid=0.4, pupil=0.16, armR=(80, -150), pencil_in="X", wounds=1.0, wing_cut=1.0), 920, GY - 160, 0.85, rot=40)
b += feather(880, GY - 330, 20) + feather(960, GY - 400, -30)
sc["s6"] = b

# ٧) (100–110) العلاج: تجويف آمن، طحلب أزرق متوهج على جناحه، غُصين يحرس
b = f'<rect width="{W}" height="{H}" fill="#120C1E"/>'
b += shape("M140,1080 C120,700 300,300 960,280 C1620,300 1800,700 1780,1080Z", "#2A1F38", 6)
b += f'<ellipse cx="900" cy="820" rx="560" ry="260" fill="{MOSS_L}" opacity="0.12"/>'
b += shape("M300,1080 C320,880 620,820 960,820 C1300,820 1600,880 1620,1080Z", "#3A2C48", 4)
b += shape(blob(780, 900, 170, 40, seed=3, amp=0.1), "#5E4E3A", 3)            # فراش من ألياف
b += B(Pose(crest=0.1, brow=1, mouth="none", look=(1, 0.2), lid=0.85, pupil=0.2, armR=(70, -110), pencil=-130, pencil_in="L", wounds=0.5), 760, 900, 1.0)
b += bandage(800, 790, 1.0, -20)
b += glow_moss(560, 950, 1.0) + glow_moss(1080, 960, 0.7)
b += G(Pose(leaves=0.4, brow=1, look=(1, -0.3), lid=0.4, pupil=0.22, dy=46, ankles=[(-60, -30), (40, -30)], armL=(-60, -150), armR=(70, -160)), 1200, 930, 0.95, flip=True)
sc["s7"] = b

# ٨) (110–120) النهاية: ظلّا الصديقين يبتعدان، وعينا الذئب تختفيان بين الجذور خلفهما
b = ash_world(11.6)
b += f'<ellipse cx="1500" cy="300" rx="700" ry="400" fill="#E8C47A" opacity="0.08"/>'
b += hollow_log(240, GY - 50, 0.9, eyes=0.5, t=11.6, flip=True)
b += shadow_of(B(Pose(crest=0.5, look=(1, 0), armR=(100, -70), pencil=-40), 1260, GY - 34, 0.8) + G(Pose(leaves=0.8, look=(-1, 0), armL=(-60, -150), armR=(60, -150)), 1400, GY - 34, 0.7), op=1.0)
b += ash_fall(11.6, 50)
sc["s8"] = b

for n, b in sc.items():
    open(f"{S}/{n}.svg", "w").write(svg(b))
SK.report("المعاينة")
json.dump([{"svg": f"{S}/{n}.svg", "png": f"{S}/{n}.png", "w": W, "h": H} for n in sc], open(f"{S}/m.json", "w"))
subprocess.run(["node", "/home/user/mirai-sanad-series/ads/characters/2d/render_svgs.js", f"{S}/m.json"], check=True, stdout=subprocess.DEVNULL)
from PIL import Image
ims = [Image.open(f"{S}/{n}.png").resize((960, 540)) for n in sc]
o = Image.new("RGB", (1920, 540 * ((len(ims) + 1) // 2)))
for i, im in enumerate(ims):
    o.paste(im, ((i % 2) * 960, (i // 2) * 540))
o.save(f"{S}/sheet.png")
