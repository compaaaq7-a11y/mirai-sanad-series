"""معاينة تعديل: رصّوص لا يستطيع النهوض بعد الإنقاذ؛ غُصين يحمله، ثم علاج طويل عبر ليالٍ."""
import os, json, subprocess
from elements import *

S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/athar"
svg = lambda b: f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{SHADOW_DEFS}{b}</svg>'
SK.REPORT.clear()
GY = GROUND + 6
TK = 0.85
B = lambda p, x, y=GY, k=1.0, flip=False, t=0.0, rot=0.0: place(draw_bird(p, t), x, y, k, flip, rot)
G = lambda p, x, y=GY, k=TK, flip=False, t=0.0, rot=0.0: place(draw_twig(p, t), x, y, k, flip, rot)
limp_bird = lambda x, y, k, rot, w=1.0, lid=0.9: B(Pose(crest=0.0, brow=1, mouth="none", look=(1, 0.3), lid=lid, pupil=0.2, armR=(70, -40), armL=(-70, -40),
                                                 pencil_in="X", wounds=w, wing_cut=1.0, ankles=[(-34, -10), (30, -14)]), x, y, k, rot=rot)
sc = {}

# أ) (80–100) يحمله على ظهره ويهرب، ورصّوص مرتخٍ بلا حراك
b = ash_world(8.6)
b += G(Pose(leaves=1.0, brow=1, look=(1, 0), pupil=0.14, tilt=8, armL=(70, -150), armR=(96, -160),
            ankles=[(-50, -40), (50, -30)]), 860, GY, 0.85)
b += limp_bird(950, GY - 112, 0.72, -84)
b += blood_trail([(700, GY + 20), (600, GY + 30), (480, GY + 18)], 1.1)
b += hollow_log(240, GY - 20, 0.9, eyes=0.8, t=8.6, flip=True)
b += ash_fall(8.6, 60)
sc["a"] = b

# ب) (100–114) العلاج عبر ليالٍ: ممدّد على فراش الألياف، والقمر يتبدّل في فتحة التجويف
for i, (lid, w, moon_x, moss) in enumerate(((0.95, 1.0, 600, 1.0), (0.7, 0.6, 960, 0.7), (0.35, 0.3, 1320, 0.4))):
    b = f'<rect width="{W}" height="{H}" fill="#120C1E"/>'
    b += shape("M700,380 C760,200 1160,200 1220,380Z", "#2A1E44", 3)                 # فتحة التجويف
    b += ash_fall(i * 3.0, 14, area=(700, 200, 520, 180))
    b += f'<circle cx="{moon_x * 0.45 + 500:.0f}" cy="{330 - 60 * math.sin(math.pi * i / 2):.0f}" r="44" fill="{MOON}" opacity="0.9"/>'
    b += shape("M140,1080 C120,700 300,300 960,280 C1620,300 1800,700 1780,1080Z M700,380 C760,200 1160,200 1220,380Z", "#2A1F38", 6).replace("<path", '<path fill-rule="evenodd"', 1)
    b += pencil((1440, 900), -70)
    b += f'<ellipse cx="900" cy="820" rx="560" ry="260" fill="{MOSS_L}" opacity="0.12"/>'
    b += shape("M300,1080 C320,880 620,820 960,820 C1300,820 1600,880 1620,1080Z", "#3A2C48", 4)
    b += shape(blob(800, 930, 210, 40, seed=3, amp=0.1), "#5E4E3A", 3)
    b += limp_bird(820, 900, 1.0, -88, w, lid)
    b += bandage(700, 870, 1.1, -70)
    b += glow_moss(520, 960, moss) + glow_moss(1080, 970, 0.7 * moss)
    tp = [Pose(leaves=0.4, brow=1, look=(-1, 0.4), lid=0.3, pupil=0.2, dy=46, ankles=[(-60, -30), (40, -30)], armL=(-60, -150), armR=(96, -120)),
          Pose(leaves=0.2, brow=1, look=(1, -0.6), lid=0.0, pupil=0.14, armL=(-60, -150), armR=(60, -150)),
          Pose(leaves=0.6, look=(-1, 0.4), lid=0.5, pupil=0.2, dy=46, ankles=[(-60, -30), (40, -30)], armL=(-60, -150), armR=(70, -160))][i]
    b += G(tp, 1180, 930, 0.95, flip=True)
    sc[f"b{i}"] = b

# ج) (114–120) بعد ليالٍ: يقف أخيراً متّكئاً على غُصين، ويمشيان ببطء
b = ash_world(11.8)
b += f'<ellipse cx="1500" cy="300" rx="700" ry="400" fill="#E8C47A" opacity="0.08"/>'
b += B(Pose(crest=0.4, brow=1, mouth="none", look=(1, 0.1), lid=0.4, pupil=0.2, tilt=8, armR=(100, -70), pencil=-40, armL=(-60, -170),
            wounds=0.2, wing_cut=1.0), 900, GY - 30, 0.9)
b += bandage(838, GY - 170, 0.8, -40)
b += G(Pose(leaves=0.8, look=(-1, 0.3), lid=0.3, pupil=0.2, armL=(-80, -190), armR=(60, -150)), 1080, GY - 30, 0.8)
b += hollow_log(240, GY - 50, 0.9, eyes=0.4, t=11.8, flip=True)
b += ash_fall(11.8, 40)
sc["c"] = b

for n, b in sc.items():
    open(f"{S}/p2_{n}.svg", "w").write(svg(b))
SK.report("معاينة 2")
json.dump([{"svg": f"{S}/p2_{n}.svg", "png": f"{S}/p2_{n}.png", "w": W, "h": H} for n in sc], open(f"{S}/p2.json", "w"))
subprocess.run(["node", "/home/user/mirai-sanad-series/ads/characters/2d/render_svgs.js", f"{S}/p2.json"], check=True, stdout=subprocess.DEVNULL)
from PIL import Image
ims = [Image.open(f"{S}/p2_{n}.png").resize((960, 540)) for n in sc]
o = Image.new("RGB", (1920, 540 * 3))
for i, im in enumerate(ims):
    o.paste(im, ((i % 2) * 960, (i // 2) * 540))
o.save(f"{S}/sheet2.png")
