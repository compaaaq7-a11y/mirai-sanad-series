"""مؤثرات ثنائية الأبعاد خفيفة فوق إطارات Blender لحلقة «الجرو أضاع كرته!» (بلا أي نص على الشاشة).

- خطوط تركيز (focus lines) بيضاء حول رأس الجرو لحظة الصدمة (0–0.85 ث و 76.8–77.45 ث).
- «إطار الضربة» عند العثور على الكرة: إطاران بالأبيض والأسود المعكوس ثم انفجار خطوط شعاعية حول الكرة.
- قلوب وردية تصعد من رأس الجرو أثناء اللعقات.
- تدريج سينمائي لكل الإطارات: توهّج ناعم للأضواء وتظليل خفيف للأطراف.

    python blender/ep11_fx.py --frames frames --anchors build/ep11/anchors.json
(يعدّل الإطارات في مكانها؛ أسماؤها f_0001.png ...)
"""
import argparse
import json
import math
import random
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

FPS = 24
FOCUS = []                      # أسلوب ثلاثي الأبعاد: لا خطوط تركيز أنمي
IMPACT = 59.1
HEARTS = [(64.5, 66.0), (66.2, 67.6)]


def focus_lines(img, c, t, seed):
    W, H = img.size
    ov = Image.new("L", (W * 2, H * 2), 0)
    d = ImageDraw.Draw(ov)
    rnd = random.Random(seed)
    cx, cy = c[0] * 2, c[1] * 2
    R = math.hypot(W, H) * 2
    inner = min(W, H) * 2 * (0.32 + 0.04 * math.sin(t * 40))
    for i in range(90):
        a = rnd.uniform(0, 2 * math.pi)
        w = rnd.uniform(0.004, 0.012)
        r0 = inner * rnd.uniform(1.0, 1.5)
        pts = [(cx + r0 * math.cos(a), cy + r0 * math.sin(a)),
               (cx + R * math.cos(a - w), cy + R * math.sin(a - w)),
               (cx + R * math.cos(a + w), cy + R * math.sin(a + w))]
        d.polygon(pts, fill=255)
    ov = ov.resize((W, H), Image.LANCZOS)
    white = Image.new("RGB", (W, H), (255, 255, 255))
    return Image.composite(white, img, ov.point(lambda v: int(v * 0.85)))


def burst(img, c, u):
    W, H = img.size
    ov = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(ov)
    n = 24
    r0 = min(W, H) * (0.08 + 0.5 * u)
    r1 = r0 + min(W, H) * 0.25 * (1 - u)
    for i in range(n):
        a = i * 2 * math.pi / n
        w = 0.05
        d.polygon([(c[0] + r0 * math.cos(a), c[1] + r0 * math.sin(a)),
                   (c[0] + r1 * math.cos(a - w), c[1] + r1 * math.sin(a - w)),
                   (c[0] + r1 * math.cos(a + w), c[1] + r1 * math.sin(a + w))], fill=int(255 * (1 - u)))
    gold = Image.new("RGB", (W, H), (255, 214, 80))
    return Image.composite(gold, img, ov.filter(ImageFilter.GaussianBlur(1)))


def impact(img):
    g = ImageOps.grayscale(img)
    g = ImageOps.autocontrast(g, cutoff=8)
    g = g.point(lambda v: 255 if v > 120 else 0)
    return ImageOps.invert(g).convert("RGB")


def heart(d, x, y, s, alpha):
    col = (255, 105, 150, alpha)
    d.ellipse([x - s, y - s, x, y], fill=col)
    d.ellipse([x, y - s, x + s, y], fill=col)
    d.polygon([(x - s, y - s * 0.45), (x + s, y - s * 0.45), (x, y + s * 1.05)], fill=col)


def hearts(img, c, u, seed):
    W, H = img.size
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    rnd = random.Random(seed)
    for k in range(5):
        ph = (u * 1.6 + k * 0.22) % 1.0
        x = c[0] + (rnd.uniform(-0.06, 0.06) + 0.03 * math.sin(ph * 6 + k)) * W
        y = c[1] - ph * 0.28 * H - 0.05 * H
        s = H * (0.018 + 0.012 * math.sin(math.pi * ph))
        heart(d, x, y, s, int(255 * math.sin(math.pi * ph)))
    base = img.convert("RGBA")
    return Image.alpha_composite(base, ov).convert("RGB")


_VIG = {}


def grade(img):
    """تدريج سينمائي أخير: توهّج ناعم للأضواء العالية، وتظليل خفيف للأطراف يشدّ العين إلى الوسط."""
    W, H = img.size
    if (W, H) not in _VIG:
        m = Image.radial_gradient("L").resize((W, H), Image.BILINEAR)          # 0 في الوسط ← 255 في الأطراف
        _VIG[(W, H)] = m.point(lambda v: int(255 - 0.20 * 255 * min(1.0, (v / 255) ** 2 * 1.6)))
    g = img.convert("L").point(lambda v: 0 if v < 205 else int((v - 205) * 5.1))
    glow = Image.composite(img, Image.new("RGB", (W, H)), g).filter(ImageFilter.GaussianBlur(W / 90))
    img = ImageChops.screen(img, glow.point(lambda v: int(v * 0.35)))
    return ImageChops.multiply(img, Image.merge("RGB", [_VIG[(W, H)]] * 3))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", required=True)
    ap.add_argument("--anchors", required=True)
    a = ap.parse_args()
    an = json.loads(Path(a.anchors).read_text())
    files = sorted(Path(a.frames).glob("f_*.png"))
    for f in files:
        idx = int(f.stem.split("_")[1])
        t = (idx - 1) / FPS
        jobs = []
        if any(t0 <= t < t1 for t0, t1 in FOCUS):
            jobs.append("focus")
        if IMPACT <= t < IMPACT + 0.7:          # بلا إطار أبيض وأسود (أنمي)؛ يبقى الانفجار الذهبي حول الكرة
            jobs.append("burst")
        if any(t0 <= t < t1 for t0, t1 in HEARTS):
            jobs.append("hearts")
        img = Image.open(f).convert("RGB")
        W, H = img.size
        i = min(idx - 1, len(an["head"]) - 1)
        head = (an["head"][i][0] * W, (1 - an["head"][i][1]) * H)
        ballp = (an["ball"][i][0] * W, (1 - an["ball"][i][1]) * H)
        for j in jobs:
            if j == "focus":
                img = focus_lines(img, head, t, idx // 2)
            elif j == "impact":
                img = impact(img)
            elif j == "burst":
                img = burst(img, ballp, (t - IMPACT) / 0.7)
            elif j == "hearts":
                t0 = next(x for x, y in HEARTS if x <= t < y)
                img = hearts(img, head, (t - t0) / 1.5, int(t0))
        img = grade(img)
        img.save(f)
    print("fx done")


if __name__ == "__main__":
    main()
