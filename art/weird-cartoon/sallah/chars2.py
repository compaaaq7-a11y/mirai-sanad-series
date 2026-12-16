"""«رصّوص وغُصين» بالتصميم الجديد (طلب المستخدم، 16 ديسمبر 2026) — غصنان أصليّان:
- رصّوص: غصن عريض قصير بني داكن، وجه مستدير كمقطع جذع بحلقاته، عينان كبيرتان، حقيبة زرقاء، حذاء أخضر.
- غُصين: غصن أطول وأنحف بني فاتح، ورقتان صغيرتان فوق رأسه، وشاح أصفر، حذاء برتقالي.
أطراف بمفصلين واضحين (ركبة/كوع) بخطّين مستقيمين متّصلين — لا أطراف مطاطية.
الأصل بين القدمين على الأرض، y للأسفل، والوجه نحو اليمين (flip للعكس).
"""
import math, sys
sys.path.insert(0, "/home/user/mirai-sanad-series/art/weird-cartoon/icecream-cats")
from cats import CREAM, INK, f, blob, shape, line, eye, SK, OUT

R_BODY, R_DARK, R_FACE, R_RING = "#6E4528", "#4A2C18", "#D9A066", "#B67A45"
G_BODY, G_DARK, G_HEAD = "#C99A6B", "#9A6E46", "#D8AE80"
BAG, BAG_D = "#3E8BD6", "#2A64A3"
SHOE_G, SHOE_GD = "#5CC46A", "#3C9A4C"
SHOE_O, SHOE_OD = "#F28A2E", "#C9661A"
SCARF, SCARF_D = "#F7C531", "#D9A516"
LEAF, LEAF_D = "#6CD08A", "#3FA663"
MOUTH_IN, TONGUE = "#5A1E2A", "#F07A8A"
LAST = {}


class P(dict):
    def g(self, k, d):
        return self.get(k, d)


def xf(p, dy, tilt, piv):
    a = math.radians(tilt)
    x, y = p[0] - piv[0], p[1] - piv[1]
    return (piv[0] + x * math.cos(a) - y * math.sin(a), piv[1] + dy + x * math.sin(a) + y * math.cos(a))


def limb(root, target, l1, l2, hint, color, w, label, min_angle=None):
    """طرف بقطعتين مستقيمتين ومفصل مستدير (ركبة أو كوع)."""
    kw = {} if min_angle is None else dict(min_angle=min_angle)
    j, e = SK.solve(root, target, l1, l2, hint=hint, label=label, **kw)
    d = f"M{f(root)} L{f(j)} L{f(e)}"
    svg = line(d, w + OUT, INK) + line(d, w, color)
    return svg, e, math.degrees(math.atan2(e[1] - j[1], e[0] - j[0])), j


def hand(p, ang, col, s=1.0):
    out = ""
    for da, ln in ((-38, 13), (0, 16), (38, 12)):
        a = math.radians(ang + da)
        q = (p[0] + math.cos(a) * ln * s, p[1] + math.sin(a) * ln * s)
        d = f"M{f(p)} L{f(q)}"
        out += line(d, 6.5 * s + OUT * 0.8, INK) + line(d, 6.5 * s, col)
    return out


def shoe(p, facing, col, dark, s=1.0):
    x, y = p
    k = facing * s
    d = (f"M{x - 12 * k:.1f},{y - 18 * s:.1f} C{x - 2 * k:.1f},{y - 24 * s:.1f} {x + 14 * k:.1f},{y - 20 * s:.1f} {x + 22 * k:.1f},{y - 12 * s:.1f} "
         f"C{x + 34 * k:.1f},{y - 10 * s:.1f} {x + 36 * k:.1f},{y:.1f} {x + 30 * k:.1f},{y:.1f} L{x - 16 * k:.1f},{y:.1f} C{x - 20 * k:.1f},{y - 8 * s:.1f} {x - 18 * k:.1f},{y - 14 * s:.1f} {x - 12 * k:.1f},{y - 18 * s:.1f}Z")
    out = shape(d, col, 3)
    out += line(f"M{x - 16 * k:.1f},{y - 4 * s:.1f} L{x + 32 * k:.1f},{y - 4 * s:.1f}", 3 * s, dark)
    out += line(f"M{x + 2 * k:.1f},{y - 18 * s:.1f} l{8 * k:.1f},6", 1.6)
    return out


def mouth(x, y, kind="smile", s=1.0, talk=0.0):
    """الفم: smile / grin / open / o / flat / sad / worry. talk يفتح الفم أثناء الكلام."""
    if talk > 0.05 and kind in ("smile", "flat", "sad", "worry"):
        kind = "open"
    w = 14 * s
    if kind == "smile":
        return line(f"M{x - w:.1f},{y - 2:.1f} Q{x:.1f},{y + 10 * s:.1f} {x + w:.1f},{y - 2:.1f}", 3)
    if kind == "flat":
        return line(f"M{x - w * 0.7:.1f},{y:.1f} L{x + w * 0.7:.1f},{y:.1f}", 3)
    if kind == "sad":
        return line(f"M{x - w * 0.8:.1f},{y + 4:.1f} Q{x:.1f},{y - 6 * s:.1f} {x + w * 0.8:.1f},{y + 4:.1f}", 3)
    if kind == "worry":
        return line(f"M{x - w * 0.8:.1f},{y + 2:.1f} q{w * 0.4:.1f},-5 {w * 0.8:.1f},0 q{w * 0.4:.1f},5 {w * 0.8:.1f},0", 2.6)
    if kind == "o":
        return shape(blob(x, y + 2, 6 * s, 7 * s, seed=2, amp=0.03, n=8), MOUTH_IN, 2.6)
    h = (8 + 10 * max(talk, 0.4 if kind == "grin" else 0.5)) * s
    d = f"M{x - w:.1f},{y - 3:.1f} Q{x:.1f},{y:.1f} {x + w:.1f},{y - 3:.1f} Q{x + w * 0.6:.1f},{y + h:.1f} {x:.1f},{y + h:.1f} Q{x - w * 0.6:.1f},{y + h:.1f} {x - w:.1f},{y - 3:.1f}Z"
    out = shape(d, MOUTH_IN, 2.8)
    out += f'<ellipse cx="{x + 2:.1f}" cy="{y + h * 0.72:.1f}" rx="{w * 0.45:.1f}" ry="{h * 0.22:.1f}" fill="{TONGUE}"/>'
    if kind == "grin":
        out += line(f"M{x - w * 0.8:.1f},{y - 1:.1f} L{x + w * 0.8:.1f},{y - 1:.1f}", 4, CREAM)
    return out


def brow(x, y, w, a, th=4):
    """a موجب = حاجب مرفوع للداخل (قلق)، سالب = عابس."""
    return line(f"M{x - w:.1f},{y + a * 0.6:.1f} Q{x:.1f},{y - 5 - a * 0.2:.1f} {x + w:.1f},{y - a * 0.6:.1f}", th)


def leaf(x, y, ang, ln=26):
    d = f"M0,0 C{ln * 0.3},{-ln * 0.45} {ln * 0.8},{-ln * 0.38} {ln},0 C{ln * 0.8},{ln * 0.32} {ln * 0.3},{ln * 0.38} 0,0Z"
    g = shape(d, LEAF, 2.6) + line(f"M3,0 L{ln * 0.85},0", 1.2, LEAF_D)
    return f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang:.1f})">{g}</g>'


# ================================================================== رصّوص
RL = dict(leg=(40, 38), arm=(36, 34))


def draw_rassous(p=P(), t=0.0):
    """dy خفض الجسم (ثني الركبتين)، tilt إمالة، ankles موضعا الكاحلين، armL/armR هدفا اليدين،
    look/lid/pupil العينان، browA الحاجبان، mouth/talk الفم، bag الحقيبة، squash تمطيط بسيط عند الهبوط."""
    dy, tilt = p.g("dy", 0.0), p.g("tilt", 0.0)
    piv = (0, -92)
    T = lambda q: xf(q, dy, tilt, piv)
    out = []
    hips = [T((-16, -92)), T((14, -92))]
    ank = p.g("ankles", [(-20, -12), (22, -12)])
    for i, (h, a) in enumerate(zip(hips, ank)):
        s, e, _, _ = limb(h, a, *RL["leg"], hint=(h[0] + 60, h[1] + 30), color=R_DARK if i == 0 else R_BODY, w=12,
                          label=f"رصّوص/ساق{i}", min_angle=25)
        out.append(s + shoe((e[0], e[1] + 12), 1, SHOE_G, SHOE_GD))
    # الذراع الخلفية
    s0 = T((-34, -122))
    s, e, ang, _ = limb(s0, T(p.g("armL", (-52, -78))), *RL["arm"], hint=(s0[0] - 40, s0[1] + 10), color=R_DARK, w=10, label="رصّوص/ذراع0")
    out.append(s + hand(e, ang, R_DARK))
    LAST["r_handL"] = e
    g = []
    # الحقيبة الزرقاء على الظهر
    sw = 2 * math.sin(t * 5)
    if p.g("bag", True):
        g.append(shape(f"M-66,{-176 + sw:.1f} C-74,-150 -72,-112 -60,-100 L-34,-100 L-34,{-180 + sw:.1f} C-46,-186 -60,-184 -66,{-176 + sw:.1f}Z", BAG, 3.2))
        g.append(shape("M-70,-138 C-76,-128 -74,-114 -66,-108 L-58,-110 L-58,-136Z", BAG_D, 2.4))
        g.append(line("M-60,-170 L-38,-170", 2, BAG_D))
    # الجذع العريض القصير
    g.append(shape("M-38,-86 C-44,-120 -44,-176 -36,-214 C-20,-226 22,-226 38,-212 C46,-176 46,-120 40,-86 C20,-78 -18,-78 -38,-86Z", R_BODY, 3.8))
    g.append(line("M-26,-96 q-4,-40 0,-92 M28,-100 q4,-30 0,-64 M-10,-90 q2,-20 -2,-36", 1.6, R_DARK))
    # فرعان صغيران وبرعم فوق الرأس
    g.append(line("M-14,-220 L-22,-246", 9 + OUT, INK) + line("M-14,-220 L-22,-246", 9, R_BODY))
    g.append(line("M14,-220 L24,-240 L36,-242", 8 + OUT, INK) + line("M14,-220 L24,-240 L36,-242", 8, R_BODY))
    g.append(shape(blob(-23, -250, 6, 6, seed=3, amp=0.05, n=8), LEAF, 2.4))
    # حزام الحقيبة
    if p.g("bag", True):
        g.append(line("M-36,-176 Q-6,-150 8,-100", 7 + OUT, INK) + line("M-36,-176 Q-6,-150 8,-100", 7, BAG))
    # الوجه المستدير كمقطع جذع بحلقاته
    fx, fy = 8, -170
    g.append(shape(blob(fx, fy, 34, 32, seed=7, amp=0.03, n=12), R_FACE, 3.2))
    g.append(f'<ellipse cx="{fx}" cy="{fy}" rx="26" ry="24" fill="none" stroke="{R_RING}" stroke-width="1.6"/>')
    lk = p.g("look", (0.4, 0.0))
    lid, pup = p.g("lid", 0.0), p.g("pupil", 0.42)
    g.append(eye(fx - 10, fy - 12, 14, lk, lid, pup, CREAM, R_FACE, seed=11))
    g.append(eye(fx + 16, fy - 12, 13, lk, lid, pup, CREAM, R_FACE, seed=12))
    ba = p.g("browA", 0.0)
    g.append(brow(fx - 11, fy - 32, 9, ba) + brow(fx + 17, fy - 32, 9, -ba))
    g.append(mouth(fx + 4, fy + 12, p.g("mouth", "smile"), 1.0, p.g("talk", 0.0)))
    g.append(f'<circle cx="{fx - 20}" cy="{fy + 6}" r="5" fill="#E8826A" opacity="0.5"/>')
    sq = p.g("squash", 0.0)
    tf = f"translate(0,{dy:.1f}) rotate({tilt:.1f} {piv[0]} {piv[1]})"
    if sq:
        tf += f" translate(0,-86) scale({1 + 0.08 * sq:.3f},{1 - 0.08 * sq:.3f}) translate(0,86)"
    out.append(f'<g transform="{tf}">{"".join(g)}</g>')
    s1 = T((38, -122))
    s, e, ang, _ = limb(s1, T(p.g("armR", (60, -78))), *RL["arm"], hint=(s1[0] + 40, s1[1] + 10), color=R_BODY, w=10, label="رصّوص/ذراع1")
    out.append(s + hand(e, ang, R_BODY))
    LAST["r_handR"] = e
    return "".join(out)


# ================================================================== غُصين
GL = dict(leg=(62, 60), arm=(50, 46))


def draw_ghusain(p=P(), t=0.0):
    dy, tilt = p.g("dy", 0.0), p.g("tilt", 0.0)
    piv = (0, -132)
    T = lambda q: xf(q, dy, tilt, piv)
    out = []
    hips = [T((-7, -132)), T((7, -132))]
    ank = p.g("ankles", [(-16, -12), (18, -12)])
    for i, (h, a) in enumerate(zip(hips, ank)):
        s, e, _, _ = limb(h, a, *GL["leg"], hint=(h[0] + 80, h[1] + 50), color=G_DARK if i == 0 else G_BODY, w=9,
                          label=f"غُصين/ساق{i}", min_angle=25)
        out.append(s + shoe((e[0], e[1] + 12), 1, SHOE_O, SHOE_OD, 0.9))
    s0 = T((-8, -238))
    s, e, ang, _ = limb(s0, T(p.g("armL", (-40, -150))), *GL["arm"], hint=(s0[0] - 40, s0[1] + 40), color=G_DARK, w=8, label="غُصين/ذراع0")
    out.append(s + hand(e, ang, G_DARK, 0.9))
    LAST["g_handL"] = e
    g = []
    wv = 6 * math.sin(t * 3)
    # ذيل الوشاح خلفه
    g.append(shape(f"M-12,-240 C-32,-230 -46,-208 {-52 + wv:.1f},-184 L{-40 + wv:.1f},-180 C-34,-200 -24,-220 -6,-232Z", SCARF, 2.8))
    # فرع جانبي صغير بورقة، وبقايا فرع مكسور
    g.append(line("M12,-176 Q26,-186 36,-206", 7 + OUT, INK) + line("M12,-176 Q26,-186 36,-206", 7, G_BODY))
    g.append(leaf(36, -206, -70 + 4 * math.sin(t * 2), 18))
    g.append(line("M-12,-204 L-24,-212", 7 + OUT, INK) + line("M-12,-204 L-24,-212", 7, G_BODY))
    g.append(shape(blob(-25, -212, 4.5, 4.5, seed=2, amp=0.02, n=7), G_HEAD, 2))
    # الجسم: غصن ملتوٍ مدبّب، يتّسع قليلاً عند الوجه ثم يتفرّع
    body = ("M-14,-126 C-17,-150 -10,-170 -13,-196 C-16,-214 -10,-226 -16,-246 C-22,-266 -20,-290 -8,-304 "
            "L-6,-306 C2,-314 12,-312 18,-302 C26,-288 22,-262 16,-246 C12,-228 16,-210 12,-192 C9,-170 16,-150 13,-126 Q0,-119 -14,-126Z")
    g.append(shape(body, G_BODY, 3.6))
    # ظلّ جانبي وتجاعيد اللحاء والعُقَد
    g.append(f'<path d="M6,-130 C10,-150 4,-172 8,-194 C12,-212 8,-228 12,-246 C16,-262 18,-284 12,-298 C18,-290 22,-268 16,-246 C12,-228 16,-210 12,-192 C9,-170 16,-150 13,-128Z" fill="{G_DARK}" opacity="0.35"/>')
    g.append(line("M-6,-136 q-4,-22 0,-44 M2,-150 q3,-20 -1,-40 M-8,-206 q-3,-14 2,-30", 1.4, G_DARK))
    # الطرف العلوي يتفرّع إلى غصينين يحملان الورقتين
    k = p.g("leaves", 1.0)
    sway = 5 * math.sin(t * 2.4)
    for d_, lx, ly, ang, ln in (("M-4,-304 Q-12,-322 -22,-332", -22, -332, -150 - 30 * (1 - k) + sway, 24),
                                ("M8,-306 Q14,-324 24,-336", 24, -336, -40 + 30 * (1 - k) - sway, 22)):
        g.append(line(d_, 6 + OUT, INK) + line(d_, 6, G_BODY))
        g.append(leaf(lx, ly, ang, ln))
    # الوجه على الغصن نفسه
    hx, hy = 3, -272
    lk = p.g("look", (0.4, 0.0))
    lid, pup = p.g("lid", 0.25), p.g("pupil", 0.42)
    g.append(eye(hx - 6, hy - 6, 9, lk, lid, pup, CREAM, G_BODY, seed=21))
    g.append(eye(hx + 11, hy - 6, 8.5, lk, lid, pup, CREAM, G_BODY, seed=22))
    ba = p.g("browA", 0.0)
    g.append(brow(hx - 6, hy - 20, 7, ba, 3.2) + brow(hx + 11, hy - 20, 7, -ba, 3.2))
    g.append(mouth(hx + 3, hy + 12, p.g("mouth", "smile"), 0.6, p.g("talk", 0.0)))
    g.append(f'<circle cx="{hx - 12}" cy="{hy + 6}" r="4" fill="#E8826A" opacity="0.45"/>')
    # الوشاح الأصفر
    g.append(shape("M-18,-250 C-8,-256 12,-256 20,-250 L18,-236 C8,-232 -8,-232 -18,-236Z", SCARF, 3))
    g.append(line("M-14,-243 L16,-243", 1.6, SCARF_D))
    out.append(f'<g transform="translate(0,{dy:.1f}) rotate({tilt:.1f} {piv[0]} {piv[1]})">{"".join(g)}</g>')
    s1 = T((8, -238))
    s, e, ang, _ = limb(s1, T(p.g("armR", (44, -150))), *GL["arm"], hint=(s1[0] + 40, s1[1] + 40), color=G_BODY, w=8, label="غُصين/ذراع1")
    out.append(s + hand(e, ang, G_BODY, 0.9))
    LAST["g_handR"] = e
    return "".join(out)


# ================================================================== الحيوانات والأدوات
def rabbit(x, y, k=1.0, flip=False, t=0.0, clap=0.0, ears=1.0, mouth_k="smile", talk=0.0, look=(0.3, 0), hop=0.0):
    """أرنب بري جالس من الجانب (الوجه نحو اليمين): ساق خلفية كبيرة بقدم طويلة، كفّان صغيران، أنف وشوارب، ذيل قطني."""
    FUR, FUR_D, BELLY = "#B9A48C", "#8E7A64", "#EFE6D6"
    g = []
    c = math.sin(t * 16) * clap
    # الأذنان الطويلتان للخلف
    for i, (bx, ang) in enumerate(((22, -112 - 10 * (1 - ears)), (32, -98 - 40 * (1 - ears)))):
        a = math.radians(ang)
        tip = (bx + 66 * math.cos(a), -88 + 66 * math.sin(a))
        mx, my = (bx + tip[0]) / 2, (-88 + tip[1]) / 2
        nx, ny = -math.sin(a) * 11, math.cos(a) * 11
        g.append(shape(f"M{bx - 7},-86 Q{mx + nx:.1f},{my + ny:.1f} {tip[0]:.1f},{tip[1]:.1f} Q{mx - nx:.1f},{my - ny:.1f} {bx + 7},-90Z", FUR if i else FUR_D, 2.8))
        g.append(line(f"M{bx + 2},-92 L{bx + 44 * math.cos(a):.1f},{-90 + 44 * math.sin(a):.1f}", 4, "#E7B9B0"))
    # الذيل القطني
    g.append(shape(blob(-44, -22, 11, 10, seed=3, amp=0.12, n=9), BELLY, 2.4))
    # الجسم الكمثري
    g.append(shape("M-40,-4 C-52,-30 -38,-62 -6,-70 C14,-74 30,-66 34,-48 C38,-30 30,-8 18,0 Z", FUR, 3))
    g.append(shape("M8,-60 C24,-56 30,-36 22,-8 C16,-14 10,-34 8,-60Z", BELLY, 0))
    # الساق الخلفية الكبيرة والقدم الطويلة
    g.append(shape(blob(-18, -24, 22, 20, seed=6, amp=0.05, n=9), FUR_D, 2.6))
    g.append(shape("M-36,-6 C-30,-12 6,-12 14,-6 C18,-2 14,2 8,2 L-34,2 C-40,2 -40,-4 -36,-6Z", FUR, 2.6))
    # الكفّان الأماميان
    for s_ in (0, 1):
        px = 20 + 8 * s_ + 5 * c * (1 if s_ else -1)
        g.append(shape(blob(px, -6 - 30 * clap, 6, 9, seed=s_ + 7, amp=0.05, n=8), FUR if s_ else FUR_D, 2.2))
    # الرأس البيضاوي بخطم
    g.append(shape("M10,-96 C22,-112 52,-110 62,-90 C68,-80 64,-68 54,-64 C40,-58 18,-62 10,-74 C6,-82 6,-90 10,-96Z", FUR, 3))
    g.append(shape("M44,-78 C54,-80 62,-76 62,-70 C58,-64 48,-64 42,-68Z", BELLY, 0))
    g.append(shape(blob(63, -84, 4, 3.4, seed=1, amp=0.02, n=7), "#D9788C", 1.6))
    g.append(mouth(58, -72, mouth_k, 0.32, talk))
    g.append(line("M60,-78 l20,-6 M60,-76 l22,0 M60,-74 l20,6", 1.1))
    g.append(eye(38, -90, 7.5, look, 0.0, 0.62, "#2A1E14", FUR, seed=31))
    g.append(f'<circle cx="{40 + look[0] * 3:.1f}" cy="-93" r="2" fill="{CREAM}"/>')
    sx = -k if flip else k
    return f'<g transform="translate({x:.1f},{y - 30 * hop * k:.1f}) scale({sx:.3f},{k:.3f})">{"".join(g)}</g>'


def squirrel(x, y, k=1.0, flip=False, t=0.0, hop=0.0):
    g = []
    tw = 6 * math.sin(t * 3)
    g.append(shape(f"M-14,-20 C-60,-30 {-70 + tw:.1f},-90 {-40 + tw:.1f},-110 C-20,-120 -10,-96 -30,-80 C-14,-66 -4,-40 -14,-20Z", "#D9823B", 3))
    g.append(line(f"M-30,-36 C-56,-50 {-58 + tw:.1f},-86 {-40 + tw:.1f},-100", 2, "#B5652A"))
    g.append(shape(blob(0, -30, 20, 26, seed=3, amp=0.05, n=9), "#D9823B", 3))
    g.append(shape(blob(4, -24, 10, 14, seed=4, amp=0.05, n=8), "#F2D2A8", 2))
    g.append(shape(blob(8, -62, 17, 15, seed=5, amp=0.04, n=9), "#D9823B", 3))
    g.append(shape("M-2,-72 L0,-88 L8,-74Z", "#D9823B", 2.4))
    g.append(eye(12, -64, 5, (0.4, 0), 0.0, 0.55, CREAM, "#D9823B", seed=41))
    g.append(f'<circle cx="24" cy="-58" r="2.6" fill="{INK}"/>')
    g.append(shape(blob(-6, -2, 10, 5, seed=6, amp=0.04, n=8), "#D9823B", 2.4) + shape(blob(12, -2, 10, 5, seed=7, amp=0.04, n=8), "#D9823B", 2.4))
    sx = -k if flip else k
    return f'<g transform="translate({x:.1f},{y - 20 * hop:.1f}) scale({sx:.3f},{k:.3f})">{"".join(g)}</g>'


def hedgehog(x, y, k=1.0, flip=False, t=0.0, curl=0.0):
    """قنفذ: ظهر مستدير مغطّى بأشواك كثيفة، وجه مدبّب فاتح بأنف أسود، أرجل صغيرة (الوجه نحو اليمين)."""
    g = []
    # الوجه والبطن الفاتح
    g.append(shape("M10,-34 C26,-40 44,-30 56,-18 C62,-14 62,-8 56,-6 C40,-2 20,-2 6,-4Z", "#E2C49A", 2.8))
    g.append(shape(blob(60, -13, 4.5, 4, seed=1, amp=0.02, n=7), INK, 1.4))
    g.append(f'<circle cx="34" cy="-24" r="3.6" fill="{INK}"/><circle cx="35" cy="-25.4" r="1.1" fill="{CREAM}"/>')
    g.append(shape(blob(22, -34, 5, 4.4, seed=3, amp=0.03, n=7), "#C9A47A", 1.8))
    # الظهر المستدير بالأشواك (ثلاث طبقات)
    dome = "M-50,-4 C-56,-30 -40,-58 -8,-62 C16,-64 30,-50 28,-30 C26,-16 20,-6 14,-2Z"
    g.append(shape(dome, "#6E5440", 2.8))
    for layer, (r0, col, n) in enumerate(((1.0, "#5A4232", 22), (0.82, "#7E624A", 18), (0.62, "#93765A", 14))):
        for i in range(n):
            a = math.pi * (0.98 - 0.96 * i / (n - 1))
            cx_, cy_ = -14, -6
            rx, ry = 40 * r0, 54 * r0
            px, py = cx_ + rx * math.cos(a), cy_ - ry * math.sin(a)
            ox, oy = math.cos(a) * 16, -math.sin(a) * 16
            tx, ty = px + ox * 1.2 - 5, py + oy * 1.2
            g.append(f'<path d="M{px - 4:.1f},{py:.1f} L{tx:.1f},{ty:.1f} L{px + 4:.1f},{py:.1f}Z" fill="{col}" stroke="{INK}" stroke-width="1.4" stroke-linejoin="round"/>')
            g.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="1.4" fill="#E8DCC8"/>')
    # الأرجل الصغيرة
    for fx in (-30, -4, 18):
        g.append(shape(blob(fx, -1, 6, 4, seed=fx, amp=0.03, n=7), "#4E3A2C", 1.6))
    sx = -k if flip else k
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({sx:.3f},{k:.3f})">{"".join(g)}</g>'


def songbird(x, y, k=1.0, flip=False, t=0.0, flap=0.0):
    g = []
    w = -30 * math.sin(t * 20) * flap
    g.append(shape(blob(0, -16, 16, 14, seed=2, amp=0.04, n=9), "#8C6A9E", 2.6))
    g.append(shape(blob(6, -12, 9, 9, seed=3, amp=0.04, n=8), "#F28A5A", 1.8))
    g.append(shape(f"M-6,-20 L-24,{-14 + w:.1f} L-4,-8Z", "#6E4E82", 2.2))
    g.append(shape("M14,-20 L24,-17 L14,-14Z", "#F2B632", 1.8))
    g.append(f'<circle cx="8" cy="-22" r="2.6" fill="{INK}"/>')
    g.append(line("M-2,-2 l-2,6 M4,-2 l2,6", 1.6))
    sx = -k if flip else k
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({sx:.3f},{k:.3f})">{"".join(g)}</g>'


def fruit(x, y, k=1.0, shine=0.0, rot=0.0):
    """ثمرة ذهبية (x,y مركزها)."""
    g = []
    if shine:
        g.append(f'<circle cx="0" cy="0" r="40" fill="#FFE28A" opacity="{0.35 * shine:.2f}"/>')
    g.append(shape(blob(0, 0, 22, 21, seed=8, amp=0.04, n=10), "#F2B632", 3))
    g.append(f'<path d="M-12,-6 Q-8,-14 0,-15" fill="none" stroke="#FFF1B8" stroke-width="4" stroke-linecap="round"/>')
    g.append(line("M2,-20 L4,-30", 4 + 4, INK) + line("M2,-20 L4,-30", 4, "#6E4528"))
    g.append(leaf(4, -28, -30, 16))
    return f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({k:.3f})">{"".join(g)}</g>'


def basket(x, y, k=1.0, fill=0, w=1.0):
    """سلة صغيرة منسوجة (x,y منتصف القاع). fill عدد الثمار الظاهرة."""
    g = []
    W = 60 * w
    for i in range(fill):
        g.append(fruit(-W * 0.5 + (i % 4) * W * 0.34, -54 - 10 * (i // 4) - 6 * (i % 2), 0.7))
    g.append(shape(f"M{-W},-50 L{W},-50 L{W * 0.82},0 L{-W * 0.82},0Z", "#B5793F", 3.2))
    for j in range(1, 4):
        yy = -50 + j * 12.5
        g.append(line(f"M{-W + j * 4},{yy} L{W - j * 4},{yy}", 2, "#8C5A2B"))
    for j in range(-3, 4):
        g.append(line(f"M{j * W / 3.6:.1f},-50 L{j * W / 4.4:.1f},0", 1.6, "#8C5A2B"))
    g.append(shape(f"M{-W - 4},-56 L{W + 4},-56 L{W + 2},-46 L{-W - 2},-46Z", "#C98A4B", 2.6))
    g.append(line(f"M{-W * 0.6},-56 C{-W * 0.6},-110 {W * 0.6},-110 {W * 0.6},-56", 6 + OUT, INK) + line(f"M{-W * 0.6},-56 C{-W * 0.6},-110 {W * 0.6},-110 {W * 0.6},-56", 6, "#B5793F"))
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({k:.3f})">{"".join(g)}</g>'


def place(svg, x, y, k=1.0, flip=False, rot=0.0):
    sx = -k if flip else k
    return f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({sx:.3f},{k:.3f})">{svg}</g>'


def bubble(x, y, text, tail=(0, 60), size=34, op=1.0, w=None):
    """فقاعة كلام عربية: (x,y) مركزها، tail إزاحة طرف الذيل نحو المتكلّم."""
    w = w or max(160, int(len(text) * size * 0.58) + 70)
    h = size + 44
    tx, ty = x + tail[0], y + tail[1]
    d = (f"M{x - w / 2 + 24:.0f},{y - h / 2:.0f} L{x + w / 2 - 24:.0f},{y - h / 2:.0f} Q{x + w / 2:.0f},{y - h / 2:.0f} {x + w / 2:.0f},{y - h / 2 + 24:.0f} "
         f"L{x + w / 2:.0f},{y + h / 2 - 24:.0f} Q{x + w / 2:.0f},{y + h / 2:.0f} {x + w / 2 - 24:.0f},{y + h / 2:.0f} L{x + 20:.0f},{y + h / 2:.0f} "
         f"L{tx:.0f},{ty:.0f} L{x - 14:.0f},{y + h / 2:.0f} L{x - w / 2 + 24:.0f},{y + h / 2:.0f} Q{x - w / 2:.0f},{y + h / 2:.0f} {x - w / 2:.0f},{y + h / 2 - 24:.0f} "
         f"L{x - w / 2:.0f},{y - h / 2 + 24:.0f} Q{x - w / 2:.0f},{y - h / 2:.0f} {x - w / 2 + 24:.0f},{y - h / 2:.0f}Z")
    return (f'<g opacity="{op:.2f}">' + shape(d, "#FFFDF4", 4) +
            f'<text x="{x:.0f}" y="{y + size * 0.36:.0f}" font-family="DejaVu Sans" font-weight="bold" font-size="{size}" fill="{INK}" '
            f'text-anchor="middle" direction="rtl">{text}</text></g>')
