"""«السلّة» — فيلم كرتوني أصلي 4:40 (أفقي) لرصّوص وغُصين بالتصميم الجديد.
python3 render.py --still 1,9,30 | --frames A B | --check | --events"""
import math, sys, os, json, subprocess
from chars2 import *
from chars2 import P as Pose, LAST
from props import *
from cine import scene as cine_scene, foreground, W, H, mix

S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/sallah"
FPS, DUR = 30, 280.0
FY = 912
KR, KG = 1.15, 1.1
HEAD = {}


# ------------------------------------------------------------------ أدوات الزمن
def sm(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    if isinstance(a, tuple):
        return tuple(lerp(x, y, u) for x, y in zip(a, b))
    return a + (b - a) * u


def kf(t, keys, ease=True):
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = (t - t0) / (t1 - t0)
            return lerp(v0, v1, sm(u) if ease else u)
    return keys[-1][1]


def rng(t, a, b):
    return sm((t - a) / (b - a))


def pulse(t, a, b):
    if t <= a or t >= b:
        return 0.0
    return math.sin(math.pi * (t - a) / (b - a))


def moving(t, keys):
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t0 <= t < t1 and v0 != v1:
            return True
    return False


def arc(t, a, b, p0, p1, h):
    u = max(0.0, min(1.0, (t - a) / (b - a)))
    return lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u) - h * 4 * u * (1 - u)


def P(*ws, **kw):
    d = {}
    for w in ws:
        d.update(w)
    d.update(kw)
    return Pose(d)


# ------------------------------------------------------------------ المشي والجري (ركبة واضحة، خطوة منطقية)
def r_walk(x, run=0.0, k=KR):
    ph = x / (15 * k) * (0.8 if run else 1.0)
    s, c = math.sin(ph), math.cos(ph)
    st, lf = 24 + 12 * run, 12 + 10 * run
    d = dict(ankles=[(-2 + st * s, -12 - lf * max(0, c)), (2 - st * s, -12 - lf * max(0, -c))], dy=3 * abs(c) + 4 * run)
    if run:
        d.update(tilt=8, armL=(-30 + 26 * s, -110), armR=(50 - 26 * s, -110))
    else:
        d.update(armL=(-46 + 18 * s, -76), armR=(52 - 18 * s, -76))
    return d


def g_walk(x, run=0.0, k=KG):
    ph = x / (21 * k) * (0.8 if run else 1.0)
    s, c = math.sin(ph), math.cos(ph)
    st, lf = 32 + 16 * run, 16 + 12 * run
    d = dict(ankles=[(-2 + st * s, -12 - lf * max(0, c)), (2 - st * s, -12 - lf * max(0, -c))], dy=4 * abs(c) + 6 * run)
    if run:
        d.update(tilt=7, armL=(-20 + 30 * s, -170), armR=(30 - 30 * s, -170))
    else:
        d.update(armL=(-30 + 20 * s, -150), armR=(34 - 20 * s, -150))
    return d


R_SIT = dict(dy=58, ankles=[(40, -12), (58, -12)], armL=(-10, -60), armR=(56, -64))
G_SIT = dict(dy=96, ankles=[(70, -12), (92, -12)], armL=(40, -110), armR=(60, -108))


# ------------------------------------------------------------------ الكلام (فقاعات) والوضع
BUB = [
    (13.0, 15.6, "R", "لنحصل عليها قبل أن تسقط!"),
    (60.0, 63.6, "R", "إذا جمعنا أربع ثمار… نستطيع جمع ألف ثمرة"),
    (63.6, 67.2, "R", "وبناء أكبر سلة في العالم!"),
    (68.0, 71.6, "G", "ربما نبدأ بسلة أكبر قليلاً."),
    (124.0, 128.0, "G", "رصّوص، هذه الجهة أعلى من الجهة الأخرى."),
    (128.6, 132.6, "R", "لا تقلق، الغصن الأخير سيجعلها مثالية!"),
    (178.0, 182.6, "rabbit", "السلة الصغيرة كانت تكفينا!"),
    (192.0, 197.0, "R", "كنت أريد أن نصنع شيئاً لا ينساه أحد."),
    (198.4, 202.4, "G", "الشيء الذي لا يُنسى ليس دائماً الأكبر…"),
    (202.4, 207.0, "G", "أحياناً يكون الشيء الذي يساعد الآخرين."),
    (261.0, 266.0, "R", "خطوة صغيرة، ثم خطوة أخرى… هكذا نبني شيئاً يدوم."),
    (266.4, 270.4, "G", "وأجمل نجاح هو الذي يتّسع للجميع."),
]


def talk(t, who):
    for a, b, w, _ in BUB:
        if w == who and a + 0.15 <= t < b - 0.4:
            return 0.25 + 0.6 * abs(math.sin(t * 13))
    return 0.0


def wpt(loc, x, y, k, flip):
    return (x + (-loc[0] if flip else loc[0]) * k, y + loc[1] * k)


def R(x, pose, t, y=FY, k=KR, flip=False, rot=0.0):
    pose = P(pose, talk=talk(t, "R")) if "talk" not in pose else pose
    svg = draw_rassous(pose, t)
    HEAD["R"] = (x, y - 262 * k) if not rot else (x, y - 160 * k)
    LAST["R_hR"] = wpt(LAST["r_handR"], x, y, k, flip)
    LAST["R_hL"] = wpt(LAST["r_handL"], x, y, k, flip)
    return place(svg, x, y, k, flip, rot)


def G(x, pose, t, y=FY, k=KG, flip=False, rot=0.0):
    pose = P(pose, talk=talk(t, "G")) if "talk" not in pose else pose
    svg = draw_ghusain(pose, t)
    HEAD["G"] = (x, y - (380 - pose.get("dy", 0)) * k)
    LAST["G_hR"] = wpt(LAST["g_handR"], x, y, k, flip)
    LAST["G_hL"] = wpt(LAST["g_handL"], x, y, k, flip)
    return place(svg, x, y, k, flip, rot)


def RAB(x, t, y=FY, k=1.1, flip=False, **kw):
    HEAD["rabbit"] = (x, y - 150 * k)
    return rabbit(x, y, k, flip, t, talk=talk(t, "rabbit"), **kw)


def held_fruit(hand, k=1.0):
    return fruit(hand[0], hand[1] - 14 * k, k)


# ================================================================== ١) صباح جديد 0–25
FRUIT_ROCK = (1400, FY - 158 - 22)


def scene_morning(t):
    b = cine_scene(t, 0.0, "clearing")
    b += log_h(640, FY + 4, 1.1)
    b += rock(1420, FY + 4, 1.0)
    # الثمرة فوق الصخرة حتى يمسكها رصّوص
    if t < 20.1:
        b += fruit(*FRUIT_ROCK, 1.0, shine=0.5 + 0.5 * math.sin(t * 3), rot=4 * math.sin(t * 2))
    # غُصين: نائم جالساً، يستيقظ بهدوء ويتمدّد، ثم يمشي ويقفز معه
    if t < 9.6:
        st = pulse(t, 7.8, 9.6)
        lid = 1.0 - 0.75 * rng(t, 7.0, 7.8)
        b += G(1120, P(G_SIT, lid=lid, mouth="o" if t < 7.0 else "smile", look=(-0.3, 0.2),
                       armL=lerp((40, -110), (-10, -320), st), armR=lerp((60, -108), (30, -322), st), leaves=0.6 + 0.4 * rng(t, 7.0, 8.0)), t)
    elif t < 10.4:
        u = rng(t, 9.6, 10.4)
        b += G(1120, P(dy=96 * (1 - u), ankles=[lerp((70, -12), (-16, -12), u), lerp((92, -12), (18, -12), u)], lid=0.25, look=(0.4, 0)), t)
    elif t < 15.0:
        b += G(1120, P(lid=0.15 if t > 11 else 0.25, look=(0.6, -0.5) if t > 10.8 else (-0.5, 0), mouth="o" if 11 < t < 12.5 else "smile"), t)
    elif t < 19.0:
        keys = [(15.0, 1120.0), (18.6, 1180.0)]
        x = kf(t, keys, ease=False)
        b += G(x, P(g_walk(x) if moving(t, keys) else {}, lid=0.15, look=(0.6, -0.5)), t)
    else:
        crouch = pulse(t, 19.0, 19.6)
        jy = 46 * pulse(t, 19.6, 20.5)
        cel = rng(t, 21.0, 21.4)
        b += G(1180, P(dy=22 * crouch, ankles=[(-16, -12 - 10 * jy / 46), (18, -12 - 10 * jy / 46)], lid=0.1, look=(0.6, -0.5) if t < 21 else (0.6, 0),
                       mouth="grin" if t > 21 else "smile", armL=lerp((-40, -150), (-20, -300), cel * pulse(t, 21.0, 25.0) ** 0.3),
                       armR=(60, -230) if 19.6 < t < 20.6 else (44, -150)), t, y=FY - jy)
    # رصّوص: نائم على الجذع، يستيقظ فجأة، يسقط، ينهض
    LOGTOP = FY + 4 - 74 * 1.1
    if t < 5.0:
        wake = t > 4.0
        b += R(700, P(lid=0.0 if wake else 1.0, mouth="o", look=(0.2, -0.6), ankles=[(-22, -12), (22, -12)],
                      armL=(-30, -70), armR=(30, -70), talk=0.0, browA=3 if wake else 0), t, y=LOGTOP - 44 * KR, rot=-90)
    elif t < 6.0:
        u = rng(t, 5.0, 5.4)
        wob = 10 * math.sin(t * 18) * rng(t, 5.3, 5.5)
        b += R(720, P(lid=0.0, mouth="o", browA=3, look=(0.6, 0.3), armL=(-60, -150), armR=(70, -150), talk=0.0), t, y=LOGTOP + 2, rot=-90 * (1 - u) + wob)
    elif t < 6.6:
        x, y = arc(t, 6.0, 6.6, (720, LOGTOP + 2), (860, FY), 50)
        b += R(x, P(lid=0.0, mouth="open", browA=4, look=(0.6, 0.6), armL=(-60, -180), armR=(70, -190), talk=0.0), t, y=y, rot=90 * rng(t, 6.0, 6.6))
    elif t < 7.6:
        b += R(860, P(lid=0.4, mouth="worry", look=(0.2, 0.3), armL=(-50, -150), armR=(60, -160), talk=0.0), t, rot=86)
    elif t < 8.4:
        u = rng(t, 7.6, 8.4)
        b += R(860 + 40 * u, P(dy=40 * (1 - u), ankles=[(-30, -12), (30, -12)], lid=0.1, mouth="grin", look=(0.4, 0)), t, rot=86 * (1 - u) ** 2)
    elif t < 15.0:
        sur = rng(t, 10.6, 11.0)
        b += R(900, P(mouth="o" if 10.8 < t < 12.6 else "grin", browA=2 * sur, look=(0.6, -0.5) if t > 10.6 else (0.4, 0),
                      armR=(70, -170) if t > 13 else (60, -78), armL=(-60, -160) if t > 13 else (-52, -78)), t)
    elif t < 19.0:
        keys = [(15.0, 900.0), (18.8, 1340.0)]
        x = kf(t, keys, ease=False)
        b += R(x, P(r_walk(x) if moving(t, keys) else {}, mouth="grin", look=(0.6, -0.4)), t)
    else:
        crouch = pulse(t, 19.0, 19.6)
        jy = 60 * pulse(t, 19.6, 20.5)
        hop = 30 * abs(math.sin((t - 21.2) * 6)) * rng(t, 21.2, 21.4) * (1 - rng(t, 24.0, 24.6))
        up = (40, -200) if t > 19.6 else (60, -78)
        b += R(1340, P(dy=20 * crouch, ankles=[(-20, -12 - jy / 6), (22, -12 - jy / 6)], mouth="grin", browA=-2, look=(0.4, -0.6) if t < 20.4 else (0.2, -0.5),
                       armR=up, armL=(-60, -170) if t > 21 else (-52, -78)), t, y=FY - jy - hop)
        if t >= 20.1:
            b += held_fruit(LAST["R_hR"])
    b += foreground(t, 0.0)
    return b


# ================================================================== ٢) نجاح صغير 25–55
SB = (1180, FY + 6)


def scene_success(t):
    b = cine_scene(t, 0.08, "clearing")
    b += bush(260, FY + 10, 1.0, shake=pulse(t, 28.2, 29.4), t=t) + bush(1720, FY + 10, 1.1, shake=pulse(t, 28.6, 29.8), t=t)
    if t < 35.0:
        nf = 0 if t < 27.2 else 1
        b += basket(*SB, 1.0, fill=nf)
        # الحيوانات الجائعة تطلّ
        if t >= 28.4:
            rx = kf(t, [(28.6, 1700.0), (30.0, 1560.0)])
            b += RAB(rx, t, flip=True, ears=0.2 if t < 32.4 else 1.0, mouth_k="sad" if t < 32.4 else "smile", look=(0.4, 0),
                     hop=pulse(t, 28.6, 29.3) + pulse(t, 29.3, 30.0))
            b += squirrel(kf(t, [(28.4, 220.0), (29.4, 360.0)]), FY + 4, 1.0, t=t)
            b += hedgehog(kf(t, [(29.0, 1840.0), (30.4, 1700.0)]), FY + 8, 1.0, flip=True, t=t)
        keys = [(25.0, 1340.0), (26.4, 1250.0)]
        x = kf(t, keys, ease=False)
        put = pulse(t, 26.4, 27.6)
        look_an = 28.4 < t < 32.0
        if t < 26.4:
            b += R(x, P(r_walk(x), mouth="grin", armR=(44, -190)), t, flip=True)
            b += held_fruit(LAST["R_hR"])
        else:
            b += R(1250, P(dy=24 * put, armR=lerp((44, -190), (66, -40), put), mouth="smile", look=(0.6, 0.6) if t < 28 else ((0.6, 0) if look_an else (-0.6, -0.2)),
                           browA=2 if look_an else 0), t, flip=not look_an)
            if t < 27.2:
                b += held_fruit(LAST["R_hR"])
        three = rng(t, 32.0, 32.5) * (1 - rng(t, 34.6, 35.0))
        b += G(1000, P(lid=0.15, look=(0.6, 0) if look_an else (0.5, -0.1), browA=2 if look_an else 0, mouth="worry" if look_an else "smile",
                       armR=lerp((44, -150), (40, -320), three)), t)
    elif t < 39.0:                                    # (أ) رصّوص يدفع ثمرة مستديرة
        x = kf(t, [(35.0, 420.0), (39.0, 900.0)], ease=False)
        b += basket(*SB, 1.0, fill=1)
        b += fruit(x + 120, FY - 26, 1.4, rot=(x - 420) * 0.9)
        b += R(x, P(r_walk(x), tilt=14, armL=(30, -100), armR=(66, -96), mouth="grin", browA=-3), t)
    elif t < 43.0:                                    # (ب) غُصين يسحب ثمرة بعصاه الصغيرة
        b += basket(*SB, 1.0, fill=2)
        bx, by = 1560, 560
        b += f'<path d="M1920,500 C1780,520 1660,540 {bx},{by}" fill="none" stroke="#5A4634" stroke-width="22" stroke-linecap="round"/>'
        reach = rng(t, 39.6, 40.6)
        b += G(1380, P(lid=0.1, look=(0.6, -0.7), armR=lerp((44, -150), (60, -300), reach), armL=(-40, -150) if t < 41.6 else (40, -170)), t)
        hp = LAST["G_hR"]
        s_svg, tip = stick(hp, -40 + 10 * pulse(t, 40.8, 41.6), 150)
        b += s_svg
        if t < 41.5:
            b += fruit(bx, by + 30 + 8 * math.sin(t * 9) * rng(t, 40.6, 41.0), 1.0)
        elif t < 42.1:
            b += fruit(*lerp((bx, by + 30), LAST["G_hL"], rng(t, 41.5, 42.1)), 1.0)
        else:
            b += held_fruit(LAST["G_hL"])
    elif t < 47.0:                                    # (ج) يرفعان معاً ثمرة كبيرة
        b += basket(*SB, 1.0, fill=3)
        x = kf(t, [(43.0, 820.0), (47.0, 1140.0)], ease=False)
        lift = rng(t, 43.0, 43.8)
        b += fruit(x + 80, FY - 60 - 70 * lift, 2.6, shine=0.5)
        b += R(x, P(r_walk(x) if t > 43.8 else {}, armR=(60, -150 - 40 * lift), armL=(40, -150 - 40 * lift), mouth="grin", browA=-2, dy=20 * (1 - lift)), t)
        b += G(x + 170, P(g_walk(x) if t > 43.8 else {}, armR=(-30, -170 - 20 * lift), armL=(-50, -170 - 20 * lift), lid=0.1, mouth="smile"), t, flip=True)
    elif t < 51.0:                                    # (د) أرنب صغير يصفّق
        b += basket(*SB, 1.0, fill=3)
        b += RAB(1300, t, k=1.3, flip=True, clap=1.0, mouth_k="open", look=(0.4, -0.2))
        b += squirrel(1500, FY + 4, 1.1, t=t, hop=abs(math.sin(t * 5)))
    else:                                             # امتلأت السلة… رصّوص يشعر أنه يقدر على كل شيء
        b += basket(*SB, 1.15, fill=4)
        puff = rng(t, 51.6, 52.4)
        b += G(1400, P(lid=0.2, look=(-0.6, 0), mouth="smile"), t, flip=True)
        b += R(980, P(tilt=-6 * puff, armL=(-40, -100), armR=(48, -100), mouth="grin", browA=-3 * puff, look=(0.5, -0.4), squash=-0.6 * puff), t)
        b += RAB(1600, t, flip=True, mouth_k="smile")
    b += foreground(t, 0.08)
    return b


# ================================================================== ٣) الحلم المبالغ فيه 55–85
def scene_dream(t):
    b = cine_scene(t, 0.15, "valley")
    if 72.0 <= t < 85.0:
        b += ground_plan(880, FY + 50, 1850, rng(t, 73.0, 77.8))
    b += rock(700, FY + 4, 1.0)
    b += basket(1080, FY + 6, 1.15, fill=4)
    TOP = FY + 4 - 158
    # رصّوص
    if t < 55.6:
        b += R(520, P(mouth="grin", look=(0.6, -0.3)), t)
    elif t < 56.6:
        x, y = arc(t, 55.6, 56.6, (520, FY), (700, TOP), 120)
        b += R(x, P(ankles=[(-24, -28), (24, -28)], armL=(-60, -170), armR=(70, -170), mouth="grin"), t, y=y)
    elif t < 72.0:
        pt = rng(t, 58.0, 58.6)
        b += R(700, P(armR=lerp((60, -78), (90, -166), pt), armL=(-44, -100) if t > 60 else (-52, -78), mouth="grin", browA=-3, look=(0.7, -0.5) if t < 67 else (0.6, 0.3),
                      tilt=-4 * pt), t, y=TOP)
    elif t < 72.8:
        x, y = arc(t, 72.0, 72.8, (700, TOP), (880, FY), 60)
        b += R(x, P(ankles=[(-24, -24), (24, -24)], armL=(-60, -170), armR=(70, -170), mouth="grin"), t, y=y)
    elif t < 78.0:
        x = kf(t, [(72.8, 880.0), (73.0, 880.0), (77.8, 1820.0)], ease=False)
        b += R(x, P(r_walk(x) if 73.0 < t < 77.8 else {}, dy=18, tilt=10, armR=(60, -40), mouth="grin", browA=-3, look=(0.6, 0.8)), t)
        sv, _ = stick(LAST["R_hR"], 100, 90)
        b += sv
    else:                                             # يركضان يجمعان الأغصان والأوراق
        x = kf(t, [(78.0, 1820.0), (85.0, -300.0)], ease=False)
        b += R(x, P(r_walk(x, run=1.0), mouth="grin", browA=-3), t, flip=True)
        if t > 80.0:
            b += branch(LAST["R_hR"], 170, 300)
    # غُصين
    if t < 66.6:
        b += G(1300, P(lid=0.15, look=(-0.6, -0.4), mouth="o" if 63.6 < t < 66 else "smile"), t, flip=True)
    elif t < 72.6:
        op = rng(t, 67.0, 67.8)
        b += G(1300, P(lid=0.1, look=(-0.4, 0.4) if t < 71.8 else (-0.6, -0.4), browA=2, armL=lerp((-40, -150), (-20, -200), op), armR=lerp((44, -150), (60, -196), op)), t, flip=True)
        hx = (LAST["G_hL"][0] + LAST["G_hR"][0]) / 2
        b += map_paper(hx, (LAST["G_hL"][1] + LAST["G_hR"][1]) / 2, 1.0, open_=op)
    elif t < 78.0:
        b += G(1300, P(lid=0.0, look=(0.5, 0.6), mouth="o", browA=3), t, flip=t < 74)
    else:
        x = kf(t, [(78.0, 1300.0), (85.0, -200.0)], ease=False)
        b += G(x, P(g_walk(x, run=1.0), lid=0.0, mouth="grin"), t, flip=True)
        if t > 79.4:
            hp = LAST["G_hR"]
            for i in range(3):
                b += leaf(hp[0] - 10 + 8 * i, hp[1] - 10 - 6 * i, -60 - 40 * i, 34)
    b += foreground(t, 0.15)
    return b


# ================================================================== ٤–٦) السلة العملاقة 85–185
GB = (960, FY + 20)
SMALL = [(300, "squirrel"), (620, "hedgehog"), (1380, "rabbit"), (1660, "bird")]


def gb_state(t):
    """grow, uneven, tilt, shake للسلة العملاقة."""
    grow = kf(t, [(85.0, 0.12), (118.0, 0.78), (133.0, 0.95), (139.0, 1.0)])
    sh = pulse(t, 110.8, 111.6) + pulse(t, 113.2, 114.0) + pulse(t, 115.8, 116.6) + pulse(t, 139.0, 140.0)
    tilt = 0.0
    if t > 140.0:
        tilt = -kf(t, [(140.0, 0.0), (150.0, 7.0), (155.0, 22.0)])
    return grow, rng(t, 112.0, 120.0), tilt, sh


def watchers(t, amazed=True, y=FY):
    b = RAB(1720, t, flip=True, mouth_k="o" if amazed else "smile", look=(-0.6, -0.4))
    b += squirrel(190, y + 4, 1.0, t=t)
    b += hedgehog(1840, y + 8, 0.9, flip=True, t=t)
    return b


def scene_build(t):
    b = cine_scene(t, 0.2, "valley")
    grow, unev, tilt, sh = gb_state(t)
    b += giant_basket(*GB, grow, tilt, unev, t, sh, fruits=0 if t < 112 else 9)
    b += watchers(t)
    # حجارة للقفز
    for sx in (1320, 1440, 1560):
        b += shape(blob(sx, FY + 14, 30, 14, seed=sx, amp=0.1, n=9), "#9C968C", 3)
    # رصّوص يحمل غصناً أكبر منه، يتعثّر وينهض بسرعة
    if t < 91.0:
        x = kf(t, [(85.0, -200.0), (91.0, 560.0)], ease=False)
        b += R(x, P(r_walk(x), armR=(60, -190), armL=(30, -190), mouth="grin", browA=-2, tilt=-4), t)
        b += branch(LAST["R_hR"], -8, 420, 14)
    elif t < 93.0:
        f = rng(t, 91.0, 91.4)
        up = rng(t, 92.2, 93.0)
        b += R(560 + 40 * f, P(mouth="o" if t < 92.2 else "grin", lid=0.0, browA=3, armL=(-60, -170), armR=(70, -170)), t, rot=80 * f * (1 - up))
        bx, by = arc(t, 91.0, 91.8, (620, FY - 210), (780, FY - 20), 80)
        b += branch((bx, by), -8 + 70 * rng(t, 91.0, 91.8), 420, 14)
    elif t < 98.0:
        x = kf(t, [(93.0, 600.0), (93.6, 600.0), (95.0, 700.0)])
        b += branch((760, FY - 20), 62, 420, 14) if t < 93.6 else ""
        if t >= 93.6:
            b += R(x, P(armR=(60, -190), armL=(30, -190), mouth="grin", browA=-2), t)
            b += branch(LAST["R_hR"], -8, 420, 14)
        else:
            b += R(600, P(dy=30, armR=(66, -40), mouth="grin"), t)
    elif t < 102.0:                                   # يتسلّق جانب السلة
        y = kf(t, [(98.0, FY), (101.6, FY - 170)])
        c = math.sin(t * 7)
        b += R(560 - 20 * rng(t, 98, 99), P(armL=(10, -200 + 14 * c), armR=(40, -200 - 14 * c), ankles=[(-10, -40 + 14 * c), (20, -30 - 14 * c)], mouth="grin", look=(0.3, -0.8)), t, y=y)
    elif t < 106.0:
        b += R(560, P(armR=(80, -170), armL=(-60, -170), mouth="grin", browA=-3), t, y=FY - 170)
    elif t < 110.0:                                   # تصادم كوميدي
        x = kf(t, [(106.0, 300.0), (108.2, 1020.0), (108.7, 940.0)], ease=False)
        dz = t > 108.2
        b += R(x, P(r_walk(x, run=1.0) if not dz else dict(dy=40, ankles=[(30, -12), (50, -12)]), mouth="o" if dz else "grin", lid=0.0, browA=3 if dz else -2), t,
               rot=-14 * pulse(t, 108.2, 108.8))
        if not dz:
            b += branch(LAST["R_hR"], -8, 300, 12)
        else:
            for i in range(3):
                a = t * 6 + i * 2.1
                hx, hy = HEAD["R"]
                b += f'<circle cx="{hx + 50 * math.cos(a):.0f}" cy="{hy + 30 + 14 * math.sin(a):.0f}" r="8" fill="#FFE070" stroke="{INK}" stroke-width="2"/>'
    else:                                             # يضيفان الأغصان والسلة تهتزّ
        b += R(560, P(armR=(80, -190), armL=(30, -190), mouth="grin", look=(0.6, -0.6)), t, y=FY - 170 - 10 * sh)
        if (t - 110.0) % 2.6 < 1.4:
            b += branch(LAST["R_hR"], -8, 300, 12)
    # غُصين يقيس بالحبل ويعلّم الأرض، يقفز فوق الحجارة
    if t < 98.0:
        x = kf(t, [(85.0, 1300.0), (95.0, 1640.0)], ease=False)
        b += f'<circle cx="1300" cy="{FY + 14}" r="7" fill="#7A5234" stroke="{INK}" stroke-width="2"/>'
        b += G(x, P(g_walk(x) if t < 95 else {}, armR=(54, -160), armL=(-50, -150), lid=0.1, look=(-0.6, 0.6), mouth="flat"), t, flip=True)
        hp = LAST["G_hR"]
        b += line(f"M1300,{FY + 14} Q{(1300 + hp[0]) / 2:.0f},{FY - 20} {hp[0]:.0f},{hp[1]:.0f}", 3, "#E8D8A8")
        if t > 95.0:
            tap = pulse(t, 95.4, 96.0) + pulse(t, 96.4, 97.0)
            sv, tip = stick(LAST["G_hL"], 110 - 10 * tap, 90)
            b += sv
            if t > 96.0:
                b += line(f"M1590,{FY + 30} l20,-8 M1590,{FY + 22} l20,8", 4, "#5A3A22")
    elif t < 106.0:
        if t < 102.0:
            b += G(1680, P(lid=0.1, look=(-0.6, -0.4)), t, flip=True)
        else:
            x = kf(t, [(102.0, 1640.0), (105.6, 1260.0)], ease=False)
            hop = sum(30 * pulse(t, a, a + 0.6) for a in (102.4, 103.4, 104.4))
            b += G(x, P(g_walk(x) if hop < 1 else dict(ankles=[(-10, -30), (14, -30)]), lid=0.1, mouth="smile"), t, y=FY - hop, flip=True)
    elif t < 110.0:
        x = kf(t, [(106.0, 1700.0), (108.2, 1170.0), (108.7, 1240.0)], ease=False)
        dz = t > 108.2
        b += G(x, P(g_walk(x, run=1.0) if not dz else G_SIT, lid=0.0, mouth="o" if dz else "grin", browA=3 if dz else 0), t, flip=True,
               rot=12 * pulse(t, 108.2, 108.8))
        if not dz:
            for i in range(3):
                b += leaf(LAST["G_hR"][0] - 8 * i, LAST["G_hR"][1] - 6 * i, -120 + 30 * i, 34)
    else:
        b += G(1460, P(lid=0.1, look=(-0.6, -0.5), armR=(-20, -260), mouth="smile"), t, flip=True)
    b += foreground(t, 0.2)
    return b


def scene_warning(t):
    b = cine_scene(t, 0.25, "valley")
    grow, unev, tilt, sh = gb_state(t)
    nf = 9
    b += giant_basket(*GB, grow, tilt, unev, t, sh + 0.3 * pulse(t, 140, 155) * abs(math.sin(t * 3)), fruits=nf)
    # ثمار تتدحرج من السلة المائلة
    if t > 146.0:
        for i in range(5):
            t0 = 146.0 + i * 1.6
            if t > t0:
                u = min(1.0, (t - t0) / 1.8)
                x, y = arc(t0 + u * 1.8, t0, t0 + 1.8, (1300 - 60 * i, FY - 330), (1500 + 70 * i, FY - 24), 80)
                b += fruit(x, y, 1.0, rot=400 * u)
    rab_x = kf(t, [(146.0, 1720.0), (150.0, 1560.0), (152.0, 1640.0)])
    b += RAB(rab_x, t, flip=True, mouth_k="o", look=(-0.6, -0.4), hop=pulse(t, 146.4, 147.0) + pulse(t, 147.0, 147.6) + pulse(t, 150.2, 150.8))
    b += squirrel(190, FY + 4, 1.0, t=t) + hedgehog(1840, FY + 8, 0.9, flip=True, t=t)
    # غُصين يلاحظ ويحذّر
    if t < 133.0:
        x = kf(t, [(120.0, 520.0), (123.4, 1000.0)], ease=False)
        b += G(x, P(g_walk(x) if t < 123.4 else {}, lid=0.0 if t > 122 else 0.15, look=(-0.4, -0.6) if t > 122 else (0.6, -0.2), browA=3 if t > 122 else 0,
                    mouth="worry" if t > 122 else "flat", armR=(70, -220) if 124 < t < 128 else (44, -150)), t, flip=t > 123.4)
    elif t < 140.0:
        x = kf(t, [(133.0, 1000.0), (135.6, 760.0)], ease=False)
        b += G(x, P(g_walk(x) if t < 135.6 else {}, armR=(40, -230), armL=(-20, -230), lid=0.1, mouth="worry"), t, flip=True)
    else:
        trem = 3 * math.sin(t * 40)
        b += G(760, P(lid=0.0, pupil=0.32, mouth="worry", browA=4, leaves=0.6 + 0.4 * math.sin(t * 30), tilt=-10,
                      ankles=[(-30 + trem, -12), (30, -12)], armR=(70, -240), armL=(80, -220)), t, flip=False)
    # رصّوص لا يقلق، يضع الغصن الطويل، ويحاول التوازن فوق السلة
    if t < 133.0:
        b += R(1200, P(mouth="grin", look=(-0.6, 0), armR=(70, -160) if 129 < t < 132 else (60, -78), armL=(-44, -100)), t, flip=True)
    elif t < 139.0:
        y = kf(t, [(133.0, FY), (135.6, FY), (138.4, FY - 300)])
        x = kf(t, [(133.0, 1200.0), (135.6, 900.0), (138.4, 1000.0)])
        b += R(x, P(armR=(40, -200), armL=(-20, -200), mouth="grin", browA=-2), t, y=y, flip=True)
        b += branch((x - 60, LAST["R_hR"][1] - 10), 180, 760, 16)
    else:
        lean = gb_state(t)[2]
        slip = 14 * math.sin(t * 9) * rng(t, 144.0, 146.0)
        loc = branch((0, -338), 3.9, 760, 16)
        loc += R(40, P(mouth="o", lid=0.0, browA=4, look=(0.6, 0.6), armL=(-90, -150), armR=(96, -160), ankles=[(-24 + slip, -12), (22 - slip, -12)],
                       tilt=6 * math.sin(t * 5)), t, y=-336, flip=True)
        b += f'<g transform="translate({GB[0]},{GB[1]}) rotate({lean:.2f} {440 * 0.86:.0f} 0)">{loc}</g>'
    b += foreground(t, 0.25)
    return b


def scene_collapse(t):
    b = cine_scene(t, 0.3, "valley")
    small = [(300, 2), (620, 2), (1380, 3), (1660, 2)]
    land = [(sx, FY - 60) for sx, _ in small]
    for i, (sx, n) in enumerate(small):
        got = sum(1 for j in range(n) if t > 157.0 + 0.25 * (i * 2 + j))
        b += basket(sx, FY + 6, 0.8, fill=got)
    if t < 156.0:
        b += giant_basket(*GB, 1.0, -kf(t, [(155.0, 22.0), (156.0, 60.0)]), 1.0, t, 1.0, fruits=9)
    else:
        b += leaf_pile(960, FY + 30, 1.4 * min(1, 0.6 + (t - 156) * 2), t)
        for i in range(9):
            t0 = 156.0 + 0.25 * i
            k_ = i % 4
            tgt = land[k_]
            if t0 <= t < t0 + 1.2:
                x, y = arc(t, t0, t0 + 1.2, (960 + 40 * (i - 4), FY - 200), tgt, 360)
                b += fruit(x, y, 1.0, rot=600 * (t - t0))
        for i in range(10):                            # أغصان وأوراق تتطاير ثم تهدأ
            u = rng(t, 156.0, 158.2)
            a = i * 0.63
            x = 960 + 600 * u * math.cos(a + 3.6)
            y = FY - 120 - 300 * pulse(t, 156.0, 158.2) * (0.5 + 0.5 * math.sin(i)) + 120 * u
            if t < 158.6:
                b += leaf(x, y, 200 * t + i * 40, 30)
    # الحيوانات بسلالها
    b += squirrel(220, FY + 4, 1.0, t=t, hop=pulse(t, 172, 173) * (t > 170))
    b += hedgehog(700, FY + 8, 0.9, t=t)
    b += RAB(1480, t, flip=True, mouth_k="open" if t > 177 else "smile", look=(-0.6, 0))
    if t > 171.0:
        b += fruit(1430, FY - 70, 0.9)
    b += songbird(1660, FY - 120 - 20 * abs(math.sin(t * 3)), 1.4, flip=True, t=t, flap=1.0)
    # رصّوص يخرج من الكومة بتاج غصن
    if t >= 160.0:
        y = kf(t, [(160.0, FY + 140), (162.0, FY)])
        laugh = rng(t, 166.0, 166.4) * (1 - rng(t, 172.0, 172.6))
        emb = rng(t, 183.0, 184.0)
        b += R(900, P(mouth="open" if laugh > 0.1 else ("worry" if emb else "o"), talk=0.6 * abs(math.sin(t * 14)) * laugh, lid=0.3 * laugh,
                      dy=6 * abs(math.sin(t * 14)) * laugh, look=(-0.6, -0.2) if 172 < t < 178 else ((0.0, 0.8) if emb else (0.6, -0.2)),
                      armL=(-40, -110), armR=(56, -110 + 30 * laugh)), t, y=y)
        b += crown(HEAD["R"][0] - 6, HEAD["R"][1] + 26, 1.2)
        b += leaf_pile(900, FY + 40, 0.7, t) if t < 162.5 else ""
    if t >= 161.0:
        shake_ = pulse(t, 163.0, 165.0)
        laugh = rng(t, 165.0, 165.4) * (1 - rng(t, 172.0, 172.6))
        b += G(1180, P(lid=0.4 * laugh, mouth="open" if laugh > 0.1 else "smile", talk=0.6 * abs(math.sin(t * 12 + 1)) * laugh, look=(-0.6, 0),
                       armR=(10 + 20 * math.sin(t * 20) * shake_, -230), tilt=-4 * shake_ + 3 * math.sin(t * 14) * laugh), t, flip=True)
        if shake_ > 0:
            for i in range(4):
                u = (t - 163.0 - i * 0.4) % 2.0 / 2.0
                b += leaf(1160 + 20 * i, FY - 280 + 260 * u, 90 + 300 * u, 22)
    b += foreground(t, 0.3)
    return b


# ================================================================== ٧) الخلاف والمصالحة 185–220
R_SEAT = dict(dy=49, ankles=[(26, -12), (44, -12)], armL=(14, -52), armR=(40, -54))
G_SEAT = dict(dy=68, ankles=[(40, -12), (58, -12)], armL=(30, -84), armR=(50, -84))
R_STAND = dict(dy=0, armL=(-52, -78), armR=(60, -78), ankles=[(-20, -12), (22, -12)])
G_STAND = dict(dy=0, armL=(-40, -150), armR=(44, -150), ankles=[(-16, -12), (18, -12)])


def mixpose(p0, p1, u):
    out = {}
    for k_ in set(p0) | set(p1):
        a_, b_ = p0.get(k_), p1.get(k_)
        if a_ is None or b_ is None:
            out[k_] = b_ if u > 0.5 else a_
        elif isinstance(a_, list):
            out[k_] = [lerp(x, y, u) for x, y in zip(a_, b_)]
        else:
            out[k_] = lerp(a_, b_, u)
    return out


def seat_stone(x, w, h, seed):
    return shape(blob(x, FY - h / 2 + 4, w, h / 2 + 4, seed=seed, amp=0.08, n=10), "#9C968C", 3) + \
        f'<ellipse cx="{x - w * 0.3:.0f}" cy="{FY - h + 10:.0f}" rx="{w * 0.4:.0f}" ry="5" fill="#C9C3B8" opacity="0.7"/>'


RX, GX = 880, 1080          # مكانا الجلوس على حجرين عند الجدول
MEET = (980, FY - 190)      # نقطة التقاء اليدين في المصافحة


def scene_stream(t):
    b = cine_scene(t, 0.4, "stream")
    for x in (260, 330):                          # ثمار سقطت بعيداً
        b += fruit(x, FY - 20, 1.0)
    b += hedgehog(160, FY + 8, 0.9, t=t)
    b += seat_stone(RX, 56, 50, 3) + seat_stone(GX + 10, 64, 72, 7)
    shake_ = rng(t, 214.0, 214.5) * (1 - rng(t, 216.6, 217.0))
    my = MEET[1] + 10 * math.sin((t - 214.5) * 9) * (rng(t, 214.5, 214.7) * (1 - rng(t, 216.0, 216.4)))
    # رصّوص
    if t < 189.0:
        x = kf(t, [(185.0, 500.0), (189.0, RX)], ease=False)
        b += R(x, P(r_walk(x), mouth="sad", lid=0.4, look=(0.3, 0.8), tilt=4), t)
    elif t < 213.0:
        sit = rng(t, 189.0, 190.0)
        look = (0.4, 0.7)
        if 198 < t < 207:
            look = (0.6, -0.3) if t > 203 else (0.4, 0.3)
        if 207 < t < 210:
            look = (0.2, 0.2)
        if t >= 210.0:
            look = (-0.8, 0.1)
        b += R(RX, P(mixpose(R_STAND, R_SEAT, sit), mouth="sad" if t < 208 else ("o" if t > 210.4 else "flat"), lid=0.45 if t < 207 else 0.1, look=look,
                     tilt=8 * (1 - rng(t, 207.0, 208.0)) * sit, browA=3 if t < 207 else 0), t, flip=t > 210)
    elif t < 217.0:
        up = rng(t, 213.0, 213.8)
        hand = ((MEET[0] - RX) / KR, (my - FY) / KR)
        b += R(RX, P(mixpose(R_SEAT, R_STAND, up), armR=lerp((40, -54), hand, shake_) if up > 0.9 else (40, -54),
                     mouth="smile" if t > 215.4 else "flat", lid=0.2 * (1 - rng(t, 215.0, 216.0)), look=(0.6, -0.3)), t)
    else:
        x = kf(t, [(217.0, RX), (220.0, 400.0)], ease=False)
        b += R(x, P(r_walk(x), mouth="smile", look=(-0.6, 0)), t, flip=True)
    # غُصين
    if t < 194.0:
        pass
    elif t < 197.4:
        x = kf(t, [(194.0, 1700.0), (197.4, GX)], ease=False)
        b += G(x, P(g_walk(x), lid=0.2, look=(-0.6, 0.3), mouth="flat"), t, flip=True)
    elif t < 213.0:
        sit = rng(t, 197.4, 198.4)
        b += G(GX, P(mixpose(G_STAND, G_SEAT, sit), lid=0.2, look=(-0.6, 0.2) if t < 210 else (-0.8, 0), mouth="smile",
                     armR=(70, -150) if 210.4 < t < 212.6 else G_SEAT["armR"]), t, flip=True)
    elif t < 217.0:
        up = rng(t, 213.2, 214.0)
        hand = ((GX - MEET[0]) / KG, (my - FY) / KG)
        b += G(GX, P(mixpose(G_SEAT, G_STAND, up), armR=lerp((44, -150), hand, shake_) if up > 0.9 else (50, -84),
                     lid=0.15, look=(-0.6, -0.2), mouth="smile"), t, flip=True)
    else:
        x = kf(t, [(217.0, GX), (220.0, 620.0)], ease=False)
        b += G(x, P(g_walk(x), lid=0.15, mouth="smile"), t, flip=True)
    b += foreground(t, 0.4)
    return b


# ================================================================== ٨) خطة جديدة 220–255
SB_ID = [0]


def small_build(x, prog, test=False, t=0.0, k=1.0):
    """سلة صغيرة منسوجة متينة تُبنى من القاع إلى الأعلى (prog 0..1)، والمقبض في الآخر."""
    if prog >= 0.999:
        return basket(x, FY + 6, k)
    SB_ID[0] += 1
    cid = f"sbc{SB_ID[0]}"
    top = -(12 + 104 * prog) * k
    return (f'<clipPath id="{cid}"><rect x="{x - 90 * k:.0f}" y="{FY + 6 + top:.0f}" width="{180 * k:.0f}" height="{-top + 10:.0f}"/></clipPath>'
            f'<g clip-path="url(#{cid})">{basket(x, FY + 6, k)}</g>')


def scene_plan(t):
    if t < 227.0:
        su, kind = 0.45, "stream"
    elif t < 241.0:
        su, kind = 0.5, "clearing"
    else:
        su, kind = 0.55, "valley"
    b = cine_scene(t, su, kind)
    if t < 227.0:                                     # (أ) قرب الجدول: غُصين يثبّت القاعدة ورصّوص يضع الأغصان الأفقية
        prog = rng(t, 220.6, 226.0)
        b += small_build(960, prog, t=t)
        b += G(870, P(dy=92, ankles=[(-34, -12), (36, -12)], tilt=12, armR=(70 + 6 * math.sin(t * 5), -70), armL=(60, -60), lid=0.2, look=(0.6, 0.8), mouth="smile"), t)
        c = math.sin(t * 4)
        b += R(1060, P(armR=(50 + 16 * c, -70), armL=(-50, -78), dy=16, tilt=8, mouth="grin", look=(-0.6, 0.6)), t, flip=True)
        if c > 0:
            sv, _ = stick(LAST["R_hR"], 180, 70, 6)
            b += sv
    elif t < 234.0:                                   # (ب) تحت الشجرة: الحيوانات تساعد بنقل الأوراق
        b += small_build(560, rng(t, 227.0, 233.0), t=t)
        x = kf(t, [(227.0, 1100.0), (233.0, 700.0)], ease=False)
        b += squirrel(x, FY + 4, 1.1, flip=True, t=t, hop=abs(math.sin(t * 6)))
        b += leaf(x - 10, FY - 70, -30, 40)
        hx = kf(t, [(227.0, 1400.0), (233.0, 760.0)], ease=False)
        b += hedgehog(hx, FY + 8, 1.0, flip=True, t=t)
        b += leaf(hx - 20, FY - 60, -10, 34) + leaf(hx + 10, FY - 66, 20, 30)
        b += G(380, P(lid=0.15, look=(0.6, 0.3), mouth="smile", armR=(60, -110)), t)
        b += R(760, P(mouth="grin", look=(0.6, 0), armL=(-60, -160), armR=(70, -160)), t, flip=True)
    elif t < 241.0:                                   # (ج) بجانب جحر الأرنب: اختبار السلة بثمرة واحدة
        b += burrow(1500, FY + 8, 1.1)
        b += small_build(1250, 1.0)
        drop = rng(t, 236.0, 236.8)
        if t < 236.0:
            b += R(1100, P(armR=(60, -160), mouth="smile", look=(0.6, 0.2), browA=1), t)
            b += held_fruit(LAST["R_hR"])
        else:
            joy = rng(t, 237.2, 237.6)
            b += R(1100, P(armR=(50, -190) if joy else (60, -160), armL=(-50, -190) if joy else (-52, -78), mouth="grin" if joy else "o", look=(0.6, 0.4)), t,
                   y=FY - 40 * abs(math.sin((t - 237.2) * 5)) * joy * (1 - rng(t, 240, 240.6)))
            fy_ = lerp(FY - 200, FY - 40, drop * drop)
            b += fruit(1250, fy_ + 6 * pulse(t, 236.8, 237.2), 1.0)
        b += RAB(1640, t, flip=True, mouth_k="grin" if t > 237 else "smile", clap=rng(t, 237.2, 237.6), look=(-0.6, 0))
        b += G(1420, P(lid=0.1, mouth="grin" if t > 237.2 else "smile", look=(-0.6, 0.4), armR=(30, -320) if t > 237.2 else (44, -150)), t, flip=True)
    elif t < 248.0:                                   # (د) قرب التل: غُصين يختبر وكفّ بكفّ
        b += small_build(1300, 1.0)
        b += fruit(1300, FY - 44, 1.0)
        five = pulse(t, 244.0, 245.4)
        b += G(1080, P(lid=0.1, mouth="grin", look=(0.6, -0.2), armR=lerp((44, -150), (70, -300), five)), t)
        b += R(1260 - 40 * five, P(mouth="grin", look=(-0.6, -0.6), armR=lerp((60, -78), (60, -200), five), browA=-2), t, flip=True)
    else:                                             # فرح عند نجاح التصميم
        b += small_build(500, 1.0) + small_build(1500, 1.0)
        b += fruit(480, FY - 44, 0.9) + fruit(520, FY - 48, 0.9) + fruit(1500, FY - 44, 0.9)
        jump = abs(math.sin((t - 248) * 4))
        b += R(860, P(mouth="grin", armR=(50, -200), armL=(-50, -200), ankles=[(-20, -20), (22, -20)]), t, y=FY - 40 * jump)
        b += G(1080, P(mouth="grin", lid=0.1, armR=(30, -320), armL=(-20, -320)), t, y=FY - 30 * abs(math.sin((t - 248) * 4 + 1)), flip=True)
        b += squirrel(1260, FY + 4, 1.0, flip=True, t=t, hop=jump)
        b += RAB(320, t, mouth_k="grin", clap=1.0)
    b += foreground(t, su)
    return b


# ================================================================== ٩) النهاية 255–280
def scene_end(t):
    su = 1.0
    if t < 270.0:
        b = cine_scene(t, su, "clearing")
        for i, x in enumerate((420, 1500)):
            b += small_build(x, 1.0) + fruit(x - 20, FY - 46, 0.9) + fruit(x + 22, FY - 48, 0.9)
        b += RAB(640, t, mouth_k="smile", look=(0.6, -0.2))
        b += squirrel(1300, FY + 4, 1.0, flip=True, t=t)
        b += hedgehog(1680, FY + 8, 0.9, flip=True, t=t)
        b += songbird(760, FY - 360 + 10 * math.sin(t * 2), 1.4, t=t, flap=1.0)
        b += R(880, P(mouth="smile", look=(0.6, -0.2), armR=(44, -190)), t)
        b += held_fruit(LAST["R_hR"], 0.8)
        b += G(1080, P(lid=0.15, mouth="smile", look=(-0.6, 0)), t, flip=True)
    else:
        b = cine_scene(t, su, "clearing")
        # جدول صغير يقطع الطريق
        b += f'<path d="M1060,{FY - 40} C1040,{FY + 20} 1100,{FY + 90} 1080,{H} L1200,{H} C1220,{FY + 90} 1160,{FY + 20} 1150,{FY - 40}Z" fill="url(#water)" opacity="0.95"/>'
        b += line(f"M1090,{FY + 30} q14,10 30,0 M1110,{FY + 80} q14,8 28,0", 3, "#FFFFFF")
        keys = [(270.0, 300.0), (275.5, 1900.0)]
        x = kf(t, keys, ease=False)
        jx = (1020, 1240)
        jr = pulse(t, *[kf_inv for kf_inv in (270 + (jx[0] - 300) / 1600 * 5.5, 270 + (jx[1] - 300) / 1600 * 5.5)])
        b += R(x, P(r_walk(x, run=0.6) if jr < 0.05 else dict(ankles=[(-24, -30), (26, -26)], armL=(-60, -170), armR=(70, -170)), mouth="grin"), t, y=FY - 70 * jr)
        gx = x - 180
        jg = pulse(t, 270 + (jx[0] - 120) / 1600 * 5.5, 270 + (jx[1] - 120) / 1600 * 5.5)
        b += G(gx, P(g_walk(gx, run=0.6) if jg < 0.05 else dict(ankles=[(-20, -34), (22, -30)], armL=(-60, -230), armR=(70, -230)), mouth="grin", lid=0.1), t, y=FY - 60 * jg)
    b += foreground(t, su)
    return b


SCENES = [(0.0, 25.0, scene_morning), (25.0, 55.0, scene_success), (55.0, 85.0, scene_dream), (85.0, 120.0, scene_build),
          (120.0, 155.0, scene_warning), (155.0, 185.0, scene_collapse), (185.0, 220.0, scene_stream), (220.0, 255.0, scene_plan), (255.0, 280.1, scene_end)]

# ------------------------------------------------------------------ الكاميرا (t0, t1, (cx,cy,z), (cx,cy,z))
SHOTS = [
    (0.0, 4.0, (960, 560, 1.0), (900, 600, 1.08)),
    (4.0, 8.4, (760, 760, 1.6), (820, 760, 1.55)),
    (8.4, 10.6, (1060, 720, 1.6), (1060, 700, 1.55)),
    (10.6, 13.0, (1150, 700, 1.15), (1250, 680, 1.25)),
    (13.0, 15.6, (980, 720, 1.5), (1000, 720, 1.55)),
    (15.6, 19.0, (1100, 690, 1.15), (1260, 690, 1.25)),
    (19.0, 25.0, (1300, 690, 1.35), (1300, 700, 1.45)),
    (25.0, 28.4, (1220, 740, 1.5), (1200, 740, 1.45)),
    (28.4, 32.0, (960, 640, 1.0), (960, 640, 1.03)),
    (32.0, 35.0, (1060, 720, 1.4), (1060, 700, 1.45)),
    (35.0, 39.0, (600, 760, 1.5), (820, 760, 1.5)),
    (39.0, 43.0, (1440, 650, 1.4), (1460, 640, 1.45)),
    (43.0, 47.0, (980, 740, 1.4), (1100, 740, 1.4)),
    (47.0, 51.0, (1360, 800, 2.3), (1360, 800, 2.4)),
    (51.0, 55.0, (1100, 720, 1.4), (1080, 720, 1.5)),
    (55.0, 58.0, (700, 680, 1.2), (720, 660, 1.3)),
    (58.0, 60.0, (1000, 560, 1.0), (1100, 540, 1.0)),
    (60.0, 67.2, (760, 640, 1.5), (760, 640, 1.55)),
    (67.2, 72.0, (1240, 680, 1.6), (1240, 680, 1.65)),
    (72.0, 78.0, (1000, 720, 1.1), (1400, 720, 1.1)),
    (78.0, 85.0, (1300, 700, 1.1), (500, 700, 1.1)),
    (85.0, 91.0, (500, 700, 1.15), (700, 700, 1.2)),
    (91.0, 98.0, (900, 680, 1.0), (1100, 680, 1.0)),
    (98.0, 106.0, (960, 600, 0.95), (1300, 600, 1.0)),
    (106.0, 110.0, (1060, 720, 1.25), (1060, 720, 1.3)),
    (110.0, 118.0, (960, 560, 1.0), (960, 560, 1.0)),
    (118.0, 120.0, (960, 540, 1.0), (960, 540, 1.0)),
    (120.0, 124.0, (800, 700, 1.25), (1000, 700, 1.3)),
    (124.0, 128.6, (1000, 640, 1.5), (1000, 640, 1.55)),
    (128.6, 133.0, (1160, 700, 1.5), (1160, 700, 1.55)),
    (133.0, 140.0, (960, 600, 1.0), (980, 560, 1.05)),
    (140.0, 146.0, (980, 520, 1.6), (1000, 500, 1.7)),
    (146.0, 150.0, (1300, 700, 1.1), (1400, 700, 1.1)),
    (150.0, 155.0, (900, 600, 1.2), (900, 560, 1.1)),
    (155.0, 160.0, (960, 560, 1.0), (960, 560, 1.0)),
    (160.0, 166.0, (960, 700, 1.5), (1040, 700, 1.5)),
    (166.0, 172.0, (1040, 700, 1.3), (1040, 690, 1.35)),
    (172.0, 178.0, (960, 560, 1.0), (960, 560, 1.0)),
    (178.0, 183.0, (1420, 760, 1.8), (1440, 760, 1.85)),
    (183.0, 185.0, (900, 720, 1.6), (900, 720, 1.7)),
    (185.0, 192.0, (700, 740, 1.2), (900, 760, 1.35)),
    (192.0, 197.6, (900, 780, 1.8), (900, 780, 1.9)),
    (197.6, 207.0, (1000, 760, 1.6), (1000, 760, 1.65)),
    (207.0, 210.0, (900, 790, 2.1), (900, 790, 2.2)),
    (210.0, 213.0, (560, 760, 1.2), (520, 760, 1.25)),
    (213.0, 217.0, (990, 740, 1.6), (990, 740, 1.65)),
    (217.0, 220.0, (800, 700, 1.1), (600, 700, 1.1)),
    (220.0, 227.0, (960, 760, 1.6), (960, 760, 1.65)),
    (227.0, 234.0, (700, 740, 1.3), (640, 740, 1.3)),
    (234.0, 241.0, (1300, 740, 1.5), (1300, 740, 1.55)),
    (241.0, 248.0, (1180, 720, 1.5), (1180, 720, 1.55)),
    (248.0, 255.0, (960, 640, 1.0), (960, 620, 1.05)),
    (255.0, 261.0, (960, 600, 1.0), (980, 660, 1.2)),
    (261.0, 266.4, (900, 700, 1.6), (900, 700, 1.65)),
    (266.4, 270.0, (1060, 690, 1.6), (1060, 690, 1.65)),
    (270.0, 275.5, (700, 700, 1.1), (1300, 700, 1.1)),
    (275.5, 280.1, (960, 540, 1.0), (960, 540, 1.04)),
]


def shot(t):
    for s in SHOTS:
        if s[0] <= t < s[1]:
            return s
    return SHOTS[-1]


def camera(t):
    t0, t1, a, b = shot(t)
    cx, cy, z = lerp(a, b, sm((t - t0) / (t1 - t0)))
    cx = min(max(cx, 960 / z), W - 960 / z)
    cy = min(max(cy, 540 / z), H - 540 / z)
    return cx, cy, z


def overlays(t, cam):
    cx, cy, z = cam
    out = ""
    for a, b_, who, text in BUB:
        if a <= t < b_ and who in HEAD:
            hx, hy = HEAD[who]
            sx, sy = 960 + (hx - cx) * z, 540 + (hy - cy) * z
            op = rng(t, a, a + 0.25) * (1 - rng(t, b_ - 0.25, b_))
            size = 40
            wdt = max(200, int(len(text) * size * 0.58) + 80)
            bx = min(max(sx + 40, wdt / 2 + 30), W - wdt / 2 - 30)
            by = max(sy - 90, 80)
            out += bubble(bx, by, text, tail=(sx - bx, max(40, sy - by - 10)), size=size, op=op, w=wdt)
    if t >= 275.5:
        op = rng(t, 275.8, 276.8)
        out += f'<rect x="0" y="380" width="{W}" height="320" fill="#1A1625" opacity="{0.35 * op:.2f}"/>'
        for i, line_ in enumerate(("لا تجعل حلمك أكبر من قدرتك…", "اجعل تعاونك أكبر من حلمك.")):
            o2 = rng(t, 275.8 + 1.2 * i, 276.8 + 1.2 * i)
            out += (f'<text x="960" y="{510 + 110 * i}" font-family="DejaVu Sans" font-weight="bold" font-size="66" fill="#FFF6D8" stroke="#1A1625" '
                    f'stroke-width="6" paint-order="stroke" text-anchor="middle" direction="rtl" opacity="{o2:.2f}">{line_}</text>')
    fade = max(1 - rng(t, 0.0, 0.6), rng(t, 279.2, 280.0))
    for a in (25.0, 55.0, 85.0, 120.0, 155.0, 185.0, 220.0, 255.0):
        fade = max(fade, 0.8 * pulse(t, a - 0.3, a + 0.3))
    if fade > 0:
        out += f'<rect width="{W}" height="{H}" fill="#120E18" opacity="{fade:.2f}"/>'
    return out


def shake(t):
    s = 10 * pulse(t, 155.0, 156.4) + 5 * pulse(t, 108.2, 108.7) + 3 * pulse(t, 6.5, 6.9) + 4 * pulse(t, 91.2, 91.6)
    return s * math.sin(t * 61), s * math.cos(t * 47)


def frame(t):
    HEAD.clear()
    for a, b, fn in SCENES:
        if a <= t < b:
            world = fn(t)
            break
    cam = camera(t)
    cx, cy, z = cam
    sx, sy = shake(t)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#101418"/>'
            f'<g transform="translate({960 + sx:.1f},{540 + sy:.1f}) scale({z:.4f}) translate({-cx:.1f},{-cy:.1f})">{world}</g>{overlays(t, cam)}</svg>')


EVENTS = sorted([
    (0.0, "birds"), (4.0, "wake"), (5.0, "boing"), (6.6, "thud"), (8.4, "stretch"), (10.8, "sparkle"), (13.0, "talk"), (15.6, "walk"),
    (19.6, "hop"), (20.1, "pick"), (21.2, "cheer"), (26.8, "plop"), (28.4, "rustle"), (29.0, "tummy"), (32.2, "pop"),
    (35.0, "roll"), (39.6, "swish"), (41.5, "pick"), (43.0, "lift"), (47.0, "clap"), (51.6, "puff"),
    (55.6, "hop"), (58.2, "whoosh"), (60.0, "talk"), (63.6, "talk"), (67.0, "paper"), (68.0, "talk"), (72.0, "hop"), (73.0, "scratch"),
    (78.0, "run"), (85.0, "walk"), (91.0, "trip"), (92.4, "pop"), (95.4, "tap"), (98.0, "climb"), (102.4, "hop"), (103.4, "hop"), (104.4, "hop"),
    (106.0, "run"), (108.2, "bonk"), (110.8, "creak"), (113.2, "creak"), (115.8, "creak"), (124.0, "talk"), (128.6, "talk"),
    (133.0, "lift"), (139.0, "creak"), (140.0, "creak_long"), (146.0, "roll"), (150.0, "creak_long"),
    (155.0, "crash"), (156.0, "fruit_fly"), (157.0, "plop"), (160.0, "rustle"), (163.0, "rustle"), (165.0, "laugh"), (166.0, "laugh"),
    (178.0, "talk"), (185.0, "walk_slow"), (192.0, "talk"), (198.4, "talk"), (202.4, "talk"), (210.4, "notice"), (214.6, "clasp"),
    (217.0, "walk"), (220.6, "build"), (227.0, "rustle"), (236.6, "plop"), (237.2, "cheer"), (244.6, "clap"), (248.0, "cheer"),
    (255.0, "birds"), (261.0, "talk"), (266.4, "talk"), (270.0, "run"), (272.6, "hop"), (276.0, "sparkle"), (279.0, "end")])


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
        SK.report("السلّة (كل 0.1 ث)")
    elif mode == "--events":
        json.dump(EVENTS, open(f"{S}/events.json", "w"))
        print(len(EVENTS))
