"""«البئر الذي لا يعكس الوجوه» — الحلقة 3 لرصّوص وغُصين (100 ث أفقية، بتعليق راوٍ واحد).
python3 render.py --still 1,9,30   |  --frames A B  |  --check  |  --events"""
import math, os, sys, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from elements import *

FPS, DUR = 30, 100.0
S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/bir"
GY = 906
BK, TK = 1.0, 0.78
HK, HTK = 0.82, 0.66          # المقاس داخل القاعة
FY = 900                       # أرض القاعة
WELL = 960
RIM = GROUND + 20 - 158       # سطح حافة البئر
RIMF = GROUND + 20 - 134      # الحافة الأمامية (حيث يقف من يقفز)
DOOR = (1360, FY)             # الباب المرسوم في القاعة
SQDOOR = (1440, GY)           # الباب نفسه في الساحة
CREA = 1580                   # مكان المخلوق في القاعة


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
    """0→1→0 بين a وb."""
    return math.sin(math.pi * max(0.0, min(1.0, (t - a) / (b - a)))) if b > a else 0.0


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
    x = kf(t, keys, ease=False)
    moving = any(t0 < t < t1 and v0 != v1 for (t0, v0), (t1, v1) in zip(keys, keys[1:]))
    return x, moving, t * 2 * math.pi * rate


def going_left(t, keys):
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t0 < t < t1 and v1 != v0:
            return v1 < v0
    return None


def stair_y(x):
    """أرض القاعة مع الدرج النازل من فتحة البئر (أعلى اليسار)."""
    return min(FY, 120 + max(0.0, x - 100) * 60 / 70)


def glow(x, y, r, col=FLAME, a=0.25):
    return (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.0f}" fill="{col}" opacity="{a * 0.5:.3f}"/>'
            f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r * 0.55:.0f}" fill="{col}" opacity="{a * 0.6:.3f}"/>')


def notes_flow(x0, y0, x1, y1, a, z, t, col=CREAM, k=1.1):
    if not a <= t < z:
        return ""
    u = (t - a) / (z - a)
    op = min(1, u * 5) * min(1, (1 - u) * 4)
    return f'<g opacity="{op:.2f}">{tune_notes(lerp(x0, x1, u), lerp(y0, y1, u), k, col, 3, t)}</g>'


# ================================================================== المشهد ١: القرية عند منتصف الليل (0–21.4)
FOLK_IN = [(0.6, 640, 470, 4.4, 1), (1.0, 1320, 1140, 4.8, 3)]     # (بدء، من، إلى بابه، وصول، اللون)


def scene_village(t):
    hour = kf(t, [(0, 11.955), (4.6, 12.0)], ease=False) if t < 4.6 else (12.0 if t < 8.4 else 12.07)
    lit = 1 - rng(t, 5.4, 7.6)
    b = village_bg(t, hour=hour, lit=lit)
    items = []
    # شمعيّان يعودان إلى بيتيهما قبل منتصف الليل (عيونهما مغمضة مطمئنة)
    for (a, x0, x1, z, c) in FOLK_IN:
        if t < z + 0.8:
            x = kf(t, [(a, x0), (z, x1)], ease=False)
            hop = -6 * abs(math.sin(t * 7)) if a < t < z else 0
            op = 1 - rng(t, z, z + 0.7)
            items.append((0.5, f'<g opacity="{op:.2f}">' + place(candle_folk(c, t, bowl=False), x, GY + hop, 0.62) + '</g>'))
    stain = rng(t, 9.3, 10.4)
    b += well(t, stain=stain)
    # ---------------- رصّوص
    bk = [(0, 340), (11.0, 340), (12.6, 700), (19.4, 700)]
    bx, mv, ph = walking(t, bk, 1.8)
    by = GY
    w = bird_walk(ph, 0.9) if mv else {}
    if t < 9.3:
        pose = Pose(crest=0.4 + 0.2 * math.sin(t), brow=0, mouth="none", look=kf(t, [(6.4, (1, -0.2)), (7.4, (1, -0.5)), (8.4, (0.3, -0.2))]), pupil=0.2,
                    pencil=-130, pencil_in="L")
    elif t < 11.0:
        pose = Pose(crest=1.0, brow=1, mouth="none", look=(1, 0.3), pupil=0.13, dy=-8 * pulse(t, 10.4, 10.7), pencil=-130, pencil_in="L")
    elif t < 12.6:
        pose = PW(w, crest=0.8, brow=1, mouth="none", look=(1, 0.2), pupil=0.18)
    elif t < 17.0:                                         # ينحني فوق الماء
        tl = 18 * rng(t, 12.8, 13.4)
        pose = Pose(crest=0.8 - 0.4 * rng(t, 15.0, 16.0), brow=1, mouth="none", look=(1, 1), pupil=0.15, tilt=tl,
                    armR=(100, -60), pencil=-20)
    elif t < 19.4:                                         # يلتفت إلى غُصين وهو يقرّب عينه
        pose = Pose(crest=0.6, brow=1, mouth="none", look=(1, -0.1), pupil=0.2, armR=(100, -60), pencil=-20)
    elif t < 19.9:                                         # يقفز إلى منتصف الحافة الأمامية (القلم تحت جناحه)
        u = rng(t, 19.4, 19.9)
        bx, by = lerp(700, WELL, u), lerp(GY, RIMF, u) - 80 * math.sin(math.pi * u)
        pose = Pose(crest=0.8, brow=1, mouth="grit", look=(1, 0.4), pupil=0.15, ankles=[(-30, -24), (34, -24)], pencil=-160, pencil_in="L")
    elif t < 20.4:                                         # ينظر إلى الأسفل حيث يختفي الحبر
        bx, by = WELL, RIMF
        pose = Pose(crest=0.7, brow=1, mouth="none", look=(0.3, 1), pupil=0.14, pencil=-160, pencil_in="L")
    else:                                                  # يقفز إلى الداخل: يختفي خلف الحافة الأمامية
        u = rng(t, 20.4, 20.85)
        bx, by = WELL, RIMF - 40 * math.sin(math.pi * min(1, u * 2.2)) + 340 * max(0, u - 0.45) / 0.55
        pose = Pose(crest=1.0, brow=1, mouth="open", look=(0, 1), pupil=0.15, ankles=[(-30, -24), (34, -24)], pencil=-160 + 60 * rng(t, 20.4, 20.55), pencil_in="L")
    if t < 20.9:
        items.append((3 if t >= 19.4 else 2, B(bx, pose, t, y=by)))
    # ---------------- غُصين
    gk = [(0, 530), (11.2, 530), (13.0, 1250), (20.5, 1250), (20.9, 1190)]
    gx, mv, ph = walking(t, gk, 1.8)
    gy = GY
    w = twig_walk(ph, 0.8) if mv else {}
    gflip = False
    if t < 9.3:
        gp = Pose(leaves=0.4, look=kf(t, [(6.4, (1, -0.1)), (8.0, (1, 0.3))]), lid=0.25, armL=(-60, -160), armR=(70, -170))
    elif t < 11.2:
        gp = Pose(leaves=0.0, look=(1, 0.3), lid=0.0, pupil=0.18, dy=-10 * pulse(t, 10.5, 10.8), armL=(-60, -160), armR=(70, -170))
    elif t < 13.0:
        gp = PW(w, leaves=0.2, look=(1, 0), lid=0.1)
    elif t < 20.5:                                         # ينحني ويقرّب عينه من الماء كثيراً (لقطة كوميدية)
        lean = rng(t, 16.9, 17.5) * (1 - rng(t, 19.0, 19.6))
        gp = Pose(leaves=0.3 + 0.5 * lean, look=(1, 0.6 + 0.4 * lean), lid=0.0, pupil=0.3 - 0.14 * lean, tilt=24 * lean + 4,
                  armR=(110, -150) if 18.6 < t < 19.4 else (84, -190))
        gflip = True
    elif t < 20.9:                                         # ينتظر قليلاً ثم يركض نحو البئر
        gp = PW(w, leaves=1.0, look=(-1, 0.4), lid=0.0, pupil=0.15)
        gflip = True
    elif t < 21.15:                                        # يقفز إلى الحافة بعد أن اختفى رصّوص
        u = rng(t, 20.9, 21.15)
        gx, gy = lerp(1190, WELL + 60, u), lerp(GY, RIMF, u) - 60 * math.sin(math.pi * u)
        gp = Pose(leaves=1.0, look=(-1, 0.6), lid=0.0, pupil=0.12, ankles=[(-34, -70), (34, -70)])
        gflip = True
    else:                                                  # يغمض عينه ويقفز
        u = rng(t, 21.15, 21.4)
        gx, gy = WELL + 60, RIMF - 30 * math.sin(math.pi * min(1, u * 2.5)) + 360 * max(0, u - 0.4) / 0.6
        gp = Pose(leaves=1.0, lid=1.0, armL=(-70, -320), armR=(80, -320))
        gflip = True
    if t < 21.4:
        items.append((3 if t >= 20.9 else 1, G(gx, gp, t, y=gy, flip=gflip)))
    items.sort(key=lambda i: i[0])
    b += "".join(s for k, s in items if k < 3)
    if t < 11.0:
        b += barrel(400, GY, 1.7)
    top = [s for k, s in items if k >= 3]
    if top:                                                # من يقف على الحافة أو يقفز: يُقصّ تحت الحافة الأمامية
        y0, y1 = GROUND + 20 - 152, GROUND + 20 - 128
        clip = (f'<clipPath id="wc"><path d="M-100,-100 H{W + 100} V{H + 100} H{WELL + 190} V{y0} '
                f'Q{WELL},{y1 + 22} {WELL - 190},{y0} V{H + 100} H-100Z"/></clipPath>')
        b += f'<defs>{clip}</defs><g clip-path="url(#wc)">{"".join(top)}</g>'
    return b


def scene_water(t):
    """داخل البئر: الماء يعكس القمر فقط."""
    rip = rng(t, 18.7, 18.9) if t > 18 else 0.25
    b = water_view(t, ripple=rip)
    if 18.5 < t < 19.4:                                    # إصبع غُصين يلمس الماء (حقيقي من فوق، بلا انعكاس)
        u = pulse(t, 18.5, 19.4)
        tip = (900, lerp(-40, 590, u))
        b += line(f"M1010,-60 Q960,{tip[1] * 0.5:.0f} {tip[0]},{tip[1]:.0f}", 26 + OUT, INK) + line(f"M1010,-60 Q960,{tip[1] * 0.5:.0f} {tip[0]},{tip[1]:.0f}", 26, TWIG)
    return b


# ================================================================== المشهد ٢: الدرج وقاعة الوجوه (21.4–72)
FOLK_D = [(44.0, 1000, 1), (44.6, 1110, 0), (45.2, 1210, 2), (45.8, 900, 3)]     # (بدء النزول، مكان الوقوف، اللون)
ELDER_D = (46.4, 1300)


def stair_walker(t, a, x_end, rate=1.0, speed=230.0):
    """موضع من ينزل الدرج: يبدأ عند الفتحة (x=60) ويمشي حتى x_end."""
    x = min(x_end, 60 + max(0.0, t - a) * speed * rate)
    return x, stair_y(x), (a < t and x < x_end)


def scene_hall(t):
    b = stairs_hall(t)
    # وجه جديد مرسوم فوق المخلوق تمحوه الممحاة
    b += wall_face(1660, 330, 1.25, rng(t, 48.4, 50.6))
    # نور خافت من فتحة البئر + ظلام القاعة
    b += f'<defs><radialGradient id="hd" cx="0.12" cy="0.1" r="1.0"><stop offset="0" stop-color="#000" stop-opacity="0"/>' \
         f'<stop offset="0.55" stop-color="#000" stop-opacity="0.35"/><stop offset="1" stop-color="#000" stop-opacity="0.7"/></radialGradient></defs>'
    b += f'<rect width="{W}" height="{H}" fill="url(#hd)"/>'
    items = []
    # ---------------- المخلوق
    bow = kf(t, [(0, 1.0), (30.2, 1.0), (32.0, 0.0), (49.6, 0.0), (50.6, 0.6), (53.0, 0.6), (55.0, 0.0)])
    lk = (-1, 0.1) if t < 39 else ((-1, -0.4) if t < 46 else ((-1, 0.2) if t < 56 else (-1, 0)))
    pt = None
    if 38.8 <= t < 40.6:
        pt = lerp((70, -200), (24, -400), rng(t, 38.8, 39.4))            # يشير إلى وجهه
    elif 40.6 <= t < 43.2:
        pt = lerp((24, -400), (-150, -460), rng(t, 40.6, 41.2))         # ثم إلى الوجوه الممحوّة
    elif 56.4 <= t < 62.0:
        pt = (130, -250)                                                 # يمدّ ذراعه فتظهر الريشة
    ink = 0.6 + 0.4 * rng(t, 49.6, 50.6)
    lid = 1.0 - 0.75 * rng(t, 31.0, 32.0) if t < 33 else (0.25 + 0.5 * rng(t, 49.6, 50.4) * (1 - rng(t, 54.0, 55.0)))
    fade = rng(t, 27.6, 30.4)
    cre = place(paper_creature(t, ink=ink, look=(-lk[0], lk[1]), arms=0.0, mouth=0.4 if 30 < t < 33 else 0.0, bow=bow, lid=lid, point=pt), CREA, FY + 6, 1.15, flip=True)
    items.append((1, f'<g opacity="{0.25 + 0.75 * fade:.2f}">{cre}</g>'))
    # ---------------- رصّوص
    if t < 43.0:
        bx, by, mv = stair_walker(t, 21.6, 1120, 1.0, 260)
        bfl = False
    else:
        bx, mv0, ph = walking(t, [(43.0, 1120), (44.0, 620), (54.0, 620), (55.4, 1180)], 1.8)
        by, mv, bfl = FY, mv0, t < 44.0
    ph = t * 2 * math.pi * 1.8
    w = bird_walk(ph, 0.8) if mv else {}
    pose = Pose(crest=0.7, brow=1, mouth="none", look=(1, 0.3), pupil=0.2)
    if t < 27.6:
        pose = PW(w, crest=0.6, brow=1, mouth="none", look=(0.3, -0.8) if 24 < t < 27.6 else (1, 0.4), pupil=0.2)
    elif t < 30.2:                                         # صوت يسبق صاحبه: يتجمّد
        pose = Pose(crest=1.0, brow=1, mouth="none", look=(1, 0), pupil=0.12, dy=-6 * pulse(t, 27.7, 28.0))
    elif t < 38.8:
        pose = Pose(crest=0.9, brow=1, mouth="none", look=(1, -0.3), pupil=0.15 if t < 35.4 else 0.24, lid=0.0)
    elif t < 43.0:
        pose = Pose(crest=0.7, brow=1, mouth="none", look=(1, -0.6) if t < 40.6 else (-0.4, -0.9), pupil=0.2)
    elif t < 44.0:
        pose = PW(w, crest=0.9, brow=1, mouth="grit", look=(1, 0), pupil=0.15)
    elif t < 54.0:                                         # مختبئ تحت الدرج
        pose = Pose(crest=0.3, brow=1, mouth="none", look=(1, -0.2) if t < 48 else (1, -0.1), pupil=0.16 if 48.4 < t < 51 else 0.22,
                    dy=10, lid=0.1)
    elif t < 55.4:
        pose = PW(w, crest=0.6, brow=1, mouth="none", look=(1, 0), pupil=0.2)
    elif t < 59.0:
        pose = Pose(crest=0.6, brow=1, mouth="none", look=(1, -0.4), pupil=0.2)
    elif t < 62.0:                                         # ينظر إلى ريشه
        pose = Pose(crest=0.6 - 0.5 * rng(t, 60.4, 61.2), brow=1, mouth="none", look=(1, 0.7), pupil=0.15,
                    armR=(110, -96), pencil=-130, pencil_in="L")
    elif t < 64.0:                                         # يرفع القلم
        pose = Pose(crest=1.0, brow=-1, mouth="grit", look=(1, -0.3), pupil=0.15, armR=lerp((110, -96), (86, -170), rng(t, 62.0, 62.6)), pencil=-70)
    elif t < 67.2:                                         # يُصغي إلى غُصين وينظر إلى الدرج
        pose = Pose(crest=0.8, brow=1, mouth="none", look=(-1, -0.8) if t < 65.6 else (-1, 0.1), pupil=0.2, armR=(90, -150), pencil=-70)
        bfl = False
    elif t < 68.6:                                         # يشير بالقلم إلى الوجوه الممحوّة
        pose = Pose(crest=0.9, brow=1, mouth="none", look=(0.6, -1), pupil=0.18, armR=(76, -168), pencil=-100)
    elif t < 71.6:                                         # يرسم الباب
        osc = math.sin(t * 9)
        pose = Pose(crest=1.0, brow=-1, mouth="grit", look=(1, -0.4), pupil=0.15, armR=(104 + 6 * osc, -110 + 30 * osc), pencil=-30)
    else:
        pose = Pose(crest=1.0, brow=1, mouth="open", look=(1, -0.2), pupil=0.14)
    items.append((2, B(bx, pose, t, flip=bfl, y=by, k=HK)))
    # ---------------- غُصين
    if t < 43.0:
        gx, gy, mv = stair_walker(t, 22.6, 960, 1.0, 230)
        gfl = False
    else:
        gx, mv0, ph = walking(t, [(43.0, 960), (44.0, 500), (54.0, 500), (55.6, 1000), (62.2, 1000), (62.8, 1050)], 1.8)
        gy, mv, gfl = FY, mv0, False
    w = twig_walk(t * 2 * math.pi * 1.8, 0.8) if mv else {}
    if t < 27.6:
        gp = PW(w, leaves=0.2, look=(1, 0.5) if t < 24 else (0.2, -0.9), lid=0.1)
    elif t < 30.2:
        gp = Pose(leaves=0.0, look=(1, 0), lid=0.0, pupil=0.14, dy=-8 * pulse(t, 27.8, 28.1))
    elif t < 36.6:
        gp = Pose(leaves=0.0, look=(1, -0.3), lid=0.0, pupil=0.16)
    elif t < 38.8:                                         # عينه تتنقّل بين رصّوص والمخلوق
        gp = Pose(leaves=0.1, look=(1, -0.3) if int((t - 36.6) / 0.45) % 2 == 0 else (1, 0.2), lid=0.0, pupil=0.2)
    elif t < 43.0:
        gp = Pose(leaves=0.1, look=(-0.2, -0.9) if t > 40.8 else (1, -0.4), lid=0.1, pupil=0.2)
    elif t < 44.0:
        gp = PW(w, leaves=0.0, look=(-1, 0), lid=0.0, pupil=0.15)
    elif t < 54.0:
        gp = Pose(leaves=0.0, look=(1, -0.2), lid=0.3 if 48.4 < t < 51 else 0.1, pupil=0.2, dy=8,
                  armL=(-80, -190), armR=(70, -200))
    elif t < 55.6:
        gp = PW(w, leaves=0.2, look=(1, 0), lid=0.1)
    elif t < 62.2:
        gp = Pose(leaves=0.2, look=(1, -0.2), lid=0.2)
    elif t < 64.4:                                         # يمسك جناح رصّوص: انتظر!
        gp = PW(w, leaves=0.0, brow=-1, look=(1, -0.2), lid=0.0, pupil=0.16, armR=(84, -176) if t > 62.8 else (84, -190))
    elif t < 67.2:                                         # يشير إلى الدرج حيث ذهب أهل القرية
        gp = Pose(leaves=0.0, brow=-1, look=(-1, -0.8), lid=0.0, pupil=0.18, armL=(-60, -306), armR=(84, -176))
    elif t < 71.6:
        gp = Pose(leaves=0.2 + 0.6 * rng(t, 70.4, 71.4), look=(1, -0.3), lid=0.1, pupil=0.2)
    else:
        gp = Pose(leaves=1.0, look=(1, -0.2), lid=0.0, pupil=0.14)
    items.append((1.5, G(gx, gp, t, y=gy, k=HTK, flip=gfl)))
    # ---------------- أهل القرية الشمعيّون والكبير
    if 43.6 <= t < 57.0:
        for i, (a, xe, c) in enumerate(FOLK_D):
            back = rng(t, 51.8 + i * 0.3, 52.2 + i * 0.3)
            if t < 51.8:
                x, y, mv = stair_walker(t, a, xe, 1.0, 300)
            else:                                          # يعودون صاعدين الدرج
                x = max(60.0, xe - max(0.0, t - (51.8 + i * 0.3)) * 320)
                y, mv = stair_y(x), True
            hop = -5 * abs(math.sin(t * 8 + i)) if mv else 0
            op = (1 - rng(t, 55.6, 56.6)) * min(1.0, (t - a) * 2)
            if op > 0:
                folk = place(candle_folk(c, t, bowl=True, look=(1, 0)), x, y + hop, 0.7)
                items.append((0.8, f'<g opacity="{op:.2f}">{folk}</g>' + glow(x, y - 150, 70, FLAME, 0.2 * op)))
        a, xe = ELDER_D
        if t < 52.6:
            x, y, mv = stair_walker(t, a, xe, 1.0, 330)
        else:
            x = max(60.0, xe - max(0.0, t - 52.6) * 340)
            y, mv = stair_y(x), True
        op = (1 - rng(t, 56.0, 57.0)) * min(1.0, max(0.0, t - a) * 2)
        if op > 0:
            el = place(elder(t, book=1.0, erase=rng(t, 48.4, 50.6) if t < 51.0 else 0.0, lean=1.0), x, y, 0.78)
            items.append((0.9, f'<g opacity="{op:.2f}">{el}</g>' + glow(x, y - 270, 90, FLAME, 0.22 * op)))
    if 42.8 <= t < 46.0:
        b0 = rng(t, 42.8, 44.2) * (1 - rng(t, 45.0, 46.0))
        items.append((0.7, glow(170, 110, 160, FLAME, 0.35 * b0)))
    # ---------------- الباب المرسوم
    if t >= 68.6:
        items.append((0.4, drawn_door(rng(t, 68.6, 71.6), *DOOR, glow=rng(t, 71.4, 71.9))))
    b += "".join(s for _, s in sorted(items, key=lambda i: i[0]))
    if 43.0 <= t < 55.6:                                   # ظلّ تحت الدرج يُخفيهما
        b += f'<path d="M300,{FY} L300,{stair_y(300) + 24:.0f} L860,{stair_y(860) + 24:.0f} L860,{FY}Z" fill="#000" opacity="0.38"/>'
    return b


# ================================================================== المشهد ٣: الساحة (72–86)
SQ_FOLK = [(150, 0), (300, 2), (450, 1), (620, 3), (1820, 0)]
ELDER_SQ = 790


def scene_square(t):
    por = rng(t, 76.6, 83.8)
    bell = 1.0 if t < 74.4 else 0.0
    b = village_bg(t, hour=12.0 if t < 74.4 else 12.3, lit=0.0, portraits=por)
    b += well(t, stain=1.0)
    b += drawn_door(1.0, *SQDOOR, glow=0.9 - 0.5 * rng(t, 74.6, 76.0))
    items = []
    # أهل القرية: عيون مغمضة، ثم يفتحونها واحداً واحداً مع كل لحن
    for i, (x, c) in enumerate(SQ_FOLK):
        op_t = 77.4 + i * 1.35
        sad = 1.0 if t >= op_t else 0.0
        items.append((0.5, place(candle_folk(c, t, bowl=True, sad=sad, look=(1 if x < 1100 else -1, 0)), x, GY, 0.82)))
        if t >= op_t:                                      # لحظة التذكّر: وهج لهب
            items.append((0.6, glow(x, GY - 200, 110, FLAME, 0.5 * (1 - rng(t, op_t, op_t + 1.2)))))
    # الكبير: يسقط السجلّ من يده
    drop = rng(t, 84.0, 84.6)
    items.append((0.55, place(elder(t, book=1.0 if t < 84.0 else 0.0, lean=1.0 + 0.6 * drop), ELDER_SQ, GY, 0.9)))
    if t >= 84.0:
        u = rng(t, 84.0, 84.5)
        bx0, by0 = ELDER_SQ - 108, GY - 135
        items.append((0.56, place(shape("M-60,-10 L60,-14 L64,8 L-56,12Z", PAPERW, 3) + line("M0,-12 v22", 2), bx0 - 20 * u, lerp(by0, GY - 8, u), 0.9, rot=lerp(0, -8, u))))
    # المخلوق يخرج من الباب ويصفّر الأسماء
    cx, mv, ph = walking(t, [(72.6, SQDOOR[0]), (75.0, 1150)], 1.4)
    cop = rng(t, 72.6, 73.4) * (1 - rng(t, 84.6, 86.0))
    arms = rng(t, 76.0, 76.6) * (1 - rng(t, 83.4, 84.2))
    look = (-1, -0.4) if t < 83.6 else (1, 0)
    cre = place(paper_creature(t, ink=0.8, look=(-look[0], look[1]), arms=arms, mouth=arms, bow=0.0, lid=0.2), cx, GY + (-6 * abs(math.sin(ph)) if mv else 0), 1.0, flip=True)
    if cop > 0:
        items.append((1, f'<g opacity="{cop:.2f}">{cre}</g>'))
    # رصّوص وغُصين
    bx, mv, ph = walking(t, [(73.4, SQDOOR[0]), (74.8, 1620)], 1.8)
    w = bird_walk(ph, 0.8) if mv else {}
    bop = rng(t, 73.4, 73.8)
    if t < 76.0:
        pose = PW(w, crest=0.8, brow=1, mouth="none", look=(1, 0) if mv else (-1, 0), pupil=0.2)
    elif t < 84.0:
        pose = Pose(crest=0.6 + 0.4 * por, brow=1, mouth="none", look=(-1, -0.6) if int(t / 1.35) % 2 else (-1, 0), pupil=0.2)
    else:
        pose = Pose(crest=0.7, brow=1, mouth="none", look=(-1, 0), pupil=0.15)
    items.append((2, B(bx, pose, t, flip=not mv, op=bop)))
    gx, mv, ph = walking(t, [(73.8, SQDOOR[0]), (75.2, 1740)], 1.8)
    w = twig_walk(ph, 0.8) if mv else {}
    gop = rng(t, 73.8, 74.2)
    gp = PW(w, leaves=0.5 + 0.4 * por, look=(1, 0) if mv else (-1, -0.4), lid=0.1, pupil=0.2)
    items.append((1.5, G(gx, gp, t, op=gop)))
    b += "".join(s for _, s in sorted(items, key=lambda i: i[0]))
    # ألحان الأسماء: من فم المخلوق إلى الجدران
    HX = [(760, 560), (180, 600), (1820, 600), (470, 520), (1140, 540)]
    for i, (hx, hy) in enumerate(HX):
        a = 76.4 + i * 1.4
        b += notes_flow(cx - 40, GY - 460, hx, hy, a, a + 1.4, t, CREAM, 1.5)
    return b


# ================================================================== المشهد ٤: الفجر ثم الليل عند حافة الغابة (86–100)
def scene_dawn(t):
    night = t >= 93.6
    b = place(dawn_forest(t, moon=night), 0, 0)
    if night:
        b += f'<rect width="{W}" height="{H}" fill="#0B1030" opacity="0.62"/>'
        b += f'<circle cx="1560" cy="170" r="70" fill="{CREAM}" opacity="0.18"/>'
    else:
        b += f'<rect width="{W}" height="{H}" fill="#FFC85A" opacity="{0.10 * rng(t, 86, 90):.2f}"/>'
    items = []
    if not night:
        bx, mv, ph = walking(t, [(86.0, 300), (88.4, 760)], 1.6)
        w = bird_walk(ph, 0.8) if mv else {}
        if t < 88.4:
            pose = PW(w, crest=0.4, brow=0, mouth="none", look=(1, 0.2), pupil=0.22, lid=0.3)
        elif t < 90.6:
            pose = Pose(crest=0.4, brow=0, mouth="none", look=(1, 0.4), pupil=0.22, lid=0.3)
        else:                                              # ينظر إلى يده الملطّخة بالحبر… ولا يجيب
            pose = Pose(crest=0.4 - 0.3 * rng(t, 91.4, 92.4), brow=1, mouth="none", look=(1, 0.8), pupil=0.24,
                        armR=(110, -96), pencil=-130, pencil_in="L", lid=0.1)
        items.append((2, B(bx, pose, t, k=1.1)))
        if t >= 90.6:
            hx, hy = LAST["bird_hand_w"]
            items.append((3, ink_drip(hx, hy + 2, 36, 9, t) + f'<circle cx="{hx - 6:.0f}" cy="{hy - 8:.0f}" r="11" fill="{INKC}"/>'))
        gx, mv, ph = walking(t, [(86.0, 620), (88.4, 1100)], 1.6)
        w = twig_walk(ph, 0.8) if mv else {}
        if t < 88.4:
            gp = PW(w, leaves=0.4, look=(1, 0), lid=0.3)
        else:
            gp = Pose(leaves=0.3, look=(-1, 0.1), lid=0.3, pupil=0.24, armL=(-70, -180) if t > 89.2 else (-84, -190))
        items.append((1, G(gx, gp, t, k=0.85)))
    else:
        wake = rng(t, 98.0, 98.4)
        pose = Pose(crest=0.2 + 0.6 * wake, mouth="none", lid=1.0 - wake, lid2=1.0, look=(-1, 0), pupil=0.2,
                    tilt=-6 + 2 * math.sin(t * 1.6) if t < 98 else -2, dy=2 * math.sin(t * 1.6))
        items.append((2, B(820, pose, t, k=1.1)))
        items.append((1, G(1180, Pose(leaves=0.2, lid=1.0, tilt=4 * math.sin(t * 1.3), look=(0, 0)), t, k=0.85)))
    b += "".join(s for _, s in sorted(items, key=lambda i: i[0]))
    # البئر يصفّر اسمه كاملاً: نغمات طويلة تأتي من بعيد
    if night:
        b += notes_flow(180, 420, 560, 540, 95.0, 98.2, t, CREAM, 1.3)
        b += notes_flow(60, 360, 420, 470, 95.8, 98.8, t, CREAM, 1.0)
    return b


# ================================================================== الكاميرا واللقطات
SHOTS = [
    (0.0, 3.0, "village", (960, 470, 1.0), (960, 520, 1.12)),         # القرية المطمئنة
    (3.0, 4.6, "village", (1060, 640, 1.5), (1080, 640, 1.55)),       # شمعيّ يدخل بيته
    (4.6, 6.4, "village", (1560, 440, 2.6), (1560, 430, 2.8)),        # الساعة 12 والجرس
    (6.4, 9.3, "village", (960, 560, 1.0), (960, 580, 1.05)),         # النوافذ تنطفئ؛ الاثنان خلف البرميل
    (9.3, 10.4, "village", (1050, 760, 3.4), (1050, 760, 3.7)),       # اللطخة الجديدة
    (10.4, 11.0, "village", (440, 730, 2.4), (440, 730, 2.4)),        # ردّة فعلهما
    (11.0, 13.0, "village", (820, 640, 1.25), (860, 640, 1.25)),
    (13.0, 15.0, "village", (820, 700, 2.0), (840, 700, 2.15)),       # رصّوص ينحني
    (15.0, 17.0, "water", (960, 560, 1.0), (960, 560, 1.12)),         # الماء: القمر فقط
    (17.0, 18.5, "village", (1180, 650, 2.4), (1160, 680, 2.9)),      # غُصين يقرّب عينه
    (18.5, 19.4, "water", (960, 560, 1.12), (960, 560, 1.12)),
    (19.4, 21.4, "village", (960, 640, 1.5), (960, 680, 1.7)),        # القفز إلى البئر
    (21.4, 24.4, "hall", (520, 420, 1.35), (640, 520, 1.35)),         # الدرج الذي لا يعرفه أحد
    (24.4, 27.6, "hall", (360, 380, 1.9), (1300, 380, 1.9)),          # الوجوه الممحوّة
    (27.6, 30.2, "hall", (1100, 620, 1.3), (1140, 620, 1.35)),        # صوت يسبق صاحبه
    (30.2, 33.0, "hall", (1560, 560, 1.6), (1560, 520, 1.75)),        # يرفع رأسه
    (33.0, 35.4, "hall", (1590, 420, 4.2), (1590, 420, 4.5)),         # عيناه…
    (35.4, 36.6, "hall", (1140, 740, 4.6), (1140, 740, 4.8)),         # …عينا رصّوص
    (36.6, 38.8, "hall", (1200, 640, 1.5), (1200, 640, 1.5)),
    (38.8, 43.0, "hall", (1300, 520, 1.25), (1200, 500, 1.2)),        # يشير إلى وجهه ثم إلى الجدار
    (43.0, 44.6, "hall", (300, 300, 1.8), (380, 360, 1.8)),           # نور الشموع على الدرج
    (44.6, 48.4, "hall", (900, 560, 1.05), (960, 560, 1.05)),         # الشمعيّون ينزلون
    (48.4, 50.8, "hall", (1240, 650, 2.6), (1240, 650, 2.8)),         # الكبير يمحو
    (50.8, 52.0, "hall", (1660, 360, 2.8), (1660, 360, 2.9)),         # الوجه على الجدار يُمحى
    (52.0, 54.0, "hall", (1040, 640, 1.6), (1060, 640, 1.6)),         # يبتسمون مغمضي العيون
    (54.0, 56.4, "hall", (760, 740, 2.0), (980, 740, 2.0)),           # الاثنان تحت الدرج
    (56.4, 59.0, "hall", (1470, 610, 4.0), (1470, 610, 4.3)),         # الريشة الزرقاء
    (59.0, 61.0, "hall", (1220, 760, 3.0), (1220, 760, 3.2)),         # ينظر إلى ريشه
    (61.0, 62.0, "hall", (1470, 610, 4.3), (1470, 610, 4.6)),
    (62.0, 64.4, "hall", (1140, 680, 2.0), (1120, 680, 2.1)),         # يرفع القلم… ويُمسك
    (64.4, 67.2, "hall", (700, 500, 1.15), (760, 520, 1.15)),         # يشير إلى الدرج
    (67.2, 68.6, "hall", (900, 400, 1.3), (900, 400, 1.3)),
    (68.6, 72.0, "hall", (1300, 640, 1.5), (1340, 640, 1.6)),         # يرسم الباب
    (72.0, 74.6, "square", (1300, 620, 1.3), (1200, 620, 1.2)),       # الباب ينفتح على الساحة
    (74.6, 76.4, "square", (960, 540, 1.0), (960, 540, 1.0)),
    (76.4, 79.0, "square", (900, 520, 1.15), (820, 520, 1.2)),        # يصفّر الأسماء
    (79.0, 81.0, "square", (330, 700, 2.0), (340, 690, 2.1)),         # يفتحون أعينهم
    (81.0, 83.6, "square", (1500, 560, 1.4), (1400, 560, 1.4)),
    (83.6, 86.0, "square", (820, 640, 1.6), (900, 600, 1.4)),         # السجلّ يسقط
    (86.0, 88.4, "dawn", (700, 560, 1.0), (760, 560, 1.05)),
    (88.4, 90.6, "dawn", (1080, 760, 2.2), (1080, 760, 2.3)),         # غُصين ينظر إليه
    (90.6, 93.6, "dawn", (880, 790, 2.6), (880, 800, 3.0)),           # اليد الملطّخة
    (93.6, 96.0, "dawn", (960, 560, 1.0), (980, 600, 1.15)),          # تلك الليلة
    (96.0, 100.0, "dawn", (820, 720, 2.2), (820, 740, 2.8)),          # البئر يناديه باسمه
]
SCENES = dict(village=scene_village, water=scene_water, hall=scene_hall, square=scene_square, dawn=scene_dawn)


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
           '<stop offset="1" stop-color="#000" stop-opacity="0.55"/></radialGradient></defs>'
           f'<rect width="{W}" height="{H}" fill="url(#vg)"/>')
    a = max(1 - rng(t, 0.0, 1.4), rng(t, 99.0, 99.7))
    if a > 0:
        out += f'<rect width="{W}" height="{H}" fill="#000" opacity="{a:.3f}"/>'
    wh = rng(t, 71.6, 72.0) * (1 - rng(t, 72.0, 72.9))        # وميض عبور الباب
    wh = max(wh, 0.7 * (1 - rng(t, 21.4, 21.9)) if 21.4 <= t < 22 else 0)   # الهبوط في الظلام
    if wh > 0:
        col = "#FFF6DC" if t > 60 else "#000"
        out += f'<rect width="{W}" height="{H}" fill="{col}" opacity="{wh:.3f}"/>'
    return out


def shake(t):
    s = 5 * pulse(t, 4.6, 5.2) + 5 * pulse(t, 9.3, 9.8) + 4 * pulse(t, 27.6, 28.4) + 6 * pulse(t, 49.6, 50.6) + 5 * pulse(t, 71.6, 72.6)
    return (s * math.sin(t * 61), s * math.cos(t * 47))


def frame(t):
    s = shot(t)
    world = SCENES[s[2]](t)
    cx, cy, z = camera(t, s)
    sx, sy = shake(t)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="{INK}"/>'
            f'<g transform="translate({960 + sx:.1f},{540 + sy:.1f}) scale({z:.4f}) translate({-cx:.1f},{-cy:.1f})">{world}</g>{overlays(t)}</svg>')


# التعليق (يبدأ عند هذه الثواني) — الملفات n1..n11 في $S/vo
NARR = [1.2, 5.6, 13.4, 21.8, 33.2, 44.2, 57.0, 64.2, 76.2, 88.6, 93.8]

EVENTS = sorted([
    (0.0, "night"), (0.6, "folk_steps"), (4.4, "door_close"), (4.8, "door_close"),
    (4.6, "bell"), (5.6, "bell"), (6.6, "bell"), (7.6, "bell"),
    (5.4, "windows"), (9.3, "stain"), (10.4, "shock"), (11.0, "walk"), (12.8, "lean"), (15.0, "water"), (17.0, "twig_lean"),
    (18.7, "ripple"), (19.4, "hop"), (20.4, "dive"), (20.9, "hop"), (21.25, "dive"), (21.4, "hall"), (21.6, "stairs"),
    (24.4, "faces"), (27.6, "rustle"), (30.2, "rise"), (33.0, "eyes"), (35.4, "eyes2"), (36.6, "flick"), (38.8, "point"), (40.6, "point2"),
    (43.0, "hide"), (43.6, "folk_down"), (46.4, "elder_down"), (48.4, "erase"), (49.6, "absorb"), (51.8, "folk_up"),
    (56.4, "feather"), (59.0, "own_feather"), (61.0, "feather_hit"), (62.0, "raise"), (62.6, "hold"), (64.4, "point_up"),
    (67.2, "point_faces"), (68.6, "draw_door"), (71.4, "door_glow"), (71.6, "flash"), (72.0, "square"), (72.6, "emerge"),
    (74.4, "bell_stop"), (76.4, "name_tunes"), (77.4, "remember"), (84.0, "book_drop"), (84.6, "fade_creature"), (86.0, "dawn"),
    (86.0, "walk2"), (88.4, "look"), (90.6, "ink_hand"), (93.6, "night2"), (95.0, "full_name"), (98.0, "wake"), (99.2, "black")])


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
        SK.report("البئر الذي لا يعكس الوجوه (كل 0.1 ث)")
    elif mode == "--events":
        json.dump(EVENTS, open(f"{S}/events.json", "w"))
        json.dump(NARR, open(f"{S}/narr.json", "w"))
        print(len(EVENTS))
