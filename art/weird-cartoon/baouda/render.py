"""«ماذا لو شربت البعوضة الماء بدل الدم؟» — رصّوص وغُصين و«طنّانة» (~95 ث، 16:9، صامتة + 4 بطاقات).
python3 render.py --still 1,9,30   |  --frames A B  |  --check  |  --events"""
import math, os, sys, json, subprocess, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mosquito import *

FPS, DUR = 30, 95.0
W, H = 1920, 1080
S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/baouda"
GY = 900                       # خطّ الأرض
MK = 0.55                      # مقياس طنّانة في العالم
SLEEP_X = 600                  # موضع رصّوص النائم
TW_X = 900                     # موضع غُصين ليلاً
def _foot_pos():
    draw_bird(sleep_pose(0.0), 0.0)
    fx, fy = LAST["bird_foot1"]
    return (SLEEP_X + fx + 22, GY + fy - 6)


def _drop_pos():
    draw_twig(Pose(dict(armL=(-90, -186), armR=(60, -170), bag=False)), 0.0)
    hx, hy = LAST["twig_handL"]
    return (TW_X + hx * 0.85 - 26, GY + hy * 0.85 - 16)


DROP = _drop_pos()             # قطرة الماء على ورقة غُصين
FLOWER = (1180, GY)
DEW = (1180 + 20, GY - 236)
CUP = (250, GY)
CUP_RIM = (250, GY - 128)
POND = (1480, 2760)            # حافّتا البركة
WL = GY - 14                   # سطح الماء
PAD1, PAD2 = (1820, WL), (2420, WL)


# ------------------------------------------------------------------ أدوات الزمن
def sm(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    if isinstance(a, tuple):
        return tuple(x + (y - x) * u for x, y in zip(a, b))
    return a + (b - a) * u


def kf(t, keys, ease=True):
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = (t - t0) / (t1 - t0) if t1 > t0 else 1
            return lerp(v0, v1, sm(u) if ease else u)
    return keys[-1][1]


def rng(t, a, b):
    return sm((t - a) / (b - a)) if b > a else float(t >= a)


def place(s, x, y, k=1.0, flip=False, rot=0.0):
    return f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({-k if flip else k},{k})">{s}</g>'


def P(**kw):
    return Pose(kw)


def mix(c1, c2, u):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{int(x + (y - x) * u):02X}" for x, y in zip(a, b))


# ------------------------------------------------------------------ المكان
def day_of(t):
    """0 ليل، 1 نهار."""
    if t < 17:
        return 0.0
    if t < 78:
        return rng(t, 17.0, 18.6)
    return 1 - rng(t, 78.0, 78.4)


def sky(t):
    d = day_of(t)
    top, bot = mix("#14183A", "#8FD3F0", d), mix("#2D2457", "#FCE9B8", d)
    b = (f'<defs><linearGradient id="sk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/>'
         f'<stop offset="1" stop-color="{bot}"/></linearGradient></defs><rect width="{W}" height="{H}" fill="url(#sk)"/>')
    if d < 1:
        r = random.Random(3)
        for _ in range(60):
            x, y = r.uniform(0, W), r.uniform(0, 520)
            b += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r.uniform(1, 2.6):.1f}" fill="#FFF6D8" opacity="{(1 - d) * (0.4 + 0.5 * abs(math.sin(t * 1.3 + x))):.2f}"/>'
        b += f'<g opacity="{1 - d:.2f}"><circle cx="1560" cy="190" r="70" fill="#FFF1C4"/><circle cx="1590" cy="170" r="64" fill="{top}"/></g>'
    if d > 0:
        b += f'<g opacity="{d:.2f}"><circle cx="300" cy="170" r="80" fill="#FFE27A"/><circle cx="300" cy="170" r="110" fill="#FFE27A" opacity="0.25"/></g>'
    return b


def hills(t):
    d = day_of(t)
    c1, c2 = mix("#241B47", "#9CCB7A", d), mix("#1C1538", "#7FB561", d)
    b = f'<path d="M-1400,760 Q-600,560 200,700 T1500,660 T2900,700 T4200,720 L4200,{GY} L-1400,{GY}Z" fill="{c1}"/>'
    b += f'<path d="M-1400,820 Q-200,700 800,800 T2600,780 T4200,800 L4200,{GY} L-1400,{GY}Z" fill="{c2}"/>'
    return b


def ground(t):
    d = day_of(t)
    g, gd = mix("#2E2452", "#6FAF55", d), mix("#211A3F", "#4F8D3E", d)
    b = f'<path d="M-1400,{GY} L{POND[0]},{GY} Q{POND[0] + 40},{GY + 160} {POND[0] + 260},{GY + 190} L{POND[1] - 260},{GY + 190} Q{POND[1] - 40},{GY + 160} {POND[1]},{GY} L4200,{GY} L4200,1600 L-1400,1600Z" fill="{g}"/>'
    b += line(f"M-1400,{GY} L{POND[0]},{GY} M{POND[1]},{GY} L4200,{GY}", 3.5)
    r = random.Random(7)
    for _ in range(70):
        x = r.uniform(-1300, 4100)
        if POND[0] - 20 < x < POND[1] + 20:
            continue
        h = r.uniform(14, 34)
        b += line(f"M{x:.0f},{GY} q{-4:.0f},{-h / 2:.0f} {r.uniform(-8, 8):.0f},{-h:.0f} M{x + 6:.0f},{GY} q3,{-h / 3:.0f} 9,{-h * 0.7:.0f}", 2.2, gd)
    return b


def water(t):
    d = day_of(t)
    wc = mix("#22406E", "#5FB4D8", d)
    x0, x1 = POND
    b = (f'<path d="M{x0 + 6},{WL} L{x1 - 6},{WL} L{x1 - 30},{GY + 150} Q{x1 - 200},{GY + 182} {x1 - 300},{GY + 184} '
         f'L{x0 + 300},{GY + 184} Q{x0 + 200},{GY + 182} {x0 + 30},{GY + 150}Z" fill="{wc}" opacity="0.88"/>')
    for i in range(6):
        x = x0 + 120 + i * 200 + 30 * math.sin(t * 0.7 + i)
        b += line(f"M{x:.0f},{WL + 6} q30,-6 60,0", 2, "#FFFFFF")
    for i in range(5):                                       # نبات البركة
        x = x0 + 70 + i * 290
        b += line(f"M{x},{GY + 180} q{-20 + 10 * math.sin(t + i):.0f},-90 {6:.0f},-170", 4, mix("#2C5A4A", "#3E8C5E", d))
    return b


def reeds(t):
    d = day_of(t)
    c = mix("#30284F", "#5E9C44", d)
    b = ""
    for i, x in enumerate((POND[0] - 40, POND[0] - 10, POND[1] + 10, POND[1] + 50, POND[1] + 90)):
        sw = 6 * math.sin(t * 1.2 + i)
        hgt = 200 + 40 * (i % 2)
        b += line(f"M{x},{GY} q{sw:.0f},{-hgt / 2:.0f} {sw * 2:.0f},{-hgt}", 5, c)
        b += shape(blob(x + sw * 2, GY - hgt - 6, 9, 26, seed=i, amp=0.05), mix("#5A3A2A", "#8A5A36", d), 2.4)
    return b


def lily(p, k=1.0, t=0.0):
    x, y = p
    bob = 2 * math.sin(t * 2 + x)
    return (shape(f"M{x - 90 * k},{y + bob} Q{x},{y - 22 * k + bob} {x + 90 * k},{y + bob} Q{x},{y + 22 * k + bob} {x - 90 * k},{y + bob}Z", "#4FBF7A", 3)
            + line(f"M{x},{y + bob} L{x + 70 * k},{y - 6 + bob}", 2.4, "#2E8E55"))


# ------------------------------------------------------------------ الأدوات
def leaf_bed(x, y, t):
    return shape(blob(x - 150, y + 70, 230, 34, seed=5, amp=0.04, rot=0.0), "#3FA36E", 3.4)


def sleep_pose(t, twitch=0.0, wake=0.0):
    return P(lid=1 - wake, lid2=1 - rng(t, 17.8, 18.4) if t >= 17 else 1.0, mouth="none", crest=0.1 + 0.4 * wake, look=(0.6, 0.6) if wake else (0, 0),
             dy=30, tilt=-6 + 2 * math.sin(t * 1.6), ankles=[(20, -4), (62, -4 - 10 * twitch)], armR=(60, -60), armL=(-90, -80),
             pencil_in="none", scarf=False)


def blanket_old(x, y, t, breathe=0.0):
    """ورقة كبيرة غطاء: تغطي جسم رصّوص وتترك ساقيه وقدميه خارجها."""
    by = y - 6 - 4 * breathe
    return (shape(f"M{x - 122},{by + 86} C{x - 134},{by + 10} {x - 116},{by - 70} {x - 64},{by - 76} C{x - 40},{by - 30} {x - 44},{by + 50} {x - 60},{by + 86}Z", LEAF, 3.6)
            + line(f"M{x - 112},{by + 60} C{x - 112},{by} {x - 96},{by - 50} {x - 66},{by - 62}", 1.6, LEAF_D)
            + line(f"M{x - 108},{by + 20} l-10,-10 M{x - 98},{by - 20} l-10,-14", 1.3, LEAF_D))


def blanket(x, y, t, breathe=0.0):
    """ورقة كبيرة غطاء حتى الذقن؛ القدمان خارجها."""
    by = y - 4 * breathe
    return (shape(f"M{x - 104},{by - 22} C{x - 110},{by - 120} {x - 40},{by - 136} {x + 20},{by - 128} C{x + 90},{by - 120} {x + 110},{by - 70} {x + 92},{by - 22} Q{x},{by - 4} {x - 104},{by - 22}Z", LEAF, 3.6)
            + line(f"M{x - 90},{by - 40} C{x - 40},{by - 90} {x + 30},{by - 100} {x + 84},{by - 84}", 1.6, LEAF_D)
            + line(f"M{x - 50},{by - 66} l-8,-26 M{x},{by - 82} l-2,-28 M{x + 44},{by - 88} l6,-24", 1.3, LEAF_D))


def cup(p, level=0.8, tilt=0.0):
    x, y = p
    w, h = 54, 128
    d = f"M{x - w},{y - h} L{x + w},{y - h} L{x + w - 10},{y} L{x - w + 10},{y}Z"
    lv = y - h * level
    return (f'<clipPath id="cupc"><path d="{d}"/></clipPath><path d="{d}" fill="#EAF6FF" fill-opacity="0.6"/>'
            + f'<g clip-path="url(#cupc)"><rect x="{x - w}" y="{lv:.1f}" width="{2 * w}" height="{h}" fill="{WATER}"/></g>'
            + f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="3.4"/>' + line(f"M{x - w + 12},{y - h + 14} L{x - w + 18},{y - 20}", 3, "#FFFFFF"))


def drop(p, r=16, op=1.0):
    x, y = p
    if op <= 0 or r <= 0.5:
        return ""
    return (f'<g opacity="{op:.2f}"><path d="M{x},{y - r * 1.5} Q{x + r},{y - r * 0.2} {x + r * 0.9},{y + r * 0.2} A{r * 0.92},{r * 0.92} 0 1 1 {x - r * 0.9},{y + r * 0.2} Q{x - r},{y - r * 0.2} {x},{y - r * 1.5}Z" '
            f'fill="{WATER}" stroke="{INK}" stroke-width="2.6"/><circle cx="{x - r * 0.35:.1f}" cy="{y - r * 0.1:.1f}" r="{r * 0.25:.1f}" fill="#FFFFFF"/></g>')


def held_leaf(p, ang=-20, r=16):
    x, y = p
    return f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang})">' + shape(blob(-30, -6, 46, 16, seed=3, amp=0.05), LEAF, 3) + line("M-70,-6 L8,-6", 1.4, LEAF_D) + "</g>"


def flower(p, t, dew=1.0, open_=1.0):
    x, y = p
    sw = 4 * math.sin(t * 1.1)
    hx, hy = x + 10 + sw, y - 220
    b = line(f"M{x},{y} Q{x - 18},{y - 110} {hx},{hy}", 6 + OUT, INK) + line(f"M{x},{y} Q{x - 18},{y - 110} {hx},{hy}", 6, LEAF_D)
    b += shape(blob(x - 26, y - 90, 30, 11, seed=2, amp=0.05, rot=-0.5), LEAF, 2.6)
    for i in range(6):
        a = math.radians(i * 60 + 15)
        b += shape(blob(hx + 30 * math.cos(a), hy + 18 * math.sin(a) - 6, 24, 15, seed=10 + i, amp=0.08, rot=a), "#FF8FB8", 2.8)
    b += shape(blob(hx, hy - 6, 18, 13, seed=4, amp=0.06), SCARF, 2.8)
    b += drop((hx + 10, hy - 16), 13 * dew, 1.0 if dew > 0.05 else 0)
    return b


def bubbles(origin, t0, t, n=5):
    if t < t0 or t > t0 + 2.5:
        return ""
    b = ""
    for i in range(n):
        u = (t - t0 - i * 0.18)
        if u < 0 or u > 1.6:
            continue
        x = origin[0] + 22 * math.sin(i * 2.1 + u * 4) + i * 6
        y = origin[1] - 120 * u
        r = 7 + 3 * (i % 3)
        b += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#EAF6FF" fill-opacity="0.35" stroke="{INK}" stroke-width="2" opacity="{1 - u / 1.6:.2f}"/>'
    return b


# ------------------------------------------------------------------ حيوانات البركة
def fish(p, t, mouth=0.0, look=(-1, 0), sad=0.0):
    x, y = p
    sw = 8 * math.sin(t * 4)
    b = shape(f"M{x + 60},{y} L{x + 110},{y - 34 + sw} L{x + 104},{y + 34 + sw}Z", "#F5873A", 3)
    b += shape(blob(x, y, 70, 40, seed=6, amp=0.04), "#FFA24F", 3.4)
    b += line(f"M{x + 14},{y - 34} q10,30 0,66", 1.6, "#D9662A")
    b += eye(x - 34, y - 12, 15, look, 0.2 + 0.4 * sad, 0.38, CREAM, "#FFA24F")
    m = 6 + 14 * mouth
    b += f'<ellipse cx="{x - 66:.1f}" cy="{y + 10:.1f}" rx="{5 + 4 * mouth:.1f}" ry="{m:.1f}" fill="#7A2E4A" stroke="{INK}" stroke-width="2.6"/>'
    return b


def frog(p, t, tongue=0.0, puff=0.0, look=(0.4, -0.3), tgt=None, sad=0.0):
    x, y = p
    b = ""
    b += shape(f"M{x - 60},{y} Q{x - 80},{y - 40} {x - 50},{y - 30} L{x - 30},{y}Z", "#5DB352", 3)
    b += shape(blob(x, y - 44, 64, 46, seed=9, amp=0.05), "#6CC55E", 3.6)
    if puff > 0:
        b += shape(blob(x + 10, y - 16, 30 + 16 * puff, 18 + 14 * puff, seed=2, amp=0.03), "#F2E7A0", 2.6)
    b += shape(f"M{x + 40},{y} Q{x + 70},{y - 30} {x + 50},{y - 30} L{x + 22},{y}Z", "#5DB352", 3)
    for ex, er in ((-24, 22), (26, 17)):
        b += shape(blob(x + ex, y - 92, er + 6, er + 6, seed=ex, amp=0.04), "#6CC55E", 3)
        b += eye(x + ex, y - 94, er, look, 0.35 + 0.4 * sad, 0.4, CREAM, "#6CC55E")
    b += line(f"M{x - 40},{y - 40} Q{x},{y - 26 + 6 * sad} {x + 46},{y - 44}", 3.2)
    if tongue > 0 and tgt is not None:
        mx, my = x + 46, y - 44
        tx, ty = lerp((mx, my), tgt, tongue)
        b += line(f"M{mx},{my} L{tx:.1f},{ty:.1f}", 9, "#E85A7A") + f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="9" fill="#E85A7A" stroke="{INK}" stroke-width="2"/>'
    return b


def dragonfly(p, t, ang=0.0, look=(1, 0)):
    x, y = p
    fl = 14 * math.sin(t * 70)
    g = ""
    for (wx, a, ln) in ((-6, -110, 70), (-6, -70, 66), (6, -120, 60), (6, -60, 58)):
        aa = math.radians(a + fl * (1 if a < -90 else -1))
        g += f'<ellipse cx="{wx + ln / 2 * math.cos(aa):.1f}" cy="{ln / 2 * math.sin(aa):.1f}" rx="{ln / 2}" ry="9" transform="rotate({math.degrees(aa):.1f} {wx + ln / 2 * math.cos(aa):.1f} {ln / 2 * math.sin(aa):.1f})" fill="#DDEFFF" fill-opacity="0.6" stroke="{INK}" stroke-width="1.8"/>'
    g += shape("M-110,0 Q-60,-6 -10,-4 L-10,4 Q-60,6 -110,0Z", "#3FB7B0", 2.6)
    for k in range(5):
        g += line(f"M{-96 + k * 18},-4 v8", 1.2, "#1F6E6A")
    g += shape(blob(4, 0, 16, 12, seed=1, amp=0.05), "#3FB7B0", 2.8)
    g += eye(24, -4, 12, look, 0.3, 0.45, CREAM, "#3FB7B0")
    return f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang:.1f})">{g}</g>'


def egg_raft(p, k=1.0, n=100):
    x, y = p
    b = shape(blob(x, y, 70 * k, 16 * k, seed=8, amp=0.03), "#5A4A3A", 2)
    for i in range(n):
        c, r = i % 25, i // 25
        b += f'<ellipse cx="{x - 60 * k + c * 5 * k:.1f}" cy="{y - 10 * k + r * 6 * k:.1f}" rx="{2.2 * k:.1f}" ry="{3.2 * k:.1f}" fill="#2A2018"/>'
    return b


def net(p, prog=1.0, t=0.0):
    """ناموسية يرسمها قلم رصّوص: قبّة شبكية تظهر تدريجياً."""
    x, y = p
    d = f"M{x - 170},{y} Q{x - 170},{y - 330} {x},{y - 340} Q{x + 170},{y - 330} {x + 170},{y}"
    b = f'<path d="{d}" fill="#FFFFFF" fill-opacity="{0.12 * prog:.2f}" stroke="{CREAM}" stroke-width="4" stroke-dasharray="1400" stroke-dashoffset="{1400 * (1 - min(1, prog * 1.6)):.0f}"/>'
    for i in range(1, 8):
        u = rng(prog, 0.3 + i * 0.07, 0.4 + i * 0.07)
        if u <= 0:
            continue
        xx = x - 170 + i * 42.5
        b += line(f"M{xx},{y} L{xx},{y - 330 * u + 10}", 1.6, CREAM)
        b += line(f"M{x - 170 * u},{y - 40 * i} L{x + 170 * u},{y - 40 * i}", 1.6, CREAM)
    return b


# ------------------------------------------------------------------ البطاقات (الأربع المعتمدة)
CARDS = [
    (12.2, 17.0, ["ماذا لو شربت البعوضة الماء بدل الدم؟"], ["What if mosquitoes drank water instead of blood?"], ""),
    (29.2, 35.0, ["الملاريا التي ينقلها البعوض", "قتلت نحو 600 ألف إنسان في عام واحد"],
     ["Malaria, spread by mosquitoes, killed about 600,000 people in one year."], "WHO · World Malaria Report 2024"),
    (41.4, 48.0, ["أنثى البعوض تحتاج بروتين الدم لتصنع بيضها:", "نحو 100 بيضة في المرة. بلا دم… لا بيض."],
     ["A female needs protein from blood to make her eggs — about 100 at a time.", "No blood… no eggs."], "CDC · Mosquito life cycle"),
    (88.2, 93.4, ["عالم بلا لدغات… أم بركة بلا حياة؟", "ماذا تختار؟"],
     ["A world without bites… or a pond without life? What would you choose?"], "العلماء ما زالوا يختلفون · Scientists still disagree"),
]


def card(t):
    for a, b, ar, en, src in CARDS:
        if a <= t < b:
            op = rng(t, a, a + 0.45) * (1 - rng(t, b - 0.45, b))
            title = a < 13
            hgt = 120 + 70 * len(ar) + 44 * len(en) + (40 if src else 0) + (34 if src and " · " in src and any("\u0600" <= c <= "\u06FF" for c in src) else 0)
            y0 = 540 - hgt / 2
            g = f'<g opacity="{op:.3f}"><rect width="{W}" height="{H}" fill="#000" opacity="0.55"/>'
            g += f'<rect x="210" y="{y0:.0f}" width="1500" height="{hgt}" rx="26" fill="#120E1E" fill-opacity="0.92" stroke="{SCARF}" stroke-width="4"/>'
            y = y0 + 98
            for s in ar:
                g += f'<text x="960" y="{y:.0f}" font-family="DejaVu Sans" font-weight="bold" font-size="{62 if title else 54}" fill="#FFF6E0" text-anchor="middle" direction="rtl">{s}</text>'
                y += 70
            y += 4
            for s in en:
                g += f'<text x="960" y="{y:.0f}" font-family="DejaVu Sans" font-style="italic" font-size="34" fill="#BFD9F2" text-anchor="middle">{s}</text>'
                y += 44
            for j, sl in enumerate(src.split(" · ") if src and any("\u0600" <= c <= "\u06FF" for c in src) else ([src] if src else [])):
                rtl = ' direction="rtl"' if any("\u0600" <= c <= "\u06FF" for c in sl) else ""
                g += f'<text x="960" y="{y + 10 + 34 * j:.0f}" font-family="DejaVu Sans" font-size="28" fill="#B4AEC8" text-anchor="middle"{rtl}>{sl}</text>'
            return g + "</g>"
    return ""


# ------------------------------------------------------------------ طنّانة: المسار والحالة
def mosq_origin(tip, k=MK, flip=False):
    """موضع الأصل بحيث يلمس طرف الخرطوم النقطة tip."""
    return (tip[0] - (-1 if flip else 1) * 116 * k, tip[1] - 52 * k)


FOOT = _foot_pos()             # قدم رصّوص النائم (هدف الخرطوم)
A_FOOT = mosq_origin(FOOT)
A_DROP = mosq_origin(DROP)
A_DEW = mosq_origin(DEW)
A_CUP = mosq_origin(CUP_RIM, flip=True)


def mosq_state(t):
    """(x, y, k, flip, kwargs) أو None."""
    kw = dict(t=t, liquid="water", fill=0.0, look=(0.7, 0.3), lid=0.45, mood="flat", sip=0.0, swell=0.0)
    hov = (6 * math.sin(t * 5), 5 * math.sin(t * 7))
    if t < 12.2 or t >= 93.4:
        tt = t if t < 12.2 else t - 93.4
        x, y = kf(tt, [(0, (A_FOOT[0] - 260, A_FOOT[1] - 160)), (1.4, (A_FOOT[0] - 10, A_FOOT[1] - 30)), (1.8, A_FOOT), (2.4, A_FOOT),
                       (3.0, (A_DROP[0] - 30, A_DROP[1] - 30)), (3.5, A_DROP), (5.4, A_DROP), (6.2, (A_DEW[0] - 90, A_DEW[1] - 70)), (6.8, A_DEW), (8.2, A_DEW),
                       (9.4, (A_CUP[0] + 60, A_CUP[1] - 120)), (10.0, A_CUP), (12.2, A_CUP)])
        flip = 9.0 < tt < 12.3
        fill = kf(tt, [(3.6, 0.0), (5.3, 0.45), (6.9, 0.45), (8.1, 0.7), (10.0, 0.7), (11.2, 1.0)])
        kw.update(fill=fill, swell=kf(tt, [(10.0, 0.0), (11.3, 1.4)]),
                  look=(0.6, 0.8) if tt < 2.3 else ((1, -0.2) if tt < 3.0 else (0.7, 0.5)),
                  sip=0.5 + 0.5 * math.sin(tt * 18) if (3.5 < tt < 5.3 or 6.8 < tt < 8.1 or 10.0 < tt < 11.2) else 0.0,
                  mood="smile" if 5.3 < tt < 6.4 or tt > 11.3 else "flat", lid=0.3 if tt > 2.3 else 0.5)
        if tt < 1.8 or 2.4 < tt < 3.5 or 5.4 < tt < 6.8 or 8.2 < tt < 10.0:
            x, y = x + hov[0], y + hov[1]
        if tt > 11.3:
            y += 6 * math.sin(tt * 3)
        return (x, y, MK, flip, kw)
    if t < 35:                                   # صباح: نائمة على الزهرة شبعانة
        x, y = A_DEW[0] - 40, A_DEW[1] + 6
        kw.update(fill=0.8, flap=0, lid=0.85, mood="smile", look=(0.3, 0.5), stand=True)
        return (x, y, MK, False, kw)
    if t < 65:                                   # البركة: تحاول أن تبيض
        base = (PAD1[0] + 10, PAD1[1] - 70)
        strain = rng(t, 36.0, 36.6) * (1 - rng(t, 40.6, 41.2))
        kw.update(fill=0.8, flap=6 * math.sin(t * 30) if strain else 0, stand=True, mood="worried" if t > 36 else "flat",
                  look=(-0.6, 0.8) if 37.5 < t < 41 else (0.5, 0.2), lid=0.3 if strain else 0.55)
        x, y = base[0] + 3 * strain * math.sin(t * 40), base[1]
        if t > 53:
            kw.update(lid=0.7, look=(0.2, 0.9))
        return (x, y, MK, False, kw)
    if t < 78:                                   # العتاب: على الورقة حزينة
        base = (PAD1[0] + 10, PAD1[1] - 70)
        kw.update(fill=0.8, flap=0, stand=True, mood="worried", lid=0.7, look=(-0.8, -0.2))
        return (base[0], base[1], MK, False, kw)
    if t < 88.2:                                 # الاختيار: بين القطرة والقدم
        px, py = (A_DROP[0] - 60, A_DROP[1] - 80)
        lk = kf(t, [(79, (0.9, -0.4)), (81, (-0.9, 0.7)), (83, (0.9, -0.4)), (85, (-0.9, 0.7)), (87, (0, 0.3))])
        kw.update(fill=0.15, look=lk, lid=0.4, mood="worried")
        return (px + hov[0], py + hov[1], MK, False, kw)
    return None


# ------------------------------------------------------------------ رصّوص
def bird_layer(t):
    if t < 19.2 or t >= 93.4:                    # نائم جالساً تحت ورقة-غطاء، وقدماه خارجها
        br = math.sin(t * 1.6)
        wake = rng(t, 17.6, 18.2) if 17 <= t < 19.2 else 0.0
        twitch = 1.0 if (1.8 < t < 2.3) else 0.0
        bp = sleep_pose(t, twitch, wake)
        return (leaf_bed(SLEEP_X + 150, GY - 70, t) + pencil((SLEEP_X - 190, GY - 12), 180, L=190, W=30)
                + place(draw_bird(bp, t), SLEEP_X, GY, 1.0) + blanket(SLEEP_X, GY, t, br * (1 - wake)))
    if t < 35:                                   # صباح سعيد
        x = 700
        if t < 21.8:                             # يفحص قدمه: لا لدغة
            lift = rng(t, 19.4, 19.9) * (1 - rng(t, 21.2, 21.6))
            bp = P(look=(0.2, 1), crest=0.5, mouth="none", ankles=[(-30, -4), (40, -4 - 48 * lift)], tilt=-6 * lift,
                   armR=(110, -20), pencil=-60, brow=1 if 20.4 < t < 21.6 else 0)
        elif t < 24.4:                           # يرقص
            ph = (t - 21.8) * 2 * math.pi * 1.4
            s = math.sin(ph)
            bp = P(look=(0.4, -0.4), crest=1.0, mouth="open", dy=-14 * abs(s), tilt=8 * s, armL=(-120, -190 + 60 * s), armR=(120, -190 - 60 * s),
                   ankles=[(-30, -4 - 16 * max(0, s)), (34, -4 - 16 * max(0, -s))], pencil=-60 - 40 * s)
        elif t < 27.6:                           # يرسم ناموسية
            u = rng(t, 24.6, 27.2)
            a = math.pi * (1 - u)
            hx, hy = 150 * math.cos(a) + 10, -280 * math.sin(a) - 40
            bp = P(look=(0.5, -0.6), crest=0.8, mouth="none", armR=(min(118, hx), max(-200, hy)), pencil=-70 - 50 * math.sin(a))
        else:                                    # يرميها
            u = rng(t, 27.6, 28.1)
            bp = P(look=(-0.8, -0.5), crest=1.0, mouth="open", armR=(120 - 200 * u, -150 - 40 * u), pencil=-90 - 80 * u, tilt=-8 * u)
        return place(draw_bird(bp, t), x, GY, 1.0)
    if t < 78:
        return ""
    # الاختيار: جالس مستيقظ، القلم مرفوع وممحاته نحو القطرة… يتردّد
    hes = kf(t, [(79, 0.0), (80.5, 1.0), (82, 0.15), (83.5, 1.0), (85, 0.1), (86.4, 0.85), (88.2, 0.55)])
    lean = hes * 10
    bp = P(look=(1, -0.6) if hes > 0.4 else (0.6, 0.2), crest=0.4, mouth="none", tilt=lean, brow=-1 if hes > 0.5 else 0,
           armR=(88 + 18 * hes, -146 - 6 * hes), pencil=185 - 10 * hes)
    return leaf_bed(SLEEP_X + 150, GY - 70, t) + place(draw_bird(bp, t), 470 + 40 * hes, GY - 6, 1.0)


# ------------------------------------------------------------------ غُصين
def twig_layer(t):
    if t < 12.2 or t >= 93.4:
        tt = t if t < 12.2 else t - 93.4
        reach = rng(tt, 1.3, 2.2) * (1 - rng(tt, 5.4, 6.2))
        hand = lerp((-40, -200), (-90, -186), reach)
        tp = P(look=(-0.9, 0.2) if tt < 5.4 else (-0.6, -0.6), lid=0.25, armL=hand, armR=(60, -170), leaves=0.7, bag=False)
        if tt > 9:
            tp = P(look=(-1, 0), lid=0.1, brow=1, armL=(-60, -200), armR=(60, -170), leaves=1.0, bag=False)
        s = place(draw_twig(tp, t), TW_X, GY, 0.85)
        hx, hy = LAST["twig_handL"]
        wx, wy = TW_X + hx * 0.85, GY + hy * 0.85
        s += held_leaf((wx, wy), ang=-10)
        dr = 1 - rng(tt, 3.6, 5.3)
        s += drop((wx - 26, wy - 16), 16 * dr, 1.0 if dr > 0.05 else 0)
        return s
    if t < 35:
        tp = P(look=(-0.6, -0.2), lid=0.3, leaves=1.0, armL=(-80, -260 + 30 * math.sin(t * 6)) if 21.8 < t < 24.4 else (-84, -190), armR=(84, -190), bag=False)
        return place(draw_twig(tp, t), 1000, GY, 0.85)
    if t < 64.5 or t >= 78:
        return ""
    # العتاب: يصل إلى حافة البركة ومعه الورقة، فينظرون إليه
    x = kf(t, [(64.5, 1180), (67.0, 1390)])
    walk = 0.0 if t > 67 else math.sin(t * 9)
    hide = rng(t, 72.0, 73.2)
    hand = lerp((70, -190), (-70, -170), hide)
    tp = P(look=kf(t, [(67, (0.9, 0)), (69, (0.9, 0.4)), (71, (0.4, -0.6)), (73, (-0.2, 0.9))]), lid=0.2 + 0.4 * hide,
           leaves=1 - 0.9 * rng(t, 70, 74), armL=hand, armR=(70, -170 + 40 * hide), bag=False,
           ankles=[(-34, -40 - 14 * max(0, walk)), (34, -40 - 14 * max(0, -walk))])
    hx, hy = 0, 0
    body = draw_twig(tp, t)
    hx, hy = LAST["twig_handL"]
    wx, wy = x + hx * 0.85, GY + hy * 0.85
    lf = held_leaf((wx, wy), ang=170) + drop((wx + 22, wy - 14), 16)
    return lf + place(body, x, GY, 0.85)


def twig_choice(t):
    if not (78 <= t < 88.2):
        return ""
    tp = P(look=(-0.9, 0.3), lid=0.3, armL=(-90, -186), armR=(60, -170), leaves=0.5, bag=False)
    s = place(draw_twig(tp, t), TW_X, GY, 0.85)
    hx, hy = LAST["twig_handL"]
    wx, wy = TW_X + hx * 0.85, GY + hy * 0.85
    return s + held_leaf((wx, wy), ang=-10) + drop((wx - 26, wy - 16), 16)


# ------------------------------------------------------------------ البركة
def pond_life(t):
    b = ""
    if t < 35 or t >= 78:
        return lily(PAD1, 1.0, t) + lily(PAD2, 1.0, t)
    fx = kf(t, [(35, 2250), (53, 2250), (55, 2120), (58, 2000), (65, 1900), (67, 1760)])
    mouth = max(0, math.sin((t - 53.5) * 7)) if 53.5 < t < 57.5 else (0.3 if t > 70 else 0.0)
    flook = (-1, 0) if t < 67 else (-1, -0.6)
    b += fish((fx, GY + 110 + 8 * math.sin(t * 1.5)), t, mouth, flook, sad=rng(t, 57, 60))
    b += bubbles((fx - 70, GY + 96), 55.0, t, 3) + bubbles((fx - 70, GY + 96), 71.0, t, 4)
    b += lily(PAD1, 1.0, t) + lily(PAD2, 1.0, t)
    tg = kf(t, [(57.6, 0.0), (58.0, 1.0), (58.5, 0.0), (59.2, 0.0), (59.6, 1.0), (60.1, 0.0)], ease=False)
    flook = (0.6, -0.6) if t < 60 else ((-1, 0.1) if t > 67 else (0.2, 0.6))
    b += frog((PAD2[0], PAD2[1] - 2), t, tongue=tg, puff=max(0, math.sin((t - 68) * 6)) if 68 < t < 71 else 0.0,
              look=flook, tgt=(PAD2[0] + 230, PAD2[1] - 190), sad=rng(t, 60, 62))
    if t > 56:                                   # يعسوب يدور جائعاً ثم يقف أمام غُصين
        a = (t - 56) * 1.6
        if t < 67:
            dx, dy = 2200 + 260 * math.cos(a), 640 + 90 * math.sin(a * 1.3)
            ang = math.degrees(math.atan2(90 * 1.3 * math.cos(a * 1.3), -260 * math.sin(a))) if True else 0
            ang = max(-30, min(30, ((ang + 90) % 180) - 90))
            b += dragonfly((dx, dy), t, ang * 0.4, look=(1, 0))
        else:
            dx, dy = kf(t, [(67, (2200 + 260 * math.cos(11 * 1.6), 640)), (69, (1500, 610 + 8 * math.sin(t * 4)))])
            b += f'<g transform="translate({dx:.1f},{dy:.1f}) scale(-1,1)">{dragonfly((0, 0), t, 0, look=(1, 0.3))}</g>'
    if t < 41.2 and 37.5 < t:                    # قطرة ماء بدل البيض
        u = (t - 38.4) % 1.4
        if t > 38.4:
            b += drop((PAD1[0] - 46, PAD1[1] - 40 + 50 * min(1, u * 1.4)), 7, 1 - max(0, u - 0.8) / 0.6)
    return b


def dream(t):
    """فقاعة تذكّر: بعوضة بطنها دم تضع قارب بيض (~100) — ثم تنفجر."""
    if not (48.0 <= t < 53.6):
        return ""
    k = rng(t, 48.0, 48.6)
    pop = rng(t, 53.0, 53.4)
    cx, cy, r = PAD1[0] + 60, PAD1[1] - 330, 190 * k * (1 + 0.15 * pop)
    b = f'<g opacity="{1 - pop:.2f}">'
    for i, (dx, dy, rr) in enumerate(((-120, 170, 14), (-90, 130, 22))):
        b += f'<circle cx="{PAD1[0] + dx * 0.4 + 10:.0f}" cy="{PAD1[1] - 120 - 50 * i}" r="{rr * k:.1f}" fill="#FFF3DA" stroke="{INK}" stroke-width="3"/>'
    b += f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r:.1f}" fill="#FFF3DA" stroke="{INK}" stroke-width="4"/>'
    if k > 0.6:
        lay = rng(t, 49.4, 51.6)
        b += f'<g opacity="{rng(t, 48.4, 48.9):.2f}">'
        b += line(f"M{cx - 150},{cy + 90} Q{cx},{cy + 80} {cx + 150},{cy + 90}", 4, WATER_D)
        b += place(draw_mosq(t, fill=0.85, liquid="blood", flap=0, stand=True, mood="smile", lid=0.6, look=(-0.6, 0.8)), cx + 70, cy - 30, 0.62)
        b += f'<g opacity="{lay:.2f}">' + egg_raft((cx - 40, cy + 92), 1.9 * (0.5 + 0.5 * lay)) + "</g></g>"
    return b + "</g>"


# ------------------------------------------------------------------ الكاميرا
SHOTS = [
    (0.0, 2.4, (700, 790, 2.1), (710, 790, 2.2)),          # خطّاف: الخرطوم عند القدم
    (2.4, 5.6, (790, 730, 2.0), (790, 730, 2.1)),          # القطرة
    (5.6, 6.6, (900, 720, 1.4), (1060, 700, 1.4)),
    (6.6, 8.6, (1150, 690, 2.0), (1160, 690, 2.1)),        # الندى
    (8.6, 9.6, (900, 700, 1.1), (420, 720, 1.4)),
    (9.6, 12.2, (340, 720, 1.7), (350, 700, 1.8)),         # الكوب والانتفاخ
    (12.2, 17.0, (800, 700, 1.0), (800, 700, 1.0)),        # بطاقة العنوان فوق لقطة واسعة
    (17.0, 19.2, (640, 720, 1.3), (620, 730, 1.5)),       # صباح: يستيقظ
    (19.2, 21.8, (720, 760, 1.7), (720, 770, 1.8)),        # قدمه سليمة
    (21.8, 24.4, (800, 650, 1.05), (800, 650, 1.05)),      # يرقص
    (24.4, 29.2, (760, 620, 1.15), (700, 620, 1.1)),       # الناموسية
    (29.2, 35.0, (900, 600, 1.0), (900, 600, 1.0)),        # بطاقة الملاريا
    (35.0, 41.4, (1880, 760, 1.6), (1860, 790, 2.0)),      # البركة: تحاول أن تبيض
    (41.4, 48.0, (1900, 700, 1.15), (1900, 700, 1.15)),    # بطاقة البيض
    (48.0, 53.6, (1890, 640, 1.35), (1890, 640, 1.35)),    # فقاعة التذكّر
    (53.6, 57.6, (2120, 860, 1.6), (2080, 860, 1.6)),      # السمكة
    (57.6, 61.0, (2460, 760, 1.5), (2480, 740, 1.5)),      # الضفدع
    (61.0, 65.0, (2160, 680, 0.95), (2100, 680, 0.95)),    # البركة الصامتة
    (65.0, 72.0, (1800, 640, 0.9), (1720, 650, 1.0)),      # العتاب
    (72.0, 78.0, (1440, 640, 1.5), (1420, 640, 1.6)),      # غُصين يخفي الورقة
    (78.0, 82.0, (740, 640, 1.2), (740, 640, 1.3)),        # الاختيار
    (82.0, 88.2, (780, 650, 1.5), (780, 660, 1.6)),
    (88.2, 93.4, (780, 660, 1.0), (780, 660, 1.0)),        # السؤال
    (93.4, 95.1, (700, 790, 2.1), (710, 790, 2.2)),        # العودة إلى البداية
]


def camera(t):
    for t0, t1, a, b in SHOTS:
        if t0 <= t < t1:
            return lerp(a, b, sm((t - t0) / (t1 - t0)))
    return SHOTS[-1][3]


def overlays(t):
    a = (1 - rng(t, 0.0, 0.5)) + rng(t, 94.6, 95.0)
    d = day_of(t)
    out = f'<rect width="{W}" height="{H}" fill="#0A0820" opacity="{0.25 * (1 - d):.2f}"/>'
    out += card(t)
    if a > 0:
        out += f'<rect width="{W}" height="{H}" fill="#000" opacity="{min(1, a):.3f}"/>'
    return out


def frame(t):
    world = hills(t) + water(t) + ground(t) + reeds(t)
    world += place(cup(CUP, kf(t, [(10.0, 0.8), (11.2, 0.2)]) if t < 17 or t >= 93.4 else (0.2 if t < 78 else 0.6)), 0, 0)
    world += flower(FLOWER, t, dew=(1 - rng(t, 6.9, 8.1)) if (t < 12.2 or t > 93.4) else (1.0 if t >= 17 else 0.0))
    world += bird_layer(t) + twig_layer(t) + twig_choice(t)
    if 24.4 <= t < 29.2:
        prog = rng(t, 24.6, 27.2)
        fly = rng(t, 27.6, 29.0)
        world += f'<g transform="translate({-900 * fly:.0f},{-300 * fly:.0f}) rotate({-60 * fly:.0f} 700 {GY})">{net((700, GY), prog, t)}</g>'
    world += pond_life(t)
    ms = mosq_state(t)
    if ms:
        x, y, k, flip, kw = ms
        world += place(draw_mosq(**kw), x, y, k, flip=flip)
    world += bubbles((CUP_RIM[0] + 30, CUP_RIM[1] - 70), 11.4, t if t < 17 else t - 93.4 + 0, 6)
    world += dream(t)
    cx, cy, z = camera(t)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{sky(t)}'
            f'<g transform="translate(960,540) scale({z:.4f}) translate({-cx:.1f},{-cy:.1f})">{world}</g>{overlays(t)}</svg>')


EVENTS = sorted([
    (0.0, "crickets"), (0.2, "buzz_in"), (1.8, "twitch"), (3.5, "sip"), (5.3, "gulp"), (6.8, "sip"), (8.1, "gulp"),
    (10.0, "sip"), (11.2, "swell"), (11.4, "burp"), (12.2, "card"), (17.0, "morning"), (18.2, "wake"), (20.4, "ding"),
    (21.8, "dance"), (24.6, "draw"), (27.6, "whoosh"), (29.2, "card"), (35.0, "pond"), (36.0, "strain"), (38.4, "plip"),
    (39.8, "plip"), (41.4, "card"), (48.0, "dream"), (53.0, "pop"), (53.8, "gulp_fish"), (55.0, "bubbles"), (57.6, "tongue"),
    (59.2, "tongue"), (61.0, "silence"), (65.0, "steps"), (67.0, "stop"), (68.0, "croak"), (71.0, "bubbles"), (72.0, "hide"),
    (78.0, "night"), (80.5, "lean"), (83.5, "lean"), (86.4, "lean"), (88.2, "card"), (93.4, "buzz_in")])


if __name__ == "__main__":
    mode = sys.argv[1]
    out = f"{S}/frames"
    os.makedirs(out, exist_ok=True)
    if mode == "--still":
        ts = [float(x) for x in sys.argv[2].split(",")]
        man = []
        for t in ts:
            open(f"{S}/st_{t}.svg", "w").write(frame(t))
            man.append({"svg": f"{S}/st_{t}.svg", "png": f"{S}/st_{t}.png", "w": W, "h": H})
        json.dump(man, open(f"{S}/st.json", "w"))
        subprocess.run(["node", "/home/user/mirai-sanad-series/ads/characters/2d/render_svgs.js", f"{S}/st.json"], check=True, stdout=subprocess.DEVNULL)
        SK.report("لقطات")
    elif mode == "--frames":
        a, b = int(sys.argv[2]), int(sys.argv[3])
        for i in range(a, b):
            open(f"{out}/{i:05d}.svg", "w").write(frame(i / FPS))
    elif mode == "--check":
        SK.REPORT.clear()
        for i in range(0, int(DUR * FPS), 3):
            frame(i / FPS)
        SK.report("البعوضة (كل 0.1 ث)")
    elif mode == "--events":
        json.dump(EVENTS, open(f"{S}/events.json", "w"))
        print(len(EVENTS))
