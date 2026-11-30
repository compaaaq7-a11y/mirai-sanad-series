#!/usr/bin/env python3
"""إطارات PNG شفافة (أو لوحة إطارات) ← GIF + WebP متحرك + SVG متحرك + لوحة PNG. مجاني بالكامل (Pillow + ffmpeg).

  python3 frames_to_anim.py FRAMES_DIR --out-dir OUT --name NAME [--fps 20] [--cols 8] [--cell 400]
                            [--durations "1.5,1,1,..."] [--pingpong]
  python3 frames_to_anim.py --sheet SHEET.png --rows 4 --cols 6 --out-dir OUT --name NAME   # لوحة جاهزة

--durations: وزن تثبيت لكل إطار (2 = ضعف المدة) — التوقيت غير المتساوي يمنع الحركة الآلية.
"""
import argparse, base64, glob, io, math, os, subprocess
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument('frames', nargs='?'); ap.add_argument('--sheet'); ap.add_argument('--rows', type=int); ap.add_argument('--cols', type=int, default=0)
ap.add_argument('--out-dir', required=True); ap.add_argument('--name', required=True); ap.add_argument('--fps', type=float, default=20)
ap.add_argument('--cell', type=int, default=400, help='عرض الإطار في الملفات الناتجة')
ap.add_argument('--durations'); ap.add_argument('--pingpong', action='store_true')
a = ap.parse_args(); os.makedirs(a.out_dir, exist_ok=True)

if a.sheet:   # تقطيع لوحة جاهزة
    sh = Image.open(a.sheet).convert('RGBA'); cw, ch = sh.width // a.cols, sh.height // a.rows
    frames = [sh.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch)) for r in range(a.rows) for c in range(a.cols)]
else:
    frames = [Image.open(f).convert('RGBA') for f in sorted(glob.glob(os.path.join(a.frames, '*.png')))]
assert frames, 'لا إطارات'
if a.pingpong: frames = frames + frames[-2:0:-1]
w0, h0 = frames[0].size; cw = a.cell; ch = round(h0 * cw / w0)
frames = [f.resize((cw, ch), Image.LANCZOS) for f in frames]
n = len(frames); base = 1000 / a.fps
wts = [float(x) for x in a.durations.split(',')] if a.durations else [1.0] * n
wts = (wts * math.ceil(n / len(wts)))[:n]; durs = [max(20, round(base * x / 10) * 10) for x in wts]   # GIF بدقة 10 مللي ثانية
out = lambda ext: os.path.join(a.out_dir, f'{a.name}.{ext}')

# WebP متحرك بشفافية حقيقية
frames[0].save(out('webp'), save_all=True, append_images=frames[1:], duration=durs, loop=0, lossless=False, quality=80, alpha_quality=80, method=3, minimize_size=True)
# GIF: لوحة ألوان مشتركة + شفافية ثنائية (الحواف نصف الشفافة تُقصّ عند 50٪)
def to_p(f):
    al = f.getchannel('A').point(lambda v: 255 if v > 127 else 0); rgb = Image.new('RGB', f.size, (255, 255, 255)); rgb.paste(f, mask=al)
    q = rgb.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q.paste(255, mask=al.point(lambda v: 255 - v)); q.info['transparency'] = 255; return q
gf = [to_p(f) for f in frames]
gf[0].save(out('gif'), save_all=True, append_images=gf[1:], duration=durs, loop=0, disposal=2, transparency=255, optimize=False)
# لوحة الإطارات
cols = a.cols or min(n, 8); rows = math.ceil(n / cols)
sheet = Image.new('RGBA', (cols * cw, rows * ch), (0, 0, 0, 0))
for i, f in enumerate(frames): sheet.paste(f, ((i % cols) * cw, (i // cols) * ch))
sheet.save(out('sheet.png').replace('.sheet.png', '-sheet.png'))
# SVG متحرك: اللوحة مضمّنة WebP، وانتقال متقطّع (SMIL) بين الخلايا حسب المدد
buf = io.BytesIO(); sheet.save(buf, "WEBP", quality=80, method=3); b64 = base64.b64encode(buf.getvalue()).decode()
total = sum(durs); acc = 0; kt = []; vals = []
for i, d in enumerate(durs): kt.append(f'{acc / total:.5f}'); vals.append(f'{-(i % cols) * cw} {-(i // cols) * ch}'); acc += d
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {cw} {ch}" width="{cw}" height="{ch}">
<clipPath id="c"><rect width="{cw}" height="{ch}"/></clipPath><g clip-path="url(#c)"><g>
<image width="{cols * cw}" height="{rows * ch}" href="data:image/webp;base64,{b64}" xlink:href="data:image/webp;base64,{b64}"/>
<animateTransform attributeName="transform" type="translate" calcMode="discrete" dur="{total / 1000:.3f}s" repeatCount="indefinite" keyTimes="{';'.join(kt)}" values="{';'.join(vals)}"/>
</g></g></svg>'''
open(out('svg'), 'w').write(svg)
for e in ('gif', 'webp', 'svg'): print(f'{out(e)}  {os.path.getsize(out(e)) // 1024} KB')
print(f'{n} إطاراً، {total / 1000:.2f} ث للدورة')
