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

    def _put(self, im, x, y, tag, under=False):
        x, y = int(round(x)), int(round(y))
        w, h = im.size
        x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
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

    def shadow(self, x, y, w):
        im = spr("shadow", round(w / 200, 3), 0)
        self._put(im, x - im.width / 2, y - im.height / 2, None, under=True)


def pinwheels(F, key, speed):
    for k, (x, y, r, ci) in enumerate(META[key]):
        rot = -(F.t * speed * 360 + k * 37)
        F.obj(f"pin{ci}", x, y, (2 * r) / 176, rot)


# ------------------------------------------------------------------ اللقطات
S1, A1 = 0.40, 985                # الشارع العريض: المقياس وخطّ الكاحل
S2, A2 = 0.62, 1030               # بسطة الدوّارات
V = 4 * STEP_M * CAD_M * S1       # سرعة المشي على الشاشة (بكسل/ثانية) في الشارع العريض
OFF = 194                         # المسافة بين ورك الأم وورك كل طفل (وحدات)
RELEASE = 11.5                    # لحظة إفلات سند يد أمه


def shot_enter(F):
    t = F.t
    F.bg("wide")
    pinwheels(F, "wide_pins", kf(t, [(0, 0.4), (9.0, 0.4), (10.0, 2.2), (14.5, 1.4)]))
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


SANAD_STALL_X = 1240               # مركز سند أمام البسطة (اللقطة المتوسّطة)


def shot_lost(F):
    t = F.t
    F.bg("stall")
    pinwheels(F, "stall_pins", 0.6 if t < 20 else 0.25)
    # ظلال مارّة تعبر الأرض أمامه (السوق مزدحم ولا أحد يعرفه)
    for t0, dirn in ((25.5, 1), (29.0, -1), (32.0, 1)):
        u = (t - t0) / 3.2
        if 0 <= u <= 1:
            x = -700 + 3300 * u if dirn > 0 else 2600 - 3300 * u
            F.obj("passer", x, A2 + 40, 1.4)
    head = at(t, [(14.5, "L"), (20.0, "M"), (21.6, "R"), (23.6, "L"), (25.4, "R"), (27.5, "M"), (31.0, "R"), (33.5, "M")])
    gaze = at(t, [(14.5, "L"), (20.0, "R"), (21.6, "R"), (23.6, "L"), (25.4, "R"), (27.5, "M"), (31.0, "R"), (33.5, "M")])
    emo = at(t, [(14.5, "happy"), (15.3, "surprised"), (16.6, "happy"), (20.6, "surprised"), (21.6, "worried"), (27.5, "sad"),
                 (31.0, "worried"), (33.5, "sad"), (35.0, "worried")])
    g = at(t, [(14.5, "standing"), (15.3, "pointing"), (18.6, "standing"), (25.4, "worried"), (33.5, "standing")])
    left = SANAD_STALL_X - 260 * S2
    F.shadow(SANAD_STALL_X, A2 + 30, 210)
    F.front("sanad", left, A2, S2, g, head, emo, gaze)


SANAD_WIDE_X = -260 + V * RELEASE - OFF * S1      # حيث توقّف سند في الشارع العريض


MOM_STOP = 1330


def shot_back(F):
    t = F.t
    F.bg("wide")
    pinwheels(F, "wide_pins", 0.3)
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
    pinwheels(F, "stall_pins", 0.25)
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
    pinwheels(F, "stall_pins", 0.25)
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


def allowed(a, b, t):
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
        cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", a.video]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for f in range(int(a.t0 * FPS), int(a.t1 * FPS)):
            p.stdin.write(render(f / FPS).c.convert("RGB").tobytes())
        p.stdin.close()
        p.wait()


if __name__ == "__main__":
    main()
