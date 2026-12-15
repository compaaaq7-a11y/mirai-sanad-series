"""«العشّ الذي يتنفّس» — الحلقة 1 لرصّوص وغُصين (90 ث أفقية). كل إطار SVG كامل + كاميرا تقطع كل 2–3 ث.
python3 render.py --still 1,9,30   |  --frames A B  |  --check  |  --events"""
import math, os, sys, json, subprocess, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from elements import *

FPS, DUR = 30, 90.0
S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/nafas"
NESTP = (960, 906)       # موضع العشّ
GY = 928                 # خطّ أقدام الشخصيتين (أمام العشّ قليلاً)
BK, TK = 1.2, 0.85       # مقياسا رصّوص وغُصين
TRUNK = (4700, GROUND)
GREEN = "#7FC46A"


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


# ------------------------------------------------------------------ تنفّس العشّ
def breath(t):
    if t < 14.4:
        return 0.5 - 0.5 * math.cos(2 * math.pi * t / 3.6)
    if t < 17.1:                                   # شهيق طويل جداً…
        return 1.4 * sm((t - 14.4) / 2.7)
    if t < 17.6:                                   # …وزفير عاصف
        return 1.4 * (1 - sm((t - 17.1) / 0.5))
    return 0.5 - 0.5 * math.cos(2 * math.pi * (t - 17.6) / 3.6)


INHALES = [0.0, 3.6, 7.2, 10.8, 14.4] + [17.6 + 3.6 * k for k in range(20)]


# ------------------------------------------------------------------ مشي وجري
def bird_walk(ph, amp=1.0):
    s, c = math.sin(ph), math.cos(ph)
    return dict(ankles=[(-30 + 16 * amp * s, -4 - 12 * amp * max(0, c)), (34 - 16 * amp * s, -4 - 12 * amp * max(0, -c))],
                dy=-4 * amp * abs(s))


def twig_walk(ph, amp=1.0):
    s, c = math.sin(ph), math.cos(ph)
    return dict(ankles=[(-34 + 28 * amp * s, -40 - 16 * amp * max(0, c)), (34 - 28 * amp * s, -40 - 16 * amp * max(0, -c))],
                dy=-5 * amp * abs(s))


def P(**kw):
    return Pose(**kw)


def PW(w, **kw):
    kw.update(w)
    return Pose(**kw)


def B(x, y, pose, t, flip=False, rot=0.0, k=BK):
    return (y, place(draw_bird(pose, t), x, y, k, flip, rot))


def G(x, y, pose, t, k=TK, rot=0.0):
    return (y + 0.5, place(draw_twig(pose, t), x, y, k, False, rot))


# ------------------------------------------------------------------ الخلفية الثابتة (تُحسب مرة واحدة)
def _pines():
    r = random.Random(11)
    back, front = "", ""
    x = -1500
    i = 0
    while x < 6200:
        back += pine(x + r.randint(-30, 30), 760, r.randint(380, 520), PINE, i)
        x += 128
        i += 1
    for j in range(64):
        fx = -1500 + j * 120 + r.randint(-40, 40)
        if 700 < fx < 1250 or 4400 < fx < 5000:          # فسحة حول العشّ والجذع
            continue
        front += pine(fx, 884, r.randint(300, 420), PINE2, 50 + j)
    return back, front


PINE_BACK, PINE_FRONT = _pines()
_r = random.Random(4)
STARS = "".join(f'<circle cx="{_r.randint(0, W)}" cy="{_r.randint(0, 560)}" r="{_r.choice((1.4, 2, 2.6))}" fill="{CREAM}" opacity="{_r.uniform(.25, .7):.2f}"/>' for _ in range(90))
SOIL_TEX = "".join(line(f"M{_r.randint(-1500, 6200)},{_r.randint(960, 2500)} q{_r.randint(-30, 30)},{_r.randint(20, 60)} {_r.randint(-20, 20)},{_r.randint(60, 140)}", 2, SOIL_D) for _ in range(260))
PEBBLES = "".join(shape(blob(_r.randint(-1500, 6200), _r.randint(980, 2500), _r.randint(8, 22), _r.randint(6, 14), seed=i, amp=.1, n=8), "#4A3B5A", 2) for i in range(120))
GROUND_PATH = shape(f"M-1600,{GROUND - 20} Q-600,{GROUND - 44} 400,{GROUND - 22} T2400,{GROUND - 20} T4400,{GROUND - 24} T6400,{GROUND - 20} L6400,2700 L-1600,2700Z", SOIL, 4)
FLIES = [(_r.randint(-600, 5600), _r.randint(420, 840), _r.uniform(0, 6)) for _ in range(34)]


def sky(t):
    """طبقة الشاشة: سماء ونجوم وقمر تحجبه غيمة حتى 8 ث."""
    return f'<rect width="{W}" height="{H}" fill="{SKY}"/><rect y="420" width="{W}" height="660" fill="{SKY2}" opacity="0.6"/>' + STARS


def moon(t):
    mx, my = 1500, 110
    glow = 0.12 + 0.22 * rng(t, 8.0, 8.6) * (1 - 0.6 * rng(t, 10.5, 13))
    b = ""
    b += f'<circle cx="{mx}" cy="{my}" r="{110 + 40 * glow:.0f}" fill="{CREAM}" opacity="{glow:.2f}"/>'
    b += shape(blob(mx, my, 66, 66, seed=3, amp=.02), "#F3E6C4", 3)
    b += f'<circle cx="{mx - 18}" cy="{my + 10}" r="12" fill="#E2D2AA"/><circle cx="{mx + 20}" cy="{my - 18}" r="7" fill="#E2D2AA"/>'
    cx = mx + 10 - 520 * rng(t, 7.9, 8.7)          # الغيمة تنزاح فيظهر الظلّ
    b += shape(blob(cx, my + 14, 150, 62, seed=8, amp=.12, n=12), "#3A4670", 3)
    b += shape(blob(cx + 90, my - 20, 90, 46, seed=9, amp=.12, n=11), "#3A4670", 3)
    return b


def world_bg(t):
    b = moon(t) + PINE_BACK
    b += f'<rect x="-1600" y="640" width="8000" height="60" fill="{MIST}" opacity="0.10"/>'
    # أشجار «تتحرّك» على اليسار (شيء يقترب) 62–68
    b += PINE_FRONT
    mv = rng(t, 62.3, 67.5)
    if 61.5 < t < 68.5:
        for i, (x0, h) in enumerate(((-900, 560), (-640, 500), (-380, 600), (-1150, 520))):
            lean = 7 * math.sin(t * 2.4 + i) * mv
            hop = -12 * abs(math.sin(t * 3 + i)) * mv
            b += f'<g transform="translate({x0 + 380 * mv:.0f},{hop:.0f}) rotate({lean:.1f} 0 900)">' + pine(0, 904, h, "#070B1A", 80 + i) + "</g>"
            b += f'<ellipse cx="{x0 + 380 * mv:.0f}" cy="914" rx="90" ry="12" fill="#070B1A" opacity="0.6"/>'
    b += GROUND_PATH + SOIL_TEX + PEBBLES
    for i in range(4):
        y = GROUND - 30 + i * 18 + 6 * math.sin(t + i)
        for xo in (-1200, 600, 2400, 4200):
            b += f'<ellipse cx="{(xo + i * 520 + t * 30) % 7000 - 1300:.0f}" cy="{y:.0f}" rx="420" ry="26" fill="{MIST}" opacity="0.12"/>'
    for (fx, fy, ph) in FLIES:
        x = fx + 24 * math.sin(t * 0.7 + ph)
        y = fy + 16 * math.cos(t * 0.9 + ph * 2)
        a = 0.5 + 0.5 * math.sin(t * 2.3 + ph * 3)
        b += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="11" fill="{LIME}" opacity="{0.18 * a:.2f}"/><circle cx="{x:.0f}" cy="{y:.0f}" r="3.4" fill="{LIME}" opacity="{0.4 + 0.6 * a:.2f}"/>'
    return b


# ------------------------------------------------------------------ آثار الأقدام
def _print_path():
    pts = []
    cx, cy, rx, ry = 960, 958, 760, 82
    n = 32
    for i in range(n):
        th = math.radians(-270 * i / (n - 1))
        pts.append((cx + rx * math.cos(th), cy + ry * math.sin(th)))
    for i in range(1, 5):                                  # ثم إلى ما بين قدميهما
        pts.append(lerp((960, 1040), (965, 948), i / 4))
    out = []
    for i, p in enumerate(pts):
        q = pts[i + 1] if i + 1 < len(pts) else (p[0] + (p[0] - pts[i - 1][0]), p[1] + (p[1] - pts[i - 1][1]))
        a = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
        side = 9 if i % 2 else -9
        na = math.radians(a + 90)
        out.append((p[0] + side * math.cos(na), p[1] + side * math.sin(na), a))
    return out


PRINTS = _print_path()
PRINT_T = [24.5 + i * (37.0 - 24.5) / (len(PRINTS) - 1) for i in range(len(PRINTS))]


def prints(t):
    if t < 24.5 or t > 52:
        return ""
    n = sum(1 for pt in PRINT_T if pt <= t)
    fade = 1 - rng(t, 50, 51.5)
    return f'<g opacity="{fade:.2f}">' + footprints(PRINTS[:n], 1.0) + "</g>"


# ------------------------------------------------------------------ الدائرة المرسومة 40–50
CIRC = (960, 915, 390, 84)


def circle_line(t):
    if t < 40.5 or t > 49.6:
        return ""
    cx, cy, rx, ry = CIRC
    u = rng(t, 40.5, 45.5) if t < 45.5 else 1.0
    th0 = math.pi
    pts = [(cx + rx * math.cos(th0 - 2 * math.pi * u * k / 60), cy + ry * math.sin(th0 - 2 * math.pi * u * k / 60)) for k in range(61)]
    d = "M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in pts)
    pull = rng(t, 46.2, 49.2)
    tx, ty = 700 * pull, 40 * pull
    sx = 1 - 0.75 * pull
    op = 1 - rng(t, 48.6, 49.4)
    g = line(d, 7, CREAM)
    out = f'<g opacity="{op:.2f}" transform="translate({cx + tx:.0f},{cy + ty:.0f}) scale({sx:.3f},{1 - 0.5 * pull:.3f}) translate({-cx},{-cy})">{g}</g>'
    if 0.02 < pull < 0.98:
        lx = cx + tx + rx * sx + 30
        for i in range(3):
            out += line(f"M{lx + i * 8:.0f},{cy + ty - 30 + i * 22:.0f} h{70 - i * 18}", 3, CREAM)
    return out


def circle_bird(t):
    """موضع رصّوص وهو يمشي حول العشّ راسماً (40.5–45.5)."""
    cx, cy, rx, ry = CIRC
    u = rng(t, 40.5, 45.5)
    th = math.pi - 2 * math.pi * u
    x, y = cx + (rx - 60) * math.cos(th), cy + (ry - 14) * math.sin(th) + 12
    moving_right = math.sin(th) > 0
    return x, y, not moving_right


# ------------------------------------------------------------------ تحت الأرض 50–62
def cracks(t):
    if t < 50 or t > 79:
        return ""
    u = rng(t, 50.0, 51.4)
    out = ""
    for i, (a, L) in enumerate(((-170, 420), (-20, 460), (190, 300), (10, 260), (160, 380))):
        ra = math.radians(a)
        pts = [(NESTP[0], NESTP[1] + 8)]
        for k in range(1, 6):
            d = L * u * k / 5
            pts.append((NESTP[0] + math.cos(ra) * d + (12 if k % 2 else -12), NESTP[1] + 8 + math.sin(ra) * d * 0.18 + (6 if k % 2 else -4)))
        d = "M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in pts)
        out += line(d, 9, INK) + line(d, 4, GLOW)
    return out


def underground(t):
    vis = rng(t, 50.6, 52.0) * (1 - rng(t, 63.0, 64.0))
    if vis <= 0:
        return ""
    wake = rng(t, 58.2, 59.4)
    roots = 0.15 + 0.85 * rng(t, 52.6, 59.0)
    out = (f'<defs><radialGradient id="ug"><stop offset="0" stop-color="#1E1530" stop-opacity="0.75"/>'
           f'<stop offset="1" stop-color="#1E1530" stop-opacity="0"/></radialGradient></defs>'
           f'<ellipse cx="960" cy="1420" rx="900" ry="560" fill="url(#ug)" opacity="{vis:.2f}"/>')
    out += f'<g opacity="{vis:.2f}">'
    # جذر خاص يصعد إلى السطح ويدقّ التراب بيده (سرّ آثار الأقدام)
    tap = 10 * max(0, math.sin(t * 9)) if 54.6 < t < 57.4 else 0
    grow = rng(t, 53.6, 54.8)
    p0, p1, p2 = (1120, 1330), (1330, 1210), (1290, GROUND + 26 - tap)
    pend = lerp(p0, p2, grow)
    d = f"M{p0[0]},{p0[1]} Q{p1[0]},{p1[1]} {pend[0]:.0f},{pend[1]:.0f}"
    out += line(d, 18 + 5, INK) + line(d, 18, ROOT)
    if grow > 0.95:
        for da in (-130, -90, -50):
            aa = math.radians(da)
            q = (p2[0] + math.cos(aa) * 30, p2[1] + math.sin(aa) * 30)
            out += line(f"M{p2[0]},{p2[1]:.0f} L{q[0]:.0f},{q[1]:.0f}", 12 + 5, INK) + line(f"M{p2[0]},{p2[1]:.0f} L{q[0]:.0f},{q[1]:.0f}", 12, ROOT)
    out += place(onion_creature(wake, t, roots), 960, 1480, 1.0)
    out += "</g>"
    return out


def tap_prints(t):
    """آثار تظهر فوق يد الجذر حين تدقّ (55.4، 56.4)."""
    out = ""
    for i, tt in enumerate((55.4, 56.4)):
        if tt <= t < 63:
            out += footprints([(1270 + 40 * i, GROUND + 22, -20)], 1.0)
    return out


# ------------------------------------------------------------------ العشّ
def nest_layer(t):
    """يعيد (y, svg) للعشّ + رصّوص النائم بداخله قبل 6.8 ث."""
    b = breath(t)
    k = 1.5
    if t < 74.0:
        x, y = NESTP
        out = ""
        if t < 6.9:
            rim = y - 128 * k * (1 + 0.07 * b)
            lid = 1 - rng(t, 5.0, 5.2)
            lid2 = 1 - rng(t, 6.0, 6.15)
            look = (math.sin(t * 2.6) * rng(t, 5.2, 5.6), -0.2)
            bp = P(crest=0.2 + 0.7 * rng(t, 6.1, 6.4), lid=lid, lid2=lid2, look=look, mouth="open" if t > 6.1 else "sleep",
                   brow=1 if t > 6.0 else 0, pencil=None, armR=(110, -60), armL=(-100, -120))
            crouch = 30 * rng(t, 6.45, 6.85)               # تحفّز قبل القفزة
            bird = place(draw_bird(bp, t), x - 30, rim + 118 + 8 * math.sin(t * 0.5) + crouch, BK)
            out += f'<clipPath id="rimclip"><rect x="{x - 400}" y="{rim - 600:.0f}" width="800" height="{600 + 10:.0f}"/></clipPath><g clip-path="url(#rimclip)">{bird}</g>'
        out += place(nest(b), x, y, k)
        return (y - 2, out)
    # 74+: ينهض على أوراق البصلة ويمشي خلفهما
    h = rng(t, 74.2, 75.8)
    x = kf(t, [(76.0, NESTP[0]), (84.0, 2460), (87.4, 4250)])
    legs, L = nest_legs(max(0.05, h), t * (1 + rng(t, 76, 77)), 0)
    legs = legs.replace(SEED_D, "#5E9E4C")
    return (NESTP[1] - 2, place(legs + place(nest(b), 0, -L, 1.0), x, NESTP[1], k * 0.9))


def shadow_layer(t):
    if t < 7.8 or t > 75:
        return ""
    op = rng(t, 8.2, 8.9) * (1 - 0.5 * rng(t, 10.5, 13))
    return f'<g opacity="{op:.2f}">' + place(giant_shadow(breath(t)), NESTP[0] - 120, NESTP[1] + 40, 2.1) + "</g>"


# ------------------------------------------------------------------ الشخصيتان عبر الزمن
def bird_state(t):
    """يعيد قائمة رسومات (y, svg) لرصّوص."""
    if t < 6.9:
        return []
    if t < 7.75:                                    # قفزة حقيقية: انطلاق عالٍ ← قوس ← هبوط
        u = min(1.0, (t - 6.9) / 0.7)
        x = lerp(930, 600, u)
        y = lerp(830, GY, u) - 230 * math.sin(math.pi * u)
        if u >= 1.0:                                # انضغاط عند الهبوط
            sq = 1 - rng(t, 7.6, 7.75)
            return [B(600, GY, P(crest=1.0, brow=1, mouth="open", dy=12 * sq, armL=(-120, -120), armR=(112, -58), pencil=-40,
                                 ankles=[(-40, -4), (44, -4)]), t, flip=True)]
        return [(GY + 50, place(draw_bird(P(crest=1.0, brow=1, mouth="open", armL=(-124, -186), armR=(112, -58), pencil=-40,
                                              ankles=[(-24, -26), (30, -24)], tilt=-8), t), x, y, BK, True))]
    if t < 14.0:
        look = (1, 0) if t < 10.5 else (1, -0.1)
        shock = rng(t, 8.3, 8.6)
        pose = P(crest=0.6 + 0.4 * shock, brow=1 if t > 8.3 else 0, mouth="grit" if t > 8.3 else "open", pupil=0.24 - 0.1 * shock,
                 look=look, dy=-7 * shock * (1 - rng(t, 9.2, 9.8)), armL=(-120, -150 - 30 * shock), armR=(118, -62), pencil=-40,
                 ankles=[(-30, -4 - 8 * shock * (1 - rng(t, 9.2, 9.8))), (34, -4 - 8 * shock * (1 - rng(t, 9.2, 9.8)))])
        return [B(600, GY, pose, t, flip=t < 8.1)]
    if t < 22.0:
        if t < 15.6:                                # يقترب من العشّ
            u = rng(t, 14.0, 15.6)
            w = bird_walk(t * 9, 1 - u * 0.2)
            return [B(lerp(600, 720, u), GY, P(crest=0.7, look=(1, 0), armR=(118, -62), pencil=-40, **w), t)]
        if t < 17.15:                               # يلصق أذنه بالعشّ
            lean = rng(t, 15.6, 16.2)
            return [B(720 + 20 * lean, GY, P(crest=0.6, look=(1, 0.2), lid=0.4 * lean, tilt=18 * lean, armR=(118, -62), pencil=-40,
                                            ankles=[(-30, -4), (40, -4)]), t)]
        if t < 18.3:                                # الزفير يقذفه للخلف بشقلبة
            u = rng(t, 17.15, 18.2)
            x = lerp(740, 520, u)
            y = GY - 170 * math.sin(math.pi * u)
            return [B(x, y, P(crest=0.0, brow=1, mouth="open", pupil=0.12, armL=(-120, -190), armR=(112, -58), pencil=-40,
                              ankles=[(-22, -26), (34, -22)], tilt=-18 * math.sin(math.pi * u)), t)]
        sit = 1 - rng(t, 19.4, 20.4)               # يجلس مذهولاً ثم يقف محرجاً
        return [B(520, GY, P(crest=0.15 + 0.6 * (1 - sit), brow=-1 if t > 20.2 else 1, mouth="grit", look=(1, 0.3),
                             dy=22 * sit, armR=(118, -62), pencil=-40, ankles=[(-40, -4), (44, -4)]), t)]
    if t < 40.5:
        # يقف قرب غُصين أمام العشّ (22–40)
        x = lerp(520, 690, rng(t, 22.0, 23.4))
        w = bird_walk(t * 9, 1) if t < 23.4 else {}
        crest = 0.55 + 0.45 * rng(t, 38.6, 39.0)
        look = (1, 0) if t < 32 else ((0.2, 1) if t < 37.6 else (1, -0.1))
        return [B(x, GY, P(crest=crest, brow=-1 if t < 30 else 1, mouth="grit" if t > 37 else "open", look=look,
                           pupil=0.24 - 0.1 * rng(t, 36.6, 37.2), armR=(118, -62), pencil=-40, **w), t)]
    if t < 46.0:                                    # يمشي حول العشّ راسماً
        if t < 40.5:
            pass
        x, y, flip = circle_bird(t)
        w = bird_walk(t * 9, 0.9)
        pose = P(crest=0.8, look=(1, 0.6), armR=(110, -40), pencil=62, **w)
        return [B(x, y, pose, t, flip=flip)]
    if t < 50.0:                                    # يتنحّى ويشاهد الخطّ ينزلق
        x = lerp(570, 600, rng(t, 46.0, 47.0))
        return [B(x, GY, P(crest=0.8 + 0.2 * rng(t, 46.4, 46.8), brow=1, mouth="open", look=(1, 0.4), pupil=0.15,
                           armR=(118, -62), pencil=-40, armL=(-110, -140)), t)]
    if t < 68.0:                                    # يقفز للخلف عند التشقّق ويتجمّد
        x = lerp(600, 520, rng(t, 50.2, 50.8))
        jump = math.sin(math.pi * rng(t, 50.2, 50.8)) * 60
        lookL = rng(t, 65.6, 66.2)
        look = (1 - 2 * lookL, 0.3 - 0.3 * lookL) if t < 67.2 else (1, 0)
        return [B(x, GY - jump, P(crest=1.0, brow=1, mouth="grit", look=look, pupil=0.13, armL=(-120, -170), armR=(110, -120),
                                  pencil=-40, dy=4 * math.sin(t * 30) * rng(t, 50.2, 52)), t)]
    if t < 78.4:                                    # المطاردة
        x = kf(t, [(68, 520), (70.5, 1700), (71.5, 2050), (72.6, 2080), (74, 2850), (78.4, 4180)], ease=False)
        if 71.5 <= t < 72.8:                        # يسحب غُصين من يده
            pull = math.sin(t * 20) * 4
            return [B(x + pull, GY, P(crest=1.0, brow=1, mouth="grit", look=(1, 0), tilt=-14, pencil=-130, pencil_in="L",
                                           armR=(104, -76), armL=(-110, -140), ankles=[(-40, -4), (30, -4)]), t)]
        w = bird_walk(t * 16, 0.65)
        return [B(x, GY, P(crest=1.0, brow=1, mouth="open", look=(1, 0) if not (73.6 < t < 74.6) else (-1, 0), tilt=6,
                           armL=(-110, -150 + 40 * math.sin(t * 16)), armR=(118, -62), pencil=-20, **w), t)]
    if t < 86.5:
        if t < 79.6:                                # يلهث
            return [B(4180, GY, P(crest=0.3, look=(1, 0.4), mouth="open", lid=0.4, tilt=14, dy=6 * abs(math.sin(t * 9)),
                                  armR=(110, -50), pencil=20, armL=(-100, -100)), t)]
        x = lerp(4180, 4420, rng(t, 79.8, 81.0))
        w = bird_walk(t * 9, 1) if 79.8 < t < 81 else {}
        wipe = 81.0 <= t < 82.2
        arm = (100, -90) if wipe else (118, -62)
        pen = (-30 - 22 * abs(math.sin((t - 81.0) * math.pi / 0.5))) if wipe else -40
        shock = rng(t, 83.4, 83.7)
        return [B(x, GY, P(crest=0.6 + 0.4 * shock, brow=1 if shock > 0 else 0, mouth="open", look=(1, -0.5 * (1 - shock) - 0.4 * shock),
                           pupil=0.24 - 0.11 * shock, armR=arm, pencil=pen, armL=(-110, -150 - 40 * shock), **w), t)]
    # 86.5+: يلتفت ببطء نحو الكاميرا
    turn = rng(t, 86.6, 88.0)
    return [B(4420, GY, P(crest=1.0, brow=1, mouth="grit", look=(1 - turn, -0.3 + 0.3 * turn), pupil=0.13, armR=(118, -62),
                          pencil=-40, armL=(-110, -190)), t)]


def twig_state(t):
    if t < 10.0:
        return []
    if t < 22.0:
        if t < 13.6:                                # يصل ماشياً من اليمين
            u = rng(t, 10.0, 13.6)
            w = twig_walk(t * 7, 1)
            return [G(lerp(2250, 1330, (t - 10) / 3.6), GY, P(leaves=0.7, look=(-1, 0), armL=(-84, -190 + 30 * math.sin(t * 7)),
                                                        armR=(84, -190 - 30 * math.sin(t * 7)), **w), t)]
        if t < 18.4:
            look = (-1, 0.2) if t < 17 else (-1, 0.4)
            return [G(1330, GY, P(leaves=0.6, look=look, armL=(-70, -170), armR=(70, -170)), t)]
        laugh = 1 - rng(t, 20.8, 21.4)               # يضحك بأوراق ترتجف
        return [G(1330, GY, P(leaves=0.75 + 0.25 * math.sin(t * 34) * laugh, lid=0.55 * laugh, look=(-1, 0.1),
                              dy=-8 * abs(math.sin(t * 16)) * laugh, armL=(-60, -150 - 20 * laugh), armR=(70, -140)), t)]
    if t < 40.5:
        x = lerp(1330, 1250, rng(t, 22.0, 23.0))
        if t < 24.0:                                # يرسم دوائر فوق رأسه
            a = t * 6
            arms = dict(armL=(-46 + 20 * math.cos(a), -300 + 20 * math.sin(a)), armR=(46 + 20 * math.cos(a + 3), -300 + 20 * math.sin(a + 3)))
        elif t < 26.6:                              # يرسم غيمة في الهواء
            a = (t - 24) * 7
            arms = dict(armL=(-60, -170), armR=(70 + 22 * math.cos(a), -262 + 22 * math.sin(a)))
        elif t < 28.4:                              # يشير إلى رصّوص ثم يهزّ كتفيه
            arms = dict(armL=(-108, -228), armR=(70, -170))
        elif t < 32:
            sh = abs(math.sin((t - 28.4) * 5)) * (1 - rng(t, 30.5, 31))
            arms = dict(armL=(-70, -230 - 30 * sh), armR=(70, -230 - 30 * sh))
        else:
            arms = dict(armL=(-60, -160), armR=(60, -160))
        leaves = 0.85 if t < 37.6 else 0.85 - 0.85 * rng(t, 37.6, 38.3)
        look = (-1, 0) if t < 32 else ((-0.2, 1) if t < 37.6 else (-1, 0.2))
        return [G(x, GY, P(leaves=leaves, look=look, lid=0.3 if t < 32 else 0.0, pupil=0.3 - 0.12 * rng(t, 36.6, 37.2), **arms), t)]
    if t < 50.0:
        x = lerp(1250, 1560, rng(t, 40.5, 41.6))
        w = twig_walk(t * 7, 1) if 40.5 < t < 41.6 else {}
        point = rng(t, 46.4, 46.8)
        return [G(x, GY, P(leaves=0.2, look=(-1, 0.5) if t < 46.4 else (1, 0.5), armR=(60 + 60 * point, -170 - 60 * point),
                           armL=(-60, -170), **w), t)]
    if t < 68.0:
        x = lerp(1560, 1450, rng(t, 50.2, 50.8))
        lookL = rng(t, 65.6, 66.2)
        look = (-lookL, 0.3 - 0.3 * lookL) if t < 67.2 else (-1, 0)
        return [G(x, GY, P(leaves=0.0, look=look, pupil=0.18, armL=(-80, -280), armR=(80, -280),
                           dy=3 * math.sin(t * 34) * rng(t, 50.2, 52)), t)]
    if t < 78.6:
        stuck = 70.5 <= t < 72.6
        if stuck:                                   # الحذاء الأخضر عالق
            pullk = math.sin(t * 14)
            return [G(2300 + 14 * pullk, GY, P(leaves=0.0, look=(-1, 0) if t > 71.3 else (1, 0.6), tilt=16 + 6 * pullk,
                                               ankles=[(-50, -40), (40 - 14 * pullk, -40)], armL=(-92, -168), armR=(90, -280)), t)]
        x = kf(t, [(68, 1450), (70.5, 2300), (72.6, 2300), (73.0, 2460), (74, 2950), (78.6, 4560)], ease=False)
        hop = 70 * math.sin(math.pi * rng(t, 72.6, 73.2)) if 72.6 <= t < 73.2 else 0
        w = twig_walk(t * 12, 1.2)
        return [G(x, GY - hop, P(leaves=0.0, look=(1, 0) if not (73.6 < t < 74.6) else (-1, 0), tilt=8,
                                 armL=(-80, -210 + 40 * math.sin(t * 12)), armR=(80, -210 - 40 * math.sin(t * 12)), **w), t)]
    if t < 86.5:
        x = 4560 if t < 79.6 else lerp(4560, 4050, rng(t, 79.6, 80.8))
        w = twig_walk(t * 7, 1) if 79.6 < t < 80.8 else {}
        shock = rng(t, 83.6, 84.0)
        return [G(x, GY, PW(w, leaves=0.3 - 0.3 * shock, look=(1, -0.4), lid=0.4 if t < 79.6 else 0.0, pupil=0.3 - 0.12 * shock,
                            dy=5 * abs(math.sin(t * 9)) if t < 79.6 else 0, tilt=12 if t < 79.6 else 0,
                            armL=(-70, -160), armR=(70, -160 - 80 * shock)), t)]
    turn = rng(t, 87.0, 88.2)
    return [G(4050, GY, P(leaves=0.0, look=(1 - turn, -0.4 + 0.4 * turn), pupil=0.18, armL=(-70, -160), armR=(70, -160)), t)]


def trunk_layer(t):
    if t < 72:
        return ""
    moss = 1 - rng(t, 82.0, 83.6)
    tm = rng(t, 85.3, 86.4)
    out = place(carving(1.0, tm), TRUNK[0], TRUNK[1] - 330, 1.0)
    if moss > 0:
        r = random.Random(7)
        for i in range(9):
            mx = TRUNK[0] - 110 + (i % 3) * 110
            my = TRUNK[1] - 330 - 260 + (i // 3) * 150
            gone = rng(t, 82.0 + (8 - i) * 0.12, 82.6 + (8 - i) * 0.12)
            if gone < 1:
                out += f'<g opacity="{1 - gone:.2f}" transform="translate(0,{420 * gone * gone:.0f}) rotate({30 * gone * (1 if i % 2 else -1):.0f} {mx} {my})">' + shape(blob(mx, my, 90, 80, seed=i, amp=.15, n=10), "#4F7A4A", 3) + "".join(
                    f'<circle cx="{mx + r.randint(-50, 50)}" cy="{my + r.randint(-40, 40)}" r="{r.randint(6, 12)}" fill="#6E9A5E"/>' for _ in range(4)) + "</g>"
    if tm > 0:
        out += f'<circle cx="{TRUNK[0]}" cy="{TRUNK[1] - 330 + 120}" r="{140 * tm:.0f}" fill="{GLOW}" opacity="{0.15 * (1 - abs(tm - 0.5) * 2) + 0.03:.2f}"/>'
    return out


# ------------------------------------------------------------------ الكاميرا
SHOTS = [
    (0, 2.0, (960, 780, 1.5), (960, 760, 1.65)),
    (2.0, 5.0, (930, 700, 2.5), (930, 700, 2.6)),
    (5.0, 6.9, (930, 690, 2.9), (930, 690, 2.9)),
    (6.9, 8.0, (800, 690, 1.1), (780, 700, 1.1)),
    (8.0, 10.0, (960, 720, 0.78), (960, 730, 0.74)),
    (10.0, 12.2, (1720, 680, 1.3), (1400, 680, 1.3)),
    (12.2, 14.0, (980, 720, 1.0), (980, 720, 1.0)),
    (14.0, 16.6, (790, 720, 1.9), (820, 720, 2.1)),
    (16.6, 19.0, (700, 740, 1.35), (680, 740, 1.3)),
    (19.0, 20.6, (1240, 640, 1.9), (1240, 640, 2.0)),
    (20.6, 22.0, (900, 740, 1.05), (900, 740, 1.05)),
    (22.0, 24.6, (1180, 660, 1.7), (1180, 660, 1.75)),
    (24.6, 27.4, (960, 780, 0.85), (960, 780, 0.85)),
    (27.4, 30.0, (1120, 650, 1.6), (1120, 650, 1.6)),
    (30.0, 32.0, (1500, 900, 1.6), (1300, 920, 1.6)),
    (32.0, 35.0, (960, 800, 0.9), (960, 800, 0.95)),
    (35.0, 37.4, (965, 900, 2.2), (965, 905, 2.4)),
    (37.4, 38.6, (1160, 680, 2.2), (1160, 680, 2.2)),
    (38.6, 40.5, (760, 700, 2.0), (760, 700, 2.0)),
    (40.5, 43.0, (960, 820, 1.05), (960, 820, 1.05)),
    (43.0, 45.6, "track", 1.6),
    (45.6, 46.4, (960, 800, 0.95), (960, 800, 0.95)),
    (46.4, 49.0, (1050, 880, 1.15), (1500, 900, 1.15)),
    (49.0, 50.0, (1080, 740, 1.15), (1080, 740, 1.15)),
    (50.0, 51.6, (960, 790, 0.95), (960, 800, 0.9)),
    (51.6, 54.4, (960, 820, 0.9), (960, 1340, 0.74)),
    (54.4, 57.2, (1180, 1110, 1.05), (1200, 1110, 1.05)),
    (57.2, 58.2, (960, 1360, 1.25), (960, 1360, 1.3)),
    (58.2, 60.2, (960, 1330, 1.5), (960, 1320, 1.7)),
    (60.2, 62.2, (960, 1310, 2.4), (960, 1310, 2.6)),
    (62.2, 65.6, (-180, 640, 1.0), (-60, 640, 1.0)),
    (65.6, 68.0, (960, 760, 1.0), (980, 760, 1.0)),
    (68.0, 70.5, "run", 0.95),
    (70.5, 73.4, (2250, 720, 1.4), (2300, 720, 1.4)),
    (73.4, 74.2, "run", 1.0),
    (74.2, 76.6, (1000, 640, 0.85), (1100, 640, 0.85)),
    (76.6, 78.6, (2500, 700, 0.6), (2700, 700, 0.6)),
    (78.6, 81.0, (4350, 720, 1.3), (4400, 720, 1.3)),
    (81.0, 83.4, (4620, 560, 1.45), (4640, 560, 1.45)),
    (83.4, 84.6, (4700, 440, 2.1), (4700, 440, 2.2)),
    (84.6, 85.3, (4300, 620, 1.7), (4300, 620, 1.7)),
    (85.3, 86.6, (4700, 640, 1.8), (4700, 660, 1.9)),
    (86.6, 90.0, (4380, 720, 1.25), (4380, 700, 1.35)),
]


def camera(t, track):
    for t0, t1, a, b in SHOTS:
        if t0 <= t < t1:
            if a in ("track", "run"):
                x, y = track
                return (x, 740 if a == "run" else y - 150, b)
            u = (t - t0) / (t1 - t0)
            return lerp(a, b, sm(u) if t1 - t0 > 2.5 else u)
    return SHOTS[-1][3]


def shake(t):
    s = rng(t, 50.0, 50.3) * (1 - rng(t, 51.4, 52.6)) * 10 + (rng(t, 58.2, 58.5) * (1 - rng(t, 59.0, 59.8))) * 8
    return (s * math.sin(t * 61), s * math.cos(t * 47))


def overlays(t):
    out = ""
    a = 1 - rng(t, 0.0, 1.4)
    if t >= 88.2:                                   # ظلّ العشّ يزحف عليهما ← سواد
        u = rng(t, 88.2, 89.4)
        out += f'<path d="M{-200 + 2400 * u:.0f},0 C{-60 + 2400 * u:.0f},300 {-260 + 2400 * u:.0f},700 {-100 + 2400 * u:.0f},1080 L-400,1080 L-400,0Z" fill="#05070F" opacity="0.97"/>'
        a = max(a, rng(t, 89.3, 89.7))
    if a > 0:
        out += f'<rect width="{W}" height="{H}" fill="#000" opacity="{a:.3f}"/>'
    return out


def frame(t):
    items = []
    items += bird_state(t) + twig_state(t)
    nl = nest_layer(t)
    # رصّوص خلف العشّ حين يمشي في النصف الخلفي من الدائرة
    world = world_bg(t) + underground(t) + shadow_layer(t) + prints(t) + tap_prints(t) + cracks(t) + circle_line(t) + trunk_layer(t)
    items.append(nl)
    items.sort(key=lambda it: it[0])
    world += "".join(s for _, s in items)
    bx = None
    if 43 <= t < 45.6:
        x, y, _ = circle_bird(t)
        bx = (x, y)
    elif 68 <= t < 78.6:
        bx = ((kf(t, [(68, 520), (70.5, 1700), (71.5, 2050), (72.6, 2080), (74, 2850), (78.4, 4180)], ease=False)
               + kf(t, [(68, 1450), (70.5, 2300), (72.6, 2300), (73.0, 2460), (74, 2950), (78.6, 4560)], ease=False)) / 2, 0)
    cx, cy, z = camera(t, bx)
    sx, sy = shake(t)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{sky(t)}'
            f'<g transform="translate({960 + sx:.1f},{540 + sy:.1f}) scale({z:.4f}) translate({-cx:.1f},{-cy:.1f})">{world}</g>{overlays(t)}</svg>')


EVENTS = sorted([(round(x, 3), "inhale") for x in INHALES if x < 88] + [
    (0.0, "crickets"), (5.0, "eye1"), (6.0, "eye2"), (6.5, "crouch"), (6.9, "jump"), (7.6, "land"), (8.3, "reveal"), (10.0, "steps_g"),
    (15.6, "lean"), (17.1, "exhale"), (17.6, "tumble_land"), (19.2, "laugh"), (20.4, "huff"), (22.2, "gesture"), (24.0, "gesture"),
    (26.6, "point"), (28.4, "shrug")] + [(round(x, 3), "print") for x in PRINT_T] + [
    (37.2, "tik"), (37.6, "droop"), (38.8, "crest_up"), (40.5, "scribble"), (45.6, "done"), (46.2, "pull"), (48.6, "gone"),
    (50.0, "crack"), (51.6, "descend"), (52.6, "grow"), (54.0, "root_up"), (55.4, "tap"), (56.4, "tap"), (57.6, "pulse"),
    (58.2, "eye_open"), (60.4, "look"), (62.2, "approach"), (63.4, "owl"), (65.6, "turn"), (67.2, "glance"), (68.0, "run"),
    (70.5, "stuck"), (71.5, "grab"), (72.6, "pop"), (73.6, "look_back"), (74.2, "rise"), (76.0, "nest_walk"), (78.6, "pant"),
    (81.0, "knock"), (81.5, "knock"), (82.0, "moss_fall"), (83.4, "reveal2"), (85.3, "tomorrow"), (86.6, "turn_cam"), (88.2, "final_inhale"), (89.4, "black")])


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
        SK.report("العشّ الذي يتنفّس (كل 0.1 ث)")
    elif mode == "--events":
        json.dump(EVENTS, open(f"{S}/events.json", "w"))
        print(len(EVENTS))
