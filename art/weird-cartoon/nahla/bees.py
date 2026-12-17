"""شخصيات حلقة النحلة (مستقلة عن رصّوص وغُصين) — أسلوب weird-cartoon: نسب مكسورة، عيون غير متساوية، خطّ خارجي سميك.
- «شَهدة» البطلة: نحلة نحيلة بعين ضخمة وأخرى صغيرة، وشاح وردي صغير، قرنا استشعار ملتفّان.
- «دبدوب» الصديق القلِق: نحلة مدوّرة جداً بجناحين صغيرين، يفرك يديه.
- «إبرة» الصديقة الكبيرة: نحلة طويلة رفيعة بقرن مائل ونظّارة دائرية.
- «بُطء» الحلزون المعالج: صدفة حلزونية ضخمة، عينان على عصوين، يحمل ورقة ضماد.
الأصل في منتصف الصدر، والمحور y للأسفل، والوجه نحو اليمين (+x).
"""
import math, sys
sys.path.insert(0, "/home/user/mirai-sanad-series/art/weird-cartoon/duo")
from chars import INK, CREAM, PINK, blob, shape, line, eye  # noqa

YEL, YEL_D = "#F7C531", "#D9A516"
STRIPE = "#2B2438"
FUZZ = "#E8A33D"
WINGC = "#DDF1FF"
SCARF_P, SCARF_PD = "#FF6FA8", "#D9407A"
SNAIL, SNAIL_D = "#B9D98A", "#8FB866"
SHELL, SHELL_D, SHELL_L = "#C98A5A", "#9A6338", "#E2B486"
LEAF, LEAF_D = "#5ED69B", "#3BAF78"
_ID = [0]

KINDS = {
    #          abd rx, ry   thorax  head r  eyes (big, small)     wing len  stripes
    "shahda": dict(arx=58, ary=34, th=26, hr=26, e1=17, e2=9, wl=92, st=3, ant=1.0),
    "dabdoub": dict(arx=62, ary=52, th=30, hr=30, e1=13, e2=12, wl=54, st=2, ant=0.7),
    "ibra": dict(arx=82, ary=24, th=22, hr=22, e1=11, e2=8, wl=100, st=4, ant=1.3),
}


def wing(x, y, ang, ln, flap, torn=0.0, wrap=0.0):
    a = math.radians(ang + flap)
    tip = (x + ln * math.cos(a), y + ln * math.sin(a))
    nx, ny = -math.sin(a) * ln * 0.3, math.cos(a) * ln * 0.3
    mx, my = (x + tip[0]) / 2, (y + tip[1]) / 2
    if torn > 0:     # حافة ممزّقة: الطرف أقصر ومسنّن
        tx, ty = x + ln * (1 - 0.6 * torn) * math.cos(a), y + ln * (1 - 0.6 * torn) * math.sin(a)
        d = (f"M{x:.1f},{y:.1f} Q{mx + nx:.1f},{my + ny:.1f} {tx + nx * 0.3:.1f},{ty + ny * 0.3:.1f} "
             f"L{tx - nx * 0.1:.1f},{ty - ny * 0.1:.1f} L{tx + nx * 0.15 - (tx - x) * 0.08:.1f},{ty + ny * 0.15 - (ty - y) * 0.08:.1f} "
             f"L{tx - nx * 0.4:.1f},{ty - ny * 0.4:.1f} Q{mx - nx * .5:.1f},{my - ny * .5:.1f} {x:.1f},{y:.1f}Z")
    else:
        d = f"M{x:.1f},{y:.1f} Q{mx + nx:.1f},{my + ny:.1f} {tip[0]:.1f},{tip[1]:.1f} Q{mx - nx * .5:.1f},{my - ny * .5:.1f} {x:.1f},{y:.1f}Z"
    out = f'<path d="{d}" fill="{WINGC}" fill-opacity="0.6" stroke="{INK}" stroke-width="2.6"/>'
    out += line(f"M{x:.1f},{y:.1f} Q{mx + nx * 0.3:.1f},{my + ny * 0.3:.1f} {(x + tip[0] * 2) / 3:.1f},{(y + tip[1] * 2) / 3:.1f}", 1.2, "#8FB3D6")
    if wrap > 0:     # ضماد ورقة ملفوف حول منتصف الجناح
        cx, cy = x + ln * 0.42 * math.cos(a), y + ln * 0.42 * math.sin(a)
        out += f'<g opacity="{min(1, wrap):.2f}" transform="translate({cx:.1f},{cy:.1f}) rotate({math.degrees(a):.1f})">'
        out += shape(f"M-16,-15 Q0,-22 16,-15 L14,15 Q0,21 -14,15Z", LEAF, 2.6) + line("M-14,-4 L14,-4 M-14,6 L14,6", 1.2, LEAF_D)
        out += line("M-16,-15 q-10,-8 -4,-16", 2, "#EDEDED") + "</g>"
    return out


def leg(x, y, sp, t, k=1.0, col=STRIPE):
    sw = 3 * math.sin(t * 5 + x)
    return line(f"M{x:.1f},{y:.1f} l{sp * 14 * k:.1f},{(10 + sw) * k:.1f} l{sp * 6 * k:.1f},{14 * k:.1f}", 2.6, col)


def draw_bee(kind="shahda", t=0.0, flap=None, look=(0.6, 0.1), lid=0.3, mood="flat", hurt=0.0, wrap=0.0,
             armL=None, armR=None, tilt=0.0, squash=0.0, tear=0.0, blush=0.0, pollen=0.0, scarf=None):
    """mood: flat | smile | worried | cry | joy | sleep.  hurt 0..1 تمزّق الجناح الأمامي، wrap ضماد الورقة."""
    K = KINDS[kind]
    _ID[0] += 1
    flap = 38 * math.sin(t * 55) if flap is None else flap
    sq = 1 + 0.12 * squash
    b = ""
    # الجناح الخلفي
    b += wing(-6, -20, -128, K["wl"] * 0.85, -flap * 0.8)
    # البطن المخطّط
    ax, ay, rx, ry = -K["th"] - K["arx"] * 0.8, 6, K["arx"] * sq, K["ary"] / sq
    cid = f"bz{_ID[0]}"
    bd = blob(ax, ay, rx, ry, seed=3, amp=0.04, n=12, rot=-0.2 + math.radians(tilt) * 0.3)
    b += f'<clipPath id="{cid}"><path d="{bd}"/></clipPath><path d="{bd}" fill="{YEL}"/>'
    g = ""
    for i in range(K["st"]):
        sx = ax + rx * 0.7 - (i + 0.6) * (1.5 * rx / (K["st"] + 0.6))
        g += f'<path d="M{sx - 9:.1f},{ay - ry - 6:.1f} Q{sx - 18:.1f},{ay:.1f} {sx - 9:.1f},{ay + ry + 6:.1f} L{sx + 7:.1f},{ay + ry + 6:.1f} Q{sx - 2:.1f},{ay:.1f} {sx + 7:.1f},{ay - ry - 6:.1f}Z" fill="{STRIPE}"/>'
    b += f'<g clip-path="url(#{cid})">{g}<path d="M{ax - rx},{ay + ry * 0.4} Q{ax},{ay + ry * 1.2} {ax + rx},{ay + ry * 0.4} L{ax + rx},{ay + ry + 5} L{ax - rx},{ay + ry + 5}Z" fill="#000" opacity="0.12"/></g>'
    b += f'<path d="{bd}" fill="none" stroke="{INK}" stroke-width="3.6"/>'
    b += shape(f"M{ax - rx + 4:.1f},{ay - 4:.1f} l-16,6 l15,6Z", STRIPE, 2)                      # الإبرة
    b += line(f"M{ax - rx * 0.4:.1f},{ay - ry * 0.6:.1f} q{rx * 0.3:.1f},-{ry * 0.3:.1f} {rx * 0.6:.1f},-{ry * 0.2:.1f}", 3, "#FFF3C4")
    # الأرجل
    for i, (lx, sp) in enumerate(((-10, -0.8), (2, 0.1), (14, 0.9))):
        b += leg(lx, K["th"] * 0.7, sp, t + i)
    # الصدر المنفوش
    b += shape(blob(0, 0, K["th"], K["th"] * 0.92, seed=7, amp=0.1, n=14), FUZZ, 3.4)
    for i in range(6):
        a = i * 1.05
        b += line(f"M{K['th'] * 0.5 * math.cos(a):.1f},{K['th'] * 0.5 * math.sin(a):.1f} l{4 * math.cos(a + 1):.1f},{4 * math.sin(a + 1):.1f}", 1.2, YEL_D)
    if pollen > 0:           # أكياس اللقاح على الرجل الخلفية
        b += f'<circle cx="-22" cy="{K["th"] * 0.7 + 22:.1f}" r="{3 + 7 * pollen:.1f}" fill="#FF9F1C" stroke="{INK}" stroke-width="2"/>'
    if (kind == "shahda") if scarf is None else scarf:     # الوشاح الوردي
        b += shape(f"M{K['th'] * 0.4},-{K['th'] * 0.9} Q{K['th'] + 10},-4 {K['th'] * 0.5},{K['th'] * 0.8} L{K['th'] * 0.2},{K['th'] * 0.5} Q{K['th'] * 0.7},-4 {K['th'] * 0.1},-{K['th'] * 0.6}Z", SCARF_P, 2.6)
        fl = 5 * math.sin(t * 6)
        b += shape(f"M{K['th'] * 0.3},-{K['th'] * 0.7} q-30,{-10 + fl:.1f} -46,{6 + fl:.1f} l8,10 q14,{-8 + fl:.1f} 36,-6Z", SCARF_PD, 2.4)
    # الذراعان (اختياريتان) خلف الرأس
    for arm, col in ((armL, STRIPE), (armR, STRIPE)):
        if arm:
            b += line(f"M8,-6 Q{(8 + arm[0]) / 2 + 6:.1f},{(arm[1] - 6) / 2 - 8:.1f} {arm[0]:.1f},{arm[1]:.1f}", 3.2, col)
            b += f'<circle cx="{arm[0]:.1f}" cy="{arm[1]:.1f}" r="4.5" fill="{STRIPE}"/>'
    # الجناح الأمامي (المصاب)
    b += wing(4, -24, -100, K["wl"], flap, torn=hurt, wrap=wrap)
    # الرأس
    hx, hy, hr = K["th"] + K["hr"] * 0.75, -K["th"] * 0.55, K["hr"]
    b += shape(blob(hx, hy, hr, hr * 0.95, seed=11, amp=0.05), YEL, 3.4)
    # قرنا الاستشعار الملتفّان
    an = K["ant"]
    for dx, cur in ((-6, -1), (8, 1)):
        bx, by = hx + dx, hy - hr * 0.85
        tx, ty = bx + cur * 10 * an + (8 if mood == "joy" else 0), by - 34 * an + (10 if mood in ("worried", "cry") else 0)
        b += line(f"M{bx:.1f},{by:.1f} Q{bx + cur * 4:.1f},{by - 18 * an:.1f} {tx:.1f},{ty:.1f}", 2.6, STRIPE)
        b += line(f"M{tx:.1f},{ty:.1f} a5,5 0 1 {1 if cur > 0 else 0} {cur * 7:.1f},2", 2.6, STRIPE)
    # العيون غير المتساوية
    l = 1.0 if mood == "sleep" else (0.05 if mood == "joy" else (min(lid, 0.12) if mood in ("smile", "flat") and lid <= 0.3 else lid))
    b += eye(hx - 2, hy - 4, K["e1"], look=look, lid=l, pupil=0.36, fill=CREAM, lidcol=YEL)
    b += eye(hx + K["e1"] * 0.9 + 4, hy + 2, K["e2"], look=look, lid=min(1, l + 0.1), pupil=0.42, fill=CREAM, lidcol=YEL)
    if mood == "sleep":
        b += line(f"M{hx - 2 - K['e1'] * .7:.1f},{hy - 2:.1f} q{K['e1'] * .7:.1f},{K['e1'] * .5:.1f} {K['e1'] * 1.4:.1f},0", 3)
    if kind == "ibra":       # نظّارة دائرية
        b += f'<circle cx="{hx - 2}" cy="{hy - 4}" r="{K["e1"] + 4}" fill="none" stroke="{INK}" stroke-width="2.4"/>'
        b += line(f"M{hx - 2 + K['e1'] + 4},{hy - 4} L{hx + K['e1'] * 0.9 + 4 - K['e2']},{hy}", 2)
    # الفم
    mx, my = hx + hr * 0.35, hy + hr * 0.5
    if mood in ("smile", "joy"):
        b += shape(f"M{mx - 8},{my - 2} Q{mx},{my + (14 if mood == 'joy' else 8)} {mx + 10},{my - 3}Z", "#7A2E4A" if mood == "joy" else YEL, 2.4)
    elif mood in ("worried", "cry"):
        b += line(f"M{mx - 7},{my + 4} Q{mx},{my - 4} {mx + 8},{my + 4}", 2.6)
        b += line(f"M{hx - 14},{hy - K['e1'] - 8} l12,5", 2.4)
    else:
        b += line(f"M{mx - 6},{my} l12,-1", 2.4)
    if tear > 0 or mood == "cry":
        tt = (t * 1.6) % 1
        b += f'<path d="M{hx - 8:.1f},{hy + 8 + 22 * tt:.1f} q-4,8 0,10 q4,-2 0,-10Z" fill="{WINGC}" stroke="{INK}" stroke-width="1.6" opacity="{1 - tt:.2f}"/>'
    if blush > 0:
        b += f'<ellipse cx="{hx + 6}" cy="{hy + 10}" rx="7" ry="4" fill="{PINK}" opacity="{0.7 * blush:.2f}"/>'
    return f'<g transform="rotate({tilt:.1f})">{b}</g>'


def draw_snail(t=0.0, look=(-0.6, 0.0), lid=0.5, mood="flat", stretch=0.0, hold_leaf=0.0):
    """«بُطء» الحلزون المعالج — الأصل عند منتصف أسفل الجسم على الأرض، يواجه اليسار (-x)."""
    b = ""
    ln = 150 + 30 * stretch
    b += shape(f"M60,0 Q40,-38 -40,-36 Q{-ln * 0.6:.1f},-40 {-ln * 0.75:.1f},-70 Q{-ln * 0.85:.1f},-30 {-ln * 0.8:.1f},0Z", SNAIL, 3.6)
    b += line(f"M{-ln * 0.7:.1f},-8 Q-20,-14 50,-6", 1.4, SNAIL_D)
    # الصدفة
    b += shape(blob(30, -78, 74, 70, seed=5, amp=0.04), SHELL, 4)
    r = 60
    d = "M30,-78 "
    for i in range(1, 40):
        a = i * 0.32
        rr = r * i / 40
        d += f"L{30 + rr * math.cos(a):.1f},{-78 + rr * math.sin(a):.1f} "
    b += line(d, 3.2, SHELL_D) + line("M-10,-120 q20,-14 46,-10", 3, SHELL_L)
    # العينان على عصوين (عصا أطول من الأخرى)
    hx, hy = -ln * 0.72, -64
    for k, (dx, h, er) in enumerate(((-10, 70, 20), (14, 50, 14))):
        sw = 5 * math.sin(t * 2 + k)
        ex, ey = hx + dx + sw, hy - h
        b += line(f"M{hx + dx * 0.3:.1f},{hy:.1f} Q{hx + dx:.1f},{hy - h / 2:.1f} {ex:.1f},{ey:.1f}", 4.5, SNAIL_D)
        b += eye(ex, ey, er, look=look, lid=lid, pupil=0.4, fill=CREAM, lidcol=SNAIL)
    my = hy + 30
    if mood == "smile":
        b += line(f"M{hx - 14},{my} q10,8 20,0", 3)
    else:
        b += line(f"M{hx - 12},{my} l18,1", 2.6)
    if hold_leaf > 0:
        b += f'<g opacity="{hold_leaf:.2f}">' + shape(blob(hx - 40, my + 6, 30, 12, seed=2, amp=0.05, rot=-0.3), LEAF, 2.6) + "</g>"
    return b


TRUNK = "#7A5234"
TREE_LEAF = ("#3F8F3A", "#4FA444", "#5DB84F", "#2F7A2E")


def big_tree(t=0.0):
    """شجرة ضخمة: جذع عريض بجذور، فرع أفقي تتدلّى منه الخلية، وتاج كثيف عالٍ (أحداثيات الخلية)."""
    sw = 4 * math.sin(t * 0.9)
    s = ""
    # تاج خلفي داكن
    for i, (cx, cy, rx, ry) in enumerate(((-700, -900, 420, 300), (-200, -980, 460, 300), (300, -860, 380, 260),
                                          (-1100, -700, 320, 240), (650, -620, 300, 200))):
        s += shape(blob(cx + sw, cy, rx, ry, seed=60 + i, amp=0.09), TREE_LEAF[3], 4)
    # الجذع والجذور
    s += shape("M-700,330 C-640,250 -600,120 -610,-200 C-615,-420 -640,-560 -700,-700 L-420,-700 "
               "C-460,-560 -470,-420 -460,-200 C-455,80 -420,250 -330,330 Z", TRUNK, 4.5)
    s += line("M-560,300 Q-575,120 -560,-80", 3, "#5C3C24") + line("M-500,250 Q-512,40 -505,-260", 3, "#5C3C24")
    s += line("M-610,-260 Q-700,-420 -900,-560", 40, TRUNK) + line("M-470,-420 Q-380,-600 -260,-760", 34, TRUNK)
    # الفرع الحامل للخلية
    s += shape(f"M-470,-300 C-250,-350 0,-345 330,{-372 + sw:.0f} L340,{-350 + sw:.0f} C0,-318 -250,-320 -465,-255 Z", TRUNK, 4)
    s += line(f"M120,-340 Q200,-400 260,{-450 + sw:.0f}", 10, TRUNK)
    # تاج أمامي فاتح وكثيف
    for i, (cx, cy, rx, ry) in enumerate(((-900, -620, 260, 180), (-560, -760, 320, 220), (-150, -720, 340, 210),
                                          (230, -680, 300, 200), (520, -520, 220, 150), (-1180, -460, 200, 140),
                                          (-380, -560, 230, 150), (60, -560, 220, 140), (300, -470, 140, 90))):
        s += shape(blob(cx + sw * (1 + i % 3), cy, rx, ry, seed=80 + i, amp=0.1), TREE_LEAF[i % 3], 4)
    # أوراق صغيرة متدلّية
    for i in range(14):
        lx, ly = -1150 + i * 120, -430 + 60 * math.sin(i * 1.7)
        s += shape(blob(lx + sw * 2, ly, 34, 20, seed=120 + i, amp=0.12), TREE_LEAF[(i + 1) % 3], 2.5)
    return s


def hive(x, y, k=1.0, t=0.0, glow=0.0):
    """خلية معلّقة بغصن: طبقات بيضاوية وفتحة سداسية."""
    s = f'<g transform="translate({x},{y}) scale({k})">'
    s += big_tree(t)
    s += line("M0,-322 L0,-250", 8, "#6B4A30")
    for i, (w, hh) in enumerate(((120, 30), (150, 34), (170, 36), (165, 34), (140, 30), (100, 26))):
        yy = -240 + i * 52
        s += shape(blob(0, yy, w, hh + 12, seed=20 + i, amp=0.03), "#F2C766" if i % 2 else "#E8B44C", 3.4)
    hx = ""
    for i in range(6):
        a = math.radians(60 * i + 30)
        hx += f"{'M' if i == 0 else 'L'}{36 * math.cos(a):.1f},{-20 + 36 * math.sin(a):.1f} "
    s += f'<path d="{hx}Z" fill="#3A2412" stroke="{INK}" stroke-width="4"/>'
    if glow > 0:
        s += f'<path d="{hx}Z" fill="#FFD66B" opacity="{0.5 * glow:.2f}"/>'
    return s + "</g>"
