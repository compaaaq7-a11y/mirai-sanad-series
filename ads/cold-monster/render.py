"""أغنية «وحش البرد» — محرّك المشاهد ثنائي الأبعاد (شخصيات «ناطق» + خلفيات + مؤثرات)، متزامن مع كلمات الأغنية وإيقاعها.

    python3 render.py --still 3.5,9.5,...  out_dir      # صور ثابتة للمراجعة
    python3 render.py --video out.mp4 [--workers 4] [--from 0 --to 90.3]
الأغنية الأصلية كاملة بلا تغيير (song.mp3). لا نص على الشاشة.
"""
import argparse
import json
import math
import os
import random
import subprocess
import sys
from functools import lru_cache

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".claude", "skills", "naatiq", "scripts"))
from rig import Rig  # noqa: E402
from visemes import spread  # noqa: E402

W, H, FPS = 1920, 1080, 30
SONG = os.path.join(HERE, "song.mp3")
WORDS = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))
DUR = 90.264
NF = int(math.ceil(DUR * FPS))
BEAT, PH = 0.441179, 0.2554
STAGE = 0.62
GROUND = 1062
BG = os.path.join(HERE, "bg")
SS = 1.0                    # رسم داخلي فائق الدقة (النسخة العمودية)
OUTW, OUTH = W, H
VERT = False


def L(h, v):
    """قيمة النسخة الأفقية أو العمودية (تخطيط يناسب إطار 9:16)."""
    return v if VERT else h
CH = os.path.join(HERE, "chars")

# ------------------------------------------------------------------ أدوات زمنية
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def out_back(x, k=1.7):
    x = clamp(x) - 1
    return 1 + x * x * ((k + 1) * x + k)


def kf(t, keys, ease=smooth):
    """قيم مفتاحية [(t, v), ...] مع تنعيم بين كل مفتاحين."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = ease((t - t0) / (t1 - t0)) if t1 > t0 else 1
            if isinstance(v0, tuple):
                return tuple(a + (b - a) * u for a, b in zip(v0, v1))
            return v0 + (v1 - v0) * u
    return keys[-1][1]


def bidx(t):
    return int(math.floor((t - PH) / BEAT))


def bounce(t, rate=1.0):
    """0 على الضربة، 1 بين ضربتين."""
    return abs(math.sin(math.pi * (t - PH) / (BEAT / rate)))


def hop(t, amp, rate=1.0):
    return -amp * bounce(t, rate)


def within(t, a, b):
    return a <= t < b


# ------------------------------------------------------------------ مزامنة الشفاه من توقيت الكلمات
VIS = ["X"] * (NF + 2)
for seg in WORDS:
    for w in seg["words"]:
        word = w["w"].strip()
        e = min(w["e"], w["s"] + 1.1)               # النوتة الطويلة: الفم يعود للراحة تدريجياً
        for v, f0, f1 in spread(word, w["s"] - 1 / FPS, e, FPS):
            for f in range(max(0, f0), min(NF + 1, f1 + 1)):
                VIS[f] = v
WORD_SPANS = [(w["s"], w["e"]) for seg in WORDS for w in seg["words"]]

# ------------------------------------------------------------------ الشخصيات
RIGS = {}


def rig(cid):
    if cid not in RIGS:
        RIGS[cid] = Rig(os.path.join(CH, cid, "character.json"))
    return RIGS[cid]


SAD = {"sad", "worried", "angry"}


def blink_k(cid, t):
    rng = random.Random(sum(map(ord, cid)))
    period = 2.6 + rng.random() * 1.4
    off = rng.random() * period
    ph = (t + off) % period
    f = int(ph * FPS)
    return {0: 1, 1: 2, 2: 2, 3: 3}.get(f, 0)


_scaled = {}


def char_image(cid, g, head, emo, gaze, mouth, memo, blink, s, flip):
    key = (cid, g, head, emo, gaze, mouth, memo, blink, round(s, 3), flip)
    im = _scaled.get(key)
    if im is not None:
        return im
    r = rig(cid)
    eyes = f"{emo}_blink_{blink}" if blink else f"{emo}_{gaze}"
    state = {"body": f"{g}/1", "head": head, "eyes": eyes, "mouth": f"{mouth}_{memo}"}
    full = r.compose(state)
    sc = STAGE * s
    im = full.resize((max(1, int(full.width * sc)), max(1, int(full.height * sc))), Image.LANCZOS)
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if len(_scaled) > 900:
        _scaled.clear()
    _scaled[key] = im
    return im


@lru_cache(maxsize=None)
def bg(name):
    return Image.open(os.path.join(BG, name + ".png")).convert("RGBA")


_spr = {}


def sprite(name, scale=1.0, alpha=1.0, rot=0):
    key = (name, round(scale, 2), round(alpha, 2), int(rot) % 360)
    im = _spr.get(key)
    if im is None:
        im = bg("spr_" + name)
        if scale != 1:
            im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
        if rot:
            im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
        if alpha < 1:
            a = im.getchannel("A").point(lambda v: int(v * alpha))
            im = im.copy()
            im.putalpha(a)
        if len(_spr) > 1500:
            _spr.clear()
        _spr[key] = im
    return im


def comp(canvas, im, x, y):
    """لصق آمن (يقبل الإحداثيات خارج الإطار)."""
    x, y = int(round(x)), int(round(y))
    w, h = im.size
    cx0, cy0 = max(0, x), max(0, y)
    cx1, cy1 = min(canvas.width, x + w), min(canvas.height, y + h)
    if cx1 <= cx0 or cy1 <= cy0:
        return
    if (cx0, cy0, cx1, cy1) != (x, y, x + w, y + h):
        im = im.crop((cx0 - x, cy0 - y, cx1 - x, cy1 - y))
    canvas.alpha_composite(im, (cx0, cy0))


class Frame:
    def __init__(self, t, f):
        self.t, self.f = t, f
        self.c = Image.new("RGBA", (round(W * SS), round(H * SS)), (0, 0, 0, 255))
        self.cam = (1.0, W / 2, H / 2)
        self.shake = 0.0
        self.pos = {}

    def bg(self, name, x=0, y=0):
        comp(self.c, bg(name), x * SS, y * SS)

    def spr(self, name, x, y, scale=1.0, alpha=1.0, rot=0):
        if alpha <= 0.01 or scale <= 0.01:
            return
        im = sprite(name, scale * SS, alpha, rot)
        comp(self.c, im, x * SS - im.width / 2, y * SS - im.height / 2)

    def char(self, cid, x, y=GROUND, s=1.0, g="standing", head="M", emo="happy", gaze="M", sing=False,
             mouth=None, flip=False, rot=0.0, eyes_closed=False, jitter=0.0, tag=None):
        t = self.t
        if jitter:
            x += jitter * math.sin(t * 97 + len(cid))
            y += jitter * 0.4 * math.cos(t * 83)
        memo = "sad" if emo in SAD else "happy"
        if mouth is None:
            mouth = VIS[self.f] if sing else "X"
        blink = 2 if eyes_closed else blink_k(cid, t)
        im = char_image(cid, g, head, emo, gaze, mouth, memo, blink, s * SS, flip)
        w, h = im.size
        if abs(rot) > 0.2:
            a = math.radians(rot)
            r = im.rotate(rot, resample=Image.BICUBIC, expand=True)
            fx, fy = h / 2 * math.sin(a), h / 2 * math.cos(a)
            comp(self.c, r, x * SS - (r.width / 2 + fx), y * SS - (r.height / 2 + fy))
        else:
            comp(self.c, im, x * SS - w / 2, y * SS - h)
        self.pos[tag or cid] = (cid, x, y, s, flip)

    def pt(self, tag, px, py):
        """نقطة من لوحة الشخصية (بكسل الرسم الأصلي) إلى إحداثيات المشهد."""
        cid, x, y, s, flip = self.pos[tag]
        r = rig(cid)
        cw, chh = r.data["size"]
        sc = STAGE * s
        if flip:
            px = cw - px
        return x - cw * sc / 2 + px * sc, y - chh * sc + py * sc

    def snow(self, n=120, speed=1.0, wind=0.0, seed=1, big=1.0, alpha=230):
        d = ImageDraw.Draw(self.c, "RGBA")
        rng = random.Random(seed)
        t = self.t
        for _ in range(n):
            x0, y0 = rng.uniform(0, W), rng.uniform(0, H)
            sp, r, ph = rng.uniform(60, 160) * speed, rng.uniform(2.5, 7) * big, rng.uniform(0, 6.28)
            y = (y0 + sp * t) % (H + 40) - 20
            x = (x0 + 26 * math.sin(t * 1.3 + ph) + wind * (r / 5) * t) % (W + 40) - 20
            d.ellipse(((x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS), fill=(255, 255, 255, alpha))

    def puffs(self, src, direction, t0, t1, every=0.12, life=1.1, speed=900, size=0.9, seed=3, spread_deg=14):
        rng = random.Random(seed)
        t = self.t
        k = 0
        ts = t0
        while ts < t1:
            age = t - ts
            ang = math.radians(direction + rng.uniform(-spread_deg, spread_deg))
            sp = speed * rng.uniform(0.75, 1.15)
            if 0 <= age < life:
                u = age / life
                x = src[0] + math.cos(ang) * sp * age
                y = src[1] + math.sin(ang) * sp * age
                self.spr("puff", x, y, size * (0.4 + 1.3 * u), alpha=0.85 * (1 - u) ** 1.2)
                if k % 2 == 0:
                    self.spr("flake", x + 30 * math.sin(k), y - 20, 0.8, alpha=1 - u, rot=int(age * 300))
            ts += every
            k += 1

    def burst(self, x, y, t0, size=1.0, life=1.0, n=12, seed=5):
        u = (self.t - t0) / life
        if not 0 <= u < 1:
            return
        rng = random.Random(seed)
        self.spr("glow", x, y, size * (0.5 + 1.6 * u), alpha=(1 - u) * 0.95)
        d = ImageDraw.Draw(self.c, "RGBA")
        rr = 60 + 420 * size * smooth(u)
        d.ellipse(((x - rr) * SS, (y - rr * 0.8) * SS, (x + rr) * SS, (y + rr * 0.8) * SS), outline=(255, 236, 160, int(220 * (1 - u))), width=int((10 * (1 - u) + 2) * SS))
        for i in range(n):
            a = 2 * math.pi * i / n + rng.uniform(-0.2, 0.2)
            dist = 380 * size * out_back(u, 1.2) * rng.uniform(0.7, 1.1)
            self.spr("star" if i % 2 else "spark", x + math.cos(a) * dist, y + math.sin(a) * dist * 0.85,
                     0.7 * size * (1 - 0.5 * u), alpha=1 - u ** 2, rot=int(u * 360))

    def aura(self, x, y, s=1.0, strength=1.0):
        p = 0.85 + 0.15 * math.sin(self.t * 6)
        self.spr("glow", x, y, 1.7 * s * p, alpha=0.75 * strength)

    def sparkles(self, x0, x1, y0, y1, n=14, seed=9):
        rng = random.Random(seed)
        for i in range(n):
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
            ph = rng.uniform(0, 6.28)
            a = 0.5 + 0.5 * math.sin(self.t * 5 + ph)
            self.spr("spark", x, y - 20 * math.sin(self.t + ph), 0.5 + 0.4 * a, alpha=a)

    def confetti(self, t0, n=90, seed=11):
        age = self.t - t0
        if age < 0:
            return
        d = ImageDraw.Draw(self.c, "RGBA")
        rng = random.Random(seed)
        cols = [(239, 71, 111), (255, 209, 102), (6, 214, 160), (17, 138, 178), (155, 93, 229), (247, 132, 95)]
        for i in range(n):
            x0 = rng.uniform(-100, W + 100)
            vy = rng.uniform(180, 320)
            vx0 = rng.uniform(-500, 500)
            y = -40 + rng.uniform(-400, 0) * (1 if i % 3 else 0) + vy * age
            x = x0 + vx0 * age * math.exp(-age) + 40 * math.sin(age * 3 + i)
            if y > H + 20:
                continue
            a = age * rng.uniform(4, 9) + i
            sx, sy = 12 * math.cos(a), 7
            col = cols[i % len(cols)]
            d.polygon([((x - sx) * SS, (y - sy) * SS), ((x + sx) * SS, (y - sy * 0.3) * SS), ((x + sx) * SS, (y + sy) * SS), ((x - sx) * SS, (y + sy * 0.3) * SS)], fill=col + (235,))

    def hearts(self, x0, x1, y, t0, n=8, seed=13):
        age = self.t - t0
        if age < 0:
            return
        rng = random.Random(seed)
        for i in range(n):
            st = rng.uniform(0, 1.2)
            a = age - st
            if a < 0 or a > 2.2:
                continue
            x = rng.uniform(x0, x1) + 20 * math.sin(a * 3 + i)
            self.spr("heart", x, y - a * 160, 0.55 + 0.25 * math.sin(i), alpha=clamp(1 - (a - 1.4) / 0.8))

    def fire(self):
        k = (self.f // 3) % 3
        self.bg(f"spr_flame{k}")
        self.spr("glow", 430, 700, 1.6 + 0.12 * math.sin(self.t * 9), alpha=0.55)

    def finish(self):
        z, cx, cy = self.cam
        if self.shake:
            cx += self.shake * math.sin(self.t * 71)
            cy += self.shake * math.cos(self.t * 63)
            z = max(z, 1.0 + self.shake / 300)
        chh = H / z
        cw = min(W, chh * OUTW / OUTH)
        x0 = clamp(cx - cw / 2, 0, W - cw)
        y0 = clamp(cy - chh / 2, 0, H - chh)
        box = (int(x0 * SS), int(y0 * SS), int((x0 + cw) * SS), int((y0 + chh) * SS))
        img = self.c
        if box != (0, 0) + img.size or img.size != (OUTW, OUTH):
            img = img.crop(box).resize((OUTW, OUTH), Image.BICUBIC if SS == 1 else Image.LANCZOS)
        return img.convert("RGB")


# ------------------------------------------------------------------ المشاهد
def sway(t, amp=4.0):
    return amp * math.sin(math.pi * (t - PH) / (2 * BEAT))


def idle(t, k=0.0, amp=10):
    return hop(t + k * 0.07, amp)


def shot_hills(F):
    """المشهد 1 (0–11.6): الوحش يقفز من خلف الجبل وينفخ البرد؛ سند وميراي يتفاجآن ثم يقفان بشجاعة."""
    t = F.t
    F.cam = (kf(t, [(0, 1.0), (3.2, 1.07), (9.1, 1.07), (10.5, 1.13), (11.6, 1.2)]), 960, kf(t, [(0, 560), (9.1, 560), (10.5, 640)]))
    if VERT:
        F.cam = (kf(t, [(0, 1.22), (3.2, 1.25), (9.1, 1.25), (10.5, 1.32)]), 960, kf(t, [(0, 640), (9.1, 640), (10.5, 700)]))
    if within(t, 3.26, 3.75):
        F.shake = 10 * (1 - (t - 3.26) / 0.49)
    F.bg("hills_sky")
    # الوحش خلف الجبل
    my = kf(t, [(3.12, 1900), (3.55, L(960, 800)), (3.8, L(1010, 840))], ease=lambda u: out_back(u, 1.4))
    ms = L(1.3, 0.95)
    if t > 11.0:
        my = kf(t, [(11.0, L(1010, 840)), (11.45, L(800, 660))])
        ms = kf(t, [(11.0, L(1.3, 0.95)), (11.6, L(2.6, 1.9))])
    if t > 3.1:
        if t < 5.56:
            g = "roar" if bidx(t) % 2 else "happy"
            emo = "angry"
        elif t < 7.3:
            g, emo = "blow", "angry"
        elif t < 8.24:
            g, emo = ("blow" if (t - 7.3) % 0.46 < 0.3 else "roar"), "angry"
        elif t < 9.1:
            g, emo = "happy", "happy"
        else:
            g, emo = ("grab" if bidx(t) % 2 else "roar"), "angry"
        F.char("monster", 960, my + idle(t, amp=14), ms, g, emo=emo, sing=within(t, 3.26, 9.1),
               eyes_closed=within(t, 8.3, 9.05), rot=sway(t, 3), tag="mon")
    shake = 6 * smooth((t - 1.4) / 1.8) * math.sin(t * 55) if within(t, 1.4, 3.4) else 0
    F.bg("hills_front", shake, 0)
    if within(t, 1.6, 3.4):
        F.puffs((960, 600), -90, 1.8, 3.3, every=0.25, life=0.9, speed=160, size=0.7, spread_deg=60, seed=21)
    if t > 3.26:
        mx, my2 = F.pt("mon", 450, 460) if "mon" in F.pos else (960, 700)
        if within(t, 5.5, 7.4):
            F.puffs((mx, my2), 180, 5.6, 7.3, every=0.1, life=1.2, speed=1000, seed=4)
            F.puffs((mx, my2), 0, 5.6, 7.3, every=0.1, life=1.2, speed=1000, seed=5)
        for k, tb in enumerate((7.3, 7.76)):
            if within(t, tb, tb + 1.3):
                F.puffs((mx, my2), 180 if k == 0 else 0, tb, tb + 0.35, every=0.07, life=1.0, speed=1100, seed=30 + k)
                F.puffs((mx, my2), 0 if k == 0 else 180, tb, tb + 0.35, every=0.07, life=1.0, speed=1100, seed=40 + k)
    # سند وميراي
    for cid, x, side, k in (("sanad", L(390, 838), -1, 0), ("mirai", L(1530, 1084), 1, 1)):
        y = GROUND + idle(t, k, 8)
        g, emo, gz, rot, jit, sing, mouth = "standing", "happy", ("R" if side < 0 else "L"), sway(t + k, 2), 0, False, None
        if t < 3.3:
            g = ("happy" if bidx(t) % 4 in (0, 1) else "standing") if cid == "mirai" else ("explain" if bidx(t) % 4 in (2, 3) else "standing")
            gz = "M" if (t * 0.7 + k) % 2 < 1 else gz
        elif t < 3.95:
            u = (t - 3.3) / 0.65
            y = GROUND - L(170, 70) * math.sin(math.pi * u)
            g, emo, mouth = "jump", "surprised", "D"
        elif t < 9.1:
            g, emo = "worried", "worried"
            if t > 5.5:
                jit, rot = 4, side * 5
        elif t < 11.0:
            g, emo, sing = ("hello" if bidx(t) % 2 == 0 else "explain"), "happy", True
            y = GROUND + hop(t, 26)
        else:
            g = "run_a" if bidx(t * 2) % 2 else "run_b"
            x += side * 900 * smooth((t - 11.0) / 0.6)
            emo = "surprised"
        F.char(cid, x, y, L(1.0, 0.66), g, emo=emo, gaze=gz, sing=sing, mouth=mouth, rot=rot, jitter=jit)
    F.snow(70, 0.8, wind=0, seed=2)


def shot_forest(F):
    """المشهد 2 (11.6–19.66): مطاردة مضحكة بين الأشجار، قفز فوق أكوام الثلج مع الإيقاع."""
    t = F.t
    u = t - 11.6
    off = -min(1920, u * 240)
    F.bg("forest", off, 0)
    F.cam = (kf(t, [(11.6, 1.08), (15.0, 1.0), (16.2, 1.06), (17.1, 1.0)]), 960, 560)
    if VERT:
        F.cam = (kf(t, [(11.6, 1.08), (15.0, 1.02), (16.2, 1.06), (17.1, 1.02)]), 975, 640)
    blowing = within(t, 16.2, 17.1)
    mx = kf(t, [(11.6, L(-450, 400)), (12.6, L(420, 775))]) + L(40, 15) * math.sin(t * 2)
    g = ("run_a" if bidx(t * 2) % 2 else "run_b") if not blowing else "blow"
    if within(t, 17.1, 18.04):
        g = "roar"
    F.char("monster", mx, GROUND + hop(t, 30, 2), L(1.25, 0.55), g, emo="angry", sing=within(t, 12.5, 19.66),
           rot=sway(t, 5), tag="mon")
    if blowing:
        F.puffs(F.pt("mon", 450, 460), 0, 16.2, 17.0, every=0.08, life=1.0, speed=1300, seed=12)
    for cid, x, k in (("mirai", L(1130, 1025), 1), ("sanad", L(1470, 1165), 0)):
        b = bidx(t)
        big = (b + k) % 4 == 0
        y = GROUND + (hop(t, 150) if big else hop(t, 45, 2))
        g = "jump" if big and bounce(t) > 0.3 else ("run_a" if (bidx(t * 2) + k) % 2 else "run_b")
        emo = "surprised" if blowing else "happy"
        F.char(cid, x + (14 if blowing else 0) * math.sin(t * 40), y, L(1.0, 0.55), g, emo=emo, gaze="L",
               mouth="D" if blowing else ("C" if bounce(t, 2) > 0.5 else "B"), rot=-5 + sway(t, 3))
    F.snow(80, 1.0, wind=(900 if blowing else -260), seed=3)


def shot_close(F):
    """سند يصيح «لا لا لا» (19.66–21.46) ثم ميراي تضحك (21.46–23.26): لقطات قريبة."""
    t = F.t
    F.bg("forest", -1920, 0)
    if t < 21.46:
        F.cam = (kf(t, [(19.66, L(1.6, 1.2)), (21.4, L(1.85, 1.3))]), 960, L(590, 650))
        head = "M"
        for i, tw in enumerate((20.74, 21.02, 21.26)):
            if t >= tw:
                head = "L" if i % 2 == 0 else "R"
        F.char("sanad", 960, GROUND + hop(t, 12, 2), 1.0, "hello", head=head, emo="worried", sing=True, gaze="M")
    else:
        F.cam = (kf(t, [(21.46, L(1.85, 1.3)), (23.2, L(1.6, 1.2))]), 960, L(590, 650))
        laugh = t >= 22.42
        F.char("mirai", 960, GROUND + hop(t, 26 if laugh else 12, 2), 1.0, "happy", emo="happy", sing=True,
               eyes_closed=laugh and (F.f // 4) % 3 != 0, rot=sway(t * 2, 5) if laugh else 0)
    F.snow(50, 0.7, seed=4, big=1.4)


SWAP_S, SWAP_M = 24.0, 24.55


def shot_magic(F):
    """المشهد 3 (23.26–26.92): ارتداء الملابس الشتوية كدروع سحرية."""
    t = F.t
    F.bg("magic")
    F.cam = (kf(t, [(23.26, 1.12), (24.8, 1.02), (26.92, 1.0)]), 960, 590)
    if VERT:
        F.cam = (kf(t, [(23.26, 1.32), (24.8, 1.25)]), 960, 650)
    F.sparkles(100, 1820, 120, 700, n=18)
    sc = L(1.05, 0.66)
    for cid, wid, x, tsw, k in (("sanad", "sanad_w", L(690, 838), SWAP_S, 0), ("mirai", "mirai_w", L(1230, 1084), SWAP_M, 1)):
        dressed = t >= tsw
        if t > 25.0:
            F.aura(x, GROUND - 330 * sc, sc, 0.9)
        if t < 25.04:
            g = "happy" if t < tsw - 0.25 else "jump"
            y = GROUND + idle(t, k, 12)
        else:
            g = "jump" if (bidx(t) + k) % 2 == 0 else "clap"
            y = GROUND + hop(t, 60)
        emo = "surprised" if within(t, tsw - 0.2, tsw + 0.35) else "happy"
        F.char(wid if dressed else cid, x, y, sc, g, emo=emo, sing=True, gaze=("R" if k == 0 else "L"), rot=sway(t + k, 3))
        F.burst(x, GROUND - 380 * sc, tsw - 0.15, L(1.0, 0.6), 1.1, seed=50 + k)
    F.snow(45, 0.5, seed=5, alpha=200)


def shot_confront(F):
    """المشهد 4 (26.92–33.9): المواجهة؛ النفخة الباردة لا تؤثر، الوحش يرتبك ويهرب."""
    t = F.t
    F.bg("field")
    gust = within(t, 28.68, 30.48)
    F.cam = (kf(t, [(26.92, 1.12), (28.6, 1.02), (32.2, 1.0), (33.9, 1.05)]), 960, 560)
    if VERT:
        F.cam = (kf(t, [(26.92, 1.06), (28.6, 1.0), (33.9, 1.04)]), 960, 640)
    if gust:
        F.shake = 4
    # الوحش
    mx = kf(t, [(30.48, L(1460, 1150)), (32.2, L(1580, 1210)), (33.9, L(2500, 1900))], ease=lambda u: u * u)
    ms = kf(t, [(30.48, L(1.3, 0.58)), (32.2, L(1.12, 0.52))])
    if t < 28.68:
        g, emo = ("grab" if bidx(t) % 2 else "roar"), "angry"
    elif t < 30.48:
        g, emo = "blow", "angry"
    elif t < 32.2:
        g, emo = "surprised", "worried"
    else:
        g, emo = ("run_a" if bidx(t * 2) % 2 else "run_b"), "surprised"
    F.char("monster", mx, GROUND + hop(t, 20 if t < 32.2 else 40, 2 if t > 32.2 else 1), ms, g, emo=emo,
           mouth="D" if gust else ("E" if t > 30.48 else None), jitter=5 if within(t, 31.0, 32.2) else 0,
           rot=sway(t, 4), tag="mon", gaze="L")
    sc = L(1.0, 0.52)
    for cid, x, k in (("sanad_w", L(430, 728), 0), ("mirai_w", L(780, 905), 1)):
        F.aura(x, GROUND - 330 * sc, sc, 1.0 if gust else 0.45)
        if t < 28.68:
            g, flip, y = "pointing", True, GROUND + idle(t, k, 10)
        elif t < 30.48:
            g, flip, y = "happy", False, GROUND + idle(t, k, 8)
        elif t < 32.2:
            g, flip, y = ("clap" if bidx(t) % 2 == 0 else "clap_open"), False, GROUND + hop(t, 20)
        else:
            g, flip, y = "jump", False, GROUND + hop(t, 90)
        F.char(cid, x, y, sc, g, emo="happy", gaze="R", sing=True, flip=flip, rot=sway(t + k, 2))
    if gust:
        F.puffs(F.pt("mon", 450, 460), 180, 28.7, 30.4, every=0.08, life=1.1, speed=1100, seed=13)
    F.snow(70, 0.9, wind=(-1200 if gust else 0), seed=6)


DANCERS = [("kid1", 190, 0.82, 1040), ("kid3", 490, 0.82, 1040), ("sanad_w", 790, 0.95, 1070),
           ("mirai_w", 1130, 0.95, 1070), ("kid2", 1430, 0.82, 1040), ("kid4", 1730, 0.82, 1040)]


def shot_dance(F):
    """المشهد 5 (33.9–42.52): رقص جماعي بحركات سهلة متكررة مع الجوقة."""
    t = F.t
    F.bg("village")
    F.cam = (kf(t, [(33.9, 1.0), (37.4, 1.0), (37.6, 1.28), (39.3, 1.28), (39.45, 1.0), (42.5, 1.1)]),
             960, kf(t, [(37.4, 540), (37.6, 640), (39.3, 640), (39.45, 540)]))
    for i, (cid, x, s, y0) in enumerate(DANCERS):
        hero = cid in ("sanad_w", "mirai_w")
        rot, head = 0, "M"
        if t < 35.7:
            g, y = ("jump" if bidx(t) % 2 == 0 else "clap"), y0 + hop(t, 70 * s)
        elif t < 37.54:
            g, y = ("run_a" if bidx(t) % 2 else "run_b"), y0 + hop(t, 40 * s)
        elif t < 39.36:
            if hero:
                g, y = ("hello" if bidx(t) % 2 == 0 else "standing"), y0 + hop(t, 30)
            else:
                g, y = ("clap" if bidx(t) % 2 == 0 else "clap_open"), y0 + hop(t, 18)
        elif t < 41.74:
            g = "wave_b" if (bidx(t) // 2) % 2 else "hello"
            y, rot = y0 + hop(t, 12), sway(t, 6)
            head = "L" if (bidx(t) // 2) % 2 else "R"
        else:
            g, y = "happy", y0 + hop(t, 30)
        F.char(cid, x, y, s, g, head=head, emo="happy", sing=True, rot=rot, gaze=head if head != "M" else "M")
    F.snow(60, 0.6, seed=7, alpha=210)
    F.sparkles(0, 1920, 200, 420, n=10, seed=17)


def shot_house_ext(F):
    """المشهد 7أ (43.4–53.38): وحش البرد يرتجف خارج البيت ثم ينظر من النافذة."""
    t = F.t
    F.bg("house_ext")
    if t < 49.78:
        F.cam = (kf(t, [(43.4, 1.0), (49.7, 1.14)]), 1220, 560)
        x, gz = 1560, "M"
    else:
        F.cam = (kf(t, [(49.78, 1.25), (51.6, 1.5), (53.38, 1.55)]), 1080, 560)
        x, gz = kf(t, [(49.78, 1560), (50.7, 1180)]), "L"
    jump = 0
    for tw in (47.38, 48.30, 48.82, 49.16):
        if within(t, tw, tw + 0.3):
            jump = -60 * math.sin(math.pi * (t - tw) / 0.3)
    walking = within(t, 49.78, 50.7)
    g = "shiver"
    if t > 51.62:
        g = "grab" if t < 52.9 else "shiver"
    F.char("monster", x, 1010 + jump + (hop(t, 18, 2) if walking else 0), 0.85, g, emo="sad" if t < 51.6 else "worried",
           gaze=gz, sing=True, jitter=5, rot=sway(t, 3) if walking else 0, tag="mon")
    mx, my = F.pt("mon", 450, 470)
    if (F.f // 20) % 2 == 0:
        F.spr("puff", mx - 30, my + 10, 0.45, alpha=0.5)
    F.snow(150, 1.1, wind=-150, seed=8)


def room_family(F, pos, poses):
    for cid in ("baba", "mama", "sanad_w", "mirai_w"):
        if cid in pos and cid in poses:
            F.char(cid, pos[cid], GROUND, 1.0, **poses[cid])


def room_base(F, monster=None):
    F.bg("room_out")
    F.snow(60, 0.8, seed=9, alpha=220)
    if monster:
        monster()
    F.bg("room")
    F.fire()
    F.bg("gate")
    F.bg("sofa")


def shot_room(F):
    """المشهد 6 (53.38–65.96): الدفء العائلي: الشال والجوارب والقفازات، والمدفأة خلف حاجز أمان."""
    t = F.t
    room_base(F)
    pos = {"baba": 700, "sanad_w": 1010, "mirai_w": 1330, "mama": 1650}
    b = bidx(t)
    P = {c: {"g": "standing", "emo": "happy", "sing": False} for c in pos}
    for c in pos:
        P[c]["rot"] = sway(t + len(c), 2)
    if t < 55.34:
        F.cam = (kf(t, [(53.38, 1.55), (55.3, 1.7)]), 1330, 600)
        P["mirai_w"].update(g="hold", sing=True)
        P["sanad_w"].update(gaze="R")
    elif t < 57.08:
        F.cam = (kf(t, [(55.34, 1.55), (57.0, 1.7)]), 1010, 620)
        P["sanad_w"].update(g="explain", sing=True)
        P["mirai_w"].update(gaze="L")
    elif t < 58.88:
        F.cam = (1.0, 960, 540)
        for c in ("sanad_w", "mirai_w"):
            P[c].update(g="clap" if (F.f // 5) % 2 else "clap_open", sing=True)
        for c in ("baba", "mama"):
            P[c].update(g="clap" if b % 2 else "clap_open")
    elif t < 60.66:
        F.cam = (kf(t, [(58.88, 1.0), (60.6, 1.08)]), 1100, 560)
        for c in ("sanad_w", "mirai_w"):
            P[c].update(g="jump", sing=True)
        P["baba"].update(g="happy")
        P["mama"].update(g="clap" if b % 2 else "clap_open")
    elif t < 63.8:
        F.cam = (kf(t, [(60.66, 1.1), (61.6, 1.45)]), 640, 600)
        P["baba"].update(g="pointing" if t < 62.46 else ("hello" if b % 2 else "explain"), sing=t >= 62.46,
                         head=("L" if b % 2 else "R") if t >= 63.26 else "M")
        for c in ("sanad_w", "mirai_w"):
            P[c].update(gaze="L", sing=True)
    else:
        F.cam = (kf(t, [(63.8, 1.3), (64.6, 1.0)]), 1100, 560)
        pos["mama"] = kf(t, [(63.8, 1650), (64.6, 1560)])
        P["mama"].update(g="hold", gaze="L")
        P["baba"].update(g="happy", sing=True)
        for c in ("sanad_w", "mirai_w"):
            P[c].update(g="hold" if t > 64.6 else "standing", sing=True, gaze="R")
    for c in pos:
        P[c]["y_add"] = hop(t + len(c) * 0.05, 8)
    for cid in ("baba", "mama", "sanad_w", "mirai_w"):
        p = dict(P[cid])
        ya = p.pop("y_add")
        F.char(cid, pos[cid], GROUND + ya, 1.0, tag=cid, **p)
    if within(t, 58.88, 60.66):
        for c in ("sanad_w", "mirai_w"):
            for hx in (110, 410):
                x, y = F.pt(c, hx, 250)
                F.spr("spark", x, y + 20 * math.sin(t * 8), 0.8, alpha=0.9)
    if P["mama"]["g"] == "hold":
        x, y = F.pt("mama", 300, 790)
        F.spr("mug", x, y, 0.9)
    if t > 64.6:
        for c in ("sanad_w", "mirai_w"):
            x, y = F.pt(c, 260, 690)
            F.spr("mug", x, y, 0.75)
        F.hearts(900, 1450, 520, 64.8, n=6)


def monster_window(F, s, footy, g, emo, x=1500, eyes_closed=False, jitter=0, mouth=None, sing=False):
    def draw():
        F.char("monster", x, footy, s, g, emo=emo, gaze="L", jitter=jitter, eyes_closed=eyes_closed, mouth=mouth,
               sing=sing, rot=sway(F.t, 3), tag="mon")
    return draw


def shot_window(F):
    """المشهد 7ب (65.96–73.04): الوحش عند النافذة يرتجف ويعطس ثم يصغر إلى كرة ثلج مضحكة."""
    t = F.t
    if t < 69.58:
        md = monster_window(F, 0.9, 840, "grab", "sad", jitter=4)
    elif t < 70.6:
        sneeze = t >= 70.42
        md = monster_window(F, 0.9, 840 + (25 if sneeze else -20 * smooth((t - 69.58) / 0.8)), "surprised",
                            "worried", eyes_closed=not sneeze, mouth="D" if sneeze else "X", jitter=2)
        if sneeze:
            F.shake = 6
    else:
        s = kf(t, [(70.6, 0.9), (72.4, 0.26)], ease=lambda u: smooth(u) ** 0.8)
        fy = kf(t, [(70.6, 840), (72.4, 645)])
        md = monster_window(F, s, fy, "shiver" if t < 72.4 else "happy", "surprised" if t < 72.6 else "happy",
                            jitter=6 * (1 - smooth((t - 70.6) / 1.8)))
    room_base(F, md)
    F.cam = (kf(t, [(65.96, 1.45), (69.5, 1.55), (70.5, 1.6), (73.0, 1.5)]), 1290, 470)
    if within(t, 70.42, 71.6):
        mx, my = F.pt("mon", 470, 395)
        F.puffs((mx, my), 200, 70.42, 70.7, every=0.04, life=1.0, speed=700, size=0.8, seed=14, spread_deg=35)
    if within(t, 71.8, 72.9):
        mx, my = F.pt("mon", 450, 600)
        F.puffs((mx, my), -90, 71.8, 72.2, every=0.05, life=0.7, speed=220, size=0.7, seed=15, spread_deg=180)
    for cid, x, k in (("sanad_w", 860, 0), ("mirai_w", 1170, 1)):
        if t < 67.7:
            g, fl = "pointing", True
        elif t < 69.58:
            g, fl = "hello", False
        else:
            g, fl = ("jump" if (bidx(t) + k) % 2 == 0 else "happy"), False
        F.char(cid, x, GROUND + hop(t + k * 0.1, 14), 1.0, g, emo="surprised" if within(t, 70.4, 72.4) else "happy",
               gaze="R", sing=True, flip=fl)


def shot_dance_home(F):
    """المشهد 8أ (73.04–81.68): رقص العائلة ثم عناق «يا سلام»."""
    t = F.t
    room_base(F)
    b = bidx(t)
    if t < 80.64:
        F.cam = (kf(t, [(73.04, 1.0), (76.6, 1.0), (76.8, 1.22), (79.2, 1.22), (79.5, 1.0)]),
                 kf(t, [(76.6, 960), (76.8, 1245), (79.2, 1245), (79.5, 960)]), kf(t, [(76.6, 540), (76.8, 600), (79.2, 600), (79.5, 540)]))
        pos = {"baba": 780, "sanad_w": 1090, "mirai_w": 1400, "mama": 1710}
        for cid, x in pos.items():
            kid = cid in ("sanad_w", "mirai_w")
            rot, head = 0, "M"
            if t < 73.98:
                g, y = ("clap" if b % 2 == 0 else "clap_open"), GROUND + hop(t, 14)
            elif t < 74.8:
                g, y = "jump", GROUND + hop(t, 90 if kid else 50)
            elif t < 76.72:
                g = "wave_b" if (b // 2) % 2 else "hello"
                y, rot = GROUND + hop(t, 10), sway(t, 5)
                head = "L" if (b // 2) % 2 else "R"
            else:
                if kid:
                    g, y = ("jump" if b % 2 == 0 else "happy"), GROUND + hop(t, 70)
                else:
                    g, y = ("clap" if b % 2 == 0 else "clap_open"), GROUND + hop(t, 12)
            F.char(cid, x, y, 1.0, g, head=head, gaze=head, emo="happy", sing=True, rot=rot,
                   eyes_closed=(cid == "baba" and within(t, 74.8, 76.6) and (F.f // 6) % 2 == 0))
    else:
        F.cam = (1.15, 1090, 600)
        u = smooth((t - 80.64) / 0.4)
        F.char("baba", 820, GROUND, 1.0, "hug", emo="happy", eyes_closed=True, sing=True)
        F.char("mama", 1360, GROUND, 1.0, "hug", emo="happy", eyes_closed=True, sing=True)
        F.char("sanad_w", kf(t, [(80.64, 1090), (81.04, 985)]), GROUND + 8, 1.05, "hug", emo="happy", sing=True, eyes_closed=u > 0.9)
        F.char("mirai_w", kf(t, [(80.64, 1400), (81.04, 1195)]), GROUND + 8, 1.05, "hug", emo="happy", sing=True, eyes_closed=u > 0.9)
        F.hearts(800, 1400, 420, 80.8, n=8)


def shot_bye(F):
    """المشهد 8ب (81.68–84.38): «باي باي يا وحش البرد» — الوحش الصغير يلوّح من النافذة."""
    t = F.t
    b = bidx(t)
    md = monster_window(F, 0.26, 645 + hop(t, 10), "hello" if b % 2 == 0 else "happy", "happy", x=1500, sing=True)
    room_base(F, md)
    F.cam = (kf(t, [(81.68, 1.5), (84.3, 1.62)]), 1290, 470)
    for cid, x in (("sanad_w", 860), ("mirai_w", 1170)):
        F.char(cid, x, GROUND + hop(t, 12), 1.0, "hello" if b % 2 == 0 else "explain", emo="happy", gaze="R", sing=True,
               rot=sway(t, 4))


def shot_final(F):
    """الختام (84.38–90.26): لقطة عائلية دافئة وقفزة احتفالية مع آخر كلمة."""
    t = F.t
    b = bidx(t)
    md = monster_window(F, 0.26, 645 + hop(t, 8), "hello" if b % 2 == 0 else "happy", "happy", x=1570)
    room_base(F, md)
    F.cam = (kf(t, [(84.38, 1.22), (86.9, 1.0), (88.0, 1.0), (90.26, 1.06)]), 980, 560)
    jumping = within(t, 86.8, 87.6)
    pos = (("baba", 620, 1.0), ("mama", 1340, 1.0), ("sanad_w", 900, 1.05), ("mirai_w", 1120, 1.05))
    for cid, x, s in pos:
        kid = s > 1
        if jumping:
            u = (t - 86.8) / 0.8
            g, y = "jump", GROUND - (170 if kid else 90) * math.sin(math.pi * u)
        elif t < 86.8:
            g, y = "hug", GROUND + hop(t, 6)
        else:
            g = ("hello" if b % 2 == 0 else "happy") if kid else ("hug" if b % 4 < 2 else "happy")
            y = GROUND + hop(t, 20 if kid else 8)
        F.char(cid, x, y + (8 if kid else 0), s, g, emo="happy", sing=t < 87.3, rot=sway(t, 2.5),
               eyes_closed=(t < 86.8 and not kid and (F.f // 40) % 3 == 0))
    if t < 86.8:
        F.hearts(700, 1400, 380, 84.6, n=10)
    F.burst(1010, 230, 87.0, 1.1, 1.2, n=16, seed=77)
    F.confetti(87.0)
    if t > 89.8:
        a = int(255 * smooth((t - 89.8) / 0.46))
        ImageDraw.Draw(F.c, "RGBA").rectangle((0, 0) + F.c.size, fill=(255, 236, 200, a // 3))


SHOTS = [(0.0, 11.6, shot_hills), (11.6, 19.66, shot_forest), (19.66, 23.26, shot_close), (23.26, 26.92, shot_magic),
         (26.92, 33.9, shot_confront), (33.9, 42.95, shot_dance), (42.95, 53.38, shot_house_ext), (53.38, 65.96, shot_room),
         (65.96, 73.04, shot_window), (73.04, 81.68, shot_dance_home), (81.68, 84.38, shot_bye), (84.38, 99, shot_final)]
BLEND = {42.95: 0.9}       # انتقال سينمائي من الأزرق البارد إلى البرتقالي الدافئ


def render_at(t, f):
    for i, (a, b, fn) in enumerate(SHOTS):
        if a <= t < b:
            F = Frame(t, f)
            fn(F)
            img = F.finish()
            d = BLEND.get(b)
            if d and t > b - d:                          # مزج مع المشهد التالي
                F2 = Frame(t, f)
                SHOTS[i + 1][2](F2)
                u = smooth((t - (b - d)) / d)
                img = Image.blend(img, F2.finish(), u)
                glow = Image.new("RGB", (OUTW, OUTH), (255, 170, 90))
                img = Image.blend(img, glow, 0.35 * math.sin(math.pi * u))
            return img
    raise ValueError(t)


def worker(args):
    f0, f1, out = args
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OUTW}x{OUTH}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", out],
                         stdin=subprocess.PIPE)
    for f in range(f0, f1):
        p.stdin.write(render_at(f / FPS, f).tobytes())
    p.stdin.close()
    p.wait()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--still")
    ap.add_argument("--video")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--vertical", action="store_true", help="نسخة شورتس 1080x1920")
    ap.add_argument("--from", dest="t0", type=float, default=0)
    ap.add_argument("--to", dest="t1", type=float, default=DUR)
    ap.add_argument("out", nargs="?")
    a = ap.parse_args()
    if a.vertical:
        global SS, OUTW, OUTH, VERT, BG
        SS, OUTW, OUTH, VERT, BG = 1.8, 1080, 1920, True, os.path.join(HERE, "bg_18")
    if a.still:
        os.makedirs(a.out, exist_ok=True)
        for s in a.still.split(","):
            t = float(s)
            render_at(t, int(round(t * FPS))).save(os.path.join(a.out, f"t{t:06.2f}.png"))
        return
    f0, f1 = int(a.t0 * FPS), min(NF, int(math.ceil(a.t1 * FPS)))
    tmp = os.path.splitext(a.video)[0] + "_parts"
    os.makedirs(tmp, exist_ok=True)
    n = max(1, a.workers * 3)
    step = math.ceil((f1 - f0) / n)
    jobs = [(s, min(f1, s + step), os.path.join(tmp, f"p{i:03d}.mp4")) for i, s in enumerate(range(f0, f1, step))]
    from multiprocessing import Pool
    with Pool(a.workers) as pool:
        parts = list(pool.imap(worker, jobs))
    lst = os.path.join(tmp, "list.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-ss", f"{a.t0}", "-t", f"{(f1 - f0) / FPS}",
                    "-i", SONG, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-af", f"afade=t=in:d=0.15,afade=t=out:st={max(0, (f1 - f0) / FPS - 0.5)}:d=0.5" if a.t0 > 0 or f1 < NF else "anull", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "-movflags", "+faststart", a.video], check=True)
    print("done", a.video)


if __name__ == "__main__":
    main()
