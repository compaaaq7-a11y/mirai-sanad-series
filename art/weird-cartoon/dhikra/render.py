"""«المدينة التي تسرق الذكريات» — الحلقة 2 لرصّوص وغُصين (100 ث أفقية). كل إطار SVG كامل + كاميرا تقطع كل 2–3 ث.
python3 render.py --still 1,9,30   |  --frames A B  |  --check  |  --events"""
import math, os, sys, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from elements import *

FPS, DUR = 30, 100.0
S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/dhikra"
GY = 906
BK, TK = 1.05, 0.78
NOTE = (1310, 560)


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


def bird_walk(ph, amp=1.0):
    s, c = math.sin(ph), math.cos(ph)
    return dict(ankles=[(-30 + 16 * amp * s, -4 - 12 * amp * max(0, c)), (34 - 16 * amp * s, -4 - 12 * amp * max(0, -c))],
                dy=-4 * amp * abs(s))


def twig_walk(ph, amp=1.0):
    s, c = math.sin(ph), math.cos(ph)
    return dict(ankles=[(-34 + 28 * amp * s, -40 - 16 * amp * max(0, c)), (34 - 28 * amp * s, -40 - 16 * amp * max(0, -c))],
                dy=-5 * amp * abs(s))


def PW(w, **kw):
    kw.update(w)
    return Pose(**kw)


def B(x, pose, t, flip=False, y=GY, k=BK, op=1.0):
    s = place(draw_bird(pose, t), x, y, k, flip)
    hx, hy = LAST["bird_hand"]
    LAST["bird_hand_w"] = (x + (-hx if flip else hx) * k, y + hy * k)
    return s if op >= 1 else f'<g opacity="{max(0, op):.3f}">{s}</g>'


def G(x, pose, t, y=GY, k=TK, op=1.0, flip=False):
    s = place(draw_twig(pose, t), x, y, k, flip)
    return s if op >= 1 else f'<g opacity="{max(0, op):.3f}">{s}</g>'


def walking(t, keys, rate=1.6):
    """موضع على مسار مفاتيح خطّي + هل يمشي الآن."""
    x = kf(t, keys, ease=False)
    moving = keys[0][0] < t < keys[-1][0] and any(t0 < t < t1 and v0 != v1 for (t0, v0), (t1, v1) in zip(keys, keys[1:]))
    return x, moving, t * 2 * math.pi * rate


# ================================================================== المشهد أ: غابة الفجر (0–20) و(88–100)
def forest_bg(t, golden=0.0):
    b = dawn_forest(t) + place(dawn_forest(t + 3, moon=False), 1920, 0)
    b += shape(f"M1180,{GROUND} C1200,700 1170,300 1200,-10 L1420,-10 C1440,300 1400,700 1440,{GROUND}Z", TREE, 4)
    b += line("M1230,820 q10,-200 -6,-400 M1380,760 q-12,-160 4,-300", 2, "#162B28")
    if golden:
        b += f'<rect width="3840" height="{H}" fill="#FFC85A" opacity="{0.12 * golden:.2f}"/>'
    return b


def scene_forest(t):
    items = []
    fade = rng(t, 97.6, 99.0) if t > 90 else 0.0
    b = forest_bg(t, golden=1.0 if t > 88 else 0.0)
    b += place(note(1.0, fade), *NOTE, 1.15)
    # نغمات اللحن الذي يناديه
    for (a, z, x, y) in ((0.4, 3.4, 260, 430), (11.8, 15.0, 1820, 380), (99.0, 100.5, 260, 430)):
        if a <= t < z:
            u = (t - a) / (z - a)
            op = min(1, u * 5) * min(1, (1 - u) * 4)
            b += f'<g opacity="{op:.2f}">{tune_notes(x + 60 * u, y - 20 * u, 1.3, DAWN3, 3, t)}</g>'
    if 13.6 <= t < 20:                                     # النغمات تسبقهما
        u = (t - 13.6) / 6.4
        b += tune_notes(1900 + 1700 * u, 420 + 20 * math.sin(t * 3), 1.3, DAWN3, 3, t)
    if t < 88:
        # ---------------- رصّوص
        bx, mv, ph = walking(t, [(0, 820), (6.6, 820), (8.6, 1100), (13.6, 1100), (20, 2900)])
        w = bird_walk(ph, 0.9) if mv else {}
        if t < 2.4:
            pose = Pose(lid=1.0, lid2=1.0, crest=0.15, mouth="none", tilt=-6 + 2 * math.sin(t * 2), dy=2 * math.sin(t * 2))
        elif t < 6.6:
            lk = kf(t, [(2.4, (0.3, 0)), (3.6, (-1, 0)), (4.6, (1, -0.3)), (5.6, (-1, 0.2)), (6.6, (1, -0.4))])
            pose = Pose(lid=0.0 if t > 2.4 else 1, lid2=0.0 if t > 3.0 else 1.0, crest=0.2 + 0.6 * rng(t, 3.0, 3.4), brow=1 if t > 3.0 else 0,
                        mouth="none", look=lk, pupil=0.2)
        elif t < 8.6:
            pose = PW(w, crest=0.7, look=(1, -0.6), mouth="none", pupil=0.2)
        elif t < 11.8:                                     # يقارن الرسم بنفسه: يميل رأسه كما في الرسم
            tl = kf(t, [(8.6, 0), (9.6, 0), (10.2, -12), (10.8, 12), (11.4, 0)])
            pose = Pose(crest=0.6, brow=1, look=kf(t, [(8.6, (1, -0.8)), (10.0, (1, -0.8)), (10.4, (-0.2, 0.2)), (11.2, (1, -0.8))]),
                        mouth="none", tilt=tl, pupil=0.2)
        elif t < 13.6:                                     # النداء مرة ثانية: يفتح منقاره ليردّ… ثم يُغلقه
            op_ = t < 12.7
            pose = Pose(crest=1.0, brow=1, mouth="open" if op_ else "none", look=(1, -0.3) if op_ else (-1, 0), pupil=0.16,
                        armL=(-110, -180) if op_ else (-112, -150))
        else:
            pose = PW(w, crest=0.8, look=(1, -0.2), mouth="none", pupil=0.2)
        items.append((2, B(bx, pose, t)))
        # ---------------- غُصين
        gx, mv, ph = walking(t, [(0, 520), (8.6, 520), (10.4, 760), (12.0, 760), (12.6, 930), (13.6, 930), (20, 2680)])
        w = twig_walk(ph, 0.8) if mv else {}
        if t < 5.0:
            gp = Pose(lid=1.0, leaves=0.2, tilt=4 * math.sin(t * 1.5), look=(0.3, 0))
        elif t < 12.0:
            gp = PW(w, lid=0.0 if t > 5.3 else 0.6, leaves=0.6, look=(1, -0.1) if t < 9 else (1, -0.5))
        elif t < 13.6:                                     # يده على ظهر رصّوص ويهزّ رأسه: لا تُجب!
            sh = 10 * math.sin((t - 12.6) * 18) * rng(t, 12.6, 12.8) * (1 - rng(t, 13.3, 13.6))
            gp = PW(w, lid=0.0, leaves=0.1, brow=-1, look=(1, 0), armR=(108, -200) if t > 12.4 else (84, -190), tilt=sh)
        else:
            gp = PW(w, leaves=0.4, look=(1, -0.1))
        items.append((1, G(gx, gp, t)))
    else:
        # ---------------- النهاية
        land = rng(t, 88.0, 88.5)
        bdy = -120 * (1 - land) + 16 * math.sin(math.pi * rng(t, 88.5, 88.8))
        pant = 3 * math.sin(t * 9) if 88.8 < t < 91 else 0
        if t < 91:
            pose = Pose(crest=0.5, mouth="open", lid=0.4, look=(1, 0.2), dy=pant, tilt=-8 * (1 - land), pupil=0.22)
        elif t < 93:
            pose = Pose(crest=0.9, brow=1, mouth="grit", look=(1, 0), armR=(120, -80), pencil=-130, pencil_in="L", pupil=0.18)
        elif t < 96.4:
            pose = Pose(crest=0.7, brow=1, mouth="none", look=(1, -0.1), pupil=0.2)
        else:                                              # صدمة: العرف يذبل
            pose = Pose(crest=0.7 - 0.6 * rng(t, 96.4, 97.2), brow=1, mouth="none", look=(1, 0), pupil=0.12, lid=0.0)
        items.append((2, B(620, pose, t, y=GY + (bdy if t < 89 else 0))))
        if t < 93:
            gp = Pose(leaves=0.5, lid=0.3, look=(-1, 0.1), tilt=6 * (1 - land))
        else:
            gp = Pose(leaves=0.6, lid=0.3, look=(-1, 0.1), armL=(-84, -180) if t > 93.6 else (-84, -190))
        items.append((1, G(1000, gp, t, y=GY - 110 * (1 - rng(t, 88.1, 88.6)))))
        if t >= 93.0:                                      # القارورة تخرج من الحقيبة إلى يده
            u = rng(t, 93.0, 93.8)
            hand = (1000 - 84 * TK, GY - 180 * TK)
            bag = (1000 - 34 * TK, GY - 150 * TK)
            p = lerp(bag, (hand[0], hand[1] + 26), u)
            items.append((3, place(jar("duo", t, act=rng(t, 94.6, 95.6), k=0.55 * (0.4 + 0.6 * u)), *p)))
    b += "".join(s for _, s in sorted(items, key=lambda i: i[0]))
    return b


# ================================================================== المشهد ب: البوابة (20–34)
def scene_gate(t):
    b = city_outside(t)
    # البوابة تتوهّج حين تُفتح
    g = rng(t, 28.4, 28.8) * (1 - rng(t, 30.0, 30.4)) + rng(t, 32.6, 33.0)
    if g:
        b += f'<path d="M820,{GROUND} L820,660 Q960,520 1100,660 L1100,{GROUND}Z" fill="{HONEY}" opacity="{0.5 * g:.2f}"/>'
    lk = (-1, 0) if t < 26 else ((-0.3, 0) if t < 30 else (-1, 0))
    b += crowd(1400, 1920, GROUND + 4, rows=4, t=t, seed=3, look=lk, k=0.75, shade=TREE)
    items = []
    # الحارس (قفل) يقف أمام البوابة، يتنحّى لغُصين، ثم يعود
    gx = kf(t, [(28.0, 1050), (28.6, 1300), (29.8, 1300), (30.2, 1050), (32.4, 1050), (33.0, 1300)])
    hop = -24 * math.sin(math.pi * rng(t, 28.0, 28.6)) - 24 * math.sin(math.pi * rng(t, 29.8, 30.2)) - 24 * math.sin(math.pi * rng(t, 32.4, 33.0))
    arm = rng(t, 24.6, 25.6) * (1 - rng(t, 27.6, 28.2)) + rng(t, 30.2, 30.8) * 0.5 * (1 - rng(t, 32.0, 32.4))
    glook = (1, 0.4) if t < 26.4 else ((0.2, 0.3) if t < 28 else (1, 0.4))
    lid = 0.3 - 0.3 * rng(t, 27.6, 28.0) + 0.3 * rng(t, 29.0, 29.4)
    smile = 1.0 + 0.6 * rng(t, 32.2, 32.8)
    items.append((0, place(guard(t, arm, look=glook, lid=lid, smile=smile), gx, GY + hop, 1.0, flip=True)))
    # غُصين: يدخل، يتقدّم إلى الحارس، يرفض، فيُسمح له
    gx2, mv, ph = walking(t, [(20.4, -260), (23.0, 680), (27.0, 680), (27.4, 740), (28.6, 740), (30.0, 960)])
    w = twig_walk(ph, 0.8) if mv else {}
    if 27.0 <= t < 28.6:                                   # يكتّف ذراعيه ويهزّ رأسه
        sh = 9 * math.sin((t - 27.2) * 16) * rng(t, 27.2, 27.4) * (1 - rng(t, 28.2, 28.4))
        gp = Pose(leaves=0.3, brow=-1, look=(0.6, -0.2), armL=(40, -170), armR=(-40, -170), tilt=sh)
    else:
        gp = PW(w, leaves=0.4, look=(1, 0), lid=0.2)
    items.append((1, G(gx2, gp, t, op=1 - rng(t, 29.4, 30.0))))
    # رصّوص
    bx, mv, ph = walking(t, [(20.6, -460), (23.0, 480), (32.8, 480), (34.0, 960)], 1.4)
    w = bird_walk(ph, 0.8) if mv else {}
    if t < 30.2:
        pose = PW(w, crest=0.7, brow=1 if t > 24.6 else 0, mouth="none", look=(1, -0.3) if t < 26.4 else (1, 0), pupil=0.2)
    elif t < 32.8:                                         # الحارس يصفّر لحنه!
        pose = Pose(crest=1.0, brow=1, mouth="grit", look=(1, -0.2), pupil=0.12, dy=-6 * rng(t, 30.4, 30.6))
    else:
        pose = PW(w, crest=0.5, brow=1, mouth="none", look=(1, 0), pupil=0.16)
    items.append((2, B(bx, pose, t, op=1 - rng(t, 33.4, 34.0))))
    b += "".join(s for _, s in sorted(items, key=lambda i: i[0]))
    if 30.2 <= t < 32.4:                                   # نغمات تخرج من فتحة المفتاح نحو رصّوص
        u = (t - 30.2) / 2.2
        b += f'<g opacity="{min(1, u * 4) * min(1, (1 - u) * 4):.2f}">{tune_notes(980 - 240 * u, 620 - 40 * u, 1.0, "#B9BCC8", 3, t)}</g>'
    return b


# ================================================================== المشهد ج: السوق (34–56)
CHICK_I = 7
KINDS = ["laugh", "rain", "friend", "empty", "laugh", "rain", "friend", "chick", "empty", "laugh", "rain", "friend", "laugh", "empty", "friend"]
SHELF = (60, 380)
CHICK_P = (SHELF[0] + 60 + CHICK_I * 120, SHELF[1])


def scene_market(t):
    b = city_inside(t)
    kinds = list(KINDS)
    if t >= 44.2:
        kinds[CHICK_I] = None
    b += shelf(*SHELF, kinds, t)
    b += f'<rect y="560" width="{W}" height="{GROUND - 560}" fill="{WOOD}"/>' + line(f"M0,560 H{W}", 4)
    for i in range(4):
        b += line(f"M0,{640 + i * 70} H{W}", 2, WOOD_D)
    lk = (1, 0) if t < 37 else ((0.3, 0.6) if t < 45.4 else (0.4, 0.3))
    b += crowd(30, 1890, 800, rows=4, t=t, seed=9, look=lk, k=0.68)
    if t > 53.6:                                           # وهج أحمر ونبض من ممرّ على اليمين
        b += f'<ellipse cx="1920" cy="700" rx="260" ry="360" fill="{HEART}" opacity="{0.35 * rng(t, 53.6, 54.4) * (0.7 + 0.3 * math.sin(t * 7)):.2f}"/>'
    items = []
    # رصّوص: يدخل من اليمين (وجهه لليسار)، يقفز ليُسقط القارورة بقلمه
    bx, mv, ph = walking(t, [(34.0, 2100), (37.0, 1150), (55.0, 1150), (56.2, 1700)], 1.5)
    flip = t < 54.6
    w = bird_walk(ph, 0.9) if mv else {}
    jy = 0
    if t < 41.5:
        pose = PW(w, crest=0.6, look=(1, -0.3) if t < 37 else (1, -0.6), mouth="none", pupil=0.22)
    elif t < 43.0:
        pose = Pose(crest=0.8, brow=1, look=(0.5, -1), mouth="none", pupil=0.2)
    elif t < 45.4:                                         # قرفصاء ← قفزة بالقلم ← هبوط ويلتقطها
        crouch = 24 * rng(t, 43.0, 43.6) * (1 - rng(t, 43.6, 43.8))
        jy = -230 * math.sin(math.pi * rng(t, 43.8, 44.6)) if t < 44.6 else 0
        pose = Pose(crest=1.0, brow=1, look=(0.6, -1), mouth="grit" if t < 44.6 else "open", pupil=0.18, dy=crouch,
                    armR=(90, -160) if t < 44.6 else (90, -40), pencil=-70 if t < 44.6 else -130, pencil_in="R" if t < 44.6 else "L",
                    ankles=[(-30, -24), (34, -24)] if 43.8 < t < 44.6 else [(-30, -4), (34, -4)])
    elif t < 51.5:                                         # يحتضن القارورة وينظر فيها
        pose = Pose(crest=0.4 - 0.3 * rng(t, 48.6, 49.6), brow=1, look=(1, 0.6), mouth="none", pupil=0.24,
                    armR=(90, -40), pencil=-130, pencil_in="L", lid=0.2 * rng(t, 49.4, 50.0))
    elif t < 53.6:                                         # ينظر إلى قلمه: خدوش مكان صورة محفورة
        pose = Pose(crest=0.5, brow=1, look=(1, 0.4), mouth="none", pupil=0.2, armR=(104, -84), pencil=0)
    else:
        pose = PW(w, crest=0.7, brow=1, look=(1, 0) if t > 54.6 else (-1, 0), mouth="none", pupil=0.2)
    items.append((2, B(bx, pose, t, flip=flip, y=GY + (jy if 43.8 <= t < 44.6 else 0))))
    # القارورة
    if 44.2 <= t < 51.5:
        hand = LAST["bird_hand_w"]
        u = rng(t, 44.2, 45.2)
        p = lerp(CHICK_P, (hand[0], hand[1] + 30), u) if t < 45.2 else (hand[0], hand[1] + 30)
        items.append((3, place(jar("chick", t, act=rng(t, 48.6, 49.6), k=0.8 if t < 45.2 else 0.6, rot=-200 * (1 - u) if u < 1 else 0), *p)))
    elif t >= 51.5:
        items.append((1.5, place(jar("chick", t, act=1.0, k=0.6), 1020, GY)))
    if 51.5 <= t < 53.6:                                   # خدوش على القلم
        hx, hy = LAST["bird_hand_w"]
        cx = hx - 46 * BK                                  # القلم أفقي باتجاه اليسار (وجهه لليسار)
        sc = "".join(line(f"M{cx - 20 + i * 9:.0f},{hy - 12:.0f} l-6,22", 2.2, "#B8B4C8") for i in range(5))
        items.append((4, f'<ellipse cx="{cx:.0f}" cy="{hy:.0f}" rx="28" ry="12" fill="#6E6A82" opacity="0.8"/>' + sc))
    # غُصين
    gx, mv, ph = walking(t, [(34.4, 2300), (37.2, 1480), (55.4, 1480), (56.4, 1900)], 1.4)
    w = twig_walk(ph, 0.8) if mv else {}
    if t < 46:
        gp = PW(w, leaves=0.4, look=(-1, -0.4), lid=0.2)
    elif t < 53.6:                                         # يُشيح بعينه عن القوارير
        gp = Pose(leaves=0.1, look=(1, 0.4), lid=0.8, brow=-1, tilt=6)
    elif t < 55.4:                                         # يشير نحو المخرج: لنخرج!
        wave = 20 * math.sin(t * 10)
        gp = Pose(leaves=0.2, look=(1, 0), lid=0.3, brow=-1, armR=(90, -250 + wave))
    else:
        gp = PW(w, leaves=0.1, look=(1, 0), lid=0.5)
    items.append((1, G(gx, gp, t)))
    b += "".join(s for _, s in sorted(items, key=lambda i: i[0]))
    return b


# ================================================================== المشهد د: غرفة القلب (56–88)
DOOR2 = (1600, GROUND)


def scene_heart(t):
    sq = rng(t, 74.4, 88.0)
    rate = 1.1 + 1.2 * rng(t, 66.0, 70.0) + 1.0 * sq
    b = heart_room(t, squeeze=sq, pulse_rate=rate, glow=rng(t, 66.6, 68))
    b += cage_drawing(rng(t, 69.0, 72.0), 250, 720, 1.0)
    dk = rng(t, 77.0, 80.0) * 0.6 + 0.4 * rng(t, 83.4, 85.0)
    if t >= 77:
        b += drawn_door(dk, *DOOR2, glow=rng(t, 84.6, 85.4))
    items = []
    bx, mv, ph = walking(t, [(56.0, -100), (59.0, 700), (76.0, 700), (77.0, 1340), (85.6, 1340), (86.6, 1600)], 1.4)
    w = bird_walk(ph, 0.8) if mv else {}
    if t < 64.8:
        pose = PW(w, crest=0.6, look=(1, -0.6) if t > 59 else (1, 0), mouth="none", pupil=0.22, brow=1 if t > 63.5 else 0)
    elif t < 72.0:
        pose = Pose(crest=1.0, brow=1, mouth="grit" if t < 69 else "none", look=(1, -0.3) if t < 69 else (1, -0.1), pupil=0.14)
    elif t < 74.4:                                         # يلتفت ببطء نحو غُصين
        pose = Pose(crest=0.9, brow=1, mouth="none", look=lerp((1, -0.1), (-1, 0), rng(t, 72.0, 73.0)), pupil=0.16)
    elif t < 77.0:
        pose = PW(w, crest=0.9, brow=1, mouth="none", look=(1, 0), pupil=0.16)
    elif t < 85.6:                                         # يرسم باباً… تتوقّف يده… ثم يكمل
        drawing = (t < 80.0) or (83.4 <= t < 85.0)
        osc = math.sin(t * 9) if drawing else 0
        pose = Pose(crest=1.0, brow=1 if t < 82.6 else -1, mouth="grit" if drawing else "none",
                    look=(1, -0.5) if not (80.6 < t < 83.4) else (-1, 0), pupil=0.15,
                    armR=(104 + 6 * osc, -84 + 12 * osc), pencil=-20)
    else:                                                  # يدعو غُصين بجناحه ثم يعبر الباب
        pose = PW(w, crest=0.8, brow=-1, mouth="none", look=(-1, 0) if t < 86.0 else (1, 0), pupil=0.2,
                  armL=(-104, -176 + 12 * math.sin(t * 12)) if t < 86.0 else (-112, -150))
    items.append((2, B(bx, pose, t, op=1 - rng(t, 86.4, 87.0))))
    gx, mv, ph = walking(t, [(56.0, -300), (59.0, 420), (76.0, 420), (77.0, 1000), (86.0, 1000), (87.2, 1600)], 1.4)
    w = twig_walk(ph, 0.8) if mv else {}
    if 72.0 <= t < 76.0:                                   # يتراجع، أوراقه تذبل
        gp = Pose(leaves=0.0, lid=0.2, look=(1, 0), pupil=0.2 + 0.05 * math.sin(t * 20), ankles=[(-50, -40), (30, -40)], tilt=-6)
    elif 80.6 <= t < 83.4:
        gp = Pose(leaves=0.0, lid=0.15, look=(1, 0), pupil=0.22 + 0.04 * math.sin(t * 25))
    else:
        gp = PW(w, leaves=0.3, look=(1, -0.3), lid=0.3)
    items.append((1, G(gx, gp, t, op=1 - rng(t, 87.0, 87.6))))
    b += "".join(s for _, s in sorted(items, key=lambda i: i[0]))
    if 66.6 <= t < 69.2:                                   # لحن رصّوص يخرج من الباب النابض
        u = (t - 66.6) / 2.6
        b += f'<g opacity="{min(1, u * 4) * min(1, (1 - u) * 4):.2f}">{tune_notes(980 - 200 * u, 560 - 30 * u, 1.2, HEART, 3, t)}</g>'
    return b


# ================================================================== الكاميرا واللقطات
# (بداية، نهاية، المشهد، كاميرا البداية، كاميرا النهاية) — الكاميرا (cx, cy, z) بإحداثيات المشهد
SHOTS = [
    (0.0, 2.4, "forest", (820, 760, 2.4), (820, 750, 2.6)),
    (2.4, 4.6, "forest", (820, 720, 2.2), (820, 720, 2.3)),
    (4.6, 6.6, "forest", (760, 620, 1.15), (800, 620, 1.15)),
    (6.6, 8.6, "forest", (980, 620, 1.2), (1100, 620, 1.2)),
    (8.6, 10.0, "forest", (1330, 520, 2.6), (1330, 520, 2.8)),
    (10.0, 11.8, "forest", (1140, 660, 1.9), (1140, 660, 1.9)),
    (11.8, 12.6, "forest", (1600, 520, 1.3), (1640, 520, 1.3)),
    (12.6, 13.6, "forest", (1050, 700, 1.7), (1050, 700, 1.75)),
    (13.6, 20.0, "forest", "track", 1.0),
    (20.0, 22.6, "gate", (960, 330, 1.6), (960, 540, 1.0)),
    (22.6, 24.6, "gate", (1050, 660, 2.4), (1050, 660, 2.6)),
    (24.6, 27.0, "gate", (800, 650, 1.45), (800, 650, 1.5)),
    (27.0, 30.2, "gate", (900, 640, 1.2), (940, 640, 1.2)),
    (30.2, 31.2, "gate", (860, 620, 1.6), (860, 620, 1.6)),
    (31.2, 32.6, "gate", (520, 720, 2.6), (520, 720, 2.8)),
    (32.6, 34.0, "gate", (960, 560, 1.0), (960, 560, 1.0)),
    (34.0, 37.0, "market", (960, 560, 1.0), (980, 560, 1.0)),
    (37.0, 41.5, "market", (300, 290, 2.2), (1620, 290, 2.2)),
    (41.5, 43.0, "market", (1100, 640, 1.6), (1100, 640, 1.6)),
    (43.0, 45.4, "market", (1080, 560, 1.15), (1080, 560, 1.15)),
    (45.4, 46.8, "market", (700, 640, 1.4), (720, 640, 1.4)),
    (46.8, 51.5, "market", (1020, 810, 3.1), (1020, 820, 3.4)),
    (51.5, 53.6, "market", (1060, 700, 2.4), (1060, 700, 2.5)),
    (53.6, 56.0, "market", (1300, 600, 1.2), (1400, 600, 1.2)),
    (56.0, 59.2, "heart", (960, 540, 1.0), (960, 540, 1.0)),
    (59.2, 63.5, "heart", (240, 320, 2.2), (1480, 320, 2.2)),
    (63.5, 64.2, "heart", (1720, 360, 3.2), (1720, 380, 3.4)),
    (64.2, 64.9, "forest", (1560, 220, 2.6), (1560, 215, 2.8)),
    (64.9, 66.6, "heart", (700, 720, 2.3), (700, 720, 2.4)),
    (66.6, 69.0, "heart", (900, 580, 1.25), (900, 580, 1.3)),
    (69.0, 72.0, "heart", (330, 600, 2.0), (340, 610, 2.1)),
    (72.0, 73.2, "heart", (720, 720, 2.4), (720, 720, 2.4)),
    (73.2, 74.4, "heart", (420, 680, 2.6), (420, 680, 2.7)),
    (74.4, 77.0, "heart", (960, 540, 1.0), (960, 540, 1.0)),
    (77.0, 80.0, "heart", (1440, 640, 1.5), (1440, 640, 1.55)),
    (80.0, 80.6, "heart", (1400, 700, 2.4), (1400, 700, 2.4)),
    (80.6, 81.8, "heart", (1380, 720, 2.6), (1380, 720, 2.7)),
    (81.8, 82.8, "heart", (1000, 680, 2.8), (1000, 680, 2.9)),
    (82.8, 83.4, "heart", (1380, 720, 2.6), (1380, 720, 2.6)),
    (83.4, 85.4, "heart", (1480, 660, 1.4), (1480, 660, 1.45)),
    (85.4, 88.0, "heart", (1300, 600, 1.2), (1360, 600, 1.2)),
    (88.0, 91.0, "forest", (860, 640, 1.3), (860, 640, 1.3)),
    (91.0, 93.0, "forest", (810, 680, 1.6), (810, 680, 1.65)),
    (93.0, 94.4, "forest", (930, 700, 1.9), (930, 700, 1.9)),
    (94.4, 96.4, "forest", (934, 752, 5.4), (934, 752, 5.8)),
    (96.4, 97.6, "forest", (660, 720, 2.4), (660, 720, 2.5)),
    (97.6, 100.0, "forest", (1310, 560, 2.6), (1310, 560, 2.8)),
]
SCENES = dict(forest=scene_forest, gate=scene_gate, market=scene_market, heart=scene_heart)


def shot(t):
    for s in SHOTS:
        if s[0] <= t < s[1]:
            return s
    return SHOTS[-1]


def camera(t, s):
    t0, t1, sc, a, b = s
    if a == "track":
        bx = kf(t, [(13.6, 1100), (20, 2900)], ease=False)
        gx = kf(t, [(13.6, 930), (20, 2680)], ease=False)
        cx, cy, z = (bx + gx) / 2 + 120, 600, b
    else:
        u = (t - t0) / (t1 - t0)
        cx, cy, z = lerp(a, b, sm(u) if t1 - t0 > 2.5 else u)
    ww = 3840 if sc == "forest" else W                      # لا تُظهر ما خارج المشهد
    cx = min(max(cx, 960 / z), ww - 960 / z)
    cy = min(max(cy, 540 / z), H - 540 / z)
    return cx, cy, z


def overlays(t):
    out = ""
    a = 1 - rng(t, 0.0, 1.4)
    a = max(a, rng(t, 99.0, 99.4))
    if a > 0:
        out += f'<rect width="{W}" height="{H}" fill="#000" opacity="{a:.3f}"/>'
    wh = rng(t, 87.2, 87.8) * (1 - rng(t, 88.0, 88.8))      # وميض أبيض عند عبور الباب المرسوم
    if wh > 0:
        out += f'<rect width="{W}" height="{H}" fill="#FFF6DC" opacity="{wh:.3f}"/>'
    return out


def shake(t):
    s = 6 * rng(t, 74.4, 75.0) * (1 - rng(t, 76.4, 77.0)) + 4 * rng(t, 85.0, 85.4) * (1 - rng(t, 87.0, 87.6))
    return (s * math.sin(t * 61), s * math.cos(t * 47))


def frame(t):
    s = shot(t)
    world = SCENES[s[2]](t)
    cx, cy, z = camera(t, s)
    sx, sy = shake(t)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="{INK}"/>'
            f'<g transform="translate({960 + sx:.1f},{540 + sy:.1f}) scale({z:.4f}) translate({-cx:.1f},{-cy:.1f})">{world}</g>{overlays(t)}</svg>')


EVENTS = sorted([
    (0.4, "tune"), (2.4, "eye1"), (3.0, "eye2"), (3.2, "crest_up"), (5.3, "eye_g"), (6.6, "walk"), (8.6, "note"), (10.2, "tilt"), (10.8, "tilt"),
    (11.8, "tune_near"), (12.0, "open_beak"), (12.6, "hand_back"), (12.7, "shake"), (13.6, "follow"), (20.0, "city"), (20.6, "walk"),
    (22.6, "guard_eye"), (24.6, "jar_offer"), (27.0, "walk"), (27.2, "refuse"), (28.0, "lock_open"), (28.4, "gate_glow"), (29.4, "enter"),
    (30.2, "guard_tune"), (31.2, "shock"), (32.2, "smile"), (32.4, "lock_open"), (32.8, "walk"), (34.0, "market"), (34.0, "walk"),
    (37.0, "jars"), (41.5, "spot"), (43.0, "crouch"), (43.8, "jump"), (44.2, "clink"), (44.6, "land"), (45.2, "catch"), (45.4, "crowd_turn"),
    (46.8, "memory"), (48.6, "turn_glass"), (49.6, "glass_tap"), (51.5, "pencil"), (52.0, "scratch"), (53.6, "beckon"), (54.2, "heartbeat"),
    (55.0, "walk"), (56.0, "heart_room"), (56.0, "walk"), (59.2, "drawings"), (63.5, "today"), (64.2, "moon_flash"), (64.9, "realize"),
    (66.6, "door_tune"), (69.0, "cage"), (72.0, "slow_turn"), (73.2, "twig_eye"), (74.4, "squeeze"), (77.0, "draw_door"), (80.0, "stop"),
    (81.8, "twig_eye2"), (82.8, "decide"), (83.4, "draw_door2"), (84.6, "door_glow"), (85.6, "beckon2"), (86.6, "cross"), (87.2, "flash"),
    (88.0, "tumble"), (88.5, "land"), (89.0, "pant"), (91.0, "who"), (93.0, "jar_out"), (94.4, "memory2"), (94.6, "wing_beak"),
    (96.4, "shock2"), (97.6, "fade_note"), (99.0, "black"), (99.2, "tune")])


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
        SK.report("المدينة التي تسرق الذكريات (كل 0.1 ث)")
    elif mode == "--events":
        json.dump(EVENTS, open(f"{S}/events.json", "w"))
        print(len(EVENTS))
