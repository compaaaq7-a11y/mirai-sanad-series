"""عناصر «أثر الدم» — نفس العالم الأسود لـ«آخر قطعة خشب» (أشجار الأصابع، رماد، قمر أخضر)،
مع: الذئب (شخصية جديدة)، برج الجرس المهجور، الجسر المتآكل، الجذع المجوّف، الجرس الحجري، الطحلب المتوهج.
الدم أحمر واضح بأسلوب كرتوني: قطرات وبقع، بلا تفاصيل تشريحية."""
import math, random, sys
import importlib.util as _iu
_sp = _iu.spec_from_file_location("kh_el", "/home/user/mirai-sanad-series/art/weird-cartoon/khashab/elements.py")
_kh = _iu.module_from_spec(_sp); _sp.loader.exec_module(_kh)
globals().update({k: v for k, v in vars(_kh).items() if not k.startswith("__")})

BLOOD, BLOOD_D = "#E0182E", "#8E0A1C"
FUR, FUR_D, FUR_L = "#1B1524", "#0C0912", "#3A2F4A"
FUR_RIM = "#7A64A8"
EYE_G, EYE_GL = "#7CFF6B", "#C8FFB8"
MOSS, MOSS_L = "#3FA8E8", "#A8E6FF"
ASHSNOW, ASHSNOW_D = "#8C8796", "#66616F"          # ثلج رمادي كالرماد
ROPE, ROPE_D = "#B89466", "#7E6442"
GLOW = "#FFE27A"


def _r(p, a, c=(0, 0)):
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * ca - y * sa, c[1] + x * sa + y * ca)


def _pts(ps):
    return " ".join(f"{'M' if i == 0 else 'L'}{x:.0f},{y:.0f}" for i, (x, y) in enumerate(ps)) + "Z"


def spiky(cx, cy, rx, ry, n=18, spike=0.18, seed=1, rot=0.0):
    """كتلة فرو مدبّبة الحواف."""
    r = random.Random(seed)
    ps = []
    for i in range(n * 2):
        a = i * math.pi / n
        f = 1 + (spike * r.uniform(0.6, 1.2) if i % 2 == 0 else -spike * 0.3)
        p = (cx + rx * f * math.cos(a), cy + ry * f * math.sin(a))
        ps.append(_r(p, rot, (cx, cy)))
    return _pts(ps)


# ================================================================== الذئب
WOLF_LAST = {}


def _leg(hip, foot, knee_out, w, col, rim=True):
    """ساق بمفصلين: فخذ عريض ثم ساق رفيعة وكفّ."""
    kx, ky = (hip[0] + foot[0]) / 2 + knee_out, hip[1] + (foot[1] - hip[1]) * 0.55
    d = f"M{hip[0]:.0f},{hip[1]:.0f} L{kx:.0f},{ky:.0f} L{foot[0]:.0f},{foot[1] - 14:.0f}"
    b = line(d, w + OUT * 2, INK) + line(d, w, col)
    if rim:
        b += line(f"M{kx - 6:.0f},{ky - 30:.0f} L{kx - 4:.0f},{ky:.0f}", 3, FUR_RIM)
    b += shape(blob(foot[0] + 12, foot[1] - 10, 26, 13, seed=3, amp=0.1), col, 3.6)
    for i in range(3):
        b += line(f"M{foot[0] + 26 + 2 * i:.0f},{foot[1] - 16 + 6 * i:.0f} l12,4", 3, "#EEE8F2")
    return b


def wolf(x, y, k=1.0, flip=False, t=0.0, gait=0.0, run=0.0, crouch=0.0, mouth=0.0, head=0.0, sniff=0.0,
         glow=1.0, limp=0.0, hurt=0.0, recoil=0.0, body=True, eyes_only=False, leap=0.0):
    """ذئب خيالي ضخم نحيل، فرو أسود كالفحم بحافّة بنفسجية فاتحة، خطم طويل، عينان خضراوان متوهجتان.
    القدمان عند (0,0) ويتّجه يميناً. gait طور المشي، run سعة الجري، crouch انحناء، mouth فتح الفك،
    head زاوية الرأس، sniff خفض الرأس للشمّ، recoil ارتداد، leap قفزة (الأرجل ممدودة)."""
    if eyes_only:                                          # عينان في الظلام فقط
        b = ""
        for dx in (-34, 34):
            b += f'<ellipse cx="{dx}" cy="0" rx="40" ry="26" fill="{EYE_G}" opacity="{0.3 * glow:.2f}"/>'
            b += shape(f"M{dx - 22},0 Q{dx},-16 {dx + 22},0 Q{dx},12 {dx - 22},0Z", EYE_G, 3)
            b += f'<ellipse cx="{dx + 2}" cy="-1" rx="4" ry="9" fill="{INK}"/>'
        return place(f'<g opacity="{glow:.2f}">{b}</g>', x, y, k, flip)
    b = ""
    amp = 34 + 50 * run
    bob = -abs(math.cos(gait)) * (6 + 12 * run)
    lift = -16 * crouch + bob
    sh = (120, -250 + 50 * crouch + lift)                 # الكتف
    hp = (-150, -240 + 30 * crouch + lift)                # الورك
    # ذيل مدبّب كثيف
    ta = 10 - 40 * hurt + 10 * math.sin(t * 3) + 30 * run + 30 * leap
    b += place(shape(spiky(-90, 0, 110, 34, n=12, spike=0.32, seed=5), FUR, 4) + line("M-170,-6 q60,-14 120,-6", 3, FUR_RIM), hp[0] - 10, hp[1] - 10, 1.0, rot=-ta + 8)
    def legpos(hip, ph, near):
        s = math.sin(gait + ph)
        if leap > 0:
            fx = hip[0] + (110 if hip is sh else -120) * leap + amp * s * (1 - leap)
            fy = (-60 - 40 * (hip is sh)) * leap
        else:
            fx = hip[0] + (14 if near else -6) + amp * s
            fy = -26 * max(0, math.cos(gait + ph)) * (0.4 + run) - (30 * limp if (hip is sh and near and s > 0) else 0)
        return (fx, fy)
    # الساقان البعيدتان
    for hip, ph in ((hp, 0.6), (sh, math.pi + 0.6)):
        b += _leg((hip[0], hip[1] + 20), legpos(hip, ph, False), 24 if hip is hp else -18, 22, FUR_D, rim=False)
    # الجسم: صدر عميق وخصر نحيل
    d = (f"M{hp[0] - 60:.0f},{hp[1] + 6:.0f} C{hp[0] - 60:.0f},{hp[1] - 80:.0f} {sh[0] - 80:.0f},{sh[1] - 110:.0f} {sh[0] + 30:.0f},{sh[1] - 80:.0f} "
         f"C{sh[0] + 90:.0f},{sh[1] - 40:.0f} {sh[0] + 70:.0f},{sh[1] + 90:.0f} {sh[0] + 10:.0f},{sh[1] + 110:.0f} "
         f"C{sh[0] - 50:.0f},{sh[1] + 120:.0f} {-40:.0f},{(sh[1] + hp[1]) / 2 + 40:.0f} {hp[0] + 30:.0f},{hp[1] + 60:.0f} "
         f"C{hp[0] - 20:.0f},{hp[1] + 70:.0f} {hp[0] - 60:.0f},{hp[1] + 50:.0f} {hp[0] - 60:.0f},{hp[1] + 6:.0f}Z")
    b += shape(d, FUR, 5)
    b += line(f"M{hp[0] - 40:.0f},{hp[1] - 50:.0f} C{hp[0] + 40:.0f},{hp[1] - 100:.0f} {sh[0] - 60:.0f},{sh[1] - 110:.0f} {sh[0] + 30:.0f},{sh[1] - 72:.0f}", 4, FUR_RIM)
    for i in range(9):                                     # عُرف مدبّب على الظهر
        u = i / 8
        px = hp[0] - 30 + (sh[0] + 10 - hp[0]) * u
        py = hp[1] - 66 - 34 * math.sin(math.pi * u) + (sh[1] - hp[1]) * u
        b += shape(_pts([(px - 14, py + 8), (px - 2, py - 24 - 8 * (i % 2)), (px + 14, py + 8)]), FUR, 2.8)
    for i in range(4):                                     # أضلاع رفيعة (نحيل)
        rx = -40 + i * 36
        b += line(f"M{rx},{(sh[1] + hp[1]) / 2 - 30 + 4 * i:.0f} q14,28 4,56", 2.6, FUR_RIM)
    if hurt > 0:                                           # جرح كرتوني على الكتف
        b += line(f"M{sh[0] - 50},{sh[1] + 10} l30,26 M{sh[0] - 34},{sh[1]} l30,26", 5, BLOOD)
    # الساقان القريبتان
    for hip, ph in ((hp, math.pi), (sh, 0.0)):
        b += _leg((hip[0] + 6, hip[1] + 34), legpos(hip, ph, True), 26 if hip is hp else -20, 28, FUR)
    # الرقبة والرأس الكبير
    ha = -22 * sniff + head - 16 * recoil
    neck = (sh[0] + 40, sh[1] - 50)
    hc = _r((sh[0] + 110, sh[1] - 110 + 90 * sniff), ha, neck)
    b += shape(f"M{sh[0] - 30:.0f},{sh[1] - 70:.0f} L{hc[0] - 50:.0f},{hc[1] - 40:.0f} L{hc[0] + 10:.0f},{hc[1] + 50:.0f} L{sh[0] + 70:.0f},{sh[1] + 50:.0f}Z", FUR, 4.4)
    b += shape(spiky(sh[0] + 30, sh[1] - 40, 70, 56, n=10, spike=0.3, seed=8), FUR, 3.6)      # لبدة الرقبة
    hb = ""
    hb += shape("M-56,-36 L-48,-136 L-6,-50Z", FUR, 4) + shape("M-44,-58 L-40,-110 L-16,-56Z", "#5A3C6E", 0)
    hb += shape("M-8,-48 L16,-140 L40,-44Z", FUR, 4) + shape("M4,-60 L16,-114 L28,-56Z", "#5A3C6E", 0)
    jaw_open = 36 * mouth
    lj = [(-20, 18), (200, 30), (206, 46), (40, 64), (-40, 50)]
    lj = [_r(p, jaw_open, (-20, 18)) for p in lj]
    if mouth > 0.05:                                       # داخل الفم وأسنان سفلية
        hb += shape(_pts([(-14, 16), (210, 4), lj[1], lj[2], lj[3], (-20, 26)]), "#5A0E1E", 3)
        for i in range(5):
            p = _r((50 + i * 32, 30), jaw_open, (-20, 18))
            hb += shape(_pts([(p[0] - 8, p[1]), (p[0] + 8, p[1]), (p[0], p[1] - 20)]), "#EEE8F2", 2)
    hb += shape(_pts(lj), FUR, 4.2)
    hb += shape("M-80,-20 C-80,-80 0,-84 44,-62 C120,-44 180,-34 224,-16 C242,-6 236,16 214,20 C150,24 60,28 -20,32 C-64,32 -82,12 -80,-20Z", FUR, 5)
    hb += line("M-60,-60 C-10,-80 40,-64 120,-44", 3.4, FUR_RIM)
    hb += shape(blob(222, -8, 17, 13, seed=2, amp=0.05), "#2A2236", 3)   # الأنف
    for i in range(6):                                     # أسنان علوية
        hb += shape(_pts([(40 + i * 30, 18), (56 + i * 30, 18), (48 + i * 30, 36 + 6 * (i % 2))]), "#EEE8F2", 2)
    lid = 0.55 * hurt
    hb += f'<ellipse cx="22" cy="-32" rx="46" ry="30" fill="{EYE_G}" opacity="{0.35 * glow:.2f}"/>'
    hb += shape(f"M-4,-30 Q22,{-54 + 18 * lid:.0f} 52,-36 Q24,-14 -4,-30Z", EYE_G, 3.4)
    hb += f'<ellipse cx="27" cy="-32" rx="4" ry="{10 - 6 * lid:.1f}" fill="{INK}"/>'
    hb += line("M-12,-50 L48,-58", 5, INK)                 # حاجب غاضب
    b += place(hb, hc[0], hc[1], 1.0, rot=ha)
    jaw_l = _r(_r((140, 40), jaw_open * 0.5, (-20, 18)), ha, (0, 0))
    jl = (hc[0] + jaw_l[0], hc[1] + jaw_l[1])
    rr = recoil * 70
    xo = x - (rr if not flip else -rr) * k
    WOLF_LAST["jaw_w"] = (xo + (-jl[0] if flip else jl[0]) * k, y + jl[1] * k)
    nose = _r((222, -8), ha, (0, 0))
    WOLF_LAST["nose_w"] = (xo + (-(hc[0] + nose[0]) if flip else hc[0] + nose[0]) * k, y + (hc[1] + nose[1]) * k)
    return place(b, xo, y, k, flip)


# ================================================================== البرج والجرس
def bell(x, y, k=1.0, swing=0.0, crack=True, rope=True):
    """جرس حجري متصدّع ضخم معلّق من (x,y)."""
    b = shape("M-14,0 L14,0 L14,30 L-14,30Z", IRON_D, 3)
    b += shape("M-70,170 C-80,120 -66,60 -40,40 C-20,24 20,24 40,40 C66,60 80,120 70,170 L96,200 L-96,200Z", STONE, 4.6)
    b += shape("M-96,200 L96,200 L90,214 L-90,214Z", STONE_D, 3.6)
    b += line("M-40,80 q20,-10 40,0", 2.4, STONE_L)
    if crack:
        b += line("M10,40 l-14,40 l18,26 l-12,40", 3.4, INK)
    b += shape(blob(0, 214, 18, 14, seed=4, amp=0.05), IRON_D, 3)
    return place(b, x, y, k, rot=swing)


def bell_tower(x, y, k=1.0, t=0.0, bell_on=True, swing=0.0, rope_len=520, rope_cut=0.0, rope_sway=0.0, glow_flower=1.0, ledge=True):
    """برج جرس مهجور من حجارة سوداء ملتوية، قوس علوي فيه الجرس وحبل يتدلّى إلى المدخل."""
    b = ""
    # جسم البرج مائل قليلاً
    b += shape("M-170,0 C-176,-200 -150,-460 -136,-640 L136,-660 C150,-460 172,-220 170,0Z", "#2A2238", 4.8)
    r = random.Random(11)
    for row in range(9):
        for j in range(3):
            cx = -110 + j * 110 + (55 if row % 2 else 0) + r.uniform(-8, 8)
            cy = -40 - row * 70
            if abs(cx) < 150:
                b += shape(blob(cx, cy, 46, 26, seed=row * 5 + j, amp=0.14), "#352B46" if (row + j) % 3 else "#3F3452", 2.2)
    # المدخل
    b += shape("M-70,0 L-70,-170 C-70,-230 70,-230 70,-170 L70,0Z", "#08050E", 4.2)
    # رف حجري مكسور داخل/خارج المدخل
    if ledge:
        b += shape("M80,-300 L200,-306 L190,-284 L150,-280 L136,-290 L84,-282Z", STONE, 3.6)
        if glow_flower > 0:
            b += f'<circle cx="160" cy="-330" r="40" fill="{GLOW}" opacity="{0.25 * glow_flower:.2f}"/>'
            b += line("M160,-306 q-4,-14 0,-22", 3, LEAF_D)
            for a in range(0, 360, 72):
                p = _r((160, -346), a, (160, -332))
                b += shape(blob(p[0], p[1], 9, 12, seed=a, amp=0.05), GLOW, 2.4)
            b += f'<circle cx="160" cy="-332" r="6" fill="#FFF6C8"/>'
    # السقف المدبّب
    b += shape("M-170,-640 L0,-860 L170,-660Z", "#1A1426", 4.6)
    # قوس الجرس
    b += shape("M-100,-420 L-100,-560 C-100,-630 100,-630 100,-560 L100,-420Z", "#0B0814", 4)
    if bell_on:
        b += bell(0, -620, 0.62, swing)
    # الحبل
    if rope_len > 0:
        top = (0, -620 + 0.62 * 214) if bell_on else (0, -600)
        L = rope_len * (1 - rope_cut)
        bx = top[0] + 40 * rope_sway
        d = f"M{top[0]:.0f},{top[1]:.0f} Q{bx * 0.6:.0f},{top[1] + L * 0.5:.0f} {bx:.0f},{top[1] + L:.0f}"
        b += line(d, 8 + OUT * 2, INK) + line(d, 8, ROPE)
    return place(b, x, y, k)


def hollow_log(x, y, k=1.0, eyes=0.0, t=0.0, flip=False):
    """جذع مجوّف ملقى، فمه مظلم؛ eyes يُظهر عينين خضراوين في الداخل."""
    b = shape("M-220,0 C-230,-60 -220,-130 -190,-150 L200,-160 C226,-130 230,-50 210,0Z", "#3A2A30", 4.4)
    for i in range(4):
        b += line(f"M-160,{-30 - i * 32} C-40,{-40 - i * 32} 60,{-20 - i * 32} 180,{-36 - i * 32}", 2.2, "#22171C")
    b += shape(blob(-210, -76, 46, 74, seed=3, amp=0.08), "#22171C", 4)
    b += shape(blob(-206, -76, 32, 58, seed=4, amp=0.1), "#05030A", 0)
    if eyes > 0:
        b += wolf(-206, -84, 0.36, True, t, eyes_only=True, glow=eyes)
    return place(b, x, y, k, flip)


def bridge(x0, x1, y, t=0.0, broken=0.0, sag=30, gap=(0.45, 0.6)):
    """جسر خشبي متآكل بين ضفّتين فوق هاوية؛ broken يُسقط الألواح في الوسط."""
    b = ""
    n = 14
    a, c = gap
    for i in range(n):
        u = (i + 0.5) / n
        px = x0 + (x1 - x0) * u
        py = y + sag * math.sin(math.pi * u)
        if broken > 0 and a <= u <= c:
            py += 900 * broken ** 2 * (1 + 0.3 * i % 3)
            ang = 40 * broken * (1 if i % 2 else -1)
        else:
            ang = 3 * math.sin(i * 2.1)
        w = (x1 - x0) / n - 6
        b += place(shape(f"M{-w / 2:.0f},-8 L{w / 2:.0f},-10 L{w / 2:.0f},10 L{-w / 2:.0f},8Z", WOOD if i % 3 else WOOD_D, 3), px, py, 1.0, rot=ang)
    for dy in (-60,):                                     # حبلا الدرابزين
        if broken < 0.05:
            b += line(f"M{x0},{y + dy} Q{(x0 + x1) / 2},{y + dy + sag + 20} {x1},{y + dy}", 4, ROPE_D)
        else:
            mx = x0 + (x1 - x0) * a
            b += line(f"M{x0},{y + dy} Q{(x0 + mx) / 2},{y + dy + 30} {mx},{y + dy + 260 * broken}", 4, ROPE_D)
            mx2 = x0 + (x1 - x0) * c
            b += line(f"M{x1},{y + dy} Q{(x1 + mx2) / 2},{y + dy + 30} {mx2},{y + dy + 260 * broken}", 4, ROPE_D)
    return b


def chasm(x0, x1, y, col="#1E1628"):
    """ضفّتان صخريتان وبينهما هاوية سوداء من x0 إلى x1."""
    b = f'<rect x="{x0 - 40}" y="{y}" width="{x1 - x0 + 80}" height="{H - y}" fill="#06040A"/>'
    b += shape(f"M0,{y} L{x0},{y} L{x0 + 24},{y + 70} L{x0 - 20},{y + 200} L{x0 + 30},{H} L0,{H}Z", col, 4.4)
    b += shape(f"M{W},{y} L{x1},{y} L{x1 - 24},{y + 80} L{x1 + 24},{y + 210} L{x1 - 26},{H} L{W},{H}Z", col, 4.4)
    b += shape(f"M0,{y} L{x0},{y} L{x0},{y + 16} L0,{y + 16}Z", ASHSNOW, 3) + shape(f"M{x1},{y} L{W},{y} L{W},{y + 16} L{x1},{y + 16}Z", ASHSNOW, 3)
    return b


def shadow_of(svg_inner, col="#0A0712", op=0.92):
    """ظلّ مسطّح بلون واحد (يُرسم على جدار مضاء)."""
    return f'<g opacity="{op:.2f}" filter="url(#shd)">{svg_inner}</g>'


# ================================================================== الدم والريش والعلاج
def blood_drop(x, y, s=1.0, fall=False):
    if fall:
        return shape(f"M{x},{y - 18 * s:.0f} C{x + 10 * s:.0f},{y - 2 * s:.0f} {x + 10 * s:.0f},{y + 8 * s:.0f} {x},{y + 10 * s:.0f} C{x - 10 * s:.0f},{y + 8 * s:.0f} {x - 10 * s:.0f},{y - 2 * s:.0f} {x},{y - 18 * s:.0f}Z", BLOOD, 2.6)
    return shape(blob(x, y, 14 * s, 6 * s, seed=int(x) % 7, amp=0.25), BLOOD, 2.2)


def blood_trail(pts, s=1.0, op=1.0):
    b = "".join(blood_drop(px, py, s * (0.6 + 0.4 * ((i * 37) % 10) / 10)) for i, (px, py) in enumerate(pts))
    return f'<g opacity="{op:.2f}">{b}</g>'


def claw_print(x, y, s=1.0, ang=0.0):
    b = shape(blob(0, 0, 20, 16, seed=1, amp=0.1), ASHSNOW_D, 2)
    for i, dx in enumerate((-20, -7, 7, 20)):
        b += shape(blob(dx, -26 - 4 * (i in (1, 2)), 7, 9, seed=i, amp=0.1), ASHSNOW_D, 2)
        b += line(f"M{dx},{-36 - 4 * (i in (1, 2))} l{dx * 0.2:.0f},-12", 2.4, INK)
    return place(b, x, y, s, rot=ang)


def feather(x, y, ang=0.0, s=1.0, col=None):
    col = col or BIRD
    b = shape("M0,-30 C12,-16 12,16 0,30 C-12,16 -12,-16 0,-30Z", col, 2.6) + line("M0,-28 L0,34", 2, BIRD_D)
    return place(b, x, y, s, rot=ang)


def glow_seed(x, y, s=1.0, t=0.0):
    g = 0.8 + 0.2 * math.sin(t * 4)
    return (f'<circle cx="{x}" cy="{y}" r="{30 * s:.0f}" fill="{GLOW}" opacity="{0.3 * g:.2f}"/>'
            + shape(blob(x, y, 11 * s, 14 * s, seed=2, amp=0.05), GLOW, 2.6) + f'<circle cx="{x - 3}" cy="{y - 4}" r="{3 * s:.1f}" fill="#FFF"/>')


def glow_moss(x, y, s=1.0, t=0.0, op=1.0):
    b = f'<ellipse cx="{x}" cy="{y}" rx="{50 * s:.0f}" ry="{30 * s:.0f}" fill="{MOSS_L}" opacity="{0.3 * op:.2f}"/>'
    for i in range(7):
        b += shape(blob(x - 26 * s + 9 * s * i, y + 4 * math.sin(i * 1.7) * s, 10 * s, 8 * s, seed=i, amp=0.2), MOSS if i % 2 else MOSS_L, 2)
    return f'<g opacity="{op:.2f}">{b}</g>'


def bandage(x, y, s=1.0, ang=0.0):
    b = shape("M-34,-14 C-10,-22 14,-6 36,-14 L36,14 C14,22 -10,6 -34,14Z", "#C8B98A", 3)
    b += line("M-30,-6 L32,-2 M-30,6 L32,8", 1.6, "#8E7E56") + glow_moss(0, 0, 0.35)
    return place(b, x, y, s, rot=ang)


def ash_ground(t=0.0, y=GROUND, fire=0.0):
    """أرض من ثلج رمادي كالرماد، بدل الصقيع الأزرق."""
    b = shape(f"M0,{y + 10} Q480,{y - 30} 960,{y} T1920,{y + 10} V{H} H0Z", ASHSNOW, 4)
    b += line(f"M200,{y + 60} q60,-10 120,0 M900,{y + 90} q80,-10 160,0 M1500,{y + 50} q60,-10 120,0", 2, ASHSNOW_D)
    return b


def ash_world(t=0.0, horizon=GROUND - 40, ground=True, glow=0.0):
    """عالم «آخر قطعة خشب» نفسه، والأرض ثلج رمادي كالرماد."""
    b = dark_world(t, fire=0.0, ground=False, horizon=horizon)
    if ground:
        b += ash_ground(t, horizon)
    return b


def wall_shadow(svg_inner, op=0.85):
    """تحويل رسم إلى ظلّ أسود مسطّح على جدار."""
    return f'<g opacity="{op:.2f}" filter="url(#shd)">{svg_inner}</g>'


SHADOW_DEFS = ('<defs><filter id="shd" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="0 0 0 0 0.04  0 0 0 0 0.03  0 0 0 0 0.07  0 0 0 1 0"/></filter></defs>')


# ================================================================== الفانوس (هدف الرحلة)
def lantern(x, y, k=1.0, lit=0.0, t=0.0, swing=0.0):
    """فانوس زجاجي صغير يُحمل من حلقته (x,y = الحلقة). lit: الزهرة المتوهجة بداخله."""
    b = ""
    if lit > 0:
        g = lit * (0.85 + 0.15 * math.sin(t * 5))
        b += f'<circle cx="0" cy="62" r="{90 * g:.0f}" fill="{GLOW}" opacity="{0.22 * g:.2f}"/>'
        b += f'<circle cx="0" cy="62" r="{160 * g:.0f}" fill="{GLOW}" opacity="{0.08 * g:.2f}"/>'
    b += line("M-10,0 Q0,-16 10,0", 3.4, IRON_D)
    b += shape("M-22,8 L22,8 L16,22 L-16,22Z", IRON_D, 3)
    b += shape("M-24,22 L24,22 L24,104 L-24,104Z", "#BFE6F2" if lit <= 0 else "#FFF3C0", 3.4).replace('fill="', 'fill-opacity="0.55" fill="', 1)
    if lit > 0:
        for a in range(0, 360, 72):
            p = _r((0, 52), a, (0, 64))
            b += shape(blob(p[0], p[1], 6, 8, seed=a, amp=0.05), GLOW, 2)
        b += f'<circle cx="0" cy="64" r="4" fill="#FFF6C8"/>'
        b += line("M0,72 q-2,14 0,28", 2.4, LEAF_D)
    b += line("M-24,22 L-24,104 M24,22 L24,104 M0,22 L0,104", 2.2, IRON_D)
    b += shape("M-28,104 L28,104 L22,116 L-22,116Z", IRON_D, 3)
    return place(b, x, y, k, rot=swing)
