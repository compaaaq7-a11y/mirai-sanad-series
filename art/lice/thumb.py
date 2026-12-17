"""الصورة المصغّرة: المشط العملاق فوق الزعيم المذعور، وكلمتان لا تكرّران العنوان."""
import base64, io, json, subprocess, sys
from PIL import Image
S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/lice"
subprocess.run([sys.executable, "render.py", "--still", "79.6"], check=True, stdout=subprocess.DEVNULL)
im = Image.open(f"{S}/st_79.6.png").convert("RGB").crop((520, 90, 1400, 585)).resize((1920, 1080))
b = io.BytesIO(); im.save(b, "JPEG", quality=92)
out = ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1920" height="1080">'
       f'<image x="0" y="0" width="1920" height="1080" xlink:href="data:image/jpeg;base64,{base64.b64encode(b.getvalue()).decode()}"/>'
       '<rect y="0" width="1920" height="330" fill="#2A0F2A" opacity="0.55"/>'
       '<text x="960" y="160" font-family="DejaVu Sans" font-weight="bold" font-size="150" fill="#FFE27A" stroke="#3B0F2A" stroke-width="16" paint-order="stroke" text-anchor="middle" direction="rtl">المشط قادم!</text>'
       '<text x="960" y="285" font-family="DejaVu Sans" font-weight="bold" font-size="92" fill="#FFF7E6" stroke="#3B0F2A" stroke-width="12" paint-order="stroke" text-anchor="middle">COMB INCOMING!</text>'
       '</svg>')
open(f"{S}/thumb.svg", "w").write(out)
json.dump([{"svg": f"{S}/thumb.svg", "png": f"{S}/thumb.png", "w": 1920, "h": 1080}], open(f"{S}/thumb.json", "w"))
subprocess.run(["node", "/home/user/mirai-sanad-series/ads/characters/2d/render_svgs.js", f"{S}/thumb.json"], check=True, stdout=subprocess.DEVNULL)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{S}/thumb.png", "-vf", "scale=1280:720", "-q:v", "3", "out/thumbnail.jpg"], check=True)
