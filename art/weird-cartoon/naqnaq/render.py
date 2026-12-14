"""«نقنق» — تحريك 80 ث أفقي: كل إطار SVG كامل (مجموعتان: الغابة ثم الوادي/الصخرة) + كاميرا تقطع كل 2–3 ث."""
import math, os, sys, json, subprocess, random
from chars import *
from chars import ROCK as ROCKC

FPS, DUR = 30, 96.0
W, H = 1920, 1080
S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/naqnaq"
NIGHT, STORM, MORN = "#2B2540", "#3B3456", "#F4C9A8"
BARK, NESTC = "#7A5C4A", "#9B6B4C"
EVENTS = []


def ev(t, name):
    EVENTS.append((round(t, 3), name))


# ------------------------------------------------------------------ أدوات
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


def hexmix(c1, c2, u):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{int(x + (y - x) * u):02X}" for x, y in zip(a, b))


def place(s, x, y, k=1.0, flip=False, rot=0.0):
    r = f" rotate({rot:.1f})" if rot else ""
    return f'<g transform="translate({x:.1f},{y:.1f}){r} scale({-k if flip else k},{k})">{s}</g>'


def cubic(p0, p1, p2, p3, n=40):
    out = []
    for i in range(n):
        u = i / (n - 1)
        a = (1 - u) ** 3; b = 3 * (1 - u) ** 2 * u; c = 3 * (1 - u) * u * u; d = u ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def chain(*segs):
    pts = []
    for s in segs:
        pts += s if not pts else s[1:]
    return pts


def poly(pts):
    if len(pts) < 2:
        return ""
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for p in pts[1:]:
        d += f" L{p[0]:.1f},{p[1]:.1f}"
    return d


def partial(pts, u):
    """أول نسبة u من الخط بطوله الفعلي، مع النقطة الأخيرة (رأس الفحم)."""
    if u <= 0:
        return [], pts[0]
    L = [0.0]
    for a, b in zip(pts, pts[1:]):
        L.append(L[-1] + math.dist(a, b))
    tgt = L[-1] * min(u, 1.0)
    out = [pts[0]]
    for i in range(1, len(pts)):
        if L[i] >= tgt:
            k = (tgt - L[i - 1]) / max(L[i] - L[i - 1], 1e-6)
            p = lerp(pts[i - 1], pts[i], k)
            out.append(p)
            return out, p
        out.append(pts[i])
    return out, pts[-1]


def coal_stroke(pts, w=10):
    d = poly(pts)
    return (f'<path d="{d}" fill="none" stroke="{CHAR}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="0.92"/>'
            f'<path d="{d}" fill="none" stroke="{CHAR}" stroke-width="2" stroke-dasharray="6 9" transform="translate(4,5)" opacity="0.5"/>')


# ------------------------------------------------------------------ عناصر مشتركة
def nest_svg(k=1.0, twigs=6, door=0.0, door_open=0.0):
    out = shape(blob(0, 0, 70, 26, seed=9, amp=0.08), NESTC, 3.5)
    out += line("M-60,-4 q30,10 60,0 q30,-10 56,2 M-50,8 q40,8 90,-2", 1.4)
    for i in range(int(twigs)):
        a = -60 + i * 22
        out += line(f"M{a},{-18 + (i % 2) * 6} l{18 + (i % 3) * 6},{-8 + (i % 2) * 10}", 4, INK) + line(f"M{a},{-18 + (i % 2) * 6} l{18 + (i % 3) * 6},{-8 + (i % 2) * 10}", 2, BARK)
    if door > 0:
        dd = "M48,14 L48,-6 Q58,-20 68,-6 L68,14"
        if door >= 1:
            w = 20 * (1 - 0.8 * door_open)
            out += shape(f"M48,14 L48,-6 Q58,-20 68,-6 L68,14Z", INK, 2)
            out += shape(f"M48,14 L48,-6 Q{48 + w/2:.1f},-20 {48 + w:.1f},-6 L{48 + w:.1f},14Z", PINK, 2.6)
            out += f'<circle cx="{48 + w * 0.75:.1f}" cy="4" r="2" fill="{INK}"/>'
        else:
            out += f'<path d="{dd}" fill="none" stroke="{CHAR}" stroke-width="3.5" stroke-dasharray="80" stroke-dashoffset="{80 * (1 - door):.0f}" stroke-linecap="round"/>'
    return place(out, 0, 0, k)


def wind(x, y, s=1.0, rot=0.0, laugh=0.0):
    out = line("M0,0 C60,-50 140,-10 120,40 C100,80 40,60 60,20 C70,0 100,10 96,30", 5, CREAM)
    out += line(f"M104,34 q10,{8 + 8 * laugh:.0f} 20,0", 2.6)
    return place(out, x, y, s, rot=rot)


def bolt(x, y, k=1.0):
    return place(shape("M0,0 L40,0 L18,70 L52,70 L-6,190 L10,96 L-20,96Z", LIME, 4), x, y, k)


def walk_tree(t, speed, seed, col, look):
    """دورة مشي الشجرة: الساقان تتبادلان، والجذع يرتفع قليلاً مع كل خطوة."""
    ph = t * speed * math.pi * 2
    a1 = (-36 + 52 * math.sin(ph), -6 - 34 * max(0.0, math.cos(ph)))
    a2 = (36 - 52 * math.sin(ph), -6 - 34 * max(0.0, -math.cos(ph)))
    return Pose(ankles=[a1, a2], dy=-8 * abs(math.sin(ph)), look=look, lid=0.55), ph


def cloud_cats(t, ox=0, oy=0):
    out = ""
    meow = max(0.0, math.sin((t - 6.0) * 6)) if 6.0 <= t < 8.2 else 0.0
    inflate = rng(t, 8.2, 9.3) * (1 - rng(t, 9.5, 9.9))
    p = Pose(meow=meow if t < 8.2 else (0.1 if t < 9.3 else (1.0 if t < 10.2 else 0.4)), lid=0.55 if t < 8.2 else (0.0 if t < 9.3 else 0.9), look=(0.3, 0.7))
    k = 1.15 * (1 + 0.35 * inflate)
    out += place(draw_cloudcat(p, seed=2, col="#8A83A6"), 1290 + ox + 8 * math.sin(t * 0.7), 150 + oy, k)
    p2 = Pose(meow=max(0.0, math.sin((t - 6.4) * 6)) if 6.4 <= t < 8.0 else 0.0, look=(-0.5, 0.6), lid=0.4)
    out += place(draw_cloudcat(p2, seed=5, col="#6F6890"), 1780 + ox - 6 * math.sin(t * 0.9), 120 + oy, 1.0, flip=True)
    return out


# ------------------------------------------------------------------ ١) الغابة (0–18.6 ث)
T1 = (520, 900, 1.3)                      # الشجرة التي تحمل العش
NEST0 = (910, 360)


def branch_pt(u, ox=0.0):
    """نقطة على غصن الشجرة الأولى (إحداثيات العالم)."""
    x0, y0, k = T1
    a = (14, -400); c = (150, -440); b = (300, -420)
    x = (1 - u) ** 2 * a[0] + 2 * (1 - u) * u * c[0] + u * u * b[0]
    y = (1 - u) ** 2 * a[1] + 2 * (1 - u) * u * c[1] + u * u * b[1]
    return (x0 + ox + x * k, y0 + y * k)


def naq_forest(t):
    """وضعية نقنق في العش."""
    sh = 1.0 if t < 9.4 else 1.4
    p = Pose(shiver=sh, lid=0.0, pupil=0.12, look=(-0.6, 0), wingL=(-50, -40), wingR=(44, -30), beak=0.3, tilt=-6)
    if 1.0 <= t < 2.2:                       # يسمع «طق طق» فوقه
        p.update(look=(0.0, -1.0), beak=0.5)
    if 2.2 <= t < 3.0:
        p.update(look=(-1, -0.2))
    duck = rng(t, 3.0, 3.4) * (1 - rng(t, 5.0, 5.6))
    p["dy"] = 46 * duck
    p["ankles"] = [(-18, -4 + 40 * duck), (18, -4 + 40 * duck)]
    if 5.6 <= t < 8.4:
        p.update(look=(0.4, -1), beak=0.7)
    if 9.4 <= t < 10.4:
        p.update(lid=0.0, pupil=0.08, beak=1.0, tilt=-14)
    if 14.8 <= t < 16.2:
        p.update(look=(0.2, 1.0) if t > 15.5 else (0.6, 0), beak=0.8 if t > 15.6 else 0.3)
    return p


def forest(t):
    out = f'<rect x="-2000" y="-1500" width="6000" height="4000" fill="{NIGHT}"/>'
    r = random.Random(3)
    for k in range(7):
        out += shape(blob(r.randint(0, W), 1080, r.randint(300, 500), r.randint(160, 260), seed=k, amp=0.08), STORM, 0)
    out += cloud_cats(t)
    if 9.6 <= t < 10.2 or 13.0 <= t < 13.3:
        out += bolt(1090, 330, 0.9)
    # دوّامات الريح بعد العطسة
    if t >= 9.5:
        for i, (x, y, s) in enumerate(((200, 520, 0.9), (1180, 420, 1.2), (700, 160, 0.8), (1500, 600, 1.0))):
            xx = x + ((t - 9.5) * 260 + i * 300) % 2200 - 600
            out += wind(xx, y + 20 * math.sin(t * 3 + i), s, rot=(t * 160 + i * 90) % 360, laugh=abs(math.sin(t * 9 + i)))
    out += shape("M-1200,880 Q480,840 960,890 T3200,870 L3200,1600 L-1200,1600Z", SAGE, 4)
    # الشجرة الثانية تمرّ في الخلفية ثم تهرب يميناً
    x2 = kf(t, [(0, 2300), (4.6, 2300), (7.2, 1500), (12.6, 1500), (15.6, 2500)], ease=False)
    moving2 = (4.6 <= t < 7.2) or (12.6 <= t < 15.6)
    p2, ph2 = walk_tree(t, 1.4, 3, "#5E7A64", (-0.8, 0.3) if t < 8 else (0.9, 0.3)) if moving2 else (Pose(ankles=[(-50, -6), (50, -6)], look=(0.6, 0.3) if t < 9.4 else (0.9, -0.6), lid=0.4), 0)
    out += place(draw_tree(p2, seed=3, col="#5E7A64"), x2, 900, 1.2, flip=t < 8)
    # الشجرة الأولى: تمشي بالغصن والعش، ثم ينكسر الغصن
    walk1 = 12.4 <= t < 18.6
    ox = (t - 12.4) * 90 if walk1 else 0.0
    if walk1:
        p1, ph1 = walk_tree(t, 1.1, 1, SAGE, (0.9, 0.6))
    else:
        p1 = Pose(ankles=[(-50, -6), (50, -6)], look=(0.9, 0.6) if t < 9.4 else (-0.5, -0.8), lid=0.4 if t < 9.4 else 0.0)
    snapped = t >= 16.3
    shake = 6 * math.sin(t * 40) if 14.8 <= t < 16.3 else 0.0
    if not snapped:
        p1["branch"] = (300, -420 + shake)
    else:
        p1["branch"] = (120, -436)
    out += place(draw_tree(p1, seed=1, col=SAGE), T1[0] + ox, T1[1] + p1.get("dy", 0) * 0, T1[2])
    # العش ونقنق
    nest_pos = (NEST0[0] + ox, NEST0[1] + shake * T1[2])
    rot = 0.0
    if snapped:
        u = t - 16.3
        nest_pos = (NEST0[0] + (16.3 - 12.4) * 90 + 40 * u, NEST0[1] + 380 * u * u)
        rot = 40 * u
        # قطعة الغصن المكسورة تسقط معه
        bp = (nest_pos[0] - 120, nest_pos[1] + 10)
        out += place(line("M0,0 L200,-6", 18, INK) + line("M0,0 L200,-6", 10, BARK), bp[0], bp[1], 1.0, rot=rot * 0.6)
    bird = f'<g clip-path="url(#nestclip)">' + place(draw_naqnaq(naq_forest(t), t), -10, 40, 1.5) + "</g>"
    out += place('<clipPath id="nestclip"><rect x="-400" y="-600" width="800" height="610"/></clipPath>' + bird + nest_svg(1.4), nest_pos[0], nest_pos[1], 1.0, rot=rot)
    # البلّوطة: تسقط من التاج، تقفز على الغصن، ثم تتدحرج إلى العش
    if 1.0 <= t < 5.0:
        if t < 2.2:
            u = (t - 1.0) / 1.2
            base = branch_pt(0.25)
            ac = (base[0], base[1] - 22 - 160 * abs(math.cos(u * math.pi * 1.5)) * (1 - u))
        else:
            ac = branch_pt(0.25 + 0.62 * rng(t, 2.2, 4.4))
            ac = (ac[0], ac[1] - 22)
        out += place(draw_acorn((t - 1.0) * 400), ac[0], ac[1], 1.1)
    return out


def forest_events():
    for x in (1.2, 1.7):
        ev(x, "tok")
    ev(2.2, "roll"); ev(3.0, "duck"); ev(4.4, "bump")
    for i in range(6):
        ev(4.6 + i * 0.36, "step")
    ev(6.0, "meow"); ev(6.5, "meow2"); ev(7.2, "meow")
    ev(8.3, "inflate"); ev(9.5, "sneeze"); ev(9.6, "thunder"); ev(9.7, "rainstart"); ev(13.0, "thunder")
    for i in range(8):
        ev(12.6 + i * 0.45, "step")
    ev(14.9, "creak"); ev(15.6, "crack"); ev(16.3, "snap"); ev(16.4, "fall")


# ------------------------------------------------------------------ ٢) الوادي والصخرة (18.6–80 ث)
ROCK = (700, 900, 2.0)
FLOOR = 960
FEATHER = (620, 560)
NQS = 1.6
BR_DRAW = chain(cubic((260, 820), (400, 780), (500, 660), (620, 640)), cubic((620, 640), (720, 624), (820, 560), (920, 580)))
LEAF_DRAW = chain(cubic((840, 560), (880, 420), (1040, 400), (1080, 500)), cubic((1080, 500), (1040, 580), (940, 600), (840, 560)),
                  cubic((840, 560), (900, 540), (980, 520), (1060, 500), 16))
NEST_DRAW = chain(cubic((320, 420), (330, 560), (610, 560), (620, 420)),
                  cubic((620, 420), (580, 380), (560, 440), (520, 405), 14), cubic((520, 405), (480, 375), (460, 440), (420, 405), 14),
                  cubic((420, 405), (380, 375), (360, 440), (320, 420), 14))
STROKES = [(30.6, 35.4, BR_DRAW, "branch"), (35.8, 40.2, LEAF_DRAW, "leaf"), (40.6, 43.6, NEST_DRAW, "nest")]
TIP1 = (990, 800)
TIP2 = (1130, 210)
NEST_N = (840, 194)
SIT = (1040, FLOOR)                       # حيث يجلس منهكاً بعد الرسم
WING_OFF = (74 * NQS, -56 * NQS)


def alive_shape(t):
    """الغصن الحيّ: من الرسم المسطّح إلى ذراع ملتوية تلتفّ ثم ترتفع."""
    n = len(BR_DRAW)
    if t < 48.4:
        a = rng(t, 47.0, 48.4) * 14
        out = []
        for i, (x, y) in enumerate(BR_DRAW):
            out.append((x, y + a * math.sin(i * 0.5 + t * 30) * (i / n)))
        return out
    u_lift = rng(t, 52.4, 55.5)
    s1 = [(260, 820), (160, 600), (560, 660), (600, 520), (640, 380), (980, 560), TIP1]
    s2 = [(260, 820), (60, 520), (560, 600), (420, 380), (380, 180), (700, 210), TIP2]
    c = [lerp(a, b, u_lift) for a, b in zip(s1, s2)]
    sh = chain(cubic(c[0], c[1], c[2], c[3], n // 2 + 1), cubic(c[3], c[4], c[5], c[6], n - n // 2))
    u = rng(t, 48.4, 50.4)
    return [lerp(a, b, u) for a, b in zip(BR_DRAW, sh)]


def drawing_progress(t):
    st = {}
    for a, b, pts, name in STROKES:
        st[name] = rng(t, a, b) if False else max(0.0, min(1.0, (t - a) / (b - a)))
    return st


def coal_tip(t):
    """رأس الفحم حين يرسم، أو None."""
    for i, (a, b, pts, name) in enumerate(STROKES):
        if a <= t < b:
            _, p = partial(pts, (t - a) / (b - a))
            return p
        if i + 1 < len(STROKES) and b <= t < STROKES[i + 1][0]:
            _, p0 = partial(pts, 1.0)
            p1 = STROKES[i + 1][2][0]
            return lerp(p0, p1, sm((t - b) / (STROKES[i + 1][0] - b)))
    return None


def naq_valley(t):
    """(الموضع في العالم، الحجم، الانعكاس، الوضعية)."""
    soot = 0.0
    # سقوط داخل العش (18.6–21.2)
    if t < 21.2:
        return None
    if t < 24.4:                                   # يتشبّث بالريشة والريح تهزّه
        sw = 10 * math.sin(t * 7)
        p = Pose(dy=-10, tilt=14 + sw, look=(0.2, -0.8), lid=0.0, pupil=0.12, wingR=(64, -40), wingL=(-62, -156),
                 ankles=[(-30, -20 + 6 * math.sin(t * 9)), (14, -14)], beak=0.6, shiver=1.0)
        pos = (FEATHER[0] + 62 * NQS, FEATHER[1] + 156 * NQS - 10 * NQS)
        if t < 21.6:                               # يقفز من العش نحو الريشة
            u = (t - 21.2) / 0.4
            pos = lerp((FEATHER[0] + 200, FEATHER[1] + 200), pos, sm(u))
        return pos, NQS, False, p
    if t < 26.6:                                   # ينزلق على الشقّ إلى الحافة
        u = sm((t - 24.4) / 2.2)
        top = (FEATHER[0] + 62 * NQS, FEATHER[1] + 156 * NQS - 10 * NQS)
        pos = lerp(top, (700, FLOOR), u)
        p = Pose(dy=-10 * (1 - u), tilt=14 * (1 - u), look=(0.3, 0.9), lid=0.0, pupil=0.12, wingR=(64, -40),
                 wingL=lerp((-62, -156), (-50, -40), u), ankles=[(-18, -4), (18, -4)] if u > 0.9 else [(-30, -16), (14, -14)], beak=0.4, shiver=1.0)
        return pos, NQS, False, p
    if t < 30.6:                                   # يجد الفحم وينظر إليه ثم إلى الصخرة
        pos = (kf(t, [(26.6, 700), (27.4, 760)]), FLOOR)
        p = Pose(shiver=0.6 if t < 28.4 else 0.2, look=(0.6, 0.9) if t < 28.4 else ((0.8, 0.0) if t < 29.4 else (-0.9, -0.5)), lid=0.1 if t < 29.4 else 0.35,
                 wingR=(56, -46) if t >= 27.6 else (44, -30), coal=t >= 27.6, wingL=(-50, -40), beak=0.2,
                 dy=8 if 27.2 <= t < 27.6 else 0, tilt=10 if 27.2 <= t < 27.6 else 0)
        return pos, NQS, False, p
    tip = coal_tip(t)
    if tip is not None:                            # يرسم وهو يرفرف
        fl = math.sin(t * 22)
        pos = (tip[0] - WING_OFF[0], tip[1] - WING_OFF[1])
        if pos[1] > FLOOR:
            pos = (pos[0], FLOOR)
        hover = pos[1] < FLOOR - 4
        jit = (3 * math.sin(t * 31), 3 * math.cos(t * 27))
        p = Pose(soot=soot, look=(0.9, 0.2), lid=0.45, wingR=(74 + jit[0], -56 + jit[1]), coal=True, tilt=8, wing_abs=True,
                 wingL=(-62, -150) if (hover and fl > 0) else (-60, -50),
                 ankles=[(-14, -10), (14, -10)] if hover else [(-18, -4), (18, -4)])
        # أقرب نقطة: إذا كان الهدف أبعد من الموضع الأرضي، يمدّ جناحه إليه
        if not hover:
            loc = ((tip[0] - pos[0]) / NQS, (tip[1] - pos[1]) / NQS)
            p["wingR"] = loc
        return pos, NQS, False, p
    if t < 47.0:                                   # 43.6–47: ينزل منهكاً ويجلس
        u = sm((t - 43.6) / 1.0)
        _, last = partial(NEST_DRAW, 1.0)
        start = (last[0] - WING_OFF[0], last[1] - WING_OFF[1])
        pos = lerp(start, SIT, u)
        p = Pose(soot=0.0, look=(-0.9, -0.4), lid=0.6 if t < 45.4 else 0.85, wingR=(50, -36), coal=True, wingL=(-50, -40),
                 dy=10 * rng(t, 44.4, 45.0), tilt=-4)
        return pos, NQS, False, p
    if t < 50.4:                                   # يرى الرسم يتحرّك
        p = Pose(soot=0.0, look=(-1, -0.4), lid=0.0, pupil=0.12, wingR=(56, -46), coal=True, wingL=(-50, -40), shiver=1.0 if t > 48.4 else 0.3,
                 beak=1.0 if t > 48.6 else 0.3, dy=-14 * rng(t, 47.0, 47.3) * (1 - rng(t, 47.4, 47.8)))
        return SIT, NQS, False, p
    # الغصن يلتفّ حوله ثم يرفعه
    tip = alive_shape(t)[-1]
    pos = (tip[0] + 50, tip[1] + 160)
    if t < 52.4:
        pos = lerp(SIT, pos, rng(t, 50.4, 51.2))
    p = Pose(soot=0.0, look=(0.6, 1.0) if t < 55.5 else (0.9, -0.2), lid=0.0 if t < 55.5 else 0.35, pupil=0.14, wingR=(56, -46), coal=True,
             wingL=(-50, -40), shiver=0.6 if t < 55.5 else 0.0, beak=0.6 if t < 55.5 else 0.1, ankles=[(-14, -10), (14, -10)])
    if t >= 55.5:                                  # الحلقة تنفكّ ويقف على طرف الغصن
        u = rng(t, 55.5, 56.6)
        stand = (TIP2[0] + 10, TIP2[1] - 4)
        pos = lerp(pos, stand, u)
        if u > 0.95:
            p["ankles"] = [(-18, -4), (18, -4)]
    return pos, NQS, False, p


def naq_morning(t):
    stand = (TIP2[0] + 10, TIP2[1] - 4)
    in_nest = (NEST_N[0] - 10, NEST_N[1] + 50)
    base = dict(soot=0.0, pupil=0.22, lid=0.35, look=(0.9, -0.2), wingL=(-50, -40), wingR=(56, -46), coal=True)
    if t < 60.4:
        p = Pose(**base); p["look"] = (-1, 0.3)
        return stand, 1.5, False, p
    if t < 61.0:                                   # يقفز إلى العش
        u = (t - 60.4) / 0.6
        pos = (lerp(stand[0], in_nest[0], u), lerp(stand[1], in_nest[1], u) - 120 * u * (1 - u) * 4 * 0.25)
        p = Pose(**base); p["ankles"] = [(-14, -10), (14, -10)]
        return pos, 1.5, False, p
    if t < 68.0:                                   # يرتّب العش وينقر الأعواد ثم يجلس راضياً
        peck = max(0.0, math.sin((t - 61) * 5)) if t < 65.0 else 0.0
        p = Pose(**base); p.update(tilt=18 * peck, look=(0.6, 1.0) if t < 65 else (0.9, -0.3), lid=0.3 if t < 65 else 0.6, beak=0.2 * peck)
        return in_nest, 1.5, False, p
    door_pos = (NEST_N[0] + 58 * 1.4, NEST_N[1] - 2 * 1.4)
    if t < 70.2:                                   # يخرج ويرسم باباً
        u = rng(t, 68.0, 68.5)
        bp = lerp(in_nest, (NEST_N[0] + 136, NEST_N[1] + 4), u)
        p = Pose(**base); p.update(dy=8, look=(1, 0.4), lid=0.45, wing_abs=True)
        loc = ((door_pos[0] - bp[0]) / -1.5, (door_pos[1] - 10 - bp[1]) / 1.5)
        if t > 68.5:
            p["wingR"] = (loc[0] + 4 * math.sin(t * 25), loc[1] + 4 * math.cos(t * 21))
        return bp, 1.5, True, p
    bp = (NEST_N[0] + 136 + 110 * rng(t, 70.2, 70.7), NEST_N[1] + 4)
    if t < 73.0:                                   # يسمع الطرق ويحيّي غيمة النسيم
        p = Pose(**base); p.update(look=(1, 0.0) if t < 71 else (-1, -0.2), lid=0.2 if t < 71.6 else 0.5, beak=0.4 if t < 71.6 else 0.0,
                                   wingL=(-50, -40) if t < 71.8 else (-60, -150))
        return bp, 1.5, True, p
    if t < 75.0:                                   # بلّوطة تتدحرج: يرتجف قليلاً ثم ينظر إليها ويلتقطها
        p = Pose(**base); p.update(shiver=0.7 if 73.1 <= t < 74.6 else 0.0, look=(1, -0.6) if t < 73.8 else (1, 0.9), lid=0.0 if t < 74.6 else 0.3,
                                   pupil=0.14 if t < 74.6 else 0.22, dy=-10 * rng(t, 73.1, 73.25) * (1 - rng(t, 73.4, 73.8)) + 12 * rng(t, 74.7, 74.95))
        if t >= 74.7:
            p["wingL"] = (-54, -52)
        return bp, 1.5, True, p
    if t < 77.0:                                   # يمشي إلى الأمام ويرسم طريق النقاط
        u = rng(t, 75.2, 77.0)
        walk = lerp(bp, PATH_END, u)
        ph = t * 7
        p = Pose(**base); p.update(look=(1, 0.2) if t < 75.8 else (1, 0.6), lid=0.35 if t < 75.8 else 0.1, dy=14, tilt=10, wingR=(56, -20),
                                   ankles=[(-18 + 10 * math.sin(ph), -4 - 8 * max(0, math.cos(ph))), (18 - 10 * math.sin(ph), -4 - 8 * max(0, -math.cos(ph)))] if t >= 75.2 else [(-18, -4), (18, -4)])
        return walk, 1.5, False, p
    if t < 78.6:                                   # يرسم غصناً للفراخ
        p = Pose(**base); p.update(look=(1, 0.8), lid=0.3, dy=14, tilt=14, wingR=(58 + 4 * math.sin(t * 25), -18 + 4 * math.cos(t * 21)))
        return PATH_END, 1.5, False, p
    if t < 79.0:
        p = Pose(**base); p.update(look=(1, 0.3), lid=0.45, pupil=0.24)
        return PATH_END, 1.5, False, p
    if t < 80.6:                                   # يعود يساراً ليفسح الطريق (وجهه باتجاه المشي)
        u = rng(t, 79.0, 80.5)
        ph = t * 7
        p = Pose(**base); p.update(look=(1, 0.0), lid=0.4,
                                   ankles=[(-18 + 10 * math.sin(ph), -4 - 8 * max(0, math.cos(ph))), (18 - 10 * math.sin(ph), -4 - 8 * max(0, -math.cos(ph)))] if u < 1 else [(-18, -4), (18, -4)])
        return lerp(PATH_END, DRAW_STAND, u), 1.5, True, p
    if t < 82.6:                                   # يرسم عشّاً للفراخ وهو يرفرف
        tip = partial(NEST2_DRAW, (t - 80.8) / 1.8)[1] if t >= 80.8 else NEST2_DRAW[0]
        pos = (tip[0] - 74 * 1.5, tip[1] + 56 * 1.5)
        if t < 80.8:
            pos = lerp(DRAW_STAND, pos, rng(t, 80.6, 80.8))
        fl = math.sin(t * 22)
        jit = (3 * math.sin(t * 31), 3 * math.cos(t * 27))
        p = Pose(**base); p.update(look=(0.9, 0.3), lid=0.3, wingR=(74 + jit[0], -56 + jit[1]), wing_abs=True,
                                   wingL=(-62, -150) if fl > 0 else (-60, -50), ankles=[(-14, -10), (14, -10)])
        if t < 80.8:
            p.pop("wing_abs"); p["wingR"] = (56, -46)
        return pos, 1.5, False, p
    if t < 83.2:                                   # يطير إلى عشّه
        last = partial(NEST2_DRAW, 1.0)[1]
        start = (last[0] - 74 * 1.5, last[1] + 56 * 1.5)
        u = rng(t, 82.6, 83.2)
        pos = lerp(start, IN_NEST, u)
        pos = (pos[0], pos[1] - 90 * math.sin(math.pi * u))
        p = Pose(**base); p.update(look=(-1, 0.2), ankles=[(-14, -10), (14, -10)], wingL=(-62, -150) if math.sin(t * 22) > 0 else (-60, -50))
        return pos, 1.5, False, p
    sleep = rng(t, 87.6, 88.4) * (1 - rng(t, 92.2, 92.8))
    p = Pose(**base); p.update(look=(1, 0.3) if t < 87 else (0.6, 0.1), lid=0.4 + 0.6 * sleep, pupil=0.24)
    return IN_NEST, 1.5, False, p


PATH_END = (1290, 206)
BRIDGE = cubic((1320, 214), (1360, 236), (1400, 300), (1462, 302), 30)
CHICKS = [(1500, 300), (1610, 300), (1720, 300)]


DRAW_STAND = (900, 206)
IN_NEST = (830, 244)
NEST2_C = (1070, 200)
NEST2_DRAW = chain(cubic((960, 150), (965, 236), (1175, 236), (1180, 150)),
                   cubic((1180, 150), (1150, 120), (1135, 170), (1105, 140), 12), cubic((1105, 140), (1075, 115), (1060, 170), (1030, 140), 12),
                   cubic((1030, 140), (1000, 115), (985, 170), (960, 150), 12))
SLOTS = [(984, 206), (1070, 206), (1156, 206)]
WAIT_X = [1270, 1360, 1450]
CK = 0.5
_BRF = None


def branch_y(x):
    global _BRF
    if _BRF is None:
        _BRF = alive_shape(80.0)[len(alive_shape(80.0)) // 2:]
    if x >= TIP2[0]:
        return TIP2[1] + 2
    return min(_BRF, key=lambda p: abs(p[0] - x))[1]


def chick_route(i):
    pts = [CHICKS[i], (1462, 302)] + list(reversed(BRIDGE))
    x = 1310
    while x >= 1290:
        pts.append((x, branch_y(x)))
        x -= 10
    out = []
    for p in pts:
        out.append(p)
        if p[0] <= WAIT_X[i] and len(out) > 2:
            break
    return out


def chick_state(t, i):
    """(الموضع، الانعكاس) لكل فرخ."""
    start = 79.2 + 0.6 * i
    route = chick_route(i)
    if t < start:
        return CHICKS[i]
    if t < 83.6 + 0.7 * i:
        L = sum(math.dist(a, b) for a, b in zip(route, route[1:]))
        s = min(1.0, (t - start) * 300 / max(L, 1))
        _, p = partial(route, s)
        bob = 10 * abs(math.sin((t - start) * 9)) if s < 1 else 0
        return (p[0], p[1] - bob)
    u = rng(t, 83.6 + 0.7 * i, 84.2 + 0.7 * i)
    w = partial(chick_route(i), 1.0)[1]
    p = lerp(w, SLOTS[i], u)
    return (p[0], p[1] - 70 * math.sin(math.pi * u))


def chicks(t):
    """ثلاثة فراخ خائفة فوق عمود صخري ← تعبر الغصن المرسوم ← عشّ جديد مرسوم ← تنام ← تستيقظ مع الفجر."""
    if t < 72.0:
        return ""
    out = shape("M1430,1400 L1420,520 L1440,330 L1470,300 L1780,296 L1802,340 L1820,600 L1830,1400Z", "#958D7C", 4)
    out += shape("M1450,1400 L1446,520 L1462,340 L1480,312 L1770,310 L1784,350 L1796,600 L1802,1400Z", ROCKC, 0)
    out += line("M1470,420 q40,-8 90,2 M1520,520 q50,-10 120,0 M1480,700 q60,-6 120,4", 1.5)
    out += shape(blob(1640, 300, 90, 10, seed=3, amp=0.2, n=9), SAGE, 2.4)
    if t >= 77.2:
        if t < 78.6:
            out += coal_stroke(partial(BRIDGE, rng(t, 77.2, 78.4))[0])
        else:
            d = poly(BRIDGE)
            out += f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="24" stroke-linecap="round"/><path d="{d}" fill="none" stroke="{BARK}" stroke-width="14" stroke-linecap="round"/>'
            out += place(shape(blob(0, 0, 18, 10, seed=4, amp=0.1), LIME, 2.6), 1392, 262, rng(t, 78.6, 79.0), rot=-25)
    # رسم العش الجديد ثم يصير حقيقياً
    if 80.8 <= t < 83.2:
        op = 1 - rng(t, 82.6, 83.2)
        out += f'<g opacity="{op:.2f}">' + coal_stroke(partial(NEST2_DRAW, (t - 80.8) / 1.8)[0], 8) + "</g>"
    nest2 = ""
    if t >= 82.6:
        g = rng(t, 82.6, 83.0)
        tw = int(min(8, max(0, (t - 85.6) * 6)))
        n2 = shape(blob(0, 0, 126, 30, seed=21, amp=0.07), NESTC, 3.5) + line("M-96,-4 q50,12 96,0 q50,-12 92,2 M-80,8 q60,8 150,-2", 1.4)
        for k in range(tw):
            a = -90 + k * 24
            n2 += line(f"M{a},{-20 + (k % 2) * 6} l{18 + (k % 3) * 6},{-8 + (k % 2) * 10}", 4, INK) + line(f"M{a},{-20 + (k % 2) * 6} l{18 + (k % 3) * 6},{-8 + (k % 2) * 10}", 2, BARK)
        nest2 = place(n2, NEST2_C[0], NEST2_C[1], g)
    sleep = rng(t, 87.6, 88.4) * (1 - rng(t, 91.4, 92.0))
    calm = t >= 78.7
    body = ""
    for i in range(3):
        pos = chick_state(t, i)
        p = Pose(shiver=0.0 if calm else 1.0, lid=(0.35 if calm else 0.0) + (0.65 * sleep if calm else 0), pupil=0.22 if calm else 0.1,
                 look=(-1, -0.3) if (calm or t > 77.6) else (0.4, -0.5), wingL=(-50, -40), wingR=(44, -30),
                 beak=0.6 if ((75.8 <= t < 76.2 or 76.7 <= t < 77.0) and i != 1) or (91.6 + 0.3 * i <= t < 92.0 + 0.3 * i) else 0.2)
        seated = t >= 84.2 + 0.7 * i
        if seated:
            p.update(look=(0.3 * (i - 1), -0.4) if t < 86.0 else ((-0.8 * (i - 1), 0.8) if t < 87.6 else (0, 0.2)), tilt=10 * math.sin(t * 5 + i) if 85.6 <= t < 86.0 else 0)
            if 86.6 <= t < 87.6:
                p.update(beak=0.8, lid=0.1, pupil=0.26)
        c = place(draw_naqnaq(p, t + i * 0.3), pos[0], pos[1], CK, flip=not seated)
        if seated:
            c = f'<clipPath id="c2n{i}"><rect x="-2000" y="-2000" width="5000" height="{2000 + NEST2_C[1] + 8}"/></clipPath><g clip-path="url(#c2n{i})">{c}</g>'
        body += c
    return out + body + nest2


def sky_extra(t):
    """النجوم في الليل."""
    n = rng(t, 87.6, 89.0) * (1 - rng(t, 91.0, 93.0))
    if n <= 0:
        return ""
    r = random.Random(17)
    s = f'<g opacity="{n:.2f}">'
    for _ in range(60):
        x, y = r.uniform(-400, 2400), r.uniform(-500, 600)
        tw = 0.6 + 0.4 * math.sin(t * 3 + x)
        s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r.uniform(3, 6) * tw:.1f}" fill="{CREAM}"/>'
    return s + "</g>"


def path_dots(t):
    if t < 75.2:
        return ""
    u = rng(t, 75.2, 77.0)
    x0 = NEST_N[0] + 210
    x1 = x0 + (PATH_END[0] + 40 - x0) * u
    out = ""
    x, i = x0, 0
    while x < x1:
        out += shape(blob(x, TIP2[1] + 2, 9, 5, seed=i, amp=0.15, n=7), CHAR, 1.5)
        x += 34
        i += 1
    return out


def valley(t):
    morning = rng(t, 56.0, 62.0)
    sky = hexmix(STORM, MORN, morning)
    if t >= 86.4:
        sky = hexmix(hexmix(MORN, "#B9788C", rng(t, 86.4, 87.6)), NIGHT, rng(t, 87.6, 89.0))
    if t >= 90.6:
        sky = hexmix(hexmix(NIGHT, "#E8A2A0", rng(t, 90.6, 92.6)), MORN, rng(t, 92.6, 95.0))
    out = f'<rect x="-2000" y="-1500" width="6000" height="4000" fill="{sky}"/>' + sky_extra(t)
    if morning > 0:                                 # شمس نعسانة
        sy = lerp(700, 120, morning) + 900 * rng(t, 86.4, 89.0) - (900 - 300) * rng(t, 90.6, 95.0) * (1 if t >= 90.6 else 0)
        out += f'<g opacity="{morning:.2f}">' + "".join(line(f"M{1930 + math.cos(a) * 110:.0f},{sy + math.sin(a) * 110:.0f} l{math.cos(a) * 40:.0f},{math.sin(a) * 40:.0f}", 6, PINK) for a in [i * math.pi / 6 + t * 0.2 for i in range(12)])
        out += shape(blob(1930, sy, 90, 90, seed=4, amp=0.04), CREAM, 4) + eye(1930, sy, 26, (-0.5, 0.2), 0.6, 0.3, CREAM, CREAM, seed=33) + "</g>"
    if t < 58.0:
        out += f'<g opacity="{1 - rng(t, 54, 58):.2f}">' + cloud_cats(t, ox=-200, oy=-40) + "</g>"
    # الجرف والهاوية
    out += shape("M-1400,1080 L-1400,960 L1340,960 Q1380,1000 1360,1600 L-1400,1600Z", "#5A536E" if morning < 0.5 else SAGE, 4)
    out += line("M100,990 q40,10 80,0 M500,1010 q30,8 70,0 M900,995 q40,10 80,0", 1.4)
    # الصخرة والرسوم
    st = drawing_progress(t)
    alive = t >= 48.4
    rk = draw_rock({}, alive=0)
    out += place(rk, *ROCK[:2], ROCK[2])
    # الريشة العالقة في الشقّ
    bend = 18 * math.sin(t * 6) if t < 26.6 else 0
    out += place(shape("M0,0 Q20,-60 6,-120 Q-10,-60 0,0Z", CREAM, 3), FEATHER[0], FEATHER[1] + 60, 1.0, rot=bend - 10)
    # رسوم الفحم
    fade_leaf = 1 - rng(t, 51.6, 52.6)
    fade_nest = 1 - rng(t, 58.4, 59.4)
    if not alive and st["branch"] > 0:
        pts = alive_shape(t) if t >= 47.0 else partial(BR_DRAW, st["branch"])[0]
        out += coal_stroke(pts)
        if st["branch"] >= 1:
            out += coal_stroke([(480, 690), (500, 650), (520, 640)], 4) + coal_stroke([(760, 600), (770, 560)], 4)
    if st["leaf"] > 0 and fade_leaf > 0:
        out += f'<g opacity="{fade_leaf:.2f}">' + coal_stroke(partial(LEAF_DRAW, st["leaf"])[0]) + "</g>"
    if st["nest"] > 0 and fade_nest > 0:
        out += f'<g opacity="{fade_nest:.2f}">' + coal_stroke(partial(NEST_DRAW, st["nest"])[0]) + "</g>"
    # الغصن الحيّ
    if alive:
        pts = alive_shape(t)
        d = poly(pts)
        out += f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="40" stroke-linecap="round" stroke-linejoin="round"/>'
        out += f'<path d="{d}" fill="none" stroke="{BARK}" stroke-width="28" stroke-linecap="round" stroke-linejoin="round"/>'
        out += f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="1.4" stroke-dasharray="30 60" transform="translate(-4,-3)"/>'
        g = rng(t, 49.4, 50.4)
        for i, fr in enumerate((0.3, 0.55, 0.78)):
            x, y = pts[int(fr * (len(pts) - 1))]
            out += place(shape(blob(0, 0, 26, 14, seed=i, amp=0.1), LIME, 3), x + 22, y - 10, g, rot=-20 + i * 25)
        tip = pts[-1]
        if 50.4 <= t < 56.6:                         # الحلقة تلتفّ حول نقنق
            wrap = rng(t, 50.4, 51.4) * (1 - rng(t, 55.6, 56.6))
            c = (tip[0] + 50, tip[1] + 80)
            ang = 340 * wrap
            if ang > 5:
                a0 = math.radians(180)
                a1 = a0 - math.radians(ang)
                pts2 = [(c[0] + 75 * math.cos(a0 + (a1 - a0) * i / 30), c[1] + 40 * math.sin(a0 + (a1 - a0) * i / 30)) for i in range(31)]
                d2 = poly(pts2)
                out += f'<path d="{d2}" fill="none" stroke="{INK}" stroke-width="22" stroke-linecap="round"/><path d="{d2}" fill="none" stroke="{BARK}" stroke-width="12" stroke-linecap="round"/>'
    # الورقة الحيّة: مظلّة فوق نقنق
    if t >= 51.6:
        u = rng(t, 51.6, 53.6)
        nq = naq_valley(t) if t < 58 else (TIP2[0] + 10, TIP2[1])
        npos = nq[0] if isinstance(nq, tuple) and isinstance(nq[0], tuple) else nq
        target = (npos[0] - 10, npos[1] - 300)
        if t >= 60.4:
            target = (NEST_N[0] + 10, NEST_N[1] - 280)
        lp = lerp((960, 500), target, u)
        leaf = shape("M-110,20 C-80,-80 80,-90 120,10 C60,-10 -40,-10 -110,20Z", LIME, 4) + line("M-100,14 Q0,-50 110,8", 2)
        out += place(leaf, lp[0], lp[1] + 6 * math.sin(t * 3), 1.0, rot=-8 * (1 - u) + 4 * math.sin(t * 2))
    # العش الجديد: يطير من الرسم إلى طرف الغصن
    if t >= 58.4:
        u = rng(t, 58.4, 60.0)
        np_ = (lerp(470, NEST_N[0], u), lerp(500, NEST_N[1], u) - 160 * math.sin(math.pi * u))
        tw = 2 + min(6, int(max(0, t - 61) * 1.5))
        door = rng(t, 68.6, 70.0) if t < 70.0 else 1.0
        dopen = rng(t, 75.0, 75.4)
        nest_k = lerp(0.8, 1.4, u)
        nst = nest_svg(nest_k, twigs=tw, door=door, door_open=dopen)
    # الريح الضاحكة
    if t < 57.0:
        for i, (x, y, s) in enumerate(((300, 400, 1.0), (1000, 300, 1.2), (480, 760, 0.8), (1250, 700, 1.0))):
            r = 120 + 40 * i
            a = t * (1.6 + i * 0.3) + i
            out += f'<g opacity="{1 - rng(t, 53, 57):.2f}">' + wind(x + r * math.cos(a), y + r * 0.5 * math.sin(a), s, rot=(t * 140 + i * 90) % 360, laugh=abs(math.sin(t * 8 + i))) + "</g>"
    # نقنق
    nq = None
    if 21.2 <= t < 58.0:
        nq = naq_valley(t)
    elif t >= 58.0:
        nq = naq_morning(t)
    in_nest_now = (60.7 <= t < 68.0) or t >= 83.2
    if t >= 58.4 and not in_nest_now:
        out += place(nst, *np_)
    if nq:
        pos, k, flip, p = nq
        b = place(draw_naqnaq(p, t), pos[0], pos[1], k, flip=flip)
        if in_nest_now and t >= 61.0:
            b = f'<clipPath id="nc2"><rect x="-2000" y="-2000" width="5000" height="{2000 + NEST_N[1] + 8}"/></clipPath><g clip-path="url(#nc2)">{b}</g>'
        out += b
    if t >= 58.4 and in_nest_now:
        out += place(nst, *np_)
    out += path_dots(t)
    # العش القديم يسقط في الهاوية ومعه نقنق (18.6–21.2) وقطعة الفحم
    if t < 24.4:
        u = t - 18.6
        nx, ny = 1000 + 60 * u, -200 + 260 * u * u
        rot = 60 * u
        g = nest_svg(1.4)
        if t < 21.2:
            g = place(draw_naqnaq(Pose(shiver=1.4, lid=0.0, pupil=0.1, beak=1.0, wingL=(-60, -150), wingR=(52, -112)), t), -10, -8, 1.5) + g
        out += place(g, nx, ny, 1.0, rot=rot)
    if 19.6 <= t < 27.8:                            # قطعة الفحم: تسقط من العش على الحافة
        u = min(1.0, (t - 19.6) / 1.4)
        cx = lerp(1060, 820, u)
        cy = lerp(60, FLOOR - 8, u * u)
        if t >= 21.0:
            cy = FLOOR - 8 - 30 * abs(math.sin((t - 21.0) * 6)) * max(0, 1 - (t - 21.0) * 1.5)
        out += shape(blob(cx, cy, 13, 9, seed=5, amp=0.12, n=7), CHAR, 2.6)
    return out


def valley_events():
    ev(18.7, "whistle_fall"); ev(19.8, "thunder"); ev(21.2, "boing"); ev(21.5, "grab")
    for x in (22.4, 23.2, 24.0):
        ev(x, "laugh")
    ev(23.0, "thunder"); ev(24.5, "slide"); ev(26.4, "land"); ev(21.0, "coal")
    ev(27.5, "pick"); ev(29.4, "look")
    for a, b, pts, name in STROKES:
        ev(a, "scratch_" + name)
        n = int((b - a) / 0.5)
        for i in range(n):
            ev(a + i * 0.5 + 0.25, "note")
    ev(33.0, "thunder"); ev(43.6, "sigh"); ev(44.0, "silence")
    ev(47.0, "twitch"); ev(47.6, "twitch"); ev(48.4, "peel"); ev(49.4, "sprout"); ev(50.4, "wrap")
    ev(52.4, "lift"); ev(55.5, "arrive"); ev(56.0, "rainstop"); ev(51.6, "leaf")
    ev(58.4, "fly_nest"); ev(60.0, "plop"); ev(60.4, "hop")
    for i in range(6):
        ev(61.3 + i * 0.63, "peck")
    ev(65.0, "content"); ev(68.6, "scratch_door"); ev(70.0, "door_done")
    for x in (70.4, 70.7, 71.0):
        ev(x, "knock")
    ev(71.6, "breeze"); ev(72.0, "wave")
    ev(73.0, "tok"); ev(73.4, "tok"); ev(73.8, "roll"); ev(74.6, "bump")
    ev(75.0, "door_open"); ev(75.2, "scratch_path")
    for i in range(8):
        ev(75.3 + i * 0.22, "dot")
    ev(75.8, "peep"); ev(76.7, "peep"); ev(77.2, "scratch_bridge"); ev(78.6, "bridge")
    for i in range(3):
        ev(79.2 + 0.6 * i, "hop_small")
    for i in range(5):
        ev(79.1 + i * 0.28, "pstep")
    ev(80.8, "scratch_nest2")
    for i in range(4):
        ev(80.9 + i * 0.45, "note")
    ev(82.6, "bridge"); ev(83.0, "plop"); ev(83.2, "hop")
    for i in range(3):
        ev(83.6 + 0.7 * i, "hop_small"); ev(84.2 + 0.7 * i, "peep")
    for i in range(6):
        ev(85.6 + i * 0.2, "peck")
    ev(75.0, "pick"); ev(86.0, "gift"); ev(86.6, "plop"); ev(86.7, "peep"); ev(87.0, "content"); ev(87.8, "night"); ev(90.0, "dawn"); ev(91.6, "peep"); ev(91.9, "peep"); ev(92.4, "wake"); ev(95.0, "final")


def breeze(t):
    """غيمة نسيم صغيرة تطرق الباب بأدب ثم تمرّ."""
    if not (70.2 <= t < 74.0):
        return ""
    door = (NEST_N[0] + 58 * 1.4, NEST_N[1] - 10)
    x = kf(t, [(70.2, door[0] - 20), (71.6, door[0] - 50), (74.0, door[0] - 500)])
    y0 = kf(t, [(70.2, door[1] - 380), (70.4, door[1] - 90), (71.6, door[1] - 90), (74.0, door[1] - 320)])
    knock = 14 * max(0.0, math.sin((t - 70.4) * math.pi / 0.3)) if 70.4 <= t < 71.3 else 0
    p = Pose(meow=0.0, lid=0.6 if t < 71.6 else 0.9, look=(0.6, 0.2))
    return place(draw_cloudcat(p, seed=7, col=CREAM), x, y0 + knock + 6 * math.sin(t * 3), 0.45)


def acorn_morning(t):
    if not (73.0 <= t < 75.0):
        return ""
    door = (NEST_N[0] + 58 * 1.4 + 20, NEST_N[1] + 6)
    if t < 73.8:                                     # تقفز على الصخرة فوق (نسمعها قبل أن نراها)
        u = (t - 73.0) / 0.8
        pos = (lerp(520, 640, u), 150 - 120 * abs(math.sin(u * math.pi * 2)))
    elif t < 74.6:
        u = rng(t, 73.8, 74.6)
        pos = (lerp(640, door[0] + 30, u), lerp(160, door[1] - 10, u))
    else:                                            # ترتدّ عن الباب وتتدحرج إلى قدميه
        u = rng(t, 74.6, 74.95)
        bp = (NEST_N[0] + 246, NEST_N[1] + 4)
        pos = (lerp(door[0] + 30, bp[0] - 50, u), lerp(door[1] - 10, bp[1] - 14, u) - 30 * math.sin(math.pi * u))
    return place(draw_acorn((t - 73) * 380), pos[0], pos[1], 1.1)


def wing0_world(t):
    """طرف الجناح الخلفي لنقنق في العالم (حيث يحمل البلّوطة)."""
    pos, k, flip, p = naq_morning(t)
    draw_naqnaq(p, t)
    e = LAST["naqnaq_wing0"]
    return (pos[0] + (-1 if flip else 1) * k * e[0], pos[1] + k * e[1])


def carried_acorn(t):
    if 75.0 <= t < 86.0:
        w = wing0_world(t)
        return place(draw_acorn(-20), w[0], w[1] + 6, 1.0)
    if t >= 86.0:                                    # هديّة للفراخ
        u = rng(t, 86.0, 86.6)
        a = wing0_world(86.0)
        b = (NEST2_C[0], NEST2_C[1] - 14)
        p = lerp(a, b, u)
        return place(draw_acorn(u * 360), p[0], p[1] - 110 * math.sin(math.pi * u), 1.0)
    return ""


# ------------------------------------------------------------------ الكاميرا
SHOTS = [
    # الغابة
    (0.0, 2.2, (905, 320, 2.6), (905, 320, 2.7)),
    (2.2, 4.4, (720, 360, 1.4), (760, 360, 1.45)),
    (4.4, 5.6, (905, 350, 3.0), (905, 350, 3.1)),
    (5.6, 7.0, (1000, 600, 1.05), (1000, 590, 1.05)),
    (7.0, 8.4, (1300, 260, 1.5), (1300, 200, 1.65)),
    (8.4, 9.4, (1290, 170, 2.3), (1290, 170, 2.5)),
    (9.4, 10.4, (960, 500, 0.9), (960, 520, 0.88)),
    (10.4, 12.4, (905, 330, 2.2), (905, 330, 2.3)),
    (12.4, 14.8, (1000, 540, 0.95), (1100, 540, 0.95)),
    (14.8, 16.2, (1135, 340, 2.4), (1135, 340, 2.5)),
    (16.2, 18.6, (1200, 520, 1.05), (1220, 600, 1.0)),
    # الوادي
    (18.6, 20.6, (760, 480, 0.82), (760, 520, 0.84)),
    (20.6, 22.4, (720, 560, 1.5), (720, 560, 1.6)),
    (22.4, 24.4, (700, 560, 1.05), (700, 560, 1.1)),
    (24.4, 26.6, (700, 700, 1.1), (700, 800, 1.15)),
    (26.6, 28.4, (780, 880, 2.4), (780, 870, 2.5)),
    (28.4, 30.6, (800, 780, 2.2), (760, 700, 1.4)),
    (30.6, 32.8, (520, 720, 1.5), (600, 700, 1.5)),
    (32.8, 34.6, None, 2.4),
    (34.6, 37.0, (700, 600, 0.95), (700, 600, 0.98)),
    (37.0, 39.0, None, 2.2),
    (39.0, 41.2, (520, 520, 1.4), (480, 520, 1.45)),
    (41.2, 43.0, None, 2.6),
    (43.0, 44.4, (700, 560, 0.9), (700, 560, 0.92)),
    (44.4, 45.8, (1060, 820, 2.4), (1060, 820, 2.5)),
    (45.8, 47.0, (700, 560, 0.86), (700, 560, 0.86)),
    (47.0, 48.4, (560, 720, 2.0), (560, 720, 2.1)),
    (48.4, 50.4, (700, 560, 0.86), (700, 560, 0.84)),
    (50.4, 52.4, (1010, 860, 1.6), (1010, 820, 1.55)),
    (52.4, 55.5, "track", 1.1),
    (55.5, 58.0, (760, 420, 0.82), (760, 400, 0.84)),
    # الصباح
    (58.0, 60.4, (900, 380, 1.0), (900, 360, 1.05)),
    (60.4, 62.6, (840, 160, 2.4), (840, 160, 2.5)),
    (62.6, 65.0, (900, 220, 1.5), (900, 220, 1.55)),
    (65.0, 68.0, (1100, 340, 0.9), (1100, 340, 0.92)),
    (68.0, 70.2, (960, 170, 2.3), (960, 170, 2.4)),
    (70.2, 71.0, (990, 140, 2.8), (990, 140, 2.9)),
    (71.0, 73.0, (900, 180, 1.6), (880, 180, 1.6)),
    (73.0, 73.8, (1090, 140, 2.6), (1090, 140, 2.7)),
    (73.8, 75.2, (900, 220, 1.25), (930, 220, 1.25)),
    (75.2, 76.6, (1130, 190, 1.4), (1200, 190, 1.4)),
    (76.6, 77.4, (1610, 250, 1.9), (1610, 250, 2.0)),
    (77.4, 78.6, (1380, 250, 1.3), (1390, 250, 1.3)),
    (78.6, 79.4, (1400, 250, 1.3), (1380, 250, 1.3)),
    (79.4, 80.8, (1240, 240, 1.15), (1220, 240, 1.15)),
    (80.8, 82.6, (1050, 180, 1.6), (1060, 180, 1.65)),
    (82.6, 84.2, (1080, 240, 1.15), (1060, 240, 1.15)),
    (84.2, 85.8, (1070, 180, 2.0), (1070, 180, 2.1)),
    (85.8, 87.4, (960, 180, 1.6), (980, 180, 1.65)),
    (87.4, 88.6, (980, 300, 1.0), (980, 300, 1.02)),
    (88.6, 90.6, (960, 180, 1.8), (960, 180, 1.85)),
    (90.6, 93.0, (980, 320, 0.95), (980, 300, 0.98)),
    (93.0, 94.6, (1070, 170, 2.4), (1070, 170, 2.5)),
    (94.6, 96.0, "face", 2.6),
]


def camera(t, bird):
    for t0, t1, a, b in SHOTS:
        if t0 <= t < t1:
            if a is None or a in ("track", "face"):
                if bird is None:
                    return (960, 540, 1.0)
                pos, k = bird
                face = (pos[0] + 10 * k, pos[1] - 110 * k)
                if a == "track":
                    return (face[0] - 100, face[1] + 120, b)
                return (face[0], face[1], b)
            u = (t - t0) / (t1 - t0)
            return lerp(a, b, sm(u) if t1 - t0 > 2.5 else u)
    return SHOTS[-1][2]


def overlays(t):
    out = ""
    rain = rng(t, 9.6, 10.4) * (1 - rng(t, 54.0, 57.0))
    if rain > 0:
        r = random.Random(int(t * 30) % 7)
        for i in range(int(70 * rain)):
            x = r.randint(-100, W)
            y = (r.randint(0, H) + t * 1400) % (H + 200) - 100
            out += f'<line x1="{x}" y1="{y:.0f}" x2="{x - 18}" y2="{y + 60:.0f}" stroke="{CREAM}" stroke-width="2.4" opacity="0.45"/>'
    for ft in (9.6, 13.0, 19.8, 23.0, 33.0):
        if ft <= t < ft + 0.22:
            out += f'<rect width="{W}" height="{H}" fill="{LIME}" opacity="{0.5 * (1 - (t - ft) / 0.22):.2f}"/>'
    # إطفاء خفيف في بداية الحلقة ونهايتها لربط الدائرة
    return out


def frame(t):
    if t < 18.6:
        world = forest(t)
        bird = (NEST0, 1.5)
    else:
        world = valley(t) + breeze(t) + acorn_morning(t) + chicks(t) + carried_acorn(t)
        nq = naq_valley(t) if 21.2 <= t < 58.0 else (naq_morning(t) if t >= 58 else None)
        bird = (nq[0], nq[1]) if nq else None
    cx, cy, z = camera(t, bird)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'<rect width="{W}" height="{H}" fill="{INK}"/><g transform="translate(960,540) scale({z:.4f}) translate({-cx:.1f},{-cy:.1f})">{world}</g>{overlays(t)}</svg>')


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
        for i in range(0, int(DUR * FPS), 3):
            frame(i / FPS)
        SK.report("نقنق (كل 0.1 ث)")
    elif mode == "--events":
        forest_events(); valley_events()
        json.dump(sorted(EVENTS), open(f"{S}/events.json", "w"))
        print(len(EVENTS))
