"""عناصر حلقة «العشّ الذي يتنفّس»: الغابة الضبابية، العشّ، الظلّ العملاق، البذرة النائمة، سيقان العشّ، النقش."""
import math, random, sys
sys.path.insert(0, "/home/user/mirai-sanad-series/art/weird-cartoon/duo")
from chars import *

W, H = 1920, 1080
GROUND = 900
SKY, SKY2 = "#16203D", "#243256"
PINE, PINE2 = "#1E2B4C", "#2A3A62"
MIST = "#8FA3C8"
SOIL, SOIL_D = "#3B2E4A", "#2A2036"
NEST, NEST_D, NEST_L = "#C99560", "#9A6B3E", "#E2B786"
SEED, SEED_D, SEED_L = "#6B4A3A", "#4A3127", "#8E6A55"
GLOW = "#FFD66B"


def place(s, x, y, k=1.0, flip=False, rot=0.0):
    return f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({-k if flip else k},{k})">{s}</g>'


def pine(x, y, h, col, seed=0):
    r = random.Random(seed)
    w = h * 0.34
    pts = []
    for i in range(4):
        yy = y - h * (i / 4)
        ww = w * (1 - i / 4.6)
        pts.append(f"M{x - ww:.0f},{yy:.0f} Q{x:.0f},{yy - h * 0.12:.0f} {x + ww:.0f},{yy:.0f} L{x + r.uniform(-6, 6):.0f},{yy - h * 0.38:.0f}Z")
    return "".join(f'<path d="{d}" fill="{col}"/>' for d in pts)


def forest(t=0.0, moon=(1560, 200)):
    r = random.Random(11)
    b = f'<rect width="{W}" height="{H}" fill="{SKY}"/>'
    b += f'<rect y="380" width="{W}" height="520" fill="{SKY2}" opacity="0.6"/>'
    for i in range(70):
        b += f'<circle cx="{r.randint(0, W)}" cy="{r.randint(0, 420)}" r="{r.choice((1.4, 2, 2.6))}" fill="{CREAM}" opacity="{r.uniform(.25, .7):.2f}"/>'
    mx, my = moon
    b += f'<circle cx="{mx}" cy="{my}" r="96" fill="{CREAM}" opacity="0.12"/>' + shape(blob(mx, my, 66, 66, seed=3, amp=.02), "#F3E6C4", 3)
    b += f'<circle cx="{mx - 18}" cy="{my + 10}" r="12" fill="#E2D2AA"/><circle cx="{mx + 20}" cy="{my - 18}" r="7" fill="#E2D2AA"/>'
    for i in range(16):
        b += pine(60 + i * 128 + r.randint(-30, 30), 760, r.randint(380, 520), PINE, i)
    b += f'<rect y="640" width="{W}" height="60" fill="{MIST}" opacity="0.10"/>'
    for i in range(11):
        b += pine(r.randint(-40, W + 40), 880, r.randint(300, 420), PINE2, 50 + i)
    b += shape(f"M0,{GROUND - 20} Q480,{GROUND - 46} 960,{GROUND - 16} T1920,{GROUND - 26} L1920,1080 L0,1080Z", SOIL, 4)
    for i in range(30):
        x = r.randint(0, W)
        b += line(f"M{x},{GROUND + r.randint(10, 160)} q8,-10 16,0", 1.6, SOIL_D)
    # ضباب منخفض
    for i in range(4):
        y = GROUND - 30 + i * 18 + 6 * math.sin(t + i)
        b += f'<ellipse cx="{(i * 520 + t * 30) % (W + 600) - 300:.0f}" cy="{y:.0f}" rx="420" ry="26" fill="{MIST}" opacity="0.13"/>'
    # يراعات
    for i in range(9):
        fx = r.randint(100, W - 100) + 20 * math.sin(t * 0.7 + i)
        fy = r.randint(420, 820) + 14 * math.cos(t + i * 2)
        b += f'<circle cx="{fx:.0f}" cy="{fy:.0f}" r="10" fill="{LIME}" opacity="0.18"/><circle cx="{fx:.0f}" cy="{fy:.0f}" r="3.4" fill="{LIME}"/>'
    return b


def nest(breath=0.0, broken=True, seed=4):
    """عشّ منسوج واسع؛ breath من 0 إلى 1 يرفع ويضخّم السطح كالصدر."""
    r = random.Random(seed)
    k = 1 + 0.07 * breath
    out = f'<g transform="scale({1 + 0.03 * breath:.3f},{k:.3f})">'
    out += shape("M-190,-10 C-200,-90 -120,-130 0,-128 C120,-130 200,-90 190,-10 C150,14 -150,14 -190,-10Z", NEST, 4.2)
    out += shape("M-150,-98 C-80,-120 80,-120 150,-98 C90,-84 -90,-84 -150,-98Z", NEST_D, 3)
    for i in range(26):
        x0 = r.uniform(-180, 150)
        y0 = r.uniform(-100, -10)
        out += line(f"M{x0:.0f},{y0:.0f} q{r.uniform(20, 40):.0f},{r.uniform(-14, 14):.0f} {r.uniform(40, 80):.0f},{r.uniform(-6, 6):.0f}", 2.4, NEST_D)
    for i in range(10):
        x0 = r.uniform(-170, 150)
        out += line(f"M{x0:.0f},{r.uniform(-90, -30):.0f} q20,-8 44,2", 1.6, NEST_L)
    if broken:   # أعواد مكسورة ناتئة
        for (x, y, a) in ((-170, -80, -150), (150, -110, -40), (60, -126, -70), (-80, -124, -110)):
            q = (x + 40 * math.cos(math.radians(a)), y + 40 * math.sin(math.radians(a)))
            out += line(f"M{x},{y} L{q[0]:.0f},{q[1]:.0f}", 7 + 5, INK) + line(f"M{x},{y} L{q[0]:.0f},{q[1]:.0f}", 7, NEST)
    out += "</g>"
    return out


def giant_shadow(breath=0.0, stretch=1.0):
    """ظلّ لا يطابق العشّ: بذرة ضخمة بنتوءات كأرجل."""
    k = 1 + 0.08 * breath
    d = blob(0, 0, 520 * stretch * k, 70 * k, seed=9, amp=0.12, n=13)
    out = f'<path d="{d}" fill="#0C1226" opacity="0.72"/>'
    for i, x in enumerate((-380, -220, 200, 360)):
        out += f'<path d="M{x},{20} q{20 if x > 0 else -20},40 {60 if x > 0 else -60},50" fill="none" stroke="#0C1226" stroke-width="18" stroke-linecap="round" opacity="0.72"/>'
    return out


def footprints(pts, k=1.0, col=CREAM):
    """آثار أقدام صغيرة ثلاثية الأصابع (لا أحد يملكها)."""
    out = ""
    n = int(len(pts) * k)
    for i, (x, y, a) in enumerate(pts[:n]):
        g = (f'<ellipse cx="0" cy="0" rx="9" ry="6" fill="{col}" opacity="0.55"/>'
             + "".join(f'<circle cx="{10 + 3 * abs(j)}" cy="{j * 6}" r="3" fill="{col}" opacity="0.55"/>' for j in (-1, 0, 1)))
        out += f'<g transform="translate({x:.0f},{y:.0f}) rotate({a:.0f})">{g}</g>'
    return out


def seed_creature(wake=0.0, t=0.0):
    """البذرة العملاقة: حبّة دوّار الشمس (سوداء بخطوط بيضاء) نائمة تحت العشّ.
    wake من 0 (نائمة: شقّ مغلق) إلى 1 (القشرة تنشقّ وتظهر عين متوهّجة)."""
    SB, SB2, ST = "#2A2630", "#3C3644", "#EDE6D6"
    out = ""
    if wake > 0.3:
        out += f'<ellipse cx="0" cy="-150" rx="{420 + 60 * wake:.0f}" ry="{200 + 40 * wake:.0f}" fill="{GLOW}" opacity="{0.10 * wake:.2f}"/>'
    # جذور رفيعة تصعد من البذرة نحو العشّ (هي سيقانه لاحقاً)
    for i, x in enumerate((-120, -40, 50, 130)):
        w = 10 * math.sin(t * 2 + i)
        d = f"M{x * 0.8:.0f},-290 C{x + w:.0f},-360 {x * 1.2 - w:.0f},-420 {x * 1.3:.0f},-470"
        out += line(d, 5 + 4, INK) + line(d, 5, SEED_L)
    # القشرة: قطرة أفقية (الطرف المستدير يساراً، المدبّب يميناً)
    shell = "M-360,-150 C-360,-260 -220,-300 -40,-290 C120,-282 260,-220 380,-150 C260,-80 120,-18 -40,-10 C-220,0 -360,-40 -360,-150Z"
    out += shape(shell, SB, 5)
    # الخطوط البيضاء الطولية المميّزة لبذرة دوّار الشمس
    for k in (-0.62, -0.3, 0.0, 0.3, 0.62):
        y0 = -150 + k * 130
        out += (f'<path d="M-330,{-150 + k * 100:.0f} C-200,{y0 - 10:.0f} 120,{y0 + k * 20:.0f} 360,-150" fill="none" '
                f'stroke="{ST}" stroke-width="{16 - abs(k) * 10:.0f}" stroke-linecap="round" opacity="0.92"/>')
    out += f'<path d="M-300,-240 C-160,-282 60,-280 200,-230" fill="none" stroke="{SB2}" stroke-width="10" stroke-linecap="round"/>'
    out += f'<path d="M-30,-280 q20,4 40,0" fill="none" stroke="{CREAM}" stroke-width="6" stroke-linecap="round" opacity="0.6"/>'
    # الجذير الأخضر يخرج من الطرف المدبّب ويتلوّى
    out += stroke2(f"M372,-152 C420,-170 {440 + 10 * math.sin(t * 3):.0f},-230 {420 + 16 * math.sin(t * 3):.0f},-280", 12, "#8FBF6A")
    out += leaf((420 + 16 * math.sin(t * 3), -280), -60, 30)
    # العين: شقّ في القشرة ينفتح
    cx, cy = -60, -150
    if wake < 0.05:
        out += line(f"M{cx - 80},{cy} Q{cx},{cy + 26} {cx + 80},{cy}", 7, INK)
        out += line(f"M{cx - 80},{cy} Q{cx},{cy + 26} {cx + 80},{cy}", 3, "#5A5262")
    else:
        h = 56 * (0.2 + 0.8 * wake)
        crack = (f"M{cx - 104},{cy} L{cx - 80},{cy - h * 0.6:.0f} L{cx - 50},{cy - h * 0.8:.0f} L{cx - 10},{cy - h:.0f} L{cx + 30},{cy - h * 0.85:.0f} "
                 f"L{cx + 70},{cy - h * 0.55:.0f} L{cx + 104},{cy} L{cx + 70},{cy + h * 0.55:.0f} L{cx + 30},{cy + h * 0.85:.0f} L{cx - 10},{cy + h:.0f} "
                 f"L{cx - 50},{cy + h * 0.8:.0f} L{cx - 80},{cy + h * 0.6:.0f}Z")
        out += shape(crack, INK, 0)
        out += shape(blob(cx, cy, 86, h * 0.82, seed=2, amp=0.03, n=11), GLOW, 3)
        out += f'<ellipse cx="{cx + 12 * math.sin(t):.0f}" cy="{cy + 4}" rx="15" ry="{h * 0.62:.0f}" fill="{INK}"/>'
        out += f'<circle cx="{cx - 4 + 12 * math.sin(t):.0f}" cy="{cy - h * 0.3:.0f}" r="5" fill="{CREAM}"/>'
        for (x, y) in ((cx - 116, cy - 30), (cx + 112, cy + 26), (cx - 20, cy - h - 20)):
            out += line(f"M{x},{y} l{-14 if x < cx else 14},-10", 3, GLOW)
    return out


ROOT, ROOT_D = "#EADCBC", "#B8A57E"


def weird_roots(grow=0.3, t=0.0, n=7):
    """جذور غريبة تنمو وتُنبت: تتلوّى كالأفاعي، أطرافها أيادٍ صغيرة وحلزونات وعيون وبُصيلات،
    وتنبت على طولها براعم خضراء. grow من 0 (قصيرة) إلى 1 (طويلة ممتدّة)."""
    out = ""
    for r in range(n):
        side = (r - (n - 1) / 2) / ((n - 1) / 2)            # -1..1
        L = (90 + 520 * grow) * (0.75 + 0.25 * math.cos(r * 2.1))
        steps = 40
        pts = []
        for k in range(steps + 1):
            u = k / steps
            ang = math.radians(90 - side * (30 + 50 * u))       # تتّجه للأسفل ثم تنفرش جانباً
            wig = 26 * math.sin(u * 7 + t * 2.2 + r * 1.3) * u
            x = side * 40 + math.cos(ang) * L * u + wig * math.sin(ang)
            y = math.sin(ang) * L * u * 0.8 + wig * 0.3 * math.cos(ang) + 10
            pts.append((x, y))
        d = "M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in pts)
        w = 22 - r % 3 * 3
        out += line(d, w + 5, INK) + line(d, w, ROOT)
        out += line(d, 1.2, ROOT_D)
        # براعم خضراء تنبت على طول الجذر كلما نما
        for j, u in enumerate((0.35, 0.55, 0.75)):
            if grow > u * 0.9:
                k = int(u * steps)
                x, y = pts[k]
                g = min(1.0, (grow - u * 0.9) * 4)
                s_ = 1 if j % 2 else -1
                out += leaf((x, y), -90 + s_ * 40 + 8 * math.sin(t * 3 + j), 46 * g)
        # الطرف الغريب
        tx, ty = pts[-1]
        px, py = pts[-3]
        a = math.degrees(math.atan2(ty - py, tx - px))
        kind = r % 4
        if kind == 0:      # يد صغيرة بثلاثة أصابع تقبض على التراب
            for da in (-40, 0, 40):
                aa = math.radians(a + da + 10 * math.sin(t * 4 + r))
                q = (tx + math.cos(aa) * 34, ty + math.sin(aa) * 34)
                out += line(f"M{tx:.0f},{ty:.0f} L{q[0]:.0f},{q[1]:.0f}", 12 + 5, INK) + line(f"M{tx:.0f},{ty:.0f} L{q[0]:.0f},{q[1]:.0f}", 12, ROOT)
        elif kind == 1:    # حلزون ملتفّ
            sp = ""
            for k in range(30):
                th = k / 30 * 4 * math.pi + math.radians(a)
                rr = 36 * (1 - k / 30)
                sp += f"{'M' if k == 0 else 'L'}{tx + rr * math.cos(th):.0f},{ty + rr * math.sin(th):.0f} "
            out += line(sp, 10 + 5, INK) + line(sp, 10, ROOT)
        elif kind == 2:    # عين صغيرة ترمش
            blink = 0.9 if (t * 0.7 + r) % 3 < 0.15 else 0.0
            out += eye(tx, ty, 26, (math.cos(math.radians(a)), 0.2), blink, 0.4, CREAM, ROOT, seed=r)
        else:              # بُصيلة صغيرة متوهّجة (بصلة رضيعة)
            g = (f'<circle cx="0" cy="0" r="22" fill="{GLOW}" opacity="0.25"/>'
                 + shape("M0,-22 C8,-14 16,-10 16,2 C16,14 -16,14 -16,2 C-16,-10 -8,-14 0,-22Z", "#D99A4E", 3)
                 + line("M-6,-8 q2,8 0,16 M6,-8 q-2,8 0,16", 1.2, "#8E5A2A"))
            out += f'<g transform="translate({tx:.0f},{ty:.0f}) scale(1.7)">{g}</g>'
    return out


def onion_creature(wake=0.0, t=0.0, roots=0.3):
    """البذرة العملاقة بشكل بصلة ذهبية: رأس مدبّب تخرج منه أوراق خضراء تصعد إلى العشّ، وجذور شعرية في الأسفل.
    wake من 0 (نائمة) إلى 1 (القشرة تنشقّ عن عين متوهّجة)."""
    SK1, SK2, SKD, SKL = "#D99A4E", "#C07F38", "#8E5A2A", "#F0C383"
    FLESH = "#F4E9D2"
    out = ""
    if wake > 0.3:
        out += f'<ellipse cx="0" cy="-190" rx="{330 + 50 * wake:.0f}" ry="{260 + 40 * wake:.0f}" fill="{GLOW}" opacity="{0.10 * wake:.2f}"/>'
    # الأوراق الخضراء الأنبوبية تصعد من الرأس نحو العشّ (هي سيقانه لاحقاً)
    for i, (x, a) in enumerate(((-26, -30), (-8, -10), (10, 12), (28, 32))):
        w = 10 * math.sin(t * 2 + i)
        d = f"M{x * 0.4:.0f},-430 C{x + w:.0f},-470 {x * 2 + a - w:.0f},-520 {x * 3 + a:.0f},-570"
        out += line(d, 9 + 5, INK) + line(d, 9, "#7FC46A")
    out += weird_roots(roots, t)
    out += shape("M-90,0 Q0,30 90,0 Q0,18 -90,0Z", SKD, 3)
    # البصلة: كمثرى مقلوبة بعنق مدبّب
    bulb = "M0,-430 C30,-400 40,-360 90,-320 C220,-260 270,-150 230,-60 C190,20 -190,20 -230,-60 C-270,-150 -220,-260 -90,-320 C-40,-360 -30,-400 0,-430Z"
    out += shape(bulb, SK1, 5)
    # خطوط القشرة الطولية
    for k in (-0.75, -0.45, -0.15, 0.15, 0.45, 0.75):
        out += line(f"M{k * 30:.0f},-410 C{k * 150:.0f},-330 {k * 300:.0f},-180 {k * 200:.0f},6", 2.4 if abs(k) < 0.6 else 1.8, SKD)
    out += shape("M-150,-260 C-210,-200 -220,-120 -190,-60 C-170,-130 -150,-200 -100,-280Z", SKL, 0)
    out += shape("M120,-270 C190,-220 230,-140 210,-60 C200,-130 170,-200 110,-250Z", SK2, 0)
    # قشرة جافة متقشّرة عند العنق
    out += shape("M-20,-428 L-44,-470 L-8,-440 L4,-480 L14,-434Z", SKL, 2.4)
    # العين: شقّ في القشرة ينفتح فيظهر لحم البصلة الأبيض ثم العين
    cx, cy = 0, -170
    if wake < 0.05:
        out += line(f"M{cx - 80},{cy} Q{cx},{cy + 26} {cx + 80},{cy}", 7, INK)
    else:
        h = 60 * (0.2 + 0.8 * wake)
        peel = (f"M{cx - 120},{cy} C{cx - 100},{cy - h * 1.2:.0f} {cx + 100},{cy - h * 1.2:.0f} {cx + 120},{cy} "
                f"C{cx + 100},{cy + h * 1.2:.0f} {cx - 100},{cy + h * 1.2:.0f} {cx - 120},{cy}Z")
        out += shape(peel, FLESH, 3.4)
        out += line(f"M{cx - 104},{cy - 6} C{cx - 80},{cy - h:.0f} {cx + 80},{cy - h:.0f} {cx + 104},{cy - 6}", 1.6, "#D8CBB0")
        out += shape(blob(cx, cy, 80, h * 0.8, seed=2, amp=0.03, n=11), GLOW, 3)
        out += f'<ellipse cx="{cx + 12 * math.sin(t):.0f}" cy="{cy + 4}" rx="15" ry="{h * 0.6:.0f}" fill="{INK}"/>'
        out += f'<circle cx="{cx - 4 + 12 * math.sin(t):.0f}" cy="{cy - h * 0.3:.0f}" r="5" fill="{CREAM}"/>'
        for (x, y, dx) in ((cx - 130, cy - 40, -14), (cx + 130, cy - 40, 14), (cx - 120, cy + 40, -14)):   # قشور مرفوعة
            out += shape(f"M{x},{y} l{dx * 2},-18 l{dx},22Z", SKL, 2.4)
    return out


def nest_legs(h=1.0, t=0.0, phase=0.0):
    """سيقان رفيعة جداً يقف عليها العشّ (h ارتفاع 0..1)."""
    out = ""
    L = 380 * h
    for i, x in enumerate((-120, -40, 50, 130)):
        sw = 30 * math.sin(t * 6 + i * 1.7 + phase)
        knee = (x * 1.3 + sw * 0.5, -L * 0.55)
        foot = (x * 1.5 + sw, 0)
        d = f"M{x},{-L} Q{knee[0]:.0f},{knee[1] - 60:.0f} {knee[0]:.0f},{knee[1]:.0f} L{foot[0]:.0f},{foot[1]:.0f}"
        out += line(d, 7 + 5, INK) + line(d, 7, "#7FC46A")      # سيقان العشّ = أوراق البصلة الخضراء
        out += shape(blob(foot[0], -4, 12, 6, seed=i, amp=.04), "#5E9E4C", 2.4)
    return out, L


def carving(k=1.0, tomorrow=1.0):
    """نقش على جذع: رصّوص بخطوط محفورة، وتحته شمس تُشرق فوق عشّ بسيقان (= الغد)."""
    C = "#5A3A28"
    out = shape("M-190,330 C-196,0 -178,-400 -172,-640 L172,-640 C178,-400 196,0 190,330 Z", "#8A5E40", 5)
    for (x, s) in ((-190, -1), (190, 1)):        # جذور
        out += shape(f"M{x},{250} C{x + s * 40},{290} {x + s * 90},{316} {x + s * 130},{334} L{x - s * 30},{334}Z", "#8A5E40", 4)
    for i in range(8):
        out += line(f"M{-150 + i * 43},-640 q{(-1) ** i * 8},480 0,960", 1.6, "#6E4A32")
    out += shape(blob(0, -60, 130, 230, seed=32, amp=0.06, n=12), "#B98A62", 3)
    g = ""
    # رصّوص محفوراً بخطوط مبسّطة
    g += f'<circle cx="0" cy="-140" r="62" fill="none" stroke="{C}" stroke-width="7"/>'
    g += f'<circle cx="-14" cy="-152" r="24" fill="none" stroke="{C}" stroke-width="5"/><circle cx="-10" cy="-150" r="6" fill="{C}"/>'
    g += f'<circle cx="34" cy="-162" r="13" fill="none" stroke="{C}" stroke-width="4"/>'
    g += f'<path d="M14,-130 C40,-150 92,-140 104,-112 C80,-110 50,-112 18,-112" fill="none" stroke="{C}" stroke-width="6"/>'
    g += f'<path d="M0,-202 C10,-240 40,-250 30,-262" fill="none" stroke="{C}" stroke-width="7" stroke-linecap="round"/>'
    g += f'<path d="M-48,-94 Q0,-70 48,-94" fill="none" stroke="{C}" stroke-width="6"/>'
    g += f'<path d="M-16,-78 L-22,-40 M18,-78 L24,-40 M62,-110 L96,-190" fill="none" stroke="{C}" stroke-width="5" stroke-linecap="round"/>'
    out += f'<g opacity="{k:.2f}">{g}</g>'
    g = ""
    # «الغد»: شمس نصف مشرقة فوق خطّ أفق + عشّ بسيقان
    g += f'<path d="M-90,90 H90" stroke="{C}" stroke-width="5"/>'
    g += f'<path d="M-40,90 A40,40 0 0,1 40,90" fill="none" stroke="{C}" stroke-width="6"/>'
    for a in (-150, -120, -90, -60, -30):
        ra = math.radians(a)
        g += f'<path d="M{54 * math.cos(ra):.0f},{90 + 54 * math.sin(ra):.0f} L{74 * math.cos(ra):.0f},{90 + 74 * math.sin(ra):.0f}" stroke="{C}" stroke-width="4" stroke-linecap="round"/>'
    g += f'<path d="M-50,150 Q0,180 50,150 Z M-34,166 L-44,220 M-10,172 L-12,220 M12,172 L14,220 M34,166 L44,220" fill="none" stroke="{C}" stroke-width="5" stroke-linecap="round"/>'
    out += f'<g opacity="{tomorrow:.2f}">{g}</g>'
    return out
