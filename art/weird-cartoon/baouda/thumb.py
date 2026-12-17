"""الصورة المصغّرة: طنّانة منتفخة كالبالون بالماء عند كوب رصّوص، وكلمتان لا تكرّران العنوان."""
import json, subprocess, sys, re
sys.argv = ["x"]
import render as RN
t = 11.6
svg = RN.frame(t)
world = svg[svg.index("<g transform=\"translate(960,540)"):svg.rindex("</g>") + 4]
world = re.sub(r'<g transform="translate\(960,540\) scale\([0-9.]+\) translate\([-0-9.]+,[-0-9.]+\)">', '', world, count=1)
cx, cy, z = 330, 690, 3.0
out = (f'<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">{RN.sky(t)}'
       f'<g transform="translate(1300,560) scale({z}) translate({-cx},{-cy})">{world}'
       '<rect x="-9999" y="-9999" width="1" height="1"/></g>'
       '<rect width="860" height="1080" fill="#000" opacity="0.5"/>'
       '<text x="430" y="470" font-family="DejaVu Sans" font-weight="bold" font-size="170" fill="#7FD3FF" stroke="#000" stroke-width="14" paint-order="stroke" text-anchor="middle" direction="rtl">بلا دم؟</text>'
       '<text x="430" y="620" font-family="DejaVu Sans" font-style="italic" font-weight="bold" font-size="104" fill="#F3F2EE" stroke="#000" stroke-width="10" paint-order="stroke" text-anchor="middle">No blood?</text>'
       "</svg>")
S = RN.S
open(f"{S}/thumb.svg", "w").write(out)
json.dump([{"svg": f"{S}/thumb.svg", "png": f"{S}/thumb.png", "w": 1920, "h": 1080}], open(f"{S}/thumb.json", "w"))
subprocess.run(["node", "/home/user/mirai-sanad-series/ads/characters/2d/render_svgs.js", f"{S}/thumb.json"], check=True, stdout=subprocess.DEVNULL)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{S}/thumb.png", "-vf", "scale=1280:720", "-q:v", "3", "out/thumbnail.jpg"], check=True)
