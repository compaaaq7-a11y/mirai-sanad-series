"""«مصنع القمر» — تحريك 60 ث: كل إطار SVG كامل (خلفية + قطط بهيكل عظمي + كرات + كاميرا)."""
import math, os, sys, json, subprocess
from bg import *

FPS, DUR = 30, 60.0
S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/icecats"
BZ, FS, HL = (690, 905, 1.15), (1060, 905, 1.15), (1400, 905, 1.15)
AL_HOME = (1780, 755)
AS = 1.7
SPOUT = (722, 640)
BALL_R = 34
COLS = (PINK, LIME, CREAM)
EVENTS = []                                    # (زمن، نوع) — للمؤثرات والنغمات المرافقة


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


def arc(p0, p1, u, h):
    x, y = lerp(p0, p1, u)
    return (x, y - 4 * h * u * (1 - u))


def loc(w, base):
    return ((w[0] - base[0]) / base[2], (w[1] - base[1]) / base[2])


def place(svgtxt, x, y, s=1.0, flip=False):
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({-s if flip else s},{s})">{svgtxt}</g>'


def beat(t, amp=1.0):                          # نبضة على الإيقاع (120 ن/د = نصف ثانية)
    return amp * abs(math.sin(math.pi * t * 2))


def blink(t, off=0.0):
    u = (t + off) % 3.7
    return 1.0 if u < 0.12 else None


def ball_svg(p, col, sprinkled=False, seed=0):
    out = shape(blob(p[0], p[1], BALL_R, BALL_R * 0.8, seed=seed + 50, amp=0.08, n=9), col, 3.5)
    out += f'<ellipse cx="{p[0]-12:.1f}" cy="{p[1]-10:.1f}" rx="8" ry="5" fill="{CREAM if col != CREAM else LIME}" opacity="0.8"/>'
    if sprinkled:
        for k in range(5):
            a = k * 1.3 + seed
            out += f'<rect x="{p[0]+math.cos(a)*16:.1f}" y="{p[1]+math.sin(a)*10-6:.1f}" width="10" height="3.5" rx="1.7" fill="{(INK, PINK, LIME)[k%3] if col != PINK else INK}" transform="rotate({k*41+seed*13} {p[0]+math.cos(a)*16+5:.1f} {p[1]+math.sin(a)*10-4:.1f})"/>'
    return out


# ------------------------------------------------------------------ الكرات: من الفوّهة إلى المغرفة إلى الحزام أو رأس فستق إلى البرج
CATCH, FLING, REST = (830, 760), (840, 620), (840, 840)
LAND = (900, CONV_Y - 4 - BALL_R + 4)
CONV_V = 270.0
BUMPS = [(1010, 360), (1130, 320), (1250, 370)]


def tower_world(k, sway=0.0, al=AL_HOME):
    return (al[0] - (34 + tower_off(k, sway)) * AS, al[1] + (-72 - 26 * k) * AS)


def build_balls():
    balls = []
    for i in range(10):                                      # المرحلة الأولى: كرة كل ثانيتين إيقاعيتين
        balls.append(dict(e=14.0 + i * 1.0, P=1.0, wild=False))
    for j in range(11):                                      # الجنون: كل نصف ثانية، تطير إلى رأس فستق
        balls.append(dict(e=26.0 + j * 0.5, P=0.5, wild=True, j=j))
    for i, b in enumerate(balls):
        b["col"] = COLS[i % 3]
        b["seed"] = i
        b["catch"] = b["e"] + 0.2 * b["P"]
        b["rel"] = b["e"] + 0.45 * b["P"]
        if b["wild"]:
            b["bump"] = b["rel"] + 0.35
            b["arr"] = b["bump"] + 0.5
        else:
            b["land"] = b["rel"] + 0.35
            b["pass"] = b["land"] + (HL[0] - LAND[0]) / CONV_V
            b["end"] = b["land"] + (CONV_X1 - LAND[0]) / CONV_V
            b["arr"] = b["end"] + 0.4
    for k, b in enumerate(sorted(balls, key=lambda b: b["arr"])):
        b["k"] = k
    for b in balls:
        EVENTS.append((b["e"], "pop"))
        EVENTS.append((b["rel"], "fling"))
        EVENTS.append((b["arr"], "stack"))
        if b["wild"]:
            EVENTS.append((b["bump"], "bonk"))
        else:
            EVENTS.append((b["land"], "plop"))
            EVENTS.append((b["pass"] - 0.1, "sprinkle"))
    return balls


BALLS = build_balls()
STACK = sorted(BALLS, key=lambda b: b["k"])


def tower_list(t):
    return [b["col"] for b in STACK if b["arr"] <= t]


def booza_hand_world(t):
    """هدف كفّ بوزة الطويلة في العالم، مع الكرة التي في المغرفة (إن وُجدت)."""
    for b in BALLS:
        P = b["P"]
        u = (t - b["e"]) / P
        if -0.35 <= u < 1.0:
            if u < 0.25:
                return CATCH, (b if u >= 0.2 else None)
            if u < 0.45:
                return lerp(CATCH, FLING, sm((u - 0.25) / 0.2)), b
            return lerp(FLING, CATCH, sm((u - 0.45) / 0.3)), None
    return None, None


def ball_positions(t, sway, al):
    out = []
    for b in BALLS:
        if t < b["e"] or b["arr"] <= t:
            continue
        cup = (lambda w: (w[0], w[1] - 24 * BZ[2]))
        if t < b["catch"]:
            p = arc(SPOUT, cup(CATCH), (t - b["e"]) / (b["catch"] - b["e"]), 30)
        elif t < b["rel"]:
            continue                                          # في المغرفة (تُرسم مع بوزة)
        else:
            r0 = cup(FLING)
            tgt = tower_world(b["k"], sway, al)
            tgt = (tgt[0], tgt[1])
            if b["wild"]:
                bp = BUMPS[b["j"] % 3]
                if t < b["bump"]:
                    p = arc(r0, bp, (t - b["rel"]) / 0.35, 120)
                else:
                    p = arc(bp, tgt, (t - b["bump"]) / 0.5, 160)
            else:
                if t < b["land"]:
                    p = arc(r0, LAND, (t - b["rel"]) / 0.35, 90)
                elif t < b["end"]:
                    p = (LAND[0] + (t - b["land"]) * CONV_V, LAND[1])
                else:
                    p = arc((CONV_X1, LAND[1]), tgt, (t - b["end"]) / 0.4, 110)
        spr = (not b["wild"]) and t > b.get("pass", 99)
        out.append(ball_svg(p, b["col"], spr, b["seed"]))
    return "".join(out)


# ------------------------------------------------------------------ حالة العالم
def sway_at(t):
    if 38.0 <= t < 42.6:
        a = kf(t, [(38.0, 0.0), (40.6, 1.0), (41.4, 0.9), (42.6, 0.0)])
        return a * math.sin(2 * math.pi * 1.1 * (t - 38.0))
    if 48.6 <= t < 52.5:
        return 0.35 * math.sin(2 * math.pi * 1.4 * t)
    return 0.0


def alien_state(t):
    """(الموضع، مرئي) للزبون الأول، ثم الثاني."""
    hops1 = [(48.6, AL_HOME), (49.2, (1960, 905)), (49.8, (2160, 905)), (50.4, (2360, 905)), (51.0, (2560, 905)), (51.6, (2800, 905))]
    hops2 = [(52.0, (2500, 905)), (52.6, (2240, 905)), (53.2, (1960, 905)), (53.8, AL_HOME)]
    def hop(keys, t):
        for (t0, p0), (t1, p1) in zip(keys, keys[1:]):
            if t0 <= t < t1:
                u = (t - t0) / (t1 - t0)
                return arc(p0, p1, u, 70)
        return keys[-1][1] if t >= keys[-1][0] else keys[0][1]
    if t < 48.6:
        return hop(hops1, t), 1
    if t < 51.8:
        return hop(hops1, t), 1
    if t >= 52.0:
        return hop(hops2, t), 2
    return None, 0


for tt in (48.6, 49.2, 49.8, 50.4, 51.0, 52.6, 53.2, 53.8):
    EVENTS.append((tt + 0.02, "hop"))


def machine_state(t):
    lid = 0.5
    if blink(t, 1.3):
        lid = 1.0
    if 11.8 <= t < 14.0 or 26.0 <= t < 32.0:
        lid = 0.04
    sh = (0, 0)
    if 12.4 <= t < 13.8:
        sh = (6 * math.sin(t * 70), 3 * math.sin(t * 53))
    elif 26.0 <= t < 32.0:
        sh = (4 * math.sin(t * 80), 2 * math.sin(t * 61))
    for b in BALLS:
        if 0 <= t - b["e"] < 0.12:
            sh = (sh[0], sh[1] - 6)
    if 5.0 <= t < 5.25 or 5.8 <= t < 6.05:
        sh = (10 * math.sin(t * 90), 0)
    return lid, sh


def moon_state(t):
    """القمر يتدحرج دائراً عبر السماء ويتباطأ حتى يقف أمام المصنع (7.2 ث)، ويرحل دائراً في النهاية."""
    path = [(0.0, (120, 170)), (2.2, (560, 100)), (4.4, (980, 120)), (6.6, (1340, 215)), (7.2, MOON_STOP)]
    if t < 7.2:
        c = kf(t, path, ease=False)
        u = t / 7.2
        spin = -(720 * (u - u * u / 2) * 2) % 360          # يتباطأ حتى يقف
        drip = 0.15
    elif t < 57.4:
        c = MOON_STOP
        w = t - 7.2
        spin = 6 * math.exp(-w * 2.5) * math.sin(w * 14)   # ارتجاج التوقّف
        c = (c[0] + 10 * math.exp(-w * 2.5) * math.sin(w * 11), c[1])
        drip = 0.15 + 0.85 * sm(w / 1.2)
    else:
        w = t - 57.4
        c = kf(t, [(57.4, MOON_STOP), (60.0, (2300, -300))])
        spin = 90 * w * w
        drip = max(0.15, 1 - w)
    return c, spin, drip


def work_at(t):
    if 12.4 <= t < 13.8:
        return 0.5
    if 13.8 <= t < 32.0:
        return 1.0
    if 32.0 <= t < 54.0:
        return 0.6
    return 0.0


def spin_at(t):
    """زاوية التروس: معطّلة ترتجف في البداية والنهاية، تدور مع الإنتاج وتجنّ في 26–32."""
    def rate(x):
        return 0 if x < 12.4 else (60 if x < 13.8 else (140 if x < 26 else (420 if x < 32 else (60 if x < 54 else 0))))
    a, x = 0.0, 0.0
    step = 0.1
    while x + step <= t:
        a += rate(x) * step
        x += step
    a += rate(x) * (t - x)
    if work_at(t) == 0:
        a += 4 * math.sin(t * 40)
    return a


def bubbles(t):
    out = []
    emit = [x * 0.35 - 1.5 for x in range(int(2.2 / 0.35) + 6)] + [55.0 + x * 0.35 for x in range(9)]
    for k, e in enumerate(emit):
        a = t - e
        if 0 <= a < 1.6:
            x = SPOUT[0] + 20 + a * 60 + 10 * math.sin(a * 6 + k)
            y = SPOUT[1] - 10 - a * 130
            r = 9 + (k % 3) * 5 + a * 4
            out.append(line(blob(x, y, r, r * 0.95, seed=k, amp=0.06, n=8), 2.4, INK, CREAM if k % 2 else "none"))
    if 6.2 <= t < 7.4:                                         # تجشّؤ: غيمة فارغة
        a = (t - 6.2) / 1.2
        out.append(f'<g opacity="{1 - a:.2f}">' + shape(blob(SPOUT[0] + 40 + a * 60, SPOUT[1] - 20 - a * 60, 40 + a * 30, 28 + a * 20, seed=3, amp=0.12, n=10), CREAM, 3) + "</g>")
    return "".join(out)


for tt in [x * 0.35 for x in range(7)] + [55.0 + x * 0.35 for x in range(9)]:
    EVENTS.append((tt, "bubble"))
EVENTS += [(0.1, "cough"), (55.0, "cough"), (5.0, "bong"), (5.8, "bong"), (6.2, "burp"), (8.0, "crunch"), (8.6, "gulp"),
           (10.2, "slurp"), (11.6, "plunk"), (12.4, "rumble"), (13.8, "pop"), (40.0, "stretch"), (41.0, "stretch"),
           (44.0, "stretch"), (45.6, "stretch"), (47.0, "ting"), (48.0, "snap"), (26.0, "rumble"), (45.0, "sprinkle"), (32.0, "rise"), (6.9, "moonstop"), (0.0, "moonroll"), (57.4, "moonroll")]


def sprinkles(t):
    out = []
    for b in BALLS:
        if b["wild"]:
            continue
        a = t - (b["pass"] - 0.15)
        if 0 <= a < 0.45:
            for k in range(7):
                x = HL[0] + (k - 3) * 9 + a * (k - 3) * 30
                y = 590 - a * 260 + a * a * 300
                out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="11" height="4" rx="2" fill="{COLS[k%3] if k%3 else INK}" stroke="{INK}" stroke-width="1" transform="rotate({k*50+a*400:.0f} {x+5:.1f} {y+2:.1f})"/>')
    if 45.0 <= t < 46.4:                                     # رشّة عملاقة على البرج
        a = (t - 45.0) / 1.4
        top = tower_world(len(tower_list(t)) - 1)
        for k in range(26):
            p0 = (HL[0] + 40, 905 - 274 * HL[2] - 200)
            p1 = (top[0] + ((k * 37) % 120 - 60), top[1] + (k * 53) % 600)
            x, y = arc(p0, p1, min(1, a * 1.3 + (k % 5) * 0.03), 150)
            out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="14" height="5" rx="2.5" fill="{(PINK, LIME, CREAM)[k%3]}" stroke="{INK}" stroke-width="1.2" transform="rotate({k*47+a*300:.0f} {x+7:.1f} {y+2:.1f})"/>')
    return "".join(out)


# ------------------------------------------------------------------ وضعيات القطط
TOP_CHERRY = None


def booza_pose(t, sway):
    p = Pose(look=(-0.6, 0.1), tail=t * 2.2, dy=-beat(t, 4) if 14 <= t < 38 else -2 * math.sin(t * 3))
    if blink(t, 0.4):
        p["lid"] = 1.0
    hand, ball = booza_hand_world(t)
    if 4.4 <= t < 6.6:
        hand = kf(t, [(4.4, REST), (4.75, (850, 600)), (5.0, (690, 650)), (5.4, (850, 600)), (5.8, (690, 650)), (6.0, (870, 700)), (6.3, REST)])
        p["look"] = (-1, 0)
    elif 6.6 <= t < 14.0 and hand is None:
        hand = kf(t, [(12.6, REST), (13.6, CATCH)])
        p["look"] = (0.6, -1) if t < 10.2 else ((-0.6, -0.6) if t < 12.4 else (-1, 0))
        if 8.0 <= t < 9.6:
            p.update(mouth="o", lid=0.1)
    elif hand is None:
        hand = CATCH if 14 <= t < 32 else REST
    if ball is not None:
        p["scoop_full"] = ball["col"]
    if 14 <= t < 32:
        p["look"] = (0.8, -0.2)
    if 32 <= t < 40:
        p["look"] = (0.8, -1)
    # تمديد الذراع إلى البرج
    k6 = tower_world(6, sway)
    hold = (k6[0] - BALL_R - 8, k6[1])
    if 40.0 <= t < 48.3:
        u = sm((t - 40.0) / 1.0) if t < 48.0 else 1 - sm((t - 48.0) / 0.3)
        p["arm_k"] = 1 + 5.2 * u
        hand = lerp(hand if t < 48 else REST, hold, u)
        p["long_hint"] = loc((hand[0] - 300, hand[1] - 380), BZ)
        p["look"] = (1, -0.6)
    p["long"] = loc(hand, BZ)
    # الذيل يحمل الكرزة إلى القمّة
    n = len(tower_list(t))
    top = tower_world(n, 0)
    if 45.6 <= t < 47.6:
        u = sm((t - 45.6) / 1.4) if t < 47.0 else 1 - sm((t - 47.0) / 0.6)
        base_tip = (-52 - 60, -62 - 95)
        tgt = loc((top[0], top[1] + 14), BZ)
        p["tail_to"] = lerp(base_tip, tgt, u)
        if t >= 47.0:
            p["cherry"] = False
    if t >= 47.0:
        p["cherry"] = False
    if 56.4 <= t:
        p["look"] = (0.7, -1)
    return p


def fustuq_pose(t, sway):
    NEUT = (30, -260)
    p = Pose(look=(-0.6, 0), tail=t * 1.5, head=NEUT, bend=40)
    if blink(t, 1.9):
        p["lid"] = 1.0
    if 2.2 <= t < 4.4:
        p["look"] = (-0.8, 0) if t < 3.3 else (0.8, 0)
    if 6.6 <= t < 8.0:
        p.update(look=(0.6, -1), lid=0.2, head=kf(t, [(6.6, NEUT), (7.8, (60, -300))]))
    moon = loc((1530, 135), FS)
    mach = loc((420, 250), FS)
    if 8.0 <= t < 12.4:
        p["head"] = kf(t, [(8.0, (60, -300)), (8.3, moon), (10.2, moon), (10.8, loc((1000, 120), FS)), (11.4, mach), (11.7, mach), (12.4, NEUT)])
        p["bend"] = 80
        p["look"] = (0.3, -0.5) if t < 10.2 else (-0.8, 0.6)
        p["lid"] = 0.5
        if 8.3 <= t < 10.2:
            p["mouth"] = "chomp" if int(t * 5) % 2 else ""
        if 8.3 <= t < 11.6:
            p["carry"] = CREAM
        p["tilt"] = 8 if t < 10.6 else -6
    if 14 <= t < 26:
        p["head"] = (NEUT[0] + 10 * math.sin(t * math.pi), NEUT[1] - beat(t, 12))
        p["look"] = (0.6, -0.4)
    if 26 <= t < 32:                                          # نطح الكرات الطائشة
        keys = [(26.0, NEUT)]
        for b in BALLS:
            if b["wild"]:
                bp = BUMPS[b["j"] % 3]
                keys.append((b["bump"] - 0.2, loc((bp[0] - 10, bp[1] + 70), FS)))
                keys.append((b["bump"], loc((bp[0], bp[1] + 40), FS)))
        keys.append((32.0, NEUT))
        p["head"] = kf(t, keys)
        p["bend"] = 60
        p["look"] = (0, -1)
        p["lid"] = 0.35
    if 32 <= t < 41:
        p["look"] = (0.7, -1)
    k12 = tower_world(12, sway)
    if 41.0 <= t < 48.3:
        u = sm((t - 41.0) / 1.0) if t < 48.0 else 1 - sm((t - 48.0) / 0.3)
        p["head"] = lerp(NEUT, loc((k12[0] - BALL_R - 24, k12[1]), FS), u)
        p["bend"] = 70
        p["tilt"] = 6 * u
        p["look"] = (1, 0)
    if 56.4 <= t:
        p.update(look=(0.6, -1), head=kf(t, [(58.2, NEUT), (60.0, (60, -300))]), lid=0.25)
    return p


def haleeb_pose(t):
    p = Pose(look=(-0.6, 0) if t < 14 else (-0.4, -0.6), dy=-2 * math.sin(t * 2.6 + 1))
    if blink(t, 2.6):
        p["lid"] = 1.0
    if 3.7 <= t < 4.4:
        p["look"] = (-1, 0)
    if 6.6 <= t < 12.4:
        p["look"] = (0.4, -1) if t < 10.2 else (-0.8, -0.4)
        if 8.0 <= t < 9.2:
            p.update(mouth="o", lid=0.15)
    for b in BALLS:                                          # قفزة رشّ مع مرور كل كرة
        if b["wild"]:
            continue
        a = t - (b["pass"] - 0.35)
        if 0 <= a < 0.55:
            h = math.sin(math.pi * a / 0.55)
            p.update(dy=-16 * h, arm0=(-50, -176 - 16 * h), arm1=(50, -176 - 16 * h), mouth="o" if h > 0.6 else "",
                     ankles=[(-26, -6 - 12 * h), (26, -6 - 12 * h)])
    if 26 <= t < 32:
        up = int(t * 4) % 2
        dy = -beat(t, 8)
        p.update(arm0=(-50, (-176 if up else -140) + dy), arm1=(50, (-140 if up else -176) + dy), dy=dy)
    if 44.0 <= t < 48.3:
        u = sm((t - 44.0) / 1.0) if t < 48.0 else 1 - sm((t - 48.0) / 0.3)
        lk = 1 + 3.0 * u
        p.update(leg_k=lk, dy=-62 * (lk - 1), arm0=(-50, -176 - 62 * (lk - 1)), arm1=(50, -176 - 62 * (lk - 1)), look=(1, -0.6))
    if 56.4 <= t:
        p["look"] = (0.5, -1)
    return p


def alien_pose(t, which, sway):
    if which == 1:
        p = Pose(look=(0.5, 0), tower=tower_list(t), sway=sway, cherry=t >= 47.0, dy=-beat(t, 4) if 14 <= t < 32 else 0)
        if 0 <= t < 2.2 or 56 <= t:
            p["dy"] = -6 * abs(math.sin(t * 3))
    else:
        p = Pose(look=(0.5, 0), body=CREAM, ant=(LIME, PINK), dy=-6 * abs(math.sin(t * 3)))
    if blink(t, 0.9):
        p["lid"] = 1.0
    return p


# ------------------------------------------------------------------ الكاميرا (قطع كل 2–3 ث)
SHOTS = [
    (0.0, 2.2, (880, 500, 0.88), (880, 500, 0.92)),
    (2.2, 3.0, (705, 785, 2.6), (705, 785, 2.7)),
    (3.0, 3.7, (1095, 606, 2.6), (1095, 606, 2.7)),
    (3.7, 4.4, (1400, 659, 2.6), (1400, 659, 2.7)),
    (4.4, 6.6, (560, 640, 1.5), (580, 640, 1.55)),
    (6.6, 8.0, (1250, 420, 1.0), (1250, 420, 1.06)),
    (8.0, 8.6, (1400, 659, 2.4), (1400, 659, 2.5)),
    (8.6, 10.2, (1350, 420, 0.92), (1350, 420, 0.95)),
    (10.2, 12.4, (1150, 450, 0.95), (650, 470, 1.1)),
    (12.4, 14.4, (420, 540, 1.2), (420, 540, 1.3)),
    (14.4, 16.6, (960, 560, 1.0), (960, 560, 1.02)),
    (16.6, 18.6, (770, 690, 1.8), (790, 680, 1.8)),
    (18.6, 20.6, (1400, 600, 1.8), (1400, 600, 1.85)),
    (20.6, 23.0, (1560, 520, 1.4), (1560, 500, 1.4)),
    (23.0, 26.0, (960, 520, 1.0), (960, 520, 1.05)),
    (26.0, 28.2, (650, 640, 1.4), (650, 640, 1.45)),
    (28.2, 30.4, (1150, 450, 1.15), (1150, 450, 1.2)),
    (30.4, 32.0, (1600, 320, 1.1), (1600, 300, 1.1)),
    (32.0, 35.0, (1650, 620, 1.2), (1650, -180, 1.2)),
    (35.0, 38.0, (1000, 380, 0.72), (1000, 380, 0.74)),
    (38.0, 40.0, (1680, -40, 1.25), (1680, -40, 1.3)),
    (40.0, 42.0, (1200, 420, 0.78), (1200, 420, 0.8)),
    (42.0, 44.0, (1500, 280, 1.0), (1500, 280, 1.05)),
    (44.0, 45.6, (1450, 420, 0.85), (1450, 400, 0.85)),
    (45.6, 47.0, (1250, 320, 0.62), (1250, 320, 0.62)),
    (47.0, 48.0, (1700, -240, 2.0), (1700, -240, 2.1)),
    (48.0, 50.0, (1150, 380, 0.68), (1150, 380, 0.7)),
    (50.0, 52.0, (2100, 520, 0.85), (2350, 520, 0.85)),
    (52.0, 54.4, (1780, 660, 1.4), (1780, 660, 1.45)),
    (54.4, 56.4, (440, 540, 1.2), (440, 540, 1.25)),
    (56.4, 58.2, (1100, 650, 1.25), (1100, 620, 1.3)),
    (58.2, 60.0, (880, 500, 0.9), (880, 500, 0.88)),
]


def camera(t):
    for t0, t1, a, b in SHOTS:
        if t0 <= t < t1:
            return lerp(a, b, sm((t - t0) / (t1 - t0)) if t1 - t0 > 2.5 else (t - t0) / (t1 - t0))
    return SHOTS[-1][3]


# ------------------------------------------------------------------ الإطار
def frame(t):
    SK.REPORT.clear() if False else None
    sway = sway_at(t)
    lid, sh = machine_state(t)
    off = (t - 14.0) * CONV_V if t >= 13.8 else 0.0
    world = background(bite=t >= 8.3, lid=lid, shake=sh, off=off, t=t, spin=spin_at(t), work=work_at(t), moon_state=moon_state(t))
    world += bubbles(t)
    world += place(draw_booza(booza_pose(t, sway)), *BZ)
    world += place(draw_haleeb(haleeb_pose(t)), *HL)
    pos, which = alien_state(t)
    if which:
        ap = alien_pose(t, which, sway)
        world += place(draw_alien(ap), pos[0], pos[1] + ap.get("dy", 0) * 0, AS, flip=True)
    world += place(draw_fustuq(fustuq_pose(t, sway)), *FS)
    world += ball_positions(t, sway, pos if which == 1 else AL_HOME)
    world += sprinkles(t)
    cx, cy, z = camera(t)
    return svg(f'<rect width="{W}" height="{H}" fill="{INK}"/><g transform="translate(960,540) scale({z:.4f}) translate({-cx:.1f},{-cy:.1f})">{world}</g>')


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
        subprocess.run(["node", "/home/user/mirai-sanad-series/ads/characters/2d/render_svgs.js", f"{S}/st.json"], check=True)
    elif mode == "--frames":
        a, b = int(sys.argv[2]), int(sys.argv[3])
        for i in range(a, b):
            open(f"{out}/{i:05d}.svg", "w").write(frame(i / FPS))
    elif mode == "--check":
        for i in range(0, int(DUR * FPS), 3):
            frame(i / FPS)
        SK.report("مصنع القمر (كل 0.1 ث)")
    elif mode == "--events":
        json.dump(sorted(EVENTS), open(f"{S}/events.json", "w"))
        print(len(EVENTS))
