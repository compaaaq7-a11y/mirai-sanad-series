"""الثنائي الثابت لقناة «الرسم الخيالي»: «بُخبُخ» (إبريق شاي) و«شَرشور» (عود ثقاب).
أطراف مطاطية بالهيكل العظمي SK.solve — النِّسب والألوان ثابتة في كل الحلقات (انظر characters.md)."""
import math, sys
sys.path.insert(0, "/home/user/mirai-sanad-series/art/weird-cartoon/icecream-cats")
from cats import (CREAM, INK, PINK, LIME, SAGE, BLUE, f, smooth_closed, blob, shape, line, hose, shoe, paw, eye,
                  whiskers, Pose, body_xf, SK, LAST)

TEA = SAGE           # جسم بخبخ
TEA_D = "#6F8576"    # ظلّه
WOOD = "#E9CFA0"     # عود شرشور
WOOD_D = "#C9A874"

# ------------------------------------------------------------------ بُخبُخ: إبريق قصير، فوهة أنف، مقبض أذن، بخار للمشاعر
BK = dict(leg=(22, 22), arm=(38, 38))


def steam(x, y, k=0.3, t=0.0):
    """بخار الفوهة: k من 0 (هادئ) إلى 1 (صفير وغضب/مفاجأة)."""
    out = ""
    n = 1 + int(k * 4)
    for i in range(n):
        u = ((t * (0.8 + k * 2) + i / n) % 1.0)
        r = 7 + 18 * u * (0.6 + k)
        out += f'<g opacity="{(1 - u) * 0.9:.2f}">' + shape(blob(x + 30 * u * (1 + k) + 6 * math.sin(t * 5 + i), y - 70 * u * (0.7 + k), r, r * 0.8, seed=i + 3, amp=0.15, n=8), CREAM, 2.2) + "</g>"
    if k > 0.8:                                         # خطوط الصفير
        out += line(f"M{x+6},{y-8} l18,-14 M{x+10},{y+2} l24,-4 M{x+4},{y-18} l8,-22", 2.6, PINK)
    return out


def draw_bukhbukh(pose=Pose(), t=0.0):
    SK.CONTEXT["who"] = "بخبخ"
    dy, tilt = pose.g("dy", 0), pose.g("tilt", 0)
    piv = (0, -40)
    T = lambda p: body_xf(p, dy, tilt, piv)
    out = []
    # الساقان القصيرتان بحذاءين ضخمين
    hips = [(-22, -42 + dy), (22, -42 + dy)]
    ank = pose.g("ankles", [(-28, -6), (28, -6)])
    for i, (h, a) in enumerate(zip(hips, ank)):
        s, e, _ = hose(h, a, *BK["leg"], hint=(h[0] + (-30 if i == 0 else 30), h[1] + 6), color=TEA_D, w=8,
                       label=f"بخبخ/ساق{i}", min_angle=SK.KNEE_MIN)
        out.append(s + shoe(e, -1 if i == 0 else 1, 1.35, PINK))
    # الذراع الخلفية (جهة المقبض)
    s0 = T((-52, -66))
    s, e, ang = hose(s0, T(pose.g("armL", (-84, -40))), *BK["arm"], hint=(s0[0] - 40, s0[1] + 10), color=TEA_D, w=7, label="بخبخ/ذراع0")
    out.append(s + paw(e, ang, 10, CREAM))
    LAST["bk_handL"] = e
    g = []
    # المقبض (أذن) على اليسار
    g.append(line("M-62,-140 C-120,-150 -120,-70 -64,-78", 15, INK) + line("M-62,-140 C-120,-150 -120,-70 -64,-78", 8, TEA))
    # الفوهة (أنف طويل منحنٍ) على اليمين
    g.append(shape("M58,-136 C96,-140 112,-170 128,-204 L146,-194 C128,-150 108,-112 62,-104Z", TEA, 3.6))
    g.append(shape(blob(138, -201, 12, 7, seed=2, amp=0.1, rot=-30), TEA_D, 2.4))
    # الجسم: إبريق مستدير غير متناظر
    body = blob(0, -104, 70, 60, seed=41, amp=0.05, n=12)
    g.append(shape(body, TEA, 4))
    g.append(line("M-58,-80 q58,22 116,0 M-50,-136 q50,-12 100,0", 1.4))
    g.append(line("M-30,-58 q8,6 16,0 M40,-140 q6,4 12,0", 1.2))
    # الغطاء والقبّة (قبّعة ثابتة)
    lid_up = pose.g("lid_up", 0.0)                     # يرتفع الغطاء مع الغضب/المفاجأة
    g.append(f'<g transform="translate(0,{-lid_up * 26:.1f}) rotate({lid_up * 12:.1f} 0 -160)">'
             + shape("M-44,-158 Q0,-186 44,-158 Q0,-150 -44,-158Z", CREAM, 3.4)
             + shape(blob(0, -184, 11, 10, seed=7, amp=0.06), PINK, 3) + "</g>")
    # عينان غير متساويتين وفم صغير جامد
    look = pose.g("look", (0.4, 0))
    g.append(eye(-6, -116, 18, look, pose.g("lid", 0.5), pose.g("pupil", 0.3), CREAM, TEA, seed=51))
    g.append(eye(30, -122, 9, look, pose.g("lid", 0.5), 0.45, CREAM, TEA, seed=52))
    mo = pose.g("mouth", "flat")
    if mo == "o":
        g.append(shape(blob(10, -82, 7, 9, seed=3, amp=0.05), INK, 2))
    elif mo == "smile":
        g.append(line("M-4,-84 q12,8 24,0", 2.6))
    else:
        g.append(line("M-2,-84 h20", 2.6))
    g.append(f'<circle cx="-36" cy="-96" r="7" fill="{PINK}" opacity="0.55"/>')
    out.append(f'<g transform="translate(0,{dy}) rotate({tilt} {piv[0]} {piv[1]})">{"".join(g)}</g>')
    # البخار من رأس الفوهة
    tip = T((140, -206))
    out.append(steam(tip[0], tip[1], pose.g("steam", 0.25), t))
    # الذراع الأمامية
    s1 = T((54, -70))
    s, e, ang = hose(s1, T(pose.g("armR", (84, -40))), *BK["arm"], hint=(s1[0] + 40, s1[1] + 10), color=TEA, w=7, label="بخبخ/ذراع1")
    out.append(s + paw(e, ang, 10, CREAM))
    LAST["bk_handR"] = e
    if pose.g("cup", False):                           # كوب الشاي (رمزه الثابت)
        x, y = e
        out.append(shape(f"M{x-14},{y-24} L{x+14},{y-24} L{x+10},{y} L{x-10},{y}Z", CREAM, 2.6) + line(f"M{x+12},{y-18} q12,4 0,14", 2.4))
    return "".join(out)


# ------------------------------------------------------------------ شَرشور: عود ثقاب طويل، رأس وردي، شعلة ليمونية للمشاعر
SH = dict(leg=(58, 58), arm=(56, 54))


def flame(x, y, k=0.4, t=0.0):
    """شعلة الرأس: k من 0 (منطفئة تقريباً/خوف) إلى 1 (حماس شديد)."""
    if k <= 0.02:
        return line(f"M{x},{y} q6,-14 0,-26 q-6,-12 2,-22", 2.2, "#9A94A8")    # دخان رفيع
    h = 30 + 110 * k
    w = 16 + 26 * k
    fl = 4 * math.sin(t * 17) + 3 * math.sin(t * 29)
    d = (f"M{x - w},{y} C{x - w - 6},{y - h * 0.5} {x - 4 + fl},{y - h * 0.7} {x + fl},{y - h} "
         f"C{x + 6 + fl},{y - h * 0.65} {x + w + 8},{y - h * 0.45} {x + w},{y} Q{x},{y + 8} {x - w},{y}Z")
    inner = (f"M{x - w * 0.45},{y} C{x - w * 0.5},{y - h * 0.35} {x + fl * 0.5},{y - h * 0.45} {x + fl * 0.6},{y - h * 0.62} "
             f"C{x + w * 0.5},{y - h * 0.35} {x + w * 0.5},{y - h * 0.2} {x + w * 0.45},{y}Z")
    return shape(d, LIME, 3.4) + shape(inner, PINK, 0)


def draw_sharshour(pose=Pose(), t=0.0):
    SK.CONTEXT["who"] = "شرشور"
    dy, tilt = pose.g("dy", 0), pose.g("tilt", 0)
    piv = (0, -110)
    T = lambda p: body_xf(p, dy, tilt, piv)
    out = []
    hips = [(-9, -112 + dy), (9, -112 + dy)]
    ank = pose.g("ankles", [(-24, -6), (24, -6)])
    for i, (h, a) in enumerate(zip(hips, ank)):
        s, e, _ = hose(h, a, *SH["leg"], hint=(h[0] + (-60 if i == 0 else 60), h[1] + 50), color=WOOD_D, w=8,
                       label=f"شرشور/ساق{i}", min_angle=SK.KNEE_MIN)
        out.append(s + shoe(e, -1 if i == 0 else 1, 1.0, INK))
    s0 = T((-12, -230))
    s, e, ang = hose(s0, T(pose.g("armL", (-60, -150))), *SH["arm"], hint=(s0[0] - 50, s0[1] + 30), color=WOOD_D, w=7, label="شرشور/ذراع0")
    out.append(s + paw(e, ang, 9, CREAM))
    g = []
    # العود: جسم طويل نحيل بلا خصر
    g.append(shape("M-15,-112 Q-18,-200 -14,-282 L14,-282 Q18,-200 15,-112 Q0,-104 -15,-112Z", WOOD, 3.6))
    g.append(line("M-6,-130 q3,-40 0,-80 M6,-160 q-3,-30 1,-60", 1.2))
    # رأس الثقاب الوردي: الوجه عليه
    g.append(shape(blob(0, -312, 34, 42, seed=61, amp=0.06, n=11), PINK, 4))
    g.append(line("M-24,-292 q10,6 20,2 M18,-336 q4,4 10,2", 1.2))
    look = pose.g("look", (0.4, 0))
    g.append(eye(8, -318, 17, look, pose.g("lid", 0.35), pose.g("pupil", 0.26), CREAM, PINK, seed=71))
    g.append(eye(-20, -324, 6, look, 0.0, 0.5, CREAM, PINK, seed=72))
    mo = pose.g("mouth", "flat")
    if mo == "o":
        g.append(shape(blob(0, -290, 6, 8, seed=4, amp=0.05), INK, 2))
    elif mo == "grin":
        g.append(shape("M-14,-294 Q0,-280 16,-294 Q0,-288 -14,-294Z", INK, 2))
    else:
        g.append(line("M-10,-291 h18", 2.4))
    g.append(flame(0, -352, pose.g("flame", 0.4), t))
    out.append(f'<g transform="translate(0,{dy}) rotate({tilt} {piv[0]} {piv[1]})">{"".join(g)}</g>')
    s1 = T((12, -230))
    s, e, ang = hose(s1, T(pose.g("armR", (60, -150))), *SH["arm"], hint=(s1[0] + 50, s1[1] + 30), color=WOOD, w=7, label="شرشور/ذراع1")
    out.append(s + paw(e, ang, 9, CREAM))
    LAST["sh_handR"] = e
    return "".join(out)
