"""«سند وميراي | الحذاء قبل الحديقة» — محرّك المشاهد ثنائي الأبعاد على طريقة «وحش البرد» (شخصيات «ناطق» الثابتة + خلفيات + أدوات).

    python3 render.py --still 4,12,22,31,43 out_dir      # صور ثابتة للمراجعة
    python3 render.py --check                             # فحص المسافات والتلامس على كل الفيلم (كل ⅙ ثانية)
    python3 render.py --video out.mp4 [--audio score.wav] [--workers 4]
بلا كلام ولا نص على الشاشة. الزمن المنقضي مرجع واحد للحركة والقطع والموسيقى.
"""
import argparse
import math
import os
import subprocess
import sys
from functools import lru_cache

from PIL import Image, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".claude", "skills", "naatiq", "scripts"))
from rig import Rig  # noqa: E402

W, H, FPS, DUR = 1920, 1080, 30, 45.0
STAGE = 0.62
BG = os.path.join(HERE, "bg")
CH = os.path.join(HERE, "chars")
SHOTS = [(0, 8, "gate"), (8, 16, "prick"), (16, 20.6, "mama"), (20.6, 24, "pat"), (24, 27, "bench"), (27, 36, "shoes"), (36, 45, "out")]
# التلامس المسموح به فقط (ما يطلبه النص): (أ، ب، من، إلى)
ALLOWED = [
    ("sanad", "thorn", 11.0, 12.0),          # لحظة الوخزة
    ("sanad", "mama", 22.4, 24.0),            # يد الأم على كتفه
    ("sanad", "mama", 24.0, 27.0),            # الضمادة
    ("sanad", "mama", 30.6, 34.6),            # لبس الحذاء
    ("sanad", "tear", 12.0, 16.0),            # الدمعة على خدّه
    ("mirai", "ball", 40.6, 41.0),            # تدفع الكرة
    ("mirai", "shoes", 27.0, 31.0),           # تحملهما
    ("mama", "shoes", 30.4, 32.6),            # تتسلّمهما وتلبسه إياهما
    ("sanad", "shoes", 30.6, 32.6),
    ("sanad", "ball", 41.6, 45.0),            # يوقف الكرة بحذائه
]
GAP = 14                                       # أقل فجوة ظاهرة بالبكسل بين ما لا يجوز تلامسه


# ------------------------------------------------------------------ أدوات زمنية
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
            k = smooth((t - t0) / max(1e-6, t1 - t0))
            return v0 + (v1 - v0) * k
    return keys[-1][1]


def moving(t, keys, eps=0.5):
    return abs(kf(t + 0.05, keys) - kf(t - 0.05, keys)) > eps


# ------------------------------------------------------------------ الشخصيات والأدوات
RIGS = {}


def rig(cid):
    if cid not in RIGS:
        RIGS[cid] = Rig(os.path.join(CH, cid, "character.json"))
    return RIGS[cid]


def blink(cid, t):
    period = 3.1 + (sum(map(ord, cid)) % 7) * 0.2
    f = int(((t + len(cid) * 0.37) % period) * FPS)
    return {0: 1, 1: 2, 2: 2, 3: 3}.get(f, 0)


_cache = {}


def char_img(cid, g, head, emo, gaze, s, flip, bl):
    key = (cid, g, head, emo, gaze, round(s, 3), flip, bl)
    if key in _cache:
        return _cache[key]
    eyes = f"{emo}_blink_{bl}" if bl else f"{emo}_{gaze}"
    memo = "sad" if emo in ("sad", "worried", "angry") else "happy"
    im = rig(cid).compose({"body": f"{g}/1", "head": head, "eyes": eyes, "mouth": f"X_{memo}"})
    sc = STAGE * s
    im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if len(_cache) > 600:
        _cache.clear()
    _cache[key] = im
    return im


@lru_cache(maxsize=None)
def png(name):
    return Image.open(os.path.join(BG, name + ".png")).convert("RGBA")


@lru_cache(maxsize=512)
def spr(name, scale, rot, flip=False):
    im = png("spr_" + name)
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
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
        self.occ = Image.new("L", (W, H), 0)             # ما رُسم من شخصيات وأدوات: الظلّ لا يُرسم فوقه أبداً

    def _put(self, im, x, y, tag, under=False):
        x, y = int(round(x)), int(round(y))
        w, h = im.size
        x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
        if x1 <= x0 or y1 <= y0:                       # خارج الإطار كلياً
            return
        part = im.crop((x0 - x, y0 - y, x1 - x, y1 - y))
        box = (x0, y0, x1, y1)
        if under:                                       # ظلّ: يُحجب حيث رُسم شيء قبله
            part = part.copy()
            part.putalpha(ImageChops.multiply(part.getchannel("A"), ImageChops.invert(self.occ.crop(box))))
        else:
            self.occ.paste(ImageChops.lighter(self.occ.crop(box), part.getchannel("A")), box)
        self.c.alpha_composite(part, (x0, y0))
        if self.items is not None and tag:              # قناع بنصف الدقة لفحص المسافات
            m = Image.new("L", (W // 2, H // 2), 0)
            a = part.getchannel("A").point(lambda v: 255 if v > 90 else 0)
            m.paste(a.resize((max(1, a.width // 2), max(1, a.height // 2))), (x0 // 2, y0 // 2))
            self.items.append((tag, m))

    def bg(self, name):
        self.c.alpha_composite(png(name))

    def char(self, cid, x, y, s=0.72, g="standing", head="M", emo="happy", gaze="M", flip=False, tag=None, dy=0):
        im = char_img(cid, g, head, emo, gaze, s, flip, blink(cid, self.t))
        self._put(im, x - im.width / 2, y - im.height + dy, tag or cid.split("_")[0])

    def obj(self, name, x, y, scale=1.0, rot=0, tag=None, flip=False):
        im = spr(name, round(scale, 3), int(rot) % 360, flip)
        self._put(im, x - im.width / 2, y - im.height / 2, tag)

    def shadow(self, x, y, w=170):
        im = spr("shadow", round(w / 200, 3), 0)
        self._put(im, x - im.width / 2, y - im.height / 2, None, under=True)


CAD = 2.0          # دورات مشي في الثانية (أربع خطوات قصيرة لطفل)


def walk_g(t, base=None):
    """اسم وضعية دورة المشي (الهيكل): walk0..7، أو base~i حين تحمل اليدان شيئاً والساقان تمشيان."""
    i = int((t * CAD % 1.0) * 8) % 8
    return f"walk{i}" if base is None else f"{base}~{i}"


def bob(t, on, rate=2 * CAD, amp=9):
    """ارتفاع الجسم مربوط بالدورة: أعلى ما يكون حين تمرّ الساق المرفوعة، وأخفض عند ملامسة القدم."""
    return -abs(math.sin(t * rate * math.pi)) * amp if on else 0.0


# ------------------------------------------------------------------ اللقطات
def shot_gate(F):
    """00–08: باب الحديقة. ميراي جالسة على العتبة تلبس حذاءها؛ تمرّ الكرة أمام سند فيتبعها حافياً ويترك حذاءه عند الباب."""
    t = F.t
    F.bg("gate")
    F.obj("shoe", 400, 790, 0.78, 0, "shoes")                  # حذاءا سند متروكان على العتبة
    F.obj("shoe", 470, 792, 0.78, 0, "shoes")
    F.shadow(250, 812, 230)
    F.char("mirai_grass", 250, 820, 0.62, "shoe", "R", "happy", "M")
    bx = kf(t, [(1.6, -80), (6.8, 1760)])
    if t > 1.6:
        F.shadow(bx, 992, 110)
        F.obj("ball", bx, 960, 0.62, (bx + 80) * 0.9, "ball")
    keys = [(0, 640), (3.4, 640), (7.9, 1330)]
    sx = kf(t, keys)
    mv = moving(t, keys)
    F.shadow(sx, 902, 190)
    look = ("L" if bx < sx else "R") if t > 1.6 else "L"            # نظرته تتبع الكرة (وقبلها ينظر إلى ميراي)
    F.char("sanad_bare", sx, 905 + bob(t, mv), 0.62, walk_g(t) if mv else ("pointing" if 2.2 < t < 3.4 else "standing"),
           look, "surprised" if 1.8 < t < 3.2 else "happy", look)


S2 = 0.75


def shot_prick(F):
    """08–16: الوخزة. الكرة تتباطأ قرب غصن ذي شوكة؛ يخطو سند عليه فيتوقف ويرجع خطوة ويجلس على العشب ويمسك ساقه."""
    t = F.t
    F.bg("path")
    F.obj("twig", 1215, 948, 0.9, 0, "thorn", flip=True)       # الشوكة في طرفه الأيسر، ظاهرة قبل الخطوة
    bx = kf(t, [(8.0, 760), (9.8, 1420)])
    F.shadow(bx, 902, 100)
    F.obj("ball", bx, 868, 0.66, (bx - 760) * 0.8, "ball")
    keys = [(8.6, 240), (11.5, 1135)]
    sx = kf(t, keys)
    if t < 11.5:
        mv = moving(t, keys)
        F.shadow(sx, 992, 220)
        F.char("sanad_bare", sx, 995 + bob(t, mv), S2, walk_g(t) if mv else "standing", "R", "happy", "R")
    elif t < 12.2:
        bx2 = kf(t, [(11.5, 1135), (12.2, 980)])
        F.shadow(bx2, 992, 220)
        F.char("sanad_bare", bx2, 989, S2, "worried", "M", "surprised", "M")
    else:
        F.shadow(980, 1000, 300)
        F.char("sanad_grass", 980, 1012, S2, "hold_foot", "M", "sad", "M")
        if t > 12.9:
            F.obj("tear", 980 - 30, 790 + min(26, (t - 12.9) * 16), 0.8, 0, "tear")


def shot_mama(F):
    """16–24: ميراي تنظر إلى سند، تذهب إلى الأم وتشير إليه؛ تأتي الأم وتنخفض بجانبه وتضع يدها على كتفه."""
    t = F.t
    F.bg("path")
    F.obj("twig", 1650, 960, 0.9, 0, "thorn", flip=True)
    F.shadow(1400, 1000, 300)
    calm = t > 23.0
    F.char("sanad_grass", 1400, 1012, S2, "hold_foot" if t < 22.2 else "rest", "L" if t > 21 else "M", "happy" if calm else "sad", "L" if t > 21 else "M")
    mk = [(16, 940), (17.4, 940), (19.2, 560)]
    mx = kf(t, mk)
    mv = moving(t, mk)
    F.shadow(mx, 992, 190)
    if t < 17.4:
        F.char("mirai", mx, 995, S2, "standing", "R", "worried", "R")
    elif t < 19.2:
        F.char("mirai", mx, 995 + bob(t, mv), S2, walk_g(t), "L", "worried", "L", flip=True)
    else:
        F.char("mirai", mx, 995, S2, "pointing" if t < 20.6 else "standing", "R", "worried", "R", flip=True)
    F.shadow(260, 994, 240)
    F.char("mama", 260 if t > 19.0 else kf(t, [(16, -260), (19.0, 260)]), 998 + bob(t, t < 19.0, amp=5), S2, walk_g(t) if t < 19.0 else "standing", "R", "worried" if t > 19 else "happy", "R")


def shot_pat(F):
    """20.6–24: قطع إلى سند وحده؛ تدخل الأم من طرف الكادر وتنخفض بجانبه وتضع يدها على كتفه (المواضع محسوبة من الرسم)."""
    t = F.t
    F.bg("path")
    F.obj("twig", 1420, 960, 0.9, 0, "thorn", flip=True)
    F.shadow(1150, 1000, 300)
    F.char("sanad_grass", 1150, 1012, S2, "hold_foot" if t < 22.2 else "rest", "L", "happy" if t > 23.0 else "sad", "L")
    momk = [(20.6, -260), (22.2, 951)]
    ax = kf(t, momk)
    if t < 22.2:
        F.shadow(ax, 994, 240)
        F.char("mama", ax, 998 + bob(t, True, amp=5), S2, walk_g(t), "R", "worried", "R")
    else:
        F.shadow(964, 1000, 320)
        F.char("mama_kneel", 964, 1004, S2, "pat" if t > 22.4 else "standing", "R", "happy", "R")


BENCH_X, SEAT_Y, MOM_BX = 1060, 820, 888


def bench_sanad(F, cid, g="rest", emo="happy", head="M", gaze="M"):
    F.bg("bench_seat")                      # الحافة الأمامية للمقعد خلفه: يجلس عليها لا يقطعه لوح
    F.char(cid, BENCH_X, SEAT_Y, S2, g, head, emo, gaze)


def shot_bench(F):
    """24–27: مقعد الحديقة. الأم تعتني بقدمه، ونرى الضمادة وقد وُضعت؛ يرتخي كتفاه وتعود ابتسامته."""
    t = F.t
    F.bg("bench")
    bench_sanad(F, "sanad_bench_band" if t > 25.0 else "sanad_bench_bare", "rest", "happy" if t > 25.6 else "sad", "L", "L")
    F.shadow(MOM_BX, 1000, 320)
    F.char("mama_kneel", MOM_BX, 1004, S2, "reach_r" if t < 25.4 else "standing", "R", "happy", "R")


def shot_shoes(F):
    """27–36: ميراي تحضر الحذاءين وتمدّهما نحو سند؛ الأم تساعده على لبسهما؛ نرى الحذاءين على قدميه قبل أن يقف."""
    t = F.t
    F.bg("bench")
    on = t > 32.6
    bench_sanad(F, "sanad_bench_shoe" if on else "sanad_bench_band", "happy" if t > 34.4 else ("reach" if t > 31.4 else "rest"), "happy",
                "M" if on else "R", "M" if on else "R")
    F.shadow(MOM_BX, 1000, 320)
    F.char("mama_kneel", MOM_BX, 1004, S2, "reach_r" if 30.6 < t < 33.6 else "standing", "R", "happy", "R")
    mk = [(27, 2060), (29.4, 1460)]
    mx = kf(t, mk)
    mv = moving(t, mk)
    F.shadow(mx, 992, 190)
    F.char("mirai", mx, 995 + bob(t, mv), S2, (walk_g(t, "offer") if mv else "offer") if t < 30.6 else "happy" if t > 34.4 else "standing",   # تمشي والحذاء بين يديها
           "L", "happy", "L", flip=True)
    if t < 30.6:
        F.obj("shoe", mx - 96, 770, 0.7, 0, "shoes")          # فوق يديها تماماً (موضع اليدين من الهيكل)
        F.obj("shoe", mx - 52, 774, 0.7, 0, "shoes")
    elif t < 32.6:
        F.obj("shoe", BENCH_X - 30, 806, 0.62, 0, "shoes")
        F.obj("shoe", BENCH_X + 30, 808, 0.62, 0, "shoes")


def shot_out(F):
    """36–45: زاوية الباب الأولى. سند وميراي بحذائيهما يخطوان معاً إلى الممر؛ تدحرج ميراي الكرة فيوقفها سند بحذائه."""
    t = F.t
    F.bg("gate")
    sk = [(36, 640), (38.0, 640), (40.6, 1000)]
    mk = [(36, 860), (38.0, 860), (40.6, 1540)]
    sx, mx = kf(t, sk), kf(t, mk)
    smv, mmv = moving(t, sk), moving(t, mk)
    F.shadow(mx, 902, 170)
    F.char("mirai", mx, 905 + bob(t, mmv), 0.62, walk_g(t + .12) if mmv else ("explain" if 40.8 < t < 41.6 else "happy" if t > 42.4 else "standing"),
           "L" if t > 40.6 else "R", "happy", "L" if t > 40.6 else "R", flip=t > 40.6)
    F.shadow(sx, 902, 190)
    F.char("sanad_shoe", sx, 905 + bob(t, smv), 0.62, walk_g(t) if smv else ("happy" if t > 42.4 else "standing"), "R", "happy", "R")
    if t > 40.8:
        bx = kf(t, [(40.8, 1440), (41.7, 1088)])
        F.shadow(bx, 898, 110)
        F.obj("ball", bx, 868, 0.62, (1460 - bx) * 0.9, "ball")


SHOT_FN = {"gate": shot_gate, "prick": shot_prick, "mama": shot_mama, "pat": shot_pat, "bench": shot_bench, "shoes": shot_shoes, "out": shot_out}


def shot_at(t):
    for a, b, name in SHOTS:
        if a <= t < b:
            return name
    return SHOTS[-1][2]


def render(t, check=False):
    F = Frame(t, check)
    SHOT_FN[shot_at(t)](F)
    return F


# ------------------------------------------------------------------ فحص المسافات والتلامس
def allowed(a, b, t):
    return any({a, b} == {x, y} and t0 <= t <= t1 for x, y, t0, t1 in ALLOWED)


def check():
    bad = []
    n = int(DUR * 6)
    for i in range(n):
        t = i / 6
        F = render(t, True)
        merged = {}
        for tag, m in F.items:
            merged[tag] = ImageChops.lighter(merged[tag], m) if tag in merged else m
        tags = sorted(merged)
        grown = {k: v.filter(ImageFilter.MaxFilter((GAP // 2) | 1)) for k, v in merged.items()}
        for x in range(len(tags)):
            for y in range(x + 1, len(tags)):
                a, b = tags[x], tags[y]
                if allowed(a, b, t):
                    continue
                hit = ImageChops.multiply(grown[a], merged[b]).getbbox()
                if hit:
                    bad.append((round(t, 2), a, b, hit))
    for r in bad:
        print("⚠️ تلامس أو قرب زائد:", r)
    print(f"فُحص {n} إطاراً — {'لا تلامس غير مسموح' if not bad else str(len(bad)) + ' حالة'}")
    return not bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--still")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--video")
    ap.add_argument("--audio")
    ap.add_argument("out", nargs="?")
    a = ap.parse_args()
    if a.check:
        sys.exit(0 if check() else 1)
    if a.still:
        os.makedirs(a.out, exist_ok=True)
        for s in a.still.split(","):
            render(float(s)).c.convert("RGB").save(os.path.join(a.out, f"t{float(s):05.1f}.png"))
        return
    if a.video:
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
        if a.audio:
            cmd += ["-i", a.audio, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k", "-shortest"]
        cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", a.video]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for f in range(int(DUR * FPS)):
            p.stdin.write(render(f / FPS).c.convert("RGB").tobytes())
        p.stdin.close()
        p.wait()


if __name__ == "__main__":
    main()
