"""«سند وميراي | القطة وهدايا الميلاد» — 60 ث أفقية 16:9، صامتة إلا مواء القطة والمؤثرات والموسيقى.

    python3 render.py --still 0.3,5,12 DIR       # صور ثابتة للمراجعة
    python3 render.py --check                     # فحص المسافات بين الشخصيات (كل ⅙ ثانية)
    python3 render.py --video out.mp4 [--vertical] [--from A --to B] [--workers 4]

الخلفيات من build_bg.py (BG_SCALE=2 ← out/bg2x)، والشخصيات من build_chars.py، والأدوات من build_sprites.py.
القطة تُرسم عند الطلب من characters/2d/cat/cat_2d.py (بضعف الدقة) وتُخزَّن في out/cat.
"""
import argparse
import hashlib
import json
import math
import os
import random
import subprocess
import sys
from functools import lru_cache

from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
C2 = os.path.join(HERE, "..", "characters", "2d")
sys.path.insert(0, os.path.join(HERE, "..", "..", ".claude", "skills", "naatiq", "scripts"))
sys.path.insert(0, C2)
sys.path.insert(0, os.path.join(C2, "cat"))
from rig import Rig  # noqa: E402
import cat_2d as CAT  # noqa: E402

FPS, DUR = 30, 60.0
WW, WH = 3200, 1800
KID = 0.62                     # مقياس الأطفال في العالم
CATK = 0.72                    # مقياس القطة في العالم
BG2 = os.path.join(HERE, "out", "bg2x")
BG1 = os.path.join(HERE, "out", "bg")
CHD = os.path.join(HERE, "chars")
SPD = os.path.join(HERE, "sprites")
CATD = os.path.join(HERE, "out", "cat")
LIGHTS = json.load(open(os.path.join(BG1, "lights.json")))
GIFT_K = 0.85                  # مقياس صناديق الهدايا
STRIDE = 144                   # تقدّم الجسم في دورة مشي كاملة (وحدات العالم)


# ------------------------------------------------------------------ أدوات زمنية
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def kf(t, keys, ease=True):
    """قيمة (عدد أو صف) بين مفاتيح [(ز، قيمة)…]."""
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
    """0←1←0 بين t0 وt1 (للمواء وفتح الفم)."""
    if t < t0 or t > t1:
        return 0.0
    return math.sin(math.pi * (t - t0) / (t1 - t0))


def q(v, s=0.1):
    return round(round(v / s) * s, 3)


class Path:
    """مسار مشي خطّي بسرعة ثابتة على كل قطعة: [(ز، س، ص)…]."""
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
        k = self.k
        return any(a[0] < t < b[0] and (a[1], a[2]) != (b[1], b[2]) for a, b in zip(k, k[1:]))

    def facing(self, t, default="R"):
        k = self.k
        for a, b in zip(k, k[1:]):
            if a[0] <= t <= b[0] and b[1] != a[1]:
                return "R" if b[1] > a[1] else "L"
        last = None
        for a, b in zip(k, k[1:]):
            if b[0] <= t and b[1] != a[1]:
                last = "R" if b[1] > a[1] else "L"
        return last or default


def blink_on(seed, t):
    period = 3.0 + (seed % 7) * 0.23
    f = int(((t + seed * 0.37) % period) * FPS)
    return {0: 1, 1: 2, 2: 2, 3: 3}.get(f, 0)


# ------------------------------------------------------------------ الصور
@lru_cache(maxsize=None)
def bg(name):
    return Image.open(os.path.join(BG2, name + ".png")).convert("RGBA")


@lru_cache(maxsize=None)
def overlay(name):
    """طبقة أمامية من الخلفية (بضعف الدقة) مقصوصة على حدودها: (صورة، س، ص) بوحدات العالم."""
    im = bg(name)
    bb = im.getchannel("A").getbbox()
    return im.crop(bb), bb[0] / 2, bb[1] / 2


@lru_cache(maxsize=None)
def sprite(name):
    return Image.open(os.path.join(SPD, name + ".png")).convert("RGBA")


RIGS = {}


def rig(cid):
    if cid not in RIGS:
        RIGS[cid] = Rig(os.path.join(CHD, cid, "character.json"))
    return RIGS[cid]


@lru_cache(maxsize=2048)
def rig_img(cid, g, head, emo, gaze, bl):
    eyes = f"{emo}_blink_{bl}" if bl else f"{emo}_{gaze}"
    return rig(cid).compose({"body": f"{g}/1", "head": head, "eyes": eyes, "mouth": "X_happy"})


@lru_cache(maxsize=512)
def side_img(who, name):
    return Image.open(os.path.join(CHD, "side", who, name + ".png")).convert("RGBA")


# ------------------------------------------------------------------ القطة (تُرسم عند الطلب)
def cat_key(kind, **kw):
    step = {"sway": 0.25, "ear": 0.25, "walk": 1 / 16}
    return (kind,) + tuple(sorted((k, (q(v, step.get(k, 0.1)) if isinstance(v, float) else v)) for k, v in kw.items()))


def cat_svg(key):
    kind, kw = key[0], dict(key[1:])
    body = getattr(CAT, kind)(**kw)
    s = CAT.svg(body)
    return s.replace(f'width="{CAT.W}" height="{CAT.H}"', f'width="{CAT.W * 2}" height="{CAT.H * 2}"', 1)


def cat_file(key):
    return os.path.join(CATD, hashlib.md5(repr(key).encode()).hexdigest()[:16] + ".png")


def ensure_cats(keys):
    os.makedirs(CATD, exist_ok=True)
    todo = [k for k in set(keys) if not os.path.exists(cat_file(k))]
    if not todo:
        return
    man = []
    for k in todo:
        p = cat_file(k)[:-4]
        open(p + ".svg", "w").write(cat_svg(k))
        man.append({"svg": p + ".svg", "png": p + ".png", "w": CAT.W * 2, "h": CAT.H * 2})
    mf = os.path.join(CATD, "manifest.json")
    json.dump(man, open(mf, "w"))
    subprocess.run(["node", os.path.join(C2, "render_svgs.js"), mf], check=True, cwd=C2, stdout=subprocess.DEVNULL)
    for m in man:
        os.remove(m["svg"])
    os.remove(mf)


@lru_cache(maxsize=256)
def cat_img(key):
    return Image.open(cat_file(key)).convert("RGBA")


# ------------------------------------------------------------------ الثلج داخل النافذة/الباب
@lru_cache(maxsize=None)
def sky_mask(scene, box):
    """قناع السماء (الأزرق) داخل صندوق النافذة/الباب: الندف تسقط خلف الإطار والبيوت والستائر."""
    im = Image.open(os.path.join(BG1, scene + ".png")).convert("RGB").crop(box)
    r, g, b = im.split()
    m = ImageChops.subtract(b, r).point(lambda v: 255 if v > 40 else 0)
    return m.filter(ImageFilter.MinFilter(3))


FLAKES = [(random.Random(i).random(), random.Random(i * 7 + 1).uniform(50, 110), random.Random(i * 13 + 2).uniform(4, 9),
           random.Random(i * 17 + 3).uniform(0, 6.28)) for i in range(70)]


def snow_layer(scene, box, t):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    lay = Image.new("RGBA", (w, h), (255, 255, 255, 0))
    d = ImageDraw.Draw(lay)
    n = 40 if w < 800 else 70
    for fx, sp, r, ph in FLAKES[:n]:
        y = (ph * 100 + sp * t) % (h + 40) - 20
        x = fx * w + 14 * math.sin(t * 1.3 + ph)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 235))
    a = ImageChops.multiply(lay.getchannel("A"), sky_mask(scene, box))
    lay.putalpha(a)
    return lay


SNOW_BOX = {"room": (1330, 230, 1970, 780), "door": (900, 300, 1950, 1560)}


# ------------------------------------------------------------------ الإطار والكاميرا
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
        self.f = self.H / h                      # بكسل شاشة لكل وحدة عالم
        self.wv, self.hv = w, h
        self.c = None
        self.items = [] if check else None

    def background(self, name):
        x0, y0 = self.x0 * 2, self.y0 * 2
        self.c = bg(name).resize((self.W, self.H), Image.BICUBIC, box=(x0, y0, x0 + self.wv * 2, y0 + self.hv * 2))

    def put(self, im, wx, wy, u, tag=None, alpha=1.0):
        """im بوحدة u (وحدة عالم لكل بكسل)، زاويته العليا اليسرى عند (wx، wy) بالعالم."""
        s = u * self.f
        w, h = max(1, round(im.width * s)), max(1, round(im.height * s))
        sx, sy = round((wx - self.x0) * self.f), round((wy - self.y0) * self.f)
        if sx >= self.W or sy >= self.H or sx + w <= 0 or sy + h <= 0:
            return
        # قصّ الجزء الظاهر قبل التحجيم (أسرع في اللقطات القريبة)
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

    # ---- طبقات
    def over(self, name):
        im, x, y = overlay(name)
        self.put(im, x, y, 0.5)

    def lights(self, scene, boost=1.0):
        g = sprite("glow")
        for i, (x, y, _) in enumerate(LIGHTS[scene]):
            a = 0.25 + 0.75 * (0.5 + 0.5 * math.sin(2 * math.pi * (self.t * 0.8 + i * 0.37)))
            k = 0.9 * boost
            self.put(g, x - 60 * k, y - 60 * k, k, alpha=clamp(a * min(1.0, boost)))

    def snow(self, scene):
        box = SNOW_BOX[scene]
        self.put(snow_layer(scene, box, self.t), box[0], box[1], 1.0)

    def obj(self, name, cx, cy, k=GIFT_K, tag=None, rot=0, alpha=1.0):
        im = sprite(name)
        if rot:
            im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
        self.put(im, cx - im.width * k / 2, cy - im.height * k / 2, k, tag, alpha)

    def gift(self, name, bx, by, k=GIFT_K, tag=None, pop=1.0):
        """صندوق هدية بمركز جسم الصندوق (لا مركز الصورة، فالفيونكة فوقه)."""
        kk = k * pop
        self.obj(name, bx, by - 35 * kk, kk, tag)

    def kid(self, cid, x, y, g="standing", head="M", emo="happy", gaze="M", tag=None):
        im = rig_img(cid, g, head, emo, gaze, blink_on(len(cid) * 3 + ord(cid[0]), self.t))
        self.put(im, x - 260 * KID, y - 985 * KID, KID, tag or cid.split("_")[0][:5])

    def side(self, who, x, y, name, tag=None):
        im = side_img(who, name)
        self.put(im, x - 260 * KID, y - 985 * KID, KID, tag or who)

    def cat(self, key, x, y, tag="cat"):
        im = cat_img(key)
        self.put(im, x - 320 * CATK, y - CAT.GY * CATK, CATK / 2, tag)

    def shadow(self, x, y, w):
        self.obj("shadow", x, y, w / 200)


# ------------------------------------------------------------------ مسارات الأطفال
# الدخول: ميراي تتقدّم (تذهب يمين الشجرة)، وسند خلفها بمسافة ظاهرة (يقف يسار الشجرة)
# يتوقّفان قليلاً عند المدخل ينظران إلى القطة، ثم يمرّان أمام القنفة خارج إطار القطة (لا يحجبانها)
MIRAI_IN = Path([(4.5, 330, 1235), (5.2, 430, 1450), (6.3, 950, 1470), (7.9, 950, 1470), (10.2, 2420, 1560), (11.3, 3020, 1610)])
SANAD_IN = Path([(5.8, 330, 1235), (6.5, 430, 1450), (7.0, 690, 1460), (8.1, 690, 1460), (11.3, 2370, 1560)])
G1 = (2545, 1520)              # موضع هدية سند تحت الشجرة (مركز الصندوق)
G2 = (2935, 1535)              # هدية ميراي
# التغليف ثم السلّة
TBL_S, TBL_M, TBL_Y = 1060, 1440, 1500
BY = 1700                       # خطّ مشي الطفلين في المقدّمة إلى السلّة
SANAD_BASKET = Path([(39.2, 1150, BY), (40.4, 650, BY), (40.9, 650, BY), (42.2, 60, BY)])
MIRAI_BASKET = Path([(39.3, 1500, BY), (40.4, 1040, BY), (41.0, 1040, BY), (41.6, 680, BY),
                     (42.2, 680, BY), (42.9, 1060, BY)])
B1 = (395, 1615)                # هدية القبعة في السلّة
B2 = (480, 1610)                # هدية الكتاب
# الباب الأمامي: الضيفان على العتبة، وسند وميراي داخل البيت بمستوى النظر نفسه
K1X, K2X, KY = 920, 1935, 1590
SX_D, MX_D, DY_IN = 1240, 1570, 1640


def walker(F, who, path, carry, gift_name, stand_front=None):
    """طفل يمشي جانبياً على مساره (يحمل صندوقاً أو لا). stand_front=(إيماءة، رأس) إذا توقّف يلتفت للأمام."""
    t = F.t
    x, y = path.pos(t)
    fc = path.facing(t)
    F.shadow(x, y + 6, 150)
    if path.moving(t):
        i = int(path.dist(t) / STRIDE * 8) % 8
        F.side(who, x, y, f"{'carry' if carry else 'walk'}_{fc}_{i}")
    elif stand_front:
        F.kid(who, x, y, *stand_front)
    else:
        F.side(who, x, y, f"{'carry' if carry else 'walk'}_{fc}_stand")
    if carry and gift_name and (path.moving(t) or not stand_front):
        F.gift(gift_name, x + (56 if fc == "R" else -56), y - 200)
    return x, y


def held(F, name, x, y, g):
    """صندوق في يدي طفل أمامي حسب إيماءته."""
    off = {"hold": (0, -205), "place": (0, -180), "give_L": (-68, -205), "give_R": (68, -205)}[g]
    F.gift(name, x + off[0], y + off[1])


def arc(t, t0, t1, a, b, lift=90):
    u = smooth((t - t0) / (t1 - t0))
    return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - lift * math.sin(math.pi * u)


# ------------------------------------------------------------------ القطة: حالاتها على الخط الزمني
SOFA_CAT = (1500, 1160)
LAND = (1180, 1395)
BED = (785, 1322)
CAT_WALK = Path([(19.7, 1180, 1395), (22.0, 905, 1345), (22.8, 795, 1325)])


def cat_state(t):
    """(مفتاح الرسم، س، ص) للقطة في الزمن t، أو None حين لا تُرى."""
    ear = math.sin(t * 5.1) * 0.35
    sway = math.sin(t * 2.2)
    bl = 1.0 if blink_on(5, t) else 0.0
    if t < 2.2:                                       # مواء ١ نحو المشاهد
        m = pulse(t, 0.0, 0.75)
        return cat_key("front", meow=m, ear=ear, sway=sway, blink=0.0 if m > 0 else bl), SOFA_CAT[0], SOFA_CAT[1]
    if t < 6.6:                                       # تلتفت نحو المدخل: مواء ٢
        m = pulse(t, 2.45, 3.15)
        return cat_key("sit", facing="L", meow=m, ear=ear, sway=sway, blink=0.0 if m > 0 else bl, look_up=-6.0), *SOFA_CAT
    if t < 18.0:                                      # مواء ٣ فرحاً، ثم تراقب الطفلين عند الشجرة
        m = pulse(t, 6.75, 7.45)
        fc = "L" if t < 8.4 else "R"
        return cat_key("sit", facing=fc, meow=m, ear=ear, sway=sway, blink=0.0 if m > 0 else bl, look_up=-10.0 if t < 8.4 else 0.0), *SOFA_CAT
    if t < 18.7:                                      # تنحني استعداداً للقفز
        return cat_key("side", facing="L", crouch=smooth((t - 18.0) / 0.4), tail_up=0.4), *SOFA_CAT
    if t < 18.95:
        return cat_key("jump", facing="L", stage="stretch"), *SOFA_CAT
    if t < 19.35:
        x, y = arc(t, 18.95, 19.35, SOFA_CAT, LAND, 110)
        return cat_key("jump", facing="L", stage="tuck"), x, y
    if t < 19.7:
        return cat_key("jump", facing="L", stage="land"), *LAND
    if t < 23.0:
        x, y = CAT_WALK.pos(t)
        if CAT_WALK.moving(t):
            return cat_key("side", facing="L", walk=q((CAT_WALK.dist(t) / 150) % 1, 1 / 16), sway=sway, ear=ear), x, y
        return cat_key("side", facing="L", sway=sway, ear=ear, blink=bl), x, y
    if t < 23.5:                                      # تدور في سريرها
        return cat_key("back", sway=sway, ear=ear), *BED
    if t < 24.0:
        return cat_key("side", facing="R", sway=sway), *BED
    if t < 24.4:
        return cat_key("front", sway=sway, blink=bl), *BED
    if t < 25.3:
        return cat_key("lie", facing="L", settle=smooth((t - 24.4) / 0.9), sway=sway * 0.5), *BED
    m = pulse(t, 58.75, 59.5)
    happy = (25.9 < t < 45.4) and m == 0
    return cat_key("lie", facing="L", happy=happy, blink=0.0 if (happy or m) else bl, sway=sway * 0.4, meow=m, gaze=0.3), *BED


def draw_cat(F):
    st = cat_state(F.t)
    if st:
        F.cat(*st)


# ------------------------------------------------------------------ مشهد الغرفة (طبقات مرتّبة بالعمق)
def room(F, kids=(), table_items=(), tree_gifts=(), basket=(), boost=1.0):
    """طبقات الغرفة مرتّبة بالعمق (ص القدم): سرير القطة 1400، الطاولة 1640، السلّة 1730."""
    F.background("room")
    F.lights("room", boost)
    F.snow("room")
    z = [(1450, lambda n=n, x=x, y=y: F.gift(n, x, y)) for n, (x, y) in tree_gifts]
    st = cat_state(F.t)
    if st:
        z.append((st[2], lambda: F.cat(*st)))
    z.append((1400, lambda: F.over("bed_front")))
    z += list(kids)
    z.append((1640, lambda: F.over("table_fg")))
    z += [(1641, fn) for fn in table_items]
    z += [(1729, lambda n=n, x=x, y=y: F.gift(n, x, y)) for n, (x, y) in basket]
    z.append((1730, lambda: F.over("basket_front")))
    for _, fn in sorted(z, key=lambda k: k[0]):
        fn()


def door(F, kids=()):
    F.background("door")
    F.lights("door")
    F.snow("door")
    for fn in sorted(kids, key=lambda k: k[0]):
        fn[1]()


# ------------------------------------------------------------------ اللقطات
def entering(F, extra_s=None):
    """الطفلان يدخلان من المدخل ويمشيان إلى الشجرة بالهديتين."""
    t = F.t
    ks = []
    if t >= MIRAI_IN.k[0][0]:
        ks.append((MIRAI_IN.pos(t)[1], lambda: walker(F, "mirai", MIRAI_IN, True, "gift_tree_m")))
    if t >= SANAD_IN.k[0][0]:
        ks.append((SANAD_IN.pos(t)[1], lambda: walker(F, "sanad", SANAD_IN, True, "gift_tree_s")))
    return ks


def tree_scene(F, s_g="hold", m_g="hold", s_head="R", m_head="L"):
    """الطفلان واقفان عند الشجرة من الأمام؛ ترجع (أطفال، هدايا تحت الشجرة)."""
    t = F.t
    sx, sy = SANAD_IN.k[-1][1:]
    mx, my = MIRAI_IN.k[-1][1:]
    gifts = []
    # هدية سند: في يديه ← تنزل تحت الشجرة (11.8–12.4)
    if t < 12.0:
        s_has = True
    else:
        s_has = False
        p = arc(t, 12.0, 12.6, (sx, sy - 180), G1, 40) if t < 12.6 else G1
        gifts.append(("gift_tree_s", p))
    if t < 14.0:
        m_has = True
    else:
        m_has = False
        p = arc(t, 14.0, 14.6, (mx, my - 180), G2, 40) if t < 14.6 else G2
        gifts.append(("gift_tree_m", p))

    def s():
        F.shadow(sx, sy + 6, 150)
        F.kid("sanad", sx, sy, s_g, s_head, "happy", s_head)
        if s_has:
            held(F, "gift_tree_s", sx, sy, "place" if s_g == "place" else "hold")

    def m():
        F.shadow(mx, my + 6, 150)
        F.kid("mirai", mx, my, m_g, m_head, "happy", m_head)
        if m_has:
            held(F, "gift_tree_m", mx, my, "place" if m_g == "place" else "hold")
    return [(sy, s), (my, m)], gifts


def kneel_scene(F, s_g, m_g, s_item=None, m_item=None, s_box="box_open", m_box="box_open", s_pop=1.0, m_pop=1.0,
                s_head="R", m_head="L"):
    """الطفلان جاثيان خلف الطاولة المنخفضة؛ أمام كل منهما ورقة تغليف وصندوق."""
    def s():
        F.kid("sanad_kneel", TBL_S, TBL_Y, s_g, s_head, "happy", s_head, tag="sanad")
        if s_item:
            F.obj(*s_item)

    def m():
        F.kid("mirai_kneel", TBL_M, TBL_Y, m_g, m_head, "happy", m_head, tag="mirai")
        if m_item:
            F.obj(*m_item)

    def items():
        for x, box, pop in ((TBL_S, s_box, s_pop), (TBL_M, m_box, m_pop)):
            F.obj("paper", x, 1420, 0.5)
            if box == "box_open":
                F.obj("box_open", x, 1408 - 75 * 0.55, 0.55)
            elif box:
                F.gift(box, x, 1405 - 36, pop=pop)
    return [(TBL_Y, s), (TBL_Y + 1, m)], [items]


def wrap_g(t, phase=0.0):
    return "wrap_a" if int((t + phase) / 0.32) % 2 == 0 else "wrap_b"


def shot_cat_front(F):
    room(F)


def shot_cat_calls(F):
    room(F, entering(F))


def shot_enter(F):
    room(F, entering(F))


def shot_wide_in(F):
    t = F.t
    room(F, entering(F), boost=kf(t, [(8.3, 1.0), (8.9, 1.6)]))
    if t > 8.4:                                       # بريق على نجمة الشجرة لحظة الكشف
        a = pulse(t, 8.4, 9.8)
        F.obj("glow", 2758, 470, 2.2 + 0.8 * a, alpha=0.4 + 0.6 * a)


def shot_place(F):
    t = F.t
    s_g = "place" if 11.8 < t < 12.7 else ("hold" if t < 11.8 else "standing")
    m_g = "place" if 13.8 < t < 14.8 else ("hold" if t < 13.8 else "standing")
    kids, gifts = tree_scene(F, s_g, m_g, "R" if t < 12.6 else "M", "L")
    room(F, kids, tree_gifts=gifts, boost=1.6)


def shot_proud(F):
    t = F.t
    g = "happy" if 16.2 < t < 17.7 else "standing"
    kids, gifts = tree_scene(F, g, g, "M", "M")
    room(F, kids, tree_gifts=gifts, boost=1.6)


def shot_cat_only(F):
    room(F, tree_gifts=[("gift_tree_s", G1), ("gift_tree_m", G2)])


def shot_table(F):
    t = F.t
    hat = ("hat", TBL_S - 150, 1385, 0.36, None, -10)
    book = ("book", TBL_M + 150, 1380, 0.36, None, 8)
    kids, items = kneel_scene(F, wrap_g(t), wrap_g(t, 0.16), s_head="M" if t < 29.6 else "R", m_head="M" if t < 29.8 else "L")
    room(F, kids, items + [lambda: F.obj(*hat), lambda: F.obj(*book)], tree_gifts=[("gift_tree_s", G1), ("gift_tree_m", G2)])


def item_phase(t, t0, name, x, k=0.36):
    """القبعة/الكتاب: على الطاولة ← مرفوع أمام الصدر (t0) ← يدخل الصندوق (t0+1.5..1.9) ← يختفي."""
    rest = (x + (-150 if name == "hat" else 150), 1385)
    up = (x, TBL_Y - 175)
    inbox = (x, 1385)
    if t < t0:
        return ("show" if False else None), (name, *rest, k)
    if t < t0 + 0.35:
        u = smooth((t - t0) / 0.35)
        return "show", (name, rest[0] + (up[0] - rest[0]) * u, rest[1] + (up[1] - rest[1]) * u, k + 0.1 * u)
    if t < t0 + 1.5:
        return "show", (name, up[0], up[1] + 6 * math.sin((t - t0) * 6), k + 0.1)
    if t < t0 + 1.9:
        u = smooth((t - t0 - 1.5) / 0.4)
        return "wrap_a", (name, up[0], up[1] + (inbox[1] - up[1]) * u, k + 0.1 - 0.06 * u)
    return None, None


def shot_hat(F):
    t = F.t
    g, it = item_phase(t, 31.25, "hat", TBL_S)
    s_box = "box_open" if t < 33.3 else "gift_hat"
    pop = 1.0 + 0.18 * pulse(t, 33.3, 33.65)
    kids, items = kneel_scene(F, g or ("standing" if t < 31.25 else "happy" if t > 33.4 else wrap_g(t)), "standing",
                              s_box=s_box, s_pop=pop, s_head="M", m_head="L")
    extra = [lambda: F.obj(*it)] if it else []
    room(F, kids, items + extra + [lambda: F.obj("book", TBL_M + 150, 1380, 0.36, None, 8)])


def shot_book(F):
    t = F.t
    g, it = item_phase(t, 34.25, "book", TBL_M)
    m_box = "box_open" if t < 36.3 else "gift_book"
    pop = 1.0 + 0.18 * pulse(t, 36.3, 36.65)
    kids, items = kneel_scene(F, "standing", g or ("standing" if t < 34.25 else "happy" if t > 36.4 else wrap_g(t)),
                              s_box="gift_hat", m_box=m_box, m_pop=pop, s_head="R", m_head="M")
    extra = [lambda: F.obj(*it)] if it else []
    room(F, kids, items + extra)


def shot_wrapped(F):
    t = F.t
    kids, items = kneel_scene(F, "standing", "standing", s_box="gift_hat", m_box="gift_book",
                              s_head="R" if t < 38.2 else "M", m_head="L" if t < 38.2 else "M")
    room(F, kids, items)
    if t > 37.2:                                      # بريق فوق الهديتين بعد التغليف
        for x, ph in ((TBL_S, 0.0), (TBL_M, 0.4)):
            a = pulse(t, 37.2 + ph, 38.6 + ph)
            F.obj("glow", x, 1300, 1.1 + 0.5 * a, alpha=a)


def shot_basket(F):
    """لقطة منخفضة (الأيدي والهدايا والسلّة؛ سرير القطة خارج الإطار): كلٌّ يضع هديته في السلّة بدوره."""
    t = F.t
    kids, basket = [], []
    if t < 40.45:
        kids.append((BY, lambda: walker(F, "sanad", SANAD_BASKET, True, "gift_hat")))
    elif t < 40.9:
        kids.append((BY, lambda: F.side("sanad", 650, BY, "carry_L_stand")))
    else:
        kids.append((BY, lambda: walker(F, "sanad", SANAD_BASKET, False, None)))
    if t >= 40.45:
        basket.append(("gift_hat", arc(t, 40.45, 40.85, (594, BY - 200), B1, 50) if t < 40.85 else B1))
    if t < 41.75:
        kids.append((BY + 1, lambda: walker(F, "mirai", MIRAI_BASKET, True, "gift_book")))
    elif t < 42.2:
        kids.append((BY + 1, lambda: F.side("mirai", 680, BY, "carry_L_stand")))
    else:
        kids.append((BY + 1, lambda: walker(F, "mirai", MIRAI_BASKET, False, None,
                                            ("standing", "L", "happy", "L") if t > 42.9 else None)))
    if t >= 41.75:
        basket.append(("gift_book", arc(t, 41.75, 42.15, (624, BY - 200), B2, 50) if t < 42.15 else B2))
    room(F, kids, basket=basket)


def shot_basket_cu(F):
    """السلّة بالهديتين، والقطة في سريرها خلفها تفتح عينيها راضية؛ ميراي تنظر إلى السلّة."""
    kids = [(BY + 1, lambda: F.kid("mirai", 1250, BY, "standing", "L", "happy", "L"))]
    room(F, kids, basket=[("gift_hat", B1), ("gift_book", B2)])


# ---- الباب الأمامي: سند وميراي ينتظران بالهديتين، والضيفان على العتبة — الجميع بمستوى نظر واحد
def door_kids(F):
    t = F.t
    if t < 48.95:
        k1 = ("standing", "R", None)
    elif t < 50.9:
        k1 = ("hold", "M", "gift_hat")
    elif t < 51.1:
        k1 = ("standing", "M", None)
    else:
        k1 = ("lift_L", "R" if t < 55.6 else "M", None)      # يرفع القبعة بيده البعيدة عن سند
    if t < 54.0:
        k2 = ("standing", "L", None)
    elif t < 54.75:
        k2 = ("hold", "M", "gift_book")
    elif t < 54.95:
        k2 = ("standing", "L", None)
    else:
        k2 = ("show", "L", None)

    def g1():
        F.shadow(K1X, KY + 6, 150)
        F.kid("k1", K1X, KY, k1[0], k1[1], "happy", k1[1])
        if k1[2]:
            held(F, k1[2], K1X, KY, "hold")
        if t >= 51.1:
            F.obj("box_open", K1X + 140, KY - 40, 0.42)
            F.obj("hat", K1X - 150, KY - 375 + 4 * math.sin(t * 7), 0.42, None, 12)

    def g2():
        F.shadow(K2X, KY + 6, 150)
        F.kid("k2", K2X, KY, k2[0], k2[1], "happy", k2[1])
        if k2[2]:
            held(F, k2[2], K2X, KY, "hold")
        if t >= 54.95:
            F.obj("box_open", K2X + 150, KY - 40, 0.42)
            F.obj("book", K2X, KY - 245, 0.42)

    if t < 48.3:
        sg, s_has = "hold", True
    elif t < 48.95:
        sg, s_has = "give_L", True
    elif t < 55.6:
        sg, s_has = "standing", False
    else:
        sg, s_has = ("wave" if int(t / 0.28) % 2 else "hello"), False
    if t < 53.3:
        mg, m_has = "hold", True
    elif t < 54.0:
        mg, m_has = "give_R", True
    else:
        mg, m_has = ("happy" if t > 55.6 else "standing"), False

    def s():
        F.shadow(SX_D, DY_IN + 6, 150)
        F.kid("sanad", SX_D, DY_IN + 2 * math.sin(t * 3), sg, "L", "happy", "L")
        if s_has:
            held(F, "gift_hat", SX_D, DY_IN, sg)

    def m():
        F.shadow(MX_D, DY_IN + 6, 150)
        F.kid("mirai", MX_D, DY_IN, mg, "R", "happy", "R")
        if m_has:
            held(F, "gift_book", MX_D, DY_IN, mg)
    door(F, [(KY, g1), (KY + 1, g2), (DY_IN, s), (DY_IN + 1, m)])


def shot_final(F):
    t = F.t
    sg = "wave" if int(t / 0.28) % 2 else "hello"
    kids = [(1215, lambda: F.kid("sanad", 300, 1215, sg, "M", "happy", "M")),
            (1470, lambda: F.kid("mirai", 1110, 1470, "happy" if t > 58.2 else "standing", "M", "happy", "M"))]
    room(F, kids)


# (من، إلى، دالة، كاميرا أفقية [(ز، (cx، cy، h))]، مركز الرأسي cx)
SHOTS = [
    (0.0, 2.2, shot_cat_front, [(0.0, (1500, 1035, 470)), (2.2, (1500, 1040, 420))], 1500),
    (2.2, 4.4, shot_cat_calls, [(2.2, (1250, 1000, 760)), (4.4, (1200, 1000, 740))], 1450),
    (4.4, 6.6, shot_enter, [(4.4, (700, 1060, 820)), (6.6, (760, 1080, 820))], 650),
    (6.6, 8.0, shot_cat_front, [(6.6, (1520, 1040, 420)), (8.0, (1520, 1045, 390))], 1520),
    (8.0, 11.4, shot_wide_in, [(8.0, (2480, 880, 820)), (9.6, (2480, 1150, 820)), (11.4, (2480, 1170, 780))], 2600),
    (11.4, 13.6, shot_place, [(11.4, (2470, 1230, 820)), (13.6, (2470, 1240, 800))], 2400),
    (13.6, 15.8, shot_place, [(13.6, (2700, 1290, 620)), (15.8, (2700, 1300, 580))], 2930),
    (15.8, 18.0, shot_proud, [(15.8, (2050, 1060, 1320)), (18.0, (2050, 1060, 1260))], 2700),
    (18.0, 20.4, shot_cat_only, [(18.0, (1380, 1200, 700)), (20.4, (1340, 1210, 680))], 1350),
    (20.4, 23.0, shot_cat_only, [(20.4, (980, 1200, 720)), (23.0, (900, 1200, 680))], 950),
    (23.0, 25.6, shot_cat_only, [(23.0, (790, 1200, 480)), (25.6, (790, 1210, 440))], 790),
    (25.6, 28.0, shot_cat_only, [(25.6, (800, 1230, 400)), (28.0, (800, 1235, 370))], 800),
    (28.0, 31.0, shot_table, [(28.0, (1250, 1250, 760)), (31.0, (1250, 1255, 700))], 1250),
    (31.0, 34.0, shot_hat, [(31.0, (1110, 1240, 540)), (34.0, (1110, 1250, 500))], 1110),
    (34.0, 37.0, shot_book, [(34.0, (1390, 1240, 540)), (37.0, (1390, 1250, 500))], 1390),
    (37.0, 39.2, shot_wrapped, [(37.0, (1250, 1250, 720)), (39.2, (1250, 1250, 680))], 1250),
    (39.2, 43.0, shot_basket, [(39.2, (800, 1600, 400)), (43.0, (720, 1600, 400))], 650),
    (43.0, 45.4, shot_basket_cu, [(43.0, (720, 1380, 700)), (45.4, (740, 1370, 640))], 700),
    (45.4, 48.0, door_kids, [(45.4, (1430, 1150, 1500)), (48.0, (1430, 1170, 1380))], 1430),
    (48.0, 50.6, door_kids, [(48.0, (1150, 1230, 720)), (50.6, (1150, 1230, 680))], 1150),
    (50.6, 53.0, door_kids, [(50.6, (1000, 1190, 560)), (53.0, (1000, 1180, 520))], 1000),
    (53.0, 55.6, door_kids, [(53.0, (1720, 1230, 720)), (55.6, (1720, 1230, 680))], 1720),
    (55.6, 57.6, door_kids, [(55.6, (1430, 1150, 1300)), (57.6, (1430, 1150, 1240))], 1430),
    (57.6, 60.0, shot_final, [(57.6, (1600, 900, 1800)), (60.0, (1500, 960, 1650))], 800),
]


def shot_at(t):
    for s in SHOTS:
        if s[0] <= t < s[1]:
            return s
    return SHOTS[-1]


# كاميرا الشورتس (9:16) للقطات المختارة: (ز، (cx، cy، h))
VERT = {
    0.0: [(0.0, (1500, 1010, 700)), (2.2, (1500, 1020, 640))],
    2.2: [(2.2, (1480, 1000, 820)), (4.4, (1460, 1000, 780))],
    4.4: [(4.4, (600, 1100, 1100)), (6.6, (700, 1110, 1100))],
    6.6: [(6.6, (1520, 1030, 700)), (8.0, (1520, 1035, 650))],
    11.4: [(11.4, (2450, 1250, 1100)), (13.6, (2450, 1260, 1060))],
    13.6: [(13.6, (2950, 1280, 1000)), (15.8, (2950, 1290, 960))],
    31.0: [(31.0, (1060, 1200, 900)), (34.0, (1060, 1210, 860))],
    34.0: [(34.0, (1440, 1200, 900)), (37.0, (1440, 1210, 860))],
    37.0: [(37.0, (1250, 1200, 1100)), (39.2, (1250, 1210, 1060))],
    48.0: [(48.0, (1080, 1250, 1150)), (50.6, (1080, 1250, 1100))],
    50.6: [(50.6, (900, 1180, 1000)), (53.0, (900, 1180, 960))],
    53.0: [(53.0, (1750, 1250, 1150)), (55.6, (1750, 1250, 1100))],
    55.6: [(55.6, (1430, 1100, 1800)), (57.6, (1430, 1100, 1800))],
    57.6: [(57.6, (770, 900, 1800)), (60.0, (770, 900, 1800))],
}


def camera(t, vertical=False):
    s = shot_at(t)
    if vertical:                                 # شورتس: إطار 9:16 مضبوط لكل لقطة (وإلا حول مركز الحدث)
        if s[0] in VERT:
            return kf(t, VERT[s[0]])
        cx, cy, h = kf(t, s[3])
        return (s[4], cy, min(WH, h * 1.15))
    return kf(t, s[3])


def render(t, vertical=False, check=False):
    size = (1080, 1920) if vertical else (1920, 1080)
    F = Frame(t, camera(t, vertical), size, check)
    shot_at(t)[2](F)
    return F


def all_cat_keys(times):
    keys = []
    for t in times:
        st = cat_state(t)
        if st:
            keys.append(st[0])
    return keys


def frame_times(a, b):
    return [i / FPS for i in range(int(round(a * FPS)), int(round(b * FPS)))]


# ------------------------------------------------------------------ فحص المسافات
ALLOWED = set()                                  # لا تلامس بين الشخصيات أبداً (الهدايا والأدوات بلا وسم)
GAP = 8                                           # بكسل في إطار الفحص 960×540 (≈ 16 بكسل في 1920)


def check(step=1 / 6, a=0.0, b=DUR):
    """كل ⅙ ثانية: لا يقترب شخصان (أطفال وقطة) أقلّ من GAP بكسل في إطار 960×540 (≈ 20 بكسل في 1920)."""
    ts = [a + i * step for i in range(int((b - a) / step))]
    ensure_cats(all_cat_keys(ts))
    bad = {}
    for t in ts:
        F = Frame(t, camera(t), (960, 540), check=True)
        F.items = []
        shot_at(t)[2](F)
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
        rng, s0, prev = [], tl[0], tl[0]
        for v in tl[1:] + [None]:
            if v is None or v - prev > step * 1.5:
                rng.append(f"{s0}–{prev}")
                if v is not None:
                    s0 = v
            if v is not None:
                prev = v
        print(f"✗ {x} ↔ {y}: {', '.join(rng)}")
    print(f"— فحص المسافات: {sum(map(len, bad.values()))} لحظة")
    return not bad


def _worker(args):
    a, b, vertical, d = args
    for t in frame_times(a, b):
        i = int(round(t * FPS))
        render(t, vertical).c.convert("RGB").save(os.path.join(d, f"{i:05d}.png"), compress_level=1)


def video(out, vertical=False, a=0.0, b=DUR, workers=4, audio=None):
    d = out + ".frames"
    os.makedirs(d, exist_ok=True)
    ts = frame_times(a, b)
    ensure_cats(all_cat_keys(ts))
    from multiprocessing import Pool
    n = max(1, workers)
    step = (b - a) / (n * 4)
    jobs = [(a + i * step, min(b, a + (i + 1) * step), vertical, d) for i in range(n * 4)]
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
    ap.add_argument("--vertical", action="store_true")
    ap.add_argument("--from", dest="a", type=float, default=0.0)
    ap.add_argument("--to", dest="b", type=float, default=DUR)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--audio")
    a = ap.parse_args()
    if a.check:
        sys.exit(0 if check(1 / 3 if a.workers == 99 else 1 / 6, a.a, a.b) else 1)
    if a.still:
        ts = [float(x) for x in a.still.split(",")]
        ensure_cats(all_cat_keys(ts))
        os.makedirs(a.dir, exist_ok=True)
        for t in ts:
            render(t, a.vertical).c.convert("RGB").save(os.path.join(a.dir, f"s{t:05.2f}.jpg"), quality=88)
        return
    if a.video:
        video(a.video, a.vertical, a.a, a.b, a.workers, a.audio)


if __name__ == "__main__":
    main()
