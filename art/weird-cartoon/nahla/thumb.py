"""الصورة المصغّرة: شَهدة بجناح مضمَّد تحت الفطر في المطر مع الحلزون، وكلمتان لا تكرّران العنوان."""
import base64, io, json, subprocess, sys
from PIL import Image
S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/nahla"
subprocess.run([sys.executable, "render.py", "--still", "75"], check=True, stdout=subprocess.DEVNULL)
im = Image.open(f"{S}/st_75.0.png").convert("RGB").crop((500, 260, 1840, 1014)).resize((1920, 1080))
b = io.BytesIO(); im.save(b, "JPEG", quality=92)
out = ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1920" height="1080">'
       f'<image x="0" y="0" width="1920" height="1080" xlink:href="data:image/jpeg;base64,{base64.b64encode(b.getvalue()).decode()}"/>'
       '<rect x="1290" width="630" height="1080" fill="#000" opacity="0.55"/>'
       '<text x="1605" y="500" font-family="DejaVu Sans" font-weight="bold" font-size="128" fill="#FFD23F" stroke="#000" stroke-width="14" paint-order="stroke" text-anchor="middle" direction="rtl">هل تطير؟</text>'
       '<text x="1605" y="650" font-family="DejaVu Sans" font-style="italic" font-weight="bold" font-size="82" fill="#F3F2EE" stroke="#000" stroke-width="10" paint-order="stroke" text-anchor="middle">Will she fly?</text>'
       '</svg>')
open(f"{S}/thumb.svg", "w").write(out)
json.dump([{"svg": f"{S}/thumb.svg", "png": f"{S}/thumb.png", "w": 1920, "h": 1080}], open(f"{S}/thumb.json", "w"))
subprocess.run(["node", "/home/user/mirai-sanad-series/ads/characters/2d/render_svgs.js", f"{S}/thumb.json"], check=True, stdout=subprocess.DEVNULL)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{S}/thumb.png", "-vf", "scale=1280:720", "-q:v", "3", "out/thumbnail.jpg"], check=True)
