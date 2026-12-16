"""الصورة المصغّرة لـ«أثر الدم»: عينا الذئب في الظلام + قطرة دم + رصّوص صغير، وكلمتان «لا تلتفت» (على الصورة المصغّرة فقط)."""
import os, json, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from elements import *

S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/athar"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "thumbnail.jpg")
GY = GROUND + 6
b = ash_world(1.0)
b += f'<rect width="{W}" height="{H}" fill="#05030A" opacity="0.45"/>'
b += ('<defs><linearGradient id="tp" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#05030A" stop-opacity="0.6"/>'
      '<stop offset="0.8" stop-color="#05030A" stop-opacity="0"/></linearGradient></defs>'
      f'<rect width="{W}" height="{H}" fill="url(#tp)"/>')
b += wolf(1280, 470, 5.2, True, 1.0, eyes_only=True, glow=1.0)
b += blood_trail([(980, GY + 30), (1120, GY + 60), (860, GY + 70)], 1.6)
b += blood_drop(700, GY + 20, 4.0) + blood_drop(700, GY - 190, 3.4, fall=True)
b += place(draw_bird(Pose(crest=1.0, brow=1, mouth="open", look=(1, -0.4), pupil=0.1, armR=(100, -70), pencil=-40, wing_cut=1.0, wounds=0.3), 0),
           380, GY - 10, 1.5, True)
txt = "لا تلتفت"
b += (f'<text x="560" y="250" text-anchor="middle" font-family="DejaVu Sans" font-weight="bold" font-size="190" '
      f'fill="#FFFFFF" stroke="{INK}" stroke-width="22" paint-order="stroke" direction="rtl">{txt}</text>')
b += (f'<text x="560" y="250" text-anchor="middle" font-family="DejaVu Sans" font-weight="bold" font-size="190" '
      f'fill="#FFFFFF" direction="rtl">{txt}</text>')
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{b}'
       f'<defs><radialGradient id="vg" cx="0.5" cy="0.5" r="0.75"><stop offset="0.6" stop-color="#000" stop-opacity="0"/>'
       f'<stop offset="1" stop-color="#000" stop-opacity="0.6"/></radialGradient></defs><rect width="{W}" height="{H}" fill="url(#vg)"/></svg>')
open(f"{S}/thumb.svg", "w").write(svg)
json.dump([{"svg": f"{S}/thumb.svg", "png": f"{S}/thumb.png", "w": W, "h": H}], open(f"{S}/thumb.json", "w"))
subprocess.run(["node", "/home/user/mirai-sanad-series/ads/characters/2d/render_svgs.js", f"{S}/thumb.json"], check=True, stdout=subprocess.DEVNULL)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
from PIL import Image
Image.open(f"{S}/thumb.png").convert("RGB").resize((1280, 720), Image.LANCZOS).save(OUT, quality=90)
print(OUT)
