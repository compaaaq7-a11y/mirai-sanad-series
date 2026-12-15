"""«آخر قطعة خشب» — كوميديا سوداء صامتة لرصّوص (نقنق) وغُصين (فلفل)، 120 ث أفقية، بلا كلام ولا نص.
python3 render.py --still 1,9,30   |  --frames A B  |  --check  |  --events"""
import math, os, sys, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from elements import *

FPS, DUR = 30, 120.0
S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/khashab"
GY = GROUND + 6                  # أرض الغرفة
EY = 884                         # أرض الخارج
BK, TK = 1.0, 0.85
CHX = 540                        # الكرسي
PILE = 1600                      # كومة الصقيع تحت النافذة
BASK = (665, GY - 232)           # سلة الحطب معلّقة على مسمار
FLINT = (982, GY - 34)           # حجر الصوّان على حافة فم المدفأة
STICK = (STOVEX - 20, GY - 80)   # العود الأخير داخل الفم
STRIKES = (21.0, 21.7, 22.4, 44.6, 45.3, 46.0)
CAB = (960, 870, 1.0)            # الكوخ من الخارج


# ------------------------------------------------------------------ أدوات الزمن
def sm(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    if isinstance(a, tuple):
        return tuple(x + (y - x) * u for x, y in zip(a, b))
    return a + (b - a) * u


def kf(t, keys, ease=True):
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = (t - t0) / (t1 - t0) if t1 > t0 else 1
            return lerp(v0, v1, sm(u) if ease else u)
    return keys[-1][1]


def rng(t, a, b):
    return sm((t - a) / (b - a)) if b > a else float(t >= a)


def pulse(t, a, b):
    return math.sin(math.pi * max(0.0, min(1.0, (t - a) / (b - a)))) if b > a else 0.0


def moving(t, keys):
    return any(t0 < t < t1 and abs(v0 - v1) > 1 for (t0, v0), (t1, v1) in zip(keys, keys[1:]))


def bird_walk(ph, amp=1.0):
    s, c = math.sin(ph), math.cos(ph)
    return dict(ankles=[(-30 + 16 * amp * s, -4 - 12 * amp * max(0, c)), (34 - 16 * amp * s, -4 - 12 * amp * max(0, -c))],
                dy=-4 * amp * abs(s))


def twig_walk(ph, amp=1.0):
    s, c = math.sin(ph), math.cos(ph)
    return dict(ankles=[(-30 + 24 * amp * s, -40 - 16 * amp * max(0, c)), (30 - 24 * amp * s, -40 - 16 * amp * max(0, -c))],
                dy=-4 * amp * abs(s))


def P(w=None, **kw):
    if w:
        kw.update(w)
    return Pose(**kw)


def B(x, pose, t, flip=False, y=GY, k=BK, op=1.0, rot=0.0):
    s = place(draw_bird(pose, t), x, y, k, flip, rot)
    hx, hy = LAST["bird_hand"]
    LAST["bird_hand_w"] = (x + (-hx if flip else hx) * k, y + hy * k)
    if "pencil_tip" in LAST:
        px, py = LAST["pencil_tip"]
        LAST["pencil_tip_w"] = (x + (-px if flip else px) * k, y + py * k)
    return s if op >= 1 else f'<g opacity="{max(0, op):.3f}">{s}</g>'


def G(x, pose, t, y=GY, k=TK, op=1.0, flip=False, rot=0.0):
    s = place(draw_twig(pose, t), x, y, k, flip, rot)
    for nm in ("twig_handR", "twig_handL"):
        hx, hy = LAST[nm]
        LAST[nm + "_w"] = (x + (-hx if flip else hx) * k, y + hy * k)
    return s if op >= 1 else f'<g opacity="{max(0, op):.3f}">{s}</g>'


def strike_hit(t):
    return max([0.0] + [max(0.0, 1 - abs(t - s_) / 0.22) for s_ in STRIKES])


def flint_neck(bx, by, flip, k, op=1.0):
    """حجر الصوّان معلّق بخيط على صدر رصّوص."""
    d = -1 if flip else 1
    nx, ny = bx + d * 4 * k, by - 104 * k
    sx, sy = bx + d * 26 * k, by - 58 * k
    s_ = line(f"M{nx:.0f},{ny:.0f} Q{(nx + sx) / 2 - d * 10:.0f},{(ny + sy) / 2:.0f} {sx:.0f},{sy - 14 * k:.0f}", 2.6, INK)
    s_ += sharp_stone(sx, sy, 0, 0.8 * k)
    return s_ if op >= 1 else f'<g opacity="{max(0, op):.3f}">{s_}</g>'


def dusty(t):
    """كم الغبار/السخام على الوجهين."""
    return 0.4 * rng(t, 16.4, 17.2) + 0.3 * rng(t, 25.0, 25.8) + 0.3 * rng(t, 61.6, 62.4)


def dust_on(x, y, k, t, seed, amt):
    if amt <= 0.05:
        return ""
    r = __import__("random").Random(seed)
    b = ""
    for i in range(int(3 + 6 * amt)):
        b += (f'<ellipse cx="{x + r.uniform(-40, 40) * k:.0f}" cy="{y + r.uniform(-40, 40) * k:.0f}" rx="{r.uniform(8, 18) * k:.0f}" '
              f'ry="{r.uniform(5, 11) * k:.0f}" fill="{SOOT}" opacity="{0.45 * min(1, amt):.2f}"/>')
    return b


# ================================================================== الخارج: الوصول (0–6) والخروج والنهاية (108.6–120)
def door_world():
    x, y, k = CAB
    return x - 13 * k + 9, y


def scene_out(t):
    end = t >= 100
    burn = rng(t, 108.6, 110.0) if end else 0.0
    collapse = rng(t, 117.0, 118.0) if end else 0.0
    ruin = 1.0 if (end and t >= 118.0) else 0.0
    fire_w = burn * (1 - 0.6 * ruin)
    b = dark_world(t, fire=fire_w)
    dx, dy_ = door_world()
    door_open = (not end and t >= 4.4) or (end and t < 110.2)
    b += cabin_out(*CAB[:2], CAB[2], burn=burn if ruin < 1 else 0, collapse=collapse, t=t, door_open=door_open, ruin=ruin)
    if ruin > 0:
        b += ash_cloud(960, 700, t, 0.9 * (1 - rng(t, 118.0, 119.4)))
    items = []
    if not end:
        # يصلان مرتجفين إلى الباب ويدخلان
        tk = [(0.8, -120), (4.2, dx - 60), (4.8, dx)]
        bk = [(0.0, -520), (4.4, dx - 300), (4.8, dx - 300), (5.4, dx)]
        tx, bx = kf(t, tk, False), kf(t, bk, False)
        sh = 2.4 * math.sin(t * 47)
        tw = twig_walk(t * 2 * math.pi * 1.3, 0.8) if moving(t, tk) else {}
        bw = bird_walk(t * 2 * math.pi * 1.5, 0.8) if moving(t, bk) else {}
        top = 1 - rng(t, 4.6, 5.0)
        bop = 1 - rng(t, 5.3, 5.7)
        armR = (84, -190) if 4.0 < t < 4.6 else (60, -150)
        items.append((1, G(tx + sh, P(tw, leaves=0.15, look=(1, -0.1), lid=0.35, pupil=0.2, armL=(-60, -150), armR=armR), t, y=EY, k=0.72, op=top)))
        items.append((2, B(bx + sh, P(bw, crest=0.2, brow=1, mouth="grit", look=(1, 0), lid=0.25, pupil=0.2, armR=(96, -70), pencil=-40), t,
                           y=EY, k=0.85, op=bop)))
        items.append((2.05, flint_neck(bx + sh, EY, False, 0.85, bop)))
    else:
        if t < 110.0:                                      # يندفعان من الباب المشتعل إلى الأمام
            u = rng(t, 108.7, 109.9)
            tx, ty, tkk = lerp(dx - 30, 700, u), lerp(EY, 1000, u), lerp(0.72, 0.95, u)
            bx, by, bkk = lerp(dx + 30, 1240, rng(t, 108.9, 110.0)), lerp(EY, 1000, rng(t, 108.9, 110.0)), lerp(0.85, 1.05, rng(t, 108.9, 110.0))
            tp = P(twig_walk(t * 2 * math.pi * 2.2, 1.0), leaves=1.0, brow=1, look=(-1, 0), pupil=0.1, armL=(-70, -250), armR=(70, -250))
            bp = P(bird_walk(t * 2 * math.pi * 2.4, 0.8), crest=1.0, brow=1, mouth="open", look=(1, 0), pupil=0.1, pencil=-130, pencil_in="L")
            items.append((1, G(tx, tp, t, y=ty, k=tkk, flip=True)))
            items.append((2, B(bx, bp, t, y=by, k=bkk)))
            amt = 1.0
            items.append((3, dust_on(tx, ty - 250 * tkk, tkk, t, 4, amt) + dust_on(bx, by - 150 * bkk, bkk, t, 6, amt)))
        else:
            items += ending(t)
    b += "".join(s for _, s in sorted(items, key=lambda i: i[0]))
    b += ash_fall(t, 140, wind=70 if not end else 40)
    return b


def ending(t):
    items = []
    tx = 700 + 80 * rng(t, 118.6, 119.6)
    bx = 1240 - 90 * rng(t, 118.6, 119.6)
    huddle = rng(t, 118.6, 119.4)
    sh = 2.6 * math.sin(t * 45) * (rng(t, 110.0, 110.6) * (1 - rng(t, 111.4, 111.8)) + huddle)
    pant = 6 * abs(math.sin(t * 6)) * (1 - rng(t, 111.0, 111.6))
    frozen = 115.6 <= t < 117.0
    relief = rng(t, 112.8, 113.6) * (1 - rng(t, 116.4, 117.2))
    look_each = rng(t, 117.0, 117.6)
    base = dict(dy=46 + pant, tilt=-4, ankles=[(-60, -30), (40, -30)])
    if t < 111.6:
        tp = P(leaves=0.3, look=(1, 0.3), lid=0.4, pupil=0.2, armR=(70, -150), armL=(-70, -170), **base)
    elif t < 112.8:                                        # يفتح حقيبته ويُخرج جمرة صغيرة
        tp = P(leaves=0.4, look=(-0.6, 0.8), lid=0.2, pupil=0.2, armR=(60, -150), armL=lerp((-70, -170), (-60, -150), pulse(t, 111.6, 112.8)), **base)
    else:
        tp = P(leaves=0.4 + 0.5 * relief - 0.3 * rng(t, 116.4, 117.0), look=(1, 0.6 - 0.6 * look_each), lid=0.35 * relief + 0.45 * look_each, pupil=0.2,
               armR=lerp((70, -150), (84, -150), relief), armL=(-70, -170), **base)
    items.append((1, G(tx + sh, tp, 0.0 if frozen else t, y=1000, k=0.95)))
    if t < 112.8:
        bp = P(crest=0.5, brow=1, mouth="none", look=(-1, 0.4), lid=0.4, pupil=0.22, armR=(100, -70), pencil=-130, pencil_in="L", dy=pant * 0.5)
    else:
        bp = P(crest=0.5 + 0.4 * relief - 0.45 * rng(t, 116.4, 117.0), brow=1, mouth="open" if relief > 0.5 and not frozen else "none",
               look=(-1, 0.6 - 0.6 * look_each), lid=0.35 * relief + 0.45 * look_each, pupil=0.22,
               armR=lerp((100, -70), (112, -60), relief), pencil=-130, pencil_in="L")
    items.append((2, B(bx - sh, bp, 0.0 if frozen else t, flip=True, y=1000, k=1.05)))
    items.append((3, dust_on(tx, 1000 - 250, 0.95, t, 4, 1.0) + dust_on(bx, 1000 - 150, 1.05, t, 6, 1.0)))
    # الجمرة: من الحقيبة إلى بينهما
    if t >= 111.9:
        bag = (tx - 34 * 0.95, 1000 + (-150 + 46) * 0.95)
        p = lerp(bag, (960, 985), rng(t, 112.0, 112.8))
        glow = 1 - rng(t, 115.6, 116.0)
        items.append((2.5, ember(p[0], p[1], glow, t, r=22)))
        if 115.6 <= t < 117.4:                             # خيط دخان صغير
            items.append((2.6, smoke_arms(960, 965, t, 0.35 * (1 - rng(t, 116.4, 117.4)), n=1)))
    if 114.4 <= t < 115.7:                                 # ندفة الصقيع الزرقاء
        u = rng(t, 114.4, 115.6)
        items.append((2.7, frost_flake(960 + 30 * math.sin(t * 3) * (1 - u), lerp(320, 955, u), 1.3)))
    return items


# ================================================================== الداخل (6–108.6)
def stove_state(t):
    door = rng(t, 13.2, 13.8) * (1 - rng(t, 49.0, 49.4)) + rng(t, 61.0, 61.4) * (t > 60)
    fuel = rng(t, 43.6, 44.2) * (1 - rng(t, 59.6, 60.2))
    fire = 0.28 * rng(t, 46.8, 47.2) + 0.5 * rng(t, 48.2, 49.6)
    fire = fire * (1 - rng(t, 60.0, 60.4)) + 0.3 * rng(t, 80.0, 80.4) * (1 - 0.5 * rng(t, 104.0, 106.0))
    coal = rng(t, 60.2, 61.0) * (1 - rng(t, 80.0, 80.4))
    ash = 0.0
    smoke = 0.3 * fire + 0.8 * pulse(t, 60.0, 61.6) + 0.9 * rng(t, 92.0, 93.0) * (1 - rng(t, 96.0, 98.0))
    return door, fuel, fire, coal, ash, smoke


def track(t, keys):
    return kf(t, keys, False), moving(t, keys)


# مسارا الشخصيتين داخل الغرفة
TKEYS = [(6.0, 230), (7.0, 400), (7.2, 330), (8.4, 200), (8.6, 200), (9.4, 480), (10.8, 480), (12.8, 740), (30.8, 740), (32.2, 420),
         (32.6, 420), (33.1, 470), (33.6, 470), (34.6, 380), (41.6, 380), (43.2, 740), (51.0, 740), (51.6, 600), (52.2, 600), (53.0, 840),
         (55.6, 840), (56.6, 760), (90.2, 760), (91.4, 760), (103.0, 760), (104.0, 1250), (105.0, 1250), (105.8, 1350), (106.0, 1350),
         (106.6, 1080), (106.9, 1080), (108.4, 200)]
BKEYS = [(6.3, 230), (7.3, 640), (7.4, 640), (8.4, 520), (8.6, 520), (9.4, 680), (10.8, 650), (12.8, 1210), (30.8, 1210), (32.2, 680),
         (32.6, 700), (33.1, 700), (33.6, 700), (34.6, 720), (41.6, 720), (43.2, 1210), (51.0, 1210), (51.6, 1000), (52.5, 1000), (53.2, 1220),
         (55.6, 1220), (56.6, 1200), (80.8, 1200), (81.8, 1460), (82.8, 1060), (83.8, 1460), (84.6, 1080), (85.4, 1440), (86.0, 1640),
         (89.6, 1640), (91.2, 1200), (93.4, 1200), (94.6, 1440), (103.0, 1440), (104.0, 1450), (105.0, 1450), (105.8, 1560), (106.0, 1560),
         (106.6, 1220), (107.3, 1220), (108.6, 330)]


def door_state(t):
    if t < 6.0:
        return 0.0
    if t < 7.2:
        return rng(t, 6.0, 6.3)                            # تنفتح بالريح
    if t < 8.4:                                            # يدفعانه بصعوبة
        return 1 - rng(t, 7.2, 8.4) + 0.12 * math.sin(t * 9) * (1 - rng(t, 8.0, 8.4))
    if t < 108.0:
        return 0.0
    return rng(t, 108.0, 108.3)


def door_edge(t):
    return DOORX + 110 - 220 * (1 - max(0, min(1, door_state(t))))


def scene_in(t):
    door, fuel, fire, coal, ash, smoke = stove_state(t)
    window = rng(t, 95.0, 95.6)
    b = cabin_in(t, door=max(0, min(1, door_state(t))), window=window, warm=min(1, fire * 1.6 + 0.8 * fl_floor(t)), fire_world=0.0)
    b += stove(STOVEX, GY, 1.0, door=door, fire=fire, coal=coal, t=t, ash=ash, smoke=smoke)
    b += frost_mouth(STOVEX, GY, 1.0, 1 - rng(t, 46.8, 47.6))
    if 20.2 <= t < 60.2:                                   # العود الأخير
        b += stick(*STICK, -8, 0.9)
        if 22.6 <= t < 25.2:                               # جمرة ضئيلة وخيط دخان… ثم تنطفئ بالنفخ
            g_ = rng(t, 22.6, 23.0) * (1 - rng(t, 25.0, 25.2))
            b += ember(STICK[0] + 20, STICK[1] - 4, g_, t, r=7)
            b += smoke_arms(STICK[0] + 20, STICK[1] - 10, t, 0.3 * g_, n=1)
    if t < 17.9:                                           # السلة على مسمارها
        b += line(f"M{BASK[0]},{BASK[1] - 30} l0,-10", 5, INK) + basket(BASK[0], BASK[1], 0, 0.75)
    elif t >= 19.0 and t < 100:
        u = rng(t, 19.0, 19.4)
        b += basket(lerp(700, 690, u), lerp(GY - 220, GY - 40, u * u), 180, 0.75)
    if fuel > 0:                                           # الخشب داخل الفم
        for i, (lx, a) in enumerate(((-40, 12), (30, -16), (0, 4))):
            b += plank(STOVEX + lx, GY - 84 - 10 * i, a, 90, 0.9 * fuel)
    if fire > 0 and t < 60.4:                              # اللهب فوق الخشب
        b += flame(STOVEX - 6, GY - 88, 1.05 * fire, t)
    # الكرسي وبقاياه
    if t < 33.3:
        b += chair(CHX, GY, 1.2)
    else:
        b += chair(CHX, GY, 1.0, broken=rng(t, 33.3, 33.6) * (1 - 0.4 * rng(t, 40.8, 43.0)))
    items = []
    # ---- اللوح المتنازع عليه
    if 35.0 <= t < 40.0:
        off = 26 * math.sin((t - 36.2) * 4) * rng(t, 36.2, 36.8)
        b += plank(550 + off, GY - 150 if t >= 36.2 else GY - 14, 0, 200)
    # ---- غُصين
    tx, tmv = track(t, TKEYS)
    tw = twig_walk(t * 2 * math.pi * 1.4, 0.9) if tmv else {}
    tflip = False
    shiver = 2.2 * math.sin(t * 47) if t < 10.0 or 114 < t else 0
    tp = twig_pose(t, tw)
    tp["bag"] = not (105.4 <= t < 106.8)
    if tmv and (TKEYS_dir(t, TKEYS) < 0):
        tflip = True
    if 6.0 <= t < 8.6 or 17.4 <= t < 19.8:
        tflip = True
    ty = GY
    trot = 0.0
    if 32.6 <= t < 33.6:                                   # يقفز إلى الكرسي ثم يسقط
        ty = GY - 200 * pulse(t, 32.6, 33.1) if t < 33.1 else GY - 130 + 130 * rng(t, 33.3, 33.55)
    if 86.0 <= t < 89.6:                                   # ممدّد على كومة الصقيع
        trot, ty = 90, GY - 30
        tx = 1420
    if 85.4 <= t < 86.0:
        tx = lerp(kf(85.4, TKEYS, False), 1420, rng(t, 85.4, 86.0)); ty = GY - 160 * pulse(t, 85.4, 86.0)
    if 106.9 <= t < 108.4:                                 # يقفز فوق النار
        ty = GY - 280 * pulse(t, 107.2, 107.9)
    if 33.6 <= t < 34.6 or 40.0 <= t < 40.8:
        tflip = True if t < 34.6 else False
    op = 1 - rng(t, 108.2, 108.5)
    items.append((1, G(tx + shiver, tp, t, y=ty, flip=tflip, rot=trot, op=op)))
    tpos = (tx, ty)
    # ---- رصّوص
    bx, bmv = track(t, BKEYS)
    bw = bird_walk(t * 2 * math.pi * (1.6 if not (80.8 < t < 86) else 2.6), 0.8) if bmv else {}
    bp, bflip = bird_pose(t, bw)
    if bmv:
        bflip = BKEYS_dir(t, BKEYS) < 0
        bp["tilt"] = max(-5, min(5, bp.get("tilt", 0)))
        bp.pop("dy", None) if "dy" in bp and bp["dy"] > 0 else None
    if 6.3 <= t < 8.6:
        bflip = True
    if 8.6 <= t < 10.0:
        bflip = False
    by, brot = GY, 0.0
    if 32.6 <= t < 33.6:
        by = GY - 200 * pulse(t, 32.6, 33.1) if t < 33.1 else GY - 140 + 140 * rng(t, 33.3, 33.55)
    if 85.4 <= t < 86.0:
        by = GY - 200 * pulse(t, 85.4, 86.0)
    if 86.0 <= t < 89.6:
        by, brot = GY - 90, -70
    if 106.9 <= t < 108.6:
        by = GY - 260 * pulse(t, 107.5, 108.2)
    bop = 1 - rng(t, 108.4, 108.7)
    items.append((2, B(bx - shiver, bp, t, flip=bflip, y=by, rot=brot, op=bop)))
    if t < 20.2:
        items.append((2.05, flint_neck(bx - shiver, by, bflip, BK, bop)))
    elif t < 20.6:                                         # ينزعه ويضعه على حافة الفم
        u = sm(rng(t, 20.2, 20.6))
        items.append((2.05, sharp_stone(lerp(bx - 26, FLINT[0], u), lerp(by - 58, FLINT[1], u) - 40 * math.sin(math.pi * u), 0, lerp(0.8, 1.1, u))))
    bpos = (bx, by)
    # ---- الغبار والسخام على الوجهين
    da = dusty(t)
    if t < 108.6 and not (86.0 <= t < 89.6):
        items.append((3, dust_on(tx, ty - 250 * TK, TK, t, 2, da) + dust_on(bx, by - 150, 1.0, t, 3, da + 0.4 * rng(t, 61.6, 62.2))))
    if t >= 20.6:                                          # الصوّان أمام القلم
        items.append((2.5, sharp_stone(*FLINT, 0, 1.1)))
    items += props(t, tpos, bpos, bflip)
    b += "".join(s for _, s in sorted(items, key=lambda i: i[0]))
    # ---- النار على الأرض، البخار، الدخان، العاصفة
    ff = fl_floor(t)
    if t >= 100.2:
        if t < 101.4:                                      # جمرة تقفز من الفم
            u = rng(t, 100.2, 101.4)
            b += ember(lerp(STOVEX, CHX, u), GY - 150 + 0 * u - 260 * math.sin(math.pi * u) + 130 * u, 1.0, t, r=12)
        elif ff < 0.05:
            b += ember(CHX, GY - 20, 1.0, t, r=12)
        for i, fx in enumerate((CHX - 120, CHX, CHX + 120, CHX + 230)):
            s_ = ff * (1.1 + 0.2 * (i % 2)) * (1 if i < 3 else rng(t, 103.4, 104.0))
            b += flame(fx, GY + 2, s_ * (1 - 0.35 * rng(t, 104.6, 105.6)), t + i)
        if t >= 104.4:
            b += steam(CHX + 60, GY - 120, t, 1.4 * rng(t, 104.4, 104.9))
    b += smoke_room(t, 0.9 * rng(t, 92.0, 95.0) * (1 - 0.7 * rng(t, 95.6, 98.0)) + 0.6 * rng(t, 103.0, 106.0))
    if 25.0 <= t < 29.0:
        b += ash_cloud(STOVEX - 40, GY - 200, t, 0.95 * rng(t, 25.0, 25.5) * (1 - rng(t, 27.6, 29.0)))
    if 33.3 <= t < 34.6:
        b += ash_cloud(CHX, GY - 60, t, 0.5 * rng(t, 33.3, 33.5) * (1 - rng(t, 33.9, 34.6)))
    if 86.0 <= t < 87.6:
        b += steam(1560, GY - 120, t, 0.9 * (1 - rng(t, 86.6, 87.6)))
    if window > 0.5:                                       # العاصفة تبعثر الرماد في الغرفة
        k = rng(t, 95.4, 96.0) * (1 - 0.6 * rng(t, 99.0, 100.5))
        b += ash_fall(t, int(90 * k) + 1, seed=21, op=1, wind=-700, area=(0, 80, W, GY - 80))
        if t < 100.5:
            b += ash_cloud(1100, GY - 300, t * 1.3, 0.7 * k)
    return b


def fl_floor(t):
    return rng(t, 101.6, 103.0) * 0.5 + rng(t, 103.0, 104.0) * 0.6


def TKEYS_dir(t, keys):
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t0 < t < t1:
            return v1 - v0
    return 0


BKEYS_dir = TKEYS_dir


def twig_pose(t, tw):
    hold = dict(armL=(-60, -150), armR=(60, -150))
    if t < 8.4:
        if t < 7.2:
            return P(tw, leaves=0.1, look=(1, 0), lid=0.3, pupil=0.2, **hold)
        push = 8 * math.sin(t * 9)
        return P(tw, leaves=0.0, brow=-1, look=(1, 0), pupil=0.16, tilt=10, armL=(80, -200 + push), armR=(96, -190 + push))
    if t < 10.0:                                           # يلتصقان من البرد
        return P(tw, leaves=0.1, look=(1, 0.2), lid=0.5, pupil=0.2, armL=(-50, -150), armR=(50, -150))
    if t < 12.8:
        return P(tw, leaves=0.2 + 0.6 * rng(t, 10.2, 10.8), look=(1, 0), lid=0.1, pupil=0.18, **hold)
    if t < 16.2:                                           # يطلّ داخل المدفأة
        lean = rng(t, 14.0, 14.8)
        return P(leaves=0.8, look=(1, 0.6 * lean), lid=0.0, pupil=0.16, tilt=16 * lean, armL=(-60, -150), armR=(84, -170))
    if t < 17.4:                                           # فارغة متجمّدة… خيبة
        return P(leaves=0.1, look=(1, 0.3), lid=0.5, pupil=0.2, tilt=16 * (1 - rng(t, 16.6, 17.2)), armL=(-50, -140), armR=(50, -140))
    if t < 18.0:                                           # يلتفت إلى سلة الحطب ويأخذها
        u = rng(t, 17.5, 17.9)
        return P(leaves=0.5, look=(1, -0.5), lid=0.0, pupil=0.16, armL=(-50, -150), armR=lerp((60, -150), (88, -272), u))
    if t < 19.0:                                           # يقلبها وينفضها: عود واحد فقط
        u = rng(t, 18.0, 18.4)
        shake = 8 * math.sin(t * 30) * rng(t, 18.3, 18.5) * (1 - rng(t, 18.7, 18.9))
        return P(leaves=0.6, look=(0.8, 0.2) if t < 18.6 else (0.6, 0.9), lid=0.0, pupil=0.16,
                 armR=(lerp(88, 70, u), lerp(-272, -300, u) + shake), armL=(lerp(-50, 40, rng(t, 18.4, 18.7)), lerp(-150, -190, rng(t, 18.4, 18.7))))
    if t < 19.8:                                           # يحدّق في العود الوحيد
        return P(leaves=0.15 + 0.6 * rng(t, 19.5, 19.8), look=(0.6, 0.9), lid=0.45 * (1 - rng(t, 19.5, 19.8)), pupil=0.22,
                 armR=(50, -150), armL=(40, -190))
    if t < 20.4:                                           # يرميه في المدفأة
        throw = rng(t, 19.8, 20.2)
        return P(leaves=0.8, look=(1, 0.4), pupil=0.16, armL=(-50, -150), armR=lerp((40, -170), (96, -220), throw))
    if t < 23.6:                                           # يراقب الشرر بلهفة
        hope = rng(t, 22.6, 23.0)
        return P(leaves=0.6 + 0.4 * hope, look=(1, 0.6), lid=0.0, pupil=0.16 + 0.04 * hope, tilt=8 + 4 * hope, armL=(-60, -150), armR=(70, -160))
    if t < 25.0:                                           # ينفخ… بقوة زائدة
        return P(leaves=0.6, look=(1, 0.5), lid=0.0, pupil=0.16, tilt=14 + 3 * math.sin(t * 6), armL=(-60, -150), armR=(70, -160))
    if t < 30.0:                                           # يسعل بصمت
        cough = abs(math.sin(t * 7)) * (1 - rng(t, 28.4, 29.4))
        return P(leaves=0.3, look=(-0.4, 0.4), lid=0.7, lid2=1.0, pupil=0.2, tilt=-6 + 10 * cough, dy=6 * cough, armL=(-40, -170), armR=(40, -170))
    if t < 32.6:
        # ينظر إلى الكرسي، ثم إلى المدفأة، ثم إلى الكرسي: فكرة!
        lk = (-1, 0.2) if t < 30.4 else (1, 0.5) if t < 30.75 else (-1, 0)
        return P(tw, leaves=0.3 + 0.7 * rng(t, 30.6, 30.8), look=lk, lid=0.0, pupil=0.16 - 0.04 * rng(t, 30.6, 30.8), **hold)
    if t < 33.6:                                           # يقفز ويجلس فينهار الكرسي
        return P(leaves=1.0, look=(1, 0.3), lid=0.2, pupil=0.18, dy=40 * rng(t, 33.0, 33.2), ankles=[(-50, -36), (40, -36)], armL=(-80, -220), armR=(80, -220))
    if t < 35.0:                                           # يزحف من تحته
        return P(tw, leaves=0.2, look=(-1, 0.4), lid=0.4, pupil=0.2, dy=30, tilt=-8, armL=(-70, -150), armR=(60, -150))
    if t < 36.2:                                           # يحدّق في اللوح
        return P(leaves=0.9, brow=-1, look=(1, 0.6), lid=0.25, pupil=0.14, **hold)
    if t < 40.0:                                           # شدّ وجذب
        off = 26 * math.sin((t - 36.2) * 4) * rng(t, 36.2, 36.8)
        return P(leaves=1.0, brow=-1, look=(1, 0.1), lid=0.2, pupil=0.14, tilt=-6 + 0.15 * off,
                 armL=(min(84, (550 + off - 100 - 410) / TK), -176), armR=(min(98, (550 + off - 100 - 380) / TK), -176), ankles=[(-50, -40), (30, -40)])
    if t < 41.6:                                           # ينكسر اللوح فيسقط
        f = pulse(t, 40.0, 41.0)
        return P(leaves=1.0, brow=1, look=(1, -0.4), pupil=0.1, tilt=-14 * f, dy=20 * f, armL=(-60, -150), armR=(84, -190))
    if t < 44.2:                                           # يحمل قطعته إلى المدفأة ويرميها
        return P(tw, leaves=0.8, look=(1, 0.2), pupil=0.18, armL=(-60, -150), armR=(80, -200) if t > 43.4 else (84, -170))
    if t < 47.0:
        return P(leaves=0.9, look=(1, 0.6), lid=0.0, pupil=0.16, tilt=6, **hold)
    if t < 48.4:                                           # ينحني بفارغ الصبر
        return P(leaves=1.0, look=(1, 0.6), lid=0.0, pupil=0.2, tilt=14, armL=(-60, -150), armR=(84, -170))
    if t < 51.0:                                           # يمدّ يديه إلى الشعلة
        return P(leaves=1.0, look=(1, 0.4), lid=0.35, pupil=0.22, armL=(-40, -170), armR=(94, -186))
    if t < 52.2:                                           # يتزحلق بعد الدفعة
        f = pulse(t, 51.0, 52.2)
        return P(leaves=1.0, brow=1, look=(1, 0), pupil=0.12, tilt=-16 * f, armL=(-84, -230), armR=(84, -230))
    if t < 53.0:                                           # يعود ويدفعه
        return P(tw, leaves=1.0, brow=-1, look=(1, 0), pupil=0.14, tilt=10, armL=(-40, -170), armR=(100, -200))
    if t < 55.6:                                           # نظرات التحدّي
        return P(leaves=1.0, brow=-1, look=(1, 0), lid=0.3, pupil=0.14, armL=(-50, -150), armR=(50, -150))
    if t < 60.0:                                           # يتقاسمان ويبتسمان
        return P(tw, leaves=1.0, look=(1, 0.3), lid=0.45, pupil=0.22, dy=6 * rng(t, 56.8, 57.6), armL=(-40, -170), armR=(94, -186))
    if t < 65.0:                                           # الشعلة تنطفئ، يلوّح للدخان
        wave = 30 * math.sin(t * 10) * rng(t, 62.2, 62.6) * (1 - rng(t, 64.4, 64.8))
        return P(leaves=0.4, brow=1, look=(1, 0.3), lid=0.1, pupil=0.14, armL=(-60, -170), armR=(80, -210 + wave))
    if t < 70.0:                                           # يرى الفحم الجائع
        return P(leaves=0.2, look=(1, 0.6) if t < 67 else (1, 0.0), lid=0.2, pupil=0.12, tilt=10 * rng(t, 65.0, 65.6) * (1 - rng(t, 66.6, 67.2)), **hold)
    if t < 76.6:
        if 73.0 <= t < 75.4:                               # يشير إلى الريح ثم إلى النار
            return P(leaves=0.5, brow=1, look=(1, -0.6) if t < 74.2 else (1, 0.4), pupil=0.18, armL=(-50, -150),
                     armR=(80, -300) if t < 74.2 else (100, -190))
        return P(leaves=0.3, look=(1, 0.2), lid=0.3, pupil=0.2, **hold)
    if t < 80.4:
        return P(leaves=0.8, look=(1, 0.4), lid=0.1, pupil=0.18, **hold)
    if t < 86.0:                                           # يطارده بقطعة قماش
        flap = 24 * math.sin(t * 12)
        return P(tw, leaves=1.0, brow=1, look=(1, 0), pupil=0.12, armL=(-50, -170), armR=(76, -250 + flap))
    if t < 89.6:                                           # ممدّد على الصقيع، مذهول
        return P(leaves=0.6, look=(0.3, -1), lid=0.5, pupil=0.2, armL=(-60, -160), armR=(70, -150))
    if t < 92.6:
        return P(tw, leaves=0.6, look=(1, 0.2), lid=0.3, pupil=0.2, **hold)
    if t < 96.0:                                           # يدفع الدخان بعصاه نحو المدخنة
        jab = 16 * math.sin(t * 8)
        return P(leaves=0.6, brow=1, look=(1, -0.8), pupil=0.16, armL=(-50, -170), armR=(70, -300 + jab))
    if t < 100.0:                                          # العاصفة: يحمي وجهه
        return P(leaves=1.0, brow=1, look=(1, 0.2), lid=0.6, pupil=0.16, tilt=-10, armL=(40, -260), armR=(70, -250))
    if t < 103.0:
        late = rng(t, 102.6, 103.0)
        return P(leaves=0.6 + 0.4 * late, brow=1, look=(-1, 0.4) if late > 0.5 else (1, 0.2), pupil=0.2 - 0.1 * late, **hold)
    if t < 106.0:                                          # يرمي الصقيع، ثم يدفعه البخار
        throw = pulse(t, 104.0, 104.5) + pulse(t, 104.7, 105.2)
        return P(tw, leaves=1.0, brow=1, look=(-1, 0.1), pupil=0.12, tilt=-10 * rng(t, 105.0, 105.6),
                 armL=(-60, -150), armR=(10 + 92 * math.cos(math.radians(60 - 180 * throw)), -236 + 92 * math.sin(math.radians(60 - 180 * throw))))
    return P(tw, leaves=1.0, brow=1, look=(-1, 0), pupil=0.1, armL=(-70, -240), armR=(70, -250), bag=t >= 106.8)


def bird_pose(t, bw):
    """يعيد الوضعية واتجاه الوجه (flip)."""
    std = dict(armR=(100, -70), pencil=-40)
    if t < 8.4:
        if t < 7.4:
            return P(bw, crest=0.3, brow=1, mouth="grit", look=(1, 0), pupil=0.2, **std), True
        push = 6 * math.sin(t * 9)
        return P(crest=0.8, brow=-1, mouth="grit", look=(1, -0.2), pupil=0.16, armR=(110, -110 + push), pencil=-176, tilt=8), True
    if t < 10.0:                                           # ظهراً لظهر من البرد
        return P(bw, crest=0.2, brow=1, mouth="grit", look=(-1, 0.1), lid=0.3, pupil=0.2, **std), False
    if t < 12.8:
        return P(bw, crest=0.3 + 0.6 * rng(t, 10.2, 10.6), brow=1, mouth="none", look=(1, 0), pupil=0.16, **std), False
    if t < 16.2:                                           # يفتح الشبكة ويطلّ
        open_ = pulse(t, 13.0, 14.0)
        lean = rng(t, 14.0, 14.8)
        return P(crest=0.9, brow=1, mouth="none", look=(1, 0.6 * lean), pupil=0.16, tilt=10 * lean,
                 armR=lerp((100, -70), (112, -90), open_), pencil=-130, pencil_in="L"), True
    if t < 20.0:
        return P(crest=0.15, brow=1, mouth="none", look=(1, 0.0), lid=0.5, pupil=0.2, tilt=10 * (1 - rng(t, 16.8, 17.6)), pencil=-130, pencil_in="L",
                 armR=(96, -60)), True
    if t < 20.6:
        return P(crest=0.15 + 0.7 * rng(t, 19.8, 20.2), brow=1, mouth="none", look=(1, 0.6), lid=0.5 * (1 - rng(t, 19.8, 20.1)), pupil=0.2,
                 tilt=6 * rng(t, 20.1, 20.4), pencil=-130, pencil_in="L", armR=(96, -60)), True
    if t < 23.6:                                           # يضرب القلم بحجر الصوّان
        h = strike_hit(t)
        return P(crest=0.8, brow=-1, mouth="grit", look=(1, 0.8), pupil=0.18, armR=(104, -80 - 14 * (1 - h)), pencil=lerp(-22, 10, h), tilt=4), True
    if t < 25.0:
        return P(crest=0.9, brow=1, mouth="none", look=(1, 0.6), pupil=0.18, tilt=4, armR=(100, -80), pencil=-130, pencil_in="L"), True
    if t < 30.0:
        cough = abs(math.sin(t * 7 + 1)) * (1 - rng(t, 28.4, 29.4))
        return P(crest=0.4, brow=1, mouth="none", look=(1, 0.4), lid=0.7, lid2=1.0, pupil=0.2, tilt=-8 + 10 * cough, dy=5 * cough,
                 armR=(80, -110), pencil=-130, pencil_in="L"), True
    if t < 32.6:
        return P(bw, crest=0.8, brow=1, mouth="none", look=(1, 0.2) if t > 30.8 else (1, 0.4), pupil=0.16, **std), True
    if t < 33.6:
        return P(crest=1.0, brow=1, mouth="open", look=(1, 0.3), pupil=0.14, armR=(100, -110), pencil=-130, pencil_in="L"), True
    if t < 35.0:
        return P(bw, crest=0.4, brow=1, mouth="grit", look=(1, 0.3), lid=0.4, pupil=0.2, tilt=8, pencil=-130, pencil_in="L"), False
    if t < 36.2:
        return P(crest=0.9, brow=-1, mouth="none", look=(1, 0.6), lid=0.25, pupil=0.14, pencil=-130, pencil_in="L", armR=(100, -70)), True
    if t < 40.0:
        off = 26 * math.sin((t - 36.2) * 4) * rng(t, 36.2, 36.8)
        hx = 720 - (550 + off + 100)
        return P(crest=1.0, brow=-1, mouth="grit", look=(1, 0.1), pupil=0.14, tilt=-6 - 0.15 * off, armR=(hx, -150), pencil=-130, pencil_in="L"), True
    if t < 41.6:
        f = pulse(t, 40.0, 41.0)
        return P(crest=1.0, brow=1, mouth="open", look=(1, -0.4), pupil=0.1, tilt=-12 * f, dy=6 * f, armR=(100, -110), pencil=-130, pencil_in="L"), True
    if t < 44.2:
        return P(bw, crest=0.8, brow=1, mouth="none", look=(1, 0.2), pupil=0.18, armR=(110, -90) if t > 43.4 else (100, -80), pencil=-130, pencil_in="L"), t >= 43.2
    if t < 47.0:                                           # الصوّان مرة أخرى حتى تشتعل
        h = strike_hit(t)
        return P(crest=0.8, brow=-1, mouth="grit", look=(1, 0.8), pupil=0.18, armR=(104, -80 - 14 * (1 - h)), pencil=lerp(-22, 10, h), tilt=4), True
    if t < 48.4:
        return P(crest=1.0, brow=1, mouth="none", look=(1, 0.5), pupil=0.2, tilt=12, armR=(100, -70), pencil=-130, pencil_in="L"), True
    if t < 51.0:
        return P(crest=0.9, brow=1, mouth="open", look=(1, 0.4), lid=0.35, pupil=0.2, armR=(112, -84), pencil=-130, pencil_in="L"), True
    if t < 52.5:                                           # يدفع غُصين بوركه
        return P(bw, crest=0.9, brow=-1, mouth="grit", look=(1, 0), pupil=0.16, tilt=8, armR=(112, -84), pencil=-130, pencil_in="L"), True
    if t < 53.4:
        f = pulse(t, 52.5, 53.4)
        return P(crest=1.0, brow=1, mouth="open", look=(1, 0), pupil=0.12, tilt=-12 * f, pencil=-130, pencil_in="L", armR=(100, -110)), True
    if t < 55.6:
        return P(crest=1.0, brow=-1, mouth="grit", look=(1, 0), lid=0.3, pupil=0.14, pencil=-130, pencil_in="L", armR=(100, -70)), True
    if t < 60.0:
        return P(bw, crest=0.7, brow=1, mouth="open" if t > 57 else "none", look=(1, 0.3), lid=0.45, pupil=0.22, dy=4 * rng(t, 56.8, 57.6),
                 armR=(112, -84), pencil=-130, pencil_in="L"), True
    if t < 65.0:
        opn = pulse(t, 60.8, 61.6)
        wave = 26 * math.sin(t * 11) * rng(t, 62.2, 62.6) * (1 - rng(t, 64.4, 64.8))
        hit = rng(t, 61.4, 61.7)
        return P(crest=0.9, brow=1, mouth="open" if hit > 0.5 and t < 62.4 else "none", look=(1, 0.2), lid=0.6 * hit * (1 - rng(t, 63.4, 64.0)),
                 pupil=0.14, tilt=-10 * pulse(t, 61.5, 62.4), armR=(112, -90 + 20 * opn + wave), pencil=-130, pencil_in="L"), True
    if t < 70.0:
        return P(crest=0.6, brow=1, mouth="none", look=(1, 0.6) if t < 67 else (1, 0.0), lid=0.2, pupil=0.12, tilt=10 * rng(t, 65.0, 65.6) * (1 - rng(t, 66.6, 67.2)),
                 pencil=-130, pencil_in="L", armR=(100, -70)), True
    if t < 71.4:                                           # ينظر إلى وشاحه ثم إلى المدفأة
        return P(crest=0.5, brow=1, mouth="none", look=(-0.3, 1) if t < 70.8 else (1, 0.3), pupil=0.18, pencil=-130, pencil_in="L", armR=(100, -70)), True
    if t < 75.6:                                           # يضمّ الوشاح إلى صدره
        return P(crest=0.3, brow=1, mouth="none", look=(1, 0.2), lid=0.4, pupil=0.2, armR=(92, -60), pencil=-130, pencil_in="L"), True
    if t < 76.6:                                           # يتنهّد
        return P(crest=0.1, brow=1, mouth="none", look=(1, 0.6), lid=0.6, pupil=0.2, dy=6 * pulse(t, 75.6, 76.6), pencil=-130, pencil_in="L", armR=(96, -66)), True
    if t < 80.4:                                           # يضع طرف الوشاح في الفم
        return P(crest=0.3, brow=1, mouth="none", look=(1, 0.6), lid=0.3, pupil=0.2, tilt=8, armR=(112, -84), pencil=-130, pencil_in="L"), True
    if t < 86.0:                                           # مذعور يركض
        return P(bw, crest=1.0, brow=1, mouth="open", look=(1, 0), pupil=0.1, armR=(90, -130), pencil=-130, pencil_in="L"), True
    if t < 89.6:
        return P(crest=0.3, brow=1, mouth="none", look=(0.3, -1), lid=0.4, pupil=0.2, pencil=-130, pencil_in="L", armR=(100, -70)), False
    if t < 93.4:
        return P(bw, crest=0.5, brow=1, mouth="none", look=(1, 0.2), lid=0.3, pupil=0.2, pencil=-130, pencil_in="L", armR=(100, -70)), True
    if t < 95.6:                                           # يفتح النافذة بقلمه
        up = rng(t, 94.6, 95.0)
        return P(bw, crest=0.8, brow=1, mouth="grit", look=(1, -0.8), pupil=0.16, armR=lerp((100, -70), (100, -140), up), pencil=lerp(-40, -62, up)), False
    if t < 100.0:
        return P(crest=1.0, brow=1, mouth="grit", look=(1, 0), lid=0.6, pupil=0.16, tilt=8, armR=(80, -140), pencil=-130, pencil_in="L"), True
    if t < 103.0:
        late = rng(t, 102.6, 103.0)
        return P(crest=0.5 + 0.5 * late, brow=1, mouth="open" if late > 0.5 else "none", look=(1, 0.3), pupil=0.2 - 0.1 * late,
                 pencil=-130, pencil_in="L", armR=(100, -70)), True
    if t < 105.4:                                          # يرمي الصقيع على النار
        throw = pulse(t, 104.0, 104.5) + pulse(t, 104.7, 105.2)
        return P(crest=1.0, brow=1, mouth="grit", look=(1, 0), pupil=0.12, armR=lerp((100, -70), (90, -140), throw), pencil=-130, pencil_in="L"), True
    if t < 106.9:                                          # البخار يدفعه، القلم يطير
        return P(bw, crest=1.0, brow=1, mouth="open", look=(1, 0.4), pupil=0.1, armR=(100, -110),
                 pencil_in="X"), True
    return P(bw, crest=1.0, brow=1, mouth="open", look=(1, 0), pupil=0.1, armR=(90, -130), pencil=-130, pencil_in="L"), True


def props(t, tpos, bpos, bflip):
    """أغراض تتحرك بين اليدين: القطعتان، الحجر، الشرر، الوشاح، القماش، العصا، الصقيع، القلم والحقيبة."""
    items = []
    tx, ty = tpos
    bx, by = bpos
    th = LAST["twig_handR_w"]
    bh = LAST["bird_hand_w"]
    # نصفا اللوح بعد الانكسار
    if 40.0 <= t < 44.2:
        if t < 40.8:
            u = rng(t, 40.0, 40.6)
            items.append((2.5, plank(450 - 60 * u, GY - 150 + 130 * u, -30 * u, 100) + plank(650 + 60 * u, GY - 150 + 130 * u, 30 * u, 100)))
        elif t < 43.4:
            items.append((2.5, plank(th[0], th[1] - 6, -20, 100) + plank(bh[0], bh[1] - 6, 20, 100)))
        else:
            u = rng(t, 43.4, 44.0)
            items.append((2.5, plank(lerp(th[0], STOVEX - 20, u), lerp(th[1], GY - 110, u) - 120 * math.sin(math.pi * u), -20 + 200 * u, 100)
                          + plank(lerp(bh[0], STOVEX + 20, u), lerp(bh[1], GY - 110, u) - 120 * math.sin(math.pi * u), 20 - 200 * u, 100)))
    # السلة في يد غُصين، والعود الوحيد يسقط في يده الأخرى ثم يُرمى
    if 17.9 <= t < 19.0:
        rot = 180 * sm(rng(t, 18.0, 18.4))
        items.append((2.4, basket(th[0], th[1] + 30 * math.cos(math.radians(rot)), rot, 0.75)))
    tl = LAST["twig_handL_w"]
    if 18.5 <= t < 19.8:
        u = rng(t, 18.5, 18.75)
        sx, sy = lerp((th[0], th[1] + 40), tl, u)
        items.append((2.6, stick(sx, sy - 6, lerp(60, -10, u), 0.9)))
    if 19.8 <= t < 20.2:
        u = rng(t, 19.8, 20.2)
        items.append((2.6, stick(lerp(th[0], STICK[0], u), lerp(th[1], STICK[1], u) - 140 * math.sin(math.pi * u), -8 + 360 * u, 0.9)))
    # شرر الصوّان: نجوم كبيرة تطير إلى الخشب داخل الفم
    for s_ in STRIKES:
        if s_ <= t < s_ + 0.55:
            u = rng(t, s_, s_ + 0.55)
            for i in range(7):
                ang = math.radians(200 + i * 14)
                r_ = 60 + 150 * u + 12 * i
                px = FLINT[0] - 6 + r_ * math.cos(ang) * (0.6 + 0.07 * i)
                py = FLINT[1] - 40 + r_ * math.sin(ang) * 0.5 + 120 * u * u
                items.append((3, spark(px, py, 1.1 - 0.5 * u, 1 - u * u)))
            if u < 0.3:
                items.append((3, f'<circle cx="{FLINT[0]}" cy="{FLINT[1] - 40}" r="{30 * (1 - u / 0.3):.0f}" fill="{FIRE3}" opacity="0.6"/>'))
    # نفخ الرماد
    if 23.6 <= t < 25.0:
        hx, hy = tx + 70, GY - 250 * TK
        for i in range(3):
            u = ((t - 23.6) * 1.5 + i / 3) % 1.0
            items.append((3, line(f"M{hx + 60 * u:.0f},{hy + 20 * i + 30 * u:.0f} q20,-8 40,0", 3, FROST_D).replace("<path", f'<path opacity="{1 - u:.2f}"', 1)))
    # الوشاح في المدفأة ثم مشتعلاً على ظهره
    if 76.6 <= t < 80.6:
        nx, ny = bx - 30, by - 100
        u = rng(t, 76.6, 77.6) * (1 - rng(t, 80.2, 80.6))
        ex, ey = lerp((nx, ny), (STOVEX + 30, GY - 120), u)
        d = f"M{nx:.0f},{ny:.0f} Q{(nx + ex) / 2:.0f},{max(ny, ey) + 30:.0f} {ex:.0f},{ey:.0f}"
        items.append((1.8, line(d, 22 + OUT, INK) + line(d, 22, SCARF)))
        if t >= 78.6:
            items.append((1.9, ember(ex, ey, rng(t, 78.6, 79.4), t, r=10) + flame(ex, ey, 0.25 * rng(t, 79.4, 80.0), t)))
    if 80.4 <= t < 86.0:
        back = 1 if bflip else -1
        items.append((2.6, flame(bx + back * 70, by - 40, 0.45 + 0.1 * math.sin(t * 9), t)))
    if 86.0 <= t < 100:                                     # طرف الوشاح متفحّم
        pass
    # قطعة القماش في يد غُصين أثناء المطاردة
    if 80.8 <= t < 86.0:
        items.append((2.7, shape(blob(th[0] + 10, th[1] - 10, 30, 18, seed=int(t * 8) % 5, amp=0.25), "#B7AFC8", 3)))
    # عصا غُصين نحو المدخنة
    if 92.6 <= t < 96.0:
        items.append((2.7, line(f"M{th[0]:.0f},{th[1]:.0f} L{th[0] + 60:.0f},{th[1] - 260:.0f}", 10 + OUT, INK) + line(f"M{th[0]:.0f},{th[1]:.0f} L{th[0] + 60:.0f},{th[1] - 260:.0f}", 10, WOOD)))
    # كرات الصقيع
    for t0 in (104.0, 104.7):
        if t0 <= t < t0 + 0.6:
            u = rng(t, t0, t0 + 0.6)
            for src in (th, bh):
                p = lerp(src, (CHX + 40, GY - 40), u)
                items.append((3, f'<circle cx="{p[0]:.0f}" cy="{p[1] - 160 * math.sin(math.pi * u):.0f}" r="18" fill="{FROST}" stroke="{INK}" stroke-width="3"/>'))
    # القلم والحقيبة يطيران ثم يُلتقطان
    if 105.4 <= t < 106.9:
        u = rng(t, 105.4, 106.0)
        pp = lerp((bx + 40, by - 120), (1180, GY - 18), u)
        items.append((2.2, pencil((pp[0], pp[1] - 120 * math.sin(math.pi * u)), 180 + 200 * u if u < 1 else 0)))
        bp_ = lerp((tx - 30, GY - 130), (1060, GY - 26), u)
        items.append((2.2, shape(blob(bp_[0], bp_[1] - 100 * math.sin(math.pi * u), 22, 26, seed=13, amp=0.06), BAG, 3.4)))
    return items


# ================================================================== الكاميرا
SHOTS = [
    (0.0, 2.4, "out", (960, 540, 1.0), (960, 520, 1.05)),          # الكوخ وسط الغابة السوداء
    (2.4, 4.4, "out", (620, 700, 1.6), (820, 700, 1.6)),            # يمشيان مرتجفين
    (4.4, 6.0, "out", (950, 700, 1.7), (950, 690, 1.8)),            # يدخلان
    (6.0, 8.6, "in", (560, 640, 1.4), (500, 640, 1.45)),            # يدفعان الباب
    (8.6, 10.0, "in", (580, 700, 1.7), (580, 700, 1.75)),           # يلتصقان من البرد
    (10.0, 13.0, "in", (960, 540, 1.0), (960, 540, 1.0)),           # المدفأة
    (13.0, 15.0, "in", (960, 700, 1.7), (960, 700, 1.8)),           # يفتح ويطلّ
    (15.0, 16.6, "in", (960, 770, 3.2), (960, 770, 3.4)),           # في الداخل: فارغة متجمّدة
    (16.6, 17.4, "in", (900, 680, 1.6), (900, 680, 1.6)),           # خيبة
    (17.4, 19.0, "in", (760, 640, 1.9), (760, 640, 1.9)),           # سلة الحطب
    (19.0, 19.8, "in", (700, 740, 2.8), (700, 740, 2.9)),           # عود واحد فقط
    (19.8, 20.6, "in", (900, 680, 1.6), (900, 680, 1.6)),           # يرميه في المدفأة
    (20.6, 23.6, "in", (990, 800, 2.4), (990, 800, 2.5)),           # الصوّان والشرر
    (23.6, 25.0, "in", (860, 720, 1.9), (880, 720, 1.9)),           # النفخ
    (25.0, 28.0, "in", (960, 640, 1.3), (960, 640, 1.3)),           # سحابة رماد، سعال
    (28.0, 30.0, "in", (960, 700, 1.7), (960, 700, 1.7)),
    (30.0, 32.4, "in", (800, 600, 1.15), (700, 600, 1.15)),         # الكرسي
    (32.4, 35.0, "in", (560, 680, 1.6), (560, 680, 1.6)),           # ينهار
    (35.0, 36.4, "in", (560, 760, 2.0), (560, 760, 2.1)),           # يحدّقان في اللوح
    (36.4, 40.0, "in", (560, 700, 1.6), (560, 700, 1.65)),          # شدّ وجذب
    (40.0, 41.8, "in", (560, 700, 1.4), (560, 700, 1.4)),           # ينكسر
    (41.8, 44.4, "in", (960, 600, 1.1), (960, 600, 1.1)),           # إلى المدفأة
    (44.4, 47.0, "in", (990, 800, 2.4), (990, 800, 2.5)),           # الصوّان مرة أخرى
    (47.0, 48.4, "in", (960, 760, 2.4), (960, 760, 2.5)),           # شعلة ضئيلة
    (48.4, 51.0, "in", (960, 680, 1.5), (960, 680, 1.55)),          # فرح
    (51.0, 53.4, "in", (900, 640, 1.2), (900, 640, 1.2)),           # تدافع
    (53.4, 55.6, "in", (1020, 700, 1.8), (1020, 700, 1.85)),        # تحدٍّ
    (55.6, 60.0, "in", (960, 660, 1.35), (960, 640, 1.25)),         # دفء
    (60.0, 61.0, "in", (960, 760, 2.2), (960, 760, 2.2)),           # تنطفئ
    (61.0, 63.0, "in", (1060, 720, 2.0), (1060, 720, 2.0)),         # دخان في وجهه
    (63.0, 65.0, "in", (960, 660, 1.4), (960, 660, 1.4)),
    (65.0, 67.0, "in", (960, 780, 2.6), (960, 780, 2.8)),           # الفحم الجائع
    (67.0, 70.0, "in", (960, 680, 1.5), (960, 680, 1.5)),
    (70.0, 73.0, "in", (1100, 760, 2.4), (1100, 760, 2.4)),         # الوشاح
    (73.0, 75.6, "in", (1100, 560, 1.1), (1100, 560, 1.1)),         # يشير إلى الريح
    (75.6, 78.6, "in", (1040, 760, 2.0), (1040, 760, 2.0)),         # يضع الطرف
    (78.6, 80.8, "in", (1000, 760, 2.4), (1000, 760, 2.4)),         # يشتعل
    (80.8, 86.0, "in", (1180, 620, 1.2), (1180, 620, 1.2)),         # المطاردة
    (86.0, 89.6, "in", (1520, 780, 1.9), (1520, 780, 1.9)),         # في كومة الصقيع
    (89.6, 92.0, "in", (960, 600, 1.1), (960, 600, 1.1)),
    (92.0, 94.0, "in", (960, 540, 1.0), (960, 540, 1.0)),           # المدخنة مسدودة، الدخان يعود
    (94.0, 96.0, "in", (1400, 560, 1.4), (1400, 560, 1.4)),         # يفتح النافذة
    (96.0, 100.0, "in", (960, 540, 1.0), (960, 540, 1.0)),          # العاصفة تبعثر الرماد
    (100.0, 101.6, "in", (980, 640, 1.3), (980, 640, 1.3)),         # جمرة تقفز
    (101.6, 103.0, "in", (1440, 720, 2.2), (1440, 720, 2.2)),       # يلاحظ متأخراً
    (103.0, 104.0, "in", (700, 620, 1.3), (700, 620, 1.35)),        # الأرضية تشتعل!
    (104.0, 106.0, "in", (960, 600, 1.1), (960, 600, 1.1)),         # بخار
    (106.0, 108.6, "in", (760, 560, 1.05), (560, 560, 1.05)),       # ينقذان القلم والحقيبة ويقفزان
    (108.6, 112.0, "out", (960, 620, 1.15), (960, 620, 1.15)),      # الكوخ يحترق
    (112.0, 114.4, "out", (960, 900, 2.0), (960, 900, 2.0)),        # الجمرة الناجية
    (114.4, 116.4, "out", (960, 760, 1.5), (960, 760, 1.5)),        # ندفة الصقيع
    (116.4, 117.4, "out", (960, 880, 2.2), (960, 880, 2.2)),        # تتجمّد ابتسامتهما
    (117.4, 120.0, "out", (960, 600, 1.1), (960, 560, 1.0)),        # ينهار الكوخ… يلتصقان
]
SCENES = dict(out=scene_out, **{"in": scene_in})


def shot(t):
    for s in SHOTS:
        if s[0] <= t < s[1]:
            return s
    return SHOTS[-1]


def camera(t, s):
    t0, t1, sc, a, b = s
    u = (t - t0) / (t1 - t0)
    cx, cy, z = lerp(a, b, sm(u))
    cx = min(max(cx, 960 / z), W - 960 / z)
    cy = min(max(cy, 540 / z), H - 540 / z)
    return cx, cy, z


def overlays(t):
    out = ('<defs><radialGradient id="vg" cx="0.5" cy="0.5" r="0.75"><stop offset="0.6" stop-color="#000" stop-opacity="0"/>'
           '<stop offset="1" stop-color="#000" stop-opacity="0.55"/></radialGradient></defs>'
           f'<rect width="{W}" height="{H}" fill="url(#vg)"/>')
    a = max(1 - rng(t, 0.0, 0.8), rng(t, 119.0, 119.9))
    if a > 0:
        out += f'<rect width="{W}" height="{H}" fill="#000" opacity="{min(1, a):.3f}"/>'
    return out


def shake(t):
    s = 6 * pulse(t, 33.3, 33.8) + 6 * pulse(t, 40.0, 40.4) + 4 * pulse(t, 61.4, 61.9) + 5 * pulse(t, 86.0, 86.4) + 8 * pulse(t, 103.0, 103.6) \
        + 6 * pulse(t, 104.6, 105.4) + 9 * pulse(t, 117.3, 118.2)
    return (s * math.sin(t * 61), s * math.cos(t * 47))


def frame(t):
    s = shot(t)
    world = SCENES[s[2]](t)
    cx, cy, z = camera(t, s)
    sx, sy = shake(t)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="{INK}"/>'
            f'<g transform="translate({960 + sx:.1f},{540 + sy:.1f}) scale({z:.4f}) translate({-cx:.1f},{-cy:.1f})">{world}</g>{overlays(t)}</svg>')


EVENTS = sorted([
    (0.0, "wind"), (1.0, "walk_cold"), (4.4, "door_creak"), (6.0, "door_bang"), (7.2, "push_door"), (8.4, "door_shut"), (8.6, "shiver"),
    (10.2, "notice"), (10.8, "tiptoe"), (13.2, "grate"), (14.2, "peek"), (15.0, "frost_inside"), (16.6, "deflate"),
    (17.6, "basket"), (18.4, "shake_basket"), (18.6, "stick_fall"), (19.0, "basket_drop"), (19.8, "toss_stick"), (20.3, "flint_place"),
    (21.0, "strike"), (21.7, "strike"), (22.4, "strike"), (22.6, "wisp"), (23.6, "blow"), (25.0, "ash_burst"), (25.4, "cough"), (30.4, "notice2"), (30.8, "walk2"), (32.6, "hop"),
    (33.3, "chair_break"), (33.8, "crawl"), (35.0, "stare"), (36.2, "tug"), (40.0, "snap"), (41.6, "walk3"), (43.4, "toss"),
    (44.6, "strike"), (45.3, "strike"), (46.0, "strike"), (46.8, "ignite"), (48.4, "joy"), (51.0, "bump"), (52.2, "push_back"), (53.4, "glare"),
    (55.6, "share"), (57.0, "relax"), (60.0, "fizzle"), (61.0, "grate"), (61.5, "smoke_face"), (62.2, "wave"), (65.0, "coal"),
    (67.0, "look_each"), (70.0, "scarf_look"), (71.4, "hug_scarf"), (73.0, "point_wind"), (74.2, "point_fire"), (75.6, "sigh"),
    (76.6, "scarf_in"), (78.6, "smolder"), (80.0, "whoosh_fire"), (80.4, "yank"), (80.8, "chase"), (85.4, "dive"), (86.0, "splat"),
    (89.6, "get_up"), (92.0, "clog"), (92.6, "poke"), (94.6, "window_push"), (95.0, "window_open"), (95.6, "storm"),
    (100.2, "ember_jump"), (101.6, "ember_land"), (102.6, "notice_late"), (103.0, "floor_fire"), (104.0, "throw"), (104.6, "steam"),
    (105.4, "fly_items"), (106.0, "grab"), (106.9, "run_jump"), (108.0, "burst_door"), (108.6, "outside_fire"), (110.0, "pant"),
    (111.6, "bag"), (112.8, "relief"), (114.4, "flake"), (115.6, "ember_out"), (116.4, "frozen"), (117.0, "collapse"), (118.6, "huddle"),
    (119.2, "end")])


if __name__ == "__main__":
    mode = sys.argv[1]
    out = f"{S}/frames"
    os.makedirs(out, exist_ok=True)
    if mode == "--still":
        ts = [float(x) for x in sys.argv[2].split(",")]
        man = []
        for t in ts:
            open(f"{S}/st_{t}.svg", "w").write(frame(t))
            man.append({"svg": f"{S}/st_{t}.svg", "png": f"{S}/st_{t}.png", "w": W, "h": H})
        json.dump(man, open(f"{S}/st.json", "w"))
        subprocess.run(["node", "/home/user/mirai-sanad-series/ads/characters/2d/render_svgs.js", f"{S}/st.json"], check=True, stdout=subprocess.DEVNULL)
        SK.report("لقطات")
    elif mode == "--frames":
        a, b = int(sys.argv[2]), int(sys.argv[3])
        for i in range(a, b):
            open(f"{out}/{i:05d}.svg", "w").write(frame(i / FPS))
    elif mode == "--check":
        SK.REPORT.clear()
        for i in range(0, int(DUR * FPS), 3):
            frame(i / FPS)
        SK.report("آخر قطعة خشب (كل 0.1 ث)")
    elif mode == "--events":
        json.dump(EVENTS, open(f"{S}/events.json", "w"))
        print(len(EVENTS))
