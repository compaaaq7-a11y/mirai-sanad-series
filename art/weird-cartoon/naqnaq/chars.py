"""«نقنق» وغابته الغريبة (weird-cartoon): أطراف مطاطية بالهيكل العظمي SK.solve."""
import math, sys
sys.path.insert(0, "/home/user/mirai-sanad-series/art/weird-cartoon/icecream-cats")
from cats import (CREAM, INK, PINK, LIME, SAGE, BLUE, f, smooth_closed, blob, shape, line, hose, shoe, paw, eye, ear,
                  whiskers, Pose, body_xf, SK, LAST)

CHAR = "#2A2433"          # فحم (أفتح قليلاً من الحبر ليظهر على الصخرة)
ROCK = "#B9B2A3"


# ------------------------------------------------------------------ نقنق: عصفور خائف بمنقار ضخم وعين مرتعشة
NQ = dict(leg=(30, 30), wing=(30, 28))


def draw_naqnaq(pose=Pose(), t=0.0):
    SK.CONTEXT["who"] = "نقنق"
    dy, tilt = pose.g("dy", 0), pose.g("tilt", 0)
    sh = pose.g("shiver", 0.0)                         # ارتجاف الخوف
    jx = sh * 2.5 * math.sin(t * 60)
    piv = (0, -58)
    T = lambda p: body_xf((p[0] + jx, p[1]), dy, tilt, piv)
    soot = pose.g("soot", 0.0)                         # اسوداد الريش من الفحم (0–1)
    body_col = CREAM if soot < 0.5 else "#6E6878"
    out = []
    hips = [(-10 + jx, -58 + dy), (10 + jx, -58 + dy)]
    ank = pose.g("ankles", [(-18, -4), (18, -4)])
    for i, (h, a) in enumerate(zip(hips, ank)):
        s, e, _ = hose(h, a, *NQ["leg"], hint=(h[0] + (-40 if i == 0 else 40), h[1] + 10), color=PINK, w=5,
                       label=f"نقنق/ساق{i}", min_angle=SK.KNEE_MIN)
        out.append(s)
        out.append(line(f"M{e[0]:.1f},{e[1]:.1f} l-9,3 M{e[0]:.1f},{e[1]:.1f} l9,3 M{e[0]:.1f},{e[1]:.1f} l2,6", 3.2, INK))
    # الجناح الخلفي
    TW = (lambda p: p) if pose.g("wing_abs", False) else (lambda p: T((p[0] - jx, p[1])))
    w0 = T((-30, -100))
    s, e, ang = hose(w0, TW(pose.g("wingL", (-52, -70))), *NQ["wing"], hint=(w0[0] - 40, w0[1] - 5), color=body_col, w=13, label="نقنق/جناح0")
    LAST["naqnaq_wing0"] = e
    out.append(s + feather_tip(e, ang, body_col))
    g = []
    # ذيل ريشات ثلاث
    for k, a in enumerate((-160, -175, 170)):
        r = math.radians(a)
        g.append(shape(f"M-34,-80 Q{-34+math.cos(r)*30:.0f},{-80+math.sin(r)*30-12:.0f} {-34+math.cos(r)*58:.0f},{-80+math.sin(r)*58:.0f} Q{-34+math.cos(r)*30:.0f},{-80+math.sin(r)*30+8:.0f} -34,-74Z", body_col, 2.6))
    body = blob(0, -98, 42, 44, seed=31, amp=0.06, n=11)
    g.append(shape(body, body_col, 3.8))
    if 0 < soot < 1:
        g.append(f'<clipPath id="soot"><path d="{body}"/></clipPath><rect x="-50" y="{-60 - 90*soot:.0f}" width="100" height="{90*soot:.0f}" fill="{CHAR}" opacity="0.55" clip-path="url(#soot)"/>')
    g.append(line("M-24,-74 q8,6 18,3 M14,-128 q6,-4 12,0 M-30,-104 q3,6 0,12", 1.2))
    # خصلة ريش مرتعشة
    for k in range(3):
        a = -100 + k * 18 + sh * 8 * math.sin(t * 45 + k)
        r = math.radians(a)
        g.append(line(f"M{-4+k*6},-140 q{math.cos(r)*10:.0f},{math.sin(r)*14:.0f} {math.cos(r)*22:.1f},{math.sin(r)*26:.1f}", 3, INK))
    # عين ضخمة مرتعشة وعين صغيرة
    look = pose.g("look", (0.5, 0))
    lk = (look[0] + sh * 0.15 * math.sin(t * 50), look[1])
    if pose.g("lid", 0.15) >= 0.95:                    # نائم: جفنان مغمضان بخطّ واضح
        g.append(line("M-6,-110 Q8,-100 24,-110", 3.2) + line("M-27,-115 Q-22,-111 -17,-115", 2.4))
    else:
        g.append(eye(8, -112, 20, lk, pose.g("lid", 0.15), pose.g("pupil", 0.18), CREAM, body_col, seed=71))
        g.append(eye(-22, -116, 6, lk, 0, 0.5, CREAM, body_col, seed=72))
    # منقار ضخم بلون وردي
    op = pose.g("beak", 0.0)
    g.append(shape(f"M22,-98 Q66,{-96-6:.0f} 84,{-86+op*4:.0f} Q60,-82 24,-84Z", PINK, 3.2))
    g.append(shape(f"M24,-84 Q56,{-80+op*12:.0f} 74,{-78+op*18:.0f} Q52,{-72+op*10:.0f} 26,-76Z", PINK, 3))
    g.append(f'<circle cx="44" cy="-94" r="2" fill="{INK}"/>')
    if sh > 0.3:                                         # قطرة عرق
        g.append(shape("M-36,-132 q-6,10 0,14 q6,-4 0,-14Z", BLUE, 2))
    out.append(f'<g transform="translate({jx:.1f},{dy}) rotate({tilt} {piv[0]} {piv[1]})">{"".join(g)}</g>')
    # الجناح الأمامي (يمسك الفحم أو يتشبّث)
    w1 = T((18, -66))
    s, e, ang = hose(w1, TW(pose.g("wingR", (40, -36))), *NQ["wing"], hint=(w1[0] + 40, w1[1] - 5), color=body_col, w=13, label="نقنق/جناح1")
    LAST["naqnaq_wing"] = e
    out.append(s + feather_tip(e, ang, body_col))
    if pose.g("coal", False):
        out.append(shape(blob(e[0] + 4, e[1] + 4, 9, 7, seed=5, amp=0.12, n=7), CHAR, 2.4))
    return "".join(out)


def feather_tip(p, ang, col):
    x, y = p
    a = math.radians(ang)
    out = ""
    for k in (-1, 0, 1):
        b = a + k * 0.45
        out += line(f"M{x:.1f},{y:.1f} l{math.cos(b)*14:.1f},{math.sin(b)*14:.1f}", 6, INK) + line(f"M{x:.1f},{y:.1f} l{math.cos(b)*14:.1f},{math.sin(b)*14:.1f}", 2.6, col)
    return out


# ------------------------------------------------------------------ شجرة تمشي على ساقين طويلتين
TREE = dict(leg=(120, 120))


def draw_tree(pose=Pose(), seed=1, col=SAGE, h=1.0):
    SK.CONTEXT["who"] = f"شجرة{seed}"
    dy = pose.g("dy", 0)
    hips = [(-26, -230 * h + dy), (26, -230 * h + dy)]
    ank = pose.g("ankles", [(-40, -6), (40, -6)])
    out = []
    for i, (hp, a) in enumerate(zip(hips, ank)):
        s, e, _ = hose(hp, a, TREE["leg"][0] * h, TREE["leg"][1] * h, hint=(hp[0] + (-80 if i == 0 else 80), hp[1] + 120), color="#7A5C4A", w=16,
                       label=f"شجرة{seed}/ساق{i}", min_angle=SK.KNEE_MIN)
        out.append(s + shoe(e, -1 if i == 0 else 1, 1.4))
    g = [shape(f"M-30,{-230*h} Q-20,{-330*h} -14,{-420*h} L14,{-420*h} Q20,{-330*h} 30,{-230*h}Z", "#7A5C4A", 4),
         line(f"M-10,{-260*h} q6,-20 0,-40 M8,{-300*h} q-5,-14 2,-30", 1.3)]
    for k, (x, y, r) in enumerate(((-70, -470, 80), (60, -480, 90), (0, -560, 100), (-90, -560, 60), (90, -580, 60))):
        g.append(shape(blob(x, y * h, r, r * 0.8, seed=seed * 7 + k, amp=0.1, n=10), col, 3.5))
    g.append(eye(10, -520 * h, 16, pose.g("look", (0.3, 0.4)), pose.g("lid", 0.6), 0.25, CREAM, col, seed=80 + seed))
    br = pose.g("branch", None)                                       # غصن جانبي يحمل العش
    if br:
        g.append(line(f"M14,{-400*h} Q{br[0]*0.5:.0f},{-440*h} {br[0]:.0f},{br[1]:.0f}", 18, INK) + line(f"M14,{-400*h} Q{br[0]*0.5:.0f},{-440*h} {br[0]:.0f},{br[1]:.0f}", 10, "#7A5C4A"))
    out.append(f'<g transform="translate(0,{dy})">{"".join(g)}</g>')
    return "".join(out)


# ------------------------------------------------------------------ غيمة قطّة تموء
def draw_cloudcat(pose=Pose(), seed=1, col="#C9C3D6"):
    mo = pose.g("meow", 0.0)
    out = [ear((-70, -40), (-86, -96), (-36, -56), col, PINK), ear((40, -58), (80, -100), (78, -40), col, PINK)]
    out.append(shape(blob(0, 0, 120, 62, seed=seed + 3, amp=0.12, n=13), col, 4))
    out.append(eye(-28, -8, 13, pose.g("look", (0, 0.5)), pose.g("lid", 0.55), 0.3, CREAM, col, seed=90 + seed))
    out.append(eye(26, -10, 13, pose.g("look", (0, 0.5)), pose.g("lid", 0.55), 0.3, CREAM, col, seed=95 + seed))
    if mo > 0.05:
        out.append(shape(blob(0, 24, 10 + 6 * mo, 6 + 14 * mo, seed=2, amp=0.05, n=8), INK, 2.4))
    else:
        out.append(line("M-10,22 q5,5 10,0 q5,5 10,0", 2.2))
    out.append(whiskers(52, 12, 1, 3, 30) + whiskers(-52, 12, -1, 3, 30))
    return "".join(out)


# ------------------------------------------------------------------ بلّوطة متدحرجة
def draw_acorn(rot=0.0):
    return (f'<g transform="rotate({rot:.1f})">' + shape(blob(0, 4, 16, 20, seed=6, amp=0.04, n=9), "#9B6B4C", 3)
            + shape("M-18,-6 Q0,-24 18,-6 Q0,-10 -18,-6Z", "#6B4A35", 3) + line("M0,-18 l2,-8", 3) + "</g>")


# ------------------------------------------------------------------ الصخرة بشقّها وريشتها، والرسم بالفحم
def draw_rock(drawn=None, alive=0.0):
    """drawn: نسبة اكتمال كل رسم (غصن، ورقة، عش) 0–1. alive: يتحوّل الغصن المرسوم إلى غصن حيّ ملوّن."""
    drawn = drawn or {}
    ROCK_D, ROCK_L = "#958D7C", "#D2CBBB"
    P = lambda pts: "M" + " L".join(f"{x},{y}" for x, y in pts) + "Z"
    sil = [(-272, 44), (-288, -80), (-262, -170), (-205, -262), (-120, -318), (-30, -348), (70, -336), (160, -304), (228, -238), (268, -150), (284, -40), (274, 44)]
    face = [(-238, 30), (-250, -100), (-214, -210), (-130, -282), (-30, -306), (70, -296), (156, -262), (214, -196), (240, -110), (244, 30)]
    out = [shape(P(sil), ROCK_D, 5)]
    out.append(shape(P(face), ROCK, 0))
    # الوجه العلوي المضاء
    out.append(shape(P([(-205, -262), (-120, -318), (-30, -348), (70, -336), (160, -304), (156, -262), (70, -296), (-30, -306), (-130, -282), (-214, -210)]), ROCK_L, 0))
    # حواف الأوجه
    out.append(line(P(face)[:-1], 2.6, INK))
    out.append(line("M-238,30 L-272,44 M244,30 L274,44 M-214,-210 L-262,-170 M214,-196 L268,-150 M-30,-306 L-30,-348 M156,-262 L160,-304", 2.4, INK))
    # طبقات وشقوق صغيرة وتقشّر
    out.append(line("M-230,-40 q60,-8 110,4 M120,-60 q50,-10 110,0 M-200,-160 q40,-10 80,-2 M150,-170 q30,-6 60,6 "
                    "M60,-270 l14,22 l-8,14 M-160,-250 l-10,18 l12,10 M200,-20 l-16,-20 l8,-18 M-120,10 l12,-22 l-6,-14", 1.5))
    # نقاط ونُدَب
    import random as _r
    rr = _r.Random(11)
    for _ in range(36):
        x, y = rr.uniform(-230, 230), rr.uniform(-280, 20)
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rr.uniform(1.5, 3.5):.1f}" fill="{ROCK_D}"/>')
    # طحلب على الكتف وعند القاعدة
    for (x, y, rx, ry, sd) in ((-170, -262, 46, 14, 1), (-130, -290, 30, 10, 2), (190, -262, 34, 10, 3), (-250, 36, 50, 14, 4), (220, 38, 40, 12, 5)):
        out.append(shape(blob(x, y, rx, ry, seed=sd, amp=0.18, n=9), SAGE, 2.4))
    # حصى عند القاعدة
    for (x, sd, r) in ((-300, 6, 16), (-322, 7, 10), (300, 8, 18), (330, 9, 11), (-200, 10, 9)):
        out.append(shape(blob(x, 44 - r * 0.6, r * 1.3, r, seed=sd, amp=0.12, n=7), ROCK, 2.6))
    out.append(line("M-40,-330 L-20,-250 L-46,-180 L-14,-100 L-30,-20", 6, INK))      # الشقّ
    arts = {
        "branch": "M-220,-40 C-150,-60 -100,-120 -40,-130 C10,-138 60,-170 110,-160",
        "leaf": "M60,-170 C80,-240 170,-250 190,-200 C170,-150 100,-140 60,-170Z M70,-170 Q130,-200 180,-205",
        "nest": "M-190,-215 Q-185,-150 -115,-148 Q-45,-150 -40,-215 M-195,-212 l20,-14 l14,12 l18,-16 l16,14 l18,-14 l16,14 l18,-12 l16,12 M-176,-190 l30,10 M-150,-170 l40,-6 M-100,-180 l40,10",
    }
    for k, path in arts.items():
        u = drawn.get(k, 0.0)
        if u > 0 and not (k == "branch" and alive > 0.5):
            L = 900
            out.append(f'<path d="{path}" fill="none" stroke="{CHAR}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{L}" stroke-dashoffset="{L*(1-u):.0f}" opacity="0.92"/>')
            out.append(f'<path d="{path}" fill="none" stroke="{CHAR}" stroke-width="2" stroke-dasharray="6 9" stroke-dashoffset="{L*(1-u):.0f}" transform="translate(4,5)" opacity="0.5"/>')
    return "".join(out)
