"""قطط الأيسكريم الثلاث (أسلوب weird-cartoon) بأطراف مطاطية يحلّها الهيكل العظمي SK.solve.
كل قطة: draw_X(pose) ← نصّ SVG بإحداثيات محلية (الأصل بين القدمين على الأرض، المحور y للأسفل).
"""
import math, sys
sys.path.insert(0, "/home/user/mirai-sanad-series/ads/characters/2d")
import skeleton2d as SK

CREAM, INK, PINK, LIME, SAGE = "#F4ECD8", "#1A1625", "#FF4D6D", "#B8F230", "#8FA395"
BLUE = "#3FA9F5"
OUT = 7          # سماكة الحدّ الخارجي الإضافية (حدّ سميك للظلّ)


def f(p):
    return f"{p[0]:.1f},{p[1]:.1f}"


def smooth_closed(pts):
    n = len(pts)
    d = f"M{f(pts[0])}"
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{f(c1)} {f(c2)} {f(p2)}"
    return d + "Z"


def blob(cx, cy, rx, ry, seed=0, amp=0.07, n=11, rot=0.0):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n + rot
        j = 1 + amp * math.sin(seed * 12.9898 + i * 78.233) * math.cos(seed * 3.1 + i * 1.7)
        pts.append((cx + rx * j * math.cos(a), cy + ry * j * math.sin(a)))
    return smooth_closed(pts)


def shape(d, fill, w=3.5):
    return f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="{w}" stroke-linejoin="round"/>'


def line(d, w=1.3, color=INK, fill="none"):
    return f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def hose(root, target, l1, l2, hint, color, w, label, min_angle=SK.ELBOW_MIN):
    """طرف مطاطي: المفصل من الحلّ العكسي، والمنحنى يمرّ به (خرطوم بلا كوع حادّ)."""
    j, e = SK.solve(root, target, l1, l2, hint=hint, min_angle=min_angle, label=label)
    mid = ((root[0] + e[0]) / 2, (root[1] + e[1]) / 2)
    c = (2 * j[0] - mid[0], 2 * j[1] - mid[1])
    d = f"M{f(root)} Q{f(c)} {f(e)}"
    svg = (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w + OUT}" stroke-linecap="round"/>'
           f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>')
    ang = math.degrees(math.atan2(e[1] - c[1], e[0] - c[0]))
    return svg, e, ang


def shoe(p, facing=1, size=1.0, color=INK):
    x, y = p
    s = size
    d = blob(x + 9 * facing * s, y - 7 * s, 19 * s, 10 * s, seed=x, amp=0.05, n=9)
    return shape(d, color, 3) + line(f"M{x + 2*facing*s:.1f},{y - 12*s:.1f} q{6*facing*s:.1f},-3 {14*facing*s:.1f},0", 1.2, CREAM)


def paw(p, ang, r=10, color=CREAM):
    x, y = p
    d = blob(x, y, r * 1.15, r, seed=x + y, amp=0.05, n=9, rot=math.radians(ang))
    out = shape(d, color, 3)
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    for k in (-1, 1):                           # شقّا الأصابع
        bx, by = x + ca * r * 0.4 - sa * k * r * 0.35, y + sa * r * 0.4 + ca * k * r * 0.35
        out += line(f"M{bx:.1f},{by:.1f} l{ca*r*0.6:.1f},{sa*r*0.6:.1f}", 1.2)
    return out


UID = [0]
LAST = {}


def eye(cx, cy, r, look=(0, 0), lid=0.45, pupil=0.32, fill=CREAM, lidcol=PINK, seed=0):
    """عين ميّتة التعبير: جفن ثقيل نصف مغلق بلون الجسم."""
    UID[0] += 1
    seed = f"{seed}_{UID[0]}"
    d = blob(cx, cy, r, r * 1.05, seed=len(seed), amp=0.04, n=9)
    px, py = cx + look[0] * r * 0.45, cy + look[1] * r * 0.3 + r * 0.15
    out = shape(d, fill, 2.6)
    out += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r*pupil:.1f}" fill="{INK}"/>'
    out += f'<circle cx="{px - r*pupil*0.35:.1f}" cy="{py - r*pupil*0.35:.1f}" r="{max(1.2, r*pupil*0.25):.1f}" fill="{CREAM}"/>'
    if lid > 0:
        ly = cy - r + 2 * r * lid
        out += (f'<clipPath id="lid{seed}"><path d="{d}"/></clipPath>'
                f'<rect x="{cx-r-3:.1f}" y="{cy-r-4:.1f}" width="{2*r+6:.1f}" height="{ly-(cy-r-4):.1f}" fill="{lidcol}" clip-path="url(#lid{seed})"/>'
                + line(f"M{cx-r*0.95:.1f},{ly:.1f} Q{cx:.1f},{ly+r*0.12:.1f} {cx+r*0.95:.1f},{ly:.1f}", 2.4))
        out += shape(d, "none", 2.6)
    return out


def ear(base1, tip, base2, fill, inner=None):
    d = f"M{f(base1)} Q{(base1[0]+tip[0])/2 - 4:.1f},{(base1[1]+tip[1])/2:.1f} {f(tip)} Q{(base2[0]+tip[0])/2 + 4:.1f},{(base2[1]+tip[1])/2:.1f} {f(base2)}Z"
    out = shape(d, fill, 3.2)
    if inner:
        m = ((base1[0] + base2[0]) / 2, (base1[1] + base2[1]) / 2)
        it = (m[0] + (tip[0] - m[0]) * 0.7, m[1] + (tip[1] - m[1]) * 0.7)
        out += line(f"M{m[0]-5:.1f},{m[1]:.1f} L{f(it)} L{m[0]+5:.1f},{m[1]:.1f}", 1.3, INK, inner)
    return out


def whiskers(x, y, side, n=2, ln=22):
    return "".join(line(f"M{x:.1f},{y + i*5:.1f} q{side*ln*0.5:.1f},{-3+i*3:.1f} {side*ln:.1f},{-2+i*6:.1f}", 1.1) for i in range(n))


class Pose(dict):
    def g(self, k, d):
        return self.get(k, d)


def body_xf(p, dy, tilt, pivot):
    """إزاحة وإمالة الجذع حول الحوض — تُطبَّق على نقاط الكتفين لتبقى الأطراف متّصلة."""
    a = math.radians(tilt)
    x, y = p[0] - pivot[0], p[1] - pivot[1]
    return (pivot[0] + x * math.cos(a) - y * math.sin(a), pivot[1] + dy + x * math.sin(a) + y * math.cos(a))


# ------------------------------------------------------------------ ١) «بوزة» الوردية
BOOZA = dict(leg=(25, 23), small_arm=(14, 12), long_arm=(92, 92))


def draw_booza(pose=Pose()):
    SK.CONTEXT["who"] = "بوزة"
    dy, tilt = pose.g("dy", 0), pose.g("tilt", 0)
    piv = (0, -42)
    T = lambda p: body_xf(p, dy, tilt, piv)
    hips = [(-22, -42 + dy), (22, -42 + dy)]
    ank = pose.g("ankles", [(-26, -6), (26, -6)])
    out = []
    # الذيل: معكرونة تنتهي بكرزة
    tp = pose.g("tail", 0.0)
    t0 = T((-52, -62))
    tip = (t0[0] - 60 + 14 * math.sin(tp), t0[1] - 95 + 10 * math.cos(tp))
    c1, c2 = (t0[0]-70, t0[1]+10), (t0[0]-10 + 20*math.sin(tp), t0[1]-80)
    if pose.g("tail_to", None):
        tip = pose["tail_to"]
        c1, c2 = (t0[0]-90, t0[1]+20), (tip[0] - 40, tip[1] + 260)
    d = f"M{f(t0)} C{f(c1)} {f(c2)} {f(tip)}"
    out.append(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{10+OUT}" stroke-linecap="round"/><path d="{d}" fill="none" stroke="{PINK}" stroke-width="10" stroke-linecap="round"/>')
    if pose.g("cherry", True):
        out.append(cherry(tip))
    # الساقان
    for i, (h, a) in enumerate(zip(hips, ank)):
        s, e, _ = hose(h, a, *BOOZA["leg"], hint=(h[0] + (-40 if i == 0 else 40), h[1] + 10), color=PINK, w=11,
                       label=f"بوزة/ساق{i}", min_angle=SK.KNEE_MIN)
        out.append(s)
        out.append(shoe(e, -1 if i == 0 else 1, 1.0))
    # الذراع القصيرة (خلف الجسم قليلاً)
    sh_s = T((-56, -98))
    s, e, ang = hose(sh_s, pose.g("small", (sh_s[0] - 16, sh_s[1] + 14)), *BOOZA["small_arm"], hint=(sh_s[0] - 30, sh_s[1] - 10),
                     color=PINK, w=7, label="بوزة/ذراع قصيرة")
    out.append(s + paw(e, ang, 6))
    # الجسم الكتلة (رأس وجسد قطعة واحدة)
    g = []
    g.append(ear((-50, -138), (-64, -192), (-20, -150), PINK, CREAM))
    g.append(ear((14, -152), (52, -176), (44, -128), PINK, CREAM))   # أذن مطويّة
    g.append(shape(blob(0, -96, 64, 58, seed=3, amp=0.08, n=12), PINK, 4))
    g.append(line("M-30,-58 q8,4 14,1 M30,-62 q-6,6 -14,3", 1.2))           # تجاعيد
    g.append(line("M-44,-120 q4,-6 10,-7", 1.1))
    look = pose.g("look", (0.3, 0))
    g.append(eye(-14, -108, 24, look, pose.g("lid", 0.48), 0.3, CREAM, PINK, seed=11))
    g.append(eye(30, -114, 7, look, 0, 0.55, CREAM, PINK, seed=12))
    mouth = pose.g("mouth", "flat")
    if mouth == "o":
        g.append(shape(blob(12, -76, 7, 8, seed=2, amp=0.05, n=8), INK, 2))
    else:
        g.append(line("M0,-76 q6,2 12,-1 q6,-2 12,1", 2.2))
    g.append(f'<ellipse cx="12" cy="-86" rx="4" ry="3" fill="{INK}"/>')
    g.append(whiskers(40, -88, 1) + whiskers(-38, -84, -1))
    out.append(f'<g transform="translate(0,{dy}) rotate({tilt} {piv[0]} {piv[1]})">{"".join(g)}</g>')
    # الذراع الطويلة بمغرفة عملاقة
    sh_l = T((54, -96))
    k = pose.g("arm_k", 1.0)
    s, e, ang = hose(sh_l, pose.g("long", (sh_l[0] + 70, sh_l[1] + 60)), BOOZA["long_arm"][0] * k, BOOZA["long_arm"][1] * k, hint=pose.g("long_hint", (sh_l[0] + 60, sh_l[1] - 60)),
                     color=PINK, w=10, label="بوزة/ذراع طويلة")
    LAST["booza_hand"] = e
    out.append(s + scoop(e, ang, pose.g("scoop_full", None)))
    return "".join(out)


def cherry(tip):
    return (line(f"M{tip[0]:.1f},{tip[1]-14:.1f} q6,-14 16,-18", 2.4)
            + shape(blob(tip[0], tip[1] - 2, 15, 14, seed=7, amp=0.05, n=9), PINK, 3.2)
            + f'<ellipse cx="{tip[0]-5:.1f}" cy="{tip[1]-7:.1f}" rx="4" ry="2.6" fill="{CREAM}"/>')


def scoop(p, ang, full=None):
    """كفّ عملاق يقبض على مغرفة أيسكريم: الوعاء دائماً مفتوح للأعلى فوق الكفّ."""
    x, y = p
    cx, cy = x, y - 14
    out = ""
    if full:
        out += shape(blob(cx, cy - 10, 30, 22, seed=5, amp=0.08, n=10), full, 3.2)
    cup = f"M{cx-32:.1f},{cy:.1f} Q{cx-30:.1f},{cy+32:.1f} {cx:.1f},{cy+32:.1f} Q{cx+30:.1f},{cy+32:.1f} {cx+32:.1f},{cy:.1f} Q{cx:.1f},{cy+8:.1f} {cx-32:.1f},{cy:.1f}Z"
    out += shape(cup, CREAM, 3.5) + line(f"M{cx-20:.1f},{cy+14:.1f} q20,8 40,0", 1.1)
    return out + paw(p, ang, 12)


# ------------------------------------------------------------------ ٢) «فستق» الخضراء
FUSTUQ = dict(leg=(74, 74), arm=(42, 42))


def draw_fustuq(pose=Pose()):
    SK.CONTEXT["who"] = "فستق"
    dy, tilt = pose.g("dy", 0), pose.g("tilt", 0)
    piv = (0, -146)
    T = lambda p: body_xf(p, dy, tilt, piv)
    hips = [(-14, -146 + dy), (14, -146 + dy)]
    ank = pose.g("ankles", [(-22, -6), (22, -6)])
    out = []
    # ذيل حلزوني
    t0 = T((-40, -166))
    sp = pose.g("tail", 0.0)
    pts = []
    for k in range(40):
        u = k / 39
        r = 34 * (1 - u) + 4
        a = math.pi * 3.2 * u + sp
        pts.append((t0[0] - 30 - 0 * u + r * math.cos(a) * (1 - u * 0.2) - 20 * (1 - u), t0[1] - 40 * u + r * math.sin(a)))
    d = f"M{f(t0)} " + " ".join(f"L{f(q)}" for q in pts)
    out.append(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{7+OUT}" stroke-linecap="round" stroke-linejoin="round"/><path d="{d}" fill="none" stroke="{LIME}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>')
    # ساقان طويلتان رفيعتان
    for i, (h, a) in enumerate(zip(hips, ank)):
        s, e, _ = hose(h, a, *FUSTUQ["leg"], hint=(h[0] + (-60 if i == 0 else 60), h[1] + 70), color=LIME, w=7,
                       label=f"فستق/ساق{i}", min_angle=SK.KNEE_MIN)
        out.append(s)
        out.append(shoe(e, -1 if i == 0 else 1, 0.8))
    # ذراع خلفية
    sh0 = T((-34, -176))
    s, e, ang = hose(sh0, pose.g("armL", (sh0[0] - 30, sh0[1] + 60)), *FUSTUQ["arm"], hint=(sh0[0] - 50, sh0[1] + 10), color=LIME, w=6, label="فستق/ذراع0")
    out.append(s + paw(e, ang, 7))
    # الجسم الحبّة + الرقبة المعكرونة + الرأس الصغير
    g = [shape(blob(0, -170, 42, 33, seed=9, amp=0.07, n=11, rot=0.3), LIME, 4),
         line("M-20,-160 q10,6 22,2", 1.2), line("M8,-186 q6,-3 12,0", 1.1)]
    out.append(f'<g transform="translate(0,{dy}) rotate({tilt} {piv[0]} {piv[1]})">{"".join(g)}</g>')
    n0 = T((14, -196))
    head = pose.g("head", (n0[0] + 20, n0[1] - 150))
    bend = pose.g("bend", 40)
    c1 = (n0[0] + bend, n0[1] - (n0[1] - head[1]) * 0.35)
    c2 = (head[0] - bend, head[1] + (n0[1] - head[1]) * 0.35)
    d = f"M{f(n0)} C{f(c1)} {f(c2)} {f(head)}"
    out.append(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{12+OUT}" stroke-linecap="round"/><path d="{d}" fill="none" stroke="{LIME}" stroke-width="12" stroke-linecap="round"/>')
    for k in (0.3, 0.5, 0.7):                           # حلقات تجاعيد على الرقبة
        u = k
        bx = (1-u)**3*n0[0] + 3*(1-u)**2*u*c1[0] + 3*(1-u)*u*u*c2[0] + u**3*head[0]
        by = (1-u)**3*n0[1] + 3*(1-u)**2*u*c1[1] + 3*(1-u)*u*u*c2[1] + u**3*head[1]
        out.append(line(f"M{bx-5:.1f},{by:.1f} q5,2 10,0", 1.1))
    hx, hy = head
    h = [ear((hx - 20, hy - 12), (hx - 26, hy - 40), (hx - 4, hy - 20), LIME, CREAM),
         ear((hx + 6, hy - 20), (hx + 22, hy - 42), (hx + 22, hy - 10), LIME, CREAM),
         shape(blob(hx, hy, 26, 23, seed=4, amp=0.06, n=10), LIME, 3.6),
         eye(hx + 2, hy - 2, 17, pose.g("look", (0.2, 0)), pose.g("lid", 0.5), 0.22, CREAM, LIME, seed=21),
         line(f"M{hx+8:.1f},{hy+18:.1f} l10,0", 2), whiskers(hx + 24, hy + 8, 1, 2, 14)]
    if pose.g("mouth", "") == "chomp":
        h.append(shape(blob(hx + 14, hy + 18, 8, 6, seed=8, amp=0.05, n=8), INK, 2))
    if pose.g("carry", None):
        h.append(shape(blob(hx + 16, hy + 26, 22, 17, seed=12, amp=0.1, n=10), pose["carry"], 3))
    out.append("".join(h))
    # ذراع أمامية
    sh1 = T((34, -176))
    s, e, ang = hose(sh1, pose.g("armR", (sh1[0] + 30, sh1[1] + 60)), *FUSTUQ["arm"], hint=(sh1[0] + 50, sh1[1] + 10), color=LIME, w=6, label="فستق/ذراع1")
    out.append(s + paw(e, ang, 7))
    return "".join(out)


# ------------------------------------------------------------------ ٣) «حليب» الكريمية المخطّطة
HALEEB = dict(leg=(36, 36), arm=(15, 13))


def draw_haleeb(pose=Pose()):
    SK.CONTEXT["who"] = "حليب"
    dy, tilt = pose.g("dy", 0), pose.g("tilt", 0)
    piv = (0, -62)
    T = lambda p: body_xf(p, dy, tilt, piv)
    hips = [(-10, -62 + dy), (10, -62 + dy)]
    ank = pose.g("ankles", [(-26, -6), (26, -6)])
    out = []
    for i, (h, a) in enumerate(zip(hips, ank)):
        lk = pose.g("leg_k", 1.0)
        s, e, _ = hose(h, a, HALEEB["leg"][0] * lk, HALEEB["leg"][1] * lk, hint=(h[0] + (-50 if i == 0 else 50), h[1] + 20), color=CREAM, w=9,
                       label=f"حليب/ساق{i}", min_angle=SK.KNEE_MIN)
        out.append(s + shoe(e, -1 if i == 0 else 1, 0.95, PINK))
    g = []
    # الجسم بسكوت مخروطي
    cone = "M-54,-176 Q0,-184 54,-176 Q20,-110 6,-54 Q0,-46 -6,-54 Q-20,-110 -54,-176Z"
    g.append(f'<clipPath id="conec"><path d="{cone}"/></clipPath>')
    g.append(shape(cone, CREAM, 4))
    hatch = "".join(f"M{x},-190 l-60,140 M{x-60},-190 l60,140 " for x in range(-40, 120, 16))
    g.append(f'<path d="{hatch}" stroke="{INK}" stroke-width="1.3" fill="none" clip-path="url(#conec)"/>')
    g.append(shape(cone, "none", 4))
    # الرأس كرة أيسكريم بخطوط حبر وقطرات على حافّة البسكوت
    g.append(ear((-36, -232), (-40, -272), (-12, -246), CREAM, PINK))
    g.append(ear((14, -248), (38, -274), (38, -230), CREAM, PINK))
    head = blob(0, -214, 52, 44, seed=6, amp=0.05, n=12)
    drips = "M-52,-196 Q-50,-170 -40,-172 Q-34,-176 -32,-160 Q-28,-146 -22,-160 Q-18,-176 -6,-174 Q4,-172 8,-150 Q14,-138 18,-156 Q22,-176 36,-176 Q46,-174 48,-166 Q54,-176 52,-196Z"
    g.append(shape(drips, CREAM, 3.4))
    g.append(shape(head, CREAM, 4))
    g.append(f'<clipPath id="hc"><path d="{head}"/></clipPath>')
    st = "M-48,-232 q10,4 16,-4 M-50,-210 q12,5 18,-3 M42,-238 q-10,3 -14,-4 M46,-214 q-10,4 -16,-2 M-8,-258 q4,8 0,16 M10,-258 q-3,7 2,14"
    g.append(f'<path d="{st}" stroke="{INK}" stroke-width="5" stroke-linecap="round" fill="none" clip-path="url(#hc)"/>')
    lid = pose.g("lid", 0.62)
    look = pose.g("look", (0, 0))
    g.append(eye(-17, -214, 9, look, lid, 0.42, CREAM, CREAM, seed=31))
    g.append(eye(15, -216, 9, look, lid, 0.42, CREAM, CREAM, seed=32))
    g.append(f'<ellipse cx="-1" cy="-200" rx="3.5" ry="2.6" fill="{PINK}" stroke="{INK}" stroke-width="1.5"/>')
    if pose.g("mouth", "") == "o":
        g.append(shape(blob(0, -188, 5, 6, seed=1, amp=0.05, n=8), INK, 2))
    else:
        g.append(line("M-8,-190 l16,0", 2.2))
    g.append(whiskers(26, -200, 1, 2, 16) + whiskers(-26, -198, -1, 2, 16))
    out.append(f'<g transform="translate(0,{dy}) rotate({tilt} {piv[0]} {piv[1]})">{"".join(g)}</g>')
    # ذراعان صغيرتان متخشّبتان
    for i, (sx, side) in enumerate(((-42, -1), (42, 1))):
        sh = T((sx, -150))
        tgt = pose.g(f"arm{i}", (sh[0] + side * 22, sh[1] + 6))
        s, e, ang = hose(sh, tgt, *HALEEB["arm"], hint=(sh[0] + side * 10, sh[1] - 20), color=CREAM, w=6, label=f"حليب/ذراع{i}")
        out.append(s + paw(e, ang, 6, PINK))
    return "".join(out)


def tower_off(k, sway):
    """إزاحة كرة البرج k أفقياً حين يتمايل (تزداد مع الارتفاع)."""
    return sway * 60 * (k / 20) ** 2


# ------------------------------------------------------------------ الزبون: كائن فضائي صغير بقمع فارغ
def draw_alien(pose=Pose()):
    dy = pose.g("dy", 0)
    out = [line("M-8,-4 q-2,-20 -4,-26 M8,-4 q2,-20 4,-26", 5, INK)]
    out.append(shoe((-12, -2), -1, 0.6) + shoe((12, -2), 1, 0.6))
    body = pose.g("body", SAGE)
    g = [shape(blob(0, -56, 28, 30, seed=13, amp=0.06, n=10), body, 3.5),
         line("M-6,-80 q-6,-22 -14,-34 M8,-80 q8,-18 18,-26", 7, INK), line("M-6,-80 q-6,-22 -14,-34 M8,-80 q8,-18 18,-26", 3.5, body),
         f'<circle cx="-20" cy="-114" r="5" fill="{pose.g("ant", (PINK, LIME))[0]}" stroke="{INK}" stroke-width="2"/>',
         f'<circle cx="26" cy="-106" r="4" fill="{pose.g("ant", (PINK, LIME))[1]}" stroke="{INK}" stroke-width="2"/>',
         eye(-2, -62, 13, pose.g("look", (0.4, 0)), pose.g("lid", 0.55), 0.3, CREAM, body, seed=41),
         line("M-6,-40 l12,0", 2)]
    # قمع في اليد (فارغ أو بأيسكريم)
    cx, cy = 34, -50
    tower = pose.g("tower", [])
    if isinstance(tower, int):
        tower = [(PINK, LIME, CREAM)[k % 3] for k in range(tower)]
    sway = pose.g("sway", 0.0)
    for k in reversed(range(len(tower))):
        ox = tower_off(k, sway)
        g.append(shape(blob(cx + ox, cy - 22 - k * 26, 20, 16, seed=k + 50, amp=0.08, n=9), tower[k], 3))
        if k % 2 == 0:
            g.append(f'<rect x="{cx+ox-8}" y="{cy-30-k*26}" width="7" height="2.6" rx="1.3" fill="{INK}" transform="rotate({k*37} {cx+ox-4} {cy-29-k*26})"/>')
    if tower and pose.g("cherry", False):
        k = len(tower)
        g.append(cherry((cx + tower_off(k, sway), cy - 22 - k * 26 + 10)))
    g.append(shape(f"M{cx-15},{cy-16} L{cx+15},{cy-16} L{cx},{cy+22}Z", CREAM, 3))
    g.append(line(f"M{cx-8},{cy-14} l12,24 M{cx+8},{cy-14} l-12,24", 1))
    g.append(line(f"M20,-50 q6,2 10,0", 5, INK))
    out.append(f'<g transform="translate(0,{dy})">{"".join(g)}</g>')
    return "".join(out)
