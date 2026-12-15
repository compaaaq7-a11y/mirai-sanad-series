"""عناصر حلقة «آخر غصن»: غابة شتوية ثلجية، المصيدة الحديدية والحبّة الحمراء، الحجر، تجويف الشجرة،
القبر الصغير، والغصن الأخضر الذي يخرج بورقتَي غُصين وطرف الوشاح الأصفر."""
import math, random, sys
sys.path.insert(0, "/home/user/mirai-sanad-series/art/weird-cartoon/duo")
from chars import *
import importlib.util as _iu
_sp = _iu.spec_from_file_location("dhikra_el", "/home/user/mirai-sanad-series/art/weird-cartoon/dhikra/elements.py")
_dk = _iu.module_from_spec(_sp); _sp.loader.exec_module(_dk)
place = _dk.place

W, H = 1920, 1080
GROUND = 900
# شتاء رمادي أزرق باهت (مختلف عن كل الحلقات السابقة)
SKY1, SKY2 = "#AEB8C8", "#DCE2EA"
DUSK1, DUSK2 = "#3A3552", "#7A6A88"
SNOW, SNOW_D, SNOW_S = "#F3F5F8", "#C9D2DE", "#A9B5C6"
BARK, BARK_D = "#3E3640", "#2A242C"
STEEL, STEEL_D, STEEL_L = "#7E8794", "#545B66", "#B5BCC6"
BERRY, BERRY_D = "#E0303A", "#9E1C28"
INKC = "#C8102E"                    # الدم الأحمر (طلب المستخدم لهذه الحلقة)
SOIL = "#6B4A3A"


def ink_drip(x, y, ln=40, w=8, t=0.0):
    d = ln * (0.8 + 0.2 * math.sin(t * 2))
    return (shape(blob(x, y, w * 1.6, w * 0.9, seed=int(x), amp=.2, n=9), INKC, 0)
            + f'<path d="M{x - w / 2:.0f},{y} q{w / 2:.0f},{d:.0f} {w:.0f},0Z" fill="{INKC}"/>'
            + f'<circle cx="{x:.0f}" cy="{y + d + w * 0.6:.0f}" r="{w * 0.55:.1f}" fill="{INKC}"/>')


def bare_tree(x, y, h, w, seed, col=BARK, snow=True):
    r = random.Random(seed)
    b = f'<path d="M{x - w / 2},{y} C{x - w / 2 + r.uniform(-6, 6)},{y - h * .5} {x - w * .3},{y - h * .8} {x - w * .2},{y - h} L{x + w * .2},{y - h} C{x + w * .3},{y - h * .8} {x + w / 2},{y - h * .5} {x + w / 2},{y}Z" fill="{col}"/>'
    for i in range(5):                                    # أغصان عارية
        yy = y - h * r.uniform(0.35, 0.95)
        sx = r.choice((-1, 1))
        ln = w * r.uniform(1.2, 2.6)
        d = f"M{x},{yy:.0f} q{sx * ln * 0.5:.0f},{-ln * 0.3:.0f} {sx * ln:.0f},{-ln * 0.6:.0f}"
        b += line(d, max(3, w * 0.12), col)
        if snow:
            b += line(f"M{x + sx * ln * 0.4:.0f},{yy - ln * 0.22:.0f} q{sx * ln * 0.2:.0f},-6 {sx * ln * 0.5:.0f},{-ln * 0.2:.0f}", max(2, w * 0.06), SNOW)
    return b


def flakes(t, n=90, seed=1, op=0.9, wind=40):
    r = random.Random(seed)
    b = ""
    for i in range(n):
        x0, sp, sz = r.uniform(0, W), r.uniform(40, 110), r.choice((2.4, 3.4, 4.6))
        y = (r.uniform(0, H) + t * sp) % (H + 40) - 20
        x = (x0 + t * wind * (sz / 3) + 18 * math.sin(t * 1.3 + i)) % W
        b += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{sz}" fill="#FFFFFF" opacity="{op * r.uniform(.5, 1):.2f}"/>'
    return b


def winter_forest(t=0.0, dusk=0.0, morning=0.0, snow=1.0, seed=5):
    """غابة شتوية: سماء رمادية، جذوع عارية بعيدة وقريبة، أرض ثلجية بانجرافات."""
    r = random.Random(seed)
    b = (f'<defs><linearGradient id="ws{seed}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{SKY1}"/>'
         f'<stop offset="1" stop-color="{SKY2}"/></linearGradient></defs><rect width="{W}" height="{H}" fill="url(#ws{seed})"/>')
    if morning:
        b += f'<rect width="{W}" height="{H}" fill="#FFE2B8" opacity="{0.35 * morning:.2f}"/>'
        b += f'<circle cx="1500" cy="260" r="{120:.0f}" fill="#FFF1D6" opacity="{0.6 * morning:.2f}"/>'
    for i in range(18):                                   # جذوع بعيدة باهتة
        b += bare_tree(r.randint(0, W), GROUND - 60, r.randint(600, 900), r.randint(26, 50), seed + i, "#8A93A6", snow=False)
    b += f'<rect y="{GROUND - 200}" width="{W}" height="200" fill="{SKY2}" opacity="0.45"/>'
    for i, x in enumerate((90, 420, 1560, 1840)):         # جذوع قريبة داكنة
        b += bare_tree(x + r.randint(-30, 30), GROUND + 20, 1100, r.randint(80, 120), seed + 40 + i)
    b += f'<path d="M0,{GROUND - 30} Q300,{GROUND - 70} 640,{GROUND - 26} T1300,{GROUND - 34} T{W},{GROUND - 40} V{H} H0Z" fill="{SNOW}" stroke="{INK}" stroke-width="4"/>'
    for i in range(14):
        x, y = r.randint(0, W), r.randint(GROUND + 10, H - 30)
        b += line(f"M{x},{y} q{r.randint(30, 70)},-10 {r.randint(80, 140)},0", 3, SNOW_D)
    if dusk:
        b += f'<rect width="{W}" height="{H}" fill="{DUSK1}" opacity="{0.55 * dusk:.2f}"/>'
    if snow:
        b += flakes(t, 90, seed, 0.85 * snow)
    return b


def footprints(x0, x1, y, n=10, op=0.6):
    b = ""
    for i in range(n):
        x = x0 + (x1 - x0) * i / max(1, n - 1)
        b += f'<ellipse cx="{x:.0f}" cy="{y + (6 if i % 2 else -4)}" rx="12" ry="5" fill="{SNOW_S}" opacity="{op}"/>'
    return b


def berry(x, y, r=18, half=None, glow=0.0):
    """الحبّة الحمراء الوحيدة؛ half = "L"/"R" نصفها."""
    b = ""
    if glow:
        b += f'<circle cx="{x}" cy="{y}" r="{r * 2.6:.0f}" fill="{BERRY}" opacity="{0.18 * glow:.2f}"/>'
    if half is None:
        b += shape(blob(x, y, r, r, seed=9, amp=0.04, n=10), BERRY, 3)
        b += f'<circle cx="{x - r * 0.35:.1f}" cy="{y - r * 0.35:.1f}" r="{r * 0.22:.1f}" fill="#FFD6D6" opacity="0.8"/>'
        b += line(f"M{x},{y - r} q4,-12 12,-16", 3, "#4E6B3A")
    else:
        s = -1 if half == "L" else 1
        b += shape(f"M{x},{y - r} A{r},{r} 0 0 {1 if s > 0 else 0} {x},{y + r}Z", BERRY, 3)
        b += shape(f"M{x + s * 2},{y - r * 0.7} Q{x + s * r * 0.4},{y} {x + s * 2},{y + r * 0.7}Z", "#F5A0A8", 0)
    return b


def jaw(side, k):
    """فكّ المصيدة: نصف دائرة بأسنان؛ k=0 مفتوح ممدود على الأرض، k=1 مغلق قائم."""
    s = -1 if side == "L" else 1
    R = 64
    pts = []
    for i in range(13):
        a = math.pi / 2 + s * math.pi * i / 12            # من الأسفل صعوداً حول المركز (0,-R)
        pts.append((R * math.cos(a) * -1 * 0 + s * R * math.sin(math.pi * i / 12), -R + R * math.cos(math.pi * i / 12)))
    outer = " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    inner = " L".join(f"{x * 0.78:.1f},{-R + (y + R) * 0.78:.1f}" for x, y in reversed(pts))
    g = shape(f"M{outer} L{inner}Z", STEEL, 3.4)
    for i in range(1, 12, 2):                             # أسنان للداخل
        x, y = pts[i]
        xi, yi = x * 0.78, -R + (y + R) * 0.78
        xm, ym = x * 0.55, -R + (y + R) * 0.55
        g += shape(f"M{xi + 4 * math.cos(i):.1f},{yi:.1f} L{xm:.1f},{ym:.1f} L{xi - 6:.1f},{yi + 4:.1f}Z", STEEL_L, 2)
    ang = -s * 90 * (1 - k)
    return f'<g transform="scale(1,{1 - 0.75 * (1 - k):.3f}) rotate({ang:.1f})">{g}</g>'


def trap(k=0.0, x=0, y=0, sc=1.0, bait=True, t=0.0, bars=True):
    """المصيدة الحديدية: صفيحة وفكّان وسلسلة ووتد، وفوقها قفص قضبان صغير فيه الحبّة الحمراء."""
    b = ""
    if bars:                                               # القفص عالياً فوق المصيدة على عمود جانبي، والحبّة داخله
        b += line("M70,-6 V-450 H0 V-420", 8, STEEL_D)
        if bait:
            b += line("M0,-560 v30", 2.4, STEEL_D) + berry(0, -505, 20, glow=0.6 + 0.4 * math.sin(t * 3))
        for i in range(6):
            b += line(f"M{-60 + i * 24},-420 V-570", 5, STEEL_D)
        b += line("M-66,-420 H66 M-66,-570 H66", 7, STEEL_D)
    b += shape("M-40,-6 h80 v10 h-80Z", STEEL_D, 3)                 # الصفيحة
    b += jaw("L", k) + jaw("R", k)
    for i in range(5):                                      # سلسلة إلى وتد
        b += f'<ellipse cx="{58 + i * 16}" cy="2" rx="9" ry="5" fill="none" stroke="{STEEL_D}" stroke-width="4"/>'
    b += shape("M136,-14 h10 l-2,24 h-6Z", STEEL_D, 2)
    return place(b, x, y, sc)


def sharp_stone(x, y, rot=0.0, k=1.0):
    """حجر صوّان كبير بحافّة حادّة لامعة — واضح في اليد."""
    b = shape("M-44,16 L-30,-30 L-4,-50 L18,-40 L52,-12 L34,18Z", "#7C7886", 3.6)
    b += shape("M-30,-30 L-4,-50 L18,-40 L-6,-30Z", "#A9A5B4", 0)
    b += line("M18,-40 L52,-12", 4, "#F2F4F8") + line("M-20,-6 L12,4 M-8,-20 L20,-14", 1.6, "#55515F")
    return place(b, x, y, k, rot=rot)


def sled(x, y, k=1.0, tilt=0.0):
    """زلّاجة خشبية صغيرة: ألواح فوق مزلجين مقوّسين، وحبل من مقدّمتها."""
    b = shape("M-150,0 L140,0 Q178,0 182,-34 L170,-36 Q166,-12 140,-12 L-150,-12Z", "#5A3E2E", 3)
    for xx in (-120, -40, 40, 120):
        b += shape(f"M{xx - 8},-12 h16 v-22 h-16Z", "#5A3E2E", 2.4)
    b += shape("M-160,-34 L150,-34 Q162,-34 162,-46 L162,-54 L-160,-54Z", "#A8774E", 3.4)
    b += line("M-140,-44 H140", 1.4, "#7A5236")
    return place(b, x, y, k, rot=tilt)


def hollow_tree(x=1200, y=GROUND, night=0.0):
    """جذع عملاق بتجويف يحمي من الريح."""
    b = shape("M-300,40 C-280,-300 -220,-700 -200,-1200 L200,-1200 C220,-700 280,-300 300,40Z", BARK, 5)
    b += line("M-200,-300 q-20,-200 10,-500 M150,-200 q20,-250 -10,-560", 3, BARK_D)
    b += shape("M-150,10 C-170,-150 -110,-330 0,-340 C110,-330 170,-150 150,10Z", "#17121A", 4)
    b += shape("M-310,30 Q-150,-30 0,10 Q150,-30 310,30 L310,60 L-310,60Z", SNOW, 4)
    b += shape("M-210,-1100 q60,-30 120,-6", SNOW, 3)
    return place(b, x, y)


def mound(x, y, k=1.0, dug=1.0):
    """القبر الصغير: تراب داكن فوقه ثلج قليل."""
    b = shape(f"M-120,0 Q-90,{-70 * k:.0f} 0,{-80 * k:.0f} Q90,{-70 * k:.0f} 120,0Z", SOIL, 4)
    b += shape(f"M-70,{-56 * k:.0f} q30,-16 60,-12 q-30,8 -60,12Z", "#8A6A54", 0)
    for i in range(7):
        b += f'<circle cx="{-90 + i * 30}" cy="{-12 - (i % 3) * 8}" r="4" fill="#4A3226"/>'
    return place(b, x, y)


def sprout(k, x, y, t=0.0, leaves=True):
    """الغصن الأخضر: يخرج بورقتَي غُصين وطرف الوشاح الأصفر مربوط حوله."""
    if k <= 0:
        return ""
    h = 150 * min(1.0, k)
    sway = 3 * math.sin(t * 2)
    b = shape(f"M-6,0 C-8,{-h * 0.5:.0f} {-4 + sway:.0f},{-h * 0.8:.0f} {sway:.0f},{-h:.0f} L{8 + sway:.0f},{-h:.0f} C8,{-h * 0.7:.0f} 8,{-h * 0.4:.0f} 6,0Z", "#6FAE5A", 3.4)
    if k > 0.5 and leaves:
        lk = min(1.0, (k - 0.5) * 2)
        b += leaf((sway, -h + 6), -150 + 10 * math.sin(t * 2.5), 46 * lk)
        b += leaf((4 + sway, -h + 2), -40 - 10 * math.sin(t * 2.5), 42 * lk)
    if k > 0.3:                                             # طرف الوشاح
        b += shape(f"M-10,{-h * 0.45:.0f} h22 v14 h-22Z", SCARF, 2.6)
        b += shape(f"M10,{-h * 0.45 + 4:.0f} C34,{-h * 0.45 + 10 + 6 * math.sin(t * 3):.0f} 50,{-h * 0.45 + 30:.0f} 58,{-h * 0.45 + 46:.0f} L46,{-h * 0.45 + 50:.0f} C38,{-h * 0.45 + 32:.0f} 24,{-h * 0.45 + 22:.0f} 10,{-h * 0.45 + 16:.0f}Z", SCARF, 2.6)
    # تشقّق الأرض
    b += line("M-40,4 l14,-8 l10,6 l12,-10 l14,8 l12,-6", 3, SOIL)
    return place(b, x, y)


def hollow_inside(t=0.0, morning=0.0):
    """داخل تجويف الشجرة: جدران لحاء دافئة، وفتحة على اليمين تطلّ على الثلج."""
    b = f'<rect width="{W}" height="{H}" fill="#2A1E1C"/>'
    b += f'<ellipse cx="960" cy="560" rx="1100" ry="760" fill="#4A3430"/>'
    r = random.Random(3)
    for i in range(26):                                   # ألياف اللحاء
        x = r.randint(0, W)
        b += line(f"M{x},0 q{r.randint(-40, 40)},540 {r.randint(-20, 20)},{H}", r.choice((2, 3)), "#3A2824")
    # الفتحة
    sky = "#FFE8C8" if morning else "#2C3150"
    b += shape("M1440,920 C1430,700 1500,420 1640,400 C1780,420 1840,700 1830,920Z", sky, 6)
    if morning:
        b += f'<path d="M1440,920 C1430,700 1500,420 1640,400 C1780,420 1840,700 1830,920Z" fill="#FFFFFF" opacity="{0.25 * morning:.2f}"/>'
        b += f'<path d="M1450,900 L900,1080 L1900,1080 L1830,900Z" fill="#FFF1D6" opacity="{0.18 * morning:.2f}"/>'
    else:
        for i in range(14):
            x = 1480 + (i * 37 + t * 30) % 320
            y = 420 + (i * 71 + t * 60) % 480
            b += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="3" fill="#FFFFFF" opacity="0.7"/>'
    b += shape("M1450,920 Q1640,880 1830,920 L1830,940 L1450,940Z", SNOW, 3)
    b += f'<rect y="{GROUND}" width="{W}" height="{H - GROUND}" fill="#3A2A24"/>' + line(f"M0,{GROUND} H{W}", 4)
    for i in range(30):                                   # قشّ وأوراق جافّة
        x, y = r.randint(200, 1400), r.randint(GROUND + 10, H - 20)
        b += line(f"M{x},{y} l{r.randint(14, 30)},{r.randint(-8, 8)}", 3, "#8A6A44")
    return b


def boot_piece(x, y, k=0.85):
    """ما بقي في المصيدة: طرف الساق مع الحذاء الأخضر المنقّط."""
    b = line("M0,-40 L4,-70", 10 + OUT, INK) + line("M0,-40 L4,-70", 10, TWIG)
    b += shape("M-4,-74 l4,-8 l4,6 l4,-6 l2,8Z", TWIG_L, 2)
    b += boot((0, 0), 1, BOOT_G, dots=True)
    return place(b, x, y, k)
