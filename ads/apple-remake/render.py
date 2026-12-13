"""محرّك «يا تفاحة يا حمرا» (النسخة الأفقية الجديدة، 73.8 ث على أغنية المستخدم).

القصة: تفاحة حمراء وحيدة تبكي ← سند وميراي يدخلان ← حفيف خلف النافورة ← قنفذ يحمل الصفراء على ظهره
← يهزّ ظهره فتقفز إلى الغصن ← نداء هدهد ← الهدهد يحمل الخضراء بمنقاره وينزلها ← الثلاث معاً ورقص
← «اللف لفّة» القنفذ يتدحرج ← كل تفاحة تلمع عند اسمها ← الغروب ← ومضات الألوان ← لقطة الغصن كالبداية.

    python3 render.py --still 1,10,20 DIR
    python3 render.py --check [--from A --to B]
    python3 render.py --video out/x.mp4 --workers 4 --audio out/mix.wav
"""
import argparse
import json
import math
import os
import subprocess
import sys
from functools import lru_cache

from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".claude", "skills", "naatiq", "scripts"))
from rig import Rig  # noqa: E402

FPS, DUR = 30, 73.8
WW, WH = 3200, 1800
KID = 0.62
AK = 0.55                      # مقياس التفاحة (عرضها 165 وحدة)
HK = 0.62                      # القنفذ
BK = 0.6                       # الهدهد
BG2 = os.path.join(HERE, "out", "bg2x")
CHD = os.path.join(HERE, "chars")
SPD = os.path.join(HERE, "sprites")
POS = json.load(open(os.path.join(HERE, "out", "bg", "pos.json")))
SLOTS = [tuple(s) for s in POS["slots"]]          # أصفر، أحمر، أخضر (مراكز التفاحات)
STRIDE = 144
BEAT = 60 / 112

SONG_WORDS = json.load(open(os.path.join(HERE, "words.json")))


# ------------------------------------------------------------------ أدوات زمنية
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def kf(t, keys, ease=True):
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = (t - t0) / max(1e-6, t1 - t0)
            u = smooth(u) if ease else u
            if isinstance(v0, tuple):
                return tuple(a + (b - a) * u for a, b in zip(v0, v1))
            return v0 + (v1 - v0) * u
    return keys[-1][1]


def pulse(t, t0, t1):
    if t < t0 or t > t1:
        return 0.0
    return math.sin(math.pi * (t - t0) / (t1 - t0))


class Path:
    def __init__(self, keys):
        self.k = keys

    def pos(self, t):
        k = self.k
        if t <= k[0][0]:
            return k[0][1], k[0][2]
        for a, b in zip(k, k[1:]):
            if t <= b[0]:
                u = (t - a[0]) / max(1e-6, b[0] - a[0])
                return a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u
        return k[-1][1], k[-1][2]

    def dist(self, t):
        d = 0.0
        for a, b in zip(self.k, self.k[1:]):
            seg = math.hypot(b[1] - a[1], b[2] - a[2])
            if t >= b[0]:
                d += seg
            elif t > a[0]:
                d += seg * (t - a[0]) / (b[0] - a[0])
        return d

    def moving(self, t):
        return any(a[0] < t < b[0] and (a[1], a[2]) != (b[1], b[2]) for a, b in zip(self.k, self.k[1:]))

    def facing(self, t, default="R"):
        last = None
        for a, b in zip(self.k, self.k[1:]):
            if a[0] <= t <= b[0] and b[1] != a[1]:
                return "R" if b[1] > a[1] else "L"
            if b[0] <= t and b[1] != a[1]:
                last = "R" if b[1] > a[1] else "L"
        return last or default


def blink_on(seed, t):
    period = 3.0 + (seed % 7) * 0.23
    f = int(((t + seed * 0.37) % period) * FPS)
    return {0: 1, 1: 2, 2: 2, 3: 3}.get(f, 0)


def singing(t):
    """فم مفتوح/مغلق على مقاطع الكلمات (≈ 8 مقاطع في الثانية) داخل فترات الغناء."""
    for w in SONG_WORDS:
        if w["s"] <= t < w["e"]:
            ph = int((t - w["s"]) * 8)
            return "CDBD"[ph % 4] if ph % 2 == 0 else "B"
    return None


def beat_i(t):
    return int(t / BEAT)


def sunset(t):
    return smooth((t - 52.8) / 5.0)


# ------------------------------------------------------------------ الصور
@lru_cache(maxsize=None)
def bg(name):
    return Image.open(os.path.join(BG2, name + ".png")).convert("RGBA")


@lru_cache(maxsize=None)
def overlay(name):
    im = bg(name)
    bb = im.getchannel("A").getbbox()
    return im.crop(bb), bb[0] / 2, bb[1] / 2


@lru_cache(maxsize=None)
def sprite(name):
    return Image.open(os.path.join(SPD, name + ".png")).convert("RGBA")


@lru_cache(maxsize=64)
def rotated(name, ang, flip=False):
    im = sprite(name)
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return im.rotate(ang, resample=Image.BICUBIC, expand=True) if ang else im


RIGS = {}


def rig(cid):
    if cid not in RIGS:
        RIGS[cid] = Rig(os.path.join(CHD, cid, "character.json"))
    return RIGS[cid]


@lru_cache(maxsize=4096)
def rig_img(cid, g, head, emo, gaze, bl, mouth):
    eyes = f"{emo}_blink_{bl}" if bl else f"{emo}_{gaze}"
    me = "sad" if emo in ("sad", "worried") else "happy"
    return rig(cid).compose({"body": f"{g}/1", "head": head, "eyes": eyes, "mouth": f"{mouth}_{me}"})


@lru_cache(maxsize=512)
def side_img(who, name):
    return Image.open(os.path.join(CHD, "side", who, name + ".png")).convert("RGBA")


@lru_cache(maxsize=8)
def glow_img(col):
    c = {"red": (255, 90, 90), "yellow": (255, 220, 80), "green": (140, 230, 90), "gold": (255, 236, 150)}[col]
    n = 400
    im = Image.new("RGBA", (n, n), c + (0,))
    a = Image.new("L", (n, n), 0)
    d = ImageDraw.Draw(a)
    for r in range(n // 2, 0, -4):
        d.ellipse((n / 2 - r, n / 2 - r, n / 2 + r, n / 2 + r), fill=int(230 * (1 - r / (n / 2)) ** 1.4))
    im.putalpha(a)
    return im


# ------------------------------------------------------------------ الإطار
class Frame:
    def __init__(self, t, cam, size=(1920, 1080), check=False):
        self.t = t
        self.W, self.H = size
        cx, cy, h = cam
        w = h * self.W / self.H
        if w > WW:
            w = WW
            h = w * self.H / self.W
        self.x0 = clamp(cx - w / 2, 0, WW - w)
        self.y0 = clamp(cy - h / 2, 0, WH - h)
        self.f = self.H / h
        self.wv, self.hv = w, h
        self.items = [] if check else None
        x0, y0 = self.x0 * 2, self.y0 * 2
        box = (x0, y0, x0 + w * 2, y0 + h * 2)
        self.c = bg("bg").resize((self.W, self.H), Image.BICUBIC, box=box)
        s = sunset(t)
        if s > 0:
            self.c = Image.blend(self.c, bg("bg_sunset").resize((self.W, self.H), Image.BICUBIC, box=box), s)

    def put(self, im, wx, wy, u, tag=None, alpha=1.0):
        s = u * self.f
        w, h = max(1, round(im.width * s)), max(1, round(im.height * s))
        sx, sy = round((wx - self.x0) * self.f), round((wy - self.y0) * self.f)
        if sx >= self.W or sy >= self.H or sx + w <= 0 or sy + h <= 0:
            return
        cx0, cy0 = max(0, -sx), max(0, -sy)
        cx1, cy1 = min(w, self.W - sx), min(h, self.H - sy)
        part = im.resize((cx1 - cx0, cy1 - cy0), Image.BICUBIC, box=(cx0 / s, cy0 / s, min(im.width, cx1 / s), min(im.height, cy1 / s)))
        if alpha < 1:
            part.putalpha(part.getchannel("A").point(lambda v: int(v * alpha)))
        self.c.alpha_composite(part, (sx + cx0, sy + cy0))
        if self.items is not None and tag:
            m = Image.new("L", (self.W, self.H), 0)
            m.paste(part.getchannel("A").point(lambda v: 255 if v > 90 else 0), (sx + cx0, sy + cy0))
            self.items.append((tag, m))

    def over(self, name):
        im, x, y = overlay(name)
        self.put(im, x, y, 0.5)

    def warm(self):
        """صبغة دافئة للشخصيات أيضاً مع الغروب."""
        s = sunset(self.t)
        if s > 0:
            tint = Image.new("RGBA", self.c.size, (255, 150, 70, int(22 * s)))
            self.c.alpha_composite(tint)

    # ---- الشخصيات
    def kid(self, cid, x, y, g="standing", head="M", emo="happy", gaze="M", sing=True, tag=None, dy=0):
        m = (singing(self.t) if sing else None) or ("X" if emo != "surprised" else "E")
        im = rig_img(cid, g, head, emo, gaze, blink_on(len(cid) * 3 + ord(cid[0]), self.t), m)
        self.put(im, x - 260 * KID, y - 985 * KID + dy, KID, tag or cid)

    def side(self, who, x, y, name):
        self.put(side_img(who, name), x - 260 * KID, y - 985 * KID, KID, who)

    def walker(self, who, path, front):
        t = self.t
        x, y = path.pos(t)
        self.shadow(x, y + 6, 150)
        if path.moving(t):
            i = int(path.dist(t) / STRIDE * 8) % 8
            self.side(who, x, y, f"walk_{path.facing(t)}_{i}")
        else:
            self.kid(who, x, y, *front)

    def apple(self, col, expr, cx, cy, k=AK, rot=0, alpha=1.0, glow=0.0):
        if glow > 0:
            g = glow_img(col)
            gk = k * 1.6 * (0.8 + 0.4 * glow)
            self.put(g, cx - 200 * gk, cy - 200 * gk, gk, alpha=clamp(glow))
        im = rotated(f"apple_{col}_{expr}", round(rot))
        u = k / 2
        self.put(im, cx - im.width * u / 2, cy - im.height * u / 2 + 10 * k, u, alpha=alpha)

    def hedgehog(self, pose, x, bottom, flip=False, rot=0):
        im = rotated(f"hedgehog_{pose}", round(rot), flip)
        u = HK / 2
        if rot:                                   # كرة متدحرجة حول مركز الجسم (175، 175) من 380×260
            dx, dy = (175 - 190) * HK, (175 - 130) * HK
            r = math.radians(rot)
            rx, ry = dx * math.cos(r) + dy * math.sin(r), -dx * math.sin(r) + dy * math.cos(r)
            cx, cy = x - rx, bottom - 100 * HK - ry
            self.put(im, cx - im.width * u / 2, cy - im.height * u / 2, u, "hedge")
        else:
            self.put(im, x - im.width * u / 2, bottom - 240 * HK, u, "hedge")

    def hoopoe(self, pose, x, bottom, flip=False):
        im = rotated(f"hoopoe_{pose}", 0, flip)
        u = BK / 2
        self.put(im, x - im.width * u / 2, bottom - 352 * BK, u, "hoop")

    def shadow(self, x, y, w, a=0.25):
        sh = shadow_img()
        k = w / 200
        self.put(sh, x - 100 * k, y - 20 * k, k, alpha=a)


@lru_cache(maxsize=1)
def shadow_img():
    im = Image.new("RGBA", (200, 40), (40, 25, 15, 0))
    a = Image.new("L", (200, 40), 0)
    ImageDraw.Draw(a).ellipse((0, 0, 200, 40), fill=255)
    im.putalpha(a.filter(ImageFilter.GaussianBlur(6)))
    return im


# ------------------------------------------------------------------ مواضع وحركات
SAN, MIR = (930, 1700), (1310, 1690)
MIRAI_IN = Path([(2.2, -150, MIR[1]), (4.9, MIR[0], MIR[1])])
SANAD_IN = Path([(2.6, -250, SAN[1]), (4.9, SAN[0], SAN[1])])

HEDGE_HOME = (2120, 1470)
HEDGE = Path([(9.3, 1690, 1450), (9.9, 1690, 1300), (10.3, 1720, 1310), (11.4, 1900, 1420), (13.4, HEDGE_HOME[0], HEDGE_HOME[1])])
HOOP_RAIL = (2060, 598)
HOOP_PERCH = (2790, 700)
HOOP_POT = (2640, 1178)


def beak_pos(x, bottom, flip=False):
    """طرف المنقار بالعالم لهدهد مرسوم عند (x، bottom)."""
    bx = (412 - 210) * BK
    return x + (-bx if flip else bx), bottom - 352 * BK + 246 * BK


def hoop_state(t):
    """(وضعية، x، bottom، معكوس، هل يحمل التفاحة)."""
    flap = "fly_up" if int(t * 10) % 2 == 0 else "fly_down"
    if t < 18.5:
        return None
    if t < 19.2:                                    # يهبط من فوق السطح إلى الدرابزين
        u = smooth((t - 18.5) / 0.7)
        return flap, HOOP_RAIL[0] + 260 * (1 - u), HOOP_RAIL[1] - 380 * (1 - u), True, True
    if t < 20.6:
        return "stand", HOOP_RAIL[0], HOOP_RAIL[1], False, True
    if t < 22.8:                                    # يطير إلى فوق الموضع الأخضر
        tx = SLOTS[2][0] - (412 - 210) * BK
        tb = SLOTS[2][1] - 70 * AK - (246 - 352) * BK - 352 * BK + 200
        u = smooth((t - 20.6) / 2.2)
        x = HOOP_RAIL[0] + (tx - HOOP_RAIL[0]) * u
        b = HOOP_RAIL[1] + (tb - HOOP_RAIL[1]) * u - 120 * math.sin(math.pi * u)
        return flap, x, b, False, True
    if t < 24.0:
        tx = SLOTS[2][0] - (412 - 210) * BK
        tb = SLOTS[2][1] - 70 * AK - (246 - 352) * BK - 352 * BK + 200
        u = smooth((t - 22.8) / 1.2)
        return flap, tx + (HOOP_PERCH[0] - tx) * u, tb + (HOOP_PERCH[1] - tb) * u - 80 * math.sin(math.pi * u), False, False
    if t < 50.4:
        hop = 18 * abs(math.sin(math.pi * t / BEAT)) if 28.4 <= t < 44.2 else 0
        return ("fly_up" if (28.4 <= t < 34.7 and beat_i(t) % 2) else "stand"), HOOP_PERCH[0], HOOP_PERCH[1] - hop, True, False
    if t < 52.4:
        u = smooth((t - 50.4) / 2.0)
        return flap, HOOP_PERCH[0] + (HOOP_POT[0] - HOOP_PERCH[0]) * u, HOOP_PERCH[1] + (HOOP_POT[1] - HOOP_PERCH[1]) * u - 100 * math.sin(math.pi * u), True, False
    hop = 16 * abs(math.sin(math.pi * t / BEAT)) if t >= 57.8 else 0
    return ("fly_up" if (57.8 <= t < 66.2 and beat_i(t) % 2) else "stand"), HOOP_POT[0], HOOP_POT[1] - hop, True, False


def hedge_state(t):
    """(وضعية، x، bottom، معكوس، دوران، هل تحمل الصفراء)."""
    if t < 13.4:
        x, y = HEDGE.pos(t)
        if HEDGE.moving(t) and t > 10.0:
            return f"walk_{int(t * 6) % 2}", x, y, False, 0, True
        return "stand", x, y, False, 0, True
    if t < 14.2:
        return "shake", HEDGE_HOME[0], HEDGE_HOME[1], False, 0, t < 14.0
    if 41.1 <= t < 44.2:                             # «اللف لفّة»: يتكوّر ويتدحرج يميناً ثم يعود
        u = (t - 41.1) / 3.1
        x = HEDGE_HOME[0] + 300 * math.sin(math.pi * u)
        return "stand", x, HEDGE_HOME[1], False, -720 * u, False
    hop = 0
    if 28.4 <= t < 41.1 or 57.8 <= t < 66.2:
        hop = 22 * abs(math.sin(math.pi * t / BEAT))
    pose = "shake" if (57.8 <= t < 66.2 and beat_i(t) % 4 == 0) else "stand"
    return pose, HEDGE_HOME[0], HEDGE_HOME[1] - hop, False, 0, False


def apples(t):
    """[(لون، تعبير، cx، cy، دوران، توهّج)] لكل تفاحة ظاهرة."""
    out = []
    sway = 6 * math.sin(t * 2.2)
    sing = singing(t)
    if t < 8.6:
        ex_r = "sad"
    elif t < 9.9:
        ex_r = "surprised"
    elif t < 14.6:
        ex_r = "happy"
    else:
        ex_r = None
    for i, col in enumerate(("yellow", "red", "green")):
        x, y = SLOTS[i]
        rot = sway * (1 if i != 1 else -1)
        glow = 0.0
        jump = 0.0
        if col == "yellow" and t < 15.0:
            continue
        if col == "green" and t < 22.8:
            continue
        if ex_r and col == "red":
            ex = ex_r
            if ex_r == "sad":
                rot = 10 * math.sin(t * 1.6)          # تتلفّت
        elif 34.7 <= t < 36.8 or 71.4 <= t:
            ex = "yum" if sing else "chew"
        elif 24.2 <= t < 27.1:
            ex = "yum" if sing in ("C", "D") else "happy"
        else:
            ex = "sing" if sing in ("C", "D") else "happy"
        # لمعان كل تفاحة عند اسمها
        for tt, c in ((45.7, "red"), (47.7, "yellow"), (49.8, "green"), (66.2, "red"), (66.8, "yellow"), (67.9, "green")):
            if c == col:
                p = pulse(t, tt - 0.1, tt + 1.1)
                glow = max(glow, p)
                jump = max(jump, 40 * pulse(t, tt - 0.1, tt + 0.5))
        out.append((col, ex, x, y - jump, rot, glow))
    return out


def carried_yellow(F, t):
    pose, x, b, flip, rot, carry = hedge_state(t)
    if carry:
        bx, by = x + (170 - 190) * HK, b - (240 - 70) * HK
        F.apple("yellow", "happy" if t > 10.3 else "surprised", bx, by - 150 * AK / 2 * 1.0, rot=4 * math.sin(t * 6))
    elif 14.0 <= t < 15.0:                           # تقفز من الظهر إلى الغصن
        u = smooth((t - 14.0) / 1.0)
        sx, sy = HEDGE_HOME[0] - 20 * HK, HEDGE_HOME[1] - 170 * HK - 75
        tx, ty = SLOTS[0]
        F.apple("yellow", "surprised" if u < 0.7 else "happy", sx + (tx - sx) * u, sy + (ty - sy) * u - 260 * math.sin(math.pi * u), rot=360 * u)


def carried_green(F, t):
    st = hoop_state(t)
    if st is None:
        return
    pose, x, b, flip, carry = st
    if carry:
        bx, by = beak_pos(x, b, flip)
        F.apple("green", "surprised" if t < 20.0 else "happy", bx, by + 160 * AK / 2 + 10, rot=3 * math.sin(t * 5))


def tree_things(F, with_hedge=True, with_hoop=True):
    t = F.t
    for col, ex, x, y, rot, glow in apples(t):
        F.apple(col, ex, x, y, rot=rot, glow=glow)
    if with_hoop and hoop_state(t):
        pose, x, b, flip, carry = hoop_state(t)
        F.hoopoe(pose, x, b, flip)
        carried_green(F, t)
    if with_hedge:
        pose, x, b, flip, rot, carry = hedge_state(t)
        hidden = t < 10.0
        F.shadow(x, b + 4, 190, 0.2) if not hidden else None
        F.hedgehog(pose, x, b, flip, rot)
        carried_yellow(F, t)
        if hidden:
            F.over("fountain_front")


def kid_pose(t, who):
    """(إيماءة، رأس، عاطفة، نظر، إزاحة رأسية) للطفلين بعد الدخول."""
    bounce = 0
    if t < 7.3:
        return ("point_up_R" if who == "mirai" else "standing"), "R", "happy" if t < 6.4 else "sad", "R", 0
    if t < 11.3:
        return "standing", "R", "surprised", "R", 0
    if t < 13.6:
        return ("reach_R" if who == "mirai" else "hello"), "R", "surprised" if t < 12.2 else "happy", "R", 0
    if t < 15.8:
        return "happy", "R", "happy", "R", 0
    if t < 19.0:                                     # ميراي تبحث بعينيها يميناً ويساراً
        if who == "mirai":
            gz = "L" if int((t - 15.8) / 0.8) % 2 == 0 else "R"
            return "standing", gz if gz != "M" else "M", "worried" if t < 18.3 else "surprised", gz, 0
        return "standing", "R", "happy", "R", 0
    if t < 24.2:
        return ("point_up_R" if who == "mirai" else "hello"), "R", "surprised" if t < 21.5 else "happy", "R", 0
    if t < 28.4:
        return "hips", "M", "happy", "M", 0
    b = beat_i(t)
    if 28.4 <= t < 36.8 or 57.8 <= t < 64.0:
        g = "dance_a" if (b // 2) % 2 == 0 else "dance_b"
        if who == "mirai":
            g = "dance_b" if g == "dance_a" else "dance_a"
        return g, "M", "happy", "M", -18 * abs(math.sin(math.pi * t / BEAT))
    if 36.8 <= t < 44.2:
        return "hips", "M", "happy", "M", -12 * abs(math.sin(math.pi * t / BEAT))
    if 64.0 <= t < 66.2:
        return "happy", "M", "happy", "M", 0
    return "happy" if b % 4 < 2 else "hips", "M", "happy", "M", -10 * abs(math.sin(math.pi * t / BEAT))


def kids(F, sing=True):
    t = F.t
    if t < 4.9:
        for who, p in (("sanad", SANAD_IN), ("mirai", MIRAI_IN)):
            F.walker(who, p, ("standing", "R", "happy", "R"))
        return
    for who, (x, y) in (("sanad", SAN), ("mirai", MIR)):
        g, head, emo, gz, dy = kid_pose(t, who)
        if 36.8 <= t < 41.1:                          # «خطوة خطوة»: خطوات جانبية متزامنة
            x += 50 * math.sin(math.pi * (t - 36.8) / (2 * BEAT))
        F.shadow(x, y + 6, 150)
        F.kid(who, x, y, g, head, emo, gz, sing=sing, dy=dy)


def scene(F, kids_on=True):
    tree_things(F)
    if kids_on:
        kids(F)
    F.warm()


# ------------------------------------------------------------------ اللقطات (ز، ز، دالة، كاميرا)
BR = (2420, 985)
CU_BRANCH = [(0, (2420, 990, 380)), (1, (2420, 992, 350))]


def cam(t0, t1, a, b):
    return [(t0, a), (t1, b)]


def shot_scene(F):
    scene(F)


def shot_branch(F):
    tree_things(F, with_hedge=False, with_hoop=False)
    F.warm()


SHOTS = [
    (0.0, 2.2, shot_branch, cam(0.0, 2.2, (2420, 990, 380), (2420, 995, 340))),
    (2.2, 5.4, shot_scene, cam(2.2, 5.4, (900, 1300, 900), (1250, 1300, 880))),
    (5.4, 7.3, shot_scene, cam(5.4, 7.3, (1900, 1150, 1360), (1900, 1150, 1300))),
    (7.3, 9.2, shot_branch, cam(7.3, 9.2, (2420, 990, 400), (2380, 1000, 380))),
    (9.2, 11.3, shot_scene, cam(9.2, 11.3, (1700, 1250, 600), (1760, 1260, 640))),
    (11.3, 13.6, shot_scene, cam(11.3, 13.6, (1500, 1340, 960), (1600, 1340, 940))),
    (13.6, 15.8, shot_scene, cam(13.6, 15.8, (2300, 1180, 820), (2330, 1170, 780))),
    (15.8, 19.0, shot_scene, cam(15.8, 19.0, (1130, 1330, 820), (1150, 1320, 780))),
    (19.0, 21.5, shot_scene, cam(19.0, 21.5, (2150, 560, 520), (2200, 600, 560))),
    (21.5, 24.2, shot_scene, cam(21.5, 24.2, (2450, 880, 820), (2500, 900, 800))),
    (24.2, 26.4, shot_branch, cam(24.2, 26.4, (2420, 985, 480), (2420, 985, 440))),
    (26.4, 28.4, shot_scene, cam(26.4, 28.4, (1130, 1330, 760), (1130, 1330, 720))),
    (28.4, 30.4, shot_scene, cam(28.4, 30.4, (1900, 1120, 1400), (1900, 1130, 1340))),
    (30.4, 32.4, shot_scene, cam(30.4, 32.4, (1130, 1330, 860), (1150, 1330, 820))),
    (32.4, 34.7, shot_scene, cam(32.4, 34.7, (2420, 1100, 900), (2440, 1100, 860))),
    (34.7, 36.8, shot_branch, cam(34.7, 36.8, (2420, 985, 460), (2420, 985, 420))),
    (36.8, 39.0, shot_scene, cam(36.8, 39.0, (1900, 1120, 1400), (1880, 1130, 1350))),
    (39.0, 41.1, shot_scene, cam(39.0, 41.1, (1130, 1330, 860), (1130, 1330, 820))),
    (41.1, 44.2, shot_scene, cam(41.1, 44.2, (2250, 1300, 760), (2300, 1300, 760))),
    (44.2, 46.6, shot_branch, cam(44.2, 46.6, (SLOTS[1][0], SLOTS[1][1], 250), (SLOTS[1][0], SLOTS[1][1], 225))),
    (46.6, 48.8, shot_branch, cam(46.6, 48.8, (SLOTS[0][0], SLOTS[0][1], 250), (SLOTS[0][0], SLOTS[0][1], 225))),
    (48.8, 50.4, shot_branch, cam(48.8, 50.4, (SLOTS[2][0], SLOTS[2][1], 250), (SLOTS[2][0], SLOTS[2][1], 230))),
    (50.4, 52.8, shot_scene, cam(50.4, 52.8, (2650, 960, 820), (2600, 1000, 800))),
    (52.8, 55.2, shot_scene, cam(52.8, 55.2, (1900, 1130, 1380), (1900, 1130, 1320))),
    (55.2, 57.8, shot_branch, cam(55.2, 57.8, (2420, 985, 480), (2420, 990, 430))),
    (57.8, 60.4, shot_scene, cam(57.8, 60.4, (1900, 1120, 1400), (1900, 1130, 1340))),
    (60.4, 62.4, shot_scene, cam(60.4, 62.4, (1130, 1330, 860), (1150, 1330, 820))),
    (62.4, 64.0, shot_scene, cam(62.4, 64.0, (2420, 1120, 900), (2440, 1110, 860))),
    (64.0, 66.2, shot_scene, cam(64.0, 66.2, (1850, 1140, 1380), (1850, 1140, 1320))),
    (66.2, 68.9, shot_branch, cam(66.2, 68.9, (2420, 985, 480), (2420, 985, 460))),
    (68.9, 71.4, shot_scene, cam(68.9, 71.4, (1900, 1130, 1360), (2100, 1100, 1100))),
    (71.4, 73.8, shot_branch, cam(71.4, 73.8, (2420, 990, 420), (2420, 995, 380))),
]


def shot_at(t):
    for s in SHOTS:
        if s[0] <= t < s[1]:
            return s
    return SHOTS[-1]


def camera(t):
    return kf(t, shot_at(t)[3])


def render(t, check=False, size=(1920, 1080)):
    F = Frame(t, camera(t), size, check)
    shot_at(t)[2](F)
    # ومضة لونية خفيفة على الشاشة كلها عند «حمرة! صفرة! خضرة!» الأخيرة
    for tt, c in ((66.2, (255, 80, 80)), (66.8, (255, 220, 60)), (67.9, (120, 220, 90))):
        p = pulse(t, tt, tt + 0.35)
        if p > 0 and not check:
            F.c.alpha_composite(Image.new("RGBA", F.c.size, c + (int(50 * p),)))
    return F


def frame_times(a, b):
    return [i / FPS for i in range(int(round(a * FPS)), int(round(b * FPS)))]


# ------------------------------------------------------------------ فحص المسافات
GAP = 8


def check(step=1 / 6, a=0.0, b=DUR):
    ts = [a + i * step for i in range(int((b - a) / step))]
    bad = {}
    for t in ts:
        F = render(t, check=True, size=(960, 540))
        by = {}
        for tag, m in F.items:
            by[tag] = ImageChops.lighter(by[tag], m) if tag in by else m
        tags = sorted(by)
        for i, x in enumerate(tags):
            dx = by[x].filter(ImageFilter.MaxFilter(2 * GAP + 1))
            for y in tags[i + 1:]:
                if ImageChops.multiply(dx, by[y]).getbbox():
                    bad.setdefault((x, y), []).append(round(t, 2))
    for (x, y), tl in bad.items():
        print(f"✗ {x} ↔ {y}: {tl[0]}…{tl[-1]} ({len(tl)})")
    print(f"— فحص المسافات: {sum(map(len, bad.values()))} لحظة")
    return not bad


def _worker(args):
    a, b, d = args
    for t in frame_times(a, b):
        i = int(round(t * FPS))
        render(t).c.convert("RGB").save(os.path.join(d, f"{i:05d}.png"), compress_level=1)


def video(out, a=0.0, b=DUR, workers=4, audio=None):
    d = out + ".frames"
    os.makedirs(d, exist_ok=True)
    from multiprocessing import Pool
    n = max(1, workers)
    step = (b - a) / (n * 4)
    jobs = [(a + i * step, min(b, a + (i + 1) * step), d) for i in range(n * 4)]
    with Pool(n) as p:
        p.map(_worker, jobs)
    first = int(round(a * FPS))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-start_number", str(first), "-i", os.path.join(d, "%05d.png")]
    if audio:
        cmd += ["-ss", str(a), "-i", audio, "-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium", out]
    subprocess.run(cmd, check=True)
    print("←", out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--still")
    ap.add_argument("dir", nargs="?")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--video")
    ap.add_argument("--from", dest="a", type=float, default=0.0)
    ap.add_argument("--to", dest="b", type=float, default=DUR)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--step", type=float, default=1 / 6)
    ap.add_argument("--audio")
    a = ap.parse_args()
    if a.check:
        sys.exit(0 if check(a.step, a.a, a.b) else 1)
    if a.still:
        os.makedirs(a.dir, exist_ok=True)
        for t in [float(x) for x in a.still.split(",")]:
            render(t).c.convert("RGB").save(os.path.join(a.dir, f"s{t:05.2f}.jpg"), quality=88)
        return
    if a.video:
        video(a.video, a.a, a.b, a.workers, a.audio)


if __name__ == "__main__":
    main()
