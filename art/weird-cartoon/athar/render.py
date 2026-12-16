"""«أثر الدم» — حكاية خيالية مظلمة صامتة لرصّوص (نقنق) وغُصين (فلفل) والذئب، 120 ث أفقية، بلا كلام ولا نص.
python3 render.py --still 1,9,30   |  --frames A B  |  --check  |  --events"""
import math, os, sys, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from elements import *
from elements import _pts

FPS, DUR = 30, 120.0
S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/athar"
GY = GROUND + 6
FY = GY - 30                     # خط الأقدام على الثلج الرمادي
BK, TK, WK = 0.9, 0.8, 1.1       # أحجام العصفور والغصين والذئب في الساحة
TWR = (1380, GY - 20, 1.15)      # برج الجرس في الساحة
ROPE_X = 1380
BELL_TOP = GY - 20 - 620 * 1.15
PEN = (1060, FY + 6)             # موضع سقوط القلم
BY = GY - 160                    # حافة الهاوية والجسر
STD = dict(armR=(100, -70), pencil=-40)
HOLD = dict(armL=(-60, -150), armR=(60, -150))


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


def arc(t, a, b, p0, p1, h):
    u = rng(t, a, b) if False else max(0.0, min(1.0, (t - a) / (b - a)))
    return (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u - h * 4 * u * (1 - u))


def bird_walk(ph, amp=1.0):
    s, c = math.sin(ph), math.cos(ph)
    return dict(ankles=[(-30 + 16 * amp * s, -4 - 12 * amp * max(0, c)), (34 - 16 * amp * s, -4 - 12 * amp * max(0, -c))],
                dy=-4 * amp * abs(s))


def twig_walk(ph, amp=1.0):
    s, c = math.sin(ph), math.cos(ph)
    return dict(ankles=[(-30 + 24 * amp * s, -40 - 16 * amp * max(0, c)), (30 - 24 * amp * s, -40 - 16 * amp * max(0, -c))],
                dy=-4 * amp * abs(s))


def P(*ws, **kw):
    for w in ws:
        if w:
            kw.update(w)
    return Pose(**kw)


def B(x, pose, t, flip=False, y=FY, k=BK, op=1.0, rot=0.0):
    s = place(draw_bird(pose, t), x, y, k, flip, rot)
    hx, hy = LAST["bird_hand"]
    LAST["bird_hand_w"] = (x + (-hx if flip else hx) * k, y + hy * k)
    return s if op >= 1 else f'<g opacity="{max(0, op):.3f}">{s}</g>'


def G(x, pose, t, y=FY, k=TK, op=1.0, flip=False, rot=0.0):
    s = place(draw_twig(pose, t), x, y, k, flip, rot)
    for nm in ("twig_handR", "twig_handL"):
        hx, hy = LAST[nm]
        LAST[nm + "_w"] = (x + (-hx if flip else hx) * k, y + hy * k)
    return s if op >= 1 else f'<g opacity="{max(0, op):.3f}">{s}</g>'


def wounds_at(t):
    return kf(t, [(33.4, 0.0), (33.6, 0.3), (41.5, 0.3), (42.0, 0.5), (50.0, 0.5), (60.0, 1.0), (100.0, 1.0),
                  (104.6, 0.6), (109.3, 0.3), (114.0, 0.15)])


def cut_at(t):
    return 1.0 if t >= 23.4 else 0.0


def limp_bird(x, y, k, rot, t, lid=0.9, flip=False):
    return B(x, P(crest=0.0, brow=1, mouth="none", look=(1, 0.3), lid=lid, pupil=0.2, armR=(70, -40), armL=(-60, -56),
                  pencil_in="X", wounds=wounds_at(t), wing_cut=1.0, ankles=[(-34, -10), (30, -14)]), t, flip, y, k, rot=rot)


def held_pencil(hand, ang, k):
    return place(pencil((0, 0), ang), hand[0], hand[1], k)


def run_arms(ph, a=1.0):
    s = math.sin(ph)
    return dict(armL=(-60 - 20 * a * s, -170 + 10 * a * s), armR=(60 + 20 * a * s, -170 - 10 * a * s))


# ================================================================== الفانوس (هدف الرحلة)
def lantern_lit(t):
    return rng(t, 26.2, 26.8)


def twig_lantern(t, k=TK, raise_=False):
    """الفانوس معلّق من يد غُصين اليمنى (بعد رسمه مباشرة)."""
    hx, hy = LAST["twig_handR_w"]
    return lantern(hx, hy, 0.9 * k / 0.8, lantern_lit(t), t, swing=4 * math.sin(t * 3))


# ================================================================== ٠–١٢ الغابة: الجذع والعينان، والبرج من بعيد
LOG = (1150, GY - 60, 0.95)
EYES = (LOG[0] - 206 * LOG[2], LOG[1] - 84 * LOG[2])


def path_eyes(t):
    return max(rng(t, 0.8, 1.4) * (1 - 0.4 * rng(t, 2.0, 2.6)), 0.0) if t < 2.6 else 0.6 + 0.3 * rng(t, 9.4, 10.4)


def scene_path(t):
    b = ash_world(t)
    b += shape(f"M1460,{FY - 20} C1560,700 1800,690 1920,700 L1920,{H} L1460,{H}Z", "#2B2338", 4)
    b += bell_tower(1740, 720, 0.4, t)
    b += f'<circle cx="{1740 + 64}" cy="{720 - 133}" r="{60 + 6 * math.sin(t * 3):.0f}" fill="{GLOW}" opacity="0.18"/>'
    b += wind_lines(900, 520, t, 4, 140, 0.35)
    b += hollow_log(*LOG[:2], LOG[2], eyes=path_eyes(t), t=t)
    if t >= 9.4:                                     # لقطة العينين تتبعانهما (هما خارج الإطار)
        b += ash_fall(t, 70)
        return b
    BK_ = [(2.5, -250.0), (5.6, 360.0), (9.7, 360.0)]
    TK_ = [(2.5, -420.0), (5.8, 540.0), (9.7, 540.0)]
    ly = FY
    bx, tx = kf(t, BK_, ease=False), kf(t, TK_, ease=False)
    rest = 5.8 <= t < 9.0
    # غُصين: يجلس، ثم يرفع الفانوس الفارغ نحو البرج
    if rest:
        up = pulse(t, 6.6, 8.8)
        tp = P(leaves=0.6 + 0.4 * up, look=(1, -0.6 * up), pupil=0.16, dy=46 * (1 - rng(t, 8.4, 9.0)), ankles=[(-60, -30), (40, -30)],
               armL=(-60, -150), armR=lerp((60, -150), (40, -330), up))
    else:
        tp = P(twig_walk(tx * 0.05, 0.7) if moving(t, TK_) else {}, leaves=0.6, look=(1, 0), pupil=0.18, armL=(-60, -150), armR=(60, -150))
    b += G(tx, tp, t, y=ly)
    b += twig_lantern(t)
    # رصّوص
    if rest:
        bp = P(crest=0.4, brow=1, mouth="none", look=(1, -0.5) if t > 7.2 else (-1, 0.1), pupil=0.18, **STD)
    else:
        bp = P(bird_walk(bx * 0.05, 0.8) if moving(t, BK_) else {}, crest=0.6, brow=1, mouth="none", look=(1, 0), pupil=0.18, **STD)
    b += B(bx, bp, t, y=ly)
    b += ash_fall(t, 70)
    return b


# ================================================================== ١٢–٢٠ عبور الجسر، و٣٠–٤٠ الذئب على الجسر
def bridge_y(x, t):
    if x < 620:
        return BY
    return BY - 8 + 30 * math.sin(math.pi * min(1, (x - 620) / 680))


def scene_bridge(t):
    b = ash_world(t, ground=False)
    b += chasm(620, 1300, BY)
    b += bell_tower(1720, BY + 6, 0.6, t, glow_flower=0.0 if t > 22.8 else 1.0)
    brk = rng(t, 33.4, 34.2)
    b += bridge(620, 1300, BY, t, broken=brk, gap=(0.15, 0.85))
    if t < 20.0:                                     # العبور بحذر، وعينان تتبعانهما في ظلام الضفة الخلفية
        b += wolf(140, BY - 130, 0.5, False, t, eyes_only=True, glow=rng(t, 15.5, 16.5))
        bx = kf(t, [(12.0, 60.0), (19.8, 1500.0)], ease=False)
        tx = bx - 150
        sway = 2 * math.sin(t * 2.4)
        b += B(bx, P(bird_walk(bx * 0.05, 0.5), crest=0.9, brow=1, mouth="grit", look=(1, 0.5), pupil=0.16, **STD), t, y=bridge_y(bx, t), k=0.85, rot=sway)
        b += G(tx, P(twig_walk(tx * 0.05, 0.5), leaves=0.6, brow=1, look=(1, 0.4), pupil=0.16, armL=(-70, -170), armR=(60, -150)), t, y=bridge_y(tx, t), rot=sway)
        b += twig_lantern(t)
        return b + ash_fall(t, 60)
    # 30–40: الذئب يأتي
    if t < 31.6:
        wx = kf(t, [(30.0, -400.0), (31.6, 300.0)], ease=False)
        b += wolf(wx, BY, 0.95, False, t, gait=wx * 0.03, mouth=0.6 * pulse(t, 30.5, 31.4), crouch=0.3)
    elif t < 33.4:
        wx = kf(t, [(31.6, 300.0), (33.4, 700.0)])
        b += wolf(wx, bridge_y(wx + 60, t), 0.95, False, t, gait=wx * 0.03, crouch=0.5, mouth=0.3)
    elif t < 39.0:
        wx = kf(t, [(33.4, 700.0), (33.8, 520.0)])
        b += wolf(wx, BY, 0.95, False, t, crouch=0.8, mouth=0.3 + 0.5 * pulse(t, 35.0, 36.4), head=4 * math.sin(t * 2))
    else:
        wx = kf(t, [(39.0, 520.0), (39.8, 1380.0), (40.4, 1900.0)])
        lp = pulse(t, 39.0, 39.8)
        b += wolf(wx, BY - 90 * lp, 0.95, False, t, gait=wx * 0.03, run=1.0, leap=lp, mouth=0.8)
    # الفانوس على الأرض أثناء الأزمة
    if 31.8 <= t < 38.6:
        b += lantern(1500, BY - 116 * 0.9, 0.9, 1.0, t)
    # غُصين
    if t < 31.8:
        b += G(1660, P(leaves=1.0, brow=1, look=(-1, 0), pupil=0.1, armL=(-80, -210), armR=(60, -150)), t, y=BY, flip=t > 30.6)
        b += twig_lantern(t)
    elif t < 33.4:
        tx = kf(t, [(31.8, 1660.0), (32.8, 1300.0)])
        b += G(tx, P(twig_walk(tx * 0.05, 1.0) if t < 32.8 else {}, run_arms(tx * 0.05), leaves=1.0, brow=1, look=(-1, 0.3), pupil=0.12),
               t, y=bridge_y(tx, t), flip=True)
    elif t < 38.4:
        pull = rng(t, 37.2, 38.4)
        b += G(1300, P(leaves=1.0, brow=-1, look=(1, 0.8 - 0.6 * pull), pupil=0.12, tilt=16 * (1 - pull), dy=40,
                       armL=lerp((64, -162), (60, -200), pull), armR=lerp((82, -164), (70, -190), pull),
                       ankles=[(-80, -36), (20, -36)]), t, y=BY, flip=True)
    else:
        tx = kf(t, [(38.4, 1300.0), (40.4, 1950.0)], ease=False)
        b += G(tx, P(twig_walk(tx * 0.05, 1.0), run_arms(tx * 0.05), leaves=1.0, brow=1, look=(1, 0), pupil=0.12), t, y=BY)
        b += twig_lantern(t)
    # رصّوص
    if t < 31.8:
        b += B(1560, P(crest=1.0, brow=1, mouth="open", look=(-1, 0), pupil=0.1, armR=(96, -116), armL=(-110, -170), pencil=-130,
                       pencil_in="L", wing_cut=1.0), t, y=BY, k=0.85, flip=t > 30.7)
    elif t < 33.4:                                   # يركض إلى طرف الجسر ويهزّه ليوقف الذئب
        bx = kf(t, [(31.8, 1560.0), (32.7, 1180.0)])
        st = pulse(t, 32.8, 33.1) + pulse(t, 33.1, 33.4)
        b += B(bx, P(bird_walk(bx * 0.06, 0.8) if t < 32.7 else {}, crest=1.0, brow=-1, mouth="grit", look=(-1, 0.3), pupil=0.12,
                     armR=(96, -116), armL=(-110, -170), pencil=-130, pencil_in="L", wing_cut=1.0, tilt=-8 * st),
               t, y=bridge_y(bx, t), k=0.85, flip=True)
    elif t < 38.4:                                   # يسقط ويتدلّى من وشاحه، وغُصين ممسك به
        hx, hy = LAST["twig_handR_w"]
        drop = rng(t, 33.4, 33.8)
        L = 90 + 240 * drop * (1 - rng(t, 37.2, 38.4))
        sway = 8 * math.sin(t * 4)
        bxx, byy = hx - 50 + sway * 0.6, hy + L + 118 * 0.85
        if t < 33.8:
            bxx, byy = lerp((1180, bridge_y(1180, t)), (bxx, byy), drop)
        else:
            d = f"M{hx:.0f},{hy:.0f} Q{hx - 14:.0f},{hy + L / 2:.0f} {bxx:.0f},{byy - 118 * 0.85:.0f}"
            b += line(d, 16 + OUT, INK) + line(d, 16, SCARF)
        fl = 10 * math.sin(t * 9)
        b += B(bxx, P(crest=1.0, brow=1, mouth="open", look=(-1, -0.7), pupil=0.1, armR=(70, -150 + fl), armL=(-60, -170 - fl),
                      pencil=-130, pencil_in="L", wing_cut=1.0, wounds=wounds_at(t), ankles=[(-30, -10), (34, -20)]),
               t, y=byy, k=0.85, rot=sway - 6, flip=True)
    else:
        bx = kf(t, [(38.4, 1380.0), (40.4, 2000.0)], ease=False)
        b += B(bx, P(bird_walk(bx * 0.06, 0.8), crest=1.0, brow=1, mouth="open", look=(1, 0), pupil=0.12, armR=(96, -116),
                     armL=(-110, -160), pencil=-130, pencil_in="L", wing_cut=1.0, wounds=wounds_at(t)), t, y=BY, k=0.85)
    b += ash_fall(t, 70)
    return b


# ================================================================== ٢٠–٣٠ البرج: يقطف الزهرة للفانوس، ويُخدش جناحه
TOWER = (900, GY - 20, 1.3)
LEDGE_Y = 500
SK_, SG_ = 0.62, 0.66


def tower_bird(t):
    wc = cut_at(t)
    hold = dict(armR=(96, -116), pencil=-130, pencil_in="L")
    if t < 21.0:
        x = kf(t, [(20.0, 700.0), (21.0, 1000.0)], ease=False)
        return x, FY, P(bird_walk(x * 0.08, 0.8), crest=0.6, look=(1, -0.4), pupil=0.18, **hold), False
    if t < 21.8:
        x, y = arc(t, 21.0, 21.8, (1000, FY), (1060, LEDGE_Y), 120)
        return x, y, P(crest=1.0, look=(1, -0.6), pupil=0.16, armL=(-110, -170), ankles=[(-24, -20), (28, -20)], **hold), False
    if t < 23.4:                                     # يقطف الزهرة المتوهجة
        reach = rng(t, 22.0, 22.6) * (1 - rng(t, 22.8, 23.2))
        return 1060, LEDGE_Y, P(crest=0.8, brow=1, mouth="none", look=(1, -0.3 + 0.4 * reach), pupil=0.16,
                                armR=lerp((96, -116), (110, -84), reach), pencil=-130, pencil_in="L"), False
    if t < 24.6:                                     # الحافة الحادة تخدش جناحه
        fl = pulse(t, 23.4, 24.0)
        return 1060, LEDGE_Y, P(crest=1.0, brow=1, mouth="open", look=(-1, 0.4), pupil=0.12, tilt=-5 * fl,
                                armL=lerp((-112, -150), (-40, -150), rng(t, 23.6, 24.2)), wing_cut=wc, **hold), False
    if t < 25.4:
        x, y = arc(t, 24.6, 25.4, (1060, LEDGE_Y), (1120, FY), 60)
        return x, y, P(crest=0.8, brow=1, mouth="grit", look=(1, 0.6), pupil=0.16, armL=(-40, -150), wing_cut=wc,
                       ankles=[(-24, -20), (28, -20)], **hold), False
    if t < 26.6:                                     # يضع الزهرة في الفانوس
        r = pulse(t, 25.6, 26.6)
        return 1120, FY, P(crest=0.8, brow=1, mouth="none", look=(1, 0.2), pupil=0.16, armL=(-40, -150), armR=lerp((96, -116), (120, -90), r),
                           pencil=-130, pencil_in="L", wing_cut=wc), False
    if t < 28.6:                                     # فرح بالضوء
        j = abs(math.sin((t - 26.6) * 5)) * (1 - rng(t, 27.8, 28.4))
        return 1120, FY - 24 * j, P(crest=1.0, brow=-1, mouth="open", look=(1, -0.4), pupil=0.22, armL=(-110, -170), wing_cut=wc, **hold), False
    return 1120, FY, P(crest=1.0, brow=1, mouth="open", look=(-1, 0), pupil=0.1, armL=(-110, -170), wing_cut=wc, **hold), True


def tower_twig(t):
    if t < 21.0:
        x = kf(t, [(20.0, 820.0), (21.0, 1240.0)], ease=False)
        return x, P(twig_walk(x * 0.05, 0.8), leaves=0.6, look=(1, 0), pupil=0.18, armL=(-60, -150), armR=(60, -150)), False
    if t < 26.8:
        lk = (-1, -0.9) if t < 24.4 else (-1, 0.4)
        return 1240, P(leaves=0.8, look=lk, pupil=0.16, armL=(-60, -170), armR=(60, -150)), False
    if t < 28.6:
        up = rng(t, 26.8, 27.4)
        return 1240, P(leaves=1.0, brow=-1, look=(-1, -0.5), pupil=0.22, armL=(-80, -200), armR=lerp((60, -150), (40, -330), up)), False
    return 1240, P(leaves=1.0, brow=1, look=(-1, 0), pupil=0.1, armL=(-90, -220), armR=(60, -150)), True


def scene_tower(t):
    b = ash_world(t)
    tx, ty, tk = TOWER
    b += bell_tower(tx, ty, tk, t, glow_flower=0.0 if t > 22.8 else 1.0)
    if 23.7 <= t < 24.3:
        b += blood_drop(1050, kf(t, [(23.7, 530.0), (24.3, FY + 14.0)], ease=False), 1.1, fall=True)
    if t >= 24.3:
        b += blood_drop(1050, FY + 14, 1.3)
    if 23.4 <= t < 23.9:
        a = 1 - rng(t, 23.4, 23.9)
        b += line("M1010,470 l60,40 M1020,490 l50,34", 6, BLOOD).replace("<path", f'<path opacity="{a:.2f}"', 2)
    x, p, fl = tower_twig(t)
    b += G(x, p, t, k=SG_, flip=fl)
    b += twig_lantern(t, SG_)
    x, y, p, fl = tower_bird(t)
    b += B(x, p, t, fl, y, SK_)
    if 22.8 <= t < 26.2:                             # الزهرة في يده
        hx, hy = LAST["bird_hand_w"]
        b += glow_seed(hx + 4, hy - 8, 0.7, t)
    b += ash_fall(t, 70)
    return b


# ================================================================== الساحة أمام البرج (٤٠–٥٠، ٦٠–٩٤)
def wolf_state(t):
    """x, flip, kwargs"""
    if t < 41.0:
        x = kf(t, [(40.4, 0.0), (41.0, 600.0)], ease=False)
        return x, False, dict(gait=x * 0.03, run=1.0, mouth=0.8, head=10)
    if t < 44.4:
        lift = rng(t, 41.3, 42.2)
        return 600, False, dict(mouth=1.0 - 0.7 * rng(t, 41.0, 41.3), head=10 - 24 * lift, crouch=0.3 * (1 - lift))
    if t < 46.0:
        h = pulse(t, 44.4, 45.2)
        swipe = pulse(t, 45.2, 45.8)
        return 600, False, dict(mouth=0.3, head=-14 - 10 * h + 20 * swipe, hurt=0.6 * h, recoil=0.4 * h)
    if t < 72.0:
        sh = 6 * math.sin(t * 14) * (1 if 48 < t < 50 else 0.3)
        return 600, False, dict(mouth=0.3, head=-14 + sh, hurt=0.2)
    if t < 79.0:
        r = pulse(t, 72.0, 73.4) * 0.8 + 0.3 * (1 - rng(t, 73.4, 79.0)) * (t > 73.4)
        return 600, False, dict(mouth=1.0 - 0.6 * rng(t, 73.0, 74.0), recoil=max(r, 0.0), head=-24 + 18 * rng(t, 73.0, 74.0) + 6 * math.sin(t * 5),
                                hurt=0.6)
    if t < 81.0:
        return 600, False, dict(mouth=0.7 * pulse(t, 79.6, 80.8), head=6, crouch=0.6, hurt=0.4)
    if t < 82.55:
        x = kf(t, [(81.0, 600.0), (82.3, 870.0)], ease=False)
        return x, False, dict(gait=x * 0.03, run=1.0 - rng(t, 82.2, 82.5), mouth=0.9, head=8)
    if t < 83.6:                                     # الجرس على رأسه: يترنّح
        r = pulse(t, 82.55, 83.4)
        return 870, False, dict(recoil=r, hurt=1.0, mouth=0.9 * pulse(t, 82.6, 83.3), head=-22 * r + 6 * math.sin(t * 18), crouch=0.6)
    x = kf(t, [(83.6, 870.0), (86.0, -800.0)], ease=False)       # يهرب مذعوراً من صوت الجرس وألم رأسه
    return x, True, dict(gait=x * 0.03, run=1.0, hurt=1.0, head=-18, mouth=0.4, crouch=0.3)


def dizzy(t):
    if not (82.6 < t < 84.6):
        return ""
    hx, hy = WOLF_LAST["nose_w"]
    cx, cy = hx - 110 if not t >= 83.6 else hx + 110, hy - 90
    out = ""
    for i in range(3):
        a = t * 7 + i * 2.1
        out += f'<circle cx="{cx + 70 * math.cos(a):.0f}" cy="{cy + 22 * math.sin(a):.0f}" r="11" fill="{GLOW}" stroke="{INK}" stroke-width="3"/>'
    return out


def rift(t):
    o = rng(t, 82.6, 83.6)
    if o <= 0:
        return ""
    w = 70 * o
    pts = [(1180 - w * 0.3, FY - 20), (1210 - w, FY + 30), (1190 - w * 0.6, FY + 90), (1230 - w, FY + 200), (1240, H + 20),
           (1250 + w * 0.2, H + 20), (1290 + w, FY + 160), (1260 + w * 0.6, FY + 80), (1300 + w, FY + 20), (1270, FY - 20)]
    return shape(_pts(pts), "#05030A", 4)


def bird_in_jaw(jx, jy, t, k=BK, flail=1.0):
    sw = (14 * math.sin(t * 14) if 48 < t < 50 or 41.5 < t < 42.5 else 6 * math.sin(t * 3)) * flail
    s = line(f"M{jx:.0f},{jy:.0f} L{jx + 4:.0f},{jy + 56:.0f}", 16 + OUT, INK) + line(f"M{jx:.0f},{jy:.0f} L{jx + 4:.0f},{jy + 56:.0f}", 16, SCARF)
    fl = 12 * math.sin(t * 9) * flail
    lim = 1 - flail
    pin = "L" if t < 42.0 else "X"
    s += B(jx + 10, P(crest=1.0 - 0.8 * lim, brow=1, mouth="open" if flail > 0.5 else "none", look=(-1, 0.4), lid=0.5 * lim, pupil=0.12,
                     armR=(70 + 20 * lim, -150 + fl + 110 * lim), armL=(-66 + 70 * math.cos(math.radians(-120 - 150 * lim + fl)), -128 + 70 * math.sin(math.radians(-120 - 150 * lim + fl))), pencil=-130, pencil_in=pin,
                     wing_cut=1.0, wounds=wounds_at(t), ankles=[(-30, -10), (34, -16)]), t, y=jy + 56 + 118 * k, k=k, rot=sw)
    return s


def yard_twig(t):
    """رسم غُصين في الساحة (40–94)."""
    if t < 40.9:
        x = kf(t, [(40.4, 1080.0), (40.9, 1350.0)], ease=False)
        return G(x, P(twig_walk(x * 0.05, 1.0), run_arms(x * 0.05), leaves=1.0, brow=1, look=(1, 0), pupil=0.12), t)
    if t < 42.5:
        return G(1350, P(leaves=1.0, brow=1, look=(-1, 0), pupil=0.1, armL=(-90, -210), armR=(90, -210)), t, flip=True)
    if t < 43.2:                                     # يركض نحو القلم فور سقوطه
        x = kf(t, [(42.4, 1350.0), (43.2, 1120.0)], ease=False)
        return G(x, P(twig_walk(x * 0.05, 1.0), run_arms(x * 0.05), leaves=1.0, brow=-1, look=(1, 0.3), pupil=0.12), t, flip=True)
    if t < 43.6:                                     # ينحني بسرعة ويلتقطه
        d = pulse(t, 43.2, 43.6)
        s = G(1120, P(leaves=1.0, brow=-1, look=(1, 0.8), pupil=0.12, dy=46 * d, ankles=[(-60, -30), (40, -30)] if d > 0.3 else [(-34, -40), (34, -40)],
                      armL=(-60, -150), armR=lerp((60, -150), (74, -154), d)), t, flip=True)
        if t > 43.4:
            s += held_pencil(LAST["twig_handR_w"], -100, 0.8)
        return s
    if t < 45.2:                                     # يرفعه ويضرب الذئب مباشرة
        x = kf(t, [(43.6, 1120.0), (44.0, 1150.0)])
        sw = kf(t, [(43.6, -90.0), (44.1, -150.0), (44.4, -200.0), (45.2, -170.0)])
        s = G(x, P(leaves=1.0, brow=-1, look=(1, -0.1), pupil=0.12, armL=(70, -220), armR=lerp((60, -230), (100, -190), rng(t, 44.1, 44.4))), t, flip=True)
        return s + held_pencil(LAST["twig_handR_w"], sw, 0.8)
    if t < 45.8:                                     # يُطرح مسافة قصيرة
        x, y = arc(t, 45.2, 45.8, (1150, FY), (1560, FY - 10), 120)
        return G(x, P(leaves=0.3, brow=-1, look=(1, 0), lid=0.6, pupil=0.2, armL=(-90, -200), armR=(90, -200), ankles=[(-50, -60), (40, -50)]),
                 t, y=y, flip=True, rot=-80 * rng(t, 45.2, 45.8))
    if t < 46.3:                                     # يرتطم… ويهزّ رأسه
        return G(1560, P(ankles=[(-50, -40), (40, -40)], leaves=0.4, brow=1, look=(1, 0.2 * math.sin(t * 20)), lid=0.3, pupil=0.2,
                         armL=(-80, -190), armR=(70, -180)), t, y=FY - 10, flip=True, rot=-80)
    if t < 46.8:                                     # ينهض فوراً
        u = rng(t, 46.3, 46.8)
        return G(1560, P(leaves=0.4 + 0.6 * u, brow=-1, look=(1, -0.2), pupil=0.14, dy=46 * (1 - u), ankles=[(-60, -30), (40, -30)],
                         armL=(-60, -150), armR=(60, -150)), t, y=lerp(FY - 10, FY, u), flip=True, rot=-80 * (1 - u) ** 2)
    if t < 64.6:                                     # يركض إلى الحبل
        x = kf(t, [(46.8, 1560.0), (47.4, ROPE_X - 10.0)], ease=False)
        return G(x, P(twig_walk(x * 0.05, 1.0), run_arms(x * 0.05), leaves=1.0, brow=-1, look=(-1, -0.6), pupil=0.12), t, flip=True)
    if t < 71.0:                                     # يتسلّق الحبل وساقه ترتجف
        y = kf(t, [(64.6, FY + 0.0), (70.0, FY - 300.0)])
        c = math.sin(t * 6)
        tr = 4 * math.sin(t * 40)
        return G(ROPE_X - 10 + sway_at(t) * 40, P(leaves=1.0, brow=-1, look=(-1, -0.4), pupil=0.12, armL=(-6, -320 + 10 * c), armR=(22, -306 - 10 * c),
                                                   ankles=[(-14 + tr, -70), (18, -50 + tr)]), t, y=y)
    if t < 73.2:                                     # يتأرجح بكل ثقله
        y = FY - 300
        return G(ROPE_X - 10 + sway_at(t) * 40, P(leaves=1.0, brow=-1, look=(-1, 0.2), pupil=0.12, armL=(-6, -320), armR=(22, -306),
                                                   ankles=[(-30, -60), (30, -80)]), t, y=y, rot=-sway_at(t) * 14)
    if t < 74.0:
        y = kf(t, [(73.2, FY - 300.0), (74.0, FY + 0.0)])
        return G(ROPE_X - 10, P(leaves=1.0, brow=1, look=(-1, 0.4), pupil=0.12, armL=(-6, -320), armR=(22, -306)), t, y=y)
    if t < 75.0:
        x = kf(t, [(74.0, 1370.0), (75.0, 1130.0)], ease=False)
        return G(x, P(twig_walk(x * 0.05, 1.0), run_arms(x * 0.05), leaves=1.0, brow=1, look=(1, 0.4), pupil=0.12), t, flip=True)
    if t < 80.5:                                     # يضمّه
        rock = 3 * math.sin(t * 2.4)
        return G(1130, P(leaves=0.4, brow=1, look=(1, 0.8), lid=0.4, pupil=0.2, tilt=14 + rock, dy=40,
                         armL=(64, -162), armR=(82, -164), ankles=[(-80, -36), (20, -36)]), t, flip=True)
    if t < 81.6:                                     # يجرّه بعيداً
        x = kf(t, [(80.5, 1130.0), (81.6, 1580.0)])
        return G(x, P(twig_walk(x * 0.05, 0.7), leaves=1.0, brow=-1, look=(1, 0.4), pupil=0.12, tilt=-5, armL=(64, -162), armR=(82, -164)), t, flip=True)
    if t < 82.6:                                     # يشدّ الحبل فينقطع
        x = kf(t, [(81.6, 1580.0), (81.9, 1460.0)])
        y_ = pulse(t, 81.9, 82.3)
        return G(x, P(leaves=1.0, brow=-1, look=(1, -0.6), pupil=0.12, tilt=-5 * y_, armL=(84, -200 + 30 * y_), armR=(90, -190 + 30 * y_)), t, flip=True)
    if t < 85.0:
        lift = rng(t, 84.0, 85.0)
        return G(1460, P(leaves=1.0, brow=1, look=(1, 0.6), pupil=0.12, dy=46 * pulse(t, 83.6, 85.0), ankles=[(-60, -30), (40, -30)] if 83.9 < t < 84.7 else [(-34, -40), (34, -40)],
                         armL=lerp((-80, -190), (60, -172), lift), armR=lerp((80, -190), (80, -176), lift)), t, flip=True)
    x = kf(t, [(85.0, 1460.0), (94.0, 2300.0)], ease=False)
    return carry(x, t, flip=False)


def carry(x, t, flip=False, y=FY, k=TK):
    s = G(x, P(twig_walk(x * 0.03, 0.5), leaves=1.0, brow=1, look=(1, 0.2), pupil=0.14, tilt=5, armL=(60, -172), armR=(80, -176)), t, y=y, k=k, flip=flip)
    d = -1 if flip else 1
    s += pencil((x - d * 46 * k / 0.8, y - 150 * k / 0.8), -105 if d > 0 else -75, L=210 * k / 0.8, W=34 * k / 0.8)   # القلم معه
    s += lantern(x - d * 30 * k / 0.8, y - 170 * k / 0.8, 0.8 * k / 0.8, 1.0, t, swing=6 * math.sin(t * 4))
    s += limp_bird(x + d * 85 * k / 0.8, y - 105 * k / 0.8, 0.68 * k / 0.8, -84 * d, t, flip=flip)
    return s


def sway_at(t):
    return 1.2 * math.sin((t - 70.0) * 3.2) * pulse(t, 70.0, 73.4) if t > 70 else 0.0


TOWER_BODY = "M-170,0 C-176,-200 -150,-460 -136,-640 L136,-660 C150,-460 172,-220 170,0Z"


def tower_shadow(t):
    """ظلّ الذئب وهو يهزّ رصّوص، مرسوم على جدار البرج نفسه بضوء القمر."""
    shk = math.sin(t * 13) * (1 - 0.6 * rng(t, 55.0, 59.0))
    sh = wolf(1120, 930, 0.7, False, t, mouth=0.3, head=-14 + 10 * shk)
    jx, jy = WOLF_LAST["jaw_w"]
    sh += line(f"M{jx:.0f},{jy:.0f} L{jx + 4:.0f},{jy + 40:.0f}", 12, INK)
    sh += B(jx + 40, P(crest=1.0, brow=1, mouth="open", look=(-1, 0.4), pupil=0.1, armR=(70, -150 + 14 * shk), armL=(-120, -170 - 14 * shk),
                       pencil_in="X", wounds=1.0), t, y=jy + 120, k=0.6, rot=-14 + 22 * shk)
    tx, ty, tk = TWR
    clip = f'<clipPath id="twc"><path transform="translate({tx},{ty}) scale({tk})" d="{TOWER_BODY}"/></clipPath>'
    fade = rng(t, 49.6, 50.2) * (1 - rng(t, 59.2, 60.0))
    lit = f'<rect x="0" y="0" width="{W}" height="{H}" fill="#8A7AB0" opacity="0.6"/>'     # ضوء القمر على الجدار
    return f'<defs>{clip}</defs><g clip-path="url(#twc)" opacity="{fade:.3f}">{lit}{shadow_of(sh, op=0.95)}</g>'


def scene_yard(t):
    b = ash_world(t)
    tx, ty, tk = TWR
    bell_fall = t >= 82.1
    swing = 16 * math.sin((t - 71.5) * 7) * pulse(t, 71.5, 75.0) if t > 71.5 else 0.0
    b += bell_tower(tx, ty, tk, t, bell_on=not bell_fall, swing=swing, rope_len=0 if bell_fall else 520, rope_sway=sway_at(t), glow_flower=0.0)
    if 40.9 <= t < 84.0:                             # الفانوس المضيء على الأرض
        b += lantern(1250, FY + 12 - 116 * 0.9, 0.9, 1.0, t)
    if 71.5 < t < 75.0:                              # موجات رنين الجرس
        for i in range(3):
            ph = ((t - 71.5) * 0.9 + i / 3) % 1.0
            r_ = 100 + ph * 400
            b += f'<circle cx="{tx}" cy="{BELL_TOP:.0f}" r="{r_:.0f}" fill="none" stroke="{GLOW}" stroke-width="7" opacity="{0.8 * (1 - ph) * (1 - rng(t, 74.0, 75.0)):.2f}"/>'
    if 49.6 < t < 60.0:
        b += tower_shadow(t)
    if t >= 82.55:
        b += f'<rect x="0" y="{FY + 10}" width="0" height="0"/>'
    # القلم على الأرض
    if 42.5 <= t < 43.4:
        b += pencil(PEN, 170)
    elif 45.8 <= t < 84.6:                           # يلتقطه غُصين قبل أن يحمل صديقه
        b += pencil((1470, FY + 14), 196)
    if 42.0 <= t < 42.5:
        u = (t - 42.0) / 0.5
        b += pencil((lerp(1010, PEN[0], u), lerp(FY - 260, PEN[1], u * u)), 170 * u - 60)
    # الذئب ورصّوص
    wx, wfl, kw = wolf_state(t)
    b += wolf(wx, FY, WK, wfl, t, **kw)
    if 41.3 <= t < 72.2:
        jx, jy = WOLF_LAST["jaw_w"]
        flail = 1.0 - 0.8 * rng(t, 64.6, 70.0)
        b += bird_in_jaw(jx, jy, t, flail=flail)
    elif t < 40.9:                                   # يصل راكضاً إلى البرج
        bx = kf(t, [(40.4, 760.0), (40.9, 1010.0)], ease=False)
        b += B(bx, P(bird_walk(bx * 0.06, 0.8), crest=1.0, brow=1, mouth="open", look=(1, 0), pupil=0.12, armR=(96, -116),
                     armL=(-110, -160), pencil=-130, pencil_in="L", wing_cut=1.0, wounds=wounds_at(t)), t)
    elif t < 41.3:
        b += B(1010, P(crest=1.0, brow=1, mouth="open", look=(-1, 0), pupil=0.1, armR=(96, -116), armL=(-110, -170),
                       pencil=-130, pencil_in="L", wing_cut=1.0, wounds=wounds_at(t)), t, flip=True)
    elif t < 72.8:                                   # يسقط من الفكّ
        u = (t - 72.2) / 0.6
        b += limp_bird(1010, lerp(FY - 160, FY - 10, u * u), BK, -84 * u, t, lid=0.6)
    elif t < 80.5:
        b += limp_bird(1010, FY - 10, BK, -84, t, lid=0.6 + 0.2 * math.sin(t))
    elif t < 85.0:
        bx = kf(t, [(80.5, 1010.0), (81.6, 1460.0)]) if t < 84.0 else 1460
        if t < 84.0:
            b += limp_bird(bx, FY - 10, BK, -84, t, lid=0.8)
    b += dizzy(t)
    # الجرس يسقط
    if bell_fall:
        bk = 0.62 * tk
        HEAD = (1240, 300)                           # فوق رأس الذئب لحظة الارتطام
        LAND = (1000, FY + 20 - 214 * bk)
        if t < 82.55:
            u = (t - 82.1) / 0.45
            bx_, by, rot = lerp(tx, HEAD[0], u), lerp(BELL_TOP, HEAD[1], u * u), -12 * u
        elif t < 83.1:
            bx_, by = arc(t, 82.55, 83.1, HEAD, LAND, 120)
            rot = -12 - 60 * rng(t, 82.55, 83.1)
        else:
            bx_, by, rot = LAND[0], LAND[1], -72 + 6 * math.sin(t * 30) * (1 - rng(t, 83.1, 84.0))
        b += bell(bx_, by, bk, rot)
        if t < 83.0:
            b += line(f"M{bx_:.0f},{by + 150:.0f} Q{bx_ + 30:.0f},{by + 260:.0f} {bx_ + 60:.0f},{min(FY, by + 360):.0f}", 8, ROPE)
        if 82.55 <= t < 85.5:                        # رنين الجرس
            for i in range(3):
                ph = ((t - 82.55) * 1.1 + i / 3) % 1.0
                b += f'<circle cx="{bx_:.0f}" cy="{by + 100:.0f}" r="{80 + ph * 420:.0f}" fill="none" stroke="{GLOW}" stroke-width="7" opacity="{0.8 * (1 - ph) * (1 - rng(t, 84.6, 85.5)):.2f}"/>'
        if t >= 83.1:
            b += ash_cloud(1000, FY - 60, t, 1.0 * (1 - rng(t, 83.4, 86.0)))
    # غُصين
    if 40.0 <= t < 94.0:
        b += yard_twig(t)
    # الريش والدم
    if t >= 41.5:
        for i, (fx, fy) in enumerate(((1060, 700), (1110, 640), (980, 690), (1150, 720))):
            ft = 41.5 + i * 0.25
            if t >= ft:
                yy = min(FY + 10, fy + (t - ft) * 120)
                b += feather(fx + 30 * math.sin((t - ft) * 2 + i), yy, 30 * math.sin(t + i), 0.9)
        b += blood_trail([(1000, FY + 20), (1040, FY + 40), (1090, FY + 24)], 1.0, op=rng(t, 41.8, 42.4))
    if t >= 72.8:
        b += blood_trail([(980, FY + 30), (1100, FY + 22), (1240, FY + 36)], 1.1)
    if 84.0 <= t:
        b += blood_trail([(1500, FY + 30), (1640, FY + 20), (1780, FY + 34)], 1.0, op=rng(t, 85.5, 88.0))
    b += ash_fall(t, 60)
    return b


# ================================================================== ٥٠–٦٠ الظلّ على جدار البرج
def scene_wall(t):
    b = ash_world(t, ground=False)
    b += shape(f"M0,{GY - 10} L0,60 L1920,40 L1920,{GY - 10}Z", "#5E4E80", 4)
    for i in range(6):
        b += line(f"M0,{140 + i * 130} L1920,{120 + i * 130}", 2.4, "#4C3E6C")
    b += ash_ground(t, GY - 30)
    shk = math.sin(t * 13) * (1 - 0.6 * rng(t, 56.0, 60.0))
    sh = wolf(760, GY - 40, 1.45, False, t, mouth=0.3, head=-14 + 10 * shk)
    jx, jy = WOLF_LAST["jaw_w"]
    sh += line(f"M{jx},{jy} L{jx + 6},{jy + 60}", 22, INK)
    sh += B(jx + 90, P(crest=1.0, brow=1, mouth="open", look=(-1, 0.4), pupil=0.1, armR=(70, -150 + 14 * shk), armL=(-120, -170 - 14 * shk),
                       pencil_in="X", wounds=1.0), t, y=jy + 200, k=1.2, rot=-14 + 22 * shk)
    b += shadow_of(sh)
    for i in range(7):                               # ريش يتساقط
        ft = 50.2 + i * 1.2
        if t >= ft:
            fx = 1150 + (i * 97) % 300
            yy = min(GY + 20, 380 + (t - ft) * 140)
            b += feather(fx + 40 * math.sin((t - ft) * 2 + i), yy, 40 * math.sin(t * 1.5 + i), 1.3)
    pts = [(1120, GY + 10), (1200, GY + 36), (1290, GY + 20), (1380, GY + 46), (1250, GY + 60)]
    n = int(min(len(pts), max(0, (t - 50.5) / 1.6 + 1)))
    if n:
        b += blood_trail(pts[:n], 1.5)
    # غُصين يزحف ويده لا تصل
    x = kf(t, [(50.0, 1720.0), (60.0, 1560.0)])
    c = math.sin(t * 5)
    b += G(x, P(leaves=0.6, brow=-1, look=(-1, 0.3), pupil=0.14, tilt=-14, dy=40, armL=(-66, -166 + 8 * c), armR=(76, -166 - 8 * c),
                ankles=[(-70, -30), (30, -30)]), t, y=GY + 40, k=0.9, flip=True)
    b += pencil((1460, GY + 50), 200)
    return b


# ================================================================== ٩٤–١٠٠ يحمله إلى التجويف
def scene_carry(t):
    b = ash_world(t)
    b += shape(f"M1500,{FY + 10} C1500,600 1560,520 1700,520 C1840,520 1900,600 1900,{FY + 10}Z", "#2A1F38", 5)
    b += shape(f"M1580,{FY + 10} C1580,690 1620,640 1700,640 C1780,640 1820,690 1820,{FY + 10}Z", "#05030A", 4)
    for i in range(5):
        b += line(f"M{1520 + i * 80},{560 + 30 * (i % 2)} q{-30 + 15 * i},120 {-10 + 10 * i},300", 6, "#3A2A30")
    b += hollow_log(240, GY - 20, 0.9, eyes=0.8 * (1 - rng(t, 95.6, 97.0)), t=t, flip=True)
    x = kf(t, [(94.0, 300.0), (99.6, 1640.0)], ease=False)
    drops = [(px, FY + 24 + (i % 2) * 10) for i, px in enumerate(range(260, int(x) - 40, 130))]
    b += blood_trail(drops, 0.9)
    op = 1 - rng(t, 99.0, 99.8)
    b += f'<g opacity="{op:.2f}">{carry(x, t)}</g>'
    b += ash_fall(t, 60)
    return b


# ================================================================== ١٠٠–١١٤ العلاج عبر ثلاث ليالٍ
NIGHTS = (100.0, 104.6, 109.3, 114.0)


def hollow_bg(t, dawn=0.0):
    b = f'<rect width="{W}" height="{H}" fill="#120C1E"/>'
    b += shape("M700,380 C760,200 1160,200 1220,380Z", "#2A1E44", 3)
    if dawn:
        b += f'<path d="M700,380 C760,200 1160,200 1220,380Z" fill="#E8C47A" opacity="{0.35 * dawn:.2f}"/>'
        b += f'<path d="M760,380 L1160,380 L1300,900 L620,900Z" fill="#E8C47A" opacity="{0.08 * dawn:.3f}"/>'
    b += shape("M140,1080 C120,700 300,300 960,280 C1620,300 1800,700 1780,1080Z M700,380 C760,200 1160,200 1220,380Z", "#2A1F38", 6).replace("<path", '<path fill-rule="evenodd"', 1)
    b += f'<ellipse cx="900" cy="820" rx="560" ry="260" fill="{MOSS_L}" opacity="0.12"/>'
    b += shape("M300,1080 C320,880 620,820 960,820 C1300,820 1600,880 1620,1080Z", "#3A2C48", 4)
    b += shape(blob(800, 930, 210, 40, seed=3, amp=0.1), "#5E4E3A", 3)
    return b


def scene_hollow(t):
    n = 0 if t < NIGHTS[1] else 1 if t < NIGHTS[2] else 2
    u = (t - NIGHTS[n]) / (NIGHTS[n + 1] - NIGHTS[n])
    b = f'<rect width="{W}" height="{H}" fill="#120C1E"/>'
    b += shape("M700,380 C760,200 1160,200 1220,380Z", "#2A1E44", 3)
    b += ash_fall(t, 14, area=(700, 200, 520, 180))
    mx = 760 + 400 * u
    my = 330 - 70 * math.sin(math.pi * u)
    b += f'<circle cx="{mx:.0f}" cy="{my:.0f}" r="44" fill="{MOON}" opacity="0.9"/>'
    b += shape("M140,1080 C120,700 300,300 960,280 C1620,300 1800,700 1780,1080Z M700,380 C760,200 1160,200 1220,380Z", "#2A1F38", 6).replace("<path", '<path fill-rule="evenodd"', 1)
    b += pencil((1440, 900), -70)
    b += f'<ellipse cx="900" cy="820" rx="560" ry="260" fill="{MOSS_L}" opacity="0.12"/>'
    b += shape("M300,1080 C320,880 620,820 960,820 C1300,820 1600,880 1620,1080Z", "#3A2C48", 4)
    b += shape(blob(800, 930, 210, 40, seed=3, amp=0.1), "#5E4E3A", 3)
    lid = (0.95, 0.8, kf(t, [(109.3, 0.75), (112.4, 0.75), (113.6, 0.35)]))[n]
    b += limp_bird(820, 900, 1.0, -88, t, lid=lid)
    b += bandage(700, 870, 1.1, -70)
    b += lantern(1010, 760, 1.1, 1.0, t)
    moss = (1.0, 0.7, 0.45)[n] * (0.85 + 0.15 * math.sin(t * 2))
    b += glow_moss(520, 960, moss) + glow_moss(1080, 970, 0.7 * moss)
    sit = dict(dy=46, ankles=[(-60, -30), (40, -30)])
    if n == 0:
        tend = pulse(t, 101.0, 103.4)
        tp = P(sit, leaves=0.4, brow=1, look=(-1, 0.4), lid=0.3, pupil=0.2, armL=(-60, -150),
               armR=(76 + 10 * tend * math.sin(t * 5), -170 + 8 * tend))
    elif n == 1:
        up = rng(t, 106.2, 106.6) * (1 - rng(t, 108.2, 108.8))
        if up > 0.5:
            tp = P(leaves=1.0, brow=-1, look=(1, -0.6), lid=0.0, pupil=0.12, armL=(-70, -170), armR=(70, -170))
        else:
            tp = P(sit, leaves=0.3, brow=1, look=(-1, 0.3), lid=0.5, pupil=0.2, armL=(-60, -150), armR=(70, -160))
    else:
        clean = pulse(t, 109.8, 112.0)
        wake = rng(t, 112.6, 113.4)
        tp = P(sit, leaves=0.4 + 0.6 * wake, look=(-1, 0.4), lid=0.4 * (1 - wake), pupil=0.2 + 0.04 * wake,
               armL=(-60, -150), armR=(76 + 10 * clean * math.sin(t * 6), -170))
    b += G(1180, tp, t, y=930, k=0.95, flip=True)
    return b


# ================================================================== ١١٤–١٢٠ يقف أخيراً متّكئاً
def scene_end(t):
    """الشفاء والنهوض داخل الكهف، ثم يخرجان معاً."""
    b = hollow_bg(t, dawn=0.4 + 0.6 * rng(t, 114.0, 118.0))
    b += glow_moss(520, 960, 0.4) + glow_moss(1080, 970, 0.3)
    b += wolf(330, 700, 0.5, False, t, eyes_only=True, glow=pulse(t, 117.4, 118.8))   # عينان في ظلام الكهف
    walk = [(117.0, 0.0), (119.8, 420.0)]
    dx = kf(t, walk, ease=False)
    mv = moving(t, walk)
    stand = rng(t, 114.2, 115.8)
    look = 116.0 < t < 117.0
    bx, tx = 820 + dx, 1120 + dx
    bk, gk, fy = 1.0, 0.95, 935
    if t < 116.6:
        b += lantern(1010, 760, 1.1, 1.0, t)
    b += pencil((1440, 900), -70) if t < 116.2 else ""
    tw = twig_walk(dx * 0.05, 0.4) if mv else {}
    if t < 116.2:
        tp = P(leaves=0.8, look=(-1, 0.3), lid=0.3, pupil=0.2, armL=(-80, -190 + 40 * (1 - stand)), armR=(60, -150))
    else:
        tp = P(tw, leaves=0.9, look=(1, 0.1) if mv else (-1, 0.3), pupil=0.2, armL=(-60, -150), armR=(60, -150))
    b += G(tx, tp, t, y=fy, k=gk, flip=t < 116.2)
    if t >= 116.6:
        b += twig_lantern(t, gk)
    bw = bird_walk(dx * 0.06, 0.4) if mv else {}
    pose = P(bw, crest=0.2 + 0.4 * stand, brow=1, mouth="none", look=(1, -0.3) if look else (1, 0.1), lid=0.6 - 0.2 * stand, pupil=0.2,
             tilt=4 * stand, armR=(100, -70), pencil=-40, armL=(-60, -170), wounds=wounds_at(t), wing_cut=1.0)
    if t < 116.2:
        pose = P(pose, pencil_in="X")
    if stand < 1:
        pose = P(crest=0.2, brow=1, mouth="none", look=(1, 0.1), lid=0.6, pupil=0.2, armR=(70, -40 - 30 * stand), armL=(-60, -56),
                 pencil_in="X", wounds=wounds_at(t), wing_cut=1.0, ankles=[(-34, -10), (30, -14)])
    b += B(bx, pose, t, y=fy, k=bk, rot=-84 * (1 - stand))
    if stand > 0.9:
        b += bandage(bx - 62 * bk / 0.9, fy - 140 * bk / 0.9, 0.8, -40)
    return b


SCENES = dict(path=scene_path, tower=scene_tower, bridge=scene_bridge,
              yard=scene_yard, wall=scene_wall, carry=scene_carry, hollow=scene_hollow, end=scene_end)


# ================================================================== الكاميرا
SHOTS = [
    (0.0, 2.6, "path", (520, 700, 1.6), (EYES[0], EYES[1], 3.6)),  # الخطّاف: الجذع، والعينان تنفتحان + زمجرة
    (2.6, 5.8, "path", (100, 640, 1.2), (400, 660, 1.3)),          # يمشيان بالفانوس الفارغ نحو الجذع
    (5.8, 9.4, "path", (960, 620, 1.0), (960, 600, 1.02)),         # يرتاحان بجانب الجذع؛ العينان خلفهما؛ الفانوس نحو البرج
    (9.4, 12.0, "path", (EYES[0] + 60, EYES[1], 2.6), (EYES[0], EYES[1], 3.2)),      # يكملان، والعينان تتبعانهما
    (12.0, 16.0, "bridge", (500, 620, 1.2), (850, 620, 1.25)),      # عبور الجسر بحذر
    (16.0, 20.0, "bridge", (900, 560, 1.0), (1150, 560, 1.05)),     # عينان في الظلام خلفهما
    (20.0, 21.8, "tower", (960, 560, 1.3), (1060, 480, 1.7)),       # يصلان إلى البرج
    (21.8, 24.6, "tower", (1070, 500, 2.0), (1080, 620, 1.7)),      # يقطف الزهرة، الخدش، قطرة الدم
    (24.6, 28.6, "tower", (1140, 700, 1.7), (1170, 690, 1.85)),     # الفانوس يضيء
    (28.6, 30.0, "tower", (1000, 640, 1.2), (980, 640, 1.25)),      # زمجرة: يلتفتان
    (30.0, 33.4, "bridge", (1000, 600, 1.0), (1000, 620, 1.02)),    # الذئب يعبر الجسر، ورصّوص يهزّه
    (33.4, 37.2, "bridge", (1240, 820, 1.6), (1240, 800, 1.7)),     # الجسر ينهار، يتدلّى من وشاحه
    (37.2, 39.0, "bridge", (1000, 640, 1.2), (1100, 640, 1.2)),     # يسحبه، والذئب على الضفة الأخرى
    (39.0, 40.4, "bridge", (1100, 560, 1.0), (1300, 560, 1.0)),     # يركضان نحو البرج، والذئب يقفز الفجوة
    (40.4, 44.0, "yard", (900, 620, 1.2), (960, 600, 1.25)),        # يمسكه من الوشاح، القلم يسقط
    (44.0, 47.4, "yard", (1150, 640, 1.2), (1250, 640, 1.2)),      # ضربة القلم ثم يُطرح غُصين
    (50.0, 56.0, "yard", (1530, 650, 2.4), (1520, 640, 2.3)),       # الظلّ على جدار البرج
    (56.0, 60.0, "yard", (1250, 640, 1.1), (1350, 660, 1.15)),      # الذئب يمسكه، وغُصين مطروح يمدّ يده
    (60.0, 64.6, "yard", (1560, 720, 1.35), (1500, 700, 1.3)),      # يرى الحبل ويزحف
    (64.6, 70.0, "yard", (1380, 640, 1.35), (1380, 480, 1.45)),     # يتسلّق
    (70.0, 72.2, "yard", (1340, 380, 1.25), (1240, 420, 1.1)),      # الجرس يرنّ
    (72.2, 74.0, "yard", (900, 600, 1.05), (950, 620, 1.1)),        # الذئب يفلته
    (74.0, 75.8, "yard", (1050, 760, 1.6), (1070, 760, 1.7)),      # يضمّه
    (79.8, 84.0, "yard", (1100, 600, 1.0), (1150, 600, 1.05)),      # الحبل ينقطع والجرس يسقط
    (84.0, 90.0, "yard", (1500, 700, 1.3), (1800, 680, 1.35)),      # يحمله بين ذراعيه
    (90.0, 94.0, "yard", (700, 640, 1.4), (500, 640, 1.25)),        # الذئب أعرج يهرب
    (94.0, 100.0, "carry", (700, 700, 1.3), (1450, 700, 1.3)),      # إلى التجويف
    (100.0, 104.6, "hollow", (900, 640, 1.1), (880, 650, 1.15)),    # الليلة الأولى
    (104.6, 109.3, "hollow", (960, 600, 1.0), (960, 620, 1.05)),    # الليلة الثانية
    (109.3, 114.0, "hollow", (860, 760, 1.3), (840, 780, 1.45)),    # الليلة الثالثة: يفتح عينيه
    (114.0, 120.0, "end", (900, 760, 1.3), (1080, 700, 1.15)),     # يقف ويمشيان
]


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
    a = max(1 - rng(t, 0.0, 0.25), rng(t, 119.0, 119.9), pulse(t, 104.1, 105.1), pulse(t, 108.8, 109.8), pulse(t, 99.6, 100.4),
            pulse(t, 113.6, 114.4))
    if 71.5 < t < 72.0:
        out += f'<rect width="{W}" height="{H}" fill="{GLOW}" opacity="{0.35 * (1 - (t - 71.5) / 0.5):.3f}"/>'
    if a > 0:
        out += f'<rect width="{W}" height="{H}" fill="#000" opacity="{min(1, a):.3f}"/>'
    return out


def shake(t):
    s = 6 * pulse(t, 28.6, 29.4) + 8 * pulse(t, 33.0, 33.6) + 5 * pulse(t, 41.2, 41.7) + 6 * pulse(t, 44.4, 44.8) + 4 * pulse(t, 45.8, 46.2) \
        + 7 * pulse(t, 71.5, 72.6) + 14 * pulse(t, 82.55, 83.6) + 3 * pulse(t, 1.0, 1.6)
    return (s * math.sin(t * 61), s * math.cos(t * 47))


CUTS = [(47.4, 64.6), (75.8, 79.8), (90.0, 94.0)]           # مقاطع حُذفت لتقصير الانتظار
DUR = 120.0 - sum(b - a for a, b in CUTS)


def old_t(t):
    for a, b in CUTS:
        if t >= a:
            t += b - a
    return t


def new_t(t):
    """الزمن القديم ← الزمن الجديد (None إن كان داخل مقطع محذوف)."""
    d = 0.0
    for a, b in CUTS:
        if a <= t < b:
            return None
        if t >= b:
            d += b - a
    return t - d


def frame(t):
    t = old_t(t)
    s = shot(t)
    world = SCENES[s[2]](t)
    cx, cy, z = camera(t, s)
    sx, sy = shake(t)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{SHADOW_DEFS}<rect width="{W}" height="{H}" fill="{INK}"/>'
            f'<g transform="translate({960 + sx:.1f},{540 + sy:.1f}) scale({z:.4f}) translate({-cx:.1f},{-cy:.1f})">{world}</g>{overlays(t)}</svg>')


EVENTS = sorted([
    (0.0, "wind"), (1.0, "growl"), (2.6, "walk"), (5.8, "notice"), (7.0, "look"), (7.6, "eyes"), (9.4, "walk"), (12.0, "walk_slow"),
    (12.6, "swing"), (15.6, "eyes"), (16.4, "walk_slow"), (17.0, "swing"), (20.0, "walk"), (21.0, "hop"), (22.4, "plant"), (23.4, "scratch"),
    (24.3, "drip"), (24.6, "hop"), (26.4, "wake"), (27.0, "look"), (28.6, "growl_big"), (29.0, "gasp"), (30.6, "growl"), (31.6, "swing"),
    (31.8, "run"), (32.8, "thud_soft"), (33.1, "thud_soft"), (33.4, "bridge_break"), (33.8, "catch"), (35.0, "growl"), (37.2, "pull"),
    (38.4, "run"), (39.0, "leap"), (40.4, "chase"), (41.2, "snap"), (41.5, "feathers"),
    (42.0, "pencil_drop"), (42.5, "pencil_land"), (42.4, "run"), (43.3, "pick"), (44.4, "hit"), (45.2, "swipe"), (45.8, "thud"), (46.3, "stand"), (46.8, "run"),
    (64.6, "climb"), (70.0, "swing"),
    (71.5, "bell"), (72.2, "release"), (72.8, "thud_soft"), (73.2, "slide"), (74.0, "run"), (75.0, "hug"), (79.9, "growl"),
    (80.5, "drag"), (81.0, "chase"), (81.9, "yank"), (82.1, "snap_rope"), (82.55, "bell_crash"), (82.6, "bell"), (82.8, "growl_big"), (83.1, "thud"), (83.6, "chase"), (84.0, "lift"),
    (85.0, "walk_heavy"), (94.0, "walk_heavy"), (99.0, "enter"),
    (100.0, "night"), (101.0, "tend"), (104.6, "night"), (106.2, "noise"), (109.3, "night"), (109.8, "tend"), (112.6, "wake"),
    (114.2, "stand"), (116.0, "look"), (117.0, "walk_slow"), (117.4, "eyes"), (119.2, "end")])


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
        SK.report("أثر الدم (كل 0.1 ث)")
    elif mode == "--events":
        EVENTS = [(round(new_t(a), 3), e) for a, e in EVENTS if new_t(a) is not None]
        json.dump(EVENTS, open(f"{S}/events.json", "w"))
        print(len(EVENTS))
