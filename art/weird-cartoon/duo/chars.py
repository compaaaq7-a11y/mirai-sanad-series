"""الثنائي الثابت لقناة «الرسم الخيالي» — مطابق لتصميم المستخدم (reference.png):
- العصفور الأزرق صاحب القلم العملاق (عرف قوس قزح، منقار برتقالي، وشاح أصفر).
- الغصين ذو العين الواحدة (ورقتان فوق رأسه، حقيبة وردية على حزام أصفر، حذاء أصفر وآخر أخضر منقّط).
أطراف مطاطية بالهيكل العظمي SK.solve. الأصل بين القدمين على الأرض، والمحور y للأسفل.
"""
import math, sys
sys.path.insert(0, "/home/user/mirai-sanad-series/art/weird-cartoon/icecream-cats")
from cats import (CREAM, INK, PINK, LIME, SAGE, BLUE, f, blob, shape, line, hose, eye, Pose, body_xf, SK, LAST, OUT)

# ألوان العصفور
BIRD, BIRD_D = "#6EC1EA", "#4B97C9"
BEAK, BEAK_D = "#F59A52", "#D9783A"
SCARF, SCARF_D = "#F7C531", "#D9A516"
WING = "#6AD4C6"
CREST = ["#7C8CF0", "#FF5FA2", "#6AD4C6", "#B08CF0"]
PENCIL, PENCIL_D = "#4A4560", "#36324A"
ERASER = "#FF6FA8"
# ألوان الغصين
TWIG, TWIG_D, TWIG_L = "#B87656", "#8C553C", "#D29A78"
LEAF, LEAF_D = "#5ED69B", "#3BAF78"
BOOT_Y, BOOT_G, BOOT_GD = "#F7C531", "#9BE0B0", "#E9E86A"
BAG, BAG_D = "#D9407A", "#A82A5C"
NIGHT = "#3A1F6B"


def rot(p, ang, c=(0, 0)):
    a = math.radians(ang)
    x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a))


def stroke2(d, w, col, out=6):
    """خطّ سميك بحدّ أسود (للعرف والأغصان)."""
    return line(d, w + out, INK) + line(d, w, col)


# ================================================================== العصفور
BD = dict(leg=(30, 30), arm=(40, 38))


def crest(x, y, k=0.6, t=0.0):
    """عرف قوس قزح: k=1 منتصب (حماس/غضب)، k=0 متدلٍّ (حزن/تعب)."""
    sway = 4 * math.sin(t * 3)
    tipx = x - 22 * k + 56 * (1 - k) + sway
    tipy = y - 26 - 46 * k
    d = f"M{x},{y} C{x + 6},{y - 30 - 24 * k} {x + 34},{tipy - 18 * k} {tipx},{tipy}"
    out = line(d, 30, INK)
    for i, c in enumerate(CREST):
        out += f'<path d="{d}" fill="none" stroke="{c}" stroke-width="24" stroke-linecap="round" stroke-dasharray="26 78" stroke-dashoffset="{-26 * i}"/>'
    return out


def pencil(p, ang, L=210, W=34, wear=0.0):
    """القلم العملاق (رمز العصفور الثابت). p = موضع اليد، ang = اتجاه الرأس."""
    x, y = p
    a = 0                       # يُرسم أفقياً ثم يُدار
    back, front = -L * 0.38, L * 0.62
    h = W / 2
    body = f"M{back},{-h} L{front - 48},{-h} L{front - 48},{h} L{back},{h}Z"
    wood = f"M{front - 48},{-h} L{front - 6 + wear},{-4} L{front - 6 + wear},{4} L{front - 48},{h}Z"
    lead = f"M{front - 18 + wear},{-6} L{front + wear},0 L{front - 18 + wear},6Z"
    fer = f"M{back - 16},{-h} L{back},{-h} L{back},{h} L{back - 16},{h}Z"
    era = f"M{back - 16},{-h} L{back - 34},{-h + 3} Q{back - 44},0 {back - 34},{h - 3} L{back - 16},{h}Z"
    g = (shape(body, PENCIL, 3.4) + line(f"M{back},{-h / 3} L{front - 48},{-h / 3} M{back},{h / 3} L{front - 48},{h / 3}", 1.4, PENCIL_D)
         + shape(wood, "#F2D2A6", 3) + shape(lead, PENCIL_D, 2.4)
         + line(f"M{front - 48},{-h} l8,8 l8,-6 l8,8", 1.2)
         + shape(era, ERASER, 3.2) + shape(fer, SCARF, 3) + line(f"M{back - 8},{-h} v{W}", 1.4, SCARF_D))
    return f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang:.1f})">{g}</g>'


def tip_of_pencil(p, ang, L=210):
    a = math.radians(ang)
    return (p[0] + math.cos(a) * L * 0.62, p[1] + math.sin(a) * L * 0.62)


def foot(p, facing=1):
    x, y = p
    out = ""
    for dx in (-14, 2, 18):
        out += line(f"M{x},{y - 4} L{x + dx * facing},{y}", 7 + OUT, INK) + line(f"M{x},{y - 4} L{x + dx * facing},{y}", 7, BEAK)
    return out


def wing(p, ang, s=1.0, col=WING):
    """جناح صغير يعمل كيد: ريشات ثلاث."""
    x, y = p
    g = ""
    for i, (dx, dy, r) in enumerate(((0, -10, 0.9), (6, 0, 1.0), (2, 10, 0.8))):
        g += shape(blob(dx + 14 * r, dy, 22 * r * s, 9 * s, seed=i + 2, amp=0.05, n=9, rot=math.radians(dy * 1.5)), col, 3)
    return f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang:.1f})">{g}</g>'


def draw_bird(pose=Pose(), t=0.0):
    SK.CONTEXT["who"] = "العصفور"
    dy, tilt = pose.g("dy", 0), pose.g("tilt", 0)
    piv = (0, -70)
    T = lambda p: body_xf(p, dy, tilt, piv)
    out = []
    # الساقان البرتقاليتان الرفيعتان والأقدام الثلاثية
    hips = [T((-24, -66)), T((26, -66))]
    ank = pose.g("ankles", [(-30, -4), (34, -4)])
    for i, (h, a) in enumerate(zip(hips, ank)):
        s, e, _ = hose(h, a, *BD["leg"], hint=(h[0] + (-26 if i == 0 else 26), h[1] + 20), color=BEAK, w=7,
                       label=f"العصفور/ساق{i}", min_angle=SK.KNEE_MIN)
        out.append(s + foot(e, -1 if i == 0 else 1))
        LAST[f"bird_foot{i}"] = e
    # الجناح الخلفي (يد خلفية)
    s0 = T((-66, -128))
    s, e, ang = hose(s0, T(pose.g("armL", (-112, -150))), *BD["arm"], hint=(s0[0] - 30, s0[1] + 30), color=BIRD_D, w=10, label="العصفور/جناح0")
    if pose.g("pencil_in", "R") == "L":                 # القلم مدسوس تحت الجناح الخلفي
        out.append(pencil(e, pose.g("pencil", -130)))
    out.append(s + wing(e, ang + pose.g("wingL_rot", 0), 1.0))
    if pose.g("wing_cut", 0.0) > 0:                    # خدش الجناح من الحافة المكسورة
        out.append(f'<path d="M{e[0] - 10:.1f},{e[1] - 12:.1f} l18,14 M{e[0] - 4:.1f},{e[1] - 20:.1f} l18,14" stroke="#E0182E" stroke-width="4.5" stroke-linecap="round" fill="none"/>')
    g = []
    # ذيل وشاح يرفرف خلفه
    fl = 8 * math.sin(t * 6)
    for k, (oy, ln) in enumerate(((-96, 92), (-84, 74)) if pose.g("scarf", True) else ()):
        x0 = -58
        d = (f"M{x0},{oy - 8} C{x0 - 30},{oy - 10 + fl} {x0 - ln + 20},{oy + 10 + fl} {x0 - ln},{oy + 26 + fl * 1.3} "
             f"L{x0 - ln + 6},{oy + 40 + fl * 1.3} C{x0 - ln + 30},{oy + 24 + fl} {x0 - 26},{oy + 16} {x0},{oy + 10}Z")
        g.append(shape(d, SCARF if k == 0 else SCARF_D, 3))
        g.append(line(f"M{x0 - ln + 2},{oy + 30 + fl * 1.3} l-10,6 M{x0 - ln + 6},{oy + 36 + fl * 1.3} l-8,10", 2.4, INK))
    # العرف
    g.append(crest(4, -222, pose.g("crest", 0.6), t))
    # الجسم = رأس كروي
    body = blob(0, -146, 80, 84, seed=81, amp=0.04, n=12)
    g.append(shape(body, BIRD, 4.2))
    g.append(line("M-60,-110 q-6,20 6,34 M54,-92 q10,-8 12,-22", 1.3, BIRD_D))
    for (fx, fy) in ((-48, -118), (-40, -112), (-52, -108), (34, -88), (42, -84)):
        g.append(f'<circle cx="{fx}" cy="{fy}" r="2.4" fill="{PINK}" opacity="0.7"/>')
    # العينان: كبيرة جداً وصغيرة
    look = pose.g("look", (0.4, 0))
    lid = pose.g("lid", 0.0)
    g.append(eye(-14, -170, 42, look, lid, pose.g("pupil", 0.24), CREAM, BIRD, seed=91))
    g.append(eye(54, -184, 24, look, pose.g("lid2", lid), pose.g("pupil", 0.24) * 1.2, CREAM, BIRD, seed=92))
    for (ex, ey, er, lv) in ((-14, -170, 42, lid), (54, -184, 24, pose.g("lid2", lid))):   # عين مغمضة = خطّ منحنٍ
        if lv >= 0.95:
            g.append(line(f"M{ex - er * 0.8},{ey + 4} Q{ex},{ey + er * 0.55} {ex + er * 0.8},{ey + 4}", 4.2))
    br = pose.g("brow", 0)                              # حاجب: -1 غضب، 1 دهشة
    if br:
        g.append(line(f"M{-48},{-222 + 10 * br} Q-14,{-234 - 10 * br} {20},{-216 - 12 * br}", 4.4))
        g.append(line(f"M{32},{-196 - 6 * br} Q50,{-200 - 8 * br} {72},{-188 + 6 * br}", 4.0))
    # الفم المفتوح تحت المنقار
    mo = pose.g("mouth", "open")
    if mo == "open":
        g.append(shape("M14,-120 Q20,-92 40,-100 Q50,-108 52,-118Z", "#7A2E4A", 3))
        g.append(shape("M22,-104 Q32,-96 42,-104 Q34,-110 22,-104Z", PINK, 0))
        g.append(shape("M28,-120 l4,8 l4,-8Z", CREAM, 1.4))
    elif mo == "grit":
        g.append(shape("M14,-116 L50,-118 L48,-104 L16,-104Z", CREAM, 2.6) + line("M26,-117 v13 M38,-117 v13", 1.4))
    # المنقار الموزي الكبير
    g.append(shape("M18,-150 C60,-176 128,-168 156,-128 C160,-112 140,-108 118,-116 C90,-126 54,-122 24,-118 Q10,-132 18,-150Z", BEAK, 4))
    g.append(shape("M40,-140 C70,-150 110,-148 130,-136 C120,-132 70,-136 40,-140Z", "#FFC08A", 0))
    g.append(line("M24,-118 C60,-126 100,-124 138,-114", 1.6, BEAK_D))
    g.append(f'<circle cx="44" cy="-148" r="2.6" fill="{INK}"/><circle cx="54" cy="-151" r="2.6" fill="{INK}"/>')
    # الوشاح الأصفر حول العنق
    if pose.g("scarf", True):
        g.append(shape("M-70,-104 Q0,-62 70,-104 L74,-80 Q0,-36 -74,-80Z", SCARF, 3.6))
        g.append(line("M-56,-84 Q0,-54 58,-86", 1.3, SCARF_D))
    wd = pose.g("wounds", 0.0)                          # آثار دم كرتونية (اختيارية؛ 0 = التصميم الثابت)
    if wd > 0:
        n = 2 + int(3 * min(1, wd))
        for j, (cx, cy, rx, ry) in enumerate(((-64, -142, 16, 11), (-22, -94, 14, 8), (30, -90, 11, 7), (-54, -200, 11, 8), (-36, -72, 12, 8))[:n]):
            g.append(shape(blob(cx, cy, rx, ry, seed=90 + j, amp=0.3), "#E0182E", 2.2))
        for j in range(1 + int(2 * min(1, wd))):           # خدوش مخالب حمراء داكنة
            g.append(f'<path d="M{-78 + 12 * j},{-176 + 8 * j} l26,30" stroke="#8E0A1C" stroke-width="5.5" stroke-linecap="round" fill="none"/>')
        if wd > 0.6:                                       # قطرة تسيل من الوشاح
            g.append('<path d="M-22,-86 q4,14 0,24" stroke="#E0182E" stroke-width="6" stroke-linecap="round" fill="none"/>')
    out.append(f'<g transform="translate(0,{dy}) rotate({tilt} {piv[0]} {piv[1]})">{"".join(g)}</g>')
    # القلم ثم اليد الأمامية فوقه
    s1 = T((58, -96))
    hand = T(pose.g("armR", (118, -62)))
    s, e, ang = hose(s1, hand, *BD["arm"], hint=(s1[0] + 20, s1[1] + 34), color=BIRD, w=11, label="العصفور/ذراع1")
    pa = pose.g("pencil", -40) if pose.g("pencil_in", "R") == "R" else None
    if pa is not None:
        out.append(pencil(e, pa, wear=pose.g("wear", 0.0)))
        LAST["pencil_tip"] = tip_of_pencil(e, pa)
    out.append(s + shape(blob(e[0], e[1], 15, 13, seed=7, amp=0.05, n=9, rot=math.radians(ang)), BIRD, 3.2)
               + line(f"M{e[0] - 4:.1f},{e[1] - 10:.1f} q6,4 4,12", 1.3, BIRD_D))
    LAST["bird_hand"] = e
    return "".join(out)


# ================================================================== الغصين
TW = dict(leg=(58, 56), arm=(56, 50))


def twig_hand(p, ang, s=1.0):
    """يد = غصين متفرّع (إصبعان وإبهام)."""
    out = ""
    for da, ln in ((-34, 20), (4, 24), (40, 16)):
        a = math.radians(ang + da)
        q = (p[0] + math.cos(a) * ln * s, p[1] + math.sin(a) * ln * s)
        d = f"M{f(p)} L{f(q)}"
        out += line(d, 8 + OUT, INK) + line(d, 8, TWIG)
        out += shape(blob(q[0], q[1], 4.6, 4.6, seed=ln, amp=0.02, n=7), TWIG_L, 2.2)
    return out


def boot(p, facing=1, col=BOOT_Y, dots=False):
    x, y = p
    s = facing
    d = (f"M{x - 12 * s},{y - 44} L{x + 12 * s},{y - 44} L{x + 14 * s},{y - 18} C{x + 30 * s},{y - 18} {x + 42 * s},{y - 10} {x + 40 * s},{y} "
         f"L{x - 16 * s},{y} Q{x - 20 * s},{y - 22} {x - 12 * s},{y - 44}Z")
    out = shape(d, col, 3.4)
    out += line(f"M{x - 16 * s},{y - 4} L{x + 40 * s},{y - 4}", 2, INK)
    if dots:
        for (dx, dy, r) in ((-4, -32, 4), (8, -22, 5), (26, -10, 4), (-6, -12, 3.5)):
            out += f'<circle cx="{x + dx * s:.1f}" cy="{y + dy:.1f}" r="{r}" fill="{BOOT_GD}" stroke="{INK}" stroke-width="1.2"/>'
    else:
        out += f'<circle cx="{x:.1f}" cy="{y - 26:.1f}" r="5" fill="none" stroke="{INK}" stroke-width="2.4"/>'
    return out


def leaf(p, ang, ln=44, col=LEAF):
    x, y = p
    d = f"M0,0 C{ln * 0.3},{-ln * 0.42} {ln * 0.8},{-ln * 0.36} {ln},0 C{ln * 0.8},{ln * 0.3} {ln * 0.3},{ln * 0.36} 0,0Z"
    g = shape(d, col, 3) + line(f"M4,0 L{ln * 0.86},0", 1.4, LEAF_D)
    return f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang:.1f})">{g}</g>'


def draw_twig(pose=Pose(), t=0.0):
    SK.CONTEXT["who"] = "الغصين"
    dy, tilt = pose.g("dy", 0), pose.g("tilt", 0)
    piv = (0, -118)
    T = lambda p: body_xf(p, dy, tilt, piv)
    out = []
    # ساقان غصنيّتان وحذاءان مختلفان
    hips = [T((-8, -118)), T((8, -118))]
    ank = pose.g("ankles", [(-34, -40), (34, -40)])
    stump = pose.g("stump", None)                     # None | "raw" | "wrap": الساق اليمنى مقطوعة (وضماد الوشاح)
    for i, (h, a) in enumerate(zip(hips, ank)):
        if i == 1 and stump:
            dx_, dy_ = a[0] - h[0], a[1] - h[1]
            dn = math.hypot(dx_, dy_) or 1.0
            ex, ey = (h[0] + 46 * dx_ / dn, h[1] + 46 * dy_ / dn) if pose.g("stump_dir", False) else (h[0] + 14, h[1] + 46)
            d = f"M{h[0]:.1f},{h[1]:.1f} L{ex:.1f},{ey:.1f}"
            out.append(line(d, 10 + OUT, INK) + line(d, 10, TWIG))
            out.append(shape(f"M{ex - 8:.1f},{ey - 4:.1f} l4,10 l4,-6 l4,8 l4,-10Z", TWIG_L, 2))
            if stump == "wrap":
                out.append(shape(blob(ex - 3, ey - 12, 15, 13, seed=5, amp=0.08, n=9), SCARF, 3)
                           + shape(f"M{ex + 8:.1f},{ey - 14:.1f} q18,6 22,22 l-10,4 q-4,-14 -16,-16Z", SCARF_D, 2.4))
            else:
                out.append(shape(blob(ex, ey + 4, 9, 6, seed=3, amp=0.1, n=8), pose.g("blood", "#1F2A5C"), 0))
            LAST["twig_stump"] = (ex, ey)
            continue
        s, e, _ = hose(h, a, *TW["leg"], hint=(h[0] + (-50 if i == 0 else 50), h[1] + 44), color=TWIG_D if i == 0 else TWIG, w=10,
                       label=f"الغصين/ساق{i}", min_angle=SK.KNEE_MIN)
        out.append(s + boot((e[0], e[1] + 40), -1 if i == 0 else 1, BOOT_Y if i == 0 else BOOT_G, dots=(i == 1)))
    # الذراع الخلفية
    s0 = T((-10, -236))
    s, e, ang = hose(s0, T(pose.g("armL", (-84, -190))), *TW["arm"], hint=(s0[0] - 40, s0[1] - 20), color=TWIG_D, w=9, label="الغصين/ذراع0")
    out.append(s + twig_hand(e, ang))
    LAST["twig_handL"] = e
    g = []
    # الجذع: غصن منحنٍ يرقّ للأعلى
    g.append(shape("M-15,-112 C-20,-170 -12,-230 -12,-266 L12,-266 C12,-230 20,-170 15,-112 Q0,-106 -15,-112Z", TWIG, 3.8))
    g.append(line("M-4,-130 q-3,-40 2,-90 M7,-160 q2,-24 -1,-44", 1.3, TWIG_D))
    # الحزام الأصفر والحقيبة الوردية
    g.append(line("M-20,-158 Q0,-146 20,-158", 9 + OUT, INK) + line("M-20,-158 Q0,-146 20,-158", 9, SCARF))
    sw = 4 * math.sin(t * 4)
    bx, by = -34 + sw * 0.4, -150
    if pose.g("bag", True):                          # الحقيبة الوردية (اختيارية لحلقة بعينها)
        g.append(line(f"M-18,-154 L{bx + 8},{by - 22}", 4, INK))
        g.append(shape(blob(bx, by, 22, 26, seed=13, amp=0.06, n=10), BAG, 3.4))
        g.append(line(f"M{bx - 12},{by - 14} q-4,14 2,30 M{bx},{by - 20} q-2,18 1,40 M{bx + 12},{by - 14} q4,14 -2,30", 1.6, BAG_D))
        g.append(shape(blob(bx, by - 26, 13, 7, seed=4, amp=0.05, n=8), BAG_D, 2.6) + shape(blob(bx + 2, by - 34, 4, 4, seed=1, amp=0.02, n=7), BAG_D, 2))
    # العقدة = الرأس بعين واحدة كبيرة
    g.append(shape(blob(0, -286, 34, 38, seed=21, amp=0.05, n=10), TWIG, 4))
    g.append(shape(blob(0, -286, 28, 31, seed=22, amp=0.04, n=10), TWIG_D, 2))
    look = pose.g("look", (0.3, -0.1))
    g.append(eye(2, -286, 23, look, pose.g("lid", 0.0), pose.g("pupil", 0.3), CREAM, TWIG_D, seed=31))
    br = pose.g("brow", 0)
    if br:
        g.append(line(f"M-22,{-322 + 6 * br} Q2,{-332 - 8 * br} 26,{-318 - 8 * br}", 4.2))
    # الفروع العليا والورقتان (k = حالة الأوراق: 1 منتصبة فرِحة، 0 ذابلة حزينة)
    k = pose.g("leaves", 0.7)
    g.append(stroke2("M0,-322 L0,-346", 12, TWIG))
    g.append(stroke2("M0,-342 C-10,-360 -24,-370 -38,-372", 9, TWIG))
    g.append(stroke2("M0,-344 C10,-366 18,-382 26,-396", 9, TWIG))
    g.append(stroke2("M18,-380 L34,-384", 6, TWIG))
    sway = 5 * math.sin(t * 2.5)
    LAST["twig_leaf_pts"] = ((-38, -372 + dy), (26, -396 + dy))
    nl = pose.g("leaves_on", 2)                       # عدد الأوراق الباقية على رأسه (2، 1، 0)
    if nl >= 1:
        g.append(leaf((-38, -372), -150 - 40 * (1 - k) + sway, 50))
    if nl >= 2:
        g.append(leaf((26, -396), -90 + 60 * (1 - k) - sway, 46))
    out.append(f'<g transform="translate(0,{dy}) rotate({tilt} {piv[0]} {piv[1]})">{"".join(g)}</g>')
    # الذراع الأمامية
    s1 = T((10, -236))
    s, e, ang = hose(s1, T(pose.g("armR", (84, -190))), *TW["arm"], hint=(s1[0] + 40, s1[1] - 20), color=TWIG, w=9, label="الغصين/ذراع1")
    out.append(s + twig_hand(e, ang))
    LAST["twig_handR"] = e
    return "".join(out)
