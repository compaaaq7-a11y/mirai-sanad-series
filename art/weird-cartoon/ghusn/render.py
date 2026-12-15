"""«آخر غصن» — حلقة صامتة لرصّوص وغُصين (100 ث أفقية، بلا تعليق ولا نص).
python3 render.py --still 1,9,30   |  --frames A B  |  --check  |  --events"""
import math, os, sys, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from elements import *

FPS, DUR = 30, 100.0
S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/ghusn"
GY = GROUND + 6
BK, TK = 1.0, 0.85
TX = 1400                       # المصيدة
GX = TX - 60 * TK               # موضع غُصين حين تكون قدمه اليمنى في المصيدة
CUT = 35.6                      # «طَق»
WRAP = 40.6                     # الوشاح يصير ضماداً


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


def walking(t, keys, rate=1.6):
    x = kf(t, keys, ease=False)
    moving = any(t0 < t < t1 and v0 != v1 for (t0, v0), (t1, v1) in zip(keys, keys[1:]))
    return x, moving, t * 2 * math.pi * rate


def bird_walk(ph, amp=1.0):
    s, c = math.sin(ph), math.cos(ph)
    return dict(ankles=[(-30 + 16 * amp * s, -4 - 12 * amp * max(0, c)), (34 - 16 * amp * s, -4 - 12 * amp * max(0, -c))],
                dy=-4 * amp * abs(s))


def twig_limp(ph, amp=1.0):
    """مشية متعبة: الساق اليسرى تخطو، واليمنى تُجرّ."""
    s, c = math.sin(ph), math.cos(ph)
    return dict(ankles=[(-34 + 26 * amp * s, -40 - 14 * amp * max(0, c)), (30 - 8 * amp * s, -40)], dy=-3 * amp * abs(s), tilt=3 * s)


def twig_hop(ph):
    """قفز على ساق واحدة بعد البتر."""
    s = abs(math.sin(ph))
    return dict(ankles=[(-8, -40 - 10 * s), (0, 0)], dy=-10 * s)


def PW(w, **kw):
    kw.update(w)
    return Pose(**kw)


def B(x, pose, t, flip=False, y=GY, k=BK, op=1.0):
    s = place(draw_bird(pose, t), x, y, k, flip)
    hx, hy = LAST["bird_hand"]
    LAST["bird_hand_w"] = (x + (-hx if flip else hx) * k, y + hy * k)
    return s if op >= 1 else f'<g opacity="{max(0, op):.3f}">{s}</g>'


def G(x, pose, t, y=GY, k=TK, op=1.0, flip=False, rot=0.0, grey=0.0):
    pose["bag"] = False                                    # بلا الحقيبة الوردية في هذه الحلقة (كانت غير مفهومة)
    pose["blood"] = INKC
    s = place(draw_twig(pose, t), x, y, k, flip, rot)
    for nm in ("twig_handR", "twig_handL"):
        hx, hy = LAST[nm]
        LAST[nm + "_w"] = (x + (-hx if flip else hx) * k, y + hy * k)
    if grey > 0:                                           # لون الموت: يبهت الغصن
        s = (f'<filter id="gr{int(grey * 100)}"><feColorMatrix type="saturate" values="{1 - 0.8 * grey:.2f}"/></filter>'
             f'<g filter="url(#gr{int(grey * 100)})">{s}</g>')
    return s if op >= 1 else f'<g opacity="{max(0, op):.3f}">{s}</g>'


def bird_scarf(t):
    return t < WRAP


def stump(t):
    return None if t < CUT else ("raw" if t < WRAP else "wrap")


# ================================================================== المشهد ١: المصيدة (0–42)
BRX1 = 1740                     # مكان رصّوص على يمين المصيدة (وجهه إلى اليسار)
BERRY_REST = (1540, GY - 14)


def scene_trap(t):
    dusk = 0.85 * rng(t, 20.0, 27.0)
    b = winter_forest(t, dusk=dusk, seed=7)
    b += footprints(60, min(1300, 60 + max(0, t) * 120), GY + 6, 16, 0.5)
    k = rng(t, 8.6, 8.75) * (1 - rng(t, 37.0, 37.3))          # المصيدة
    b += trap(k, TX, GY + 4, TK, bait=t < 37.3, t=t)
    items = []
    # ---------------- غُصين
    if t < 8.6:
        gx, mv, ph = walking(t, [(0, 560), (3.0, 560), (6.0, 1000), (7.4, 1000), (8.6, GX)], 1.4)
        w = twig_limp(ph, 0.9) if mv else {}
        gp = PW(w, leaves=0.2 if t < 7.4 else 0.5, look=(1, 0.1) if t < 6 else (1, -0.8), lid=0.45 if t < 6 else 0.1, pupil=0.2)
        if t < 3.0:
            gp = Pose(leaves=0.15, look=(1, 0.2), lid=0.5, ankles=[(-34, -40), (26, -40)], tilt=-3 + 2 * math.sin(t * 2))
        items.append((1, G(gx, gp, t)))
    else:
        fall = rng(t, 8.6, 9.1)
        writhe = 4 * math.sin(t * 9) * rng(t, 9.2, 9.6) * (1 - rng(t, 19.0, 20.0))
        base = dict(tilt=-18 * fall + writhe, dy=92 * fall, ankles=[(-70, -26), (60, -40)], stump=stump(t), stump_dir=True)
        arms = dict(armL=(-70, -170), armR=(66, -170))
        if t < 10.0:
            gp = Pose(leaves=0.0, look=(1, 0.6), lid=0.0, pupil=0.1, brow=-1, **arms, **base)
        elif t < 17.0:                                     # يتلوّى ألماً
            gp = Pose(leaves=0.0, look=(1, 0.3), lid=0.5 + 0.3 * math.sin(t * 3), pupil=0.14, brow=-1, **arms, **base)
        elif t < 20.0:
            gp = Pose(leaves=0.0, look=(1, 0.0), lid=0.3, pupil=0.18, **arms, **base)
        elif t < 22.6:                                     # ينظر إلى السماء المظلمة: يفهم
            gp = Pose(leaves=0.0, look=(0.3, -1), lid=0.1, pupil=0.2, **arms, **base)
        elif t < 24.6:                                     # يلتقط الحجر (عن يساره)
            gp = Pose(leaves=0.0, look=(-1, 0.7), lid=0.1, pupil=0.2, armR=(66, -170), armL=lerp((-70, -170), (-84, -168), pulse(t, 22.6, 24.6)), **base)
        elif t < 28.0:                                     # يحدّق في رصّوص ويشير له أن يبتعد
            wave = 26 * math.sin(t * 7) if t > 25.6 else 0
            gp = Pose(leaves=0.0, look=(1, 0), lid=0.0, pupil=0.2, armL=(-80, -170), armR=(90, -220 + wave), **base)
        elif t < 34.0:                                     # ابتسامة صغيرة
            gp = Pose(leaves=0.35, look=(1, 0), lid=0.45, pupil=0.22, armL=(-80, -170), armR=(66, -170), **base)
        elif t < CUT:                                      # يرفع الحجر
            gp = Pose(leaves=0.0, look=(1, 0.6), lid=0.2, pupil=0.14, brow=-1, armR=(66, -170),
                      armL=lerp((-80, -170), (-50, -310), rng(t, 34.0, 34.8)), **base)
        else:
            gp = Pose(leaves=0.0 if t < 38.6 else 0.1, look=(1, 0.2), lid=0.75 if t < 38.6 else 0.6, pupil=0.18, **arms, **base)
        items.append((1, G(GX, gp, t)))
        # الحجر
        if t < 23.6:
            items.append((1.5, sharp_stone(1230, GY - 8, 10, 0.8)))
        elif t < CUT + 0.2:
            hx, hy = LAST["twig_handL_w"]
            items.append((1.5, sharp_stone(hx - 6, hy - 6, -20, 0.8)))
        else:
            items.append((1.5, sharp_stone(1250, GY - 8, 40, 0.8)))
        # الحبر النيلي
        ik = rng(t, 9.0, 12.0) * (1 - 0.6 * rng(t, WRAP, WRAP + 0.8))
        if ik > 0:
            items.append((2.5, shape(blob(TX - 6, GY + 12, 30 + 70 * ik, 8 + 8 * ik, seed=2, amp=.2), INKC, 0)
                          + (ink_drip(TX - 14, GY - 50, 18 + 18 * ik, 9, t) if t < 37.2 else "")))
        if t >= 37.2:                                      # ما بقي في المصيدة
            items.append((2.4, boot_piece(TX + 6, GY + 2, TK)))
    # الحبّة تسقط من القفص المفتوح وتتدحرج إلى رصّوص فيلتقطها
    if 37.3 <= t < 41.6:
        if t < 37.8:
            p = (TX, lerp(GY + 4 - 505 * TK, GY - 14, rng(t, 37.3, 37.8)))
        elif t < 41.0:
            p = (lerp(TX, BERRY_REST[0], rng(t, 37.8, 38.8)), GY - 14)
        else:
            hx, hy = LAST.get("bird_hand_w", BERRY_REST)
            p = lerp(BERRY_REST, (hx, hy + 8), rng(t, 41.0, 41.5))
        items.append((2.6, berry(p[0], p[1], 14)))
    # ---------------- رصّوص
    bk = [(0, 300), (3.0, 300), (6.0, 700), (7.4, 700), (8.6, 900), (9.6, 900), (10.4, 1660), (15.2, 1660), (15.8, BRX1), (38.0, BRX1), (38.6, 1640)]
    bx, mv, ph = walking(t, bk, 1.6 if t < 9 else 2.4)
    w = bird_walk(ph, 0.9) if mv else {}
    shiver = 2.2 * math.sin(t * 47) if t < 8.6 else 0
    flip = t >= 10.4
    if t < 3.0:                                            # يرتجف
        pose = Pose(crest=0.2, brow=1, mouth="grit", look=(1, 0.1), lid=0.25, pupil=0.2, dy=4, armR=(96, -70), pencil=-40)
    elif t < 6.0:                                          # بطنه يقرقر
        pose = PW(w, crest=0.25, brow=1, mouth="none", look=(1, 0.4) if 4.2 < t < 5.2 else (1, 0.1), lid=0.2, pupil=0.2,
                  armR=(70, -60) if 4.2 < t < 5.2 else (100, -70), pencil=-40)
    elif t < 7.4:                                          # يلمح الحبّة
        pose = Pose(crest=0.3 + 0.6 * rng(t, 6.2, 6.6), brow=1, mouth="none", look=(1, -0.8), pupil=0.15, armR=(100, -70), pencil=-40)
    elif t < 8.6:                                          # يقترب بحذر
        pose = PW(bird_walk(ph, 0.4) if mv else {}, crest=0.8, brow=1, mouth="none", look=(1, -0.6), pupil=0.15, armR=(100, -70), pencil=-40)
    elif t < 9.6:                                          # صدمة
        pose = Pose(crest=1.0, brow=1, mouth="open", look=(1, 0.3), pupil=0.1, armR=(100, -70), pencil=-40)
    elif t < 10.4:                                         # يركض إلى الجهة الأخرى (خلف غُصين)
        pose = PW(w, crest=1.0, brow=1, mouth="open", look=(1, 0.3), pupil=0.12, pencil=-150, pencil_in="L")
    elif t < 13.2:                                         # يضرب الحديد بقلمه
        hit = abs(math.sin((t - 10.4) * math.pi * 2.2))
        pose = Pose(crest=1.0, brow=-1, mouth="grit", look=(1, 0.7), pupil=0.13, armR=(104, -50 + 10 * hit), pencil=10 + 26 * hit)
    elif t < 15.2:                                         # يحاول بمنقاره
        pose = Pose(crest=1.0, brow=-1, mouth="grit", look=(1, 1), pupil=0.13, tilt=13 + 2 * math.sin(t * 14), pencil=-150, pencil_in="L")
    elif t < 17.0:
        pose = Pose(crest=0.7, brow=1, mouth="open", look=(1, 0.3), pupil=0.16, armR=(100, -70), pencil=-40)
    elif t < 18.6:                                         # يلتفت إلى الحبّة فوقه… يتردّد
        pose = Pose(crest=0.5, brow=1, mouth="none", look=(0.6, -1), pupil=0.2, armR=(100, -70), pencil=-40)
    elif t < 20.0:                                         # يخجل من تردّده
        pose = Pose(crest=0.2, brow=1, mouth="none", look=(1, 0.4), pupil=0.22, lid=0.35, armR=(100, -70), pencil=-40)
    elif t < 28.0:
        pose = Pose(crest=0.5 if t < 25.6 else 0.8, brow=1, mouth="none", look=(1, 0.3), pupil=0.16, armR=(100, -70), pencil=-40)
    elif t < 34.0:                                         # يهزّ رأسه بعنف ويرفض
        sh = 12 * math.sin((t - 28.0) * 16) * (1 - rng(t, 32.8, 33.6))
        pose = Pose(crest=1.0, brow=1, mouth="open", look=(1, 0.2), pupil=0.24, tilt=sh, armR=(100, -70), pencil=-40,
                    lid=0.25 * rng(t, 33.0, 33.8))
    elif t < 37.0:                                         # يغمض عينيه ويُشيح
        pose = Pose(crest=0.1, brow=-1, mouth="none", look=(-1, 0.3), lid=1.0 if t > 34.6 else 0.5, lid2=1.0 if t > 34.6 else 0.5,
                    tilt=-10, pencil=-150, pencil_in="L")
    elif t < 38.6:
        pose = PW(w, crest=0.6, brow=1, mouth="none", look=(1, 0.5), pupil=0.2, armR=(100, -70), pencil=-40)
    elif t < 41.0:                                         # يشدّ وشاحه حول الجرح
        tug = math.sin(t * 8) if t < WRAP else 0
        pose = Pose(crest=0.5, brow=1, mouth="none", look=(1, 0.8), pupil=0.2, armR=(110, -50 + 8 * tug), pencil=-150, pencil_in="L", tilt=16)
    else:                                                  # يلتقط الحبّة
        pose = Pose(crest=0.6, brow=1, mouth="none", look=(-1, 0.8), pupil=0.2, armR=(110, -40), pencil=-150, pencil_in="L", tilt=8)
    pose["scarf"] = bird_scarf(t)
    items.append((0.9 if 9.6 <= t < 10.4 else 2, B(bx + shiver, pose, t, flip=flip, y=GY - 14 * pulse(t, 8.6, 8.9))))
    if 38.6 <= t < WRAP + 0.4:                             # شريط الوشاح من يده إلى الجرح
        hx, hy = LAST["bird_hand_w"]
        sx, sy = LAST.get("twig_stump", (0, 0))
        sx, sy = GX + sx * TK, GY + sy * TK
        items.append((2.7, line(f"M{hx:.0f},{hy:.0f} Q{(sx + hx) / 2:.0f},{max(hy, sy) + 20:.0f} {sx:.0f},{sy:.0f}", 14 + OUT, INK)
                      + line(f"M{hx:.0f},{hy:.0f} Q{(sx + hx) / 2:.0f},{max(hy, sy) + 20:.0f} {sx:.0f},{sy:.0f}", 14, SCARF)))
    b += "".join(s for _, s in sorted(items, key=lambda i: i[0]))
    b += trap(k, TX, GY + 4, TK, bait=False, bars=False)    # الفكّان أمام القدم
    return b


# ================================================================== المشهد ٢: الهرب (42–54)
HOLLOW = 1640


def scene_escape(t):
    """رصّوص يجرّ غُصين على زلّاجة خشبية بحبل مربوط حول خصره."""
    b = winter_forest(t, dusk=0.95, seed=9)
    b += place(hollow_tree(0, 0), HOLLOW, GY, 0.8)
    stumbles = (44.6, 47.8, 50.8)
    bx, mv, ph = walking(t, [(42.0, 520), (53.2, 1560)], 1.3)
    stop = 0.0
    for s_ in stumbles:
        stop = max(stop, pulse(t, s_, s_ + 0.9))
    op = 1 - rng(t, 53.2, 53.9)
    SK_ = 1.1
    sx = bx - 385 + 30 * stop                               # الزلّاجة تتوقّف لحظة التعثّر فيقترب الحبل
    jolt = 3 * math.sin(t * 9) * (1 if mv and stop < 0.3 else 0)
    items = []
    b += footprints(300, max(300, bx - 60), GY + 6, 18, 0.45)
    b += line(f"M300,{GY + 2} H{sx - 160:.0f}", 3, "#C9D0DA")         # أثر المزلجين
    sl = sled(sx, GY + 2, SK_, jolt * 0.2)
    gp = Pose(leaves=0.1, look=(-0.2, -1) if stop < 0.3 else (0.6, -0.6), lid=0.45 + 0.3 * stop, pupil=0.2, stump="wrap",
              armR=(70, -150), armL=(-60, -160), dy=0, ankles=[(-34, -40), (0, 0)])
    tw = G(sx - 165, gp, t, y=GY + 2 - 54 * SK_ - 14 + jolt, rot=90)          # ممدّد على الزلّاجة، رأسه نحو رصّوص
    # رصّوص أمامها، والحبل من خصره إلى مقدّمة الزلّاجة
    w = bird_walk(ph, 0.7) if mv and stop < 0.3 else {}
    pose = PW(w, crest=0.5 + 0.4 * stop, brow=1 if stop < 0.3 else -1, mouth="grit", look=(-1, 0.4) if stop > 0.2 else (1, 0.1),
              pupil=0.18, scarf=False, armL=(-112, -150), armR=(100, -70), pencil=-150, pencil_in="L", tilt=5 - 9 * stop)
    bd = B(bx, pose, t)
    rx0, ry0 = sx + 176 * SK_, GY + 2 - 40 * SK_
    rx1, ry1 = bx - 44, GY - 96
    sag = 26 * (1 - 0.6 * (1 if mv and stop < 0.3 else 0)) + 30 * stop
    rope = f"M{rx0:.0f},{ry0:.0f} Q{(rx0 + rx1) / 2:.0f},{(ry0 + ry1) / 2 + sag:.0f} {rx1:.0f},{ry1:.0f}"
    rope_s = line(rope, 5 + OUT, INK) + line(rope, 5, "#C9A46A")
    belt = line(f"M{bx - 50:.0f},{GY - 100} Q{bx:.0f},{GY - 84} {bx + 50:.0f},{GY - 104}", 6 + OUT, INK) + line(f"M{bx - 50:.0f},{GY - 100} Q{bx:.0f},{GY - 84} {bx + 50:.0f},{GY - 104}", 6, "#C9A46A")
    body = sl + tw + rope_s + bd + belt
    b += body if op >= 1 else f'<g opacity="{max(0, op):.3f}">{body}</g>'
    return b


# ================================================================== المشهد ٣: داخل التجويف (54–74)
TWX, BRX = 760, 1180


def scene_hollow(t):
    morning = rng(t, 66.0, 67.5)
    b = hollow_inside(t, morning)
    if morning < 1:                                        # ضوء الحبّة الدافئ في الليل
        b += f'<circle cx="960" cy="{GY - 80}" r="260" fill="{BERRY}" opacity="{0.06 * (1 - morning):.3f}"/>'
    items = []
    # ---------------- غُصين جالس
    dead = t >= 64.2
    if t < 55.4:
        gp = Pose(leaves=0.1, look=(1, 0.4), lid=0.5, pupil=0.2, armL=(-70, -170), armR=(76, -164))
    elif t < 59.0:
        gp = Pose(leaves=0.15, look=(1, 0.5), lid=0.5, pupil=0.2, armL=(-70, -170), armR=(76, -164))
    elif t < 61.0:                                         # يعيد النصف إليه
        gp = Pose(leaves=0.2, look=(1, 0.3), lid=0.45, pupil=0.2, armL=(-70, -170), armR=lerp((76, -164), (80, -160), pulse(t, 59.0, 61.0)))
    elif t < 63.0:
        gp = Pose(leaves=0.25, look=(1, 0.2), lid=0.4, pupil=0.2, armL=(-70, -170), armR=lerp((76, -164), (78, -160), rng(t, 61.4, 62.4)))
    else:                                                  # ينظر إلى رصّوص النائم، يبتسم، ثم تنطفئ عينه
        lid = rng(t, 64.4, 65.4)
        gp = Pose(leaves=0.4 * (1 - rng(t, 64.4, 65.2)), look=(1, 0.3), lid=max(0.4 * rng(t, 63.4, 63.9), lid), lid2=1.0, pupil=0.2,
                  armL=(-70, -170), armR=lerp((78, -160), (40, -140), rng(t, 65.6, 66.0)),
                  leaves_on=2 - (t >= 65.0) - (t >= 65.8))
    slump = rng(t, 65.0, 66.0)
    topple = rng(t, 69.0, 69.6)                            # يهزّه رصّوص… فيسقط على جنبه بلا حركة
    grey = rng(t, 64.8, 66.8)
    if topple <= 0:
        gp.update(stump="wrap", dy=46 + 10 * slump, tilt=-6 - 10 * slump, ankles=[(-60, -30), (0, 0)])
        items.append((1, G(TWX, gp, t, y=GY + 4, grey=grey)))
    else:
        lp = Pose(leaves=0.0, look=(0, 0), lid=1.0, lid2=1.0, stump="wrap", armL=(-60, -160), armR=(70, -150), leaves_on=0,
                  dy=56 * (1 - topple), tilt=-16 * (1 - topple), ankles=[(-60, -30), (0, 0)] if topple < 0.5 else [(-34, -40), (0, 0)])
        items.append((1, G(TWX, lp, t, y=lerp(GY + 4, GY - 16, topple), rot=-84 * topple, grey=1.0)))
    # الورقتان تسقطان من رأسه وتبقيان على الأرض
    for i, (t0, x0, y0, a0) in enumerate(((65.0, TWX - 30, GY - 270, -150), (65.8, TWX + 22, GY - 290, -90))):
        if t >= t0:
            u = rng(t, t0, t0 + 1.4)
            x = x0 + 30 * math.sin(u * 7) * (1 - u) + 40 * u * (1 if i else -1)
            y = lerp(y0, GY - 2, u)
            col = "#9AA86A" if u >= 1 else LEAF
            items.append((0.8, leaf((x, y), a0 + 200 * u, 40, col)))
    # الحبّة ونصفاها
    hand = LAST["twig_handR_w"]
    if t < 55.4:
        if t >= 54.6:
            items.append((3, berry(*lerp((BRX - 110, GY - 70), (960, GY - 26), rng(t, 54.6, 55.4)), 18)))
    elif t < 56.6:
        items.append((3, berry(960, GY - 26, 18)))
    else:
        sp = rng(t, 56.4, 56.9)
        lx, rx = 960 - 14 * sp, 960 + 14 * sp
        # النصف الأيمن: يدفعه رصّوص إلى غُصين (57.4–58.6)، فيعيده غُصين (59.2–60.6)، ثم يضع الاثنين في يده (61.4–62.4)
        rx += kf(t, [(57.4, 0), (58.6, -110), (59.2, -110), (60.6, 0)]) if t < 61.4 else 0
        if t < 61.4:
            items.append((3, berry(lx, GY - 26, 18, half="L") + berry(rx, GY - 26, 18, half="R")))
        else:
            u = rng(t, 61.4, 62.4)
            p = lerp((960, GY - 26), (hand[0] + 4, hand[1] + 6), u)
            if t < 63.4:
                items.append((3, berry(p[0] - 8, p[1], 18, half="L") + berry(p[0] + 8, p[1], 18, half="R")))
            elif t < 65.6:                                 # الأصابع مغلقة عليها: يظهر طرف أحمر فقط
                items.append((3, f'<circle cx="{hand[0] + 2:.0f}" cy="{hand[1] + 6:.0f}" r="8" fill="{BERRY}" stroke="{INK}" stroke-width="2"/>'))
            else:                                          # تنفتح يده… وتسقط الحبّة على الأرض
                u = rng(t, 65.6, 66.1)
                hx0, hy0 = 846, GY - 150
                items.append((3, berry(hx0 + 30 * u, lerp(hy0, GY - 10, u), 18, half="L") + berry(hx0 + 60 * u, lerp(hy0, GY - 10, u), 18, half="R")))
    # ---------------- رصّوص جالس (وجهه إلى اليسار)
    if t < 56.4:
        pose = Pose(crest=0.4, brow=1, mouth="none", look=(1, 0.5), pupil=0.2, armR=(110, -60), pencil=10)
    elif t < 57.0:                                         # يقسم الحبّة بقلمه
        pose = Pose(crest=0.6, brow=1, mouth="grit", look=(1, 0.8), pupil=0.18, armR=(104, -50), pencil=70)
    elif t < 59.0:                                         # يدفع نصفه إلى غُصين
        pose = Pose(crest=0.6, brow=1, mouth="none", look=(1, 0.3), pupil=0.2, armR=lerp((110, -60), (110, -44), pulse(t, 57.2, 58.8)), pencil=-130, pencil_in="L")
    elif t < 61.2:
        pose = Pose(crest=0.4, brow=1, mouth="none", look=(1, 0.4), pupil=0.2, armR=(110, -60), pencil=-130, pencil_in="L")
    elif t < 63.0:                                         # يضعها في يده
        pose = Pose(crest=0.5, brow=1, mouth="none", look=(1, 0.2), pupil=0.2, armR=lerp((110, -60), (118, -90), pulse(t, 61.2, 63.0)), pencil=-130, pencil_in="L")
    elif t < 66.4:                                         # ينام من التعب
        lid = rng(t, 63.0, 63.8)
        pose = Pose(crest=0.3, brow=0, mouth="none", look=(1, 0.2), lid=lid, pupil=0.2, tilt=-4 * lid, pencil=-130, pencil_in="L")
    elif t < 67.6:                                         # يستيقظ
        pose = Pose(crest=0.3 + 0.3 * rng(t, 66.6, 67.2), brow=0, mouth="none", look=(1, 0.2), lid=1 - rng(t, 66.4, 67.0), pupil=0.2,
                    pencil=-130, pencil_in="L")
    elif t < 69.8:                                         # يقترب ويهزّه
        sh = 10 * math.sin(t * 14) * (1 - rng(t, 68.9, 69.1))
        pose = Pose(crest=0.6, brow=1, mouth="none", look=(1, 0.3 + 0.5 * rng(t, 69.0, 69.6)), pupil=0.18, armR=(118, -110 + sh),
                    pencil=-130, pencil_in="L")
    elif t < 71.0:                                         # يفهم: العرف يذبل
        pose = Pose(crest=0.6 - 0.55 * rng(t, 69.8, 70.8), brow=1, mouth="open" if t < 70.4 else "none", look=(1, 0.8), pupil=0.12,
                    armR=(110, -90), pencil=-130, pencil_in="L")
    else:                                                  # ينحني فوقه ويبكي
        pose = Pose(crest=0.05, brow=1, mouth="none", look=(1, 0.8), lid=1.0, lid2=1.0, pupil=0.2, tilt=12 * rng(t, 71.0, 72.0),
                    armR=(112, -60), pencil=-130, pencil_in="L")
    pose["scarf"] = False
    bx = kf(t, [(66.4, BRX), (67.6, BRX), (68.2, 1040), (70.6, 1040), (71.6, 1000)])
    if 57.0 <= t < 63.0:
        bx = BRX - 60
    if t >= 71.4:                                          # دموع
        for i in range(3):
            u = ((t - 71.4) * 0.8 + i / 3) % 1.0
            ex, ey = bx + 14 * 0.95 - 30, GY + 4 - 150 * 0.95
            items.append((3, f'<path d="M{ex:.0f},{ey + 160 * u:.0f} q-6,10 0,14 q6,-4 0,-14Z" fill="#7FC8F0" stroke="{INK}" stroke-width="1.6" opacity="{1 - u:.2f}"/>'))
    items.append((2, B(bx, pose, t, flip=True, y=GY + 4, k=0.95)))
    b += "".join(s for _, s in sorted(items, key=lambda i: i[0]))
    return b


# ================================================================== المشهد ٤: القبر والغصن (74–100)
MX = 760


def scene_grave(t):
    b = winter_forest(t, morning=1.0, seed=11, snow=0.5)
    items = []
    hole = rng(t, 74.0, 75.6) * (1 - rng(t, 76.6, 77.2))
    if hole > 0:
        b += f'<ellipse cx="{MX}" cy="{GY + 8}" rx="{110 * hole:.0f}" ry="{18 * hole:.0f}" fill="#3A2820" stroke="{INK}" stroke-width="3"/>'
        b += shape(blob(MX - 190, GY - 4, 50 * hole, 22 * hole, seed=4, amp=.15), SOIL, 3)
    if t < 76.6:                                           # غُصين ممدّد على الثلج
        b += G(MX + 380, Pose(leaves=0.0, lid=1.0, lid2=1.0, stump="wrap", look=(0, 0), armL=(-60, -160), armR=(70, -150), dy=0, leaves_on=0),
               t, y=GY - 16, rot=90, grey=1.0)
    if t >= 76.6:
        b += mound(MX, GY + 10, rng(t, 76.6, 77.4))
    grow = rng(t, 85.8, 89.0) + 0.9 * rng(t, 89.4, 93.0)       # 0→1 غصن صغير، 1→1.9 يكبر ويورق
    joy = rng(t, 89.4, 91.0)
    if joy > 0:                                            # تشرق الشمس ويتوقّف الحزن
        b += f'<rect width="{W}" height="{H}" fill="#FFE2A0" opacity="{0.22 * joy:.3f}"/>'
        b += f'<circle cx="1560" cy="260" r="{90 + 10 * math.sin(t * 2):.0f}" fill="#FFD966" opacity="{0.8 * joy:.2f}"/>'
    if t >= 85.6:
        b += place(sprout2(grow, t, joy), MX, GY - 66, 1.6)
        if t < 86.8:                                       # تشقّق وحبيبات تراب
            for i in range(6):
                a_ = i / 6 * math.pi
                d = 60 * rng(t, 85.6, 86.6)
                b += f'<circle cx="{MX + d * math.cos(a_) * 1.4:.0f}" cy="{GY - 66 - d * math.sin(a_):.0f}" r="5" fill="{SOIL}"/>'
    for i, (fx, t0) in enumerate(((MX - 150, 91.0), (MX + 140, 91.5), (MX - 260, 92.2), (MX + 210, 93.0), (MX - 60, 93.6))):
        if t >= t0:                                        # أزهار صغيرة حول القبر
            u = rng(t, t0, t0 + 0.5)
            b += place(flower(u, t + i), fx, GY + 12 - (40 if abs(fx - MX) < 100 else 0), 1.0)
    # الحبّة فوق التراب
    if t >= 79.6:
        u = rng(t, 79.6, 80.4)
        items.append((3, berry(lerp(MX + 160, MX + 46, u), lerp(GY - 130, GY - 72, u), 14)))
    # ---------------- رصّوص: يبقى واقفاً عند القبر
    bk = [(74.0, MX + 120), (78.4, MX + 120), (79.0, MX + 160), (80.6, MX + 160), (82.0, MX + 300)]
    bx, mv, ph = walking(t, bk, 1.0)
    w = bird_walk(ph, 0.6) if mv else {}
    hop = 0.0
    if t < 76.6:                                           # يحفر بقلمه
        dig = math.sin(t * 9)
        pose = Pose(crest=0.1, brow=1, mouth="grit", look=(1, 0.9), pupil=0.2, armR=(106, -50 + 12 * dig), pencil=60 + 20 * dig, tilt=14)
    elif t < 78.4:
        pose = Pose(crest=0.05, brow=1, mouth="none", look=(1, 0.8), lid=0.5, pupil=0.22, pencil=-130, pencil_in="L", tilt=10)
    elif t < 80.6:                                         # يضع الحبّة فوق التراب
        pose = PW(w, crest=0.05, brow=1, mouth="none", look=(1, 0.7), pupil=0.22, armR=lerp((96, -70), (112, -50), pulse(t, 79.0, 80.6)),
                  pencil=-130, pencil_in="L", tilt=8)
    elif t < 84.6:                                         # يقف عند قبره صامتاً، رأسه منحنٍ
        pose = PW(w, crest=0.05, brow=1, mouth="none", look=(1, 0.8), lid=0.7, lid2=0.7, pupil=0.22, pencil=-130, pencil_in="L", tilt=6)
    elif t < 85.8:                                         # يسمع التشقّق
        pose = Pose(crest=0.3 + 0.5 * rng(t, 84.6, 85.0), brow=1, mouth="none", look=(1, 0.6), pupil=0.14, pencil=-130, pencil_in="L")
    elif t < 89.4:                                         # يرى الغصن يخرج… دهشة
        pose = Pose(crest=0.8, brow=1, mouth="open", look=(1, 0.5 - 0.9 * rng(t, 86.0, 89.0)), pupil=0.14, pencil=-130, pencil_in="L",
                    armR=(100, -70))
    else:                                                  # فرح: يقفز ويرفع جناحيه — غُصين عاد
        hop = 46 * abs(math.sin((t - 89.4) * 4.2)) * (1 - rng(t, 98.2, 99.0))
        pose = Pose(crest=1.0, brow=1, mouth="open", look=(1, -0.3), pupil=0.2, lid=0.15, pencil=-130, pencil_in="L",
                    armR=(104, -84), armL=(-112, -170))
    pose["scarf"] = False
    items.append((2, B(bx, pose, t, flip=True, y=GY - hop)))
    b += "".join(s for _, s in sorted(items, key=lambda i: i[0]))
    return b


def sprout2(g, t, joy):
    """غصن غُصين يعود: ساق خضراء بفرعين وورقتيه وطرف الوشاح، ثم يكبر ويورق ويلوّح."""
    if g <= 0:
        return ""
    k1 = min(1.0, g)
    out = sprout(k1, 0, 0, t, leaves=g <= 1.0)
    if g > 1:
        e = g - 1                                          # 0→0.9
        h = 150 + 110 * e
        wave = (18 * math.sin(t * 5)) * joy
        stem = f"M-6,-140 C-8,{-h + 60:.0f} -2,{-h + 20:.0f} 0,{-h:.0f} L10,{-h:.0f} C10,{-h + 30:.0f} 8,{-h + 70:.0f} 6,-140Z"
        out += shape(stem, "#6FAE5A", 3.4)
        out += stroke2(f"M4,{-h + 10:.0f} C-10,{-h - 14:.0f} -24,{-h - 24:.0f} -38,{-h - 26:.0f}", 7, "#6FAE5A")
        out += stroke2(f"M6,{-h + 6:.0f} C16,{-h - 20:.0f} 24,{-h - 36:.0f} 30,{-h - 50:.0f}", 7, "#6FAE5A")
        out += leaf((-38, -h - 26), -150 - wave, 46 + 8 * e)
        out += leaf((30, -h - 50), -80 + wave, 44 + 8 * e)
        for i, (yy, side) in enumerate(((-170, -1), (-200, 1), (-230, -1))):
            if e > 0.2 + 0.2 * i and -h < yy:
                out += leaf((4, yy), (-160 if side < 0 else -20) + 8 * math.sin(t * 3 + i), 30 * min(1, (e - 0.2 - 0.2 * i) * 3))
    return out


def flower(u, t):
    if u <= 0:
        return ""
    s = f'<g transform="scale({u:.2f})">' + line("M0,0 L0,-30", 4, "#5C9A4A")
    for i in range(5):
        a = i * 72 + 10 * math.sin(t)
        s += f'<circle cx="{10 * math.cos(math.radians(a)):.1f}" cy="{-36 + 10 * math.sin(math.radians(a)):.1f}" r="8" fill="#FFB3C7" stroke="{INK}" stroke-width="2"/>'
    return s + f'<circle cx="0" cy="-36" r="6" fill="{SCARF}" stroke="{INK}" stroke-width="2"/></g>'


# ================================================================== الكاميرا واللقطات
SHOTS = [
    (0.0, 1.6, "trap", (600, 860, 3.2), (620, 860, 3.2)),          # أقدام في الثلج: جرّ الساق
    (1.6, 3.0, "trap", (430, 700, 1.9), (450, 700, 1.9)),          # البرد: رصّوص يرتجف
    (3.0, 6.0, "trap", (760, 560, 1.15), (900, 560, 1.15)),         # يمشيان؛ القرقرة
    (6.0, 7.4, "trap", (TX, 520, 3.0), (TX, 510, 3.2)),             # الحبّة الحمراء خلف القضبان
    (7.4, 8.6, "trap", (1180, 600, 1.4), (1230, 600, 1.4)),         # الاقتراب بحذر
    (8.6, 9.6, "trap", (TX, 800, 2.6), (TX, 800, 2.4)),             # طاخ!
    (9.6, 10.6, "trap", (1350, 640, 1.3), (1380, 640, 1.3)),
    (10.6, 13.2, "trap", (1500, 780, 2.2), (1500, 780, 2.3)),       # يضرب الحديد
    (13.2, 15.2, "trap", (1500, 800, 2.6), (1500, 800, 2.7)),       # بمنقاره
    (15.2, 17.0, "trap", (1380, 760, 3.0), (1380, 760, 3.2)),       # يتلوّى، الحبر
    (17.0, 18.6, "trap", (1560, 640, 2.0), (1500, 560, 2.0)),       # يلتفت إلى الحبّة
    (18.6, 20.0, "trap", (1720, 740, 3.0), (1720, 740, 3.1)),       # يتردّد… يخجل
    (20.0, 22.6, "trap", (1300, 560, 1.0), (1300, 560, 1.0)),       # السماء تُظلم
    (22.6, 25.6, "trap", (1300, 780, 2.4), (1300, 780, 2.5)),       # الحجر
    (25.6, 28.0, "trap", (1500, 700, 1.7), (1500, 700, 1.7)),       # يشير له أن يبتعد
    (28.0, 30.6, "trap", (1700, 740, 2.8), (1700, 740, 2.9)),       # يهزّ رأسه رافضاً
    (30.6, 32.4, "trap", (1330, 740, 3.0), (1330, 740, 3.1)),       # ابتسامة غُصين
    (32.4, 34.0, "trap", (1700, 740, 2.6), (1700, 740, 2.6)),
    (34.0, 34.8, "trap", (1330, 680, 2.2), (1330, 660, 2.3)),       # الحجر يرتفع
    (34.8, 37.0, "trap", (1730, 760, 3.6), (1730, 760, 3.8)),       # وجه رصّوص: يغمض عينيه
    (37.0, 38.6, "trap", (1420, 820, 2.6), (1420, 820, 2.6)),       # المصيدة تنفتح
    (38.6, 42.0, "trap", (1480, 760, 2.2), (1480, 760, 2.4)),       # الوشاح ضماداً
    (42.0, 45.6, "escape", (560, 640, 1.5), (760, 640, 1.5)),       # الهرب متعانقين
    (45.6, 48.6, "escape", (960, 540, 1.0), (1000, 540, 1.0)),
    (48.6, 51.6, "escape", (1080, 720, 2.0), (1240, 720, 2.0)),
    (51.6, 54.0, "escape", (1400, 600, 1.2), (1500, 600, 1.25)),    # تجويف الشجرة
    (54.0, 56.4, "hollow", (960, 600, 1.15), (960, 600, 1.15)),
    (56.4, 59.2, "hollow", (960, 780, 2.2), (960, 780, 2.3)),       # يقسمها، يدفع نصفه
    (59.2, 61.4, "hollow", (860, 700, 2.0), (860, 700, 2.0)),       # يعيده
    (61.4, 63.4, "hollow", (900, 740, 2.4), (900, 740, 2.5)),       # يضعها في يده
    (63.4, 65.0, "hollow", (800, 700, 2.4), (780, 690, 2.6)),       # ينظر إلى رصّوص النائم ويبتسم، ثم يغمض عينه
    (65.0, 66.0, "hollow", (840, 740, 1.6), (840, 740, 1.65)),      # تسقط الورقتان وتنفتح يده
    (66.0, 68.0, "hollow", (960, 560, 1.0), (960, 560, 1.0)),       # الصباح
    (68.0, 69.8, "hollow", (1000, 680, 1.8), (1000, 680, 1.8)),
    (69.8, 71.0, "hollow", (620, 820, 2.6), (620, 820, 2.8)),       # ممدّد بلا حركة، الورقتان على الأرض
    (71.0, 74.0, "hollow", (800, 720, 1.7), (800, 720, 1.85)),      # ينحني فوقه ويبكي
    (74.0, 76.6, "grave", (900, 700, 1.4), (900, 700, 1.45)),       # يحفر
    (76.6, 78.4, "grave", (880, 640, 1.2), (880, 640, 1.2)),        # القبر
    (78.4, 80.6, "grave", (820, 790, 2.6), (820, 790, 2.7)),        # الحبّة فوق التراب
    (80.6, 84.6, "grave", (MX + 160, 760, 1.8), (MX + 160, 760, 1.9)),   # يقف عند القبر صامتاً
    (84.6, 85.8, "grave", (MX + 280, 720, 2.4), (MX + 280, 720, 2.4)),   # يسمع التشقّق
    (85.8, 89.4, "grave", (MX, 760, 2.2), (MX + 20, 640, 1.8)),          # الغصن يخرج بورقتيه ووشاحه
    (89.4, 92.0, "grave", (MX + 150, 680, 1.5), (MX + 150, 660, 1.45)),  # فرح: يقفز
    (92.0, 100.0, "grave", (MX + 120, 640, 1.3), (MX + 120, 560, 1.0)),  # الغصن يكبر ويلوّح، والشمس تشرق
]
SCENES = dict(trap=scene_trap, escape=scene_escape, hollow=scene_hollow, grave=scene_grave)


def shot(t):
    for s in SHOTS:
        if s[0] <= t < s[1]:
            return s
    return SHOTS[-1]


def camera(t, s):
    t0, t1, sc, a, b = s
    u = (t - t0) / (t1 - t0)
    cx, cy, z = lerp(a, b, sm(u) if t1 - t0 > 2.5 else u)
    cx = min(max(cx, 960 / z), W - 960 / z)
    cy = min(max(cy, 540 / z), H - 540 / z)
    return cx, cy, z


def overlays(t):
    out = ('<defs><radialGradient id="vg" cx="0.5" cy="0.5" r="0.75"><stop offset="0.6" stop-color="#000" stop-opacity="0"/>'
           '<stop offset="1" stop-color="#000" stop-opacity="0.5"/></radialGradient></defs>'
           f'<rect width="{W}" height="{H}" fill="url(#vg)"/>')
    a = max(1 - rng(t, 0.0, 1.0), rng(t, 99.2, 99.9))
    a = max(a, 1.0 if CUT <= t < CUT + 0.9 else 0.0)            # «طَق» في السواد
    a = max(a, (1 - rng(t, CUT + 0.9, CUT + 1.4)) if CUT + 0.9 <= t < CUT + 1.4 else 0)
    a = max(a, pulse(t, 53.4, 54.4) * 0.95, pulse(t, 73.4, 74.4))
    if a > 0:
        out += f'<rect width="{W}" height="{H}" fill="#000" opacity="{min(1, a):.3f}"/>'
    return out


def shake(t):
    s = 9 * pulse(t, 8.6, 9.2) + 3 * pulse(t, 10.6, 13.2) + 4 * pulse(t, 37.0, 37.4) + 3 * pulse(t, 85.6, 86.6)
    return (s * math.sin(t * 61), s * math.cos(t * 47))


def frame(t):
    s = shot(t)
    world = SCENES[s[2]](t)
    cx, cy, z = camera(t, s)
    sx, sy = shake(t)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="{INK}"/>'
            f'<g transform="translate({960 + sx:.1f},{540 + sy:.1f}) scale({z:.4f}) translate({-cx:.1f},{-cy:.1f})">{world}</g>{overlays(t)}</svg>')


EVENTS = sorted([
    (0.0, "wind"), (0.2, "drag"), (1.6, "shiver"), (3.0, "walk"), (4.4, "growl"), (6.0, "berry"), (7.4, "tiptoe"),
    (8.6, "snap"), (9.0, "fall"), (9.6, "run"), (10.6, "hits"), (13.2, "beak"), (15.2, "pain"), (17.0, "look_berry"), (18.6, "shame"),
    (20.0, "dusk"), (22.6, "stone"), (25.6, "away"), (28.0, "no"), (30.6, "smile"), (34.0, "raise"), (34.8, "eyes_shut"),
    (CUT, "crack"), (37.0, "open"), (37.3, "cage_fall"), (38.6, "scarf"), (40.6, "tie"), (42.0, "escape"), (44.6, "stumble"),
    (47.8, "stumble"), (50.8, "stumble"), (53.4, "enter"), (54.0, "hollow"), (54.6, "berry_out"), (56.4, "split"), (57.4, "push"),
    (59.2, "push_back"), (61.4, "give"), (63.4, "close"), (65.0, "leaf_fall"), (65.6, "berry_drop"), (69.0, "topple"), (63.0, "sleep"), (66.0, "morning"), (68.2, "shake"), (69.8, "realize"),
    (71.0, "hug"), (74.0, "dig"), (76.6, "mound"), (79.6, "place_berry"), (84.6, "ground_crack"), (85.8, "sprout"),
    (89.4, "joy"), (91.0, "flowers"), (92.0, "wave"), (99.2, "end")])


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
        SK.report("آخر غصن (كل 0.1 ث)")
    elif mode == "--events":
        json.dump(EVENTS, open(f"{S}/events.json", "w"))
        print(len(EVENTS))
