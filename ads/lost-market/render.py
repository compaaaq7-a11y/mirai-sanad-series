"""«سند يضيع في السوق» — محرّك المشاهد ثنائي الأبعاد (شخصيات العائلة الثابتة + متتاليات المشي بالهيكل + خلفيات السوق).

    python3 render.py --still 5,12,17,25,39,46,53,58 out_dir   # صور ثابتة للمراجعة
    python3 render.py --check                                 # فحص المسافات والتلامس (كل ⅙ ثانية)
    python3 render.py --video out.mp4 [--audio score.wav] [--from 0 --to 63]
بلا كلام ولا نص على الشاشة. الاتجاه يتبع المشي: يميناً جانبي يمين، يساراً جانبي يسار، ابتعاداً من الخلف.
"""
import argparse
import json
import math
import os
import subprocess
import sys
from functools import lru_cache

from PIL import Image, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".claude", "skills", "naatiq", "scripts"))
from rig import Rig  # noqa: E402

W, H, FPS, DUR = 1920, 1080, 30, 63.0
BG = os.path.join(HERE, "bg")
CH = os.path.join(HERE, "chars")
META = json.load(open(os.path.join(BG, "meta.json")))
SHOTS = [(0, 14.5, "enter"), (14.5, 36, "lost"), (36, 42.6, "back"), (42.6, 51, "kneel"), (51, 55.5, "hands"), (55.5, 63, "away")]
ALLOWED = [                                  # التلامس الذي يطلبه النص فقط
    ("sanad", "mama", 0, 12.3),             # يدٌ بيد، ثم لحظة الإفلات حتى يبتعدا
    ("sanad", "mirai", 0, 11.5),            # يمشيان على جانبي الأم: يد سند تقترب من ضفيرة ميراي ظاهرياً (≥ 12 بكسل) دون تلامس
    ("mirai", "mama", 0, 14.5),
    ("mirai", "mama", 36, 42.6),
    ("sanad", "mama", 42.6, 51),            # يدها على كتفه
    ("sanad", "mama", 51, 63),              # يدٌ بيد حتى النهاية
    ("mirai", "mama", 51, 63),
]
GAP = 14
# مراسي اللوحات بالوحدات: خطّ الكاحل، وورك المشي الجانبي
ANKLE = {"sanad": 985, "mirai": 985, "mama": 1440, "mama_kneel": 1450}
HIP = {("kid", "R"): 262, ("kid", "L"): 258, ("mama", "R"): 300, ("mama", "L"): 300}
CAD_M = 0.85                                 # دورات مشي الأم في الثانية
CAD_K = CAD_M * 84 / 58                      # الطفلان: خطوة أقصر وإيقاع أسرع بالسرعة نفسها
STEP_M = 84


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def kf(t, keys):
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * smooth((t - t0) / max(1e-6, t1 - t0))
    return keys[-1][1]


def at(t, keys):
    """قيمة متقطّعة: آخر مفتاح زمنه ≤ t."""
    v = keys[0][1]
    for k, val in keys:
        if t >= k:
            v = val
    return v


def phase(t, cad, off=0.0):
    return int(((t * cad + off) % 1.0) * 8) % 8


# ------------------------------------------------------------------ الصور
RIGS = {}


def rig(cid):
    if cid not in RIGS:
        RIGS[cid] = Rig(os.path.join(CH, cid, "character.json"))
    return RIGS[cid]


def blink(cid, t):
    period = 3.1 + (sum(map(ord, cid)) % 7) * 0.2
    f = int(((t + len(cid) * 0.37) % period) * FPS)
    return {0: 1, 1: 2, 2: 2, 3: 3}.get(f, 0)


@lru_cache(maxsize=800)
def front_img(cid, g, head, emo, gaze, s, bl):
    eyes = f"{emo}_blink_{bl}" if bl else f"{emo}_{gaze}"
    memo = "sad" if emo in ("sad", "worried", "angry") else "happy"
    im = rig(cid).compose({"body": f"{g}/1", "head": head, "eyes": eyes, "mouth": f"X_{memo}"})
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)


@lru_cache(maxsize=800)
def seq_img(name, i, s):
    im = Image.open(os.path.join(CH, "seq", f"{name}_{i}.png")).convert("RGBA")
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)


@lru_cache(maxsize=None)
def png(name):
    return Image.open(os.path.join(BG, name + ".png")).convert("RGBA")


@lru_cache(maxsize=1024)
def spr(name, scale, rot):
    im = png("spr_" + name)
    if scale != 1:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    return im


class Frame:
    def __init__(self, t, check=False):
        self.t = t
        self.c = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        self.items = [] if check else None
        self.occ = Image.new("L", (W, H), 0)

    def _put(self, im, x, y, tag, under=False, clip=None):
        x, y = int(round(x)), int(round(y))
        w, h = im.size
        x0, y0, x1, y1 = max(0, x, clip or 0), max(0, y), min(W, x + w), min(H, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        part = im.crop((x0 - x, y0 - y, x1 - x, y1 - y))
        box = (x0, y0, x1, y1)
        if under:
            part = part.copy()
            part.putalpha(ImageChops.multiply(part.getchannel("A"), ImageChops.invert(self.occ.crop(box))))
        else:
            self.occ.paste(ImageChops.lighter(self.occ.crop(box), part.getchannel("A")), box)
        self.c.alpha_composite(part, (x0, y0))
        if self.items is not None and tag:
            m = Image.new("L", (W // 2, H // 2), 0)
            a = part.getchannel("A").point(lambda v: 255 if v > 90 else 0)
            m.paste(a.resize((max(1, a.width // 2), max(1, a.height // 2))), (x0 // 2, y0 // 2))
            self.items.append((tag, m))

    def bg(self, name):
        self.c.alpha_composite(png(name))

    def front(self, cid, left, ankle_y, s, g="standing", head="M", emo="happy", gaze="M", dy=0.0):
        """شخصية أمامية: left حافّة لوحتها اليسرى على الشاشة، وخطّ كاحلها على ankle_y."""
        im = front_img(cid, g, head, emo, gaze, round(s, 4), blink(cid, self.t))
        self._put(im, left, ankle_y - ANKLE[cid] * s + dy, cid.split("_")[0])

    def walker(self, name, i, hip_x, ankle_y, s):
        """متتالية مشي جانبية: hip_x موضع الورك على الشاشة."""
        who = name.split("_")[0]
        side = "L" if name.endswith("L") else "R"
        im = seq_img(name, i, round(s, 4))
        hip = HIP[("mama" if who == "mama" else "kid", side)]
        self._put(im, hip_x - hip * s, ankle_y - ANKLE[who] * s, who)

    def backer(self, name, i, left, ankle_y, s):
        who = name.split("_")[0]
        im = seq_img(name, i, round(s, 4))
        self._put(im, left, ankle_y - ANKLE[who] * s, who)

    def obj(self, name, x, y, scale=1.0, rot=0):
        im = spr(name, round(scale, 3), int(rot) % 360)
        self._put(im, x - im.width / 2, y - im.height / 2, None)

    def shadow(self, x, y, w, clip=None):
        im = spr("shadow", round(w / 200, 3), 0)
        self._put(im, x - im.width / 2, y - im.height / 2, None, under=True, clip=clip)


def pinwheels(F, key, speed, skip=()):
    for k, (x, y, r, ci) in enumerate(META[key]):
        if k in skip:
            continue
        rot = -(F.t * speed * 360 + k * 37)
        F.obj(f"pin{ci}", x, y, (2 * r) / 176, rot)


# ------------------------------------------------------------------ الزحام: باعة خلف بسطاتهم ومارّة في ممرّات (وجوه معتمدة: ads/characters/2d/extras)
EX = os.path.join(CH, "extras")
EX_ANKLE = 1440
LANE_V = 4 * 87 * 0.8              # سرعة المشي على الشاشة لكل وحدة مقياس
VENDORS = {"wide": [("m1", 350, 815, 0.30), ("m2", 985, 815, 0.30), ("w1", 1590, 815, 0.30)],
           "stall": [("m2", 112, 930, 0.46)]}
LANES = {   # المفتاح: (خطّ الكاحل، المقياس، الاتجاه، [(الوجه، الإزاحة)]) — كل ممرّ بسرعة واحدة فلا يتلاحق أهله
    "wide": {"a": (850, 0.31, 1, [("m3", 0), ("w2", 670), ("m5", 1340), ("w5", 2010)]),
             "b": (900, 0.35, -1, [("w3", 300), ("m4", 1190), ("w4", 2080)])},
    "stall": {"a": (780, 0.40, 1, [("w5", 100), ("m3", 980), ("w2", 1860)]),
              "b": (830, 0.44, -1, [("m4", 400), ("w3", 1290), ("m5", 2180)])},
}
STALL_CLIP = 868                    # المارّة في لقطة البسطة يظهرون من خلف جدارها


@lru_cache(maxsize=3000)
def ex_img(eid, view, s):
    im = Image.open(os.path.join(EX, eid, view + ".png")).convert("RGBA")
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)


def extra(F, eid, view, cx, ankle_y, s, tag, clip=None):
    F._put(ex_img(eid, view, round(s, 3)), cx - 300 * s, ankle_y - EX_ANKLE * s, tag, clip=clip)


def ex_walk(F, eid, d, x, ank, s, v, tag, k=0, clip=None, shadow=True):
    cad = v / (4 * (90 if eid[0] == "m" else 84) * s)
    if shadow:
        F.shadow(x, ank + 55 * s, 420 * s, clip)
    extra(F, eid, f"side_{'R' if d > 0 else 'L'}_{phase(F.t, cad, k * 0.37)}", x, ank, s, tag, clip)


def vendors(F, bgname):
    for eid, cx, ank, s in VENDORS[bgname]:
        extra(F, eid, "front", cx, ank + 4 * s * math.sin(F.t * 1.3 + cx), s, f"v{eid}")
    F.c.alpha_composite(png(bgname + "_fg"))


def lanes(F, bgname, clip=None):
    span = W + 760
    for key, (ank, s, d, roster) in LANES[bgname].items():
        v = LANE_V * s
        for k, (eid, off) in enumerate(roster):
            x = (off + d * v * F.t) % span - 380
            ex_walk(F, eid, d, x, ank, s, v, f"x{key}{k}", k, clip)


def group(F, t0, x0, d, ank, s, cad, roster, key):
    """مجموعة مارّة في الممرّ القريب: x0 موضع أوّلهم عند t0."""
    v = 4 * 87 * cad * s
    for k, (eid, off) in enumerate(roster):
        x = x0 - d * off + d * v * (F.t - t0)
        if -400 < x < W + 400:
            ex_walk(F, eid, d, x, ank, s, v, f"x{key}{k}", k, shadow=False)


# ------------------------------------------------------------------ اللقطات
S1, A1 = 0.40, 985                # الشارع العريض: المقياس وخطّ الكاحل
S2, A2 = 0.62, 1030               # بسطة الدوّارات
V = 4 * STEP_M * CAD_M * S1       # سرعة المشي على الشاشة (بكسل/ثانية) في الشارع العريض
OFF = 194                         # المسافة بين ورك الأم وورك كل طفل (وحدات)
RELEASE = 11.5                    # لحظة إفلات سند يد أمه


def shot_enter(F):
    t = F.t
    F.bg("wide")
    vendors(F, "wide")
    pinwheels(F, "wide_pins", kf(t, [(0, 0.4), (9.0, 0.4), (10.0, 2.2), (14.5, 1.4)]))
    lanes(F, "wide")
    xm = -260 + V * t
    xs = (-260 + V * RELEASE) - OFF * S1 if t >= RELEASE else xm - OFF * S1
    xi = xm + OFF * S1
    for x, w in ((xi, 120), (xm, 170), (xs, 120)):
        F.shadow(x, A1 + 22, w)
    F.walker("mirai_holdR", phase(t, CAD_K, 0.5), xi, A1, S1)
    F.walker("mama_hold2R" if t < RELEASE else "mama_hold1R", phase(t, CAD_M), xm, A1, S1)
    if t < RELEASE:
        F.walker("sanad_holdR", phase(t, CAD_K, 0.25), xs, A1, S1)
    else:
        F.walker("sanad_standR", 0, xs, A1, S1)
    # الزحام يعبر بين سند وأمّه بعد أن أفلت يدها: سبب الضياع
    group(F, 9.0, 1878, -1, 1080, 0.48, 1.0, [("m5", 0), ("w4", 250), ("m3", 520)], "n")


SANAD_STALL_X = 1240               # مركز سند أمام البسطة (اللقطة المتوسّطة)


# اللحظة الطريفة: ريح تطيّر دوّارة من الحامل فتحطّ على رأس سند وتدور، فيضحك، ثم تعيدها الريح إلى مكانها
GAG = (17.0, 18.2, 19.4, 20.2)          # إقلاع، هبوط على الرأس، إقلاع، عودة
GAG_PIN = 8


def gag_pin(F, head_xy):
    t = F.t
    t0, t1, t2, t3 = GAG
    if not (t0 <= t < t3):
        return False
    x0, y0, r, ci = META["stall_pins"][GAG_PIN]
    hx, hy = head_xy
    if t < t1:
        u = (t - t0) / (t1 - t0)
        x, y = x0 + (hx - x0) * u, y0 + (hy - y0) * u - 260 * math.sin(math.pi * u) + 18 * math.sin(u * 19)
        sc, spin = 1 - 0.25 * u, 3.0
    elif t < t2:
        x, y, sc, spin = hx, hy, 0.75, 1.6
    else:
        u = (t - t2) / (t3 - t2)
        x, y = hx + (x0 - hx) * u, hy + (y0 - hy) * u - 220 * math.sin(math.pi * u)
        sc, spin = 0.75 + 0.25 * u, 3.0
    F.obj(f"pin{ci}", x, y, (2 * r) / 176 * sc, -(t * spin * 360))
    return True


RUNS = [(22.4, 23.8, 1240, 1600), (25.6, 27.55, 1600, 1100)]     # هرعٌ يميناً ثم يساراً يبحث عن أمّه
CAD_RUN = 1.79                                                     # خطوات سريعة: 4×58×1.79×0.62 ≈ 257 بكسل/ث


def lost_x(t):
    x = 1240
    for t0, t1, x0, x1 in RUNS:
        if t >= t1:
            x = x1
        elif t >= t0:
            return x0 + (x1 - x0) * (t - t0) / (t1 - t0), (1 if x1 > x0 else -1)
    return x, 0


def shot_lost(F):
    t = F.t
    F.bg("stall")
    vendors(F, "stall")
    pinwheels(F, "stall_pins", 0.6 if t < 20 else 0.25, (GAG_PIN,) if GAG[0] <= t < GAG[3] else ())
    lanes(F, "stall", STALL_CLIP)
    x, run = lost_x(t)
    if run:
        F.shadow(x, A2 + 30, 200)
        F.walker("sanad_runR" if run > 0 else "sanad_runL", phase(t, CAD_RUN), x, A2, S2)
    else:
        head = at(t, [(14.5, "L"), (17.0, "M"), (19.4, "L"), (20.0, "M"), (20.8, "R"), (21.4, "L"), (21.9, "R"),
                      (23.8, "L"), (24.2, "R"), (24.6, "L"), (25.0, "R"),
                      (27.55, "R"), (28.4, "L"), (29.4, "R"), (30.4, "M"), (31.0, "L"), (32.2, "R"), (33.5, "M")])
        gaze = at(t, [(14.5, "L"), (17.0, "M"), (19.4, "L"), (20.0, "R"), (20.8, "R"), (21.4, "L"), (21.9, "R"),
                      (23.8, "L"), (24.2, "R"), (24.6, "L"), (25.0, "R"),
                      (27.55, "R"), (28.4, "L"), (29.4, "R"), (30.4, "M"), (31.0, "L"), (32.2, "R"), (33.5, "M")])
        emo = at(t, [(14.5, "happy"), (15.3, "surprised"), (16.6, "happy"), (18.2, "surprised"), (18.6, "happy"),
                     (19.4, "surprised"), (19.9, "happy"), (20.6, "surprised"), (21.4, "worried"),
                     (23.8, "surprised"), (24.2, "worried"), (27.55, "worried"), (29.6, "sad"), (31.0, "worried"),
                     (33.5, "sad"), (35.0, "worried")])
        g = at(t, [(14.5, "standing"), (15.3, "pointing"), (17.0, "standing"), (19.4, "pointing"), (20.2, "standing"), (21.4, "worried"), (23.8, "panic"),
                   (25.3, "worried"), (27.55, "panic"), (28.6, "worried"), (33.5, "standing")])
        afraid = 21.4 <= t < 33.5
        shake = 3.0 * math.sin(t * 46) if afraid else 0.0       # ارتجاف خفيف من الخوف
        F.shadow(x, A2 + 30, 210)
        left = x - 260 * S2 + shake
        bob = -10 * abs(math.sin((t - 18.6) * 9)) if 18.6 <= t < 19.4 else 0.0     # يضحك
        F.front("sanad", left, A2, S2, g, head, emo, gaze, dy=bob)
        gag_pin(F, (x + 6, A2 - (ANKLE["sanad"] - 60) * S2 + bob))
        if 23.8 <= t < 25.6 or 27.55 <= t < 31.0:              # قطرات عرق تتطاير بجانب رأسه (بعيداً عن الوجه)
            for k, (ux, uy) in enumerate(((470, 150), (40, 210))):
                u = ((t * 1.6 + k * 0.5) % 1.0)
                F.obj("sweat", left + (ux + (1 if ux > 260 else -1) * 30 * u) * S2, A2 - (ANKLE["sanad"] - uy) * S2 + 40 * u * S2,
                      0.9 * S2 * (1.2 - 0.4 * u))
    # مارّة قريبون يعبرون أمامه (السوق مزدحم ولا أحد يعرفه)
    group(F, 24.6, 1240, 1, 1150, 0.70, 1.2, [("m4", 0)], "n")
    group(F, 30.6, 1240, -1, 1150, 0.70, 1.2, [("w4", 0)], "o")


SANAD_WIDE_X = -260 + V * RELEASE - OFF * S1      # حيث توقّف سند في الشارع العريض


MOM_STOP = 1330


def shot_back(F):
    t = F.t
    F.bg("wide")
    vendors(F, "wide")
    pinwheels(F, "wide_pins", 0.3)
    lanes(F, "wide")
    xm = max(MOM_STOP, 2250 - V * (t - 36))
    walking = xm > MOM_STOP
    xi = xm - OFF * S1
    F.shadow(SANAD_WIDE_X, A1 + 22, 120)
    F.shadow(xm, A1 + 22, 170)
    F.shadow(xi, A1 + 22, 120)
    head = at(t, [(36, "R"), (39.2, "M")])
    gaze = at(t, [(36, "R"), (39.2, "M"), (40.6, "R")])
    emo = at(t, [(36, "worried"), (37.6, "surprised"), (38.6, "happy")])
    g = at(t, [(36, "worried"), (38.8, "happy"), (40.6, "standing")])
    F.front("sanad", SANAD_WIDE_X - 260 * S1, A1, S1, g, head, emo, gaze)
    i_m, i_k = (phase(t, CAD_M), phase(t, CAD_K, 0.5)) if walking else (2, 2)
    F.walker("mirai_holdL", i_k, xi, A1, S1)
    F.walker("mama_hold1L", i_m, xm, A1, S1)


def shot_kneel(F):
    t = F.t
    F.bg("stall")
    vendors(F, "stall")
    pinwheels(F, "stall_pins", 0.25)
    lanes(F, "stall", STALL_CLIP)
    lx = 700
    ls, li = lx + 452 * S2, lx + 1012 * S2
    F.shadow(lx + 300 * S2, A2 + 30, 330)
    F.shadow(ls + 260 * S2, A2 + 30, 210)
    F.shadow(li + 260 * S2, A2 + 30, 200)
    F.front("mama_kneel", lx, A2, S2, "pat", "R", "happy", "R")
    F.front("sanad", ls, A2, S2, "standing", "L", at(t, [(42.6, "sad"), (44.0, "happy")]), "L")
    F.front("mirai", li, A2, S2, "standing", "L", "happy", "L")


def shot_hands(F):
    t = F.t
    F.bg("stall")
    vendors(F, "stall")
    pinwheels(F, "stall_pins", 0.25)
    lanes(F, "stall", STALL_CLIP)
    mx = 960 - 305 * S2
    ls, li = mx + 388 * S2, mx - 298 * S2
    for x, w in ((li + 260 * S2, 200), (mx + 300 * S2, 280), (ls + 260 * S2, 210)):
        F.shadow(x, A2 + 30, w)
    F.front("mirai", li, A2, S2, "hold_r", "R", "happy", "R")
    F.front("mama", mx, A2, S2, "hold2", "M", "happy", at(t, [(51, "M"), (52.6, "R")]))
    F.front("sanad", ls, A2, S2, "hold_l", "L", "happy", "L")


def shot_away(F):
    t = F.t
    F.bg("street")
    z = 1 + (t - 55.5) * 0.2
    for k, (eid, d, x0) in enumerate((("m4", 1, 700), ("w5", -1, 1250))):      # عابران بعيدان عرضاً
        ex_walk(F, eid, d, x0 + d * LANE_V * 0.131 * (t - 55.5), 679, 0.131, LANE_V * 0.131, f"x{'gh'[k]}", k)
    for k, (eid, dz, xo) in enumerate((("w2", 2.2, -120), ("m3", 1.3, 380), ("w3", 0.7, -520))):   # مارّة يسبقونهم في الزقاق
        zz = z + dz
        sc = 0.55 / zz
        F.shadow(960 + xo / zz, 560 + 500 / zz + 55 * sc, 420 * sc)
        extra(F, eid, f"back_{phase(t, 0.85, k * 0.3)}", 960 + xo / zz, 560 + 500 / zz, sc, f"x{'pqr'[k]}")
    s = 0.55 / z
    ay = 560 + 500 / z
    mx = 960 - 305 * s
    for x, w in ((mx - 298 * s + 260 * s, 300 * s), (mx + 300 * s, 420 * s), (mx + 388 * s + 260 * s, 300 * s)):
        F.shadow(x, ay + 40 * s, w)
    F.backer("mirai_backR", phase(t, CAD_K, 0.5), mx - 298 * s, ay, s)
    F.backer("mama_back2", phase(t, CAD_M), mx, ay, s)
    F.backer("sanad_backL", phase(t, CAD_K), mx + 388 * s, ay, s)


SHOT_FN = {"enter": shot_enter, "lost": shot_lost, "back": shot_back, "kneel": shot_kneel, "hands": shot_hands, "away": shot_away}


def render(t, check=False):
    F = Frame(t, check)
    name = next(n for a, b, n in SHOTS if a <= t < b) if t < DUR else SHOTS[-1][2]
    SHOT_FN[name](F)
    fade = clamp((t - (DUR - 1.6)) / 1.4) if t > DUR - 1.6 else clamp(1 - t / 0.6)
    if fade > 0:
        F.c = Image.blend(F.c, Image.new("RGBA", (W, H), (20, 12, 8, 255)), fade)
    return F


def lane_of(tag):
    return tag[1] if tag[0] in "xv" else "0"        # الأسرة على ممرّها، والزحام والباعة على ممرّات أبعد أو أقرب


# ------------------------------------------------------------------ نسخة الشورتس: قصّ عمودي 9:16 يتبع الأسرة
SW = int(H * 9 / 16)


def focus(t):
    if t < 14.5:
        xm = -260 + V * t
        f = xm if t < RELEASE else kf(t, [(RELEASE, -260 + V * RELEASE), (13.0, SANAD_WIDE_X + 120), (14.5, SANAD_WIDE_X + 60)])
    elif t < 36:
        f = 1060 if t < 19.0 else kf(t, [(19.0, 1060), (21.0, 1240)]) if t < 21.0 else lost_x(t)[0]
    elif t < 42.6:
        f = kf(t, [(36, SANAD_WIDE_X + 40), (37.8, SANAD_WIDE_X + 40), (39.6, (SANAD_WIDE_X + MOM_STOP) / 2)])
    elif t < 51:
        f = kf(t, [(42.6, 1080), (46, 1080), (48.5, 1200)])
    else:
        f = 960
    return clamp(f, SW / 2, W - SW / 2)


def allowed(a, b, t):
    if lane_of(a) != lane_of(b):                     # حجبٌ بالعمق لا تلامس
        return True
    return any({a, b} == {x, y} and t0 <= t <= t1 for x, y, t0, t1 in ALLOWED)


def check():
    bad, n = [], 0
    t = 0.0
    while t < DUR:
        F = render(t, check=True)
        masks = {}
        for tag, m in F.items:
            masks[tag] = ImageChops.lighter(masks[tag], m) if tag in masks else m
        tags = sorted(masks)
        for i, a in enumerate(tags):
            for b in tags[i + 1:]:
                if allowed(a, b, t):
                    continue
                grown = masks[a].filter(__import__("PIL.ImageFilter", fromlist=["MaxFilter"]).MaxFilter(GAP // 2 * 2 + 1))
                if ImageChops.multiply(grown, masks[b]).getbbox():
                    bad.append((round(t, 2), a, b))
        n += 1
        t += 1 / 6
    for b in bad[:40]:
        print("  ✗ تلامس/اقتراب:", b)
    print(("✓" if not bad else "✗") + f" فُحص {n} إطاراً — " + ("لا تلامس غير مسموح" if not bad else f"{len(bad)} مخالفة"))
    return not bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--still")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--video")
    ap.add_argument("--shorts", action="store_true")
    ap.add_argument("--audio")
    ap.add_argument("--from", dest="t0", type=float, default=0.0)
    ap.add_argument("--to", dest="t1", type=float, default=DUR)
    ap.add_argument("out", nargs="?")
    a = ap.parse_args()
    if a.check:
        sys.exit(0 if check() else 1)
    if a.still:
        os.makedirs(a.out, exist_ok=True)
        for x in a.still.split(","):
            render(float(x)).c.convert("RGB").save(os.path.join(a.out, f"t{float(x):05.1f}.png"))
        return
    if a.video:
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
        if a.audio:
            cmd += ["-ss", str(a.t0), "-i", a.audio, "-c:a", "aac", "-b:a", "192k", "-shortest"]
        if a.shorts:
            cmd[cmd.index(f"{W}x{H}")] = "1080x1920"
        cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", a.video]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for f in range(int(a.t0 * FPS), int(a.t1 * FPS)):
            im = render(f / FPS).c.convert("RGB")
            if a.shorts:
                x0 = int(round(focus(f / FPS) - SW / 2))
                im = im.crop((x0, 0, x0 + SW, H)).resize((1080, 1920), Image.LANCZOS)
            p.stdin.write(im.tobytes())
        p.stdin.close()
        p.wait()


if __name__ == "__main__":
    main()
