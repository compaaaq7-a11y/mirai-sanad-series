"""«طنّانة» — البعوضة (شخصية مقترحة لحلقة «ماذا لو شربت البعوضة الماء؟»).
بطنها قارورة زجاجية شفافة يظهر فيها ما شربت: ماء أزرق أو دم أحمر — هذه أداة القصة البصرية.
خرطومها شفّاطة طويلة مثنية، عينان غير متساويتين بجفن ثقيل (أسلوب weird-cartoon)، ستّ أرجل خيطية.
الأصل عند منتصف الصدر، والمحور y للأسفل. الحجم الطبيعي ~240 بكسل عرضاً عند k=1.
"""
import math, sys
sys.path.insert(0, "/home/user/mirai-sanad-series/art/weird-cartoon/duo")
from chars import *   # noqa  (INK, CREAM, PINK, blob, shape, line, eye ...)

M_BODY, M_BODY_D = "#C9C3D6", "#9F97B3"     # رمادي بنفسجي باهت
M_STRIPE = "#2B2438"
GLASS = "#EAF6FF"
WATER, WATER_D = "#58B9F0", "#2F8FD0"
BLOOD, BLOOD_D = "#E0344B", "#A81E33"
M_WING = "#DDEFFF"
_ID = [0]


def wing(x, y, ang, ln, flap):
    a = ang + flap
    tip = (x + ln * math.cos(math.radians(a)), y + ln * math.sin(math.radians(a)))
    nx, ny = -math.sin(math.radians(a)) * ln * 0.28, math.cos(math.radians(a)) * ln * 0.28
    d = f"M{x:.1f},{y:.1f} Q{(x + tip[0]) / 2 + nx:.1f},{(y + tip[1]) / 2 + ny:.1f} {tip[0]:.1f},{tip[1]:.1f} Q{(x + tip[0]) / 2 - nx * .5:.1f},{(y + tip[1]) / 2 - ny * .5:.1f} {x:.1f},{y:.1f}Z"
    return (f'<path d="{d}" fill="{M_WING}" fill-opacity="0.55" stroke="{INK}" stroke-width="2.2"/>'
            + line(f"M{x:.1f},{y:.1f} L{tip[0]:.1f},{tip[1]:.1f}", 1.1, "#7FA6C8"))


def leg(x, y, spread, k, t, stand):
    """رجل خيطية بثلاث قطع: ركبة عالية خارجة، ثم قدم إلى الأسفل. spread زاوية الانفراج (+ للأمام، − للخلف)."""
    sw = 3 * math.sin(t * 3 + x)
    kx, ky = x + spread * 34 * k, y - 14 * k + sw
    fx, fy = x + spread * 62 * k, y + (62 if stand else 44) * k
    return line(f"M{x:.1f},{y:.1f} L{kx:.1f},{ky:.1f} L{fx:.1f},{fy:.1f} l{(1 if spread >= 0 else -1) * 9 * k:.1f},2", 2.6, M_STRIPE)


def draw_mosq(t=0.0, fill=0.0, liquid="water", flap=None, look=(0.6, 0.1), lid=0.45, mood="flat",
              sip=0.0, stand=False, swell=0.0):
    """fill 0..1 مستوى السائل في البطن؛ swell انتفاخ مبالغ فيه (حين تشرب كثيراً)؛ sip 0..1 حركة الشفط."""
    _ID[0] += 1
    cid = f"mq{_ID[0]}"
    flap = 34 * math.sin(t * 60) if flap is None else flap
    liq, liq_d = (WATER, WATER_D) if liquid == "water" else (BLOOD, BLOOD_D)
    b = ""
    # الأرجل الخلفية
    for i, (lx, sp) in enumerate(((-14, -1.3), (-4, -0.5))):
        b += leg(lx, 20, sp, 1.0, t + i, stand)
    # البطن: قارورة زجاجية خلف الصدر
    rx, ry = 62 * (1 + 0.55 * swell), 34 * (1 + 0.7 * swell)
    cx, cy = -70 - 20 * swell, 8
    bd = blob(cx, cy, rx, ry, seed=4, amp=0.04, n=12, rot=-0.15)
    b += f'<clipPath id="{cid}"><path d="{bd}"/></clipPath>'
    b += f'<path d="{bd}" fill="{GLASS}" fill-opacity="0.85"/>'
    lvl = cy + ry - 2 * ry * max(0.0, min(1.0, fill))
    wob = 3 * math.sin(t * 6)
    b += (f'<g clip-path="url(#{cid})"><path d="M{cx - rx - 5},{lvl + wob:.1f} Q{cx},{lvl - wob:.1f} {cx + rx + 5},{lvl + wob:.1f} L{cx + rx + 5},{cy + ry + 5} L{cx - rx - 5},{cy + ry + 5}Z" fill="{liq}"/>'
          f'<path d="M{cx - rx - 5},{lvl + wob + 6:.1f} Q{cx},{lvl - wob + 6:.1f} {cx + rx + 5},{lvl + wob + 6:.1f}" stroke="{liq_d}" stroke-width="3" fill="none" opacity="0.5"/></g>')
    for k in range(3):                                    # حلقات البطن
        xx = cx - rx * 0.55 + k * rx * 0.5
        b += line(f"M{xx:.1f},{cy - ry * 0.92:.1f} Q{xx - 8:.1f},{cy:.1f} {xx:.1f},{cy + ry * 0.92:.1f}", 1.4, M_BODY_D)
    b += f'<path d="{bd}" fill="none" stroke="{INK}" stroke-width="3.2"/>'
    b += line(f"M{cx - rx * 0.5:.1f},{cy - ry * 0.55:.1f} q{rx * 0.3:.1f},-{ry * 0.25:.1f} {rx * 0.6:.1f},-{ry * 0.1:.1f}", 3, "#FFFFFF")   # لمعة الزجاج
    # الأجنحة
    b += wing(-8, -22, -150, 110, flap) + wing(4, -24, -128, 96, -flap * 0.8)
    # الصدر
    b += shape(blob(0, 0, 30, 26, seed=7, amp=0.06), M_BODY)
    for k in (-10, 4):
        b += line(f"M{k},-22 Q{k + 6},0 {k},22", 3.2, M_STRIPE)
    # الأرجل الأمامية
    for i, (lx, sp) in enumerate(((6, 0.4), (14, 1.1), (22, 1.7))):
        b += leg(lx, 20, sp, 0.95, t + 3 + i, stand)
    # الرأس
    hx, hy = 40, -18
    b += shape(blob(hx, hy, 24, 22, seed=11, amp=0.05), M_BODY)
    # العينان غير المتساويتين
    b += eye(hx + 4, hy - 6, 13, look=look, lid=lid, pupil=0.36, fill=CREAM, lidcol=M_BODY)
    b += eye(hx + 22, hy + 2, 8, look=look, lid=lid + 0.1, pupil=0.4, fill=CREAM, lidcol=M_BODY)
    # الفم والقرون
    b += line(f"M{hx - 4},{hy - 20} q-14,-26 -6,-40 M{hx + 8},{hy - 20} q4,-24 16,-34", 2.2, M_STRIPE)
    b += line(f"M{hx - 2},{hy - 50} l-4,-3 M{hx + 24},{hy - 52} l4,-4", 4, M_STRIPE)
    # الخرطوم: شفّاطة مثنية (تنقبض مع الشفط)
    sl = 64 - 10 * sip
    px, py = hx + 18, hy + 12
    b += line(f"M{px},{py} q{sl * 0.45:.1f},{6:.1f} {sl * 0.7:.1f},{sl * 0.4:.1f} t{sl * 0.2:.1f},{sl * 0.5:.1f}", 6.5, INK)
    b += line(f"M{px},{py} q{sl * 0.45:.1f},{6:.1f} {sl * 0.7:.1f},{sl * 0.4:.1f} t{sl * 0.2:.1f},{sl * 0.5:.1f}", 3.2, "#F2B6C8")
    if mood == "smile":
        b += line(f"M{hx - 2},{hy + 8} q9,8 18,0", 3)
    elif mood == "worried":
        b += line(f"M{hx - 6},{hy - 22} l12,5 M{hx + 16},{hy - 14} l10,-4", 2.4)
    return b
